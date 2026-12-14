# 模型操作 · 能力地图与学习路径（2026-12-09）

> 用途：给想系统学会「模型操作」的人（以及教学模式下的 agent）一张地图——六族各要会什么、本机能动手练什么、按什么顺序读。
> 读法：先做 §3 自评 → 挑得分最低的一族，按 §2 的四步走 → 每个主题在 §4 的路径表里取「digest → 图谱与 ONBOARDING → 族卡小节 → 书 → 课程」。所有入口都是本机已有资产；行号口径见各 digest（`_kb/digest/<id>.md`）。

## 1. 六族能力地图

| 族 | 要会什么（核心概念） | 本机能动手的 | 深读入口 |
|---|---|---|---|
| **A 改造**（PEFT／对齐／编辑／遗忘） | LoRA／QLoRA／DoRA 的低秩分解与秩–alpha 关系；PPO-RLHF 的四个模型；DPO／GRPO 各去掉了什么；知识编辑（ROME／MEMIT→EasyEdit）；机器遗忘（NPO／RMU）与评测（MUSE／TOFU／WMDP）；「编辑↔遗忘对偶」 | `unit-peft`、`unit-openrlhf`、`unit-verl`、`unit-open-unlearning`、`unit-trl`、`unit-easyedit`、`unit-llamafactory`（各带「新人第一周路线」） | `card-01a-peft-align-edit-unlearn` → 对应 unit digest → 族卡 §2–§5 |
| **A 压缩合并** | PTQ vs QAT；GPTQ／AWQ／SmoothQuant；INT8／NF4／FP8；GGUF；剪枝三形态与硬件落差；知识蒸馏；SVD-LLM；Model Soup→TIES→DARE；PI／YaRN；「算法层／运行时内核层／交换格式层」三层 | `unit-bitsandbytes`、`unit-mergekit`；llm-compressor／AutoGPTQ 等只有 repo-docs | `card-01b-compress-merge-context` → 两份 unit digest → 族卡 §2–§7 |
| **M Mapping 族** | 置换对称性与 linear mode connectivity；weight／activation matching；stitching（SN-Net）；超网络；CKA；OT fusion；「mapping network」四义 | `unit-vec2vec`、`unit-git-re-basin`、`unit-sn-net` | `card-02-mapping-family` → 三份 unit digest → 族卡 §2–§7 |
| **B 理解评测** | 归因五类与 SHAP 公理；sanity checks（相关性≠因果）；SAE／Transcoder 争议；LLM-as-judge 四偏差；评测六层与同源校验红线 | `unit-interpret`、`unit-shap`、`unit-lm-evaluation-harness`；TransformerLens／SAELens 的 DeepWiki（见 `XREF.tsv`） | `card-03-understanding` → unit digest → 族卡 §2–§6 |
| **C 安全合规** | 文本／图像水印；ℓp 对抗与 RobustBench；红队（garak／PyRIT／HarmBench）；护栏三代（校验器轨 vs 可编程轨）；DP-SGD／联邦；公平定义矩阵；许可四分类 | `unit-guardrails`、`unit-art`；garak 有既有图谱（`XREF.tsv`） | `card-04-safety-compliance` → 两份 unit digest；许可读 `audit-license` |
| **D 自动化管理** | HPO（TPE／贝叶斯优化／早期停止）；提示优化（DSPy／文本梯度）；实验跟踪；数据版本；LLM 可观测；合成数据；分词器互操作 | `unit-optuna`、`unit-dspy`；clearml 有既有图谱，mlflow／langfuse 等靠 DeepWiki | `card-05-automation-management` → 两份 unit digest → 族卡 §2–§8 |
| **E/F 部署获取** | KV cache 与 PagedAttention／连续批处理；PD 分离；量化推理（W8A8／FP8）；TP／PP／EP 切分；投机解码；图优化与编译；ONNX／TensorRT；模型库 revision 锁定 | `unit-huggingface-hub`；vLLM／SGLang 有既有图谱与 DeepWiki；容量估算用 skill `aib-*`；实战读 `exp-offline-vllm-deploy` | `card-06-deploy-acquire` → unit digest；skill `ai-deployment` |

## 2. 四步学法（每族通用）

1. **读 digest 定缺口**（约 10 分钟）：`_kb/digest/<族卡 id>.md`——看「关键结论」里哪几条说不出所以然。
2. **读族卡的 §0 与选型节**（约 30 分钟）：按 digest「去哪查」的行区间读源件；族卡的「与原清单的勘误」节是别人踩过的认知坑。
3. **上手一个仓**：读该仓 `onboarding/ONBOARDING.md` 的 §1–§2（是什么／五分钟架构），再照 §5「新人第一周路线」做（图谱单元都写了逐天路线与「不要尝试运行」的边界）。
4. **读一到两篇论文并讲出来**：从族卡「引用清单」里取（每个 arXiv ID 都现场核实过 abs 页）；用 skill `concept-3layer` 把其中一个概念讲到能写出最小示例。练习产出写成一张自己的经验卡（模板见 `TASKBOOK-EXPERIENCE.md`）。

## 3. 能力自评清单（每条 0＝没听过 · 1＝能说清 · 2＝用过 · 3＝能选型与排错）

- [ ] 能说清 LoRA 的低秩分解与秩／alpha 的关系，并解释 QLoRA 为什么省显存
- [ ] 能画出 PPO-RLHF 的四个模型与数据流，并说出 DPO／GRPO 各去掉了什么
- [ ] 能区分 PTQ 与 QAT，并为「部署到 vLLM」选一条量化路线（算法层 → 运行时 → 格式）
- [ ] 能解释 TIES 的三步与 DARE 的随机丢弃，并写出一份 mergekit 合并 YAML
- [ ] 能说清置换对称性如何让两个独立训练的模型可线性插值
- [ ] 能对任一归因图做 sanity check，并说出它为什么不能当因果证据
- [ ] 能为一个 LLM 出口设计护栏，并说出校验器轨与可编程轨的取舍
- [ ] 能判断一个仓的许可能否商用（认 LICENSE 原文，不认 API 字段）
- [ ] 能为一个 7B／70B 模型估算显存并选择 TP／PP 切分
- [ ] 能写出 KV cache 占用公式，并说出一种 KV 压缩法的代价
- [ ] 能为一次微调配好实验跟踪与数据版本，并做到可复现
- [ ] 引用任何「研究发现」前会核实 arXiv ID 与仓身份（同名异物）

评分：合计 ≥30 可独立做选型与排错；15–29 可在指导下落地；<15 先学 A 改造与 E/F 部署两族。

## 4. 主题学习路径表

「书」列是 `/usr-data/data2/book/_agent/INDEX.tsv` 的 id（机械盘，只 grep 这一个文件；先读 `_agent/digest/<id>.md`）；「课程」列是 `work4ai/讲透宇宙/01-学/讲透名校课程/` 下目录文件的行号（2026-12-09 口径，文件会更新——按课程号 grep 更稳）。

| 主题 | digest | 图谱与 ONBOARDING | 族卡小节 | 书（book-library id） | 课程（讲透名校课程） |
|---|---|---|---|---|---|
| 参数高效微调 | `card-01a-*` | `unit-peft`、`unit-openrlhf`、`unit-llamafactory` | 01a §2 | `8b556cfcdf`（Build a Large Language Model）、`eb483a1844`（Understanding Deep Learning） | CMU 11-667（`CMU-CS.md` L2522）、Stanford CS 25（`STANFORD-CS.md` L487） |
| 对齐与 RL 后训练 | `card-01a-*` | `unit-openrlhf`、`unit-verl`（大规模 RL 训练框架）、`unit-trl` | 01a §3 | `dd0d8a80bb`（Machine Learning from Human Preferences）、`a4ef03600d`（RL: An Introduction） | CMU 10-403（`CMU-CS.md` L1823） |
| 知识编辑与机器遗忘 | `card-01a-*` | `unit-easyedit`、`unit-open-unlearning` | 01a §4–§5 | —（读卡内引用清单） | — |
| 量化与压缩 | `card-01b-*` | `unit-bitsandbytes` | 01b §3 | `eb483a1844` | MIT 6.5940 TinyML and Efficient Deep Learning Computing（`MIT-EECS.md` L1402）、CMU 11-767 On-Device ML（`CMU-CS.md` L2750） |
| 剪枝与蒸馏 | `card-01b-*` | `unit-bitsandbytes`（低秩节另读卡） | 01b §4–§6 | — | MIT 6.5940（同上） |
| 模型合并 | `card-01b-*` | `unit-mergekit` | 01b §2 | — | — |
| 上下文扩展 | `card-01b-*` | —（HF `rope_scaling` 既有 DeepWiki） | 01b §7 | — | — |
| 模型缝合与重基准 | `card-02-*` | `unit-sn-net`、`unit-git-re-basin`、`unit-vec2vec` | 02 §3–§7 | `189b3cb09c`（The Principles of Deep Learning Theory） | — |
| 可解释性与归因 | `card-03-*` | `unit-interpret`、`unit-shap` | 03 §2–§3 | `12011ef806`（NLP with Transformers） | CMU 11-711（`CMU-CS.md` L2612） |
| 评测方法与 LLM-as-judge | `card-03-*` | `unit-lm-evaluation-harness`（OpenCompass 见 repo-docs） | 03 §6 | — | Stanford CS 329T Trustworthy ML（`STANFORD-CS.md` L2083） |
| 水印／对抗／红队／护栏 | `card-04-*` | `unit-art`、`unit-guardrails` | 04 §2–§5 | — | Stanford CS 329T（同上） |
| 公平与隐私 | `card-04-*`、`audit-license` | — | 04 §6–§7、许可审计 | `7dadc5e2a0`（Fairness and Machine Learning） | — |
| 自动化管理（HPO／跟踪／合成数据） | `card-05-*` | `unit-optuna`、`unit-dspy`（clearml 既有图谱） | 05 全卡 | `9b09d563f9`（AI Engineering） | Stanford CS 329S ML Systems Design（`STANFORD-CS.md` L2077） |
| 推理服务与分布式 | `card-06-*` | `unit-huggingface-hub`；vLLM／SGLang 既有图谱 | 06 §2–§4 | `9b09d563f9` | CMU 11-868 LLM Systems（`CMU-CS.md` L2900）、Stanford CS 229S Systems for ML（`STANFORD-CS.md` L1477） |
| 模型获取与版本治理 | `card-06-*` | `unit-huggingface-hub` | 06 §6 | — | — |

## 5. 三条推荐路线

- **应用工程师（要把模型部起来）**：E/F 部署获取 → A 压缩合并 → C 安全合规 → 读 `exp-offline-vllm-deploy`（vLLM 集群一键部署）→ 读 `exp-hetero-inference`（国产异构推理的分域瓶颈）。
- **算法工程师（要改模型）**：A 改造 → A 压缩合并 → B 理解评测 → M Mapping 族 → 读 `exp-mx-perf`（算子与量化优化的契约式做法）。
- **选型与评审（要做判断）**：`doc-00-overview`（§0 一页结论 → §3.3 选型速查 → §9 D 阶段增量）→ 六张族卡的 §0 与勘误节 → `audit-license` → `ledger-errata-formal`（形式勘误账：清单类材料怎么核）。

## 6. 口径

- 书的 id 取自 `/usr-data/data2/book/_agent/INDEX.tsv`（ai-ml 类 25 本）；引用书页前先读 `_agent/digest/<id>.md`。
- 课程行号是 2026-12-09 目录文件的行号；目录更新后以课程号为准。
- 图谱单元的仓清单以 `讲透ModelOps/UNDERSTAND.md` 为准（20 仓全链，verl 2026-12-14 收官）；未做图谱的仓只有 DeepWiki／repo-docs（查 `_kb/REPO-INDEX.tsv`）。
- 族卡是 2026-11-28 的研究快照，各卡末尾的〔图谱补核〕是 2026-12-09 起逐仓追加的源码级实证；两者不一致时以图谱补核为准并回 `UNDERSTAND.md` 末节「源码级勘误与坑」的 **<仓名>** 条（行号随增行漂移，按仓名找）。
