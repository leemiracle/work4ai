# 05 · proxy 网关四件套与 SSRF 防线

## 角色定位

ui/proxy/ 四件（server.js 542 行 + request-transformers.js + response-processors.js 427 行 + langgraph-processors.js）加上 ui/utils/security/url-validation.js 构成浏览器与两个内部服务（Next.js 3099、FastAPI 后端 8000）之间的**唯一通路**。生产容器里它监听 3000 对外（ui/Dockerfile:70/91），Dockerfile:96-98 的 CMD 用 `npx concurrently` 把 Next.js 与网关拉成同容器双进程。它不只是转发：请求侧改写载荷格式、响应侧把后端五种流式协议翻译成前端语义，同时用白名单校验把 SSRF 攻击面压到最小。

## 内部结构

**server.js 主循环**：两个 node-http-proxy 实例——nextProxy 转 Next.js（server.js:115-118，`ws: true` 支持 HMR 升级）、backendProxy 备用；实际后端流量不走 backendProxy 透传，而是"校验→fetch→处理器"三步。HTTP 分发（server.js:200 起）：`/api/*` 前缀命中后先答 CORS preflight（server.js:212-218），再 `validateProxyHttpPath` 校验（server.js:220-233，无效即 403+错误 JSON）；剥离前缀得 backendPath（server.js:236），按 CORE_ROUTES/EXTENDED_ROUTES 判定 chat_stream/chat_resume/chat/generate_stream/generate/ca_rag 六端点类型（server.js:238-243），`doFetchAndProcess` 读请求体→fetch 后端→交给端点专属响应处理器（server.js:246 起）。WebSocket 升级（server.js:402）：仅 `/ws` 路径放行（server.js:412-421，校验失败写 403 并 destroy socket）；`_ws_headers` 查询参数以 base64 携带自定义头（server.js:424-437），解析失败静默忽略——这是浏览器 WebSocket API 不许设头 的工程绕法。

**request-transformers.js**（六载荷构造器）：parseOptionalParams 双格式解析可选参数（request-transformers.js:29，先 JSON 后 key=value）；buildGenerateStreamPayload 产 `{"input_message": ...}`（L64）、buildGeneratePayload（L77）、buildChatPayload/buildChatStreamPayload（L92/L131，messages+useChatHistory+optionalParams）、buildCaRagPayload（L168）。

**response-processors.js**（后端流→UI 语义）：五个 process* 分发器（L196/262/299/362/389）+ 公共行处理 processCommonLineTypes（L154）+ 缓冲收尾 processRemainingBuffer（L184）。行类型：intermediate_data（L38）、observability_trace（L65）、thread_id（L83）、**interrupt**（L98）——后者把 `interrupt: ` 行解析后包装成 NAT `system_interaction_message`（binary_choice/timeout 300s，L103-116）再以 `<systeminteraction>` 自定义标签写回响应体（L117-119），前端 markdown 渲染链专门识别这个标签弹 HITL 模态。

**langgraph-processors.js**：processLangGraphStream（L44）解析 deepagents 原生 SSE 事件流（messages/partial、values、updates 等事件类型），formatInterruptText（L293）与 transformChatRequest（L321）为 /generate 类端点服务。

**SSRF 校验器 url-validation.js**：`validateProxyHttpPath`（L43）三段防线——①URL 构造器以 `http://localhost` 为基归一化路径（L52-55），percent-编码、重复斜杠、dot-segments 全被吞掉（`/api/../foo` 类遍历在这步失效）；②前缀必须是 HTTP_PROXY_PATH（L64，默认 `/api`，constants/index.js:37），剥离后仍有 `..` 再拒一次（L75-80，注释自称 defense in depth）；③ALLOWED_PATHS 白名单精确或 `前缀/` 匹配（L83-93，清单在 constants/index.js:139）。`validateProxyWebSocketPath`（L107）单路径等值校验。`validateBackendUrl`（L127）供 API 路由 fetch 前用，锁 http/https 协议（L140-145）。

## 外部连接

上游唯一客户端是浏览器（与 Next.js 页面）；下游两个：Next.js 3099（静态/页面，NAT_BACKEND_URL/NEXT_INTERNAL_URL 环境变量，server.js:63/91）与 FastAPI 8000（全部 /api 语义）。它与 server.py 的行协议是隐式契约：`thread_id:`/`interrupt:`/`intermediate_data:` 前缀在 server.py:350/429/408 yield，这里逐行认领。测试 ui/__tests__/api/routes.test.ts（853 行）锁六端点载荷与处理器；security 双套锁 URL 校验与导入 JSON 原型污染。

## 数据流

浏览器 fetch `/api/chat/stream` → CORS/SSRF 两闸 → buildChatStreamPayload 改写体 → fetch 后端 8000 → processChatStream 逐行翻译（intermediate_data 转 UI 步骤、interrupt 转 <systeminteraction>、token 转文本块）→ 写回浏览器。WebSocket 线：`/ws` 升级校验 → 重写 req.url 为后端 WEBSOCKET_BACKEND_PATH（server.js:439）→ 代理升级。

## 设计决策

1. **白名单而非黑名单**：SSRF 防御核心是 ALLOWED_PATHS 正向清单（url-validation.js:83），新增后端端点必须同步清单——把"开放哪个端点"变成显式决策而非默认全通。
2. **归一化先于校验**：先让 URL 构造器吃掉编码/斜杠/点段花招再检查（L52-55），`..` 二次检查是纵深冗余；顺序反了（先匹配后归一）就会留下绕过缝。
3. **网关做协议翻译而非透传**：后端五种流格式差异被 response-processors 吸收，前端只见统一语义——后端换协议只动网关一层。
4. **双代理实例但只有一条真路径**：backendProxy 保留却少用，后端流量实际走 fetch+处理器（能改写体与流），这是有意牺牲零拷贝换可控性。
5. **_ws_headers 走 URL**：浏览器 WS 不能设自定义头，base64 查询参数是标准 workaround，但解析失败必须静默丢弃（server.js:431-436）防注入。

## 新人提示

新增后端端点四步：constants/index.js:139 ALLOWED_PATHS 加路径 → server.js:238 端点判定加布尔 → request-transformers 加载荷构造器 → response-processors 加处理器并接入对应 process* 分发；漏第一步就是 403。本地调试看网关日志的 `[BLOCKED]` 行（server.js:418）能立刻区分"路径没加白"与"后端真挂了"。读 SSRF 测试 __tests__/security/url-validation.test.ts 里对代理路径规范化的遍历攻击用例，是理解 L52-55 归一化价值的捷径。
