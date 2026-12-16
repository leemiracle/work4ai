# 05 内存分配器子系统 + DirectCudaStreamReader

## 角色定位

这层回答两个问题：**引擎与执行期的显存从哪来**（分配器体系），以及**引擎文件如何不落主机堆直接进显存**（流式读）。分配器是一条三层降级链——BFC arena、CUDA mempool、裸 OrtAllocator，外加一个"强制同步"旁路 GpuSyncAllocator；DirectCudaStreamReader 则是 TRT `IStreamReaderV2` 的实现，用 pinned 双缓冲把引擎字节流式读入 device 内存。两者共同的底色是：**在 RTX 客户端场景下对 CUDA 异步分配保持深度不信任**。

## 内部结构（带行号）

**BFC arena**（`src/ep_arena.cc` 947 行 + `src/ep_arena.h` 804 行）：Doug Lea malloc 思路的合并式分配器（注释自述 ArenaImpl 思想）。`ArenaConfig`（ep_arena.h:46）携带 initial_chunk_size/max_dead_bytes_per_chunk 等参数，构造期校验并把 kDefault 归一到 kNextPowerOfTwo（ep_arena.h:68-70）；配置键名 `arena.extend_strategy` 等四件套（ep_arena.h:88-94）——注释明言拷贝自 `onnxruntime::OrtArenaCfg` 以保持用户可配置面一致；统计 `AllocatorStats`（ep_arena.h:138-139，自述拷贝自 onnxruntime::AllocatorStats）。核心扩展 `Extend`（ep_arena.cc:101）：kNextPowerOfTwo 策略按 2 的幂增（ep_arena.cc:137），kSameAsRequested 按需精确（ep_arena.cc:166）；free bin 结构初始化于构造（ep_arena.cc:59，kNumBins 个尺寸桶）。

**CUDA mempool**（`src/cuda_mempool_arena.h` 476 行 .cc）：`CudaMempoolAllocator : OrtAllocator`（cuda_mempool_arena.h:50）。语义（头注释 :37-45）：Alloc 在流上 `cudaMallocAsync`，Free 在记录流上 `cudaFreeAsync`，`Shrink()`（cuda_mempool_arena.cc:406）调 `cudaMemPoolTrimTo(0)` 还显存给系统；每流分配记录表 `stream_map_`（cuda_mempool_arena.h:128）支撑按流释放。**安全落地**：析构路径同步全部已知流再 `cudaDeviceSynchronize`（cuda_mempool_arena.cc:108-116）——异步释放必须等在飞操作结束。能力探测 `EnsureProbedOnce`（cuda_mempool_arena.h:100）在首分配时做 1 字节 `cudaMallocFromPoolAsync` 试探（cuda_mempool_arena.cc:212-216），失败即走 BFC 回退。

**双 OrtAllocator**（`src/tensorrt_rtx_allocator.h`）：设备侧 `TensorrtRtxAllocator`（tensorrt_rtx_allocator.h:35，cudaMalloc/cudaFree）与 pinned 侧 `TensorrtRtxPinnedAllocator`（:68，cudaHostAlloc 家族），是 ORT 框架可见的最外层接口。

**GpuSyncAllocator**（`src/gpu_sync_allocator.h:31`）：实现 `nvinfer1::IGpuAsyncAllocator`（非废弃的异步基类），把 TRT 的分配请求全部转发给设备的 BFC arena。头注释（gpu_sync_allocator.h:42-46）给出完整动机链：TRT 默认分配器在 CUDA mempool 可用时会走 `cudaMallocAsync`，而 **RTX 产品上 cudaMallocAsync 已被证明不可靠（CUDA Windows bug 5509073）**；经 `setGpuAllocator()` 安装后，任何分配路径都无法触达 cudaMallocAsync。开关 `nv_use_sync_gpu_allocator`（src/tensorrt_rtx_provider_options.h:253）。

**DirectCudaStreamReader**（`src/direct_cuda_stream_reader.h:19`，final : public nvinfer1::IStreamReaderV2；.cc 509 行）：`Impl`（direct_cuda_stream_reader.cc:65）构造时定对齐——显式请求或 `DetectAlignment`（:119）探测；staging ring 在构造期 `cudaHostAlloc` 分配 pinned 槽（:183-193，每槽对齐上取整 ：191）；读取主循环（:378-398）：`AlignDown/AlignUp`（:37/:43）把请求窗口对齐，`max_payload` 限单次载量（:378），`WaitSlot`（:226）等异步上传槽复用，`ReadAt` 读文件、`cudaMemcpyAsync` 从 pinned 槽上传 device（:398-408，NVTX 标记"enqueue pinned-to-device upload"）；非对齐请求走"多读前缀+内存偏移"兼容路径（:335/:358 检查对齐）。

## 外部连接

分配器的创建者与裁决者是工厂：`CreateAllocatorImpl`（factory.cc:1721）按设备探测 mempool 能力，失败记入 disabled 集合并回退 BFC（`CreateBfcArenaForDevice` factory.cc:867）；会话收尾 `ShrinkCudaMempoolAllocators`（factory.cc:816）触发还显存。GpuSyncAllocator 被 EP 构造期经 `setGpuAllocator` 安装到 runtime/builder（factory.h:120 注释：arena 归工厂所有、寿命盖过每个 EP，即便 EP 构造先于 ORT 请求分配器也能事后安装）。行为文档在 `tests/test_tensorrt_rtx_shared_mempool.cpp` 头部"函数→用例覆盖对照表"（:11 起分节注释）；流式读对拍 `tests/test_tensorrt_rtx_stream_reader.cpp`。

## 数据流

分配链：TRT/EP 请求 →（若 sync 开关）GpuSyncAllocator → BFC arena Extend/合并 → cudaMalloc 底座；mempool 路径则 cudaMallocAsync 入池、按流出池、Shrink 还系统。读引擎链：TRT deserializer 请求字节区间 → DirectCudaStreamReader 按对齐窗口 ReadAt 到 pinned 槽 → cudaMemcpyAsync 入显存 → 返回 device 指针——引擎序列化字节从不完整落在普通主机内存。

## 设计决策

①**三层降级 + 按设备记忆失败**：mempool 探测失败不连坐其它设备（cuda_mempool_arena.cc:91-92 注释：compute path 把设备闩死在同步 arena）。②BFC 键名对齐 ORT 主干（ep_arena.h:88 注释）：用户在主干学到的 arena 调优知识直接迁移。③**GpuSyncAllocator 用"非废弃基类"堵死所有路径**（gpu_sync_allocator.h:38-40：基类把废弃的 allocate/deallocate 也路由到 async 版本）——防止 TRT 内部改走老接口绕过。④析构同步全部流再 deviceSynchronize：异步释放的正确性代价。⑤staging ring 槽数有界（构造参数），背压自然形成，不做无界队列。

## 新人提示

诊断显存问题先看三层谁在服务：日志里 BFC 创建行（ep_arena.cc:35-38 打印全部配置）与 mempool 探测结果会说话；`arena.*` 键（ep_arena.h:88-94）是调优入口。读 DirectCudaStreamReader 从 .h:16 注释开始（设计意图一句话），再进 cc:65 Impl 构造。改 Shrink 语义务必跑 shared_mempool 套件——头部对照表就是验收清单。
