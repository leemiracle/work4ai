# 02 LLM 路由与协议复用：四轴 Route、9 家 profile 与 19 条溢出正则

## 角色定位

opencode 的 LLM 层分两包：`packages/llm` 是"协议工厂"——纯协议语义，不知道任何部署细节；`packages/opencode/src/session/llm.ts` + `llm/` 适配层是"opencode 关切”——auth/config/插件/遥测/运行时选择（见 `packages/opencode/src/session/llm/AGENTS.md` 的边界声明）。这层的核心资产是一个正交分解：**Protocol 只描述"说什么话"，Endpoint/Auth/Framing/Transport 描述"去哪说、怎么认证、怎么切帧"**。正是这个分解让 9 家 OpenAI 兼容厂商零 fork 复用同一份协议实现。

## 内部结构

**四轴 Route**。`packages/llm/src/route/client.ts` 的 `Route.make` 文档写明四轴（client.ts:304-316）：`Protocol`（我在说什么 API）、`Endpoint`（发到哪）、`Auth`（怎么认证）、`Framing`（怎么把字节流切成协议帧）+ 可选 headers 承载部署怪癖，并立了规矩："新 route 不符合四轴模型就写专用构造器，别提前加宽公共面"。`Route` 接口（client.ts:38-55）持有 protocol/endpoint/auth/transport/defaults 与 `with(patch)` 不可变补丁方法——`route.with({...})` 返回新 route（client.ts:254-265），这是 profile 免 fork 的机制基础。请求编译边界在 `compile`（client.ts:341-356）：公共 `LLMRequest` → 协议 body 构造 → Schema 校验 → transport prepare，但不执行。

**OpenAIChat 协议本体**。`packages/llm/src/protocols/openai-chat.ts`（410 行）分三段：请求体 Schema（31-92 行，含 reasoning_content 字段 60 行兼容 DeepSeek 系思考模型）、流事件 Schema（100-143 行）、请求下降 `fromRequest`（259-279 行）。`protocol = Protocol.make({ id, body, stream })`（openai-chat.ts:385-397），流解析是显式状态机 `step(state, event)`（316-364 行）：ToolStream 按索引累积跨 delta 的 JSON 参数、Lifecycle 管理 text/reasoning 生命周期、finish_reason 到达时急切 finishAll（348-352 行注释：让 JSON 解析失败在边界而非停机时爆）。usage 映射（300-314 行）处理了 prompt_tokens 含 cached 子集的"包含式总量"换算。协议文档注释（379-384 行）自述复用者：native OpenAI、DeepSeek、TogetherAI、Cerebras、Baseten、Fireworks、DeepInfra、（将来的）Azure。

**9 家 profile 免 fork**。`packages/llm/src/providers/openai-compatible-profile.ts` 一张表 9 条（openai-compatible-profile.ts:6-16）：baseten/cerebras/deepinfra/deepseek/fireworks/groq/openrouter/togetherai/xai——每条只有 `provider` 名与 `baseURL` 两个键。消费端 `openai-compatible.ts` 的 `define(profile)`（openai-compatible.ts:38-52）把 profile 喂给通用 `configure` 生成 facade；该文件显式导出 7 家（59-66 行），openrouter 与 xai 因有额外逻辑走独立文件（providers/openrouter.ts、xai.ts）。加一家新厂商 = 表里加一行，协议代码零改动。

**19 条溢出正则**。`packages/opencode/src/provider/error.ts` 的 `OVERFLOW_PATTERNS` 数组恰好 19 条（error.ts:24-44，逐条现场核对）：Anthropic"prompt is too long"、Bedrock、OpenAI、Google、xAI、Groq、OpenRouter/DeepSeek/vLLM 同款"maximum context length is \d+ tokens"、GitHub Copilot、llama.cpp、LM Studio、MiniMax、Kimi、generic fallback、HTTP 413、vLLM 两条、Ollama、Mistral、z.ai。正则之外还有第 20 道防线：`/^4(00|13)\s*(status code)?\s*\(no body\)/i` 兜住 Cerebras/Mistral 返回空体的场景（error.ts:55-62，注释点名）。出处标注了上游：改编自 badlogic/pi-mono（error.ts:22-23）。

**辅助模型路由**。辅助任务（起标题）不用主模型：config 有 `small_model` 键（config.ts:183-185）。解析链在 `provider.ts` 的 `getSmallModel`（provider.ts:1771-1827）：显式配置优先；否则按优先级数组探测——默认 `[claude-haiku-4-5, ..., gemini-2.5-flash, gpt-5-nano]`（provider.ts:1785-1793），opencode 自家 provider 只认 gpt-5-nano（provider.ts:1794-1796），github-copilot 加权 gpt-5-mini（provider.ts:1797-1798）；Bedrock 特判跨区域前缀 global./us./eu.（1801-1818）。唯一消费点是 `prompt.ts` 的 `title`（prompt.ts:242-303）：首条真实用户消息且仅一条时，用小模型流式生成标题，`small: true` 标记、retries: 2、剥 `<think>` 标签、超 100 字截断（prompt.ts:293-296）。

**运行时选择**。`llm/` 目录三适配器：`ai-sdk.ts`（AI SDK fullStream → LLMEvent，默认路径）、`native-request.ts`（公共输入 → 原生 LLMRequest，不执行）、`native-runtime.ts`（opt-in 原生运行时，模型不支持则带理由回落 AI SDK）。两运行时收敛到同一 LLMEvent 流（AGENTS.md 的 ASCII 图），session processor 不感知谁在跑。

## 外部连接

Route 层向上暴露 `LLMClient.Service`（client.ts:169），layer 组装 RequestExecutor 与可选 WebSocketExecutor（client.ts:432-443）。overflow 判定的另一半在 `session/overflow.ts`：`usable()` 预留 `COMPACTION_BUFFER = 20_000` 或 maxOutputTokens（overflow.ts:6-18），`isOverflow` 把 token 总量与 usable 比（overflow.ts:20-32）——正则识别"已发生的溢出报错"，预算计算预防"将发生的溢出"。错误分类 `parseAPICallError`（error.ts:197-218）产出 `context_overflow | api_error` 二元结果，processor 拿到 ContextOverflowError 后置 needsCompaction 走压缩链（processor.ts:754-757）。

## 数据流

冷启动：客户端连 provider → `openai-compatible.ts:configure` 生成带 baseURL/endpoint/auth 的 route → `route.model({...})` 造 Model（client.ts:95-105，要求 endpoint 必须有 baseURL 否则 throw）。请求期：llm.ts 组装 StreamInput → native gate 判定 → 走 AI SDK 或 native compile：resolveRequestOptions 合并 route.defaults 与请求级 options（client.ts:171-177）→ applyCachePolicy → body.from 构造协议体 → Schema 校验 → SSE 流逐帧 jsonEvent 解码 → protocol.stream.step 状态机归一为 LLMEvent → processor 消费。错误期：APICallError → parseAPICallError 分类 → overflow 则改道压缩。

## 设计决策

1. **协议不知部署**：OpenAIChat.protocol 内零 endpoint/auth 概念，Azure 这种同协议不同部署的场景只是 `.with({ endpoint, auth })` 一行——注释"once added"暗示规划中。
2. **正则匹配错误文本是必要之恶**：19+1 条模式覆盖的厂商碎片化是现实，z.ai"可静默接受溢出"的不可靠项被显式注释（error.ts:53-54）而非硬编码特判。
3. **small_model 优先级探测而非配置强制**：不给默认值配死，按 provider 家族给优先级数组，Bedrock 区域前缀特判说明了"探测"比"约定"更适合多租户模型目录。
4. **状态机解析而非回调**：step 纯函数返回 [新状态, 事件数组]，可测、可重放，finishAll 提前收参数把解析失败的爆炸点钉在边界。
5. **双运行时同事件流**：AI SDK 路径与 native 路径互为保险，gate 是每请求粒度，单会话可混跑。

## 新人提示

读这层的顺序：client.ts 的 `Route` 接口与 `make` 重载注释（304-316 行是设计意图的权威表述）→ openai-chat.ts 的 step 状态机 → openai-compatible-profile.ts 一张表感受复用。加新厂商先查协议是否已有：三种情况三种做法——纯 OpenAI 兼容加 profile 行；同协议带 auth 怪癖参考 openrouter.ts；新协议（如 Anthropic/Gemini）在 protocols/ 写新文件并实现 body/stream 两段。改 overflow 正则要跑全 provider 错误样本，正则顺序无关但 `\d+` 捕获不能丢。别在 protocols/ 里 import opencode 的服务——AGENTS.md 明令 native-request.ts 不得引入 session 服务。
