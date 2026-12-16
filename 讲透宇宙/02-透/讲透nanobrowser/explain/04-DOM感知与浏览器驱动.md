# 04 · DOM 感知与浏览器驱动

`chrome-extension/public/buildDomTree.js`（1505 行，不走构建链直出 public/）加 `src/background/browser/` 四件加 `browser/dom/` 五件套，构成 nanobrowser 的"眼睛与手"：前者在页面上下文把 DOM 转成 LLM 可读的可交互元素树，后者是 browser-use BrowserContext/Page 的扩展移植。本篇讲透全链，并挖出 turn2Markdown 死通道等三处勘误。

## 一、角色定位

感知侧 `buildDomTree.js:1` 把 `window.buildDomTree` 挂到目标页面，递归产出 `{rootId, map}` 扁平节点表（`:1504`）；background 侧 `dom/service.ts:112` `_buildDomTree` 管注入与缝合，`dom/views.ts:210` `clickableElementsToString` 序列化成 `[index]<tag>text />` 喂 LLM。驱动侧 `context.ts:15` `BrowserContext` 管标签页生命周期，`page.ts:61` `Page` 封装 puppeteer 附加态。selectorMap、iframe error 属性等概念是 browser-use 直系血统。

## 二、内部结构

buildDomTree.js 分四层。**缓存层**：`:19-28` `DOM_CACHE` 用 WeakMap 缓存 rect/computedStyle（getComputedStyle 是热路径）；外加 `:105` xpathCache。**判定层**：`isElementVisible`（`:525`）查 offset 尺寸与 visibility/display；`isInteractiveElement`（`:541`）先查 computed cursor（`:551`），`:613` 注释自曝"Genius fix for almost all interactive elements"——光标策略优先于标签白名单（`:617`）；`isTopElement`（`:790`）elementFromPoint 中心命中，`:836` 特判 ShadowRoot 上溯。**高亮层**：`highlightElement`（`:125`）建 `playwright-highlight-container`（`:102`，zIndex 2147483647）画框+序号；`:14` `doHighlightElements=true` 写死——总是画、`showHighlightElements` 只切 display（`:153`），避免二次布局。**遍历层**：`buildDomTree`（`:1238`）递归带 MAX_DEPTH=100（`:1235`）与 visitedNodes WeakSet（`:1240`）防环；iframe 同源直通（`:1422`）、跨源异常写 `error` 属性留缝合（`:1454`）；shadowRoot（`:1464`）与 contenteditable/TinyMCE（`:1437`）各有分支；`:1391` ARIA menu 容器绕过 isTopElement 直判交互。

dom/ 侧：`raw_types.ts:44` `BuildDomTreeResult`；`views.ts:56` `DOMElementNode` 重建强类型树，`enhancedCssSelectorForElement`（`:449`）做 XPath→CSS（`:375`）；`clickable/service.ts:19` 显式栈迭代遍历（防深 DOM 栈溢出），`hashDomElement`（`:50`）三路 SHA-256 哈希，但 `:110` `_hashString` 是恒等函数——"组合哈希"名不副实；`history/service.ts:27` 三哈希全等才认跨步匹配。

## 三、外部连接

`context.ts:18` `_attachedPages: Map<number, Page>` 为 tab→Page 唯一登记簿；`page.ts:2-9` import `puppeteer-core/.../puppeteer-core-browser.js` 浏览器版构建；`util.ts:18` DANGEROUS_PREFIXES 无条件拉黑 chrome://、javascript:、data: 等九前缀（防火墙关了也拦）；`views.ts:81` 定全部缺省。上游是 agent 层：navigator 调 `context.getState`（`context.ts:339`），executor 调 page 动作方法；`page.ts:1027` `locateElement` 是感知→执行枢纽——沿 parent 链收集 iframe 祖先（`:1044`）逐层 contentFrame() 下降，CSS 失败退 XPath。

## 四、数据流

一次感知：`page.getState`（`page.ts:341`）→ `waitForPageAndFramesLoad`（`:1561`）→ `_updateState`（`:378`）先 `evaluate('1')` 探活、失活重取 page（`:382`）→ `_buildDomTree`（`dom/service.ts:112`）：`isNewTabPage`/chrome:// 短路返回最小树（`:121`）；`injectBuildDomTreeScripts`（`:596`）经 `scriptInjectedFrames`（`:582`）做按 frame 差量幂等注入；主 frame executeScript（`:138`）后 `_visibleIFramesFailedLoading`（`:388`）筛出带 error 且可见的 iframe，有则 getAllFrames 枚举（`:171`）、`constructFrameTree`（`:212`）逐 frame 重跑并续编号（`:253`），`_locateMatchingIframeNode`（`:335`）四元组匹配缝回（`:291`）；`_constructDomTree`（`:408`）两遍法建树并填 selectorMap（`:425`）。**isNew 标记**：`page.ts:349-369` 同 URL 新旧两树各取 clickable 哈希集，增量元素序列化为 `*[index]`（`dom/views.ts:265`）。

## 五、设计决策

①**光标优先判交互**——`:541` 头注释自曝试过 event listeners 等 fancy stuff，computed cursor 最稳。②**高亮常画不常显**（`:14`）：隐藏仅切 CSS。③**两级锚定**：highlightIndex 面向 LLM、xpath+CSS 面向执行端。④**iframe 两段式**：同源直通优先，异常才按 frameId 重跑缝合。⑤**勘误一**：`dom/service.ts:38-39` 声明 `turn2Markdown`/`parserReadability` 且 `:53`/`:74` 真实调用，但**全仓无定义无注入**——grep 仅剩 builder.ts:340 注释引用；此二者是 browser-use 血统的死通道，一调必抛错。⑥**勘误二**：`views.ts:70` JSDoc 写 `@default 'https://www.google.com'`，`:91` 实值 `about:blank`。⑦**勘误三**：`clickable/service.ts:133` ClickableElementProcessor 注释明言 backward compatibility，是兼容壳。

## 六、新人提示

改交互判定先读 `:541-700`（注释掉的失败尝试是决策史）；新增 DOM 字段须同步三处——nodeData、`raw_types.ts:20`、`dom/service.ts:463` `_parse_node`，漏一处静默丢失。viewportExpansion=-1 全量模式 token 爆炸（`views.ts:40`）。导航走 context（`context.ts:233` 带 isUrlAllowed 门禁），元素操作走 puppeteer；`page.ts:123` `_addAntiDetectionScripts`（webdriver=undefined、attachShadow 强制 open `:156`）是反爬底线，动前想清楚目标站检测面。
