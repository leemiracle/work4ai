# 02 · 作业生命周期——JobContext / JobProcess / JobRequest 各住在哪个进程、shutdown 到底等什么

基于 commit 18ae234a（2026-11-24）、2026-11-30 生成，行号锚均从源码现查。

## 角色定位

`job.py`（1148 行）定义作业的三层句柄：`JobRequest`（worker 主进程里回答"接不接"）、`RunningJobInfo`（派单时间线，`livekit-agents/livekit/agents/job.py:154-177`）、`JobContext`（job 进程 / 线程内 entrypoint 的唯一入口，`livekit-agents/livekit/agents/job.py:213`）。entrypoint 签名 `(ctx: JobContext)`，栈深处用 `get_job_context` 经 contextvar 取回。由 `ipc/job_proc_lazy_main.py` 构造驱动，被 `worker.py`、`agent_session.py`、`room_io.py` 使用。端侧参照：会话全部句柄收拢在一个对象里由框架管生命周期。

## 内部结构

模块级：`get_job_context` 两个 `@overload`（`required=True` 返回 `JobContext`，`False` 返回 `| None`）+ 实现，别名 `get_current_job_context`，`current_simulation` 无 job 上下文时返回 None（`livekit-agents/livekit/agents/job.py:96-129`）；`JobExecutorType`（PROCESS / THREAD）、`AutoSubscribe`、`JobAcceptArguments`（`livekit-agents/livekit/agents/job.py:133-150`）。

`JobContext`：私有构造接收 `proc / info / room / on_connect / on_shutdown / inference_executor`；内部钩子 `_on_setup`（装日志字段过滤器）、早期日志缓冲、`_on_session_end`、`_on_cleanup`；对外只读属性 `proc / job / room / agent / primary_session`、cached `api`、`simulation_context()`、`add_shutdown_callback`、幂等 `connect()`、三个房间操作、`init_recording`。`shutdown()` 只有一行，转发给注入的 `on_shutdown`（`livekit-agents/livekit/agents/job.py:908-909`）。

`JobProcess`（`livekit-agents/livekit/agents/job.py:1051-1083`）不是子进程句柄，只是 executor_type / `userdata` / user_arguments / http_proxy 的载体。`JobRequest`（`livekit-agents/livekit/agents/job.py:1086-1142`）的 `reject` / `accept` 只调注入的两个闭包。

**谁在哪个进程构造**：`JobRequest` 在 worker 主进程 `_answer_availability`（`livekit-agents/livekit/agents/worker.py:1519`）；`JobProcess` 在 job 进程 / 线程内 `_JobProc.initialize`（`livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:233-240`）；`JobContext` 同在 job 进程 / 线程内 `_start_job`（`livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:360-367`）。

## 外部连接

导入 `livekit.api / rtc`、protocol、`.observability.Tagger`、`.telemetry`；`AgentSession / SessionHost / SimulationContext` 仅 TYPE_CHECKING；`.cli.AgentsConsole` 函数内延迟导入。被导入：`AgentSession.start` 注册 shutdown 回调（`livekit-agents/livekit/agents/voice/agent_session.py:1151`）；`RoomIO` 关房并触发 shutdown；`testing.py` 直构假 ctx。

## 数据流

1. worker 主进程收到 availability：不可用直接回绝；否则预占槽位、构造 `JobRequest` 交给用户 `request_fnc`。
2. `req.accept(...)` → `_on_accept`：回 availability、等 SFU 派单最多 `ASSIGNMENT_TIMEOUT = 7.5` s（`livekit-agents/livekit/agents/worker.py:1492`）→ 组 `RunningJobInfo` → `proc_pool.launch_job`。
3. job 进程收到 `StartJobRequest` → `_start_job`：fake job 用 mock room，建 `JobContext`；`_run_job_task` 把它塞进 contextvar，起 entrypoint task。
4. entrypoint 内 `ctx.connect()`：`room.connect(url, token)` 后上报 join timing、应用 auto_subscribe。
5. 结束：`ctx.shutdown()` → `on_shutdown` 置 `_shutdown_fut(user_initiated=True)`（`livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:350-356`）；room 断线与崩溃走同一 future。`_shutdown_job`（`livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:498-601`）顺序：等 entrypoint ≤15 s → `AgentSession._aclose_impl(JOB_SHUTDOWN)` ≤60 s → 用户 `on_session_end` → 发 `ShuttingDown` / `Exiting` → `room.disconnect` → 并发跑 shutdown 回调。

## 设计决策

1. `shutdown()` 只置位不等待：等待、超时、清理全在进程侧 `_shutdown_job`，三条触发路径收敛到一个 future；代价是没有 `wait_for_shutdown`，用户只能注册回调。
2. 进程句柄"去句柄化"：`JobProcess` 持 `mp.current_process()` 而非 `Process` 对象（`livekit-agents/livekit/agents/job.py:1060`），THREAD 执行器下没有子进程；跨 job 复用靠 `userdata`。
3. `RunningJobInfo` 双时钟：unix 秒给展示，单调钟算时长，端侧做派单延迟统计可照此。

## 新人提示

- `JobContext.__init__` 标注 "private ctor"，别自己 new；单测用 `testing.py` 的假构造。
- entrypoint 返回但既没 `connect` 也没 `shutdown` 会告警（`livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:455-462`）。
- `wait_for_participant` 会隐式 `connect()`。

## 附：勘误与未核实项

- 任务卡点名的 `wait_for_shutdown`：整个 `livekit-agents/livekit/agents/` 与 `tests/` 均无此符号（grep 零命中）。
- 深读报告 L443 称 `job.py` "1,149 行"，实为 1148。
- `_JobShutdownInfo`（`livekit-agents/livekit/agents/job.py:1146-1148`）零引用，实际用的是 `ipc/job_proc_lazy_main.py` 里同构的 `_ShutdownInfo`。
- 图谱缺 `JobAcceptArguments` / `JobExecutorType` / `AutoSubscribe` / `_JobShutdownInfo` 类节点、`get_job_context` 函数节点。
- 未核实：`worker.py` reload 路径。
