# 01 · core.py 的 Swarm.run() 主循环——300 行讲完一个 agent 运行时

## 角色定位

`swarm/core.py` 是整个框架唯一的心脏：一个 `Swarm` 类（`swarm/core.py:26`）打包三件事——组装 LLM 请求、执行工具、切换 agent。README 把 Swarm 定位为教育教材，教材正文就是 `run()` 这 62 行循环（`swarm/core.py:231-292`）：completion → tool_calls → 执行 → 换 agent → 下一轮。理解这段循环，就理解了后来 OpenAI Agents SDK 的 run loop 要解决的全部问题。构造器极简（`swarm/core.py:27-30`）：不传 client 就默认 `OpenAI()`，零配置零状态——会话状态完全由调用方持有，这正是 setup.cfg 自称 "stateless" 的出处。

## 内部结构

`run()` 分五段。**初始化**（`swarm/core.py:252-255`）：`active_agent` 指向入口 agent，`context_variables` 与 `messages` 都 deepcopy，循环内修改不反污染调用方。**循环条件**（`swarm/core.py:257`）：`while len(history) - init_len < max_turns and active_agent`，以 `init_len` 为基线计量增量。**取 completion**（`swarm/core.py:260-273`）：拿到 message 后打 `message.sender = active_agent.name`（`swarm/core.py:270`）再 `json.loads(message.model_dump_json())` 入 history（`swarm/core.py:271-273`，注释 "to avoid OpenAI types (?)"）。**终止判定**（`swarm/core.py:275-277`）：无 tool_calls 或 `execute_tools=False` 直接 break。**工具段**（`swarm/core.py:280-286`）：工具消息 extend 进 history、ctx 合并、若有 handoff 则 `active_agent = partial_response.agent`，回到循环顶。

`get_chat_completion`（`swarm/core.py:32-69`）有两处隐藏行为：其一，instructions 若是 callable 会以 `context_variables` 为参调用（`swarm/core.py:42-46`），返回值拼成 system 消息放在 history **之前**（`swarm/core.py:47`）——history 里永远没有 system 消息，每轮按当前 agent 重组，这是 handoff 后新人格即时生效的机制保证；其二，工具 schema 生成后把 `context_variables` 参数从模型视野抠掉（`swarm/core.py:52-56` 的 pop 与 remove），执行时又通过 `func.__code__.co_varnames` 探测签名偷偷注回（`swarm/core.py:120-121`）——"对模型隐藏、对函数注入"这组对称操作是 Swarm 最精巧的设计。

`run_and_stream`（`swarm/core.py:139-229`）是同构生成器版：流式 message 用 defaultdict 预置 tool_calls 模板（`swarm/core.py:161-167`），逐 chunk yield delta、yield 后 pop 掉 role/sender 再 `merge_chunk` 累积（`swarm/core.py:180-189`），最后还原成 `Function`/`ChatCompletionMessageToolCall` 对象（`swarm/core.py:203-212`）复用 `handle_tool_calls`。`run(stream=True)` 只是转手返回生成器（`swarm/core.py:242-251`）。

## 外部连接

上游唯一依赖是 openai SDK（`swarm/core.py:8`），消息类型 re-use 自 `openai.types.chat`（经 `swarm/types.py:1-5` 转手）。`sender` 能随 `model_dump_json()` 进 history，靠的是 openai 类型 `model_config extra="allow"`（本机实测 dump 含 sender）——这是 `swarm/repl/repl.py:43` 能读 `message['sender']` 的隐式前提。下游：`swarm/repl/repl.py:73-87` 的 `run_demo_loop` 每轮调 `client.run(...)` 并以 `response.agent` 续跑；测试床 `tests/test_core.py:19-28`（简单对话）、`tests/test_core.py:47-59`（工具轮）、`tests/test_core.py:70-115`（execute_tools=False）、`tests/test_core.py:118-145`（handoff 断言）覆盖主循环四条路径；`examples/weather_agent/evals.py:13` 示范了 `execute_tools=False` 的评测姿势。

## 数据流

一轮带工具的完整流：用户消息 → `get_chat_completion` 注入当前 agent 的 system + 隐藏 ctx 参数的工具表 → openai 返回带 `tool_calls` 的 assistant message → dump 入 history → `handle_tool_calls` 逐个 `json.loads(arguments)`、按需注入 ctx、本地执行（`swarm/core.py:114-122`）→ 每工具产出一条 `{"role":"tool", "tool_call_id", "tool_name", "content"}` 消息（`swarm/core.py:125-132`）→ extend 进 history → 下轮 LLM 看到工具结果继续推理，直到无 tool_calls break → 返回 `Response`（`swarm/core.py:288-292`）。注意 history 是**扁平拼接**——所有 agent 共享同一根消息链，切换 agent 只换 system 头不换历史，这是"对话连续性"的底座。

## 设计决策

1. **max_turns 的单位是消息条数不是轮数**（`swarm/core.py:257`）：一轮追加 1 条 assistant + k 条 tool 消息，增量立即 ≥1+k。airline 评测传 `max_turns=1` 恰好等于"只许一次 LLM 调用"（`examples/airline/evals/eval_utils.py:28`），但 `max_turns=2` 在模型发起工具调用时同样只跑一轮——把它当"对话轮数"会高估预算。
2. **默认 `max_turns=float("inf")`**（`swarm/core.py:239`，签名标注 `int` 是注解谎言）：模型陷入工具循环则永不返回，防线只能靠调用方。
3. **execute_tools 门控不阻止模型产生 tool_calls**（`swarm/core.py:275` 与流式版 `swarm/core.py:198`），只是不执行原样返回——weather 评测正是利用这点断言工具选择（`examples/weather_agent/evals.py:29-30`）。
4. **流式版 sender 不一致**：流式模板写死 `"sender": agent.name`（`swarm/core.py:158`，用**初始** agent 而非 active_agent），yield 的 delta 却用 `active_agent.name`（`swarm/core.py:184`）——handoff 后终端看到的流是新 agent 名，落 history 的消息 sender 仍是旧 agent；非流式版无此问题（`swarm/core.py:270`）。教学仓的半成品痕迹。
5. 流式版循环条件比 run() 少 `and active_agent`（`swarm/core.py:154` 对比 `swarm/core.py:257`），防御深度不同。

## 新人提示

读码顺序：先 `examples/basic/bare_minimum.py` 建立手感，再逐行读 `swarm/core.py:257-292`。三个坑：① history 里的 assistant 消息是 dict 不是 openai 对象（`swarm/core.py:272` 的 json 往返），取 `message["tool_calls"]` 要防 None；② 自写工具函数的参数名别叫 `context_variables`——会被 `swarm/core.py:23` 的 `__CTX_VARS_NAME__` 命中而收到整个 dict 而非模型给的值；③ 调试给 `run(debug=True)`，`debug_print` 带时间戳打印每步（`swarm/util.py:5-10`）。流式消费端的完整样例读 `swarm/repl/repl.py:6-34`——它是 run_and_stream yield 协议（delim start/end、delta、response 四类 chunk）的活文档。
