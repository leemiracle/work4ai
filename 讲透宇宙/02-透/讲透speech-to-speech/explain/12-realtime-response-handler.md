# 12 · Response 处理器与生命周期——把"响应"从创建、取消到收尾全部状态化的协议状态机

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查。精讲 `src/speech_to_speech/api/openai_realtime/handlers/response.py`（1263 行）与 `src/speech_to_speech/api/openai_realtime/handlers/base.py`（58 行）。

## 角色定位

`ResponseHandler`（`src/speech_to_speech/api/openai_realtime/handlers/response.py:66`）独占"响应"的生命周期：创建、取消、收尾、ID 管理与工具后续预取，被 `RealtimeService` 以 `self.response` 持有。`RealtimeBaseHandler`（`src/speech_to_speech/api/openai_realtime/handlers/base.py:18`）是四个领域 handler 的共同底座，只提供按 `conn_id` 取状态的访问器。两者都不拥有数据，状态全在 service 侧的 `ConnState`。

## 内部结构

`response.py`：`_ensure_response` 按需建响应与首个 item，拒绝把输出挂到别的活动响应（`src/speech_to_speech/api/openai_realtime/handlers/response.py:71-90`）；`_end_response` 记账、关轮次、清 20 余个字段并给响应键立墓碑（`src/speech_to_speech/api/openai_realtime/handlers/response.py:102-169`）；工具后续预取六函数（`_prefetch_matches` / `is_response_output_blocked` / `mark_response_created_sent` / `maybe_start_` / `discard_` / `_claim_…`）；`_build_response` 等；公开入口 `handle_response_create` / `handle_response_cancel` / `finish_audio_output` / `finish_response`；三个 `on_assistant_*` 管线事件入口。`base.py`：`_queue` / `_should_listen` 忽略 `conn_id` 直返 service 级队列与事件，`_state` 才是每连接访问器。

## 外部连接

线格式全用 `openai.types.realtime` 模型；仓内 import `LLM.chat`、`pipeline.{events,messages,turn_latency}`、`utils.utils`。被谁 import（`grep -rn` 限 `src/ demo/ scripts/ tests/`）：`handlers/__init__.py` 再导出，`src/speech_to_speech/api/openai_realtime/service.py:345` 构造；`base.py` 被 audio / conversation / session 三个 handler 与 `response.py` import。测试只以 logger 名引用；`demo/`、`scripts/` 无。

## 数据流

① `response.create` → `handle_response_create`（`src/speech_to_speech/api/openai_realtime/handlers/response.py:756`）：有隐藏预取且请求只改 `metadata` 则认领 → 在 chat 副本上校验 `response.input` → 建 `GenerateResponseRequest`、绑时延 tracker、置 `in_response` 与 `response_created_pending_key` → `queue.put` → 返回 `response.created`；router 发完才调 `mark_response_created_sent`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:484`）解除输出屏蔽。
② LLM 输出 → `on_assistant_output`：`commit_if_latest_after_reopen_grace`（或 try 版）返 `None` 表示未决、`False` 丢弃过期输出（`src/speech_to_speech/api/openai_realtime/handlers/response.py:1021-1037`）；再按 `output_sequence` 去重；文本 part 发 transcript/text delta，工具 part 发 `output_item.added` + `function_call_arguments.done`。
③ 侧信道：`on_assistant_tool_call_ready` 按序号暂存，`_flush_early_tool_calls` 顺序回放。
④ LM 逻辑完成 → `on_response_generation_done`：记 `call_ids` → `maybe_start_tool_followup_prefetch` 投带 `ResponsePrefetchTransaction` 的隐藏请求。
⑤ TTS 终态 → `finish_response`：`finish_audio_output` → 每条消息 done → `response.done` → 完成则 `finalize_provisional_generation`，取消/失败则 `rollback` → `_end_response`（`src/speech_to_speech/api/openai_realtime/handlers/response.py:990-997`）→ 刷延迟项。
⑥ 取消：`handle_response_cancel` = `finish_response(cancelled)` + `close_pending_responses` + `should_listen.set()`。

## 设计决策

1. **响应按需隐式创建**：任何输出路径都能 `_ensure_response`、补发 `response.created`；代价：router 须用 `response_created_pending_key` 屏蔽创建事件未发出前的输出。
2. **LM 逻辑完成与 TTS 完成分离**：逻辑完成只记账，收尾只认 TTS 终态，工具后续可在前一轮音频还在播时预取；代价：两张 128 条 LRU 表与一整套认领/丢弃规则（`src/speech_to_speech/api/openai_realtime/handlers/response.py:236-331`）。
3. **取消即回滚**：未完成的响应 `rollback_provisional_generation`，防客户端没见过的工具调用污染下一轮；代价：工具调用在 chunk 到达前已写入历史。
4. **顺序靠 `output_index` / `output_sequence`，缺号不等待**：序号跳跃只告警并照常投递，扣住会卡死 TTS 队列。
5. **轮次关闭绑在响应收尾**：`_end_response` 不看状态都调 `speculative_turns.close`。

## 新人提示

- `finish_audio_output` 只在音频真流过时发 `output_audio.done`，重采样尾巴仅在 `flush` 且未失败时补发（`src/speech_to_speech/api/openai_realtime/handlers/response.py:899-901`）。
- 终态 metadata 的时延字段是服务端所有（弹掉客户端同名键；<16 项且载荷 ≤512 字符才注入）。
- 带外响应不进对话、turn 字段全 None，过期闸恒放行。

## 附：勘误与未核实项

- 任务书 §4.8 的 16 条线索（`handlers/response.py` L66 / L756 / L458 / L198 / L931 / L868 / L102 / L878 / L1012 / L1200 / L1241 与 `handlers/base.py` L18 / L31 / L34 / L39 / L42）与源码一致；深读报告引用本文件的 L124-127 / L868-876（另 L874、L1012-1043）亦一致。
- 验收更正（2026-11-30 主会话回源）：本条原写「深读报告引用的 … L94-100 / L480-492」，深读报告（`research/12`）并未引用这两处，已改写；L94-100 / L480-492 两处本身与源码一致。另补注：设计决策 2 的「两张 128 条 LRU 表」指 `completed_tool_response_keys`（`handlers/response.py:L140`）与 `generation_done_tool_calls`（`:L364`、`:L385`），L236-331 是认领 / 丢弃两函数。
- 源码内部不一致：`handle_response_create` docstring 称无 `text_prompt_queue` 时返回 `None`（`src/speech_to_speech/api/openai_realtime/handlers/response.py:759-760`），实际 `if queue:` 只包住 `put`，函数恒返回 `ResponseCreatedEvent`（`src/speech_to_speech/api/openai_realtime/handlers/response.py:862-866`）。
- 测试覆盖与 deepwiki **未核实**。
