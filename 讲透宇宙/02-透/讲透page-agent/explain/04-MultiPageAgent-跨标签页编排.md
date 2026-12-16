# 04 · MultiPageAgent 与跨标签页三件套（packages/extension/src/agent/）

## 一、角色定位

这个目录是浏览器扩展形态的「多标签页 agent 大脑」。npm 包里的 PageAgent 只能操作单个注入页面，扩展形态要做跨标签页任务，就需要三样 npm 形态没有的东西：管理标签页的 TabsController、远程控制页面的 RemotePageController、暴露给 LLM 的三个标签页工具 tabTools。MultiPageAgent.ts 是总装车间，把它们组装进 PageAgentCore（主循环在 core 包）。每个控制器拆成两三个文件——agent 侧门面 + background 侧代办 + content 侧执行——是扩展「权限分层」的直接产物。

## 二、内部结构

MultiPageAgent.ts 仅 96 行。detectLanguage 用 navigator.language 判 zh/en（MultiPageAgent.ts:9）；构造函数依次 new TabsController、new RemotePageController、createTabTools（MultiPageAgent.ts:22-24），四个生命周期钩子传入 super（MultiPageAgent.ts:46-94）：onBeforeTask 初始化标签控制器并启动 1 秒心跳定时器写 storage（MultiPageAgent.ts:55-59）；onBeforeStep 每步前 waitUntilTabLoaded 等当前标签加载完（MultiPageAgent.ts:77-80）。系统提示词按语言替换占位符，把 system_prompt.md:13 的 `**English**` 换成 `**中文**`（MultiPageAgent.ts:29-32）。

RemotePageController.ts 是约 18 个方法的 agent 侧门面（RemotePageController.ts:28）。getBrowserState（RemotePageController.ts:60）先查 URL 是否允许注入，不允许就返回占位空页（RemotePageController.ts:69-76），最后把 summarizeTabs 的标签表拼进 header（RemotePageController.ts:85-86）——LLM 始终看得见「我有哪几个标签」。七个 DOM 动作走 remoteCallDomAction 统一出口（RemotePageController.ts:151），clickElement 后固定睡 1 秒防导航竞态（RemotePageController.ts:119-120）。showMask/hideMask/dispose 是空方法（RemotePageController.ts:144-149），遮罩显示权反转给了 content 脚本；isContentScriptAllowed 拦受限 scheme。

TabsController.ts（357 行）维护标签清单、tabGroupId、currentTabId。init 记录初始标签并挂 TAB_CHANGE 监听（TabsController.ts:47-114）；openNewTab 建标签组、命名 `PageAgent(任务)`、随机着色（TabsController.ts:161-172）；closeTab 禁止关初始标签（TabsController.ts:206-208）；summarizeTabs 输出 markdown 表（TabsController.ts:263-276）；waitUntilTabLoaded 在 4 秒内轮询至 complete（TabsController.ts:278-287）。tabTools 的 createTabTools 返回 open_new_tab/switch_to_tab/close_tab 三个 zod 工具（tabTools.ts:24-73）。

## 三、外部连接

依赖 @page-agent/core 的 PageAgentCore 与 @page-agent/page-controller 的 PageController。消息边三组：① PAGE_CONTROL：agent 门面发消息，SW 的 handlePageControlMessage 转投 chrome.tabs.sendMessage（RemotePageController.background.ts:26-43），content 侧白名单 + getMethodName 做 snake_case→方法名映射（RemotePageController.content.ts:103-132）。② TAB_CONTROL：TabsController 交给 SW 的 handleTabControlMessage（TabsController.background.ts:12）操作 chrome.tabs/tabGroups，open_new_tab 以 active:false 后台开页（TabsController.background.ts:52）。③ TAB_CHANGE：SW 的三个 tabs 监听广播回来维护缓存（TabsController.background.ts:123-160）。消费方见第 05 篇。content 侧另有 500ms 轮询读 storage 判遮罩（RemotePageController.content.ts:27-55）。

## 四、数据流

以「开三个购物站比价」为例：LLM 调 open_new_tab → tabTools → TabsController.openNewTab → SW chrome.tabs.create → TAB_CHANGE created 回填 tabs 数组 → 建组着色 → waitUntilTabLoaded → switchToTab 写 storage.currentTabId（TabsController.ts:237）。目标标签的 content 轮询发现 currentTabId 等于自己的 myTabId 且心跳新鲜（2 秒阈值，RemotePageController.content.ts:30-35），弹出遮罩。LLM 调 getBrowserState，请求经 SW 转发到该标签的 PageController，返回内容前拼着全标签清单表。比完 switch_to_tab 回初始标签汇总，close_tab 清理。

## 五、设计决策

核心一条钉在 TabsController.ts:21-22 注释：「no chrome apis. call sw for tab operations」——agent 宿主可能是 sidepanel（有权限）也可能是 content script（无 tabs 权限），统一走 SW 代理让同一份代码双宿主可用，代价是每操作多一跳消息。心跳机制（MultiPageAgent.ts:37-43 注释）是诚实的工程绕道：sidepanel 关闭时 unload 不可靠、isAgentRunning 可能永远卡 true，作者又不愿用生命周期难预测的 SW 长连接，于是「每秒写心跳 + content 侧 2 秒判失联」兜底。clickElement 后睡 1 秒是朴素竞态规避：点击可能触发导航，不等的话后续操作会打在死页上。受限页面拦在 DOM 动作层并提示 LLM 自己 open_new_tab（RemotePageController.ts:156-162）。局限：4 秒加载超时对慢 SPA 偏短，complete 不代表渲染完；标签信息靠事件缓存，丢失才回源。

## 六、新人提示

加新 DOM 动作要改三处：RemotePageController.ts 加方法、content 侧 switch 白名单（RemotePageController.content.ts:71-81）加 case、getMethodName 加映射；SW 透传不用动，漏白名单会得到 Unknown PAGE_CONTROL action。waitUntil 的 error 参数有二义性：传了超时 reject，不传 resolve false（TabsController.ts:346-351）。storage 键 currentTabId 是遮罩判据，改名会让遮罩永不出现。TabsController 用 EventTarget 的 dispose 事件解绑 TAB_CHANGE 监听（TabsController.ts:116-118），新全局监听记得挂进同一条清理链。
