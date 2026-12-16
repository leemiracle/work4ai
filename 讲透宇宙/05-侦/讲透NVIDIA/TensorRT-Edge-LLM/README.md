# 讲透 TensorRT-Edge-LLM

NVIDIA/TensorRT-Edge-LLM——NVIDIA 面向边缘设备（Jetson Orin / Thor / DRIVE 平台）的 C++/CUDA/Python LLM·VLM 推理运行时。全链管线：`HuggingFace checkpoint → Python 前端（量化+ONNX 导出）→ C++ 引擎构建器（TRT engine）→ C++ 统一运行时（推理）`。本目录是基于 understand 图谱（2898 节点/6520 边/16 层/16 步导览，validator 0 issues）的全链讲透产物。

## 状态表

| 产物 | 路径 | 状态 | 规模 |
|------|------|------|------|
| 知识图谱 | 仓内 `.understand-anything/knowledge-graph.json` | ✅ 完成 | 2898n/6520e/16 层/16 步，0 issues，fingerprints 1761 文件@1231d641 |
| Onboarding | `onboarding/ONBOARDING.md` | ✅ 完成 | 8 节，边缘 LLM 推理引擎 16 层地图，源码锚 55+ |
| Explain | `explain/01` ~ `explain/06` | ✅ 完成 | 6 篇（Python 前端/量化与 ONNX/CuTe-DSL 内核/C++ kernels/运行时与服务端/测试体系），每篇六节结构、锚 12+ |
| 图谱甄别笔记 | 仓内 `.understand-anything/NOTES-DIGEST.md` | ✅ 完成 | 40 条批阶段源码甄别笔记 |

## 图谱 16 层速览

| 层 | 主题 | 文件数 |
|----|------|--------|
| L01 | 仓库工程根基、文档与打包发布 | 142 |
| L02 | Python 核心库门面与 CLI 工具链 | 37 |
| L03 | Python 模型实现库（30 模型族口径） | 104 |
| L04 | 量化与 ONNX 导出管线 | 28 |
| L05 | Python builder 构建核心与算子桥接 | 50 |
| L06 | builder 模型定义（33 族口径） | 227 |
| L07 | CuTe-DSL kernel 源与 JIT 工具链 | 104 |
| L08 | C++ kernels·注意力与序列算子 | 71 |
| L09 | C++ kernels·MoE 与低精度 GEMM | 61 |
| L10 | C++ kernels·投机解码、权重变换与 JIT 装载 | 72 |
| L11 | C++ 公共基础设施 | 82 |
| L12 | C++ 统一推理运行时 | 163 |
| L13 | TRT 引擎插件与 C++ 构建器 | 69 |
| L14 | 多模态、实验模型与服务端示例 | 191 |
| L15 | C++ 单元测试（GTest） | 169 |
| L16 | Python 测试与 CI 矩阵 | 193 |

## 源码级勘误（文档/直觉 vs 实证，共 11 条）

以下每条均经当前 commit `1231d641` 源码核实（2026-11-13）：

1. **`llmEngineRunner.{h,cpp}` 是幽灵文件**——仓库 `AGENTS.md` 的 Key Files 表列 `cpp/runtime/llmEngineRunner.{h,cpp}` 为 "Core TRT execution engine"，但全仓 `find` 无此文件。TRT 执行核心已由 `cpp/runtime/llmRankRuntime.cpp`（4110 行）+ `cpp/runtime/exec/engineExecutor.cpp`（522 行）承接。文档滞后于架构演进的典型样本。
2. **统一运行时"双 L"甄别**——`AGENTS.md` 称 `llmInferenceRuntime.{h,cpp}` 是 "Unified runtime entry point"；实测该 cpp 仅 281 行，实为多卡协调门面：构造 `ParallelExecutionConfig`（单卡即 `localRanks = {0}`），经 `rootRuntime()`（`llmInferenceRuntime.cpp:112`）返回内部持有的 `LLMRankRuntime`。头文件自述 "internal LLMRankRuntime instances. Single-device execution is represented as a ... rank"（`llmInferenceRuntime.h:54`）。4110 行巨兽是 `llmRankRuntime.cpp`，类名 `LLMRankRuntime`（`llmRankRuntime.h:96`）——"Rank" 指张量并行的 rank，**非拼写笔误**，也不可与 llmInference**R**untime 混读。
3. **模型族计数双口径**——`experimental/builder/models/` 图谱写 "33 模型族"（227 节点），实为 `ls` 行数口径：33 = 31 个族目录 + `__init__.py` + `registry.py`。Python 侧 `tensorrt_edgellm/models/` 为 27 个族目录（图谱 "30 模型族" 口径含共享的 `ops.py`/`linear.py` 等）。引用族数必须注明口径。
4. **巨型内核文件行数口径**——`kernelSrcs/fmha_cutedsl_blackwell/fmha.py` 文件实为 9325 行（"单文件两个 3300+ 行 kernel 类"是类级行数，两个 kernel 类合计占文件大头）；`kernelSrcs/gdn_cutedsl/gdn_prefill_blackwell.py` 文件 5417 行，其中 GDN 单类 4453 行。引用"文件行数"与"类行数"必须分开。
5. **TestConfig 归属错位**——图谱 L16 描述 "根 conftest.py（TestConfig 2533 行）" 把两件事捏合：`tests/conftest.py` 实 550 行（命令行选项/环境配置/远程执行）；`TestConfig` 类在 `tests/defs/config.py:419`，该文件 2533 行（69 方法，CI 矩阵单一事实源）。
6. **tree-sitter 对 `.cu` 全盲区**——scanner 对 CUDA 源几乎零提取，批阶段手工补录 12+ 处（NOTES-DIGEST 实证）：`cpp/kernels/common/argmaxKernel.cu:46` `rowwiseArgmaxKernel` 与 `:104` `invokeRowwiseArgmax`、`contextAttentionKernels/utilKernels.cu` 7 个 `__global__`、`embeddingKernels.cu` 查表/PLE gather 族、`mamba/causalConv1d.cu`、`mamba/selectiveStateUpdate.cu`、`posEncoding/applyRopeWriteKV.cu` applyRope 家族、`moe/fp4SupportKernels/fp4Quantize.cu:380/:442`、`int4WoqGemmCuda.cu:296` `gemm_w4a16_T2`、`int4WoQGemvCuda.cu:96` `gemv_kernel` 等。C++/CUDA 仓的图谱 imports 边主体靠子代理手扫，scanner 自动提取仅数十条。
7. **`step:` 类型保留但零实例**——图谱 schema（file-analyzer 规范）保留 `step:<path>:<name>` 节点类型，本仓最终图谱 step 节点 0 个。实际非 file/class/function 节点：`pipeline` 1（`.github/workflows/security-suite.yml`，permissions 显式最小化 `{}` + SAST 含 c-cpp）、`service` 7（Dockerfile 双份+docs Makefile 等）、`config` 78、`document` 131。
8. **tested_by 边全景**——73 条 tested_by 边全部指向 `file:tests/` 或 `file:unittests/` 前缀（47 个唯一测试目标），无一越界；源端最热是 `experimental/server/config.py`（挂 3 个测试件）与 `parsing/reasoning.py`（测试挂 `test_server_config.py` 而非独立 parsing 测试件——共享测试件归置）。判定 tested_by 目标时用前缀匹配即可全量对账。
9. **XQA vendored 溯源钉版**——`kernelSrcs/xqa/README.md` 明示源码来自 TensorRT-LLM commit `a4b4ed45359167eb6cf3c2100d5d0dcd326bc588`；`mha.cu` 3301 行；本地 `adapt_source.patch` 61 行，两处核心手术：① `__CUDA_ARCH__` 判定列表扩 1210（Thor sm121）与 1010；② 低精度 cache 的 `if constexpr` 直拷分支改为 `#if CACHE_ELEM_ENUM == 0` 预处理裁剪——因为 NVRTC 仍会对死分支做类型检查（`VSlice` 与 `vSliceOrig` 元素宽度刻意不同）。**NVRTC 只在 engine build 期执行**，产物 cubin 由 AttentionPlugin 序列化进引擎，运行时用 CUDA driver API 反序列化装载，正常推理路径不碰 NVRTC。
10. **nvfp4Moe 双插件同 ONNX 面、异权重布局**——`Nvfp4MoePlugin`（SM100/101/110 数据中心 Blackwell，split FC1/FC2，FC1 打包为 64-row up/gate interleave）与 `NvFP4MoEPluginGeforce`（SM12x 消费级 Blackwell，fused，FC1 为 plain `[up_all, gate_all]` concat）**共享同一 11 输入 ONNX 面与属性集**，但消费不同 FC1 布局。`tensorrt_edgellm/models/ops.py:41-56` 注释块钉版；导出期由 `use_geforce_nvfp4_moe()`（`ops.py:89`）按环境变量 `EDGELLM_NVFP4_MOE_TARGET`（默认 sm110）分派；ONNX schema 见 `onnx/onnx_custom_schemas.py:1632`（SM100 系）与 `:1872`（Geforce）。
11. **FMHA/内核是 SM 架构专属**——`.cu` 内核按 SM arch 编译分身；新增 SM 支持须同步更新 `cpp/CMakeLists.txt` 的 FMHA 构建清单与 `cmake/CuteDslFMHA.cmake`（Blackwell+）。XQA patch 扩 1210/1010（见第 9 条）正是同一逻辑在 vendored 源上的落点。

## 阅读路径建议

- 想跑起来：仓根 `README.md` → `docs/source/developer_guide/getting-started/`
- 想懂架构：`onboarding/ONBOARDING.md`（16 层地图）→ `docs/source/developer_guide/software-design/`
- 想读细节：`explain/01-06` 六篇按管线顺序（Python 前端→量化导出→CuTe-DSL→C++ kernels→运行时→测试）
- 想做图谱增量：仓内 `.understand-anything/fingerprints.json`（1761 文件基线）支持变更重扫

*生成于 2026-11-13，基线 commit `1231d641`，图谱 analyzedFiles=1761。*
