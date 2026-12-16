# 03 · 会话外壳——AgentSession 持有什么、start 时发生什么、怎样把每轮活动交给 AgentActivity

基于 commit 18ae234a（2026-11-24）、2026-11-30 生成，行号锚均从源码现查。抽讲构造与选项、`say` / `generate_reply` 入口、事件、与 `AgentActivity` 的交接；其余只点名。

## 角色定位

`AgentSession`（`livekit-agents/livekit/agents/voice/agent_session.py:393`）继承 `rtc.EventEmitter[EventTypes]`，是 entrypoint 里 `AgentSession(...)` + `await session.start(agent, room=ctx.room)` 的那个对象。它不跑任何一轮：模型实例、聊天历史、I/O 槽位、选项、trace span 归它，每轮识别 / 回复 / 打断委托 `AgentActivity`。端侧参照：外壳与活动分离，handoff 时历史与 I/O 不动。

## 内部结构

- `AgentSessionOptions`（`livekit-agents/livekit/agents/voice/agent_session.py:324-338`）：`turn_handling`（endpointing / interruption / preemptive_generation / turn_detection / user_turn_limit）、`stt_context_options`、`endpointing_overrides`、`max_tool_steps`、`user_away_timeout`、`transcription_timeout`、`recording_options`。
- 构造签名（`livekit-agents/livekit/agents/voice/agent_session.py:411-456`）：`stt / vad / llm / tts / turn_handling / tools / max_tool_steps=3 / user_away_timeout=15.0 / conn_options / loop` 全 keyword-only；12 个旧参数（`min_endpointing_delay` 等）`@deprecate_params` 标记 v2.0 移除，`_migrate_turn_handling` 折回 `turn_handling` 再 resolve 成完整 dict。
- 模型解析（`livekit-agents/livekit/agents/voice/agent_session.py:640-658`）：字符串走 `inference.*.from_model_string`；vad 未给默认 `inference.VAD(model="silero")`，传 `None` 才关；`DuplexModel` 进门包成 `DuplexRealtimeAdapter`。
- 状态槽：`_agent` / `_activity` / `_next_activity`（`livekit-agents/livekit/agents/voice/agent_session.py:721-723`）、`_user_state`、`_agent_state`、`_chat_ctx`、`_input` / `_output`、`_closing_task`。
- 其余只点名：`update_options`、`commit_user_turn`、`update_agent`、`interrupt`、`wait_for_idle`、`_aclose_locked` / `_teardown_activity`、状态更新两函数。

## 外部连接

导入 `get_job_context`、`io / room_io`、`Agent`、`AgentActivity`（`livekit-agents/livekit/agents/voice/agent_session.py:64-67`）、`.events`、`.turn` 的 resolve 函数。被导入：`voice/__init__.py` 运行期再导出；`agent_activity.py` 仅 TYPE_CHECKING 导入，实例经构造注入。反向：`AgentActivity` 读写外壳约 40 个私有成员（`_update_agent_state` 14 处、`_conversation_item_added` 12 处）。

## 数据流

A. `start(agent, room=...)`：① 持 `_lock`，已 `_started` 直接返回；解析 `record`，争 primary 身份，开 `agent_session` span。② console 模式由 `AgentsConsole.acquire_io` 接管 I/O；否则建 `RoomIO` 并 `await start`（`livekit-agents/livekit/agents/voice/agent_session.py:1091-1093`）。③ 有 job_ctx：按需包 `RecorderIO`，注册一次性 shutdown 回调（`livekit-agents/livekit/agents/voice/agent_session.py:1150-1154`）。④ `gather` 若干 task，首个 `AgentActivity` 在此创建并 start（`livekit-agents/livekit/agents/voice/agent_session.py:1168`）；随后起 `_forward_audio_task`。

B. 交接 `_update_activity(agent, previous_activity="close", new_activity="start")`：`start` 时**新建** `AgentActivity(agent, self)` 放进 `_next_activity`（`livekit-agents/livekit/agents/voice/agent_session.py:1938`），`resume` 复用 `agent._activity`；旧活动 `close`（drain 取回可复用资源 → aclose）或 `pause`；往 `_chat_ctx` 插 `AgentHandoff`；再 `start` / `resume`（`livekit-agents/livekit/agents/voice/agent_session.py:2028-2037`）。入口：`start` 首次、`update_agent`、`AgentTask.__await_impl`。

C. 入口与回流：`say` / `generate_reply` 按 `_activity.scheduling_paused` 选当前活动或 `_next_activity`，转发 `activity.say` / `_generate_reply`。音频：`_forward_audio_task` 迭代 `input.audio`，每帧 `push_audio`（`livekit-agents/livekit/agents/voice/agent_session.py:2116-2118`）。事件：外壳发 `user_state_changed` / `agent_state_changed` / `close`，`speech_created` / `function_tools_executed` / `error` 由 activity 直接 `session.emit`。

## 设计决策

1. 外壳与活动互不运行期导入；代价是 activity 深度依赖外壳私有字段。
2. `_next_activity` 中转槽：pause 期间新 speech 落到下一个活动，handoff 窗口不丢话；代价是 `say` 多一次判断。
3. 一个 agent 不能挂两个 activity，否则抛 RuntimeError（`livekit-agents/livekit/agents/voice/agent_session.py:1932-1936`）。
4. 关闭路径单一：`shutdown` / `aclose` / job shutdown 回调都走 `_close_soon`（`livekit-agents/livekit/agents/voice/agent_session.py:1302-1303`）。

## 新人提示

- `metrics_collected` 已弃用，用 `session_usage_updated`（`livekit-agents/livekit/agents/voice/agent_session.py:787-792`）。
- `start` 第二次调用静默返回；无 activity 时 `say` 抛 RuntimeError。

## 附：勘误与未核实项

- 图谱未建 `AgentSessionOptions` 节点，`AgentSession` → `AgentActivity` 的 calls 边缺。
- 未核实：`SessionHost` / `RunResult` 生命周期。
