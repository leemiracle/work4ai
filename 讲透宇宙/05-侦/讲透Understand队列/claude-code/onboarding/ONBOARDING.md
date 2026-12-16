# claude-code 仓入门指南（anthropics/claude-code）

> 图谱基线：commit 2282079d，1486 节点 / 2851 边，16 层 + 15 步 tour；分析文件 1095 个（mods/telemetry/tests、examples、scripts、测试 fixtures 已按 .understandignore 裁剪）。所有行号锚以 cat -n / grep -n 现场核实。

## 1. 一页总览

先纠正一个常见误解：**这个仓不是 Claude Code 本体源码**。README.md:5 自述它是 "an agentic coding tool that lives in your terminal"，但仓里没有 CLI 主程序——本体以 npm 包发布，仓内真正的内容是围绕它的**官方 mods 与插件生态**：

- **mods/ 四个内置 mod**：diff、telemetry、agents-md、sec-default。mods/README.md:3-5 给出权威定义——mod 就是以 hooks 模块为行为载体的插件，唯一入口 `register(on, options)`，事件处理器签名 `($, e, next)`。这四个 mod 随二进制一起发布（mods/README.md:5-6），不进本仓 marketplace（mods/README.md:114-117，early access 阶段）。
- **plugins/ 十三个官方插件**：由根级 .claude-plugin/marketplace.json（150 行）登记，从 agent-sdk-dev 到 security-guidance 共 13 条（现场计数），覆盖代码评审、功能开发、钩子规则引擎、安全提醒等场景。
- **工程配套**：CHANGELOG.md 7882 行、407 个版本号标题（grep -c '^## ' 实测）；feed.xml（1590 行 Atom 订阅源）收录最近 20 个发版条目（feed.xml:9 起）；14 个 GitHub Actions 工作流管 issue 分诊与 @claude 网关。

对 AI 工程师的价值：这是研究"Claude Code 官方如何写插件/mod"的唯一一手样本仓——插件 API 的权威声明 mods/types/claude-code.d.ts 足足 13186 行，全部生态模式（多代理编排、钩子规则、遥测门禁）都有可抄的实现。

裁剪说明：图谱分析时裁掉 /examples/（gateway/hooks/mdm/settings 四组样例）、/scripts/（issue 自动化 TS 脚本）、全部测试 fixtures 与 mods/telemetry/tests，保留 mods+plugins 主体 1095 文件。

## 2. 架构分层（16 层）

图谱 16 层可归为四大块，层号与文件数（onboard-input 实测）如下：

| 块 | 层 | 内容 |
| --- | --- | --- |
| 工程地基 | L01 仓库门面与工程配置（37 文件） | README/CHANGELOG/feed.xml、OIDC 工作流、issue 模板、devcontainer、mods 公共 tsconfig、claude-code.d.ts 类型根 |
| 插件生态 | L02 插件市场与轻量插件（31）· L03 plugin-dev 开发套件（58）· L04 hookify（23）· L05 security-guidance（14）· L06 评审与流程插件（23） | marketplace.json + 六个轻量插件 + 三个多代理插件 + 开发工具箱 |
| diff mod | L07 总装与微谓词（31）· L08 git 域（187）· L09 views 渲染域（172）· L10 面板状态机（50）· L11 分类记录与限额（115）· L12 后端与交互（28） | 全仓最大 mod，六层深潜 |
| 其余三 mod | L13 telemetry 上下文探测（110）· L14 telemetry 发送管线（103）· L15 agents-md 指令（59）· L16 sec-default 安全（55） | 遥测前后半程 + 指令注入 + 安全兜底 |

结构上最醒目的是 diff mod 的"洋葱"：总装层（L07）薄薄 31 文件负责接线，git 域与渲染域各约 180/170 文件铺纯函数，中间夹状态机与限额层。mods/tsconfig.json（17 行）是全 mods 的编译契约——`moduleResolution: "bundler"`、strict、无 paths 映射，靠 include 里的 `types` 与 `*/types/**/*.d.ts` 完成 'claude-code' 模块解析。

## 3. 核心链路：diff mod 的 /diff 面板

diff 是四个 mod 里最复杂的，mods/diff/hooks/register.ts 共 1012 行（图谱基线时 967 行，后随提交增长），是唯一的"总接线"文件：

1. **入口**：register.ts:45 `export function register(on: On)`。函数体开头声明 host/backend/armed/carrying 等约 20 个可变状态槽（register.ts:46-73），整个面板的生命周期都锁在这一个闭包里。
2. **会话启动**：register.ts:644 `on('session.start', ...)` 把引擎各名词（$.clock/$.process/$.fs/$.store/$.settings/$.env/$.session/$.ui/$.command/$.telemetry）适配成一个本地 Host 接口（register.ts:646-677），其中 register.ts:675-676 把 `mark`/`log` 两路接到遥测名词上。适配层就绪后 register.ts:633 `engine.registerCommand(COMMAND_SPEC)` 注册 /diff 命令；命令规格集中在 command-spec/command-spec.ts:9-13 的单常量 COMMAND_SPEC。
3. **git 数据面**：git 域 187 文件全部围绕子进程抽象——argv/git-child-env/git-child-env.ts:8 钉死 `{ LC_ALL: 'C', LANGUAGE: '' }` 保证 git 输出可解析；failed-run/failed-run.ts:7-12 的冻结常量 FAILED_RUN（exitCode -1 + 空输出）让 runner 对"从未运行/被杀/超时"永不高亮 reject；cut-hunks/cut-hunks.ts:17-28 以 MAX_LINES_PER_FILE（limits/sizes/max-lines-per-file.ts:5 定值 400）为每文件行数预算截断 hunk。
4. **渲染面**：views 域 172 文件自顶向下——dock-plan-of 定布局、segments-of 排滚动段、draw-window 逐段绘窗口；渲染层拒收一切不可见物，views/layout/sanitize-line/sanitize-line.ts:3-7 明言 bidi 覆盖、零宽字符、变体选择符"draw as nothing"，防的是终端 diff 面板被不可见字符重排或填充。
5. **微谓词层**：register 之外全是"一常量一文件"的微谓词（array-of/kept-of/count-of/is-record 等），为全仓提供统一词汇，也是 mods/README.md:81-82 `tsc -p mods/tsconfig.json` 全量类型检查的最小单元。
6. **后端扩展点**：backend/installed-backend-probes.ts:3-16 定义 INSTALLED_BACKEND_PROBES——宿主可为 git 之外的版本控制系统注入探测函数，插入序先于 git 被 backendOf 询问；注释明说"Empty as shipped"（发行时为空），是官方预留的 VCS 扩展点。

## 4. 关键子系统

### 4.1 telemetry：插件分析本身做成插件

mods/README.md:12 定义其职责：钩住 `$.telemetry` 的两个事件（log/mark），在 engine.create 折叠处补上引擎没有的名词，让内建插件能以第一方口径记遥测行、按批发送。register.ts（369 行）的挂点结构：register.ts:27 `on('telemetry.*')` 先过 Gate 门禁，register.ts:31/37 分别挂 telemetry.log 与 telemetry.mark，register.ts:41/47 管 session 起止，register.ts:53 `on('engine.create')` 组装 sender。

- **context 探测线**：context/index.ts:1-19 共 19 支命名导出（client-type-of、entrypoint-of、environment-fields、identity、linux-distro-of、machine、remote-hash-of、session-fields、shell-of、terminal-of、vcs-of、version-of、wsl-version-of 等），决定一行遥测"该不该有、挂在哪"。
- **gate 门禁**：gate/served-tiers/served-tiers.ts:5 `SERVED_TIERS = ['builtin', 'core']`——非内建插件一律拒绝，"refuses installed plugins"。
- **关闭开关**：is-analytics-off 域汇总 DISABLE_TELEMETRY / CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC / DO_NOT_TRACK 等环境位（register.ts:59-69 的 env 读取清单），分析关闭时一行都不发。

### 4.2 sec-default：组织安全兜底

register.ts（115 行）自述"seated outermost"（最外层座位，mods/README.md:10 同述）。三个动作词汇（register.ts:14-16）：`next.to(e, 'append')` 越过用户层续行、按名拒绝用户层调用者、放行。关键挂点：register.ts:39-55 tool.register——用户层插件在有 MCP allowlist 策略时被拒（TOOL_REGISTER_REFUSAL）；register.ts:57-65 tool.list 恢复组织工具；register.ts:67-104 tool.check 以 HeldVerdict 暂扣裁决，用户层 allow/ask 松不开组织 deny 规则；register.ts:106-114 plugin.register 在 allowManagedModsOnly 管理选项下拒绝用户层 hooks 模块。policy 一律读 $.settings.read，fail closed。

### 4.3 agents-md：指令文件四模式

modes/modes.ts:6-11 定义四个模式常量：`claude-md` / `claude-md-or-agents-md`（默认）/ `claude-md-and-agents-md` / `managed-only`。register.ts 按模式分支：register.ts:70 claude-md 模式直接不加东西；register.ts:74-77 managed-only 过滤指令文件只留组织的；register.ts:99 `on('prompt.context')` 把祖先目录的 AGENTS.md 挂进 instructionFiles，模式行遥测走 register.ts:52 的 $.telemetry.log。

### 4.4 security-guidance 插件：三层审查

plugins/security-guidance/hooks/security_reminder_hook.py 是 2192 行 Python 单文件，危险模式集中在 hooks/patterns.py:30 起的 SECURITY_PATTERNS 列表，patterns.py:264-289 的 RuleId 枚举恰好 25 个成员（GITHUB_ACTIONS_WORKFLOW=1 到 PICKLE_WRAPPER_LOAD=25，注释明令"Values are frozen, do not renumber"）。hooks.json 挂四类事件：SessionStart 先跑 ensure_agent_sdk.py 装依赖；UserPromptSubmit 用 `git stash create` 抓基线 SHA；PostToolUse 匹配 Edit|Write|MultiEdit|NotebookEdit 做正则告警，另在 Bash(git commit:*)/Bash(git push:*) 上以 asyncRewake 后台审查；Stop 对基线 diff 做终审。session_state.py 的 with_locked_state 用 fcntl 独占锁串行化并发钩子对同一会话状态的读改写。

### 4.5 claude-code.d.ts：API 权威根

mods/types/claude-code.d.ts 13186 行 declare module 'claude-code'，是插件 API 的唯一权威声明——所有 mod 的 `import type { On, ... } from 'claude-code'` 都落到这里；测试工具从 'claude-code/testing' 导入（mods/README.md:40 的 `tier('builtin')` 示例）。读懂它等于读懂引擎暴露给插件的全部名词面。

## 5. 插件生态：13 插件 marketplace

marketplace.json 登记的 13 个插件按玩法分四类：

**多代理编排类（写 agent 的范文）**

- **feature-dev**：README.md:21 自述 "7 distinct phases"；feature-dev.md:20-113 依次是 Phase 1 Discovery → Phase 7 Summary。并行波次设计：README.md:61 "Launches 2-3 code-explorer agents in parallel"，README.md:181 "Launches 3 code-reviewer agents in parallel with different focuses"——先 2-3 个探索代理并行摸现状，再 architect 出方案，最后 3 个 reviewer 并行把关。
- **pr-review-toolkit**：六个专职审查 agent（agents/ 目录现场点名：code-reviewer、code-simplifier、comment-analyzer、pr-test-analyzer、silent-failure-hunter、type-design-analyzer），分工即方法论——评论分析、测试证据、静默失败猎手、类型设计各管一段。
- **code-review**：本体只有 commands/code-review.md 一个命令文件（无 agents 目录），却编排出全仓最复杂的代理调度——code-review.md:30 "Launch 4 agents in parallel to independently review"（2 个 sonnet 查 CLAUDE.md 合规 + 2 个 opus 查 bug，code-review.md:32-38），随后 code-review.md:55 对每个发现再派并行验证子代理做置信度复核。

**钩子引擎类（写 hook 的范文）**

- **hookify**：用 markdown 规则文件替代手写 hooks.json。hooks/hooks.json 挂 PreToolUse/PostToolUse/Stop/UserPromptSubmit 四事件，各自指向一个薄 Python 入口；核心在 core/config_loader.py（297 行，手写 YAML frontmatter 解析）与 core/rule_engine.py（313 行规则执行）；skills/writing-rules/SKILL.md（374 行）讲授规则语法。规则落在项目 `.claude/hookify.{name}.local.md`。
- **security-guidance**：见 4.4 节。
- **ralph-wiggum**："Ralph is a Bash loop"（README.md:7 原话，引 Geoffrey Huntley）——stop-hook.sh（177 行）在 Stop 事件读 .claude/ralph-loop.local.md 状态文件（stop-hook.sh:17），解析 frontmatter 的 iteration/max_iterations/completion_promise，未达标就把 Claude 的输出喂回作下一轮输入，直到完成或到迭代上限。

**开发工具类**

- **plugin-dev**：七份 SKILL.md 各占一题——plugin-structure（目录布局）、command-development（834 行）、hook-development（712 行，覆盖九种钩子事件）、skill-development、agent-development、mcp-integration（554 行）、plugin-settings；外加 agent-creator/plugin-validator/skill-reviewer 三个 agent 与 create-plugin 命令，构成"用插件开发插件"的自举样本。
- **agent-sdk-dev**：Agent SDK 开发套件，双验证代理（agent-sdk-verifier-py/ts）。

**轻量命令类**

- **commit-commands**：/commit、/commit-push-pr、/clean_gone 三条斜杠命令把多步 git 流折叠成单命令。
- **frontend-design**、**explanatory-output-style**、**learning-output-style**、**claude-opus-4-5-migration**：单技能或单钩子插件，示范最小可行形态。

## 6. 数据与契约

**两套 hooks.json schema 并存**：mods 用函数钩子 schema——mods/diff/hooks/hooks.json 只有 `{"description", "modules": ["./register.ts"]}`，指向 TS 模块入口；plugins 用命令钩子 schema——plugins/hookify/hooks/hooks.json 等按 `"hooks": {事件名: [{matcher, hooks: [{type: "command", command, timeout, if, asyncRewake}]}]}` 组织，命令经 `${CLAUDE_PLUGIN_ROOT}` 定位脚本。读代码时先看 schema 分不清两代机制会晕。

**mods 类型解析不靠 paths**：mods/tsconfig.json 无 paths 映射，`import ... from 'claude-code'` 靠 include 里的 `types` 目录（claude-code.d.ts）+ bundler 解析命中；mod 间名词契约走"类型即唯一声明"约定（mods/README.md:86-101）——加名词的 mod 把类型放在自己 types/index.d.ts，消费方按路径引用、从不拷贝。

**OIDC CI**：.github/workflows/claude.yml 以 @claude 提及触发（claude.yml:13-17 的 if 条件），permissions 块 claude.yml:25 `id-token: write`；claude.yml:33-41 用 Workload Identity Federation——OIDC 令牌换短期访问令牌，四个 anthropic_* 配置全部走 vars，不落静态 API key。mod-tests.yml:23-24 先 `tsc -p mods/tsconfig.json` 全量类型检查，mod-tests.yml:27-34 再逐 mod 跑 `claude plugin test`，mod-tests.yml:35 以 `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS: "1"` 开启函数钩子。

**feed.xml**：Atom 格式（feed.xml:2 命名空间），id 直指 CHANGELOG.md（feed.xml:4），20 个 entry 各含 GitHub release 链接与 HTML 转义变更内容，updated 时间戳 2026-09-29T19:27:09Z——由 CHANGELOG 派生的机器生成物，别手编。

## 7. 新人路线（按 15 步 tour 分三档）

**第一档·生态速览（tour 1-8 步，半天）**：README.md → mods/README.md（mod 定义与测试哲学）→ .claude-plugin/marketplace.json（13 插件全景）→ plugins/plugin-dev/skills/plugin-structure/SKILL.md（插件目录布局）→ hook-development/SKILL.md（九种钩子事件）→ feature-dev 与 pr-review-toolkit 的 agents/ 目录（多代理编排两派风格）。做完能分清"mod 与 plugin、函数钩子与命令钩子"两组易混概念。

**第二档·diff 主线（tour 9-12 步，一两天）**：mods/diff/README.md → register.ts 通读（重点 644 行 session.start 与 633 行命令注册）→ git 域三件套（git-child-env/failed-run/cut-hunks）→ views 渲染域（dock-plan-of → segments-of → draw-window → sanitize-line）→ pane-state/limits/turns/ask 四个支撑域。配合 `claude --plugin-dir mods/diff`（mods/README.md:20）源码跑起来看 /diff 面板。

**第三档·平台机制（tour 13-15 步，进阶）**：telemetry register.ts + gate/served-tiers（内建门禁）→ agents-md 四模式 → sec-default 最外层座位与 held-verdict → 最后回到 mods/types/claude-code.d.ts 对照 API 声明，用 mods/README.md:39-68 的测试样例写第一个 mod 测试（`claude plugin test mods/diff`，mods/README.md:26）。

## 8. 坑与勘误

1. **NodeNext 双盲区 400+ 条**：mods 全系"双桶模式"——`export * from './x.js'`（.js 后缀映射 .ts 源）+ `export * as default from '.'`（目录自引用默认桶）。现场计数：目录自引用恰好 425 处、.js 后缀相对导入 882 处。任何按字面路径解析 import 的工具（含静态分析器）都会在这两类边上一头栽——.js 后缀文件不存在、目录自引用是 TS 特有语义。
2. **生成残留三连**：plugins/plugin-dev/agents/ 三个人格文件带上游 AI 生成残留——agent-creator.md:174 无配对悬空 ``` 围栏；plugin-validator.md:182 悬空围栏 + :184 泄漏生成会话尾句（"Excellent work! The agent-development skill is now complete... Would you like me to create more agents..."）；skill-reviewer.md:182 悬空围栏 + :184 收尾句。读这些文件时尾部的"对话腔"不是代理指令的一部分。
3. **示意路径**：plugin-dev 各 SKILL 里的 `my-plugin/` 目录树（plugin-structure/SKILL.md:410、421、438）是教学示意，plugins/ 下零同名目录；引用示例路径前先 ls 核实。
4. **plugin-dev 无清单**：13 个 marketplace 插件里唯独 plugin-dev 没有 .claude-plugin/plugin.json（find 实测 12 份清单）——它以 marketplace.json:113 的 source 字段直接登记，别按"必有清单"的惯性找。
5. **两代 code-reviewer**：feature-dev/agents/code-reviewer.md（model: sonnet、color: red，置信度过滤只报 ≥80）与 pr-review-toolkit/agents/code-reviewer.md（model: opus、color: green，example 驱动写法）同名不同代；引用时必须带全路径。
6. **Write .. 路径坑**：plugin-dev/skills/hook-development/examples/validate-write.sh:18-22 的示例 PreToolUse 钩子把 file_path 含 `..` 一律按路径穿越拒绝（permissionDecision: deny）——写插件时给 Write 传上级相对路径会被这类守卫拦下，用绝对路径或先 chdir。
7. **README 与命令的代理数对不上**：plugins/README.md:16 称 code-review 用 "5 parallel Sonnet agents"，而 commands/code-review.md:30 实际编排是 4 个并行代理（2 sonnet + 2 opus）加前置 2 haiku + 1 sonnet——README 口径过期，以命令文件为准。
8. **commit-commands 双拷贝**：commands/commit.md 与 commit-push-pr.md 的 Context 节（git status/diff staged 的 `!` 注入块）互相拷贝，改共用上下文时要两处同步。
9. **hookify 规则写入位置契约**：hookify.md:126-136 明令规则文件必须写在"当前工作目录的 .claude/"，且用相对路径——不是插件目录、也不该拼 ${CLAUDE_PLUGIN_ROOT}。
10. **mods 不进本仓 marketplace**：四个 mod 随二进制发布（mods/README.md:114-117），marketplace.json 里搜不到它们；"跑一份自己的" 用 `claude --plugin-dir mods/diff`。
