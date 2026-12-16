# 01 TransferEngine 门面与实现：双引擎壳、batch 传输 API 与错误处置

对应文件：`mooncake-transfer-engine/include/transfer_engine.h`（401 行）、`src/transfer_engine.cpp`（2005 行）、`include/transfer_engine_impl.h`（585 行；任务书所称 776 行的 `transfer_engine_impl.h` 实为 TENT 版 `tent/include/tent/runtime/transfer_engine_impl.h`，见第 04 篇）。

## 一、角色定位

`TransferEngine`（transfer_engine.h:90）是传输引擎对外的唯一门面：vLLM/SGLang 等推理框架、mooncake-store、Python/Rust 绑定都只看到这一个类。它本身几乎没有逻辑，真正的价值在于三点：①统一 API（segment 开关、内存注册、batch 提交、状态查询、通知）；②**双后端壳**——同一个类按运行时开关委托给经典实现 `TransferEngineImpl` 或新一代 `tent::TransferEngine`；③生命周期治理（移动语义、优雅停机 ShutdownToken）。

双后端的切换在构造函数里完成：`MC_USE_TENT` 或 `MC_USE_TEV1` 环境变量非零时 `use_tent_=true`，不再构造 `impl_` 而是等 init 时构造 `impl_tent_`（transfer_engine.cpp:554-562）。整个 transfer_engine.cpp 用 `#ifndef USE_TENT`（transfer_engine.cpp:38）一刀切成两半：前 405 行是纯经典转发，406 行以后是 TENT 兼容层——**一个源文件、两套实现**，这是迁移期典型的"	strangler"模式。经典路径中 transfer_engine.cpp:213-216 的 `submitTransfer` 只有一行 `impl_->submitTransfer(...)`，门面薄到极致。

## 二、内部结构

门面持有三个引擎指针（transfer_engine.h:386-396）：`impl_`（经典）、`impl_tent_`（TENT）、`tent_compat_transport_`（TENT 模式下给老调用方返回的假 Transport，所有方法返回 NotImplemented，transfer_engine.cpp:467-512）。

`TransferEngineImpl`（transfer_engine_impl.h:79）才是经典引擎本体，其成员即全图景（transfer_engine_impl.h:503-509）：`metadata_`（TransferMetadata，元数据面）、`multi_transports_`（MultiTransport，数据面选路，见第 02 篇）、`local_topology_`（本机 HCA 拓扑）、`local_memory_regions_`/`registering_memory_regions_` 两张按 uintptr_t 排序的内存区表（注册中与已注册分离，支撑 try/commit/release 三段式注册回滚，transfer_engine_impl.h:491-495）、`notifies_to_send_`（待发通知侧表）。

**init 是一份硬件能力决策树**（transfer_engine_impl.cpp:112-557）：先解析 server_name、绑定 RPC 端口（legacy 显式端口 vs 新式随机端口防冲突，:154-207），写元数据；随后按编译宏与环境变量逐级选择传输——`MC_FORCE_TCP` 直接只装 TCP（:229-244）、`MC_FORCE_SHM` 只装共享内存、Ascend 构建装 ascend 直连、`MC_CUSTOM_TOPO_JSON` 可注入自定义拓扑（:309-328）、无 HCA 时 NVLink/MUSA 构建退 GPU P2P，否则 TCP 兜底（:428-483）。auto_discover 开启时先 `local_topology_->discover()` 探测 HCA 再选（:304-331）。

## 三、外部连接

上游消费者：mooncake-store（TransferEngineFactory）、mooncake-wheel Python 绑定、`mooncake-ep`（通过 getOrCreateP2pTransport 拿 device 传输，transfer_engine.h:335-342）。下游：`MultiTransport`（数据面）、`TransferMetadata`（etcd/HTTP 元数据）、`Topology`（sysfs 探测）。TENT 模式下还要调 `buildTentConfig()` 把经典 connstring 翻译成 tent::Config（transfer_engine.cpp:662-680），protocol=tcp/efa 分别映射 forceTcp/forceFabric（:702-727）。

## 四、数据流：一次 batch 传输

1. `allocateBatchID(n)` 拿到 BatchID——它其实是 BatchDesc 指针的整型重解释（transport.h:167），零查表开销。
2. `submitTransfer(batch_id, entries)`（transfer_engine.h:188）进入 impl 内联转发（transfer_engine_impl.h:143-146）直达 MultiTransport。
3. 带 notify 的变体 `submitTransferWithNotify` 先提交传输，成功后把通知暂存 `notifies_to_send_[batch_id]`（transfer_engine_impl.h:153-178）——**通知不随提交发送，而是等批完成时从 getBatchTransferStatus 发出**，且 event-enabled 批被显式拒绝（防止事件批被 drain 掉后通知丢失）。
4. 轮询 `getTransferStatus`：先问 MultiTransport，若任务 COMPLETED 且有待发通知，会带着 `walk_tasks=true` 再调一次批状态，绕过 finished 计数器逐任务走查——注释明言这是因为 CQ worker 发布 slice 计数先于批计数，调用方可能紧接着 freeBatchID 把未发通知丢掉（transfer_engine_impl.h:311-333）。
5. `freeBatchID` 释放；若批仍忙返回 BatchCleanupDeferred，交给 MultiTransport 的延迟清理线程。

RFC #5164 事件路径：`completionFd()` 返回引擎持有的 counter 模式 eventfd（transfer_engine.h:299-316），单次提交 + `drainCompletions` 非阻塞收割终态批，免去轮询。

## 五、设计决策

- **门面/实现分离 + 双引擎**：API 稳定性靠 transfer_engine.h 冻结，引擎换代（经典→TENT）不动调用方；代价是每个方法双分支，TENT 分支要做错误码翻译 `tentToClassicError`（transfer_engine.cpp:433-465，注意 kTooManyRequests→ERR_TOO_MANY_REQUESTS 等不对等映射，兜底 ERR_CONTEXT）。
- **通知延迟发送**：submit 时只存不发的选择把"传输成功"与"通知送达"解耦，避免提交线程被对端 RPC 阻塞。
- **内存注册两阶段**：registering 与 registered 分表 + rollbackAllRegistrations，让批量注册失败可整体回滚。
- **优雅停机**：ShutdownToken 弱引用引擎指针，移动赋值时 detach 旧 token 重注册（transfer_engine.cpp:96-124），信号处理里安全地 freeEngine 而不悬垂。
- 值得批判的点：init 内 450 行编译宏矩阵可读性差，新增一种硬件要改多处；TENT 分支中 `submitScatterTransfer` 的直通（:564-589）与通用 submitTransfer 并存，行为差异（要求可取消路由）只藏在注释里。

## 六、新人提示

先读 transfer_engine.h 的注释再读实现——头文件注释质量极高（如 completionFd 的三段约束，transfer_engine.h:299-316）。排障时第一件事是确认跑的是哪个引擎：日志里出现 "installTransport is a compatibility no-op for TENT" 即 TENT 模式（transfer_engine.cpp:774-776）。`getLocalTopologyString()` 在两种引擎下返回不同 JSON（经典是优先级矩阵、TENT 是原生 nics/mems，transfer_engine.h:370-373），别拿同一解析器处理。改动 submit 相关代码时务必过一遍 event-enabled 批的约束（单次提交、禁空提交、需 counter 能力传输，multi_transport.cpp:590-613），这是最容易破坏的不变量。
