# 06 MCP 与扩展生态：一方连接器、九客户端矩阵与双 React 代际

## 一、角色定位

图谱 L16「扩展生态与客户端」是平台能力的**溢出面**：Web 主站之外，prompts.chat 以五种形态存在——MCP server（AI agent 直连）、Claude Code 插件（`plugins/claude/`）、npm SDK + ink 终端 CLI（`packages/prompts.chat/`）、Raycast 扩展（`packages/raycast-extension/`）、网页"Run"按钮的 32 个目标平台（`src/lib/run-platforms.ts` 实测）。暗线是**平台自己也消费 MCP**：`src/lib/connectors/registry.ts` 把 8 个一方 MCP server 登记成 Bot 的"必需连接器"。本篇讲清"一个提示词如何被任何客户端消费"与两代 React 并存的取舍。

## 二、内部结构

**MCP 服务层（src/lib/mcp/）**。入口薄到极致：`src/app/api/mcp/route.ts` 全文 10 行，`runtime = "nodejs"`（:3）、`force-dynamic`（:4），GET/POST/DELETE/PUT/PATCH **五动词全委托** `handleMcpRequest`（:6-10）。协议实质在 `http.ts`：传输用 SDK 的 `WebStandardStreamableHTTPServerTransport`（:1，stateless——每请求独立无 session）；`MAX_BODY_BYTES = 1MB`（:11）双保险：content-length 预检（:25）+ 流式读体超限即 cancel（:35-38）；批量 body 先被 `toolCalls`（:49-60）抽出 `tools/call` 做**预检限流**，四 limiter 管 AI/通用/工具调用/写工具（:3）；超限回 JSON-RPC 格式 429（:63-64）。鉴权即第 2 篇的 `getMcpApiKey` + `authenticateApiKey`（:6）。

`server.ts` 的 `createMcpServer` 末尾**六个注册调用**（:44-49）：四组工具（prompts/skills/bots/teams）+ prompts 模板 + resources。:51 显式 `registerCapabilities({ tools: { listChanged: false }, ... })`——注释（:50）：注册器会开 listChanged，但 stateless server 发不了通知，必须关，否则客户端挂等不会来的推送。

客户端矩阵在 `client-config.ts`：`McpClient` 九个（:1-10：claude-code/claude-desktop/codex/grok-bot/openclaw/devin/cursor/gemini/vscode）× remote/local（:12），每组合生成安装命令——网页"MCP"弹窗全由它驱动。

**一方连接器注册表（src/lib/connectors/registry.ts，57 行）**。方向反转：平台是 MCP 的**消费者**。`CONNECTOR_REGISTRY` 八条（:29-38）：Spacefast/GitHub/Notion/Linear/Sentry/Stripe/Neon/Vercel——注释（:28）钉版 "First-party servers only: each name is the publisher's own, verified on the registry"。每条登记 `registryName`（如 `io.github.github/github-mcp-server`）与最新版 API URL（:16-18 拼 `registry.modelcontextprotocol.io`，:14）。`BY_NAME` Map（:44）；`connectorToMarkdown`（:52-57）把 Bot 必需连接器渲染成带 Registry 链接与 remote URL 的 markdown——Bot 的 install 文档由这 57 行生成。

**Run 平台（src/lib/run-platforms.ts）**。`Platform` 接口（:3-11）带 `isDeeplink`（:8，vscode://、cursor:// 类）、`subOptions`（:9，同平台多模型）、`sponsor`（:10）。五组数组：image（:14，1 条）、video（:30，1 条）、code（:46，11 条）、chat（:70，17 条）、agent（:101，2 条）——**顶层合计 32 平台**（按组正则实测），VS Code/Cursor 走 deeplink（:49/:51）。

**Raycast 扩展（packages/raycast-extension/）**。platforms 锁 macOS（package.json:13 起）；五命令：Search/Browse/Random/Download All + Browse Categories（:16 起）。平台特化在 `src/utils.ts`：`chatPlatforms` 17 个（:53-158，chatgpt/claude/copilot/deepseek/fal/gemini/grok/llama/mistral/perplexity/poe/you 等）、`codePlatforms` 10 个（:160-226，windsurf/cursor/vscode/github-copilot/netlify/bolt/lovable/v0/ai2sql）——Cursor 走 deeplink（:171）。`src/api.ts` 的 `baseUrl` 可被偏好覆盖（:9-10，默认 `https://prompts.chat`）——**自建部署用户改一个偏好就指回自己的站**。`src/cache.ts` 用 LocalStorage 全量缓存（`cached_prompts` :5）支撑离线模糊搜索。

**npm SDK + ink CLI（packages/prompts.chat/）**。包版本 0.1.1（package.json:3），`bin` 双命令名（:9）。子包六件：`builder/`（流式 DSL；`media.ts:2` 自注 "The D3.js of Prompt Building"，30+ 摄影类型链式方法）、`parser/`、`variables/`（七模式检测）、`quality/`、`similarity/`、`cli/`。终端 CLI 是 **ink React TUI**：`src/cli/index.tsx` 173 行，React+`useState`（:1）、ink `render`（:2）、meow（:3）、`render(<App />)`（:164）。

**双 React 代际**：主站 `"react": "19.2.0"`（根 package.json:81）vs SDK `^18.3.1`（packages/prompts.chat/package.json:88）。并存刻意：ink 5.x 锚定 React 18，SDK 面向更广环境、tsup 独立构建。**版本漂移**：根 package.json:80 依赖 `"prompts.chat": "^0.0.7"`，本地包已 0.1.1——`^0.0.7` 只锁 0.0.x，主站实际装 **npm 旧版**而非本地包，改 SDK 必须 publish。

**Claude Code 插件（plugins/claude/prompts.chat/）**：`.claude-plugin/plugin.json` 声明 2 command（prompts/skills）、2 agent（prompt-manager/skill-manager）、skills 目录与 `mcpServers`——Claude Code 里搜索/保存提示词的完整四资产。

## 三、外部连接

- MCP 四组工具背后是 `src/lib/mcp/tools/`；prompts/resources 注册器消费平台 i18n。
- `CONNECTOR_REGISTRY` 服务于 Bot 的 `botConfig.connectors`（第 1 篇 :150）；run-platforms 供运行按钮与注入 action buttons（:1）。
- Raycast 的 API 调用就是普通 `/api/prompts`（api.ts:33/:49）——所有客户端复用同一组 75 route。
- ink CLI 与主站共享 `variables`/`similarity` **语义**但代码各自维护——"语义复用、代码不复用"的典型。
- Claude 插件经 `.mcp.json` 连回平台 MCP server，形成"平台→Claude Code→平台"闭环。

## 四、数据流

**MCP 调用流**：客户端（九选一）带 key 发 JSON-RPC POST → 五动词合一 → 鉴权 → 1MB 双检 → toolCalls 预检限流 → 分发工具组 → Prisma 查询 → 响应。全程无 session，水平扩展零粘。

**连接器解析流**：Bot 声明 connectors → `getConnectorRegistryEntry`（:47-49）查 Map → 命中生成 Registry 链接 + remote URL；未命中降级纯文本（:54）——第三方连接器不炸，只是少链接。

**Run 流**：Run 按钮 → 分组展示 32 平台 → 选择（可选 subOptions）→ `baseUrl` 拼接（supportsQuerystring 决定 query vs path）或 deeplink 直跳 → 目标平台收到提示词。

**Raycast 离线流**：命令触发 → 查 `cached_prompts` → 新鲜本地过滤 → miss 打 `/api/prompts` 拉全量 → 写回。

## 五、设计决策

- **stateless MCP + listChanged: false**：serverless 没有长连会话，stateless streamable HTTP 是唯一可水平扩展的传输；显式关 listChanged 是诚实声明——不声明客户端空等。
- **1MB 双保险读体**：content-length 可伪造/缺失（chunked），流式累计是唯一可信防线；`reader.cancel()`（:36）而非读完后弃，恶意大 body 不浪费带宽。
- **预检限流在执行之前**：`toolCalls` 只过滤不执行，限流提前到最贵的工具执行前，写工具与 AI 工具分桶——不同成本不同配额。
- **一方连接器白名单制**：只收 publisher 自己登记的 8 家；第三方边界由"未命中降级纯文本"保证——不替用户解析不可信端点。

- **平台清单三处各自维护**（主站 32 / Raycast 27 / MCP 9）：客群不同，口径解耦——代价是新增平台改多处，收益是独立发版。
- **双 React 代际 + workspace 假依赖**：`^0.0.7` 陷阱说明"monorepo 里有本地包"≠"用的是本地包"——版本区间不覆盖时 npm 静默回退 registry 旧版，workspace 项目都该自查。

## 六、新人提示

1. 加 MCP 新工具：`src/lib/mcp/tools/` 写实现 → server.ts 六注册处加一行 → 高成本 AI 类挂对应 limiter（http.ts:3）；listChanged 保持 false。
2. 加 Run 平台注意三份清单口径不同步是常态，先明确目标端；deeplink 记得 `isDeeplink: true`。
3. 改 SDK 后主站看不到效果是版本漂移（^0.0.7 vs 0.1.1）——升根依赖区间到 `^0.1.1` 或先 publish。
4. 调 MCP 鉴权失败：查五入口（第 2 篇）→ key 格式（pchat_+64hex）→ 用户表 apiKey → authCache 5 分钟延迟。
5. 自建部署：Raycast 改 baseUrl 偏好；Claude 插件 `.mcp.json` 与网页命令指向 prompts.chat 域，手动换域名。
