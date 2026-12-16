# 06 runtime sidecar：InputOutput 五实现与 ctrl/user/rsync 三命令

## 角色定位

`src/runtime/` 是 Go 写的**作业 Pod 运行时**（module `go.corp.nvidia.com/osmo/runtime`），三个可执行命令构成容器内常驻骨架：**ctrl**（`cmd/ctrl/ctrl.go`，1392 行，数据面总控）、**user**（`cmd/user/user.go`，499 行，用户命令执行器）、**rsync**（`cmd/rsync/rsync.go`，147 行，数据同步守护），外加 **bootstrap_step**（`cmd/bootstrap_step/`，带超时/重试/进程组清理的引导步骤器）。分工：operator 把参数写进容器 spec，sidecar 之间用 **unix socket + JSON 消息**（`pkg/messages/messages.go`）对话，与集群外用 **websocket**。数据搬运的核心抽象在 `pkg/data/input_output.go`：`InputOutput` 接口 + 五实现，把 spec 里 `task:`/`url:`/`kpi:` 前缀串解析成多态对象。

## 内部结构

**InputOutput 家族**（`pkg/data/input_output.go`）：小接口三层——`InputOutput`（35：`GetLogInfo`/`GetUrlIdentifier`，日志与权限校验共用）、`InputType`（40：`GetFolder`+`Download`）、`OutputType`（47：`UploadFolder`）。五实现：`TaskInput`（54，`task:<folder>,<url>,<regex>`，下载上游任务产物并回显目录）、`TaskOutput`（100，`task:<url>`，输出目录整树上传）、`UrlInput`（140）/`UrlOutput`（184，`url:` 前缀直连外部存储）、`KpiOutput`（222，`kpi:<url>,<path>`，单文件 KPI 上传）。工厂 `ParseInputOutput`（260）按前缀与逗号段数二分：task 三段为 Input、一段为 Output，url 两段为 Output、三段为 Input，kpi 只有 Output，未知前缀 panic 置 `INVALID_INPUT_CODE`（285-286）。各实现方法体高度同构——建目录、调 `DownloadURI`/`UploadData`（`pkg/data/data.go`）、发指标、写 osmoChan——差异只在 regex 与指标标注。`ValidateDataAuth`（291）只对 `UrlInput`（READ）与 `*UrlOutput`（WRITE）跑 `osmo data check`（300-306，三次重试，315），task/kpi 跳过（308-310）——外部 URI 才有授权问题，内部产物天然可信。

**ctrl 主程序**（`ctrl.go:1211` main）是时序编排教科书：先起 unix socket 服务（删残留 socket → listen → chmod 0777 → 带超时 Accept，1232-1254）；`connWorkflowService`（258）建 workflow service websocket 长连（断线 `dialWebsocket` 203 重拨）；三个常驻 goroutine——`putLogs`（302，聚合四路 channel 进环形缓冲）、`pingPang`（901，保活+重启编排，含 `restartExec` 1034）、`sendLogs`（858，周期批量上行）；SIGINT/SIGTERM 直接 `os.Exit(1)`（1282-1287）。主流程：`ValidateInputsOutputsAccess`（1290）→ `downloadInputs`（1305）→ 有 barrier 则 `barrier()`（1318-1319，函数 1159，组内对齐，5 分钟 ticker）→ `ExecStartRequest`（1322）→ 消息循环（1333-1364）解码 `messages.Request`：`ExecFailed`/`ExecFinished` 跳出、`MessageOut/Err/Ops` 进日志队列 → `uploadOutputs`（1369，函数 1103）→ 投递 `LogDone` 等 `logsFinished`（1380-1384）→ 停止信号收尾（1386-1389）。JWT 由 `refreshJWTToken`（126）轮换（`jwtTokenMux` 保护，61-63）。

**user 主程序**（`user.go:380`）反着长：先 `connDataSidecar`（263）连 ctrl 的 unix socket，循环等 `ExecStart`（417，收到 `CtrlFailed` 直接退）才动起来。核心 `userExec`（92）：读首帧 `{rows,cols}` 初始尺寸（104-109）、`shlex` 切命令、`pty.Start` 起伪终端——环境注入 `TERM=xterm`/`HISTFILE`/`PS1=\$ `（113-124，PS1 逼 bash 启用历史）；初始 `pty.Setsize`（137）；resize 协程逐字节扫描 `\x00RESIZE:` 前缀（跨帧 carry 拼合，166-176），解出后 `pty.Setsize`+发 SIGWINCH（198-201）；输出 `io.Copy(conn, terminal)`（208-212）。main 并行三件：rsync 守护（439-449）、用户命令（452）、checkpoint（455-457）；收尾给输出目录 OR 0444 读位（462-469），按结果发 `ExecFinished`/`ExecFailed`（471-483）。

**rsync 命令**（`rsync.go:96`）：`getModulesList`（36）保底创建恒可写 `osmo` 模块指向 `{runLocation}/workspace`（41-50），再解析 `name:path:writable` 逗号 allowlist 逐项校验去重（55-88）；`rsyncd.NewServer` 起 daemon 服务器（122），监听器套 `bwlimit.NewListener` 限额整形（135-139）。**bootstrap_step**（`main.go:130`）是"驯服任意命令"的包装器：`--install` 拷贝自身进共享工具卷（26-42）；运行支持 `OSMO_BOOTSTRAP_BEFORE/AFTER` 注入前后置命令（84-97）、每 attempt 独立 deadline（106-118）、`Setpgid` 进程组+超时 `SIGKILL(-pgid)` 收割全家（44-73）、subreaper 收孤儿（147）——`unsafeCleanupError` 表示连清理都失败、不再重试（121-124）。

## 外部连接

- **workflow service / router**：ctrl 的 websocket 上行日志与指标（`pkg/metrics`），并接受 exec/portforward 指令——`ctrlUserExec`（392）拨 router backend 端点，与 CLI 端点配对（第 5 篇）。
- **operator**：容器 spec 注入全部参数（`pkg/args`），backend worker 建 Pod 时把 inputs/outputs 原始串交给 ctrl 解析。
- **Python CLI 生态**：`ValidateDataAuth` 直接 exec `osmo data check`（301）——Go 复用 Python 授权链而非重写。
- **消息协议**：`pkg/messages/messages.go` 的 `RequestType` 常量（ExecStart 36/CtrlFailed 42/UserRsyncStatus 47）是 ctrl↔user 线格式，JSON over unix socket。
- **K8s 生命周期**：bootstrap_step 的 lease 释放（147）、ctrl 的 `SaveExitCode` defer（1232）把退出码落盘供 operator 判定。

## 数据流

作业一次完整生命：operator 起 Pod → ctrl Accept 到 user 的 unix 连接 → websocket 建立 → 每条 input 经 `ParseInputOutput`（260）多态分发，`UrlInput` 先过 `osmo data check`（315）→ `downloadInputs`（1074）逐项下载 → barrier 组内对齐（1159）→ `ExecStartRequest`（1322）→ user `pty.Start`（113）→ stdout/stderr 流回环形缓冲、周期上行 → 命令结束发 `ExecFinished`（476）→ `uploadOutputs`（1103）多态上传 → LogDone 排空日志 → 退出码落盘、Pod 终结。exec/端口转发是旁挂通道：router 配对后 ctrl 直接在 websocket ↔ unix socket 间搬字节（`ctrlUserExec` 392、`portforwardConnectTCP` 557、UDP 变体 757），不占主日志流。

## 设计决策

1. **字符串协议 + 多态解析**：inputs/outputs 在 spec 里就是 `task:a,b,c` 逗号串，`ParseInputOutput`（260）用段数区分 Input/Output——没有 schema 文件，段数即语义；代价是逗号进不了 regex 之外的路径字段。
2. **权限校验只卡外部 URI**（308-310）：task/kpi 产物集群内流转，校验只针对离开集群边界的 url:。
3. **日志背压**：osmoChan 与 metricChan 分流，`CircularBuffer`+周期 sendLogs 让日志上行与任务执行解耦，弱网丢旧不阻塞（`numDroppedMsg`，60）。
4. **PTY 一站式三职责**（113-124）：终端仿真、历史持久化、resize 信令（`\x00RESIZE:` 带内帧）全在 userExec——CLI 只需发帧无需带外协议。
5. **进程组纪律**：bootstrap_step 的 `Setpgid`+组杀（47-72）与 subreaper 防"命令退出但孙子进程还抱着 GPU"；`unsafeCleanupError` 放弃重试（121-124）。

## 新人提示

- 读 ctrl 别从 main 顺读——先看 `messages.go` 的 RequestType 常量再回 main 的 switch（1343-1364），消息类型即控制流。
- "输入没下载"排障顺序：段数解析对不对（260）→ url 类是否被 `osmo data check` 拒（315）→ barrier 是否卡住（1159，组内任一任务没到齐就全等）。
- resize 失灵先查首帧：user 先收 `{rows,cols}` 才起 PTY（104-113），CLI 没发首帧尺寸（`workflow.py:1297`）整条链哑火。
- rsync allowlist 三段式（55-88）任一段非法只 log 跳过。
- 退出码是跨语言契约：Go 侧 `SetExitCode` 落盘、Python operator 读取判定重试——新失败路径必须置码。
