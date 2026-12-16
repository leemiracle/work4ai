# 05 CLI 主链：workflow 子命令与 websocket PTY 桥接

## 角色定位

`src/cli/workflow.py`（1654 行）是 osmo CLI 最大的子命令模块，覆盖工作流全生命周期：模板解析与提交、restart/validate/cancel、logs/events 查询、**exec 交互终端**、端口转发、rsync 守护管理。先做一处事实纠偏：CLI 是 **Python**（`src/cli/`，argparse 体系），不是 Go——Go 组件在 runtime sidecar（见第 6 篇）；任务书的"Go CLI"标签系笔误。本文件最有含金量的是 exec 链：把本地终端的 stdin/stdout 通过 websocket 桥接到远端任务容器的 PTY，并实时同步终端尺寸——一条贯穿 CLI → router → sidecar → 用户容器的字节管道。

## 内部结构

**参数层**：`setup_parser()`（96）搭 `workflow` 子命令树；`WorkflowArgumentParser`（54）解决 argparse 的经典痛点——`--label -key=value` 里以连字符开头的标签值会被误判为选项，它在 `parse_known_args` 前把 `--label <值>` 改写成 `--label=<值>`（61-75），并在 6.4 版本迁移提示里说明 tags 已废除、改用 label（105-107）。submit 子命令的参数面（113-187）：`--set`/`--set-string` 模板变量注入（int/float 自动转型 vs 强制字符串）、`--set-env` 环境覆盖、`--pool`、`--priority`（大写化 lambda，171-178）、`--rsync` 后台上传守护、`--label` 追加式标签。

**提交流**：`_submit_workflow()`（745）先补默认 pool（747-748）；然后一次关键分叉——`_load_wf_file` 抛 FileNotFoundError 时，若参数形如 workflow ID 就改走"按 ID 重提交"通道（760-781，禁止 `--dry-run`/`--set` 组合），否则原样抛错。`submit_workflow_helper()`（801）处理模板：`is_templated` 或显式 `--dry-run` 时先发一次 `dry_run=True` 请求让服务端展开模板（807-817），拿到展开后的 spec 再 `load_local_files()`（831）把本地文件内联进 YAML、最终提交（835-836）。提交成功后若带 `--rsync`，直接拉起 rsync 守护（787-795）。

**exec 交互链**（本篇核心）：

1. `_exec_workflow()`（1370）分叉：单任务走交互式，任务组（group）禁止交互命令与 keep-alive（1372-1378）——`INTERACTIVE_COMMANDS`（50）名单硬编码 bash/sh/zsh/fish 等；
2. CLI 先 `POST api/workflow/{id}/exec/task/{task}` 拿三元组 `{router_address, cookie, key}`（1386-1387）；
3. `_run_exec_interactive()`（1286）用 cookie 头连 websocket `api/router/exec/{id}/client/{key}`（1290-1295，`ServiceClient.create_websocket` 在 `src/lib/utils/client.py:575`），先发一帧终端尺寸（1297），然后**等待第一帧下行**——那是远端 backend 已就位的信号（1300-1303）；
4. 本地终端切 raw 模式：`termios.tcgetattr` 存旧属性、`tty.setraw` 关掉本地行编辑与回显（1305-1306）；
5. `_connect_stdin_stdout()`（1232）把 stdin/stdout 各 dup 一份文件描述符、设非阻塞（1239-1246），再挂上 asyncio 事件循环（`connect_read_pipe`/`connect_write_pipe`，1249-1251）——此后终端字节与协程同调度；
6. 三个协程赛跑（1314-1319）：`port_forward.write_data`（websocket→stdout，`src/lib/utils/port_forward.py:93`）、`port_forward.read_data`（stdin→websocket，75）、`_watch_terminal_resize`；`asyncio.wait(FIRST_COMPLETED)` 后取消其余（1319-1321），finally 里恢复终端属性（1338-1339）。

**SIGWINCH 终端同步**：`_get_terminal_size()`（1257）用 `fcntl.ioctl(TIOCGWINSZ)` + struct 解包 rows/cols 包成 JSON（1259-1260）；`_watch_terminal_resize()`（1271）用 `loop.add_signal_handler(SIGWINCH, event.set)` 把窗口变化信号转成 asyncio Event（1274），每次触发发送 `RESIZE_PREFIX`（`b'\x00RESIZE:'`，51）+ 尺寸 JSON 的带内帧（1267-1268）。选 `\x00` 前缀是因为它永远不会出现在正常终端输入里——数据通道与控制通道复用同一条 websocket 而互不干扰，user sidecar 端逐字节扫描该前缀解出尺寸（`src/runtime/cmd/user/user.go:166-205`，解析后 `pty.Setsize` + 向进程发 SIGWINCH）。

**非交互与组执行**：`_run_exec_command()`（1342）对 group 的每个任务各开一条 websocket，输出逐行加 `[task_name]` 前缀（1358-1359），`asyncio.wait(ALL_COMPLETED)` 全收（1421）。keep-alive 断线重连循环 sleep 10 秒（1383-1399）。

**端口转发与 rsync**：`_port_forward()`（1426）支持端口区间解析（`parse_range_port`，672）；`_single_port_forward()`（1445）是无限重连环——断开后按指数退避等待（1450-1452）并**重新 POST portforward 请求换新 key**（1461-1463, 1489-1491），TCP/UDP 双协议分派（1467-1482）。rsync 管理四条：`_rsync_status`（1502）查守护状态、`_rsync_stop`（1553）、`_rsync_upload`（1604）。

## 外部连接

- **service API**：所有 REST 经 `ServiceClient`（`src/lib/utils/client.py`），exec/portforward 的 POST 负责在 router 登记 `RouterConnection` 并返回 key/cookie。
- **router 服务**（`src/service/router/router.py`）：成对 websocket 端点——backend 侧（140）与 client 侧（175）以 key 相认，谁先到谁等（超时 4000 关闭，164），配对成功后 `copy_data` 双向搬运（222-228）。
- **runtime sidecar**：exec 的对端是 ctrl sidecar 的 `ctrlUserExec`（`src/runtime/cmd/ctrl/ctrl.go:392`）拨号 router backend 端点，再经 unix socket 交给 user sidecar 开 PTY（第 6 篇详述）。
- **rsync 库**：`src/lib/rsync` + `--rsync` 守护与 workflow 生命周期绑定（提交即起、终止即退，help 文本 164-170）。

## 数据流

exec 一次完整往返：本地键盘 → raw stdin（非阻塞 fd）→ asyncio reader → `read_data` → websocket（router client 端点）→ router `copy_data` → backend websocket → ctrl → unix socket → user sidecar → PTY master → 容器内 shell；回程对称：shell 输出 → PTY → unix socket → ctrl → websocket → router → `write_data` → stdout。窗口拖动走旁路：SIGWINCH → asyncio Event → `\x00RESIZE:{...}` 帧 → 同一条 websocket → user sidecar 解析 → `pty.Setsize` + 进程级 SIGWINCH。终端尺寸首帧在连接建立即发（1297），后续变更增量同步——两端 tty 状态从第二帧起永远一致。

## 设计决策

1. **带内信令而非带外通道**：resize 帧复用数据 websocket（`\x00` 前缀），省一条连接与一套配对逻辑；代价是 user sidecar 必须做字节流扫描（carry 缓冲处理前缀跨帧，`user.go:172-176`）。
2. **raw 模式 + 非阻塞 dup**：不 dup 直接改 fd 会污染解释器退出后的终端状态；`TCSADRAIN` 恢复（1339）保证 drain 后再切换，避免半行输出丢失。
3. **keep-alive 重连换新 key**：断线后不复用旧会话三元组，重新 POST 拿新 key（1489-1491）——router 端 `RouterConnection` 以 key 为生命周期单位，旧连接的残留状态自然作废。
4. **模板展开放服务端**：CLI 只发变量（807-817），YAML 模板引擎在服务端跑，保证 CLI 与 UI/其他客户端展开结果一致。
5. **argparse 前置归一化**（61-75）：不改 argparse、不引新依赖，用子类在解析前重写参数表——最小侵入解决 `--label -foo=bar` 类边界。

## 新人提示

- 调试 exec 黑屏/乱序：先确认第一帧下行逻辑（1300）——若 router 迟迟等不到 backend，CLI 会挂在 recv，根因多半在 sidecar 未拨号而非 CLI；再看 cookie/key 三元组是否来自同一次 POST。
- `--label` 值以 `-` 开头必须依赖 `normalize_labels=True` 的子命令实例（114），新加子命令时别忘传。
- group exec 没有交互（1372-1376），给 group 传 bash 会直接 OSMOUserError；keep-alive 同样被禁（1377-1378）。
- 端口转发断线是常态：`_single_port_forward` 的重连环永远不退出（1449 起），Ctrl-C 是唯一出口（1492-1493）。
- 本文件 1654 行里 exec/portforward/rsync 占后半（1232-1654），前半是提交与查询——两条心智模型分开建，别混读。
