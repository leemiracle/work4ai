# 03 · 研究员辩手层 —— 多空对抗与双裁判的决策机制

## 角色定位
`agents/researchers/`（bull/bear）、`agents/managers/`（research_manager/risk_manager）、`agents/risk_mgmt/`（三辩手）、`agents/trader/` 共 9 个文件构成框架的灵魂：两轮辩论 + 两个裁判。这是论文（arXiv 2412.20138）的核心设计——用结构化对抗替代单 Agent 的"自我审查"，模拟交易公司投研委员会。

## 内部结构
九个文件全部是 `create_*` 闭包工厂、零项目内 import（bull_researcher.py:6 `def create_bull_researcher(llm, memory)` 是典型签名）。bull 节点（:7-59）从黑板取四报告拼 curr_situation（:18），`memory.get_memories(curr_situation, n_matches=2)` 检索过往教训（:19），长提示词给出立场人格（:25-43：成长潜力/竞争优势/正面指标/反驳空方/对话式交锋五要点），发言以 `"Bull Analyst: "` 前缀追加 bull_history 与 history 并 count+1（:47-55）。research_manager 提示词明令禁止和稀泥："Avoid defaulting to Hold simply because both sides have valid points; commit to a stance"（research_manager.py:24），产出写 judge_decision 与 investment_plan（:42/:52）。trader 必须以 `'FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL**'` 收尾（trader.py:33），并以 `functools.partial(trader_node, name="Trader")` 固定节点名（:46）。激进辩手只收 llm（aggressive_debator.py:5），提示词聚焦高回报机会并要求直接反驳保守/中立两方（:21/:31），甚至写明"无对手观点时不要幻觉"（:31）。risk_manager 汇总三方辩论+交易计划做终裁（risk_manager.py:25），置 `latest_speaker="Judge"`（:54）并写 final_trade_decision（:63）。

## 外部连接
上游：graph/setup.py:89-106 实例化（注意 LLM 分层——两裁判 deep_thinking_llm，其余 quick）；agents/__init__.py:10-20 barrel 导出。记忆依赖：五份 FinancialSituationMemory 中的四份绑在这条线上（bull/bear/trader/invest_judge/risk_manager），唯独三辩手无记忆。

## 数据流
多空线：四报告 → bull/bear 交替读写 `investment_debate_state`（bull_history/bear_history/history/current_response/count）→ research_manager 读全史写 investment_plan → trader 读计划+四报告+自身记忆写 trader_investment_plan。风险线：三辩手各写己方 history 并轮转（count+1），risk_manager 终裁写 final_trade_decision。轮转规则在 conditional_logic.py:46-67（count 阈值 + 前缀判定）。

## 设计决策
- **记忆的不对称分配是刻意设计**：辩手无记忆=每轮风险辩论观点纯净不受过往锚定；裁判有记忆=裁决吸收历史教训。研究员与交易员有记忆=决策主体承担学习责任。
- **前缀字符串即协议**："Bull"/"Bear"/"Aggressive"/"Conservative"/"Neutral" 前缀被 conditional_logic 的 startswith 消费驱动流转——廉价但脆弱，改提示词前缀会静默破坏轮转。
- **裁判禁 Hold 倾向**：两个裁判提示词都强调"commit to a stance"，对抗 LLM 万金油倾向。

## 新人提示
改立场强度/人格只动各文件 prompt 字符串（每个代理本质上就是一个长 prompt 模板 + 状态读写）；想给辩手加记忆需同步改 setup.py:101-103 传参；调试辩论内容看 eval_results 的 full_states_log JSON（trading_graph.py:257）里两个 debate_state 字段；trader 的固定收尾句 `'FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL**'` 是 process_signal 的抽取锚，别在提示词里删掉。
