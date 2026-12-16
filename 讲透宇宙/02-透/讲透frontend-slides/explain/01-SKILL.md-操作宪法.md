# explain 01 · SKILL.md——agent 的操作宪法

## 角色定位

SKILL.md（380 行）是整个仓库的中枢：它不是文档，而是 coding agent 被触发后真正逐条执行的指令序列。YAML frontmatter 的 description 字段（SKILL.md:3）用 "Create stunning, animation-rich HTML presentations" 一句话圈定触发场景——用户说"做个演示/转 PPT"即命中。仓库其余一切文件（四大规范、34 模板、三个脚本）都只是它的支撑材料，SKILL.md:369-380 的支撑文件表规定了每份材料在哪个 Phase 被读。

## 内部结构

文件按 Phase 分段，构成一条完整状态机：

- **Core Principles**（SKILL.md:10-16）：五原则——零依赖单文件、Show Don't Tell、拒绝 AI slop 审美、渐进披露、固定 16:9 舞台。第 5 条标注 NON-NEGOTIABLE（SKILL.md:16），是全仓唯一不可协商项。
- **Design Aesthetics**（SKILL.md:18-36）：反"AI slop"宣言，点名禁用 Inter/Roboto/Arial 与"白底紫渐变"，甚至预警模型会跨代收敛到 Space Grotesk（SKILL.md:36）——把 LLM 的审美惯性当 bug 来管理。
- **Fixed Stage Rules**（SKILL.md:38-52）：1920×1080 恒定坐标、整舞台缩放、visibility 切页禁 display:none（SKILL.md:47 给出归因：后写的 display:flex 会覆盖切换规则）、clamp() 仅限舞台外、`-clamp()` 负号静默失效须用 calc(-1*...)。
- **Phase 0 模式检测**（SKILL.md:67-85）：新建/PPT 转换/增强三模式；Mode C 修改规则要求改前数元素、改后验证 16:9 与双视口截图。
- **Phase 1-2**（SKILL.md:89-198）：四问一次问全 + 图片 USABLE 评估；风格发现是灵魂——3 张真实标题页预览（1 安全预设+1 bold 模板+1 wildcard，SKILL.md:155-160），预览真实性规则（SKILL.md:180-187）禁止在幻灯片上渲染任何内部流程字样。
- **Phase 3-6**（SKILL.md:202-363）：读选中 design.md 当食谱生成、PPTX 抽取转换、交付话术、Vercel/PDF 分享。

## 外部连接

SKILL.md 是引用枢纽：Phase 2 读 STYLE_PRESETS.md 与 selection-index.json（SKILL.md:144），Phase 3 生成前必读 html-template.md/viewport-base.css/animation-patterns.md 三件套（SKILL.md:234-238），且明令 viewport-base.css 全文内联进每个产物（SKILL.md:52、243）。Phase 4/6 调 scripts/ 三脚本。镜像侧 plugins/frontend-slides/skills/frontend-slides/SKILL.md 为逐字节副本。

## 数据流

用户输入（讲稿/PPTX/图片文件夹）→ Phase 1 四问结构化 → Phase 2 产出 .frontend-slides/slide-previews/style-{a,b,c}.html 三个预览文件（SKILL.md:189）→ 用户选择 → Phase 3 产出单文件 HTML → Phase 5 清理预览目录（SKILL.md:263）→ Phase 6 可选产出 Vercel URL 或 PDF。密度选择（低/高）作为参数贯穿 Phase 3 全部排版决策（SKILL.md:208-215）。

## 设计决策

三个决策最值得注意：① 把"用户不会描述审美"作为一等约束，用生成式预览替代选项菜单——这是 Show Don't Tell 的工程化；② 预览真实性规则本质是防 agent 把系统内部状态泄漏到用户可见产物，与 prompt-injection 防御同构；③ inline 编辑默认内置且明确禁止在 Phase 1 询问（SKILL.md:108）——"别让用户在看到草稿前做行为选择"的产品哲学。

## 新人提示

读这份文件时把每条规则当 if 分支：LLM 执行时会机械照办，含糊措辞会被自由发挥。改流程先改 Phase 编号顺序再改内容；SKILL.md:36 的审美黑名单会随模型代际过时，需要不定期更新。

两个容易忽略的行为参数值得单独记忆：内容密度双模式（SKILL.md:54-63 的表格）——低密度演讲型一页一观点、1-3 条要点、宁多页不拥挤，高密度阅读型允许 4-8 要点或 4-6 卡片、面向异步传阅；混合需求时 SKILL.md:213 规定就近归档到二选一，不许发明中间档。图片共构规则（SKILL.md:123）明确「这不是先排大纲再塞图」——3 张截图就应长出 3 页特性页，1 个 logo 就该出现在标题页与收尾页，可用的 logo 还会以 base64 嵌进每张风格预览（SKILL.md:126），让用户看到自己品牌被三种方式演绎的效果。

验证改动是否生效的最小用例：让 agent 走一遍 Mode A，检查产物是否内联了完整 viewport-base.css。
