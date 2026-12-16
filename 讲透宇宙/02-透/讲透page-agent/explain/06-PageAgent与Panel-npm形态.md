# 06 · PageAgent 与 Panel：npm 形态（packages/page-agent/src/ + packages/ui/src/panel/）

## 一、角色定位

如果说扩展形态是「重装备」，npm 形态就是「轻步兵」：一行 `<script>` 或一次 `import` 把 GUI agent 塞进任意网页。PageAgent.ts 是「三合一」组装入口——core 的主循环、page-controller 的 DOM 操作、ui 的 Panel 界面在此汇合；demo.ts 是 CDN/书签栏的自执行演示入口；Panel.ts 是 668 行零框架的 vanilla DOM 悬浮控制台，npm 用户零 UI 代码即得完整交互。website 的 HeroSection 用同一个 npm 包在官网真跑任务，构成生态闭环。

## 二、内部结构

PageAgent.ts 仅 28 行：`export * from '@page-agent/core'` 把 core 全部符号再导出（PageAgent.ts:9），用户从 'page-agent' 一个入口拿到所有类型；PageAgentConfig 是两包配置的交集类型（PageAgent.ts:11）；构造函数 new PageController（enableMask 默认 true，PageAgent.ts:19）传给 super，再 new Panel 挂到 this.panel（PageAgent.ts:24-26）。

demo.ts 是 IIFE 演示入口：先 dispose 旧实例防书签栏重复注入（demo.ts:7-9），挂 window.PageAgent（demo.ts:12）；setTimeout 兜底 document 未就绪（demo.ts:21），读 script 标签 src 的查询参数 model/baseURL/apiKey/lang（demo.ts:27-32），无 currentScript 退回构建期环境变量（demo.ts:35-39）；实例化并 panel.show()（demo.ts:43-44）。vite.iife.config.js 把入口锁 demo.ts、格式锁 iife，cssInjectedByJsPlugin 让 CSS 随 JS 下发实现真单文件，四个 @page-agent/* 包 alias 进 bundle，define 编译期内联 LLM_* 环境变量。

Panel.ts 类注释钉死双区架构：历史列表直接渲染 agent.history（唯一事实源），顶栏显示瞬态 activity（Panel.ts:24-29）。构造函数给 agent 注入 onAskUser 回调（Panel.ts:71）、订阅 statuschange/historychange/activity/dispose 四事件（Panel.ts:84-87）。动作按钮随状态变形：running=停止■、否则=关闭X（Panel.ts:109-115）；activity 只写 pendingHeaderText（Panel.ts:143-169），450ms 轮询消费+淡出淡入动画（Panel.ts:480-540）。#askUser 以 Promise resolver 挂起等用户作答（Panel.ts:174-199）；任务结束后按 promptForNextTask（默认 true）追问下一条任务（Panel.ts:351-369）。#renderHistory 每次全量重拼 innerHTML（Panel.ts:568-585），五类事件映射 emoji 卡（Panel.ts:592-631）；cards.ts 的 createCard 是唯一模板、内容经 escapeHtml（cards.ts:18-33），CardType 五类（cards.ts:8）。types.ts 的 PanelAgentAdapter 是 Panel 对 agent 的全部期待：EventTarget 加七个成员（types.ts:30-76），Panel 不 import PageAgent。

## 三、外部连接

PageAgent.ts 依赖 @page-agent/core、@page-agent/page-controller、@page-agent/ui（package.json 同为 1.5.7 锁版）；Panel 反向依赖只有 PanelAgentAdapter 接口与 i18n。demo.ts 产物被 website 书签栏按钮消费（HeroSection.tsx:21-39 拼 javascript: URL 指向 CDN，双源 jsdelivr/npmmirror）；HeroSection 另一线动态 import('page-agent') 预载（HeroSection.tsx:61-64），handleExecute 检查实例存活后新建（HeroSection.tsx:72-99），传 interactiveBlacklist 排除自身 UI（HeroSection.tsx:74）与 getPageInstructions 提示（HeroSection.tsx:79-83）。Panel 的事件边即 agent 的 DOM 事件；ask_user 经 onAskUser 打到输入框。

## 四、数据流

书签栏线：用户把官网 ✨PageAgent 按钮拖进收藏夹，任意站点点击 → javascript: 动态插 `<script src=CDN?t=随机数>` → IIFE 执行 demo.ts → 读脚本 URL 参数（或内置演示 API）→ new PageAgent → panel.show() 弹悬浮条 → 输入任务 → Panel.#submitTask 调 agent.execute（Panel.ts:290-304）→ 每步 historychange 全量重绘卡片流、activity 经节流刷新顶栏 → ask_user 时 #askUser 挂起、输入框切作答模式 → done 卡片弹出，输入框再出现等下一条任务。官网线：点 Run → agent 在官网自身 DOM 执行「去文档页总结快速开始」，root 被拉黑所以点不到自己的 UI。

## 五、设计决策

28 行组装入口是刻意的极简主义：三包独立演进、Panel 甚至不认识 PageAgent（只认 7 成员接口，types.ts:21-23 注释明言解耦），PageAgent 只做粘合与 re-export，代价是 enableMask 默认值这类策略被写死在组装层。任务书称 Panel 用「shadow 隔离」，源码实证不成立：全文件无 attachShadow，隔离靠 CSS Modules 哈希类名 + z-index 2147483642 + data-page-agent-ignore 属性（Panel.ts:371-376）——后者把自己的 DOM 从自家页面提取器里排除，防 agent 自指操作；CSS Modules 防的是类名冲突，防不了宿主页全局样式渗透，是比 shadow DOM 弱一档的取舍，换来模板字符串直接 innerHTML 的简单性。双区架构把「做过什么」（history 持久）与「正在做什么」（activity 瞬态）分离，代价是全量重绘——长任务几百事件时是性能隐患；450ms 轮询+动画锁是高频 activity 打 DOM 的节流阀。demo.ts 双配置源（URL 参数优先、env 兜底）让同一 CDN 产物可演示可自定义。HeroSection 的 interactiveBlacklist 是防递归关键，没有它 agent 会点掉自己的输入框。

## 六、新人提示

给 Panel 加卡片类型：cards.ts 的 CardType 加一项 + Panel.module.css 加对应类 + Panel.ts:#createHistoryCards 加分支，漏一处卡片就没样式。改 agent 事件结构要同步 types.ts 的 PanelAgentAdapter：core 改 history 字段而接口没跟，Panel 会静默渲染空白。#askUser 的 resolver 在用户作答前一直挂着，dispose 只清 UI，agent 侧需自行中断。demo.ts 的 setTimeout 不是可省的装饰——document.currentScript 在延迟回调里会变 null，读参数必须在回调外先取。改包名要同步 vite.iife.config.js 的 alias 表，否则打进 bundle 的是 npm 旧版。调试 Panel 看 #page-agent-runtime_agent-panel 这个固定 id 的 DOM 节点。
