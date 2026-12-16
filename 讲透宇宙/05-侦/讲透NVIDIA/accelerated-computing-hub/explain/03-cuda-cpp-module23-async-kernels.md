# 03 · cuda-cpp 模块二/三：异步流与手写内核的进阶阶梯

## 角色定位

`tutorials/cuda-cpp/notebooks/02.*`（4 章）与 `03.*`（6 章）是课程的性能层：模块二把「CPU 等 GPU」的默认同步语义拆开（Asynchrony→Streams→Pinned Memory），模块三从 Thrust 算法下探到手写 `__global__` 内核（Kernels→Atomics→Synchronization→Shared Memory→Cooperative Algorithms）。两模块共用一个教学装置：**CUB<200800 兼容垫片**——CTK 12.8 之前官方没有 `cub::DeviceTransform`，课程手搓一份，垫片逐章演化本身就是异步教学的活教材。

## 内部结构

**模块二的三级跳**（辅助头均为 ach.h）：

- 02.02 Asynchrony：ach.h:70-87 的 `compute(cell_id, mdspan)` 把五点差分从 heat::simulate 里抽出来单点化；ach.h:89-94 的 `init` 改返回 `thrust::device_vector`。垫片在 ach.h:135-168：`#if CUB_VERSION >= 200800` 走官方 `<cub/device/device_transform.cuh>`（ach.h:136），否则 ach.h:138-156 向 thrust 注入 `universal_host_pinned_vector` 别名（手造 pinned allocator，ach.h:151-154，注释「Should be part of CTK 12.8」），ach.h:160-168 手搓 `cub::DeviceTransform::Transform`——内部调 `cub::DeviceFor::Bulk(num_items, lambda)` **不带 stream**。配套 nvtx3.hpp 以版本化命名空间 nvtx3::v1 支持多版本共存（ach.h:32 include）；compute-io-overlap.cpp:9 与 :48 两处 TODO 标记计算/IO 重叠的改造点。
- 02.03 Streams：02.03-Streams/Sources/ach.h:157-165 同一个 shim 进化为 Bulk **透传 stream**（第三个实参）——从这一章起所有示例在指定流上排队。本版无 nvtx3 include（差异对照点）。
- 02.04 Pinned Memory：02.04-Pinned-Memory/Sources/ach.h:36-54 把兼容层**置顶**到文件头部，ach.h:131-140 内置 stream 化 `simulate`（make_counting_iterator+DeviceTransform 把 compute 提交到指定流）——学员拿 `universal_host_pinned_vector` 替换普通 host_vector，直接体验页锁定内存对异步拷贝的解锁。

**模块三的内核阶梯**（辅助头换 .cuh 后缀）：

- 03.02 Kernels：03.02-Kernels/Sources/ach.h:59-63 定义 `temperature_grid_f/d` 两个 mdspan 别名；ach.h:84-91 手写 `__global__ grid_kernel`（grid-stride loop：thread_index 起步、number_of_threads 步进）；ach.h:93-99 的启动器 `simulate` 用 block_size=1024+`cuda::ceil_div`（ach.h:33 自带实现）求网格尺寸后在指定 stream 上 `<<<>>>` 启动；ach.h:101-102 的 `store` 是空实现占位。头文件依旧内嵌 main（ach.h:109-147）：1024×5000 网格、cudaPeekAtLastError 校验（ach.h:133-136）；ach.h:116-120 那段先分配再释放两个 device_vector 的「Trying to silence symmetry check error」是 CUDA symmetry check 的规避 trick。failed-block-kernel.cpp 演示单块线程硬上限 1024（超出时内核静默不执行、须查 last error）。
- 03.03 Atomics：03.03-Atomics/Sources/ach.cuh:113-121 增加直方图专用 store（写 `/tmp/hist_*.bin`）；ach.cuh:129 的 main 以 1024×4096 温度场跑直方图：每 100 写盘轮先清零直方图、cudaEvent 计时（ach.cuh:155-161 附近）、1200 步模拟；ach.cuh:167-169 用 `thrust::reduce` 校验桶和==格点数——**数据竞争会让校验直接报错，天然的 race 检测器**。练习入口 atomic.cpp:9 用 `cuda::std::atomic_ref<int>` 包装计数、histogram.cpp:12 的 TODO 明言「fix data race by using atomic_ref」。
- 03.04 Synchronization：ach.cuh:136 起 `d_block_histograms`（每块 10 桶独立区间）+ subspan 按 blockIdx 切片实现块内私有化，再归并——从原子竞争转向结构化隔离。
- 03.05 Shared Memory：simple-shmem.cpp:5 的 `__shared__ int shared[4]` 最小演示、shmem.cpp:21 的 `__syncthreads()` 屏障；ach.cuh:86-99 复用 grid_kernel 骨架。
- 03.06 Cooperative Algorithms：maxwell.h:16-22 的 `host_state`（dx/dy/dt+hx/hy/ez/dz 场分量）是 2D FDTD 电磁仿真载体，cooperative.cpp 演示协作组；block-sum.cpp 做块内归约。

## 外部连接

上游：CUB/Thrust（DeviceFor::Bulk、universal_host_pinned_vector 的真身都在 CTK 12.8+ 的 CCCL）、nvtx3、cuda::std::mdspan/span。下游：ach.h:151-154 的 pinned vector 垫片被 03 系全量继承；这套路演直接被 resources/blogs/modern_cuda_cpp_blogpost/code_steps/5-6 步（页锁定+stream）工程化复刻。

## 数据流

模块二把热模拟拆成 store（host 落盘）/compute（device 单点）/init（device 初始化）三函数+stream 参数贯穿；模块三数据流变为 device 常驻——main 里 d_prev/d_next swap 迭代（03.02/Sources/ach.h:137），仅统计量（直方图 10 桶）回 host。计时从 chrono（ach.h:127-142）升级到 cudaEvent（ach.cuh:150-151 create、事件对夹内核）。

## 设计决策

- **垫片当教材**：DeviceTransform 从无 stream→透传 stream→内置 simulate，三章的 diff 就是异步模型的三节课，比讲义更直观；代价是每份 ach.h 都带 30 行兼容层。
- **1024 硬上限写进示例**：failed-block-kernel.cpp 让学员亲历「线程数超限内核不执行」的静默失败，配合 cudaPeekAtLastError 教学。
- **reduce 校验当 race 检测器**：不引入计算竞争检测器工具，用守恒律（桶和==格点数）零成本验收。
- **.h→.cuh 切换**：模块三代码含 `__global__`/`<<<>>>`，必须走 nvcc 的 CUDA C++ 头路径，后缀变化是提示。

## 新人提示

读垫片先看 `#if CUB_VERSION >= 200800` 分叉再比 02.02/02.03 的 shim 差异；跑 03 系注意 Solutions 与 Sources 的 main 都内嵌、单独 nvcc 即可复现；调内核顺序建议 03.02（对齐 Thrust 结果）→03.03（先见 race 再修）→03.05（共享内存版对比）；symmetry check 报错时参考 ach.h:116-120 的临时分配 trick 但别当正解。
