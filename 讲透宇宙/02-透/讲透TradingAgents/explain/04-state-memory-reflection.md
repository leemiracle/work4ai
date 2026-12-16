# 04 · 状态黑板与金融记忆 —— agent_states / memory / reflection / signal_processing

## 角色定位
这四件是框架的"神经底座"：agent_states.py 定义全图共享黑板（谁在哪读什么写什么）；memory.py 提供 BM25 离线情境记忆（经验的载体）；reflection.py 在决策后生成五路反思写入记忆（学习机制）；signal_processing.py 把长裁决压成三值信号（决策出口）。它们合起来回答"多 Agent 怎么共享状态、怎么从错误中学习"。

## 内部结构
agent_states.py 三个 TypedDict：`InvestDebateState`（:11-21，bull/bear/history/current_response/judge_decision/count）、`RiskDebateState`（:25-47，三方 history+latest_speaker+三个 current_*_response+judge+count）、`AgentState`（:50-76，继承 MessagesState，含 company_of_interest/trade_date/四报告/两个辩论子状态/investment_plan/trader_investment_plan/final_trade_decision）。memory.py 的 `FinancialSituationMemory`（:12）：documents+recommendations 双列表，`\b\w+\b` 小写分词（:33），add_situations 后全量重建 BM25Okapi 索引（:36-42），get_memories（:57）按 BM25 分数取 top-n 返回 {matched_situation, recommendation, similarity_score}。reflection.py 的 `Reflector`（:7）内置四段式系统提示词（:15-47：Reasoning 判对错归因 / Improvement 给改进 / Summary 提炼教训 / Query 压缩成句），五个 reflect_* 方法（reflection.py:73-113）对 bull/bear/trader/两裁判分别执行。signal_processing.py:23-29 的提示词只允许输出 SELL/BUY/HOLD 单词。

## 外部连接
黑板被全部 9 个代理读写（代理间零直接通信）；五份记忆由 trading_graph.py:98-102 创建、经 setup.py 闭包注入代理、由 reflect_and_remember（trading_graph.py:267-283）在决策后写入；SignalProcessor 与 Reflector 都吃 quick_thinking_llm（trading_graph.py:125-126）。

## 数据流
单次运行：propagation.py:18-54 构造初始黑板（messages 只有一条 human 消息=股票代码，:23）→ 代理链式读写 → final_trade_decision → SignalProcessor 压成三值。跨次运行：使用者拿到真实盈亏后调 reflect_and_remember(returns_losses) → Reflector 拼 curr_situation（四报告拼接，reflection.py:49-56）+该角色过往输出+盈亏 → LLM 反思 → add_situations((情境, 教训)) 入库 → 下次同角色代理 get_memories 命中注入提示词。

## 设计决策
- **BM25 而非向量检索**：memory.py:1-5 文档字符串自述动机——无 API 调用、无 token 限制、离线可用、任意供应商可跑。代价是纯词面匹配，"取件驿站 vs 快递柜"级同义不命中；对英文金融报告够用。
- **记忆按角色隔离**：五份独立实例，bull 的教训不污染 bear——角色人格稳定性的保证。
- **黑板继承 MessagesState**：messages 键由 LangGraph 框架管理追加语义，代理的 RemoveMessage+占位符方案（agent_utils.py:28-33）是为 Anthropic 空消息限制打的补丁。

## 新人提示
agent_states.py:4-7 有一组未使用导入（ChatOpenAI/agents 星号/ToolNode/StateGraph），其中 `from tradingagents.agents import *`（:5）与 agents/__init__.py:2 互为循环导入，靠部分初始化侥幸工作——重构时先删这五行不会破坏任何东西。memory 无持久化（进程内列表），重启即失忆；要跨会话记忆需自行序列化 documents/recommendations。
