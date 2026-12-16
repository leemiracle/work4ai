# 01 dom_tree/index.js — DOM 序列化引擎

## 一、角色定位

`packages/page-controller/src/dom/dom_tree/index.js`（1706 行）是 page-agent 的眼睛：把活页面 DOM 递归序列化成带"可交互元素索引"的扁平树（FlatDomTree），同时给可交互元素画高亮框和序号。它从 browser-use 0.5.9（commit d51b6e73）的注入脚本整体移植，文件头 index.js:1-21 用 `@match` 锚定上游版本、13 条 `@edit` 清单登记全部本地化修改，全文 @edit 标记共 30 处（grep 实证）。这套"移植+登记"纪律是本文件最有工程味道的资产：任何一行差异都可回溯上游。

## 二、内部结构

整个文件是一个 default export 的大闭包函数（index.js:23），参数即配置：doHighlightElements/focusHighlightIndex/viewportExpansion/debugMode 加本地新增的 interactiveBlacklist/interactiveWhitelist/highlightOpacity/highlightLabelOpacity（index.js:34-38）。

核心数据结构：
- **DOM_HASH_MAP**（index.js:139）+ 递增 ID（:141）——序列化产物 `{rootId, map}` 扁平树；
- **DOM_CACHE**（index.js:60-69）——boundingRects/clientRects/computedStyles 三个 WeakMap，一次遍历避免重复强制布局；
- **extraData**（index.js:53-57，本地新增）——元素附加数据通道，最终写入 `nodeData.extra`（:1693）。

关键函数链，按调用层次：
1. `buildDomTree`（index.js:1433）主递归：先快速排除——highlight 容器自身（:1437）、`data-browser-use-ignore`/`data-page-agent-ignore`（:1450 本地新增）、`aria-hidden="true"`（:1457 本地新增）；元素节点先 `isInteractiveCandidate` 快筛决定是否收集属性（:1570-1574），再走 isVisible→isTopElement→isInteractiveElement 三连判定（:1595-1604）交给 `handleHighlighting` 发号；
2. `isInteractiveElement`（index.js:695）：黑白名单短路（:703-708 本地新增）→ cursor 命中 29 种交互光标即返回 true（:778 注释自称 "Genius fix"）→ 交互标签集+disabled/readonly/inert 排除（:812-844）→ contenteditable/class 启发/ARIA role（:851-895）→ 事件监听探测三级 fallback（:898-944）→ 可滚动元素也算可交互（:949 本地新增）；
3. `isScrollableElement`（index.js:487 本地新增）：排除 inline 元素、overflow 为 auto/scroll 且四向滚动距离超 4px，返回四向距离写入 extraData（:544-547）；
4. `isTopElement`（index.js:962）：elementFromPoint 在中心+两角探测遮挡，采样 rect 前过滤 0 面积（:1011 本地改进）；
5. `handleHighlighting`（index.js:1381）：父元素已高亮时只给"独立交互"（isElementDistinctInteraction :1263）的子元素发号，防按钮套按钮全亮；
6. `highlightElement`（index.js:166）：建 `playwright-highlight-container`（:143，ID 沿用上游 Playwright 血统），画 overlay+label，scroll/resize 用 16ms 节流重算（:387），cleanup 压入 `window._highlightCleanupFunctions`（:408）。

配套类型在同目录 type.ts：`InteractiveElementDomNode.ref: HTMLElement`（type.ts:48）直接持有 DOM 引用。

## 三、外部连接

上游消费方只有一个：同包门面 `dom/index.ts` 的 `getFlatTree`（dom/index.ts:38-68）注入配置并断言产物类型，透明度默认压到 0.0/0.1（:66-67）——高亮几乎隐形只留序号；`getSelectorMap`（:451）从 map 捞出全部可交互节点建 index→node 索引；`newElementsCache` WeakMap（:36）标记 isNew 元素供 flatTreeToString 输出 `*[n]` 前缀。模块零 import（注入脚本形态，靠 window/document 全局）。SimulatorMask 的 wrapper 反向利用了 ignore 属性约定（SimulatorMask.ts:24-25 设两个 ignore 属性确保遮罩不被序列化）。

## 四、数据流

Agent 每步 observe 时 PageController.updateTree → getFlatTree → 本函数：从 document.body（index.js:1700）深度优先递归。遇到导航栏 `<a>`：isInteractiveCandidate 命中标签集收集属性；可见性、置顶、交互性三连通过——handleHighlighting 发序号画色框，nodeData.ref 保存元素引用。遍历结束清 DOM_CACHE（:1703）返回 `{rootId, map}`，下游 flatTreeToString 压成 `[3]<a aria-label=查看源码>源码 />` 文本，selectorMap 同一 index 映射到 DOM 引用——LLM 看到的序号与将来点击的元素靠这份索引对齐。

## 五、设计决策

**为什么整段移植而不重写**：交互判定是浏览器兼容性泥潭，上游积累了 cursor 启发、disabled 语义、事件监听探测等大量试错（index.js:689-691 注释明说"试过事件监听和各种花哨方案，最有效的是 cursor 组合"），重写等于重踩坑。@edit 登记制让本地改动可审计、可随上游升级重放。

本地改动各有动机：**去 xpath**（:1562-1564 注释掉，getXPathTree :452 保留成遗物）因本地用 ref 直查不需要定位符；**zIndex 降 2147483640**（:196）给 UI 层留高层；**input.checked workaround**（:1583-1589）因 checkbox 的 checked 是 property 非 attribute，getAttribute 拿不到实时态；**黑白名单**（:703）为 patches/react.ts 根容器标记提供逃逸阀。局限：cursor 启发会把装饰性 pointer 元素误判为可交互；getEventListeners 只在 DevTools 上下文存在，page.evaluate 里走不通（:934 注释自知）；viewportExpansion 正数值因 isTopElement 依赖 elementFromPoint 无意义（dom/index.ts:15-17 注释承认只在 -1/0 有效）。

## 六、新人提示

改前必读文件头 13 条 @edit 清单并 grep 全部 30 处标记——动判定逻辑前先确认该行是上游原样还是本地 @edit，避免升级冲突或误"修复"有意的 workaround。坑：DOM_CACHE 单轮不失效，懒加载会使缓存 rect 过期（整轮结束才 clearCache）；`window._highlightCleanupFunctions` 是全局裸数组，SPA 内多次序列化会累积，靠 dom/index.ts:483-524 的 URL 变化监听兜底清空。想给 LLM 新增元素附加信息，走 extraData/addExtraData 通道（isScrollableElement 是范本），勿在 flatTreeToString 里特判。
