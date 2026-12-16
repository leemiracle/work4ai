# 04 · llm 自研协议层：替代 Vercel AI SDK 的六协议栈

> 主角：packages/llm/（上游是 @ai-sdk 全家桶的天，fork 反转为自研栈+ai-sdk 后备）。行号锚均经 grep -n/cat -n 现场核实。

## 一、角色定位：把"模型怎么连"收回自己手里

上游 opencode 的 LLM 层建立在 Vercel AI SDK（@ai-sdk/*）之上；fork 造了 @opencode-ai/llm——依赖表只有 5 项（package.json:45-51：@smithy/eventstream-codec、@smithy/util-utf8、@opencode-ai/schema、aws4fetch、effect），**零 @ai-sdk**。它把"连一个模型"拆成正交四轴：协议（线格式）×端点（URL 路径）×认证×传输（HTTP/WebSocket/Framing），Route.make 把四轴组合成不可变路由对象。

定位一句话：**这是 fork 里工程量最大的替换单——平行实现一套自己的 SDK，再让 ai-sdk 降级为兼容后备**。切换开关在 opencode/src/session/llm.ts:226-227：`flags.experimentalNativeLlm` 为真走 `LLMNativeRuntime.stream`（自研栈），不可用时 :260 记日志"native runtime unavailable; falling back to ai-sdk"回退老路。服务本体 `@opencode/LLM`（llm.ts:58），stream 入口 :356-357。

## 二、内部结构：六协议、双传输、十门面

**protocols/ 六个线协议**：anthropic-messages、bedrock-converse（674 行）、gemini（512 行）、openai-chat（506 行）、openai-responses（1022 行）与 openai-compatible-chat（24 行）。全包 `Route.make({` 共 8 处（grep 计数）：六协议各一 + openai-responses 的 WebSocket 变体 + openrouter 供应商专属。

**openai-compatible-chat.ts 是"复用而非 fork"的教科书**：24 行全部内容就是 Route.make（:17-22）——`protocol: OpenAIChat.protocol` 整链复用、`framing: Framing.sse`、只改 route id；注释（:10-16）明言复用整链、仅改 id 让厂商按族解析不与原生 OpenAI 撞名。接一家 OpenAI 兼容厂商=配 endpoint+auth，零协议代码。

**openai-responses.ts 的 WebSocket 变体**是六协议里唯一双传输的：HTTP 路由（:990 `transport: httpTransport`）之外，:1004-1010 用 `WebSocketTransport.jsonTransport.with` 造 webSocketTransport，:1012-1020 注册 `webSocketRoute`（id `${ADAPTER}-websocket`，ADAPTER 定义 :28）。消息转换 :996-1002：剥 body 的 `stream` 字段、注入 `type: "response.create"` 再过 Schema（:158-166）——HTTP body 与 WS 消息共享字段、只在包装上分叉（:122-123 注释）。

**anthropic-messages 的 cache_control**：8 处 Schema.optional（:43/:54/:62/:70/:79/:99/:116/:142——onboarding 旧口径"6 处"漏数）；:234 注释钉版"Anthropic accepts at most 4 explicit cache_control breakpoints per request"，:265 按断点预算动态注入——提示词缓存是硬需求。

**providers/ 十个门面命名空间**（index.ts:1-11）：Anthropic/AmazonBedrock/Azure/Cloudflare（:5 一门双网关）/GitHubCopilot/Google/OpenAI/OpenAICompatible/OpenRouter/XAI。门面只配 endpoint+auth，协议共享。

**route/ 是运行内核**：client.ts:36 Route interface（id/provider/protocol/endpoint/auth/transport + `with(patch)` 可补丁，:45）；:165 `Service = Context.Service()("@opencode/LLMClient")`——LLM 客户端本身也是 Effect 服务，挂篇 2 的 global 拓扑（app-node-platform.ts:16 llmClient node）。makeFromTransport（:226）+build（:247-272）把 MakeInput 编译成 Route：transport.prepare 预处理、executor 执行、protocol 解流。transport/ 双实现：http.ts（155 行）与 websocket.ts（280 行）。

## 三、外部连接：从 GLM-5.2 三拼写看国产模型适配

自研栈的收益直接写在 packages/opencode/src/provider/transform.ts 里。`variants()` 函数（:721）为带 reasoning 能力的模型生成 effort 变体表，:725-727 是智谱 GLM-5.2 的识别逻辑：

```ts
const glm52 = ["glm-5.2", "glm-5-2", "glm-5p2"].some(
  (name) => id.includes(name) || model.api.id.toLowerCase().includes(name),
)
```

三种拼写统一匹配模型 id 与 api.id，随后按后端分三路（:745-763）：openrouter 映射 `reasoning.effort: high/xhigh`（:746 注释"OpenRouter maps xhigh to GLM-5.2's native max effort"）、@ai-sdk/openai-compatible 用 `reasoningEffort`、@ai-sdk/anthropic 用 `effort`。:779 反向闸：`id.includes("glm") && !glm52` 返回空表——GLM 非 5.2 家族不提供 effort 变体。测试面（packages/opencode/test/provider/transform.test.ts）：:3753 一行覆盖三种真实拼写 `["accounts/fireworks/models/glm-5p2", "zai-org-glm-5-2", "umans-glm-5.2"]`，:3784/:3800 测 openrouter 与 anthropic 兼容路，:341 另有四 providerID 归一——五种前缀的适配矩阵全在测试里钉死。

同文件 `temperature()`（:526）是采样参数的民族志：qwen 0.55（:529）、glm-4.6/glm-4.7 强制 1.0（:533-534）、minimax-m2 1.0（:535）、kimi-k2 thinking 系 1.0 否则 0.6（:536-541）——国产模型推荐温度全硬编码在此，上游无此逻辑。

**Usage 加性契约**（llm/src/schema/events.ts:20-33 注释块）是另一个痛点对策：不变式 `nonCachedInputTokens + cacheReadInputTokens + cacheWriteInputTokens = inputTokens` 且 `reasoningTokens ≤ outputTokens`（:25-26）。各家口径不同——OpenAI/Gemini/Bedrock 报**含 cached 的总量**、mapper 做减法（:37-39）；Anthropic 报**不含 cached 的分量**、mapper 做加法（:40-44）。契约规定"分量子立存储、消费方永不做减法"（:29-32），消除 underflow 类 bug；唯一例外是 `visibleOutputTokens` getter（:67-69）带 Math.max(0,...) 防护。Usage 类本体 :51-74。

## 四、数据流：一次自研流式请求

```
@opencode/LLM.stream(input)                    opencode/src/session/llm.ts:357
  └─ flags.experimentalNativeLlm?              :226
      ├─ 是 → LLMNativeRuntime.stream          :227（自研栈）
      │        └─ Route（Protocol×Endpoint×Auth×Transport）
      │             prepare → transport(http/websocket) → executor
      │             协议解流 → LLMEvent 流（schema/events.ts 定义）
      └─ 否/失败 → ai-sdk 适配器                :260（fallback + 日志）
```

协议层产出统一的 LLMEvent/Usage（events.ts:78 起 StepStart 等），上层只认这套事件——**六种线协议的差异止步于 llm 包边界**。WebSocket 路只在特定场景启用，HTTP+SSE 仍是默认。

## 五、设计决策

1. **平行实现而非渐进包装**。ai-sdk 留在依赖里做后备（llm.ts:226 的 flag 默认关），自研栈独立成形——可回退、风险可控；代价是双栈维护期内的特性漂移（新参数两边加）。
2. **Route 四轴组合换"接厂商零代码"**。openai-compatible-chat 24 行证明：组合正交化后，长尾厂商接入退化为配置。
3. **WebSocket 变体只给 responses 协议**。双传输成本高（消息 Schema、心跳、重连），只在做给最需要低延迟的协议——克制。
4. **Usage 加性契约是防御性设计范本**：用"存全部分量"换"永不减法"，对供应商口径混乱免疫。
5. **国产模型适配集中在 transform.ts**。三拼写归一（:725）+温度表（:533-534）+effort 分路（:745-763）一处可测（:3736-3820 矩阵）——但新模型上线必须记得来登记，漏登记掉进默认分支。

## 六、新人提示

- **读码顺序**：route/client.ts（Route 四轴）→ openai-compatible-chat.ts（24 行看懂组合）→ openai-responses.ts 尾部 :984-1020（双传输）→ transform.ts:721-800（variants 分路）。
- **接新厂商**：先看是否 OpenAI 兼容（是则配 endpoint+auth 即可）；真新协议才进 protocols/ 写 mapper——写时对照 Usage 契约（events.ts:25-26）确认 token 口径。
- **排查"模型没有 effort 档"**：查 transform.ts:773-785 排除清单（deepseek/minimax/glm 非 5.2/kimi/qwen 全空表）——不是 bug，是刻意不提供。
- **日志键 `llm.runtime: native` vs fallback**（llm.ts:227/:260）是判断走哪条栈的最快途径。
- **别在 providers/ 写协议逻辑**：门面只配 route；线格式改动去 protocols/，且六协议的 LLMEvent 投影必须一致（上层不感知协议）。
- 下一篇（05-protocol）从"连模型"走到"对外服务"——61 端点契约与篇 3 的 manifest 在 SSE 端点汇流。
