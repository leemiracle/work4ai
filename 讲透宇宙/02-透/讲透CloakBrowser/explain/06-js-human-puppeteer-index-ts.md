# js/src/human-puppeteer/index.ts — Puppeteer 版拟人层

## 角色定位

999 行，Puppeteer 版拟人层。`launch({humanize: true})` 时由 js/src/puppeteer.ts:99 调用 `patchBrowser`（index.ts:947）。与 Playwright 版（js/src/human/index.ts）互为镜像：同一套四层补丁链（page→frame→ElementHandle→browser），适配 Puppeteer API 面。文件头 index.ts:38 列九条专属适配：createCDPSession() 取代 context.newCDPSession(page)、select 取代 selectOption、无 dblclick（用 click({clickCount:2})）等。与 Playwright 版共用 human/config.js 与 human/mouse.js（index.ts:50）——行为核心单份、双框架适配器各一。

## 内部结构

**StealthEval**（index.ts:67）与 Playwright 版逐行同构（createWorld index.ts:83、两连重试 index.ts:97），唯一差别：会话来自 page.createCDPSession()（index.ts:78）。**CursorState**（index.ts:146）维持光标轨迹连续性。**isInputElementHandle**（index.ts:217）是本版独有升级：经 el.remoteObject()（index.ts:224）拿 objectId 直接发 `DOM.describeNode`（index.ts:226）判 input/textarea/contenteditable——全程**零 JS 执行**，连 isolated world 都不用；Playwright 版拿不到 remoteObject 只能 el.evaluate 兜底。**patchPage**（index.ts:256）：rawKb 把 sendCharacter 接进 insertText 槽位（index.ts:309），wheel 把 {deltaX,deltaY} 转 (dx,dy)（index.ts:298）；humanClickFn（index.ts:334）以 clickCount 分支实现双击（index.ts:358）；mouse.wheel 换 smoothWheel 平滑滚动（index.ts:457）、mouse.dragAndDrop 走贝塞尔（index.ts:470）、keyboard.press/down/up 插随机时延（index.ts:499）。**ElementHandle 补丁**收进主文件而非独立 elementhandle.ts：patchElementHandle（index.ts:543）劫持 page.$/$$/waitForSelector（index.ts:556），patchSingleElementHandle（index.ts:581）替换句柄全家桶（el.click index.ts:670、el.scrollIntoView index.ts:716、el.drop index.ts:774、el.dragAndDrop index.ts:804）+嵌套 $ 递归（index.ts:612）；公共辅助 moveToElement（index.ts:640）统一"滚入视野→取 box→判型→humanIdle→humanMove"。**patchFrames**（index.ts:839）与 patchBrowser（index.ts:947；双 context 方法名兼容 index.ts:967、targetcreated index.ts:987）。

## 外部连接

与 Playwright 版共享行为核心 config.js/mouse.js，自带专属 keyboard.ts（sendCharacter→insertText 适配；shift 符号走 CDP Input.dispatchKeyEvent，keyboard.ts:143）与 scroll.ts（page.viewport()，scroll.ts:96——Playwright 版用 viewportSize()）。两版间无 import 依赖，靠 RawMouse/RawKeyboard（index.ts:294）解耦；上游入口 puppeteer.ts:99。守护测试 js/tests/stealth.puppeteer.test.ts **2147 行/101 用例，全仓最大测试文件**，覆盖 StealthEval、shift 符号 CDP 路径、三层补丁，全 mock 无需真浏览器。

## 数据流

el.click()：moveToElement 先 _ensureCursorInit（index.ts:641）→humanScrollIntoView 滚入视野更新光标（index.ts:644；修 #129/#172 屏外元素，index.ts:639）→boundingBox 取盒→isInputElementHandle 判型（index.ts:656）→clickTarget→humanMove 贝塞尔→clickCount>=2 三段式双击（index.ts:681）。page.click 走 scrollToElement→humanMove→humanClick 主干。注意本版**无 actionability 模块**（Playwright 版有，human/index.ts:31；本版零引用）：可交互等待靠原生方法语义+boundingBox 为 null 回退原方法（origElClick，index.ts:678）兜底。frame 级是薄委托：frame.click 转调 page 级拟人方法（index.ts:868），与 Playwright 版完整实现（human/index.ts:667）对照。

## 设计决策

**为何 DOM.describeNode**：判型连 isolated world 求值都省掉，页面侧无痕；依赖 remoteObject 实现细节（index.ts:224），无法移植回 Playwright。**为何 frame 委托 page**：Puppeteer 的 frame 方法与 page 级同名同参，委托省掉一整层重复实现（测试注释钉死有意设计，stealth.puppeteer.test.ts:843）；代价见新人提示。**为何双击用 clickCount**：Puppeteer 无 dblclick API；真人双击=两次真实按压，raw.down({clickCount:2}) 保真事件语义。**为何 el.scrollIntoView 也补丁**（index.ts:716）：原生是瞬移滚动——强 bot 信号，替换成"加速→巡航→减速→过冲"滚轮序列（index.ts:711）。**为何双 context 方法名**：puppeteer#11834 改名（index.ts:966），双名挂钩覆盖 v21/v22+。**为何 focus 用 click**（index.ts:402）：程序化 focus 不产生鼠标事件；先判 isSelectorFocused，已聚焦免点击。

## 新人提示

两处勘误。①文件头 index.ts:45 声称 "ElementHandle prototype patching"，实现却是**实例级**——每个 el 设 _humanPatched（index.ts:591），全文件无 prototype，注释滞后于实现。②frame 薄委托边界：frame.click 委托 page.click（index.ts:874），而 page 级选择器在主 frame 查询——child frame 内元素可能在错误 frame 找选择器（推断：mock 测试未覆盖真实 iframe），跨 iframe 建议直接取句柄操作。另记：两版平行演化，共享 config.js/mouse.js 改一处双版生效，但各自补丁清单不自动同步；跑测试用 stealth.puppeteer.test.ts（vitest），改补丁签名先过它。

<!-- chars: 3480 -->
