---
unit: card-04-safety-compliance
title: 04 · 安全与合规：水印／对抗鲁棒／红队／护栏／公平／隐私（深研卡）
type: card
source: research/04-safety-compliance.md
level: 进阶
topics: [LLM 安全, 水印 watermarking, C2PA, 对抗鲁棒 adversarial robustness, 红队 red teaming, 护栏 guardrails, 公平 fairness, 差分隐私 DP-SGD, EU AI Act, garak]
related: [unit-guardrails, unit-art, card-03-understanding, doc-00-overview]
---
# C 族安全合规六子家族深研卡（42 仓全景＋攻防对偶＋EU AI Act 映射）
模型上线/发布后让产出与使用「可防、可测、可审计」的六子家族选型卡：水印、对抗鲁棒、红队、护栏、公平、隐私。给选安全合规工具链或搭合规证据链的 agent 当地图与勘误来源。

## 根本价值
回答「模型要上线，安全合规工具怎么选」：六子家族覆盖风险生命周期六环节，red↔guard、wm↔C2PA 是攻防对偶（L17-28）。独特之处：42 行全景表逐仓带 ★/许可/推送/知识源（L47-93），arXiv 25 条全部 ✅ 核实（L334-360），头部有主会话审收记录（L3）。

## 关键结论
- C 族是「攻防对偶」结构：红队↔护栏（漏洞清单当测试集）、水印↔去水印、DP 训练↔梯度攻击（L9）；成熟度两极——DP-SGD 与联邦学习已生产可用（Opacus/TF Privacy/Flower），MPC 开源栈断代（TF Encrypted 停更、无后继）（L9）。
- 去水印仓 watermarks-remover ★28959 超过六个水印工具星数之和（其余五仓合计约 ★3328）（L10、L115）；它对统计水印的对策不是解码而是 agent 改写——「可移除性」是统计水印的结构性弱点（L115）。
- 对抗鲁棒事实标准已定型：RobustBench+AutoAttack（"maintained simultaneously"）是鲁棒性论文的出口，三成攻击库停更（CleverHans/AdvBox/Torchattacks）（L11）；市场收敛到 ART＋Foolbox＋RobustBench 三件套（L152）。
- 护栏层 2026 大洗牌：Guardrails AI 宣布 2026-08-25 停托管推理转纯 pip、LLM Guard/Rebuff archived、PyRIT 迁 microsoft/PyRIT（L12）；NeMo Guardrails 是当前唯一全速维护的可编程护栏（L12）。
- 红队五件套都不能当运行时护栏——红队产出「漏洞报告」，拦截靠 guard 子家族；扫描器随 probe 更新而基准冻结，用冻结基准证新结论要防行为集污染（L181）。garak 本地实测 probes 45 个模块/detectors 32 个（L169）。
- 隐私成熟度分层：DP-SGD 最成熟（两大官方库）；FL 工程成熟但「联邦≠隐私」，裸 FL 会被梯度反演还原样本，Flower 把 SecAgg+ 做进核心是正确路线（L284）；同态/MPC 最不成熟，HE 仍是「演示级」（L284）。
- 公平线 group fairness 是六工具公约数，individual/causal fairness 全家族缺位（L249）；DP 与 EO 数学上不可同时满足，红线是「先定定义再选工具」（L253、L264）。
- 勘误：ASIMOV/rfml 判清单含糊/疑似捏造（GitHub 检索 total_count=0，弃用）（L13、L185）；ShieldGemma 无官方代码仓，形态就是 HF 模型卡+论文（L13、L307）；PyRIT 后续引用一律指 microsoft/PyRIT（L308）。
- EU AI Act（Reg. 2024/1689）2024-08-01 生效、2026-08-02 起全面适用，六子家族对应合成内容标识、GPAI 风险评估、鲁棒性、偏差监测、数据保护五类义务的证据链组件（L13、L318）。

## 去哪查
- L1-5 头部：审收记录、素材口径、✅⚠️⚡ 标注
- L7-14 §0 结论速览：5 条决策者摘要
- L15-93 §1 问题地图：六子家族定位与攻防对偶；L47-93 全景表（42 行）
- L94-127 §2 水印：绿名单→锦标赛采样谱系（L98）、watermarks-remover 三层攻面（L111）、选型（L117）
- L128-164 §3 对抗鲁棒：视觉 ℓp vs NLP 离散分野（L132、L148）、RobustBench+AutoAttack（L132）、选型（L154）
- L165-196 §4 红队：PromptInject→garak→HarmBench/JailbreakBench＋PAIR（L169）、ASIMOV/rfml 核查（L185）、选型（L187）
- L197-231 §5 护栏：判别器→LLM 盾→可编程轨三代＋拦截点分型（L201）、选型（L221）
- L232-265 §6 公平：四工具谱系（L236）、定义覆盖矩阵（L249）、选型（L255）
- L266-300 §7 隐私：DP-SGD/FL/MPC 谱系（L270）、成熟度分层（L284）、选型（L290）
- L301-315 §8 与原清单的勘误：10 条内容级
- L316-331 §9 趋势：EU AI Act 时间线＋义务映射表（L318）、护栏洗牌（L326）
- L332-369 §10 引用清单：25 条 arXiv＋非 arXiv 5 类
- L370-377 §11 下一步
- L379-384 §12 〔图谱补核〕：guardrails／ART 的源码级实证

## 何时来查
- 问「模型要上线，安全合规六环节各用什么仓」→ 先读本 digest，再读 L15-28＋L47-93 全景表
- 问「选护栏／红队扫描器」→ L187、L221 选型表
- 问「水印能否防白嫖、EU AI Act 时间线」→ L94-127（§2）、L318
- 问「原清单哪些条目不可信」→ L301-315＋L3

## 局限与勘误
- 审收更正（L3）：本地仓 39（原写 40/2）、DeepWiki 15/repo-docs 18（原写 14/17）、Annex I 过渡期 2028-08-02（原写 08-08）、「归档日期」实为 pushed_at、行号锚 8 处、无据数字三处（Torchattacks「74+」→38 模块/39 类；AIF360「80+」仓内无此字样；★3400→五仓 ★3328）。
- EUR-Lex 正文被反爬 202 拦截，条款号一律未引，时间线以欧盟委员会官方页为准（L318、L364）。
- L377 列 5 项开放核实：ShieldGemma HF 卡字段系 view 二手、RobustBench 榜单节奏系 ⚡ 推断、What-If Tool 停线状态、AIF360「70+」口径、EUR-Lex 正文。
- ⚡ 推断照抄不升级（L5）：如「2020 年后工具分工格局冻结」（L132）、「榜单新增节奏放缓」（L148）均系推断。
- Presidio（微软 PII 脱敏）不在清单也不在视图，记为 C 族缺口（L313）。
