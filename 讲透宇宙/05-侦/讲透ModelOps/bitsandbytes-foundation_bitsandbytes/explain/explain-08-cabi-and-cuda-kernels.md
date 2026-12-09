# explain-08 · C ABI 门面与 CUDA 公共层内核

覆盖图谱层 13「C++/CUDA 公共层与启动器」9 件：`csrc/pythonInterface.cpp`（841 行）、`csrc/ops.cuh`（151 行）、`csrc/ops.cu`（690 行）、`csrc/kernels.cu`（1863 行）、`csrc/kernels.cuh`（85 行）、`csrc/common.cuh`（105 行）、`csrc/common.h`（7 行）、`csrc/compat.cuh`（207 行）、`csrc/compat_device.cuh`（51 行）。除注明外行号均为 `nl -ba` 实测。

## 1 角色定位

这一层是 Python 与 GPU 内核之间的**全部中介**。数据从 Python 侧 ctypes 调进来后走三段：`csrc/pythonInterface.cpp` 的 `extern "C"` 块是门面——把 C++ 类型翻译成 C 签名（`c` 前缀函数）；`csrc/ops.cu`/`csrc/ops.cuh` 是启动器与声明层——模板函数负责选 block/grid 维度、调 cuBLAS/cuBLASLt 或启动内核；`csrc/kernels.cu`/`csrc/kernels.cuh` 是 `__global__` 内核本体。`csrc/compat.cuh`（头注释 `:1-8`：解决 CUDA/HIP 的全部机械差异，内核代码一律用 `bnb_*` 名字）＋`csrc/common.cuh`（架构常量与特性检测）＋`csrc/compat_device.cuh`（CUB/hipCUB 与 MMA，`:2-4` 注释要求只被 .cu 包含）＋`csrc/common.h`（7 行，`:3-6` `DataType_t` 枚举 General8bit=0/FP4=1/NF4=2——唯一同时被 CPU 编译单元包含的头）构成可移植底座。注意 `csrc/` 下 `ops.cuh` 与 `ops.cu`、`kernels.cuh` 与 `kernels.cu` 成对——引用锚必须带扩展名消歧。

## 2 内部结构

**pythonInterface.cpp 的导出面**：`:343` 起唯一的 `extern "C"` 块直到文件末 `:841`。三段条件编译：`:344` `#if BUILD_CUDA || BUILD_HIP`（至 `:615`，31 处显式定义）、`:617` `#if BUILD_XPU`（至 `:746`，16 处，如 `cdequantize_blockwise_fp16_fp4 :619`）、`:748` 起无条件的 CPU 段。合计 **63 处显式定义、52 个不同符号**；另有 **37 处宏生成**：`MAKE_CFUNC32`（宏 `:446-457`，调用 `:459-473` 共 15 处，产 `c<名>32bit_grad_<位宽>`）、`MAKE_CBLOCKWISE8`（宏 `:475-485`，调用 `:487-504` 共 18 处）、`CMAKE_ELEMENTWISE_FUNC`（宏 `:586-587`，调用 `:589-592` 共 4 处，fill/arange/_mul）。**11 个名字在 CUDA/HIP 与 XPU 两段各定义一次**：`cget_managed_ptr :557/:703`、`cprefetch :565/:717` 与 9 个 `cdequantize_blockwise_*`（如 `cdequantize_blockwise_fp16_fp4 :346/:619`、`cdequantize_blockwise_fp32 :637` 对应 CUDA 段同名函数）——同名不同签名（`cudaStream_t` vs `sycl::queue*`，`:347` vs `:620`）。手写要点：`cigemm :506`（转 `gemmex`）、`cbatched_igemm`（`:513` 起，转 `strided_gemmex`，实参展开 `:517-519`）、`get_context :522`（`new Context()`）、`cigemmlt_32 :524`、`cigemmlt_8 :531`、`cigemmlt_8_rowscale :538`（三者把 `context->m_handle` cast 成 `cublasLtHandle_t` 后进 `igemmlt_*`）、`cget_managed_ptr :557-563`（`cudaMallocManaged`＋`cudaMemAttachHost`，paged 优化器的统一内存入口）、`cprefetch :565`（`:567-570` 查 `cudaDevAttrConcurrentManagedAccess` 再决定预取）。CPU 段 `:748` 起 `cquantize_blockwise_cpu_*` 系列转 `quantize_cpu`；`:820-834` `#if defined(__AVX512F__) && defined(__AVX512BF16__)` 段内两个 GEMV（`:821` fp4、`:828` nf4）；`:835-839` 探测函数 `has_avx512f_cpu :836` 与 `has_avx512bf16_cpu :838`。

**ops.cuh（声明层）**：`Funcs_t` 枚举（`:55-57`，FILL=0/ARANGE=1/_MUL=2）；`Context :61`（`#if BNB_HIP` 分 `rocblas_handle :64` 与 `cublasHandle_t :72`，构造函数分别 `rocblas_create_handle :68`、`cublasCreate_v2 :76`）；`ContextLt :82`（bnb_blasLt 句柄）；四组模板声明 `quantizeBlockwise :95-98`、`dequantizeBlockwise :99-102`、`optimizer32bit :104-109`、`optimizerStatic8bitBlockwise :111-116`；`gemmex :118`、`strided_gemmex :122`；`igemmlt :127-131`（模板参 DTYPE_OUT/SCALE_ROWS）；**`:133` `cutlass_igemm` 全仓唯一声明、零定义零调用（死声明）**；`dequant_mm_int32_fp16 :136`、`int8VectorQuant :139`、`gemm_4bit_inference_naive :143-147`、`func :149`。

**ops.cu（启动器层）**：模板实现 `quantizeBlockwise :43`、`dequantizeBlockwise :84`、`optimizer32bit :103`、`optimizerStatic8bitBlockwise :166`；`gemmex :200`（`#if BNB_HIP :209` 分 hipblasGemmEx `:213` 与 cuBLAS gemmEx，HIP_R_8I→HIP_R_32I 通路 `:214-215`）；`strided_gemmex :242`；`roundoff :286`；**`:288-345` HIP 专属 hipBLASLt 算法缓存**——`#if BNB_HIP && !defined(NO_HIPBLASLT)`，注释 `:289-295` 说明动机：MI300X 上启发式查询数百毫秒、远超 matmul 本身，故按 n（token 数）分桶缓存首查 algo，`igemmlt_algo_entry :296-299`、key 元组 `:302`、`static std::map ... igemmlt_algo_cache :303` 加互斥 `:304`、`igemmlt_bucket_n :306`（16 以下取 2 的幂）；`igemmlt :348`（cuBLASLt int8 主力，内部用缓存）。文件尾 `:654` `MAKE_optimizer32bit` 宏＋`:662-664` 的 19 处展开、`:666` `MAKE_optimizerStatic8bitBlockwise` 宏＋`:673-690` 的 21 处展开（dtype×optimizer 全组合显式实例化，`half/float/bnb_bfloat16 × ADAM/MOMENTUM/RMSPROP/LION/ADAGRAD/ADEMAMIX`）。

**kernels.cu（内核本体，1863 行）**：头部 `__device__` LUT——`fp4_dequantization_lut[8] :15-24`、`nf4_dequantization_lut[16] :26-43`；`:45-57` CUDA 版 `atomicMax(float*)` 用 CAS 循环实现（注释 `:46`：HIP 原生支持）。解码：`dDequantizeFP4Tree :59-62`（查 8 项 LUT＋符号位）、`dQuantizeFP4 :64-106`（注释 `:77-83` 警告二分树易错）、`dDequantizeNF4 :108`（一行 LUT 查表）、`dQuantizeNF4 :110`（注释 `:112-113`：树的数值由 `tests/test_functional.py` 的 `test_normal_map_tree` 生成——测试不在图谱里）。`__global__` 内核清单（grep 实测）：`kQuantizeBlockwise :271`、`kQuantizeBlockwiseSmall :389`、`kDequantizeBlockwise :466`、`kPreconditionOptimizer32bit2State :532`（`__launch_bounds__` 挂 `:532` 行首）、`kOptimizer32bit2State :606`、`kPreconditionOptimizer32bit1State :730`、`kOptimizer32bit1State :807`、`kOptimizerStatic8bit2StateBlockwise :915`、`kOptimizerStatic8bit1StateBlockwise :1153`、`kdequant_mm_int32_fp16 :1397`、`kgemm_4bit_inference_naive :1453`、`kfunc :1569`；`kInt8VectorQuant` 定义在别处、`:1387/:1390` 是其显式实例化（SPARSE_DECOMP 0/1）。尾部实例化区：`:1589-1592` `kfunc` 四实例化、`:1594/:1598/:1602` `kgemm_4bit_inference_naive` 三 dtype 实例化、`:1607` `kdequant_mm_int32_fp16<4,512>`、`:1612-1613` `dQuantize` 两实例化；七个 `MAKE_*` 实例化宏在 `:1615`（Precondition1State）、`:1634`（Optimizer32bit1State）、`:1654`（Precondition2State）、`:1705`（Optimizer32bit2State，`:1668/:1674/:1680` 等为 ADAM/ADEMAMIX 直接展开）、`:1780`（kQuantizeBlockwiseSmall）、`:1830`（Static8bit2State）、`:1845`（Static8bit1State，`:1852-1863` 全部 block_size=256/num_per_thread=1）。4-bit GEMV 越界哨兵 `0b01110111`（两个 `0b0111` 半字节，即两个 7）在 `:1507/:1512`。

**kernels.cuh（85 行内核声明）**：把上述 `__global__` 全部前向声明（如 `kQuantizeBlockwise :12-16`、`kOptimizerStatic8bit1StateBlockwise :61-66`、`kgemm_4bit_inference_naive :77-81`、`kfunc :83`），供 ops.cu 启动器引用。

**common.cuh**：`:9-15` `IS_RDNA2/3/3_5/4`（注释 `:7-8`：用显式 device 宏而非宽泛 `__GFX9__`）、`:17-21` `IS_CDNA1-4`、`:29` `IS_CDNA5`（注释 `:23-28`：CDNA5 跑 Wave32、无 v_dot2，故意排除在 IS_CDNA 之外，仅让 4-bit GEMM 选 CDNA fp32-FMA 路径）；`:33-42` `BNB_WARP_SIZE`（gfx9=64，`:34` 注释；其余 32）；`:46-51` `BNB_BF16_AVAILABLE`；`:55-65` 计算能力常量表（PASCAL 600 到 BLACKWELL 1000）；`:69-78` 特性开关（HIP 上 MMA/FP8 全 0，`:70` 注释：mma.h 不可用）；`:82-95` `BNB_MAX_THREADS_PER_SM` 分档（sm75=1024、sm86-89=1536、其余 2048）；`:98-105` warps/blocks 上限。

**compat.cuh**：`:14-18` BNB_HIP 判定；`:22-46` 运行时头文件二分（HIP：`hip_bfloat16/hip_fp16/hipblas/rocblas`，` :27-29` 还处理 HIP 6/7 的 warp-sync builtins 兼容；CUDA：`cuda_bf16/cuda_fp16`）；`:50-60` 起类型与 API 宏别名（`bnb_stream_t`/`BNB_SUCCESS`/`BNB_DEVICE_MALLOC`）；`:190-207` cuBLASLt 段（`bnb_blasLtMatmulDescCreate` 等，`:204-205` 状态类型）。

## 3 外部连接

- **上游**：`bitsandbytes/backends/cuda/ops.py` 的 ctypes 签名表（`:24-66` 七组列表推导）与本层 52+37 个导出符号一一对应；`bitsandbytes/functional.py` 的 `CUBLAS_Context.get_context`（`functional.py:65`）持有 `get_context :522` 返回的 `Context*`。
- **cuBLAS/hipBLAS(Lt)**：`gemmex :200` 与 `igemmlt :348` 是仅有的两个直接调 BLAS 库的启动器；HIP 分支 `:213` 的 `HIPBLAS_COMPUTE_32I` 明确 int8→int32 累加语义。
- **CUB/hipCUB**：`compat_device.cuh:12-28` `namespace bnb_cub = hipcub/cub`；`:42-48` 处理 CCCL 2.8.2+ 的 `cuda::maximum<>{}` 迁移（`#if defined(CCCL_VERSION) && CCCL_VERSION >= 2008002`）。
- **CPU/XPU 姊妹层**：`pythonInterface.cpp:748` 起的 CPU 段转调 `csrc/cpu_ops.cpp`；`:617` 起的 XPU 段转调 `csrc/xpu_kernels.cpp`——三段共用 `cdequantize_blockwise_*` 等 11 个名字（见 §2），链接哪个 .so 决定语义。
- **4-bit GEMM 家族**（explain-09）：`csrc/gemm_4bit.cu` 与本层平级，`pythonInterface.cpp` 只导出 naive 版 `cgemm_4bit_inference_naive_*`（`:594/:601/:608`）；高性能三线的导出在 `gemm_4bit.cu:138/:148/:158`。
- `common.h:3-6` 的 `DataType_t` 同时被 `csrc/cpu_ops.h` 使用——CPU/CUDA 共享的极小公约。

## 4 数据流

以 8-bit Adam 一步 `adam.step()` 为例（CUDA 路径）：Python 端 `str2optimizer8bit` 查表得 ctypes 函数（如 `cadam_8bit_blockwise_grad_bf16`）→ 该符号正是 `MAKE_CBLOCKWISE8(adam, ADAM, bnb_bfloat16, bf16)`（`pythonInterface.cpp:489`）展开 → 转调 `ops.cu:166` `optimizerStatic8bitBlockwise<bnb_bfloat16, ADAM>` → 启动 `kernels.cu:1153` `kOptimizerStatic8bit1StateBlockwise`（2State 版 `:915`）→ 内核内经 `kQuantizeBlockwise :271` 同源的分块逻辑把 state 重新量化回 8-bit。int8 matmul 线：`cigemmlt_32 :524` → `igemmlt :348` →（HIP 上先查 `:303` 算法缓存，miss 则走 hipBLASLt 完整查询）→ int32 结果留在 GPU，由 `cdequant_mm_int32_fp16 :545` → `kernels.cu:1397` 用 row/col stats 反量化成 fp16。4-bit 推理线（naive 版）：`cgemm_4bit_inference_naive_bf16 :601` → `ops.cu` 的 `gemm_4bit_inference_naive` → `kgemm_4bit_inference_naive :1453`，内核内每半字节经 `dDequantizeNF4 :108`（LUT）或 `dDequantizeFP4Tree :59` 解码，K 尾部越界处填哨兵 `0b01110111`（`:1507/:1512`）——两个半字节都是 7，解码后是 LUT[7]×LUT[7] 的合法小值，避免脏数据放大。paged 优化器线：`cget_managed_ptr :557` 分配统一内存 → `cprefetch :565` 在 step 间隙预取到 GPU。

## 5 设计决策

- **C 前缀＋宏生成而非 pybind11**：63 处手写＋37 处宏展开覆盖上百符号，靠 `MAKE_CFUNC32 :446` 这类模板宏压重复；推断：C ABI 跨 Python 版本稳定，且同一批符号可被 CUDA/HIP/XPU 三种构建各自实现（11 个重名正是「接口相同、实现按后端分家」的产物）。
- **实例化策略＝dtype×optimizer 全组合显式展开**：`ops.cu:662-664` 19 处＋`kernels.cu` 七宏上百处——放弃泛型运行时分发，换取每个组合独立调优 block/grid（如 `kOptimizerStatic8bit1StateBlockwise` 统一 256/1，`:1852`）。
- **HIP 算法缓存（`ops.cu:288-345`）**：把「每层 shape 只有 n 在变」的 LLM 负载特征（`:290-291` 注释）编码成分桶缓存；`has_algo=false` 时诚实回退 fp32（`:294-295`）。
- **CUDA/HIP 差异全部收编进 compat**：内核代码不见任何裸 `cuda*`/`hip*`（`compat.cuh:3-5` 的设计宣言）；`common.cuh:71-73` 在 HIP 上直接禁用 MMA 路径（`BNB_FP16_MMA_AVAILABLE 0`），代价是 ROCm 走 SIMT——与 `csrc/gemm_4bit_mma.cuh` 头注释「WMMA 待建」互证。
- **LUT 与解码树并存**：FP4 反量化 `:59` 是「8 项 LUT＋符号位」两步，NF4 `:108` 是纯 16 项 LUT；量化方向则都用二分树（`:64`、`:110`）。推断：量化需要「找最近码字」天然是树搜索，反量化是纯查表。
- **坑（已核实）**：`csrc/ops.cuh:133` `cutlass_igemm` 死声明——历史遗留的 CUTLASS int8 路径残迹；`cdequantize_blockwise_*` 11 个重名意味着「符号存在」不等于「语义相同」，排错须先确认 `.so` 构建后端。

## 6 新人提示

1. 找「Python 里某个 c 函数在 C++ 哪里」：先在 `pythonInterface.cpp` grep 函数名（手写段直接命中；命中不到再看三个宏 `:446/:475/:586` 的展开列表，如 `cadam32bit_grad_bf16` = `MAKE_CFUNC32(adam, bnb_bfloat16, bf16)` `:461` 的展开）。
2. **图谱覆盖缺口（如实说明）**：本仓图谱只为 `pythonInterface.cpp` 建了 18 个 function 节点（`cigemm`、`cigemmlt_32/8`、`cbatched_igemm`、`cfill_fp32`、`cfill_uint8`、`cget_managed_ptr` 等 12 个 `c*` 名），其余显式定义与全部宏生成函数**未入图**——扫描器对多行签名、宏生成、条件编译块有盲区；上文计数按源码 grep 得出，勿引用不存在的图谱节点。
3. 改内核签名要同步四处：`kernels.cuh` 声明、`kernels.cu` 定义、`ops.cu` 启动器、`pythonInterface.cpp` 导出（宏生成的还要查 `backends/cuda/ops.py:24-66` 的 ctypes 签名表）。
4. 读优化器内核先看 `kernels.cu:915` 或 `:1153` 两个 8-bit 版本——`launch_bounds(256, 3)` 说明每 SM 驻留 3 block 的 occupancy 设计；32-bit 版 `:606/:807` 用 `__launch_bounds__(TH, 1)`（TH=1024，`kernels.cu:11`）。
5. NF4/FP4 数值权威在 `kernels.cu:26-43`（LUT）与 `:110` 起的二分树，且树值来源标注为 `tests/test_functional.py` 的 `test_normal_map_tree`（`:112-113`）——改数值要连测试一起看；同样的树在 `csrc/xpu_kernels.cpp:50` 与 `csrc/cpu_ops.h:278` 各有副本（三处手抄）。
6. 哨兵 `0b01110111` 的含义：两个 4-bit 码字 7，FP4 LUT 里 `0.25f`（`:23`）——非零但小，越界读入不会产生 NaN/inf；SYCL 版 `csrc/xpu_kernels.cpp:215/:220` 同值，跨后端改动需同步。
