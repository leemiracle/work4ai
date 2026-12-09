---
unit: card-05-automation-management
title: 05 · 自动化与管理：HPO／提示优化／实验跟踪／数据版本／LLM 可观测／合成数据／分词器（深研卡）
type: card
source: research/05-automation-management.md
level: 进阶
topics: [HPO 超参优化, 贝叶斯优化, 提示优化 prompt optimization, DSPy, 实验跟踪 MLflow, 数据版本 DVC, LLM 可观测 observability, OpenTelemetry, 合成数据, 分词器 tokenizer]
related: [card-06-deploy-acquire, card-01b-compress-merge-context, unit-huggingface-hub, doc-00-overview]
---
# D 族自动化与管理七子家族深研卡（56 行全景）
模型之外把 ML/LLM 系统当工程对象管理的一切自动化：HPO、提示优化、实验跟踪、数据版本、LLM 可观测、合成数据、分词器互操作。给选工程底座或查许可风险的 agent 当选型地图。

## 根本价值
七子家族共享元问题「评估昂贵且世界持续变化时，如何用系统代替手艺」（L17），管「训之前搜什么、训之中记什么、训之后看什么、喂什么数据」。56 行全景表如实含 commercial skip 与 HF 行（L50-109）；arXiv 24 条全 ✅（L415-442）；13 条内容级勘误（L385-401）。

## 关键结论
- HPO 双退潮三极立：NNI 已归档、Katib 官方 DEPRECATED 指路 OptimizationJob/Kubeflow Trainer（L9）；活跃开源收敛为 Optuna、Ray Tune（ASHA）、Meta Ax/BoTorch 三极，且 Katib 建议服务底层就封装 Optuna（L9、L131）。
- 提示优化三范式分层：单条指令→离散搜索（APE/AutoPrompt 停更）、流水线→DSPy 编译（39k★）、任意计算图→文本梯度（TextGrad 2025-03 登 Nature）（L10、L157）；promptfoo 并入 OpenAI、全仓零提 DSPy——评测门禁非优化器（L157、L171）。
- 实验跟踪分化：MLflow 首屏自述转型「AI Engineering Platform for Agents, LLMs & Models」（L11）；独立 LLM 可观测拆成 mon 子家族，Langfuse/Phoenix/Opik 三家全部 OTel 基座（L11）；TensorBoard 按仓自述只是可视化工具包，当跟踪平台比较是类别错误（L215）。
- 数据版本实为三层三物：文件/工件层（DVC、Git LFS）、湖仓对象层（lakeFS、Pachyderm、Nessie）、表/数据库层（Dolt）（L12）；本质区别是合并单元——路径哈希／快照+血缘／行与单元格（L236）。
- 许可红线实例：lakeFS 自述 "source-available tool"（非 OSI）（L12、L390）；Langfuse core 开源+ee/ 商业双轨（L391）；Magpie 代码 MIT 但数据 CC-BY-NC-4.0、PersonaHub CC-BY-NC-SA-4.0——「方法开源≠数据可商用」（L335）。
- 合成数据谱系四级：Self-Instruct 自举→Evol-Instruct 进化→UltraChat/Magpie 零种子（ICLR 2025）→PersonaHub 角色驱动；平台化 distilabel/Data-Juicer/NeMo Curator（L13）；方法仓速朽（三仓全停更）、平台线 2026-11 仍全活跃——复用单位是数据集与方法论而非代码（L335）。
- 双 Magpie 甄别：本卡行=magpie-align/Magpie 合成数据；「Agent 调度台」同名异物不在本视图、归 06 卡（L13、L395）。
- 分词器三实现鼎立（SentencePiece/tokenizers/tiktoken），交换格式事实上是 tokenizer.json（L354、L367）；互操作=格式转换≠语义对齐——跨实现 token 数对不上，成本核算/KV 预算/窗口计算全漂移（L371）；tokenizers v1.0.0.rc.0 "deliberately drops" 一批能力（测试 544→373）（L371）；改名潮提示供应链要锁 org+slug（L411）。

## 去哪查
- L1-5 头部：素材口径＋审收记录（2026-11-28 通过）
- L7-14 §0 结论速览：5 条
- L15-109 §1 问题地图＋全景表 56 行（L50 起）；L48 三个跨家族判断
- L111-150 §2 HPO：五条方法线（L115）、横评差异（L131）、选型（L137）
- L151-188 §3 提示优化：三范式（L155）、promptfoo 定位（L171）、批判（L175）、选型（L177）
- L189-229 §4 实验跟踪：四代演进（L193）、选型（L217）
- L230-268 §5 数据版本：三层（L234）、lakeFS 许可反转（L254）、选型（L256）
- L269-309 §6 LLM 可观测：OTel 基座与四件套（L273、L275）、选型（L297）
- L310-349 §7 合成数据：四级演进（L314）、许可污染（L335）、选型（L337）
- L350-384 §8 分词器：三实现（L354）、互操作现状（L367）、批判（L371）、选型（L373）
- L385-402 §9 勘误 13 条：Hyperopt 实为 BSD、lakeFS source-available、Langfuse 双轨、TensorBoard 偏宽、MatrixOne 存疑等
- L403-412 §10 趋势：AutoML 退潮、观测整合潮、v1.0 格式收敛、改名潮
- L413-463 §11-12 引用清单（24 条 arXiv 全 ✅、5 项未能核实 L454）＋下一步（understand 候选 dspy/langfuse/optuna）

## 何时来查
- 问「HPO／跟踪／数据版本／可观测选哪个仓」→ 先读本 digest，再读 L137／L217／L256／L297 选型节
- 问「合成数据能不能商用」→ L323、L335
- 问「token 数跨实现能不能对齐」→ L367、L371
- 问「哪些 license／归类不可信」→ L385-401

## 局限与勘误
- 审收记录（L5）：更正头部计数（本地 51→49、DeepWiki 21/16/1/11）与锚 162 处中的 8 处（Katib/tokenizers/tiktoken/AdalFlow/TextGrad 行号），补证 REQUIRED_FOR_V1.md 544→373、1508.07909 年列 2016→2015。
- 未能核实 5 项（L454）：SMAC/SMAC3 的 JMLR 页、promptfoo 并入 OpenAI 日期、Katib DEPRECATED 落款、Nature TextGrad 正文（仅仓内徽章）、Hutter 2011 规范引用。
- ⚡ 推断照抄不升级：AutoML 退潮归因 scaling-law 先验系推断（L405）；递归自食坍缩系共识性担忧、不引论文 ID（L335）；GEPA "Can Outperform RL" 须带基准+预算限定（L175）。
- OptimizationJob 文档未直抓、经 Katib README 转引（⚠️ L451）；tiktoken 3-6x 基准钉死 2022 版本（L371）；7 行无本地（商业五行＋概念行＋PersonaHub HF 行）属清单结构非缺漏（L400）。
