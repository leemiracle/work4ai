# 04 · candle-kernels/src/mmq_gguf/mmq_gguf.cuh —— 量化 GEMM 的 CUDA 心脏（3957 行）

## ① 角色定位

这是 candle 全仓最大的单个 CUDA 头文件，ggml/llama.cpp 的 `mul_mat_q` MMQ（Matrix-Matrix Quantized）kernel 家族的 Rust 仓内移植宿主。它解决的问题是：权重以 Q4_0/Q6K 等块量化格式驻留显存时，如何不先反量化就完成 `x @ W^T`——把量化块直接搬进 shared memory，活用 dp4a 整数点积指令或 Tensor Core 的 mma 指令在量化域内累加。图谱 L05 层（CUDA PTX），tour 步 6 深水区节点。同目录 15 个文件构成子系统：本文件是模板与 `__global__` kernel 主体，9 个 `mmq_instance_*.cu` 按量化类型显式实例化，`mmq_common/mmq_vecdotq/mmq_mma.cuh` 提供公共设施。

## ② 内部结构

文件自上而下五层：

1. **编译常量与瓦片布局宏（:12-259）**：`MMQ_DP4A_MAX_BATCH_SIZE 64`（:12）、`MMQ_ITER_K 256`（:13）、`MMQ_NWARPS 8`（:15）；`MMQ_DP4A_TXS_Q4_0..Q6_K` 十个宏（:175-184）展开成 `tile_x_sizes{qs, dm, sc}` 三元组——shared memory 里量化数据(s)/缩放(dm)/辅助(scs)三区的精确字节数，按量化类型逐一手工推导；MMA 路线另有 `MMQ_MMA_TILE_X_K_*`（:212-218，MXFP4/NVFP4 :213-214 是 Blackwell 世代补丁）。
2. **load_tiles_q* 家族（:305-3430）**：每个量化类型一个 `__device__ __forceinline__` 加载器（q4_0:305、q5_0:511、q8_0:665、mxfp4:727、q2_K:1518、q3_K:1904、q4_K:2050、q5_K:2194、q6_K:2351、iq4_nl:2685、iq2_xxs:2750 等），把全局显存的量化块解包进 shared memory 的定制布局。
3. **mmq_type_traits 特化（:3300-3440）**：每个 `ggml_type` 一个模板特化，把"load 函数指针 + vec_dot_mma + vec_dot_dp4a"打包成编译期常量——如 IQ4_XS 特化（:3434-3439）同时绑 `load_tiles_iq4_xs` 与两套点积实现。
4. **两级 kernel（:3442-3945）**：`mul_mat_q_process_tile`（:3442）是每线程块处理一个 k 向条带的内层函数；`mul_mat_q`（:3526）是真正的 `__global__` 入口，带 `__launch_bounds__` 的四路编译分支（:3527-3534：HIP 的 RDNA/CDNA 系与 NVIDIA 的 Volta 前后各不同）；`mul_mat_q_stream_k_fixup`（:3780）是 stream-k 尾部修正 kernel。
5. **宿主侧工具（:3949-3957）**：`mmq_get_nbytes_shared` 按 dp4a/MMA 路线算 shared memory 需求。

## ③ 外部连接（图谱查证）

图谱出边仅 2 条：mmq_mma.cuh 与 mmq_vecdotq.cuh（:4-5 的两个 include）；入边 1 条来自 mmq_instance_q4_k.cu——图谱对模板头文件的边天然稀疏（编译期依赖不走 import）。真实连接网在编译系统里：candle-kernels/build.rs:19 把 `mmq_*.cu` **排除出 PTX 生成**（注释原文"Exclude statically compiled kernels from ptx build"），:32-42 列出 10 个文件走 nvcc 静态编译进 crate——所以本头文件的消费者不是 Rust 代码，而是同目录 9 个 instance .cu（q4_0/q4_1/q5_0/q5_1/q8_0/q2_k/q3_k/q4_k/q5_k/q6_k）+ mmq_quantize.cu。调用链上游是 candle-core/src/quantized/cuda.rs（QCudaStorage），经 extern "C" 符号（如 mmq_instance_q4_0.cu 尾部的 `launch_mmq_gguf_q4_0`）接通。

## ④ 数据流：一次量化 matmul 的 GPU 全程

1. **Rust 侧准备**：QCudaStorage 收到 qmatmul 请求 → 先跑 quantize kernel 把激活 x 量化成 Q8_1 块（mmq_quantize.cu 承担），并申请 `tmp_fixup` 缓冲。
2. **宿主选型**：instance 文件的 `launch_mmq_case_q4_0` 启发式扫描 mmq_x∈{8..128}（步长 8，Turing+ granularity 16），按"瓦片数最少且 shared memory 不超 smpbo"选最优列瓦片宽度，再 switch 到对应显式实例化（mmq_instance_q4_0.cu 的 `switch (mmq_x_best)` 十六臂）。
3. **kernel 执行（mul_mat_q）**：grid 两分支——常规 tiling `grid(nty, ntx, ntzw)`；Volta+ 默认 stream-k `grid(nsm,1,1)`（:3524 注释引 arXiv:2301.03598，按 SM 数切 k 维条带消除尾部空转）。每个块：先初始化 `ids_dst_shared`（:3550-3565，普通 matmul 存列号，**MoE 时改存 ids_dst 传来的专家路由索引**）→ load_tiles 把 y 的 Q8_1 块与 x 的量化瓦片搬进 shared → `mul_mat_q_process_tile` 循环 k：MMA 可用走 `vec_dot_mma`（Turing/AMD MFMA/WMMA 三宏判定 :3447-3454），否则 dp4a 整数四点点积。
4. **MoE 分支**：`expert_bounds[zt]` 给出每专家的列区间（:3598-3602），写回时经 ids_dst_shared 间接寻址——同一 kernel 服务 MoE 专家分发与普通 GEMM。
5. **fixup 收尾**：条带跨块时最后一轮 `fixup=true`（:74-76 注释"writes to fixup buffer to avoid data races"），再launch 一次 stream_k_fixup 归并。

## ⑤ 设计决策（C++/CUDA 惯用法权衡）

**宏与模板的分工**：瓦片字节数用宏（:175-184）因为要参与 `tile_x_sizes` 聚合初始化；类型→函数绑定用模板特化（:3434）因为要类型安全地进 `constexpr`。这套"ggml 风格"移植自 C 代码库，没有强行 Rust 化——cuh 文件保持与上游 llama.cpp 的结构同构，方便 diff 同步上游修复。

**穷举实例化对抗编译时长**：mmq_x 从 8 到 128 共 16 个实例 × need_check 两态 × 10 量化类型，全部显式实例化在 instance .cu 里；kernel 内 `if (mmq_x > get_mmq_x_max_device()) { NO_DEVICE_CODE; return; }`（:3541-3543）让不适配当前架构的特化编译成空——注释直言"Skip unused template specializations for faster compilation"。

**双路线 dp4a/MMA 运行时分派**：vec_dot 在 :3447-3454 按宏二选一，但宏是**每编译目标一个**（AMD_MFMA/TURING_MMA 可用否），不是运行时——一份 PTX 只含一条路线，跨架构靠多编译目标覆盖。这与 candle 主仓"PTX 嵌库"策略一致，而本目录被 build.rs 排除出 PTX 正因为静态编译才能用满 arch 特定指令。

**need_check 模板参数**：`nrows_x % mmq_y == 0` 时实例化无边界检查版本（instance 文件 :38-45 的 if/else 两次 launch）——整除这一常见情形免掉每次访存的越界判定，非常见情形才付检查税。

## ⑥ 新人提示

- **坑：别在 .cuh 里找 Rust**。本文件及同目录全是 CUDA C++，Rust 侧入口在 candle-core/src/quantized/cuda.rs；改 kernel 后要重编 candle-kernels（静态编译，不享受 PTX 运行时加载的便利）。
- **坑：shared memory 尺寸是手工推的**。改块布局必同步 :175-184 的 TXS 宏与 :3949 的 mmq_get_nbytes_shared，算错就是 launch 失败或越界。
- **MoE 语义看 :3550-3565**：ids_dst_shared 的初始化注释是理解"普通 GEMM 与 MoE 共 kernel"的钥匙。
- 勘误口径：3957 行是 mmq_gguf.cuh 单文件；说"MMQ 子系统"时应含 9 instance+3 cuh+mmq_quantize.cu 共 14 文件。llama.cpp 血统的注释锚（如 :3524 的 stream-k 论文引用）是回溯上游的最佳线索。
