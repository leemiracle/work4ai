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
模型之外把 ML/LLM 系统当工程对象管理的一切自动化。给选工程底座或查许可风险的 agent 当选型地图。

## 根本价值
七子家族共享元问题「评估昂贵且世界持续变化时，如何用系统代替手艺」（L17）。56 行全景表（L50-109）；arXiv 24 条全 ✅（L415-442）；13 条内容级勘误（L385-401）。

## 关键结论
- HPO 双退潮三极立：NNI 已归档、Katib DEPRECATED 指路 OptimizationJob/Kubeflow Trainer（L9）；活跃开源收敛为 Optuna、Ray Tune（ASHA）、Ax/BoTorch 三极（L9、L131）。
- 提示优化三范式分层：单条指令→离散搜索（APE/AutoPrompt 停更）、流水线→DSPy 编译、任意计算图→文本梯度（TextGrad 登 Nature）（L10、L157）；promptfoo 并入 OpenAI、全仓零提 DSPy——评测门禁非优化器（L157、L171）。
- DSPy 源码层三段（静态核实未运行，L467）：签名＝Signature（signature.py:271，元类归一两种写法）→模块＝Predict（predict.py:42）→优化器＝Teleprompter 的 compile 协议（teleprompt.py:6）；Bootstrap/MIPRO/GEPA 仓内各是一支——demo／指令（dspy/propose/ 只服务 MIPROv2）／权重／元四象限，metric 须「直评返 float、标注返 bool」双态（L469）；坑——Avatar 断链（dspy.TypedPredictor 包内不存在）、GRPO 零导出、fail_count or N、BetterTogether 无 valset 返最新非最优（L470）。
- 实验跟踪分化：MLflow 首屏自述转型 AI Engineering Platform（L11）；LLM 可观测拆成 mon 子家族、Langfuse/Phoenix/Opik 全部 OTel 基座（L11）；TensorBoard 自述只是可视化工具包、当跟踪平台比是类别错误（L215）。
- 数据版本实为三层三物：文件层（DVC、Git LFS）、湖仓对象层（lakeFS、Pachyderm、Nessie）、表/数据库层（Dolt）（L12）；本质区别是合并单元——路径哈希／快照+血缘／行与单元格（L236）。
- 许可红线实例：lakeFS 自述 "source-available tool"（非 OSI）（L12、L390）；Langfuse core 开源+ee/ 商业双轨（L391）；Magpie 代码 MIT 但数据 CC-BY-NC-4.0、PersonaHub CC-BY-NC-SA-4.0——「方法开源≠数据可商用」（L335）。
- 合成数据谱系四级：Self-Instruct 自举→Evol-Instruct 进化→UltraChat/Magpie 零种子→PersonaHub 角色驱动；平台化 distilabel/Data-Juicer/NeMo Curator（L13）；方法仓速朽（三仓全停更）、平台线仍全活跃——复用单位是数据集与方法论而非代码（L335）。
- 双 Magpie 甄别：本卡行=magpie-align/Magpie 合成数据；「Agent 调度台」同名异物不在本视图、归 06 卡（L13、L395）。
- 分词器三实现鼎立（SentencePiece/tokenizers/tiktoken），交换格式事实上是 tokenizer.json（L354、L367）；互操作=格式转换≠语义对齐——跨实现 token 数对不上、成本/KV/窗口全漂移（L371）；tokenizers v1.0.0.rc.0 "deliberately drops" 一批能力（测试 544→373）（L371）；改名潮提示供应链要锁 org+slug（L411）。

## 去哪查
- L1-5 头部：素材口径＋审收记录
- L7-14 §0 结论速览：5 条
- L15-109 §1 问题地图＋全景表 56 行（L50）；L48 跨家族判断
- L111-150 §2 HPO：方法线/横评/选型（L115/L131/L137）
- L151-188 §3 提示优化：三范式/批判/选型（L155/L175/L177）
- L189-229 §4 实验跟踪：四代演进（L193）、选型（L217）
- L230-268 §5 数据版本：三层（L234）、lakeFS 许可反转（L254）、选型（L256）
- L269-309 §6 LLM 可观测：OTel 基座（L273）、选型（L297）
- L310-349 §7 合成数据：四级演进（L314）、许可污染（L335）、选型（L337）
- L350-384 §8 分词器：三实现/互操作/批判/选型（L354/L367/L371/L373）
- L385-402 §9 勘误 13 条（Hyperopt 实为 BSD、lakeFS source-available 等）
- L403-412 §10 趋势：退潮/整合/格式收敛/改名潮
- L413-464 §11-12 引用清单（24 条 arXiv 全 ✅、5 项未核实 L454）＋下一步（候选 1 dspy 已完成见 §13、候选 3 optuna 在 L 档队列 L471）
- L465-471 §13 图谱补核：DSPy 三段源码实证＋坑择要

## 何时来查
- 问「HPO／跟踪／数据版本／可观测选哪个仓」→ L137／L217／L256／L297 选型节
- 问「合成数据能不能商用」→ L323、L335
- 问「token 数跨实现能不能对齐」→ L367、L371
- 问「DSPy 源码层怎么落、有什么坑」→ L469-470
- 问「哪些 license／归类不可信」→ L385-401

## 局限与勘误
- 审收记录（L5）：更正头部计数（本地 51→49、DeepWiki 21/16/1/11）与锚 162 处中的 8 处行号，补证 REQUIRED_FOR_V1.md 544→373、1508.07909 年列 2016→2015。
- 未核实 5 项（L454）：SMAC/SMAC3 的 JMLR 页、promptfoo 并入 OpenAI 日期、Katib DEPRECATED 落款、Nature TextGrad 正文（仅仓内徽章）、Hutter 2011 规范引用。
- ⚡ 推断照抄不升级：AutoML 退潮归因 scaling-law 先验系推断（L405）；递归自食坍缩系共识担忧、不引论文 ID（L335）；GEPA "Can Outperform RL" 须带基准+预算限定（L175）。
- OptimizationJob 文档经 Katib README 转引（⚠️ L451）；tiktoken 3-6x 基准钉死 2022 版本（L371）；7 行无本地属清单结构非缺漏（L400）。
