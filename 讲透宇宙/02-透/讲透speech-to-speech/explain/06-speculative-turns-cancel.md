# 06 · 抢跑回合、取消与时延账——三个纯状态对象定谁最新、谁作废、等了多久

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查（`speculative_turns.py` 463 行、`cancel_scope.py` 64 行、`turn_latency.py` 298 行）。

## 角色定位
`pipeline/` 下三个不起线程的状态对象：`SpeculativeTurnTracker`（`speculative_turns.py:33`）是每连接的 (turn, revision) 游标兼重开宽限内的输出闸门；`CancelScope`（`cancel_scope.py:1`）是每条管线代际计数 + 丢弃窗，管打断/`response.cancel`；`TurnLatencyTracker`/`TurnLatencyStore`（`turn_latency.py:33`、`:162`）按回合预记、按响应结算时延并导出元数据。

## 内部结构
- 回合游标：状态全在一把 `Condition` 下（`speculative_turns.py:38-46`）。`start_turn` 发 `turn_{n}` rev 0（`:48-62`），`observe` 仅兼容兜底（`:64-82`）；`is_latest` 带闸变体与 `try_*` 非阻塞对偶（`:84-232`），两阶段重开三件套（`:280-344`）；等待即 `Condition.wait(remaining)`（`:425-437`），pending 超 2.0 s 自动清空（`:448-451`）。
- 代际：三字段与 `cancel`/`response_done`/`is_stale`/`reset`（`cancel_scope.py:13-64`）。
- 时延：字段与 `record_*`（`turn_latency.py:33-99`）；store 持 `Lock` + 四字典，预记 `get_or_create_for_turn`（`:203-216`），结算 `get_or_create_response`。
所有权：tracker 归 `RealtimeService`（`register` 时重置，`service.py:365`），`CancelScope` 归 `PipelineUnit`，store 归 service；单个 tracker 在响应终态 `pop` 后消亡。

## 外部连接
装配点 `s2s_pipeline.py:508-511`：三件套新建并把 `wait_observer` 接到 `record_smart_wait`。生产者只有 VAD（`vad_handler.py:238`）。闸门消费者：STT `_is_latest_turn_item`（`base_stt_handler.py:98-129`）、LLM 出口 `_turn_output_allowed`（`lm_output_processor.py:128-131`）、8 个 TTS handler"过闸后 `commit`"。取消侧全在 router（`websocket_router.py:228-235`、`:897`）与基类出队（`baseHandler.py:67-80`）。`scripts/` 零引用；`demo/turn-latency.js:23-24` 读元数据键。

## 数据流
**A. 抢跑回合**
1. 开口 `start_turn()` 发 `turn_3` rev 0；段结束 Smart Turn 判 complete → `start_reopen_grace` 0.8 s（`vad_handler.py:914-918`），final 音频照常下发。
2. STT/LLM 出口都问 `is_latest_after_reopen_grace`（`lm_output_processor.py:131`）：宽限内线程停在 `Condition.wait`，经 `wait_observer` 记等待。
3. 宽限内续说：`begin_reopen_candidate` 登记 rev 1 候选（`speculative_turns.py:280-300`），有效语音达门限才 `confirm_reopen_candidate`（`:302-331`）→ 当前变 rev 1，rev 0 全判旧。
4. 无续说：闸门放行 → TTS `commit`（`kokoro_handler.py:256`）定稿，响应结束 `close`（`response.py:124`）后不可再重开。

**B. 取消**
1. 打断或 `response.cancel` → `cancel()`：记旧代、`_gen+1`、`discarding=True`（`cancel_scope.py:24-33`；`websocket_router.py:897`）。
2. 每个 handler 出队时比对 `cancel_generation` 与 `is_stale` 丢输入（`baseHandler.py:67-80`）；发送环 `_generation_is_discardable` 按"陈旧或丢弃窗开且非当代"丢音频/文本（`websocket_router.py:257-272`）。
3. `AUDIO_RESPONSE_DONE` 到达 → `response_done(gen)` 仅当 gen ∈ {被丢弃代, 当代} 才关窗（`cancel_scope.py:35-44`；`websocket_router.py:994-1017`）。

**C. 时延**
各 handler 写 `record_*`，响应键未建时落 `_pending_turn`（`turn_latency.py:203-216`），建响应时吸收。终态 `_log_turn_latency`：`pop` → `format_log_line` → `logger.info("%s response_key=%s")`（`response.py:94-100`），同时把 `metadata_payload` 写进 `response.metadata`（<16 槽、≤512 字符，`response.py:480-492`）。

## 设计决策
1. **闸门是阻塞等待不是丢帧**：宽限内把下游线程停在 `Condition.wait`（`speculative_turns.py:425-437`），续说一确认即判旧；代价是每段占一线程，端侧 LLM 槽被占会推迟下一轮。
2. **两阶段重开 + commit 延后**：`begin` 只登记，`commit` 遇 pending 自动延后（`speculative_turns.py:238-244`），宽限内一声咳嗽不会定稿。
3. **取消 = 单写者代际计数，无锁**（`cancel_scope.py:2-11`），丢弃窗只认"被丢弃代或当代"的哨兵（`cancel_scope.py:35-44`）。
4. **时延按回合预记、按响应结算、终态只记一次**：`pop` 后 `get_response` 不复活（`turn_latency.py:266-271`）；`hold_s` 是实际等待区间并集而非配置宽限（`turn_latency.py:85-99`）。
5. **元数据版本化**：v2 改名 `hold_s`、`e2e_s` 起点改为估计语音结束、删 5 字段 `llm_ttft_s` / `smart_analysis_s` / `smart_grace_s` / `smart_delay_s` / `mlx_lock_wait_s`（`docs/response-latency.md:25-29`）。

## 新人提示
- 新回合必须 `start_turn`，`observe` 仅兜底（`speculative_turns.py:64-82`）。
- `format_log_line` 不含 `response_key`（见附 3）；`tts_ttfa`/`e2e` 仅 qwen3/openai 有值（`docs/response-latency.md:43-47`）；代际 2³² 回绕（`cancel_scope.py:32`）。

## 附：勘误与未核实项
1. deepwiki `2.5-speculative-turns-and-turn-management.md` 锚属旧版：`SpeculativeTurnTracker` `:24-416`（实 L33-463）、`is_latest_after_pending_reopen` `:56-62`（实 L90-95）、`confirm_reopen_candidate` `:170-210`（实 L302-331）；L51-52 的 `_latest_revision`/`_committed_revision` 结构源码零命中；x13 L100 `speculative_turns.py:159-180` 亦旧（实 L185-206）。
2. 深读报告 D2/D3/E2/警 2 与源码一致。
3. `docs/response-latency.md` L8 样例末尾 `response_key=…` 是调用方拼接（`response.py:100`），非 `format_log_line` 输出。
4. 未核实：`base_openai_compatible_language_model.py:1042-1043` 注释称 httpx 阻塞读无法被 `cancel()` 中止，未追实现；router 取消测试未逐条读。
5. 验收更正（2026-11-30，主会话回源）：「设计决策 5」原写「删 4 字段」，`docs/response-latency.md:27-28` 列的是 5 个，已改。另注：8 个 TTS handler 里 `openai_compatible_handler.py` 走 `commit_if_latest_after_reopen_grace`（`:595-599`）而非 `commit`，其余 7 个直接 `speculative_turns.commit`。
