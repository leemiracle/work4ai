# 03 · app-server-broker.mjs：单 owner 守护进程与跨会话复用

## 角色定位

Codex app-server 是有状态的重进程——一个 Claude 会话一个实例会拖垮机器，也会让 Codex 的会话线程碎片化。`app-server-broker.mjs`（252 行）解决"多会话共享一个 Codex 后端"：它是单 owner 的 JSON-RPC 复用守护，多个 companion 客户端 socket 进来，一个 app-server 连接出去。配套 `lib/broker-lifecycle.mjs`（209 行）管它的生老病死，`lib/broker-endpoint.mjs`（41 行）管它听在哪。

## 内部结构

broker 主体（L48-247 的 main）解析 `--endpoint/--cwd/--pid-file` 后连接 Codex app-server（**连接参数显式禁用 broker 防递归**），`net.createServer` 接客户端。调度核心是两个槽位变量：`activeRequestSocket`/`activeStreamSocket`（L69-70）——记录当前独占后端的请求方与流式方；socket 断开时清槽（L75-79）。

忙闲路由（L163-180）：目标槽位被其他 socket 占用时，默认回 JSON-RPC 错误 `BROKER_BUSY_RPC_CODE "Shared Codex broker is busy."`（L174-177）。**唯一例外白名单**：`isInterruptRequest`（L37 判 `turn/interrupt`）且流式方占用、请求方空闲时放行（L170-171）——用户随时能打断长任务，不能因 broker 占线而失灵。`turn/completed` 通知到达时释放流式槽（L90-96）。

三个卫星模块：`broker-endpoint.mjs` 的 `createBrokerEndpoint`（L10）win32 生成 `pipe:\\.\pipe\<清洗名>`、其余 `unix:<dir>/broker.sock`；`parseBrokerEndpoint`（L19）反向强校验。`broker-lifecycle.mjs` 的 `createBrokerSessionDir`（L15-16）用 `mkdtempSync(os.tmpdir(), "cxc-")` 建会话目录；`spawnBrokerProcess`（L59-61）spawn `node app-server-broker.mjs serve --endpoint ... --pid-file ...`；pid 文件 broker.pid（L134）支撑已存活检测（L122-125 读 existing）。

## 外部连接

上游客户端：companion 主脚本与 task-worker 经 `lib/app-server.mjs` 连入。生命周期挂钩：broker/shutdown 请求（L160-163）回 result 后自杀退出。app-server-broker.mjs:12 的 `STREAMING_METHODS = new Set(["turn/start","review/start","thread/compact/start"])` 判定哪些方法占流式槽。

## 数据流

companion 启动任务 → broker-lifecycle 查 pid 文件：活着就复用端点，死了 spawn 新 broker → 客户端 connect 端点 → initialize（L150 带 userAgent "codex-companion-broker"）→ 业务请求按忙闲规则路由：空闲直达 appClient.request，忙则 BUSY 错误或 interrupt 放行 → 流式通知从后端广播回占用 socket → turn/completed 清槽 → broker/shutdown 请求（L160-163）回包后自杀并清理 pid 与 socket 文件。

## 设计决策

**单 owner 而非池化**：Codex 会话线程本就该收敛到一个上下文，池化反而分裂状态。**interrupt 优先于互斥**：互斥是性能考量，可打断是可用性底线，白名单显式打破互斥（L171 条件精确到"stream 占用且无 request 占用"）。**pid 文件 + 端点文件双记录**（broker.pid L134）比纯 pid 判活多了端点复用，避免孤儿 socket。**mkdtemp 会话目录**：每次 broker 生命周期一个临时目录，天然无残留。

## 新人提示

测试入口在 tests/broker-endpoint.test.mjs（22 行小而精）。调 broker 问题先看会话目录里 pid 文件与日志。busy 错误码（BROKER_BUSY_RPC_CODE）是客户端重试策略的依据，改码值要全链路 grep。Windows 命名管道名经 sanitizePipeName 清洗非法字符，路径分隔符会被替换——别在管道名里塞语义。
