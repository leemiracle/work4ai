# explain 04 · viewport-base.css 与 html-template.md——固定舞台基座与 HTML 骨架

## 角色定位

这两个文件共同回答「一张幻灯片在代码上长什么样」：viewport-base.css（133 行）是每个生成物必须全文内联的 CSS 基座（SKILL.md:52 "include its full contents in every presentation"）；html-template.md（350 行）是 HTML 结构与 JS 控制器的参考架构（SKILL.md:236）。前者锁几何不变量，后者给可复制的骨架代码。

## 内部结构

**viewport-base.css** 八节编号清晰：①html/body 锁视口溢出隐藏（L7-15）；②.deck-viewport 全窗固定层（L17-23）；③.deck-stage 固定 1920×1080 画布、transform-origin: 0 0、JS 施加 translate+scale（L25-36）；④.slide 绝对定位堆叠、visibility/opacity/pointer-events 三件套隐藏，.active/.visible 激活并提 z-index（L38-59）；⑤媒体元素 max-width/height 约束（L61-68）；⑥.deck-controls 舞台外 chrome（L70-77）；⑦@media print 撤缩放、每 slide break-after: page、最后一个免分页（L79-123）；⑧prefers-reduced-motion 把动画压到 0.01ms（L125-133）。

**html-template.md** 三大块：Base HTML Structure 给出完整骨架——:root CSS 自定义属性区（颜色/字体/间距/缓动四组变量，L23-46）、显式注释锚点 `--- PASTE viewport-base.css CONTENTS HERE ---`（L53）、.reveal 入场动画与 nth-child 阶梯延迟（L59-75）、body 内 deck-viewport>deck-stage>section.slide 三层结构（L80-97）。Required JavaScript Features 节（L148-158）规定 SlidePresentation 类必备：键盘/触摸/滚轮导航、整舞台单 transform 缩放、进度指示放舞台外。Inline Implementation 节（L177 起）给行内编辑的完整落地方案，并钉版「禁止用 CSS ~ 兄弟选择器做 hover 显示」——pointer-events:none 会打断 hover 链，必须 JS+400ms 延迟。

## 外部连接

viewport-base.css 的 .slide/.active 词汇表是全仓通用语：deck-stage.js 的 ::slotted 切换语义与之逐字对齐；export-pdf.sh:209 用 querySelectorAll('.slide') 找页；html-template.md 的 SlidePresentation.showSlide 切换 active+visible 双类（L133-137）。animation-patterns.md 的 .reveal/.visible 挂钩也定义在这套词汇上（html-template.md:66-69 `.slide.visible .reveal` 才触发入场）。

## 数据流

生成期：agent 读 html-template.md 抄骨架 → 把 viewport-base.css 全文粘进 style 块 → 按 STYLE_PRESETS/模板令牌填 :root 变量 → 依密度模式调 --title-size 等字号（都按 1920×1080 创作尺寸标定，html-template.md:32-41 注释明示）。运行期：resize 事件重算 scale=Math.min(vw/1920, vh/1080) 加居中平移（html-template.md:114-120）；切页只动 active/visible 类。打印期：@media print 接管，浏览器分页即导出通道。

## 设计决策

① 双类 active+visible 冗余设计兼容两种触发语义；② print 规则直接内置在基座里，让"浏览器打印→存 PDF"成为零脚本导出后备（deck-stage.js:14-16 同思路）；③ 缩放基准点 transform-origin: 0 0 配 translate 居中，而非 center——避免 scale 后的亚像素抖动；④ 字号变量按舞台创作尺寸直接标定（--title-size: 112px），拒绝 rem/vw 换算，是固定舞台哲学在排版层的贯彻。

## 新人提示

改基座必须同时考虑三个消费者：生成物内联副本、export-pdf.sh 的选择器依赖、打印分页。最容易犯的错是在 .slide 上加 display:flex 布局类——SKILL.md:47 已归因这会复活被隐藏的页。验证一份手写 deck 是否合规的最小三查：视口任意比例下保持 16:9 黑边、无页面滚动条、Print 预览一页一 slide。
