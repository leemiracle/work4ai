# 02 · handoff 机制——「工具函数返回 Agent 实例」这一个原语撑起整个框架

## 角色定位

Swarm 灵魂只有一句话：**agent 的工具函数返回一个 Agent 实例，就完成了交接**。没有路由表、没有消息总线、没有调度器——路由逻辑完全内化在"返回值类型"里。判官是 `handle_function_result`（`swarm/core.py:71-87`）的三态 `match`：返回 `Result` 就透传，返回 `Agent` 就包成带 agent 字段的 Result，其余一切 `str()` 成纯文本。OpenAI 后来的 Agents SDK 把这件事显式化为 `handoff()` 工具，但语义内核（对话历史不动、只换 system 头、工具消息告知模型已转移）在 Swarm 里已经完整。教学价值正在于此：用最少的运行时机制展示"多 agent 其实是单循环 + 可切换人格"。

## 内部结构

三态 match 逐分支看（`swarm/core.py:72-87`）：`case Result()` 原样返回——用户拿到完全控制权，value 是给模型看的工具结果文本；`case Agent() as agent` 把 agent 包进 `Result(value=json.dumps({"assistant": agent.name}), agent=agent)`（`swarm/core.py:77-80`）——注意模型看到的工具消息是一段 `{"assistant": "..."}` JSON 字符串，而不是自然语言；`case _` 走 `str(result)` 兜底（`swarm/core.py:83`），转换失败才抛 TypeError。配套数据模型是 `swarm/types.py:29-41` 的 `Result`：`value`（str，默认空）、`agent`（Optional）、`context_variables`（dict，默认空）三字段——它同时是"工具返回值信封"和"状态接力载体"。

上游入口在 `handle_tool_calls`（`swarm/core.py:89-137`）：`function_map` 按函数名索引（`swarm/core.py:96`），执行 `raw_result = function_map[name](**args)`（`swarm/core.py:122`）后立即交给判官（`swarm/core.py:124`）。三条出口依次作用于 partial_response：工具消息入 messages（`swarm/core.py:125-132`）、`context_variables.update(result.context_variables)`（`swarm/core.py:133`）、`if result.agent: partial_response.agent = result.agent`（`swarm/core.py:134-135`）。回到主循环，`run()` 在轮末切换（`swarm/core.py:285-286`），流式版同构（`swarm/core.py:220-221`）。最小样例在 `examples/basic/agent_handoff.py:16-21`：`transfer_to_spanish_agent()` 直接 `return spanish_agent`，再把它 append 进 english_agent 的 functions——"transfer 函数"与普通工具在 schema 上毫无区别，模型只是"调用了一个恰好返回 agent 的函数"。

## 外部连接

类型侧的契约是 `AgentFunction = Callable[[], Union[str, "Agent", dict]]`（`swarm/types.py:11`）——三返回类型恰好对齐 match 三态。示例侧有三层递进的用法：单跳（`examples/basic/agent_handoff.py`）；双向环——`examples/triage_agent/agents.py:31-46` 定义 `transfer_back_to_triage`/`transfer_to_sales`/`transfer_to_refunds`，triage 与专员互为回退，形成可循环转移的图；层级树——airline 五个 transfer 函数（`examples/airline/configs/agents.py:9-29`）串起 triage → flight_modification → cancel/change 的三级分流，其中 `transfer_to_triage` 还示范了用 docstring 教模型何时该回退（`examples/airline/configs/agents.py:26-28`）。测试侧 `tests/test_core.py:118-145` 是 handoff 的机器验证：mock 第一轮返回 `transfer_to_agent2` 工具调用，断言 `response.agent == agent2`——整条链路（函数执行 → Agent 包装 → 轮末切换）一次跑通。

## 数据流

一次 handoff 的完整时序：模型对当前 agent 的工具表发起 `transfer_to_X` 调用 → `handle_tool_calls` 本地执行 transfer 函数，拿到 Agent 实例 → 判官包成 `Result(agent=新agent, value='{"assistant": "X"}')` → 模型收到该 tool 消息（`swarm/core.py:130` 的 `content: result.value`），ctx 若有则合并（`swarm/core.py:133`）→ 轮末 `active_agent` 切换（`swarm/core.py:285-286`）→ **下一轮** `get_chat_completion` 用新 agent 的 instructions 重组 system 头（`swarm/core.py:42-47`），而 history 原样保留——新 agent 能看到旧 agent 与用户的全部对话。两个关键副产物：① handoff 轮的"用户可见输出"只有那段 JSON 工具消息，模型通常会在下一轮以新身份开口；② `partial_response.agent` 是**赋值非 append**（`swarm/core.py:134-135`），同一轮并行多个 handoff 时最后执行者胜（parallel_tool_calls 默认开，`swarm/types.py:20`）。

## 设计决策

1. **handoff 与工具统一**：路由即函数调用，零新增 API。代价是路由能力受限于模型对工具 docstring 的理解——所以 airline 的 transfer 函数 docstring 写得像路由规则（`examples/airline/configs/agents.py:26-28`），triage 指令则反复强调"只看话题就转移"（`examples/triage_agent/agents.py:18`）。
2. **Result 的 context_variables 接力是文档能力、示例缺席**：全 examples 树 `grep Result(` 零命中——所有示例工具只返回 str 或 dict；`Result(context_variables=...)` 的状态更新通道（`swarm/core.py:133`）只有 README 文档演示，没有一个 example 落地。读示例学不到这个特性。
3. **dict 返回值走 `str()` 而非 `json.dumps`**（`swarm/core.py:83`）：support_bot 全部工具返回 `{"response": ...}` dict（`examples/support_bot/main.py:60-74`），模型实际收到的是 Python repr（单引号）——语义能懂，但不是严格 JSON，与 handoff 分支的 `json.dumps`（`swarm/core.py:78`）口径不一。
4. **可变默认值靠 pydantic 兜底**：`functions: List[AgentFunction] = []`（`swarm/types.py:18`）在 pydantic v2 中每个实例深拷贝默认值，classic Python 可变默认参数共享坑被框架层挡掉——`examples/basic/agent_handoff.py:21` 构造后再 append 才是安全的。
5. **未知工具不炸循环**：函数名不在 function_map 时只追加错误 tool 消息并 continue（`swarm/core.py:103-113`），把纠错机会交还给模型——比抛异常更适合 demo 场景。

## 新人提示

写 transfer 函数的三条纪律：① 一行 `return target_agent` 即可，别加打印或包装——模型只消费 JSON 名字；② docstring 认真写"什么时候该转"，这是模型唯一路由依据；③ transfer 也可以带参数（如 `def transfer(reason)`），参数会出现在工具 schema 里供模型填写理由。排查"为什么没切换"时按链路查三处：模型是否真的调了 transfer（看 tool_calls）、函数返回的是否是 Agent 实例（返回 tuple/None 都会掉进 `str()` 兜底）、是否同轮有多个 handoff 互相覆盖（`swarm/core.py:134-135`）。想看带状态接力的官方写法，只能读 README 的 Result 示例——仓内 example 全部没用它，别在 examples 里找。
