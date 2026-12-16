# explain 03 · 模板体系与 selection-index 路由

## 角色定位

bold-template-pack/ 是仓库的素材库：34 套模板 ×（design.md + preview.md）= 68 文件，外加引擎 deck-stage.js 与路由中枢 selection-index.json（858 行）。上游血统在 selection-index.json:4-5 自报：pack 名 "Beautiful HTML Templates - Bold Design Pack"，source_repo 指向 zarazhangrui/beautiful-html-templates——本包是那个模板库的精选重打包，并按 frontend-slides 的固定舞台政策改造过（frontend_slides_policy 节，selection-index.json:17-22，声明 1920×1080、scale-stage-to-viewport、移动端 letterbox 不 reflow）。

## 内部结构

**selection-index.json** 顶层是 pack 元数据 + templates 数组，每项登记十类字段：slug/name/tagline/mood[]/tone[]/formality/density/scheme/best_for/avoid_for，再附 preview_md 与 design_md 两个相对路径。usage 节（selection-index.json:11-16）把读取纪律写成四条：先读本索引做短名单 → 只读候选的 preview.md → 用户选定后只读那一个 design.md → never 批量读 design.md、除非 design.md 缺关键细节否则连 template.html 都不读。

**每套模板双文件**：preview.md 是 20 行左右的轻量卡——slug/tagline/五维元数据/best_for/avoid_for 摘要（如 8-bit-orbit/preview.md 全文即选择元数据复读）；design.md 是完整设计规约，YAML frontmatter 格式令牌表。以 8-bit-orbit/design.md 为例：colors 六色（dark-void #0A0E27 到 neon-yellow #F4D03F）、shadows 定义像素堆叠阴影族（4px 步进的 pixel-stack-cyan-yellow 等）、typography 从 pixel-hero（clamp(48px,10vw,128px)）到 label-pill（12px Space Mono）的 12 档阶梯。

## 外部连接

selection-index 被 SKILL.md:144 在 Phase 2 读取，与 STYLE_PRESETS.md 并列为风格来源；preview_md/design_md 路径由索引下发，SKILL.md:176-178 限定读取顺序与批量禁令。模板的五维元数据驱动 SKILL.md:173-175 的匹配逻辑（mood/tone/best_for/avoid_for/formality/density/scheme 对用户用途打分）。图谱把 34 模板按情绪谱系分五组：暗色高冲击 6 套、编辑部杂志 7 套、网格海报 6 套、温暖手作复古 7 套、活泼+专业 8 套。

## 数据流

风格选择是一次漏斗：34 候选 → 索引五维匹配出 2-3 候选（token 成本≈读 858 行 JSON）→ 读候选 preview.md（每份 ~1KB）→ 生成 3 张真实预览给用户 → 用户拍板 → 此刻才加载选中模板 design.md（数 KB 至十余 KB 令牌）→ Phase 3 按 design.md 令牌生成整套 deck。对比直接 bulk-read 34 个 design.md（约数百 KB），漏斗把上下文开销压掉两个数量级——渐进披露不是 UX 话术而是实打实的 token 经济学。

## 设计决策

① 模板以「文档而非代码」存在：design.md 是令牌规约而非可运行 HTML，生成自由度留给 agent，模板只锁视觉基因（字体/调色/装饰词汇/间距节奏，SKILL.md:219）；② best_for 明示"soft signals not strict industry filters"（SKILL.md:174），防止把风格选择做成行业查表；③ 关键调停规则在 SKILL.md:221：design.md 里的 clamp() viewport-fluid 值必须翻译成 1920×1080 舞台坐标——模板资产继承自流式排版的母库，固定舞台哲学靠这条规则收编它们。

## 新人提示

新增模板的最小手续：建 templates/<slug>/{design.md,preview.md} + 在 selection-index.json templates 数组登记十项元数据并更新 template_count（现值 34）；preview.md 必须与索引元数据逐字一致，否则两级漏斗读到矛盾信号。调试匹配问题时先查 avoid_for——它常比 best_for 更能解释一次"奇怪的选择"。README.md:163 起的 Bold Template Gallery 有 34 套逐一图文介绍，是索引的人读版本。
