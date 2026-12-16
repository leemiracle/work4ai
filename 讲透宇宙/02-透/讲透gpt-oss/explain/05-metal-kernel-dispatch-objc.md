# explain 05 · metal-kernels.c 与 metal.m：kernel 调度层与 Objective-C 桥接

## 角色定位

`gpt_oss/metal/source/metal-kernels.c`（1581 行）与 `metal.m`（482 行）是 C 运行时与 Apple Metal GPU 之间的两道桥：前者是**kernel 调度层**（27 个发射函数），后者是 **ObjC 资源桥**（19 个生命周期函数）。没有这两层，process_tokens 只是一堆数学意图。

## 内部结构

metal-kernels.c 每个 kernel 一个 `gptoss_metal_command_buffer_encode_launch_*` 函数，27 个调度覆盖：随机填充三件套（u32/f32/bf16_fill_random）、embeddings、rmsnorm、rope、sdpa、softmax/sample、topk、scatter/gather_and_accumulate、密集 matmul 族（f32_bf16w_matmul 及 QKV/MLP gate/attn output/unembedding 四变体）、MoE 族（f32_mf4w_moe_matmul(+swiglu)/moe_dense_matmul(+swiglu)）、convert、accumulate、expert_routing_metadata。以 `encode_launch_u32_fill_random` 为例：判空→threadgroup_size 越界钳制（0 取 max_threadgroup_threads）→`math_ceil_div` 算网格→打包 `gptoss_u32_fill_random_args`→委托 `encode_launch_kernel` 统一发射。参数块结构定义在 `internal/kernel-args.h`（25 个 gptoss_*_args）。metal.m 的 19 个函数分六族：device（create_system_default/get_core_count/release）、library（create_default/release）、function（create/release）、buffer（create/wrap/release）、command_queue、command_buffer（create/encode_fill_buffer/encode_copy_buffer/encode_launch_kernel/commit/wait_completion/release）。

## 外部连接

上游：`internal/metal.h` 声明 C 句柄层（struct gptoss_metal_device 等），`metal.hpp` 提供 C++ RAII 包装给 benchmark/test 用。`metal.m` 的 `get_core_count` 经 `IOServiceGetMatchingServices("IOAccelerator")`+IORegistry 读 gpu-core-count 定 GPU 核数（metal.m:20-40 区域），供调度层算网格预算。头文件 `internal/metal-kernels.h` 声明 27 个调度函数供 context.c 消费。

## 数据流

一次 kernel 发射：context.c 调 `encode_launch_f32_bf16w_matmul(command_buffer, fn, grid 参数, 输入输出 buffer+offsets)`→调度层算 threadgroup 网格（math.h 的 ceil_div/min）→kernel-args.h 结构打包标量参数→`encode_launch_kernel`（metal.m）设置 MTLComputeCommandEncoder 的 pipeline state/buffers/offsets→dispatch_threadgroups 发射。命令缓冲攒满后 `command_buffer_commit`+`wait_completion` 同步。

## 设计决策

- **C 中间层隔离 ObjC**：context.c 等纯 C 代码只见 C 签名，ObjC 被压进单一 metal.m——可测试性与可移植性（原则上可换 Vulkan 后端重写 metal.m）；
- **每 kernel 一函数而非通用发射 API**：27 个函数各自显式声明参数类型，编译期抓错；运行时只剩通用的 encode_launch_kernel 一处处理 MTL 细节；
- **Squares RNG 双端实现**：`internal/rng.h`（C 内联）与 `rng.hpp`（C++）供 CPU 端对拍复算——测试（fill-random-kernel-tester.hpp）靠它逐值验证 GPU 随机数。

## 新人提示

对着 `metal-kernels.h` 数 27 个函数名记调度面；一个 kernel 的端到端链路拿 `u32_fill_random` 走通最省力（参数最少）。metal.m 的 ObjC 是无 @implementation 的 C 风格直接 runtime 调用，别找类层次。改 kernel 签名要同步三处：.metal 源、kernel-args.h、metal-kernels.c/h——漏一处链接期才炸。
