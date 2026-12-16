# page-agent 上手指南（ONBOARDING）

> 仓库：alibaba/page-agent（本地 /usr-data/data2/repos/agent-repos/agent-projects/page-agent，commit e27d1fb5）
> 形态：npm workspaces 七包 monorepo（TypeScript+Vite），一个「活在网页里的 GUI Agent」框架
> 图谱：431 节点 / 695 边 / 14 层 / 16 步 tour，fingerprints 212 文件基线

## 1. 这个项目是什么

page-agent 的自我定位写在 README 第一屏（README.md:10）：**The GUI Agent Living in Your Webpage**——纯前端实现的浏览器自动化 agent，三个反直觉立场决定全部架构：

1. **不截屏**。不用视觉多模态，而是把 DOM 序列化成带索引文本（「文本 DOM」路线）喂给 LLM——心脏是 `packages/page-controller/src/dom/dom_tree/index.js`（1706 行），从 browser-use 0.5.9（d51b6e73）移植，文件头 `@match 0.5.9 d51b6e73...`（dom_tree/index.js:4）与 30 处 `@edit` 标记完整保留移植现场。
2. **住在页面里**。核心形态是 npm 包，页面自己引入（CDN 一行），agent 跑在页面 JS 环境里，自带悬浮 Panel，不需要浏览器扩展。
3. **自带 LLM**。任何 OpenAI 兼容端点都能接（`packages/llms`），供应商无关。

可选的 Chrome 扩展（`packages/extension`）升级为跨标签页多页任务；官网（`packages/website`）首页内嵌真跑的 live demo。

## 2. 工程骨架：七包 monorepo 与 1.5.7 锁版

根 package.json 声明 workspaces 七包，顺序即依赖拓扑（package.json:6-14）：page-controller → ui → llms → core → page-agent → extension/website。内部包依赖版本**全部锁 1.5.7 同版**——来源是 `scripts/sync-version.js`（144 行）作为 npm version 钩子（package.json:34）自动执行：发版时把根版本写入所有包并改写内部依赖引用，非手工维护。

质量链：husky 双钩子（lint-staged+commitlint）+ 三条 GitHub Actions（ci 全量 lint+build、deploy-demo 发 Pages、release 按 tag npm publish --workspaces）。给编码助理的指令在 AGENTS.md。

## 3. 核心三层架构与依赖链

从下往上（详见 docs/introduction/overview/page.tsx 的图解）：

- **llms（`packages/llms`）**：依赖链最底层。`types.ts` 的 `LLMClient` 接口是供应商抽象点；`OpenAIClient.ts` 走 OpenAI 兼容 chat/completions；`errors.ts` 的 InvokeError 按 `isRetryable` 分类，被 `index.ts` 的 withRetry 指数退避消费。细节：`customFetch ?? fetch` 必须 `.bind(globalThis)`（llms/src/index.ts:24）。
- **page-controller**：DOM 感知与动作执行，**与 LLM 完全解耦**。`PageController.ts`（425 行）暴露五类全异步动作——全异步是为了让扩展形态把调用转发到别的 tab（见第 6 节）。
- **core**：ReAct 编排引擎 `PageAgentCore.ts`（638 行）。
- **page-agent**：npm 主包，`PageAgent.ts` 仅 28 行——继承 PageAgentCore、组装 PageController+Panel（PageAgent.ts:14-27），`export * from '@page-agent/core'` 让高级用户只用前两者自建 UI。
- **ui / extension / website**：三个消费端。

## 4. Agent 循环内幕：ReAct、双信息流、宏工具

`PageAgentCore.execute()` 主循环（PageAgentCore.ts:195-348）是全仓最重要的 150 行：

- **observe**：`getBrowserState()` 取 DOM 文本态（:241）；`#handleObservations`（:510-547）注入系统观察——累计等待 ≥3 秒警告（:512-516）、URL 变化检测（:519-524）、剩余 5/2 步收尾警告（:527-536）。
- **think**：`#packMacroTool()`（:359-442）把**所有工具打包成一个 union schema 宏工具**，description 就是 "You MUST call this tool every step!"（:377），强制 LLM 每步同时产出 `evaluation_previous_goal / memory / next_goal` 反思三件套 + `action`——把 browser-use 的状态记忆机制翻译成 function calling 的关键一招。
- **act**：宏工具 execute 里分发真工具、emit `executing/executed` 活动（:409-426），`done` 即任务终点（:299-311）。

**双信息流**（类注释 :49-58）：`history` 是持久记忆进 LLM 上下文；`activity` 是瞬态 UI 反馈不进上下文。`#assembleUserPrompt`（:549-617）对 history 还是**选择性的**——error 事件只给 Panel 渲染、刻意排除在 LLM 上下文外「避免瞬态错误污染推理」（:596-598）。

system_prompt.md（153 行）是行为契约单一事实源，旁边 .prettierignore 专门保护它不被格式化——**prompt 格式即语义**。语言切换是运行时正则替换（:447-459）。LLM 输出六类格式病由 `utils/autoFixer.ts` 兜底修复后再过 zod 校验。

## 5. DOM 感知线：browser-use 移植现场

`dom_tree/index.js` 的移植修改集中在头部 13 条 `@edit` 清单（:8-20）：黑白名单、可调透明度、直接 DOM 引用、`input.checked` workaround、去 xpath、`extra` 字段、可滚动检测、`data-browser-use-ignore`、过滤 0 面积 rect、排除 aria-hidden 等。上层门面 `dom/index.ts` 的 `flatTreeToString` 把树序列化成 LLM 可读带索引 HTML，`newElementsCache`（WeakMap，dom/index.ts:36）做跨步新元素检测只报增量；`DEFAULT_VIEWPORT_EXPANSION = -1`（dom/index.ts:18）意为全页不限制（注释自述实际只有 -1/0 两档有意义）。

动作侧 `actions.ts` 的输入兼容机制要澄清：**不是逐字符，而是取 HTMLInputElement/HTMLTextAreaElement 原型链上的原生 value setter 一次性整段赋值**（actions.ts:92-102）再补发合成 input 事件——React 受控组件兼容的实质是绕过 React 对 value setter 的劫持；`patches/react.ts` 给 #root 等根容器打非交互标记防事件代理误判；`patches/antd.ts` 的 `fixAntdSelect 目前是空壳**（遍历被注释）——antd Select 抓不准是已知现状。执行期间 `SimulatorMask.ts` 全屏拦截七类用户事件+ai-motion 动效+自绘虚拟光标：用户看得见 agent 在干什么但插不进手。

## 6. 扩展形态：三世界桥与跨 tab 编排

WXT 框架下三个执行环境（WXT 的 world 划分，不是营销词）：

- **background.ts**（Service Worker）：按消息类型分发到 TAB_CONTROL/PAGE_CONTROL 处理器，首启生成用户 auth token。
- **content.ts**（isolated world，<all_urls>）：初始化远程页控制器；**双 token 匹配**（扩展 storage 的 token + 页面 localStorage 的 token 相等，content.ts:20-31）后才把 MultiPageAgent 经 postMessage 暴露给页面——这是「外部触发任务」能力的安全闸。
- **main-world.ts**：页面侧执行桥，按递增 id 匹配请求/响应。协议文档是 `packages/extension/docs/extension_api.md`（226 行）。

跨 tab 核心是 `MultiPageAgent.ts`（96 行）：组装 TabsController+RemotePageController+tabTools 注入 PageAgentCore（:22-24）。`RemotePageController` 三件套（agent 侧 18 方法门面 / SW 代理 / content 适配层）把 DOM 操作经消息转发到当前 tab 执行——第 3 节的全异步设计在此兑现。两个工程细节：sidepanel 关闭时 unload 不可靠，任务期 1s 心跳写 storage 兜底（:37-59）；每步前 `waitUntilTabLoaded` 确保 tab 加载完（:77-80）。

## 7. UI 线：Panel 与 sidepanel

npm 包默认 UI 是 `packages/ui` 的 `Panel.ts`（668 行 vanilla DOM，零依赖零 peer）：**历史列表（agent.history 唯一事实源）+ 顶栏瞬态活动**双区架构（Panel.ts:18-29）；样式隔离不用 shadow DOM 而是靠 CSS Modules 哈希类名+顶层 z-index，并给自己打 `data-browser-use-ignore`/`data-page-agent-ignore` 属性把 Panel 从 agent 自己的页面提取器中排除、防自指操作（Panel.ts:371-376）；任务完成后可直接追问下一条任务。

扩展 sidepanel 是 React 线：`useAgent.ts` 读 chrome.storage 配置实例化 MultiPageAgent、订阅 status/activity/history 三事件；`App.tsx` 四视图路由；`cards.tsx` 12 种事件卡；`db.ts` 用 idb 封装 IndexedDB 做会话持久层。

官网是 React+Vite+Tailwind+shadcn+magic-ui 动效族，路由库是 **wouter**（router.tsx:2；批分析曾误记 react-router，源码实证勘误）。首页 HeroSection live demo 是 eat-your-own-dog-food 极致：动态 `import('page-agent')`（HeroSection.tsx:62）、在官网 `new PageAgent(...)` 用演示 LLM 真执行任务（:72-101）。演示模型两端不同：官网 flash（website constants.ts）、扩展端 plus（extension constants.ts）。

## 8. 上手路径与已知坑

**改动从哪进**：换模型供应商 → 只动 `packages/llms`；改 agent 行为 → `system_prompt.md` + `tools/index.ts`；改页面感知 → `page-controller/src/dom`；加 UI → 三个消费端各改各的。

**本地跑起来**：`npm install` 后 `npm run dev:demo`（5174 演示服务）/ `npm run dev:ext`（扩展 WXT dev）/ `npm start`（官网）。发版走 `npm version patch`，sync-version.js 自动同步七包。

**已知坑（源码实证）**：
- antd Select 类组件抓不准：fixAntdSelect 空壳（patches/antd.ts）。
- 复杂验证码/跨域下载是明确能力边界（docs/introduction/limitations）。
- LLM 格式病高发先看 autoFixer 六类兜底再考虑换模型（troubleshooting「格式错误」节）。
- website 的 `src/components/ui` 由 shadcn CLI 生成，子仓 AGENTS.md 钉版「不得手改」。
- dom_tree/index.js 向上游同步改动时顺着 `@edit` 标记核对，别冲掉本地化修改。

**进一步阅读**：docs/advanced/page-agent-core（456 行最深 API 文档）、extension_api.md（对外触发协议）、explain/ 目录六篇精讲。
