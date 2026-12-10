---
unit: book-agentic-ai-theories-practices
title: Agentic AI: Theories and Practices
type: book
source: books/agentic-ai-theories-practices.md
level: 进阶
topics: [AI agent 分类学, 七层 agent 架构, 多智能体协调 FIPA-ACL, agent 经济学与 token 激励, 红队与 prompt 注入, OWASP Top 10 for AI Agents, 行业落地案例批判, motivation drift, NHI 非人类身份, VLM 弹窗攻击, agent 治理]
related: [book-agentic-ai-for-dummies, book-building-agentic-ai-systems, book-ai-security-engineering, doc-agent-methodology]
---
# 安全从业者主编的 agentic AI 全景文集详解（12 章：理论→攻防→四行业→治理）
Ken Huang 编（Springer 2025，ISBN 978-3-031-90026-6）多作者文集的逐章精读卡，每章带批判性评估。给需要「引证机制出处＋甄别行业案例真伪」的 agent 当导航：理论章给骨架、实践章给可溯源数据、批判段专拆编辑伤与 agent 化包装。

## 根本价值
理论—攻防—行业—治理四段式全景，且**批判密度全书库最高**：逐章点破原书编辑事故（章节号错乱、正文丢失、引文污染）与「AI 系统再包装成 agent」的名实不符，本身就是「如何读行业 agent 叙事」的方法论样本。硬实验数（GOAT 97%、VLM 弹窗 86%/47%、Klarna 700 FTE）皆带页锚可回源。

## 关键结论
- 定义观：AI Agent 无法精确定义（十项特征群）；OpenAI 五级中 L3（代表用户自主行动）才算「true AI agency」——agency 是权限问题非智力（L33、L35、L47）。
- 全书最清醒注脚：deliberative agent「截至写作时尚不存在」——当前 LLM agent 都不是经典规划型（L40）。
- 七层架构（Ch2）：Foundation→Data Ops→Frameworks→Deployment→Eval→Security（横切）→Ecosystem；Agentic RAG＝agent 编排检索+多步精化（L57-58）；L4/L5 命名对调是编辑伤（L64）。
- Ch3 最高坦白：「We have yet to see MAS agent's real-world use cases leveraging LLM or GenAI」——FIPA-ACL/KQML/合同网理论与 LLM agent 栈无已验证连接（L86、L91、L98-99）。
- 间接注入量化：Meta GOAT 在 JailbreakBench 十查询攻击成功率 97%（Llama 3.1）/88%（GPT-4-Turbo），红队对齐失效下限（L160、L174）。
- Ch12 硬实验：VLM agent 对抗弹窗攻击成功率 86%、任务成功率降 47%，「指示忽略弹窗」防御被实证无效——感知层防御不能写成指令（L322、L338）。
- 行业案例批判：COiN/HSBC AML 实为非 agent ML 系统事后包装（L219、L335）；Klarna 首月口径数据不足判长期（L211、L220）。
- Olive 反例（Ch5）：675 家医院年省 $100M 但因非技术性经营失误倒闭——agent 书稀缺的失败归因样本（L140、L143）。
- 漂移分类学（Ch12）：motivation drift（reward hacking／工具子目标／环境变化／奖励估计器腐化）需定期 alignment check——一次性评测保不了长期对齐（L307、L323、L340）。
- 治理收口：可见性三件套＋kill switch 与爆炸半径设计，上线日就要有（L311、L342-343）；尾部 16 条启示含 NHI 凭据治理、「先分级再设计」等（L328-343）。

## 去哪查
- L1-5 书目信息：编者背景（OWASP Top 10 for LLM 核心贡献者）
- L7-24 全书脉络：12 章定位表＋页码口径（PDF 物理页锚，+33~+35 漂移）
- L28-49 Ch1 Genesis：十项特征群／五级标尺／八类分类法
- L52-74 Ch2 Tools and Frameworks：七层架构／评测四象限／框架五维对比
- L76-100 Ch3 Multi-Agent Coordination：协调三技术族／11 级框架
- L102-125 Ch4 AI Agent Economy：六派经济学冲击／token 双角色／三案例
- L127-153 Ch5 Business Workflow：RPA 跃迁／选型九宫格／Olive 反例
- L155-175 Ch6 Offensive Security：红队五案／供应链／Big Sleep
- L178-199 Ch7 Defensive Security：六职能／SOC 三 agent 流水线
- L203-225 Ch8 Banking：六大场景／Klarna、COiN 数据／14 项挑战
- L227-249 Ch9 Insurance：七层架构保险化／理赔链路／负责任 AI 四支柱
- L252-273 Ch10 Healthcare：五 agent 脓毒症 CDS／TrialGPT／CRISPR-GPT
- L275-297 Ch11 Robotics：三模块框架／空间智能／三巨头深挖
- L299-323 Ch12 Safety and Security：失效三分法／OWASP Top 10／漂移／三层认证
- L326-344 对 Agent 设计的启示（16 条带页锚）

## 何时来查
- 问「agent 定义/分级/分类学、OpenAI 五级」→ 先读本 digest，再读 L33-47
- 问「多智能体理论与 LLM 框架的现实连接」→ L82-99
- 问「prompt 注入/VLM 攻击量化证据」→ L160、L322、L338
- 问「行业案例可信度甄别、编辑伤清单」→ L217-220、L242、L265-267、L314-318

## 局限与勘误
- 页码口径（L24）：全部 (p.N) 为 PDF 物理页锚，与印刷页有 +33~+35 系统性漂移，引用需换算。
- 源件未见「回执/验收记录」节；文末仅 L347 一行「全书 12 章详解完」。
- 原书编辑伤成体系（详解逐章记录）：Ch2 L4/L5 命名对调＋交叉引用错章（L64-65）；Ch4 正文缺失散落脚注＋未介绍的 Sierra（L118）；Ch7 两节近乎逐字重复＋代码占位空白（L191-192）；Ch8 alpha 因子引用错到正电子物理论文（L217）；Ch9 引文管理器污染枚举项（L242）；Ch10 正文整块丢失＋utm_source=chatgpt.com 残留＋CRISPR-GPT 自引未披露（L265-267）；Ch11 World Labs 误写 Spatial Intelligence Lab（L291）；Ch12 末章自称 Chapter 11＋玩具级代码（L314-315）。
- 框架对比快照截至 2024-12，详解判「宜当 2024 年末产业考古材料读」（L67）。
