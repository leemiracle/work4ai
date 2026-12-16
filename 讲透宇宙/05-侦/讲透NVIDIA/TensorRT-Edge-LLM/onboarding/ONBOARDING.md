# TensorRT-Edge-LLM Onboarding（边缘 LLM 推理引擎 16 层地图）

> 基线：commit `1231d641`，图谱 2898 节点/6520 边/16 层/16 步导览（validator 0 issues，fingerprints 1761 文件）。全部行号锚经源码核实。定位：NVIDIA 面向 Jetson Orin / Thor / DRIVE 边缘平台的 LLM·VLM 推理引擎——从 HF checkpoint 到边缘设备上的 TRT 引擎执行，全链自研（不 trace FX 图、不依赖 torch 运行时）。

## 1. 全景：一条四段管线与 1761 个文件

仓库门面 `README.md`（154 行 16 节）给出的核心管线是理解一切的钥匙：

```
HuggingFace Model → Python Export(量化+ONNX) → C++ Engine Builder(TRT) → C++ Runtime(推理)
```

四段对应四个物理分区：`tensorrt_edgellm/`（Python 前端，L02-L04）、`experimental/builder/`（Python 构建核心+33 族口径的模型定义，L05-L06）、`kernelSrcs/`+`cpp/kernels/`+`cpp/builder/`+`cpp/plugins/`（内核与引擎层，L07-L10、L13）、`cpp/runtime/`（统一运行时，L12）。多模态与实验服务端（`cpp/multimodal/`、`experimental_models/`、`experimental/server/`、`examples/`）构成 L14，测试体系分居 L15（C++ GTest）与 L16（Python CI 矩阵）。

三条贯穿性设计决策（源码可证）：

1. **从 checkpoint 重建而非 trace**：Python 模型库用 ONNX builtin+custom ops 从零实现 LLM 架构，直接读稳定的 HF safetensors 权重（`tensorrt_edgellm/checkpoint/`），绕开 HuggingFace FX 图的不稳定性（AGENTS.md Architecture 节钉版）。
2. **权重低精度是主线**：支持 `fp16/fp8/nvfp4/int4_awq/int4_awq_modelopt/int4_gptq/int8_sq/mixed_precision` 八种精度格式，从 Python 线性层（`tensorrt_edgellm/models/linear.py`，955 行 15 类）到 C++ kernel（MoE Marlin WNA16/INT4 组量化/NVFP4 A16）全栈贯通。
3. **SM 架构特化**：内核按 SM arch 编译分身，CuTe-DSL 源区分 SM100/SM120 数据中心与消费级 Blackwell，vendored XQA 甚至用 patch 扩 arch 列表（见第 6 节）。

仓库治理层（L01）值得先看三件：`AGENTS.md`（200 行 14 节，AI 协作规约，本仓连 agent 行为都成文管理）、`CODING_GUIDELINES.md`（502 行 38 节双语言规范，east-const 风格 `int const x` 强制）、`packaging/size_budget.toml`（发布体积闸门，注释写明历史实测值）——wheel 发布链 `packaging/wheellib/`（config.py 534 行、assemble.py 486 行、payload.py 580 行）把 native 扩展、CuTeDSL 预编译 kernel 归档、OSS 合规摘要组装成发布件。

## 2. Python 前端门面：配置中枢与 CLI 工具链（L02）

入口哲学是"惰性+注册表"：`tensorrt_edgellm/__init__.py` 用 `__getattr__` 惰性加载导出 API，避免重量级依赖在 import 期拖慢 CLI。

- **`tensorrt_edgellm/config.py`（2825 行 54 函数 7 类）**：配置中枢，解析 HF `config.json` 成 `ModelConfig`/`QuantConfig`，含模型类型识别（gemma4/muse/diffusion 等特判）。
- **`tensorrt_edgellm/model.py:227`**：`class AutoModel` + `from_pretrained()`（`:231`）——注册表分发的模型工厂，全前端唯一入口（文件 1263 行）。
- **`tensorrt_edgellm/checkpoint/checkpoint_utils.py`（1235 行）**：RoPE scaling 归一、dtype 映射、LLM 子配置提升；`_safetensors_io` 纯 Python 读写、`_native/load.py`（195 行）做 native 扩展定位+sha256 校验。
- **CLI 六件套**（pyproject.toml 注册）：`tensorrt-edgellm-quantize/export/insert-lora/process-lora/merge-lora/reduce-vocab`，全部落在 `tensorrt_edgellm/scripts/`。
- **LoRA 子系统**：`lora/lora.py`（718 行 24 函数）做 ONNX 图内 MatMul 定位、fp8 DQ 链处理与合并权重写回——运行时插拔之外还有离线合并路线。
- **`dflash.py`**：DFlash 投机解码契约（DFlashVersion/DFlashContract），按架构名解析版本契约。

## 3. Python 模型实现库：27 族目录与共享算子（L03）

`tensorrt_edgellm/models/` 是"从零实现"的主战场：27 个族目录（图谱口径"30 模型族"含共享文件），族谱覆盖 qwen3 全家（qwen3_5/moe/vl/asr/tts/omni/omni_next）、gemma4 文本/视觉/音频、internvl3(_5)、nemotron_h/_omni/3_5_asr、phi4mm、cosmos3(_reasoner)、pi05 机器人策略、diffusion_gemma、alpamayo、muse_glimmer、dflash(_2)、dspark、eagle3 投机头。

四个必读文件构成骨架：

1. **`models/default/modeling_default.py`（1351 行 7 类）**：默认建模基座——RMSNorm/Attention（256 行）/MLP/DecoderLayer/Transformer，QKV 融合与 ONNX 导出面。llama/qwen2 等标准 decoder 直接复用。
2. **`models/ops.py`（2344 行 99 函数）**：共享算子库——attention/fmha 插件调用、fp8/nvfp4/int4 GEMM 分派、MoE grouped GEMM、能力探测。`:41-56` 注释块钉版 nvfp4Moe 双插件分派规则（`use_geforce_nvfp4_moe()` 在 `:89`，custom op 注册在 `:1761` `trt_edgellm::Nvfp4MoePlugin` 与 `:1904` Geforce 变体）。
3. **`models/linear.py`（955 行 15 类）**：LinearBase/Method 体系 + FP16/FP8/NVFP4/INT4/NVFP4-a16 各量化线性实现与 `make_linear` 工厂。
4. **混合架构代表**：`models/qwen3_5/modeling_qwen3_5_text.py`（1687 行）的 `GdnMixer`（312 行）+ GatedAttention 混合骨干；`models/qwen3_moe/modeling_qwen3_moe.py`（1015 行）的 `Qwen3SparseMoeBlock`（485 行 8 方法）专家块；`models/gemma4/modeling_gemma4_text.py`（2433 行 13 类）的混合注意力分派（滑窗/k=v/局部）与 `Gemma4Attention`（333 行）。

MoE、GDN（gated delta net）、Mamba 混合、扩散（diffusion_gemma）、投机头（eagle3/dflash/dspark）五大新兴架构族在此全部有 Python 侧实现——这决定了下游 builder 与 kernel 层的形状。

## 4. 量化与 ONNX 导出：两条变换线（L04）

**量化线** `tensorrt_edgellm/quantization/`：`quantize.py`（1366 行）编排 ModelOpt 校准量化；`quantization_configs.py`（400 行）构造 ModelOpt quant cfg（方法/权重/输入三路条目）；`datasets/__init__.py` 是校准数据集注册表（register/get_dataset/resolve_dataset）；`models/` 内是草稿校准（mtp/eagle3/dflash_draft+attention_scale）与 gemma4/nemotron_h/qwen3 系 patch；`models/layers.py` 提供 RMSNorm/SwiGLUMLP/RotaryEmbedding 校准共享层。

**导出线** `tensorrt_edgellm/onnx/` 三件套：

- `export.py`（1188 行）：`export_onnx`（`:76`）主入口，走 `torch.onnx.export(dynamo=True)`（`:1146`），后处理含 nvfp4 dtype 修复、插件可选输入剥离、零体积 initializer 清理。
- `dynamo_translations.py`（1858 行 51 函数）：custom op → ONNX 的翻译规则层（attention/QSA 插件、fp8/nvfp4 量化 QDQ、MoE）+ `export_encoder` 视觉编码器导出。
- `onnx_custom_schemas.py`：全部自定义算子 schema 字典。注意 `:1629`（SM100 系 split FC1/FC2、64-row up/gate interleave 说明）与 `:1872`（Geforce 变体，"share the 11-input ONNX surface as Nvfp4MoePlugin; FC1 packing convention…"）——nvfp4Moe 双插件共享 ONNX 面、仅 FC1 权重布局不同，是本仓最易踩的导出陷阱（环境变量 `EDGELLM_NVFP4_MOE_TARGET` 控制，默认 sm110）。

## 5. builder 双核：构建原语与 31 族引擎侧定义（L05/L06）

`experimental/builder/` 是 Python→TRT 的桥，两层结构：

**core 骨架（L05，50 文件）**：`core/builder.py` 的 `BuildArgs`（190 行 dataclass）承载全部构建选项，`_TrtLogger` 桥接 TRT 日志；`core/safetensors_np.py` 手写 safetensors 头解析+mmap，避免引入 torch 依赖（builder 是纯 numpy/TRT 环境）；`core/contracts.py`（347 行）定义 Component/SpecRole/ProfileLimits/ComponentSpec 组件契约与构建顺序；`core/artifacts/runtime_artifacts.py` 是 runtime 工件写出主流程。**ops/ 目录 24 个 TRT 算子桥接原语**（audio/embedding/functional/gdn/linear/mlp/module/moe/norm/ragged…），其中 `ops/ragged.py` 的 `RaggedDecoderInputs` 承载 token-major 元数据——ragged 是变长序列的统一输入形态，贯穿插件（`cpp/plugins/utils/raggedPluginMetadata.h`，145 行）到执行器。

**models 族定义（L06，227 节点，仓内最大模型目录）**：31 个族目录（ls 口径 33 行=31 目录+`__init__.py`+`registry.py`），`registry.py` 注册表分发。每族 configuration/modeling/artifacts/weights 四件套。代表：`qwen3_omni_next`（16 节点）与 `qwen3_omni`（15）全模态 Talker-Thinker、`modeling_qwen3_omni_next_text.py`（322 行）的 GatedDeltaNet 混合层+Thinker（152 行）、`cosmos3/configuration.py`（293 行）的 Cosmos3PolicyGeometry（118 行 7 方法）、`dflash/modeling_dflash_draft.py`（301 行）的 ProposalAttention（83 行）、`gemma4/modeling_gemma4_text.py`（501 行）的 Experts（99 行 5 方法）。

注意与 L03 的分工：L03 是"训练权重→ONNX 图"的算子级实现，L06 是"ONNX+权重→TRT 引擎描述"的组件级拼装，同名模型族两处各有一套。

## 6. CuTe-DSL 内核源与 JIT 工具链（L07）

`kernelSrcs/`（104 文件）是 Python 写的 CUDA 内核（NVIDIA CuTe DSL），经 AOT/JIT 编译成 cubin：

- **三大巨型单文件**：`fmha_cutedsl_blackwell/fmha.py`（9325 行，两个 3300+ 行 kernel 类，run() 入口 1235 行）、`gdn_cutedsl/gdn_prefill_blackwell.py`（5417 行，GDN 单类 4453 行含 beta/gate 计算与状态更新全流程）、`ssd_cutedsl`（Mamba2 扫描）。
- **NVFP4 MoE 三套**：`nvfp4_fused_moe_cutedsl`（SM100/SM120）、`nvfp4_a16_blackwell_moe`（A16 混合精度）、`moe_cutedsl`/`nvfp4_moe_cutedsl`；`nvfp4_fused_moe_cutedsl/cute_dsl_utils.py`（461 行）含 `_Pointer` 指针视图（94 行 12 方法）。
- **工具链**：`cutedsl_utils/aot_placeholders.py` 适配 CuTe DSL≥4.7 移除 marker API 后的兼容层（fake tensor 上装 mark_layout_dynamic）；`build_cutedsl_tarballs.sh` 的 `validate_artifact`（106 行）做产物完整性校验；`cuteDSLPrebuilt/` 存预编译产物；`packaging/wheellib/cutedsl.py`（159 行）负责归档校验与 wheel 集成。
- **XQA vendored**：`kernelSrcs/xqa/` 整目录来自 TensorRT-LLM commit `a4b4ed45`（`xqa/README.md` 钉版），`mha.cu` 3301 行，本地 `adapt_source.patch`（61 行）两处手术：`__CUDA_ARCH__` 列表扩 1210/1010；低精度 cache 直拷分支改 `#if CACHE_ELEM_ENUM == 0`（NVRTC 仍类型检查 if constexpr 死分支）。**NVRTC 只在 engine build 期跑**，cubin 由 AttentionPlugin 序列化进引擎，运行时 driver API 装载——正常推理路径零 NVRTC。配套 `jit_utils/gen_cpp_header.py` 把 XQA 源+工程头+CUDA 工具链头烘焙进单个 `pluginJitEmbeddedSources.cpp`，NVRTC 编译全程不触文件系统。

C++ 侧的装载器是 `cpp/kernels/cuteDslModuleLoader.h`（226 行）：RetryableFailure 异常 + AOT cubin 装载/缓存/线程安全接口。`cpp/kernels/gdnKernels/cutedsl_cuda_runtime_library_shim.c` 给老 CUDA 版本补 `cudaLibrary*` API（typedef CUlibrary 兼容层）。

## 7. C++ kernels 三分与公共底座（L08-L11）

`cpp/kernels/` 按主题三分（71+61+72 文件）：

**注意力与序列（L08）**：`contextAttentionKernels`（cuteDslFMHA Runner V1/V2 + utilKernels——tree-sitter 对 .cu 全盲区，7 个 `__global__` kernel 手工补录）、`decodeAttentionKernels`（XQA 解码注意力）、`gdnKernels`（`gdnTreeChunkKernels.h` 125 行：树式验证/回放，`gdnTreeStashNodeBytes` 算 stash 每节点字节布局）、`qsaIndexer/qsaAttention` 稀疏索引、`audioAttentionKernels/gemma4AudioAttention.cu`（`__global__ fusedChunkKernel` 在 L139、launcher 在 L310/L335）、`posEncoding/applyRopeWriteKV.h`（191 行 RoPE+KV 写入）、`embeddingKernels`（查表+PLE gather+多模态索引）、`contextCacheKernels/kvCacheUtilKernels`、`preprocessKernels/imageUtilKernels.h`（340 行音频 fbank/图像预处理）、`mamba`（causalConv1d+selectiveStateUpdate）。通用小件如 `common/argmaxKernel.cu`（`rowwiseArgmaxKernel` :46 / `invokeRowwiseArgmax` :104）也在此层。

**MoE 与低精度 GEMM（L09）**：`moe/moe_marlin/`（WNA16 模板：权重低精度+激活 FP16，`marlin_template.h` 的 barrier_acquire/release 自旋锁式全局同步是关键机制，`kernel_selector.h` 是逐条组合的 if-else 模板参数枚举器）、`moe/fp4SupportKernels/fp4Quantize.cu`（`quantizeRoutedToFp4LinearSfKernel` :380 / `buildLayoutAndQuantize...DecodeKernel` :442）、`moe/` 路由 kernel（topk/softmax/sigmoidGroup）、`int4GroupwiseGemmKernels`（`int4GroupwiseGemm.h`：kGemmCtaN=128 N 对齐、kGemvMaxM=6 模板实例 M=1..6，插件按 M/N 分派 GEMM/GEMV）、`nvfp4A16BlackwellMoe/nvfp4A16BlackwellMoeJitCompiler.h`（JitKey/JitDigest/JitKernel 三数据类）。

**投机解码+权重变换+JIT（L10）**：`speculative/` 29 节点——`dsparkKernels.cu`（1642 行）把论文的置信度调度机制 kernel 化：`kSPSDraftCost=0.50F` 等 SPS 成本常量（:41-44）、`dsparkConfidenceKernel`（:656，置信度打分含 Markov 权重分支）、`dsparkThresholdProposalLengthsKernel`（:696，Θ=τ·SPS 阈值→提议长度）、launch 族的批式入口（:1344）；eagle 接受/驱逐（`eagleUtilKernels.h` 319 行 AcceptLengthBudgets）、`ddtreeKernels.h`（148 行 DDTreeBuildInputs/Outputs/Params 三 POD）、dflash2 候选选择+分组动态卷积。`weightsTransform/` 28 节点做 fp16/nvfp4/int4 线性与 MoE 权重布局变换（与 Python 侧 repacking 呼应）。

**公共底座（L11）**：`common/tensor.h`（451 行：Coords 多模态坐标+Tensor dtype/shape/内存描述双类，RAII GPU/CPU 张量）、`common/logger.h`（414 行：EdgeLLMLogger+ScopedFunctionTracer）、`common/pagedKvTypes.h`（pagesPerSlot/resolveKvCacheCapacity/SWA 私有页与池页下限等 7 个容量计算）、`tokenizer/unicodeData.cpp`（7082 行，仓内最大单文件——tokenizer 的 Unicode 规范化表）、`scheduler/`（requestCoordinator/requestEngine/commandQueue/batchCompatibility——请求协调与批兼容性）、`sampler/sampling.cu` GPU token 采样、`profiling/` NVTX 计时、`chatTemplate/` inja 模板引擎驱动（模板语法执行在 `3rdParty/inja`）。

## 8. 运行时·插件·多模态·服务端·测试（L12-L16）与上手路径

**统一运行时（L12，163 节点）**——先破一个误区：`cpp/runtime/llmInferenceRuntime.cpp` 只有 281 行，它是多卡协调门面（构造 `ParallelExecutionConfig`，单卡即 localRanks={0}，`rootRuntime()` 在 :112 返回内部 LLMRankRuntime）。真正的巨兽是 `llmRankRuntime.cpp`（**4110 行，class LLMRankRuntime，llmRankRuntime.h:96**——"Rank"=张量并行 rank，非笔误）：`handleRequest()`（`llmRankRuntime.h:304`）是全仓唯一推理入口，内部 GenerationSession（:158）继承 GenerationBoundary；循环前（验证/上下文填充）与循环后（drained-batch 检查/context-cache 收尾）拆成独立段（:364/:372）。**非线程安全**是显式契约（头注释 :89-90：调用方须串行化，handleRequest 仅防御性拒绝重叠调用）。子系统：`decoding/` 可插拔 DecodingStrategy（`decodingStrategy.h:52` 枚举、:159 基类；8 个实现——vanilla(:27)/eagle(:34)/mtp/gemma4MTP/dspark/dflash/blockDiffusion/guided，`decoderRegistry` 注册分发）、`state/` 48 节点（`decodingInferenceContext.h` 326 行序列/token 状态中枢、`kvPageTable.h` 201 行、boundedSwaKVPageManager 分页池、contextCache 系统提示缓存 17 测试件族、loraManager）、`exec/engineExecutor.cpp`（522 行）+raggedBatchBuilder+tensorRegistry、`config/llmEngineConfig.h`（398 行 100+ 字段：diffusion/PLE/deepstack/dual-rope/DSpark heads 全量）、`config/deploymentConfig.h`（181 行 SpecDecode 三层配置面）、`hybridCacheManager.h`（286 行）、`multiDevice/` 张量并行 NCCL、`qwen3OmniTTSRuntime.cpp`（5152 行，仓内第二大 .cpp——Omni TTS 专用运行时）。

**插件与 C++ 构建器（L13，69 节点）**：`cpp/plugins/` 24 个插件目录组成 `NvInfer_edgellm_plugin` 动态库（共享库而非静态——TRT 动态加载插件）：attention/qsaAttention/gemma4Audio/gatedDeltaNet/vitAttention 注意力系、nvfp4MoePlugin+nvfp4MoePluginGeforce+nvfp4A16Moe+nvfp4A16BlackwellMoe+fp16Moe+int4Moe 六个 MoE 插件（双 nvfp4 见第 4 节勘误）、int4GroupwiseGemm(V2)/nvfp4A16Gemm、allReduce/fusedNvfp4GemmAllReduce、dflash2 系、layerNorm/rmsNorm/qkvConcat。共享基建 `utils/pluginUtils.h`（181 行序列化/属性辅助）。`cpp/builder/`：`llmBuilder.h`（639 行：LLMBuilderConfig 281 行 13 方法 JSON 序列化 + LLMBuilder 276 行 32 方法 + RaggedProfile）主线，`audioBuilder.h`（17 方法）/`visualBuilder.h`（10 方法）多模态支线。

**多模态与实验（L14，191 节点）**：`cpp/multimodal/` 36 个 Runner 文件（h/cpp 成对，约 13 个 runner 类）挂在 `common/multimodalRunner.h`（225 行）基类下——视觉/音频双引擎上下文、preprocess/infer/getDeepstackFeatures 虚接口；`qwen2/qwenViTRunner.h`（322 行，30+ 虚方法）服务 Qwen3VL/Cosmos3 多族。`experimental_models/`（cosmos3 世界模型 25 节点、pi05 机器人策略 24、nemotron3_5_asr 7，各自带 cpp/builder 子链）。`experimental/server/` 是 OpenAI/Anthropic 兼容服务端：`api/serving_chat.py`（678 行 OpenAIServingChat 单类覆盖 prepare/parse/stream）、`api/anthropic_compat.py`（20 个纯函数转换器）、`media/video_sampling.py`（Qwen2.5/Qwen3d/InternVL/Nemotron/Muse 五模型族差异化采样契约）、`parsing/tool_calling.py`（`_JsonScanner` 手写状态机保证流式与整体解析等价）、`runtime/engine.py`（2503 行 LLM 类：checkpoint 加载/IFB/多模态/请求生成全生命周期，Python↔C++ 桥经 `_convert_messages_to_cpp`）。`examples/accuracy/` 的 `edgellm_dataset.py`（316 行 EdgeLLMDataset 259 行）是全部评测数据集公共父类。

**测试体系（L15/L16）**：C++ 侧 `unittests/` 167 节点（147 个 GTest 文件，kernels 逐算子到 runtime state/plugins 全覆盖；`support/substituteEngine.h` 706 行替身引擎、`qsaIndexer/qsaIndexerReference.h` 381 行 CPU 参考实现），ctest `--parallel` 运行（嵌入式板去 parallel——显存受限）。Python 侧 `tests/`：`conftest.py`（550 行命令行选项/EnvironmentConfig/RemoteConfig/终端摘要）、`tests/defs/config.py`（**2533 行，TestConfig 类 :419，69 方法——模型矩阵/任务类型/参数规格/量化目标/精度基线的单一事实源**）、`defs/utils/command_execution.py`（1067 行 24 函数构建/推理/基准命令执行与基线回归）、`python-unittests/` 84 件（attention plugin/native/utils 三线，`test_plugin_base.py` 480 行 PluginRunner 封装引擎构建到断言全流程）、`test_lists/` **50 份 YAML** 按 GPU 平台参数化（l0_e2e_a30/b100/orin/thor/drive_thor/rtx5090/spark/super_thor/trtrtx）。测试参数格式 `ModelName-Precision-[LmHeadPrecision-]MaxSeqLen-MaxBatchSize-MaxInputLen-[Additional-Params]`，优先级 l0（MR 触发）/l1（手动 L1=true）分层；模型变更的验收形状是 export→build→inference 全链（export-only 只算冒烟）。

### 上手路径（新人三天计划）

1. **Day1 读管线**：`README.md` → `AGENTS.md`（协作规约）→ `docs/source/developer_guide/getting-started/` 跑通构建（`cmake -DTRT_PACKAGE_DIR=...`，submodule 先 init）→ 用 `tensorrt-edgellm-quantize`+`tensorrt-edgellm-export` 导一个小模型。
2. **Day2 读运行时**：从 `cpp/runtime/llmRankRuntime.h` 的类注释与 `handleRequest()`（:304）入手，跟一个 GenerationSession 生命周期，再按需下钻 `decoding/` 的 DecodingStrategy 与 `state/decodingInferenceContext.h`。
3. **Day3 改一处**：加量化格式看 `models/linear.py`+`quantization_configs.py`；加模型族看 `models/`（Python）+`experimental/builder/models/`（引擎侧）双份四件套；改 kernel 记住 `.cu` 的 tree-sitter 盲区与 SM 特化清单（`cpp/CMakeLists.txt` FMHA 列表+`cmake/CuteDslFMHA.cmake`）。

三条红线（AGENTS.md）：TRT_PACKAGE_DIR/LLM_SDK_DIR 环境变量必设；pre-commit 会就地改文件（改完须重新 stage）；preference 永远是 export→build→inference 全链验证。

---

*字数口径：正文不计空格约 5800 字。行号锚 60+（全部 2026-11-13 于 commit 1231d641 核实）。配套：`../README.md`（状态表+11 条勘误）、`../explain/01-06`（六篇专题精讲）。*
