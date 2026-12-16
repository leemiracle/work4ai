# 04 · airline 全流程示例与 evals 评测线——handoff 的最完整落地

## 角色定位

`examples/airline/` 是仓里最大的应用示例：五个 Agent、三级分流、外部 context、可复跑评测一应俱全。职责结构（图谱层摘要的"三 agent 分层"实为**三层五 Agent**）：第一层 `triage_agent` 只判话题（`examples/airline/configs/agents.py:43-47`）；第二层 `flight_modification` 再判退票还是改签（`examples/airline/configs/agents.py:49-57`）；第三层 `flight_cancel`/`flight_change`/`lost_baggage` 挂工具执行政策（`examples/airline/configs/agents.py:59-92`）。refund 不是独立 agent，是 cancel 分支的工具 `initiate_refund`（`examples/airline/configs/tools.py:13`）——引用时别说成"booking/refund 两个 agent"，源码口径五个。

## 内部结构

启动链两步：`examples/airline/main.py:4-17` 组装 `context_variables`（customer_context 八项 + flight_context 航班 1919），`examples/airline/main.py:19` 把 triage_agent 连同 ctx 交给 `run_demo_loop(..., debug=True)`。triage 的 instructions 是 callable，运行时从 ctx 抽两段上下文拼进提示词（`examples/airline/configs/agents.py:32-40`）——ctx 注入两形态（instructions callable 与工具参数注入）在同示例齐备。工具层全是 mock 字符串（`examples/airline/configs/tools.py:1-28`）：`escalate_to_agent` 带可选 `reason` 示范带参工具，`case_resolved` 是政策终态信号。指令层是 STARTER_PROMPT 拼各分支 POLICY，如 `STARTER_PROMPT + FLIGHT_CANCELLATION_POLICY`（`examples/airline/configs/agents.py:61`）。关键细节：`flight_modification` 显式 `parallel_tool_calls=False`（`examples/airline/configs/agents.py:56`）——二级分流若并行发起两个 transfer，`partial_response.agent` 赋值覆盖最后者胜（`swarm/core.py:134-135`），示例作者显然知道这个坑。

## 外部连接

airline 依赖框架三处硬接口：transfer 函数返回 Agent（`examples/airline/configs/agents.py:9-29` 五个）、ctx 双通道注入、`run_demo_loop`（`swarm/repl/repl.py:60`）。评测线是全仓三种判分范式的汇流点：airline 的字符串精确比对（`examples/airline/evals/eval_utils.py:41`）；weather/triage 的 pytest 参数化只验工具选择（`examples/triage_agent/evals.py:37-48`，`execute_tools=False`）；triage 的 LLM-as-judge——instructor 包装出结构化 `BoolEvalResult`（`examples/triage_agent/evals_util.py:6`），整段对话序列化交 LLM 判真假（`examples/triage_agent/evals.py:19-24`）。姊妹示例 personal_shopper 同为 triage 双专员结构，但 `from swarm.agents import create_triage_agent`（`examples/personal_shopper/main.py:6`）指向的模块仓内不存在——运行必 ImportError，代差钉版。

## 数据流

评测跑法：`examples/airline/evals/function_evals.py:9` 设 `n=5` 每用例采样 5 次；核心在 `run_function_evals`（`examples/airline/evals/eval_utils.py:8`）——`client.run(..., max_turns=1)`（`examples/airline/evals/eval_utils.py:27-29`）只许一次 LLM 调用，`extract_response_info` 抽第一条 tool 消息名（`examples/airline/evals/eval_utils.py:98-106`），与用例 `function` 字段字符串比对（`examples/airline/evals/eval_utils.py:41`）；模型直接回文本时以魔法串 `"None"` 对判（`examples/airline/evals/eval_utils.py:50-52`）。用例形如 `{"function": "transfer_to_lost_baggage"}`（`examples/airline/evals/eval_cases/triage_cases.json:6`）。结果追加落盘（`examples/airline/evals/eval_utils.py:78-91`），`eval_results/triage_evals.json` 存 4 次历史、最好 100.00%。判分粒度=工具选择正确率——哲学是"路由对了，政策是提示词工程"。

## 设计决策

1. **判分器三态演进与缺括号 bug**：从 airline 字符串比对，到 triage instructor 结构化 judge，再到 streaming 的 EvalFunction 策略族——`getattr(self, task.eval_function, None)` 反射分发 default/numeric/name 三判分器（`examples/customer_service_streaming/src/evals/eval_function.py:12`）。其中 name 判分器有**恒假 bug**：`if n.lower == ground_truth.lower():`（同文件 :61）——`n.lower` 少写括号是 bound method，与字符串比较永远 False，凡走 name 判分的用例必判失败。
2. **STARTER_PROMPT 三重定义甄别**：活定义在 `examples/airline/data/routines/prompts.py:1`（"Flight Airlines" 规范版）；死拷贝两处——`examples/airline/data/routines/baggage/policies.py:3` 与 `examples/airline/data/routines/flight_modification/policies.py:2`（旧文案 "Fly Airlines customers"）。死拷贝并非无主：agents.py 头部星号导入（`examples/airline/configs/agents.py:2-3`）会把它们带进命名空间，但第 4 行显式导入（`examples/airline/configs/agents.py:4`）后到者胜。拼写漂移（Fly→Flight）正是"整理版后出、旧拷贝没删"的演化证据。
3. **评测与 demo 共用同一份 Agent 定义**（`examples/airline/evals/function_evals.py:3`），测的对象就是跑的对象。
4. **`max_turns=1` 的语义利用**：靠"消息增量≥1 即止"（`swarm/core.py:257`）实现单次调用采样，评测可复跑的经济姿势。
5. **eval_utils 的复制粘贴指纹**：尾部连续两个 `return overall_accuracy`（`examples/airline/evals/eval_utils.py:93` 与 `:95`），后者不可达——判分器文件自身带手滑痕迹，与缺括号 bug 同属"评测代码没人评测"的通病。

## 新人提示

跑通顺序：demo 在 `examples/airline` 下 `PYTHONPATH=../.. python main.py`；评测必须 `cd examples/airline/evals` 再 `python function_evals.py`——eval_path 是相对路径（`examples/airline/evals/function_evals.py:19`），换 cwd 就写歪。两个易错点：① 新增政策分支记得挂 `transfer_to_triage` 回退口，其 docstring（`examples/airline/configs/agents.py:26-28`）是模型判断"不匹配"的唯一依据；② 别在二级分流 agent 开并行工具（`examples/airline/configs/agents.py:56` 已替你关）。
