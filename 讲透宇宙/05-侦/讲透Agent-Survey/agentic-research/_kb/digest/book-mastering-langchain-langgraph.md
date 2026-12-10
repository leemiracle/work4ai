---
unit: book-mastering-langchain-langgraph
title: Mastering LangChain and LangGraph
type: book
source: books/mastering-langchain-langgraph.md
level: 进阶
topics: [LangChain v1.0, LangGraph 状态图, MCP 工具协议, RAG 管线, Checkpointer 持久化, agent 记忆, HITL interrupt, Middleware 横切治理, legacy API 真空, 框架版本风险]
related: [book-building-agentic-ai-systems, book-data-engineering-genai-aws, card-p3-understand-framework-compare]
---
# 对齐 LangChain/LangGraph v1.0 的工程教程拆解（标准接口＋代码示例，附 legacy 真空地图）
Ankur Kulshreshtha（Apress 2026）18 章逐章详解＋批判评估＋15 条启示。覆盖 LLM 集成、RAG 全管线、LangGraph agent、MCP、LangChain Agent 新 API；给要判断「v1.0 后哪些 API 能用、哪些已 legacy」的 agent 当导航。版本基线＝代码经 LangChain v1.3.10/LangGraph v1.2.6 验证（L6）；页码＝PDF 物理页，印刷页有可变偏移（L12）。

## 根本价值
解决「LangChain v1.0（2025-10）大洗牌后该学什么、避什么」。独特之处是**逐章标注 legacy 边界与版本风险**：LCEL/Runnables 降级、classic 包勿用于生产、Ch15/16 新 API 保鲜期短都有钉版；生产化关注点（成本/限流/幂等/审批）织入示例批判。

## 关键结论
- v1.0 架构大洗牌：LCEL/Runnables 退居内部引擎，ReACT Agent 从 LangGraph 移入 LangChain 作高层封装；版图四件套＝LangChain（高层）/LangGraph（低层图）/Deep Agents/LangSmith，「简单原型用前者、要循环细控用后者」（L39-40、L404）。
- tool calling 责任边界（全书最关键 Caution）：LLM 只负责「选哪个工具+生成参数」，**执行永远是应用侧职责**——权限校验、沙箱、审计的落点都在应用侧执行器（L242、L455）。
- LangGraph 三地基：StateGraph＝状态 Schema＋Reducer（默认覆盖，消息态忘挂 add_messages 静默丢历史）；Checkpointer＝每 Superstep 落快照、thread_id 组织会话线，撑起 Memory/HITL/Time Travel 三章；interrupt()/Command()＝审批断点对（L216-221、L267-278、L325）。
- resume 是重跑而非续跑：节点从头重新执行是设计行为，interrupt() 前的代码必须幂等、副作用挪到恢复点后（L330、L346）。
- 记忆双层：短期＝Checkpointer+MessagesState+thread_id；长期＝Store 跨线程画像；消息史治理三策略 Delete/Filter/Summarize 是标配（L299-303）。
- RAG 纪律：查询与文档块必须同一 embedding 模型；chunk 参数「没有万能值」，500-1000 token 起步、overlap 10-20%、须实测（L129、L158）。
- legacy 真空层：Document Loaders、Indexing API、八个检索器全挂「已迁 langchain-classic、勿用于生产」Caution——「学的恰是别用的」（L117、L119、L167、L195）。
- Pydantic 校验只作用于图的输入，内部节点写坏状态毫无拦截；v2 默认不校验 default 值（L219、L443）。
- Middleware 横切治理：四钩子＋wrap 调用，内置 ModelCallLimit/ToolCallLimit/ModelFallback/HumanInTheLoop（approve/reject/edit）把 rogue agent 封顶在预算内（L380-386）。
- MCP 接法：Anthropic 2024-11 开源标准；langchain-mcp-adapters 是薄桥、建 Server 仍需 FastMCP；ReACT＝把 tools→END 改成 tools→llm 回路（L249-251）。
- 文末 15 条启示：LLM 只决策不执行、interrupt 前幂等、HITL 是生产默认件、框架 API 是快照不是真理等（L453-469）。

## 去哪查
- L1-13 文首约定＋全书脉络：版本基线/六部结构/页码偏移
- L18-32 Ch1 概念速览：token/推理参数/RAG 动机链
- L34-47 Ch2 LangChain 史与版图：演化、production-ready 改判
- L53-68 Ch3 Chat Models：消息协议、usage_metadata、静默参数丢弃
- L70-84 Ch4 结构化输出：三种 schema、Output Parsers
- L86-100 Ch5 Prompt Templates：四件套、NGram 反例
- L106-121 Ch6 Document Loaders：Document 结构、classic 警告
- L123-149 Ch7 Text Splitters：chunk 参数、十余种 splitter
- L151-176 Ch8 Embeddings/Vector Stores：同模型纪律、Indexing API
- L178-204 Ch9 Retrievers：八种策略检索器（多 legacy）
- L210-234 Ch10 LangGraph 基础：StateGraph/Reducer/MessagesState/子图
- L236-263 Ch11 Tools 与 MCP：责任边界、ReACT 回路
- L265-290 Ch12 Checkpointers：Saver 家族、update_state
- L292-321 Ch13 Memory：治理三策略、Store、写记忆纪律
- L323-346 Ch14 HITL/Time Travel/Streaming：interrupt 陷阱、七模式
- L350-373 Ch15 create_agent：context/state 双 schema
- L375-397 Ch16 Middlewares：钩子、内置中间件
- L402-425 Ch17 Runnables/LCEL：降级后的遗产考古
- L428-448 Ch18 Typing/Pydantic：注释 vs 校验
- L453-469 对 Agent 设计的启示：15 条带页锚

## 何时来查
- 问「v1.0 后 LangChain/LangGraph 用法与版图」→ 先读本 digest，再读 L34-47
- 问「LangGraph 状态/持久化/记忆/HITL 机制与坑」→ L210-346
- 问「MCP 接法、tool calling 责任边界」→ L236-263
- 问「哪些 API 已 legacy」→ L117、L167、L195、L367

## 局限与勘误
- 版本风险钉版：本书时效仅以月计；Ch15/Ch16 是全书 API 演进风险最高的两章（L45、L367、L389）。
- 自相矛盾的版本指示：Indexing API 挂「避免生产使用」Caution 却占 Ch8 三分之一篇幅详授；Ch6 示例全从 langchain_classic 导入又劝阻生产使用（L119、L167）。
- 术语硬伤：p.718 称「| 是 Python 保留关键字/逻辑或」——实为可重载位运算符（L418）；Pydantic v1/v2 API 同章混用（L442）。
- 示例方法学弱点：Mock 随机报价工具输出不可复现且 agent 对工具真伪零辨别（L256、L341）；多次 LLM 调用零成本账（L196、L310）；recursion_limit 未提（L257）。
- 源件未见独立「验收记录」节；上述均来自源件各章「批判性评估」与文末启示的自注。
