# commands/ 与 .opencode/command/：一套命令的双平台逐字分发

## 角色定位

`commands/` 六个 TOML 与 `.opencode/command/` 六个 MD 是同一组斜杠命令的两个宿主适配层：Claude Code 读 TOML（Gemini CLI 亦复用，见 `tests/commands.test.js:3-4` 注释），OpenCode 读 MD。每个文件只有两样东西——description 与 prompt，prompt 即发往模型的完整指令文本，没有代码。六命令构成 ponytail 的产品面：`ponytail`（档位切换+懒人阶梯）、`ponytail-review`（当前变更评审）、`ponytail-audit`（全仓审计）、`ponytail-debt`（收割 `shortcut:` 注释成债务台账）、`ponytail-gain`（基准分数板）、`ponytail-help`（速查卡）。这套"纯文本即命令"的形态意味着：**内容分发的正确性完全靠文件同步纪律**，于是仓里长出了一整套防漂移机制，本篇另一半篇幅就在讲它。

## 内部结构

TOML 侧以 `commands/ponytail.toml` 为例：description 一行"Switch ponytail intensity level (lite/full/ultra/off)"，prompt 从 "Switch to ponytail {{args}} mode" 起，内嵌 YAGNI 阶梯全文与 `shortcut:` 注释规范。MD 侧 `​.opencode/command/ponytail.md` 同构：frontmatter 一行 `description: ...`，正文即 prompt。**实测六份对齐度分三档**：`ponytail-audit`、`ponytail-review`、`ponytail-gain` 三份 prompt 与 TOML 逐字节相同；`ponytail-help` 在还原 TOML 引号转义后相同；`ponytail` 差一处平台占位符——TOML 用 `{{args}}`、MD 用 `$ARGUMENTS`，这是两宿主各自的参数展开语法，属合法差异。**真漂移在 `ponytail-debt`**：TOML 版台账行格式是 ``<file>:<line> — <what was simplified>``（em-dash），MD 版是 ``<file>:<line>, <what was simplified>``（逗号）——两平台产出的台账格式不一致，是全组唯一的内容级分叉（引用时注意两版行为不同）。

六条 prompt 各有鲜明工程性格：audit 限定"至多 20 条编号发现、按 Must/Should/Nice 分组、每条四 bullets（What this is/Problem/Fix/If we skip it）"（`commands/ponytail-audit.toml` prompt 中段），并以 "Before calling code unused, grep the whole tree" 防误报死代码；debt 给出完整 git grep 表达式，匹配 `#`、`//`、`/*` 三种注释前缀的 `shortcut:`/`ponytail:` 标记；gain 把基准结果硬编码进文本（"Lines of code 47% (down 53%)" 等，来源 `benchmarks/results/2026-10-07-agentic.md`），并用大写 NEVER 禁令堵住模型现编"本仓节省数字"的口子——"the unbuilt version was never written, so there is no real baseline"（`commands/ponytail-gain.toml`）。

## 外部连接

命令文本的规范源头是 `pi-extension/index.js`：`tests/commands.test.js:17-18` 用正则从该文件抓 `registerCommand` 注册清单，作为"权威命令集"，再断言每个注册命令在 `commands/` 与 `.opencode/command/` 都有适配文件（L24-40）。测试文件头注释（L2-7）记录了防的病：`/ponytail-help` 曾在 README 与速查卡里宣传、两个适配文件却都缺席。同构的分发网络还有**规则侧七副本**：`.agents/rules/ponytail.md`、`.clinerules/ponytail.md`、`.qoder/rules/ponytail.md`、`.windsurf/rules/ponytail.md` 四份经 cmp 实测**逐字节相同**；`.kiro/steering/ponytail.md` 与 `.cursor/rules/ponytail.mdc` 仅多各自 frontmatter（kiro 是 `title`+`inclusion: always`，cursor 是 `description/globs/alwaysApply: true`），正文与前者相同；`.github/copilot-instructions.md` 是第七份。七副本的 canonical 是 `AGENTS.md` 去掉末段自指说明（`scripts/check-rule-copies.js:15-16` 的正则剥除）。

## 数据流

用户在 Claude Code 敲 `/ponytail ultra` → 宿主以 `{{args}}=ultra` 展开命令 prompt → 连同对话送模型；OpenCode 侧同一条命令走 MD 模板 `$ARGUMENTS` 展开。注意命令链与钩子链是**并行双轨**：`hooks/ponytail-mode-tracker.js:51-108` 在 UserPromptSubmit 层截获 `/ponytail` 前缀做真实档位切换（写旗标文件），而命令 prompt 本身则负责让模型当回合按懒人规则行事——两个机制处理同一条输入的不同侧面。规则侧数据流是单向星形：`AGENTS.md` 为中心，SKILL.md 为"runtime source of truth"（`scripts/check-rule-copies.js:39` 注释），但 SKILL.md 比紧凑副本长、无法逐字节比，所以用 10 条 INVARIANTS 短语（"in this codebase"、"grep every caller"、"never about the change itself"、"shortcut: <the limit>, <when to upgrade>"、"correct on edge cases"、"Lazy code without its check is unfinished"、"validation at trust boundaries"、"prevents data loss"、"security"、"accessibility"，`scripts/check-rule-copies.js:44-55`）作金丝雀——两处都须含每个短语，改措辞即 fail，提醒同步传播。

## 设计决策

三选。一，**逐字分发而非按宿主改写**：同一 prompt 原样进 TOML 与 MD，占位符是唯一豁免；这把"多平台行为一致性"压缩成"文件相等"一个可测属性，`tests/commands.test.js:63-79` 甚至把四份 debt 副本里写的 grep 正则抽出来喂给真 grep 跑样例（#810 教训：副本正则曾漏 C 风格块注释，台账静默跳过所有 C/Java/CSS 标记），**测的是文档里写的命令本身，不是它的复述**（L44-45 注释）。二，**金丝雀而非全等**：SKILL.md 与 AGENTS.md 内容长度天然不同，check-rule-copies 只钉 10 条承载规则的短语，注释给出升级路径"若真漏过漂移，改为从 SKILL.md 生成副本"。三，**数字硬编码+来源标注**：gain 不实时算分而是固化已发布基准并注明来源文件，杜绝每次问答现跑一次基准的浪费与漂移。

## 新人提示

新增命令五步清单：pi-extension `registerCommand` 注册 → 写 `commands/<name>.toml` → 写 `.opencode/command/<name>.md`（description 与 prompt 逐字照抄，参数占位符按平台换）→ 视情况补 skills/ 与 .openclaw/skills/ 副本 → 跑 `node --test tests/commands.test.js`。改 debt 的 grep 正则要同步四处副本（tests/commands.test.js:46-51 的 debtCopies 数组列出全部四份）。`ponytail-debt` 的 em-dash/逗格分叉是现存唯一已知漂移，修它顺手把两版台账格式统一即可。规则侧改任何一条 INVARIANTS 短语会立刻 fail CI，正确动作是同步改 SKILL.md 与 AGENTS.md 两处再传播七副本。
