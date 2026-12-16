# 07 · STT：基类、过期输入过滤与流式协议——所有后端共用的轮次门控，加远程 WebSocket 后端的会话状态机

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查。精讲 `src/speech_to_speech/STT/base_stt_handler.py`（270 行）与 `src/speech_to_speech/STT/streaming_handler.py`（1085 行，抽讲协议适配与 `_run`）。

## 角色定位

`BaseSTTHandler`（`src/speech_to_speech/STT/base_stt_handler.py:16`）是所有 STT 后端的公共父类，只在 `BaseHandler.run` 的入口/出口钩子里过滤过期输入，10 个后端 handler 直接继承（含远程 `openai_compatible_handler.py`）。`StatefulStreamingSTTHandler`（`src/speech_to_speech/STT/streaming_handler.py:928`）也继承它，但音频不走输入队列：`src/speech_to_speech/s2s_pipeline.py:411` 把它挂成 VAD 的 `streaming_stt_sink`，VAD 线程直接推 PCM，队列只传 commit 时的 `VADAudio`，`process()` 阻塞等终稿。

## 内部结构

`base_stt_handler.py`：入口闸 `should_process_input`、出口闸 `should_emit_output`、`before_emit_output` 标记终稿（`src/speech_to_speech/STT/base_stt_handler.py:29-96`）；`_is_latest_turn_item`（稳定窗 / 等未决重开 / 裸判定）与 `_drop_stale_queued_inputs`（持队列锁掏过期块）（`src/speech_to_speech/STT/base_stt_handler.py:98-162`）；终稿集合 `OrderedDict` LRU。

`streaming_handler.py`：`PIPELINE_SAMPLE_RATE = 16000` 与 `OPENAI_REALTIME_BASE_URL`（仅用于判定端点是否官方，是则可回落 `OPENAI_API_KEY`）（`src/speech_to_speech/STT/streaming_handler.py:26-27`）；`StreamingSTTProtocol` 六方法、`OpenAIRealtimeProtocol`、`VLLMRealtimeProtocol`；`_StreamingSession`（`src/speech_to_speech/STT/streaming_handler.py:349-925`）里 `append_audio`/`start_turn`/`begin_commit` 只投命令，`commit` 阻塞等 `done`，`cancel_session` generation+1 并投 `_Reset`（`src/speech_to_speech/STT/streaming_handler.py:393-468`），`_run` 是唯一改状态的线程。所有权：session 由 `setup` 建、`cleanup` 关。

## 外部连接

基类调 `speculative_turns` 的 `is_latest_after_stability_window` / `is_latest`（`src/speech_to_speech/pipeline/speculative_turns.py:208`），并读外挂 `turn_latency_store`。被谁 import（`grep -rn` 限 `src/ demo/ scripts/ tests/`）：只被 `src/speech_to_speech/backend_registry.py:305` 动态加载，测试 `tests/test_streaming_stt_handler.py:23`；基类被 11 个文件 import（上述 10 个 handler + `streaming_handler.py`），测试 `tests/test_stt_stale_filter.py:13`；`demo/`、`scripts/` 无引用。

## 数据流

入口闸：`BaseHandler.run` 取到 `VADAudio` 先问 `should_process_input`（`src/speech_to_speech/baseHandler.py:135`）；`final` 模式进稳定窗，等 `max(final_revision_settle_s, processing_delay_s − 已排队时长)`（`src/speech_to_speech/STT/base_stt_handler.py:113-119`）；非最新则掏队列丢弃。出口闸：每个 output 过 `should_emit_output`（`src/speech_to_speech/baseHandler.py:147`），非最新或终稿已出的 partial 都丢。

流式一轮：① VAD 起点 → `_StartTurn`，PCM 块 → `_AppendAudio`，首块触发 `ensure_connection`。② VAD 终点 → `begin_commit`；`commit()` 以 50 ms 粒度等 `done` 并查 stop/generation/超时。③ delta → `emit_partial` 持 `_publication_lock` 校验 generation 与 `is_latest` 后直接 `queue_out.put`（`src/speech_to_speech/STT/streaming_handler.py:634-646`），不经出口闸。④ completed → 写回、`done.set()`（`src/speech_to_speech/STT/streaming_handler.py:755-765`）；`process()` 醒来再过 `is_latest` → 出口闸 → LLM。取消：VAD 收 SESSION_END 调 `sink.cancel_session()`（`src/speech_to_speech/VAD/vad_handler.py:974`）→ generation+1、关连接、投 `_Reset`。

## 设计决策

1. **门控放基类**：10 个后端 handler（加流式类）零改动共享过滤；代价是 `getattr` 鸭子类型，队列不兼容时静默返回 0。
2. **命令队列 + 单工作线程**，一条连接只许一个未决转写，后一轮命令进 `deferred_commands`（`src/speech_to_speech/STT/streaming_handler.py:811-816`），防音频污染前一轮终稿；代价是 `commit()` 靠 50 ms 轮询才能被打断。
3. **清不掉就断连**：vLLM 无 clear 事件，discard 返回 `None`（`src/speech_to_speech/STT/streaming_handler.py:200-203`）→ `close_connection()` 重连换正确性。
4. **partial 绕过出口闸**：工作线程直发，不等 `process()`。

## 新人提示

- `speculative_turns is None` 入口闸全放行（`src/speech_to_speech/STT/base_stt_handler.py:105-106`）；流式 handler 把 `final_revision_settle_s` 硬设 0.0（`src/speech_to_speech/STT/streaming_handler.py:969`），稳定窗全由 `processing_delay_s` 决定。
- `_drop_stale_queued_inputs` 直接摸 `queue_in.queue`；采样率：vLLM 须 16 kHz、官方 OpenAI 须 24 kHz。
- 改 `_run` 前先看 `retired_item_ids` 归属校验：新命令类型要决定进不进 `deferred_commands`。

## 附：勘误与未核实项

- 深读报告 §3.2 的 STT 行号与源码一致；其对 deepwiki 的勘误未复核，**未核实**。
- 深读报告称基准脚本“不装 `speculative_turns`”——未读 `scripts/benchmark_stt.py`，**未核实**。
- `tests/test_streaming_stt_handler.py` 对 `_run` 分支的覆盖程度未核实。
- 验收更正（2026-11-30，主会话回源）：原写「11 个本地后端」；`grep -rnE "class \w+\(.*BaseSTTHandler" src/` 实为 11 个直接子类文件，含 `streaming_handler.py` 的流式类，后端 handler 为 10 个，已改。
