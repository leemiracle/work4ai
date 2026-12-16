# 10 · LLM 抽象与聊天上下文——ChatChunk 流、重试式 LLMStream 与按时间排序的 ChatContext

基于 commit 18ae234a、2026-11-30 生成、行号锚均从源码现查。主文件 `llm.py`（586 行）、`chat_context.py`（1187 行）；各段裸行号指该段标明的文件。

## 角色定位

`LLM`（`livekit-agents/livekit/agents/llm/llm.py:111`）是文本/工具调用模型的抽象：插件只实现 `chat()`（L154–164，抽象）与 `_run()`，框架用 `LLMStream` 包住重试、错误事件、TTFT/用量指标与 OTel span。`ChatContext`（`livekit-agents/livekit/agents/llm/chat_context.py:529`）是与供应商无关的对话历史：五种 `ChatItem` 按 `created_at` 排序，发送前由 `to_provider_format()` 翻成各家消息数组。端侧自管对话状态时可直接借鉴"统一中间态 + 适配器"这层划分。

## 内部结构

**llm.py**：L34 `CompletionUsage`（`reasoning_tokens` 已含在 completion 内）；L58 `FunctionToolCall`；L76 `ChoiceDelta`；`ChatChunk`（`livekit-agents/livekit/agents/llm/llm.py:84`）的 `has_response()`（L89–96）把只含用量/元数据的块视为"无输出"；L99 `LLMError`。`LLM`：`prewarm()`（L166–196）异步预热、吞异常（L190–194）。L223 `_LLMEventChannel` 记录 `output_sent`（L228–232）。`LLMStream`（`livekit-agents/livekit/agents/llm/llm.py:235`）：`__init__` L241–282 把事件通道 tee 成两路（L256–257）；`_main_task` L331–386 重试循环；`_metrics_monitor_task` L401–491；`collect()` L549–586。

**chat_context.py**：L41 `Instructions`（common/audio/text/dynamic）；L181 `ImageContent`、L245 `AudioContent`、L251 `CacheBreakpoint`；`ChatMessage`（`livekit-agents/livekit/agents/llm/chat_context.py:407`）的 `text_content`（L419–434）对 assistant 剥 `<expr/>`；L456 `FunctionCall`、L475 `FunctionCallOutput`（`reply_required` L483）、L494 `AgentHandoff`、L502 `AgentConfigUpdate`；L516 `ChatItem` 按 `type` 判别的联合；L522 `DYNAMIC_INSTRUCTIONS_MESSAGE_ID`。`ChatContext`：`add_message` L549–584（传 `Instructions` 自动 `render`）；`insert` L586–592（按 `created_at` 找位）；`copy()` L610–682；`truncate()` L684–720；`merge()` L738–771；`to_dict` L773–827；`to_provider_format()` L870–903；`_summarize()` L928–1053；`is_equivalent()` L1068–1090。

## 外部连接

- 默认 `llm_node` 在 `livekit-agents/livekit/agents/voice/agent.py:601` 调 `activity_llm.chat(...)`；工具执行入口 `execute_function_call`（`livekit-agents/livekit/agents/llm/utils.py:1026`）。
- `voice/agent.py:179` 用 `_ReadOnlyChatContext` 包住 agent 上下文，`update_chat_ctx`（agent.py L250）是合法改法；交接时 `voice/agent.py:1146` `copy().merge(...)`。
- `to_provider_format` 核心调用点 `inference/llm.py:668`，四家插件各自调用；`to_proto()`→`_proto.py:71` 进 protobuf；`beta/workflows/task_group.py:157` 调 `_summarize`。测试 `tests/test_chat_ctx.py`。

## 数据流

**一次补全**：`chat()` 返回 `LLMStream` → `_main_task`（`livekit-agents/livekit/agents/llm/llm.py:331`）`for i in range(max_retry+1)` 调插件 `_run()` 推 `ChatChunk` → TTFT 只在首个 `has_response()` 块计时（L419–421）→ 结束发 `metrics_collected`（L491）；`APIError` 按 `retryable` 重试并发 `LLMError`（L388–398），499 直接结束（L350–352）。

**一轮对话的上下文**（裸行号指 chat_context.py）：用户转录 `add_message(role="user")` → `copy()` 给 LLM → 工具调用/结果 `insert` → 助手消息 `add_message(interrupted=…)`；过长时 `truncate(max_items)`（`livekit-agents/livekit/agents/llm/chat_context.py:684`）保留末 N 项、剥掉开头的工具调用（L709–713）再把首条指令与 dynamic 指令补回（L715–717）；或 `_summarize()` 把头部渲染成 XML 交 LLM 压缩（L979–1017）。

## 设计决策

1. **已出词就不重试**：`_retry_on_chunk_sent`（`livekit-agents/livekit/agents/llm/llm.py:354`）——有内容块送达后默认把错误标为不可重试，避免重复输出；TTFT 也只认有输出的块。
2. **dynamic 指令与静态指令分离**（`livekit-agents/livekit/agents/llm/chat_context.py:68`）：每通电话变化的文本另成一条系统消息，让指令消息不变、可命中供应商前缀缓存。
3. **等价比较只看"本质字段"**（`livekit-agents/livekit/agents/llm/chat_context.py:1068`）：`is_equivalent`/`_fingerprint`（L373–381）忽略时间戳与指标。
4. **只读视图靠抛错而非拷贝**（`livekit-agents/livekit/agents/llm/chat_context.py:1093`）：`_ImmutableList` 把全部变异方法换成 `RuntimeError`，提示走 `.copy()` + `update_chat_ctx()`。

## 新人提示

- `ChatMessage.hash` 已弃用（`livekit-agents/livekit/agents/llm/chat_context.py:417`），比较请用 `is_equivalent`。
- `truncate(max_items=0)` 只剩指令；负数抛 `ValueError`（L696–697）。
- `_summarize` 的摘要是 `role="assistant"` + `extra={"is_summary": True}`（L1044–1049），别当真实回复。

## 附：勘误与未核实项

- 图谱未建 `FunctionCall`（`livekit-agents/livekit/agents/llm/chat_context.py:456`）、`FunctionCallOutput`、`AgentHandoff`、`AgentConfigUpdate`、`AudioContent` 节点，llm.py 也缺 `ChatChunk`/`ChoiceDelta`/`FunctionToolCall`；`Instructions.resolve_template` 区间 [120, 153] 含装饰器行，`def` 在 L121。未核实项：无。
