# js/src/human/index.ts — Playwright 版拟人层主模块

## 角色定位

931 行的 js/src/human/index.ts 是 JS/TS 侧行为拟人层的 Playwright 版主模块。用户 `launch({humanize: true})` 时由 js/src/playwright.ts:111 调用其 `patchBrowser`（index.ts:904），把 Page/Frame/ElementHandle 交互方法替换为贝塞尔鼠标轨迹、带节奏的键入与平滑滚动。它解决指纹级隐身之外的**行为级隐身**：即使指纹完美，瞬移的光标、零间隔的键入仍是强 bot 信号。文件头注明修复 #110（index.ts:7）：DOM 读取弃 page.evaluate（主世界留痕）改用 CDP isolated world。它是 Python 拟人层的 TS 对偶：`_SyncIsolatedWorld` 在 cloakbrowser/human/__init__.py:60，机制同源。

## 内部结构

四层。**基础设施**：`StealthEval` 类（index.ts:58）管理 isolated world 生命周期——ensureCdp（index.ts:67）懒建 CDPSession；createWorld（index.ts:74）经 Page.getFrameTree+Page.createIsolatedWorld 建 world；evaluate（index.ts:93）带两次重试（导航致 context 失效时自动重建）；invalidate（index.ts:134）标记过期；getCdpSession（index.ts:139）复用会话给 shift 符号键入。CursorState（index.ts:149）三字段维持光标连续性。**查询**：isInputElement（index.ts:164）/isSelectorFocused（index.ts:201）都是 isolated world 优先、page.evaluate 兜底。**补丁**：核心 patchPage（index.ts:235）先存约 22 个原方法进 originals（index.ts:236）再逐个替换——13 个 page 级拟人函数（范式样板 humanClickFn index.ts:315）在 index.ts:554 统一挂回；mouse.move/click（index.ts:569）与 keyboard.type（index.ts:591）同样替换；helpers 挂在 page 上（index.ts:597）供下层复用。**传播**：patchFrames（index.ts:633）→patchSingleFrame（index.ts:667）补 13 个 frame 方法（含 dragAndDrop index.ts:828）；patchContext（index.ts:878）经 context.on('page')（index.ts:883）自动补新页；patchBrowser（index.ts:904）挂钩 newContext/newPage（index.ts:909/916）。

## 外部连接

模块是纯编排器，行为来自兄弟模块：config.js 的 resolveConfig/mergeConfig/rand（index.ts:26）；mouse.js 的 RawMouse/RawKeyboard/humanMove/humanClick/clickTarget/humanIdle（index.ts:27）——Raw 接口注入原始输入通道（index.ts:279），贝塞尔核心与框架解耦；keyboard.js 的 humanType（index.ts:28）；scroll.ts（index.ts:29）；actionability.ts 的 ensureActionable 与检查常量组 CHECKS_CLICK/HOVER/INPUT/FOCUS/CHECK（index.ts:31）。最重的协作在 elementhandle.ts（541 行）：patchPage 末尾调 patchPageElementHandles（index.ts:620），令 page.$/$$/waitForSelector 返回拟人句柄；patchSingleElementHandle（elementhandle.ts:84）是全仓最大单补丁，句柄交互方法与嵌套 $ 递归替换。守护测试 stealth.test.ts（1167 行/48 用例）+ humanize.test.ts（1601 行/96 用例），全 mock 无需真浏览器。

## 数据流

以 page.click("#btn") 为例：闭包先 ensureCursorInit（index.ts:293，首用时随机初始光标）→ mergeConfig 合并调用级 human_config → ensureActionable（CHECKS_CLICK）等可交互 → 可选 humanIdle 模拟动作间停顿 → scrollToElement 平滑滚到目标并带回新光标坐标与 box → isInputElement 决定点击偏置 → clickTarget 算落点 → checkPointerEvents（带 stealth 通道）确认落点不被遮挡 → humanMove 贝塞尔移动 → humanClick 按压。键入路径 humanTypeFn（index.ts:415）：field_switch_delay 停顿→内部复用 humanClickFn 且 `_skipChecks: true`（index.ts:424 防重复检查）→ensureCdp 拿 CDP 会话→humanType（shift 符号走 Input.dispatchKeyEvent 保 isTrusted=true）。导航是关键失效点：humanGoto（index.ts:303）完成后 stealth.invalidate()（index.ts:309）作废 isolated world，并重跑 patchFrames（index.ts:310）覆盖新 frame 树。光标状态经闭包 cursor 穿针引线，相邻动作间不瞬移。

## 设计决策

**StealthEval 为何必要**：page.evaluate 在页面主世界执行——Error.stack 泄露 `eval at evaluate` 字样，页面 monkey-patch querySelector 即可感知探测（index.ts:52 注释自述）；isolated world 的执行上下文对页面 JS 不可见。**为何导航后失效重建**：execution context 随文档销毁，evaluate 两连失败即重建（index.ts:98）比每次重建便宜。**为何光标连续**：真人光标有物理轨迹，跨动作瞬移是 Playwright 默认行为的死穴；初始位置也随机（index.ts:610）。**为何 _skipChecks 内部旗标**：fill=点击+清空+键入的组合，每步都跑完整 actionability 既慢又重复。**为何 clickTarget 区分 input**：人点输入框落点偏文字区、点按钮偏中心——细节即拟人。**为何每页独立 CursorState**（patchContext 每次 new，index.ts:879）：多标签页各自维护轨迹，避免跨页坐标串台。**为何 goto 也补丁**：导航是 isolated world 与 frame 补丁的共同失效事件，须在此重建。

## 新人提示

调试先看 `(page as any)._original`（index.ts:261）：所有原方法都在，可随时旁路拟人层复现问题。补丁是**实例级**替换不是原型级，只对 humanize 之后经补丁链拿到的对象生效。elementhandle.ts 的 isInputElementHandle（elementhandle.ts:38）在 Playwright 下拿不到 Puppeteer 式 remoteObject（注释自认 elementhandle.ts:46），实际总走 el.evaluate 兜底——"句柄判型零 JS 执行"是 Puppeteer 版独有，本版没有。frame 级 dragAndDrop（index.ts:828）内部的 page.mouse.move 本身已被补丁（index.ts:569），等于二次贝塞尔，别再叠人工 move。改方法清单时同步文件头注释（index.ts:12）与 humanize.test.ts，漏改即测试红。

<!-- chars: 3480 -->
