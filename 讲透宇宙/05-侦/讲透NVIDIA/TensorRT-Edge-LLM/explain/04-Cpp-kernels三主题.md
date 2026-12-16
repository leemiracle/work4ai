# 04 · C++ kernels 三主题：注意力 / MoE 低精度 GEMM / 投机解码

## 角色定位

`cpp/kernels/` 按**主题三分**：**注意力与序列**（context/decodeAttention、gdn、qsa 系、posEncoding、embedding、mamba）、**MoE 与低精度 GEMM**（moe_marlin、fp4SupportKernels、int4GroupwiseGemmKernels、nvfp4A16 系）、**投机解码与权重变换**（speculative/ 29 节点、weightsTransform/ 28 节点）。它们是 `cpp/plugins/` 与 `cpp/runtime/` 的算子弹药库——插件做 TRT 面包装，kernel 做真计算。

## 内部结构

**注意力线**：`contextAttentionKernels/`（cuteDslFMHA Runner V1/V2 + utilKernels——7 个 `__global__` 与 3 个 launcher 手工补录）；`decodeAttentionKernels/` XQA 解码注意力（源在 kernelSrcs/xqa，见 03 篇）；`gdnKernels/gdnTreeChunkKernels.h`（125 行：MtpLayerInfo+`gdnTreeStashNodeBytes` stash 每节点字节布局，树式验证/回放 kernel）；`qsaIndexer/qsaAttention` 稀疏索引；`gemma4AudioAttention.cu`（`__global__ fusedChunkKernel` :139、launchGemma4AudioAttention :310）；`posEncoding/applyRopeWriteKV.h`（191 行 RoPE+KV 写入接口）；`embeddingKernels.cu`（查表/PLE gather/多模态索引）；`mamba/`（causalConv1d.cu+selectiveStateUpdate.cu）。

**MoE/低精度 GEMM 线**：`moe/moe_marlin/marlin_template.h`——WNA16 语义=权重低精度+激活 FP16，`barrier_acquire/release` 自旋锁式全局同步是关键机制；`kernel_selector.h` 逐条组合的 if-else 选择器（Marlin 模板参数空间枚举惯用形态）；`moe/fp4SupportKernels/fp4Quantize.cu`（quantizeRoutedToFp4LinearSfKernel :380、buildLayoutAndQuantize...DecodeKernel :442）；路由 kernel（moeTopkSoftmax/moeSigmoidGroupTopk——后者是 DeepSeek 式 n_group/topk_group 分组路由）；`int4GroupwiseGemmKernels/int4GroupwiseGemm.h`（kGemmCtaN=128 N 对齐约束、kGemvMaxM=6 即模板实例 M=1..6，插件按 M/N 分派 GEMM/GEMV 两 kernel）；`nvfp4A16BlackwellMoe/nvfp4A16BlackwellMoeJitCompiler.h`（JitKey/JitDigest/JitKernel 三数据类）+ JitRunner.h（43 行 7 方法）。

**投机解码线**：`speculative/dsparkKernels.cu`（1642 行）——置信度调度的 kernel 化：kSPSDraftCost=0.50F/kSPSVerifyBaseCost=1.00F/kSPSVerifyTokenCost=0.45F/kSPSAcceptCost=0.02F 四成本常量（:41-44），`dsparkConfidenceKernel`（:656，hidden×confidenceWeight 打分含 Markov 权重分支 confidenceWithMarkov）、`dsparkThresholdProposalLengthsKernel`（:696，Θ=τ·SPS 机制：按成本模型把置信度阈值换算成提议长度）、批式 launch 入口（:1344）；eagle 接受/驱逐（eagleUtilKernels.h 319 行 AcceptLengthBudgets、batchEvictKernels.h KVLayerInfo）；`ddtreeKernels.h`（148 行 DDTreeBuildInputs/Outputs/Params 三 POD：nodeTokenIds/parentIds/ancestorMask）；dflash2 候选选择+分组动态卷积；`weightsTransform/` 做 fp16/nvfp4/int4 线性与 MoE 权重布局变换（与 Python repacking 呼应）。

## 外部连接

插件层（cpp/plugins/ 24 目录）直接消费：Nvfp4MoePlugin 系吃 fp4Quantize+nvfp4 cutedsl、int4GroupwiseGemmPlugin(V2) 吃 int4 kernel、attention 系吃 context/decodeAttention；multimodal 另消费 embeddingKernels 与 preprocessKernels/imageUtilKernels.h（340 行）。

## 数据流

以 MoE 前向为例：hidden → 路由 kernel（topk softmax 或 sigmoid group topk）→ fp4Quantize 量化激活 → marlin/cutedsl MoE GEMM（WNA16）→ 聚合。投机解码：draft hidden → dsparkConfidenceKernel 打分 → ThresholdProposalLengthsKernel 定提议长度 → ddtree/eagle 做树构建与接受判定。

## 设计决策

- **WNA16（Weight-low-precision Activation-16bit）是家族命名法**：marlin_moe_wna16 与 nvfp4A16 共享"权重低精度+激活保 FP16"哲学——边缘显存紧张下激活精度的收益权重高于权重精度损失。
- **模板空间用 if-else 枚举而非工厂**：kernel_selector.h 的逐条组合形态维护成本高但编译期全特化，边缘部署不引入运行时分派开销。
- **dspark 的成本模型进 kernel 常量**：SPS 四常量硬编码在 dsparkKernels.cu:41-44，说明"每 token 成本"是调度的第一性参数，与论文 Θ=τ·SPS 机制一一对应。

## 新人提示

`.cu` 文件有 tree-sitter 全盲区——检索 `__global__`/launcher 须直接 grep 源码（本图谱批阶段手工补录 12+ 处）。新增 SM 支持要同步 `cpp/CMakeLists.txt` FMHA 构建清单与 `cmake/CuteDslFMHA.cmake`。int4GroupwiseGemm 的 M>6 会掉到 GEMM kernel（kGemvMaxM=6）——性能排查先看 M 维分布。unittests/cpp/kernels/ 有逐算子 GTest（qsaIndexerReference.h 381 行 CPU 参考实现是调参利器）。

---
*基线 commit 1231d641；锚 20 处。*
