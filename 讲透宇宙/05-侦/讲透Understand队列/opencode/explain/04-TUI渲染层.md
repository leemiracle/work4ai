# 04 TUI 渲染层：Prompt 编辑器、主题系统与键位 CommandMap

## 角色定位

TUI 层是 opencode 的门面，技术栈是 SolidJS（细粒度响应式）+ OpenTUI（终端渲染器），代码集中在 `packages/opencode/src/cli/cmd/tui/`。与 Web 前端同构：context 目录是"状态层"（sync/theme/route/event/sdk 等 21 个 context 文件），component 目录是"组件层"，routes 是"页面层"。本篇四个支柱：会话路由的组件树（routes/session/index.tsx，2409 行）、提示词编辑器（component/prompt/index.tsx，1812 行）、主题系统（context/theme.tsx，1251 行）、键位映射（keymap.tsx，273 行）。另有一个平行世界：`cli/cmd/run/` 目录的 `opencode run` 直交互模式，其控制面 RunFooter（run/footer.ts，895 行）是 split-footer 架构的独立实现。

## 内部结构

**Session 组件树**。routes/session/index.tsx:1115-1311 是渲染根：`PathFormatterProvider` → 自建 context.Provider（宽度/会话 ID/七个显示开关/providers/sync）→ 横向 box 分主列与 Sidebar。主列三层：scrollbox（stickyStart="bottom" 底部吸附，routes/session/index.tsx:1151-1152）内 `For each={messages()}` 按 Switch/Match 分派——revert 锚点面板（routes/session/index.tsx:1160-1219）、用户消息（routes/session/index.tsx:1223-1240）、assistant 消息（routes/session/index.tsx:1241-1247）；底部 flexShrink=0 区按优先级排 PermissionPrompt > QuestionPrompt > SubagentFooter > Prompt（routes/session/index.tsx:1253-1283），TuiPluginRuntime.Slot 以 replace 模式包裹 Prompt 允许插件整体接管输入区；Sidebar 宽屏常驻、窄屏以绝对定位遮罩呈现（routes/session/index.tsx:1288-1306）。状态来源是 `useSync()` 的响应式 store，会话切换时 createEffect 拉取远端 session 并 bootstrap 工作区（routes/session/index.tsx:251-289）。

**Prompt 编辑器**（component/prompt/index.tsx，实测 1812 行）。复杂度来自七类输入形态的合并：纯文本、文件附件、斜杠命令、@ 提及（文件/子代理/MCP 资源）、编辑器选区上下文、workspace 切换、粘贴图片。信号群在 prompt/index.tsx:137-232（inputTarget/dismissedEditorSelectionKey/auto/workspace*/cursorVersion 等 20 余个）。提交链 `submit`（prompt/index.tsx:997）→ 防重入守卫（prompt/index.tsx:999 注释：防原生 onSubmit 与 dispatch 竞态）→ `submitInner`（prompt/index.tsx:1013）：首行斜杠命令解析在 prompt/index.tsx:1164（`[command, ...firstLineArgs]` 拆分）。extmark 机制（prompt/index.tsx:724-832）把附件位置锚进编辑器虚拟文本，`restoreExtmarksFromParts` 在消息重入（编辑重发）时重建。粘贴三通道：文本 prompt/index.tsx:1232、输入框富文本 prompt/index.tsx:1266、附件 prompt/index.tsx:1326。配套模块：autocomplete.tsx（875 行，@ 与 / 的补全）、frecency.tsx（90 行，频率×新近度排序）、history.tsx（117 行，历史环）、stash.tsx（101 行，草稿暂存）。

**主题系统**（context/theme.tsx，1251 行）。现场清点：`import ... from "./theme/*.json"` 恰好 **33 条**（theme.tsx:6-38），注册进 `DEFAULT_THEMES`（theme.tsx:89-123）。叠加优先级在 `listThemes`（theme.tsx:135-145）：`defaults < pluginThemes < customThemes < system`——插件安装的主题可覆盖内置，用户目录 themes/*/theme.json 再覆盖，终端实测色生成的 system 主题最高。JSON 主题结构三层：$schema + defs 调色板 + theme 语义槽（50 项）。解析链 `resolveTheme` 处理 hex/引用/明暗变体/RGBA 混合；`generateSystem`（终端采样）+ `generateGrayScale`（10 级灰阶）+ `generateMutedTextColor`（WCAG 亮度公式）构成"无主题也能融入终端"的兜底。状态用 solid-js createStore 持有 themes/mode/lock/active（theme.tsx:154-160）。

**键位 CommandMap**（keymap.tsx，273 行）。核心抽象是 OpenTUI keymap 的 command 注册表：命令名（如 session.fork）到键序列的映射，TUI 各页面把命令注册进 keymap，快捷键与命令面板共用一份注册表。`createOpencodeModeStack`（keymap.tsx:41-88）实现模式栈——dialog 打开时 push 模式压栈，关闭 pop 恢复，用 `keymap.setData("opencode.mode", ...)` 驱动条件键位。键名别名表（keymap.tsx:100-105：enter→return 等）与 `expandKeyAliases` 展开器（keymap.tsx:107-114）兼容用户配置的口语键名。leader 键是定时序列（registerTimedLeader，keymap.tsx:205-209），超时由 `leader_timeout` 配置。`registerOpencodeKeymap`（keymap.tsx:196-227）装八个 addon：comma bindings、别名展开、基础布局兜底、leader、escape 清挂起序列、backspace 弹挂起序列、受管 textarea 层。`useCommandSlashes`（keymap.tsx:243-273）把注册表反向输出为斜杠命令清单——/rename 与 `session.rename` 键位是同一命令的两个入口。

**RunFooter**（run/footer.ts，895 行——现场 wc 实测，非旧口径）。`opencode run` 直交互模式的可变控制面：类声明在 run/footer.ts:161，公开方法 9 个（isClosed:307/onPrompt:315/onClose:322/event:334/append:453/idle:484/close:507/requestExit:516/destroy:520）。双通道设计：scrollback 侧 `append()` 把 StreamCommit 排进微任务合并队列再 flush（私有 queue/pending/flushing 字段，run/footer.ts:168-176），footer 侧 `event()` 经 eventPatch（run/footer.ts:110-158）把 14 类 FooterEvent 折叠成 FooterPatch 更新 SolidJS signal。视图族在 footer.view.tsx（761 行）按 view 类型切换 prompt/permission/question 三 body，命令面板/模型选择/子代理检视在 footer.command.tsx（778 行）。对照物是 TUI 路由的 footer.tsx（91 行）——只是个状态条：目录名 + LSP/MCP 计数 + 权限挂起数 + 断连时的 /connect 提示轮播（footer.tsx:27-50）。

## 外部连接

Prompt 提交经 SDK client 发往 server，事件回流走 `useEvent()` 的 SSE。主题被 TuiPluginRuntime 的 createThemeInstaller 用于插件主题安装。键位命令表与 routes/session/index.tsx 的 sessionCommandList（routes/session/index.tsx:451 起的 27 个 session 命令 + 全局 6 个滚动命令 routes/session/index.tsx:151-158 + 未聚焦 2 个 routes/session/index.tsx:160）对接——每条命令对象带 title/value/category/slash/run 六字段，命令面板与斜杠入口共用。RunFooter 与 TUI 不共享组件但共享协议（FooterEvent/StreamCommit 类型在 run/types.ts，325 行）。

## 数据流

主题：启动时静态 import 33 JSON + 扫描插件与用户目录 → listThemes 合并 → resolveTheme 解析引用与变体 → useTheme() 注入组件。键位：配置解析 keybinds → registerOpencodeKeymap 装 addon → 组件 useBindings("session.fork") 声明依赖 → 按键经模式栈过滤 → dispatchCommand 执行 run。编辑器：textarea 原生事件 → 信号更新 → extmark 同步（768）→ submit 组装 PromptInfo（input + parts）→ SDK → 历史环入栈。

## 设计决策

1. **命令注册表统一入口**：快捷键、命令面板、斜杠命令三者同源，避免三处清单漂移——这是 TUI 可发现性的根基。
2. **主题四级覆盖链**：内置 33 套只是缺省，插件与用户目录可逐级压制，system 主题从终端采样实现"零配置融入"。
3. **模式栈替代焦点管理**：dialog 嵌套时键位作用域由栈顶决定，避免了终端 TUI 常见的焦点错乱。
4. **Prompt 用 extmark 而非纯文本**：附件作为带锚虚拟文本插入，渲染与提交共享同一视图模型。
5. **RunFooter 微任务合并**：流式输出先入队再合并提交，把高频重绘压成帧级——TUI 与 run 模式各自演化出适配自身渲染器的节流策略。

## 新人提示

改 UI 先分清两个世界：tui/ 是常驻交互界面（SolidJS 全响应式），run/ 是单次直交互（信号 + 手动视图切换）。找某快捷键行为：先 keymap.tsx 看 addon，再到具体路由的命令清单找 run 函数。加主题不用改代码——放 `themes/<name>/theme.json` 即被 customThemes 收录；改内置色则动 theme/ 目录 JSON 的 defs 调色板。调试渲染性能看 RunFooter 的 flush 合并与 scrollbox 的 stickyScroll 两个点。Prompt 的 1812 行里 997-1230 是提交主链，读透它再读 extmark 恢复逻辑。所有显示开关（conceal/timestamps/details/scrollbar）都持久化在 kv store（index.tsx:221-233），改名要考虑迁移。
