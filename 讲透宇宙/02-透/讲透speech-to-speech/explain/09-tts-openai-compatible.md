# 09 · TTS：可取消的流式合成——一次 HTTP 语音请求 = 一个自带读线程与事件循环的 HttpSpeechOperation

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查。精讲 `src/speech_to_speech/TTS/openai_compatible_handler.py`（821 行）。

## 角色定位

`OpenAICompatibleTTSHandler`（`src/speech_to_speech/TTS/openai_compatible_handler.py:363`）是 `POST /v1/audio/speech` 的客户端后端：把 `TTSInput` 文本变成 16 kHz、`blocksize` 对齐的 PCM 块，可被三路信号随时取消（会话停止、取消代际过期、轮次不再最新）。端侧要的是其取消语义：与 LLM 后端“协作式、只能在迭代推进时检查”不同，TTS 用独立读线程 + `asyncio` 任务做到了**读阻塞中也能打断**。

## 内部结构

`SpeechRequestCancelled` / `SpeechRequestError`（脱敏错误）是两种终态。`HttpSpeechOperation`（`src/speech_to_speech/TTS/openai_compatible_handler.py:54`）“恰好一次语音请求及其流式传输生命周期”：`iter_bytes`（`src/speech_to_speech/TTS/openai_compatible_handler.py:77-116`）起读线程、按 deadline 轮询结果队列、未完成即 `cancel`；`_read_stream` 在工作线程里建 `asyncio` 事件循环跑 `_read_stream_async`（httpx `AsyncClient.stream`）；`_publish` 带 25 ms 超时的背压投放；`cancel`（`src/speech_to_speech/TTS/openai_compatible_handler.py:225-238`）置位 + `call_soon_threadsafe(task.cancel)`。`_StreamingFIRResampler`（`src/speech_to_speech/TTS/openai_compatible_handler.py:248`）是有状态抗混叠重采样，`push(final=True)` 冲刷 FIR 尾。handler：`setup`（`src/speech_to_speech/TTS/openai_compatible_handler.py:366-420`）校验参数、拼 `endpoint_url`、末尾同步 `warmup()`；`process`（`src/speech_to_speech/TTS/openai_compatible_handler.py:450-593`）主流程；`_commit_first_audio`（`src/speech_to_speech/TTS/openai_compatible_handler.py:595-602`）；解码后走 `_resample_to_blocks`（`src/speech_to_speech/TTS/openai_compatible_handler.py:772-796`）。所有权：`HttpSpeechOperation` 归一次 `process` 调用，`_active_operation` 持锁登记、`finally` 清；读线程 daemon，`iter_bytes` 的 `finally` 必 `join`。

## 外部连接

import `httpx`、`numpy`、`scipy.signal.firwin/lfilter`，仓内 `RuntimeConfig`、`BaseHandler`、`CancelScope`、`ResponseFailedEvent`、`TTSInput`、`SpeculativeTurnTracker`。调 `speculative_turns.is_latest_after_reopen_grace`（`src/speech_to_speech/pipeline/speculative_turns.py:106`）与 `commit_if_latest_after_reopen_grace`、`cancel_scope.is_stale`；出队前还有基类的代际闸（`src/speech_to_speech/baseHandler.py:67-80`）。被谁 import（`grep -rn` 限 `src/ demo/ scripts/ tests/`）：仅 `src/speech_to_speech/backend_registry.py:286` 动态加载；测试 `tests/test_openai_tts_handler.py:34`。`demo/`、`scripts/` 无引用。

## 数据流

① `EndOfResponse`：轮次过期且有 `response_key` 时改 `cleanup_only`，清失败标记，`yield AUDIO_RESPONSE_DONE`（`src/speech_to_speech/TTS/openai_compatible_handler.py:451-462`）。② 文本输入先过 `is_latest_after_reopen_grace`，过期静默丢弃（`src/speech_to_speech/TTS/openai_compatible_handler.py:464-471`）；再查 `_failed_responses`。③ 定义 `cancel_check`：stop_event / 代际 stale / 轮次非最新三者任一（`src/speech_to_speech/TTS/openai_compatible_handler.py:490-501`）。④ 解析 voice 与 language → `_make_operation` → `operation.iter_bytes(cancel_check)` → 解码/重采样；每块先 `cancel_check()`，命中即 `operation.cancel()` 返回；首块音频到达才 `_commit_first_audio` 并记 TTFA，然后 `yield`（`src/speech_to_speech/TTS/openai_compatible_handler.py:550-566`）。⑤ 异常：取消只记 INFO；其他错误若非取消态则登记 `_failed_responses` 并往 `queue_out` 放 `ResponseFailedEvent`（`src/speech_to_speech/TTS/openai_compatible_handler.py:571-588`）。`on_session_end` 取消活动请求并清失败集合。

## 设计决策

1. **独立读线程 + `asyncio` 任务，取消可穿透阻塞读**：结果队列 `maxsize=2`、25 ms 轮询（`src/speech_to_speech/TTS/openai_compatible_handler.py:42-43`）消费侧每 25 ms 可检查一次取消；代价是每次请求一线程一事件循环。
2. **闸门延到首块音频**：`_commit_first_audio` 只在真正出声前调 `commit_if_latest_after_reopen_grace`，TTS 首包延迟不吃重开宽限；代价是宽限内已合成的音频被整体丢弃。
3. **失败即熔断本响应**：失败后同响应剩余输入静默丢弃到 `EndOfResponse`，避免半句报错半句出声。
4. **响应体校验**：JSON/文本（错误体）直接拒绝，pcm/wav 与 content-type 错配也拒绝（`src/speech_to_speech/TTS/openai_compatible_handler.py:189-206`）。

## 新人提示

- `stream=True` 是 vLLM 扩展，强制 `response_format='pcm'` 且 `speed=1.0`（`src/speech_to_speech/TTS/openai_compatible_handler.py:389-396`）。
- `api_key` 缺省回落环境变量 `OPENAI_API_KEY`；`setup` 末尾同步 `warmup()`，端点不通则后端建不起来。
- PCM 尾字节不成样本时只告警不失败（`src/speech_to_speech/TTS/openai_compatible_handler.py:703-706`）；末块不足 `blocksize` 会补零。

## 附：勘误与未核实项

- 任务书 §4.5 的 14 条行号线索与源码全部一致。
- 深读报告 §3.4 的行号未逐条比对，**未核实**；`tests/test_openai_tts_handler.py` 对取消路径的覆盖程度未核实。
