# 讲透 ui-ux-pro-max-skill

nextlevelbuilder/ui-ux-pro-max-skill —— 面向 AI 编码助手（18 平台）的 UI/UX 设计智能 skill 包：14 域设计知识 CSV + BM25 检索 + 设计系统生成器 + npm 安装器 uipro-cli。

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-13 | 仓内 `.understand-anything/knowledge-graph.json`：**455 节点/595 边/12 层/15 步 tour**，validator 0 issues/0 warnings，fingerprints 264 文件基线 @ b7e3af80（支持增量） |
| onboarding | ✅ 2026-11-13 | `onboarding/ONBOARDING.md`（4676 字符不计空格，8 节，17 个源码核实行号锚） |
| explain | ✅ 2026-11-13 | `explain/` 6 篇（每篇 2000-3500 字符不计空格，六节结构） |

## 图谱 12 层速览

L01 门面三清单与 CI(10) · L02 七技能 SKILL.md 主入口(8) · L03 brand+banner(17) · L04 design-system 三层令牌(17) · L05 design 三线 logo/CIP/icon(28) · L06 slides 八库(19) · L07 ui-styling(42) · L08 主数据 14 域 CSV(15) · L09 16 技术栈 CSV(16) · L10 主脚本与 18 平台模板(23) · L11 uipro-cli TS 工具链(15) · L12 cli/assets 打包镜像(54)。合计 264 file 节点全覆盖零重复。

## 源码级实证要点（引用前必读）

- **四处能力口径漂移**：marketplace.json:8（96 palettes/13 stacks）vs plugin.json:3（161/15）vs skill.json:4（161/15+，platforms 18）vs 主 SKILL.md:3（50+ styles/10 stacks）——全过时。
- **CSV 实数才是真相**：styles=84 行、typography=73 行（宣称 67/57）；colors/ui-reasoning/products=161×3 三表 1:1 同步（_sync_all.py 不变量）。
- **cli/assets 滞后一代**：打包侧 core.py:75-76 STACK_CONFIG 只注册 react-native 一栈（16 份栈 CSV 15 份不可检索），search.py:10,60 帮助文本又声称 3 栈；src 源侧同位置 16 栈全量新版（STACK_CONFIG 与 16 CSV 1:1）。
- **三处拷贝架构、主技能已单源化**：src=唯一真相源；.claude/skills/ui-ux-pro-max 的 data/scripts **已是指向 src 的 symlink**（ls -la 实证，docs/三个 data-scripts-templates 的区别.md:8"实仓为实体副本"的说法已滞后）；design/slides 等子技能与 cli/assets 仍为实体副本人工同步。
- **五份 BM25 同构实现**：src/cli.assets core.py ×2 + logo/core.py + cip/core.py + slide_search_core.py。
- **文档幽灵与孤儿数据**：SKILL.md:437 教用 `--domain prompt` 但 CSV_CONFIG 无此键（argparse 实拒）；design.csv/draft.csv 千行级零引用孤儿（draft 首行自证不被读取）；styles.csv No 列跳 54；google-fonts.csv 1923 行；docs:24 引用的「恢复符号链接」小节不存在（断链）；versions.ts:34 提示的 `--version` 安装选项不存在（死提示）。
- **CLI 死选项**：`--legacy` 在 InitOptions（init.ts:28）与消费分支（L159-160）都在，但 index.ts 只注册 --ai/--force/--offline/--global——命令行不可达。
- **brand starter 契约错位必炸**：sync-brand-to-tokens.cjs L33/L54 两条抽取正则与 brand-guidelines-starter.md 实际格式双落空，起步项目跑同步抛 TypeError。
- **镜像精度分层**：slides 文档侧四对文件（如 copywriting-formulas）逐字节相同、slides-create.md 是 4 行转发存根；代码侧 design_system.py（1148 行）src/cli 字节级相同，core.py/search.py 两对有代差；README 推荐安装方式是 `npm install -g uipro-cli`（README.md:269，无 npx 形式）。
- **构建副产物误提交**：.claude/skills/ui-styling/scripts/.coverage（coverage.py SQLite 库）。
