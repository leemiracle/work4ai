# 02 MultiTransport：多传输选路矩阵、拓扑感知与批管理

对应文件：`mooncake-transfer-engine/src/multi_transport.cpp`（1476 行）+ `include/multi_transport.h`（217 行）。

## 一、角色定位

`MultiTransport`（multi_transport.h:44）是经典传输引擎的**数据面调度中枢**：向上承接 TransferEngineImpl 转来的 batch，向下管理全部已安装传输后端并决定每个请求走哪条路。它不搬任何字节——搬字节是 Transport 子类的事——它管三件大事：**传输工厂与选路**、**批（BatchDesc）生命周期**、**事件完成队列与延迟清理**。图谱节点摘要称它"按 buffer 位置与协议从已安装传输中选路（selectTransport），统一批管理/事件完成队列（eventfd+MPSC 链表）/延迟释放清理线程"，与其实现完全对应。

## 二、内部结构：传输头矩阵

构造函数极简，只初始化 MPSC 完成队列 stub 和 counter 模式 eventfd（multi_transport.cpp:98-111，注意注释"Counter mode, not EFD_SEMAPHORE. Drain reads the sum once"）。真正的 meat 在 `installTransport`（multi_transport.cpp:1045-1217）：一个按协议名 new 对应类的巨型工厂——rdma/rdma_twosided/ub/barex/tcp/nvmeof/nccl/ascend/nvlink_intra/hip/hylink/maca/musa/nvlink/cxl/shm/ubshmem/flagcx/efa/cxi/sunrise_link 共 **22 个协议名**（其中 "ascend" 在 USE_ASCEND_DIRECT 与 USE_ASCEND_HETEROGENEOUS 两种编译形态下分别映射 AscendDirectTransport 与 HeterogeneousRdmaTransport，:1094-1103）；加上 device 层的 P2P/IBGDA-RDMA/NCCL 三个（不走本工厂），经典 TE 合计约 25 个传输头。每条分支受编译宏保护，未编译的协议返回 nullptr 并报 "please rebuild Mooncake"（:1170-1173）。两个互斥约束硬编码在工厂里：rdma 与 rdma_twosided 不得共存（:1056-1062）、NCCL host 传输必须是唯一传输（:1047-1054）。barex 还有一段按设备名（soe/solar）过滤 EIC 网卡并写 ACCL_USE_NICS 环境变量的特例（:1176-1209）。

选路核心 `selectTransport`（multi_transport.cpp:1251-1371）：从元数据取目标 segment 的 `protocol` 字符串，直接查 `transport_map_`。复杂情形有二：①**多协议段**（protocol 含逗号，如 "rdma,hip"）：逐 buffer 判断 `target_offset` 落在哪个区间（CXL buffer 用 offset+cxl_base_addr 定位，其余用绝对地址，:1305-1313），再按固定优先级挑——hylink 5 > hip/maca/musa/shm 4 > cxl 3 > rdma 2 > tcp 1，且每级可被 `MC_DISABLE_*` 环境变量清零（:1281-1294）；GPU IPC 类协议（hip/musa/shm）跨节点不可达时自动跳过（`isLocalIpcReachableTarget`，:1301-1317），从而"同段内节点内走 hip、跨节点走 rdma"无需运维干预。②**rdma_twosided 伪装**：双边传输对外仍发布 "rdma" 协议名，选路时若装的是 twosided 则改道（:1360-1364）。批内还有选路复用优化：同 target_id 且非混合协议时直接复用上次的 Transport*，但 metacache 关闭或混合段必须逐条解析（selectTransports，:1219-1249）。

**拓扑感知与多 NIC 聚合**不在本文件而在上游：TransferEngineImpl::init 的 auto-discover 调 `local_topology_->discover()` 枚举 HCA 并构建优先级矩阵（transfer_engine_impl.cpp:304-331），RDMA 传输再按矩阵把 slice 撒到多 NIC 上并行；`TransferRequest.nic_hint`（transport.h:88）允许调用方建议初始 RNIC。故障切换同样是两层：slice 级重试由各传输用 Slice 内的 retry_cnt/max_retry_cnt 自理（transport.h:233-234），批级"传输未装/不支持"在选路时即被 NotSupportedTransport 拒绝。

## 三、外部连接

上承 TransferEngineImpl（friend class，multi_transport.h:45）；下接全部 Transport 子类与 TransferMetadata（查 SegmentDesc）。它还产出 BatchCompletion 快照供 drainCompletions 消费，并把 metrics 挂到 TransferEngineMetrics（recordTaskStart/recordTaskEnd，multi_transport.cpp:476-527）。

## 四、数据流：submitTransfer 全程

`submitTransfer`（multi_transport.cpp:572-691）：①容量检查（task_list 超出 batch_size 拒绝）；②event-enabled 批的一次性提交约束检查（:590-598）；③selectTransports 逐条选路；④按 `task_group_id` 把相邻同组请求合成一个 TransferTask（:624-653，支持 grouped scatter 的传输才启用）；⑤**按 Transport* 分桶**成 `submit_tasks` map，逐传输调 `submitTransferTask`（:663-676），未 seal 的任务补 seal——seal 位协议保证提交线程与 CQ 线程对完成计数的修改序（详见第 03 篇）；⑥event 批先置 pending 闩为 N+1 再提交，防 submit 内部提前完成导致闩提前归零（:655-661）。

状态侧 `getTransferStatus`（:769-839）：委托任务所属传输轮询（NVLink 异步传输靠这个调用推进 cudaStreamQuery，:796-814），叠加 slice 超时检测——`globalConfig().slice_timeout` 秒内 slice 的 ts 未推进则判 TIMEOUT（:780-794）。批释放 `freeBatchID`（:166-199）：忙批 suppressCompletion 后挂入 deferred_cleanup_batches_，懒启动 `deferredCleanupLoop` 线程每 100ms 重试（kCleanupInterval，:429；:443-457），永久错误直接丢弃防止无限轮询。

## 五、设计决策

- **协议名即路由键**：segment 的 protocol 字符串是元数据里的全局事实，选路因此无本地状态、可缓存可复用；代价是混合段路由完全依赖 buffer 注册的正确性。
- **指针即 BatchID + 完成队列无锁化**：BatchID 直接是 BatchDesc 指针（省一次哈希）；完成事件走侵入式链表 MPSC（multi_transport.h:198-213），CQ 多生产者 push、单消费者 pop，eventfd 只做唤醒计数——这让 drainCompletions 与 CQ 线程零锁竞争。
- **优雅降级链**：GPU IPC 不可达自动降 rdma、rdma 缺席找 twosided、HCA 全无降 TCP——选路的每一级都有 fallback，部署容错强；但链条隐式，排查"为什么走了 TCP"要一路看编译宏+拓扑+环境变量。
- 批判点：installTransport 的 170 行 if-else 工厂没有注册机制，22 个协议名散在字符串比较里，与 tent 版 TransportSelector 的声明式 policy JSON（tent/…/transport_selector.h:17-46）形成代差——这正是 TENT 重写的动机之一。

## 六、新人提示

调试选路先开 `globalConfig().trace`：selectTransport 在混合段会打 "route: target_id=… chosen=…" 日志（:1340-1345）。读析构函数（:113-147）能学到关闭顺序的讲究：先 join 传输（停 CQ 线程）再清完成队列，且 close eventfd 前必须先 write 计数唤醒可能阻塞的 poll（:136-145，注释明言 close() 不可靠）。改 slice_timeout 语义时记得它只在轮询路径生效——纯事件批不轮询，超时得靠应用层 deadline（transfer_engine.h:308-309 的提示）。数传输头时以工厂协议名为准（22），目录数（22 个实现子目录）与图谱摘要口径（20）都数不出唯一真值，引用时注明口径。
