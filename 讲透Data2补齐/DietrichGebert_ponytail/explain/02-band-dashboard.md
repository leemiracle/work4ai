# hooks/band/：提示框上方的任务仪表带与本地看板

## 角色定位

`hooks/band/` 五个文件是 ponytail 的测量子系统：`register.tsx`（495 行）挂在 Claude Code 新插件引擎的六个事件上，把每个会话的花费/时长/token/测试状态累积进一个 atom 状态，渲染成提示框上方那条 band UI；`board.ts`（560 行）把这些账目变成一个零依赖的本地 HTML 看板；`metrics.ts`（311 行）是全部纯函数计算核；`types.d.ts` 定义 Band 状态形状；`logo.ts` 只有两常量。一句话概括架构：**UI 层（register）薄、计算层（metrics）纯、展示层（board）自包含**——board 生成的页面无服务器无网络，内联 CSS/SVG/脚本（`hooks/band/board.ts:1-2` 注释明示）。

## 内部结构

**board.ts 三段式**。数据段：`parseCsv` 是手写 RFC 4180 状态机（`hooks/band/board.ts:35-63`），引号内逗号、双引号转义（`""`）、CRLF 全处理——这是账本 CSV 能装任意会话名的前提；`tasksFrom`（L65-83）以表头含 `key` 列为认账凭据（L67），列名按 `head.indexOf(col)` 动态取位，CSV 列序变化不炸。资产段：`PALETTE` 八色（L92）、dark/light 双 CSS 变量串（L94-100）、`THEME_BUTTON`/`FAVICON`/`SEARCH_ICON` 内联 SVG（L527-532）。应用段：`APP` 模板字符串（L185-504）是整页脚本——状态对象含 project/metric/q/period/hidden 五维（L188）；曲线用 monotone cubic 平滑（L229-244，注释自称 "as d3's curveMonotoneX"，峰谷处斜率为零不过冲）；蜂窝热力图画最近 84 天 agent 时间（L396-434）；分享卡 SVG 1200x630 可存 PNG/SVG（L437-472）。`boardHtml`（L534-560）组装时用 `json()` 把 `<` 转义成 "backslash-u003c" 字面量（L523-524），会话名再怪也关不掉 script 块。

**register.tsx 的事件网**。band atom 声明在 L75；`session.start` 建立基线（L220-223）；`session.end` 只在 `reason === 'clear'` 时重置任务计数器（L239-242）；`prompt.submit` 用首条非斜杠 prompt 给任务命名、截 60 字符（L245-252）；`tool.call` 双职能——Bash 命令过 `isTestCommand` 正则记测试通过/失败，Edit/Write 前后文本过 `defsIn` 差分记 created/removed/reused 定义（L254-290）；`turn.complete` 是记账主循环：算单回合成本增量、读 transcript 提取会话名与主力模型、对 removed 定义逐个 `git grep` 找仍开放的调用者（L292-352）；`ui.render` 的 AbovePrompt 槽渲染紧凑/详情两态 UI（L354-494）。**关键防御在 L231**：`command.run` 钩子只挂 `['clear', 'resume', 'branch']` 三个命令——注释 L226-230 给出理由：引擎会给命令输出标上钩子链跑过的每个插件名，挂所有命令会让其他插件的命令前头都打上 "ponytail+<plugin>:" 前缀。这三个命令的共同点是都会换 session id 且不触发 session.start，正是 band 会显示假 "off" 的窗口。

**metrics.ts 无 `$`**。首行注释（`hooks/band/metrics.ts:1`）立规矩：纯函数不碰引擎接口，测试才能直调。五语言定义提取正则 DEFS（L14-23）、跳过目录/文件黑名单（L9-10）、通用名黑名单 GENERIC（L29）、测试计数 `testCounts` 兼容 pytest/jest/cargo/TAP（L91-100）、CSV 写入 `upsertCsv` 按 key 行替换保持一任务一行（L287-290）、`percent` 复用率在总函数数 <3 时返回 undefined 防"0% 复用"假象（L293-294）、`webhookRequest` 强制 https 仅 localhost 豁免 http（L299-311）。

## 外部连接

register 从 board 只 import `boardHtml, tasksFrom`（`hooks/band/register.tsx:4`），从 metrics 拿 27 个符号（L7-37）；metrics 反向从 board import `parseCsv` 等四个函数并 re-export（`hooks/band/metrics.ts:3,6`）——**board 反而是被依赖方**，因为它拥有 CSV 解析与格式化原语。对外，band 读 `~/.claude/.ponytail-active` 旗标判档位（register.tsx:97-105）、读 `~/.claude/.ponytail-band` 判隐藏（L87-93，与 mode-tracker 的 `/ponytail band` 命令对接）；`/ponytail band import` 拉起的 `hooks/ponytail-band-import.js:14` 内嵌同一条 CSV_HEADER 并注明"有测试保持两处相等"。UI 的 Review/Audit 按钮通过 `$.command.run` 调 `/ponytail:ponytail-review` 等真命令而非自己实现逻辑（L108，注释 L107："The same commands a person types"）。

## 数据流

每回合结束：`turn.complete` → `readTitle` 用 `grep -F '"type":"custom-title"'` 从 transcript 抓侧栏名（L114-119，grep 是必须的——`$.fs.read` 拒绝 4MiB 以上文件而 transcript 会超）；`readModel` 用 `grep -o '"model":"claude-[^"]*"'` 统计主力模型（L122-126）；`update(band)` 合并成本/回合/token（L327-348）→ `record()`（L155-181）把 snapshot 经 `upsertCsv` 写进 `~/.config/ponytail/band/<project>.csv`，随后 `writeBoard` 全量重读目录里所有 CSV、`tasksFrom` 解析、`boardHtml` 重出 board.html（L184-190）——看板是纯文件，刷新即重读。transcript 定位由 `findTranscript` 负责（L131-144）：先按项目根规则名找，找不到再逐目录探测，因为托管机器的安全策略会跳过传递路径的经典钩子，且目录名超 200 字符会被哈希。webhook 分支不 await（L176-179 注释："a slow endpoint must never hold up the turn"）。

## 设计决策

四条可迁移的决策。一，**渲染端不信任数据端**：board 页面所有名字只走 `textContent` 从不拼 HTML（board.ts:184 注释 L183-185 双保险+L85 的 esc）。二，**详情态桌面端用 SVG 不用字符画**：比例字体下文本破折号会断线，`metricsSvg` 输出真 SVG（metrics.ts:113-135，register.tsx:466-470）。三，**AOB 排序的会话表**：按 `started` 倒序、agent 分钟画条形、导入会话无测试记录显示破折号而非"not run"（board.ts:373-374）。四，**多插件共存让位**：AbovePrompt 槽先 `next(e)` 让下面的插件画完再 stack 到自己下面，而不是顶掉（register.tsx:356-358，L386 的 stack 函数）。

## 新人提示

改 CSV 列必须三处同步：`metrics.ts:274` 的 CSV_HEADER、`board.ts:67-82` 的 tasksFrom 列名、`ponytail-band-import.js:14` 的导入侧副本，`tests/band-import.test.js` 与 `tests/band.test.tsx` 是闸门。`types.d.ts:30-34` 用 `declare module 'claude-code'` 扩展 PluginState，Band 加字段后老状态缺字段由 `load` 的 `{...EMPTY, ...read()}` 补齐（register.tsx:77），勿依赖字段总在。`resume`（metrics.ts:214-227）只从账本恢复 token 总量，其余计数从零——注释明示这是 shortcut，账本没存分项。
