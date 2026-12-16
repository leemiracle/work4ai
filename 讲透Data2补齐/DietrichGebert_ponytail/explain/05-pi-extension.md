# pi-extension/ 与 scripts/check-*：pi 宿主适配器与一致性校验链

## 角色定位

`pi-extension/index.js`（255 行）是 pi 及 OMP 宿主的扩展入口， ponytail 全家桶里代码浓度最高的一个文件：别的宿主靠钩子 JSON + 独立脚本拼装，pi 宿主把模式解析、命令注册、状态栏、系统提示注入全并进这一个 default export。`scripts/check-*.js` 三件套（check-rule-copies、check-versions、build-openclaw-skills）与 `pi-extension/test/` 两个测试文件共同构成全仓"多平台一致性"的校验链——ponytail 以近十种宿主格式分发同一套规则，没有这五道闸就会静默漂移。

## 内部结构

**index.js 分四层**。纯函数层全部具名导出可单测：`completePonytailArgs` 生成参数补全（`pi-extension/index.js:26-30`），L24-25 注释解释为何只列值不列描述——"pi submits on Enter, so a bare 'default' would run without a mode"，且每级一条描述等于把 SKILL.md 的 Levels 表复制第二遍；`resolveSessionMode`（L32-45）倒序扫会话条目找 `customType === 'ponytail-mode'`；`parsePonytailCommand`（L47-69）产出 status/set-mode/set-default/invalid 四型。命令层：`registerCommand("ponytail")` 主命令（L127-161）配补全与三类分支，`default` 分支在 env 覆盖时会如实报告"Saved default X, but env override keeps default at Y"（L142-146）；五个别名命令（L163-186）全部走 `sendAlias`。会话层：`setMode` 用 `pi.appendEntry("ponytail-mode", {mode})` 把档位写进会话历史（L106），这使 `/resume`、`/fork` 后 `restoreSessionMode` 能从 `sessionManager.getBranch()` 找回档位（L197-201）——**pi 宿主的状态持久化不靠旗标文件而靠会话条目**，与 Claude Code 宿主的 `.ponytail-active` 旗标是两套并行的机制。注入层 `before_agent_start`（L230-253）四分支：off 时主动 `delete sections.ponytail` 清上一回合残留（#953）；有 `systemPromptOptions.sections` 则写结构化 section（其他扩展改自己的 section 时缓存前缀得以保住）；OMP 传数组则追加一项（#776）；兜底字符串拼接前判空防 "undefined" 字面量进提示（#439、#440）。

**helpers.test.js 的压轴测试是全仓质量样板**（`pi-extension/test/helpers.test.js:164-179`）：它不造 fixture，而是 `new URL("../../skills/ponytail/SKILL.md", import.meta.url)` **读真的 SKILL.md** 过滤后断言三行规则原文仍在——"Bug fix: before you edit, grep every caller"、"Never cut: validation at trust boundaries"、`shortcut:` 注释规范。过滤器若哪天误吞规则措辞，这个测试直接红。其上两个测试（L135-148、L150-162）先在合成文本上钉死分类学：带引号的 `- lite: "..."` 才是每档示例，无引号的 `- Full: ...` 是普通规则 bullet 任何档都得留。

## 外部连接

index.js 顶部的 `createRequire` 桥（L1-14）是架构声明：pi 扩展是 ESM，hooks 世界是 CJS，一根 require 线把 `ponytail-config.js` 的九个符号与 `ponytail-instructions.js` 拉进来——pi、Claude Code、OpenCode（`.opencode/plugins/ponytail.mjs:26` 同样 require）三宿主共享同一份模式语义与规则集构建器，"one source of truth"。校验链侧：`scripts/check-rule-copies.js` 以 AGENTS.md 剥掉末段自指段为 canonical（`scripts/check-rule-copies.js:15-16`），七副本逐一归一比对（L19-28，kiro/cursor 剥 frontmatter、其余直读），再对 SKILL.md 与 AGENTS.md 双源钉 10 条 INVARIANTS 短语金丝雀（L44-55）；`scripts/check-versions.js` 管 `VERSION_FILES` 七文件同钉一个 X.Y.Z（`scripts/check-versions.js:21-29`：五个宿主 plugin.json + gemini-extension.json + package.json），禁 `^` 范围语义（PINNED_SEMVER L19），tag 推送时还须与 `GITHUB_REF_NAME` 相等（L52-62）；`scripts/build-openclaw-skills.js` 从 skills/ 再生 `.openclaw/skills/`，body 逐字拷贝"so the ruleset never drifts; only the frontmatter is rewritten"，只因 OpenClaw 要求 description 单行 160 字符内才重写头部（L5-10 注释）。

## 数据流

pi 宿主一次会话的档位流：启动 `session_start` → `getDefaultMode()` 读 env/config → `restoreSessionMode` 尝试从会话条目恢复 → 状态栏 `syncStatus` 画 `● 🐴 ponytail: ⚡ FULL`（L94-98，🌿/⚡/🔥 三级图标，`hideStatus` 时整段跳过）→ 用户敲 `/ponytail ultra` → `parsePonytailCommand` 判 set-mode → `appendEntry` 落史 + 状态栏刷新 + notify → 下一回合 `before_agent_start` 把 `getPonytailInstructions(mode)` 注入系统提示。输入监听 `pi.on("input")`（L188-195）抓 "stop ponytail"/"normal mode" 整句关停。版本链的数据流是单向收敛：开发者手工 bump 七文件 → check-versions 全等断言 → tag CI 与 `GITHUB_REF_NAME` 对照，三关全过才允许发布。

## 设计决策

三条。一，**宿主事件名方言表**：L212-213 注释记录 "Pi re-emits session_start on /new, /resume and /fork; OMP emits session_switch and session_branch instead"，于是 `for (const eventName of ["session_tree", "session_switch", "session_branch"])` 一律接 `restoreSessionMode`——用订阅清单抹平两宿主生命周期差异。二，**check-versions 的存在理由是真实事故**：v4.8.0 发布时七个清单集体停留在 4.7.0，互相"一致"骗过了只做互检的旧测试（`check-versions.js:7-11` 注释引 #260、#262）——**互检防不了集体漂移，必须锚一个外部基准（release tag）**。三，**sendAlias 的展开陷阱**（L111-125）：`pi.sendUserMessage` 不自动展开技能命令，漏传 `expandPromptTemplates: true` 时别名落成字面文本 `/skill:ponytail-review` 而技能体永远到不了 agent；忙时改 `deliverAs: "followUp"` 排队。

## 新人提示

改模式语义先改 `hooks/ponytail-config.js` 再看本文件是否需要跟（补全列表、解析器都从 RUNTIME_MODES 派生）；改 SKILL.md 规则措辞跑 `node --test pi-extension/test/`，L164 的回归测试与 check-rule-copies 的金丝雀双闸同守。加新宿主清单文件时把它塞进 check-versions 的 VERSION_FILES 数组（L21-30 注释明示"Add new host manifests here so a future ecosystem can't drift unnoticed"），版本字段必须是钉死的 X.Y.Z。`.openclaw/skills/` 是生成物勿手编，改描述去 build 脚本的 DESCRIPTIONS 表（L17-24）再跑生成。
