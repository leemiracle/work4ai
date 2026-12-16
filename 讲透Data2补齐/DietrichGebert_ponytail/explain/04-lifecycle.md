# 04 生命周期注入链：activate / mode-tracker / subagent / statusline

> 锚说明：`activate.js` = `hooks/ponytail-activate.js`（201 行）、`mode-tracker.js` = `hooks/ponytail-mode-tracker.js`（216 行）、`subagent.js` = `hooks/ponytail-subagent.js`（94 行）、`statusline.sh` = `hooks/ponytail-statusline.sh`（18 行）、`statusline.ps1` = `hooks/ponytail-statusline.ps1`（24 行）。行号以各文件自身计。

## 角色定位

这三个 JS 钩子加一对 statusline 脚本，构成 ponytail 在 Claude Code（及 Codex/Copilot/Qoder/Cursor 等钩子宿主）上的**完整生命周期注入链**：会话开始时激活并注入规则（activate）、每条用户消息上追踪档位切换（mode-tracker）、每个子代理诞生时补发规则（subagent）、状态栏常显当前档（statusline）。它们是"事件驱动的规则挂载系统"——全部逻辑是"宿主事件 → 读内核 → 按方言写输出"，自身不产生规则（内核单源，见 03 篇）。

三个 JS 有共同的身体构造：stdin 收 JSON → finish() 单函数处理 → 三保险退出（end/error/1 秒兜底 timer）。这个模式在三个文件里逐字重复，因为每个钩子都是独立子进程，共享只能靠复制——而复制的纪律由 tests/hooks.test.js 守护。

## 内部结构

**activate.js（会话启动）**。`activate(mode)` 主函数（activate.js:31-174）分五幕：

1. **off 短路**（activate.js:33-37）：clearMode 后直接退，不写 flag 不发规则。
2. **Cursor 规则让位**（activate.js:41-51）：工作区有 `.cursor/rules/ponytail.mdc` 时只发通知（#817，详见 03 篇）。
3. **写 flag**（activate.js:54-58）：setMode 双写，try/catch 静默——flag 是 best-effort，不能阻塞钩子。
4. **规则 + 地图**（activate.js:60-71）：规则由 instructions 生产；codebase map 以**独立子进程** execFileSync 跑 map.js，3 秒超时 64KiB 上限，注释点名 #1079/#1157——地图慢了就整个放弃（fail open），"a stalled map never costs the rules"，map 挂在 15 秒钩子限额内但绝不连累规则本体。
5. **statusline 体检**（activate.js:73-167）：只在原生 Claude（排除 Codex/Copilot/Cursor/CodeBuddy，activate.js:74）跑。读 `~/.claude/settings.json`（剥 BOM，activate.js:78-79）取 statusLine.command；用正则抓其中的 ponytail-statusline 脚本引用（activate.js:89-91）；**stale 检测**（activate.js:97-99）处理 #1032 的坑：插件根是版本化缓存目录（`.../ponytail/4.12.0/`），Claude Code 更新时删旧版，指向它的 statusLine 就此空白。对策是把脚本**拷进 claudeDir**（activate.js:105-107），拷贝用 tmp+rename 原子替换（activate.js:122-131）——注释给出两个理由：rename 能替换 symlink 而不是穿透写、并发会话永远不会跑到半写的脚本。nudge 只发一次，`.ponytail-statusline-nudged` flag 记账（activate.js:113-116），broken 路径按路径去重；每次会话刷新拷贝让脚本修复随插件更新分发（activate.js:118-120）。三种 nudge 文案：BROKEN（给出替换路径，activate.js:135-141）/ NEEDED（给出可直接粘贴的 statusLine JSON 片段，activate.js:142-153）/ 手工（脚本路径含 shell 元字符时拒绝嵌命令，activate.js:154-163，isShellSafe 闸）。

`finish()`（activate.js:183-194）读 stdin JSON 的 `source` 字段：`compact` 时保持活档位而非重置默认——**压缩会重跑 SessionStart**，不区分的话每次压缩都把用户切的档打回默认。退出三保险在 activate.js:196-201。

**mode-tracker.js（每条用户消息）**。全文件就是一个约 170 行的 `finish()` 巨函数（mode-tracker.js:27-196）——作者没有拆它，因为整个处理是一条顺序决策链，拆开反而要在分支间传六七个状态变量。链路依次：Cursor 规则拦截（mode-tracker.js:39-45）→ `/ponytail` 前缀匹配（`^[/@$]ponytail`，容忍 @ 和 $ 前缀，mode-tracker.js:51）→ **default 子命令**持久化进 config（mode-tracker.js:67-77，Qoder 例外要继续注入本轮规则）→ **band 子命令族**（mode-tracker.js:81-104）：`band import` 用 `spawn(..., {detached: true})` 放后台导入器（detached 让它活过本钩子的 process.exit，mode-tracker.js:86-88）、`band on/off` 翻 `.ponytail-band` flag（mode-tracker.js:90-103，仅原生 Claude 有 band）→ 四档切换（mode-tracker.js:105-108）→ 裸 `/ponytail` 的开/报告二义（mode-tracker.js:109-119，#639：已开启就只报告档位）→ 切换后 **Codex/Cursor 附带新档全量规则**（mode-tracker.js:139-148）——注释解释：这两个宿主没有能加载技能体的 /ponytail 命令，SessionStart 的规则又只按开局档过滤，切换的规则必须由 tracker 亲手送 → off 分支（mode-tracker.js:150-156，Qoder 写 'off' 值其余删文件）→ 自然语言停用 isDeactivationCommand（mode-tracker.js:160-166）→ **Qoder 双职**（mode-tracker.js:168-192）：Qoder 没有 SessionStart 事件，UserPromptSubmit 兼职"首提示激活默认档 + 每轮注入规则"，且全部确认信息折叠进同一个 JSON（mode-tracker.js:183-188，一行 stdout 只能有一个 JSON 对象）。

退出三保险的注释（mode-tracker.js:204-216）是全仓最长的一条教训链：Windows 上 Claude Code 经 PowerShell `if {}` 包装跑钩子会吞掉管道 JSON，stdin 'end' 永不触发（#443）；而兜底 timer 若 unref，Windows 卡死的 stdin 句柄保着事件循环、unref 的 timer 永不被调度——兜底在它存在的唯一场景里恰好是死代码（#790）。结论：timer 必须 ref'd，end 回调里显式 exit。

**subagent.js（子代理诞生）**。存在理由在头注释（subagent.js:4-6）：SessionStart 上下文只进父线程，Task 生成的子代理天生 ponytail-unaware（#252）。结构是三分支：mode 为空/off 先退（subagent.js:20-22）；无 matcher 走**同步免 stdin 路径**直接注入（subagent.js:46-49，注释重申 #443：默认路径不能等 stdin，否则每次子代理生成都卡 3 秒）；设了 `PONYTAIL_SUBAGENT_MATCHER` 环境变量才进 stdin 分支读 agent_type 做范围筛选（#506 opt-in）。matcher 的正则本身是不可信输入：坏正则降级为无 matcher 照常注入（subagent.js:33-40）。最精彩的一行是 subagent.js:74：

```js
matches = vm.runInNewContext('re.test(s)', { re: matcherRe, s: agentType }, { timeout: 100 });
```

注释（subagent.js:68-70）说明：`.test()` 是同步的，回溯型正则（如 `(a+)+$`）会阻塞事件循环，兜底 timer 永远没机会触发（#658）；放进 vm 沙箱跑并给 100ms 超时，超时与一切失败一律 fail open 注入——"scoping never silently drops the persona"（subagent.js:51-53）。

**statusline 双脚本**。bash（18 行）与 PowerShell（24 行）是同一契约的两个实现：读 `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/.ponytail-active`（statusline.sh:2-3、statusline.ps1:1-3，注释标注 issue #34——**标志文件契约**：runtime 写、statusline 读，两方都尊重 CLAUDE_CONFIG_DIR 重定位，这就是 #34 修的协调点）；无文件 exit 0（ponytail 未激活，状态栏零输出）；`full` 或空档显示 `[PONYTAIL]`、其余显示 `[PONYTAIL:ULTRA]` 式后缀；ultra 用琥珀 173 区别默认绿 108，注释强调"颜色是冗余提示不是唯一线索"（statusline.sh:8-10）——档位文字始终在场，色盲安全。

## 外部连接

- **注册面**：`hooks/claude-codex-hooks.json` 把三钩子挂上 Claude/Codex 事件——SessionStart（matcher `startup|resume|clear|compact`）、SubagentStart、UserPromptSubmit，全部经 `node -e "require(...CLAUDE_PLUGIN_ROOT.../hooks/ponytail-*.js)"` 启动（反斜杠用 `String.fromCharCode(92)` 规避 JSON 转义地狱），timeout 15 秒带 statusMessage。copilot-hooks.json（bash+PowerShell 双命令体）、qoder-hooks.json（UserPromptSubmit + PreToolUse `task|Task` matcher 兼职子代理注入、`${QODER_PLUGIN_ROOT}` 展开）、cursor-hooks.json（`PONYTAIL_DIR` 占位符由安装器替换）是同一组钩子在四个宿主的接线变体。
- **上游内核**：三钩子 require config/instructions/runtime（03 篇）；subagent 只取 instructions+runtime 两件。
- **下游产物**：`.ponytail-active`（runtime 写 → statusline 读）；`.ponytail-statusline-nudged`（activate 写）；`.ponytail-band` flag（mode-tracker 写 → band 读，见 05 篇）；后台 spawn 的 band-import 进程。
- **宿主 stdin/stdout 协议**：入参是宿主事件 JSON（source/prompt/agent_type），出参走 runtime.writeHookOutput 的五方言。

## 数据流

**开局**：SessionStart 事件 → settings.json 里注册的命令启动 activate 子进程 → stdin 送上 `{"source":"startup",...}` → finish 解析 source → activate(默认档)：setMode 落盘 → 规则文本 + 3 秒地图 → statusline 体检与 nudge → writeHookOutput('SessionStart', ...) 按宿主方言写出 → 15 秒内退出。

**档位切换**：`/ponytail ultra` 作为 UserPromptSubmit 的 prompt 字段进来 → mode-tracker 解析 → setMode('ultra') → （Codex/Cursor）连规则一起注入 → 下一轮 activate 不再跑，但 statusline 立刻反映新 flag（每次刷新重读文件）。

**压缩**：`{"source":"compact"}` 重入 activate → finish 保活档位（activate.js:193）→ 规则重注入，用户的 ultra 在压缩后幸存。

**子代理**：Task 工具触发 SubagentStart → subagent 读活档 → （无 matcher）同步注入规则 → 子代理与父代理同享 ponytail 人格；有 matcher 时 stdin 读 agent_type → vm 沙箱 100ms 判定 → 不匹配静默退出，匹配/一切失败都注入。

## 设计决策

- **三保险退出模式钉死在三个文件里**：钩子挂起会冻结整个会话，#443（PowerShell 吞 stdin）与 #790（unref timer 死代码）两个真实事故把这个模式磨成模板；新钩子必须复制它。
- **fail open 分层**：地图超时放弃地图保规则、matcher 失败当全匹配、statusline 体检整体 try/catch——一切辅助功能都可牺牲，**规则注入不可牺牲**；唯一 fail closed 的是 off 短路（用户明示关闭就是关闭）。
- **mode-tracker 保持巨函数**：170 行单函数是决策链的诚实形状——每一步都可能 return，共享状态（modeSwitched/deactivated/defaultNotice）在闭包里流动，强行拆函数要传参爆炸；仓内 AGENTS.md 自己的规则"never split by line count"在此自我践行。
- **vm 沙箱而非 worker**：防回溯炸弹只需要"能超时的同步执行"，vm.runInNewContext 100ms 是最小组件；worker_threads 要跨线程传正则还要管生命周期，过度设计。
- **statusline 契约极简**：一个文件、一行档位词，POSIX 与 Windows 各 20 行实现——不查宿主 API 不嵌 JSON，任何能跑脚本的 statusline 机制都能接。
- **nudge 恰好一次**：statusline 提示写进模型上下文让 Claude 主动帮配，但 flag 保证只提一次（activate.js:109-116 注释："a helpful hint into a nag"），broken 路径按路径记账允许换路径后再提。

## 新人提示

- 三个钩子的 stdin 处理三件套（data 累积/end/error/1s timer）是血泪模板，新宿主钩子照抄，别"简化"掉 ref'd timer。
- 测试钩子行为用 tests/hooks.test.js 的模式：构造 stdin JSON 喂子进程、断言 stdout 方言；改输出格式先跑 tests/cursor-hooks.test.js:156 这类宿主专项。
- `PONYTAIL_SUBAGENT_MATCHER` 是正则字符串，unanchored + case-insensitive（`"explore|general"` 匹配任一、`"^general$"` 精确，subagent.js:8-11 注释）；用户配错正则的后果是"全注入"而非"不注入"，方向安全。
- statusline 改动要 sh/ps1 双改（activate.js:105 依 refPath 后缀保类型一致），且 activate 每会话刷新拷贝——直接改 `~/.claude/` 下的拷贝会被下次会话覆盖，改源头 `hooks/`。
- `.ponytail-active` 的消费者不止 statusline：band 的 readLevel（register.tsx:97-105）也读它；改文件名/路径要三方（runtime 写、statusline 读、band 读）同步。
- 验证 #1032 修复时记得插件缓存目录的确会被删——statusline 引用必须指向 claudeDir 拷贝，测试里断言的是 settings.json 建议片段而非用户配置。
