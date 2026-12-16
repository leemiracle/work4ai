# 06 命令三载体矩阵与技能正本：一份文本的九次转世

> 锚说明：`pi/index.js` = `pi-extension/index.js`（255 行）、`commands.test.js` = `tests/commands.test.js`、`check-rule-copies.js` = `scripts/check-rule-copies.js`、`build-openclaw-skills.js` = `scripts/build-openclaw-skills.js`。skills 六目录以 `skills/<name>/SKILL.md` 计行。行号以各文件自身计。

## 角色定位

ponytail 对用户暴露六个命令（ponytail/ponytail-review/ponytail-audit/ponytail-debt/ponytail-gain/ponytail-help）与六个技能（同名）。宿主吞命令的机制有三种互不兼容的格式——pi 的 registerCommand API、Claude/Gemini 的 `commands/*.toml`、OpenCode 的 `.opencode/command/*.md`——于是形成**命令三载体矩阵**：同一份提示词正文，三种文件形态逐字并存。技能侧则是**正本-拷贝族**：`skills/ponytail/SKILL.md` 是运行时唯一正本（instructions.js 现场读它做注入，见 03 篇），AGENTS.md 是给"只读上下文文件"宿主的 32 行紧凑体，七个宿主规则目录各放一份逐字节拷贝。

这个子系统的全部工程努力都花在**防漂移**上：一份文本养活九个落点（3 命令载体 + 正本 + AGENTS + 7 规则拷贝 + OpenClaw 生成物），任何手工双写都会腐化。仓里的答案是 CI 对账 + 金丝雀断言。

## 内部结构

**三载体矩阵**。canonical 集在 pi/index.js：`registerCommand("ponytail", ...)`（pi/index.js:127-161，描述动态拼自 RUNTIME_MODE_LIST，pi/index.js:21-22）与五个 sendAlias 别名命令（pi/index.js:163-186——handler 把 `/ponytail-review` 转发为 `/skill:ponytail-review` 消息；pi/index.js:115-124 注释记录了 expandPromptTemplates 陷阱：不展开则字面文本落进对话、技能体永远到不了 agent）。文件载体两份：`commands/*.toml`（description + prompt 两键，Claude Code 用、Gemini CLI 复用——commands.test.js:3-4 注释）与 `.opencode/command/*.md`（frontmatter description + 正文模板，01 篇的 ponytail.mjs 读它注册）。**同源的证据在占位符方言**：`.opencode/command/ponytail.md` 正文写 "Switch to ponytail $ARGUMENTS mode"，`commands/ponytail.toml` 的 prompt 写 "Switch to ponytail {{args}} mode"——除 `$ARGUMENTS`→`{{args}}` 这一处宿主方言，六对文件正文逐字相同。

**对账三闸**（tests/commands.test.js）：

1. 注册集完整性：从 pi 源码正则抽 registerCommand 名单，断言每个都有 toml 与 md（tests/commands.test.js:24-39）——头注释（L3-7）坦白动机：`/ponytail-help` 曾在 README 和帮助卡里宣传却两个文件都没有，此测试守这种漂移。
2. **四副本 grep 实测**（tests/commands.test.js:41-78）：ponytail-debt 的扫描正则出现在四个落点（skills 正本、.openclaw 生成件、toml、md），测试不重述正则而是把每个落点**文档里写的** git grep 表达式抠出来喂给真 grep 跑样本——注释（L54-56）说透原则："a copied regex only tests the copy"（复述正则只能测到复述）。样本覆盖 #810 的教训：C 风格 `/* ponytail: */` 块注释曾被四副本集体漏掉，账本静默跳过全部 C/Java/CSS 标记。
3. 全量命令语义实测（tests/commands.test.js:80-93）：在临时目录真跑 SKILL.md 里反引号包的完整 git grep 命令，断言 .git/node_modules/dist/build/.next 全被 .gitignore 语义排除（#948、#1100）。

**技能正本**。`skills/ponytail/SKILL.md`（52 行）是注入的运行时源头：frontmatter 带 name、description（折叠块写明触发词 "Use on any coding task... or complains about over-engineering or bloat"、Levels 提示）、`argument-hint: "[lite|full|ultra|off]"`、license（SKILL.md:1-11）。正文结构：人设段（L15）→ Before you write（L19-21）→ **六级最短完备阶梯**（L25-32：需要存在吗→仓里已有→标准库/平台→已装依赖→一行→最小可行）→ 十条规则 bullet（L34-42）→ Never cut 清单（L44）→ Levels 表（L46-52，lite/full/ultra 三行——正是 instructions.js filterSkillBodyForMode 按档过滤的表格目标，见 03 篇）。五个子技能各为一目录（review 101 行/audit 103 行/debt 44 行/gain 52 行/help 76 行，合计 428 行），frontmatter description 全部写明自然语言触发词与斜杠命令双入口。`skills/plugin.json`（三键，`"skills": "."`）是 Grok 市场路径的子目录 manifest（02 篇）。

**AGENTS.md 紧凑体（32 行）**。内容 = SKILL.md 正文剥 frontmatter、剥 Levels 表、尾注加一行自指幽默："(Yes, this file also applies to agents working on the ponytail repo itself. Especially to them.)"（AGENTS.md L32）。它是"常开上下文"宿主的载体——Gemini 的 contextFileName 指它、Kimi 的 systemPromptPath 指它（且必须 <32KB，kimi-plugin.test.js:22）、Qoder 从仓根自动读它。

**规则拷贝族与守护**。check-rule-copies.js 两层校验：七个宿主规则文件（.cursor/rules/ponytail.mdc、.windsurf/rules/ponytail.md、.clinerules/ponytail.md、.agents/rules/ponytail.md、.qoder/rules/ponytail.md、.github/copilot-instructions.md、.kiro/steering/ponytail.md）各自剥掉宿主 frontmatter 后与 AGENTS.md 的 canonical（去尾注）**逐字节比对**（copies 数组与循环在 check-rule-copies.js:20-35）；SKILL.md 与 AGENTS.md 之间不做全等（正本更长），改用 **10 条 INVARIANTS 金丝雀**（check-rule-copies.js:44-60）——`in this codebase`（阶梯第二级，#217）、`grep every caller`（根因修复，#245）、`never about the change itself`、`shortcut: <the limit>, <when to upgrade>`、`correct on edge cases`、`Lazy code without its check is unfinished`，以及 Never cut 四项逐条钉死（validation at trust boundaries/prevents data loss/security/accessibility）。注释（check-rule-copies.js:38-41）把机制说透："canary, not full equality... Changing a rule's wording trips this, which is the reminder to propagate it everywhere. Upgrade path: generate the copies from SKILL.md if this ever misses a real drift."

**生成式拷贝**：OpenClaw/ClawHub 的 `.openclaw/skills/` 不是手写而是 build-openclaw-skills.js 从 skills/ 生成——body 逐字拷贝（头注释："The body is copied verbatim... so the ruleset never drifts"），只重写 frontmatter 的 description 为单行 <160 字符版本（ClawHub 格式约束），stale 拷贝由 tests/openclaw-skills.test.js 红灯。

## 外部连接

- **pi/index.js ↔ 三载体**：注册名是矩阵的 canonical 源；completePonytailArgs（pi/index.js:26-30）的补全候选（四档 + status + default×4）与命令描述同源于 RUNTIME_MODES。
- **commands/*.toml ↔ Gemini/Claude**：Gemini 按目录自动发现 toml 注册命令；Claude Code 的插件命令层同源。
- **.opencode/command/*.md ↔ ponytail.mjs**（01 篇）：readCommands 现场解析注册，withArguments 处理 $ARGUMENTS。
- **SKILL.md ↔ instructions.js**（03 篇）：`getPonytailInstructions` 读它按档过滤成注入文本——**技能文件同时是注入正本**，这是全仓最关键的一条边。
- **AGENTS.md ↔ 七规则拷贝 ↔ Gemini/Kimi/Qoder/Copilot Chat/Cursor/Windsurf/Cline/Kiro**：check-rule-copies.js:20-28 的 copies 数组即宿主清单。
- **band 的命令按钮**（05 篇）：Review/Audit/Board 经 `$.command.run` 敲的正是这套命令，四子系统在此闭环。

## 数据流

**技能注入流**（核心流）：宿主事件触发钩子 → instructions.js 读 skills/ponytail/SKILL.md → filterSkillBodyForMode 剥 frontmatter、按档过滤 Levels 表行与 worked example 行 → 拼档位头注入系统提示。**用户从不在运行时读 SKILL.md 原文——读到的永远是过滤产物**。

**命令分发流**：用户敲 `/ponytail-review` → pi 宿主走 registerCommand handler → sendAlias 转成 `/skill:ponytail-review` 消息（expandPromptTemplates 展开）；Claude/Gemini 宿主读 toml 的 prompt 模板；OpenCode 宿主读 md 正文、$ARGUMENTS 换成用户参数后经 ctx.session.prompt 重发（01 篇）。三条路最终都把**同一份正文**送进对话。

**改动传播流**：改 SKILL.md 正文 → 跑 check-rule-copies.js：金丝雀措辞变了就红 → 手工同步 AGENTS.md → 七拷贝逐字节对账逼你同步 → pi/toml/md 命令正文若含同措辞再同步三载体 → `node scripts/build-openclaw-skills.js` 重新生成 .openclaw → tests 全绿。九个落点一次改动全量到达。

## 设计决策

- **正文单源、格式多形**：三载体不共用文件是因为宿主只认自家格式，但正文逐字相同 + 占位符方言唯一差异，使"同源"可被机器检验（diff 后置零）。
- **canonical 选在代码里而非文件里**：命令名单以 pi 注册为准（tests/commands.test.js:16-18 从源码正则抽取），因为代码是唯一必然与行为同步的载体——/ponytail-help 漂移事故正是文件侧先宣传、文件后缺失。
- **逐字节与金丝雀分级**：拷贝族用字节全等（它们本就该是 AGENTS.md 的复制品）；正本与紧凑体之间用金丝雀（结构本就不同，全等会逼人删正本的 Levels 表）。**校验强度匹配文本关系**，而不是一律最强。
- **测文档里写的命令而非复述**：debt 四副本测试把落点文档中的正则抠出来真跑——测试对象是"用户将真实执行的东西"，这是对文档型资产的最高保真测试法。
- **生成优于拷贝（能用就用的地方）**：OpenClaw 拷贝用脚本生成 + stale 检测，因为它的差异（description 单行化）是纯机械变换；七个规则拷贝没生成是因各宿主 frontmatter/路径规则琐碎，机械生成成本高于字节对账——两种策略各用在刀刃上，升级路径注释预留了"以后全生成"。
- **AGENTS.md 自指尾注是治理装置**：一句 "(Yes, this file also applies to agents working on the ponytail repo itself...)" 让本仓自己的开发 agent 也吃这份规则——仓的每个 PR 都是规则的 dogfooding。

## 新人提示

- 改规则措辞的完整清单：skills/ponytail/SKILL.md（正本）→ AGENTS.md → 七个规则拷贝 → 命令正文若含该措辞则 toml+md 双改 → 跑 `node scripts/check-rule-copies.js` 与 `node --test tests/`。改完 commit 前 diff 应显示九处一致的变更。
- 新命令上线五件套：pi 注册、commands/*.toml、.opencode/command/*.md、（可选）skills/<name>/SKILL.md、README/帮助卡宣传——tests/commands.test.js 只守前三件，宣传漂移要靠 review。
- Levels 表行的格式被 instructions.js 的正则锁定（`| **lite** |` 加粗标签，instructions.js:22-26）；改成 `| lite |` 会让档位过滤静默失效、三行全注入。
- worked example 必须带引号值（`- lite: "..."`），不带引号的 `- Full: ...` 会被当普通规则在所有档保留（instructions.js:28-31）——这是特性，写新示例时遵守。
- `.openclaw/` 永远手改无效：构建脚本会覆盖；改完 skills/ 记得 `node scripts/build-openclaw-skills.js` 再 commit，否则 stale 测试红。
- pi 命令别名依赖 expandPromptTemplates（pi/index.js:115-124），给新宿主做命令转发时先确认该宿主的消息展开语义，否则技能体静默不加载——这个坑在 pi 上踩过并写进了注释。
