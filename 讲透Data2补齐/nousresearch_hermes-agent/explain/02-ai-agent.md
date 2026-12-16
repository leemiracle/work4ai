# 02 · run_agent.py —— AIAgent：god-class 与它的分解战役现场

## 一、角色定位

`run_agent.py`（仓根，5348 行）定义了 hermes-agent 的核心执行单元 `AIAgent`（run_agent.py:320-5130，图谱口径 214 方法）：一个带工具调用的对话 agent，负责会话流、工具执行、响应处理。它是双宿主的共同底座——CLI（第 3 篇）与 GatewayRunner（第 1 篇）最终都落到它的 `run_conversation`。

更重要的是，这个文件是一场**god-file decomposition campaign（巨型文件分解战役）的现场**：`agent/` 目录下的 agent_init.py、conversation_loop.py、turn_context.py、turn_finalizer.py 全部是从 AIAgent 里搬出去的器官。读懂它 = 读懂"如何在保持 API 兼容的前提下给 4800 行的类瘦身"。agent/turn_finalizer.py 的 docstring 直接引用了作战计划：`~/.hermes/plans/god-file-decomposition.md` Phase 1 step 4。

## 二、内部结构

**模块头（run_agent.py:68-317）**是工具函数与异常类：会话级启动目录 `_launch_cwd_for_session`（run_agent.py:68）、路由头 `_routermint_headers`（run_agent.py:224）、限流恢复判定 `_pool_may_recover_from_rate_limit`（run_agent.py:233）、Qwen 门户头 `_qwen_portal_headers`（run_agent.py:268）、以及从 Responses error SSE 帧合成的 `_StreamErrorEvent`（run_agent.py:281-317，docstring 点名部分 Codex 形后端会把配额失败伪装成畸形工具调用）。

**类头（run_agent.py:320-341）**：`_TOOL_CALL_ARGUMENTS_CORRUPTION_MARKER`（run_agent.py:327）是防御性标记——会话里的工具调用参数已损坏时用它替换并把对话救活（引用 issue #15236）。`base_url` 属性（run_agent.py:333）带 setter，同步维护小写/hostname 两个缓存字段，是全文件无数"属性即派生状态"的缩影。

**__init__（run_agent.py:343）**：签名 60+ 参数（agent/agent_init.py docstring 原话），从 base_url/api_key/provider 一直到 chat_type/thread_id/gateway_session_key。方法体只剩转发——`from agent.agent_init import init_agent` 延迟导入并调用（run_agent.py:414-416），注释写着 "Forwarder — see agent.agent_init.init_agent"。真正的约 1400 行构造逻辑在 agent/agent_init.py（1741 行），包括 provider 自动探测、凭据解析、context-engine 引导。

**run_conversation（run_agent.py:5092）**：同样是 forwarder，三行转发到 `agent.conversation_loop.run_conversation`（run_agent.py:5102-5103）。本体在 agent/conversation_loop.py:371（该文件 4221 行）。

**main()（run_agent.py:5132）**：直跑入口，默认模型 anthropic/claude-sonnet-4.6、默认 OpenRouter base_url，支持 toolsets 组合（"research"/"development"/"safe" 预设）。

**类的其余主体**：214 个方法里既有驻留逻辑——transport 缓存 `_get_transport`（run_agent.py:4339）、流式诊断 stream_diag（run_agent.py:938-1004）、后台审阅（run_agent.py:1391-1439）、消息修复引用点（run_agent.py:1532）——也有大量"薄壳转发+补丁锚点"。

## 三、外部连接

- **agent/ 目录 = 外置器官群**：文件头 run_agent.py:98-190 的 import 清单就是器官清单——`IterationBudget`（迭代预算）、`StreamingContextScrubber`（记忆管理）、`FailoverReason`（错误分类）、`redact_sensitive_text`（脱敏）、`ContextCompressor`（上下文压缩）、`prompt_builder`（提示词组装）、`codex_responses_adapter`、`tool_guardrails`、`tool_result_classification`、`trajectory`、`tool_dispatch_helpers`。大量带 `# noqa: F401`，说明它们只是**再导出**——真实消费者通过 `run_agent.<name>` 引用。
- **补丁契约 `_ra()`**：agent/agent_init.py 的 `_ra()` 解析器注释明言"Symbols that tests patch on run_agent.* (OpenAI, cleanup_vm, etc.) are resolved through _ra() so the patch contract is preserved"——测试 mock 的是 `run_agent.OpenAI`，搬迁后的代码必须回本模块取符号，否则 mock 落空。conversation_loop.py 有同款 `_ra()`（agent/conversation_loop.py:118）。
- **调用方**：gateway/run.py:12789、cli.py 的 agent 构造（经 CLIAgentSetupMixin）、batch_runner.py。
- **transports（第 6 篇）**：`_get_transport`（run_agent.py:4339）按 api_mode 惰性取传输层并缓存在 `_transport_cache`。

## 四、数据流

一次对话的解剖（跨三文件但语义连续）：

1. **构造期**：宿主传 60+ 参数 → `AIAgent.__init__`（run_agent.py:343）→ `init_agent`（agent/agent_init.py）：属性初始化、provider 自动探测、凭据解析（对接 credential_pool）、模型元数据与上下文长度探测、IterationBudget 与 guardrails 控制器装配。
2. **回合序幕**：`run_conversation`（run_agent.py:5092）转发到 agent/conversation_loop.py:371 → `build_turn_context`（agent/turn_context.py）收编原约 470 行直列序幕：stdio 守护、重试计数复位、用户消息消毒、todo/nudge 计数注水、系统提示词 restore-or-build、崩溃韧性持久化、预检压缩、`pre_llm_call` 插件钩子、外部记忆预取——产出 `TurnContext` 数据类；副作用（计数器、线程 id、缓存提示词）仍打回 agent 本体。
3. **工具循环**：conversation_loop 的主 while 循环调 LLM → 工具调用 → agent/tool_executor.py（1409 行）执行 → 结果回填，直至完成/预算耗尽/中断。
4. **回合收尾**：`finalize_turn`（agent/turn_finalizer.py）——预算耗尽摘要、轨迹保存、会话持久化、响应变换、结果字典组装、steer 排空、memory/skill 审阅触发；docstring 强调"纯搬迁、行为零变化"。
5. **返回**：结果字典沿 run_agent.py:5103 原路返回宿主。

`_StreamErrorEvent` 分支（run_agent.py:281）处理另一种流：Responses 后端把错误塞进 SSE error 帧时合成异常事件，避免畸形工具调用污染历史。

## 五、设计决策

1. **Forwarder 而非搬走**：`__init__`/`run_conversation` 留在原类当二极管，公共 API 面零变化——调用方（网关/CLI）与测试完全不用改。这是 god-class 分解里风险最低的切口。
2. **_ra() 补丁契约保全**：搬迁最大的隐性破坏是 mock.patch 目标失效；用运行时解析器强制"测试补什么、运行时取什么"同源，把契约写进机制而非文档。
3. **prologue/finalizer 的 seam 选择**：agent/turn_context.py docstring 给出手术指征——序幕"run once per turn, no back-references into the loop"，天然可提取；turn_finalizer 则是"post-loop 尾巴整段搬"。两者都是**无早退、无 await 的直线代码**才敢 verbatim 搬迁。
4. **反向防环**：agent/turn_finalizer.py 的 logger 延迟到函数体内 `from agent.conversation_loop import logger`，模块间零 import-time 依赖还保持原 logger 名——与第 3 篇 mixin 的 `from cli import ...` 惰性导入是同一纪律。
5. **类不拆、器官外置**：214 方法仍是同一个类，但最重的两块（构造 1400 行、对话循环 4000+ 行）已外置——务实取舍：MRO/属性依赖太密，整类拆分风险收益比不划算。

## 六、新人提示

- **先读四个分解产物的 docstring 再读本文件**：agent/agent_init.py、agent/turn_context.py、agent/turn_finalizer.py 的模块注释是全仓最好的架构文档，连搬迁原因、行为等价性承诺、防环手法都写明了。
- **改 AIAgent 行为时先问"逻辑现在住哪"**：构造问题去 agent/agent_init.py，对话流转去 agent/conversation_loop.py，只有 transport/诊断/背景审阅还在本体。
- **别直接删 forwarder**：它们是 API 兼容层与 mock 锚点；给新功能选家时优先 agent/ 新模块而非塞回 run_agent.py。
- **锚点提示**：run_agent.py:320（类）、:343（__init__）、:414（forwarder）、:4339（_get_transport）、:5092（run_conversation）、:5132（main）是稳定里程碑；类内中段方法随重构漂移快，引用前先复核。
- 相关阅读：第 1 篇（谁在调用它）、第 6 篇（transport 如何归一化多 provider 响应）。
