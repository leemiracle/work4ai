# 07 · 语音句柄与打断——一轮发言即一个 Future 三元组，自适应打断是其上的可撤销门

基于 commit 18ae234a、2026-11-30 生成、行号锚均从源码现查。主文件 `speech_handle.py`（429 行）与 `interruption.py`（1098 行）；各段裸行号指该段标明的文件。

## 角色定位

`SpeechHandle`（`livekit-agents/livekit/agents/voice/speech_handle.py:33`）是一轮助手发言的唯一句柄，`AgentActivity.say()` 每次 `create()` 一个（L88）。它不持有音频，调用方只做 `await handle`/`interrupt()`。`interruption.py` 是第二种打断判定源：助手说话期间把重叠语音切窗送 LiveKit 推理服务裁决"抢话/附和"，`AdaptiveInterruptionDetector`（`livekit-agents/livekit/agents/inference/interruption.py:268`）由 `agent_activity.py:L5464` 决定是否创建，裁决仍落到 `interrupt(source="audio_activity")`。句柄状态机是骨架，判定器可拔插。

## 内部结构

**speech_handle.py**：L16 `INTERRUPTION_TIMEOUT=5.0`；L20 `InputDetails` 只有 `modality`；L41 `__init__` 建三个 Future。状态即三个 `done()`：`scheduled`（L121）/`interrupted`（L125）/`done`（L180）；`allow_interruptions` setter（L132–151）；`_hold/_release_interruptions`（L153–174）计数式暂停。`interrupt(force, source)`（`livekit-agents/livekit/agents/voice/speech_handle.py:201`）：已打断/已结束直接返回，非 force 且不允许抛 `RuntimeError`（L222），否则 `_cancel()`（L284–304）——置 `_interrupt_fut` + 5 s 定时器兜底。`wait_for_playout()`（L229–255）；`wait_if_not_interrupted`（L274–282）让 Future 与打断赛跑。

**interruption.py**：常量（`livekit-agents/livekit/agents/inference/interruption.py:51`）16 kHz、最短打断 50 ms、最大窗 3 s、间隔 0.1 s、前缀 1 s、推理超时 0.7 s、`max_retry=0`；L73 `InterruptionOptions`；L125 `OverlappingSpeechEvent`——`agent_ended=True` 时 `is_interruption` 恒 False（L141–146）。`InterruptionStreamBase`（L421）的 `_forward_data`（`livekit-agents/livekit/agents/inference/interruption.py:572`）只在助手说话时累积音频，每攒 0.1 s 把整个缓冲送推理（L651–653）。`InterruptionWebSocketStream`（L769）发时间戳头 + PCM（L821–828），收 `session.created`（无阈值抛 500，L875–884）与 `bargein_detected`；`_estimate_probability`（`livekit-agents/livekit/agents/inference/interruption.py:1080`）取第 2 高帧分数作报告值。

## 外部连接

- `speech_handle.py` 被 `voice/` 下 9 个模块与 `beta/` 工具引用；`interrupt()` 调用点全在 `agent_activity.py`：`interrupt()`（`livekit-agents/livekit/agents/voice/agent_activity.py:1986`）、轮次提交（L3020）、`_schedule_speech` 替换语音时 `interrupt(force=True)`（L2092）。
- `interruption.py` 被 `inference/__init__.py:15`、`voice/events.py:13`、`voice/audio_recognition.py:23` 引用。

## 数据流

**正常发言**：`create()` 入 `_speech_q` → `_mark_scheduled()`（`livekit-agents/livekit/agents/voice/speech_handle.py:419`）→ 播完 `_mark_done` 置 `_done_fut` → 回调；`await handle` = `shield(_done_fut)`（L255）。

**VAD 打断**（裸行号指 speech_handle.py）：`interrupt(source="audio_activity")`（`agent_activity.py:L2577`）→ `_cancel()` 置标志、挂 5 s 定时器（L300）→ 等 chunk 的协程在 `wait_if_not_interrupted` 退出（L279–282）；超时则强杀（L291–298）。

**自适应打断**：`_resolve_interruption_detection()`（`livekit-agents/livekit/agents/voice/agent_activity.py:5464`）在无 STT/无 VAD/轮次模式/生产未显式开时返回 None → 助手开口后关 VAD 打断（`agent_activity.py:L5376`）→ 用户插话每 0.1 s 全窗送推理 → `bargein_detected` → `OverlappingSpeechEvent(is_interruption=True)` → 走 VAD 打断路径；不可恢复错误则 `_fallback_to_vad_interruption()`（`livekit-agents/livekit/agents/voice/agent_activity.py:5395`）重开 VAD 打断。

## 设计决策

1. **打断 = 置标志 + 5 s 定时兜底，不直接杀任务**：打断后仍能把已说部分与工具结果记进 `chat_items`；端侧可简化为 cancel，但保留"已说内容进历史"。
2. **错误不进 Future**：`_mark_done`（`speech_handle.py:L352`）把错误存 `_error`，`_done_fut` 永远 `set_result(None)`——多数句柄从不被 await，异常入 Future 会在 GC 时刷 "never retrieved"；代价是忘调 `exception()` 就吞错。
3. **打断暂停用计数不用布尔**（`livekit-agents/livekit/agents/voice/speech_handle.py:154`）：并行工具的子对话用户轮次不能打断它们共同依附的发言。
4. **自适应判定权在服务端，客户端只切片记账**：阈值皆无则 500（`interruption.py:L875`）；端侧该移植的是窗口切法与回退策略，不是阈值。

## 新人提示

- **阻塞工具里 `await speech_handle` 直接抛错**（`livekit-agents/livekit/agents/voice/speech_handle.py:248`）：句柄等工具、工具等句柄。
- "打断后还有一句照播"多半是 `allow_interruptions=False` 的排队语音——`AgentActivity.interrupt()` 吞 `RuntimeError`（`agent_activity.py:L2019`–`L2027`）。
- 自适应打断生产默认关（`agent_activity.py:L5507`）；日志 `"adaptive interruption disabled due to unrecoverable error"`（`agent_activity.py:L5419`）说明已回退。

## 附：勘误与未核实项

- 图谱 `SpeechHandle.allow_interruptions` 区间 [132, 151] 只含 setter，getter 在 `livekit-agents/livekit/agents/voice/speech_handle.py:129`；本篇按源码。图谱未建 `create`/`wait_if_not_interrupted` 节点，`interruption.py` 无 calls 边。未核实项：无。
