# skills/ponytail/SKILL.md 与 i18n/：规则真源与四语门户

## 角色定位

`skills/ponytail/SKILL.md`（52 行）是整个产品的**规则真源**：Claude Code 的技能加载、hooks 的规则集注入（`hooks/ponytail-instructions.js:9` 指定 `SKILL_PATH` 指向它）、AGENTS.md 及七个平台副本，全部从这里派生。`skills/` 下另有五个子技能目录（ponytail-review/audit/debt/gain/help 各一个 SKILL.md），与 `commands/*.toml` 的 prompt 同源。`i18n/` 四份 README（zh-CN/ja/ko/es）是面向人的多语言门户；`opencode.json` 是个空壳占位。这组文件共同回答一个问题：**一份规则如何同时服务机器（技能加载器）与人（GitHub 访客）而不分叉**。

## 内部结构

**SKILL.md 的解剖**。frontmatter 四键（`skills/ponytail/SKILL.md:1-11`）：`name`、多行折叠的 `description`——它不只是文档，是技能挑选器的触发器，内嵌 "ponytail"、"be lazy"、"simplest solution"、"yagni" 等显式触发词与使用场景清单；`argument-hint: "[lite|full|ultra|off]"`；`license: MIT`。正文五段：人设段（L13-17，"The best code is the code never written" 金句+结尾汇报义务）；Before you write（L19-21，范围=callers/tests/fixtures/config/exports）；六级阶梯（L23-32：需要存在吗→仓里已有→标准库/平台特性→已装依赖→一行→最小实现）；十条规则 bullets（L34-42，核心三条是 "Be lazy about the solution, never about the change itself"（L34）、修 bug 前 "grep every caller"（L38）、`shortcut: <the limit>, <when to upgrade>` 注释规范（L42））；Never cut 不可切清单（L44，信任边界校验/防数据丢失的错误处理/安全/无障碍/硬件校准/用户明确要求）。**Levels 表（L46-52）是唯一按档分叉的内容**——`| **lite** |`/`| **full** |`/`| **ultra** |` 三行，正是 `filterSkillBodyForMode` 的 tableLabel 正则（`hooks/ponytail-instructions.js:22-25`）筛的靶子：lite 档会话看不到 ultra 行，反之亦然，其余 49 行全档共享。当前版本没有带引号的 `- lite: "..."` 示例行，那套引号判别（L32-36）是防未来加示例时的误删保险。

**与 AGENTS.md 的亲缘**：AGENTS.md（33 行）是 SKILL.md 正文的紧凑体加末段自指 "(Yes, this file also applies to agents working on the ponytail repo itself. Especially to them.)"——七平台规则副本全部等于 AGENTS.md 剥掉这一段（`scripts/check-rule-copies.js:15-16`），而 SKILL.md 因更长不做逐字节比对、只受 10 条 INVARIANTS 金丝雀约束。

## 外部连接

SKILL.md 的消费方可列一张完整清单：`ponytail-instructions.js` 运行时读取并按档过滤（失败时 fallback 到内嵌的 `getFallbackInstructions` 全文，`hooks/ponytail-instructions.js:43-75`——注释明示与 AGENTS.md 同规则）；`pi-extension/test/helpers.test.js:164-179` 回归测试读真文件断言三行规则在过滤后存活；`scripts/build-openclaw-skills.js` 逐字拷贝 body 进 `.openclaw/skills/`；基准的 ponytail 臂直接把它喂给 agent（`benchmarks/agentic/run.py:37`）。i18n 四份 README 头部统一用相对路径 `../assets/` 引 logo（`i18n/README.zh-CN.md:4` 等），alt 文案按语言本地化（"偷懒的资深开发者"/"怠け者のシニア開発者"/"게으른 시니어 개발자"/"el senior dev perezoso"）；实测四份译文体积全部超过英文原版（15.7-18.9KB vs 14.8KB），CJK 展开是主因。

## 数据流

规则单源发散图：SKILL.md（真源）→ filterSkillBodyForMode 按档裁剪 → hooks/pi/opencode 三宿主注入系统提示；SKILL.md →（人工压缩+加自指段）→ AGENTS.md →（剥段+可选 frontmatter）→ .agents/.clinerules/.qoder/.windsurf 四份逐字节副本 + .kiro/.cursor/.github 三份带头副本；SKILL.md →（build 脚本重写 frontmatter）→ .openclaw 六份。i18n 的数据流是纯人工的：英文 README 改版后四语跟进，仓内没有强制校验——这是全组唯一靠纪律不靠闸门的同步面。

## 设计决策

三条甄别与决策值得记录。一，**`.cursor/rules/ponytail.mdc` 的节点改判**：图谱工作中 scanner 按扩展名把 `.mdc` 归为 code，但该文件内容是纯规则文档（无任何代码），按甄别条款改判为 document 节点——它 frontmatter 的 `alwaysApply: true` 等价于 kiro 副本的 `inclusion: always`，都是"无条件常驻注入"的宿主方言。二，**opencode.json 空壳勘误**：文件本体只有一行 `$schema`（`opencode.json:1-3`），不配置任何插件；插件启用的实态是 OpenCode 2 自动加载 `.opencode/plugins/index.js`（该文件一行 re-export ponytail.mjs，注释言明 OpenCode 2 不读旁边的 ponytail.mjs），或用户按 INSTALL.md 在自己的 opencode.json 里加 plugins 数组——**"存在 opencode.json"不等于"它管配置"**。三，**description 即路由**：SKILL.md 的 description 写成场景+触发词清单而非摘要，因为技能挑选器按它做语义匹配——这是技能文件与普通文档的本质差别，改坏 description 等于把入口藏起来。

## 新人提示

改 SKILL.md 规则措辞的动作序列：先查 `scripts/check-rule-copies.js:44-55` 的 10 条 INVARIANTS 是否含你要动的短语，含则同步改 AGENTS.md 两处 → 跑 `node --test pi-extension/test/` 与 `node scripts/check-rule-copies.js` → 跑 `node scripts/build-openclaw-skills.js` 再生副本。新增每档 worked example 必须写成带引号的 `- lite: "..."` 形态，否则过滤器不认。i18n 四份是人工维护面，改英文 README 记得排翻译跟进。`skills/plugin.json` 的 `"skills": "."` 把 skills/ 目录整体声明为技能集，挪目录结构前先想清楚这个自指。
