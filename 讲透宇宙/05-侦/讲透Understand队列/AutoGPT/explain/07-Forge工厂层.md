# 07 · Forge 工厂层：组件化 agent SDK 的完整标本

## 一、角色定位：classic 一代的"引擎舱"

Forge（图谱 L15，172 节点 / 163 个 file 节点，`classic/forge/forge/`）是官方对一代 AutoGPT 的 **SDK 化重构**：把自主循环 agent 拆成框架件——agent 基类、组件系统、Agent Protocol 服务化壳、多厂商 LLM 封装、文件存储抽象。它在 monorepo 里属于单一 poetry 工程 `autogpt-classic` v0.5.0（`classic/pyproject.toml:2-3`），包映射 `{ include = "forge", from = "forge" }` + `{ include = "autogpt", from = "original_autogpt" }`（`classic/pyproject.toml:21-23`）——forge 与 original_autogpt 是**一个包的两个发行单元**，图谱实测 191 条 original→forge imports 边即此映射的投影（12 篇详述）。目录另含 `agent_protocol/`（db.py 546 行、api_router.py 211 行）、`command/`、`file_storage/` 四后端、`speech/` 5 种 TTS 等，入口 `app.py`（21 行）+`__main__.py`（62 行）。

## 二、内部结构：元类驱动的组件流水线

**组件三层基类**（`forge/agent/components.py`）：`AgentComponent(ABC)`（`:19`）持 `_run_after` 依赖表（`:25`）与可为惰性 callable 的 `_enabled`（`:26`）；`ConfigurableComponent`（`:56`）经 `__init_subclass__` 强制声明 `config_class`（`:74-81`），config setter 首设时从环境变量深度合并（`:90-98`）；错误塔 `ComponentEndpointError → EndpointPipelineError → ComponentSystemError`（`:101-123`）对应单组件/单管道/跨管道三级失败。

**BaseAgent 是装配与执行核心**（`forge/agent/base.py`，394 行）：

- **AgentMeta 元类**（`:113-120`）：实例化后自动 `_collect_components()`——反射扫 `dir(self)` 收集组件属性（`:324-331`）再按 `_run_after` DFS 拓扑排序（`:343-373`）。开发者只写 `self.todo = TodoComponent()`，注册排序全自动。
- **run_pipeline 双层重试**（`:208-294`）：`ComponentEndpointError` 原地重试同组件、`EndpointPipelineError` 回滚参数整管重启（`:274-291`），上限 3 次；参数经 `_selective_copy` 按类型拷贝（`:375-394`），组件改写只向后传、失败即回滚。注意重试耗尽后**静默返回**已收集结果（无 re-raise）——持续报错只留 trace。
- **fast/smart 双模型**：默认 GPT3_16k/GPT4（`base.py:61-62`）、`big_brain=True`（`:67`）、`cycle_budget=1` 每步要人批（`:73-80`）；`llm` property 按 `big_brain` 选模型（`:156-161`）。

**ForgeAgent 是留白的参考实现**（`forge/agent/forge_agent.py:52`，`class ForgeAgent(ProtocolAgent, BaseAgent)`）：组装 9 组件（`:88-99`）；`propose_action` 直接返回硬编码提案 `finish(reason="Unimplemented logic")`（`:184-192`）——`git show HEAD:` 同位置一字不差，官方定位即模板（注释明写 THIS NEEDS TO BE REPLACED WITH YOUR LLM CALL），真 LLM 循环在 original 的 `Agent.complete_and_parse`（08 篇）。`execute` 反向遍历命令表令后注册者优先（`reversed`，`:217`）。

**三个明星组件**：

1. **WatchdogComponent**（`components/watchdog/watchdog.py:17`，AfterParse 协议）：检测"没给命令"（`:49-50`）与"与上一 cycle 同名同参重复"（`:51-55`，比对 `event_history.episodes[cursor-1]`）；触发即 `event_history.rewind()` 回卷半截 episode（`:59`；rewind 定义 `components/action_history/model.py:122-137`，弹"有 action 无 result"的当前 episode）再 `raise ComponentSystemError` 重启管道（`:63`）。**勘误（上游真 bug）**：`watchdog.py:60` 写 `self.big_brain = True`——设的是组件属性而非 `self.config.big_brain`，全仓零读者；`BaseAgent.llm` 读的是 config（`base.py:158-161`），docstring 宣称的"切 SMART_LLM 重想"实际从不发生（HEAD 同错，非本地 WIP）。
2. **TodoComponent**（`components/todo/todo.py:107`，853 行）：层级 todo 树（`sub_items` 递归，`:65-82`），9 个命令（`:297-308`）含 LLM 分解 `todo_decompose`——smart 模型拆 3-7 子步骤（`:363-371`）、剥 Markdown fence（`:427-430`）。ForgeAgent 不传 provider（`forge_agent.py:91`）故 decompose 必报 "LLM provider not configured"（`todo.py:373-377`）；original 的 Agent 才注入（`agent.py:204-207`）。
3. **SafeEvaluator**（`components/math_utils/math_utils.py:24-128`）：白名单 AST 求值器——9 运算符（`:28-38`）、15 函数（`:41-58`）、3 常量 pi/e/inf（`:61-65`），`generic_visit` 对白名单外节点一律抛错（`:70-74`）——给 LLM 算术的安全边界范本。

## 三、外部连接：providers 四厂牌与 Agent Protocol

**四层 provider 结构**：`schema.py` 定 `ModelProviderName` 四厂牌（`:54-58`）与三基类（`:282/:404/:364`）；`_openai_base.py` 供兼容栈——`_BaseOpenAIProvider`（`:58`）惰性起 `AsyncOpenAI`（`:82-87`）、tenacity 只重试连接错与 ≥5xx（`:104-115`），上承 Chat（`:121`）/Embedding（`:513`）两个中间基类。

**OpenAIProvider 双基类活标本**（`openai.py:674-677`）：同时继承 Chat+Embedding 两个基类，三表 `MODELS/CHAT_MODELS/EMBEDDING_MODELS`（`:678-680`）。`OpenAIModelName` 枚举 AST 实测 **88 成员**（`:62-166`，GPT-4.1 百万上下文 `:106-115`、O 系 `:117-136`、GPT-5 至 5.4 全系 `:138-166`）；azure 凭据切换 `AsyncAzureOpenAI`（`:702-709`）；tokenizer 对新模型按前缀回退 o200k/cl100k（`:717-737`）；`count_message_tokens` 保留官方口径——gpt-3.5 每消息 4/name −1，gpt-4+ 每消息 3/name +1（`:747-761`）。

**MultiProvider 总路由**（`multi.py:39`）：`ModelName` 四枚举联合（`:28`）、`CHAT_MODELS` 合并四厂字典（`:31-36`）；按模型元数据 `provider_name` 分流（`:119-121`），子 provider 惰性实例化并共享 budget（`:136-175`，`:173` 手动回填 `_budget` 因 Pydantic 不保对象绑定）；`retries_per_request=7`（`:46`）。对照：`AnthropicProvider` 直承 `BaseChatModelProvider`（`anthropic.py:234`，16 个 Claude 成员 `:46-72`，最新 claude-4-6）；`GroqProvider` 挂 OpenAI 兼容栈（`groq.py:76`）但仅剩 2 个 2024 化石模型（`:24-26`）；llamafile 1 模型（`llamafile/llamafile.py:34`）。

**服务化壳**：`forge/app.py`（21 行）模块顶层装配 `AgentDB` + local storage + ForgeAgent + `get_agent_app()`（`app.py:12-21`）；`forge/__main__.py` uvicorn 起 `forge.app:app`，热重载只盯 `forge/**/*.py` 与 `.env`（`__main__.py:48-61`）。

## 四、数据流：一次 execute_step 的旅程

`ForgeAgent.execute_step`（`forge_agent.py:118-146`）是主干：`db.create_step` 落库 → `propose_action` 四步收集（directives 三段 `:159-166` → commands `:169` → messages `:172`）拼 `ChatPrompt`（消息 + 函数表 `:175-177`）→ `execute` 反查命令并 await（`:215-228`）→ `AfterExecute` 管道（`:236`）→ 写回 step.output。组件横切全程：SystemComponent 供 `finish` 命令（`components/system/system.py:96`），ActionHistory 记 episode 序列供 watchdog 溯源，Todo 经 MessageProvider 注入清单（`todo.py:175`）。L15 与 L16 在此汇合——original 的 Agent 复用同一套管线，只是补全了 LLM 调用。

## 五、设计决策与批判

**组件系统优于继承堆叠**：能力=可排序协议组合，比平台 Block"单类全揽"（04 篇）细粒度；代价是执行模型复杂化——watchdog"重想"意图与 run_pipeline 实际行为的错位即明证。**fast/smart + big_brain**是"分级思考"思潮化石，与平台 credits 计费（06 篇）是两种成本观。**OpenAI 兼容策略**（Groq/llamafile 挂兼容基类）预示 OpenAI API 事实标准化的走向。批判：88 枚举成员别名与钉死混杂、Groq 死模型、speech 5 后端无人清——classic 整体博物馆保鲜，演进停在 2025 年中。

## 六、新人提示

- 先读懂 `agent/base.py` 的 `run_pipeline`（`:208-294`）与 `AgentMeta`（`:113-120`），否则一切组件行为都是黑盒。
- 别把 ForgeAgent 当能跑的产品：`propose_action` 硬编码 finish（`forge_agent.py:184-192`）。
- 复用 watchdog 前先修 `watchdog.py:60` 笔误（应为 `self.config.big_brain`），并知晓重试耗尽静默吞错。
- 自定义命令用 `@command` 装饰器（`command/decorator.py:15-59`，names/description/JSONSchema parameters）；测试入口 `classic/pyproject.toml:189` 的 testpaths。
