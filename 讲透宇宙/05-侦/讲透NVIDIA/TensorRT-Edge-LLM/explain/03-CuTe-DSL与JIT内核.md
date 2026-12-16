# 03 · CuTe-DSL 与 JIT 内核

## 角色定位

`kernelSrcs/`（104 文件）是仓内最"异质"的一层：用 **Python（NVIDIA CuTe DSL）写的 CUDA 内核源码**，经 AOT/JIT 编译成 cubin 供 TRT 插件调用。它让性能关键 kernel 的迭代保持在 Python 工具链内，同时产出二进制与 C++ 侧（`cpp/kernels/cuteDslModuleLoader.h`，226 行，RetryableFailure+AOT cubin 装载/缓存/线程安全接口）对接。覆盖 fmha/gdn/ssd(Mamba2)/qsa 稀疏注意力/NVFP4 MoE 三套/marlin WNA16/f16/int4/gemm/layernorm/rmsnorm 等家族。

## 内部结构

- **三大巨型单文件**：`fmha_cutedsl_blackwell/fmha.py`——文件 9325 行，含两个 3300+ 行的 kernel 类，run() 入口 1235 行；`gdn_cutedsl/gdn_prefill_blackwell.py`——文件 5417 行，GDN 单类 4453 行，覆盖 beta/gate 计算与状态更新全流程；`ssd_cutedsl` Mamba2 扫描。
- **NVFP4 家族三套**：`nvfp4_fused_moe_cutedsl`（区分 SM100/SM120）、`nvfp4_a16_blackwell_moe`（激活 FP16 混合精度）、`nvfp4_moe_cutedsl`；`nvfp4_fused_moe_cutedsl/cute_dsl_utils.py`（461 行 13 函数）提供 CUDA 上下文管理、dtype 映射与 `_Pointer` 指针视图（94 行 12 方法）。
- **XQA vendored**：`xqa/` 整目录来自 TensorRT-LLM commit `a4b4ed45359167eb6cf3c2100d5d0dcd326bc588`（xqa/README.md 钉版），核心 `mha.cu` 3301 行。
- **工具链**：`cutedsl_utils/aot_placeholders.py`（适配 CuTe DSL≥4.7 移除 marker API——在 fake tensor 上安装 mark_layout_dynamic/mark_compact_shape_dynamic 的共享兼容层）；`gemm_cutedsl/common.py`（row-major 2D/3D 张量构造与动态维度标记）；`build_cutedsl_tarballs.sh`（shell 函数化组织，`validate_artifact` 106 行产物完整性校验，cleanup 走 trap）；`cuteDSLPrebuilt/` 预编译产物目录。

## 外部连接

向上被 `cpp/plugins/` 的 TRT 插件消费（nvfp4MoePlugin 系、gatedDeltaNet、attention 系）；向下经 `packaging/wheellib/cutedsl.py`（159 行）做归档校验并集成进 wheel。XQA 是特例：**NVRTC 只在 TensorRT engine build 期编译**，产物模块字节由 AttentionPlugin 序列化进引擎，运行时用 CUDA driver API 反序列化装载——正常推理路径零 NVRTC（xqa/README.md）。配套 `jit_utils/gen_cpp_header.py` 把 XQA 源、两个工程头（common/cudaMacros.h、kernels/decodeAttentionKernels/xqaKernelTypes.h）与 CUDA 工具链头烘焙成单个生成的 `pluginJitEmbeddedSources.cpp`，每个文件作为虚拟头交给 nvrtcCreateProgram，NVRTC 编译全程不触文件系统。

## 数据流

双路线：**AOT 路线**——build_cutedsl(_tarballs) 离线编译成归档 → wheel 携带（cuteDSLPrebuilt）→ 运行时 `cuteDslModuleLoader.h` 装载 cubin；**JIT 路线**——引擎构建期 NVRTC 现场编译（XQA 模式），序列化进引擎持久化。C++ 侧 traits 技法见 `cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h`（用函数签名反推结构体类型，适配 AOT 导出器每变体独立命名）；老 CUDA 由 `cpp/kernels/gdnKernels/cutedsl_cuda_runtime_library_shim.c` 补 cudaLibrary* API（typedef CUlibrary 兼容层）。

## 设计决策

- **Python 写 kernel 的代价与收益**：迭代速度与 CuTe 布局抽象换 9000 行单文件的维护负担——fmha.py 的 run() 1235 行入口是"一个类吃掉全部变体分派"的极端形态。
- **XQA 选 vendored+patch 而非重写**：`adapt_source.patch` 仅 61 行、两处手术——①`__CUDA_ARCH__` 判定列表扩 1210（Thor）与 1010；②低精度 cache 的 `if constexpr` 直拷分支改 `#if CACHE_ELEM_ENUM == 0` 预处理裁剪，因为 **NVRTC 仍会对死分支做类型检查**（VSlice 与 vSliceOrig 元素宽度刻意不同）。这是 JIT 编译器语义差异倒逼源码手术的罕见样本。
- **嵌入头而非读文件系统**：gen_cpp_header 的烘焙方案消灭了 NVRTC 对部署环境 CUDA 头的依赖——缺头时报 "catastrophic error: could not open source file"，解法是把头加进 REQUIRED_CUDA_HEADERS/OPTIONAL_CUDA_HEADERS。

## 新人提示

改 kernel 前先分清 AOT 还是 JIT 路线，验证命令不同（XQA 单测：`./build/unittests/unitTestKernelsAttention --gtest_filter=XQAAttentionDecodingTest.*`）。cubin blob 禁止入库（xqa/README.md 明令）。升级 CuTe DSL 版本先看 `aot_placeholders.py` 的兼容层是否仍需要。fmha.py/gdn_prefill_blackwell.py 是"文件行数≠类行数"口径陷阱的重灾区（9325/5417 行文件里藏着 3300+/4453 行的类）。

---
*基线 commit 1231d641；锚 17 处。*
