# 12 · 转录同步与 IPC 消息编码——按音节配速的 TranscriptSynchronizer，与大端长度前缀的进程间消息

基于 commit 18ae234a、2026-11-30 生成、行号锚均从源码现查。主文件 `synchronizer.py`（824 行）、`ipc/channel.py`（120 行）、`ipc/proto.py`（279 行）；各段裸行号指该段标明的文件。

## 角色定位

`TranscriptSynchronizer`（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:492`）是插在 TTS 音频输出与文本输出之间的双包装器：让房间字幕按"已播出的音频"逐词放出，而非整段合成完才刷出。`ipc/channel.py` 的 `_read_message`（`livekit-agents/livekit/agents/ipc/channel.py:24`）与 `_write_message` 是主进程与 job/推理子进程间的消息编解码器，消息体定义在 `proto.py`。端侧单进程用不上 IPC，但配速思路可借鉴。

## 内部结构

**synchronizer.py**：L22 `STANDARD_SPEECH_RATE = 3.83`（音节/秒）；L26 `_SEGMENT_ACLOSE_TIMEOUT = 5.0`；L38 `_SpeakingRateData`。`_SegmentSynchronizerImpl`（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135`）一段音频配一段文本，`__init__` L138–174 起三个任务（L166–169）；`_main_task` L386–452 配速、`aclose` L466–489。`TranscriptSynchronizer`：`__init__` L500–537（L517–522 默认分词器）；`_SyncedAudioOutput` L631、`_SyncedTextOutput` L767 两个包装器。

**channel.py**：L10 `Message`、L15 `DataMessage`、`MessagesDict`（`livekit-agents/livekit/agents/ipc/channel.py:21`）；`_read_message` L24–31、`_write_message` L34–41；异步 `arecv_message`/`asend_message` L44–51、同步版 L54–59；字节原语 L62–120（bytes/string/int/bool/float/double/long；长度前缀与整型大端，float/double 用 `struct.pack` 原生序，L99–108）。

**proto.py**：13 个 `@dataclass` 消息 L13–262，含 Initialize/Ping-Pong/Shutdown 等生命周期消息、`StartJobRequest`（L86–138）、Inference 请求/响应（L170–211）；`IPC_MESSAGES` L265–279 是 ID→类表。

## 外部连接

- 构造点 `livekit-agents/livekit/agents/voice/room_io/room_io.py:180`；CLI 模式 `cli/cli.py:95` 只接音频。
- 子进程侧 `livekit-agents/livekit/agents/ipc/proc_client.py:39` 同步读首条 `InitializeRequest`；主进程侧 `job_proc_executor.py:187` 发 `StartJobRequest`、`inference_proc_executor.py:91` 发 `InferenceRequest`。测试 `tests/test_transcript_sync.py`、`tests/test_ipc.py`。

## 数据流

**一段的同步**（裸行号指 synchronizer.py）：`capture_frame`（L649）先 `barrier()` 等上次换段完成，再 `push_audio`（L682）；`capture_text`（L775）`push_text`；音频 `flush` → `end_audio_input`（L697），两端都结束时 `_reestimate_speed` 重算语速（L323–324）。`_main_task`（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:386`）每取一个词：数可见文本音节 `word_hyphens`（L415–416）、`elapsed = 现在 − 起点 − 暂停时长`（L417），按标注覆盖的文本长度（L420–431）或估算语速（L433–437）算出该补的音节 `d_hyphens`，`delay = max(0, word_hyphens − d_hyphens) / speed`（L439），前后各睡 delay/2 放出 `TimedString`（L445–449）。

**换段**：`on_playback_finished`（L713）→ `mark_playback_finished` 把 `interrupted |= audio_truncated`（L343）→ 以 `synchronized_transcript` 上报（L361–366）→ `rotate_segment()`（L607）异步新建 impl。

**一条 IPC 消息**：`asend_message` → `_write_message` 写 4 字节 MSG_ID 再 `msg.write`；对端 `_read_message` 按 `IPC_MESSAGES[msg_id]()` 实例化并 `read`。`StartJobRequest.write`（proto.py L94–113）先放 job 的 protobuf，再 6 个字符串和 8 个 `write_double` 时间戳——注释说 32 位 float 在此量级只能分辨约 128 s（`livekit-agents/livekit/agents/ipc/proto.py:104`）。

## 设计决策

1. **按音节配速，前后各睡一半**（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:439`）：词时长由音节数决定，均分到词前后；暂停时长从 `elapsed` 扣除。
2. **标注优先、估算兜底**：有词级时间就按真实进度（L420–431），否则用 `SpeakingRateDetector` 估算（L433–437）。
3. **两端都在才启用**（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:580`）：只挂一端时直通、每轮只告警一次（音频侧 L659–671，文本侧 L778–792）。
4. **换段有界等待**：`_SEGMENT_ACLOSE_TIMEOUT`（L26）超时即取消排空任务，下游卡死锁不住换段。
5. **IPC 用 dataclass + 手写编码（整型大端、浮点原生序）**（`livekit-agents/livekit/agents/ipc/channel.py:83`）：只有 job 相关载荷（Job、JobJoinTiming）走 protobuf。

## 新人提示

- `push_text`/`mark_playback_finished` 关闭后调用只告警不抛（L242–246、L335–340）；`rotate_segment` 重入只告警（L611–615）。
- 中断时上报的转录只含已转发的词（L366）；音频被截断也按中断处理（L343）。
- 配速只看剥掉标记后的可见文本（L415–416、L316）。
- `InferenceResponse` 用 `has_data` 布尔区分"空数据"与"无数据"（`livekit-agents/livekit/agents/ipc/proto.py:201`）；`write_long` 无符号、`write_int` 有符号（channel.py L83–88、L115–120）。

## 附：勘误与未核实项

- 图谱缺 `_AudioData`（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:118`）、`_TextData`（L127）、`_capture_task`（L369）、`barrier`（L621）节点；channel.py 只有 `Message`/`DataMessage` 两个类节点，`write_bytes`（`livekit-agents/livekit/agents/ipc/channel.py:62`）等函数未建节点。卡片提示字节原语在 L62–119，实际到 L120；`MessagesDict` 在 channel.py L21 而非 proto.py。未核实项：无。
- 验收更正（2026-11-30 主会话回源）：「内部结构」原写字节原语「均大端」不实——`write_float`/`write_double`（`livekit-agents/livekit/agents/ipc/channel.py:99`）用 `struct.pack` 不带字节序前缀，是原生序（x86/ARM 小端），只有长度前缀与整型大端；同机 unix socket 两端同序所以能用，已改。同节「Inference 请求/响应（L190–211）」漏了 `InferenceRequest`（proto.py L170 起），已改为 L170–211。设计决策 3 原写「只挂音频时文本直通且只告警一次（L659–671）」偏松：直通在文本侧 L778–792、告警一次在音频侧 L659–671，已改写；决策 5「手写大端编码」同步改准。
