# frontend-slides 上手指南（ONBOARDING）

> 仓库：zarazhangrui/frontend-slides @24e420e（v2.1.0）· 图谱 185 节点/260 边/10 层/14 步 tour
> 定位一句话：一个教 coding agent「把讲稿变成可放映 HTML 幻灯片」的 Claude Code skill 仓——以 Markdown/CSS 规范文档为代码、以 34 套模板元数据为素材库、以固定 1920×1080 舞台为不变量。

## 1. 这个仓库到底是什么

它不是传统软件项目，而是一份**写给 agent 的产品说明书**。仓库里没有可编译的应用，核心资产是三类文本：

- **操作宪法** SKILL.md（380 行）：agent 被触发后照此执行 Phase 0-6 全流程（SKILL.md:67-73 定义三模式 A 新建/B PPT 转换/C 增强）；
- **设计规范**：STYLE_PRESETS.md（12 套安全预设，STYLE_PRESETS.md:9-299）、html-template.md（HTML 骨架+JS 控制器，html-template.md:103-137 的 SlidePresentation 类）、viewport-base.css（133 行强制 CSS 基座）、animation-patterns.md（动效到情绪映射表，animation-patterns.md:7-14）；
- **模板资产**：bold-template-pack/ 的 34 套模板，每套是 design.md（YAML 设计令牌）+ preview.md（轻量预览卡）双文件，selection-index.json:11-16 明文规定「先读索引→再读 preview→选定后才读 design.md」的渐进披露纪律。

产出物是零依赖单文件 HTML 幻灯片（SKILL.md:12 "Zero Dependencies — Single HTML files with inline CSS/JS"）。

## 2. 双形态分发：skill 仓 + 插件仓的镜像结构

仓库同时以两种形态发布，这是它最特别的工程结构：

- 根目录是真身：SKILL.md + 四大规范 + bold-template-pack/ + scripts/（共 79 文件）；
- `plugins/frontend-slides/` 是 Claude Code 插件安装形态：plugin.json:5 声明 `"skills": "./skills/"`，其下 skills/frontend-slides/ 完整复制根侧全部 79 个文件——**md5 逐字节验证 0 差异**（含 deck-stage.js 619 行、68 个模板文件），外加插件侧独有的 .claude-plugin/plugin.json（版本 2.1.0）。
- `.claude-plugin/marketplace.json:13` 的 `"source": "./plugins/frontend-slides"` 把镜像目录注册为 marketplace 条目，README.md:29-33 给出两步安装命令（marketplace add + plugin install）。

维护纪律的含义：**根侧任何改动必须同步镜像侧**，否则两种安装路径行为分叉。克隆使用则无此负担（README.md:56-58 直接 git clone 到 ~/.claude/skills/）。

## 3. 核心工作流：Phase 0-6 主干

SKILL.md 用六个 Phase 钉死 agent 行为：

1. **Phase 0 模式检测**（SKILL.md:67-85）：新建 / PPTX 转换 / 增强既有 HTML 三选一；Mode C 有专门修改规则——改前数元素防溢出、改后必须验证 16:9 与 1280×720 截图（SKILL.md:79-85）。
2. **Phase 1 内容发现**（SKILL.md:89-126）：四问一次问完（用途/页数/内容就绪度/密度）；图片评估走「USABLE 判定→图共构大纲」而非先排大纲后塞图（SKILL.md:123）。
3. **Phase 2 风格发现**（SKILL.md:130-198）：skill 的灵魂——"Show, Don't Tell"。直接生成 3 张真实标题页预览让用户挑，mix 规则是 1 安全预设 + 1 bold 模板 + 1 wildcard（SKILL.md:155-160），预览真实性规则禁止把 preview/template/Option A 等内部元数据画到幻灯片上（SKILL.md:180-187）。
4. **Phase 3 生成**（SKILL.md:202-246）：读选定模板 design.md 当食谱，保留字体/调色板/装饰词汇但「不逐字模仿源模板」（SKILL.md:223）。
5. **Phase 4 PPT 转换**（SKILL.md:250-257）：extract-pptx.py 抽取→用户确认→走 Phase 2。
6. **Phase 5/6 交付与分享**（SKILL.md:261-363）：清理预览目录、打开文件；分享走 Vercel deploy 或 PDF 导出。

## 4. 固定舞台哲学：1920×1080 不可协商

整个仓库最硬的不变量（SKILL.md:16 "Fixed 16:9 Stage (NON-NEGOTIABLE)"）：每张幻灯片在 1920×1080 画布上创作，整舞台 `transform: scale()` 缩放适配视口，允许 letterbox/pillarbox，**绝不为手机重排内容**（viewport-base.css:25-39 注释"Content must be laid out at 1920×1080, not reflowed per device"）。

配套铁律：

- 幻灯片切换用 visibility/opacity/pointer-events，禁用 display:none——因为后写的 `.slide-content { display: flex }` 会覆盖 display 切换导致全部幻灯片同时可见（SKILL.md:47 给出完整归因）；
- clamp() 只准用于舞台外 UI（SKILL.md:48）；CSS 函数禁止直接取负（`-clamp()` 被静默忽略，须写 `calc(-1 * clamp(...))`，SKILL.md:50）；
- 密度双模式决定排版尺度：低密度演讲型一页一观点，高密度阅读型 4-8 要点（SKILL.md:58-63）——超限就拆页，不许缩小字体硬塞。

## 5. 渲染双轨：viewport-base.css 路线 vs deck-stage.js 组件

仓库有两套并行的放映机制，读代码前必须先分清：

- **轻量路线**（生成物默认）：viewport-base.css 定义 .deck-viewport/.deck-stage/.slide 三层结构（viewport-base.css:17-51），html-template.md:103-137 的 SlidePresentation 类约 40 行 JS 做缩放+键盘+触摸+`.active/.visible` 切页。export-pdf.sh 依赖的正是这条路线的 `.slide` 选择器（export-pdf.sh:209）。
- **组件路线**（模板包引擎）：bold-template-pack/deck-stage.js:268 的 `class DeckStage extends HTMLElement`，619 行 Web Component，shadow DOM + `<slot>` 承接 light DOM 幻灯片（deck-stage.js:89-104 用 `::slotted([data-deck-active])` 切换可见性，与轻量路线语义相同）。功能更全：speaker-notes 读取（deck-stage.js:453-463 解析 #speaker-notes JSON）、slidechange CustomEvent 广播（deck-stage.js:507-511，带 index/previousIndex/total/reason 五字段）、移动端三区 tap zones（deck-stage.js:343-357）、@media print 每页一 slide（deck-stage.js:230-265，且 @page 规则因 shadow DOM 失效而注入 document.head，deck-stage.js:393-405）、`noscale` 属性供 PPTX 导出器按原尺寸捕获 DOM（deck-stage.js:529-535）。

勘误点：注释中的 viewer-handle.ts、comment flow、data-om-validate（deck-stage.js:49/443）在**本仓不存在实现**——它们是上游宿主系统的遗迹，说明该组件是从更完整的评论/审阅系统抽出的复用件。

## 6. 模板体系：34 套模板的五维路由

selection-index.json（858 行）为每套模板登记 slug/tagline/mood/tone/formality/density/scheme/best_for/avoid_for 十项元数据。路由流程三级递进（selection-index.json:14-19）：读索引选候选→只读候选 preview.md→用户拍板后才读那一个 design.md，明令禁止 bulk-read。

design.md 是 YAML frontmatter 设计令牌表：以 8-bit-orbit/design.md 为例，colors 六色（#0F1B3D 深空蓝等）、shadows 像素堆叠阴影族、typography 从 pixel-hero 到 label-pill 的 12 档字号系统。注意其字号全部是 `clamp(48px, 10vw, 128px)` 这类 viewport-fluid 值——SKILL.md:221 钉版这些须**翻译成 1920×1080 舞台坐标**而非保留 live reflow，是模板资产与固定舞台哲学之间最重要的张力调停规则。

上游血统：pack 名 "Beautiful HTML Templates - Bold Design Pack"，source_repo 指向 zarazhangrui/beautiful-html-templates（selection-index.json:4-5），34 模板即该库的精选打包。

## 7. 工具链：迁移、导出、发布

- **scripts/extract-pptx.py**（96 行）：python-pptx 遍历 shapes 抽文本，`shape.shape_type == 13` 判图片落盘 assets/（extract-pptx.py:50-58），演讲者备注从 notes_slide 抽出（extract-pptx.py:69-71），产出 extracted-slides.json。
- **scripts/export-pdf.sh**（418 行）：Playwright 无头浏览器 1920×1080 截每张 slide 拼 PDF；起本地 HTTP 服务让 Google Fonts 与相对路径生效（export-pdf.sh:199）；截图前强制给 `.reveal` 元素加 .visible 让动画定格到终态（export-pdf.sh:270）；`--compact` 降 1280×720 减 50-70% 体积（export-pdf.sh:386）。
- **scripts/deploy.sh**（218 行）：单 HTML 自动转 index.html 并解析 src/href/url() 引用收集资源（deploy.sh:53-56）；`npx vercel deploy --prod`（deploy.sh:188）。

## 8. 上手路径与已知坑

推荐阅读序即 tour 14 步：README → SKILL.md → marketplace/plugin 双清单 → 四大规范 → deck-stage.js → selection-index → 五组模板 → scripts → 镜像复核。

已钉版的坑：

1. **两套切页机制别混用**：生成物走 .slide.active 路线（export 依赖），deck-stage.js 是模板包参考组件——给 skill 写新示例时选错会导致 export-pdf.sh 找到 0 张 slide。
2. **design.md 的 clamp 值不是最终 CSS**：直接照抄会把 viewport reflow 引进固定舞台，违反 SKILL.md:16/221 两条铁律。
3. **镜像同步**：改根侧文件必须同步 plugins/frontend-slides/skills/frontend-slides/（md5 可验证）。
4. **display:none 禁令的归因**是后写的 display 规则覆盖切换规则（SKILL.md:47），不是性能原因。
5. **大 PDF**：18 页 deck 约 20MB（SKILL.md:359），主动提供 --compact 是交付话术的一部分。
6. 首次导出要下 ~150MB Chromium（SKILL.md:355），是网络慢不是脚本坏。

（锚点共 38 处，全部源码行号核实于 @24e420e。）
