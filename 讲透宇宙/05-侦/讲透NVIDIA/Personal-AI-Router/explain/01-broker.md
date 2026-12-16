# 01 · nvpair-ui-broker：全系统的枢纽与服务拓扑

## 角色定位

`nvpair-ui-broker` 是 PAIR 后端的**唯一父进程与规范化入口**：Electron 只 spawn 它一个，它再监督其余 worker，向 UI/CLI/仪表盘/移动伴侣暴露一个 JSON-RPC 端点后面的完整后端（`services/nvpair-ui-broker/README.md:12-18`）。核心文件 `broker.go` 3600 行、120 函数/12 类，是全仓最大 Go 文件——单体枢纽在这里不是债务，而是职责边界的自然沉淀：跨 worker 的编排、转发与一致性本来就该住在一个进程里。

## 内部结构

`Broker` 结构体（`services/nvpair-ui-broker/broker.go:149`）持有全部 worker 句柄（scanner/node-info/proxy/workload-manager/errors/engine-manager/manual-nodes/settings/scheduler/cluster-manager，各配 set/get 对如 `broker.go:450-600`）。三个结构层次：

1. **spawn 层**：`services/nvpair-ui-broker/broker.go:606`（spawnScanner）（唯一必需）、`services/nvpair-ui-broker/broker.go:1982`（startOptionalWorker）（其余九个走它，缺二进制非致命降级）、`services/nvpair-ui-broker/broker.go:861`（spawnProxy）、`services/nvpair-ui-broker/broker.go:1097`（spawnEngineMgr）、`services/nvpair-ui-broker/broker.go:1211`（spawnClusterManager） 等，每个 spawn 都接线该 worker 的通知转发器。
2. **读循环与分发**：`services/nvpair-ui-broker/broker.go:2042`（Serve） 主循环 → `services/nvpair-ui-broker/broker.go:2588`（readLoop） 收帧 → `handleMessage:3105` 这个约 300 行的分发巨函数按方法名路由；反向的 `services/nvpair-ui-broker/broker.go:3405`（relayToEngine）、`services/nvpair-ui-broker/broker.go:3507`（relayToSettings）、`services/nvpair-ui-broker/broker.go:3538`（relayToManualNodes） 把父进程请求递给对应 worker。
3. **转发与经纪层**：`services/nvpair-ui-broker/broker.go:1466`（forwardEngineNotification）、`services/nvpair-ui-broker/broker.go:2375`（forwardProxyNotification）、`services/nvpair-ui-broker/broker.go:2707`（forwardClusterManagerNotification）、`services/nvpair-ui-broker/broker.go:2766`（forwardWorkloadManagerNotification） 等单向事件泵；负载经纪三步 `services/nvpair-ui-broker/broker.go:2538`（stampNodeID）（盖本节点 ID）→ `services/nvpair-ui-broker/broker.go:2866`（applyWorkloadEvent）（权威 store）→ `services/nvpair-ui-broker/broker.go:2839`（fanWorkloadToScheduler）（喂调度器）。

## 外部连接

- **向上**：父进程（Electron supervisor 或 TUI）经 stdio JSON-RPC 或 `--ipc` 的 Unix socket/命名管道；帧协议由 `services/shared/jsonrpc/jsonrpc.go`（200 行）定义。
- **向下**：十个 worker 子进程，各自的 RPC 命名空间见 README:20-33 表。
- **横向**：broker 本人不直接跨节点——远端事实经 scanner/workload-manager/errors 的 peer 服务进入再浮出为通知。

## 数据流

一次引擎开关命令的完整路径：UI invoke → `handleMessage` 识别 `engine:*` → `relayToEngine` → engine-manager 执行 → `engine:status` 通知回流 → `forwardEngineNotification` 转给订阅的父进程。一条负载事件的路径更体现枢纽价值：proxy 发 `workload:upsert` → broker 盖节点 ID、应用进 store、喂 scheduler、转发 workload-manager 广播 → 对端节点的同名链路反向收 `workloads:upsert` 推给它的 UI。重启韧性靠三层 replay：`services/nvpair-ui-broker/broker.go:1068`（rehydrateWorkloadManager） 回放最近 60s 终态帧（`services/nvpair-ui-broker/broker.go:1018`（workloadTerminalReplayWindowMs））、`services/nvpair-ui-broker/broker.go:1198`（replayActiveWorkloadsToScheduler） 回放活跃负载、`services/nvpair-ui-broker/broker.go:1915`（replayProxyStateAfterSpawn） 重建 proxy 状态——监督重启不是冷启动。陈旧治理由 `services/nvpair-ui-broker/broker.go:3000`（runStaleWorkloadSweep） 与 `services/nvpair-ui-broker/broker.go:3024`（failStaleForeignWorkloads） 定期把掉线节点的在途负载判失败。

## 设计决策

- **单 supervisor 管 proxy 全部门面**：proxy 一进程承载每引擎一个 facade，崩溃条目按进程名记、重启全体恢复，但终态失败逐引擎放行端口门（`broker_lifecycle_test.go` 274 行验证"推理关停先停 proxy 后停引擎"的顺序语义）。
- **可选性下沉到 spawn 层**：除 scanner 外全部 worker 可缺席，broker 无该能力照跑——部署形态（纯路由器/完整节点）由二进制存在性决定。
- **引擎广播握在 broker 手里**（README:35-40）：每 5s 轮询本地引擎端口注册进 `_nvpair-node` 记录，保证发现记录与本机现实一致。
- **优先级快照带代数**（`services/nvpair-ui-broker/broker.go:1807`（cachePrioritySnapshot） / `services/nvpair-ui-broker/broker.go:1829`（applyPriority） / `services/nvpair-ui-broker/broker.go:1889`（deliverPrioritySnapshot））：generation 计数防止旧序覆盖新序。

## 新人提示

改 broker 前先读 README 580 行与 `broker.go:38-43` 的两个方法常量（`engine:restore-enabled` / `engine:prepare-shutdown`——关机协议的锚点）。`handleMessage` 巨函数按命名空间分段，加新方法先找对应 relay/forward 对；测试优先写进 `services/tests/` 跨服务用例（真进程时序单模块测不出）。易错点：往 stdout 打日志会腐蚀协议（日志一律 stderr）；`startOptionalWorker` 的 clearHandle 回调要在 worker 死亡时清句柄，漏清会持有僵尸引用。图谱层 L04-L08 的五个服务层都从这里出发理解最顺。
