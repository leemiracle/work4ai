# 03 · nvexec CUDA 后端与第三方生态桥接

## 角色定位

图谱 L08（nvexec，30 文件）+L09（桥接，14 文件）：把 P2300 算法族搬到 **CUDA 流**上执行，并把 Asio/TBB/Taskflow 三大宿主运行时接进 sender 世界。这是 stdexec "GPU 也是一等执行上下文"主张的落地现场。

## 内部结构

**nvexec 总装**：`include/nvexec/stream_context.cuh:170`（`struct stream_context`）——203 行聚合头含 **22 个 include**，把 bulk/let_xxx/when_all/sync_wait/split/reduce 等全部流算法头汇成一个上下文入口；`:177` `get_scheduler(stream_priority)` 出流调度器。**公共层** `include/nvexec/stream/common.cuh`（1033 行）：`:43` `stream_priority` 枚举（low/normal/high→CUDA 流优先级映射 `:177`）、`:211` `borrow_stream` 流池借用、GPU 端 operation_state 基类。**算法样例**：`stream/bulk.cuh:42`（`_bulk_kernel` __global__ 核）/`:166`（`_multi_bulk_kernel`）；`stream/let_xxx.cuh:328`（`transform_sender_for<let_value_t>`，350 行三合一）；`stream/split.cuh:124`（`opstate_base`）/`:151`（`sh_state`）/`:176`（`cudaEventCreateWithFlags`——CUDA event 同步多播，436 行）；`stream/continues_on.cuh:40`（`_continues_on_kernel`，CPU/GPU 流间迁移）；`stream/starts_on.cuh:30`（`transform_sender_for<starts_on_t>`）；`stream/sync_wait.cuh:180`（`sync_wait_t`，CPU 阻塞等流）；`stream/reduce.cuh:138`（`reduce_t`）；`stream/launch.cuh:37`（`launch_t` 低层核派发）；`stream/repeat_n.cuh:210` 与 `stream/ensure_started.cuh:429`（各自的 `transform_sender_for` 挂钩）。**多 GPU**：`include/nvexec/multi_gpu_context.cuh:32`（`multi_gpu_stream_scheduler`，按设备数分发流）。**观测**：`include/nvexec/nvtx.cuh` push/pop range 算子供 Nsight Systems 可视化。内存侧 `include/nvexec/detail/memory.cuh:53`（`device_allocate`，448 行）提供 cuda::mr 分配器族。

**桥接**：Asio 桥核心 `include/exec/asio/completion_token.hpp:227`（`use_sender_t`，647 行）——Asio 的 completion token 机制使任意 `async_*` 操作直接返回 sender（签名推导/值类别/异常路径在 `detail::use_sender` 命名空间 `:50-225` 处理）；`exec/asio/use_sender.hpp` 是 token 实例；`as_default_on.hpp` 把它设为默认完成方式。TBB/taskflow/asio 三池全部继承 `include/exec/thread_pool_base.hpp:74` 的 CRTP 基类——适配一个新池只需实现 enqueue 与 available_parallelism（对照 `include/exec/taskflow/taskflow_thread_pool.hpp` 的薄度）。**弃用垫片钉版**：`include/execpools/asio/asio_thread_pool.hpp:23-35` 与 `include/asioexec/use_sender.hpp:25-35` 均为 `#warning`+`[[deprecated]]` 重定向，`tbbexec/` 同理——三组旧目录非活代码。

## 外部连接

上游依赖 stdexec L03/L04 协议与算法（nvexec 算法以 `.cuh` 平行实现、经 domain 定制接入派发）；横向对 CUDA 运行时（流/event/优先级）与 libcu++（`nvexec/detail/config.cuh` 的 STDEXEC_LIBCUDACXX_* 能力开关、`cuda_atomic.cuh` fence 垫片）；`include/exec/linux/io_uring_context.hpp`（1363 行，`:1353` `using io_uring_context`）与 `include/exec/windows/windows_thread_pool.hpp:42`（1035 行）构成 OS 异步两翼。测试出口 `test/nvexec/`（`common.cuh` 368 行 GPU 标志存储）。

## 数据流

`stream_context.get_scheduler() | continues_on(...)` 的工作路径：算法在 connect 期生成持流句柄的 operation_state（从 common.cuh 流池 `borrow_stream`）→ start 时把回调编成 CUDA 流上的 kernel/回调链（bulk 即 `stream/bulk.cuh:42` 按 shape 派发核）→ 跨设备/回 CPU 由 event 同步与 `continues_on.cuh` 迁移完成 → `sync_wait.cuh` 在 CPU 侧阻塞收割。多 GPU 上下文则为每设备维护独立流池，调度器把工作按设备分发。

## 设计决策

1. **流即调度器**：不发明 GPU 线程模型，直接把 cudaStream 当执行资源——CUDA 语义（流序、异步 launch）原样透传给 sender 组合子。
2. **算法平行实现而非模板特化**：每个算法独立 `.cuh`（22 头汇于 stream_context），与 CPU 版解耦，代价是双份维护、收益是 GPU 专用优化（event 同步 split、核融合 bulk）自由度。
3. **桥接走 CRTP 基类**：thread_pool_base 把 schedule/bulk/forward_progress 统一实现，新池适配成本压到两个方法。
4. **迁移期兼容层显式告警**：垫片头编译期 `#warning`，逼用户切新路径（execpools→exec::tbb 等）。

## 新人提示

GPU 入门抄 `examples/nvexec/bulk.cu`（56 行）；性能分析先包 NVTX（`nvtx.cuh`）再开 Nsight Systems；Asio 集成看 `exec/asio/use_sender.hpp` 用例而非直接啃 647 行 token 实现。读 stream_context 别按 22 个 include 顺序——先 common.cuh 的流池/优先级，再回看具体算法头。
