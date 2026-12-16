# explain 02 · bold-template-pack/deck-stage.js——Web Component 放映引擎

## 角色定位

deck-stage.js（619 行）是模板包自带的放映引擎：一个自定义元素 `<deck-stage>`，把「固定画布缩放 + 翻页 + 键盘/触摸导航 + 演讲者备注 + 打印分页」全部封装进 shadow DOM。与生成物默认用的轻量 .slide 路线（viewport-base.css + 40 行 JS）平行存在，它是功能完整的参考实现，供需要 speaker notes、深度链接、组件边界的 deck 使用。

## 内部结构

整个文件是一个 IIFE（deck-stage.js:52-619），内部定义 `class DeckStage extends HTMLElement`（deck-stage.js:268）：

- **常量层**（deck-stage.js:53-56）：DESIGN_W/H 默认 1920×1080、OVERLAY_HIDE_MS=1800、VALIDATE_ATTR 校验串。
- **shadow DOM 样式**（deck-stage.js:60-266）：`:host` 全屏黑底；`.stage/.canvas` 弹性居中；`::slotted(*)` 把 light DOM 幻灯片绝对定位堆叠并以 opacity/visibility/pointer-events 隐藏，`::slotted([data-deck-active])`（deck-stage.js:100-104）激活——与轻量路线的 .slide.active 语义逐字对齐；`@media print`（deck-stage.js:230-265）取消缩放、恢复文档流、`break-after: page` 每页一 slide。
- **方法族**：_render 搭建 stage/canvas/slot/tapzones/overlay（deck-stage.js:324-387）；_collectSlides 过滤 TEMPLATE/SCRIPT/STYLE 并打 data-screen-label 与 data-om-validate 标（deck-stage.js:414-451）；_loadNotes 解析 `#speaker-notes` JSON（deck-stage.js:453-463）；_restoreIndex 从 location.hash `#N` 恢复页码（deck-stage.js:465-474）；_applyIndex 切页并双重广播——先 window.postMessage({slideIndexChanged})，再派发带 index/previousIndex/total/slide/reason 五字段的 slidechange CustomEvent（deck-stage.js:476-516，composed:true 穿透 shadow DOM）；_fit 计算 `scale = min(vw/1920, vh/1080)` 施加 transform（deck-stage.js:527-540）；_onKey 处理方向键/PgUp/PgDn/Space/Home/End/R 重置/数字键跳页，且输入框聚焦时让路（deck-stage.js:559-590）；公共 API goTo/next/prev/reset（deck-stage.js:603-613）。
- **注册守卫**：`if (!customElements.get('deck-stage'))`（deck-stage.js:616-618）防重复定义。

## 外部连接

输入侧：宿主页面放 `<deck-stage width height noscale>` + 直接子元素 section；`#speaker-notes` script 标签提供备注；location.hash 提供深链。输出侧：postMessage 面向宿主窗口的备注渲染器；slidechange 事件面向幻灯片自身代码。注释中提到的 viewer-handle.ts、comment flow、om-validate（deck-stage.js:49、443）在本仓无实现——是上游评论/审阅宿主系统的遗迹，组件是被抽出来复用的。

## 数据流

挂载 → connectedCallback 装监听（deck-stage.js:295-303）→ slotchange 收集幻灯片 → hash 恢复索引 → _applyIndex(init) 广播初态 → resize/mousemove/键盘/点击持续驱动 _go → _applyIndex 更新 data-deck-active、history.replaceState 同步 hash（deck-stage.js:483）、postMessage+CustomEvent 双广播 → 幻灯片保持 DOM 驻留仅切可见性（deck-stage.js:18-20 注释：视频/iframe/表单状态跨页存活）。打印时 @page 规则经 _syncPrintPageRule 注入 document.head（deck-stage.js:393-405）——因为 @page 在 shadow DOM 内无效，这是全文最容易被忽略的浏览器特性补丁。

## 设计决策

① 幻灯片隐藏而非卸载，保活交互状态；② 状态外置——组件不持久化页码，hash 是唯一事实源（deck-stage.js:36-38），裸加载永远回到第 1 页；③ noscale 属性（deck-stage.js:529-535）专为 PPTX 导出器设计：缩放 canvas 在 shadow DOM 里，外部 resetTransformSelector 够不着，只能用属性开关让 DOM 捕获看到原始几何；④ 移动端 tap zones 三分区（deck-stage.js:343-357）只在粗指针设备激活（deck-stage.js:121-123 media query）。

## 新人提示

别把它与生成物混为一谈：export-pdf.sh 靠 `.slide` 选择器找页（export-pdf.sh:209），deck-stage 的幻灯片没有该类——直接拿组件版 deck 走导出脚本会得到 0 slides。改组件后测三件事：数字键跳页、hash 深链、Print→另存 PDF 是否一页一 slide。upstream 血统决定其注释里的 API（如 reason 枚举 'init'|'keyboard'|'click'|'tap'|'api'，deck-stage.js:33）是稳定契约。
