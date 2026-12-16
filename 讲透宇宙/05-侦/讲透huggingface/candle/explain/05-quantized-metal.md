# 05 · candle-metal-kernels/src/metal_src/quantized.metal —— 全仓最大文件，Apple GPU 上的 llama.cpp（7741 行）

## ① 角色定位

quantized.metal 是 candle 在 Apple Metal 侧的"全家桶"kernel 库：一个 MSL（Metal Shading Language）文件同时装下数值基础算子（add/gelu/softmax/norm）、量化块结构与反量化、20 余种 mul_mv（矩阵×向量）量化 kernel、以及压轴的 `kernel_mul_mm` 量化 GEMM。它让 Mac/iPhone 不装 CUDA 也能跑 GGUF 量化模型——candle "CPU/CUDA/Metal 三后端"承诺中 Metal 臂的全部重量级实现。血统直通 llama.cpp 的 ggml-metal.metal：块结构、查表常量（GGML_TABLE 宏）、kernel 命名一脉相承。图谱 L06 层，tour 步 7。注意图谱对这个纯 MSL 文件的边为 0（外部连接走 include_str 编译期嵌入，见③）。

## ② 内部结构

五段式布局：

1. **量化块结构与常量表（:1-1180）**：block_q4_0（:22-26，`half d + nibbles`）到 block_q8_0、q2_K..q6_K 超级块、iq 系列全覆盖，每个都带 `static_assert` 锁死字节布局（:26 等）；:277-320 的 GGML_TABLE_BEGIN/END 定义 ksigns_iq2xs/ksigns64 等查找表——llama.cpp 逐字节搬来的位 tricks。
2. **通用数值 kernel（:1184-2380）**：kernel_add（:1184）/sub/mul/div、逐行变体 add_row（:1431）、激活族 relu/sigmoid/tanh/gelu（:1518，GELU 系数 :1514-1516 为 constant）、softmax 双版本（:1651/:1754）、norm/rms_norm/group_norm（:2032/:2084/:2133）、SSM conv/scan（:1913/:1961，Mamba 血统）、rope_norm/rope_neox（:2877/:2954）、im2col、flash_attn_ext_f16（:3430）。
3. **模板与 host_name 特化（:1383-1864 等）**：MSL 用 `template [[host_name("kernel_soft_max_f32")]]`（:1861-1863）给每个 dtype 实例化起稳定符号名——Rust 侧按名字取函数。
4. **mul_mv 量化家族（:2380-6900）**：q4_0（:2380）到 iq4_xs（:6427）每格式一个 kernel，这是 batch=1 解码路径的主力；:2665 起还有通用 kernel_mul_mv/_1row/_l4。
5. **GEMM 与 MoE（:6984-7741）**：`kernel_mul_mm`（:6997）+ MoE 专用 `kernel_mul_mm_id`（:7267）/`kernel_mul_mv_id`（:7545）+ pool_2d 收尾。

## ③ 外部连接（图谱查证）

图谱出边/入边均为 0——MSL 文件没有 Rust 可解析的 import，这是图谱对 GPU 源码的已知盲区，真实连接在编译期：`candle-metal-kernels/src/source.rs:10` 的 `pub const QUANTIZED: &str = include_str!("metal_src/quantized.metal")` 把整个 7741 行源码嵌进 Rust 二进制；kernel.rs:61 的 `HashMap<Source, Library>` 按 Source 枚举缓存编译产物，:127 `new_library_with_source` 运行时编译、:144 `get_function(name, ...)` 按符号名取 kernel。上游消费者是 candle-core/src/metal_backend/ 与 quantized/metal.rs（QMetalStorage 的 qmatmul/mmvq 调用）。同目录 sdpa.metal（2401 行）与 mlx_gemm.metal 是姊妹文件，后者源自 MLX——HF 自家 Apple 框架的反哺。

## ④ 数据流：从 GGUF 字节到 MoE logits（Metal 路线）

1. **加载**：quantized/mod.rs 的 `QStorage::from_data` Metal 臂（mod.rs:104-113）按 GgmlDType 把字节流 load_quantized 上卡——MSL 侧的 block_q4_0 等结构与 Rust 侧 k_quants.rs 的 BlockQ4_0 布局逐字节一致（static_assert 双保险）。
2. **解码 batch=1**：走 mul_mv 家族（如 kernel_mul_mv_q6_K_f32 :5269）——每 simdgroup 处理若干量化块的 vec_dot，simd_sum（:1727）做组内归约。
3. **prefill/大 batch**：走 `kernel_mul_mm`（:6997）：BLOCK_SIZE_M/N/K=64/32/32（:6984-6986），线程组协作把 A 的量化块**边反量化边装填**进 threadgroup 的 simdgroup_matrix（:7057-7073 的 `dequantize_func(x, il, temp_a)` + 手工排布），B 装 float2x4（:7075），然后 `simdgroup_matrix` 外积累加（mc[8] 个 8x8 累加器 :7039-7041）——Apple GPU 版的"量化域 Tensor Core"。
4. **MoE 路由**：`kernel_mul_mm_id`（:7267）额外收 ids 张量，按 token 的专家 id 取对应权重切片——与 CUDA 侧 mmq_gguf 的 ids_dst 机制同构。
5. **量化写出**：kernel_cpy_f32_q8_0（:4091）等 cpy 系反向执行 f32→量化块，支撑在线量化。

## ⑤ 设计决策（MSL 惯用法权衡）

**一文件全家桶 vs 每 kernel 一文件**：7741 行单文件换来的是"一次 Library 编译、全程缓存"（kernel.rs:61-128 的 HashMap 惰性编译）——MSL 编译由驱动在运行时做，拆文件会放大首次延迟；代价是任何小改动都触发整库重编、文件内宏命名空间极易踩踏（MAX/MIN/SWAP :4-6 自定义）。

**host_name 模板特化**：:1424-1427 的四连特化给 `kernel_repeat` 的每个 dtype 发明稳定符号——Rust 侧 get_function 不能带泛型参数，这是 MSL 与静态语言接缝的标准做法（CUDA 侧用 extern "C" 包装解决同一问题，两代方案可对照）。

**shared_memory 指针手工分区**：kernel_mul_mm 的 `sa`/`sb` 直接在 shared_memory 裸指针上偏移切（:7017-7018，4096 字节界）——没有类型安全的分配器，越界即 UB；:6984-6992 的七个 BLOCK/THREAD 常量注释（"8 simdgroup matrices from matrix A"）是理解排布的唯一文档。

**static_assert 锁 ABI**：每个块结构断言尺寸（:26/:40/:57）——跨语言 ABI（Rust 侧 GGUF reader 直拷字节）靠编译期断言而非运行时校验守护，改字段必须两边同步。

**SIMD group 假设**：:10 `N_SIMDWIDTH 32` 硬编码——Apple Silicon 全系 32，但老 Intel Mac（16）不在支持面，这是刻意的最低支持线。

## ⑥ 新人提示

- **坑：改本文件不会触发 Rust 重编**。include_str 嵌入的是编译时快照，改 .metal 后要 `touch candle-metal-kernels/src/source.rs` 或 clean；运行时另有 Library 缓存（kernel.rs HashMap），进程内二次编译不会发生。
- **坑：本文件不只量化**。名字叫 quantized.metal 但 add/softmax/rope/flash-attn 全在里面——找 Metal 侧普通算子实现别漏了这里（与 sdpa.metal/affine.metal 等分工有重叠，先 grep kernel 名）。
- **勘误口径**：7741 行是全仓最大单文件的实测值；"Metal 后端只有量化"是误读——数值算子大本营同样在此。
- 对照阅读：CUDA 侧 mmq_gguf.cuh（本 explain 04）解决同一问题，两大 GPU 后端的量化 GEMM 思路对照（mma 指令 vs simdgroup_matrix）是最佳学习材料。
- 调试入口：candle-metal-kernels/src/kernels/mod.rs 的包装函数按名字暴露 kernel；crash 时先查 kernel.rs:127 的编译错误信息（MSL 语法错在运行时才爆）。
