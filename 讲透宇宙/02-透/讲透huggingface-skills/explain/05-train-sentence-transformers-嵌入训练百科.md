# 05 · train-sentence-transformers：嵌入训练的百科式技能

## 角色定位
`skills/train-sentence-transformers/`（L08 层，31 节点）是全仓最重的单技能：16 篇 references + 14 个训练脚本 + 1 个挖掘工具，把 sentence-transformers 生态四族编码器的训练做成了百科。SKILL.md 只有 109 行，且 L8 开宗明义："**This SKILL.md is a router, not a manual.**"——它不装知识，只做路由。

## 内部结构
四族编码器是组织主轴（frontmatter description 枚举）：`SentenceTransformer`（bi-encoder，稠密/静态嵌入，管检索/聚类/去重）、`CrossEncoder`（reranker，两段式检索的第二级）、`SparseEncoder`（SPLADE 学习型稀疏检索）、`MultiVectorEncoder`（ColBERT late-interaction，逐 token 嵌入 MaxSim 打分）。references 按两个维度铺开：每族一份损失全集（losses_sentence_transformer.md 246 行等四篇）+一份评估器全集（evaluators_* 四篇）；再叠加通用维度——model_architectures（本质是 torch.nn.Sequential：Transformer+Pooling+可归一化层的解剖）、dataset_formats（数据集如何映射损失、hard negatives 重塑）、prompts_and_instructions（E5/BGE/GTE/Qwen3-Embedding 的 query:/passage: 前缀机制）、base_model_selection（排行榜双排序：downloads 看验证过的、trending 看新 SOTA）、training_args、hardware_guide（嵌入训练吃内存带宽不吃算力）、hf_jobs_execution、troubleshooting。scripts/ 14 个 train_*_example.py 按"族×变体"矩阵铺开：四族基础模板 + 蒸馏版×3 + 多语言化/Matryoshka（一套权重多维度截断）/LoRA/多数据集混训/静态嵌入变体，外加 mine_hard_negatives.py（199 行，用现成 bi-encoder 全量编码语料挖最难负例）。

## 外部连接
SKILL.md:12 的指令把新人推向 `scripts/train_<type>_example.py` 生产模板；上游连 Hub（基座选择走排行榜数据，与 huggingface-best 技能方法论同源）；下游经 hf_jobs_execution 与 HF Jobs 托管训练衔接；蒸馏模板连接 teacher/student 两条模型线。

## 数据流
标准流：选基座（base_model_selection 双排序）→塑数据（dataset_formats 映射损失；需要时 mine_hard_negatives 挖负例）→拷对应族的基础模板（或蒸馏/LoRA 变体）→本地或 HF Jobs 训练→评估器全集选对应 evaluator→push Hub。SKILL.md:12 特意警告模板里有"load-bearing scaffolding"（autocast 助手、model card 类、logger 静默清单、force=True、seed、TF32、版本兼容 import、命名评估器指标处理）——"prior agent runs have repeatedly missed when rolling their own"，即此前 agent 从合成片段自造脚本时反复漏掉这些承重结构。

## 设计决策
①router 模式：主文档只答"去哪找"，知识密度放进 references 渐进披露——对 token 预算友好的同时避免主文档与细节漂移；②族×变体矩阵化模板：宁可模板多（14 个），不让 agent 自己组装矩阵组合；③把"前人翻车记录"写进指令：明确说模板含承重脚手架、禁止凭 SKILL.md 合成脚本——这是对 LLM 使用者的针对性防御；④评估器与损失对称成篇：每族训练侧与评测侧各一份，镜像结构降低检索成本。

## 关键锚速查
- `SKILL.md:8` "This SKILL.md is a router, not a manual."；`:12` 承重脚手架警告与"prior agent runs have repeatedly missed"原文；全文仅 109 行
- 损失四部曲：`references/losses_sentence_transformer.md`（246 行）/`losses_cross_encoder.md`/`losses_sparse_encoder.md`/`losses_multi_vector_encoder.md`
- 评估器四部曲：`references/evaluators_sentence_transformer.md`/`evaluators_cross_encoder.md`/`evaluators_sparse_encoder.md`（默认 dot product）/`evaluators_multi_vector_encoder.md`（端到端 MaxSim）
- 横向维度：`references/model_architectures.md`（Sequential 解剖）/`prompts_and_instructions.md`（E5/BGE/GTE/Qwen3-Embedding/Nomic/Instructor 的 query:/passage: 前缀）/`base_model_selection.md`（downloads+trending 双排序）/`hardware_guide.md`（内存带宽约束）
- 模板矩阵：`scripts/train_sentence_transformer_example.py`（227 行入门）→蒸馏 303 行/多语言化 308 行/Matryoshka 212 行/LoRA 275 行/多数据集 258 行/静态嵌入 273 行；cross 族 253/254/282 行；sparse 蒸馏 262 行；`mine_hard_negatives.py` 199 行

## 新人提示
入口永远是 SKILL.md 的路由表：先定族，再定变体（蒸馏/LoRA/Matryoshka），拿到模板路径直接拷。改模板时不确定某段"奇怪"代码能否删——先当它承重。想提升对比训练质量而正负例区分度不够，mine_hard_negatives.py 是第一站。选基座别信硬编码"最佳"，base_model_selection 的双排序法（downloads 验证成熟度、trending 捕新 SOTA）就是为排行榜数月轮换设计的。
