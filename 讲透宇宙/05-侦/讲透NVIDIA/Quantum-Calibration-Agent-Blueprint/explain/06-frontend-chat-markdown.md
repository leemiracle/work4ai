# 06 · 前端 Chat 核心与 Markdown 渲染器群

## 角色定位

ui/components/Chat/Chat.tsx（1810 行）是前端最大的单组件，承担会话引擎全部职责：双流式通道切换（WebSocket/SSE-NDJSON）、增量解析、中间步骤折叠、HITL 模态触发、停止生成与滚动管理。utils/chatTransform.ts 与 types/websocket.ts 是它的纯函数与类型地基；components/Markdown/ 十件渲染器则负责把 agent 输出（含 <experiment> 内嵌卡与 <systeminteraction> 模态）变成可交互 UI。三层合起来 = "后端事件流 → 状态 → 视图"的前端半场。

## 内部结构

**Chat.tsx 双通道**：`webSocketMode` prop（Chat.tsx:220）经 sessionStorage 缓存进 ref（Chat.tsx:249-262）；发送时 WS 优先确保连接（Chat.tsx:1017-1019），连接在 effect 建立（Chat.tsx:476-489），`new WebSocket(wsUrl)`（Chat.tsx:550）带会话 cookie。停止生成按通道分叉（Chat.tsx:271-297）。

**流式解析器族**（模块内纯函数，Chat.tsx:88-140）：`normalizeNewlines` 把 CRLF/CR 折叠成 LF（Chat.tsx:89-91）；`extractSsePayloads` 按空行分帧、只收 `data:` 前缀行、拼接多行 JSON、忽略 `[DONE]`/`DONE` 哨兵（Chat.tsx:96-123）；`splitNdjson` 行缓冲保留半行（Chat.tsx:125-130）；`tryParseJson` 安全解析（Chat.tsx:133）。generate/stream 读取循环做三级探测：先 SSE 帧→无帧则 NDJSON 行→都无按纯文本（Chat.tsx:1276-1315），半包全部留在 buffer 等下个 chunk（Chat.tsx:1281/1301 的 rest 回写）。

**类型与转换层**：types/websocket.ts 定义五种入站消息（system_response_message/system_intermediate_message/system_interaction_message/observability_trace/error，websocket.ts:35-87 联合类型）+ 类型守卫 isSystemResponseMessage（websocket.ts:105）；chatTransform.ts 八个纯函数：shouldAppendResponse 只放行 in_progress 且有文本的响应增量（chatTransform.ts:36-46）、appendAssistantText 占位替换/拼接（L54）、mergeIntermediateSteps（L83）、applyMessageUpdate（L104）、createAssistantMessage/updateAssistantMessage（L132/155）、shouldRenderAssistantMessage 过滤空消息（L172）、extractConversationContent 导出用（L187）。对话持久化类型四代演进 V1 纯数组→V4 带 prompts（types/export.ts:22-26，LatestExportFormat=V4）。

**HITL 模态** ChatInteractionMessage.tsx：按 content.input_type 分支 notification/binary/radio/text/file（ChatInteractionMessage.tsx:151 起），required 必填校验分三处（L128/136/144），timeout 倒计时初始化（L77-79）。

**Markdown 渲染器群**（components/Markdown/）：ChatMessage.tsx 挂 rehype-raw+remark-gfm+remark-math 渲染链（ChatMessage.tsx:70-72）；CustomComponents.tsx 是组件映射工厂，按 `language-` class 识别代码块送 CodeBlock（CustomComponents.tsx:45-48/65）；ExperimentEmbed.tsx 解析 `<experiment experiment-id>` 自定义元素，effect 里 fetch `/api/history/{id}` 拉全卡（ExperimentEmbed.tsx:29/34-46/64）；CustomDetails/CustomSummary 折叠中间步骤（sessionStorage 记忆开合）；Chart.tsx 按 ChartType 分流 recharts 全家；Image/Video 经 isValidMediaURL 安全校验；Loading 处理流式半截标签。

## 外部连接

上游数据从两路来：网关 `/api/*`（SSE/NDJSON）与 `/ws` WebSocket（proxy/server.js:402 升级）——行前缀协议与 server.py 的 yield 一一对应。状态层挂 home.context.tsx 的 HomeContext（全 UI 状态枢纽）；侧栏 Chatbar 组合会话/文件夹管理。History API 被 ExperimentEmbed 消费（ExperimentEmbed.tsx:46）；HITL 模态的决议经 /api/chat/resume 回后端。测试三栈：Chat.websocket.test.tsx（1493 行）锁 WS 行为、Chat.streaming-edge-cases.test.tsx（790 行）独立复刻解析器验证半包/单块多事件/畸形行、e2e 12 spec 走 Playwright。

## 数据流

WS 帧 → isSystemResponseMessage 守卫 → chatTransform 纯函数不可变更新 conversation.message.content；HTTP 流 → extractSsePayloads/splitNdjson → 逐帧派发（token 追加 / intermediate 步骤合并 / systeminteraction 触发模态）。渲染侧：assistant 文本进 Markdown 链（remark-gfm→rehype-raw→math），自定义元素 experiment→ExperimentEmbed、systeminteraction→HITL 模态。导出时 extractConversationContent 收口。

## 设计决策

1. **解析器模块内纯函数化**：normalize/extract/split 不依赖组件状态，Chat.streaming-edge-cases.test.tsx 才能整文件复刻验证边角（半包、`data:`多行、DONE 哨兵）——流式 bug 的回归成本从"起组件"降到"调函数"。
2. **双协议 + 三级探测**：同一条 fetch 路径兼容 SSE 与 NDJSON 两种后端现实（Chat.tsx:1276-1315），探测顺序固定先 SSE——语义更结构化，NDJSON 兜底。
3. **chatTransform 全不可变**：所有更新返回新对象，配合 MemoizedChatMessage 的深比较（lodash isEqual）让长会话只有变更消息重渲染。
4. **自定义元素当协议用**：后端/网关把结构化数据包进 `<experiment>`/`<systeminteraction>` 标签（response-processors.js:117），渲染链用 rehype-raw 直通 HTML 再由组件映射接管——不用另开消息信道就能富嵌入。
5. **四代导出格式共存**：importExport 按版本号归一升级到 V4（export.ts:22-26），旧导出文件永远可导入。

## 新人提示

读懂 Chat.tsx 的顺序：先 88-140 的解析器族（最独立），再 972 的 handleSend 主流程，最后 1276-1315 的流循环。调 HITL 就开 webSocketMode 对照 websocket.ts:55 的 SystemInteractionMessage 结构。给新消息类型加渲染：websocket.ts 加 interface+守卫 → chatTransform 加纯函数 → CustomComponents.tsx 映射组件，三步各一层测试都有现成范本（1493 行 WS 测试与 790 行边角测试是最佳参考系）。
