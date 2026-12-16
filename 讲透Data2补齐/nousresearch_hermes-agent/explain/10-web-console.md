# 10 · Web 控制台：web/src 单页应用

## 角色定位

`web/` 是 Hermes 的浏览器控制台（dashboard）：一个 Vite + React SPA，由 Python 侧 `hermes dashboard`（hermes_cli/web_server.py）静态托管，覆盖配置、模型、渠道、会话、cron、插件、技能、日志、Webhook 等 17 个管理页面外加一个嵌入式聊天页。它解决的是"手机/任意浏览器打开就能管 Hermes"的场景——与桌面应用（重交互）、TUI（终端原住民）三分天下，图谱第 16 层"Web 控制台与部署基建"收录。它的特殊约束是**宿主是 Python 进程**：认证票据、反向代理前缀、部署形态全部由后端在 index.html 注入，前端必须无构建时环境假设。

## 内部结构

### lib/api.ts：1950 行的 API 门面

`web/src/lib/api.ts` 是前后端唯一契约文件。结构是刻意的"const 对象命名空间"风格：

- 地基是反代前缀自适应：`readBasePath()`（api.ts:8）读后端按 `X-Forwarded-Prefix` 注入的 `window.__HERMES_BASE_PATH__`（注释明说 dashboard 可能托管在 `https://host/` 或 `https://host/hermes/` 前缀下），归一化后得 `HERMES_BASE_PATH`（api.ts:17）——SPA 不需要为反代重新构建。
- 认证三通道：一次性会话令牌由服务端注入 `window.__HERMES_SESSION_TOKEN__`（api.ts:36 附近 declare global），请求头统一走 `X-Hermes-Session-Token`（api.ts:36）；OAuth 门禁模式（公开绑定且无 `--insecure`）下 WS 升级从遗留 `?token=` 切到一次性 `?ticket=`（`/api/auth/ws-ticket` 端点，api.ts:171）。
- 主体是 `export const api = {...}`（api.ts:252）：23 个顶层方法 + `home_channel`/`builtin_files`/`skills`/`capabilities` 等 9 个子命名空间；全文件出现 `/api/` 147 处，去重后约 97 个静态端点路径加 26 个参数化模板——"数百端点"的体感来自运行时参数组合。

### 17 页面（pages/）

AnalyticsPage、ChannelsPage、ChatPage（937 行，最大页面——嵌入式对话含流式渲染）、ConfigPage、CronPage、DocsPage、EnvPage、LogsPage、McpPage、ModelsPage、PairingPage、PluginsPage、ProfilesPage、SessionsPage、SkillsPage、SystemPage、WebhooksPage。路由与壳在 `App.tsx`（1194 行），主题在 `themes/`，UI 基件来自 `@nous-research/ui` 共享包。

### 插件系统（plugins/）

七个文件构成一个微插件运行时：`registry.ts`（168 行）把 React 全家桶（hooks/context）、UI 组件（Badge/Button/Card/Tabs…）、`api`/`fetchJSON` 等工具挂到 `window.__HERMES_PLUGINS__`，插件 bundle 调 `window.__HERMES_PLUGINS__.register(name, Component)` 注册自己的 tab 组件——**插件无需打包自己的 React 副本**，宿主单实例。注册表本体是 `_registered: Map<string, ComponentType>`（registry.ts:40）加 `_listeners` 订阅集，支持插件脚本 onload 与 dev HMR 重注入后的重放。`slots.ts`（199 行）提供 `registerSlot`/`PluginSlot` 把插件插进既有页面的插槽而非只加 tab；`sdk.d.ts`（160 行）是插件作者的类型声明；`usePlugins.ts`（133 行）管理加载与错误态。

### i18n 双体系（互不相认）

- **web 侧**：`web/src/i18n/` 是 18 个文件的手写目录——16 个语言 TS 文件（af/de/en/es/fr/ga/hu/it/ja/ko/pt/ru/tr/uk/zh-hant/zh，en.ts 803 行、zh.ts 748 行）+ index.ts（只从 context/types 再出口 `I18nProvider`/`useI18n`/`LOCALE_META`）+ types.ts + context.tsx。翻译是编译进 bundle 的 TS 对象。
- **Python 侧**：仓根 `locales/` 16 个 YAML（同名语言集），消费者是 `agent/i18n.py`（agent 运行时的系统提示词/工具文案翻译），经打包测试（tests/test_wheel_locales_e2e.py）保证进 wheel。
两套体系语言列表对齐但**无生成关系、无共享代码**——改文案要各改各的，这是新人最容易踩的坑。

### vite.config.ts：dev 票据注入插件

`vite.config.ts:18` 的 `hermesDevToken()` 是个 28 行的 Vite 插件：`apply: "serve"` 仅开发态生效，`transformIndexHtml` 钩子每次页面加载时 fetch 运行中的 dashboard（`HERMES_DASHBOARD_URL` 环境变量，默认 `http://127.0.0.1:9119`，vite.config.ts:7），用正则 `/window\.__HERMES_SESSION_TOKEN__\s*=\s*"([^"]+)"/` 从后端渲染的 index.html 里**刮出**会话令牌与 `__HERMES_DASHBOARD_EMBEDDED_CHAT__` 标志，重新注入 Vite 自己的 dev HTML——否则 dev server 页面所有 `/api/*` 调用都会 401。拿不到令牌时 console.warn 提示"hermes dashboard 是否在跑"。生产构建完全跳过（no-op）。

## 外部连接

- **上游宿主**：`hermes_cli/web_server.py` 托管构建产物、注入三件套（SESSION_TOKEN/BASE_PATH/AUTH_REQUIRED）到 index.html；`PluginsPage` 从 `/dashboard-plugins/` 加载插件 bundle。
- **API 面**：与桌面/TUI 同一 gateway 体系，但 web 走 HTTP API + WS ticket，桌面走 JSON-RPC socket——同一后端两种暴露。
- **@nous-research/ui**：UI 基件跨 web/桌面共享的锚点（desktop 的 components/ui 与此处同源）。
- **Python i18n**：locales/*.yaml 经 `agent/i18n.py` 进 agent 运行时；与 web TS 目录零耦合（仅语言清单一致）。

## 数据流

生产路径：浏览器请求 → Python web_server 渲染 index.html（按 `X-Forwarded-Prefix` 注入 BASE_PATH、按绑定模式注入 SESSION_TOKEN/AUTH_REQUIRED）→ SPA 启动 → api 命名空间带 `X-Hermes-Session-Token` 调 `/api/*` → WS 聊天流先 `getWsTicket` 再带 `?ticket=` 升级 → ChatPage 流式渲染。开发路径：Vite dev server 起 5173 → hermesDevToken 插件刮后端令牌注入 dev HTML → HMR 期间插件重注入由 registry 的 listeners 重放。插件路径：服务端配置声明插件清单 → usePlugins 逐个注入 `<script>` → 插件从 `window.__HERMES_PLUGINS__` 拿宿主 React/api → register() 进注册表 → PluginPage/slots 渲染。

## 设计决策

1. **const 对象命名空间而非类/若干独立函数**：`api.xxx.yyy()` 的可发现性（IDE 自动补全即 API 文档）+ 单文件集中 diff 审查。1950 行单文件是重量换简单——网关类 API 门面分散成 30 个文件反而难审。
2. **票据注入而非登录页**：dashboard 由本机 Python 进程托管，信任模型是"能访问端口即能管理"，一次性 token 注 HTML 免去登录流程；公开绑定时才升级 OAuth 门禁 + ws-ticket 单次票据（防 token 进 URL 被代理日志截获）。
3. **插件共享宿主 React**：window 全局 + register() 是最朴素的微前端，避免 React 多实例冲突与 bundle 膨胀；代价是插件与宿主版本强耦合（SDK 用 d.ts 锚定）。
4. **i18n 两套独立**：web 的 TS 与 agent 的 YAML 服务不同运行时（浏览器 bundle vs Python wheel），强行统一会引入构建期耦合；对齐的只是语言清单。
5. **dev 票据用刮 HTML 而非代理/环境变量**：不引入 proxy 中间层、不复制认证逻辑，直接复用后端已渲染的注入结果，dev 与生产的令牌获取路径字节级一致。
6. **BASE_PATH 运行时读取**：反向代理前缀场景（注释里的 `mission-control.tilos.com/hermes/` 实例）零重建适配，这是自托管用户最常见的部署形态。

## 新人提示

- 加端点先在 api.ts 的对应子命名空间扩方法，再在页面消费——不要在组件里裸 fetch（会绕过 token/前缀/错误处理三件套）。
- 调试"所有 API 都 401"：先看 `window.__HERMES_SESSION_TOKEN__` 是否存在；dev 模式检查 `hermes dashboard` 是否在跑、`HERMES_DASHBOARD_URL` 是否指对。
- 改翻译必须两处同步记忆：web/src/i18n/*.ts（UI 文案）与 locales/*.yaml（agent 文案）——没有一致性检查，漏改只能靠人肉。
- ChatPage 937 行是最大页面，流式/暂停/继续/排队逻辑集中于此，配 lib/slashExec.ts（163 行）与 lib/schedule.ts（382 行）食用。
- 写 dashboard 插件看 `plugins/sdk.d.ts` 就够，不要读 registry.ts 源码——SDK 面就是稳定契约。
- 部署在子路径时 API 会自动带 BASE_PATH，但新增的硬编码 `/api/...` 字符串（绕过 api.ts）会在反代环境炸——CR 时盯死这个。
