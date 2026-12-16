# 09 · 终端双子星：ui-tui 前端 + hermes-ink 渲染库

## 角色定位

这是 Hermes 的"terminal first"信仰所在，两层分工明确：`ui-tui` 是终端里的完整助理应用（React 写的 TUI，经 JSON-RPC 与 `tui_gateway` 对话），`packages/hermes-ink` 则是把 ink 6.8.0 fork 进仓深度魔改的自有渲染库——上游 ink 依赖 WASM 版 yoga-layout，而 hermes-ink 用一份**纯 TypeScript 移植的 Facebook Yoga** 替换了它，并补上了终端选区、滚动、鼠标命中、时钟上下文等上游没有的能力。图谱分两层收录：第 12 层"TUI 前端应用"（ui-tui/src，含 useMainApp/turnController/domain 等）与第 13 层"hermes-ink 终端渲染库"（packages/hermes-ink，约 35470 行总量的大头）。TUI 与桌面/Web 三前端共用同一 gateway 协议，但只有 TUI 拥有这层自研渲染底座。

## 内部结构

### ui-tui/src：应用层

- **app/ 目录是心脏**。`useMainApp.ts`（1123 行）是名副其实的 god-hook：75 处 React hook 调用（useEffect/useMemo/useCallback/useRef/useState）编织出整个主界面状态——启动恢复（`STARTUP_RESUME_ID`）、虚拟历史滚动（`MAX_HISTORY`/`WHEEL_SCROLL_STEP`）、git 分支提示、语音录制键解析、工具轨迹分组、面板 section 折叠。它不背负渲染，渲染在 `src/components/`（25 个组件：appLayout/streamingAssistant/markdown/todoPanel/skillsHub/textInput……）。
- **turnController.ts**（1010 行）：`TurnController` 类（turnController.ts:112 起，898 行类体）以 43 个方法独占"一个对话轮次"的全部状态机——消息生命周期（startMessage/recordMessageDelta/recordMessageComplete）、推理流（recordReasoningDelta/scheduleReasoning/pulseReasoningStreaming/closeReasoningSegment）、工具流（recordToolStart/recordToolProgress/recordToolComplete/completeTool）、中断（interruptTurn）、通知节流（showNotice/flushPendingNotice/clearNoticeTimer）、子代理（upsertSubagent）、内联 diff（pushInlineDiffSegment/recordInlineDiffToolComplete）。配套 `turnStore.ts`/`delegationStore.ts`/`overlayStore.ts` 等姊妹 store。
- **domain/ 纯函数区**（blockLayout/details/messages/paths/providers/roles/slash/usage/viewport）：把"消息如何折叠成块、路径如何缩写"等无副作用逻辑与 React 彻底分离，可独立测试。
- **hooks/ 五件套**：useCompletion/useGitBranch/useInputHistory/useQueue/useVirtualHistory——虚拟历史滚动有专门测试（wheelAccel.test.ts 138 行、virtualHistoryOffsetCache.test.ts 282 行）。
- **协议层**：`gatewayClient.ts` + `gatewayTypes.ts` + `protocol/`，与桌面端消费同一事件流。

### hermes-ink：渲染库层

`packages/hermes-ink`（包名 `@hermes/ink` 0.0.1，esbuild 打包 `src/entry-exports.ts`）：

- **ink/ 核心**：DOM（dom.ts）、渲染节流（log-update.ts）、双向文本（bidi.ts）、制表位（tabstops.ts）、超链接（hyperlinkHover.ts/supports-hyperlinks.ts）、鼠标命中（hit-test.ts）、按键解析（parse-keypress）、字符串宽度（stringWidth.ts/squash-text-nodes.ts）。组件族（components/）覆盖 ScrollBox、AlternateScreen、NoSelect、TerminalFocusContext、ClockContext、CursorAdvanceContext 等终端特化件。
- **native-ts/yoga-layout：Yoga 引擎纯 TS 移植**。2326 行的 index.ts 实现了 Facebook Yoga 的 flexbox 布局：`class Node`（index.ts:389 起 1938 行类体，98 个方法）涵盖样式设置/测量/_dirty 传播；`calculateLayout`（index.ts:841）入口调 `layoutNode` 递归（index.ts:942 函数起，至 L1672 让位给 `layoutAbsoluteChild`），L1279 与 L1484 两处递归调用分别处理主轴/交叉轴，L1873 是外部再入。enums.ts（112 行）携带 Yoga 特有的 `Errata`/`ExperimentalFeature`/`BoxSizing` 枚举——这是从 C++ 语义 1:1 对应翻译的印记。`ink/layout/yoga.ts:1` 直接从这份移植 import（`type Node as YogaNode`），再以 `YogaLayoutNode implements LayoutNode`（yoga.ts:55）适配进 ink 的抽象布局接口；index.ts 尾部还有 `getYogaCounters`（index.ts:928）计数器暴露给测试。
- **React Compiler 运行时手写采用**：组件源码直接 `import { c as _c } from 'react/compiler-runtime'`（Ansi.tsx:2），手写 `const $ = _c(12)` memo 槽（Ansi.tsx:39、364 两处不同槽宽）。这不是 babel 编译产物，而是人工按 React Compiler 规范写组件——配合 package.json 里的 `eslint-plugin-react-compiler` 保证规则不破。终端渲染路径上每个 Span 级重组件都要吃这套优化。
- **selection.ts：1143 行完整选区引擎**：`SelectionState`（selection.ts:19）+ startSelection/updateSelection/finishSelection（79/96/113）、词选择 `selectWordAt`（293）、URL 识别 `findPlainTextUrlAt`（329）、行选择（482）、键盘扩展 `extendSelection`（502）——终端里做鼠标文本选择（含跨行与双击语义）的全部数学。
- **no-op stub 设计**：`bootstrap/state.ts` 全文 9 行，`flushInteractionTime`/`updateLastInteractionTime`/`markScrollActivity` 三个函数体为空（state.ts:1-5），只有 `getIsInteractive` 真实检测 TTY。这是刻意的接缝：ScrollBox.tsx:6 导入并在滚动回调里调用 `markScrollActivity()`（ScrollBox.tsx:111），但库本身不记录交互时间——把"是否有人在使用"的判定权留给宿主应用覆盖或忽略，API 形状先占住。

## 外部连接

- **上游协议**：ui-tui 经 gatewayClient 连 tui_gateway（JSON-RPC over stdio/WS），事件类型与桌面端 `@hermes/shared` 同源。
- **对 Node API**：hermes-ink 只依赖 Node 内建（process.stdout.isTTY 等），无原生模块——这正是纯 TS Yoga 替换 WASM 的动机：消除 native/ WASM 加载问题，Termux/树莓派等边缘环境开箱可用。
- **对 React 19**：双方共享 react 19.2.4，hermes-ink 手写 compiler 槽与 ui-tui 的普通 hook 写法并存。
- **对终端模拟器**：AlternateScreen/选区/鼠标协议（hit-test + parse-keypress）面向 xterm/kitty/WezTerm 等现代终端能力面，退化路径在 supports-hyperlinks 等探测模块处理。

## 数据流

一个用户键入到屏幕更新的闭环：textInput 捕获按键 → useMainApp 的输入 handler（useInputHandlers）组装消息 → gatewayClient RPC → tui_gateway 跑 agent → GatewayEvent 流回 → `createGatewayEventHandler.ts` 分诊 → turnController.record* 系列更新 turnStore 的 nanostores atom → React 组件重渲染 → hermes-ink 的 dom.ts 构建 fiber 树 → yoga 布局（Node 树 calculateLayout → layoutNode 递归给每节点 x/y/w/h）→ log-update 做脏区节流 → stringWidth/bidi 处理每个字符单元 → ANSI 序列刷到 stdout。滚动交互反向：滚轮事件 → useVirtualHistory 计算窗口偏移 → markScrollActivity 占位调用 → ScrollBox 视口位移（内容仍在 DOM，靠布局裁剪）。

## 设计决策

1. **fork ink 而非上游贡献**：选区、滚动、AlternateScreen、时钟节流这些是 Hermes TUI 的硬需求，上游 ink 的抽象（如无鼠标选择）装不下；fork 后用 `@hermes/ink` 私有包名隔离，ui-tui 以 `file:./packages/hermes-ink` 本地依赖消费。
2. **纯 TS Yoga 替换 WASM**：布局引擎是终端渲染每帧的热路径，WASM 实例化在受限环境（Android/Termux）是已知坑；2338 行纯 TS 移植换取部署面全覆盖，代价是放弃 C++ 的极致性能——但终端 UI 的节点规模（千级）远不到需要它的程度。`getYogaCounters` 说明作者对性能有持续观测而非拍脑袋。
3. **手写 React Compiler 槽**：编译器尚未稳定到进构建链（rc.2），但 memo 槽模式已可手工获益——Span 级组件数量大（一条消息几十个），省下的调和成本直接体现在滚动帧率上。用 ESLint 插件守护手工规则不漂移。
4. **no-op stub 而非删除**：`markScrollActivity` 留空实现是"库先定契约、行为留给宿主"的模式，避免 ScrollBox 与宿主应用双向依赖。
5. **god-hook 换 god-component**：useMainApp 1123 行确实超重，但把状态编织集中在一个 hook、渲染全部下放组件，比拆成互相传 props 的十个组件在终端项目里更可维护——TUI 的状态天然高耦合（输入/滚动/会话/覆盖层互锁）。
6. **TurnController 43 方法类而非 reducer**：一个轮次的事件序列（delta→reasoning→tool→complete）有大量时序守卫（定时器、节流、pending flush），OO 封装比纯 reducer 更能隐藏这些机件；fullReset/interruptTurn 提供硬出口。

## 新人提示

- 调滚动问题先读 `__tests__/`（wheelAccel/virtualHistoryOffsetCache/virtualHistoryClamp 三个测试就是滚动系统的规格说明书）。
- 改布局相关 bug 时记住你面对的是 Yoga 语义（Errata/ExperimentalFeature 有实际行为差异），不是简化版 flexbox；对照 Facebook Yoga 文档比猜代码快。
- turnController 的方法名即事件名——从 gatewayTypes.ts 找到事件，再 grep turnController 同名方法，是理解一轮对话生命周期最快的路径。
- hermes-ink 的组件全部 `.js` 后缀 import（ESM 裸扩展名风格），从 ui-tui 引用时走包入口而非深路径。
- 手写 `_c(N)` 槽有严格规则（槽序即依赖序），改动 Ansi.tsx 这类组件前先读 react/compiler-runtime 的语义，乱动槽位比不用还糟。
- TUI 与桌面端不是复制关系：TUI 有选区/键盘流/终端转义这套独有复杂度，桌面有窗口/安装器那套——共享的只有协议层。
