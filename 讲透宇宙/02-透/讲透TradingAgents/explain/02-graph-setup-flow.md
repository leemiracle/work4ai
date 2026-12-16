# 02 · setup.py + conditional_logic.py —— 拓扑装配与流转方向盘

## 角色定位
setup.py 的 `GraphSetup.setup_graph`（:40-202）是 LangGraph 拓扑的唯一装配现场：把 9 个代理闭包 + 四组 ToolNode + 清消息节点排成一张有向无环执行图；conditional_logic.py 的 `ConditionalLogic`（:6）提供六个 `should_continue_*` 回调当这张图的方向盘。两者合起来完整回答"一次分析到底怎么流"。

## 内部结构
setup_graph 先校验 selected_analysts 非空（:52-53 否则 ValueError），按选中集合各建 analyst/delete/tool 三件套节点（:60-86）；再建多空研究员（:89-94，传记忆）、研究经理（:95-97，deep LLM+记忆）、交易员（:98，quick LLM+记忆）、三风险辩手（:101-103，**只传 llm 不传记忆**）、风险裁判（:104-106，deep LLM+记忆）。`StateGraph(AgentState)`（:109）后 add_node 全部注册（:112-127），边分三段：分析师段用 `getattr(self.conditional_logic, f"should_continue_{analyst_type}")` 动态取回调（:143），工具节点回环（:146），清消息节点串下一位分析师、末位直连 Bull Researcher（:149-153）；辩论段 Bull/Bear 双向条件边汇到 Research Manager（:156-171）；风险段 Aggressive→Conservative→Neutral 条件轮转汇到 Risk Judge→END（:174-199）。

## 外部连接
上游：trading_graph.py:112 构造 GraphSetup（注入双 LLM、四 ToolNode、五记忆、ConditionalLogic）。ConditionalLogic 由 trading_graph.py:108 用 max_debate_rounds/max_risk_discuss_rounds 实例化。下游：agents barrel 的全部工厂函数；AgentState（setup.py:9）。

## 数据流
运行时每条条件边读共享黑板：分析师回调（conditional_logic.py:14-44，四个同构）看最后一条消息有无 tool_calls——有则去 tools_x，无则去 Msg Clear；辩论回调（:46-55）看 `count >= 2*max_debate_rounds` 是否收口，否则按 `current_response.startswith("Bull")` 交替交给对手；风险回调（:57-67）看 `count >= 3*max_risk_discuss_rounds`，否则按 `latest_speaker` 前缀走 Aggressive→Conservative→Neutral→Aggressive 固定顺时针。

## 设计决策
- **辩论轮数的计数语义**：多空是 2 个代理所以乘 2（:50 注释），风险是 3 个代理所以乘 3（:60）——max_debate_rounds=1 意味着每人各说 2/3 次，配置语义是"轮"而非"发言数"。
- **动态 getattr 而非字典分发**：新增分析师类型必须同时在 ConditionalLogic 加同名 should_continue_* 方法，否则运行时 AttributeError——隐性契约，无静态检查兜底。
- **顺时针轮转而非自由对话**：风险辩手的发言顺序硬编码（Aggressive→Conservative→Neutral 循环），避免 LLM 自主决定"跳过谁"导致死循环或某方永久缺位。

## 新人提示
调试图结构最快的方式是读 setup.py:131-199 的边定义而非跑图；想加第五类分析师要动四处（cli/models.py 枚举、analysts/ 工厂、ConditionalLogic 同名方法、setup.py if 块），漏一处就是运行时 AttributeError 或向导里看不到选项；`recursion_limit=100`（propagation.py:63, default_config.py:21）是辩论失控的保险丝，深研究（research_depth 大）时注意别撞墙。propagation.py 的 `get_graph_args`（propagation.py:56-69）返回 stream_mode="values"+config 双键，CLI 额外往 config 塞 callbacks 供工具调用计数（cli/main.py:1018），两条执行路径（propagate vs CLI 直 stream）在此分叉。
