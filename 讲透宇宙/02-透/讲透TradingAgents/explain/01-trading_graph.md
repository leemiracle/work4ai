# 01 · trading_graph.py —— 框架心脏的装配与驱动

## 角色定位
`TradingAgentsGraph`（trading_graph.py:43）是全框架唯一的总编排类：所有入口（根 main.py、cli/main.py:923）最终都实例化它。它不做任何具体分析，而是把 LLM、记忆、工具、图拓扑六类组件装配成一张可执行的 LangGraph，并提供 propagate（跑一次决策）、reflect_and_remember（复盘）、process_signal（收口）三个生命周期方法。可以把它理解为"交易公司的组织部+调度台"。

## 内部结构
构造函数（:46-134）按序完成七件事：set_config 注入全局配置（:66）→ 建 data_cache 目录（:69）→ `_get_provider_kwargs`（:136）按供应商收集思考参数（google 的 thinking_level / openai 的 reasoning_effort）→ `create_llm_client` 两次创建 deep/quick 双客户端（:81-92）→ 五份 `FinancialSituationMemory`（:98-102，bull/bear/trader/invest_judge/risk_manager）→ `_create_tool_nodes`（:153-187）按分析师类别建四组 ToolNode（market 两组工具、news 三组、fundamentals 四组、social 一组）→ `graph_setup.setup_graph(selected_analysts)` 编译出 self.graph（:134）。

## 外部连接
上游消费：main.py（脚本示例）、cli/main.py:923（CLI，额外传 callbacks=[stats_handler] 使 LLM 调用被计数）。下游依赖：llm_clients 工厂（:81）、agents barrel（:13 星号导入）、agents.utils.memory（:15）、agent_states（:16-20）、dataflows.config（:21）、graph 包五个组件类（:36-40）。

## 数据流
propagate(company_name, trade_date)（:189-222）：Propagator 构造初始 AgentState（辩论计数清零、四报告置空）→ debug 模式逐 chunk pretty_print 并留 trace，否则 graph.invoke 一次跑完（:213）→ `_log_state`（:224-265）把完整状态（四报告+两轮辩论历史+两裁决）写进 `eval_results/{ticker}/TradingAgentsStrategy_logs/full_states_log_{date}.json`（:257-265，注意是相对路径）→ 返回 `(final_state, process_signal(final_state["final_trade_decision"]))`（:222），后者用 quick LLM 把长裁决压成 BUY/SELL/HOLD 单词。

## 设计决策
- **deep/quick 双模型**：默认 gpt-5.2/gpt-5-mini（default_config.py:12-13）。但注意消费侧：两个裁判（setup.py:96/:105）与反思/信号提取用 deep 或 quick 各有分工，分析师与辩手全用 quick——成本与质量的分层。
- **记忆在图外**：五份记忆是 TradingAgentsGraph 的实例属性而非图状态，代理节点经闭包捕获引用读写，黑板（AgentState）只承载单次会话数据——经验跨会话累积靠这条暗线。
- **状态日志与展示分离**：JSON 全量状态日志固定写 eval_results/，与 CLI 的 results/ 落盘（cli/main.py:937）是两套并行产物。

## 新人提示
改配置只动 config 字典（键见 default_config.py 全表：project_dir/results_dir/data_cache_dir/llm_provider/deep_think_llm/quick_think_llm/backend_url/google_thinking_level/openai_reasoning_effort/max_debate_rounds/max_risk_discuss_rounds/max_recur_limit/data_vendors/tool_vendors）；加回调传 callbacks 参数会同时进 llm_kwargs（:78-79）；读 propagate 源码注意 debug 分支的 final_state 取 trace[-1]（:210），流式与非流式语义等价但只有 debug 模式留 trace。`reflect_and_remember`（:267-283）需要外部传入 returns_losses（真实盈亏），框架本身不回测——闭环的最后一公里留给使用者。
