# 06 · design / slides / ui-styling 三技能家族

## 角色定位

这三个技能是仓内「生产层」：design 用 AI 生图产出视觉资产（logo/CIP/图标/横幅），slides 产出演示文稿，ui-styling 落地前端组件。分工由 design/references/design-routing.md 统一调度——L7-16 总表列出 8 个子技能，L18 起按任务类型路由。上游是 design-system 令牌与 brand 规范（见第 05 篇），ui-ux-pro-max/SKILL.md 是全仓总纲。

## 内部结构

**design 三线**全是「CSV 知识库+BM25 检索+AI 生成」同构范式：
- logo 线：references 4 篇 + data/logo 三张 CSV（styles/colors/industries 各 55 条）+ 三脚本。core.py:37 手写 BM25（L40 k1=1.5、b=0.75，L50 滤 ≤2 字符词），L131 detect_domain 判域，L146 search 路由到 L17 CSV_CONFIG 检索列。generate.py:136 generate_logo 走 Gemini，L306 `--style` choices 限定合法风格名。
- CIP 企业识别线：references 4 篇 + data/cip 四张 CSV（deliverables 50 条/styles/industries/mockup-contexts 各 19 条）+ cip 四脚本。core.py:42 的 BM25 与 logo 逐行同构，L157 无域时默认 deliverable。search.py:93 `--cip-brief` 一键生成简报；generate.py:89 build_cip_prompt、L186 generate_with_nano_banana。
- icon 线最薄：icon-design.md 单篇（L3 明示 Gemini 3.1 Pro Preview、15 styles）+ data/icon/styles.csv 15 条 + generate.py（L128 extract_svgs 抠 SVG，L166/L177 后处理着色与 viewbox，L371 多尺寸导出）。banner-design 独立技能仅 SKILL.md + banner-sizes-and-styles.md 一篇。

**slides 线**跨两技能：.claude/skills/slides 是 42 行薄路由（按子命令加载 references/create.md 等 5 篇）；重料在 design-system——data/ 下 8 张 slide-\*.csv（backgrounds/charts/color-logic/copy/layout-logic/layouts/strategies/typography），检索引擎 scripts/slide_search_core.py（453 行）：L44 第三份同构 BM25，L195 DECISION_CSV_CONFIG 另挂 4 张决策表，L229 get_layout_for_goal、L247 get_typography_for_slide、L283 get_color_for_emotion 按目标/情绪查表。L352 search_with_context 是皇冠——综合位置/总数/上页情绪，调 L325 calculate_pattern_break（L328 注明 Duarte Sparkline：1/3、2/3 处或情绪反转时破版式）与 L301 should_use_full_bleed（全出血限高情绪节拍且不相邻），L436-447 连动画类都配好。search-slides.py 是 CLI 包装（L151 调 search_with_context）。design/references 的 slides\* 六篇中 slides-create.md 是 4 行转发存根，四篇与 slides 侧 diff 逐字节相同。

**ui-styling**（SKILL.md 324 行）：references 七篇 = shadcn 三篇（theming/components/accessibility）+ Tailwind 三篇（customization/responsive/utilities）+ canvas-design-system.md（L9 Phase 1 设计哲学→L26 Phase 2 视觉表达）。scripts/shadcn_add.py 的 `class ShadcnInstaller`（L17）封装 `["npx","shadcn@latest","add"]`（L101），L32 先查初始化、L41 解析 components.json 防重装，L9-14 全 stdlib 导入零依赖。tailwind_config_gen.py 的 `class TailwindConfigGenerator`（L16）共 18 个方法（L19-267），L90 由基色推色阶，L196/L217 双出口生成 TS/JS，L267 自校验。tests/ pytest 双件套（22+32 个测试方法）。canvas-fonts/ 81 文件 = 27 份 \*-OFL.txt 授权文本 + 54 个 .ttf。

## 外部连接

- 三线检索层共用同一 BM25 拷贝（logo/core.py:37、cip/core.py:42、slide_search_core.py:44）。
- slides 的 8 张 CSV 与检索引擎物理上住在 design-system：SKILL.md:90 登记命令、L125-133 给出 `--context --prev-emotion` 用法；slides 技能只管路由与模板。
- ui-styling 消费 design-system 令牌（Tailwind 配置模式即第 05 篇 generateTailwind 的目标形态）；shadcn_add 依赖外部 Node（L129）。

## 数据流

design 线：查询词→detect_domain→BM25 对 CSV 检索列打分→top3 风格/色板/行业条目拼进 Gemini prompt→生图落盘（logo 支持 L230 批量）。CIP 线多一步 `--cip-brief` 组装简报，喂 L286 generate_cip_set 批量产 mockup，render-html.py 收尾成 HTML。slides 线：主题查询→search_with_context 返回 base_results（策略/文案公式/图表）+ context（版式/字号/配色/破版/全出血/动画）→综合产出 HTML 幻灯片。ui-styling 线：组件名→ShadcnInstaller 校验→npx 安装；TailwindConfigGenerator 累积式 add\_\* →generate_config_string→write_config 落盘。

## 设计决策

三线同构 BM25 是**零依赖哲学**：不引第三方库，内嵌检索让 skill 可单文件拷贝，代价是三份拷贝漂移风险（目前仍一致）。slides 知识库放 design-system 因 8 张 CSV 本质是设计决策表，与令牌编译器同居便于维护——但 slides 离开 design-system 即失明，是耦合暗面。search_with_context 把 Duarte 叙事曲线编码为确定性规则而非模型即兴；批判地看，animation_map 与情绪词典硬编码，扩展须改源码。routing 总表数字陈旧：colors.csv 实有 55 条而 L12 写「30 palettes」。scripts/.coverage 是 coverage.py 的 SQLite 运行库误提交，.gitignore 缺位事故。

## 新人提示

1. 加 logo 风格只改 CSV 不够：generate.py:306 的 choices 来自代码内 STYLE_MODIFIERS 而非 CSV，两边要同步，否则搜得到、生成不了。
2. slides-create.md 是 4 行转发存根，幻灯片实现不在 design 技能；且四篇是 slides 侧逐字节副本，改文档要改正本防漂移。
3. search_with_context 情绪参数只认小写英文词（hope/urgency/fear/curiosity），传中文静默落默认 clarity。
4. shadcn_add.py 无 components.json 时拒绝安装（L32 检查），先 `npx shadcn@latest init`；Python 侧零依赖，勿往里加。
5. canvas-fonts 里 \*-OFL.txt 不是字体本体，字体是同名 .ttf，别只拷 txt。
