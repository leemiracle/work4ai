# 10 · mooncake-pg：Process Group——c10d 兼容的集合通信库（非 postgres）

## ① 角色定位

先钉一个高频误读：**pg = Process Group，与 PostgreSQL 毫无关系**。mooncake-pg 是一个 c10d（PyTorch 分布式）兼容的集合通信库——实现 `::c10d::ProcessGroup` 接口，让 vLLM/SGLang 这类用 `torch.distributed` 的框架在无感切换下用 Mooncake 的传输栈做 all-reduce/broadcast/p2p。它的差异化能力有二：一是**kernel 常驻**的 P2P 通道（mooncake_worker 驻留 GPU，host 只投递任务描述），二是**弹性成员变更**（coordinator 状态机管理 view 更新与故障对账）。

模块分层自底向上：`mooncake_worker.cu`（驻留 kernel）→ `src/mooncake_pg.cpp`（C ABI 门面）→ `src/control_plane/coordinator.cpp`（中心化协调状态机）→ `torch/`（PyTorch 后端绑定）。控制面 RPC 消息经 yalantinglibs struct_pack 序列化（`include/control_plane/rpc.h`）。

## ② 内部结构

**C ABI 与版本化配置**。`include/mooncake_pg.h` 是对外的 C 接口，配置结构体 `mooncakePgCommConfig`（L88）头三个字段是前向兼容三件套：`structSize / magic / version`（L89-91），magic 常量 `MOONCAKE_PG_COMM_CONFIG_MAGIC 0x20B6DE6B`（L22），初始化宏（L115-116）强制每处构造都带尺寸与魔数。调用方传旧结构体时，实现侧用 structSize 判断它认识哪些字段——不认识就拒绝，而非读越界。GPU 集合通信后端选择也进了 C 枚举：`mooncakePgGpuCollectiveBackend`（L83-85），Legacy=0 / New=1。C++ 侧对应 `mooncake_communicator.h:119` 的 `preferred_gpu_collective_backend`（optional，未指定时 L329 默认 `GpuCollectiveBackend::Legacy`）。错误处理双轨：C 枚举与 C++ 枚举（error_types.h）人工保持同步，`mooncake_pg.cpp` 的 C 接口层经 thread-local LastError 传错误。

**coordinator——1991 行的状态机**。`src/control_plane/coordinator.cpp` 全部处于匿名 namespace（L14），54 个处理函数以自由函数 + `CentralizedCoordinatorStateMachine` 成员方法组织，无巨类内联。构造在 L57；方法族即协议族：`setFaultReconciliationWindow`（L72，故障对账窗口可调）、`handleRegisterAgent`（L78）、`requestShutdown`（L199）、`populateRegisterAgentResponse`（L213）、`handleHeartbeat`（L245）、`handleUnregisterAgent`（L258）、`handleRegisterGroup`（L286）、`handleConfirmReadyForActivation`（L332）、`handleUnregisterGroup`（L366）、`handlePublishEndpoint`（L413）、`handleProposeViewUpdate`（L465）。注意 RegisterGroup 与 ConfirmReadyForActivation 的两段式：组建通信组先登记，全体确认就绪后才激活——这是弹性语义在控制面的落点。

**torch 后端与 work_handles 六类**。`torch/include/mooncake_backend.h:18` 的 `MooncakeBackend final : public ::c10d::ProcessGroup` 是对框架暴露的主体；`mooncake_backend.cpp:197` 另有 `MooncakeBackendShim final : public ::c10d::Backend` 工厂壳。异步操作的载体在 `torch/include/work_handles.h`，恰好六个类型：`FailedRanksHint`（L22，struct）、`MooncakeWorkTracker`（L42，退役资源追踪，内嵌 `RetiredResources` L59）、`MooncakeWorkCpu : public ::c10d::Work`（L77）、`MooncakeWorkCuda : public ::c10d::Work`（L101）、`MooncakeBarrierWorkCuda : public MooncakeWorkCuda`（L127，唯一内部继承链 Barrier→Cuda）、`MooncakeP2PWork : public ::c10d::Work`（L134）。

**mooncake_worker.cu——驻留 kernel**。233 行小文件，两个 `__global__`：`enqueueTaskKernel`（L19）与 `reduceKernel`（L62，模板按 dtype 实例化）。host 侧 `launchEnqueueTaskKernel`（L154）向驻留 kernel 投递任务描述（opType/dataSize/broadcastRoot 等），`launchReduceKernel_##suffix` 宏族（L168）生成各 dtype 入口，`preloadReduceKernels`（L200）在启动时预热——L205 注释说明动机：避免首次使用时的 JIT 编译开销。跨 GPU 侧 `strong_stream.h` 的租约与 PendingRelease 配合，capture 时把 handoff 事件转成 CUDA Graph 内部依赖，让驻留 kernel 与图捕获共存。

## ③ 外部连接

- 向上：vLLM/SGLang 经 `torch/src/pg_py.cpp` 的 Python 绑定接入；`P2PDeviceWorker` 跨通信器共享，必须经 `P2PDeviceWorkerManager` 获取（p2p_proxy.h 注释禁止直接实例化）。
- 向下：`gpu_runtime.h` 的 collective v2 声明受 `MOONCAKE_PG_HAS_COLLECTIVE_V2` 门控（暂 CUDA-only）；设备 fatbin 与宿主 core 分离构建（`src/CMakeLists.txt`），以便 auditwheel 修复 wheel。
- 横向：benchmark 目录有 nccl-tests 风格 CLI（pgbench.py / p2p_regular_k_bench.py）；`common_types.h` 头注释明令禁止引入宿主专属设施，DataType 覆盖 int8..fp8e8m0fnu 全家族。

## ④ 数据流

以一次 P2P send/recv 为例：

1. Python 侧 `dist.new_group(backend="mooncake")` → MooncakeBackendShim 构造 MooncakeBackend，agent 向 coordinator `handleRegisterAgent` 注册，`handleHeartbeat` 持续续租。
2. 组建通信组：`handleRegisterGroup` 登记 view，成员各自 `handleConfirmReadyForActivation`，coordinator 全体到齐后激活；端点信息经 `handlePublishEndpoint` 交换。
3. send 调用：MooncakeP2PWork 创建并入 tracker；host 把任务描述写进设备队列，驻留的 `enqueueTaskKernel` 消费并搬运数据（P2P 通道不经 host 内存）。
4. all-reduce 走 `reduceKernel`（预热的各 dtype 实例），结果句柄在 MooncakeWorkCuda 里等 Cuda 事件。
5. 成员故障：heartbeat 超时进故障对账窗口，`handleProposeViewUpdate` 提出新 view，存活成员确认后 FailedRanksHint 把死 rank 信息带回调用方；退役 work 的资源由 `RetiredResources` 延迟回收，防止在途 kernel 访问已释放缓冲。

## ⑤ 设计决策

- **structSize+magic+version 三件套**：C ABI 最廉价的前向兼容——比逐字段版本号简单，比直接读未知结构安全。2^-64 级的碰撞概率足够当作"这不是我们的结构体"的判据。
- **自由函数 + 状态机方法，而非巨型类**：54 个 handler 平铺在匿名 namespace，状态机的可变状态集中在一处——新增协议消息只加函数，不动类布局。
- **两段式组激活（Register→Confirm→Activate）**：避免了"部分成员认为组已生效"的分裂脑；配合 view 更新提议，把弹性做成了显式协议而非超时兜底。
- **work_handles 按 CPU/Cuda/Barrier/P2P 正交分型**：而非单一大 Work 类挂 flag——c10d::Work 的查询/等待语义在各型上差异很大（P2P 有方向、Barrier 有全组语义），类型分立让错误用法编译期暴露。
- **kernel 驻留 + 任务描述投递**：小 kernel 反复启动的开销被消掉，代价是显存常驻与生命周期管理（租约+PendingRelease）；对低延迟 P2P 是正确取舍。
- **Legacy/New 集合后端枚举化**：新路径（collective v2）在枚举里可见但默认 Legacy，灰度切换不留隐藏环境变量。

## ⑥ 新人提示

1. 搜资料时 "mooncake pg" 会撞上 PostgreSQL 结果，加 `c10d` 或 `ProcessGroup` 限定词；仓内 pg 全部指 Process Group。
2. 调 C ABI 的结构体必须用初始化宏（mooncake_pg.h L115）——手写字段漏 structSize 是最常见的集成错误，且失败信息只有 magic 不匹配。
3. 改 coordinator 协议时先画状态表再动代码：L78-L465 的 handler 顺序就是协议演进史，两段式激活的中间态极易被"顺手简化"破坏。
4. work_handles 六类中 Barrier 继承 Cuda 而非 Work——想让 Barrier 支持新查询接口时记得两条继承链都要兼容。
5. 首次跑 benchmark 出现长尾延迟，先确认 `preloadReduceKernels` 是否被调用（L200）——JIT 首编的秒级开销会污染微基准。
6. collective v2 相关代码在 `MOONCAKE_PG_HAS_COLLECTIVE_V2` 宏内且 CUDA-only，跨平台改动前先确认宏定义路径。
