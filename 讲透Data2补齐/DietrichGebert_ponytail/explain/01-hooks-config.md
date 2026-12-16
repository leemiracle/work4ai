# ponytail-config.js 与 mode-tracker.js：模式解析枢纽与 /ponytail 命令入口

## 角色定位

`hooks/ponytail-config.js`（175 行）是全仓唯一的配置解析器：默认档位从哪读、档位名怎么归一化、配置目录在哪，全由它一个文件说了算。`hooks/ponytail-mode-tracker.js`（216 行）是 UserPromptSubmit 钩子，负责听用户在提示框里敲的 `/ponytail` 系列命令并落成状态。两者一静一动：config 只做纯函数与文件读写，tracker 做 stdin 协议解析与命令分发，共同构成"模式切换"这条主干的最深两层。全仓 9 处生产代码 require 这份 config（五个 hooks 同伴、`.opencode/plugins/ponytail.mjs:26`、`pi-extension/index.js:14`、`scripts/cursor-hooks.js:14`、`scripts/uninstall.js:12`），任务书说 7 处是漏数了 scripts 两个消费方——甄别后钉版为 9。

## 内部结构

**config 的双轨模式表是本仓最精妙的一处**：`VALID_MODES` 五值含 `review`（`hooks/ponytail-config.js:17`），`RUNTIME_MODES` 四值不含（L18）。对应的两个归一化器分工明确：`normalizeMode` 只认 runtime 四档（L20-24），`normalizeConfigMode` 认五档（L26-30），`normalizePersistedMode` 用 `||` 把两轨合流（L32-34）。语义边界：`review` 是会话级一次性技能，永远不能成为默认档（`getDefaultMode` L82-84 注释引 #377：review is a session-only mode, never a valid default），`writeDefaultMode` 因此只走 `normalizeMode`（L143-144）。

其余导出按职责分三组：路径组 `getConfigDir`（XDG_CONFIG_HOME → win32 APPDATA → `~/.config/ponytail`，L54-65）、`getClaudeDir`（`CLAUDE_CONFIG_DIR` 覆盖 `~/.claude`，L71-74）、`getQoderDir`（L76-78）；布尔开关组 `getQuietStartup`（L110-122）与 `getHideStatus`（L127-139，#324），两者同构——env 优先，`0/false/no/空` 视为假，config 文件里严格 `=== true` 才真；安全组 `isDeactivationCommand`（L40-43）与 `isShellSafe`（L50-52）。`module.exports` 共 15 个符号（L158-175）。

**tracker 的命令解析是一个大 if 树**（`hooks/ponytail-mode-tracker.js:51-157`）：前缀正则 `/^[/@$]ponytail/`（L51）兼容三宿主命令符；`default` 子命令持久化（L67-77）；`band on|off` 写 `~/.claude/.ponytail-band` 旗标文件（L90-99），且仅 Claude Code 可用——L81 一行排掉 Copilot/Codex/Qoder/CodeBuddy/Cursor 五宿主；`band import` 在 L85-89 `spawn(process.execPath, [band-import.js], { detached: true, stdio: 'ignore' })` 后台拉起导入，detached 使其活过本钩子随后的 `process.exit`。

## 外部连接

tracker 依赖三家：`ponytail-config` 的四个函数（L8）、`ponytail-runtime` 的宿主探测与状态读写（L9-21）、`ponytail-instructions` 的规则集构建（L22）。它写入的旗标被 `hooks/ponytail-statusline.sh` 与 band UI（`hooks/band/register.tsx:97-105` 的 `readLevel` 读同一路径 `.ponytail-active`）消费。上游宿主侧，Claude Code / Codex / Cursor 通过 `hooks/claude-codex-hooks.json`、`hooks/cursor-hooks.json` 等五个 JSON 清单把 UserPromptSubmit 事件接到本文件；Qoder 宿主没有 SessionStart 事件，靠本文件的 L173-192 兼职完成首 Prompt 激活。

## 数据流

一次 `/ponytail ultra` 的完整路径：宿主把 `{prompt: "..."}` JSON 从 stdin 管道进来 → `finish()` 剥 BOM 后 `JSON.parse`（L31-32）→ prompt 归一小写（L33）→ 前缀命中、`arg === 'ultra'` 赋 mode（L107）→ 非 off 分支调 `setMode(mode)`（L133）双写旗标（runtime.js 按项目目录 sha256 分键，`hooks/ponytail-runtime.js:54-66`）→ `writeHookOutput` 输出确认；若宿主是 Codex 或 Cursor 还捎带整套新档规则集（L143-148，因为这两个宿主没有能加载技能体的 `/ponytail` 命令）。config 侧的默认档解析链固定三步：env `PONYTAIL_DEFAULT_MODE` → `config.json` 的 `defaultMode`（读时剥 UTF-8 BOM，L94，Windows 记事本救星）→ 兜底 `'full'`（L104）。

## 设计决策

三条决策值得细读。其一，**整句匹配防误杀**：`isDeactivationCommand` 要求全消息恰为 `stop ponytail` 或 `normal mode`（L40-43），注释 L36-39 记录了教训——子串匹配曾让"add a normal mode toggle"这种普通需求中途关掉 ponytail。其二，**白名单胜于转义**：`isShellSafe` 用一条字符白名单决定安装路径能否嵌入 statusline 命令（L45-52 注释），恶意克隆路径（带引号/&/反引号）直接回退手动设置，而不是为每家 shell 写转义器。其三，**永挂防御链**：L199-216 注释是两代 bug 的编年史——Windows 上 Claude Code 用 PowerShell `if {}` 包裹执行钩子会吞掉管道 EOF，stdin `end` 永不触发，会话冻死（#443）；而修复用的 fallback 定时器若 `unref()`，在卡死的 stdin 句柄面前永远不被调度，形同死码（#790）。终版三保险：`end`/`error` 双触发 + 1000ms ref'd 定时器兜底（L203/215/216）。Qoder 的"每回合一个 JSON"约定（L125-131、L183-188 注释）也是同类产品思维：双写 stdout 会被宿主解析出两个对象。

## 新人提示

改这两个文件前先跑 `node --test tests/hooks.test.js`（其中直接 require config 的四个符号做边界测试）。三个易踩坑：`VALID_MODES` 与 `RUNTIME_MODES` 加新档位要同步改 pi-extension 的 `completePonytailArgs`（`pi-extension/index.js:26-30` 从 RUNTIME_MODES 生成补全）与 mode-tracker L105-108 的字面量链；`/ponytail-review` 走独立技能通道，勿在 tracker 里 setMode('review')（L59-61 注释引 #736，历史上正是这里把 INDEPENDENT_MODES 锁死过整个会话）；band 旗标路径拼在 `getClaudeDir()` 之下（L90），改旗标名要同步 `hooks/band/register.tsx:89` 的读取端。
