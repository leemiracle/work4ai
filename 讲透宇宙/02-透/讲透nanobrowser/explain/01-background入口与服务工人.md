# 01 · background 入口与服务工人

`src/background/index.ts`（361 行）是 nanobrowser 的"无头后端"——MV3 service worker 主入口，`manifest.js:66-67` 以 `background.service_worker: 'background.iife.js'` 声明。浏览器控制、LLM 装配、任务调度全从这里起步。本篇讲透入口结构、消息路由、setupExecutor 工厂与 log.ts / utils.ts 两服务工人，并挖出 task/manager.ts 空壳与 Validator 幽灵两处勘误。

## 一、角色定位

background 身兼四职：**唯一常驻逻辑载体**（MV3 service worker，页面关了它还在）、**端口服务器**（side panel 经 `chrome.runtime.onConnect` 接入，`index.ts:77`）、**浏览器上下文宿主**（`index.ts:24` 模块级 `new BrowserContext({})` 全局唯一）、**Executor 工厂**（`index.ts:268` setupExecutor 装配配置/模型/防火墙后产出编排器）。用户在面板敲下的每句话，最终都变成 `index.ts:90` `port.onMessage` 里的一条 case。

## 二、内部结构

顶层四个生命周期监听器：`index.ts:30` `setPanelBehavior` 点图标即开面板；`index.ts:32-36` `tabs.onUpdated` 页面加载完成即预注入 `injectBuildDomTreeScripts`，为 agent 读 DOM 铺路；`index.ts:40-48` `debugger.onDetach` 断开调试器时 cancel 执行器——页面操作走 CDP，调试器一断执行链即废；`index.ts:51-53` `tabs.onRemoved` 摘除已关标签页。模块级单例 `currentExecutor`/`currentPort`（`index.ts:25-26`）——**同时只有一个 Executor**，新任务直接覆盖旧引用。

核心是 `index.ts:77-266` onConnect 块：先端口鉴权，再挂 `port.onMessage` 大 switch 路由十种消息——`heartbeat`（`:93-96`）、`new_task`（`:98-109`）、`follow_up_task`（`:111-130`）、`cancel_task`（`:132-136`）、`resume_task`/`pause_task`（`:138-148`）、`screenshot`（`:150-156`）、`state`（`:158-172` 打印可点击元素）、`nohighlight`（`:174-178`）、`speech_to_text`（`:180-218`）、`replay`（`:220-245`）；未知类型落 `:247-248` 报错。

两个服务工人：`log.ts`（39 行）`createLogger`（`log.ts:14`）用 `console.debug.bind`（`log.ts:18-23`）保住调用栈行号，`debug` 级仅 DEV 输出（`log.ts:26`）；`utils.ts`（127 行）`repairJsonString`（`utils.ts:32`，jsonrepair 修 LLM 吐出的残缺 JSON）、`convertZodToJsonSchema`（`utils.ts:107`，zod→OpenAPI3 JSON Schema，可选递归补 title，注释明言对 Haiku 类模型尤其有效，`utils.ts:116`）。

## 三、外部连接

import 清单即依赖地图：`@extension/storage` 五个 store（`index.ts:2-9`）；`@extension/i18n` 的 `t()` 管用户文案；`./agent/helper` 的 `createChatModel`（`index.ts:15`）把 provider 配置变 LangChain `BaseChatModel`；`./services/{speechToText,analytics}` 服务语音与匿名统计（`index.ts:58` 初始化、`:63` 订阅设置变化）。**端口鉴权**最值得看：`index.ts:82-86` 要求 `senderId === chrome.runtime.id && senderUrl === SIDE_PANEL_URL`，否则 `logger.warning('Blocked unauthorized')` 并 `port.disconnect()`——其他扩展仿冒不了 side panel 身份。

## 四、数据流

`new_task` 主干：面板发 `{taskId, task, tabId}` → `index.ts:103` setupExecutor → `:104` 挂事件转发 → `:106` `await execute()` 长跑。执行期 Executor 每吐一个事件，`index.ts:344-348` 回调就 `currentPort.postMessage(event)` 推给面板；`TASK_OK/TASK_FAIL/TASK_CANCEL` 三终态（`:353-357`）触发 `cleanup()`（`:358`）。

setupExecutor（`index.ts:268-336`）装配序：providers 为零抛错（`:271-273`）；`cleanupLegacyValidatorSettings()`（`:276`）清遗留 Validator 配置；navigator 模型必需（`:286-289`），planner 可缺——缺了在 `:322-323` 用 `plannerLLM ?? navigatorLLM` 让 navigator 兼任；防火墙 allow/deny（`:302-314`）与步数/视觉开关（`:316-320`）灌进 browserContext；末了 `new Executor(...)`，`useVisionForPlanner: true` 硬编码（`:329`）。

`follow_up_task`（`:111-130`）不新建 Executor，而是 `addFollowUpTask` 追加再 `execute()`；已清理则报无法追加（`:126-127`）。端口断开（面板被关）在 `:259-264` 直接 `cancel()`——**面板关=任务死**是产品级决策。

## 五、设计决策

**单 Executor 无队列**：`task/manager.ts` 是 0 字节空文件，全仓无 import——任务管理寄生在 Executor 内存态与模块级变量上，"同时只跑一个任务，后来覆盖前面"。

**Validator 是文档幽灵**：AGENTS.md:85-87 仍宣称三 agent 架构含 "Validator"（AGENTS.md:62 亦然）；但 `event/types.ts:1-6` 的 `Actors` 枚举只有 SYSTEM/USER/PLANNER/NAVIGATOR，`agents/` 目录无 validator.ts，`index.ts:276` 还专门写清理 legacy validator 设置的兼容代码——三重证据表明 Validator 已删，验收职责由 planner 的 re-plan 循环吸收（见第二篇）。

**心跳保活**：`heartbeat`（`:93-96`）由 side panel 周期发送，实际是保活 service worker（MV3 SW 空闲 30 秒会被杀），非业务逻辑。

## 六、新人提示

改消息协议至少动三处：side panel 发送端、`index.ts:90` switch、消息类型定义，漏一处即静默失联。日志认前缀 `[background]`（`index.ts:22`）/`[Utils]`（`utils.ts:6`）。`task/manager.ts` 空壳别当 TODO 去填——填了反而与 Executor 职责冲突。注意 planner 可选而 navigator 必选的不对称：只配一个模型时它同时扮演两个角色，"计划质量差"先查是不是 navigator 在兼差。`state` 命令（`index.ts:158-172`）把当前页可点击元素打进日志，是调试 agent 的最好朋友。
