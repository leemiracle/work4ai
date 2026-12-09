# explain-09 · 4-bit GEMM 家族与 CPU/XPU 原生内核

覆盖图谱层 14「4-bit GEMM 内核家族」9 件（`csrc/gemm_4bit.cu` 168 行、`gemm_4bit_common.cuh` 105 行、`gemm_4bit_mma.cuh` 125 行、`gemm_4bit_simt.cu` 547 行＋`.cuh` 16 行、`gemm_4bit_sm75.cu` 416 行＋`.cuh`、`gemm_4bit_sm80.cu` 699 行＋`.cuh`）＋图谱层 15「CPU/XPU 原生内核」6 件（`csrc/cpu_ops.cpp` 962 行＋`cpu_ops.h` 382 行、`csrc/xpu_kernels.cpp` 282 行＋`xpu_kernels.h` 53 行、`csrc/xpu_ops.cpp` 103 行＋`xpu_ops.h` 41 行）。除注明外行号 `nl -ba` 实测；`.cu`/`.cuh` 与 `xpu_kernels`/`xpu_ops` 同名成对，锚均带全名。

## 1 角色定位

这一组是 QLoRA 4-bit 推理与 CPU/XPU 量化的**算力地面**。`csrc/gemm_4bit.cu` 头注释 `:1-3`：4-bit GEMM 的 C API，按 GPU 架构与 shape 分发 SIMT 或 MMA 内核，计算 `out[M,N] = A[M,K] @ B[N,K]^T`（B 是打包 4-bit 权重）。三条实现线：SIMT（`gemm_4bit_simt.cu:1-2`：全架构 sm60+ 与 ROCm 通吃）、sm80+ MMA（`gemm_4bit_sm80.cu:128` `gemm_4bit_sm80_m16n8k16`，mma.sync m16n8k16）、sm75 MMA（`gemm_4bit_sm75.cu:342` `launch_gemm_4bit_sm75_m16n8k8`，仅 fp16）。CPU 侧 `csrc/cpu_ops.cpp` 用 AVX512（含 BF16）与 NEON 手写量化/反量化与 tinygemm；XPU 侧 `csrc/xpu_kernels.cpp`/`xpu_ops.cpp` 用 SYCL functor 风格实现同一组算子。Python 侧入口分别是 `bitsandbytes/backends/cuda/ops.py:871-876`（按 dtype 选 `cgemm_4bit_*`）、`bitsandbytes/backends/cpu/ops.py`、`bitsandbytes/backends/xpu/ops.py`。

## 2 内部结构

**分发器 gemm_4bit.cu**：`:10-14` 条件 include（`BNB_HAS_GEMM4BIT_SM75/SM80` 才拉入 MMA 线与公共头）；`:18-36` `get_gpu_props()`——`:19` `static GpuProps cache[16]`（16 槽按设备号缓存，零初始化即未填充，`:16-17` 注释），`:28-30` 三次 `cudaDeviceGetAttribute` 取 SM 数与计算能力。核心 `gemm_4bit<T> :46`（docstring `:39-44`：分发到 SIMT〔sm60+〕或 MMA〔sm75 fp16、sm80+ bf16/fp16〕，fp32 恒 SIMT，支持嵌套双重量化 absmax）：`:64-70` fp32 或 M<=3 直接 SIMT（跳过 props 查询）；`:78` `hbm_arch`（sm80/sm90/sm100）、`:79` `gddr_arch`、`:80` `mma_blocks`（32×64 tile 计数）；`:82-84` `highbw_gddr`（sm86/89/120 且 ≥48 SM，M=4 时 GDDR 带宽让 SIMT 反超）、`:86-88` `undersubscribed`（低于 2/3 wave 时 SIMT 保留更多在飞 warp）、`:90-95` `wide_n_simt`、`:97-98` `tall_k_simt`（GDDR 上 K>N 的长 K 循环）；`:100-102` 六项合成 `use_simt`（含 `K % 64 != 0` 的硬约束）；MMA 选择 `:105-114`（cc>=8 → sm80 线，fp32 被 `if constexpr` 排除）、`:116-126`（cc==7.5 → sm75 线，`:118` 注释 bf16 无 sm75 tensor core 支持落回 SIMT，`:119` `std::is_same_v<T, half>` 编译期把关）；`:131` 全兜底 SIMT。`extern "C" :136` 起三个导出 `cgemm_4bit_bf16 :138`、`cgemm_4bit_fp16 :148`、`cgemm_4bit_fp32 :158`。

**公共头 gemm_4bit_common.cuh**：`:12-14` `GpuProps`（注释 `:10-11`：每设备查一次、经分发穿透到 MMA launcher，避免重复 cudaGetDevice）；`:17-34` `NF4_LUT_F32[16]` 与 `:37-54` `FP4_LUT_F32[16]`（`__constant__` 存储，FP4 16 项含符号位，与 kernels.cu 8 项无符号版不同）；`:57` `is_16bit_float_v`；`:60-64` HIP 的 `__floats2bfloat162_rn` 补齐；`:68-85` `make_vec2`/`broadcast_vec2`；`:88-96` `vec2_to_float2`（注释 `:90-92`：`__bfloat1622float2` 在 CUDA<12.2 的 sm80 以下不可用，两个标量调用产生相同 PTX）；`:100-105` `vec2_from_u16bits`（warp shuffle 后重组 LUT 项）。

**MMA 层**：`gemm_4bit_mma.cuh:3-9` 头注释——只被 sm75/sm80 两个 nvcc 编译单元包含，HIP 编译器永不解析这些 PTX 依赖体；**AMD 矩阵核（WMMA）路径将另立 `gemm_4bit_wmma.cuh`（尚未存在）**。`:17-19` `FragC`（m16n8k* 累加片段）；`:31-38` `MmaWarpLayout`（`:32` `WARPS_M = (MT <= 32) ? 2 : 4` 的编译期 warp 切分）。sm80 实现线 `gemm_4bit_sm80.cu`：`:90-93` 内联 PTX `ldmatrix.sync.aligned.m8n8.x2`；`:98-101` `smem_bytes_for`（stride 加 8 防 bank conflict）；docstring `:103-126` 详列 `mma.sync.aligned.m16n8k16.row.col.f32.{bf16,f16}` 指令布局（`:111`）、双缓冲流水（`:115`）与 smem 预算表（`:117-121`，KC=128 的 32x256 tile 达 153KB）；内核 `:128` `__launch_bounds__(CTA_SIZE) gemm_4bit_sm80_m16n8k16`。sm75 线 `gemm_4bit_sm75.cu`：`:332-335` grid=(ceil(M/MT), ceil(N/NT)) 启动、`:342` 自动分 tile 的 launcher、`:359` `static_assert(std::is_same_v<T, half>)`。三个 `.cuh`（simt/sm75/sm80 各 16 行左右）是纯 launcher 声明（如 `gemm_4bit_simt.cuh:12`、`gemm_4bit_sm80.cuh:12`）。

**SIMT 线 gemm_4bit_simt.cu**：`:11-32` CDNA/C DNA5 调优宏组（注释 `:16-19`：CDNA5/gfx1250 是 Wave32 但无 `v_dot2_f32_*` 内建，改走 fp32-FMA 路径）；`:34-46` RDNA3/3.5/4 启用 packed bf16/fp16 dot2；`:49` `WARPS_PER_BLOCK = 4`（每 warp 负责一列 N）；`:56-60` bf16 `vec2_mul` 在 ≤sm75 且 CUDA<12.2 时 fp32 往返回退；launcher `:486-533`——`:507-508` HIP 上 workgroup 恰为 256 倍数时加一个越界检查块打破调度器共振（注释 `:503-506`）；`:522-531` 按 `min(M,8)` 的 switch 选择 `M_BLOCK`（M=1..8 编译期完全展开，M>8 用 grid 行切 8）；`:536-547` 三 dtype 显式实例化。

**CPU 原生 cpu_ops.cpp/cpu_ops.h**：AVX512 段 `:233` 起——`:239-261` `cvt_fp32_to_bf16`（有 AVX512BF16 用 `_mm512_cvtneps_pbh :242`，否则按位舍入模拟，NaN 防护 `:259`）；`:263-268` `set_nf4_lut`/`:271-275` `set_fp4_lut`（16 lane `__m512` LUT）。量化主路径：`:491-494` 用 `#pragma GCC target("avx2,fma,no-avx512f")` 把标量函数编译成非 AVX512 版（注释 `:490`：否则在 Zen3 等 CPU 上 SIGILL）；`:498` `kLUTSize = 65536` 直接查找表（注释 `:496-497`：用单次数组访问替换逐元素二分）、`:499` 4 槽缓存；`:501-520` `build_quantize_lut`（中点预计算＋双指针推进）；`:522-530` `LUTCache` 带 ABA 指纹（注释 `:526-528`：指针复用时内容可能已变）；`:560-561` 全局缓存＋互斥；`:575` `quantize_cpu_impl`（`:580` 取全局 LUT、`:584` OpenMP 并行按块、`:593-594` ARM64 走 `neon_absmax`）；`:667/:671/:675` fp32/bf16/fp16 三个包装。tinygemm：`:685` `CVT_BF16_TO_FP32` 宏、`:687-694` 主模板 `static_assert(sizeof(scalar_t)==0)`（永不实例化）、`:696` bf16 特化；`:802-806` `LAUNCH_TINYGEMM_KERNEL_NN` 宏；`:809-863` `tinygemm_kernel`（`:814-815` BLOCK_M=4/BLOCK_N=64，`:825` `mb_size << 4 | nb_size >> 4` 的 switch 七组合分派，default `:855-858` 打印后 `std::abort()`）；`:866-870` `gemv_4bit_inference`（BLOCK_M=32）。头文件 `cpu_ops.h`：`:126` `quantize_cpu` 声明、`:128-134` `fp16_t`/`bf16_t` 位包装结构；`:236` `dDequantizeFP4` 与 `:278` `dDequantizeNF4` 是 **inline 完整定义**（NF4 注释 `:280-281` 同指 `tests/test_functional.py`）——cpu 编译单元内零调用（xpu_kernels.cpp 有自己的副本）；`:325/:330` 两个 dequantizeBlockwise 声明；`:334-372` AVX512 探测双实现（`:340` MSC `__cpuidex` 版、`:360` GCC `__builtin_cpu_supports` 版、`:366` bf16 版）；`:374-380` `gemv_4bit_inference` 声明（守卫 AVX512F+BF16）。

**XPU 原生三件**：`xpu_ops.h:15-29` 两个提交模板——`sycl_kernel_submit :16`（`:18` `[[sycl::reqd_sub_group_size(subgroup_size)]]` 后 `parallel_for`）与 `sycl_comp_kernel_submit :23`（`:25` 先 `sycl_ker_local_memory_creation` 建 local accessor）；`:32/:36` 两算子声明。`xpu_kernels.h:7-21` `kDequantizeBlockwise` functor 类（`:9` `SYCL_EXTERNAL`）、`:23-51` `kgemv_4bit_inference` functor（`:35` 在提交期建 16 元素 `quant_map` local_accessor，`:50`）。`xpu_ops.cpp:5-31` `dequantizeBlockwise`（workgroup 128、`:12-20` DATA_TYPE>0 走 `blocksize/2` 的 4-bit 路线、`:26-29` 8-bit 路线，均 int64 上溢防护注释 `:13`）；`:34-53` `gemv_4bit_inference`（GROUP 128/SUBG 32）；`:59-103` 显式实例化（三 dtype × 三 DATA_TYPE 的 dequant ＋ 三 dtype 的 gemv）。`xpu_kernels.cpp:8`/`:50` 自带 `dDequantizeFP4`/`dDequantizeNF4` 解码树副本（`:52-53` 注释同指测试）；`:140-152` switch FP4/NF4 逐半字节解码乘 `local_abs_max`；GEMV 哨兵 `0b01110111` 在 `:215/:220`。

## 3 外部连接

- 上游 ctypes：`cgemm_4bit_{bf16,fp16,fp32}`（`gemm_4bit.cu:138/:148/:158`）由 `bitsandbytes/backends/cuda/ops.py:871-876` 按 out.dtype 选调；`gemv_4bit_inference_cpu_*`（`pythonInterface.cpp:821/:828`）包装 `cpu_ops.cpp:866`；XPU 段 `pythonInterface.cpp:617-746` 调 `xpu_ops.cpp` 两算子。
- `GpuProps` 只在 MMA 分支引入（`gemm_4bit.cu:12`），SIMT 线不依赖——纯 SIMT 构建无需 CUDA 设备查询。
- 与 explain-08 层的关系：`kgemm_4bit_inference_naive`（`kernels.cu:1453`）是老 naive 内核，本组三线是性能替代；`common.h:3-6` 的 `DataType_t`（FP4=1/NF4=2）被 `quant_type` 参数沿用（`gemm_4bit.cu:58`）。
- CPU 线的 `has_avx512f/has_avx512bf16`（`cpu_ops.h:340/:360/:366`）经 `pythonInterface.cpp:836/:838` 导出，被 `bitsandbytes/functional.py:1798`（`:1804` ctypes）消费，再影响 `bitsandbytes/nn/modules.py:613-620` 的惰性打包决策。
- `gemm_4bit_common.cuh:37-54` 的 FP4_LUT_F32 与 `kernels.cu:15-24` 的 8 项 LUT、`cpu_ops.cpp:271-275` 的 `__m512` 版、`xpu_kernels.cpp` 的树——同一码表四处实现。

## 4 数据流

CUDA 4-bit 前向：`Linear4bit.forward` → `torch.ops.bitsandbytes.gemm_4bit` → `cuda/ops.py:846` `_gemm_4bit_kernel_impl` → `cgemm_4bit_bf16 :138` → `gemm_4bit<T> :46`：先查 `cache[dev] :19`（miss 则 `:28-30` 填充）→ 逐谓词评估（`:78-102`）→ 命中 MMA 则 `launch_gemm_4bit_sm80_m16n8k16`（tile 内 `ldmatrix :90` 装载、4-bit 半字节经 LUT 反量化进 fragment、`mma.sync` 累加、双缓冲 smem 流水）→ 否则 `launch_gemm_4bit_simt :486`（每 warp 一列，`M_BLOCK` 编译期特化，K 尾部由哨兵防护——naive 内核同款策略）。CPU 路径：`quantize_cpu_impl :575` 首次遇新码表时 `build_quantize_lut :501` 建 64K 表并按指纹缓存（`:522-530`），此后每个元素 `out[i] = lut[norm_to_lut_index(val * inv_absmax)] :661`——O(1) 查表替代二分；推理走 `tinygemm_kernel :809` 的 4x64 块七路特化或 `gemv_4bit_inference :866`。XPU 路径：`sycl_kernel_submit :18`（或带 local memory 的 `sycl_comp_kernel_submit :24-28`）把 functor 投给队列，`kDequantizeBlockwise::operator()` 内逐半字节 `dDequantizeFP4(qvals[j] >> 4) :143` 解码。

## 5 设计决策

- **三级分发是带宽/占用经验主义的固化**：`:82-98` 每个谓词都对应一类「同架构同 dtype 下 SIMT 反超 MMA」的实测场景（GDDR 高带宽小 M、低 wave 占用、宽 N、长 K）——分界不是「有 tensor core 就用 tensor core」，而是逐 tile 的吞吐权衡。
- **fp32 恒 SIMT（`:64-70`）**：MMA 线只为 16-bit 浮点设计，且 M<=3 的 GEMV 形状在 SIMT warp-per-column 布局下天然高效。
- **CDNA5 特判（`gemm_4bit_simt.cu:16-19/:36-39`）**：gfx1250 名义上是 gfx12xx 却无 dot2 指令，被迫归入 fp32-FMA 路径——架构代际不能只看编号，这与 `common.cuh:23-28` 的 IS_CDNA5 处理互证。
- **CPU 量化的 LUT 化＋ABA 指纹**：`cpu_ops.cpp:496-530` 把逐元素二分换成一次性 64K 表；4 槽＋内容指纹防「指针复用、码表已换」的静默错查——量化正确性工程。
- **`#pragma GCC target("avx2,fma,no-avx512f") :491-494`**（`:492` push_options / `:493` target / `:494` endif）：整段标量量化代码强制降到 AVX2＋FMA 编译，与文件其余 AVX512 段隔离，兼容老 CPU。
- **坑（已核实）**：`cpu_ops.h:236/:278` 两棵解码树 inline 定义却在 cpu 侧零调用（xpu_kernels.cpp:8/:50 自带副本不 include 此头）——死代码但有文档价值；`tinygemm_kernel` 遇到意外块形直接 `std::abort()`（`:858`）而非跳过——崩溃优先于静默错算。
- **推断**：MMA 的 `K % 64 != 0` 硬约束（`:102`）是 fragment 装载粒度所致，因此 K 非 64 倍数的模型（如 K=3072 没问题，但 K=3120 这类）整体落回 SIMT。

## 6 新人提示

1. 读这组从 `gemm_4bit.cu` 全文 168 行开始（一天可精读），再按 `use_simt=false` 的分支进 `gemm_4bit_sm80.cu:103-126` 的 docstring——tile/smem 预算表是理解 MMA 线的最佳地图。
2. 改分发谓词要重测两端：任何把 `use_simt` 判真改假的改动，都在赌「MMA 在该 shape 下更快」——原注释（`:82`、`:86`、`:90`、`:97`）记录了每条规则的反直觉来源，删注释前先读懂。
3. 调试 4-bit 数值问题先对齐四处码表：`kernels.cu:15-24/:26-43`、`gemm_4bit_common.cuh:17-54`、`cpu_ops.cpp:263-280`、`xpu_kernels.cpp:8-60`——同值不同布局（8 项 vs 16 项 vs `__m512` lane 序）。
4. CPU 上跑慢先确认走的是 `tinygemm_kernel :809` 而非回退：`bitsandbytes/functional.py:1798` 的 `has_avx512bf16` 探测（本组 `cpu_ops.h:366`）决定 `Linear4bit` 是否惰性转打包布局（`nn/modules.py:613-620`）。
5. XPU 内核调试看 `xpu_ops.h:15-29` 两个提交器区别：需要 local memory（`quant_map`）的内核必须走 `sycl_comp_kernel_submit`（`:23`），直接 `parallel_for` 会拿不到 accessor。
6. 哨兵 `0b01110111` 与 naive 内核（`kernels.cu:1507/:1512`）同值同因，SIMT 新线沿用——跨文件改这个值要五处同步（kernels.cu 两处、xpu_kernels.cpp `:215/:220`、以及任何新增 GEMV）。
