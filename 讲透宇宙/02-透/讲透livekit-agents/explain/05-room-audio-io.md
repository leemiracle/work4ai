# 05 · 房间音频 I/O——io.py 六个抽象、RoomIO 怎样把它们接上 LiveKit 房间

基于 commit 18ae234a（2026-11-24）、2026-11-30 生成，行号锚均从源码现查。

## 角色定位

`io.py`（845 行）定义会话与外界的纯抽象：输入是 async 迭代器，输出是 push 式 sink 链。`RoomIO`（`livekit-agents/livekit/agents/voice/room_io/room_io.py:44`）是它们在 LiveKit 房间上的默认实现，由 `AgentSession.start` 构造，再把自己塞进 `session.input / output`。端侧参照：麦克风 / 扬声器只需实现这几个抽象。

## 内部结构

- `AudioInput`（`livekit-agents/livekit/agents/voice/io.py:42`）：`label + source`；`__anext__` 有 source 就转发，否则 `NotImplementedError`。
- `AudioOutput`（`livekit-agents/livekit/agents/voice/io.py:151`）：ABC + EventEmitter（playback_finished / started / progressed）；抽象方法 `capture_frame`（可快于实时）、`flush`（一段结束）、`clear_buffer`（立即停）；`wait_for_playout` 按段计数等播完。裸 sink 会被自动包成 `_AudioSinkProxy`（`livekit-agents/livekit/agents/voice/io.py:179-186`），日后可热换底部 sink。
- `AgentInput`（`livekit-agents/livekit/agents/voice/io.py:580`）/ `AgentOutput`（`livekit-agents/livekit/agents/voice/io.py:685`）：槽位 + `_enabled` 开关，setter 先 detach 旧的、换引用、触发 `_changed()` 回调、再按开关 attach；`replace_audio_tail` 沿链找 proxy 只换底部。
- `RoomIO.start`（`livekit-agents/livekit/agents/voice/room_io/room_io.py:106-211`）：按 options 建音频输入流（采样率 / 声道 / 帧长 / 降噪 / AGC）、音频输出（音轨名默认 `roomio_audio`）、两路字幕，`sync_transcription` 时套 `TranscriptSynchronizer`；挂 room 事件、起 `_init_task`、装进 session 槽位。
- `_ParticipantAudioInputStream`（`livekit-agents/livekit/agents/voice/room_io/_input.py:354`）：基类监听 `track_subscribed / unsubscribed / unpublished`，维护当前 `rtc.AudioStream` 与 `_data_ch`；子类管 `from_track` 参数、AGC、pre-connect 缓冲。
- `_ParticipantAudioOutput`（`livekit-agents/livekit/agents/voice/room_io/_output.py:37`）：持 `rtc.AudioSource(queue_size_ms=200)`、字节流重切帧、`_audio_buf` 与 `_forward_audio` task。

## 外部连接

`io.py` 运行期只导 `rtc`、`..llm`、`..stt`、`.agent.ModelSettings`，再导出 `TimedString`（`agent.py`、`tts.py` 顶层仅 TYPE_CHECKING 取它）。`room_io.py` 导 `..io` 四抽象、`TranscriptSynchronizer`、`get_job_context`。被导入：`generation.py` / `audio_recognition.py` / `recorder_io.py` 以 `from . import io` 用抽象；`avatar/` 两实现与 `beta/translation`、`cli/tcp_console.py` 直接继承；`livekit-agents/livekit/agents/voice/agent_session.py:64` 是唯一生产构造方；顶层包再导出 `RoomIO`（`livekit-agents/livekit/agents/__init__.py:144`）；`tests/` 13 个文件用 io。

## 数据流

1. `session.start` → `RoomIO.start`：建对象、挂事件、起 `_init_task`，把流装进槽位（`livekit-agents/livekit/agents/voice/room_io/room_io.py:196-207`）。
2. `_init_task`：等房间连接 → 扫已有参与者或等 `participant_connected` → 过滤（指定 identity、跳过代发参与者、`participant_kinds`）→ `set_participant` → `_audio_output.start` 发布音轨并等订阅。
3. `track_subscribed` → `_on_track_available`：按 identity / source / sid 过滤，关旧流，`rtc.AudioStream.from_track(...)` 重采样到配置的采样率 / 声道 / 帧长（`livekit-agents/livekit/agents/voice/room_io/_input.py:422-429`）→ `_forward_task` 逐帧 AGC 后进 `_data_ch`。
4. 外壳 `_forward_audio_task` 迭代 `session.input.audio`，每帧 `AgentActivity.push_audio`（`livekit-agents/livekit/agents/voice/agent_session.py:2116-2118`）。
5. 输出：TTS 帧 → `capture_frame` 重切后进 `_audio_buf`（`livekit-agents/livekit/agents/voice/room_io/_output.py:152-155`）→ `_forward_audio` 推入 `AudioSource` → SFU；首帧触发 `playback_started`，`flush` 后 `_wait_for_playout` 在"source 排空"与"被 clear"间赛跑，发 `playback_finished` 沿链上行。

## 设计决策

1. 输入 pull、输出 push：输入侧不缓存，谁迭代谁控节奏；代价是外壳常驻一个转发 task。
2. detach 不停流：`_forward_task` 继续 read 但丢帧（`livekit-agents/livekit/agents/voice/room_io/_input.py:205-207`），订阅与解码保持，重新 attach 零延迟；代价是空转解码。
3. 订阅交给房间层：`RoomIO` 不自己订阅，`auto_subscribe=NONE` 时永远收不到帧。
4. "播完"= 本地 `AudioSource.wait_for_playout`，不是远端确认；`playback_position` 是推入时长。

## 新人提示

- `_ParticipantAudioOutput.capture_frame` 先 `await subscribed_fut`（`livekit-agents/livekit/agents/voice/room_io/_output.py:143-144`）：无人订阅时写音频会一直挂。
- `auto_gain_control` 未指定时默认开启；客户端已开增强降噪会告警再叠一层。
- 参与者断线默认 `_close_soon`、session 关闭默认删房：`close_on_disconnect=False` / `delete_room_on_close=False` 关闭。

## 附：勘误与未核实项

- 图谱 `agent.py → io.py` imports 边实为 TYPE_CHECKING；`replace_audio_tail → set_next_in_chain` 的 calls 边缺。
- 未核实：`TranscriptSynchronizer` 内部；`avatar/` 两实现细节。
