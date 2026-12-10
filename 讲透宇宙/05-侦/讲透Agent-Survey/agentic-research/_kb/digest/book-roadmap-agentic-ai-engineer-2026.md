---
unit: book-roadmap-agentic-ai-engineer-2026
title: Roadmap to Become an Agentic AI Engineer in 2026
type: book
source: books/roadmap-agentic-ai-engineer-2026.md
level: 入门
topics: [Agentic AI 工程师路线, 面试问答 90 题, Python 工程基础, LLM fundamentals, framework 选型, memory management, tool integration, RAG, multi-agent 安全, FastAPI/Docker/AWS 部署, eval 门禁]
related: [book-building-agentic-ai-systems, book-agentic-coding-claude-code, book-codex-cli-agentic-engineering, card-p5b-agent-core-topics, doc-agent-methodology]
---
# 面试问答体的 Agentic AI 工程速成手册详解（90 问＋批判评估＋12 条设计启示）
Lamhot Siagian 自学出版小册（23 页）的逐节详解。给需要「快速判断某个 agent 工程常识点出处与可信度」的 agent 当导航：哪些是稳健共识、哪些机制表述不成立、哪些已过时，本卡逐节点明并有主会话验收背书。

## 根本价值
把 90 道面试问答按 foundation-first 脉络（Python→LLM→框架→高级架构→生产部署）压缩成可查阅的判据集。独特之处＝**每节带批判性评估**：既给出可当 checklist 的稳健答案（记忆三形态、错误协议、eval 门禁），也点破原书机制错误与时代局限（框架名单停在 2024-2025、零互操作协议），比原书更适合工程引用。

## 关键结论
- 书的定位钉版：自学出版面试问答速成手册非教材，「每节 10 道面试题配模范答案」；**问题编号整体错一位**（大节 N 下是 (N-1).x），引用时两套编号不混用（L5）。
- 全书最有价值论断「框架不是架构」：架构本体＝state model／tool boundaries／data contracts／safety rules 四件套，demo copy-paste 进生产是最大反模式（L45、L122）。
- 记忆章全书最佳：summary（会话叙事）／embeddings（大知识）／KV（稳定事实）三形态分工＋context 预算（docs≤30%、memory≤20%，无出处经验值）＋「幻觉被存成长期记忆的反馈循环」（L63、L65、L143）。
- RAG 安全落点在模型之外：metadata/权限过滤必须在代码层强制、「cannot be bypassed」，否则跨租户泄漏（L83、L87、L128）。
- 原书机制错误一条：6.9「the agent learns that tools are scarce resources」——静态 LLM 推理期不会 learn，真实机制是评估层惩罚；主会话验收保留此判定（L75、L145）。
- planning/execution 分离＝dry run→commit；planner 提议、executor 只执行校验过的安全动作（L93、L129）。
- 错误协议三件套 code/message/retryable＋fail-closed（schema 不过不执行）是「demo 与可靠系统的分界」（L73、L127）。
- 时代局限成体系：AutoGen 已并入 Microsoft Agent Framework、OpenAI Agents SDK／MCP／A2A 类互操作标准零提及、LCEL 是 2023 抽象——判据落不到「当下装哪个包」；这些外部事实是详解工人背景知识、未外部核实（L45、L55、L95、L159）。
- 尾部 12 条启示把全书压成可执行清单：三问选型、记忆分工、checkpoint 全量入档、多 agent 三纪律、防死循环硬约束、eval 门禁拦部署（L119-132）。

## 去哪查
- L1-5 文首约定：书籍画像／页码口径（印刷页=物理页−3）／编号错位说明
- L9-17 S1 How to Use：foundation-first 顺序、failure journal 方法论
- L19-27 S2 Python Fundamentals：分层结构、typed schema、概率输出回归测试观
- L29-37 S3 LLM Fundamentals：token/context budgeting/function calling/防注入
- L39-47 S4 Pick a Framework：选型判据、LangGraph 推荐理由、反 lock-in
- L49-57 S5 Advanced Concepts：重试分类、防死循环、critic 判据、并行权衡
- L59-67 S6 Memory Management：三形态、checkpoint、隐私、失败模式（全书最佳节）
- L69-77 S7 Tool Integration：好工具六特征、副作用护栏、allowlist/sandbox、错误协议
- L79-87 S8 RAG：chunking 数字、hybrid+重排、防污染、评估指标
- L89-97 S9 Agents & Multi-Agents：ReAct、supervisor、通信纪律、四角色参考架构
- L99-107 S10 Real-World Projects：FastAPI+Streamlit+Docker+AWS 全栈清单、CI/CD eval 门禁
- L109-117 S11 Quick Checklist：九条学习顺序＋面试提示
- L119-132 尾部：对 Agent 设计的启示 12 条（带页锚）
- L134-147 回执：节数/字数口径/61 页锚核实/最有价值发现/勘误
- L149-161 验收记录：主会话逐节对读、英文引语 30 条逐字比对、就地更正 3 处

## 何时来查
- 问「agent 工程入门该按什么顺序学、面试常问什么」→ 先读本 digest，再读 L109-117＋L119-132
- 问「框架选型判据、LangGraph vs CrewAI vs AutoGen」→ L39-47（注意 L45 过时提示）
- 问「记忆管理/记忆反馈循环/context 预算」→ L59-67
- 问「RAG 安全边界、工具护栏、multi-agent 纪律」→ L79-87、L69-77、L89-97

## 局限与勘误
- 主会话验收（L149-161）：就地更正 3 处（"In interviews" 计数、启示页码、错误分桶页锚）；批判评估中的外部事实（框架演进）是工人背景知识未核实，引用按工人判断对待（L159）。
- 原书自身：问题编号错一位（L5）；6.9 工具稀缺机制表述不成立（L145）；全书仅两段小代码、无 eval 工具链与互操作协议（L132）；30%/20% 预算为无出处经验值（L65）。
- 工人回执自报篇幅超任务书上限约 80%，验收判「无注水按现状收」（L138、L160）。
