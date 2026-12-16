# 05 · 扩展入口三世界与 sidepanel（packages/extension/src/entrypoints/）

## 一、角色定位

WXT 把扩展拆进三个执行环境，本目录是三个世界的门面：background.ts 是 Service Worker（全权限消息枢纽）、content.ts 是注入所有页面的 isolated world（页面脚本的代理人与安全闸）、main-world.ts 是主动注入页面主世界的桥（把扩展能力暴露成 window.PAGE_AGENT_EXT）。sidepanel/ 是第四块：扩展自己的 React 控制台。三世界靠 postMessage 双通道与 runtime.sendMessage 串联，对外协议由 packages/extension/docs/extension_api.md 文档化。

## 二、内部结构

background.ts 仅 36 行：装标签监听（background.ts:9）、首启生成 crypto.randomUUID 存为 PageAgentExtUserAuthToken（background.ts:13-18）、onMessage 按 TAB_CONTROL/PAGE_CONTROL 二分转发（background.ts:22-31）、setPanelBehavior 点图标即开侧栏（background.ts:35）。

content.ts 以 `<all_urls>`+document_end 全站注入（content.ts:7-9），先 initPageController 再做双 token 匹配：扩展侧 token 在 chrome.storage（isolated world 独占，content.ts:17-19），页面侧在 localStorage（content.ts:23），相等才暴露。exposeAgentToPage 维护单例 agent（content.ts:39），监听 PAGE_AGENT_EXT_REQUEST：execute 先查 running 拒并发（content.ts:58-69）、dispose 旧实例再新建（content.ts:75-77）、statuschange/activity/historychange 三事件回传为 PAGE_AGENT_EXT_RESPONSE（content.ts:81-118）、await 结果落定回传（content.ts:122-132）；stop 直通（content.ts:148-150）。

main-world.ts 注入页面主世界：闭包递增 id 配对请求与响应（main-world.ts:22-26）；execute 校验参数、注册按 id 过滤的一次性 message 监听，分发三个回调，收到 execute_result 才 settle 并移除监听（main-world.ts:38-77），随后广播 REQUEST（main-world.ts:79-95）；挂出 window.PAGE_AGENT_EXT 与版本号（main-world.ts:113-118）。

sidepanel 线：App.tsx 用可辨识联合 View 驱动 chat/config/history/history-detail 四视图（App.tsx:20-24），prevStatusRef 做 running→completed/error 边沿检测，恰在此刻 saveSession 落库（App.tsx:36-50）。useAgent.ts（在 agent/ 目录）首载从 chrome.storage 读 llmConfig/language/advancedConfig 并自动迁移遗留测试端点（useAgent.ts:48-65），config 变化即重建 MultiPageAgent 并订阅三事件（useAgent.ts:67-104）。cards.tsx 的 EventCard 按 step/observation/retry/error 分发、done 追加 ResultCard（cards.tsx:308-340），ActivityCard 渲染五态（cards.tsx:343-386），RawSection 折叠调试可 Copy System/User（cards.tsx:158-219）。ConfigPanel.tsx 每秒轮询取 token 供复制（ConfigPanel.tsx:57-76）。db.ts 是 idb 封装的会话层：by-created 索引（db.ts:29-31），listSessions 用 getAllFromIndex 再 reverse 倒序（db.ts:51-55）。

## 三、外部连接

content.ts → RemotePageController.content 与 MultiPageAgent（动态 import，content.ts:40）；background.ts → 两个 *.background.ts 处理器；main-world.ts 只依赖 @page-agent/core 类型；sidepanel 的 App → useAgent → MultiPageAgent（第 04 篇）、db.ts、cards。消息边全景：页面 JS ⇄ main-world（postMessage 双通道）⇄ content ⇄ MultiPageAgent（方法调用）；sidepanel ⇄ agent（DOM 事件）；SW ⇄ 所有环境。对外契约见 extension_api.md（第三方页 localStorage 提供令牌）。

## 四、数据流

第三方集成线：网页开发者从侧栏复制 token 写入 localStorage → 用户访问该页，content 注入、双 token 相等 → 动态加载 MultiPageAgent 并注入 main-world.js → 页面调 PAGE_AGENT_EXT.execute(task, config) → main-world 取新 id、广播 REQUEST → content 单例检查通过后 new MultiPageAgent 跑跨标签任务 → 事件以 RESPONSE+id 回传分发 → execute_result 到达时 Promise 落定。侧栏线：chat 输入 → useAgent.execute 清空 history 后调 agent.execute → historychange 驱动 EventCard 渲染、activity 驱动 ActivityCard → 结束边沿触发 saveSession 进 IndexedDB → history 视图倒序展示。

## 五、设计决策

双 token 匹配是第三方集成线的安全边界：扩展权限极大，extension_api.md 明言滥用伤隐私，故要求用户显式把 token 交给信任站点——chrome.storage 侧页面读不到，形成「扩展持秘密、页面出示对题」的握手。协议用「channel 名 + 递增 id」而非长连接：postMessage 是广播，页面内任何脚本都能听见，id 配对保证并发不错位。content 单例拒并发防互抢 currentTabId（content.ts:58）。配置放 chrome.storage 而非 React state：SW、侧栏、content 三环境共享同一真相。会话存 IndexedDB 而非 storage.local：历史含 rawRequest/rawResponse 体积大且有索引支持倒序；代价是 listSessions 全量载入再 reverse，会话多了会慢。局限：postMessage 通配 '*' 无来源校验，伪造 REQUEST 的风险被 token 握手前置挡掉；useAgent 重建 agent 依赖 cleanup 拆监听（useAgent.ts:98-103），忘拆即泄漏。

## 六、新人提示

改消息协议必须三处同步：main-world.ts 的 REQUEST 结构、content.ts 的 switch 分支、extension_api.md 与 @page-agent/core 类型包——第三方按文档编码，漏更即断兼容。动态 import('@/agent/MultiPageAgent')（content.ts:40）是刻意的按需加载，别改成顶层 import 让所有页面背上 agent 体积。useAgent.execute 里 setHistory([]) 手动清空是必须的——agent 实例被复用而非重建。调试三世界认前缀 [Background]/[Content]/[PageAgentExt]。db.ts 加字段要升 DB_VERSION 并写 upgrade 迁移，直接改 SessionRecord 会让老数据读不出。
