# 04 TENT：新一代传输层（ProxyManager 三段中转与声明式选路）

对应目录：`mooncake-transfer-engine/tent/`（include/tent + src + cli + config + plugins + tests）。设计文档见 arXiv 2604.00368（任务书给定引用）。经典 TE 的 776 行 `transfer_engine_impl.h` 即本目录的 `tent/include/tent/runtime/transfer_engine_impl.h`。

## 一、角色定位

TENT（Transfer Engine Next-generation Thread/Transport？仓内通称 tent）是经典传输引擎的**全面重写**，以 `MC_USE_TENT=1` 在同一个 `mooncake::TransferEngine` 门面后无缝启用（transfer_engine.cpp:554-562，另一别名 MC_USE_TEV1）。与经典版"TransferEngineImpl+MultiTransport+手写 if-else 工厂"的三层相比，TENT 的差异是结构性的：**配置驱动的声明式选路**（TransportSelector 策略 JSON）、**运行时任务级 failover**（TaskInfo 携带失败计数）、**staging 中转面**（ProxyManager，为不能直传的路径提供 bounce buffer 三段接力）、以及 QoS/准入/接收端信用等生产化子系统（admission_queue、qos_contract、receiver_credit 均为独立运行时模块）。API 面向现代用法补齐了经典版缺的 `cancelTransfer`（tent/transfer_engine.h:341）与阻塞语义清晰的 `waitTransfer`（:364-366，注释写明超时会取消排队任务、PENDING 表示引擎仍可能触碰该内存）。

## 二、内部结构

`tent::TransferEngine`（tent/include/tent/transfer_engine.h:256）仍是薄门面，本体是 `tent::TransferEngineImpl`（runtime/transfer_engine_impl.h，776 行声明 + 4235 行实现）。关键类型：`TaskInfo`（transfer_engine_impl.h:73）是任务运行时状态载体，除 batch/请求快照外带 `failover_count`、`suppress_failover`（:79-81，永久性传输结果禁止再切）与 staging 状态原子（:87-90）；`LogicalTransferRuntimePolicy`（:64-71）持有 `max_failover_attempts`（默认 3，config_lifecycle.h:128）与 `enable_auto_failover_on_poll`（默认 true，:129）。

**声明式选路**在 `transport_selector.h`：SelectionPolicy 规则可按内存类型、intent、设备白名单匹配，还能把流量钉到命名 QP 池并路由 SL/TC（:127-166 注释强调 QP setup 从 pool 取参数而非 policy）。选出的传输用 `Capabilities`（runtime/transport.h:37-45）声明 dram↔dram/gpu/file 的可达矩阵，SubBatch 携带 device_mask 下传（:47-70）——对比经典版 selectTransport 的硬编码优先级 lambda（multi_transport.cpp:1281），这是把路由知识从代码搬进配置。后端家族 19 个目录（rdma/tcp/hp_tcp/shm/nvlink/mnnvl/ub/gds/io_uring/bufio/memfabric/tpu/mlu/xpu/ascend/hylink/sunrise/mpcomm/fabric），另含 fault_proxy 测试注入传输。

**并发原语**：`BoundedMPSCQueue`（common/concurrent/bounded_mpsc_queue.h:26）是 bounded 环形数组无锁队列——Cell 带 sequence 序号做 void* 空槽协商，head/tail 各自 padding 到 64B 缓存行（:32-36）。它的 `try_push` 失败即返（:55-70）而非自旋，注释直指 issue #3637：满队列曾把唯一消费者楔死，现在 worker 会把溢出项存本地待重排。同目录还有 rw_spinlock/ticket_lock/thread_pool/thread_local_storage 四件套，构成 TENT 的并发地基。

## 三、外部连接

经典壳：mooncake::TransferEngine 的 TENT 分支做 Request→tent::Request 逐字段翻译（transfer_engine.cpp:960-989）、错误码经 tentToClassicError 映射（:433-465）、Scatter 走 `submitTransferRequiringPostSubmitCancellation` 钉死可取消直连路由（:564-589，注释明确 staged 路由会被拒绝）。控制面：ControlClient/ControlPlane（RPC 数据面独立于传输数据面）；元面：metastore 抽象（etcd/redis/http）。原生消费者：mooncake-store 直接 `getTentEngine()` 拿原生 API（transfer_engine.h:146-148）。

## 四、数据流：ProxyManager 三段中转

`ProxyManager`（runtime/proxy_manager.h:44）解决"源与目的无公共传输"的路径：每个 location 预留 staging 缓冲（默认 4MB×64 chunk，:52-54 构造默认参），三段接力以 READ 为例：

1. **Local stage**：源数据先经本地传输拷进本机 staging chunk（`submitLocalStage`，proxy_manager.cpp:252-270，target_id=LOCAL_SEGMENT_ID）；
2. **Cross stage**：本机 staging → 对端 staging，走两端的公共网络传输（`submitCrossStage`，:231-250）；
3. **Remote stage**：RPC 委托对端引擎把 staging chunk 落到最终目标（`waitRemoteStage`→`ControlClient::delegate`，:281-292）。

`transferEventLoop`（:500 起）是这段数据流的流水线状态机：StageState 枚举 PRE/CROSS/POST/INFLIGHT/INFLIGHT_REMOTE/FINISH/FAILED（:532-542），Chunk 结构体带 offset/双缓冲/前态（:544-552），最多 min(chunk_count,16) 个 chunk 在流水里同时推进，事件驱动而非整段同步等待。任务经 `submit` 按 thread_local 轮转散列进 8 个 WorkerShard 队列（:333-348；shard 定义 proxy_manager.h:141-146）。缓冲用 pin/unpin 引用计数管理（pinStageBuffer RPC + RemoteStageOperation 异步 unpin，:294-321），shutdown 时 flushPendingCleanups 逐批收割未完 staging（:40-100，超时 30s 默认可配 staging/shutdown_drain_timeout_ms）。

**failover 数据流**：任务失败且未超 max_failover_attempts 时，poll 路径触发传输重选与重提交；`progressBatch`（tent/transfer_engine.h:368-374）保证无论配置如何都允许内部 failover 推进一步——调用方循环驱动即可等终态。轮询自身有指数退避（nextPollDelay 注释：progressBatch 每次都拿 progress_mutex_，不限流的轮询会烧核并与所有提交线程互踩，transfer_engine_impl.h:55-62）。

## 五、设计决策

- **中转缓冲而非端到端语义**：ProxyManager 把异构路径问题降维成三段同构拷贝，代价是带宽减半与延迟翻倍——只对无公共传输的路径启用，直连可达时 selector 根本不会给出 staging 计划（params[1]/params[2] 空即跳过，proxy_manager.cpp:510-511）。
- **声明式策略 + 运行时热更**：config_generation 字段（transfer_engine_impl.h:66）让策略可换发不换任务；对比经典版改路由要重编译。
- **诚实的能力矩阵**：Capabilities 四布尔显式声明 dram/gpu/file 可达，选路在提交前即拒绝不可达组合，而非运行期失败。
- 批判点：双引擎长期并存（经典 2005 行 transfer_engine.cpp 一半是兼容层）意味着每个新特性要写两遍；TENT 的兼容层里 getTaskCongestionState 直接 NotImplemented（transfer_engine.cpp:1107-1121），经典监控面在 TENT 模式存在盲区。

## 六、新人提示

判断自己是否在 TENT：`TransferEngine::isUsingTent()`（transfer_engine.h:142）或日志 "protocol=tcp, forcing TENT"。读 ProxyManager 先读 transferSync（proxy_manager.cpp:847 起，同步版三段）再读 transferEventLoop（异步版），前者是后者的语义骨架。bounded_mpsc_queue 的 push 会 yield 自旋（bounded_mpsc_queue.h:46-50），热路径用 try_push；满队列是背压信号不是 bug。调试 failover 看 TaskInfo.failover_count 与 suppress_failover 的赋值点；`staging` 为 true 的任务状态要从 getStatus 读（proxy_manager.cpp:350-356），不要拿 batch 轮询去猜。改 chunk_size 默认值时记得同步评估 16 并发上限（kStageBuffers，proxy_manager.cpp:509）。
