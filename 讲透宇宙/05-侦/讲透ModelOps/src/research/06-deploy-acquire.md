# 06 · 部署与获取（编译/转换 · 推理引擎 · 分布式训练 · KV 压缩 · 网关路由 · 模型获取）（深研卡）

> 核实日期 2026-11-28 · 素材：`research/_views/06.tsv`（37 行 = resolved 合并后；§3 括号数 39 为合并前对照）/ 本地仓 33 个（symlink 23 + clone 10）/ DeepWiki 单元：EXISTS 既有 23 + TRUE_100 本线新 4 / repo-docs 本线新 6 · 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断

> **审收记录（主会话 glm-5.4 · 2026-11-28 07:3x）**：按 `TASKBOOK-C.md` §6 通过。①全景表 37 行 == 视图 37 行，★/许可/推送日/本地形态/知识产物逐格一致，仅 Megatron-LM、Colossal-AI 两行与 §4.2 表 Megatron-LM 行「+图谱」误标（视图 graph 列为空、盘上无 knowledge-graph.json）已删；头部计数更正（symlink 23 + clone 10 / EXISTS 23 / repo-docs 6）。②引用清单 20 条 arXiv 对 `_raw/c/06/` 原始响应全中（标题+首作者），现场重抓 21 个 abs 页落 `_raw/review/06/`：年份更正 2 篇（2304.11277 2022→2023；1810.03993 2019→2018 首版、FAT* 2019）；H2O「NeurIPS 2023」abs 页无 venue 字段，改为仓描述自述 ⚠️。③仓内锚 207 处（字面去重 107）全量回源、未解析 0：行号更正 2 处（TRT-LLM `LICENSE:2`→`:3`；「LICENSE 第 1-3 行」→第 3 行）；内容更正——Optimum README 无 Graphcore（后端表 :44-51）、命令行导出在 :78 而非 :28；Megatron-LM 许可不是「NVIDIA 专有条款」而是 BSD-3-Clause 式全文（`LICENSE:3-26`）、API=Other/NOASSERTION；视图 license=none 实为六仓，补 pytorch（BSD-3 式）与 onnxruntime（MIT）；「1.0 后转 Rust 内核」改锚 GitHub desc；裸 README/短路径锚补仓前缀 52 处（`_fully_shard.py`/`fully_sharded_data_parallel.py`→pytorch 全路径、`convert_hf_to_gguf.py`→llama.cpp、`radix_cache.py`→sglang、`enable_streaming_llm.py`、LiteLLM `router.py`/`LICENSE`、Hub `hf_api.py`、Kong/Portkey/Helicone/H2O/IREE/Megatron/DeepSpeed/ColossalAI/TGI/MII 的裸 README 行号）；§6.2→§6.1 交叉引用；全景 Megatron-npu 备注与 §4.2/§8-2「未证实」口径对齐；§10 来源段锚计数 24→207。④勘误 8 条核过（Gitee 两探 404、Ascend/Megatron-LM API 原件在 `_raw/c/06/`）。⑤33 本地仓零新脏（16 仓脏项均为既有产物，最新 mtime 11-18 07:45，早于工人窗口）。**审收补核**（原件同落 `_raw/review/06/`，已回写 §0/§2.2/§6/§8/§9/§11）：Magpie「调度台」官方仓 = `yetone/magpie`（GitHub API 200 + ls-remote 双证：★42518，Go，MIT，2026-09-23 建、11-27 仍推；工人所引 ai-tldr 工具页 JSON-LD 即此 slug，该页原件工人未存、审收重抓存档），同名异物结论维持，入 A 阶段补录；onnxruntime：PyPI 最新 1.32.0（2026-11-13 发版，包仍在维护），`microsoft/onnxruntime`、`microsoft/onnxruntime-genai` 与 README 所链 `onnxruntime` org 两仓共四 slug 经 gh-proxy ls-remote 均不可达（对照 `onnx/onnx` 正常），归因仍无证据；Gitee API v5 两探 403 限流，Megatron-npu 主托管地维持 ⚠️。
> 元数据来源：视图 TSV（A 阶段 2026-11-27/28 核实）；本卡新增一手核实 = ls-remote/API 复核 + 仓内锚 + arXiv abs 页（原始响应 `_raw/c/06/`）。

## 0. 结论速览（5 条以内，决策者 30 秒读完）

1. **部署栈三层不可混谈**：交换格式（ONNX/GGUF）≠ 编译/图优化（TVM/IREE/MLC）≠ 厂商运行时（TensorRT/onnxruntime）。LLM 时代 ONNX 被引擎「直载 Transformers 权重」路线架空，GGUF 以「权重+量化+架构元数据」轻格式赢下端侧（`gguf-py/gguf/constants.py:10`）；TensorRT 11.X 收紧到强类型+显式量化（README:5-9）。
2. **推理引擎六大技术已成基线，竞争焦点移到 PD 分离+大规模 EP+新硬件**：PagedAttention/连续批处理/前缀缓存（vLLM 已默认开 `vllm/config/cache.py:257`）是 2023 遗产；2025-26 的战场是 PD 分离（三家 README 实证）与 Blackwell/TPU 适配。引擎整合中：TGI 归档自荐 vLLM/SGLang（TGI README:2-4），DeepSpeed-MII 停更 17 个月且基准失真（README:36 为 2024-01 口径）。
3. **训练三栈按通信-显存权衡分工，无互换性**：Megatron（TP/PP/EP/CP，五并行+FP8/FP4 README:20）重拓扑、ZeRO/FSDP 重切分（FSDP2 组合式 API `pytorch/torch/distributed/fsdp/_fully_shard/_fully_shard.py:102` 为 torch 原生主推）。Megatron-npu「主托管在 Gitee」未获证实（11-28 两探 404），GitHub 镜像 ★2 止于 2023-12——国产硬件复现先做渠道尽调。
4. **KV 压缩学术仓全停更、实现已进引擎**：本线 4 仓（StreamingLLM/H2O/Quest/SnapKV）pushed 全在 2024-07~2025-07，谱系收编为引擎配置项（vLLM README:34）；旧基准声明（H2O 29× 对 2023 基线）不可再引。学习型路由同理：RouteLLM 停更 2 年+，LiteLLM 默认策略是 simple-shuffle 随机——成本路由必须显式配置（`litellm/router.py:106,156`）。
5. **事件与悬案**：microsoft/onnxruntime 远端不可达已 5 证（11-27 三证 + 11-28 本卡 ls-remote/API 两证，`_raw/c/06/`），**原因未证实、不猜**，以 PyPI/官网为可用性判断源（审收补核 11-28：PyPI 最新 1.32.0，2026-11-13 发版，包仍在维护；归因仍无证据）；Magpie「调度台」官方仓经审收补核定位为 `yetone/magpie`（★42518，Go，MIT；同名异物成立，§6.1），入 A 阶段补录。


## 1. 问题地图

一个模型从训练完成到「被用起来」，中间隔着六段完全不同的工程问题，本卡的六个子家族恰好各占一段：

1. **格式转换与编译（E-conv）**：模型在框架 A 里训出来，要到运行时 B 上跑——中间要么走**交换格式**（ONNX 计算图、GGUF 权重容器），要么走**编译/图优化**（TVM/IREE/MLC 把模型编成目标硬件代码），要么直接进**厂商运行时**（TensorRT/onnxruntime 自带解析与图优化）。
2. **推理引擎与 serving（E-infer）**：单条请求快不快是 kernel 问题，一万条并发稳不稳是系统问题——PagedAttention、连续批处理、前缀缓存、投机解码、PD 分离、专家并行（EP）都是这层的答案。
3. **分布式训练（E-train）**：模型大到单卡/单机放不下，Megatron-LM（TP/PP）、DeepSpeed（ZeRO 切分）、PyTorch FSDP（分片数据并行）三条路线殊途同归。
4. **KV Cache 压缩（E-kv）**：长上下文下 KV 显存线性膨胀，是「推理贵」的第二大来源——保留（哪些 token 留）、分组量化（留多少 bit）、检索（按 query 取页）三条谱系。
5. **网关与路由（E-gw）**：多个模型/供应商之间按成本、时延、能力分发请求——既是工程网关（LiteLLM/Portkey/Kong），也是学习型路由（RouteLLM）。
6. **模型获取与文档层（F-hub）**：模型从哪来（HF Hub/ModelScope 的客户端与协议）、来了之后怎么交代清楚（Model Card）。

```mermaid
graph LR
  subgraph F-hub["F 模型获取"]
    HUB[HF Hub / ModelScope / Model Card]
  end
  subgraph E-conv["E 格式转换与编译"]
    FMT[交换格式: ONNX / GGUF]
    COMP[编译: TVM / IREE / MLC-LLM / Triton]
    VEND[厂商运行时: onnxruntime / TensorRT]
  end
  subgraph E-infer["E 推理引擎"]
    ENG[vLLM / SGLang / TRT-LLM / LMDeploy / llama.cpp / MLX / Ollama / TGI / MII]
  end
  subgraph E-train["E 分布式训练"]
    TRN[Megatron-LM / DeepSpeed / FSDP / ColossalAI]
  end
  subgraph E-kv["E KV 压缩"]
    KV[StreamingLLM / H2O / Quest / SnapKV]
  end
  subgraph E-gw["E 网关路由"]
    GW[LiteLLM / Portkey / Kong / RouteLLM / Helicone]
  end
  HUB -->|"权重下载 → 格式/量化"| FMT
  FMT --> COMP --> VEND
  TRN -->|"checkpoint"| FMT
  VEND --> ENG
  KV -->|"KV 管理策略"| ENG
  ENG -->|"OpenAI 兼容 API"| GW
  GW -->|"按成本/能力选模型"| HUB
```

**与其他族的接口**：① GGUF/GPTQ/AWQ 等权重量化算法属 **01b 卡**（本卡只管「转换工具与容器格式」这一层）；② Triton 作为 kernel 语言同时被本卡（引擎底座）与 01b（量化 kernel）引用；③ KV 压缩与 01b 的「上下文扩展」（位置编码路线）互为镜像——一个压 KV、一个拉长上下文；④ 网关之上的 LLM 可观测属 **05 卡**（Helicone 在两卡各留一行）；⑤ 模型获取层的 Model Card 与 **04 卡**的合规文档链相接。

全景表 37 行如下（行数 = `research/_views/06.tsv` 37 行；conv 8 / infer 9 / train 5 / kv 5 / gw 6 / hub 4——原清单 39 行中 llama.cpp、ollama 各有两行属同仓重复，合并后即 37，对照 ERRATA §1）：


### 全景表（37 行 = `research/_views/06.tsv`）

| # | 名称 | slug | ★ | 许可 | 最近推送 | 本地 | 知识源 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | ONNX | onnx/onnx | 21764 | Apache-2.0 | 2026-11-27 | symlink | DW 既有(讲透onnx; AI-10K) | 开放互操作标准 |
| 2 | ONNX Runtime | microsoft/onnxruntime | — | — | 2026-10-28 | symlink | DW 既有(讲透onnxruntime; AI-10K) | 远端 2026-11-27 三证不可达；11-28 本卡 ls-remote+API 再证 404（见 §2.2） |
| 3 | Optimum | huggingface/optimum | 3538 | Apache-2.0 | 2026-11-26 | symlink | DW 既有(讲透huggingface) | Transformers 硬件优化/导出栈 |
| 4 | MLC-LLM | mlc-ai/mlc-llm | 23519 | Apache-2.0 | 2026-11-21 | symlink | DW 既有(讲透MLC-LLM)+图谱 | ML 编译通用部署引擎 |
| 5 | Apache TVM | apache/tvm | 13924 | Apache-2.0 | 2026-11-24 | symlink | DW 既有(讲透TVM)+图谱 | ML 编译框架（IREE/MLC 共同上游） |
| 6 | IREE | iree-org/iree | 4033 | Apache-2.0 | 2026-11-27 | symlink | DW TRUE_100(本线新) | MLIR 编译器+运行时 |
| 7 | llama.cpp（GGUF 转换） | ggml-org/llama.cpp | 136485 | MIT | 2026-11-27 | symlink | DW 既有(AI-10K) | conv/infer 双属（原清单两行同仓，dup） |
| 8 | TensorRT | NVIDIA/TensorRT | 13488 | Apache-2.0 | 2026-11-18 | symlink | DW 既有+图谱 | 厂商推理运行时（开源组件仓） |
| 9 | vLLM | vllm-project/vllm | 97691 | Apache-2.0 | 2026-11-27 | symlink | DW 既有(讲透vLLM)+图谱 | PagedAttention |
| 10 | SGLang | sgl-project/sglang | 39128 | Apache-2.0 | 2026-11-27 | symlink | DW 既有(讲透SGLang)+图谱 | RadixAttention |
| 11 | TensorRT-LLM | NVIDIA/TensorRT-LLM | 15142 | — | 2026-11-27 | symlink | DW 既有+图谱 | 厂商 LLM 推理栈 |
| 12 | LMDeploy | InternLM/lmdeploy | 8157 | Apache-2.0 | 2026-11-27 | symlink | DW TRUE_100(本线新) | 压缩+部署+serving 工具箱 |
| 13 | TGI | huggingface/text-generation-inference | 10876 | Apache-2.0 | 2026-03-21 | clone | DW 既有(AI-10K) | archived=1（ERRATA §5） |
| 14 | Ollama | ollama/ollama | 188295 | MIT | 2026-11-27 | symlink | DW 既有(AI-10K) | infer/hub 双属（模型库页=同仓，dup） |
| 15 | MLX | ml-explore/mlx | 29308 | MIT | 2026-11-27 | clone | DW 既有(AI-10K) | Apple silicon 数组框架+LLM 栈 |
| 16 | DeepSpeed-MII | deepspeedai/DeepSpeed-MII | 2115 | Apache-2.0 | 2025-06-30 | clone | repo-docs(本线新) | 停更 17 个月（见 §3.2/3.3） |
| 17 | Triton | triton-lang/triton | 20655 | MIT | 2026-11-26 | symlink | DW 既有(讲透Triton)+图谱 | GPU kernel 语言+编译器（引擎底座） |
| 18 | DeepSpeed | deepspeedai/DeepSpeed | 43369 | Apache-2.0 | 2026-11-27 | symlink | DW 既有(讲透DeepSpeed)+图谱 | ZeRO；dup_of=DeepSpeed-MoE（ERRATA §1） |
| 19 | Megatron-LM | NVIDIA/Megatron-LM | 18560 | — | 2026-11-27 | symlink | DW 既有 | TP/PP 训练栈 |
| 20 | PyTorch FSDP | pytorch/pytorch | 105819 | — | 2026-11-27 | symlink | DW 既有(AI-10K)+图谱 | dup_of=PyTorch hooks/torch.fx（ERRATA §1） |
| 21 | Colossal-AI | hpcaitech/ColossalAI | 41428 | Apache-2.0 | 2026-11-25 | symlink | DW 既有 | 多维并行统一系统 |
| 22 | Megatron-npu | （无 slug） | — | — | — | none | NONE | 「主托管 Gitee」未获证实（两探 404，§4.2/§8-2）；GitHub 仅 Ascend/Megatron-LM ★2 镜像（§4.2 一手复核） |
| 23 | StreamingLLM | mit-han-lab/streaming-llm | 7274 | MIT | 2024-07-11 | symlink | DW 既有+图谱 | attention sink（stale_2y） |
| 24 | H2O | FMInference/H2O | 542 | — | 2024-08-01 | clone | repo-docs(本线新) | heavy-hitter 驱逐（stale_2y） |
| 25 | FP8 分组量化 KV | （generic，无 slug） | — | — | — | none | NONE | 泛称条目（ERRATA §2） |
| 26 | Quest | mit-han-lab/Quest | 415 | MIT | 2025-07-10 | symlink | repo-docs(本线新)+图谱 | query-aware 稀疏 |
| 27 | SnapKV | FasterDecoding/SnapKV | 340 | Apache-2.0 | 2025-07-10 | clone | repo-docs(本线新) | 观测窗口池化 |
| 28 | LiteLLM | BerriAI/litellm | 64015 | — | 2026-11-27 | symlink | DW 既有+讲透Agent | AI 网关（Rust core+Python SDK） |
| 29 | RouteLLM | lm-sys/RouteLLM | 5740 | Apache-2.0 | 2024-08-10 | clone | repo-docs(本线新) | LLM 路由框架（stale_2y） |
| 30 | Portkey | Portkey-AI/gateway | 13458 | MIT | 2026-11-20 | symlink | DW 既有+讲透Agent | AI 网关（1600+ 模型） |
| 31 | Kong AI Gateway | Kong/kong | 44421 | Apache-2.0 | 2026-11-23 | clone | DW 既有(讲透AIOS) | API 网关+AI 插件（运维侧） |
| 32 | Helicone | Helicone/helicone | 6293 | Apache-2.0 | 2026-11-26 | clone | DW TRUE_100(本线新) | 可观测为主、兼路由（dup_of 监控表） |
| 33 | Magpie「调度台」 | （无 slug，待定） | — | — | — | none | NONE | 同名异物：合成数据 Magpie=magpie-align/magpie（§6.1）；审收补核 11-28：官方仓 = `yetone/magpie`（★42518，Go，MIT，API+ls-remote 双证 `_raw/review/06/`），入 A 阶段补录 |
| 34 | Hugging Face Hub | huggingface/huggingface_hub | 4080 | Apache-2.0 | 2026-11-27 | symlink | DW 既有(讲透huggingface) | hub 官方 CLI/Python 客户端 |
| 35 | ModelScope | modelscope/modelscope | 9231 | Apache-2.0 | 2026-11-26 | clone | DW TRUE_100(本线新) | Model-as-a-Service |
| 36 | Model Card Toolkit | tensorflow/model-card-toolkit | 450 | Apache-2.0 | 2023-07-26 | clone | repo-docs(本线新) | archived=1（ERRATA §5） |
| 37 | model-index / 模型比对工具 | （generic，无 slug） | — | — | — | none | NONE | 泛称条目（ERRATA §2） |

## 2. 子家族 E-conv：格式转换与编译栈

### 2.1 方法谱系

这一族的技术史主线是「**图编译器**」一脉：深度学习编译把「框架里的模型」当输入，产出「目标硬件上的可执行码」。奠基工作是 TVM（arXiv 1802.04799 ✅，Chen, Tianqi 等，2018）——端到端自动优化编译器，确立「高层 IR → 低层 IR → 自动调度（auto-schedule）→ 多后端代码生成」的范式（`tvm/README.md:25` 自述 "open machine learning compilation framework"，并强调 "Python-first development" 与 "Universal deployment to bring models into minimum deployable modules"，`tvm/README.md:28-29`）。两条后继分支都从 TVM 系长出：**MLC-LLM**（mlc-ai/mlc-llm，README:18 自述 "a machine learning compiler and high-performance deployment engine for large language models"，即 TVM 作者团队的 LLM 专用化，使命是 "enable everyone to develop, optimize, and deploy AI models natively on everyone's platforms"）；**IREE** 则改换 IR 基座为 MLIR（`iree/README.md:6-7` 自述 "MLIR-based end-to-end compiler and runtime that lowers Machine Learning (ML) models to a unified IR that scales up to meet the needs of the datacenter and down to... mobile and edge deployments"），2024-05 加入 LF AI & Data 基金会（README:23）。Triton（triton-lang/triton）在本族扮演「kernel 级 DSL/编译器」而非整图编译器——`triton/README.md:25` 自述 "a language and compiler for writing highly efficient custom Deep-Learning primitives... higher productivity than CUDA"，学术根基是 MAPL 2019 论文（README:27 给出链接，非 arXiv，故不引 ID）。

与「编译」并行的第二条线是**交换格式**：ONNX 定义可扩展计算图 + 内建算子 + 标准数据类型（`onnx/README.md:17-19`，且明确 "Currently we focus on the capabilities needed for inferencing (scoring)"——ONNX 自我定位是推理互操作，不含训练语义）。GGUF 则是 llama.cpp 系的**权重容器**而非计算图标准：`gguf-py/gguf/constants.py:10` 定义 `GGUF_MAGIC = 0x46554747  # "GGUF"`，同文件以 `Keys` 类逐项声明元数据键（`general.architecture`、`general.quantization_version` 等，constants.py:20-25）——容器里装的是「已量化的权重 + 架构元数据」，不含图优化语义。第三条线是**厂商运行时**：onnxruntime（`microsoft/onnxruntime` 本地克隆 README:3 自述 "cross-platform inference and training machine-learning accelerator"，README:5 说明靠 "graph optimizations and transforms" 与各硬件 EP 加速）与 TensorRT（本地仓 README:16 明确该仓只是 "the Open Source Software (OSS) components of NVIDIA TensorRT... sources for TensorRT plugins and ONNX parser"，内核闭源）。**关键分层：「格式转换」≠「编译/图优化」**——`llama.cpp/convert_hf_to_gguf.py:170` 里 `self.gguf_writer = gguf.GGUFWriter(path=None, arch=gguf.MODEL_ARCH_NAMES[self.model_arch], ...)` 只做权重序列化与量化打包，零图变换；而 optimum（`optimum/README.md:28` 自述为 "an extension of Transformers 🤖 Diffusers 🧨 TIMM 🖼️ and Sentence-Transformers" 的优化工具层）把 Transformers 模型经 torch.onnx/专用 exporter 落成 ONNX，优化发生在下游运行时。TensorRT 11.X 起把弱类型网络/隐式量化全部移除、只留强类型与显式量化（`TensorRT/README.md:5-9`），说明「显式量化在前、运行时只管执行」正在成为厂商运行时的共识。

### 2.2 工具横评

| 工具 | 层 | 机制（仓内锚） | 许可 | 维护（视图 pushed_at） | 本地 | 精读/略读 |
|---|---|---|---|---|---|---|
| ONNX | 交换格式 | 计算图+算子标准，聚焦推理（`onnx/README.md:18`） | Apache-2.0 | 2026-11-27 活跃 | symlink | 略读 README |
| ONNX Runtime | 厂商运行时 | 跨平台推理/训练加速 + EP 插件（`onnxruntime/README.md:5`，QNN EP 见 README:24） | —（见 2.3） | 远端 404（见下） | symlink（本地克隆 034e0eaa） | 精读 README |
| Optimum | 导出/优化工具层 | Transformers→ONNX/硬件后端（`optimum/README.md:28` 定位；后端表 :44-51） | Apache-2.0 | 2026-11-26 活跃 | symlink | 略读 README |
| MLC-LLM | 整图编译+部署引擎 | ML 编译到各平台 GPU（`mlc-llm/README.md:10,18`） | Apache-2.0 | 2026-11-21 活跃 | symlink+图谱 | 精读 README（另有讲透MLC-LLM 全套） |
| Apache TVM | 编译框架 | 高/低层 IR+自动调度（`tvm/README.md:25-29`） | Apache-2.0 | 2026-11-24 活跃 | symlink+图谱 | 精读 README（另有讲透TVM） |
| IREE | 编译+运行时 | MLIR 基座，数据中心到边缘（`iree/README.md:6-9`） | Apache-2.0 | 2026-11-27 活跃 | symlink | 精读 README + 本线 DW |
| llama.cpp(GGUF) | 权重容器+量化 | GGUF magic/元数据（`gguf-py/gguf/constants.py:10`）；HF→GGUF 转换器（`llama.cpp/convert_hf_to_gguf.py:170`） | MIT | 2026-11-27 活跃（ERRATA §9：v1.1.0 为最大标签） | symlink | 精读（GGUF 侧锚两处） |
| TensorRT | 厂商运行时 | OSS 组件=plugins+ONNX parser（`TensorRT/README.md:16`）；11.x 只留强类型/显式量化（README:8-9） | Apache-2.0（开源组件） | 2026-11-18 活跃 | symlink+图谱 | 精读 README |

**ONNX Runtime 远端 404 事件（如实记录，原因未证实）**：A 阶段 2026-11-27 记录「API 404 + GitHub 搜索（microsoft org 及全站同名 >3000★ 均无）+ `git ls-remote` Repository not found」三证不可达（视图 note ⚠️）。本卡 11-28 复核：`git ls-remote https://github.com/microsoft/onnxruntime.git` → `remote: Repository not found.`；GitHub core REST `/repos/microsoft/onnxruntime` → 404（原始响应 `_raw/c/06/lsremote-onnxruntime-ascend.txt`、`_raw/c/06/api-onnxruntime.txt`）✅。对照控制组 `onnx/onnx` ls-remote 正常返回 HEAD，排除本机网络问题。**不采任何归因**（被删/转移/改名均无证据；onnxruntime-genai 同样 404 仅为 A 阶段记录 ⚠️，本卡未复核——审收补核 11-28：genai 与 README 所链 onnxruntime org 两仓 ls-remote 亦不可达，见 §9-1/4）。本机两份克隆可用（本地 HEAD 034e0eaa，2026-10-28，远端不可达前的最后状态）。给使用者的务实结论：以 PyPI 包与 onnxruntime.ai 文档为可用性判断源，远端事件**待复核**。

技术对比段：八行工具其实是三个接口约定——(a) **以标准格式为中心**（ONNX+onnxruntime+optimum+TensorRT 的 ONNX parser：TensorRT README:18 官方列出的四条导入路径 ONNX/Torch-TensorRT/HuggingFace-Optimum/Network Definition API 中两条经 ONNX 生态）；(b) **以编译器为中心**（TVM→MLC-LLM、MLIR→IREE：模型即程序，跨平台复用编译优化，代价是每个新硬件要接 codegen）；(c) **以权重容器为中心**（GGUF：不做图优化、把量化做进格式，换来 llama.cpp 系全平台运行时与 CLI 的极低使用门槛——这正是 llama.cpp 136k★ 生态位的来源）。

### 2.3 批判

**ONNX 生态的真实裂痕比 404 事件更能说明问题**：ONNX 官方自述聚焦推理（`onnx/README.md:19`），训练语义始终缺位；而 LLM 时代的算子爆炸（PagedAttention、投机解码、MoE、flash 注意力变体）使「静态图导出」追赶不上引擎迭代——vLLM/SGLang 生态几乎不经 ONNX，直接以 Transformers 权重+自有 runtime 跑（TGI 归档声明里 "optimized inference engines to rely on a `transformers` model architectures... now adopted by downstream inference engines"，`text-generation-inference/README.md:4` 是旁证）。反例视角：GGUF 这类「弱格式」反而赢了 LLM 桌面/端侧场景，因为它把兼容性压力从「算子标准」转移到「架构枚举」（`gguf-py/gguf/constants.py` 的 `MODEL_ARCH_NAMES` 每加一个模型族就要扩一次枚举，convert_hf_to_gguf.py:170 正是按 arch 建 writer）——代价是 GGUF 永远落后最新架构，新模型上线常要等转换脚本更新。编译路线的批判：MLC-LLM 星数（23.5k）远高于 IREE（4k），但前者 LLM 场景绑定深、通用模型谱系反而靠 IREE 的 MLIR 通用性（`iree/README.md:6-9`）；TVM 作为共同上游研究性最强，生产部署叙事已被 LLM 专用引擎挤压（对比见 §3）。厂商运行时的锁定风险是老生常谈但 404 事件给了新注脚：当上游仓不可达时，你能依赖的只剩本地克隆与发行包——这正是「开源组件仓+闭源内核」模式（TensorRT README:16 自认 OSS 只是子集）的脆弱性演示。最后，Optimum 的定位是「胶水层」：它把 Transformers 接到 ONNX Runtime/OpenVINO 等硬件后端（`optimum/README.md:28` 定位、:44-51 后端表；README 无 Graphcore），一旦下游后端本身份额萎缩，胶水层价值同步缩水——它不解决任何一层自己的问题。

### 2.4 选型

判定表（按需求逐层收窄）：

| 你要什么 | 选 | 理由与坑 |
|---|---|---|
| 桌面/端侧跑开源 LLM，门槛最低 | llama.cpp（GGUF） | 全平台运行时；坑：新模型需等 convert 脚本支持（`llama.cpp/convert_hf_to_gguf.py` 架构枚举） |
| 已有 Transformers 模型，要上 ONNX 系硬件 | Optimum + ONNX Runtime | 命令行/编程两种导出（`optimum/README.md:78`）；坑：onnxruntime 远端 404 事件未解，先验 PyPI 可用性 |
| NVIDIA 生产环境极致时延 | TensorRT（经 ONNX/Torch-TensorRT 导入） | 11.x 起必须显式量化、强类型（`TensorRT/README.md:8-9`）；坑：闭源内核+平台锁定 |
| 多硬件（含 Vulkan/ROCm/Apple GPU）一次编译 | MLC-LLM | README 硬件矩阵实证；坑：LLM 之外模型谱系有限 |
| 数据中心到边缘统一 MLIR 栈 / 非 LLM 模型 | IREE | MLIR 原生、LF AI 托管；坑：社区规模小于 TVM/MLC |
| 研究/自定义算子编译流水线 | Apache TVM | Python-first（`tvm/README.md:28`）；坑：生产 LLM serving 已非其主场 |
| 写自定义 GPU kernel | Triton（本族边缘、§3 主场） | 比 CUDA 生产力高（`triton/README.md:25`）；坑：编译时间与版本耦合 |



## 3. 子家族 E-infer：推理引擎与 serving

### 3.1 方法谱系

这族的论文级主线有六条，全部在 2022–2026 年内成型：

1. **KV 显存管理 = 操作系统分页**。vLLM 论文（arXiv 2309.06180 ✅，Kwon, Woosuk 等，SOSP'23）提出 PagedAttention，把 KV cache 当虚拟内存按块（block）管理，碎片与复制浪费大降。今天这已是所有引擎的默认底座（`vllm/README.md:31` 仍以 PagedAttention 列为第一卖点）。
2. **连续批处理（continuous batching）**。OSDI'22 的 Orca（无 arXiv 版；USENIX 页已核：*Orca: A Distributed Serving System for Transformer-Based Generative Models*，Yu 等，`_raw/c/06/orca-usenix.html` ✅）提出 iteration-level scheduling：批的组成逐迭代可变，而非等整 batch 生成完。注意：常被误引的 2205.05158 实为 MIMO 预失真论文（本卡抓取实证，见 §10），**Orca 请引 USENIX 而非任何 arXiv ID**。如今 "Continuous batching of incoming requests, chunked prefill" 直接写进 vLLM README:32。
3. **前缀缓存 = 树/哈希复用**。SGLang（arXiv 2312.07104 ✅，Zheng, Lianmin 等）提出 RadixAttention：以基数树管理 KV 前缀，多请求共享系统提示。仓内实现锚：`python/sglang/srt/mem_cache/radix_cache.py:21`（"The radix tree data structure for managing the KV cache."）、`:362`（"Find the longest cached prefix of ``key`` in the radix tree."）。vLLM 侧对应配置 `vllm/config/cache.py:257`（`enable_prefix_caching: bool = True`——新版已默认开启，说明该技术从卖点变成了基线）。
4. **投机解码**。理论出自 Leviathan 等（arXiv 2211.17192 ✅，*Fast Inference from Transformers via Speculative Decoding*）：小模型起草、大模型并行验证，无损加速。落地谱系在 vLLM README:37 可见全家桶："n-gram, suffix, EAGLE, DFlash"——从「不需要草稿模型」的 n-gram 到专用草稿头。
5. **PD 分离（prefill/decode 分离）**。DistServe（arXiv 2401.09670 ✅，Zhong, Yinmin 等，OSDI'24）论证两个阶段资源画像互斥、混布互相拖累。vLLM README:39 已列 "Disaggregated prefill, decode, and encode"；SGLang README:41 记录 2025/05 在 96×H100 上 DeepSeek PD 分离+大规模 EP 部署、README:29 记录 GB200 上 Part II 提到 3.8× prefill/4.8× decode 吞吐；LMDeploy README:41 记录经 DLSlime+Mooncake 集成实现 DeepSeek PD 分离。
6. **专家并行（EP）与稀疏注意力**。MoE 时代引擎要按专家切分 GPU（SGLang README:41 "Large-scale Expert Parallelism"；LMDeploy README:42 集成 FlashMLA/DeepGemm/DeepEP/eplb）；DeepSeek-V3.2 的稀疏注意力引擎侧 day-0 跟进（SGLang README:30）。

底座层三件套：FlashAttention（arXiv 2205.14135 ✅，Dao, Tri）确立 IO 感知的精确注意力 kernel——vLLM README:35 列举的内核谱系 "FlashAttention, FlashInfer, TRTLLM-GEN, FlashMLA, and Triton" 全部是它的后裔；Triton（`triton/README.md:25`）是这些 kernel 的主要书写语言；MLX（`mlx/README.md:9` "array framework for machine learning on Apple silicon"，README:21-25 lazy computation+composable function transformations）代表 Apple 统一内存路线的引擎基座。

### 3.2 工具横评

| 引擎 | 定位（仓内锚） | 关键技术落地 | 许可 | 维护 | 本地 | 精读 |
|---|---|---|---|---|---|---|
| vLLM | 高吞吐 serving（`vllm/README.md:24`） | PagedAttention(README:31)/连续批处理+prefix caching(README:32)/投机解码(README:37)/PD 分离(README:39)/量化 FP8→GGUF(README:34) | Apache-2.0 | 2026-11-27 | symlink+图谱 14454 节点 | 精读（另有 `讲透vLLM` 全套：onboarding+explain+_update-20261028） |
| SGLang | 高性能 serving 框架，LLM+多模态（GitHub desc） | RadixAttention（`sglang/python/sglang/srt/mem_cache/radix_cache.py:21`）/PD+大 EP（README:41）/V3.2 稀疏注意力 day-0（README:30）/TPU 后端 SGLang-Jax（README:28）/扩散生成 SGLang Diffusion（README:26） | Apache-2.0 | 2026-11-27 | symlink+图谱 | 精读（另有 `讲透SGLang` 110 页+deepwiki-20261030） |
| TensorRT-LLM | NVIDIA LLM 推理栈（README:5 "specialized kernels... efficient runtime... pythonic framework"） | 版本 1.4.0rc0（README:13）；Blackwell 代际优化（README:31 blog26 DeepSeek-V4 on Blackwell，2026-07-17） | Apache-2.0（`TensorRT-LLM/LICENSE:3` 明文，视图 API 值 none 见 §8-3①） | 2026-11-27 | symlink+图谱 | 精读 README（配套本机 `讲透NVIDIA/TensorRT-LLM` DW+图谱） |
| LMDeploy | 压缩+部署+serving 工具箱（GitHub desc） | TurboMind 混合精度引擎（论文 2508.15601 ✅ EuroSys'27，README:29）/MXFP4（README:39）/DeepSeek 栈集成（README:42） | Apache-2.0 | 2026-11-27 | symlink | 精读 README+本线 DW TRUE_100 |
| llama.cpp | C/C++ LLM 推理（GitHub desc） | GGUF 生态（§2）；端侧/桌面事实标准 | MIT | 2026-11-27 | symlink | 略读（GGUF 侧已精读） |
| Ollama | 本地模型运行+模型库（README:9 "Start building with open models."；Kimi/GLM/DeepSeek/Qwen 等一键拉取＝「GitHub desc」） | llama.cpp 系运行时封装+模型库页（与主仓同体，ERRATA §1） | MIT | 2026-11-27 | symlink | 略读 |
| MLX | Apple silicon 数组框架+LLM 栈（`mlx/README.md:9`） | 统一内存 lazy 计算（README:21-25） | MIT | 2026-11-27 | clone | 略读 README |
| TGI | HF 生产 serving（`text-generation-inference/README.md:21`） | **已归档+维护模式**：`text-generation-inference/README.md:2` "now in maintenance mode"，官方改荐 vLLM/SGLang/llama.cpp/MLX（`text-generation-inference/README.md:4`） | Apache-2.0 | 2026-03-21，archived=1（ERRATA §5） | clone | 精读 README 头部 |
| DeepSpeed-MII | DeepSpeed 低时延推理（`DeepSpeed-MII/README.md:34`） | blocked KV-caching/连续批处理/Dynamic SplitFuse/TP（`DeepSpeed-MII/README.md:36`）；README:36 自称 "up to 2.5 times higher effective throughput compared to... vLLM"（2024-01 口径） | Apache-2.0 | 2025-06-30（停更 17 个月，未归档） | clone | 精读 README+repo-docs |
| Triton | kernel 语言+编译器（`triton/README.md:25`） | 引擎内核底座；vLLM/SGLang 的自定义算子层 | MIT | 2026-11-26 | symlink+图谱 | 精读（另有 `讲透Triton` 全套） |

技术对比段：六大关键技术在各引擎的**落地差异**比「是否支持」更重要——①前缀缓存三家路径不同：SGLang 用基数树（radix_cache.py:21 类注释直接说明用途），vLLM 走 block 级哈希（cache.py:259 `prefix_caching_hash_algo`），TensorRT-LLM 走显式 KV cache manager（其图谱单元可查）；②PD 分离的开放度不同：SGLang/LMDeploy 与 KV 传输中间件（Mooncake/DLSlime）解耦集成，vLLM 内置 disaggregated prefill/decode/encode 三段（README:39），TRT-LLM 以 NVIDIA 机内/机架拓扑（NVL72）为前提（README:34 blog25 NVL72 视频生成）；③投机解码目前是 vLLM 谱系最宽（README:37 四种），TRT-LLM 的等价物绑其 runtime；④EP 与 MoE：DeepSeek 系模型的 day-0 支持成了 SGLang/LMDeploy 的竞争主战场（各自 README 的 2025 新闻区），这是 2025–2026 引擎竞争的焦点之一；⑤硬件谱系：vLLM(CUDA/HIP)+SGLang(CUDA/ROCm/TPU-Jax)+TRT-LLM(NVIDIA only)+MLX(Apple)+llama.cpp(CPU/全 GPU/Vulkan)。

### 3.3 批判

**引擎层的「基准通胀」是本族最大评测陷阱**：DeepSpeed-MII README:36 的 "2.5× vs vLLM" 是 2024-01 DeepSpeed-FastGen 博客口径，此后 17 个月无更新——同一声明在 2026 年完全失效（vLLM 投机解码/量化谱系已换代）；这不是 MII 独有，各家 README 的倍数都是「特定模型×特定硬件×特定版本」快照，跨年引用即失真（本卡 §8 有对应勘误）。第二个陷阱是**归档/弃用叙事滞后**：TGI 官方自己宣布维护模式并指路 vLLM/SGLang（`text-generation-inference/README.md:2-4`），但大量教程与部署栈仍默认 TGI——「教程僵尸化」在推理层的半衰期明显长于库本身。第三，**PD 分离的适用边界**：DistServe 论文的收益前提是负载足够重、prefill/decode 比例失衡；小规模部署里 PD 分离的通信开销（KV 跨卡/跨机搬迁）反而劣化时延——SGLang GB200 实测（README:29）之所以亮眼，是因为 NVL72 互联把搬迁成本压了下去，普通以太网集群不可外推。第四，**投机解码的「无损」是有条件的**：2211.17192 的损失保证建立在「验证与贪心解码一致」的分布上，采样温度高时接受率下降、加速比缩水；且草稿模型本身引入新维护面。第五，TRT-LLM 的「开源」结构（Python 层+文档+benchmark 开源、核心 kernels 随闭源组件走）使其图谱/精读都只能覆盖 Python 面——引用其性能声明时要意识到可复现边界。第六，Ollama 的双属身份（引擎+模型库）使「Ollama Library」在原清单里被当独立条目收录，实际是同一仓（ERRATA §1 已钉），拿它当「HF 替代品」对比时要清楚它的库是策展式的，不是开放上传。

### 3.4 选型

```mermaid
graph TD
  A[生产 LLM serving?] -->|是| B{硬件?}
  B -->|NVIDIA GPU 集群| C{需要极致吞吐/最新量化?}
  C -->|要生态与开源| D[vLLM]
  C -->|要 NVIDIA 栈闭环| E[TensorRT-LLM]
  B -->|NVIDIA+AMD+TPU 混合 / 多模态| F[SGLang]
  B -->|Apple silicon| G[MLX / llama.cpp]
  A -->|个人/桌面| H[Ollama 封装 llama.cpp/MLX]
  A -->|国产 GPU/CPU 混合精度研究| I[LMDeploy TurboMind]
  A -->|已部署 TGI| J[迁移:官方指路 vLLM/SGLang, TGI 已维护模式]
  K[只写 kernel 不做 serving] --> L[Triton]
```

判定要点：新项目默认 vLLM（生态最大、文档最全、量化谱系最宽 README:34-36）；多模态/TPU/稀疏注意力 day-0 需求看 SGLang；Blackwell 机型+愿意吃闭源内核选 TRT-LLM；端侧/桌面选 llama.cpp/Ollama/MLX 三选一（按平台与是否要 GUI）；MII 不建议新项目（停更 17 个月，README 基准失真）；TGI 仅存量维护。学术复现优先选有论文锚定的引擎（vLLM/SGLang/LMDeploy 各有 2309.06180/2312.07104/2508.15601 ✅）。



## 4. 子家族 E-train：分布式训练框架

### 4.1 方法谱系

分布式训练的公共数学问题是：**参数/梯度/优化器状态放不下、通信量随切分方式爆炸**。三大栈给出三条谱系：

1. **模型并行系（Megatron-LM）**：从「把矩阵乘切开」出发。论文 Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM（arXiv 2104.04473 ✅，Narayanan, Deepak 等，2021）系统化张量并行（TP）+流水线并行（PP）+数据并行（DP）的组合。今天的仓已两分为 **Megatron Core**（可组合库）与 **Megatron-LM**（参考训练脚本），README:20 自述 Core 提供 "advanced parallelism strategies (TP, PP, DP, EP, and CP), mixed precision support (FP16, BF16, FP8, and FP4)"——注意 EP（专家并行）与 CP（上下文并行）是 MoE/长序列时代补齐的两轴；版本 0.19.0（README:9）。另有 Megatron Bridge 做 "bidirectional Hugging Face ↔ Megatron checkpoint conversion"（README:22）——转换层存在本身就是生态断层的证据。
2. **显存切分系（DeepSpeed ZeRO）**：论文 ZeRO: Memory Optimizations Toward Training Trillion Parameter Models（arXiv 1910.02054 ✅，Rajbhandari, Samyam 等，2019）。三级递进：ZeRO-1 切优化器状态、ZeRO-2 加梯度、ZeRO-3 再加参数。仓内锚：`deepspeed/runtime/zero/config.py:90`（`class DeepSpeedZeroConfig`，docstring "Sets parameters for ZeRO optimizations."）、`:95`（`stage: ZeroStageEnum = 0`）。2026 年仍在演进：README:31 记录 2026/05 为 ZeRO-3 增加 AMD GPU 上的 SDMA（把集合通信卸载出计算单元）、README:35 记录 SuperOffload 获 ASPLOS 2026 最佳论文荣誉提名——「offload 线」是 ZeRO 的当代延伸。
3. **框架原生分片系（PyTorch FSDP）**：论文 PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel（arXiv 2304.11277 ✅，Zhao, Yanli 等，2023）。第一代 `torch/distributed/fsdp/fully_sharded_data_parallel.py` 之上，现行代码主力已是 FSDP2 组合式 API：`torch/distributed/fsdp/_fully_shard/_fully_shard.py:102` 处 `def fully_shard(`（由 `@contract(state_cls=FSDPState)` 装饰，:101），逐参数分片、非扁平化（no flat param），与 DTensor/HSDP 配套。
4. **统一系统（Colossal-AI）**：论文 Colossal-AI: A Unified Deep Learning System For Large-Scale Parallel Training（arXiv 2110.14883 ✅，Li, Shenggui 等，2021；README:8 官方链接一致）——试图把 TP/PP/DP/序列并行/ZeRO 式切分/异构内存统一进一套 Booster 接口，口号 "Making large AI models cheaper, faster, and more accessible"（README:6）。

谱系关系：ZeRO 与 FSDP 是同构思想（都按数据并行组切分训练状态）的两种工程化——DeepSpeed 是外挂库、FSDP 是框架原生；Megatron 的 TP/PP 则正交于两者，可在其上叠加；ColossalAI 是「全都想要」的整合派。Megatron-npu 分支见 4.2/4.3 的归属核查。


### 4.2 工具横评

| 框架 | 并行策略矩阵（仓内锚） | 依赖关系 | 许可 | 维护 | 本地 | 精读 |
|---|---|---|---|---|---|---|
| Megatron-LM / Megatron Core | TP+PP+DP+EP+CP；FP16/BF16/FP8/FP4（README:20） | 独立栈，PyTorch 之上自带 schedules | —（GitHub API 判 Other/NOASSERTION、catalog 记 none；LICENSE 主体为 BSD-3-Clause 式 NVIDIA 条款，见 §8-3②） | 2026-11-27 | symlink | 精读 README（另有讲透NVIDIA/Megatron-LM DW） |
| DeepSpeed | ZeRO-1/2/3（`deepspeed/runtime/zero/config.py:95` stage 枚举）+offload（NVMe/CPU）+SDMA(README:31) | 外挂 PyTorch 训练循环，config JSON 驱动 | Apache-2.0 | 2026-11-27 | symlink+图谱 | 精读 README+仓内锚（另有讲透DeepSpeed） |
| PyTorch FSDP | 逐参数全分片（FSDP2 `def fully_shard(`，`pytorch/torch/distributed/fsdp/_fully_shard/_fully_shard.py:102`）+HSDP+CPU offload | 框架原生，`torch.distributed` | —（pytorch 仓 BSD-3-Clause 式文本，`pytorch/LICENSE:59-74`；视图 license=none，见 §8-3⑤） | 2026-11-27 | symlink+图谱 | 精读源码锚 |
| Colossal-AI | 统一 Booster：TP/PP/DP/SP/ZeRO/异构内存（论文 2110.14883；README:6-8） | 外挂 PyTorch | Apache-2.0 | 2026-11-25 | symlink | 略读 README（另有讲透ColossalAI） |
| Megatron-npu（昇腾适配） | **无本线仓** | — | — | GitHub 镜像止于 2023-12-16 | none | 仅 API/ls-remote 复核 |

**Megatron-npu 托管地核查（必答③，一手）**：视图 note 称「主托管在 Gitee；GitHub 上只有 ★2 的 2023 年镜像 Ascend/Megatron-LM（非官方组织）」。本卡 11-28 复核：GitHub API `repos/Ascend/Megatron-LM` ✅ 返回 full_name=Ascend/Megatron-LM、owner.type=Organization、stars=**2**、forks=0、**fork=false**（独立仓，非 GitHub fork）、created 2023-04-22、**pushed_at 2023-12-16**、description=null（原始响应 `_raw/c/06/api-ascend-megatron.txt`）；`git ls-remote` HEAD=57f9d1c ✅ 可达。**「主托管在 Gitee」线索本卡未能核实**：`gitee.com/ascend/Megatron-LM` → 404（`_raw/c/06/gitee-ascend-megatron.html`），Gitee 站内搜索页返回 849B 疑似 JS 壳无法解析（`_raw/c/06/gitee-search-megatron.html`）——不写结论，留待复核。**按 origin remote 判归属**：本地 `repos/NVIDIA/Megatron-LM` 软链指向 NVIDIA 官方仓，与 Ascend 镜像是同名异物（A 阶段钉版一致）。

技术对比段：三栈的真实分界不是「能不能并行」而是**通信-显存权衡的默认位置**——ZeRO-3/FSDP 全分片把显存压力换成前反向的 allgather/reduce-scatter 通信放大，Megatron TP 在卡内（NVLink 域）切矩阵乘、PP 把通信摊到 micro-batch 流水，EP/CP 各自针对 MoE 稀疏性与长序列激活。工程面：DeepSpeed 用一份 JSON 描述 ZeRO 配置（`stage: ZeroStageEnum`），FSDP2 用 `fully_shard(module, mesh=...)` 的组合式装饰（`pytorch/torch/distributed/fsdp/_fully_shard/_fully_shard.py:102` 签名直接暴露 mesh/reshard_after_forward/mixed_precision），Megatron 需要整套 launch 脚本与并行维度拓扑（学习成本最高，但 GPT 级训练效率的参考实现最多）。


### 4.3 批判

**第一，三栈没有互换性，「选错栈」的迁移成本被普遍低估**。Megatron 与 HF 生态的 checkpoint 断层要靠 Megatron Bridge 这种专用转换器缝合（`Megatron-LM/README.md:22` "bidirectional Hugging Face ↔ Megatron checkpoint conversion"）——转换器的存在本身就证明两边不通用，且双向转换的保真性（optimizer state、parallelism resharding）是长期痛点。**第二，ZeRO-3/全分片的负结果面**：参数 allgather 使小 batch/小节点数场景反而慢于 ZeRO-1/2，offload（CPU/NVMe）把显存问题换成 PCIe 带宽问题；DeepSpeed 2025-2026 的 ZenFlow/SuperOffload 系列工作（`deepspeed/README.md:35,43,47`）本质是在补这块短板——一个 2023 年就「成熟」的方案至今仍在修性能债，说明「显存切分免费午餐」叙事不成立。**第三，FSDP 的版本分裂**：FSDP1（`pytorch/torch/distributed/fsdp/fully_sharded_data_parallel.py` 扁平参数缓冲）与 FSDP2（`pytorch/torch/distributed/fsdp/_fully_shard/_fully_shard.py:102` 逐参数、无扁平化）长期并存，教程与第三方库两套 API 混用，torchtune/Axolotl 等上层框架各自绑定不同代际——用户踩的坑多数不是 FSDP 本身而是代际混用。**第四，ColossalAI 的商业化双轨**：README 头部直接挂 HPC-AI Cloud 租卡广告（`ColossalAI/README.md:30-37`，B200 $2.47/hr、H200 $1.99/hr），开源框架与云导流并存意味着免费版的最优路径未必是文档推荐路径——引用其 benchmark 前先分清是学术口径还是云营销口径（论文 2110.14883 是前者）。**第五，Megatron-npu 的可及性塌方**：GitHub 镜像 ★2、2023-12 后零推送、无描述、fork=false（API 实证），「昇腾上的 Megatron」使用者实际依赖的华为官方渠道本卡未能核实（Gitee 线索 404/搜索壳，见 4.2）——凡是需要国产硬件复现 Megatron 级训练的项目，先做渠道尽调再立项。反例提醒：三栈都提供「百亿-万亿参数」叙事，但论文数字（Megatron 2104.04473、ZeRO 1910.02054）全部出自特定集群拓扑（DGX A100 级 NVLink+IB），以太网普通 8 卡机复现率通常显著低于论文——并行效率对互联带宽的敏感度是这个家族最常被忽视的失败模式。


### 4.4 选型

| 场景 | 选 | 依据与坑 |
|---|---|---|
| 单机多卡～几十亿参数，想少改代码 | DeepSpeed ZeRO-1/2（或 Accelerate 包装） | JSON 配置即用（`deepspeed/runtime/zero/config.py:90`）；坑：ZeRO-3 慢先查通信放大 |
| 70B 级以上、有 NVLink 机内拓扑、追求训练效率上限 | Megatron Core（TP+PP(+EP/CP)） | README:20 五种并行+FP8/FP4；坑：脚本体系重、HF 转换经 Bridge（README:22） |
| PyTorch 原生派/要在 torch 生态内组合 DTensor、torch.compile | FSDP2（`fully_shard`） | `pytorch/torch/distributed/fsdp/_fully_shard/_fully_shard.py:102` 组合式 API；坑：别混 FSDP1 教程 |
| 显存极度受限（消费级卡/CPU 参与训练） | DeepSpeed offload 系（NVMe/ZenFlow/SuperOffload） | README:31,43,47 仍在演进；坑：带宽换显存，吞吐预算先算 |
| 想要统一接口快速试多种并行 | Colossal-AI | 论文 2110.14883；坑：benchmark 区分学术/云营销口径 |
| 昇腾 NPU 上复现 Megatron 训练 | 谨慎：主托管渠道本卡未核实（Gitee 线索 404） | GitHub 镜像 2023-12 停推（API 实证）；先联系官方渠道 |

决策原则：并行策略跟着**互联拓扑**走（卡内 NVLink→TP；机内→PP；跨机→DP/ZeRO/EP），框架跟着**生态锚点**走（HF 系→DeepSpeed/FSDP；NVIDIA 参考实现→Megatron；研究快速迭代→ColossalAI）。预训练大厂栈与微调爱好者栈没有对错，只有错配。


## 5. 子家族 E-kv：KV Cache 压缩

### 5.1 方法谱系

KV Cache 压缩按「对 KV 做什么」分三条谱系，本线四仓 + 一个泛称条目恰好各占其位：

**谱系一：保留/驱逐（哪些 token 留在 cache 里）**。起点是 StreamingLLM（arXiv 2309.17453 ✅，Xiao, Guangxuan 等，ICLR 2024）：发现开头少数 token（attention sink）被深度依赖，丢掉即溢出错误；保留 sink + 最近滑窗即可无限流式生成。仓内锚：`streaming_llm/enable_streaming_llm.py:4` 的 `def enable_streaming_llm(model, start_size, recent_size)`——两个超参正是 sink 大小与滑窗宽度，`:32-37` 直接组装 `StartRecentKVCache(start_size=..., recent_size=...)`。H2O（arXiv 2306.14048 ✅，Zhang, Zhenyu 等，2023；「NeurIPS 2023」仅见 GitHub 仓描述自述 "[NeurIPS'23]"、abs 页无 venue 字段 ⚠️；README:7 首作者一致）把「留谁」升级为运行时打分：README:20 自述 "a KV cache eviction policy that dynamically retains a balance of recent and H2 tokens"（H2=Heavy Hitters，累计注意力贡献大的 token），并给出次模驱逐的理论保证（README:21）。SnapKV（arXiv 2404.14469 ✅，Li, Yuhong 等，2024）针对 prefill 阶段压缩：用生成前缀的注意力做观测信号、池化后选重要位置，仓内锚 `snapkv/monkeypatch/snapkv_utils.py:24`——`def __init__(self, window_size = 64, max_capacity_prompt = 256 + 64, kernel_size = 5, pooling = 'avgpool')`（观测窗口+容量+池化核三超参），`:57` 即 `F.avg_pool1d(attn_weights_sum, kernel_size=...)`。

**谱系二：检索/query-aware 稀疏（按需取页）**。Quest（arXiv 2406.10774 ✅，Tang, Jiaming 等，ICML 2024）不改 cache 内容、改访问模式：README:17 自述 "keeps track of the minimal and maximal Key values in KV cache pages and estimates the criticality of a given page using Query vectors. By only loading the Top-K critical KV cache pages for attention"——页内 min/max 上界做轻量打分，只取 Top-K 页。仓内锚：`quest/utils/controller.py:19`（`max_kv_pages_num = (max_seq_len + page_size - 1) // page_size`，页粒度 KV 管理）。

**谱系三：分组量化（留多少 bit）**。本线视图内无活跃仓——仅一个泛称条目「FP8 分组量化 KV」（generic、无 slug，ERRATA §2 已钉）。谱系背景（**不在本线清单**，仅作参照）：KIVI（arXiv 2402.02750 ✅，Liu, Zirui 等）做免调优 2-bit 非对称 KV 量化（key 按通道、value 按 token 分组，异于权重量化的对称分组）；PyramidKV（arXiv 2406.02069 ✅，Cai, Zefan 等）按层间「信息漏斗」金字塔分配各层 KV 预算。FP8 KV 则主要活在引擎侧（vLLM README:34 的量化清单含 FP8；TensorRT-LLM 的 attention 量化技术博客），不是独立方法仓的形态——这正是它在清单里只能是泛称的原因。

承接关系：StreamingLLM 定下「KV 可丢但要保 sink」的安全底线 → H2O 把保留决策动态化 → SnapKV 把时间维度引入（prefill 一次定压缩）→ Quest 把粒度从 token 升到 page 且 query 感知；量化谱系（KIVI→PyramidKV）与保留谱系正交，可叠加（先压缩再量化）。


### 5.2 工具横评

| 方法 | 谱系 | 机制（仓内锚） | 压缩时机 | 许可 | 维护 | 本地 | 精读 |
|---|---|---|---|---|---|---|---|
| StreamingLLM | 保留：sink+滑窗 | `streaming-llm/streaming_llm/enable_streaming_llm.py:4`（start_size/recent_size） | 每步滑窗 | MIT | 2024-07-11（stale_2y，ERRATA §6） | symlink+图谱 | 精读源码锚（另有讲透streaming-llm） |
| H2O | 保留：heavy-hitter 驱逐 | README:20（recent+H2 平衡）；README:34-35 双实现（FlexGen 吞吐向 / HF 评测向，real-drop 在 `h2o_hf/utils_real_drop`） | 生成中逐 token | —（README 徽章 MIT 但仓内无 LICENSE 文件，见 §8） | 2024-08-01（stale_2y） | clone | 精读 README |
| Quest | 检索：query-aware 取页 | README:17（页 min/max 上界+Top-K）；`quest/utils/controller.py:19`（页粒度管理） | decode 每步 | MIT | 2025-07-10 | symlink+图谱 | 精读 README+源码锚 |
| SnapKV | 保留：prefill 观测池化 | `snapkv/monkeypatch/snapkv_utils.py:24`（window/capacity/pooling 三超参） | prefill 一次 | Apache-2.0 | 2025-07-10 | clone | 精读源码锚 |
| FP8 分组量化 KV | 量化 | **泛称无仓**（ERRATA §2）；引擎侧能力（vLLM README:34 FP8 清单） | — | — | — | none | 不适用 |

技术对比段：四种方法压缩的对象与代价不同——StreamingLLM 是**无限长度救生圈**（严格滑窗，超窗信息彻底丢失）；H2O/SnapKV 是**固定预算下的选择性遗忘**（H2O 全程在线打分、开销在 attention score 维护；SnapKV 一次性决策、开销在 prefill 池化，decode 零额外逻辑）；Quest 是**访存裁剪而非容量裁剪**（cache 全在，只少搬数据，README:12 自述目标是 "reduce memory movement"）——这解释了 Quest 声称的 7.03× self-attention 加速（README:17）是带宽型收益，与 H2O 的吞吐型收益（README:24-26：对 DeepSpeed Zero-Inference/HF Accelerate/FlexGen 最高 29×/29×/3×，OPT-6.7B/30B 口径）不可直接对比。学术实现形态也分两类：H2O/SnapKV 走 monkeypatch/推理框架 fork（SnapKV 的 `monkeypatch/` 目录名即自白），StreamingLLM/Quest 提供独立 wrapper+kernel（Quest 的 `quest/ops/csrc` CUDA 扩展）——前者的锚定模型版本、后者的编译环境都是复现门槛。这些方法如今多被引擎原生吸收（vLLM/SGLang 内置 KV 压缩选项），独立仓更多是论文参考实现身份。


### 5.3 批判

**评测陷阱是这族的头号问题：长上下文基准的「大海捞针」类任务对 KV 驱逐过于宽容**——答案多在近期窗口内，滑窗法（StreamingLLM）即可拿高分，掩盖了「窗口外信息已永久丢失」的事实；反之 Needle 放到 sink 附近或窗口外，滑窗/H2O 都会系统性失败。**逐方法失败模式**：① StreamingLLM 的 sink+recent 是纯位置先验，无内容感知，多文档问答里被驱逐的中间文档无法召回；且 `streaming-llm/streaming_llm/enable_streaming_llm.py:5-31` 的 pos-shift 改写按模型族逐个适配（llama/gpt_neox/mpt/falcon 四分支），新架构不自动支持——参考实现与引擎内置版行为有漂移。② H2O 的 heavy-hitter 分数在长程汇总类任务（重要信息分散）会失焦；其 29× 吞吐声明（README:24-26）是与 2023 年基线（DeepSpeed Zero-Inference/Accelerate/FlexGen）的比较，对 2026 年的 vLLM/SGLang 无参考价值——**跨代基线引用是本族最常见的失效声明**。③ SnapKV 假设「prompt 尾部的注意力模式预示生成全程所需」（观测窗口 `window_size=64` 默认值即此假设），多轮对话中第二轮 prompt 变化会使第一轮的压缩决策变成错误剪枝；`max_capacity_prompt=256+64` 这类默认预算对真长文本（>32k）需要重新调参。④ Quest 的页 min/max 只是关键性上界的粗估计，分布平坦时（长列表、均匀引用）区分度坍塌，Top-K 退化成近似随机取页；其 kernel（`quest/ops/csrc`）与 GPU 架构耦合，复现成本高于算法理解成本。⑤ 泛称条目「FP8 分组量化 KV」无方法仓可考（ERRATA §2），说明原清单把它当工具收录是归类错误——它今天的产品形态是引擎配置项（vLLM/TRT-LLM 的 FP8 KV），选型时应直接查引擎文档而非找独立工具。整体负结果视角：KV 压缩的全部方法都在做「有损压缩+任务相关失真」，没有任何一种能保证检索精度不降——生产落地前必须用自己的真实负载做回归，论文基准分数外推无效。

### 5.4 选型

| 需求 | 选 | 坑 |
|---|---|---|
| 无限流式对话、允许遗忘早期细节 | StreamingLLM（或引擎内置等价物） | 先确认任务不要求远期召回 |
| 固定 KV 预算、生成为主（如代码补全前缀重复） | SnapKV（prefill 一次压缩） | 多轮场景重算观测；容量按任务调 |
| 通用长文本、预算内保质量 | H2O 思路（引擎内置 eviction） | 汇总类任务验证；勿引 29× 旧基线 |
| 显存够但带宽瓶颈（decode 慢） | Quest 类 query-aware 取页 | 长列表类负载先测区分度 |
| KV 体积本身太大 | 分组量化（KIVI/FP8，引擎侧开启） | 量化误差与驱逐不可叠加无忧，需联合回归 |
| 生产系统 | 优先引擎原生选项，学术仓只作论文复现 | monkeypatch 系锚定模型版本（`snapkv/monkeypatch/` 目录自证） |



## 6. 子家族 E-gw：网关与路由

### 6.1 方法谱系

网关路由的谱系按「决策依据的智能程度」四级递进：

1. **通用 API 网关的 AI 化**。Kong 是 API 网关（OpenResty/Lua）界的存量王座，AI 能力以插件形式叠加：`kong/README.md:52-54` 指路 "Getting started with AI Gateway for LLM and MCP"；插件面覆盖 `kong/plugins/ai-proxy`（代理）、`ai-prompt-guard`、`ai-prompt-template`、`ai-request-transformer`/`ai-response-transformer`、`ai-prompt-decorator`（仓内 `kong/plugins/` 目录实证）。它的路由是运维语义（负载均衡、限流、鉴权），不理解 token。
2. **LLM 专用网关**。LiteLLM 与 Portkey 代表「OpenAI 兼容格式 + 多供应商」层：LiteLLM 自述能以统一格式调 100+ LLM API 并带成本追踪/护栏/负载均衡/日志（GitHub desc「Rust core with Python SDK」；仓内实证 `litellm/router.py:265` `class Router(RustCore, DeprecatedRouterMembers)`——Python Router 已是 Rust 内核的壳）。路由策略是**规则引擎**：`litellm/router.py:106` 默认 `routing_strategy: RoutingStrategyName = "simple-shuffle"`，:156 列全五种 "simple-shuffle", "least-busy", "usage-based-routing", "latency-based-routing", "cost-based-routing"。Portkey 同层（`gateway/README.md:35` "routing to 1600+ language, vision, audio, and image models"，:47/129 护栏与路由 Config）。
3. **学习型路由（query 感知）**。RouteLLM（arXiv 2406.18665 ✅，Ong, Isaac 等，2024）用偏好数据训练路由器预测「强模型对这条 query 的胜率是否值得差价」：仓内锚 `routellm/routers/routers.py:41-42`——`def route(self, prompt, threshold, routed_pair): if self.calculate_strong_win_rate(prompt) >= threshold:`，一个阈值把成本-质量折中显式化。思想先驱是 FrugalGPT（arXiv 2305.05176 ✅，Chen, Lingjiao 等，2023）的 LLM 级联。
4. **可观测一体**。Helicone 主业是 LLM 可观测（一行代码接入，YC W23，GitHub desc），网关是其特性矩阵一行：`helicone/README.md:103` "AI Gateway | Unified API for 100+ providers with intelligent routing, automatic fallbacks, and unified observability"——「监控顺手当网关」的形态。

**「Magpie 调度台」核查（必答⑤）**：视图 note（A 阶段）判断为同名异物——合成数据 Magpie = magpie-align/magpie（ICLR 2025，ERRATA §9 已核其 pushed 2025-03-17），「调度台」Magpie 是 2026 新出现的自托管 AI 网关/路由产品、主仓 slug 待定。本卡 11-28 检索佐证（⚠️ 二手）：第三方工具页将其描述为 "magpie AI: Local Gateway for Claude Code, Codex & More"，定位「桌面应用+CLI+本地网关，为 AI 编程代理选择背后模型」（ai-tldr.dev，2026-11-28 检索，见 §10 URL）。**官方仓未能定位，不建仓不引用细节**；同名异物结论维持。**审收补核（2026-11-28 07:25）**：该工具页 JSON-LD 的 `codeRepository` 即官方仓 **`yetone/magpie`**——GitHub API 200（★42518 / fork 3910，Go，MIT，created 2026-09-23，pushed 2026-11-27，homepage usemagpie.ai，desc "Pool every plan you pay for — Claude, ChatGPT, Copilot, GLM Coding Plan, Kimi Code and more — and use them in any agent… When one runs out, the next takes over."）+ ls-remote HEAD 36c4ee03 双证 ✅（原件 `_raw/review/06/api-yetone-magpie.json`、`lsremote-review-20261128.txt`）。定位=「多编程套餐池化+额度耗尽自动转移」的本地网关/菜单栏应用，与合成数据 Magpie 同名异物结论维持；本线未克隆，入 A 阶段补录。工人未存该工具页原件，审收重抓存 `_raw/review/06/ai-tldr-magpie.html`；GitHub search `magpie in:name gateway in:description` 命中 183 仓、前列全为第三方插件/客户端（`gh-search-magpie-gateway.json`）。


### 6.2 工具横评

| 网关 | 形态 | 路由能力（仓内锚） | 护栏/可观测 | 许可 | 维护 | 本地 | 精读 |
|---|---|---|---|---|---|---|---|
| LiteLLM | Python SDK+Rust 内核网关 | 五策略（`litellm/router.py:156`）；默认 simple-shuffle（`litellm/router.py:106`） | 成本追踪/日志/护栏（GitHub desc） | MIT+enterprise 目录例外（`litellm/LICENSE` 首段，见 §8） | 2026-11-27 | symlink | 精读 router.py 锚 |
| Portkey | TS 轻量网关 | Configs 路由规则+重试（`gateway/README.md:129`） | 护栏（`gateway/README.md:47,134`） | MIT | 2026-11-20 | symlink | 精读 README（另有讲透Agent 单元） |
| Kong AI Gateway | OpenResty/Lua API 网关+AI 插件 | 运维级路由+MCP（`kong/README.md:52-54`；ai-proxy 等插件） | 插件式（ai-prompt-guard） | Apache-2.0 | 2026-11-23 | clone | 略读 README+插件目录（另有讲透AIOS 单元） |
| Helicone | 可观测平台+网关特性 | 100+ provider 统一 API+智能路由（`helicone/README.md:103`） | 主业即可观测（一行接入） | Apache-2.0 | 2026-11-26 | clone | 精读 README（本线 DW TRUE_100） |
| RouteLLM | 研究框架+服务器 | 强弱模型阈值路由（`routellm/routers/routers.py:41-42`） | 无（研究原型） | Apache-2.0 | **2024-08-10 停更**（stale_2y，ERRATA §6） | clone | 精读源码锚 |
| Magpie「调度台」 | 未定 | 未定（官方仓未定位 ⚠️） | — | — | — | none | 仅检索佐证；审收补核：官方仓 `yetone/magpie` ✅（§6.1） |

技术对比段：三层定位必须分清——**换协议层**（LiteLLM/Portkey：把 100+ 家 API 抹平成 OpenAI 格式，价值在统一与故障转移）、**决策层**（RouteLLM：决定这条 query 给贵模型还是便宜模型，价值在省钱；其 `calculate_strong_win_rate >= threshold` 的单参数设计把折中权交给运维）、**基础设施层**（Kong：吃进整个 SRE 栈的鉴权限流日志，AI 只是新增插件面）。Helicone 跨在可观测与网关之间：如果团队已用 Helicone 记录全部调用，其网关特性可以少加一个组件；反之纯网关需求下它的路由深度不如 LiteLLM/Portkey。Portkey 与 LiteLLM 的差异在语言栈（TS vs Python/Rust）与激进程度（1600+ 模型宣称 vs 100+ API 支持）——数字口径不同（模型数 vs 提供商数），对比时要先归一。


### 6.3 批判

**第一，学习型路由的收益高度依赖任务分布，且阈值是把双刃剑**。RouteLLM 的 win-rate 阈值（`routellm/routers/routers.py:42`）在训练分布外的 query 上无保证——FrugalGPT（2305.05176）的级联早有同样教训：难题被便宜模型先答错、级联不触发深模型，错误率静默上升；更现实的问题是 RouteLLM 仓 2024-08 后停更（视图 pushed_at，ERRATA §6），其内置路由器权重对应的模型代际（GPT-4 时代）已过时，新模型对上旧路由器需要重训——研究框架当生产网关用是本族最常见的错配。**第二，数字营销化**：Portkey 的 "1600+"（`gateway/README.md:35`）与 LiteLLM 的 "100+ APIs"（GitHub desc）不可直接对比（模型数 vs 提供商数），Helicone 又是第三个口径（"100+ providers"，`helicone/README.md:103`）——本族横评表里所有 provider 数都必须标注口径再引用。**第三，LiteLLM 的默认值陷阱**：`litellm/router.py:106` 默认 `simple-shuffle` 即加权随机——不显式改配置的「成本感知路由」其实没有在路由，成本数据只进报表不进决策；且已转 Rust 内核（GitHub desc "Rust core with Python SDK"；`litellm/router.py:265` RustCore），旧 Python 插件面与 DeprecatedRouterMembers 的兼容层是隐性维护风险。**第四，Kong 的 AI 深度换广度**：插件面齐全（ai-proxy/ai-prompt-guard/transformer 四件套）但每个插件的模型语义浅（不做 token 级成本建模），把 LLM 当普通上游服务——对真正的 LLM 工程团队它是「挂在网关上的 AI 门票」，深度调优仍要专用网关补位。**第五，Magpie 调度台条目的清单风险**：原清单把它当已有工具收录，实际主仓都未定位（§6.1）——这是「清单先行于生态」的典型可疑条目，D 阶段不建仓。反例视角：网关层的「省钱承诺」都要过一遍反例——若上游 provider 本身故障率高，网关的 fallback 链会把时延翻倍；若流量小，学习型路由的训练/校准成本超过节省额；只有多供应商、大流量、query 难度方差大的三重条件下，这层才净收益为正。

### 6.4 选型

```mermaid
graph TD
  A[需要什么?] -->|统一多家 API+故障转移| B{团队语言栈?}
  B -->|Python/Rust| C[LiteLLM]
  B -->|TypeScript| D[Portkey gateway]
  A -->|按 query 省钱(强弱模型分流)| E[RouteLLM 思路, 但需自训路由器]
  A -->|已有 Kong/SRE 栈| F[Kong AI 插件层]
  A -->|既要网关又要调用可观测| G[Helicone]
  A -->|给 Claude Code/Codex 等代理换模型| H[Magpie 类本地网关 = yetone/magpie ✅ 审收已核]
```

判定表：生产默认 LiteLLM（社区最大、策略齐全 `litellm/router.py:156`，记得显式设 cost-based-routing）；TS 栈或追求轻量选 Portkey；已重仓 Kong 的组织用 ai-proxy 插件起步；可观测优先则 Helicone 一站；RouteLLM 仅作研究基线，生产需自训自维护；Magpie 官方仓已由审收定位为 `yetone/magpie`（★42518，Go，MIT，§6.1；本线未克隆、未精读，选型暂不评）。



## 7. 子家族 F-hub：模型获取与文档层

### 7.1 方法谱系

模型获取层的谱系是「**中心化分发 → 多中心 → 文档规范化**」三步：

1. **中心化模型分发**。Hugging Face Hub 定义了「模型即仓库」的形态：权重 + model card + README 同仓分发，客户端是 `huggingface_hub`（GitHub desc「The official CLI and Python client for the Hugging Face Hub」）。仓内锚：`src/huggingface_hub/hf_api.py:3104`（`def model_info(`，元数据查询）与 `:6441`（`def snapshot_download(`，整仓快照下载）——这两个函数是整个开源 AI 工具链的事实入口，vLLM/Transformers/Optimum 的 `from_pretrained` 最终都落到这里。
2. **多中心/区域生态**。ModelScope（魔搭）以 "Model-as-a-Service"（GitHub desc）立身：不只是镜像，而是带部署服务的区域生态。仓内锚：`modelscope/hub/api.py:52`（`class HubApi(_LegacyHubApi)`——注意继承自 Legacy 前缀的旧 API 层，说明其客户端经历了协议换代）。它的存在价值在供应链维度：HF 可达性受网络环境约束时的第二源，以及国产模型的首发地之一。
3. **文档规范化**。Model Card 概念出自 arXiv 1810.03993 ✅（Mitchell, Margaret 等，2018 首版、FAT* 2019，*Model Cards for Model Reporting*）：给每个模型配一张标准化的用途/数据/指标/伦理声明卡。工具化尝试是 tensorflow/model-card-toolkit（`model_card_toolkit/core.py:58` `class ModelCardToolkit():`，scaffold 自动生成卡片）——但该仓 2023-07-26 后归档（ERRATA §5）。概念本身反而胜利了：HF 平台把 Model Card 内化为 README 元数据规范，各家模型卡（Llama/Qwen/DeepSeek 系）都按此范式书写——**概念赢、工具死**是这一支的准确概括。

视图内还有一个泛称条目「model-index / 模型比对工具」（generic 无 slug，ERRATA §2）：模型横评索引在生态里以榜单（Open LLM Leaderboard 等）形态存在，不是可安装的仓库工具，原清单收录为条目属归类错误。

承接关系：hub 客户端（huggingface_hub/modelscope）是 §2 转换工具的输入端（GGUF 转换的 `llama.cpp/convert_hf_to_gguf.py` 读的就是 hub 权重布局）；Model Card 是 04 卡合规链（EU AI Act 技术文档要求）的最小载体。


### 7.2 工具横评

| 工具 | 定位（锚） | 机制 | 许可 | 维护 | 本地 | 精读 |
|---|---|---|---|---|---|---|
| huggingface_hub | HF Hub 官方 CLI/客户端（GitHub desc） | REST+git+Xet/LFS 传输；`huggingface_hub/src/huggingface_hub/hf_api.py:3104` 元数据、`:6441` 快照下载 | Apache-2.0 | 2026-11-27 | symlink | 精读 API 锚（另有讲透huggingface 单元） |
| ModelScope | MaaS 区域生态（GitHub desc） | Hub API 双轨（`modelscope/hub/api.py:52` 含 Legacy 层）+免费算力/部署服务 | Apache-2.0 | 2026-11-26 | clone | 精读 API 锚（本线 DW TRUE_100） |
| Model Card Toolkit | 卡片自动生成 | scaffold 模板化生成（`model_card_toolkit/core.py:58`） | Apache-2.0 | **2023-07-26 归档**（ERRATA §5） | clone | 精读源码锚 |
| model-index/模型比对 | 泛称条目 | —（榜单形态存在，非工具） | — | — | none | 不适用 |

技术对比段：huggingface_hub 与 modelscope 客户端是同构竞品（模型仓库 API+下载+上传），但生态位不同——前者是全球默认（工具链全部默认指向它），后者是区域第二源+服务层。互操作现状：ModelScope 兼容 HF 权重目录布局（download 后可直接喂 Transformers/转换脚本），HF 侧工具读 ModelScope 路径一般需改 endpoint 配置；「换源」在工程上是环境变量级操作，但**模型版本对齐**（同一 revision 是否同步）是隐性风险。文档层：MCT 归档后，卡片生成的事实工具是 HF 平台的 README 模板+元数据 YAML，Jupyter/Colab 里的手工流程。

### 7.3 批判

**第一，单点依赖的系统性风险没有解药**：huggingface_hub 是全链路入口（`huggingface_hub/src/huggingface_hub/hf_api.py:6441` 的 snapshot_download 被无数脚本硬编码默认 endpoint），HF 的一次事故（CDN、限流、政策下架）会同时打断训练/部署/评测；镜像（如本机常用的 hf-mirror）只解可达性、不解治理（revision 漂移、恶意权重投毒检测仍属平台）。**第二，Model Card 的「填写即合规」幻觉**：1810.03993 的设计意图是用卡片暴露局限与适用边界，实践里大量模型卡是营销页变体（选择性指标、无失败案例）；MCT 的归档（2023-07）说明「工具化强制模板」路线没跑通，规范化压力最终回到平台政策与法规（04 卡的 EU AI Act 映射）而非工具。**第三，model-index 条目的教训**：模型横评的需求真实存在，但被开源仓满足的是「榜单+评测框架」（Open LLM Leaderboard/Eval-Harness，属 03 卡评测线），原清单在部署族收一个不可安装的「比对工具」泛称，是把需求当工具收录。**第四，双源策略的隐性成本**：HF+ModelScope 双持虽提升韧性，但同一模型的两个 revision 可能不同步（量化变体、license 附注差异），生产管线应在模型卡/commit hash 级锁定，而不是仓级。

### 7.4 选型

| 需求 | 选 | 坑 |
|---|---|---|
| 默认全球生态、工具链兼容 | huggingface_hub | 锁 revision；网络受限环境预配镜像 |
| 网络韧性/国产模型首发/要免费算力 | ModelScope | 版本与 HF 源对齐核验；`HubApi` 新旧双轨注意文档代际 |
| 合规文档（卡） | HF 平台 README+YAML 模板（1810.03993 范式） | MCT 已归档勿新项目；卡片质量靠规范不靠工具 |
| 模型横评 | 走 03 卡评测线（榜单+框架） | 「比对工具」泛称无仓 |



## 8. 与原清单的勘误（内容级）

形式问题（重复/归档/泛称/stale）已在 `ERRATA-FORMAL.md` 钉版，本节只记内容级：

1. **「GGUF 转换脚本」条目暗示存在独立转换工具** → 实际是 llama.cpp 仓内单文件（`llama.cpp/convert_hf_to_gguf.py:170` 的 GGUFWriter 调用即全部「转换逻辑」），无独立项目/版本/发布。证据：仓内 ls + 形式重复已由 ERRATA §1 归并；内容补充：GGUF 是格式名非工具名，原清单两行（GGUF/llama.cpp 量化）实为「格式+量化」一件事。
2. **Megatron-npu「主托管在 Gitee」线索未获证实** → 本卡 11-28 两探 Gitee：`gitee.com/ascend/Megatron-LM` 404（`_raw/c/06/gitee-ascend-megatron.html`）、站内搜索页返回 849B JS 壳（`_raw/c/06/gitee-search-megatron.html`）。GitHub 侧实证：Ascend/Megatron-LM ★2、fork=false、pushed_at 2023-12-16、无描述（API 原始响应 `_raw/c/06/api-ascend-megatron.txt`）。结论：A 阶段 note 的「主托管在 Gitee」**待复核**，不得再引为事实。
3. **视图 license=none 六行的实际许可（本卡逐仓核 LICENSE 文件）**：① NVIDIA/TensorRT-LLM → **Apache-2.0**（`TensorRT-LLM/LICENSE:3` 明文 "This project is licensed under the Apache 2.0 license"）；② NVIDIA/Megatron-LM → 有 LICENSE 文件：`Megatron-LM/LICENSE:1` 声明适用于全部文件、:3-26 是 BSD-3-Clause 式全文（版权方 NVIDIA CORPORATION），其后为第三方代码许可清单；GitHub API 判 Other/NOASSERTION（catalog 归一为 none）——引用时写「BSD-3-Clause 式 NVIDIA 条款」而非 Apache，README 徽章（`Megatron-LM/README.md:10`）只写 license-Apache 属误导；③ BerriAI/litellm → LICENSE 首「Portions...」段实为 **MIT 主体 + litellm/enterprise/ 目录例外**的双许可；④ FMInference/H2O → `H2O/README.md:3` 徽章标 MIT 但仓内无任何 LICENSE 文件（`ls LICENSE*` 空）——徽章与事实不符，使用前需向作者确认；⑤ pytorch/pytorch → `pytorch/LICENSE:59-74` 为 BSD-3-Clause 式文本（多版权方，视图记 none）；⑥ microsoft/onnxruntime → `onnxruntime/LICENSE:1` "MIT License"（远端 404，API 无值）。
4. **PyTorch FSDP 被当独立工具收录** → 它是 pytorch 主仓模块（`torch/distributed/fsdp/_fully_shard/_fully_shard.py:102`），无独立仓/版本号，教程引用必须锚 torch 版本；且现役实现已是 FSDP2（逐参数、`@contract` 组合式），大量外部教程仍教 FSDP1（`pytorch/torch/distributed/fsdp/fully_sharded_data_parallel.py`），两代并存是事实上的使用陷阱。
5. **DeepSpeed-MII 呈「活跃工具」假象** → pushed_at 2025-06-30（未满 stale_2y 门槛，形式表不收），但 README 新闻止于 2024-01、`DeepSpeed-MII/README.md:36` 的 "2.5× vs vLLM" 是 2024-01 FastGen 口径——按工具现状评价应视为弃维护边缘，勿按 README 基准选型。
6. **KV 子家族 5 行中 4 仓全停更/近停更 + 1 行泛称** → 原清单形态暗示「工具箱生态」，实际该族活跃实现在引擎内（vLLM/SGLang 原生 KV 压缩/量化选项，vLLM README:34）；独立仓均为论文参考实现。选型应查引擎文档而非找独立工具。
7. **「Ollama Library」当独立条目** → 库页是 ollama.com Web 资产，GitHub 侧只有一个 ollama/ollama 仓（README:9 "Start building with open models."，GitHub desc 提及模型列表）；「Get up and running with Kimi, GLM, ...」是「GitHub desc」非仓内文档。Web 资产与代码仓混编是原清单常见模式（形式重复已钉 ERRATA §1）。
8. **Magpie「调度台」不可核实条目** → 主仓 slug 未定位（§6.1，⚠️ 仅第三方工具页佐证存在性）；原清单将其与合成数据 Magpie 并列收录，同名异物成立。建议清单层标「悬置，勿引用」。（审收补核 11-28：官方仓 `yetone/magpie` 已定位，见 §6.1；清单层补 slug 即可销案）


## 9. 开放问题与 2025–2026 趋势

趋势（每条带日期与来源；✅ 一手核 / ⚠️ 二手 / ⚡ 推断）：

1. ✅ **PD 分离 + 大规模 EP 成 2025–2026 引擎主战场**：SGLang 2025-05 在 96×H100 部署 DeepSeek PD 分离+大规模 EP（sglang README:41）、2025-09 GB200 Part II 3.8×prefill/4.8×decode（README:29）、2026-02 GB300 NVL72 25×（README:25）；LMDeploy 2025-06 经 Mooncake/DLSlime 集成 PD 分离（lmdeploy README:41）；vLLM 已列 "Disaggregated prefill, decode, and encode"（vllm README:39，2026-11-27 版）。趋势判断 ⚡：KV 传输中间件（Mooncake 类）正在独立成层。
2. ✅ **Blackwell 代际优化竞赛**：TRT-LLM blog26 "DeepSeek-V4 on NVIDIA Blackwell"（2026-07-17，trt-llm README:31）；TRT-LLM 1.4.0rc0（README:13）；TensorRT 11.X 移除弱类型/隐式量化（README:5，2026）；Megatron Core 0.19.0 支持 FP8/FP4（README:9,20）；SGLang-Jax 上 TPU（`sglang/README.md:28`，2025-10）。
3. ✅ **投机解码从论文变默认特性**：vLLM README:37 内置 "n-gram, suffix, EAGLE, DFlash" 四种（无需草稿模型的路线上桌，2026-11-27 版 README）。
4. ✅ **KV 量化谱系进引擎**：FP8/MXFP8/MXFP4/NVFP4 在 vLLM 量化清单（README:34）；学术独立仓全部停更（StreamingLLM 2024-07、H2O 2024-08、Quest/SnapKV 2025-07，视图 pushed_at）。
5. ✅ **训练栈仍活跃但重心迁移**：DeepSpeed 2026-05 SDMA for ZeRO-3（README:31）、Muon 优化器支持（README:29）、SuperOffload ASPLOS'26 荣誉提名（README:35）——offload/优化器是 2026 叙事；Megatron 补 EP/CP 轴（README:20）。
6. ✅ **网关 Rust 化与 MCP 化**：LiteLLM Router 已是 RustCore 的 Python 壳（`litellm/router.py:265`，2026-11-27 版）；Kong AI Gateway 面向 "LLM and MCP"（kong README:52）。
7. ⚠️ **AI 网关赛道 2026 拥挤**：第三方横评（Tyk/Northfrank/Dev.to 等，2026-11-28 检索）普遍收录 LiteLLM/Portkey/Kong/Bifrost 等 5-10 家——本线清单只覆盖其中 4 家，Bifrost 等新竞品未入线（见 §11）。

开放问题（待核实清单）：

1. ⚠️ **microsoft/onnxruntime 远端事件归因**：2026-11-27 三证 + 11-28 本卡两证（ls-remote not found + API 404）不可达；无任何官方声明佐证转移/改名/删除。唯一可靠姿势：盯 PyPI `onnxruntime` 与 onnxruntime.ai 官网是否持续发版（本卡未核，不写结论；审收补核 11-28 07:25：PyPI `onnxruntime` 最新 1.32.0、2026-11-13 发版，包仍在维护，`_raw/review/06/pypi-onnxruntime-summary.txt`；`microsoft/onnxruntime`、`microsoft/onnxruntime-genai`、`onnxruntime/onnxruntime`、`onnxruntime/genai` 四 slug 经 gh-proxy ls-remote 均不可达而对照 `onnx/onnx` 正常，`lsremote-review-20261128.txt`；归因仍无证据）。
2. ⚠️ **Magpie「调度台」官方仓**：仅 ai-tldr.dev 工具页佐证（2026-11-28），主仓 slug 待定。→ 审收补核（11-28 07:25）：`yetone/magpie` 已一手核实（API 200 + ls-remote，★42518，§6.1），本条销案、转入 A 阶段补录。
3. ⚠️ **Megatron-npu 主托管地**：Gitee 线索 404（§8-2）；昇腾用户的实际获取渠道未明（审收补核 11-28：Gitee API v5 两探均 403 Rate Limit，无新增证据，维持 ⚠️）。
4. ⚡ **onnxruntime-genai 同 404**（A 阶段记录，本卡未复核）——与主仓事件是否同源（审收补核 11-28：ls-remote 同样不可达，现状已复核；同源性仍无证据）。
5. ⚡ **TGI 之后的 HF 官方 serving**：TGI 维护模式并指路 vLLM/SGLang（TGI README:2-4）——HF Inference Providers 的默认引擎格局谁定，2026 未收口。


## 10. 引用清单

arXiv（全部 2026-11-28 抓 abs 页一手核实，原始响应 `_raw/c/06/arxiv-<id>.html`；标题/首作者与正文一致才算 ✅）：

| arXiv ID | 标题 | 首作者 | 年 | 状态 | 核实日期 |
|---|---|---|---|---|---|
| 2309.06180 | Efficient Memory Management for Large Language Model Serving with PagedAttention | Kwon, Woosuk | 2023 | ✅ | 2026-11-28 |
| 2312.07104 | SGLang: Efficient Execution of Structured Language Model Programs | Zheng, Lianmin | 2023 | ✅ | 2026-11-28 |
| 2211.17192 | Fast Inference from Transformers via Speculative Decoding | Leviathan, Yaniv | 2022 | ✅ | 2026-11-28 |
| 2401.09670 | DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving | Zhong, Yinmin | 2024 | ✅ | 2026-11-28 |
| 2205.14135 | FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness | Dao, Tri | 2022 | ✅ | 2026-11-28 |
| 2508.15601 | LMDeploy Accelerates Mixed-Precision LLM Inference with TurboMind | Zhang, Li | 2025 | ✅ | 2026-11-28 |
| 2104.04473 | Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM | Narayanan, Deepak | 2021 | ✅ | 2026-11-28 |
| 1910.02054 | ZeRO: Memory Optimizations Toward Training Trillion Parameter Models | Rajbhandari, Samyam | 2019 | ✅ | 2026-11-28 |
| 2304.11277 | PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel | Zhao, Yanli | 2023 | ✅ | 2026-11-28 |
| 2110.14883 | Colossal-AI: A Unified Deep Learning System For Large-Scale Parallel Training | Li, Shenggui | 2021 | ✅ | 2026-11-28 |
| 2309.17453 | Efficient Streaming Language Models with Attention Sinks | Xiao, Guangxuan | 2023 | ✅ | 2026-11-28 |
| 2306.14048 | H₂O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models | Zhang, Zhenyu | 2023 | ✅ | 2026-11-28 |
| 2406.10774 | Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference | Tang, Jiaming | 2024 | ✅ | 2026-11-28 |
| 2404.14469 | SnapKV: LLM Knows What You are Looking for Before Generation | Li, Yuhong | 2024 | ✅ | 2026-11-28 |
| 2402.02750 | KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache | Liu, Zirui | 2024 | ✅ | 2026-11-28 |
| 2406.02069 | PyramidKV: Dynamic KV Cache Compression based on Pyramidal Information Funneling | Cai, Zefan | 2024 | ✅ | 2026-11-28 |
| 2406.18665 | RouteLLM: Learning to Route LLMs with Preference Data | Ong, Isaac | 2024 | ✅ | 2026-11-28 |
| 2305.05176 | FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance | Chen, Lingjiao | 2023 | ✅ | 2026-11-28 |
| 1810.03993 | Model Cards for Model Reporting | Mitchell, Margaret | 2018 | ✅ | 2026-11-28 |
| 1802.04799 | TVM: An Automated End-to-End Optimizing Compiler for Deep Learning | Chen, Tianqi | 2018 | ✅ | 2026-11-28 |

**拒引记录**：2205.05158 抓取实证为 MIMO 预失真论文（*Frequency-domain digital predistortion...*，Wu, Yibo）——**不是** Orca（OSDI'22）；Orca 无 arXiv 版，正文引 USENIX 页：*Orca: A Distributed Serving System for Transformer-Based Generative Models*（Yu 等，OSDI 2022，`_raw/c/06/orca-usenix.html` ✅ 2026-11-28）。

其他 URL/仓内锚来源：`_raw/c/06/lsremote-onnxruntime-ascend.txt`（ls-remote×3）、`_raw/c/06/api-onnxruntime.txt`（API 404）、`_raw/c/06/api-ascend-megatron.txt`（API 200）、`_raw/c/06/gitee-*.html`（Gitee 两探）、`_raw/c/06/orca-*.xml/html`（Orca 定位）；Magpie 网关佐证 = ai-tldr.dev/tools/magpie（⚠️ 二手，2026-11-28 检索）。仓内锚共 207 处（按「路径/README:行」正则计、含同锚重复引用，字面去重 107 处；正文逐节标注），元数据一律引自 `research/_views/06.tsv`（A 阶段 2026-11-27/28）。


## 11. 📌 下一步

**D 阶段 understand 候选仓（2–3 个 + 理由）**：

1. **InternLM/lmdeploy**（8157★，本线 DW TRUE_100 已有）：TurboMind 混合精度引擎有论文锚（2508.15601 ✅ EuroSys'27），DeepSeek 系集成面宽（`lmdeploy/README.md:42` FlashMLA/DeepGemm/DeepEP/eplb + Mooncake/DLSlime PD 分离 `lmdeploy/README.md:41`）——是「国产引擎如何拼装 DeepSeek 技术栈」的最佳解剖样本；Python+CUDA 双层结构适合图谱。
2. **BerriAI/litellm**（64015★，网关线最大仓，无图谱）：正处于 Python→RustCore 迁移期（`litellm/router.py:265`），五种路由策略（`litellm/router.py:156`）+成本/护栏/日志的面大；讲透Agent 已有 DW 单元但无 understand 图谱，补齐后是网关线唯一深读资产。
3. **huggingface/huggingface_hub**（4080★，hub 层核心客户端）：纯 Python 中型仓（图谱成本低），`huggingface_hub/src/huggingface_hub/hf_api.py` 是全工具链事实入口（`:3104` model_info/`:6441` snapshot_download）；与 modelscope（DW TRUE_100 已有）形成双源互操作对照。

**待核实清单（下轮接力）**：① onnxruntime 远端事件归因（盯 PyPI/官网发版，不猜）；② Magpie「调度台」官方仓定位（审收已核：`yetone/magpie`，待 A 阶段补录）；③ Megatron-npu 主托管渠道（Gitee 之外试华为开发者社区/Ascend 官方文档）；④ onnxruntime-genai 现状复核；⑤ AI 网关新竞品（Bifrost 等）是否值得增补进线。


## 12. 〔图谱补核〕D 阶段源码级实证（2026-12-09 追加）
> 追加于 2026-12-09（主会话 glm-5.4）：D 阶段图谱单元的源码级实证回填，本节之前的原文未改。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引）；各条均为**静态读源码核实、未运行**（沿各单元 README 的口径）。展开见总纲 `00-overview.md` §9.2；入口目录均在 `work4ai/讲透宇宙/05-侦/讲透ModelOps/` 下。

- **huggingface_hub（全链收官：2,226 节点／3,855 边，U:L17）**：`validate_hf_hub_args` 只装饰 `HfApi` 105/176 个公开方法（`utils/_validators.py:42`）；`EntryNotFoundError` 是公共基类、远端 404 走 `RemoteEntryNotFoundError`（`errors.py:422`／`:440`／`:467`）；上传链只用 `SliceFileObj` 不加文件锁，`WeakFileLock` 是缓存／本地文件夹／沙箱缓存／令牌文件的共用锁（`utils/_lfs.py:22`／`utils/_fixes.py:77`）；`HfFileSystem` 不经 `hf_hub_download`、读内容直接 `http_get`（`hf_file_system.py:144`／`:608`／`:1166`）；`StringIO` 在 `CommitOperationAdd.__post_init__` 被拒（`_commit_api.py:199`）；卡片 `push_to_hub` 先 POST 远端 `validate-yaml`（`repocard.py:270`／`:218`）；`hf datasets sql` 的闸门只拦空查询与 DuckDB 点号元命令、不是白名单（`_dataset_viewer.py:63`）；`AGENTS.md` 滞后八处；CLI 实为 `typer_factory`＋vendored Click（U:L44）；发版说明链依赖仓外 `opencode` 二进制、对账循环修不平只打印 Warning 照样返回 0（同上，本单元只读未跑）。**工程含义**：做 SDK 封装时按上面几条设计异常捕获、并发上传与重试；「锁 revision」仍是第一原则。
- 入口：`huggingface_huggingface_hub/`（八节＋12 篇；图谱文件在 `/usr-data/data2/repos/agent-repos/huggingface/huggingface_hub/.understand-anything/`，U:L32）。
