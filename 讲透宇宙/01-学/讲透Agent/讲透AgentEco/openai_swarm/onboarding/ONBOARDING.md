# OpenAI Swarm ONBOARDING——handoff 机制的教学经典

> 仓库：`/usr-data/data2/repos/agent-repos/openai/swarm`（git 6af0b4c，2024-10 归档态）
> 图谱：194 节点 / 357 边 / 8 层 / 9 步 tour（`.understand-anything/knowledge-graph.json`，commit 6af0b4caf37d）
> 本文所有行号锚均经源码 Read 逐一核实（2026-11-20）。

## 一、仓库定位与一句话

**一句话**：Swarm 是 OpenAI 官方出品的教育向（experimental, educational）极简多 agent 编排框架——用一个约 292 行的 agent 对话循环加上「工具函数返回 Agent 实例即完成 handoff」这一个原语，把 multi-agent orchestration 讲到了理论最简；README.md:5-6 已挂 IMPORTANT 横幅，声明被 [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) 取代并建议生产环境全部迁移。

- **为什么仍值得读**：Agents SDK 的 `handoff()`、`context_variables` 注入、函数签名→tool schema 转换，这三件事在 Swarm 里各只有一个最简实现（分别落在 `swarm/core.py:76`、`swarm/core.py:120`、`swarm/util.py:31`），是理解产线框架的"裸机教材"。教学遗产价值大于使用价值。
- **规模口径**：框架本体 `swarm/` 六个文件合计约 513 行——`core.py` 292 行（心脏）+ `util.py` 88 行 + `repl/repl.py` 87 行 + `types.py` 41 行 + 两个单行/四行门面 `__init__.py`；而 `examples/` 有九个示例族、50+ 个 Python 文件——**核心与示例 1:10 的体量倒挂**，正是教育仓的形态签名。图谱 8 层里 L01 是框架核心，L02-L06 全是示例族各占一层（图谱层级即佐证）。
- **版本与门槛**：setup.cfg:3 `version = 0.1.0`，author "OpenAI Solutions"；setup.cfg:22 `python_requires = >=3.10`——因为 `swarm/core.py:72` 用了 `match/case` 模式匹配，3.10 是硬下限。
- **无状态设计哲学**：框架自称 "A lightweight, stateless multi-agent orchestration framework"（setup.cfg:5）——Swarm 本体不存任何会话状态，`run()` 每次调用 deepcopy 入参后从零驱动（`swarm/core.py:253-254`），状态由调用方（repl 循环或你的应用）持有。

## 二、顶层架构：六文件核心 × 九示例族 × 测试床

```
swarm/
├── __init__.py      (4 行门面：Swarm/Agent/Response 三出口，__all__ 钉死公共 API)
├── core.py          (292 行心脏：Swarm 类 = agent 对话循环)
├── types.py         (41 行：Agent/Response/Result 三 pydantic 模型 + AgentFunction 别名)
├── util.py          (88 行：function_to_json / merge_chunk / debug_print)
└── repl/            (2 文件：run_demo_loop 交互循环——所有示例的共用启动器)
examples/            (九族：airline / basic / support_bot / customer_service_streaming /
                     triage_agent / weather_agent / personal_shopper /
                     customer_service / customer_service_lite——后两者只剩 logs/)
tests/               (test_core.py + test_util.py + mock_client.py + test_runs/)
```

- **框架核心 L01**：`swarm/__init__.py:4` 的 `__all__ = ["Swarm", "Agent", "Response"]` 就是全部公共 API——所有示例统一 `from swarm import Swarm, Agent`。`Result`、`function_to_json` 等不入公共面，属于内部件。
- **Swarm 类的真实身份**：`swarm/core.py:26-30`，构造函数只做一件事——没有注入 client 就默认 `OpenAI()`。它不是"集群调度器"，就是一个**对话循环器**：`get_chat_completion`（core.py:32）组装请求、`handle_tool_calls`（core.py:89）执行工具、`run`（core.py:231）/`run_and_stream`（core.py:139）两个驱动入口。
- **示例族的引擎沙盒**：`examples/customer_service_streaming/` 是仓内最大孤岛（22 个 .py，L02 独占一层）——它没有复用 `swarm/core.py`，而是自带一套 `src/swarm/` 任务调度栈（Swarm 门面 + LocalEngine/AssistantsEngine 双引擎 + JSON 配置化 tools/assistants），相当于框架思想的"第二实现"。
- **tests 三件套**：`tests/test_core.py`（4 个行为测试）+ `tests/test_util.py`（schema 转换单测）+ `tests/mock_client.py`（假 OpenAI 客户端），全部零真实 API 依赖。
- 根目录 `PROGRESS.md` 为并行图谱工程的台账文件，非框架本体。

## 三、核心数据流：run() 循环的一轮全景

入口 `Swarm.run(agent, messages, context_variables, ...)`（`swarm/core.py:231-241`，`max_turns` 默认 `float("inf")`——注意签名标注 `int` 却给了 float 默认值，框架自己的小任性）。`stream=True` 时直接转投生成器 `run_and_stream`（core.py:242-251）。非流式主循环 `while len(history) - init_len < max_turns and active_agent`（core.py:257）每一轮做六件事：

1. **组装 instructions**：`swarm/core.py:42-47`——`agent.instructions` 若是可调用对象（接收 context_variables 的动态提示词函数）先求值，然后以 `{"role": "system"}` **前置**拼接 history。每轮循环都会重新求值，所以动态 instructions 能反映最新的上下文变量（airline 的分诊提示词 `examples/airline/configs/agents.py:32-40` 正是靠这一点注入 customer_context/flight_context）。
2. **工具 schema 化并隐藏 ctx 参数**：`swarm/core.py:50-56` 把 `agent.functions` 逐个过 `function_to_json`，再从每个 tool 的 properties/required 里**摘掉 `context_variables`**（`__CTX_VARS_NAME__` 常量钉在 core.py:23）——模型永远看不见这个参数，框架在调用侧偷偷补上（见第 4 步）。
3. **取 completion**：`swarm/core.py:58-69`——`model_override or agent.model`（Agent 默认模型 `gpt-4o`，`swarm/types.py:16`），有工具时才附加 `parallel_tool_calls`（core.py:66-67）。拿到 message 后打上 `message.sender = active_agent.name`（core.py:270）再 `json.loads(message.model_dump_json())` 转纯 dict 入 history（core.py:271-273，注释直言是为了摆脱 OpenAI SDK 类型）。
4. **终止判定**：`swarm/core.py:275-277`——本轮 completion 无 `tool_calls` 或调用方 `execute_tools=False` 即 break。`execute_tools=False` 是"只预报不执行"模式，tests/test_core.py:70 用它验证 tool_call 透传。
5. **执行工具**：进入 `handle_tool_calls`（core.py:280-282 调用）——按名查 `function_map`（core.py:96）；模型幻觉出不存在的工具不抛异常，写一条 `"Error: Tool {name} not found."` 的 tool 消息继续循环（core.py:103-113）；真实调用的参数注入靠反射：`if __CTX_VARS_NAME__ in func.__code__.co_varnames: args[__CTX_VARS_NAME__] = context_variables`（core.py:120-121），然后 `function_map[name](**args)`（core.py:122）。
6. **状态回写与 handoff 判定**：工具返回值统一过 `handle_function_result`（见第四节三态 match）；每条工具产出以 `{"role": "tool", "tool_call_id": ..., "tool_name": ..., "content": ...}` 追加（core.py:125-132，`tool_name` 是框架私加的非标字段，airline 评测的判分器就靠它，`examples/airline/evals/eval_utils.py:102`）；`partial_response.context_variables.update(...)` 合并变量（core.py:133），**一旦 `result.agent` 非空就切换 `active_agent`**（core.py:134-135 与 285-286）——下一轮循环自动用新 agent 的 instructions/functions/model，handoff 完成。

循环结束后返回 `Response(messages=history[init_len:], agent=active_agent, context_variables=...)`（core.py:288-292）——**只返回本轮新增消息**，调用方（如 `run_demo_loop`，`swarm/repl/repl.py:60`）自行 extend 进自己的会话账本并把 `response.agent` 作为下一轮入口（repl.py 末尾三行）。`init_len` 切片 + deepcopy 双保险，保证调用方传入的 messages 原数组永不被污染（core.py:253-255）。

## 四、关键机制深潜：handoff 三态 / 反射注入 / schema 转换 / 流式生成器

### 4.1 handoff = 工具函数返回 Agent 实例（全仓灵魂，14 行实现）

`handle_function_result`（`swarm/core.py:71-87`）用 `match/case` 对工具返回值做三态归一：

- `case Result()`（core.py:73）：显式 `Result(value=..., agent=..., context_variables=...)`（模型定义在 `swarm/types.py:29-41`）——同时携带"给模型看的文本 + 要切换的 agent + 要合并的上下文变量"，一次工具调用三合一；
- `case Agent()`（core.py:76-80）：**裸 handoff**——工具直接 `return 另一个_agent实例`，框架包装成 `Result(value=json.dumps({"assistant": agent.name}), agent=agent)`，value 是给模型的过渡话术；
- `case _`（core.py:81-87）：普通返回值 `str(result)` 包成 Result；转字符串失败才抛 TypeError。

**没有独立的 handoff 概念、没有路由表、没有消息总线**——`transfer_to_xxx()` 函数（如 `examples/basic/agent_handoff.py:16-18` 返回 spanish_agent）就是普通工具，模型"调用它"等于宣布移交。`examples/airline/configs/agents.py:9-29` 的四个 transfer 函数 + 回环 `transfer_to_triage` 构成三选修唤树，是这个原语的标准用法。tests/test_core.py:118-145 的 `test_handoff` 是该机制的行为级锁定：`response.agent == agent2`（test_core.py:143）。

### 4.2 context_variables 反射注入（co_varnames）

`swarm/core.py:120-121`：只有当函数源码签名里**真的声明了** `context_variables` 形参（检查 `func.__code__.co_varnames`）才注入。效果是同一个函数可以按需选择"要不要读全局上下文"——`examples/basic/context_variables.py:11-15` 的 `print_account_details(context_variables: dict)` 会收到注入，而同文件只收业务参数的工具不受影响。写回方向：工具把增量放进 `Result.context_variables`，框架在 core.py:133 与 284 两处 update 合并。注意 core.py:41 还先做了 `defaultdict(str, context_variables)` 兜底，动态 instructions 里 `.get()` 缺键不炸。

### 4.3 function_to_json：签名即 schema

`swarm/util.py:31-87`：`inspect.signature` + 类型映射表（util.py:43-51，str/int/float/bool/list/dict/None → JSON Schema 类型；**未标注类型的形参一律按 `"string"` 处理**，util.py:63——模型拿到的参数类型提示可能失真）；无默认值的形参进 `required`（util.py:70-74）；**函数 docstring 整段成为工具 description**（util.py:80）——这就是 Swarm 示例里工具函数 docstring 都写成"给模型看的说明书"文风的原因（对照 `examples/weather_agent/agents.py:6-8`）。局限：不支持嵌套 pydantic 模型、可选类型与字段级描述——Agents SDK 后来补全的正是这块。

### 4.4 run_and_stream：一个生成器双协议

`swarm/core.py:139-229` 与 `run` 同构但以 `yield` 驱动：外层 `{"delim": "start"}`/`{"delim": "end"}` 哨兵包裹一轮回答（core.py:180/189），中间逐 chunk yield delta 并现场 `merge_chunk` 聚合（core.py:181-188；合并算法在 `swarm/util.py:21-28`，tool_calls 分片按 index 归位，承接方是 core.py:161-167 的 `defaultdict` 工具调用累加器）。聚合出的 message 再手工重建成 `ChatCompletionMessageToolCall` 对象（core.py:205-212）以便**复用同一个 `handle_tool_calls`**——流式/非流式共享工具执行与 handoff 语义。结束时 yield 一个带完整 `Response` 的收尾块（core.py:223-229），消费端 `process_and_print_streaming_response`（`swarm/repl/repl.py:6`）从同一数据流里取哨兵打分隔、取 sender 打 agent 名、最后抽 `chunk["response"]` 返还给 repl 主循环。`run(stream=True)` 返回的就是这个生成器（core.py:242-251）。

## 五、示例族地图：从 13 行入门到双引擎沙盒

| 示例族 | 定位 | 关键文件与锚点 |
|---|---|---|
| basic | **入门五连**，框架面最小集 | `bare_minimum.py:5-13`（Agent 定义+run 十行跑通）；`agent_handoff.py:16-21`（handoff 原语）；`context_variables.py:6-15`（ctx 注入）；`function_calling.py`；`simple_loop_no_helpers.py:19-27`（无 repl 裸 while 循环——看清 repl 替你做了什么） |
| airline | **全流程样板**：三层分诊树 | `examples/airline/configs/agents.py:43-47`（triage）→ `:49-57`（flight_modification，注意 `:56` 显式 `parallel_tool_calls=False` 防止连环误转）→ `:59-92`（cancel/change/lost_baggage 三个叶子 agent）；工具全是 mock（`examples/airline/configs/tools.py:1-28`）；`examples/airline/main.py:4-17` 预置 customer_context/flight_context 两个 ctx 变量；评测线 `examples/airline/evals/function_evals.py:3` star import 起跑 |
| support_bot | **RAG 线**：Qdrant 帮助中心检索 | `main.py` 双 agent（user_interface 持 transfer，help_center 持 query_docs/send_email/submit_ticket）；`prep_data.py` 全量文章 embed 后 upsert；`examples/support_bot/docker-compose.yaml:7` 端口有雷（见第八节） |
| customer_service_streaming | **引擎沙盒**：不复用框架的第二实现 | `examples/customer_service_streaming/src/swarm/swarm.py:11` 自立 Swarm 门面（`deploy` at `:18`、`load_tasks` at `:34`）；`src/swarm/engines/local_engine.py:14` LocalEngine 是真正干活的调度器（`:353` deploy 入口）；tools/assistants 全部 JSON 配置化（`configs/` 下 `tools/*/tool.json` 与 `assistants/*/assistant.json`）；`configs/general.py:18` `engine_name='local'` 默认本地引擎，另有 'assistants' 引擎走 Assistants API |
| triage_agent | 分诊 + **LLM 判分评测** | `agents.py:44` triage_agent.functions 事后赋值（因 transfer 目标先于定义）；`evals_util.py:6` 用 instructor 约束 gpt-4o 返回 BoolEvalResult |
| weather_agent | 最小工具调用 + evals | `agents.py:5-7` get_weather 返回 `json.dumps(...)`（工具返回值惯例：字符串化结构） |
| personal_shopper | SQLite 购物域（**带断链**） | `database.py` 懒初始化全局连接；`main.py:6` 断链 import（第八节） |
| customer_service / _lite | **只剩 logs/** 的幽灵目录 | 两目录均无 .py 源码，仅存 2024-04 的 session JSON 日志——上游没把源码随仓发布，日志是历史运行痕迹 |

**推荐阅读序**：basic（30 分钟看懂 run 循环）→ airline（handoff 编排范式）→ support_bot（RAG 工具化）→ customer_service_streaming（对照"产线化改造会长什么样"）。

## 六、测试体系：mock_client 假客户端，零 API 依赖

- **核心思路**：`tests/mock_client.py:44-64` 的 `MockOpenAIClient` 用 MagicMock 组装出 `chat.completions.create` 接口面——`set_response` 固定应答（mock_client.py:49-54）、`set_sequential_responses` 按序吐应答（mock_client.py:56-61，靠 `side_effect` 实现"第一轮发 tool_call、第二轮收尾"的两幕剧本）。应答体则由 `create_mock_response`（mock_client.py:8-41）用 **真实的 openai SDK 类型**（ChatCompletion/Choice/ChatCompletionMessage）拼装——mock 的是网络层而非数据层，`core.py` 里 `message.model_dump_json()`、`completion.choices[0].message` 等真实路径全程被走到。
- **test_core.py 四测**：简单应答（test_core.py:19）、工具真调用（:31，Mock 断言 `get_weather_mock.assert_called_once_with`）、`execute_tools=False` 只透传（:70）、handoff 切换（:118）。加上 `tests/test_util.py:1` 起的 function_to_json schema 断言（无 docstring→description 空串、带类型/默认值形参→required 差异），整个测试床不花一分钱 API 费。
- **坑**：mock_client.py:67-96 是**模块级演示代码**——import 即执行 `client.chat.completions.create()` 两次并 print（mock_client.py:87-96），且注释宣称输出 `role='agent'`，实际构造的是 `assistant`（mock_client.py:9 的默认值）。跑 pytest 时每个 import 该模块的测试都会看见这两行演示输出，属已知噪声（详见第八节）。

## 七、新人上手路径（tour 9 步，图谱 tour 顺序）

1. **README.md:5-6** —— 先读"已被取代"横幅与 FAQ，校准预期：这是教材不是产线。
2. **swarm/types.py:11-41** —— 41 行读完三个模型。重点：`Agent` 六字段（name/model/instructions/functions/tool_choice/parallel_tool_calls，types.py:14-20），**没有 description 字段**；`AgentFunction` 别名（types.py:11）声明了"工具可返回 str/Agent/dict"的三态契约。
3. **swarm/core.py:231-292** —— 精读 `run()`：第三节六步对照走一遍，随后用 `examples/basic/bare_minimum.py` 实跑（需 `OPENAI_API_KEY`）。
4. **swarm/core.py:71-137** —— handoff 三态与 ctx 注入；配 `examples/basic/agent_handoff.py:16` 与 `context_variables.py:11` 两把钥匙。
5. **swarm/util.py:31-87** —— function_to_json 的签名→schema 规则与局限；对照 `tests/test_util.py` 的断言学预期输出。
6. **swarm/repl/repl.py:60-87** —— run_demo_loop：input → run → extend → 换 agent 的四拍循环；`swarm/repl/__init__.py:1` 单行转出口。
7. **examples/airline/** —— 分诊树编排 + `evals/eval_utils.py:8` 的 `run_function_evals`（`max_turns=1` 单轮判分设计，eval_utils.py:27-29）。
8. **examples/support_bot/ 与 examples/customer_service_streaming/** —— RAG 工具化；再进 streaming 的 `src/swarm/swarm.py:11` 与 `engines/local_engine.py:14`，体会"同一思想的第二种工程化"。
9. **tests/** —— 收尾跑 `pytest tests/`（零 API 依赖），四绿即出师；有兴趣再读 `test_runs/test_20240402-113647.json` 留档的一次运行轨迹。

## 八、常见坑与勘误（全部源码核实）

1. **streaming 评测判分器恒 False（缺括号）**：`examples/customer_service_streaming/src/evals/eval_function.py:61` 写的是 `if n.lower == ground_truth.lower():`——`n.lower` 是 bound method 引用而非调用结果，方法对象永不等字符串，`name` 判分器实际恒返回 False。正确写法 `n.lower()`。同文件 `:46` 还钉着退役模型 `gpt-4-turbo-preview`。
2. **personal_shopper 断链 import，运行必 ImportError**：`examples/personal_shopper/main.py:6` `from swarm.agents import create_triage_agent`——`swarm/` 包内**不存在 agents 模块**（只有 core/types/util/repl）。该示例从未在本仓状态下可运行。另：main.py:97 与 :106 给 Agent 传 `description=` 参数，但 `swarm/types.py:14-20` 的 Agent 模型没有该字段（pydantic 默认忽略未知字段）——两段精心写的职责描述**静默丢弃，从未进入模型**。
3. **双 Swarm 撞名（读码第一歧义）**：`swarm/core.py:26` 的 Swarm 是对话循环；`examples/customer_service_streaming/src/swarm/swarm.py:11` 的 Swarm 是任务调度门面（deploy/load_tasks/add_task，引擎选择在 `:24-32`）。两者零继承零复用。查"Swarm 类"务必先分清在哪条命名空间。
4. **setup.cfg 死依赖**：`setup.cfg:14-21` install_requires 列了 numpy/requests/tqdm——全仓 `grep import` 三者**零引用**（pip 装了白装）；instructor 仅 triage_agent 评测用（`examples/triage_agent/evals_util.py:2`）却也进了运行时依赖。
5. **support_bot Qdrant 端口三重错位**：`examples/support_bot/docker-compose.yaml:7` 映射 `"6335:6335"`——Qdrant 容器真实监听 6333(HTTP)/6334(gRPC)，容器侧 6335 无人监听；宿主侧 6335 因此空转；而客户端 `examples/support_bot/customer_service.py:11` `QdrantClient(host="localhost")` 连的是默认 6333——三个数字互相都不接通，照 README 走 `docker compose up` + `python main.py` 必连接失败。对照组：同仓 streaming 示例的 `examples/customer_service_streaming/docker-compose.yaml:7-8` 就是正确的 6333/6334。另注 customer_service.py:20 上游自己留了 `# TODO: Make this work`。
6. **mock_client 模块级副作用 + role 注释失实**：`tests/mock_client.py:68` 在**模块导入时**就实例化 client 并在 :87-96 直接调用两次 create + print 演示输出；注释宣称输出 `role='agent'`（mock_client.py:90/96），实际构造的 role 是 `assistant`（:9 默认值）。
7. **eval_utils 死代码**：`examples/airline/evals/eval_utils.py:93` 已 `return overall_accuracy`，`:95` 紧跟第二条同名 return，永不可达；`extract_response_info`（:98-106）遇 tool 消息即 break——多工具并发时只记第一个工具名（判分口径偏保守）。
8. **幽灵示例目录**：`examples/customer_service/` 与 `examples/customer_service_lite/` 无任何源码，仅剩 2024-04 的 session 日志 JSON——别按目录名找代码。
9. **行为类小坑**：未标注类型的工具形参一律映射为 `"string"`（`swarm/util.py:63`）；模型幻觉调用不存在的工具不报错，只回一条错误 tool 消息让模型自纠（`swarm/core.py:103-113`）；`run()` 的 `max_turns: int = float("inf")`（core.py:239）类型标注与默认值不符（无害但别学）；airline 分诊中间层显式 `parallel_tool_calls=False`（`examples/airline/configs/agents.py:56`）是防多工具并发误转的示范写法。

---

### 一段话总结

Swarm 把"多 agent 系统"压缩成了一个 while 循环 + 一个返回值约定：**工具返回 Agent 即移交、返回 Result 即三合一载荷、返回字符串即普通工具结果**；context_variables 靠 co_varnames 反射隐式注入；一切状态归调用方。读懂 `swarm/core.py` 这 292 行，Agents SDK 的 handoff/上下文/guardrails 只是它的工业化加壳。
