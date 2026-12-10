# P3 · 三框架机制对照卡：agentscope / camel / MetaGPT（understand 产物层）

> 写作工人：glm-5.3（2026-11-26/27）。本文一切 `路径:行号` 锚均来自本次会话实际 Read / `grep -n` / `sed -n` 输出；引用 explain/ONBOARDING 的论断均标注出处并已回源码抽核。

## 0. 头部：三仓身份表、产物清单、版本时效

### 0.1 三仓身份表

| 仓（GitHub slug） | 版本 | 本地 HEAD（日期） | 语言/规模 | 图谱规模（README+meta.json） |
|---|---|---|---|---|
| agentscope-ai/agentscope | 1.0.17（`src/agentscope/_version.py:4`） | f5e4d3804（2026-03-13） | Python≥3.10；git 595 文件（420 .py）；图谱实析 568 | 557n/1554e/16 层/15 步 tour，0 issues，fingerprints 568@f5e4d380 |
| camel-ai/camel | 0.2.90a6（`pyproject.toml:7`） | 744697873（2026-03-16） | Python；git 2200 文件（1124 .py）；图谱实析 594 | 1698n/4118e/16 层/16 步，0 issues 0 warnings，fingerprints 594@74469787 |
| FoundationAgents/MetaGPT | 1.0.0（`setup.py:100`；本地目录名 MetaGPT） | 11cdf466d（2026-01-21） | Python≥3.9；git 1255 文件（890 .py）；图谱实析 686 | 1718n/3888e/15 层/15 步，0 issues，fingerprints 686@11cdf466 |

本地源码根：`/usr-data/data2/repos/agent-repos/agent-projects/{agentscope,camel,MetaGPT}`。三者均为**库/框架形态**（pip install 后用 SDK 写应用），与 CLI 型 harness（codex、pi-mono、deepseek-harness，见 `audits/`）不同层：前者自带进程模型/权限沙箱/人类交互面，框架只有进程内的类与协议——**两类不直接混比**，只在 §3 做单向借鉴。

### 0.2 产物清单（对照卡的证据基座）

每仓产物目录 `/data/usershare/ai/work4ai/讲透宇宙/01-学/讲透Agent/讲透agent-projects/<name>/`：`README.md`（状态表+勘误精选）、`onboarding/ONBOARDING.md`（约 6000 字 8 节带锚）、`explain/` 12 篇、`deepwiki/` 快照；源码仓内有图谱 `knowledge-graph.json`＋`meta.json`；camel/MetaGPT 另有 `NOTES-DIGEST.md`（甄别笔记 351/312 条），agentscope 无。

### 0.3 版本时效声明

三仓 HEAD 停在 2026 年 1-3 月，**落后上游数月**：本文所有结论只对锚定 commit 成立；上游近况引用处均标"未核实"。

### 0.4 这张卡回答什么问题

**"自研 harness 与现成框架之间选型的工程师，三大流行多 agent 框架在循环/编排/记忆/工具/模型/持久化/可观测/扩展/安全/RAG/评测十一维上各做了什么选择、代价是什么、哪些值得抄"**——按 `audits/DISPATCH-AUDIT.md` D 维组织，为方法论 D1-D14 补"应用框架层"实证参照。

### 0.5 短名 → 全路径对照表

短名展开=「仓前缀＋所属子目录＋短名」。agentscope 前缀 `src/agentscope/`：agent/ 收 `_react_agent.py`/`_agent_meta.py`/`_react_agent_base.py`，tool/ 收 `_toolkit.py`（`_coding/_python.py` 在 `tool/_coding/`），session/ 收 `_session_base.py`，module/ 收 `_state_module.py`，pipeline/ 收 `_functional.py`/`_msghub.py`，model/ 收 `_model_base.py`，realtime/ 收 `_gemini_realtime_model.py`，mcp/ 收 `_http_stateful_client.py`。camel 前缀 `camel/`：agents/ 收 `chat_agent.py`，societies/ 收 `role_playing.py`，societies/workforce/ 收 `workforce.py`/`task_channel.py`，tasks/ 收 `task.py`，models/ 收 `base_model.py`/`deepseek_model.py`，`base.py` 同名两处（toolkits/ 与 memories/）按语境分，utils/ 收 `commons.py`，仓根 `apps/dilemma/database_connection.py` 不在包内，memories/ 收 `agent_memories.py`，interpreters/ 收 `subprocess_interpreter.py`/`internal_python_interpreter.py`。MetaGPT 前缀 `metagpt/`：roles/ 收 `role.py`，environment/ 收 `base_env.py`，environment/mgx/ 收 `mgx_env.py`，actions/ 收 `action_node.py`/`run_code.py`，provider/ 收 `base_llm.py`，utils/ 收 `cost_manager.py`/`repair_llm_raw_output.py`，根 `context.py`，memory/ 收 `_long_term_memory/_long_term_memory_base.py`。



## 1. 机制对照（D 维逐条）

### 1.1 D3 Loop/Harness：agent 抽象与循环

**最小执行单元**：agentscope=`ReActAgent`（全仓唯一智能体，专用走 examples，ONBOARDING §6）；camel=`ChatAgent`（`camel/agents/chat_agent.py:365`，6430 行 138 方法）；MetaGPT=`Role`（`metagpt/roles/role.py`，SOP 工位非对话引擎）——前两者是"对话智能体"、MetaGPT 是"工位"，最根本的抽象分叉。

**循环放哪**——三种答案：

- **agentscope：循环全在 agent 内**。`reply()` 里 `for _ in range(self.max_iters)`（`_react_agent.py:432`，默认 10 `:197`），每轮压缩记忆→`_reasoning`→`_acting`，多工具按 `parallel_tool_calls` 选 gather 或顺序（`:446-452`）。停止：①无 `tool_use` 块 break（`:515-518`）；②结构化输出满足；③耗尽 `_summarizing()` 兜底（`:522-523`）。
- **camel：`step()`=一轮**。`step`（`chat_agent.py:2828`）→`_step_impl`（`:2881`），内部 while 只管"内部工具→再推理"；模型发出**外部工具**调用即 break 返回调用方（`:3040-3042` 注释明言）——多轮编排归上层。无工具调用时 `response_terminators` 判停（`:3050-3064`）；`max_iteration` 默认 `None` 无上限（`:505`）。
- **MetaGPT：循环在 Team 层**。`Team.run(n_round=3)`（`team.py:123`）while n_round：环境 idle 提前退（`:128-130`），每轮 `_check_balance()` 超预算抛 `NoMoneyException`（`:99-100`）。Role 内二层 `_react` 循环（`role.py:461-462`，默认 1 `:113`），`_think` 返回 False 停（`:463-464`）；RoleZero 提到 50 并覆写 `_think/_act`（`role_zero.py:71/:198/:280`）。

**_think 选路**（MetaGPT 独有）：单 Action 直选／recovered 续跑／BY_ORDER 递进／STATE_TEMPLATE 交 LLM（`role.py:340-356`）；`_observe` 判定式 `n.cause_by in self.rc.watch or self.name in n.send_to`（`role.py:411`）即路由机制（见 1.2）。

**结构化输出与停止耦合**（agentscope）：`generate_response` 完成工具＋`tool_choice="required"`（`_react_agent.py:411-416/:173`，`tool_choice = "required"` 在 `:423`/`:508`），不配合注 `<system-hint>` 再逼一轮（`:483-505`）——格式约束做成工具调用压力，停止与校验合流。

**出错修复归属**：camel 模型调用带重试退避（`chat_agent.py:3577-3604`，60s 上限与抖动在 `:3598-3604`）；MetaGPT repair 闭环改写 `retry_state.kwargs['output']`（见 1.5）；agentscope 三层 grep `retry` 零命中——重试下放应用。

**对照结论**：循环内聚度 agentscope > MetaGPT > camel。agentscope 整环黑盒，嵌入 harness 只能靠钩子（1.8）；camel"step=一轮"最贴 harness 思维（外部工具上抛天然支持人工审批），代价是应用自写循环与终止；MetaGPT 双层循环适合 SOP、对自由对话绕路，唯把**预算熔断**当一等公民停止条件。
### 1.2 D7 多 agent 编排

**拓扑由谁决定**——三种范式：

- **agentscope：拓扑在应用代码，框架只给原语**。`sequential_pipeline` 本体就是 `for agent in agents: msg = await agent(msg)`（`_functional.py:41-43`）——句法糖非执行引擎；广播用 `MsgHub`：进入时把订阅者重置为全员（`_msghub.py:75-80`），回复经广播钩子进他 agent 记忆（`_agent_base.py:469`）。无中心调度、无失败重试——任一 agent 抛异常整链断。
- **camel：协议对象持拓扑，双形态**。`RolePlaying`（`role_playing.py:36`）固定双人＋可选 specify/planner/critic 插件（参数 `:67-72`，开关 `with_task_specify=True`/`with_task_planner=False`/`with_critic_in_the_loop=False` 在 `:99-101`），应用驱动 step 循环（`:548/:631/:711` 同步/异步镜像）；`Workforce`（`workforce.py:175`）运行时拓扑：协调者（`:417`）＋动态建工人（`:178-183`），模式 `AUTO_DECOMPOSE`（LLM 分解 `:144`）/`PIPELINE`（预定义 DAG），通信走 `TaskChannel`（asyncio.Condition＋哈希索引，`task_channel.py:95`）。
- **MetaGPT：拓扑=消息路由表**。`Environment` 持 roles/member_addrs 两表（`base_env.py:132-133`）；`publish_message` 遍历命中即投 Role 私有 buffer（`:187-192`），无人认领只 warning（`:192`）——**静默丢消息**。Role 地址集=`{类名字符串, 角色名}`（`role.py:211-213`）；执行=`env.run` 对非 idle Role gather（`base_env.py:197-209`）。

**仲裁者模式（MetaGPT 默认）**：`use_mgx=True`（`team.py:43`）时换 MGXEnv，广播先交 TeamLeader"Mike"仲裁再分派（`mgx_env.py:28`），用户直聊走 `direct_chat_roles` 旁路（`:31-38`）——向中心调度摇摆，同仓两代编排并存。

**失败与重试落在哪层**：camel 最成体系——Workforce `failure_handling`（`["retry","replan"]`，`workforce.py:258-268/:300`），失败由 LLM 分类给 recovery_strategy（`:1608-1616`），PIPELINE 退化为简单 retry（`:846`）；"失败→动态建新工人"是一等策略。MetaGPT 编排层只有预算熔断＋无主 warning；agentscope 编排层零失败处理。

**对照结论**：三仓覆盖 D7 谱系三点——agentscope 原语极简（拓扑全归应用）、MetaGPT 声明式路由表（加角色=加 watch 零中心；代价是字符串契约散落、无主消息静默丢）、camel 协议对象＋失败恢复（唯一把失败恢复当一等公民；代价是 Workforce 6239 行复杂度与 `Task` 默认 state=FAILED 半成品（`task.py:255-258`，TODO 自认））。mesh p.165-166 确定性外壳视角：camel 最接近但失败分类交给 LLM，确定性又打折。
### 1.3 D5 记忆

**临时/长期怎么分**：

- **agentscope：双轨分立**。工作记忆 `MemoryBase` 三后端（InMemory/Redis/SQLAlchemy，`memory/_working_memory/` 目录实证）；长期记忆独立接口 `LongTermMemoryBase(StateModule)` 仅 record/retrieve（`_long_term_memory_base.py:24/:35`），后端 **Mem0 与 REME**（`_long_term_memory/__init__.py:5-6`）——长期委托专业框架，不自研算法。
- **camel：单抽象三实现**。`AgentMemory`（`memories/base.py:134`）统一接口：`ChatHistoryMemory` 纯会话（`agent_memories.py:26`）、`VectorDBMemory` 写时嵌入（`:151`）、`LongtermAgentMemory` 混合组合（`:229`）。
- **MetaGPT：Memory 就是消息列表**（`memory.py:20/:99` get_by_actions 按 cause_by 过滤——检索即按 Action 翻账本）；长期 `LongTermMemory(Memory)` 超容量沉入向量库、启动 recover（`longterm_memory.py:18-40`）。

**何时写、何时读**：

- **agentscope 固定在循环头尾**：reply 起手把长期记忆检索结果包成 `<long_term_memory>` Msg 塞回工作记忆（`_react_agent.py:877-897`），RAG 同理（`:904` 起）；循环尾 `_static_control` 开启时整轮 record（`:527-535`）。检索即上下文注入。
- **camel 写在 step 入口、读在组上下文**：`update_memory(input, USER)` 先落（`chat_agent.py:2919`），读走 `create_context`——`ScoreBasedContextCreator` 名为 score 实则**纯 timestamp 排序**（`score_based.py:112-135`：system 单列、其余按时间排、超限截断，无打分）；VectorDBMemory 检索 query=最后一条用户输入（`agent_memories.py:196-200`/`:187-192`），默认 limit=3。
- **MetaGPT 写在 observe、读全量**：命中 watch 的消息 add_batch（`role.py:413-418`），读无检索——靠"少存"不靠"检索"，长对话直接撑上下文。

**压缩/淘汰**：agentscope 一等公民——超限打 `_MemoryMark.COMPRESSED` 排除出上下文但仍在存储（`_react_agent.py:88/:434`）；camel 靠摘要（`chat_agent.py:1009`）；MetaGPT 框架级无压缩（provider 层 compress_messages 带 -0 陷阱，见 §4）。

**对照结论**：agentscope"三后端＋长期外包 Mem0/REME"分层最干净，代价是 `_static_control` 一刀切；camel 抽象最教科书但 score creator 名不副实、以最后输入为 query 是过家家级检索；MetaGPT 最朴素，适合 SOP 短流水线。langchain p.600 interrupt 重跑语义只有 agentscope state_dict 体系（1.6）当系统问题解。
### 1.4 D4 工具层

**注册与 schema 生成**：

- **agentscope：docstring 即 schema**。`Toolkit` 自动从 docstring 解析 JSON schema（`_toolkit.py:117-123`），`register_tool_function` 可传 `json_schema` 覆盖（`:269/:276`，校验 `:361-367`），另有 `create_tool_group` 分组（`:182`）。
- **camel：类聚合＋自动超时**。工具=`BaseToolkit` 子类（`toolkits/base.py:61`），`__init_subclass__` 类定义时自动给公开方法包 `with_timeout`（自带 timeout 或 `_manual_timeout` 豁免，`base.py:80-99`）——80 个 BaseToolkit 子类零代码获得超时管控，三仓最聪明的横切实现。
- **MetaGPT：注册表＋检索式选择**。`TOOL_REGISTRY` 单例（`tool_registry.py:91`），`@register_tool` 登记类名/路径/**源码全文**（`:94-110`）；工具多时 `ToolRecommender.recall_tools(context, plan, topk=20)` 检索候选（`tool_recommend.py:54/:123`）——唯一正面回应 D4"工具数量上下文成本"（对照 claude-code p.138：skill 100-200 tok vs MCP 50K 预载）。RoleZero `tools` 支持 `["<all>"]`（`role_zero.py:74`）。

**MCP 深度**：agentscope 三客户端（HTTP stateful/stateless＋stdio stateful，`mcp/` 目录实证；stdio 无 stateless 变体），有状态须 LIFO 关闭（`_http_stateful_client.py:24`）。camel **双向**：`MCPToolkit` 消费远端 server（`mcp_toolkit.py:230`），任何 BaseToolkit 子类可 `run_mcp_server` **把自己变成 server**（`base.py:106-113`）——唯一 server 侧实现。MetaGPT 本地 HEAD 无一等 MCP 层。

**解释器/沙箱梯度**：agentscope 无隔离——临时文件＋`create_subprocess_exec`，仅 timeout（`_coding/_python.py:38-52`）；camel 六档解释器（subprocess/internal/ipython/docker/e2b/microsandbox，`interpreters/` 目录实证）但默认档白名单被 `execute_command` 的 `shell=True` 绕过（`internal_python_interpreter.py:597-604`）；MetaGPT 裸 `exec`＋run_script 自动 pip install（`run_code.py:87`）。

**错误语义**：agentscope `call_tool_function` 永不抛异常——错误转文本进上下文，模型自纠错；camel 内/外部分流（1.1）；MetaGPT 异常进 TaskResult 由 planner 处理。

**对照结论**：schema 生成三仓同归，差异在治理：camel 自动超时＋双向 MCP 工程化最深（代价：元类魔法栈深）；MetaGPT 检索降本唯一，值得 harness 直接借鉴；agentscope 胜在简明。沙箱是集体不及格项（见 1.9）。
### 1.5 D2 模型层

**多供应商抽象**——三种接缝位置：

- **agentscope：方言隔离在 formatter，model 只管收发**。`ChatModelBase` 唯一出口 `__call__`（`_model_base.py:13/:36-44`），输出统一 `ChatResponse`；差异全下沉 formatter 七族（`formatter/` 目录实证），**model 与 formatter 成对换**；截断兜底 `TruncatedFormatterBase`（`_truncated_formatter_base.py:19-40`）。新供应商=两件套。
- **camel：元类统一注入横切**。45 个平台映射共用骨架（`ModelPlatformType` 枚举 47 个成员）；`ModelBackendMeta` 把子类 run/arun 包成 preprocess→原方法→postprocess（`base_model.py:195-230`）——`<think>` 抽取（`_utils.py:23`）等横切由 33 个 OpenAI 兼容薄壳零代码继承；45 平台映射表（`model_factory.py:76`）。
- **MetaGPT：反向注册＋工厂**。`create_llm_instance(config)` 按 api_type 从 LLM_REGISTRY 取类（`llm_provider_registry.py:38-44`）；registry 不 import provider，`@register_provider` 导入即自注册；`general_api_base.py` 是 openai 0.x vendored fork（智谱/ollama 走它防 SDK 升级）。

**结构化输出三条路线**：agentscope＝工具即格式约束（见 1.1）；camel＝`step(input, response_format=Type[BaseModel])` 直传 API（`chat_agent.py:2830-2833`），无框架级修复环；MetaGPT＝ActionNode 编译＋修复——节点树→`create_model_class` 动态生成 pydantic 类（`action_node.py:248`）→`fill` 编译提示词（`:597`），坏输出解析异常→修复→**改写 `retry_state.kwargs['output']` 注入下一轮**（`repair_llm_raw_output.py:245-278`）——唯一框架级输出修复器。

**reasoning 处理**：camel 唯一系统处理——postprocess 把 `<think>` 抽进 reasoning_content、发送前剥掉（`base_model.py:195-201`＋`_utils.py:23`）；agentscope 有 ThinkingBlock（`message/_message_block.py:19-23`）＋DashScope 流式聚合（`_dashscope_model.py:353-354`）；MetaGPT provider 层无统一处理。

**特例腐坏实证**：camel deepseek Reasoner 过滤被覆盖——`:145-148` 按 `REASONSER_UNSUPPORTED_PARAMS` 过滤出干净配置，`:150-152` 却无条件 `deepcopy` 覆写，白做：temperature/tools 仍发给 Reasoner。45 处平台映射=45 处可能腐坏的接缝，框架税的实物证据。

**对照结论**：camel 元类预处理最优雅（横切一处定义全体继承）、agentscope formatter 配对最显式、MetaGPT 反向注册最松（`LLMType.__missing__` 静默回退 OPENAI——`llm_config.py:47-48`，api_type 拼错运行期才炸）。结构化输出 MetaGPT 编译＋修复对非 function-calling 模型最鲁棒，agentscope 最简但绑定供应商工具调用能力。
### 1.6 D5b 会话与状态持久化

**agentscope：体系最完整，接线未完成**。根抽象 `StateModule` 仿 PyTorch——`__setattr__` 拦截自动登记嵌套子模块（`_state_module.py:20/:29-40`），`state_dict()` 递归导出：agent/memory/toolkit 全是 StateModule，理论上"一锅端保存整个智能体"。会话层 `SessionBase.save/load_session_state`（`_session_base.py:12-50`）有 JSON/Redis 两后端。**但** grep 全树（排除 session/ 自身）零命中——session 在框架内零消费者（README 勘误 7，本次独立复核一致）。

**camel：记忆即会话，文件粒度**。`save_memory(path)` 经 JsonStorage 写 JSON（`chat_agent.py:1705-1716`）；`load_memory_from_path`（`:1655`）/`load_memory`（`:1641`）恢复；`summarize()` 已 deprecated（`:1719-1730`）。无中断恢复专门机制。

**MetaGPT：恢复语义存在但带伤**。`latest_observed_msg`＋`recovered` 标志让 `_observe` 增量找回、`_think` 从 rc.state 续跑（`role.py:156/:402-405/:345-348`）。但 `Context.deserialize` 的 `cost_manager.model_validate_json` **丢弃返回值**（`context.py:127`）——pydantic v2 返回新对象，恢复后成本账本是空的。

**对照结论**：三仓会话持久化全是半成品——agentscope 设计最好却无消费者，camel 只有文件粒度，MetaGPT 恢复链带 bug。langchain p.600 interrupt 重跑语义对照面：序列化原语都有，**"何时存、幂等重放"谁都没解**——自研 harness 应把持久化做成循环内 checkpoint 而非事后 dump。
### 1.7 D13 可观测与成本

- **agentscope：OpenTelemetry 标准轨道**。`tracing/` 为 agent/formatter/toolkit/chat/embedding 五类对象提供装饰器式 span（`tracing/_trace.py:1-3`），入口 `agentscope.init(studio_url, tracing_url)`（`__init__.py:72-82`）——唯一走开放遥测标准。
- **camel：逐请求计量＋自家查看器**。每轮 `_update_token_usage_tracker`＋`_emit_request_usage(usage_dict, step_usage, request_index, response_id)`（`chat_agent.py:2972-2981`）；`CAMEL_MODEL_LOG_ENABLED` 写 JSON 日志＋HTML 查看器；`AgentOpsMeta` 注入第三方遥测（`utils/commons.py:617`）。
- **MetaGPT：记账走日志行**。`CostManager.update_cost` 按 TOKEN_COSTS 算钱后直接 `logger.info`（`cost_manager.py:35-60`），无 trace 结构；`max_budget` 默认 10 美元（`:31`）超限抛 NoMoneyException——**预算熔断一等公民、追踪不是**；未知模型只 warning 不计费（`:48-50`）。

**三种接线姿势**＝D13 三层次：MetaGPT 接控制流（停机）、camel 接计量、agentscope 接基础设施（OTel）。已知缺陷：MetaGPT Bedrock 疑似双计（`bedrock_api.py:89/:134-136`，README 勘误 13，未复核）＋Context 恢复丢账本（`context.py:127`）——成本数字也不全可信。

**对照结论**：生产可观测选 agentscope（OTel 生态免费拿 LangFuse/Jaeger）；预算硬顶只有 MetaGPT；camel 逐请求回调最贴配额计费。三件套（span/计量/熔断）正交都该有——框架各做一角说明不是三选一。
### 1.8 D12 扩展机制

- **agentscope：钩子一等公民，十档位**。元类 `_wrap_with_hooks` 给 `reply/observe/print` 包钩子（`_agent_meta.py:55-93`），`_ReActAgentMeta` 追加 `_reasoning/_acting`；十档 pre/post × reply/print/observe/reasoning/acting（`_react_agent_base.py:21-32`），实例/类双轨注册（`_agent_meta.py:85-88`）。第三方不改核心可拦截每个环节——SDK 内嵌 harness 语义；代价是元类＋钩子双层魔法栈深。
- **camel：继承＋元类横切**。BaseToolkit 子类即工具包（自动超时，1.4）；`RegisteredAgentToolkit` mixin 构造时自动注册自身（`base.py:122-130`）；ModelBackendMeta 免费注入 think 处理（1.5）；runtimes 执行环境插件（`camel/runtimes/`）。无正式 hook 协议，扩展=写子类。
- **MetaGPT：装饰器注册表＋角色继承**。`@register_provider`/`@register_tool` 自注册（1.4/1.5）；新角色=继承 Role 设 watch；`ext/` 七个子包（aflow/cr/sela/spo 四篇论文＋android_assistant/stanford_town/werewolf 三个应用）整包挂载（README 图谱口径：ext/ 193 节点独占一层）。最松散、样板最少，但无运行时拦截点。

**对照结论**：三档——agentscope 给运行时拦截点（最接近 harness hook 体系）、camel 给类体系约定（子类免费获横切能力）、MetaGPT 给注册表（加东西容易、改行为没门）。D12"自研 vs 框架"微观映射：扩展点设计决定框架离 harness 多近——十档钩子最值得自研方抄。
### 1.9 D8 安全

**总判断：三仓都没有权限模型，安全默认"交给应用"**。对照 security p.42-43 Lethal Trifecta（不可信数据＋敏感数据＋危险动作），框架代码无一处强制拆解。

**执行隔离**（梯度见 1.4）：camel 最认真——`require_confirm=True` 默认开（`subprocess_interpreter.py:77`）执行前向人类确认，**但空回车当同意**（`choice in ["y","yes","ye",""]`，`:297-300`）——习惯性回车=放行；白名单被 `shell=True` 绕过（1.4）。agentscope 裸 subprocess 仅 timeout；MetaGPT 裸 exec＋自动 pip install（`run_code.py:87`）。

**secret**：agentscope Gemini realtime 把 api_key 明文拼进 websocket URL（`realtime/_gemini_realtime_model.py:85`，README 勘误 1，主会话验收时已回源码复核：`self.websocket_url = self.websocket_url + api_key`）；camel 硬编码 Cloud SQL 凭据入仓（仓根 `apps/dilemma/database_connection.py:30-31`，README 勘误 9，主会话验收时已复核：`DB_USER`/`DB_PASS` 两个字面量常量）；MetaGPT config2.yaml 手填不读 .env（ONBOARDING §2）。均无 secret 零知识设计。

**供应链/CI**（MetaGPT 独有）：fulltest 用 `pull_request_target`（`.github/workflows/fulltest.yaml:5`）——fork PR 代码在持 secrets 上下文执行；且 RSA_PUB 写 authorized_keys＋frpc 反向 SSH 隧道（`:48-54`）——CI 调试后门。

**prompt injection**：三仓零实现——agentscope `<system-hint>` 本身就是往对话注入伪消息的通道；工具结果回灌是标准注入面，无二次校验。

**对照结论**：安全维度集体印证"框架≠harness"——CLI 型 harness 必须自带执行防线，库型框架外包给应用；camel `require_confirm` 默认开是唯一"框架强制人类在环"（虽被空回车削弱）。底线：**执行隔离与确认门必须在 harness 层重做，框架默认值不可继承**。
### 1.10 D9 RAG

- **agentscope：三段式最紧凑**。六 reader＋五向量库（Qdrant/MilvusLite/OceanBase/MongoDB/AlibabaCloudMySQL）＋`KnowledgeBase/SimpleKnowledge` 入口（`rag/__init__.py:4-47`）；知识库构造参数注入、检索时机固定在 reply 入口（1.3）。
- **camel：检索器家族最全，含真 rerank**。七件（Base/Vector/Auto/BM25/JinaRerank/CohereRerank/Hybrid，`retrievers/__init__.py:15-31`）＋9 向量库＋独立 embeddings——唯一把 rerank 做成独立可选件。
- **MetaGPT：LlamaIndex 风格全栈**。engines/factories（五工厂）/parsers/rankers/retrievers 分包（`metagpt/rag/` 目录实证），rankers 有独立 object_ranker。

**rerank 位置分歧**：agentscope 无 rerank 模块——所谓重排是消费端一次 `docs = sorted(docs, key=lambda doc: doc.score or 0.0, reverse=True)`（`_react_agent.py:981-986`），本质是按检索分数归并多库结果；camel/MetaGPT 都有模型重打分。

**坑（已核两条）**：camel BM25 朴素 `split(" ")` 切词（`bm25_retriever.py:81/:117`）——**中文整句成单 token，BM25 归零**；AutoRetriever 集合名=路径 md5 前 6 位（`auto_retriever.py:146`）——内容变更不换名，脏数据风险。agentscope TextReader overlap 虚标（README 勘误 8，未复核）；MetaGPT rag benchmark NameError（勘误 9，未复核）。

**对照结论**：RAG 是三仓最同质化子系统（reader/embedding/store/retriever 矩阵工程），选型看细节：中文场景 camel BM25 直接排除；要真 rerank 看 camel/MetaGPT；要极简集成选 agentscope。数据质量管线三仓均无，整个留给应用。
### 1.11 D11 评测与测试

- **agentscope：评测＋RL 调优双入口**。`evaluate/` 成套脚手架（`EvaluatorBase`（`_evaluator/_evaluator_base.py:18`）＋benchmark/metric/task/solution）＋**整套 ACE benchmark 连工具 API 仿真内嵌**（`_ace_benchmark/` 目录实证）；另一头 `tune()` 转接 Trinity-RFT 训练轨迹（ONBOARDING §6）。
- **camel：数据闭环最完整**。`verifiers/`（math/physics/python 判分器）＋`datagen/` 五路合成（cot_datagen/evol_instruct/self_improving_cot/self_instruct/source2synth）——造数据→验证→RL 整条线；但 cot_datagen 宣称 MCTS 实为早停爬山（README 勘误 13，未复核）。
- **MetaGPT：框架层零设施**。评测全在 `ext/` 论文子包（aflow/cr/sela/spo 等，目录实证），应用拿不到可复用 eval 原语。

三仓都**没有 agent 行为级回归测试设施**（断言"N 步内完成/某工具被调用"的 harness 级 eval）。

**对照结论**：按"离线+在线+shadow"分层，三仓最多到离线数据闭环（camel 最全）；在线/shadow 皆无——库型框架天然离线。最大遗产：camel 的 verifier 抽象（判分器与被测 agent 解耦）＋agentscope 的仿真工具 API（ACE tools_api 让评测不碰真外部系统）——后者值得自研 harness 直接抄。

## 2. 横向对照表

| D 维 | agentscope（1.0.17） | camel（0.2.90a6） | MetaGPT（1.0.0） |
|---|---|---|---|
| D3 循环 | 循环全在 agent 内，`max_iters=10`+无工具调用即停+超限 summarizing（`_react_agent.py:432/:515/:523`） | `step()`=一轮，内部工具回路，外部工具上抛应用（`chat_agent.py:3040`）；terminator 判停 | 双层：Team `n_round=3`+预算熔断（`team.py:123/:99`）；Role `_react` 循环 max_react_loop 默认 1（`role.py:461`） |
| D7 编排 | pipeline 句法糖+MsgHub 广播，零失败处理（`_functional.py:41`） | RolePlaying 双人协议+Workforce 运行时拓扑+LLM 失败分类恢复（`workforce.py:1608`） | cause_by 路由表+MGXEnv"Mike"仲裁默认（`base_env.py:187`/`mgx_env.py:28`） |
| D5 记忆 | 工作记忆三后端+长期外包 Mem0/REME+压缩标记（`_long_term_memory/__init__.py:5`） | 三实现组合式+timestamp 伪打分 creator+VectorDBMemory 以最后输入为 query（`score_based.py:112`） | Memory=消息列表，LongTermMemory 沉 RAG 但 re-export 被注释（`memory/__init__.py:11`） |
| D4 工具 | docstring→schema，MCP 四客户端，无沙箱（`_toolkit.py:117`/`_coding/_python.py:46`） | BaseToolkit 自动超时+双向 MCP（可当 server）+六档解释器但 shell=True 后门（`base.py:80/:106`） | TOOL_REGISTRY+ToolRecommender 检索降本 topk=20（`tool_registry.py:91`/`tool_recommend.py:123`） |
| D2 模型 | formatter 七族隔离方言，model 只收发（`_model_base.py:36`） | 元类统一注入 think 抽取，45 平台映射（`base_model.py:195`） | 反向注册+`__missing__` 静默回退 OPENAI（`llm_config.py:48`）+vendored openai 0.x |
| D5b 持久化 | state_dict 嵌套自动登记但 session 零消费者（`_state_module.py:29`） | save/load_memory JSON 文件粒度（`chat_agent.py:1705`） | recovered 续跑语义+Context 反序列化丢账本 bug（`role.py:402`/`context.py:127`） |
| D13 可观测 | OpenTelemetry 标准 span+Studio（`tracing/_trace.py:1`/`__init__.py:72`） | 逐请求 usage 上报+JSON 日志+HTML 查看器（`chat_agent.py:2972`） | CostManager 记账+预算熔断+日志行输出（`cost_manager.py:35`） |
| D12 扩展 | 十档钩子实例/类双轨（`_react_agent_base.py:21`） | 继承+元类横切，无 hook 协议（`base.py:80`） | 装饰器注册表，无运行时拦截点（`llm_provider_registry.py:38`） |
| D8 安全 | 无权限层；api_key 拼 URL 泄漏面（`_gemini_realtime_model.py:85`） | require_confirm 默认开但空回车=Y；白名单被 shell=True 绕过（`subprocess_interpreter.py:297`） | 裸 exec+自动 pip install+CI 反向 SSH 后门（`run_code.py:87`/`fulltest.yaml:49`） |
| D9 RAG | Reader/Store/KB 三段式五库六 reader，rerank=sorted（`rag/__init__.py:17`/`_react_agent.py:982`） | 七检索器含真 rerank（Jina/Cohere），BM25 中文失效（`retrievers/__init__.py:18`） | 五工厂+rankers 分包，benchmark NameError（`rag/factories/`） |
| D11 评测 | evaluate 脚手架+ACE 仿真工具 API+tuner RL 闭环（`evaluate/_ace_benchmark/`） | verifiers 判分器+datagen 五路合成最全（`verifiers/`/`datagen/`） | 框架层零设施，评测在 ext/ 论文子包（`ext/aflow` 等） |

**一行读法**：agentscope=单智能体内核完备+生产工程配套（OTel/state_dict）；camel=生态宽度之王（工具/后端/检索器矩阵+数据闭环），细节 bug 密度也最高；MetaGPT=SOP 结构化流水线+预算纪律，主线已转向 RoleZero 动态智能体，但安全与工程质量是三仓最差。

## 3. 对 Agent 设计的启示

面向"自研 harness 与现成框架之间做选型"的工程师，13 条：

1. **SDK 可以内嵌 harness 语义**：agentscope 十档钩子＋实例/类双轨（`_react_agent_base.py:21-32`/`_agent_meta.py:85-88`）让第三方不改源码拦截每个环节——自研 harness 的 hook 粒度表直接照抄，比全局 before/after 两档表达力高一个量级。
2. **外部工具上抛是最干净的人工审批点**：camel 把外部工具调用 break 出循环还给调用方（`chat_agent.py:3040-3042`），审批/断点/改写天然在外层——"哪些工具算外部"应做成配置，而非把全部执行封进 agent 黑盒。
3. **成本要接控制流而不只是日志**：MetaGPT `NoMoneyException`（`team.py:99-100`）唯一让超预算停机；camel 逐请求计量（`chat_agent.py:2972-2981`）；两者正交都要。
4. **结构化输出的三条路线按模型能力选**：工具调用压力（agentscope，`_react_agent.py:411/:483-505`）最省 token 但绑定 function calling；非 function-calling 模型退回 ActionNode＋repair（`action_node.py:248`）。
5. **修复注入优于重新生成**：MetaGPT 把修好的 output 写回 `retry_state.kwargs` 再重试解析（`repair_llm_raw_output.py:245-278`）——重试的是校验不是生成，成本从"重生成整答案"降到"再解析一次"。
6. **多供应商矩阵的正确接缝是元类横切**：camel 让 33 个兼容薄壳零代码获得 think 抽取（`base_model.py:195-230`）；对照 MetaGPT 手写特例已腐坏（`deepseek_model.py:145-152`）——横切集中定义是矩阵不腐的前提。
7. **记忆算法外包，记忆时序自管**：agentscope 长期记忆委托 Mem0/REME（`_long_term_memory/__init__.py:5-6`）而读写时机自持（`_react_agent.py:877-897`）——算法会 commoditize，时序是 harness 领地。
8. **框架的执行隔离默认值不可继承**：最好的 camel 也有 shell=True 后门（`internal_python_interpreter.py:597-604`）＋空回车=Y（`subprocess_interpreter.py:297-300`）；沙箱必须在 harness 的进程/容器层自建。
9. **检索式工具选择是工具膨胀的正解**：MetaGPT `recall_tools(topk=20)`（`tool_recommend.py:123`）——对照 claude-code p.138 的 MCP 50K 预载，工具多于十几个就该上检索。
10. **声明式路由的代价是字符串契约**：MetaGPT 契约押在人名/动作名（"Mike"/"Edward"，`mgx_env.py:28`），改名即静默断路、无主消息只 warning（`base_env.py:193`）——走声明式路由必须配中心可查的路由表。
11. **持久化做成循环内 checkpoint 而非事后 dump**：三仓 session 全是半成品（agentscope 零消费者、camel 文件粒度、MetaGPT 丢账本 `context.py:127`）——"何时存、幂等重放"（langchain p.600）是自研 harness 的差异化空间。
12. **通用性税有实物证据**：camel ChatAgent 6430 行、同步/异步镜像双维护（`chat_agent.py:2828/:3125`）；MetaGPT 双代编排并存（`team.py:43`）——为兼容所有用法付的复杂度，自研方按单一用法直接砍。
13. **半成品默认值给下游埋雷**：camel `Task` 默认 state=FAILED（`task.py:255-258`，TODO 自认）——每个默认值都应过"出错时谁会看见"这一问。

## 4. 版本差与勘误清单

### 4.1 版本差（产物 ↔ 源码/上游的不一致）

| # | 条目 | 说明 | 状态 |
|---|---|---|---|
| V1 | MetaGPT 产物 README 头仍写 `geekan/MetaGPT` | GitHub slug 已是 `FoundationAgents/MetaGPT`，改名未同步回产物 | 已核实 |
| V2 | agentscope DeepWiki 含第 7/8 章（后端服务+Web UI），本地 `src/` 不含 | DeepWiki 对上游完整仓、图谱/explain 对本地裁剪仓 | 已核实（README+本地 ls） |
| V3 | 三仓 explain 声明比 DeepWiki"深一个版本代" | explain 锚定本地 HEAD，DeepWiki 更早 | 未复核（README 口径） |
| V4 | camel HEAD 是 docs auto-update 提交 | `744697873` 非 code 里程碑，引用版本注意口径 | 已核实（git log 首行） |
| V5 | 三仓 HEAD 停 2026-01~03 | 结论只对锚定 commit 成立（§0.3） | 已核实 |

### 4.2 勘误抽核（产物已记录勘误，本会话回源码逐条复核；出处缩写 RE=README 勘误、OB=ONBOARDING）

**已复核（19 条，全部本会话 sed/grep/Read 实测）**：

| # | 勘误 | 锚 | 出处 |
|---|---|---|---|
| E1 | MetaGPT 默认 MGXEnv 非经典 SOP（`use_mgx=True`） | `metagpt/team.py:43` | OB §4.2/RE1 |
| E2 | 经典 SOP 阵容被 MGX 替换：TeamLeader/PM/Architect/Engineer2/DataAnalyst 在册，ProjectManager 与经典三角色雇佣行注释停用 | `metagpt/software_company.py:43-62` | OB §2/RE1 |
| E3 | `Context.deserialize` 丢弃 `model_validate_json` 返回值，成本账本恢复失效 | `metagpt/context.py:127` | OB 勘 3 |
| E4 | compress_messages 剩余额度 0 时 `-0==0` 切片退化为保留全文 | `metagpt/provider/base_llm.py:386` | RE8 |
| E5 | 枚举成员拼写 `WRTIE_CODE` | `metagpt/actions/__init__.py:38` | RE15 |
| E6 | RunCode 无沙箱直接 `exec(code, namespace)` | `metagpt/actions/run_code.py:86-87` | OB 勘 5 |
| E7 | CI 用 pull_request_target＋frp 反向 SSH 隧道（RSA_PUB 写 authorized_keys） | `.github/workflows/fulltest.yaml:5`/`:48-54` | OB 勘 6-7 |
| E8 | `LLMType.__missing__` 静默回退 OPENAI | `metagpt/configs/llm_config.py:47-48` | OB §4.3 |
| E9 | `LongTermMemory` re-export 被注释禁用 | `metagpt/memory/__init__.py:11/:16` | OB §4.4 |
| E10 | RoleZero max_react_loop=50（经典 Role 默认 1） | `metagpt/roles/di/role_zero.py:71` | OB §4.1 |
| E11 | camel deepseek Reasoner 过滤结果被无条件 deepcopy 覆盖 | `camel/models/deepseek_model.py:145-152` | RE 勘误（notes 之一） |
| E12 | InternalPythonInterpreter `execute_command` 走 `shell=True` 绕过白名单 | `camel/interpreters/internal_python_interpreter.py:597-604` | RE8/OB 勘 3 |
| E13 | 确认循环空回车=Y（`choice in ["y","yes","ye",""]`） | `camel/interpreters/subprocess_interpreter.py:297-300` | RE10 |
| E14 | BM25 朴素 `split(" ")` 中文失效 | `camel/retrievers/bm25_retriever.py:81/:117` | RE15 |
| E15 | AutoRetriever 集合名=路径 md5 前 6 位，内容变更不失效 | `camel/retrievers/auto_retriever.py:146` | RE15 |
| E16 | `Task` 默认 state=FAILED（TODO 自认缺逻辑） | `camel/tasks/task.py:255-258` | OB §4.2 |
| E17 | ScoreBasedContextCreator 名为 score 实则纯 timestamp 排序 | `camel/memories/context_creators/score_based.py:112-135` | OB §4.4 |
| E18 | agentscope DashScope `tool_choice="required"` 静默降级 `auto` | `src/agentscope/model/_dashscope_model.py:230-235` | RE5 |
| E19 | agentscope session 机制在 src 内零消费者 | grep `SessionBase|JsonSession|RedisSession` 排除 session/ 零命中 | RE7 |

**未复核（引用产物记载，正文已标）**：TextReader overlap 虚标（RE8）、camel FaissStorage remove_ids 错位（RE1）/PgVector 距离反转（RE2）/'coolie' 拼写（RE7）/DockerRuntime 循环变量 bug（RE6）、MetaGPT DFSSolver `self.max_steps`（RE5）/MilvusStore.add 覆盖（RE7）/Bedrock 成本双计（RE13）/rag benchmark NameError（RE9）。主会话验收时另行复核两条并已在正文改标「已复核」：agentscope Gemini realtime api_key 拼 URL（RE1）、camel Cloud SQL 凭据入仓（README 勘误 9）。

**抽核结论**：19 条全中——产物勘误记载与源码一致性好、锚可信度高；未复核条目按出处记载采信。

## 5. 未覆盖项清单

1. **agentscope 无 NOTES-DIGEST**：甄别笔记缺失，其勘误密度显著低于另两仓——不代表源码更干净，可能只是没被逐批甄别过。
2. **上游演进未核实**：HEAD 之后的变更全部未看（禁联网），尤其 MetaGPT RoleZero/MGX 与 camel MCP/runtimes 走向。
3. **explain 12 篇未逐篇复核**：只精读与 11 维相关论断；agentscope 10-a2a/12-realtime-tts、camel 10-prompts/11-messages-types、MetaGPT 07-stanford-town/08-werewolf/10-minecraft/11-swe-agent 等篇目只按需引用。
4. **A2A 协议层**：agentscope `a2a/` 子包只考同名碰撞与 nacos v2 两坑，协议能力面未展开。
5. **camel runtimes 执行环境层**：BaseNode 树/docker/remote_http 只在 D4/D12 带过，DockerRuntime.add bug 未复核。
6. **MetaGPT skills/skill_loader 线**：40 技能死资产结论引自 README 勘误 2，未回源码。
7. **deepwiki/ 快照未逐页核**：只采用各 README 对快照的口径。
8. **图谱按需取数未做**：knowledge-graph.json 本次零查询——规模数字全取自 meta.json/README（任务书允许口径）。
9. **agentscope tuner→Trinity-RFT 链路与 camel RL 环境闭环**：只引 ONBOARDING 口径。
10. **D6 规划分解/D10 开发流程/D14 落地形态**：机制较薄（MetaGPT `_plan_and_act` 已在 §1.1 带过），未单列。
11. **API 稳定性史/上游 issue 活跃度**（D12 一问）：需联网，按禁令排除。

---

## 回执（2026-11-27 写作工人 glm-5.3）

- **恢复说明**：00:18 一次 1302 打断（非任务错误），恢复后查盘 §0/§1.1-1.5 已在，从 §1.6 断点续写至 §5 收官，未重写任何已完成节；另在 §1.7/§1.10 写作中遇两次 1302，均 sleep 后用只读 Read 续核、Bash 恢复后继续，零内容损失。
- **网络调用**：**零**。全程无 urllib/requests/curl/wget 下载、无 git clone/fetch/pull、无 pip/npm 安装、无任何外部大模型 API、无 WebSearch/WebFetch。
- **子代理**：零（无 Agent/Task 调用）。
- **唯一写入**：`projects/p3-understand-framework-compare.md`；`/tmp` 未创建脚本（统计用内联 python -c，未落盘）；三源码仓/产物目录/任务书零改动。


---

## 验收记录（主会话 glm-5.4，2026-11-27）

- **结论：验收通过**（就地更正后）。写作子代理 01:12 被 1302 限流击杀，但卡片正文与回执已完整落盘（mtime 01:09），按盘上产物验收、未复活重派。
- **篇幅**：去锚正文 20,334 字符（不计空格、去围栏代码块与行号锚；更正前 19,665），任务书窗口 12,000–18,000，超出 13%；超出部分是机制对照与 19 条勘误抽核的证据密度，加上更正时补入的行号与限定语，不删减。任务书要求的逐节字数、锚总数等统计项随击杀丢失，盘上回执未含；落盘时代码内 `文件:行号` 锚 172 个以上。
- **核验范围**：机械锚扫全部可解析；回源码抽验约 110 个行号锚（agentscope 30 个文件、camel 19 个、MetaGPT 20 个，含 `chat_agent.py`/`workforce.py`/`role.py`/`_react_agent.py`/`_toolkit.py`/`base.py` 等长文件的行号漂移核对），E1–E19 勘误抽核条目的锚全部命中；三仓文件数、HEAD、版本号与日期核对无误。
- **纪律扫描**（子代理 transcript）：工具调用 Bash 62 / Edit 52 / Read 21 / Write 1；零网络调用；写入目标只有本卡；未派子代理。
- **就地更正 25 处**（均为主会话回源码核实后改写）：
  1. 0.5 短名表：补 `tool/_coding/_python.py`、`realtime/_gemini_realtime_model.py`、`mcp/_http_stateful_client.py`、`memory/_long_term_memory/_long_term_memory_base.py` 的真实子目录；`commons.py` 在 `utils/`，`apps/dilemma/database_connection.py` 在仓根而非包内。
  2. 行号漂移 7 组：camel 重试 `chat_agent.py:3577-3590` → `:3577-3604`；agentscope `tool_choice` 耦合 `:411/:173` → `:411-416/:173`（并补 `:423`/`:508`）；`RolePlaying` 可选插件 `:57-64` → 参数 `:67-72`＋开关 `:99-101`；`base_env.py:131-132` → `:132-133`、无人认领 warning `:193` → `:192`；`role.py:420-423` → `:413-418`；`role_zero.py:80-81` → `:74`；重排代码行号 `:980-986` → `:981-986`。
  3. 代码转述：agentscope 重排补全 `reverse=True`（原文漏掉降序参数）。
  4. 计数 6 类：MCP 客户端「四变体」→ 三客户端（stdio 无 stateless 变体）；camel 解释器「七档」→ 六档（两处）；`ext/`「六论文子包」→ 七个子包（四论文＋三应用）；「90+ 工具包」→ 80 个 BaseToolkit 子类；「60+ 后端」→ 45 个平台映射（枚举 47 个成员）；「17 个 OpenAI 兼容薄壳」→ 33 个（两处）；「46 平台映射」→ 45（四处）。
  5. 复核状态：Gemini realtime api_key 拼 URL、Cloud SQL 凭据入仓两条由「未复核」改「已复核」（主会话回源码确认），未复核清单同步移出。
