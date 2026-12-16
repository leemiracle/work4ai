# ui-ux-pro-max-skill 上手指南（ONBOARDING）

> 仓库：nextlevelbuilder/ui-ux-pro-max-skill @ b7e3af80 · 264 文件 · understand 图谱 455 节点/595 边/12 层/15 步 tour（validator 0 issues）
> 本文 `file:line` 锚均经源码实测核实（2026-11-13）。

## 1. 一句话定位

**面向 AI 编码助手（18 平台）的 UI/UX 设计智能 skill 包**：核心资产是 14 域可检索设计知识 CSV（颜色/风格/排版/UX 规则/图表等）+ BM25 检索脚本 + 设计系统生成器，外加 npm 安装器 uipro-cli 把资产铺到任意平台。README 徽章宣称 161 推理规则/67 UI 风格（README.md:5-6）——数字多处过时，**引用规模一律以 CSV 实数为准**（第 7 节）。

## 2. 目录地图（对应图谱 12 层）

```
├── README/CLAUDE.md/skill.json/.claude-plugin/   ← L01 门面与三清单+CI+docs
├── .claude/skills/     ← L02-L07 七技能家族（ui-ux-pro-max 主技能+design/design-system/brand/slides/banner-design/ui-styling）
├── src/ui-ux-pro-max/  ← L08-L10 唯一真相源（data 14 CSV+stacks 16+scripts 3+templates 20）
├── cli/src/            ← L11 TypeScript 安装器
└── cli/assets/         ← L12 npm 打包镜像层（54 文件，滞后拷贝）
```

层规模：L01 门面(10)/L02 SKILL 主入口(8)/L03 brand+banner(17)/L04 design-system 令牌(17)/L05 design 三线(28)/L06 slides 八库(19)/L07 ui-styling(42)/L08 主数据(15)/L09 16 栈 CSV(16)/L10 主脚本模板(23)/L11 uipro-cli(15)/L12 cli 镜像(54)。

## 3. 三条消费线

**① skill 消费线**：入口 `.claude/skills/ui-ux-pro-max/SKILL.md`（658 行），三大能力=域搜索/栈搜索/设计系统生成。核心命令 `python3 scripts/search.py "<product> <industry> <keywords>" --design-system`（SKILL.md:366），`--persist -p "Name"` 落盘 `design-system/MASTER.md` 作项目级设计真源（SKILL.md:385-389）。

**② CLI 安装线**：README.md:269 推荐 `npm install -g uipro-cli`（全文无 npx 形式）。`cli/src/index.ts:18-20` commander 装配 init/versions/update/uninstall 四命令（init 选项 --ai/--force/--offline/--global，index.ts:28-31）；`init.ts:44-49` GitHub release 优先，失败回退内置 assets（`ASSETS_DIR=join(__dirname,'..','assets')`，init.ts:21-22）；`utils/template.ts` 用 18 份 `platforms/*.json` 按平台渲染。`--legacy` 是死选项：类型（init.ts:28）与分支（L159-160）都在、CLI 未注册，不可达。

**③ 数据维护线**：`src/ui-ux-pro-max/data/_sync_all.py` 以 products.csv（161 行）为源同步派生 colors.csv 与 ui-reasoning.csv 并重编号（docstring "Keep colors.csv aligned 1:1 with products.csv"，_sync_all.py:3,7；L187 起 REBUILD、L214 按 products 定序）。

## 4. 数据资产与三表同步不变量

`src/ui-ux-pro-max/data/` 顶层 14 域 CSV 实测：colors/ui-reasoning/products=161×3（**三表 1:1 对齐是核心不变量**）、styles=84、typography=73、ux-guidelines=99、charts=25，另有 landing/icons/google-fonts(1923 行)/app-interface/design/draft。`stacks/` 16 份技术栈 CSV（react/vue/angular/svelte/nextjs/nuxtjs/nuxt-ui/astro/shadcn/html-tailwind/react-native/flutter/swiftui/jetpack-compose/laravel/threejs）。

检索引擎 `core.py` 是全仓心脏：L103-105 `class BM25`；L75-92 `STACK_CONFIG` 注册 **16 栈，与 16 份 CSV 恰好 1:1**。

## 5. 三处拷贝架构与口径漂移（本仓最大特色）

`docs/三个 data-scripts-templates 的区别.md` 是理解一切"同名文件"的钥匙：**src=唯一真相源**，.claude/skills 供 Cursor/Claude Code 消费，cli/assets=npm 打包层。文档说 .claude 侧"设计上应符号链接、实仓为实体副本"（docs:8,16）——**实测主技能已单源化**：`.claude/skills/ui-ux-pro-max/{data,scripts}` 已是指向 `../../../src/` 的 symlink（ls -la 实证，docs 说法滞后）；design/slides 等子技能与 cli/assets 仍是实体副本人工同步。

**清单口径漂移四处实测**：marketplace.json:8 宣称 96 palettes/13 stacks（v2.2.1 旧数）；plugin.json:3 宣称 161/15；skill.json:4 宣称 161/15+（L20 列 18 平台）；主 SKILL.md:3 又写 50+ styles/10 stacks——同一能力四种说法。

**打包侧滞后代差**：cli/assets/scripts/core.py:75-76 的 STACK_CONFIG **只注册 react-native 一栈**（包内 16 份栈 CSV 15 份不可检索）；同目录 search.py:10,60 帮助文本又声称 html-tailwind/react/nextjs——数据/配置/帮助文本三方互不一致；src 源侧同位置是 16 栈全量新版。同仓两代代码并存。

## 6. 七技能家族与设计令牌体系

主技能外六个子技能：**design**（logo/CIP/icon/banner/社媒六线，design-routing.md 调度总纲）、**design-system**（三层令牌）、**brand**、**slides**、**banner-design**、**ui-styling**。

令牌体系：token-architecture.md 定义 primitive 原值（L30）→semantic 语义别名（L64）→component 组件级（L96）三层，主题化靠语义层换映射；generate-tokens.cjs 把 JSON 转 CSS 变量或 Tailwind 配置。brand 线经 sync-brand-to-tokens.cjs 流入令牌体系——抽色生成 "50"→"900" 十档亮度 token（sync-brand-to-tokens.cjs:99,108）。

检索同构性：全仓**五份 BM25 实现**——src 与 cli/assets 的 core.py、design/scripts/logo/core.py、cip/core.py、design-system/scripts/slide_search_core.py（L44 class BM25、L158 search、L352 search_with_context 版式决策/情绪推理）。同构≠同步：core.py/search.py 两对 src/cli 有代差，唯 design_system.py（1148 行）字节级相同；slides 文档侧四对文件（如 copywriting-formulas）逐字节相同、slides-create.md 是 4 行转发存根。

## 7. 坑与勘误清单（源码实证）

1. **数字宣称全过时**：宣称 67 styles/57 fonts，CSV 实测 84/73——以 CSV 实数为准。
2. **cli/assets 滞后一代**：react-native 单栈 vs src 16 栈——改 src 必须同步打包层。
3. **`.coverage` 误提交**：ui-styling/scripts/.coverage 是 coverage.py SQLite 运行库，构建副产物。
4. **canvas-fonts 27 份 OFL 是授权文本非字体本体**。
5. **slides 文档双份镜像**：design/references/slides* 与 slides/references 四对逐字节相同，改一处漏另一处。
6. **types/index.ts 是 CLI 类型枢纽**（被引 7 次全仓最高）。
7. CLAUDE.md 自称 "Antigravity Kit" 给 13 栈口径——又一独立口径，别当权威。
8. **`--domain prompt` 文档幽灵**：SKILL.md:437 教用，CSV_CONFIG 无此键，argparse 实拒。
9. **design.csv/draft.csv 孤儿转储**：千行级零脚本引用，draft 首行自证不被读取。
10. **styles.csv No 列跳号**：84 条 No 连到 85、缺 54；google-fonts 1923 行数据。
11. **brand starter 契约错位必炸**：sync-brand-to-tokens.cjs 正则（L33 要 `#hex (色名)`、L54 要 `**粗体**`）与 brand-guidelines-starter.md 实际格式双落空，起步项目跑同步抛 TypeError。
12. **docs:24 断链**：引用的「恢复符号链接」小节不存在；versions.ts:34 提示的 `--version` 安装选项不存在。

## 8. 上手路径（30 分钟）

1. 读 README.md:1-130 建全景 → 2. `grep -n 'palettes\|stacks' .claude-plugin/*.json skill.json` 亲证口径漂移 → 3. 跑 `python3 src/ui-ux-pro-max/scripts/search.py "beauty spa" --design-system` → 4. 读 core.py:75-150（STACK_CONFIG+BM25）→ 5. 通读 docs/三个...的区别.md（三处拷贝钥匙）→ 6. 走图谱 tour 15 步（`.understand-anything/knowledge-graph.json`）。

> 图谱：仓内 `.understand-anything/knowledge-graph.json`（455n/595e/12 层/15 步，fingerprints 264 基线@b7e3af80 支持增量）；explain 精讲 6 篇在 ../explain/。
