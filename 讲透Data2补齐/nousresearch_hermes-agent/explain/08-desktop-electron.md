# 08 · 桌面应用：apps/desktop（Electron 壳 + React 渲染层）

## 角色定位

`apps/desktop` 是 Hermes 的原生桌面形态：Electron 壳负责进程编排（安装/引导后端 CLI、维护窗口注册表、暴露安全的 IPC 面），React 渲染层负责完整的助理工作台（多会话、多 profile、cron、命令面板、预览、语音）。它不是网页套壳那么简单——壳层有一整套"把 Python 后端引导到可用状态"的安装器逻辑（bootstrap-runner、backend-probes、WSL 检测），渲染层则通过 JSON-RPC WebSocket 与 `tui_gateway` 同协议对话，等于把 TUI 的全部能力搬进 GUI 并加上多窗口/多 profile 并发。图谱把它拆成两层收录：第 14 层"桌面应用渲染层"（app/hooks/components/lib/store）与第 15 层"桌面壳·安装器与共享包"（electron/*.cjs + @hermes/shared）。

## 内部结构

### Electron 主进程：main.cjs 轮辐式枢纽

`electron/main.cjs` 6039 行、188 个 function 声明、注册 54 个唯一 `ipcMain` 通道——这是全仓最大的单文件 JS。它采用 hub-and-spoke 组织：main.cjs 自己是轮毂（窗口生命周期、app 菜单、通知、剪贴板、powerMonitor、safeStorage、protocol 拦截），辐条全部外置为同目录卫星模块，每个都自带 `.test.cjs`：

- `bootstrap-platform.cjs`（WSL/远程显示检测，main.cjs:27 引入 `detectRemoteDisplay`/`isWslEnvironment`）
- `bootstrap-runner.cjs`（`runBootstrap`，后端 CLI 安装引导，main.cjs:28）
- `session-windows.cjs`（`buildSessionWindowUrl`/`createSessionWindowRegistry` 会话弹窗注册表，main.cjs:29）
- `backend-probes.cjs`（`canImportHermesCli`/`verifyHermesCli` 探测 Python 后端可导入性，main.cjs:30）
- `gateway-ws-probe.cjs`（WebSocket 连通性探测，main.cjs:31）
- `oauth-net-request.cjs`（走 Electron net 栈的 OAuth 请求序列化，main.cjs:32）
- `desktop-uninstall.cjs`（按模式生成清理脚本，main.cjs:41）
- `connection-config.cjs`（连接配置与 URL 构建，main.cjs:55）
- `hardening.cjs`（安全加固，main.cjs:63）

### preload.cjs：137 行的极简桥

`electron/preload.cjs` 只有 137 行，却通过 `contextBridge.exposeInMainWorld('hermesDesktop', {...})` 暴露一个嵌套对象字面量——54 处 `ipcRenderer.invoke`/`send` 调用平铺在 `hermes:` 前缀通道上（`hermes:connection`、`hermes:api`、`hermes:terminal:*`、`hermes:fs:*`、`hermes:setting:*`……），少数按域分组为子对象（`profile.get/set`、`terminal.start/write/resize/dispose`、`settings.getDefaultProjectDir` 等）。这是刻意的"翻译层最薄"设计：桥上没有任何业务逻辑，连文件路径都靠 `webUtils.getPathForFile` 兜底 try-catch。

### 渲染层分层（src/）

`src/` 目录按职责五分：`app/`（路由与屏幕级容器：chat、session、command-center、cron、skills、settings、gateway、profiles 等约 25 个模块）、`components/`（assistant-ui 聊天组件族 + pane-shell 面板系统 + ui 基件）、`hooks/`（仅 3 个通用 hook：use-media-query/use-mobile/use-resize-observer——业务 hook 全部下沉到 store 或 lib）、`lib/`（约 50 个纯逻辑模块：chat-messages、gateway-events、markdown-code、katex-memo、ansi、session-search、yolo-session……）、`store/`（39 个 nanostores atom 文件）。

### hermes.ts：RPC 门面与类型再出口

`src/hermes.ts` 729 行是渲染层对后端的唯一话术：`HermesGateway` 类（hermes.ts:107）继承 `@hermes/shared` 的 `JsonRpcGatewayClient`，其下 65 个模块级 `export function`（listSessions hermes.ts:135、searchSessions:207、getHermesConfig:291、startOAuthLogin:381……）把每个后端 RPC 包成带类型的函数；文件头部一个 `export type {...}` 块（hermes.ts:48）再出口 56 个 `@/types/hermes` 类型。加上类本身共 66 个 RPC 入口。`setApiRequestProfile`（hermes.ts:127）切换多 profile 路由，两个超时常量（`DEFAULT_GATEWAY_REQUEST_TIMEOUT_MS = 30_000`、会话列表 60 秒）体现列表接口的特殊重量。

### store/：atom 密集 + watchdog 书挡

状态层是 nanostores 的 `atom` 密集阵列（39 文件，session/gateway/composer/panes/updates/onboarding/subagents……）。两个代表：

- `store/session.ts`（325 行）的看门狗书挡模式：`armSessionWatchdog`（session.ts:194）在会话进入 working 态时武装定时器；每个流式事件落地调 `noteSessionActivity`（session.ts:266）续命；`setSessionWorking`（session.ts:305 附近）注释直说 "Bookend the watchdog: arm on enter, disarm on leave"（session.ts:309）——working→idle 的真实跳变才给宽限期（`wasWorking` 守卫防 state tick 反复续窗）。文件还有两个巧思：`sessionPinId`（session.ts:27）用 `_lineage_root_id` 而非活动 id 做置顶键（自动压缩会轮换 session id，谱系根才稳定）；merge 逻辑保留服务器漏发但仍在工作/置顶的行（新会话首条消息未落库时 `listSessions(min_messages=1)` 会跳过它）。
- `store/gateway.ts` 的多 profile 双层 socket：主 socket（窗口后端，带 boot-progress/睡眠唤醒机制）+ 每个有活跃任务的其他 profile 一个常驻副 socket，全部喂同一个 `handleGatewayEvent`（gateway.ts 头部注释），单 profile 用户路径字节级不变。

## 外部连接

- **对后端**：渲染层经 `hermes:api` 通道（preload）或直接 WebSocket（`resolveGatewayWsUrl`，lib/gateway-ws-url）连 `tui_gateway` 的 JSON-RPC 面；壳层经 `backend-probes`/`gateway-ws-probe` 做安装与连通探测。
- **对 @hermes/shared**：JsonRpcGatewayClient、ConnectionState、GatewayEvent 类型全部来自共享包（与 TUI/web 控制台同源），这是三种前端共享协议的锚点。
- **对系统**：通知（Notification）、剪贴板、麦克风权限（`hermes:requestMicrophoneAccess`）、外部链接（`hermes:openExternal`）、终端 PTY（`hermes:terminal:*` 四通道组）、文件系统受控子集（readDir/gitRoot/readFileDataUrl）。
- **对 web 控制台**：UI 基件风格与 web/src 同构（components/ui、assistant-ui），theme 与 i18n 各自独立但概念对齐。

## 数据流

冷启动：main.cjs 先跑平台检测（WSL？远程显示？）→ `runBootstrap` 确保 Python 后端 CLI 就位（下载/修复/重置三模式）→ `hermes:boot-progress:get` 通道把引导进度流给渲染层（boot-failure-overlay 消费）→ 连接配置探测（`probeConnectionConfig`）→ WebSocket 建立 → `use-gateway-boot`（app/hooks）接管主 socket。此后事件流：gateway 事件 → `lib/gateway-events.ts` 解析 → 按会话键分发到 store atom → React 订阅重绘。用户输入反向：composer-queue（store/composer-queue.ts，239 行）排队 → `HermesGateway` RPC → tui_gateway。多窗口：主窗口 + 会话弹窗（session-windows.cjs 注册表管理 URL 与生命周期），每个窗口独立 BrowserSession 但共享主进程的后端连接。

## 设计决策

1. **桥上零逻辑**：preload.cjs 137 行只做通道转发，全部语义在 main.cjs（特权侧）或渲染层（无特权侧）。安全审查面因此收敛到两处：ipcMain 通道白名单与 contextBridge 暴露面。
2. **卫星模块全部带测试**：electron/ 下 9 个 .cjs 卫星每个配 .test.cjs——把 6039 行 main.cjs 里"可独立判定"的逻辑（卸载脚本生成、URL 构建、探测）抽出来测，剩余壳代码靠手动烟测。
3. **安装器内置**：Electron 应用自带后端引导（bootstrap-runner）而非要求用户预装 Python 环境，是"个人助理开箱即用"路线的必然选择；代价是 main.cjs 里混着大量平台分支（WSL 路径修正、Windows 二进制检测）。
4. **nanostores 而非 Redux/Zustand**：atom 密集阵列让每个 store 文件独立可测（store/ 下 13 个 .test.ts），且与 TUI 侧（同样 nanostores）心智一致。
5. **watchdog 书挡而非轮询**：working 态的显示依赖"事件续命的定时器"而非状态轮询，对流式后端的间歇静默（长工具执行）天然容忍；宽限期只在真实 working→idle 跳变发放，防止 state tick 抖动。
6. **多 profile 副 socket 而非连接复用**：注释明说单 socket 换入换出是唯一阻碍多 profile 并发流式的原因，加副 socket 是最小侵入解；单 profile 路径字节不变是硬约束。

## 新人提示

- 找一个功能先问"它在哪层"：窗口行为→electron/main.cjs；跨进程调用→preload.cjs 的 `hermes:` 通道名；业务界面→src/app/；状态→src/store/；纯逻辑→src/lib/。层次清晰是本目录最大资产。
- main.cjs 不要通读，按 ipcMain 通道名反查 handler（`grep "hermes:xxx" electron/main.cjs`）。
- 改 IPC 协议要三处同步：main.cjs handler、preload.cjs 暴露、渲染层调用点——没有代码生成，全靠约定。
- session.ts 的 `sessionPinId` 教训值得记住：任何以 session id 为键的 UI 状态都要先想清楚自动压缩（auto-compact）后 id 轮换怎么办。
- `store/onboarding.ts` 866 行是 store 里最大文件，覆盖首次引导全部状态机，改引导流程前先画状态表。
- 本目录与 web/ 控制台不同仓库布局（vite 根在此、web 在仓根另一处），但都消费 @hermes/shared——改协议先改共享包。
