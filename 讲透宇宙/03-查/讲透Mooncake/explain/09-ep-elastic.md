# 09 · mooncake-ep：弹性专家并行的双血统与双设备线

## ① 角色定位

mooncake-ep 是 DeepSeek DeepEP 的**移植+扩展**：把 DeepEP 的弹性 MoE 通信（dispatch/combine）搬进 Mooncake 的设备抽象层，再补上 DeepEP 没有的东西——跨厂商设备线（MUSA/MACA/XPU）与 Python 集成面。它解决的问题是 disaggregated prefill 场景里"参战 rank 数随时变"的 All-to-All：expert 分布在变、token 路由在变、甚至有节点临门掉线（active_ranks 容错），kernel 必须在运行时适配拓扑。

仓内有两条设备线并行：`include/elastic/` 的 CUDA 系移植线（源头 DeepEP）与 `src/xpu/` 的 Intel XPU/SYCL 原创线（KVCache.AI 2026 原生实现，非移植）。两线共用同一个 Python API 面——`src/ep_py.cpp` 里 EpBuffer/EpEventHandle 是条件编译 typedef，XPU 与 CUDA 对外一个名字。

## ② 内部结构

**elastic 移植线**。血统在文件头写得很诚实：`mooncake_ep_elastic_dispatch_official.cuh` 第 1 行注释 "Ported from DeepEP official elastic source."。核心文件族按功能切：dispatch（token 发出）/combine（结果收回）/layout（工作区布局）/math（计数与边界）/ptx（Hopper warpgroup 特性，依赖 sm_90，register alloc/dealloc 与 mbarrier）/transport（传输后端）。拓扑模型显式区分两域：`mooncake_ep_elastic_buffer.h:25-26` 的 `num_rdma_ranks`（RDMA scaleout 域）与 `num_nvlink_ranks`（NVLink scaleup 域）——单域版走 `*_dispatch_official.cuh`，双域同时驱动的走 `hybrid_*_official.cuh`。

**transport 适配器——本仓最关键的一处原创**。`mooncake_ep_elastic_transport.cuh:24` 注释说明了它的身份："Mooncake Device API adapter for DeepEP's NCCL GIN usage"。DeepEP 原版 kernel 里嵌着 NCCL GIN（GPU-Initiated NIC）调用；Mooncake 把它抽象成 `struct IbgdaOps`（L39）——基于 IBGDA（InfiniBand GDA，GPU 直接发 RDMA）的设备端操作集。而同一文件 L331 起还有一个"NCCL implementation of the same compile-time kernel surface"：`device::NcclGinHandle gin`（L353）、`is_gin_peer`（L377）、`lsaPeerPointer`（L385）。也就是说 kernel 主体对传输层零感知，编译期选 IbgdaOps 或 NcclOps——**NCCL GIN→IbgdaOps 是适配器模式而非 fork**，DeepEP 上游更新时 kernel 逻辑可以低成本跟。

**JIT 全家桶**。第二处移植血统：`include/jit/jit_cache.hpp:6` "Ported from nccl-extensions: nccl_ep/device/jit/jit_cache.hpp"（SPDX 头 Apache-2.0，NVIDIA 2026）。运行时编译体系的核心契约是 `jit_runtime.hpp:7` 的注释："This engine is kernel agnostic -- JitKernelVariant is the only contract"。`JitKernelVariant`（L33）描述一个可 JIT 的 kernel 形态，其中 `bool cooperative = true`（L48）——**mooncake-ep 全部 kernel 走 cooperative launch**，因为 kernel 内要用 `cg::this_grid().sync()`（L45-46 注释）做全网格同步。缓存双钥制（L54-58）：进程内 key 用 FNV-1a 参数折叠（快路径免哈希源文本），磁盘 key 由完整源文本派生（跨进程复用编译产物）。`launch_jit_kernel_cached`（L83）是消费入口。

**XPU 原创线**。`src/xpu/` 十五个文件覆盖 buffer/elastic_buffer/kernels/ipc/rdma/proxy 全栈，SYCL+Level Zero 写就。NIC 选择是这条线的亮点：`xpu_rdma.cpp` 先查 `MC_EP_XPU_NIC` 环境变量（L146），否则走自动发现——经 `sycl::get_native<sycl::backend::ext_oneapi_level_zero>`（L149）拿到 Level Zero 设备句柄，`zeDevicePciGetPropertiesExt`（L151-152）取 PCI BDF，再从 sysfs 找设备路径（L160，找不到即报 "no sysfs entry for the GPU"），与"Intel display controllers 全表"（L116）做距离匹配选出最近 NIC（`nearestNics`，L93-95 注释定义语义），最后 L178 的注释钉版分配规则：距同一组 NIC 等近的 GPU 按 PCI 序轮流取用，避免都挤同一张网卡。

**active_ranks 容错**。`mooncake_ep_api.cuh` 的 C 风格设备 API 把容错做成了原语：`dispatch/combine` 都吃 `int32_t* active_ranks` 掩码指针（L10/L22），配套 `update_mask_buffer`（L35，rank 上/下线时改掩码）、`query_mask_buffer`（L37，kernel 内查询对端是否存活）、`barrier`（L39，活跃集内栅栏）。buffer 侧 `mooncake_ep_elastic_buffer.h` 的 dispatch/combine 入口带 `const std::vector<int>& active_ranks_mask` 重载（L155/L163），把 host 侧掩码传进设备。

## ③ 外部连接

- 向下：CUDA 线依赖 CUDA runtime + IBGDAverbs；XPU 线依赖 Intel DPC++ 编译（-fsycl）与 Level Zero；JIT 体系依赖运行时 nvcc。
- 向上：`src/ep_py.cpp` 暴露 Python；Python 侧 `mooncake_ep_buffer.py`（经典 Buffer）与 `mooncake_elastic_buffer.py`（ElasticBuffer）双路径并存支撑渐进迁移，transport 三态 auto/ibgda/nccl 映射整数 code 走集合通信协商。
- 横向：AOT 设备列表 `MOONCAKE_EP_XPU_AOT_DEVICES`（bmg/pvc）可配，其余 JIT（`src/CMakeLists.txt`）；`mooncake_ep_device.h` 条件覆盖 `__CUDACC__/__MCC__/MACA` 三分支。

## ④ 数据流

一次弹性 dispatch→combine 循环：

1. host 侧把 token 的 expert 路由计数与 active_ranks 掩码写入工作区，`ElasticBuffer::dispatch` 启动 JIT kernel。
2. dispatch kernel 内：`query_mask_buffer` 查对端存活；NVLink 域内 token 直写对端缓冲（scaleup），RDMA 域经 `IbgdaOps`（或 NcclOps）GPU 直接发起 IBGDA 写（scaleout）；计数通过 channel 链表（`channel_linked_list_ptr`，elastic_buffer.h L138）传播。
3. combine kernel 反向收回各专家输出，在活跃集内 `cg::this_grid().sync()` 做全网格同步后聚合。
4. 全程 cooperative launch——grid 级同步是弹性语义（等待所有 rank 的 token 到齐）的硬件表达。
5. 掉线场景：host 调 `update_mask_buffer` 改掩码，下一次 dispatch/combine 自动跳过死 rank，`barrier` 原语保证新活跃集达成一致后才开始。

## ⑤ 设计决策

- **适配器替代 fork**：DeepEP 的 NCCL GIN 调用被抽成编译期 kernel surface（IbgdaOps/NcclOps 同构），这是"跟随上游演进"与"接入自家 IBGDA 栈"的两全——直接改 DeepEP 源码会在每次上游更新时重付移植成本。
- **cooperative launch 全覆盖**：代价是 kernel 不能超发（cooperative 对 occupancy 有硬约束），收益是 grid sync 原生可用——弹性 MoE 的屏障语义没法用原子轮询廉价模拟。
- **双钥 JIT 缓存**：进程内 FNV-1a 折叠键把"查缓存"做到纳秒级，磁盘键绑源文本保证改 kernel 必然重编——两个正确性/性能矛盾被键的分层化解。
- **sysfs 选 NIC 而非厂商 API**：Level Zero 没有拓扑 API，sysfs 的 PCI 距离是通用真源；轮流分配规则（xpu_rdma.cpp L178）是对"最近 NIC"贪心的公平性补丁。
- **容错进 device API 而非 host 层**：掩码查询在 kernel 内完成，掉线 rank 的 token 在发起点就被短路——比 host 层重调度低一个数量级的延迟。
- **XPU 线原创而非移植**：SYCL 的执行模型与 CUDA warp 编程差异太大，硬移植 PTX 系代码（elastic_ptx.cuh 依赖 sm_90）不可行；平行实现换取各自惯用法的可维护性。

## ⑥ 新人提示

1. 分清两条线的文件命名：`include/elastic/*` 是 CUDA 移植线，`src/xpu/*` 是 XPU 原创线；`mooncake_ep_epX_buffer` 的 XPU 版与 CUDA 版 API 同名不同实现，grep 时注意路径。
2. 改 transport 行为先读 `elastic_transport.cuh` L39-L331 两个结构体的方法对齐表——任何新操作必须双实现，否则另一条编译路径静默缺符号。
3. JIT 失败先查 cooperative 约束：occupancy 不满足时 cudaLaunchCooperativeKernel 直接报错，把 grid 尺寸调小通常比改 kernel 快。
4. `mooncake_elastic_buffer.py` 的 `_NUM_MAX_*` 类常量镜像 DeepEP 工作区假设，单缓冲复用于全部弹性形状是内存效率关键——改形状前确认缓冲上限。
5. XPU 测试目标（xpu_ep_hybrid_test 等）EXCLUDE_FROM_ALL，需显式指定构建；AOT 设备不在默认列表里，新硬件要配 `MOONCAKE_EP_XPU_AOT_DEVICES`。
6. 甄别提醒：仓内注释自述 "Ported from DeepEP" 的文件改动要回看上游是否已修——移植线修 bug 不回上游会累积分叉债。
