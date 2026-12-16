# 02 · hooks 双形态：CJS 命令钩子与 band 模块注册

## 角色定位

hooks/ 是 ponytail 的运行时心脏，现场清点（`ls hooks/`）：8 个 JS + 2 个状态栏脚本共 10 个运行时文件，加 4 份宿主 hooks 事件清单 JSON 与 1 份模块注册 JSON（claude-band）。目录里并存**两种注册形态**：

- **形态一：CJS 命令钩子**——宿主在事件点起子进程跑 `node -e "require(...)"`，管"规则的注入与档位切换"（prompt 侧）；
- **形态二：band 模块注册**——`claude-band.json` 的 hooks 段为空、modules 段声明 `./band/register.tsx`（claude-band.json:2-5），以 Claude Code 插件模块常驻引擎内，管"度量这个规则有没有省"（效果侧）。

这条分界线是本篇主轴：查 band 行为翻 claude-codex-hooks.json 会扑空，反之亦然。

## 内部结构

### 形态一：三钩子事件链

`claude-codex-hooks.json` 挂三事件，command 均为 `node -e "require(...)"`（:9）、timeout 15 秒（:10）：

1. **SessionStart**（matcher `startup|resume|clear|compact`，claude-codex-hooks.json:3-5）→ ponytail-activate.js。三件事（ponytail-activate.js:5-8）：写旗标、注入规则集、statusline 缺配提醒。off 档清旗标退出（:33-36）；compact 重跑时读 stdin `source` 保档（:176-193）。
2. **UserPromptSubmit**（claude-codex-hooks.json:28）→ ponytail-mode-tracker.js。正则 `^[/@$]ponytail` 识别命令（ponytail-mode-tracker.js:51）：切 lite/full/ultra/off（:105-108）、`default` 持久化（:67-77）、`band on/off/import`（:81-104）、裸 `/ponytail` 开启或报档（:109-119）。停用词 "stop ponytail"/"normal mode" 要求整条消息即命令（ponytail-config.js:36-43，防普通句子误伤）。
3. **SubagentStart**（claude-codex-hooks.json:16）→ ponytail-subagent.js。SessionStart 上下文只达主线程（#252，ponytail-subagent.js:2-5），此钩子给每个 Task 子代理补注入；`PONYTAIL_SUBAGENT_MATCHER` 按 agent_type 筛选（:30-38），坏正则/坏 stdin 一律 fail-open 注入（:44-47），正则测试包在 `vm.runInNewContext(..., { timeout: 100 })` 防回溯炸弹（:67-72，#658）。

其余三份 JSON 是宿主变奏：qoder-hooks.json 只有 UserPromptSubmit + PreToolUse(task|Task)（:4, :14-16）——Qoder 无 SessionStart，mode-tracker 兼任每轮注入（ponytail-mode-tracker.js:168-192）；cursor-hooks.json 双事件（:4-15）；copilot-hooks.json 每事件 bash/powershell 双命令且 `|| exit 0` 容错（:7-8）。

### 形态二：band 看板

band/ 五个 TS 文件。`register.tsx` 用官方 `Register` 签名（:216）维护一个 band atom——`atom({ plugin: 'ponytail', key: 'band' })`（:75），形状为 types.d.ts:9-28 的 Band 类型（18 字段），经 `declare module 'claude-code'` 扩充 PluginState（types.d.ts:30-33）。Register API 的三个状态原语在首行导入：`atom/read/update`（register.tsx:1）。事件订阅全景：`session.start`（:220）建"已知定义"基线（git grep 顶层定义，:200-214）；`command.run` 只盯 clear/resume/branch（:231，它们换 session id 却不触发 session.start；只盯三个防给其他插件输出贴标签）；`session.end` clear 清零任务计数（:239-242）；`prompt.submit` 首条人类提示命名任务（:245-252）；`tool.call` 里 Bash 测试命令统计 pass/fail（TEST_CMD 覆盖 npm/jest/vitest/pytest/go/cargo/make 等主流 runner，metrics.ts:86）、Edit/Write 差分统计新建/删除/复用定义（register.tsx:264-290）；`turn.complete`（:292）收尾——子代理 token 计入、成本不重复计（:294-298），record() 把 Snapshot 行 upsert 进 `~/.config/ponytail/band/<project>.csv` 并重写 board.html（:155-190）；`ui.render` AbovePrompt（:354）画看板条（紧凑 :399-422 / 详情 :426-443）。

`metrics.ts` 是纯函数层："Pure helpers for the band: no `$`, so the tests call them directly"（metrics.ts:1）。`ponytail-band-import.js` 是回灌器：扫 `~/.claude/projects` 历史 transcript 估算成本/时长补写台账（:2-4），定价表内嵌（:20-36），口径 "an empty cost beats a guessed one"（:19）——查无定价留空不猜。

## 外部连接

- **上游**：三钩子依赖共享库四件套——config（默认档三级解析 ponytail-config.js:80-105）、instructions（按档过滤 ponytail-instructions.js:11-41）、runtime、map。band 不依赖钩子链，但读钩子写的两个旗标：readLevel 读 `.ponytail-active`（register.tsx:97-105）、bandHidden 读 `.ponytail-band`（:87-93）。
- **宿主面**：`.claude-plugin/plugin.json:9-12` 同时挂两份 JSON；`.codex-plugin/plugin.json:14` 与 `.github/plugin/plugin.json:15` 只挂 claude-codex-hooks.json；`.qoder-plugin/plugin.json:15` 挂 qoder-hooks.json——band 是 Claude Code 独占（需 2.1.290+，README.md:124）。
- **外围输出**：statusline 双脚本读共享旗标（ponytail-statusline.sh:3-4）；台账 CSV 与 webhook（强制 https、仅 localhost 放行 http，metrics.ts:299-307）；board.html。
- **userConfig 契约**：`.claude-plugin/plugin.json:14-39` 声明 ledger/webhookUrl/webhookToken（标 sensitive）/sendNames 四项，经 options 传进 register（register.tsx:216）。

## 数据流

**注入链**：宿主事件 → hooks JSON 命令 → node 子进程读 stdin JSON → getPonytailInstructions 过滤 SKILL.md → `writeHookOutput` 按宿主写 stdout（ponytail-runtime.js:110-168）：Copilot 只在 SessionStart 读 `additionalContext`（:111-116）；Codex 不能用 systemMessage（渲染成黄色 warning，#605）改走 `hookSpecificOutput`（:117-133）；Qoder/CodeBuddy 同 Codex（:134-147）；Cursor 要 snake_case `additional_context` 且 UserPromptSubmit 需 `continue:true`（:148-159）；原生 Claude 的 SubagentStart 必须 JSON 形（:160-167）。stdout 用 `fs.writeSync` 同步（:104-108）——管道写异步，进程退出丢输出（#1043）。

**度量链**：session.start 建基线 → tool.call 差分累计 → turn.complete 汇总 Snapshot（metrics.ts:229-250）→ upsertCsv（:287-290，一行一任务按 taskKey 替换）→ 重写 board.html → webhook 异步外发（register.tsx:176-180）。**状态双轨**（ponytail-runtime.js:46-66）：共享旗标 + 按项目路径 sha256 键的 `ponytail-modes/<hash>`（防多仓并发互覆 #662/#809），setMode 双写（:60-66），stateDir 按宿主分支（:35-42）。

## 设计决策

1. **双形态并存而非统一**：钩子是跨六宿主通用机制（宿主只需起进程），band 用 Claude Code 独有模块 API——宁可双形态也不把 band 削成最小公分母，代价是新人在错误文件里找 band。
2. **fail-open 是注入链默认方向**：匹配失败→注入、正则超时→注入、stdin 坏→当新会话（ponytail-activate.js:190-192）——宁多注入一份规则，不可静默丢人格。
3. **stdin 永不阻塞契约**：三钩子全带 1s ref'd 兜底定时器 + stdin error 恢复（ponytail-mode-tracker.js:198-216）——Windows PowerShell 吞管道 JSON（#443），unref'd 定时器在被卡死的 ref'd stdin 边永不触发（#790），叠加曾让兜底成死代码；hooks-windows.test.js 专锁此契约。
4. **切档连新档规则集一起回显**（ponytail-mode-tracker.js:143-148）：Codex/Cursor 无 SessionStart 重放，确认与该档规则必须同一次输出送达；Qoder 单 JSON 纪律，切档确认折叠进规则集头（:183-188）。
5. **metrics 纯函数分层**（metrics.ts:1）：可测逻辑不沾引擎句柄，band.test.tsx 直接调用断言。

## 新人提示

- 先读 claude-codex-hooks.json（41 行）+ activate 头 40 行，事件模型就通；再对照 ponytail-runtime.js:110-168 看"同一输出变六种形状"。
- debug 口诀：规则没注入→查旗标 mtime 与 stdin payload；输出变形→查 env 指纹链（ponytail-runtime.js:20-33）；band 不显示→查 `.ponytail-band` 与版本 ≥2.1.290。statusline 与实际注入是弱一致（并发 last write wins，ponytail-runtime.js:49-50 文档化取舍）——"档位不对"先看旗标 mtime。
- 改钩子守住三条硬契约：stdin 1s 自退出（#443/#790）、fs.writeSync 同步输出（#1043）、fail-open 注入——任何一条回退都是付过学费的事故。
- 练习：追踪 `/ponytail band import` 全路径（ponytail-mode-tracker.js:85-89 detached spawn → 后台导入 → 台账变化），解释为什么 detached 且 stdio ignore；再对比子代理注入两通道——原生 Claude 的 SubagentStart（ponytail-runtime.js:160-167）与 Qoder 的 PreToolUse task|Task（qoder-hooks.json:14-16）。
