# 01 · 入口与 CLI 分派——`python -m livekit.agents` 怎么找到 AgentServer、怎么拉起 worker

基于 commit 18ae234a（2026-11-24）、2026-11-30 生成，行号锚均从源码现查。

## 角色定位

`__main__.py`（140 行）是 `python -m livekit.agents` 的唯一入口——包里没有 console_scripts，Go 版 `lk agent` 也是子进程调它。它只做三件事：注册 `download-files` / `start` / `console` 三个子命令、把用户脚本里的 `AgentServer` 实例找出来、转给 `cli/cli.py`（444 行）的 `_run_worker` / `_run_tcp_console`（`livekit-agents/livekit/agents/__main__.py:82-136`）。这一层零会话逻辑：找 server → 新建 loop → `server.run()` → 等退出信号 → drain，可当进程骨架照抄。

## 内部结构

`__main__.py`：`_download_files` 导入 `livekit.plugins` 命名空间下全部插件后逐个 `download_files()`；`_dispatch` 把 `console` 送 `_run_tcp_console`、`start` 送 `_run_worker(server, proto.CliArgs(...))`，`_discover_server` 复用 `cli.discover.get_import_data` 再 `import_module` + `getattr`（`livekit-agents/livekit/agents/__main__.py:58-94`）。发现规则：无 entrypoint 时依次找 main/app/agent.py；对象名按 `app` > `server` > `agent` 优先，否则取模块里第一个 `AgentServer` 实例（`livekit-agents/livekit/agents/cli/discover.py:67-76`）。

`cli/cli.py`：`_ExitCli(SystemExit)` 与 `_EXIT_ESCALATION_TIMEOUT = 3.0`（`livekit-agents/livekit/agents/cli/cli.py:32-42`）；`AgentsConsole`（`livekit-agents/livekit/agents/cli/cli.py:48-170`）是 console 模式全局单例桩：`acquire_io` 单会话独占且须与 session 同 loop，`_update_sess_io` 按模式接管 session 的 input / output；`_run_tcp_console` / `_run_worker` 两种运行形态。所有权：loop 由 `_run_worker` 新建并关闭；server 由用户脚本构造。

## 外部连接

导入：`__main__.py` 运行期只导 `.plugin.Plugin`，`AgentServer` 仅 TYPE_CHECKING；`cli/cli.py` 顶层导入 `JobExecutorType`、`loop_monitor`、`AgentSession, io`、`TranscriptSynchronizer`、`AgentServer, WorkerOptions`、`proto`、`setup_logging`（`livekit-agents/livekit/agents/cli/cli.py:10-17`）。被导入：`cli/__init__` 导出 `AgentsConsole, run_app`；`JobContext` 用 `AgentsConsole.get_instance()` 判断 console 模式（`livekit-agents/livekit/agents/job.py:269`）；`jupyter.py`、`_legacy.py` 与测试（`tests/test_worker.py:20`）直接调用 `_run_worker`。

## 数据流

A. `start [entrypoint] --dev --cli-addr …`：① `_discover_server` 的 `import_module` 执行用户脚本顶层，`AgentServer()` 此刻才构造；② `_run_worker`：url / key / secret 有值才 `server.update_options`，`--simulation` 置 `server._simulation = True`，`--cli-addr` 不配 `--dev` 抛 ValueError，再建新 loop 并挂 `loop_monitor`（`livekit-agents/livekit/agents/cli/cli.py:255-282`）；③ 等 `server.run(devmode=devmode, unregistered=False)` 结束或 `exit_fut` 先置位，非 dev 先 `server.drain()`（超时只告警）再 `aclose()`（`livekit-agents/livekit/agents/cli/cli.py:357-406`）。退出：首信号只 `call_soon_threadsafe(_trigger_exit)` + 3 秒看门狗，循环卡死则 `pthread_kill` 后抛 `_ExitCli`（`livekit-agents/livekit/agents/cli/cli.py:323-343`）。

B. `console --connect-addr host:port`：**强制 `server._job_executor_type = JobExecutorType.THREAD`**（`livekit-agents/livekit/agents/cli/cli.py:192`），把 `TcpAudioInput` / `TcpAudioOutput` 挂到 `AgentsConsole`，监听一次 `worker_started` 即 `simulate_job("console-room", fake_job=True)`，然后 `server.run(devmode=True, unregistered=True)`（`livekit-agents/livekit/agents/cli/cli.py:202-210`）——不连 LiveKit server、作业跑线程、房间是 mock。

## 设计决策

1. 退出不直接 raise：信号处理器在任意字节码边界触发，直接 raise 可能杀错 task 或到不了 `run_until_complete`（issue #5856 / #6724），所以首个信号只把退出排进 loop，3 秒未执行才升级；`_ExitCli` 必须是 `SystemExit` 子类，事件循环只重抛 SystemExit / KeyboardInterrupt（`livekit-agents/livekit/agents/cli/cli.py:36-41`）。代价：多一个 Timer 线程。
2. console 强制 THREAD 执行器：音频 I/O 对象活在主进程 loop，作业跑子进程就拿不到；默认执行器非 Windows 是 PROCESS（`livekit-agents/livekit/agents/worker.py:133-137`）。代价：作业崩溃拖垮 worker，仅限调试。
3. 发现规则"名字优先"：多个 AgentServer 靠 `app` > `server` > `agent` 消歧，变量命名决定行为。
4. dev 模式不 drain：热重载由 `lk` 重启 worker。

## 新人提示

- `cli.run_app` 已弃用（`livekit-agents/livekit/agents/cli/_legacy.py:1984-1989` 发 DeprecationWarning）；`--reload-addr` 是 `--cli-addr` 旧别名；`--simulation` 关负载限流。
- drain 默认超时 `DRAIN_TIMEOUT = 3600`（`livekit-agents/livekit/agents/worker.py:71`）；卡住搜日志 `drain timed out`。

## 附：勘误与未核实项

- 深读报告 L542 称 `__main__.py` 141 行，实为 140。
- 图谱 `imports` 边 `__main__.py -> worker.py` 实为 TYPE_CHECKING 导入；图谱缺 `_ExitCli` 节点，`calls` 缺 `_run_worker → AgentServer.run`、`simulate_job`。
- "无 console_scripts" 系 `livekit-agents/pyproject.toml` grep 核实。未核实：README 对 console 的描述；`lk` 如何拼参调本入口（Go 侧）。
