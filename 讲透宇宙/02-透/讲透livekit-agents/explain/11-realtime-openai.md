# 11 · OpenAI Realtime 协议引擎（抽讲）——建连/重连、轮次判定开关、URL 组装与会话事件

基于 commit 18ae234a、2026-11-30 生成、行号锚均从源码现查。主文件 `realtime.py`（379 行，抽象层）、`_realtime/openai.py`（2511 行，协议引擎）；裸行号指该段标明的文件。只展开四条线：建连/重连、轮次判定开关、`process_base_url`、会话事件；其余方法仅点名。

## 角色定位

`realtime.py` 定义 Realtime 抽象：`RealtimeModel`（`livekit-agents/livekit/agents/llm/realtime.py:114`）的抽象方法只有 `session()` 与 `aclose`；`RealtimeSession`（`livekit-agents/livekit/agents/llm/realtime.py:210`）是事件发射器加一组抽象方法。`_realtime/openai.py` 是 OpenAI Realtime API 的协议引擎，插件与托管版 `inference/realtime/openai.py:50` 都只是转出口。它代表"服务端 VAD + 服务端 STT"路线，与本地 STT 路线的分岔点是 `turn_detection` 开关。

## 内部结构

**realtime.py**：L44 `GenerationCreatedEvent`；L63 `RealtimeCapabilities`（`turn_detection` L66、`can_disable_turn_detection` L76）；L99 `RealtimeError`；L163 `EventTypes` 九种；L179 `InputTranscriptionCompleted`；L200 `RealtimeSessionReconnectedEvent`。

**openai.py**：L126–129 常量；L293 `_FATAL_ERROR_CODES`；`_is_fatal_error`（`livekit-agents/livekit/agents/llm/_realtime/openai.py:304`）；`_server_turn_taking_enabled` L327–331；`RealtimeModel` L349、`session()` L834–837；`process_base_url` L844–891；`RealtimeSession`（`livekit-agents/livekit/agents/llm/_realtime/openai.py:894`）：`__init__` L908–964、`_main_task` L985–1104（内嵌 `_reconnect` L989–1057）、`_create_ws_conn` L1106–1127、`_run_ws` L1149–1341、`_handle_error` L2452–2497。`update_chat_ctx` 等方法不展开。

## 外部连接

- 建会话点 `livekit-agents/livekit/agents/voice/agent_activity.py:1303`：开关 = `not self._rt_turn_detection_enabled and caps.can_disable_turn_detection`。
- `session_reconnected` 消费者 `inference/realtime/openai.py:215`、`llm/duplex_adapter.py:344`。测试 `tests/test_config.py:8`。

## 数据流

**建连**（裸行号指 openai.py）：`__init__` 起 `_main_task` 并入队 `session.update`（L932–933）→ `_create_ws_conn`（`livekit-agents/livekit/agents/llm/_realtime/openai.py:1106`）：`process_base_url` 拼 ws URL 加 Bearer 头 → `ws_connect` 套 `conn_options.timeout` → `_run_ws` 起收/发两任务。

**重连**：收任务遇非主动 CLOSE 抛 `APIConnectionError`（L1194–1196）→ `_main_task` 退避（L1071–1090）→ `_reconnect()` 重放：session.update、tools、清每轮输入状态（L1007）、用本地 chat_ctx 重建远端镜像（L1008–1016）、未决 `generate_reply` 全部失败，最后发 `session_reconnected`（L1057）。`max_session_duration`（默认 20 分钟，L1304–1309）到点也走这条循环。

**轮次判定开关**：模型层 `turn_detection=_server_turn_taking_enabled(resolved)`（L508）= 非 None 且 `create_response` 不是 False；`can_disable_turn_detection = not is_given(turn_detection)`（L509）；`session(turn_detection_disabled=True)` 把本会话 opts 的 `turn_detection` 置 None（L914–917）；半关（只关 `create_response`）只告警（L338–346）。

**会话事件**：`speech_started/stopped` → `input_speech_started/stopped`（L1923–1937）；`input_audio_transcription.completed` → `InputTranscriptionCompleted`；`response.created` → `generation_created`；`error` → `_handle_error`：致命码（L293–301）直接 raise（L2492–2496），其余发 `recoverable=True`。

## 设计决策

1. **致命错误白名单而非重试到底**（`livekit-agents/livekit/agents/llm/_realtime/openai.py:293`）：这些码下重连只会死循环。
2. **重连 = 全量重放**（`livekit-agents/livekit/agents/llm/_realtime/openai.py:1015`）：远端镜像换成新 `RemoteChatContext`、用本地 chat_ctx 重建，发送失败回滚旧镜像（L1040）。
3. **轮次判定权按会话不按模型**（`livekit-agents/livekit/agents/llm/_realtime/openai.py:919`）：capabilities 是 per-session 副本。
4. **URL 组装集中一处**（`livekit-agents/livekit/agents/llm/_realtime/openai.py:844`）：第三方兼容端点只需改 `base_url`。

## 新人提示

- `process_base_url` 只替换首个 `http`（`livekit-agents/livekit/agents/llm/_realtime/openai.py:851`）；非 Azure 时路径为空、`/v1`、`/openai`、`/openai/v1` 补 `/realtime`（`:867-868`），其他路径原样保留。
- 重连后服务端 item_id 全变，`_reset_input_turn_state()`（L970–982）必须先于重放。
- 重连时 `generate_reply` 的 Future 一律失败（L1047–1052）。

## 附：勘误与未核实项

- 图谱缺 realtime.py 的 `GenerationCreatedEvent`（L44）/`RealtimeError`（L99）节点，openai.py 的 `_is_fatal_error`（L304）、`_server_turn_taking_enabled`（L327）、`_handle_input_audio_buffer_speech_started`（`livekit-agents/livekit/agents/llm/_realtime/openai.py:1923`）节点。未核实项：无。
- 验收更正（2026-11-30 主会话回源）：「新人提示」第一条原写「路径为空、/v1、/openai 时补 /realtime」，漏了非 Azure 分支里的 `/openai/v1`（`livekit-agents/livekit/agents/llm/_realtime/openai.py:867`），已补。
