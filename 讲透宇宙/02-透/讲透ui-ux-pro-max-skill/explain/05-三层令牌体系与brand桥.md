# 05 · 三层令牌体系与 brand 桥

## 角色定位

design-system 与 brand 构成全仓的「设计真理层」：brand **生产**品牌决策（色板、字体、语气、资产规范），design-system 把决策**物化**为工程资产——三层设计令牌、CSS 变量、Tailwind 配置与组件规格。其余技能（slides、ui-styling、design 生图）都消费这套令牌，令牌即「品牌合规」的机器可判定形态。design-system/SKILL.md:105 明示 `Skill Dependencies: brand, ui-styling`，L102 给出协作方式：从 brand 色板/字体抽取 primitive。

## 内部结构

**令牌总纲** token-architecture.md：L28 起 primitive 层存原值（L30「raw design values without semantic meaning」）；L62 起 semantic 层按用途命名并引用 primitive（L64），如 L89 `--spacing-component: var(--space-4)`；L94 起 component 层做组件级覆写（L96）。L123-135 暗色模式只覆写 semantic；L137-147 定 `--{category}-{item}-{variant}-{state}` 命名法；L209-224 对齐 W3C DTCG 的 `$value/$type` 格式。六份分册各司一域：primitive-tokens.md（L5 色阶/L63 spacing）、semantic-tokens.md（L5 色彩语义）、component-tokens.md（L5 Button/L49 Input/L81 Card）、component-specs.md（变体/尺寸/状态）、states-and-variants.md（L18 状态优先级）、tailwind-integration.md（L61 配置映射）。

**脚本三件套**（design-system/scripts/）：generate-tokens.cjs 是编译器——L80 flattenTokens 递归展平嵌套 JSON，L51 resolveReference 解析 `{primitive.color.blue.600}` 引用并递归解引用（L63-65）；L103 generateCSS 按 primitive/semantic/component/dark 四段输出，L143 generateTailwind 抽 semantic 色为 `var()` 引用。validate-tokens.cjs 是门禁——L57 定义 hex/rgb/px/rem 四类硬编码正则，L141 跳过已用 `var(--` 的行，L246-248 有违规即 exit 1 可挂 CI。embed-tokens.cjs 是分发器——L17 findProjectRoot 向上找 `assets/design-tokens.css`，L57 extractTokens 抽 `:root` 块，L68-72 按 L37 的 MINIMAL_TOKENS 白名单过滤。templates/design-tokens-starter.json 四节（L3/L84/L105/L131）与编译器输入严格对应。

**brand 桥**：sync-brand-to-tokens.cjs 把 `docs/brand-guidelines.md` 同步进令牌。L25 extractColorsFromMarkdown 用两条正则抽色：L33 匹配 Quick Reference 表（要求 `#2563EB (Blue)` 带括号名），L52-88 匹配色节表（要求 `**粗体名**`）。L96 generateColorScale 以基色生成亮度阶梯——实际是 **L99-L108 的 "50"→"900" 十档**，并无 950；950 只在 starter JSON 的 gray 色阶（L16，共 11 档）。L115 adjustBrightness 是朴素 RGB 加减。L126 updateDesignTokens 三步：L135-137 删旧色键、L140-154 写入三组新 primitive 色阶、L166-190 **全量改写** semantic 引用。extract-colors.cjs 是抽色比对器：L38 parseBrandColors 按节解析 guidelines，L113 colorDistance 是 RGB 欧氏距离，L148 calculateCompliance 以阈值 50 算品牌合规率。brand 另有 11 份 references 方法论（visual-identity/voice-framework/messaging-framework/color-palette-management/typography-specifications/logo-usage-rules/consistency-checklist 等）与 templates/brand-guidelines-starter.md（L6 Quick Reference 表即同步脚本的数据契约）。

## 外部连接

- brand→design-system：sync 脚本 L253 直接反调 generate-tokens.cjs，是仓内唯一的跨技能脚本调用。
- design-system→slides：slides 的 HTML 模板内嵌令牌，embed-tokens.cjs 即为此场景设计。
- design-system→ui-styling：tailwind-integration.md 的配置模式是 tailwind_config_gen.py 生成物的目标形态（见第 06 篇）。
- ui-ux-pro-max 总纲反复强调令牌纪律（L170 semantic 色彩令牌、L601 令牌驱动主题）。

## 数据流

入：品牌决策写入 `docs/brand-guidelines.md` 的 Quick Reference 表与色节表。变换一：sync 抽色→生成 50-900 色阶 JSON→改写 semantic 引用→写 `assets/design-tokens.json`→反调编译器得 `assets/design-tokens.css`。变换二（不经 brand）：直接编辑 starter JSON 后跑编译器。出：CSS 变量或 Tailwind 配置进入应用代码；validate-tokens.cjs 扫描八种扩展名（L83）拦截硬编码回流；embed-tokens.cjs 内联进独立 HTML。旁路：extract-colors.cjs 对图片只**生成** ImageMagick 命令与建议（L282-304），自身不解析像素。

## 设计决策

三层分离的核心收益是**变更半径受控**：换主题只动 semantic 映射（dark 模式仅覆写 5 个变量即是证据），换品牌只动 primitive，组件微调只动 component。JSON 单源编译保证 CSS/Tailwind 双输出不漂移；validate 用「已有 var(-- 则跳过」的行级启发式而非 AST，代价是漏检字符串模板。批判点有三：其一，adjustBrightness 是 RGB 线性明暗，非 HSL/OKLCH 感知均匀，生成的 50/100 档质量远逊手工调校；其二，semantic 重写是硬编码清单（L166-190 逐键赋值），新增语义键须改脚本；其三，L128 品牌名前缀 `ClaudeKit Marketing -` 与 L135-137 旧色键名单（coral/purple/mint）都是一次性迁移残留，换项目即失效。

## 新人提示

1. **最大陷阱：starter 模板与 sync 正则契约错位**。brand-guidelines-starter.md:10 的行是 `| Primary Color | #2563EB |`——无括号色名，色节表也无粗体；而 sync 两条正则分别要求 `(色名)` 与 `**名**`，双落空后 base 为 undefined，adjustBrightness 的 `hex.replace` 直接抛 TypeError。用 starter 起步后跑同步，先补括号与粗体。
2. 阶梯口径易混：sync 生成 50-900 十档，starter gray 是 50-950 十一档且 dark 背景引用 `{primitive.color.gray.950}`——用 sync 重建后 950 引用会悬空。
3. validate 的 `--fix` 只展示建议，不自动改写；sync 路径契约写死在 L17-19，换目录结构需改源码。
