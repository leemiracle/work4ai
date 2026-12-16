# Agent 装配线——工厂与契约

精读 `agent_factory.py` 与 `agents/agent_interface.py`，参照 `stateless_llm_factory.py`。

## 角色定位

对话核心由"两层工厂+一份契约"构成。`AgentFactory`（agent_factory.py:15）是装配线入口：把配置里的 `conversation_agent_choice` 字符串变成可对话的 agent 实例，不碰对话逻辑。`AgentInterface`（agent_interface.py:9）是插座规格：三个抽象方法即上层能依赖的全部能力，实现该 ABC 即可插入 ServiceContext。第二层 `LLMFactory`（stateless_llm_factory.py:14）做无状态模型适配，把各家 API 归一为统一的 `StatelessLLMInterface`。basic_memory_agent 分支是两层粘合点：先造 LLM，再连同 MCP 工具三件套注入 `BasicMemoryAgent`。

## 内部结构

`create_agent` 静态方法（agent_factory.py:16-25）四分支路由：

1. **basic_memory_agent**（39-86）：从 `agent_settings` 取 `llm_provider`（41-42，缺失即 ValueError 44-45）→ 从 `llm_configs` 池捞出配置字典（48）→ `pop` 出 `interrupt_method`，默认 `"user"`（49-51）→ 调 `StatelessLLMFactory.create_llm` 造无状态 LLM（59-61）→ 从 kwargs 抽 MCP 三件套 `tool_manager/tool_executor/mcp_prompt_string`（66-68）→ 注入 BasicMemoryAgent 的 11 个构造参数（71-86），`faster_first_response` 默认 True、`segment_method` 默认 `"pysbd"`（76-79）。
2. **mem0_agent**（88-108）：懒加载 `from .agents.mem0_llm import LLM as Mem0LLM`（89），再校验 base_url/model/mem0_config 三必填（96-101）。
3. **hume_ai_agent**（110-117）：只传 api_key/host/config_id/idle_timeout，host 默认 `api.hume.ai`。
4. **letta_agent**（119-129）：传 id/host/port 加 tts 参数，记忆托管给 Letta 服务端。

兜底未知名 ValueError（131-132）。

契约三方法：`chat(input_data) -> AsyncIterator[BaseOutput]`（agent_interface.py:13）流式对话；`handle_interrupt(heard_response)`（32）处理抢话；`set_memory_from_history(conf_uid, history_uid)`（46）从历史恢复工作记忆。

模型侧 `create_llm`（stateless_llm_factory.py:16）把 openai_compatible/zhipu/deepseek/groq 等 8 个名字归到 `OpenAICompatibleLLM`（25-42）——OpenAI 协议是事实标准；另有 template（43）、ollama（52）、llama_cpp 懒加载（64-65）、claude 原生（70），未知名 ValueError（77-78）。

## 外部连接

上游唯一调用方是 `ServiceContext.init_agent`（service_context.py:364）：配置未变即短路（368-374），再调工厂（382-394），MCP 三件套走 kwargs 透传。工厂依赖 `mcpp.tool_manager/tool_executor`（agent_factory.py:10-11）。产出侧 `BaseOutput` 两形态：`SentenceOutput`（文本+表情+TTS）与 `AudioOutput`——HumeAIAgent 流 AudioOutput（hume_ai.py:157），BasicMemoryAgent 与 LettaAgent（letta_agent.py:64）流 SentenceOutput，与接口文档（agent_interface.py:18-20）对应。

## 数据流

装配流：配置 → `AgentConfig.model_dump()` 成裸字典 → 工厂路由 → 散开成构造参数；类型安全止步于 service_context，工厂内全靠 `.get()`。

对话流（basic_memory_agent）：输入包成 `BatchInput` → `chat_with_memory`（basic_memory_agent.py:594）先 `reset_interrupt()`（598）再转 messages；工具分流（606）：MCP+Claude/OpenAI 各走专用工具循环（290 / 403），否则普通补全。token 流经四层装饰器（586-593）：`sentence_divider`（最内，pysbd 断句+首句加速）→ `actions_extractor` → `display_processor` → `tts_filter`（最外），逐句产出 `SentenceOutput`。

打断流：`handle_interrupt`（195）把记忆末条 assistant 消息截断为 `heard_response + "..."`，按 `interrupt_method` 以 system/user 角色（216）追加 `"[Interrupted by user]"`（220），模型下轮即知被打断。

## 设计决策

**两层工厂拆 N×M 组合**：4 策略×5 模型后端直接组合需 20 个类，拆成两层只需 4+5。**懒 import 隔离重依赖**：mem0（89）与 llama_cpp（stateless_llm_factory.py:65）在分支内 import，未选中即不进启动路径。**interrupt_method 用 pop 不用 get**（49-51）：该参数属 agent 层却长在 llm_config 里，pop 既取出又防它漏进 `create_llm(**llm_config)`。**抽象方法带防御体**：chat 默认实现是 `logger.critical` 加 raise（agent_interface.py:28-29），漏实现时报错友好。**chat 实例级重建**：`_set_llm` 里 `self.chat = self._chat_function_factory()`（basic_memory_agent.py:117），管线在 LLM 注入后才织入。

## 新人提示

1. **mem0_agent 分支必炸**：`mem0_llm.py` 是空文件（实测 0 字节），agent_factory.py:89 的 import 选中即 ImportError，且排在配置校验（91-101）之前——配置再对也走不到校验，实现未随仓分发。
2. **打断标记大小写不一致**：系统提示词教模型识别 `` `[interrupted by user]` ``（basic_memory_agent.py:124，小写），记忆实际注入 `"[Interrupted by user]"`（220，大写）；模型通常容错，改前先查下游有无正则匹配。
3. **pop 先于判空的顺序坑**（agent_factory.py:48-56）：provider 名写错时 `get()` 返回 None，`.pop` 直接抛 AttributeError，53-56 的 ValueError 只对空字典生效，别被异常类型误导。
4. 返回注解 `Type[AgentInterface]`（25）名不副实：返回实例非类，stateless_llm_factory.py:16 同病。
5. **新增 agent 三步**：继承 AgentInterface 实现三方法 → 工厂加 elif 分支 → 配置加 agent_settings 键。全功能范本即 BasicMemoryAgent，44-47 构造默认值即推荐配置。
