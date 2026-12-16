# 06 · storage 与 side-panel UI

`packages/storage/`（base 三件 + settings 六店 + chat/profile/prompt，共 1741 行）与 `pages/side-panel/src/`（SidePanel.tsx 1194 行 + 四组件 + types 双文件）是 nanobrowser 的"持久层与门面"：前者用 createStorage 工厂把 chrome.storage 包成带订阅的响应式 store，后者是用户唯一界面。本篇讲透这套组合，并挖出 ACTOR_PROFILES 死档案、deleteSession 孤儿 key、i18n 双重拼写三处勘误。

## 一、角色定位

storage 包是纯数据层：`base/base.ts:59` `createStorage` 是唯一工厂，产出 `{get,set,getSnapshot,subscribe}`（`base/types.ts:13`）——正好是 React `useSyncExternalStore` 要的形状；六店、chat 会话库、profile、favorites 全由它生成。side panel 是纯展示层：不跑 agent，一切任务经 `SidePanel.tsx:306` `chrome.runtime.connect({name:'side-panel-connection'})` 长端口发给 background，事件流原路回来。

## 二、内部结构

createStorage 核心不到 100 行：`:64` storageEnum 默认 Local（`enums.ts:10` 四域 Local/Sync/Managed/Session）；`:65` liveUpdate 默认 false，开启则 `:149-157` 监听 onChanged 跨上下文同步；`:8` `const chrome = globalThis.chrome` 是 tailwind 构建环境防御；`:51-52` manifest 权限缺失即抛错；`:131-136` 创建即预热 cache 并 emit。六店全走 `Local + liveUpdate`：llmProviders（`:37` 键 'llm-api-keys' 注释明言向后兼容、`:12-13` apiKey/baseUrl、`:48` 特判 azure_openai_ 前缀、`:133` Ollama 默认 apiKey 'ollama'）；agentModels（`:37`，`getConfiguredAgents:85` **过滤 legacy 'validator' 条目**）；generalSettings（`:27` maxSteps 100/maxActionsPerStep 5/useVision false；`:58-62` useVision 开则强制 displayHighlights——截图依赖高亮坐标）；firewall（`:44` enabled 默认 true）；analytics（`:35` 默认 true、`:26` anon_ 随机 ID）；speechToText（`:29`）。chat 库按会话分键：`chat_sessions_meta` 索引（`history.ts:12`）+ 每会话 `chat_messages_<uuid>`（`:26`）+ `chat_agent_step_<uuid>`（`:31`），列表只读 meta 不载消息（`:49`）。

side panel 的 SidePanel.tsx 是单文件大组件：26-49 行集中声明 14 state 与 9 ref；`:150` `handleTaskState` 是事件→消息总路由（SYSTEM/PLANNER/NAVIGATOR 三活角色 + `:245` VALIDATOR 分支注释自认"legacy"）；`:552` `handleSendMessage` 分流 `/` 命令（`:560`）、历史会话只读阻断（`:566`）、新建 session 与 follow-up（`:614-630`）；`:358` 心跳 25 秒一次 `postMessage({type:'heartbeat'})` 防 MV3 service worker 30 秒闲置休眠，`:336` 收 heartbeat_ack。四组件：MessageList（`memo` `:3`，`:36` 按 `ACTOR_PROFILES[actor]` 取图标）；ChatInput（`:118` Enter 发送且 `!isComposing` 防输入法误触、`:141` 文件后缀白名单）；ChatHistoryList 与 BookmarkList 纯列表。

## 三、外部连接

storage 被 background（`index.ts:303-320` 灌 BrowserContext）、options 页、side panel 三方共享，liveUpdate 让 options 改配置 background 立即感知。side panel 对外通道两条：runtime 端口与 storage 直读。`types/message.ts:1` ACTOR_PROFILES 七档案（user/system/planner/navigator/**validator/manager/evaluator**）对接 `chat/types.ts:1` Actors 五值枚举——而后端事件源 `agent/event/types.ts:1-6` Actors **只有四值**：manager/evaluator 无任何枚举支撑，纯死档案（勘误一）；validator 档靠历史消息旧事件苟活（`:245` 分支），agentModels 侧还在清理其遗留配置——第五个 agent 被删的考古现场三方都有痕迹。

## 四、数据流

发一条任务：ChatInput Enter → `handleSendMessage:552` → 非 follow-up 则 `chatHistoryStore.createSession`（`history.ts:95`）拿 sessionId 存 state+ref 双份防竞态 → `appendMessage:128` 本地 push + `addMessage`（`history.ts:175` 先改 meta 计数再追加）落盘 → `setupConnection:299` 惰性建端口 → 发 `{type:'new_task', task, taskId, tabId}`。执行期事件进 `:309` onMessage → `handleTaskState` 决定 skip/displayProgress：NAVIGATOR 的 ACT_OK 平时跳过、仅 replay 时显示（`:235`）；progress 占位消息（`:25`）不入库（`:130`）。任务终态复位输入框（`:164-183`）。回放：`handleReplay:401` 查 `loadAgentStepHistory` → 新建会话 → 发 replay。渲染三态：null 转 spinner、false 显欢迎引导、true 才进聊天（`:1075/:1086/:1124`）。

## 五、设计决策

①**工厂+扩展方法**：createStorage 出基础四件，各店对象展开再包领域方法，零类继承零依赖。②**meta/消息分键**避免单巨型 key 全量重写。③**心跳 25s** 是 MV3 生存术：service worker 30s 无事件即死，端口心跳保活兼探测对端。④**progress 消息不入库**：视觉占位混入历史只会污染回放。⑤**勘误二**：`deleteSession`（`history.ts:160`）只 `set([])` 清空消息数组，`chat_messages_<uuid>` 的 storage key **永久残留**——clearAllSessions 同病，孤儿 key 只增不减。⑥**勘误三**：i18n 源语言仅 3 种（en/pt_BR/zh_TW），脚本文件名 `genenrate-i18n.mjs` 把 generate 拼成 genenrate，`package.json:17` script 名更拼成 "genenrate-i8n"（又少个 1）——双重拼写错误钉在构建入口。⑦**双匿名身份**：userStore 的 UUID（`user.ts:49` 懒生成）与 analytics 的 anon_ ID（`:26`）并存，互不相认。

## 六、新人提示

加设置项三步：types.ts 加字段、店加默认值与方法、options 加控件——liveUpdate 免掉刷新逻辑。改 UI 先读 `handleTaskState` 的 skip 矩阵，新事件态记得同步 `types/event.ts:22`。排查"消息没存上"先看 sessionId ref 是否为 null。ACTOR_PROFILES 新增角色必须先确认后端 Actors 枚举真有此值，否则重蹈 validator 覆辙。storage 键名是公开契约（'llm-api-keys' 这类历史名不敢改），动键名等于数据迁移。
