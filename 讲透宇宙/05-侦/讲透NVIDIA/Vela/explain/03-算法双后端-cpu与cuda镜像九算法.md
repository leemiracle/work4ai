# 03 · 算法双后端：cpu/cuda 镜像九算法与 SPD 单遍下采样

## 角色定位

`src/vsr/algorithms/` 是 Vela 的"像素加工厨房"：toneMap、downsample、outputTransform、visualizeAOV、boxOutline、outline、clearBuffers、convertColorBuffer、depthCompositeFrame——**九个算法**在 `cpu/` 与 `cuda/` 下各有一份实现，README 第一句就钉死契约："has matching implementations in both backends with identical semantics"（src/vsr/algorithms/README.md:4）。它被单独拆成 `vsr_algorithms` 静态库（CMakeLists.txt 的 `project(vsr_algorithms)`），是因为消费方不止渲染 pass 族：AnariSceneRenderPass 第一帧清屏调 `fill`（见 pass 篇），AutoExposurePass 调 `meanLogLuminance`，SciVis Studio 的各种编辑器也要在主机侧处理缓冲。CPU 后端永远可用，CUDA 后端由 `VSR_USE_CUDA` 开关（CMakeLists.txt:36-39 定义 `VSR_ALGORITHMS_HAS_CUDA` 宏），TBB 并行是 CPU 内部实现细节（`VSR_USE_TBB`→`ENABLE_TBB`，CMakeLists.txt:29-33），调用方无感。

## 内部结构

镜像不是复制粘贴，而是"同签名、同语义、两套实现"的纪律。每个 CUDA 函数提供两个重载（README.md:51）：显式 `cudaStream_t` 版本给异步流水线用，无 stream 版本是转 `cudaStream_t{0}` 的便捷包装（cuda/boxOutline.cu:172-191 的尾函数就是范例）。重载族最直观的是 fill：CPU 侧按值类型两发（`fill(uint32_t*,...)` + `fill(float*,...)`，cpu/clearBuffers.hpp:8-9），CUDA 侧 2 类型×2 stream 形态共四发（cuda/clearBuffers.hpp:9-13）。boxOutline 把 12 条世界空间 AABB 棱边光栅化进 color 缓冲、带透视裁剪与可选深度测试（cpu/boxOutline.hpp:9-15 注释），CPU 版用 `detail::parallel_for` 逐像素扫（cpu/boxOutline.cpp:114），CUDA 版用 `thrust::for_each(thrust::cuda::par.on(stream),...)`（cuda/boxOutline.cu:119）。

三块共享基建让两套后端不漂移：①`math/device_macros.h`——`__CUDACC__` 下 `VSR_DEVICE_FCN` 展开 `__device__`、否则为空（math/device_macros.h:5-11），使纯函数可同文编译两处；②`math/` 共享曲线——toneMap 两后端 include 同一个 `../math/tonemap_curves.h`（cpu/toneMap.cpp:5 与 cuda/toneMap.cu:4），六个算子（NONE/REINHARD/ACES/HABLE/KHRONOS_PBR_NEUTRAL/AGX，README.md:41）的数学只写一遍；③`cpu/detail/parallel_for.h` 与 `parallel_reduce.h` 把 TBB-or-串行藏进 20 行模板（cpu/detail/parallel_for.h:14-23）。README.md:61-69 还给出加新算法的四步清单，本质是把"镜像纪律"流程化。

本镇的明珠是 **SPD 单遍下采样器**（cuda/detail/SinglePassDownsampler.h，315 行，namespace `spd`，:30）。头注释（:3-12）交代血统：仿 AMD FidelityFX Single Pass Downsampler——**一次 kernel launch** 把源图归约出最多 12 级 mip：每 256 线程块在 shared memory 里把 64x64 tile 折 6 层，再由全局原子计数器选出的"最后完成的块"把 ≤64x64 的中间层继续折 6 层；超 4096x4096 的源在主机侧循环加发，API 仍是一次调用。注释（:14-16）特意声明"自含、零 VSR 依赖"——为的是仓里其他不与 vsr_algorithms 共享构建目标的 CUDA 模块可直接拿走用。模板三钩子（:23-27）：`T` 归约值类型、`LOAD` 源取数映射、`OP` 2x2 归约算子；`PadMode`（:49-53）区分 ClampEdge（min/max 精确）与 Identity（加法归约任意尺寸精确）；`spdHalfDims`（:65-70）坚持 ceil 折半并留了狠话——"不要把它简化成 floor 折半"，因为 ceil 余数正是 Identity 模式加法精确性的来源。

## 外部连接

上游供给：rendering pass 族是最大客户，典型开关写在 ToneMapPass.cpp:60-68——`#ifdef VSR_ALGORITHMS_HAS_CUDA` 下 `if (b.stream) cuda::toneMap(...) else cpu::toneMap(...)`，即"缓冲在哪个后端、算法就跟到哪个后端"，`ImageBuffers.stream`（ComputeStream，passes/detail/ComputeStream.h）是运行时的判据。下游之外，demo 生态也各取所需：`animatedVolume` 演示的 jacobi3D 就是一对教科书式重载（apps/interactive/demos/animatedVolume/jacobi3D.h:8-11——GPU 网格版收 `d_grid/d_old_grid`，主机网格版收 `h_grid` 自己搬运），实现用 Thrust functor（`JacobiStep`，jacobi3D.cu:27-49）配 `GPU_FCN __host__ __device__` 宏（jacobi3D.cu:11）——注意这是 demo 层的本地宏，没走 math/device_macros.h，两套并存是历史层积。CUDA 编译依赖 Thrust（CMakeLists.txt:38 `find_package(thrust REQUIRED)`），编译选项 `--extended-lambda --expt-relaxed-constexpr`（CMakeLists.txt:55）就是为 `__device__` lambda 与 functor 放宽限制。

## 数据流

以 `meanLogLuminance`（自动曝光的输入统计）为例，双后端走出了**两条完全不同的数据通路**——这是"identical semantics"的一个诚实例外，注释里写透了：

- **CUDA 路**（cuda/downsample.cu:63-120）：`MeanLogLuminanceScratch`（cuda/downsample.hpp:32-40，不可拷不可移）跨调用持有设备 scratch，"每帧成本绝不包含一次 device alloc/free"；每次调用 spd 建链（`spdBuildDims`）、**一次 cudaMalloc 同时背书所有 mip 级 + tile 计数器**（cuda/downsample.cu:86 注释），`LogLuminanceLoader`（:32-44）在 LOAD 钩子里做 log2(钳位亮度)，`Sum4` 做加法归约，每一个 texel 都被精确计入。1x1 源走 cudaMemcpyAsync 快捷路径（:74-82）。
- **CPU 路**（cpu/downsample.cpp）：固定预算 65536 个分层抖动采样（`SAMPLE_BUDGET`，:19），近方格划分、每格取一个 lowbias32 哈希抖动的 texel（:28-40，注明 C. Wellons 哈希"满雪崩，相邻格与相邻 seed 独立抖动"）、按格面积加权；超 LLC 的图靠 `PREFETCH_DISTANCE=8`（:26）预取对冲散缓存 miss。`seed` 参数（cpu/downsample.hpp:30）让逐帧换 seed，采样误差在时间平滑下平均掉而非冻成常量偏置——头注释（cpu/downsample.hpp:13-27）把"预算内精确等于 CUDA 结果、预算外是有界估计"以及"0.f 是合法均值、缺值必须用 optional 表达"都写成了契约。

## 设计决策

- **语义镜像优先于实现镜像**：九对函数签名逐一对应，但内部策略允许按后端特长分化（downsample 即范例）；README 把措辞落在 "identical semantics" 而非 identical algorithm，留出了这种工程自由度。
- **scratch 外置、分配零抖动**：CUDA 路的每帧成本被刻意设计成无 malloc——scratch 归调用者持有（AutoExposurePass 持有跨帧），这是交互渲染帧时间稳定性的关键决策。
- **SPD 自含零依赖**：单一头文件、不 include 任何 VSR 头（除 cuda_runtime_api），复制即可复用——在"共享库会拖 CUDA 依赖进无关目标"的顾虑下，可移植性压倒了统一性。
- **错误处理就地报告**：`checkCuda`（cuda/downsample.cu:21）失败即打印并返回 false、上层折成空 optional；注释引用 STYLEGUIDE Sec. 14——静默失败的分配/发射会在后续无关代码里诈尸。
- **ceil 折半的数学纪律**：SPD 把"为什么不能改成 floor"写成源内注释（SinglePassDownsampler.h:54-64），把不变量钉在代码旁边防"顺手简化"。

## 新人提示

加新算法直接照 README.md:61-69 四步走：cpu 对、cuda 对（记得双 stream 重载）、CMakeLists 注册两处 source。五条要点：①CUDA 错误检查是硬性风格要求——每个 runtime 调用都过 `checkCuda` 类检查，图省事跳过会在别处诈尸；②写 CUDA 版时先写带 stream 的，无 stream 版一行转发 `cudaStream_t{0}`；③共享数学放 `math/` 并用 device_macros 宏，不要在 .cu 和 .cpp 里各写一份曲线——漂移后 CPU/CUDA 观感不一致极难排查；④调 `meanLogLuminance` CPU 版务必逐帧换 seed（帧计数器即可），固定 seed 的偏差在自动曝光里会表现为顽固的过曝/欠曝；⑤`optional<float>` 空值语义是"无法归约"，调用方禁止拿 0 顶替。想看 SPD 的块间接力妙处，读 SinglePassDownsampler.h:197-249 两个模板入口（tile 折叠与最后一块的第二段折叠），配合 AMD FidelityFX SPD 原始论文风味更佳。
