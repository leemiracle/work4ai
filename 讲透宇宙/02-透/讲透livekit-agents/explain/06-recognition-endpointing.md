# 06 · 识别与回合端点——AudioRecognition 怎样把 VAD / STT 事件变成「用户回合结束」、等待延迟怎样算

基于 commit 18ae234a（2026-11-24）、2026-11-30 生成，行号锚均从源码现查。抽讲管道、推帧、VAD / STT 事件、EOU 判定与端点延迟；其余只点名。

## 角色定位

`AudioRecognition`（`livekit-agents/livekit/agents/voice/audio_recognition.py:294`）由 `AgentActivity` 构造，一个活动一个：收全部输入帧分发给 STT / VAD / AMD / 打断检测 / turn detector，把结果翻译成对 `hooks`（即 activity）的回调，「用户说完了」只在这里判定。端侧参照：收进一个对象，回调向上。

## 内部结构

- `_STTPipeline`（`livekit-agents/livekit/agents/voice/audio_recognition.py:188`）：跨 handoff 存活的 STT 管道（`audio_ch` 进、`event_ch` 出）；`_stt_pump`（`livekit-agents/livekit/agents/voice/audio_recognition.py:241-282`）迭代 stt_node，`APIError` 时 0.5 s 后重建流，其他异常终止。
- `_start`（`livekit-agents/livekit/agents/voice/audio_recognition.py:471-481`）：四个 `_update_*`，复用时传入上游摘下的管道 / 流。
- `_push_audio`（`livekit-agents/livekit/agents/voice/audio_recognition.py:814-840`）：一帧发五路；`stt_frame` 可给 STT 换成静音帧，VAD / AMD / 打断检测始终收原帧。
- 其余点名：`RecognitionHooks`（`on_end_of_turn` 返回 True = 已接手）、`_speaking` / `_wait_for_user_silence`、`_detach_stt` / `_detach_turn_detector`、`_aclose`、`_commit_user_turn` / `_clear_user_turn`、三个 task 函数、transcription timeout。

## 外部连接

导入 `rtc`、`inference / llm / stt / vad` 等、`inference/eot/base.py` 的 `MIN_SILENCE_DURATION_MS`、`.io`、`BaseEndpointing`、`.turn` 的 detector 类型；`AgentSession` 仅 TYPE_CHECKING。`endpointing.py` 另导 `ExpFilter`、`EndpointingOptions`。被导入：`agent_activity.py` 运行期（含 `create_endpointing`）；`voice/__init__.py` 再导出；`agent.py`（另有一处函数内导入）/ `amd/detector.py` / `beta/workflows/` 仅 TYPE_CHECKING。构造点唯一（`livekit-agents/livekit/agents/voice/agent_activity.py:1383-1396`）；`tests/` 16 个文件引用。

## 数据流

1. 帧：activity `push_audio` → `_push_audio` 五路分发，STT 首帧记 `input_started_at`。
2. VAD：SOS 记 `speech_start_time`、取消在跑的 EOU 任务；静音 ≥0.2 s 先起 turn detector `predict()`；EOS 把 `last_speaking_time` 回拨 `silence_duration + inference_duration`，置不说话，起 EOU（`livekit-agents/livekit/agents/voice/audio_recognition.py:1554-1576`）。
3. STT：FINAL 累加 transcript、回调 `on_preemptive_generation`，已停说话则起 EOU（`livekit-agents/livekit/agents/voice/audio_recognition.py:1361-1379`）；`stt` 回合模式由 STT 的 END_OF_SPEECH 收口。
4. `_run_eou_detection` 拷贝 chat_ctx 加用户消息、取消旧 `_end_of_turn_task`、按三个锚点快照起 `_bounce_eou_task`：`endpointing_delay = endpointing.min_delay`（`livekit-agents/livekit/agents/voice/audio_recognition.py:1673`；默认 0.5 / 3.0，streaming detector 0.3 / 2.5）；预测超时按无预测提交，概率低于 `unlikely_threshold` 则改等 `max_delay`（`livekit-agents/livekit/agents/voice/audio_recognition.py:1758-1764`）；`extra_sleep = delay − (now − last_speaking_time)`，等 `_closing` 或超时（`livekit-agents/livekit/agents/voice/audio_recognition.py:1891-1897`）；尚无 transcript 则返回等下个 final，否则算 metrics、调 `hooks.on_end_of_turn`，已提交则清 transcript、flush detector。
5. `_compute_end_of_turn_metrics`（`livekit-agents/livekit/agents/voice/audio_recognition.py:86-124`）：`transcription_delay` = final − last_speaking，`end_of_turn_delay` = now − last_speaking；锚缺失或倒序（issue #6093）全 None。

## 设计决策

1. 延迟从回拨锚点算，不从事件到达算（数据流 2 / 4）。收益：VAD 的 `min_silence_duration` 不叠加进延迟，`end_of_turn_delay ≈ max(endpointing_delay, VAD 静音窗 + 推理)`；代价：依赖 VAD 准确上报 `silence_duration`。
2. 回合判定是弹跳任务：新信号取消旧任务重建（`livekit-agents/livekit/agents/voice/audio_recognition.py:2041-2051`），源码 TODO 指出睡眠结束后仍可被取消。
3. turn detector 只延长等待（negative → `max_delay`），不会缩到 `min_delay` 以下。
4. `DynamicEndpointing` 只学下限：`min_delay = min(EMA, max_delay)`（`livekit-agents/livekit/agents/voice/endpointing.py:87-94`），EMA 初值与下限都是配置的 `min_delay`；只学两种停顿（`livekit-agents/livekit/agents/voice/endpointing.py:197-229`）：打断代理的即时停顿、无代理介入的句间停顿；非打断重叠跳过（用户与代理开口相差 <0.25 s 除外）。

## 新人提示

- 配 streaming turn detector 时 VAD `min_silence_duration` 须 ≥ (200+50)/1000 = 0.25 s，否则 `ValueError`（`livekit-agents/livekit/agents/voice/audio_recognition.py:948-966`）。
- 调试：日志 `eot prediction` / `user turn committed` 带 `extra`；span `user_turn` → `eou_wait` → `eou_detection`。
- `transcription_timeout` 在 VAD EOS 武装、final 即取消。

## 附：勘误与未核实项

- 图谱：缺 `_speaking` / `_wait_for_user_silence` / `_stop` 等函数节点与模块级 dataclass 节点；`→ agent_session.py` imports 边实为 TYPE_CHECKING；`hooks.*` 回调无边。
- 未核实：`voice/turn.py` 的 streaming detector `predict` 内部。
