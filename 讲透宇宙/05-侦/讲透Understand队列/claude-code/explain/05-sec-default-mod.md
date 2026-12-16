# 05 · sec-default mod 与 security-guidance 线：组织安全的两副面孔

## 一、角色定位

本仓的"安全"其实有两个不同的东西。**mods/sec-default/** 是 115 行的 TS mod（wc -l 实测），register.ts:11-12 自述 "The built-in's hooks, seated outermost"（最外层座位）——它不检测任何漏洞，只做一件事：把组织管理员已有的控制项挡在个人安装的插件够不着的地方。**plugins/security-guidance/** 则是 2192 行 Python 单文件插件（hooks/security_reminder_hook.py，wc -l 实测），走 plugins/ 那代的命令钩子 schema，用正则规则 + LLM 审查引导 Claude 少写不安全的代码。一个是**权限面**（谁能覆盖谁），一个是**内容面**（代码里有没有坑）；两者同名不同物，读代码前先分清。

本篇把两条线放在一起讲，因为它们共同回答"官方如何给插件生态上安全锁"：sec-default 是结构性防御（洋葱序外层），security-guidance 是行为性防御（模式 + LLM 双层）。

## 二、内部结构

### sec-default：三动作词汇与四组挂点

register.ts:14-16 声明全部词汇：继续越过用户层（`next.to(e, "append")`）、按名拒绝、放行；溯源靠事件的 provider/tier 戳，策略一律 `$.settings.read`，**fail closed**。

- **:24-36 无差别穿越**：classic.*/prompt.section/prompt.context/prompt.compose/skill.prompt/attribution.text/settings.read/tool.describe/command.describe/agent.offer/agent.spawn 十一类事件全走 `next.to(e, 'append')`——把调用送到组织层（append 座位）续行；tool/command/agent 四类另过 pastUsers（:34-37）。
- **:39-55 tool.register**：组织层（tier prepend/append）放行；用户层（tier 'user'）且组织设了 MCP allowlist 策略（`Policy.hasMcpAllowlist`）则拒，`{ deny: TOOL_REGISTER_REFUSAL }`（:54）——用户层插件不能自带工具绕开 allowlist。
- **:57-65 tool.list**：`Policy.managedToolsRestored(策略, 组织层结果, 用户层结果)`——把组织工具恢复进列表。
- **:67-104 tool.check**：本 mod 的核心。先放行拿 answer（:68），再看 trace 里有没有用户层插件把 deny 松成 allow/ask（`HeldVerdict.loosenedByUsers(next.trace)`，:69）；组织 deny 规则在位（`Policy.denyRulesHold`）且确实被松过就重问组织层（`next.to(e, 'append')`，:83），组织仍 deny 则改判 held（:85-94），并给每个插件一次性的 ui.log 告示（:89-92，told Set 去重）。`.catch` 分支（:95-104）把"下层抛错"也兜成 fail closed：`HeldVerdict.caughtAnswer(last, next.trace)` 无从担保时答 UNCHECKED_DENY。
- **:106-114 plugin.register**：`{ tier: 'user' }` 限定下，组织设了 `allowManagedModsOnly` 就 refuse 用户层 hooks 模块（:107-109）；连钩子自身失败也只 debug 记录后按拒处理（:110-113）。

配套词汇都极小：held-verdict/held-notice.ts:17-21 的告示文案点名管理员选项 `allowModsToOverrideDenyRules`；policy/source.ts:4 `SOURCE = { source: 'policy' }` 只读受管设置；policy/is-managed-mods-only.ts:16-18 的读法刻意从严——值是 `"true"` 或 `1` 这类"拼错的真"也照锁（"a value mistyped still locks, as the CLI's own managed locks read"，:13-15）；policy/decided-by-policy.ts 的 decidedByPolicy 在读失败或判定抛错时**一律答 true（保护）**。

### security-guidance：正则层 + LLM 层的 Python 单文件

security_reminder_hook.py 的 docstring（:2-53）自述架构：**双层**——PostToolUse 上对每次 Edit/Write 跑快速正则（patterns.py 的 SECURITY_PATTERNS，:12-15），经 additionalContext 注入简短告警；Stop 钩子对会话 diff 跑 LLM 审查（:17-22）。基线机制在 diffstate.py：**capture_git_baseline**（diffstate.py:163-201）用 `git stash create` 拿一个代表当前工作树的提交对象——不动 stash 列表、不动工作树（:166-167），工作树干净时回落 HEAD（:195-200）；注释（:171-174）如实交代盲区：stash create 不捕获 untracked 文件，因此配 `_list_untracked()` 快照存成 `untracked_at_baseline`，审查集再减去它，防止把会话前就存在的 untracked 文件算成 Claude 写的。

正则层的规则身份在 patterns.py:264-296 的 RuleId IntEnum：从 GITHUB_ACTIONS_WORKFLOW=1 到 PICKLE_WRAPPER_LOAD=25 现场数恰好 25 个成员；:271 注释是硬契约："Values are frozen: do not renumber existing entries. Append new ones."——因为 ID 要经 PostToolUse 的 metrics 字段上报，而 schema 只允许 bool|number（:267-269），改号就断遥测归因。

## 三、外部连接

sec-default 只依赖 'claude-code' 类型（register.ts:1）与七个域内词汇（admission-failure/held-verdict/managed-mods-only-refusal/past-users/policy/tool-register-refusal），策略读取全部收敛到 `$.settings.read({source:'policy'})` 一条通道。security-guidance 的外部面更宽：hooks.json 挂四类事件（SessionStart 跑 ensure_agent_sdk.py 装依赖；UserPromptSubmit 抓基线；PostToolUse 对 Edit|Write|MultiEdit|NotebookEdit 正则告警，另在 Bash(git commit/push) 上以 asyncRewake 后台审查；Stop 终审）；LLM 调用在 llm.py（1697 行），凭 ANTHROPIC_API_KEY 或 OAuth 的 ANTHROPIC_AUTH_TOKEN（docstring :50-52）；session_state.py 的 with_locked_state 用 fcntl 独占锁串行化并发钩子对同一会话状态的读改写。

## 四、数据流

一次"Claude 写了不安全代码"的完整旅程：

1. Edit 工具落地 → PostToolUse 正则层：patterns.py 的 SECURITY_PATTERNS 命中（如 innerHTML、pickle.load）→ additionalContext 注入一行警告，metrics 带 RuleId 数字。
2. 用户敲 git commit → PostToolUse[Bash] 后台 LLM 审查（asyncRewake，慢一点可接受）。
3. Claude 停下 → Stop 钩子：diffstate 取 baseline SHA（UserPromptSubmit 时 stash create 存好的）→ `git diff <baseline>` 只看会话内变更 → llm.py 跑 analyze_code_security → 有高危发现就 **exit code 2 + stderr 带发现**（security_reminder_hook.py:907 自述），逼 Claude 继续修复；审查后基线前移，下一轮只看新变更（docstring :29-35）。
4. 与此并行，若某用户层插件试图在 tool.check 里把组织 deny 改成 allow：sec-default 的最外层钩子从 trace 看见松动 → 重问组织层 → deny 复位 → 该插件本会话收到一次 heldNotice 告知"deny rule holds over the plugins you install"（held-notice.ts:19-21）。

## 五、设计决策

**为什么"最外层座位"重要？** mods/README.md:10 与 register.ts:11 同述 seated outermost：洋葱序里外层先见事件、晚出结果，tool.check 的"先看 answer 再复核"（:67-94）只有在最外层才可能——内层座位根本拿不到完整 trace。座位由加载序保证（内置最先注册），代码里没有任何"我是最外层"的断言，这是隐式契约。

**fail closed 的三处落点**：decidedByPolicy 读不到策略答保护；caughtAnswer 无从担保答 UNCHECKED_DENY；isManagedModsOnly 拼错的真值也锁。安全语义下"不知道"永远等于"不"。

**docstring 陈旧是勘误素材不是噪音**：security_reminder_hook.py:19 写 "Runs two Haiku analyses"，但 :49 与 llm.py:64 的默认模型都是 claude-opus-4-7；:20-21 的"第二分析 areas-of-concern"在 :1860-1862 已注明 disabled——"it produces too many false positives on pre-existing patterns in starter code"。另有第三条暗线：llm.py:537-540 的 dual_or 双采样机制**默认关闭**（"off by default to avoid the 2× API cost"），关着时短路成单次调用还包成同形返回值。也就是说**今天实际跑的是"单次 opus-4-7 具体漏洞分析"**，docstring 的"双 Haiku"是历史层——引用架构时以代码为准。

**git stash create 而非 commit**：抓基线最常见的错误做法是替用户提交；stash create 生成提交对象但不引用它（不进 stash 列表、不动工作树，diffstate.py:166-167），干净树回落 HEAD（:195-200）、无提交的仓直接跳过审查（:182-185 "skip rather than creating commits in the user's repo"）——对用户仓库零副作用是硬约束。

## 六、新人提示

1. **两个"安全"别混**：sec-default（mods/，函数钩子，权限防御）与 security-guidance（plugins/，命令钩子，内容防御）schema、语言、职责全不同；grep "security" 会同时命中两者，先看路径。
2. **读 sec-default 先读 JSDoc 三句话**（register.ts:11-16）：三动作（append 续行/按名拒/放行）+ 溯源（provider/tier）+ fail closed，之后 115 行全是这三句的展开；heldNotice 文案里的 `allowModsToOverrideDenyRules` 是管理员侧的唯一豁免口。
3. **给 patterns.py 加规则只许追加**：RuleId 已冻结（:271），新规则领 26 号往后；同时更新 _RULE_NAME_TO_ID 映射（:299 起）。
4. **改 hook 行为先查开关矩阵**：总闸 SECURITY_GUIDANCE_DISABLE/ENABLE_SECURITY_REMINDER，分闸 ENABLE_PATTERN_RULES/ENABLE_CODE_SECURITY_REVIEW/ENABLE_COMMIT_REVIEW（docstring :39-47），模型 SECURITY_REVIEW_MODEL（:49）——别在代码里再造一套开关。
5. **docstring 不可尽信**：本文件是最好样本——"two Haiku analyses"（:19）与实际"单 opus-4-7、第二分析 disabled"（:1860）相差一个版本代；读 Python 线务必用 grep 验证默认值（llm.py:64、:1121）与 disabled 注释。
