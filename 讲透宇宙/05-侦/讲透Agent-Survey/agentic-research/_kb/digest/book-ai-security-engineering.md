---
unit: book-ai-security-engineering
title: AI Security Engineering
type: book
source: books/ai-security-engineering.md
level: 进阶
topics: [AI 安全工程, prompt injection, Lethal Trifecta, 最小权限 POLP, slopsquatting 供应链, defense in depth, fail closed, context engineering, HITL 分级自治, ALARA, TDD 防 reward hacking, 威胁建模]
related: [book-agentic-coding-claude-code, book-new-sdlc-vibe-coding, audit-cross-compare, book-building-agentic-ai-systems]
---
# 把生产级 agentic 系统的安全问题翻译回传统 infosec 原则的工程书（Early Release 仅第 1 章）
Dan Borges/David Campbell（Scale AI 安全线）O'Reilly 2026-06-22 电子稿，本详解覆盖全部已发布正文（Ch1 p.9-46）：上半 8+1 条传统安全原则、下半 7 节 AI 特有属性，以 Lethal Trifecta 汇收。给 agent 安全设计（审计维度 D8）当原则清单与判别式来源。

## 根本价值
核心论断：多数 AI 安全问题是旧问题的新皮，难点是有纪律地应用已知原则而非发现新攻击类（L8、L189）。独特之处是**映射系统且批判性并存**：每节走「历史→定义→AI 加码→工程含义」四步并附批判评估，贡献一批可直接抄走的判别式（prompt 非安全边界、AI-generated/AI-assisted 二分、Lethal Trifecta 三查、default-deny 权限阶梯、确定性工具替代 shell out），结尾有 15 条 D8 设计清单。

## 关键结论
- 全书章末判词：AI 安全的难处不在识别新攻击类，而在「有纪律地把已知的东西应用到那些新得足以让人找借口跳过基础的目标系统上」（L189，p.46）。
- 版本形态 caveat：Early Release 仅发布第 1 章与作者简介，配套 GitHub 仓库尚未激活（L7，p.9）。
- prompt 非安全边界是全书最响亮口号：「security through text, fails under stress」，类比 security through obscurity；真正的控制在 prompt 之外——程序化检查、文件系统权限、网络控制、scoped API（L129、L133、L203）。
- 非确定性立场：temperature 调 0 模型仍非确定（引实证研究）；「你调用的不是有确定输出的函数，是在查询一个场」，确定性要建在模型周围的系统层而非模型上下文内的 guardrail（L119、L121、L123、L204）。
- slopsquatting 是全书唯一承认「真正新颖」的攻击类：抢注模型幻觉出的依赖包名（区别于 typosquatting），防御只 SBOM 审查+扫描器一句，作者未与总论点调和——批判称这是有益的诚实（L75、L77）。
- context 工程：结构胜过大小；plan.md 一石五鸟（压缩意图/过滤噪音/HITL 检查点/稳定锚）；「摘要是 LLM 系统在无状态架构中模拟连续性的主要方式」；artifact-driven 工作流同时胜过 naive chat 与全自主 agent（L139、L211）。
- verify before trust 落地三件：AI-generated（未评审）vs AI-assisted（已评审）二分、未评审 AI 代码进 PR 是 anti-pattern；TDD 带外先行防 reward hacking——测试与实现不能合谋（L149、L212-213）。
- ALARA/npcsh 是全书唯一定量证据：22 个本地小模型（0.6B-35B）×115 任务，收紧工具范围+模块化**提升性能**（小模型尤明显）；批判评估提醒对 frontier 模型外推未检验（L159、L161、L195）。
- Lethal Trifecta（Simon Willison 三条件）：私有数据访问+不可信输入暴露+外部通信能力，三者同备即具备严重数据泄露前置条件；批判指出它是数据外泄专用框架，不覆盖完整性/可用性攻击（L179、L181）。
- 架构判决「模型不直接 shell out，只调已知确定性工具」与多窄 agent 互相 watchdog（Claudius/SeeMoreCash 先例）、高价值参数硬编码上限+human override（L159、L209）。
- 文本自身即反证：拼写错误散见（"Simon Willson"、"Karl Newport" 应为 Cal Newport、孤儿引用标记）——「未经评审的 AI 时代草稿」样本，反证本书自己的 verify-before-trust 论点（L196）。

## 去哪查
- L1-11 头部：书名/作者背景/Early Release 形态/一句话定位/全书脉络
- L13-15 Chapter 1 主旨
- L19-109 Part I 传统安全 8+1 节：untrusted input/访问控制与信任边界/control decay/defense in depth/最小权限/供应链与 slopsquatting/可观测性/fail closed/规划即控制（每节＝主旨+核心内容+批判评估+金句）
- L113-183 Part II AI 特有 7 节：非确定性/prompt 资产化/上下文窗口与记忆/verify before trust/工具与 agency/威胁建模与红队/Lethal Trifecta
- L187-197 本章总评：Summary 收束+章节整体批判（核心贡献/论点张力/证据等级/Early Release 痕迹/防御成熟度光谱）
- L201-217 对 Agent 设计的启示：15 条 D8 安全维度清单（每条带页锚）
- 尾注（L221）：版本与页码口径说明

## 何时来查
- 问「agent 安全设计该强制哪些点、prompt 约束够不够」→ 先读 L201-217 十五条清单，再回 L129/L119 查原文
- 问「Lethal Trifecta / prompt injection 怎么防」→ L179-181 + L25（untrusted input 谱系）
- 问「agent 权限怎么分级、HITL 放哪」→ L149（分级阈值/tiered autonomy）+ L159（default-deny 阶梯）
- 问「安全约束会不会伤性能」→ L159-161 ALARA 实验（结论：不伤反升，但证据限本地小模型）

## 局限与勘误
- 验收记录（L221）：所有页锚均为 PDF 物理页码并经页区间核实。
- Early Release 固有缺口：仅 1 章、GitHub 未激活（L7）、大量悬挂引用「后文展开」（L196）；BIC 框架只露半张脸（L37）。
- 证据等级：唯一定量证据是 ALARA/npcsh（22 个本地小模型），其余多依赖两位作者的一线轶事（删邮件/rm -rf/swarms 失控）——个案不是分布（L195）。
- 原书编校错误：拼错 Simon Willison、"Karl Newport" 应为 Cal Newport 等，引用需自核（L181、L196）。
