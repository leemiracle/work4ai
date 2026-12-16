# 04 · 活动核心——AgentActivity 的启动与资源复用、speech 调度、回合回复管线与打断

基于 commit 18ae234a（2026-11-24）、2026-11-30 生成，行号锚均从源码现查。抽讲启动与资源复用、调度、回合回复管线、打断；其余只点名。

## 角色定位

`AgentActivity`（`livekit-agents/livekit/agents/voice/agent_activity.py:341`）继承 `RecognitionHooks`，由 `AgentSession._update_activity` 按 agent 新建并注入，持有该 agent 的全部运行态：STT 流、realtime session、speech 队列与调度 task、工具执行器；外壳只留模型实例与聊天历史。端侧参照：每 agent 一份的运行态与跨 agent 持久态分开放。

## 内部结构

- `start`（`livekit-agents/livekit/agents/voice/agent_activity.py:1033-1109`）：持 `_lock`，prewarm LLM / STT / TTS，一次性 `_setup_toolsets`（resume 不重跑），`_start_session(reuse_resources=)`，起 `on_enter` task。
- `_detach_reusable_resources`（`livekit-agents/livekit/agents/voice/agent_activity.py:1111-1199`）：产出 `_ReusableResources`（stt_pipeline / turn_detector_stream / rt_session）。STT pipeline 要求两端都是默认 `stt_node` 且同一 stt 对象；turn detector 要求同一实例；realtime session 要求同一模型且 chat_ctx / instructions / tools / 服务端 turn detection"可变更或相等"，摘掉监听后置空 `_rt_session` 防被关闭。
- `_start_session_impl`（`livekit-agents/livekit/agents/voice/agent_activity.py:1256-1421`）：挂 metrics / error 监听，realtime session 复用或新建，`_resume_scheduling_task` 起调度 task，服务端 turn detection 时摘掉默认 VAD，构造并启动 `AudioRecognition`。
- 退出：`drain`（on_exit → 停调度 → 摘资源）、`pause`（再 `_close_session`）、`aclose`。
- 调度：`_schedule_speech`（`livekit-agents/livekit/agents/voice/agent_activity.py:2092-2121`）按优先级推进 max-heap 并唤醒；`_scheduling_task`（`livekit-agents/livekit/agents/voice/agent_activity.py:2124-2185`）单循环弹出、授权、等生成，`min_consecutive_speech_delay` 在此强制。
- 打断：`interrupt`（`livekit-agents/livekit/agents/voice/agent_activity.py:1986-2043`）取消 preemptive、打断后台 / 当前 / 队列 speech，返回 Future。
- 回复线只点名：`say` / `_generate_reply` 建 handle + task 再入队；hooks `on_interim_transcript` / `on_final_transcript` / `on_preemptive_generation` / `on_end_of_turn`；`_user_turn_completed_impl`（`livekit-agents/livekit/agents/voice/agent_activity.py:2948`）、`_tts_task_impl`、`_pipeline_reply_task_impl`（`livekit-agents/livekit/agents/voice/agent_activity.py:3698`）。

## 外部连接

导入：`AgentSession` 仅 TYPE_CHECKING（`livekit-agents/livekit/agents/voice/agent_activity.py:124`）；`generation.perform_*`、`_ToolExecutor`、`AudioRecognition`、`create_endpointing` 运行期。被导入：`livekit-agents/livekit/agents/voice/agent_session.py:67` 运行期取 `AgentActivity, _ReusableResources`；`livekit-agents/livekit/agents/voice/agent.py:1008-1009` 调用时才导入 contextvar 以避开循环导入；`events.py` / `tool_executor.py` / `async_toolset.py` 仅 TYPE_CHECKING；`tests/` 下 17 个文件引用 `AgentActivity`（8 个文件直接 `AgentActivity(` 构造、3 个文件经 `__new__(AgentActivity)` 建子类）。

## 数据流

1. 启动：外壳 `_update_activity(new_activity="start")` → `start` → `_start_session_impl` → 调度 task 等 `_q_updated`。
2. 用户回合结束：`AudioRecognition` 调 `on_end_of_turn`（同步）→ 另起 task：等旧 task、打断后台 speech、组装 `user_message`、跑用户 `on_user_turn_completed` 钩子（抛 `StopResponse` 即放弃）；已有 preemptive 且 transcript / chat_ctx / tools / tool_choice 四项未变则复用其 handle，否则 `_generate_reply`。
3. 回复管线：拷贝 chat_ctx、注入 instructions、起 LLM task；**等 handle 被调度**后才把 user_message 写进正式 chat_ctx 并置 `thinking`；LLM 文本按 `FlushSentinel` 切段，每段串行起 TTS；首帧到达置 `speaking` 并记 `e2e_latency`（`livekit-agents/livekit/agents/voice/agent_activity.py:4007-4011`）。
4. 调度：`_schedule_speech` → 唤醒 → `_scheduling_task` 弹出 → 授权 → 等生成结束 → 第 3 步放行。
5. 打断：VAD / STT 判定用户开口 → `_interrupt_by_audio_activity` → 可打断则暂停播放并 arm false-interruption 定时器。

## 设计决策

1. 生成与播放分离：LLM / TTS 推理先跑，`_wait_for_scheduled` 卡住写历史与出声。代价是多一层 Future；收益是 preemptive / 被抢占的 speech 已有半成品可用。
2. 调度暂停时拒绝新 speech 并抛 RuntimeError（`livekit-agents/livekit/agents/voice/agent_activity.py:2097-2101`），tool 回应用 `force=True` 绕过。
3. `on_end_of_turn` 故意同步（`livekit-agents/livekit/agents/voice/agent_activity.py:2854-2855`），避免被 `AudioRecognition` 取消。
4. 资源复用条件极严：注释直言自定义 `stt_node` 可能在 detach 后仍引用旧 activity。

## 新人提示

- 源码 TODO：pause 会关 STT / LLM / TTS，仍在队列的 SpeechHandle 有问题（`livekit-agents/livekit/agents/voice/agent_activity.py:3782-3783`）。
- `push_audio` 在 AEC 预热或不可打断 speech 期间给 STT / realtime 喂静音帧，VAD 仍收真帧。
- trace span：`start_agent_activity` / `pause_agent_activity` / `on_enter` / `on_exit`。

## 附：勘误与未核实项

- 图谱 `async_toolset.py → agent_activity.py` imports 边实为 TYPE_CHECKING；缺 `ActivityClosedError` 等模块级节点。
- 未核实：`_realtime_reply_task` 内部。
- 验收更正（2026-11-30，主会话回源）：「外部连接」原写「`tests/` 下 15 个文件直接构造」不实；`grep -rl` 现算为 17 个文件引用 `AgentActivity`、8 个文件含 `AgentActivity(`、3 个文件含 `__new__(AgentActivity)`，已改。
