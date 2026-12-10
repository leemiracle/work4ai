---
unit: card-03-understanding
title: 03 · 理解与评测：归因／机械可解释／可视化／调试／评测（深研卡）
type: card
source: research/03-understanding.md
level: 前沿
topics: [归因, 机械可解释, TransformerLens, SAE, 电路发现, LLM-as-judge, 评测分层, 可视化, shap, captum]
related: [card-04-safety-compliance, card-05-automation-management, card-06-deploy-acquire, unit-interpret, unit-lm-evaluation-harness, ledger-errata-formal]
---
# 理解与评测五子族（attrib／mech／vis／debug／eval）选型与勘误深研卡
回答「模型为什么给这个输出」（解释工具链）与「模型到底有多好」（能力度量）两问。49 行仓分五子族横评＋25 条 arXiv abs 核实（2026-11-28）。

## 根本价值
五子族组织成「解释工具链＋能力度量」双问结构；mech 工具链双中心依赖图与评测六层归位表（README 自我定位判据）是选型主资产；「相关性≠因果」的方法学分界线贯穿 attrib 与 mech 两子族。

## 关键结论
- 归因类型学五类各安其位：加性特征归因（SHAP 公理化统一）／梯度（IG·LRP·Grad-CAM）／代理（LIME）／glassbox（EBM）／示例法（反事实）；但 1810.03292（随机网络也出热图）＋2104.07143（top 样本单义幻觉）钉死「相关性≠因果」——因果主张必须走 mech 干预栈（L10、L130）
- mech 工具链是双中心而非星形：TransformerLens 中心（SAELens/ACDC/EAP/CircuitsVis 四下游）＋nnsight 中心（dictionary_learning）；pyvene 与 OpenAI TDB 零依赖 TL——换底座＝换整套下游，选型先定底座（L11、L170-181）
- 维护分层：活跃在两个底座与 SAE 线（TL/nnsight/SAELens/Neuronpedia 均 2026-11）；电路发现两仓均停更（ACDC 2024-10、EAP 2024-05）、TDB 冻结——电路发现层接近一次性研究代码（L168）
- SAE 唯一性叙事已破：2502.04878 证明字典切分随种子/超参漂移，特征命名是 plausibility 不是 faithfulness；2501.18823 押注 transcoder 接棒；特征库工程（Neuronpedia/Gemma Scope）仍可用，引用需带「非 canonical」口径（L12、L185）
- 评测按对象六层归位（基础/指令对话/RAG 应用/事实性/多模态/统一平台，17 仓全落位）；LLM-as-judge 四偏差：位置 2305.17926／冗长 2404.04475／自我偏好 2404.13076／漂移（L13、L275-289、L317）
- 同源校验红线：被评模型与 judge 模型不得同源，否则分数解释权让渡给厂商；严肃评测应规则/judge/人类三角验证（L317、L331）
- BetterBench「阿里等」归属错误：实为个人作者的推理服务性能基准（README:3），应移 06 卡；「阿里的一站式评测」是 EvalScope（L13、L342）
- 四无 slug 行判定：LRP＝泛称（captum 内实现）；Gemma Scope＝HF 官方 SAE 集合（GitHub 查无仓）；Transcoder＝泛称＋新论文 2501.18823；遗忘检测探针＝泛称（归 01a/04 卡）；wandb 应归 05 卡实验跟踪（L14、L337-341）
- MMBench 是基准数据集本体（发布即终点），VLMEvalKit 是执行引擎——单独引用 MMBench 仓无法跑任何评测（L313）
- 图谱补核（2026-12-09）：interpret 的 Permutation Importance 是死功能、5 个 Objective 头从未登记、C API 没有 Fast 开关——引用 EBM 定位时不要承诺 PI 与 fast 模式（L402-403）
- lm-evaluation-harness（2026-12-10 全链）：惰性注册表两条类名失配、去污染过滤器与两个采样器是存根——可扩展点先确认不是占位（L404）

## 去哪查
- L1-6 头部：核实口径＋审收记录（更正 6 类）
- L8-15 §0 结论速览：5 条
- L16-49 §1 问题地图：双问结构＋五子族接口
- L50-103 全景表：49 行仓清单
- L104-144 §2 归因：五类谱系＋横评＋相关性≠因果批判＋选型判定树
- L151-181 §3.2 mech 依赖图：双中心逐条源码锚（必答②）
- L183-186 §3.3 SAE 泛化与忠实度争议
- L187-200 §3.4 mech 选型（模型规模/算力位置决策树）
- L201-240 §4 可视化：按对象横评＋呈现层失真批判
- L241-270 §5 调试：hooks/torch.fx 底座
- L273-289 §6.1 评测六层归位表（必答④）
- L315-318 §6.3 LLM-as-judge 四偏差
- L319-332 §6.4 评测选型＋同源校验红线
- L333-347 §7 与原清单的勘误（10 条）
- L348-357 §8 开放问题与趋势
- L358-389 §9 引用清单：25 条 arXiv abs ✅＋非 arXiv 引用＋记忆错 ID 三条
- L390-398 §10 下一步：D 阶段候选＋待核实清单
- L399-405 §11 〔图谱补核〕D 阶段源码级实证（interpret／lm-evaluation-harness）

## 何时来查
- 问「归因/解释选哪个仓」→ 先读 L108 谱系与 L134-143 选型判定树；要因果结论改读 §3 mech 栈
- 问「mech interp 用 TransformerLens 还是 nnsight」→ L151-181 依赖图＋L187-200 决策树（底座最先定）
- 问「评测框架怎么选」→ L273-289 六层归位→L319-332 选型与同源红线；RAG/agent 应用在 L3 层
- 引用本族论文前查勘误 → L333-347＋L388（错 ID 三条）
- 问「SAE 特征能不能当概念原子用」→ L183-186（非 canonical 口径）

## 局限与勘误
- 审收记录（L6，2026-11-28）：nnterp 2511.14465 首作者实为单作者 Clément Dumas（原写 Fiotto-Kaufman 等）；Grad-CAM 年份 2017→2016；Gemma Scope 首版 2024/07→2024/08；Anthropic attribution-graphs methods 页由 ⚠️ 改 ✅
- 负结论口径（L177-179）：nnsight/pyvene/TDB 对 transformer_lens 的全仓 grep 零命中
- 待核实（源件自记，L397）：BetterBench 作者 bkuyper 的 X 主页归属（仅 desc 提及）；EAP 原论文是否有 arXiv 版（仓只给 NeurIPS 口径）；Jacovi & Goldberg faithfulness 论文未核实已弃引（L388）
- ⚡ 推断项照抄不升级：可视化对象向「表征空间＋数据集质量」迁移（L356）；BetterBench 移 06 卡是源件建议、视图未改（L342）
