# model-ops · 阶段 D 候选队列（understand 图谱 + ONBOARDING + explain）——待用户裁决

> 起草 2026-11-28 04:5x（主会话，零 token 盘点）。数字来源：`catalog.tsv`（A2 工人 04:47 初版）+ 本地克隆现场 `find`/`git log`。规模纪律（[[report-scale-before-long-campaigns]]）：先给档位，默认最省档。

## 0. 为什么要裁决

- understand 全链（图谱+ONBOARDING+explain 12 篇）单仓成本：经验值 **≈ 文件数 / 12 ≈ 批数**（裁 tests/docs/examples 后），4 并发 ~15–20 min/批；本线当前只能开 ≤2 个工人 → 单仓墙钟 ≈ 批数 × 15–30 min。千文件级仓一仓就是一夜。
- 252 个 slug（A2 初版口径；F 批后 262）里 **19 个已有图谱**（vLLM/SGLang/TensorRT/TensorRT-LLM/TVM/MLC-LLM/Triton/TransformerLens/DeepSpeed/pytorch/unsloth/AWQ/SmoothQuant/garak/ClearML/tokenizers/tiktoken/StreamingLLM/Quest）——不重做，卡片阶段直接引用。
- DeepWiki 已覆盖 85（既有）+ 80（本线）仓；repo-docs 87 仓只有 README——**图谱优先给"只有 README、但又是核心"的仓**，收益最大。

## 1. 候选表（★ = 2026-11-27 核实；文件数 = 本地克隆现场计数，src = 再裁 tests/docs/examples/benchmarks）

| 仓 | 族 | ★ | 本地 | 克隆 HEAD 日期 | 文件 / src | 知识源 | 理由 |
|---|---|---|---|---|---|---|---|
| OpenRLHF/OpenRLHF | A-align | 10.2k | 软链 | 2026-11-03 | 112 / 69 | 既有 DW | RLHF 全栈最小实现，一晚可完 |
| arcee-ai/mergekit | A-merge | 7.5k | 克隆 | 2026-10-31 | 201 / 168 | 新 DW | 合并事实标准，SLERP/TIES/DARE/passkey 全在这 |
| bitsandbytes-foundation/bitsandbytes | A-quant | 8.6k | 软链 | 2026-10-27 | 185 / 140 | 新 DW | 8-bit 内核层（int8/NF4），量化三层里的"运行时"层 |
| hiyouga/LLaMA-Factory | A-peft | 76k | 克隆 | 2026-11-25 | 653 / 419 | 既有 DW | 一键微调框架代表（应用型） |
| huggingface/trl | A-peft/align | 19.8k | 软链 | **2026-09-29** | 613 / 402 | 既有 DW | HF 官方训练库（SFT/DPO/GRPO） |
| huggingface/peft | A-peft | 21.9k | 软链 | **2026-09-29** | 1053 / 653 | 既有 DW | PEFT 本体库；LoRA/DoRA/IA3 的参考实现 |
| verl-project/verl | A-align | 24.4k | 软链 | **2026-08-19** | 1199 / 621 | 既有 DW | RL 训练栈（FSDP/Megatron 后端） |
| stanfordnlp/dspy | D-prompt | 39.3k | 软链 | **2026-05-28** | 528 / 172 | 既有 DW | 提示优化"模块化编程"范式本体 |
| optuna/optuna | D-hpo | 15.1k | 软链 | 2026-10-20 | 484 / 281 | 既有 DW | HPO 事实标准（TPE/剪枝/多目标） |
| guardrails-ai/guardrails | C-guard | 7.6k | 克隆 | 2026-08-26 | 563 / 232 | 新 DW | 护栏运行时代表（validators 链） |
| shap/shap | B-attrib | 25.9k | 克隆 | 2026-11-24 | 619 / 323 | 既有 DW | 归因事实标准（SHAP 值/TreeExplainer） |
| EleutherAI/lm-evaluation-harness | B-eval | 14.5k | 软链 | **2026-09-14** | 16415 / 15607 | 既有 DW | 评测事实标准；**必须裁 `lm_eval/tasks/`**（~15k 任务 YAML），裁后 ~800 文件 |
| modelscope/ms-swift | A-peft | 16.2k | 克隆 | 2026-11-27 | 1655 / 628 | 既有 DW | 国产一键训练框架（备选） |
| InternLM/lmdeploy | E-infer | 8.2k | 软链 | 2026-10-30 | 2002 / 1577 | 新 DW | 国产推理引擎（vLLM/SGLang 已有图谱） |
| NVIDIA/Megatron-LM | E-train | 18.6k | 软链 | **2026-09-07** | 3311 / 1010 | 既有 DW | 并行策略参考实现（备选，大） |
| BerriAI/litellm | E-gw | 64k | 克隆 | 2026-11-13 | 16053 / 9634 | 既有 DW | **不建议** understand（TS 巨仓），靠 DeepWiki |

## 2. 三档（默认最省档）

| 档 | 内容 | 预计 | 产出 |
|---|---|---|---|
| **S 最省（推荐先做）** | OpenRLHF + mergekit + bitsandbytes + guardrails（4 仓，均 ≤ 570 文件，均有本线新 DeepWiki 可交叉） | 1 晚 | 4 图谱 + 4 ONBOARDING + explain 各 6 篇（小仓口径） |
| M 精简 | S + LLaMA-Factory + trl + optuna + dspy（+4，共 8） | 2 晚 | 8 套 |
| L 全量 | M + peft + verl + shap + lm-evaluation-harness（裁后）+ ms-swift 或 lmdeploy（共 13–14） | 3–4 晚 | 覆盖六大族核心 |

不建议进队列（靠 DeepWiki/README 即可）：llama.cpp（136k★但 C/CUDA 巨仓，DW 既有）、ollama、ray、langfuse、litellm、mlflow、wandb、pytorch（已有图谱）、ColossalAI（与 Megatron/DeepSpeed 重叠）。

## 3. 开工前要定的两件事

1. **软链仓的旧 HEAD**：trl/peft/verl/dspy/lm-eval/Megatron 指向别线克隆，HEAD 停在 2026-05~09。两条路：(a) 就旧 HEAD 做图谱并在 meta 里钉 commit（零副作用，**默认**）；(b) 在本线 `repos/` 下另做一份新克隆替换软链（不动别线仓）。**不做** `git pull` 别线仓（会动 vLLM/TransformerLens 等线的 fingerprints 基线）。
2. **大仓裁剪口径**：lm-evaluation-harness 裁 `lm_eval/tasks/`、`tests/`、`docs/`；peft/verl 裁 `tests/`、`examples/`、`docs/`；一律 `.understandignore` 锚定根路径（裸目录模式会误伤 src 内同名子目录——DeepChat 轮钉版）。

## 4. 建议裁决方式

回一句即可：「S」/「M」/「L」或点名若干仓；以及软链仓取 (a) 还是 (b)。D 阶段在 C 阶段六卡审收后开。

## 5. C 阶段补充（2026-11-28 七卡审收后追加）

七张深研卡（`research/01a…06`）的「下一步」节各提了图谱候选，合计 **21 个仓**：与 §1 重叠 5 个（mergekit / lm-evaluation-harness / dspy / optuna / lmdeploy，已在三档内），**新增 16 个**。下表只列新增（★/推送/知识源取自 `catalog.tsv` 09:35 版；文件数为本地现场计数；软链仓注明 HEAD 日期）。

| 卡 | 仓 | 族 | ★ | 最近推送 | 本地 | 知识源 | 文件 / src | 卡内提名理由 |
|---|---|---|---|---|---|---|---|---|
| 01a | locuslab/open-unlearning | A-unlearn | 630 | 2026-11-26 | 克隆 | 新 DW 36 页 | 300 / 286 | 遗忘方法的收口库（各法统一入口 + links 索引） |
| 01a | zjunlp/EasyEdit | A-edit | 2.9k | 2026-11-07 | 软链（HEAD 10-04） | 新 DW | 1047 / 987 | 模型编辑枢纽（KN/MEMIT/ROME 等实现） |
| 01a | meta-pytorch/torchtune | A-peft | 5.8k | 2026-11-19 | 克隆 | 新 DW | 830 / 524 | 微调库代际更替对照组（旧库停更线） |
| 01a | google/tunix | A-peft | 2.5k | 2026-11-27 | 克隆 | 新 DW | 958 / 505 | 同上（新世代 Jax 系），二选一即可 |
| 01b | vllm-project/llm-compressor | A-quant | 4.0k | 2026-11-27 | 软链（HEAD 11-16） | 新 DW | 838 / 267 | 量化/稀疏落地到 vLLM 的主通道 |
| 01b | intel/auto-round | A-quant | 1.7k | 2026-11-27 | 克隆 | 新 DW | 1220 / 750 | 卡内标"次选"（与 llm-compressor 二选一） |
| 02 | samuela/git-re-basin | M-rebasin | 520 | 2023-03-07 | 克隆 | 仅 repo-docs | 65 / 65 | 重基准原始仓；**图谱是唯一深知识源** |
| 02 | ziplab/SN-Net | M-stitch | 247 | 2023-03-28 | 克隆 | 仅 repo-docs | 360 / 360 | 缝合原始仓；同上 |
| 02 | rjha18/vec2vec | M-align | 296 | 2026-07-07 | 克隆 | 新 DW | 48 / 48 | 潜空间反演/表征对齐代表（小而新） |
| 03 | openai/transformer-debugger | B-mech | 4.1k | 2026-04-15 | 软链（HEAD 04-15） | 既有 DW | 259 / 259 | 机械可解释性交互调试（研究原型） |
| 03 | interpretml/interpret | B-attrib | 7.0k | 2026-11-23 | 克隆 | 新 DW | 499 / 389 | 归因通用库（InterpretML：EBM + SHAP/PDP 等，与 shap 并列提名） |
| 04 | Trusted-AI/adversarial-robustness-toolbox | C-adv | 6.3k | 2026-11-27 | 克隆 | 仅 repo-docs | 992 / 654 | 对抗鲁棒工具箱事实标准（IBM 系） |
| 04 | NVIDIA-NeMo/Guardrails | C-guard | 7.6k | 2026-11-27 | 克隆 | 仅 repo-docs | 2555 / 854 | 护栏"可编程轨"（Colang）；与 S 档的 guardrails-ai 是两条范式，见下 |
| 04 | guillaumemeyer/watermarks-remover | C-wm | 29k | 2026-11-23 | 克隆 | 新 DW | 299 / 108 | 水印攻击侧代表；极小，可顺手做 |
| 05 | langfuse/langfuse | D-mon | 38k | 2026-11-27 | 软链（HEAD 11-13） | 既有 DW | 7947 / 7947 | **不建议**（TS 巨仓，裁不动） |
| 06 | BerriAI/litellm | E-gw | 64k | 2026-11-27 | 软链（HEAD 11-13） | 既有 DW | 15839 / 9802 | **不建议**（与 §2 同） |
| 06 | huggingface/huggingface_hub | F-hub | 4.1k | 2026-11-27 | 软链（HEAD 09-29） | 既有 DW | 503 / 255 | 获取与检索族本体库（HF API 客户端） |

**与 §1–§2 的两处分歧**（需你定）：

1. **护栏二选一或都做**：`guardrails-ai/guardrails`（★7.6k，validators 链，563/233，有本线新 DW，在 S 档）是"校验器轨"；`NVIDIA-NeMo/Guardrails`（★7.6k，Colang 可编程对话轨，2555/854，只有 repo-docs）是"可编程轨"。**默认只做前者**；后者要进就 L 档点名（图谱对它收益反而大，因为没有 DeepWiki）。
2. **litellm**：06 卡提名（网关事实标准），本提案不建议（TS 巨仓）。折中＝靠既有 DeepWiki，不进图谱。

**并入后的三档（覆盖你原话"挑 10–15 仓"）**：

| 档 | 名单 | 仓数 |
|---|---|---|
| **S 最省（推荐）** | OpenRLHF、mergekit、bitsandbytes、guardrails-ai ＋ **M 族三小仓**（git-re-basin / SN-Net / vec2vec，合计 473 文件，直接对应你问的 mapping network） | 7 |
| M 精简 | S ＋ LLaMA-Factory、EasyEdit、open-unlearning、interpret、ART、huggingface_hub | 13 |
| L 全量 | M ＋ torchtune（或 tunix）、llm-compressor、transformer-debugger、lmdeploy、optuna、dspy、trl、lm-evaluation-harness（裁 `lm_eval/tasks/`） | 20–21 |

可点名加塞：watermarks-remover（108 src，极小）、NeMo Guardrails（854 src）、auto-round（750 src，与 llm-compressor 二选一）、ms-swift、Megatron-LM。维持不建议：langfuse、litellm、llama.cpp、ollama、ray、mlflow、wandb、pytorch、ColossalAI。

**§3(1) 的补充事实**：本线软链仓里 HEAD 落后远端的现有 4 个已知例——opencompass / mlflow / lmdeploy（10-30，远端 11-27）/ **kubeflow/trainer**（F 批新发现，HEAD b514f69f 落后远端 2a6010b）。新增候选里 HEAD 较旧的软链仓：transformer-debugger（04-15，但远端最后推送也是 04-15，不算落后）、lm-evaluation-harness（09-14）、huggingface_hub（09-29）、EasyEdit（10-04）。取 (a) 就旧 HEAD 时需在 meta 里钉 commit。

**留给你裁决（回一句即可）**：① 档位 S / M / L 或点名；② 软链旧 HEAD 取 (a) 就地钉 commit 还是 (b) 另克隆；③ 护栏只做 guardrails-ai，还是把 NeMo Guardrails 也排进。

---

## 勘误（按日期追加，正文表格不回改）

- **2026-11-28（D 阶段进图后）**：L65 vec2vec 行的定位「潜空间反演/表征对齐代表」不准确——按 `README.md:5-9` 与 `README.md:53`（论文《Harnessing the Universal Geometry of Embeddings》，arXiv 2505.12540），vec2vec 是**用 GAN 在不同嵌入模型的潜空间之间做翻译**（无监督 GTE → 有监督 GTR，保持语义关系；另有 fMRI 被试间翻译支线）；「反演」（嵌入→文本）只是评测链路里被关闭的 vec2text 支线（`eval.py:150`，`utils/utils.py:76-84` 只支持 gtr）。进图时的 `scan-result.json` 描述已于 14:3x 改正；精讲见 `work4ai/讲透宇宙/05-侦/讲透ModelOps/rjha18_vec2vec/`。L64 SN-Net 行「缝合原始仓」无误（CVPR 2023，arXiv 2302.06586，四个独立实验子目录 + 一个 vendored timm fork）。
