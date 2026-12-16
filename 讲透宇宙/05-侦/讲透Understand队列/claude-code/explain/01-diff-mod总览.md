# 01 · diff mod 总览：四 mod 之首与它的 1012 行总接线

## 一、角色定位

mods/ 四个内置 mod（diff、telemetry、agents-md、sec-default）中，diff 是体量之首：全 mod 766 个 .ts 文件（`find mods/diff -name "*.ts" | wc -l` 现场计数），图谱独占 L07-L12 六个层。它把内置 diff 面板做成插件：`/diff` 开合面板、逐文件滚 hunk、Claude 编辑后自动刷新、首次编辑自动开面板、文件级 ask 把 hunks 挂上下一轮 prompt——mods/diff/README.md:3-5 一句话钉死 "The diff pane as a plugin"。

行为载体完全遵循 mod 唯一形态：mods/diff/hooks/hooks.json 全文只有 `"description"` 与 `"modules": ["./register.ts"]` 两个字段，没有 plugins/ 那代的 `hooks: {事件: ...}` 命令表。所以阅读策略是**先读 register.ts 总接线板，再按需下钻纯函数域**。比例感：register.ts 1012 行（wc -l 实测），hooks/ 其余 26 个子域几乎全是"一常量一文件"——一个千行文件带七百个小文件，中心一个有状态总装层，外围一圈无状态词汇层。

## 二、内部结构

### 总接线板骨架

入口 register.ts:45 `export function register(on: On)`。函数体开头 register.ts:46-73 密集声明面板全部可变状态：现场数是 18 个 `let` 槽（host、backend、probing、sessionStartMs、isPaneOpen、dialogRows、hasAutoOpened、hasRestoredEdits、columns、shownSessionId、armed、carrying、isRefreshing、isRefreshQueued、generation、landed、bodyStamp、bodyBase）加 6 个 `const` 容器（bodyLoads Map、polled/pin 两 plain object、model、timers Map、loggedBaseKinds Set）。整个生命周期锁在这一个闭包里，零跨文件可变全局。主要闭包函数：backendHostOf register.ts:77、pinBackend :111、probeBackend :123、unpin :171、fitDialog :191、redraw :203、loadBodies :218、fetchBodies :241、startPoll :272、openPane :403、closePane :456、openOnFirstEdit :468、openOnRestore :508、bind :628、afterTool :917。

### 六个事件挂点（单行+多行两轮 grep 核实）

1. **register.ts:644 `on('session.start')`**——先 `await bind({...})`（:645），实参是把 `$.clock/$.process/$.fs/$.store/$.settings/$.env/$.session/$.ui/$.command/$.telemetry` 十个引擎名词适配成本地 `Host` 接口的字面量（:645-677），其中 :675-676 把 `mark`/`log` 接到 `$.telemetry`。bind 内部 :633 `await engine.registerCommand(COMMAND_SPEC)` 注册 /diff、:634 `host = engine` 完成接管；:679-681 host 就绪则跑 openOnRestore。
2. **register.ts:688 `on('ui.render', {component:'PromptHint'})`**——量列宽；首次拿到 viewport.columns 且已有历史编辑时触发 openOnFirstEdit（:702-703）。
3. **register.ts:710 `on('ui.render', {component:'Pane'})`**——面板绘制入口：resolve 出 Box/Text/Button/Select/Code（:715），model 交 Views.paneView（:732-741）。
4. **register.ts:744 `on('command.run', {command:'diff'})`**——开合；两次 pinBackend 短路重试（:749），backend 仍空按"未答/不在仓库"两文案回话（:751-757）。
5. **register.ts:878 `on('command.run', {command:['clear','resume']})`**——重置线：unpin、清 bodyLoads、disarm、`PaneState.afterNewSession(model)`（:892-899）；resume 重跑 openOnRestore（:910-912）。
6. **register.ts:947-948 `on('tool.call', ...)` 与 register.ts:965 `on('prompt.submit')`**——前者是 `on(` 换行 `'tool.call',` 的多行写法，finally 里调 afterTool（:958-960）；后者负责 ask 搭车：armed 文件的 hunks 拼进下一轮 context，装不下就 disarm（:975-986）。

### 微谓词层：一常量一文件

register 之外是极小纯函数文件，各带足量 JSDoc：array-of/array-of.ts:8 `arrayOf(value)` 工具字段取数组否则空；count-of/count-of.ts:9 `countOf` 数过关项不建中间数组；kept-of/kept-of.ts:8 `keptOf` 丢 null；is-record/is-record.ts:7 `isRecord` 类型收窄到 `Record<string, unknown>`；map-limited/map-limited.ts:10-30 `mapLimited` 限并发异步映射（register.ts:276-278 用它限制 hunks 拉取并发）。这批文件是 mods/README.md:81-82 `tsc -p mods/tsconfig.json` 全量类型检查的最小单元，也是全 mod 统一词汇表——大文件里几乎不出现裸判定。

## 三、外部连接

**对引擎**：register.ts:1-8 `import type {...} from 'claude-code'`，类型全落在 mods/types/claude-code.d.ts（13186 行 declare module），mod 不 import 任何运行时包；引擎名词只在 session.start 适配字面量被触碰（:645-677）。**对 Backend 域**：register.ts:11 `import Backend from './backend'`；probeBackend（:128-139）调 `Backend.backendOf(probeHost, Backend.INSTALLED_BACKEND_PROBES)`，探针数组发行时为空，是 VCS 扩展点（见第 2 篇）。**对生态**：mods/README.md:114-117 明说四 mod 随二进制发布、不进本仓 marketplace.json；本地跑用 `claude --plugin-dir mods/diff`（mods/README.md:20）；CI 在 .github/workflows/mod-tests.yml:27-34 逐 mod 跑 `claude plugin test`。

## 四、数据流

以"Claude 编辑一个文件"走一轮：

1. `tool.call`(Edit) 在 finally 进 afterTool（register.ts:917）：`Tools.EDITING_TOOLS`（tools/editing-tools.ts:5 固定 `['Edit','Write','NotebookEdit']`）命中且结果非 deny 非错 → `landed += 1`；面板开着就 scheduleRefresh（:391），主循环编辑（`e.agentId === undefined`）则试 openOnFirstEdit（:940-943）。
2. openOnFirstEdit（:468）连过四道闸：isTaken 幂等（:469-472）、宽度闸（store 偏好决定 110/144 列下限，:477-486）、checkpointing 闸（:494-497）、backend 钉住闸（:499-502）——任一不过就不开，"a person who closed it is left alone"（README.md:20-21）。
3. refresh → fetchDiff 拿 DiffData → loadBodies（:218）对画面可见文件（drawnFilesOf 过滤）按 bodyStamp（`generation|baseRef` 惩罚串，:239）增量拉 hunks，mapLimited 限并发；每片回来更新 model.bodies 并 redraw 合并重绘。
4. startPoll（:272）每 HEAD_POLL_MS 读 HEAD key，别处 commit/checkout 使 headKey 移动也触发刷新——面板开着时仓库被外部改的兜底。
5. 用户按 ask → armed；下一次 prompt.submit（:965）时 Ask.fittedAskTextOf 在 PROMPT_CONTEXT_MAX_CHARS 减去已有 context 的预算内裁剪（:972-977），装得下就追加进 `e.context`，装不下 disarm + status 告知丢弃（:979-986）。

## 五、设计决策

**总接线为何 1012 行不拆？** register.ts:32-44 头部注释自答：面板生命周期（内置让位后接管、恢复会话按旧编辑开面板、/clear 留面板重读）天然是跨事件状态机，散到多文件要发明状态传递协议；闭包变量+闭包函数是最低成本的私有状态机。代价是阅读门槛：任何行为都要回这一个文件找挂点。

**为何多一层 Host 适配？** register.ts:645-677 的字面量把"引擎名词面"翻译成 host.ts 的本地 `Host` 接口，下游 git/views/backend 域只依赖 Host，测试可整份替换；currentOf（:75）的 `host ?? engine` 允许 session.start 前的调用先落在引擎直通上。

**命令注册失败为何可静默？** bind 的 catch（:635-641）只在错误不匹配 `Names.BUILTIN_HOLDS_PATTERN` 时才 uiLog——/diff 被内置占着（"once the built-in stands down"，:33）时 mod 主动闭嘴，与本体共存的礼让协议。

**数字预算全进 limits 域**：每文件 400 行截断在 limits/sizes/max-lines-per-file.ts:5（注释点名 "GitHub's auto-load limit"），列宽/字节/时序阈值分住 limits/columns、limits/sizes、limits/timing。总接线禁止裸数字，调参只动 limits。

## 六、新人提示

1. **先读 JSDoc 再读事件**：register.ts:32-44 是全文件行为规格书，六个挂点都能在注释找到对应句；按事件行号（644/688/710/744/878/947/965）建索引跳读，别顺序硬啃。
2. **grep 防多行陷阱**：`on('tool.call'` 在源码里是 `on(` 换行 `'tool.call',`（register.ts:947-948），`grep -n "on('tool"` 零命中是正常现象，换 `grep -n "'tool.call'"` 才中。
3. **改状态先数闭包槽**：18 let + 6 const 全在 register.ts:46-73；"面板行为不对"先查哪个槽没被对应事件重置——/clear 线（:878-914）是最全的重置清单。
4. **别在 views/git 域找副作用**：那些域全是纯函数；可变性只在 register 闭包与 PaneState 的 model（immutable 更新，每次 `{...model}` 展开）。
5. **跑起来与口径**：`claude --plugin-dir mods/diff` 加载本地副本，`claude plugin test mods/diff`（mods/README.md:26）验证；图谱基线时 register.ts 为 967 行，当前 commit 2282079d 实测 1012 行——引用行号一律以 `wc -l`/`cat -n` 现场输出为准。
