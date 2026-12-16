# addyosmani/agent-skills 上手指南（ONBOARDING）

> 图谱基线：84 节点 / 192 边 / 13 层 / 16 步 tour @ commit 5e262b2 · 74 文件 fingerprints 基线 · validator 0 issues
> 本文档所有 `文件:行号` 锚均经源码逐条核实（2026-11-13）。

## 1. 这个仓库是什么（一句话钉版）

Addy Osmani（Chrome 团队资深工程负责人）把**资深工程师的软件交付纪律**——何时写 spec、怎么切任务、如何测试/评审/上线——编码成 23 个可被 AI coding agent 自动执行的"技能"（SKILL.md 工作流），覆盖从 idea 到 ship 的完整生命周期，并以 Claude Code 插件形态分发（`README.md:1-3`"Production-grade engineering skills for AI coding agents"）。它不是提示词集合，而是**带验证门与反合理化条款的流程执法器**：每个技能都有 Common Rationalizations（借口反驳表）与 Red Flags（违规信号）节，专门对治 agent 走捷径的天性（`README.md:271-277` "Why Agent Skills?" 一节点明此动机）。

## 2. 仓库结构与资产统计

全仓 74 个源文件（不含 .git 与工具产物），五类资产：

| 资产 | 位置 | 数量 | 说明 |
|---|---|---|---|
| 技能 | `skills/<name>/SKILL.md` | 23（22 lifecycle + 1 meta） | `README.md:125`、`README.md:247` 双处钉版 |
| 命令 | `.claude/commands/*.md` + `.gemini/commands/*.toml` | 7+7 | 同一编排的双方言镜像 |
| Persona | `agents/*.md` | 3 + README | code-reviewer / security-auditor / test-engineer |
| Hooks | `hooks/` | 3 组 6 脚本 + 2 文档 + hooks.json | 注入链 / SDD 缓存 / simplify 遮蔽 |
| 支撑 | `references/`(5) `docs/`(7) 校验器 CI | 13 | checklist、接入指南、validate-skills.js |

技能按六阶段分组：Define(interview-me, idea-refine, spec-driven-development) → Plan(planning-and-task-breakdown) → Build(incremental-implementation, context-engineering, source-driven-development, doubt-driven-development, frontend-ui-engineering, api-and-interface-design, test-driven-development) → Verify(browser-testing-with-devtools, debugging-and-error-recovery) → Review(code-review-and-quality, code-simplification, security-and-hardening, performance-optimization) → Ship(git-workflow-and-versioning, ci-cd-and-automation, deprecation-and-migration, documentation-and-adrs, shipping-and-launch)。元技能 using-agent-skills 横贯全部（`CLAUDE.md:17-22` 的分阶段清单）。

## 3. 核心架构：三层编排模型（全库最重要的 20 行）

`AGENTS.md:68-78` 定义了不可混淆的三层：

- **Skills（how）**——带步骤与退出标准的工作流，意图命中即强制跳转；
- **Personas（who）**——带视角与输出格式的角色（子代理）；
- **Slash commands（when）**——用户侧编排入口。

两条铁律（`AGENTS.md:76`）：**"the user (or a slash command) is the orchestrator. Personas do not invoke other personas."** 以及（`AGENTS.md:78`）全库唯一背书的多 persona 编排模式是**并行扇出+合并**（/ship 用之），明令禁止造"router persona"——路由是命令层与意图映射的职责。这个约束与 Claude Code 子代理"不能再派子代理"的平台限制互为印证（`AGENTS.md:82`）。

## 4. 发现机制：SessionStart 注入链与元技能路由器

技能怎么被 agent 用起来？答案是一条 hook 注入链：

1. `hooks/hooks.json:3-13` 注册 SessionStart 事件执行 `bash ${CLAUDE_PLUGIN_ROOT}/hooks/session-start.sh`；
2. `hooks/session-start.sh:4` 自注释 "Injects the using-agent-skills meta-skill into every new session"——脚本把 `skills/using-agent-skills/SKILL.md` 全文 cat 出来；
3. `hooks/session-start.sh:17-21` 用 `jq -cn --arg message` 构造 `{"priority":"IMPORTANT","message":...}` 消息（jq 负责转义，防 markdown 内容打碎 JSON）；
4. 缺 jq 时（`hooks/session-start.sh:9-12`）降级输出 INFO 级提示并 `exit 0`，技能仍可单独使用——优雅降级而非报错。

被注入的元技能（186 行）是全库路由器：`skills/using-agent-skills/SKILL.md:12-41` 的 ASCII 发现流程图按任务形态分流（"Don't know what you want yet? → interview-me"），在图谱中形成 **22 条 related 边**指向其余全部技能；`:137-157` 给出 15 步完整 lifecycle 序列；`:161-187` 的 Quick Reference 表按 Phase 列出 22 个 lifecycle 技能的一句话摘要。它还内嵌六条"不可协商"操作行为（`:47-110`）：显式陈述假设、主动管理困惑、技术性反对（反谄媚）、强制简单性、范围纪律、验证优先——这六条跨技能常驻，本质是把 senior 工程师的职业操守写进了系统提示词。

## 5. Hooks 深水区：两条工具链基础设施

除注入链外，hooks/ 还有两组成对脚本（各自有配套 md 文档与测试脚本）：

- **SDD 缓存对**（服务 source-driven-development 技能）：`hooks/sdd-cache-pre.sh` 是 WebFetch 的 PreToolUse hook——缓存键为 sha256(URL) 截断 128 位，**无 TTL，新鲜度完全委托源站 HTTP 验证器，304 Not Modified 是唯一命中信号**（`hooks/sdd-cache-pre.sh:5-7`）；命中时 `exit 2` 并把缓存正文写到 stderr 冒充 WebFetch 结果；无 ETag/Last-Modified 的响应永不缓存。post 脚本在 WebFetch 后落盘并补抓 ETag。设计动机：SDD 技能要求反复核对官方文档，此缓存把重复抓取变成 304 一次 HEAD。
- **simplify-ignore 遮蔽器**：`hooks/simplify-ignore.sh:4-7` 注释钉版四事件职责——PreToolUse Read 把被标记块原地替换为 `BLOCK_<hash>` 占位（真身进备份），PostToolUse Edit/Write 展开占位再重遮蔽，**Stop 时从备份还原真实文件**（`hooks/simplify-ignore.sh:144`）。会话期内磁盘上永远是占位符版本，防止 code-simplification 技能误改用户声明"别动"的代码块。

## 6. 质量防线：校验器 + CI 三 job

`scripts/validate-skills.js`（220 行、零依赖 Node）是技能内容的执法者，实测 `23 skills checked — 0 error(s), 0 warning(s) — PASSED`（exit 0）。关键设计：

- 五类硬错误挡 CI：缺 SKILL.md、坏 frontmatter、`name`≠目录名、description 超 1024 字符（`scripts/validate-skills.js:29`，因为描述会被注入 system prompt）、缺五大必需节（`:34-40`：Overview/When to Use/Common Rationalizations/Red Flags/Verification）；
- **豁免名单 validator-owned**（`:46-49`）：仅 using-agent-skills（路由文档无验证语义）与 idea-refine（早于规范的 legacy 结构）两条豁免，理由强制写在名单里；若技能自己在 frontmatter 声明 `type: meta` 或 `exempt: sections` 而不在白名单，直接 fail loud（`:148-156`）——贡献者无法绕过校验器；
- 十个正则（`:54-65`）只认显式引用形态（反引号短语+ASCII 箭头）检测跨技能死引用，warning 级不挡 CI。

CI 侧 `.github/workflows/test-plugin-install.yml` 三个 job 串联：validate-skills（跑校验器）→ validate（装 Claude Code 跑 `claude plugin validate .`）→ test-install（真实执行 `marketplace add`+`install agent-skills@addy-agent-skills`，`:41-56`）——把"插件装不上"变成 push 即爆的回归测试。

## 7. 多工具生态适配

同一套资产面向两类环境：**有 slash 命令的**（Claude Code：`.claude/commands/` 7 命令；Gemini CLI：`.gemini/commands/` 7 个 toml 镜像）；**无命令的**（Cursor/Copilot/OpenCode/Windsurf，docs/ 各一份接入指南）。OpenCode 方案在 `AGENTS.md:24-56`：用 skill 工具+意图映射表（"Feature → spec-driven-development, then incremental-implementation, test-driven-development"），并配反合理化条款（"This is too small for a skill" 这类念头被明令忽略）。/build 有 auto 自治模式（单次审批后逐任务 RED→GREEN→commit 不停人，`.claude/commands/build.md:7-10`），六类停机条件里甚至包括"**任何不能用 git revert 撤销的事**"（`build.md:36-39`）。

## 8. 上手路径与勘误清单（源码级实证）

**建议阅读序**（= tour 前 8 步）：README → AGENTS.md → plugin/marketplace 清单 → skill-anatomy.md → validate-skills.js → CI → hooks 注入链 → 元技能。

**勘误与不对称（全部源码核实）**：
1. **AGENTS.md 的 zip 要求是死文档**：`AGENTS.md:102` "Zip file: Must match directory name exactly: `{skill-name}.zip`"、`:174` 给出 `zip -r` 命令、目录结构图把 zip 标为 Required——但全仓 `find -name '*.zip'` 为 **0 个**；该模板段还残留 claude.ai 运行时路径 `/mnt/skills/user/`（`AGENTS.md:127`、`AGENTS.md:166`），属早期通用模板未随本仓实际形态清理。
2. **plan/planning 命令名不对称**：`.claude/commands/plan.md` 与 `.gemini/commands/planning.toml` 内容逐字镜像（description 与 prompt 全同），但文件名不同→Claude Code 里命令是 `/plan`、Gemini CLI 里是 `/planning`；其余 6 对文件名完全一致。
3. **校验器十正则的表格盲区**：Quick Reference 表格（`using-agent-skills/SKILL.md:161-187`）中技能名为裸文本无反引号，不匹配任何 SKILL_REF_PATTERNS；当前因 flowchart 箭头形态（`──→ skill-name` 被 `:63` 正则覆盖）未实际漏报，但"只出现在表格里的引用"是死引用检测的已知盲区。
4. **idea-refine 双重特殊**：既在豁免名单（legacy 节结构），又是全库唯一多文件技能（frameworks/refinement-criteria/examples+scripts/idea-refine.sh 共 5 文件；其余 22 技能均为单 SKILL.md，遵循 CLAUDE.md"内容超 100 行才拆支撑文件"的约定）。
5. **README 表述与 validator 的微妙差**：README.md:125 说 22 lifecycle + 1 meta，但 skills/ 实际 23 目录含 idea-refine 的 4 个非 SKILL.md 支撑文件——"23 skills"按目录数、文件则 26 个，口径引用时需注意。

**一句话总结**：这是"把工程纪律产品化为 agent 可执行资产"的范本仓库——三层编排宪法 + hook 注入路由 + validator 执法 + CI 实装测试四件套，共同保证"senior 工程师的工作方式"不靠自觉而靠结构落地。
