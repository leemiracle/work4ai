---
unit: card-p9-minimind-panorama
title: P9 MiniMind 同类项目全景卡
type: card
source: projects/p9-minimind-panorama.md
level: 工程
topics: [MiniMind 生态, 同类项目对照, 证据等级, 训练框架, 推理部署, 选型决策表, 贴文核实, 许可陷阱]
related: [card-p8-minimind-deepdive, card-p2-ecosystem-pattern, doc-agent-methodology]
---
# MiniMind 同类项目全景：七类同类仓逐条核实＋九场景「怎么选」决策表
把第三方贴文「七类同类项目」逐条对本机证据核实（五级证据），产出带证据等级画像、七类总表、谱系图与九场景决策表（L3）；给选型 agent 当导航，MiniMind 本体以 P8 卡为准（L3）。

## 根本价值
解决「开源 LLM 训练/部署生态哪个仓适合我」的选型问题。独特之处＝**五级证据等级＋slug 现状钉版**：贴文是待核实对象不是证据（L15）；SmolLM2/phi-4/smolvlm/onnxruntime-genai 已 404、verl 已 301 迁 verl-project、Qwen2.5-VL slug 现指 Qwen3-VL、TinyLlama 与 gemma_pytorch 已归档（L18）——引用仓现状前先查这张表。

## 关键结论
- 证据等级：A 源码级／B 一手文档／C 二手 DeepWiki 快照（可能滞后）／D 已核实元数据（GitHub API 2026-11-26）／E 贴文原话且本机无料——标 ❓ 不得升级成事实（L9-14）。
- MiniMind 坐标：一仓横跨三类半（教学型＋中文从零＋多模态扩展顶部）、与训练框架类刻意对立（训练零框架）、与推理部署类唯一主动集成（rollout_engine Torch+SGLang）、最远坐标 Qwen3＝结构对齐对象——四分句均在 L157；L449 另佐证对立与集成。
- 贴文「Karpathy 系几乎不断更新迭代」❌：nanoGPT README 明确声明 deprecated 并导流 nanochat（L212）；nanochat speedrun 现行 ~1.5 小时/~$48，贴文「约 4 小时、约 100 美元」过时/粗化（L226）。
- baby-llama2-chinese 两条 ❌：「24G 单卡」实为 4×3090 多卡口径（L257）；「补了 LoRA 与 LongBench」两级证据均无：SFT 明确 Full FT、DW 零命中（L258）；反向亮点：数据清洗代码在仓内，比 MiniMind 透明（L260）。
- OLMo 实为 1B/7B/13B/32B 四档、1B/7B=4T、13B=5T tokens——贴文「7B 训 5T」张冠李戴（L305）；开放四件套（权重/数据/代码/每 1000 步 ckpt＋WandB 日志）最全（L306）；本体仓已停更、最新迁 OLMo-core（L304）。
- 第四类「共同缺陷＝训练过程不透明」有反例：TinyLlama 中间 checkpoint 全程滚动发布（L348）；「Llama 是 MiniMind 上游原料」主体错位——结构与数据主线是 Qwen3，从 Meta 流入的是 MobileLLM「深窄优于宽浅」论文结论（L350）；MobileLLM 许可实质 FAIR NC 非商用、与本类 Apache/MIT 形成最大许可反差（L360）。
- picotron 贴文「3B 四维并行」两个半对：「四维并行」「极简（每文件<300 行）」「教学工业之间」✅（L404/L406/L407），「3B」无据——示例只有 1B/1.1B/7B（L405）；step1-8 分步教程仓是「MiniMind 学并行」的下一站（L408）。
- slime 是 GLM-4.5～GLM-5.3-Flash 全系的 RL 后训练框架（L420）；其 delta weight sync（共享存储发增量字节）与 MiniMind 磁盘+POST /update_weights_from_disk 是同一问题两个量级的解法（L420、L611）。
- vLLM vs SGLang 对仗成立：PagedAttention（KV 分页调度）vs RadixAttention（前缀复用）+结构化输出（L463-464）；2026 增量＝SGLang 已成 verl/slime 等 RL 框架的 rollout 基座（L465、L449）；多模态代际：MiniCPM-V 4.7 已是 35B-A3B MoE+1B 双档、35B 档非「轻量」（L508）。
- 账本判定分布（54 行）：✅33｜⚠️15｜❌3｜❓2（L584）；❌ 三条的错法全是对旧版 README 或传闻的记忆残留（L584）。
- 方法论启示：框架取舍是分层决策——**要人读懂的层手写、要机器跑稳的层借力**（L606）；许可是同类项目的第一过滤器，且有 badge 与 LICENSE 不一致（Megatron）、代码仓与权重许可分离（gemma）两种陷阱（L612）。

## 去哪查
- L1-3 文首定位
- L5-102 §0 头部：证据等级图例、slug 现状、对照表、短名
- L104-208 §1 谱系总图：mermaid、坐标、七类总表、未列九仓
- L210-247 §2 第一类 Karpathy 六仓
- L249-294 §3 第二类 中文从零训练＋三列对照
- L296-342 §4 第三类 完全开放预训练
- L344-382 §5 第四类 小参数量产模型
- L384-445 §6 第五类 训练框架
- L447-482 §7 第六类 推理部署
- L484-521 §8 第七类 多模态小模型
- L523-584 §9 贴文核实账本（54 行）
- L586-602 §10 「怎么选」决策表（九场景）
- L604-612 §11 方法论启示（7 条）
- L616-625 验收记录

## 何时来查
- 问「从零训练/微调/RL/部署选哪个仓」→ L586-602 决策表
- 问「贴文对某仓的说法真假」→ L523-584 账本
- 问「某仓 slug/许可/归档现状」→ L18、L22-75 对照表
- 问「MiniMind 在同类生态中的位置」→ L155-157

## 局限与勘误
- **类编号双轨**：mermaid 图与 §1.2（L110/L133/L137、L157）按「多模态＝第五类、训练框架＝第六类、推理部署＝第七类」计数；章节标题（L384/L447/L484）却是「§6 第五类训练框架／§7 第六类推理部署／§8 第七类多模态」——读「第 X 类」以所在节为准（本 digest 用类名）。
- 验收（L616-625）：358 锚对读全命中；就地更正 58 组（行号漂移 45＋同错锚重复 8＋实质修正 4——含 rollout 基座断言归属 slime→sglang、verl 子项目六→七）；去锚正文超任务书上限约 11% 按证据密度收案。
- 卡自认：C 级 DW 快照可能滞后、关键结论尽量 A/B 交叉（L12）；E 级贴文原话不得升级成事实（L14）；Llama 3.2 商用门槛（MAU 上限）在 LICENSE 文件内本机未展开读、引用前须自行核对（L381）。
