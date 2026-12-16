# ponytail ONBOARDING（微仓从简档）

> 图谱基线：184 节点 / 307 边 / 12 层 / 12 步 tour @ commit 96608e0（fingerprints 92 文件）。
> 仓型：npm 分发的 **agent 插件包**——本体是一份提示词规则集 + 各宿主的加载适配器，不是库也不是应用。

## 1. 一页总览

ponytail（npm 包名 `@dietrichgebert/ponytail`，package.json:2）是 Dietrich Gebert 维护的 "lazy senior dev mode" 插件：把一条"偷懒的资深开发者"行为准则注入 AI coding agent，核心主张是 **"The best code is the code you never wrote"**（AGENTS.md:3）。当前版本 v5.3.3（package.json:3，commit 7801d06 发布）。

它分发的不是代码库，而是一套**规则资产 + 宿主适配器**：

- **规则本体**：`skills/ponytail/SKILL.md`（运行时真源，52 行）与 `AGENTS.md`（紧凑版，32 行）——README.md:146 明说 "Ponytail is one prompt... Everything else in this repo loads that prompt into different agents"。
- **宿主适配**：hooks/（Claude 系钩子 CJS）、`.opencode/plugins/`（OpenCode ESM）、`pi-extension/`（Pi）、`__init__.py` + plugin.yaml（Hermes Python）、各宿主 `*-plugin/plugin.json` 清单。
- **多宿主覆盖**：README.md:22 徽章 "works with 20 agents"；INSTALL.md 共 22 个 `##` 节，其中 17 个宿主专节（INSTALL.md:7-183）+ Skills CLI 安装节（:198）+ "Other agents (rules file only)" 兜底节（:208，再列 Windsurf/Cline/Aider/Kiro/Zed 等），散文另提 Junie/Amp/Jules——全仓点名约 26 个宿主/入口。
- **成效口径**（README.md:81，Ponytail 5 相对无技能基线）：代码行 47%、输出 token 55%、成本 74%、耗时 59%；README.md:88 补充盲测 110:67 胜过 v4，六项安全任务 30/30 全过。

仓很小：裁剪后（`.understandignore` 排除 tests/docs/examples/benchmarks）92 个文件；核心运行时代码集中在 hooks/ 下 10 个 JS 文件 + band/ 子目录 5 个 TS 文件。

## 2. 架构分层（12 层）

图谱 12 层自底向上（npm 分发 → 规则 → 运行时 → 宿主 → 治理）：

| 层 | 名称 | 内容要点 |
|---|---|---|
| L01 | npm 分发与插件身份 | package.json、plugin.json/plugin.yaml、.understandignore |
| L02 | 规则真源 | skills/ponytail/SKILL.md、AGENTS.md |
| L03 | 共享运行时引擎 | ponytail-config / -instructions / -runtime / -map 四个 CJS 库 |
| L04 | 会话钩子与事件注册 | activate / mode-tracker / subagent 三钩子 + 各宿主 hooks JSON + statusline 双脚本 |
| L05 | band 看板子系统 | register.tsx / metrics.ts / board.ts / types.d.ts / logo.ts |
| L06 | 命令与技能配方 | commands/*.toml 六命令 + skills/ 六技能 SKILL.md |
| L07 | 宿主插件清单 | .claude-plugin / .codex-plugin / .github/plugin / .qoder-plugin / .kimi-plugin / gemini-extension.json |
| L08 | OpenCode 宿主适配 | .opencode/plugins/ponytail.mjs + frontmatter.cjs + index.js + command/*.md |
| L09 | Pi 与 Hermes 扩展 | pi-extension/index.js（ESM）+ __init__.py / plugin.yaml（Python） |
| L10 | 锁同步分发副本 | 七宿主规则副本（.cursor/.windsurf/.clinerules/.agents/.qoder/.github/.kiro）+ .openclaw |
| L11 | 治理脚本与发布流水线 | check-rule-copies / check-versions / cursor-hooks / uninstall / build-openclaw-skills + 两个 GitHub workflow |
| L12 | 项目文档与 i18n | README / INSTALL / CONTRIBUTING + i18n 四语全译（es/ja/ko/zh-CN） |

分层逻辑一句话：**L02 是唯一规则真源，L03 是唯一运行时实现，L04-L09 是同一逻辑在七个宿主接口上的七种接线，L10-L11 用 CI 锁住"多副本不漂移"**。这是典型的"一份资产、N 个宿主门面"架构——读懂 L02+L03 就读懂了 80% 的仓。

规模口径（现场计数）：hooks/ 下 10 个 JS/脚本（含 `.sh`/`.ps1` 状态栏双脚本）+ 4 份宿主 hooks JSON + band/ 5 个 TS；scripts/ 6 个治理脚本；命令三形态并存——commands/ 6 个 TOML（Claude Code）、.opencode/command/ 6 个 md（OpenCode）、plugin.yaml 命令段（Hermes）；技能侧 canonical skills/ 6 个目录 + 生成产物 .openclaw/skills/ 6 个；文档层 README + INSTALL + CONTRIBUTING + i18n/ 四语全译。同一命令在三处形态重复出现，是"多宿主门面"架构的必然成本，也解释了治理脚本为什么要存在。

## 3. 核心链路：hooks 双形态

### 3.1 CJS 钩子链（Claude Code/Codex/Copilot/Qoder/CodeBuddy/Cursor 六宿主）

宿主清单 `hooks/claude-codex-hooks.json` 挂三个事件（command 均为 `node -e "require(...)"` 形式，:9）：

1. **SessionStart**（matcher `startup|resume|clear|compact`，:3-5）→ `ponytail-activate.js`。三件事（:6-8 注释自述）：写 `.ponytail-active` 旗标文件、以隐藏上下文注入规则集、检测 statusline 缺配并提醒。compact 重跑 SessionStart 时保持当前档位而非重置默认（:176-193，从 stdin 读 `source` 判定）。off 档直接清旗标退出（:33-36）。
2. **UserPromptSubmit**（:28）→ `ponytail-mode-tracker.js`。解析用户输入里的 `/ponytail` 系命令（正则 `^[/@$]ponytail`，:51）：切 lite/full/ultra/off（:105-108）、`default <mode>` 持久化到 config.json（:67-73）、`band on/off/import`（:81-104，import 用 detached spawn 后台拉起 band-import，:86）、裸 `/ponytail` 开启或报当前档（:109-119）；停用词 "stop ponytail"/"normal mode" 要求整条消息即命令（config.js:40-43，防止普通句子里误伤）。切档后 Codex/Cursor 连新档规则集一起回显（:143-148）；Qoder 无 SessionStart 事件，此钩子兼任每轮注入（:168-192）。
3. **SubagentStart**（:16）→ `ponytail-subagent.js`。SessionStart 上下文只达主线程不达 Task 子代理（issue #252，:5），此钩子给每个子代理补注入同一规则集；`PONYTAIL_SUBAGENT_MATCHER` 环境变量可按 agent_type 正则选择性注入（:35-37），坏正则/坏 stdin 一律 fail-open 注入（:46-49, :74 的 vm 100ms 超时防回溯炸弹 #658）。

**宿主形状适配**集中在 `ponytail-runtime.js` 的 `writeHookOutput`（:110-168）：Copilot 只在 SessionStart 读 `additionalContext`；Codex 不能用 systemMessage（会渲染成黄色 warning，#605）改走 `hookSpecificOutput.additionalContext`；Qoder/CodeBuddy 同 Codex 形状；Cursor 要 `additional_context` 且 UserPromptSubmit 需 `continue:true`（:148-158）；原生 Claude 的 SubagentStart 必须用 JSON 形否则上下文被丢（:160-166）。**stdout 写出用 `fs.writeSync` 同步**——管道写是异步的，进程退出会丢输出（#1043，:104-108）。

**状态双轨**（runtime.js:46-66）：共享旗标 `<stateDir>/.ponytail-active`（statusline 与无项目目录宿主读它）+ 按项目路径 sha256 键的 `ponytail-modes/<hash>` 每项目状态（Claude 传 CLAUDE_PROJECT_DIR，防多仓并发互相覆盖 #662/#809）；`setMode` 双写（:60-66）。stateDir 按宿主分支解析（:35-42）：Codex 用 PLUGIN_DATA、Copilot 用 COPILOT_PLUGIN_DATA（VS Code Copilot 不设此变量，靠 CLAUDE_PLUGIN_ROOT 含 `.vscode/agent-plugins` 的路径指纹兜底，:14-21）、Qoder/CodeBuddy/Cursor 各归自家目录。

**statusline 提醒链**（activate.js 第三件事的完整实现，:73-164）：检测 settings.json 的 statusLine 配置，缺失则一次性提醒——`.ponytail-statusline-nudged` 旗标防止每场会话重复骚扰（:109-116）；指向已被删除的旧版本缓存路径（插件根是 `.../ponytail/4.12.0/` 这类版本目录，Claude Code 更新时整目录删除，#1032）则按路径一次性提醒并让模型主动提出代修（:135-141）；每次会话把 statusline 脚本以 temp+rename 原子拷贝进配置目录（防并发会话跑到半写脚本，:118-131）。状态栏双脚本 `ponytail-statusline.sh`/`.ps1` 读共享旗标输出 `[PONYTAIL(:MODE)]`，ultra 档用琥珀色区分强度（.sh:8 注释）。

### 3.2 band 看板（Register API 模块形态）

band 是 v5.3 新增的任务看板，走与钩子**不同的第二种注册形态**：`hooks/claude-band.json` 的 hooks 段为空、modules 段声明 `./band/register.tsx`（:2-5），即以 Claude Code 插件模块而非命令钩子加载。

`register.tsx` 用官方 `Register` 签名（:216）在事件链上维护一个 band atom（`atom({plugin:'ponytail', key:'band'})`，:75；形状见 types.d.ts:9-28 的 Band 类型，并经 `declare module 'claude-code'` 扩充 PluginState 的 `ponytail.band` 键，types.d.ts:30-33）：

- `session.start`（:220）建立"已知定义"地图（what new code can reuse）；`command.run` 只盯 clear/resume/branch 三命令（:231，因为它们换 session id 却不触发 session.start；只盯三命令是防给其他插件输出贴 ponytail 标签——commit 134b8e1）；`session.end` reason=clear 时清零任务计数器（:239-242）；`prompt.submit` 首条人类提示命名任务（:245-252）；`tool.call` 里 Bash 测试命令统计 pass/fail、Edit/Write 差分统计新建/删除/复用的定义（:254-290）；`turn.complete`（:292）收尾——子代理 token 计入、成本不重复计（:294-298）。
- 每个 turn 结束把 Snapshot 行 upsert 进 `~/.config/ponytail/band/<project>.csv` 台账、可选外发 webhook、重写单文件 `board.html`（metrics.ts:152-188）。webhook 强制 https、仅 localhost 放行 http（metrics.ts:299-307）。
- `ponytail-band-import.js` 扫描 `~/.claude/projects` 全部历史 transcript 估算成本/时长补写台账（:2-4），定价表内嵌（:20-30，"an empty cost beats a guessed one"）。
- `metrics.ts:1` 自我声明设计原则："Pure helpers for the band: no `$`, so the tests call them directly"——引擎句柄不进纯函数层。

**两条链路的分工**：钩子链管"规则的注入与档位切换"（prompt 侧），band 管"度量这个规则有没有省"（效果侧）。`/ponytail band` 子命令在 mode-tracker.js:81 被限定 Claude Code 宿主可用（其余宿主没有 band）。

## 4. 关键子系统：真源锁同步与三路消费

### 4.1 AGENTS.md canonical 与七副本锁

`AGENTS.md` 是紧凑版规则本体（32 行）：六级决策梯（AGENTS.md:11-18——不需要→复用仓内→标准库→已装依赖→一行→最小实现）、shortcut 注释规范（:28，`shortcut: <the limit>, <when to upgrade>`）、不可裁剪红线（:30：信任边界校验/防数据丢失/安全/可访问性/硬件校准/用户要求）。文末自指段（:32）声明本规则同样约束 ponytail 仓自身的开发——仓里大量 `ponytail:` 前缀注释就是这条规则的实践。

七个宿主副本（.cursor/rules/ponytail.mdc、.windsurf、.clinerules、.agents、.qoder、.github/copilot-instructions.md、.kiro，check-rule-copies.js:19-27）由 CI 守卫锁死：`check-rule-copies.js` 把 AGENTS.md 剥掉尾部自指段（:15-16）后与七副本**逐字节比对**（:31-37）。SKILL.md 比 AGENTS.md 长，无法字节比对，改用 10 条"规则金丝雀"不变量抽查（:44-56，两文件都必须逐字含 'grep every caller'、'validation at trust boundaries' 等短语）。

`.openclaw/skills/` 不走手工拷贝：`build-openclaw-skills.js` 从 canonical skills/ 生成——正文逐字拷贝防漂移，仅重写 frontmatter 以满足 ClawHub 的 description 单行 <160 字符要求；产物过期即测试报错。

### 4.2 SKILL.md 三路消费

`skills/ponytail/SKILL.md` 是运行时真源：frontmatter（:1-11）声明触发条件与三档 `lite/full/ultra`（:8）。三个消费方：

1. **JS 钩子/Pi/OpenCode**：`ponytail-instructions.js` 的 `getPonytailInstructions`（:77-92）读 SKILL.md 后经 `filterSkillBodyForMode`（:11-41）按 mode 逐行过滤——强度表格行（`| **lite** |` 形，:22）与带引号的 worked example（`- lite: "..."` 形，:32）按档保留，普通规则行原样保留（引号限定是修 #571：普通 bullet 恰以模式词开头会被误杀）。文件缺失时回退内置精简版（getFallbackInstructions，:43-75）。`review` 是独立一次性技能不是档位（INDEPENDENT_MODES，:8，#736）。
2. **Hermes Python**：`__init__.py` 的 `_filter_skill_body_for_mode`（:61-86）是同一过滤逻辑的 Python 镜像（注释明言 "Mirrors the fix in hooks/ponytail-instructions.js (#571)"，:78），连 `re.split(r"\r?\n")` 保尾部换行这种行为都对齐（:64-66）。
3. **静态宿主**：Gemini CLI 只靠 `gemini-extension.json` 的 `"contextFileName": "AGENTS.md"`（:5）一行接入——宿主接入成本的下限样本。

## 5. 多宿主生态

### 5.1 OpenCode（ESM + createRequire 桥接）

`.opencode/plugins/ponytail.mjs` 单一 default export 兼容两代 API（:12-13 注释）：V2 读 `id`+`setup`（:120-164，经 `ctx.skill.transform`/`ctx.command.transform` 注册六命令六技能，`ctx.session.hook('context'/'compaction')` 每轮追加系统提示——compaction 也要挂，否则摘要请求丢规则集与缓存前缀，:153-163）；V1 走 `server()`（:167-205，config 钩子注册命令+skills 路径、`experimental.chat.system.transform` 注入）。共享 CJS 库经 `createRequire(import.meta.url)` 桥接（:24-27），保证 Claude Code/Codex/Pi/OpenCode 四宿主单一事实源（:6-7 注释）。`index.js` 是 OpenCode 2 只认 index.js 的自动加载入口（4 行 re-export，:1-3 注释解释 npm 消费者仍走 main）。命令 md 由 `ponytail-frontmatter.cjs` 解析（无 $ARGUMENTS 模板自动追加用户参数，:112-118）。

### 5.2 Pi（ESM 扩展）

`pi-extension/index.js` 同样用 createRequire 复用共享库（:3-15）；注册 `/ponytail` 命令含参数补全（:26-30）、维护 UI 状态栏（`● 🐴 ponytail: ⚡ FULL` 形，:94-98，可隐藏但保持规则生效 #324）、从会话分支条目恢复历史 mode（resolveSessionMode 倒序找 `ponytail-mode` 条目，:32-45；监听 session_tree/session_switch/session_branch 三事件覆盖 Pi 与 OMP 两宿主，:212-218）；LLM 调用前经 `before_agent_start` 注入——优先结构化 sections 以便其他扩展改动时保住缓存前缀（#953），老版本回退数组/字符串拼接（:230-253）。`setMode` 用 `pi.appendEntry("ponytail-mode", ...)` 把档位写进会话条目实现 resume 恢复（:106）。

### 5.3 Hermes（Python 入口）

plugin.yaml 声明 `pre_llm_call`/`pre_gateway_dispatch` 两钩子（:5-7）与六命令六技能（:8-21）。`__init__.py` 的 `register()`（:206）注册技能目录与钩子（:213-214）。`_pre_llm_call`（:114）的关键设计：Hermes 把 hook context 持久化在 api_content 里逐轮回放，所以**只在档位变化或压缩丢失时重注入**（:119-136 扫描历史里最后一条 PONYTAIL MODE 标记比对）——缓存稳定的最小注入。`pre_gateway_dispatch` 把网关侧 `/ponytail-*` 命令改写成普通 agent prompt，共享网关下用访问控制拦未授权调用（after-install.md 装后说明）。

### 5.4 接入成本光谱

从最重到最轻：钩子六宿主（完整生命周期+档位切换）→ OpenCode/Pi/Hermes 扩展（常驻注入+命令）→ Kimi `systemPromptPath: "./AGENTS.md"`（.kimi-plugin/plugin.json:15，常驻规则无切换）→ Gemini contextFileName 一行 → Windsurf/Cline/Aider/Zed 等纯拷贝规则文件（INSTALL.md:208）。

## 6. 数据与契约

- **版本七文件锁**：`check-versions.js` 强制七个版本承载文件（五宿主 plugin.json + gemini-extension.json + package.json，:21-29）共享同一 pinned X.Y.Z；release tag 的 CI 还要求共享版本等于 tag（:63-69）。这个守卫直接源自 **v4.8.0 事故（#260/#262）**：四个 manifest 集体停在 4.7.0 却互相一致，旧测试只查"互相一致"所以全绿（:5-11 注释）——"一致性测试防不住集体漂移"是本仓最值钱的教训。
- **规则副本锁**：check-rule-copies 七副本字节一致 + SKILL.md 十不变量（见 §4.1）。
- **CSV 台账契约**：band 的 15 列表头在 `ponytail-band-import.js:14` 硬编码，注释声明与 metrics.ts 的 CSV_HEADER 由一个测试锁等。
- **userConfig 契约**：`.claude-plugin/plugin.json:14-39` 声明 ledger 开关/webhookUrl/webhookToken（标 sensitive，进系统钥匙链）/sendNames 四项。
- **发布**：`publish.yml` 复用 test.yml 后以 OIDC trusted publishing 无 token 发 npm（L11 图谱层）。
- **AGENTS.md 自指契约**：改本仓代码本身受 ponytail 规则约束——仓内 30+ 处 `ponytail:`/`shortcut:` 注释即其产物（如 map.js:9-10 "regex, not a parser... tree-sitter is the upgrade"）。

## 7. 新人路线（按 12 步 tour 两档）

**速览档（30 分钟，tour 步 1/2/3/4/8）**：
1. 读 README.md（基准数字 :81、How it works :132）+ AGENTS.md 全文 32 行——这就是产品本身。
2. 读 skills/ponytail/SKILL.md 看 frontmatter 触发条件与三档强度表。
3. 读 hooks/ponytail-config.js（默认档三级解析 :4-10）+ ponytail-instructions.js（过滤注入）——理解"一份规则按档裁剪"。
4. 读 claude-codex-hooks.json + activate/mode-tracker 两钩子——理解事件驱动全链。
5. 翻 commands/ 六个 TOML 知道命令面。

**深潜档（2 小时，tour 步 5/6/7/9/10/11/12）**：
6. subagent.js + runtime.js 的 writeHookOutput——六宿主形状适配的全部差异。
7. band/ 五文件（register→metrics→board 顺序）——Register API 与纯函数分层范本。
8. band-import.js——transcript 估算与 fail-safe 口径。
9. .opencode/plugins/ponytail.mjs——双代 API 兼容与 ESM/CJS 桥接。
10. pi-extension/index.js + __init__.py——同逻辑的 TS/Python 双实现对照。
11. scripts/ 五脚本——锁同步与安装进退场。
12. .github/workflows/ 两工作流——CI 守卫与 OIDC 发布。

两个验证练习：① 装好后在会话里依次 `/ponytail ultra`、`stop ponytail`，对照 statusline 徽章与旗标文件（`~/.claude/.ponytail-active`）的变化，回读 mode-tracker.js:105-165 两条分支逐一印证；② 跑一轮任务后打开 band 台账（`~/.config/ponytail/band/<project>.csv`），把 15 列与 metrics.ts 的 Snapshot 定义逐列对上，再用 `/ponytail band import` 回灌一场历史会话看 upsert 行为。

改代码前必读 CONTRIBUTING：**新技能只由作者添加（提 issue 不提 PR）；改规则集的 PR 必须附三臂基准**。

## 8. 坑与勘误（批分析发现）

1. **"20+ 宿主"要分层理解（任务书定性修正）**：完整 hook 生命周期只有六宿主（Claude Code/Codex/Copilot/Qoder/CodeBuddy/Cursor，runtime.js:20-33 的 env 指纹互斥链）；activate.js:2-3 注释里的六宿主名单（含 Grok 不含 Qoder）与 runtime.js 判定链（含 Qoder 不含 Grok）不一致——Grok Build 走 Claude 格式插件、无自有 env 指纹，落入原生 Claude 默认分支；Qoder 的入口在 qoder-hooks.json 的 UserPromptSubmit。其余 ~20 宿主只是"规则文件 only"静态接入，没有档位切换。
2. **importMap 部分工作，四类盲区（图谱构建侧实证）**：scanner 的 importMap 只覆盖 13/92 文件、23 条边（intermediate/import-map.json stats），而最终图 307 边中 depends_on 27/related 42/configures 35 大半是工人源码重扫补的。四类盲区：①Python 零覆盖——`__init__.py` 读 SKILL.md 是 pathlib 文件读非 import；②TS type-only import（band 三文件 → types.d.ts）scanner 不认；③JSON 清单→脚本的挂载关系（hooks JSON → JS、plugin.json → hooks JSON）不可见，工人补 configures/triggers 边；④脚本对文档的读写依赖（check-rule-copies 读七副本、build-openclaw-skills 生成副本）是文件 I/O，工人补 depends_on。
3. **同仓两种注册形态易混**：规则钩子走 hooks JSON（claude-codex-hooks.json），band 走 modules 注册（claude-band.json:2-5 hooks 段为空）——查 band 行为时翻 claude-codex-hooks.json 会扑空。
4. **review 不是档位**：`/ponytail-review` 是一次性技能，mode-tracker.js:59-62 注释记录了把它当档位 setMode('review') 导致 INDEPENDENT_MODES 整场锁死的旧 bug（#736）；`default` 也不接受 review（#377）。
5. **Cursor 双形态互斥**：工作区存在 `.cursor/rules/ponytail.mdc` 时钩子整体退位只发一条 notice（runtime.js:83-102、activate.js:38-51，#817）——always-on rule 无法被 hook 关掉，双份注入会互相矛盾；且只查第一个 workspace root，多根工作区副文件夹的 rule 检测不到（runtime.js:88-89）。
6. **stdin 永不阻塞契约**：三个生命周期钩子全部带 1s ref'd 兜底定时器 + stdin error 恢复（mode-tracker.js:198-216 长注释）——Windows PowerShell 包装会吞管道 JSON（#443），unref'd 定时器在被卡死的 ref'd stdin 边永远不触发（#790），这两个坑的叠加曾是死代码。
7. **statusline 与实际注入是弱一致**：同一仓库的并发会话共享一个 mode 旗标，statusline 读的就是它（last write wins），runtime.js:49-50 注释明说同仓并发会话互覆盖、按 session_id 键控才是升级路径——状态栏显示的档位与某会话实际注入的规则可能短暂不一致，排查"档位不对"先看旗标文件 mtime。
8. **版本一致性测试的盲区**（§6 #260/#262）：查"互相一致"不查"跟上发布"，七文件集体漂移全绿——多 manifest 仓的通用陷阱。

## 附：图谱消费指引

- 想看"一份规则如何变成七宿主接入"：沿 L02→L03→L04/L07/L08/L09→L10 的 depends_on/configures 边走。
- 想看 band 数据流：register.tsx → metrics.ts(snapshot/upsertCsv) → board.ts(boardHtml) → band-import.js（回灌）。
- 30 个 hub 节点中最高连接度：skills/ponytail/SKILL.md（三路消费）、hooks/ponytail-config.js（九个下游 require）、AGENTS.md（七副本 + 双金丝雀源）。
