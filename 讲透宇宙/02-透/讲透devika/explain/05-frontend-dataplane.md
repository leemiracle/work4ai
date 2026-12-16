# 05 · ui/src/lib/ 数据平面与消息组件 — 前端的三个真 bug

## 角色定位
前端 SvelteKit SPA（3000 端口，ssr=false）的活性代码全在 lib/ 六文件 + 工作区组件。api.js/sockets.js/store.js 构成数据平面（REST 拉结构性数据、socket 收过程性推送、store 管选中态），MessageContainer/MessageInput 是对话流的出入口，EditorWidget/TerminalWidget/BrowserWidget 三面板把 agent 产物逐路可视化，布局由 resizable 原语族支持拖拽分栏。

## 内部结构
api.js（14 个 async 函数）按端点一一封装，顶部 `API_BASE_URL = import.meta.env.VITE_API_BASE_URL || getApiBaseUrl()`（api.js:26）在构建期注入后端地址，并导出共享 socket 实例；sockets.js 的 initializeSockets 注册六路事件：server-message 增量追加消息、agent-state 更新状态面板与终端、tokens 计数、inference 计时、info 通知、socket_response（握手回声，后端从不发）；store.js 12 个 writable store 管项目/模型/搜索引擎选中态与消息流。token.js 前端复刻 tiktoken cl100k_base（WASM，vite.config.js 专配 wasm 插件），与后端 /api/calculate-tokens 构成双实现。MessageInput 发送侧 DOMPurify 消毒 + HTML 转义；MessageContainer 把计划 JSON 解析成 checkbox 步骤列表渲染。

## 外部连接
REST 打后端十余个 /api/* 端点；socket 消费 emit_agent 的五路广播（agent-state/tokens/inference/code/screenshot）；构建期依赖 VITE_API_BASE_URL 环境变量（docker-compose 前端容器构建参数注入）；UI 原语依赖 L13 层的 shadcn-svelte 族（select/tabs/resizable/sonner）。

## 数据流
+page.svelte onMount 三连：联网检查 → /api/status 健康检查 → initializeSockets。用户输入 → MessageInput 消毒 → socket user-message → 后端流水线各环节广播 → 前端六路监听更新 store → 组件响应式重渲染：code 事件进 EditorWidget 重建 Monaco 文件树（MonacoEditor.js 动态 import + loader.init 懒加载，按扩展名 createModel 选语言高亮，coder 每发一个文件就重建全树），terminal_session 进 xterm.js（FitAddon 自适应列宽），screenshot 的 base64 贴 BrowserWidget（地址栏显示当前 URL）。ControlPanel 的三个手写下拉经 store 双向绑定项目/模型/搜索引擎，选中即写 store 供 execute-agent 请求体读取；页面卸载时 destroySockets 解绑全部监听防泄漏。

## 设计决策
(1) 双 tiktoken 实现（前端 WASM + 后端 API）——输入框旁实时计数不回传后端，代价是两份编码表要同步；(2) 手写下拉菜单（ControlPanel 的 getElementById + classList）而非用现成 Select 组件——同仓 L13 层明明有完整 select 族，属早期代码与组件库引入的时间差；(3) 消毒只做了发送侧，渲染侧裸奔（见下）。

## 新人提示
三个真 bug 定位：其一，MessageInput.svelte:54 发送条件误写 `isSending`（store 对象本身，恒 truthy），应为 `$isSending`——发送态判断失效；其二，渲染侧 MessageContainer.svelte:64 的 `{@html message.message.replace(...)}` 与 logs/+page.svelte:48/58 的 `{@html log}` 未消毒直插，后端消息/日志内容可注入 HTML（XSS 面在渲染端，发送侧的 DOMPurify 白做了）；其三，api.js:118 的 `/api/browser-snapshot` 对不上后端 `/api/get-browser-snapshot`。修 XSS 用 DOMPurify.sanitize 包渲染侧即可（发送侧已有依赖，零新增包）；改后端地址重新构建才生效（构建期注入非运行时读取，Docker 部署时改 compose 的 VITE_API_BASE_URL 构建参数）。
