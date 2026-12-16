# 04 · 消息契约与哨兵——`PipelineMessage` 家族、bytes 哨兵与 `SESSION_END`

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查（四文件均在 `src/speech_to_speech/pipeline/`）。

## 角色定位
`messages.py` 是 stage 间「单一事实源」：pydantic 消息类 + 一个事务类 + 两个 bytes 哨兵（`messages.py:1-7`、`:394-395`）。`handler_types.py` 是 handler 泛型的最窄别名（`handler_types.py:32-45`），`queue_types.py` 再并上控制消息/哨兵得到八条队列的元素类型（`queue_types.py:22-46`），`control.py` 只定义一种控制消息 `SESSION_END`（`control.py:7-22`）。外部依赖仅 openai SDK 两类型 + pydantic（`messages.py:19-21`）。

## 内部结构
`messages.py` 按 stage 分节：基类 `PipelineMessage(BaseModel)`，`tag` 作判别（`messages.py:31-40`）；VAD→STT `VADAudio`，`mode` 取 `progressive`/`final`（`:46-58`）；STT→通知器 `PartialTranscription`/`Transcription`/`TranscriptionFailure`（`:64-91`）；LLM→处理器 `AssistantOutputPart` 判别联合与 `LLMResponseChunk`（`:97-168`），`TokenUsage` 旁路、`EndOfResponse` 带 `error`/`cleanup_only`（`:171-198`）；处理器→TTS `TTSInput`、`AudioOutput`（`:204-247`）；service→LLM `GenerateResponseRequest`（`:358-380`）；事务类 `ResponsePrefetchTransaction` 见设计决策 4。
`control.py`：`ControlKind` 仅 `SESSION_END` 一员（`control.py:7-10`）；`PipelineControlMessage` frozen dataclass：`kind` + `session_id`（`:13-19`）；常量 `SESSION_END` 与 `is_control_message`（`:22-26`）。
`queue_types.py`：`PipelineInternalItem = PipelineControlMessage | bytes`（`queue_types.py:22`）；`AudioInItem = VADIn | PipelineControlMessage`（`:25`），不含 `PIPELINE_END`；其余五条 = 业务类型 | `PipelineInternalItem`（`:28-37`），`TTSInItem`/`AudioOutItem`/`TextEventItem` 再并上 `PipelineEvent`（`:40-46`）。
所有权：消息是可变对象，`Queue.put` 只传引用；`turn_id`/`turn_revision` 自 `VADAudio`、`cancel_generation`/`response_key` 自 `LLMResponseChunk` 起逐段透传。

## 外部连接
`messages.py` 被 `src/` 34 个文件导入（含 `baseHandler.py:16`、`websocket_router.py:50`）；`scripts/benchmark_stt.py:24`、`benchmark_tts.py:22` 直接构造消息做基准，`demo/` 零引用；测试 44 文件触及，专题 `tests/test_pipeline_messages.py:5-52`（5 例）。

## 数据流
**A. 一次语音回合**
1. 输入队列收 `(chunk, rt_cfg)`（`websocket_router.py:431`）；VAD 吐 `VADAudio`，`mode` 为 `progressive`（`vad_handler.py:764-770`）或 `final`（`:922-930`）。
2. STT 吐 `Transcription`（`STT/whisper_stt_handler.py:287`）；`TranscriptionNotifier` 把 `Partial`/`Failure` 转成旁路事件（`transcription_notifier.py:43-64`）。
3. `RealtimeService` 建 `GenerateResponseRequest` 放进 `text_prompt_queue`（`service.py:727-741`）。
4. LLM 吐 `LLMResponseChunk`/`TokenUsage`/`EndOfResponse`；`LMOutputProcessor` 拆成 `TTSInput`（`lm_output_processor.py:274-290`）并转发 `EndOfResponse`（`:194-199`）。
5. TTS 收到 `EndOfResponse` 即 `yield AUDIO_RESPONSE_DONE`（`kokoro_handler.py:238-247`）；音频块经 `output_for_queue` 包成 `AudioOutput`（`baseHandler.py:89-103`）。
6. send loop 见 `_is_audio_done` → `finish_response`、`response_done`、置位 `should_listen`（`websocket_router.py:969-1020`）。

**B. 会话结束**：`_release_session` 先 `_clean_unit` 清四条队列（`websocket_router.py:214-235`），再往输入队列放带 `session_id` 的 `SESSION_END`（`:378`）；send loop 见同一 `session_id` → `session.drained.set()`（`websocket_router.py:1027-1032`），10 s 告警、180 s 隔离。

## 设计决策
1. **哨兵用裸 bytes**：值见 `messages.py:394-395`；用 bytes 是因 `Queue` 不变型、`Literal[b"END"]` 塞不进 `bytes`（`queue_types.py:20-21`）。
2. **三种停机粒度**：`SESSION_END` 只重置不停线程，`PIPELINE_END` 才 `break`（`baseHandler.py:116-128`）；`AUDIO_RESPONSE_DONE` 每回复一发，只结束回复不结束会话。
3. **取消靠字段不靠清队**：基类按 `cancel_generation` 的 `is_stale` 丢输入（`baseHandler.py:67-80`）；router 清队时保留记账项插回队首（`websocket_router.py:89-92`）。
4. **预取事务把不可逆清理延后到认领**：`ResponsePrefetchTransaction`（`messages.py:253-355`）：`claim()` 成功才跑 `cleanup`，`discard()` 触发已注册的 abort；TTS 线程对未决事务原地等（`baseHandler.py:57-66`）。

## 新人提示
- `tag` 只作判别，运行时分支全靠 `isinstance`（`transcription_notifier.py:43`）；`response_key`/`prefetch_transaction` 标 `exclude=True`，不序列化（`messages.py:160-161`）。
- `AUDIO_RESPONSE_DONE` 由 8 个 TTS handler 各自 `yield`，新后端漏掉 = router 不再开麦（`websocket_router.py:264-266`）。

## 附：勘误与未核实项
1. deepwiki `2.3-queue-based-communication.md` L72-78 类行号滞后 2–3 行（`PartialTranscription` L62-69→`messages.py:64-70`）；`8-glossary.md` L185-189 把 `PIPELINE_END`/`AUDIO_RESPONSE_DONE` 锚到 `messages.py:48`——实为 `:395`/`:394`。
2. 深读报告 §2.3（L191-L224）哨兵表与五道闸锚点与源码一致。
3. 未核实项：`events.py` 各事件类字段（仅确认 `events.py:16-20` 复用消息类归一化函数）。
