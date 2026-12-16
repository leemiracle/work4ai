# 05 · VAD 与回合调度——`VADHandler` 的端点判定、短段拼接与两阶段重开

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查（`VAD/vad_handler.py` 995 行、`VAD/vad_iterator.py` 172 行）。

## 角色定位
`VADHandler(BaseHandler[VADIn, VADOut])`（`vad_handler.py:56`）是管线第一段：吃 PCM 块或 `(bytes, RuntimeConfig)`，吐 `VADAudio(mode="progressive"/"final")`，旁路队列放 `SpeechStartedEvent`/`SpeechStoppedEvent`（`events.py:36-45`）。后端选择、回合重开、短段拼接、Smart Turn 调度叠在一身。`VADIterator`（`vad_iterator.py:6`）只是 Silero 流式切分器，不懂回合。

## 内部结构
- `setup`（`vad_handler.py:62-89`）签名默认：thresh 0.6 / 静音 64 ms / 新轮 384 ms / 续说 192 ms / 前滚 30 ms。后端分发不进注册表，硬编码在 `:128-165`（`firered`/`silero` 二选一；`silero` 经 `torch.hub.load`，`:151-156`）。`unanswered_reopen_ms` 取三者最大（`:123-127`）。
- 两套开口门限（`:268-272`）：可重开的续说段只要 `min_speech_continuation_ms`，新轮要 `min_speech_ms`。
- 重开：`_should_reopen_current_turn`（`:274-297`）、登记候选 `_begin_pending_reopen_if_needed`（`:299-317`）、确认 `_confirm_pending_reopen`（`:326-340`）、立即版 `_reopen_current_turn`（`:342-359`），入口 `_ensure_turn_for_speech_start`（`:361-383`）。
- 短段拼接：`_PendingShortSegment`、`_hold_short_segment`（`:500-513`）、`_merge_pending_short_segment`（`:476-498`）、过期清理（`:529-536`）。
- 流式 STT 旁路 `_stream_audio_chunk`/`_commit_streaming_turn`（`:397-433`）；Smart Turn `_smart_turn_timing_ms`（`:594-634`）。
- 迭代器 `__init__`（`vad_iterator.py:7-14`）与 `reset_states`（`:56-67`）。
所有权：handler 持有迭代器、模型与回合状态；`speculative_turns`/`should_listen`/`text_output_queue`/`streaming_stt_sink`/`turn_latency_store` 均为装配期注入的引用；`_PendingShortSegment` 持有扣留的 ndarray，合并/丢弃即释放。

## 外部连接
`src/` 里只有 `s2s_pipeline.py:57` 导入它：`:379-392` 构造，`:410-411` 把支持 `streams_audio_chunks` 的 STT handler 挂成 `streaming_stt_sink`，`:559` 挂 `turn_latency_store`。基类在 `SESSION_END` 时调 `on_session_end`（`baseHandler.py:119`）；出队前钩子（`baseHandler.py:86-87`）被覆写为队列清洗。`demo/`、`scripts/` 零引用。测试 8 文件触及（如 `tests/test_smart_turn.py:44-128`）。

## 数据流
**A. 一个回合**
1. `process`（`vad_handler.py:636`）：拆 tuple、套运行时 `turn_detection`（`:640`）；`should_listen` 未置位整帧丢弃（`:642-643`）；转 float32 后调迭代器并记时（`:651-655`）。
2. 迭代器 `__call__`（`vad_iterator.py:112`）：概率 ≥ threshold 触发，前滚缓冲拷进 `prefix_buffer`（`:132-140`）；之后以 threshold−0.15 迟滞计有效语音（`:148-152`）；静音够长即成段并记 `last_speech_end_sample`（`:154-170`）。
3. 确认开口：先登记重开候选，有效语音达门限才发 `SpeechStartedEvent`（`vad_handler.py:689-712`）。
4. 说话中按 `_progressive_processing_pause`（`:934-945`，上限 2 s）吐 progressive（`:764-770`）。
5. 成段：有效语音不足或超长 → 扣留/丢弃并发 `SpeechStoppedEvent`（`:812-844`）；否则同步跑 Smart Turn（`:876`），`start_reopen_grace`（`:914-918`），`commit_boundary` 后 `yield mode="final"`（`:921-930`）。

**B. 会话结束**：`on_session_end`（`:971-991`）取消流式会话、重置迭代器与 tracker、`should_listen.set()`（`:990`）。

## 设计决策
1. **切分与端点判定分离**：Silero 只按 64 ms 静音成段，"说完了没"交给 Smart Turn：complete → 宽限 800 ms/延迟 0，incomplete → 2000 ms/600 ms（`vad_handler.py:624`）；STT/LLM 在宽限内照常算，结果不许出门；推理失败回退短宽限（`:605-611`）。
2. **两阶段重开**：一触发只登记候选（`:299-317`），有效语音达 192 ms 才确认 rev+1（`:369`；`speculative_turns.py:280-331`），咳嗽不会立刻作废终稿解码。
3. **出队前清洗**：持 `queue_out.mutex` 掏掉过期 `VADAudio`（`vad_handler.py:548-563`）并清其延迟账（`:565-568`）。
4. **重开即整段重转写**：前缀拼回 `_combined_turn_audio`（`vad_handler.py:435-438`），CPU 上每次重开多付"段长×RTF"。
5. `should_listen` 只 set 不 clear（`vad_handler.py:642-643`、`:990`、`websocket_router.py:235`）→ 默认全双工。

## 新人提示
- 三重默认：签名前滚 30 ms（`vad_handler.py:72`）/ CLI 500 ms（`vad_arguments.py:58`）/ 迭代器 0.5/300/30（`vad_iterator.py:10-13`）；CLI 路径以参数类为准。
- `unanswered_reopen_ms` help 写 "clamped to"，代码是取三者最大（抬下限；`vad_handler.py:123-127`，测试 `tests/test_smart_turn.py:101-128`）。
- Silero 钉 `:master` 不锁版本（`vad_handler.py:151-156`；测试钉死该参数 `tests/test_smart_turn.py:72-98`）。
- Smart Turn 在 VAD 线程同步推理（`vad_handler.py:876`），期间不收音。

## 附：勘误与未核实项
1. deepwiki `3.1-voice-activity-detection-vad.md` L53/L54/L85 锚已旧（`:488-511`/`:456-486`/`:343-348`→实为 `vad_handler.py:922-930`/`:764-770`/`:342-359`），`final=False` 字段不存在（实为 `mode`）；x16 页 `firered_vad_iterator.py:28-171` 亦旧（类到 L245）。
2. 深读报告与任务书的 VAD 锚（L299-317/L361-383/L605-611/L876）与源码一致；确认点 `:369`，192 ms 为 `min_speech_continuation_ms` 默认（L70）。
3. 未核实：FireRed 内部状态机（仅核对外属性 `firered_vad_iterator.py:138-147`）；DeepFilterNet 路径（`vad_handler.py:947-969`）。
