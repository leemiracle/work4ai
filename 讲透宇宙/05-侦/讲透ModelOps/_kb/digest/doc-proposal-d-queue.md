---
unit: doc-proposal-d-queue
title: 阶段 D 候选队列（understand 图谱＋ONBOARDING＋explain）
type: doc
source: PROPOSAL-D-understand-queue.md
level: 工程
topics: [understand 候选队列, 三档裁决, 单仓成本经验值, 软链仓旧 HEAD, 大仓裁剪口径, 护栏双范式, mapping 三小仓, vec2vec 勘误]
related: [unit-openrlhf, unit-mergekit, unit-bitsandbytes, unit-guardrails, unit-vec2vec, unit-git-re-basin]
---
# D 阶段 understand 图谱队列的裁决提案：三档（默认最省）＋开工前两件事＋七卡提名并档
决定本线哪些仓进 understand 全链（图谱＋ONBOARDING＋explain）的提案，2026-11-28 起草、待用户裁决。复用这条流水线时按 §0 成本模型 → §1/§5 候选 → §2 与并入后三档 → §3 开工决定 → §4/§5 末裁决回话格式 的顺序读。

## 根本价值
解决「有限的 understand 工人该投给哪些仓」：给出单仓成本经验值与三档菜单，并把七张深研卡的提名并入统一排序。独特之处是每个候选都带 ★／本地状态／克隆 HEAD 日期／文件数（裁前/裁后 src）／知识源等列的现场事实，裁决只需回一句话。

## 关键结论
- 成本模型（L7）：understand 全链单仓 ≈ 文件数/12 ≈ 批数（裁 tests/docs/examples 后），4 并发 15–20 min/批；本线只能开 ≤2 工人时单仓墙钟 ≈ 批数×15–30 min，千文件级仓一仓就是一夜。
- 252 slug（A2 初版口径；F 批后 262）里 19 个已有图谱（vLLM/SGLang/TensorRT/TVM/Triton/DeepSpeed 等）不重做（L8）；图谱优先给「只有 README、但又是核心」的仓（repo-docs 87 仓只有 README）（L9）。
- 原始三档（L36-38）：S 最省＝OpenRLHF＋mergekit＋bitsandbytes＋guardrails（4 仓均 ≤570 文件，1 晚）；M＝S＋LLaMA-Factory/trl/optuna/dspy 共 8（2 晚）；L＝M＋peft/verl/shap/lm-eval（裁后）等共 13–14（3–4 晚）。
- 并入七卡提名后三档（L84-86）：S＝4 仓＋M 族三小仓（git-re-basin/SN-Net/vec2vec 合计 473 文件）共 7；M 精简＝S＋LLaMA-Factory/EasyEdit/open-unlearning/interpret/ART/huggingface_hub 共 13；L 全量共 20–21。七卡「下一步」合计提名 21 仓、与 §1 重叠 5、新增 16（L53）。
- 开工前两件事（L44-45）：软链仓旧 HEAD 取 (a) 就旧 HEAD 做图谱并在 meta 钉 commit（零副作用、默认）或 (b) 本线 repos/ 下另克隆替换；不做 git pull 别线仓（会动 vLLM/TransformerLens 等线的 fingerprints 基线）。大仓裁剪一律 .understandignore 锚定根路径——裸目录模式会误伤 src 内同名子目录（DeepChat 轮钉版）。
- 两处分歧（L77-78）：护栏双范式 guardrails-ai（校验器轨、有本线新 DW）vs NVIDIA-NeMo/Guardrails（Colang 可编程轨、只有 repo-docs），默认只做前者；litellm 06 卡提名但本提案不建议（TS 巨仓），折中＝靠既有 DeepWiki 不进图谱。
- 大仓警示：lm-evaluation-harness 16415/15607 文件必须裁 `lm_eval/tasks/`（~15k 任务 YAML）、裁后 ~800 文件（L26）；litellm 16053/9634 不建议 understand（L30）。
- 维持不建议名单：llama.cpp/ollama/ray/langfuse/litellm/mlflow/wandb/pytorch/ColossalAI（L40、L88）。
- 软链 HEAD 落后已知例＝opencompass/mlflow/lmdeploy/kubeflow-trainer 4 个；新增候选里 HEAD 较旧的软链仓有 transformer-debugger/lm-evaluation-harness/huggingface_hub/EasyEdit（L90）。
- 勘误（L98）：vec2vec 行定位「潜空间反演/表征对齐代表」不准确——按仓 README 与论文（arXiv 2505.12540），vec2vec 是用 GAN 在不同嵌入模型的潜空间之间做翻译（无监督 GTE→有监督 GTR）；「反演」只是评测链路里被关闭的 vec2text 支线；SN-Net「缝合原始仓」无误。

## 去哪查
- L1-9 §0 为什么要裁决：成本经验值＋已有图谱 19＋图谱优先级口径
- L11-30 §1 候选表：16 仓现场事实（★/本地/HEAD 日期/文件数/知识源/理由）
- L32-40 §2 三档：S/M/L 菜单＋不建议名单
- L42-49 §3-§4 开工前两件事与裁决回话格式
- L51-92 §5 C 阶段补充：七卡 21 仓提名表＋两处分歧＋并入后三档＋裁决三问
- L96-98 勘误：vec2vec 定位改正（按日期追加、正文表格不回改）

## 何时来查
- 问「D 阶段为什么选这些仓／某仓为什么没进队列」→ 读 L84-86 并入后三档与 L40/L88 不建议名单
- 要估一个新仓的 understand 成本 → L7 公式＋L13-30 候选表文件数列对照
- 问「软链仓能不能 pull 更新」→ L44 明令不做及原因、(a)/(b) 两路
- 查 vec2vec 真实定位 → L98 勘误（GAN 潜空间翻译），再转 unit-vec2vec

## 局限与勘误
- 文档自述为待裁决提案（L1），档位与名单以用户裁决为准，非既成事实。
- 文件数／★／HEAD 日期均为 2026-11-27/28 快照（L3、L11、L53），正文表格约定不回改。
- 文末勘误自纠：vec2vec「潜空间反演」定位不准（L98）。
- 数字来源为 catalog.tsv A2 工人 04:47 初版（L3）；slug 口径 F 批后已 252→262（L8 自注）。
