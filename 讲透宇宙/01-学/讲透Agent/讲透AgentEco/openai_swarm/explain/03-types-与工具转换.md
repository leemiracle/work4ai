# 03 · types.py 数据模型与 util.py 工具转换——41+88 行的契约层

## 角色定位

`swarm/types.py`（41 行）定义三个 pydantic 模型加一个类型别名，是全框架的数据契约；`swarm/util.py`（88 行）提供三件工具：`function_to_json`（Python 函数签名 → OpenAI tool schema）、`merge_chunk`（流式增量合并）、`debug_print`（带时间戳的调试打印）。两者合起来构成"函数即工具"魔法的静态侧——运行时侧（隐藏注入、执行）在 core.py，但模型能看到什么、函数怎么被描述，全由这一层决定。它也是框架与 openai SDK 的接壤地带：types.py 顶部直接从 `openai.types.chat` 转手三个符号（`swarm/types.py:1-5`：`ChatCompletionMessage`、`ChatCompletionMessageToolCall`、`Function`），core.py 自己不 import openai 的类型模块而是走 `.types`（`swarm/core.py:13-21`）。

## 内部结构

**Agent 模型**（`swarm/types.py:14-20`）六字段全带默认：`name="Agent"`、`model="gpt-4o"`、`instructions="You are a helpful agent."`（str 或 callable）、`functions=[]`、`tool_choice=None`、`parallel_tool_calls=True`——一行 `Agent()` 就能跑。**Response**（`swarm/types.py:23-26`）是 run() 的返回信封：增量 messages + 最终 agent + 合并后的 context_variables。**Result**（`swarm/types.py:29-41`）是工具返回值信封，自带 docstring 说明三字段。**AgentFunction 别名**（`swarm/types.py:11`）声明 `Callable[[], Union[str, "Agent", dict]]`。包门面 `swarm/__init__.py:1-4` 只出口 `Swarm/Agent/Response`——**Result 不在公共 API 里**，用户必须 `from swarm.types import Result` 才能构造它。

**function_to_json**（`swarm/util.py:31-87`）四步：`type_map` 把六种内置类型映射到 JSON Schema 类型名、`type(None)` 映射 "null"（`swarm/util.py:43-51`）；`inspect.signature` 取签名，取不到就抛包装过的 ValueError（`swarm/util.py:53-58`）；逐参数查类型，`type_map.get(param.annotation, "string")` 未知注解一律回退 string（`swarm/util.py:63`）；`required` 由 `param.default == inspect._empty` 推断——无默认值即必填（`swarm/util.py:70-74`）。最终 schema 的 description 直接取 `func.__doc__ or ""`（`swarm/util.py:80`）。**merge_chunk**（`swarm/util.py:21-28`）先 pop 掉 role，`merge_fields`（`swarm/util.py:13-18`）对字符串 `+=` 拼接、对 dict 递归——流式 arguments 分片靠它累积，配合 core.py 的 defaultdict 模板（`swarm/core.py:161-167`）按 index 归位每个 tool_call。

## 外部连接

消费关系三向：core.py 引 `function_to_json` 生成工具表并隐藏 ctx 参数（`swarm/core.py:50-56`）、引 `merge_chunk` 累积流式消息（`swarm/core.py:188`）；repl.py 消费 Response 的 messages/agent 续跑（`swarm/repl/repl.py:86-87`）；测试床 `tests/mock_client.py:2` 从 `swarm.types` import 那三个 openai 符号构造假响应——re-export 的真实受益者，mock 因此能产出与真 SDK 同型的对象。行为契约由 `tests/test_util.py:4-23`（无注解参数默认 string、无默认值全 required）与 `tests/test_util.py:26-50`（类型注解映射、docstring 变 description、带默认值参数不进 required）双测试钉死。安装边界在 `setup.cfg:14-20`：install_requires 列了 numpy/requests/tqdm/pre-commit 等，而框架本体实际只 import openai 与标准库——运行时死依赖，教育仓未做依赖洁癖。

## 数据流

正向（函数→模型）：`agent.functions` 里的函数对象经 `function_to_json` 变 schema dict（`swarm/util.py:76-87`），core.py 剥掉 ctx 参数后塞进 `create_params["tools"]`（`swarm/core.py:58-67`）。反向（模型→函数）：模型返回 tool_calls，`json.loads(tool_call.function.arguments)` 得参数 dict（`swarm/core.py:114`），`function_map[name](**args)` 直接展开调用（`swarm/core.py:122`）——**schema 与调用之间没有校验层**：模型若漏给必填参数，TypeError 在你的函数体外面爆炸；若多给参数同样 TypeError。双向都是裸奔，这是教学框架与生产框架（Agents SDK 有运行时校验）的分水岭。类型侧还有个愿望与现实的落差：`Callable[[], ...]` 声明零参（`swarm/types.py:11`），实际工具会收到模型给的任意参数、instructions callable 会收到 context_variables（`swarm/core.py:43`）——pydantic 不校验 Callable 签名，别名纯属文档。

## 设计决策

1. **未知注解静默回退 string**（`swarm/util.py:63`）：好处是裸函数（无注解）开箱即用；代价是拼错注解（`Optional[str]` 这类）不报错、被当 string，模型收到失真 schema。而 `swarm/util.py:62-67` 那圈 `try/except KeyError` 是死分支——`.get` 带默认值永远不会抛 KeyError，异常包装代码从未生效。
2. **schema 极简到只有 type**：参数级只有 `{"type": ...}`（`swarm/util.py:68`），无 per-param description、无 enum、无嵌套 object——工具描述全靠函数 docstring 一根管道（`swarm/util.py:80`）。教学取舍：一行描述换十行 schema。
3. **openai 三符号 re-export 进 types.py**（`swarm/types.py:1-5`）：统一 import 面，tests/mock 不必感知 openai 内部路径；副作用是 `swarm.types` 成为"自有模型 + SDK 类型"的混居模块。
4. **pydantic 默认深拷贝救了可变默认值**：`functions: List[AgentFunction] = []`（`swarm/types.py:18`）若在普通 Python 类里是经典共享坑，pydantic v2 逐实例拷贝默认值，`examples/basic/agent_handoff.py:21` 的构造后 append 才安全。
5. **extra 字段静默忽略的暗雷**：pydantic v2 默认 `extra="ignore"`（本机 2.13.4 实测）——`examples/personal_shopper/main.py:97` 给 Agent 传 `description=` 不报错但整段提示词被丢弃，agent 以默认 instructions 裸奔。类型层不挡拼写/代差错误，是个人实践中最易踩的静默失败。

## 新人提示

写工具函数的最佳实践就藏在 test_util 里：**每个参数都加类型注解、认真写 docstring**——它们分别是 schema 的 type 与 description 的唯一来源。两件立刻要改的直觉：① 别期望 `Optional[int]` 这类复杂注解被理解，回退 string；② `bool` 在 type_map 里有独立映射（`swarm/util.py:47`），bool 是 int 子类但 dict 精确哈希不冲突，可放心用。调 schema 最快的办法是手工调 `function_to_json(your_func)` 打印。要用 Result 时记住它不在包出口（`swarm/__init__.py:4`）；而流式调试时 `debug_print` 的灰色时间戳输出（`swarm/util.py:10`）能帮你区分"模型没返回"与"返回了但 merge 丢了"。
