# 06 · floating-point-emulation 线：Ozaki 三变体融合阶梯与位域 slicing

## 角色定位

`tutorials/floating-point-emulation/` 教 Ozaki 方案：把一个 double 切成多个单字节切片（int8/uint8）用整数运算精确累加，在无原生 FP64 的硬件（或 FP64 慢 32 倍的消费卡）上仿真双精度 matmul。结构四段：01 引入、02 matmul 基础+cuBLASDx 设备端、03 章**三变体融合阶梯**（主线）、04 章挑战 SYRK 改造。它的独特运行形态：Compose 只跑单个 nsight Streamer 无 ncu（brev/docker-compose.yml:60），全部 C++ 由 notebook 现场生成现场编译。

## 内部结构

**三变体 = .inc 片段集合的收敛**。每变体目录（cpp/2a_unfused_emulation/ 等）只有三个静态文件：dgemm_emulation.cu（主入口 362/367/356 行）+emulation_kernels.hpp（骨架 89/88/87 行）+slicing.hpp（221 行三份相同）。骨架尾部 include 学员要写的片段——03.01-UnfusedEmulation.ipynb 的 cell 7-12 用 `%%writefile` 依次生成 parameters/cublasdx_config/igemm_kernel/slice_coordination/epilogue_config/epilogue_kernel 六个 .hpp.inc，骨架 2a_unfused_emulation/emulation_kernels.hpp:86-87 再 include 它们：

- **2a 未融合**：include igemm_kernel.hpp.inc（2a_unfused_emulation/emulation_kernels.hpp:86）+epilogue——切片、整数 matmul、精度重组是分立 kernel+中间 tensor 落显存。
- **2b 部分融合**（与 2a 的 diff 仅一行）：2b_partially_fused_emulation/emulation_kernels.hpp:86 换成 fused_kernel.hpp.inc——切片与 igemm 融合，epilogue 仍独立。
- **2c 全融合**（比 2b 再删一行）：2c_fully_fused_emulation/emulation_kernels.hpp:86 起删掉 epilogue include——全管线单 kernel，epilogue 概念消失。

骨架共性：emulation_kernels.hpp:21-22 的 `max_reduce_kernel`（求切片数所需的范数上界）与 emulation_kernels.hpp:59-60 的 shift/切片 kernel 模板（BlockSize/Slices/SliceMatrix 模板参数+`__launch_bounds__`）。

**slicing.hpp 位域核心**（221 行，2a/2b/2c 与 04 章 3a 各一份）：2a_unfused_emulation/slicing.hpp:27-34 的 `union double_structure { double d; struct { mantissa_lo:32; mantissa_hi:20; exponent:11; sign:1; } }` 直接以位域命名 FP64 各段；slicing.hpp:37 的 bias=1023；slicing.hpp:43 `get_width()`（带符号类型有效位 N-1）；slicing.hpp:55-61 `rz_width` 双重载（规格化后整部位宽）；slicing.hpp:136 的 `slices_from_fp64(val, exponent_shift)` 是切双精度主函数（slicing.hpp:164-170 按 uint8_width 逐片右移，int8 与 uint8 交替取有符号切片）；slicing.hpp:25 的 SLICING_FUNCTION 宏统一 `__host__ __device__ __forceinline__`。04 章挑战目录 04-Challenge-Exercises/cpp/3a_fused_syrk_emulation/ 复用同款 slicing.hpp，其 fused_kernel.hpp.inc 以 `__grid_constant__` 传 pipeline 对象，与其余五个 .inc 拼装主入口 syrk_emulation.cu。

**Python 对偶**：utilities/python/emulation_slicing_impl.py:14 的 `get_slice_kernel(SliceMatrix, Slices, BlockSize)` 把闭包参数 jit 成 numba device 函数（emulation_slicing_impl.py:19 `slices_from_fp64` 处理 denormal 补偿-52）；emulation_slicing_impl.py:77 调用点对 in_tensor 逐元素切片。utilities/python/emulation_utils.py 全部用 `x.view(np.int64)` 位重解释实现零拷贝位域操作（与 C++ union 等价）。utilities/python/common_cuda.py 探测 compute capability 设 LOCAL_ARCH 后 `cmake -B build` 配置整个 C++ 项目。cpp_source/include/ 的支撑：cpp_source/include/cuda_utilities.hpp 的 CUDA_CHECK_AND_EXIT 统一错误出口；cpp_source/include/numerical.hpp 的 convert 按实/复四路径 constexpr 转换；cpp_source/include/performance_measurement.hpp 的 measure 类用 cudaEvent 计时（先热身再多次取平均）；cpp_source/include/reference/cublaslt_runner.hpp 提供 cuBLASLt 参考对照（命名空间是 example 非 tutorial——cuBLASDx 示例改造血统）。

## 外部连接

上游：cuBLASDx（设备端 BLAS，02 章+04 章 SYRK）、CUTLASS/cute（tensor_helpers.hpp 用 cute::Int 编译期 layout）、numba.cuda/cuda.coop（Python 线，block_reduce 联编）。下游：events/sca_2026/MathDx_Ozaki-I_Tutorial.pdf 是该线的会议讲义版；benchmark.py 的控制反转框架（内核以函数值注入）服务 02-04 全部章节。

## 数据流

教学闭环：notebook 讲解 → `%%writefile` 生成/修改 .inc 片段 → common_cuda.py 跑 cmake+ninja 编译 dgemm_emulation.cu（骨架 include 学员片段）→ 运行对 cuBLASLt 参考验收精度（cpp_source/include/reference/check_error.hpp 按 fp8/bf16/float 分档容差）→ performance_measurement.hpp 或 utilities/python/common_cupy.py/common_numba.py 的 event 计时出性能。C++ 与 Python 双轨对照同一算法，benchmark_dgemm_2_3（utilities/python/benchmark.py，docstring 误标 Exercise 2.4）等驱动器可横跨两轨。

## 设计决策

- **骨架+学员片段分离**：静态三件套（.cu/.hpp/slicing.hpp）入仓、易编译的空位 .inc 由 notebook 生成——仓库保持可构建，notebook 保持交互，两边以 include 缝合。
- **融合阶梯用 include 集合表达**：2a→2b→2c 的全部结构差异是两行 include 的增删，学员 diff 一眼看清「融合消除了哪个 kernel」；比三份完整代码去重好得多。
- **位域 union 而非位移函数**：slicing.hpp:27-34 一次定义、host/device 通用，Python 侧 view(int64) 位重解释等价对偶——跨语言同一心理模型。
- **单 Streamer 无 ncu**：此线性能结论主要靠计时与 nsys 时间线（nsys_breakdown），省掉 ncu 服务是刻意裁剪。

## 新人提示

跑章节前先看 notebook 里 %%writefile cell 是否已执行（.inc 缺失时 cmake 会报 include 失败）；对照三变体用 `diff` 三份 emulation_kernels.hpp 即可；04 章起步建议先读 04-Challenge-Exercises/cpp/3a_fused_syrk_emulation/cublasdx_config.hpp.inc（BLAS 类型与精度配置）；slicing 的 int8/uint8 交替是 Ozaki 精度关键，调参勿把带符号切片换成全 uint8。
