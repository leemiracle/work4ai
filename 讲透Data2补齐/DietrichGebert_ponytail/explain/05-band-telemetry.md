# 05 band 遥测看板子系统：hooks/band/ 五件 + ledger 导入器 + 看板

> 锚说明：`board.ts` = `hooks/band/board.ts`（560 行）、`metrics.ts` = `hooks/band/metrics.ts`（312 行）、`register.tsx` = `hooks/band/register.tsx`（496 行）、`types.d.ts` = `hooks/band/types.d.ts`（35 行）、`logo.ts` = `hooks/band/logo.ts`（4 行，第 3 行是超长 SVG path 常量）、`band-import.js` = `hooks/ponytail-band-import.js`（274 行）、`claude-band.json` = `hooks/claude-band.json`。行号以各文件自身计。

## 角色定位

band 是 ponytail 里唯一**测量自己**的子系统：把每个 Claude Code 会话的花费、agent 时长、token、轮次、复用率、测试状态记成 CSV 台账，渲染成一个零依赖的本地 HTML 看板。它是"lazy senior dev"理念的自证装置——不宣称省了多少代码，而是把数字摆出来。与生命周期钩子（04 篇）的"规则注入"正交：band 不改模型行为，只观测。

安装形态是 Claude Code 的**模块化插件**：claude-band.json 全文只有 `{"hooks": {}, "modules": ["./band/register.tsx"]}`——不挂经典钩子，注册一个 TSX 模块；.claude-plugin/plugin.json 的 hooks 数组同时挂 claude-codex-hooks.json 与 claude-band.json，经典钩子链与模块链并跑。userConfig 四项（ledger 开关默认开、webhookUrl、webhookToken 标 sensitive、sendNames）是宿主设置面板的声明式 UI。

## 内部结构

**五件套分工**：types.d.ts（35 行）定义 Band（18 字段：level/model/cost/spent/turns/turnCosts/tokens/busyMs/name/project/session/transcript/reused/created/removed/openCallers/tests/details）、Tests 四态（none/pass/fail/stale）、Tokens 四桶；并在 types.d.ts:30-34 用 `declare module 'claude-code'` 给宿主 PluginState 扩容——band 状态进宿主的类型系统。metrics.ts 头注释定基调（metrics.ts:1）："Pure helpers for the band: no `$`, so the tests call them directly"——全部纯函数，引擎对象 `$` 只出现在 register.tsx。logo.ts 两常量：LOGO_VIEWBOX（logo.ts:2）与 LOGO_PATHS（logo.ts:3，一整行手工圆整的 SVG path，注释说明取自 assets/logo-dark.svg 且"numbers rounded to whole units (invisible at board sizes)"）。

**register.tsx（事件编排层）**。register 函数（register.tsx:216-495）挂六类事件：

- `session.start`（register.tsx:220-223）调 start()：`git grep -nE GREP_DEFS` 建会话基线定义表 known（复用率的分母来源，register.tsx:201-214），并从既有 CSV resume 恢复计数（metrics.ts:214-227——band 中途重载/更新/双开时接续而非清零，shortcut 注释承认只恢复 token 总量与 output）。
- `command.run` 只挂 clear/resume/branch 三命令（register.tsx:231-236）：会话 id 变了就重跑 start。注释（register.tsx:227-230）解释为何不挂所有命令——引擎会把钩子链跑过的所有插件名标进命令输出，挂宽了别人的命令前会印 "ponytail+<plugin>:"。
- `tool.call`（register.tsx:254-290）两职：Bash 命令是测试命令（TEST_CMD 正则 metrics.ts:86）就抓 pass/fail 计数（testCounts 兼容 pytest/jest/cargo/node --test/TAP）；Edit/Write 则做复用统计——before/after 文本跑 defsIn 对比得 created/removed，addedLines 里 callsIn 找出调用了**基线已知**定义的名字（GENERIC 25 个通用名滤掉，metrics.ts:29），仓外 scratch 文件不算（inProject 闸，#1300，register.tsx:268-269）。
- `turn.complete`（register.tsx:292-352）：主轮结算成本（usage.cost 与基线差、引擎重开账本时 cost<baseline 的防御，register.tsx:330-331）、busyMs 累计、removed 定义的悬空调用者追踪（逐名 `git grep -nw` 查还有没有人调，register.tsx:313-325）、子代理 token 并入但成本不重复计（register.tsx:294-297），最后 record() 落账。
- `ui.render` AbovePrompt（register.tsx:354-494）：提示条两形态。紧凑条（register.tsx:399-423）一行放档位点、$花费、last 轮、agent 时长、reuse%、callers open、tests 与 Review/Audit/Board/Details 按钮；details 展开（register.tsx:425-493）四档按钮（setLevel 的实现是 `run('ponytail:ponytail', level)`——register.tsx:367-370，注释 register.tsx:107："The same commands a person types"，band 不自造切换逻辑，走 mode-tracker 同一条路）与列式指标；desktop 表面用 metricsSvg 画真分隔线（register.tsx:467-469）。**共享槽位协议**：`next(e)` 拿到其他 mods 的带再叠在自己下面而非替换（register.tsx:356-360）。
- `prompt.submit`（register.tsx:245-252）：首条人话命名为任务名（sidebar 标题优先，readTitle 用 grep 挖 transcript 的 custom-title 记录，register.tsx:114-119——shortcut 注释：`$.fs.read` 拒读 4MiB 以上文件而 transcript 会超，无 grep 的 Windows 只能读小文件）。

record()（register.tsx:155-181）：snapshot 造行 → upsertCsv 写 `~/.config/ponytail/band/<project>.csv`（`$.fs.write` 自建目录，Windows 无 mkdir 也不怕，register.tsx:162-163）→ writeBoard 重建 board.html → webhook 有配置则发（**不 await**，慢端点绝不拖轮次，register.tsx:176-179；webhookRequest 强制 https、localhost 例外、sendNames 关时剥任务名，metrics.ts:299-311）。

**metrics.ts（纯函数层）**。复用统计与 map.js 同规则集（SKIP_DIR/SKIP_FILE 逐字同款，metrics.ts:9-10；DEFS 注释 L13 也自标 "regex, not a parser"）。台账协议在 L274：CSV_HEADER 16 列；upsertCsv（L287-290）按 key 前缀替换旧行——"One row per session, replaced on every turn, so the file stays a table of tasks"。percent（L293-294）不足 3 个函数不报 reuse（shortcut 注释：一个新 helper 会把 0% 读成噪声）。markdown()（L254-272）把 Snapshot 渲染成两列表格供复制。metricsSvg（L113-135）生成 64px 高的 SVG 指标条，cost 列右侧带最近 10 轮的迷你柱状图（L125-132）。

**board.ts（渲染层，560 行）**。头两句就是全部架构（board.ts:1-2）："one self-contained HTML page built from the band's CSV ledgers. No server and no network: inline CSS, inline SVG and a few lines of script."。560 行里约 420 行是模板字符串：CSS 块（board.ts:98-181，84 行——dark 默认/light 主题/系统跟随三态、KPI 卡径向渐变、图表 tooltip、蜂窝热力图、dialog、三个响应式断点 L176-180）；APP 块（board.ts:185-504，320 行完整客户端应用——从 `<script type="application/json" id="board-data">` 读数据自绘一切：sidebar 项目栏、KPI 四卡带 sparkline、流图（每项目一层、单调三次插值 smooth() 复刻 d3 curveMonotoneX，board.ts:229-244）、会话表格、84 天蜂窝热力图（hex() 手绘六边形 board.ts:389-393、五段热力色阶 L381-388、活跃天数/连击双英雄指标 L417-424）、share card 与 PNG/SVG 导出（canvas 绘制失败降级 SVG，L461-472）、主题循环存 localStorage L486-501）；CARD 模板（L506-521，1200×630 的 OG 分享图）。boardHtml()（L534-560）是唯一导出：拼 HTML 骨架 + 注入 json({now, tasks}) + APP 脚本。

**band-import.js（历史导入器）**。`/ponytail band import` 经 mode-tracker 的 detached spawn 启动（04 篇）。它扫 `~/.claude/projects/**/*.jsonl` 全量历史：readRecords 用 1MiB buffer 手工分行流式读（band-import.js:83-101，注释 L82："one string stops at 512 MB"——大 transcript 不能整读）；slim()（L69-80）每行只留统计必需字段、人类消息截 500 字。会话统计 sessionStats（L105-176）：message id 去重（usage 在同消息每条记录重复，L110-121）、turn 以新消息起算（等待间隙哪怕是几天都不计，L134-149）、30 分钟 IDLE_MS 挤出权限等待（L142-145）、成本双源取大（Claude Code 自报只覆盖最后进程、估算漏旁路调用，"the larger one wins" L151-160）。PRICES 表（L21-36）标注核对日期 2026-10-17 与五个价格桶（input/5m cache/1h cache/read/output），Haiku 5.5 超 10 万 token 用长上下文档位（L37-38, L53），不认识的模型或 fast 模式**不给估算**（L19 注释："an empty cost beats a guessed one"）。自动会话甄别（L235-236）：头部有 user 记录但无 human turnOrigin 的（benchmarks、`claude -p`）跳过。导入幂等：mergeRows 按 session id 前缀去重（L191-195），CSV_HEADER 与 metrics.ts 的一致性由测试钉住（L13 注释）。projectOf（L200-210）把 worktree 归并主仓（拆 `.claude/worktrees` 路径 + `git rev-parse --git-common-dir`）。

statusline 双脚本在 04 篇已述；band 与它的关系仅是"都读 runtime 的 flag"——band 读 `.ponytail-active` 定档位（register.tsx:97-105）、读 `.ponytail-band` 定显隐（register.tsx:87-93）。

## 外部连接

- **宿主 API 面**：register.tsx:1-2 从 `'claude-code'` 导入 atom/read/update 与 EngineInterface/Register 类型——这是 Claude Code 模块化插件协议；$.fs/$.process/$.session/$.ui/$.http/$.store/$.clock/$.env/$.command 全家桶在 register 里各司其职。
- **规则/命令系统**：band 的按钮全部经 `$.command.run` 回敲 `/ponytail:ponytail` 系命令（register.tsx:107, 367-377）——与人类敲命令同路，mode-tracker 是唯一切换逻辑。
- **数据出口**：CSV 台账（band-import 与 register 共写同格式）、board.html（本地文件，浏览器打开）、webhook（可选 JSON POST）、markdown 快照（剪贴板）。
- **价格表上游**：Anthropy 定价页（band-import.js:16-17 注释），注释声明与真实 transcript 的 /cost 总额对过账。
- **图表学上游**：smooth() 注释自认复刻 d3 curveMonotoneX（board.ts:229）。

## 数据流

**实时流**：session.start 建基线 → 每轮 turn.complete 结算（成本/时长/token/悬空调用者）→ record() upsert 进项目 CSV → writeBoard 读全部 CSV 重建 board.html → （可选）webhook 异步 POST。用户敲 `/ponytail band` 由 mode-tracker 翻 flag（04 篇），提示条即时隐显。

**导入流**：`/ponytail band import` → detached 子进程扫全部 projects/*.jsonl → 过滤自动会话 → 每会话算 stats → csvRow 造行（level 列写死 'import'，看板据此把 Tests 列显示为 "–" 而非 "not run"，board.ts:374）→ mergeRows 并入既有台账 → 下一次 writeBoard（任何会话的下一轮）把历史行带上看板。

**看板内部流**：boardHtml 生成时数据以 JSON 块内联（L558）；浏览器打开后 APP 从 DOM 读 JSON 全量重绘，切项目/时段/指标零请求。

## 设计决策

- **单文件 HTML 而非本地服务器**：看板要能随处打开（openBoard 直接 cmd/open/xdg-open），零依赖零端口零安全面；代价是每次写账全量重建 board.html（register.tsx:164-166 注释直言 "a plain file a refresh rereads"）。
- **纯函数/编排分层**：metrics.ts 无 `$` 可直接测，register.tsx 只做事件接线——band 的测试密度因此能高（tests 目录多个用例直接喂字符串断言）。
- **测量诚实三原则**：不猜价（无价模型留空）、双源取大（承认两源都只会漏不会多）、不虚构基线（gain 命令明令禁止对真实仓报节省数字）。CSV 台账与导入器共用 header 由测试锁死，防止两套口径漂移。
- **切换走命令不写直通道**：band 明明能直接写 flag，却坚持 run 宿主命令——单一事实源（mode-tracker）+ 状态栏/多会话一致性白拿。
- **XSS 面收敛**：任务名只经 textContent 进 DOM（board.ts:183-184 注释），JSON 块内 `<` 转义（L523-524）——看板展示的是不可信输入（用户任务名/项目名），全静态渲染不给注入留缝。
- **420 行模板字符串不拆组件**：看板是一次性产物，拆 React/Vue 违背零依赖；模板字符串里嵌完整 ES5 风格脚本（var/function），是刻意的兼容与体积决策。

## 新人提示

- 调 register 事件逻辑时先看 register.tsx:216 的 on(...).catch(...) 链式形状——每个钩子都包 catch 是模块不拖垮宿主的保命绳；漏包一个异常整个 Claude Code 会话报错。
- CSV 列变更要三处同步：metrics.ts:274 的 CSV_HEADER、band-import.js:14 的同名常量、board.ts:65-83 的 tasksFrom 列名读取；测试只钉前两者的一致，看板列要手测。
- PRICES 表会过期——上游调价后 replyCost 对新价模型静默返回 null，看板该行成本列空白不是 bug（band-import.js:19 注释的设计行为）；补价时同步核对日期注释。
- board.ts 的 APP 字符串里是老式 JS（var、字符串拼接），别顺手 modernize——它要跑在 file:// 协议下无构建步骤；模板字符串注入时 `${JSON.stringify(PALETTE)}` 这类（board.ts:190）是 TS 侧插值，运行时无插值。
- `.ponytail-band` off 与 PONYTAIL_HIDE_STATUS（config.js:124-139）是两个不同的"隐藏"：前者藏 band 提示条、后者藏 statusline 徽章，别混用。
- band-import 的 detached spawn（mode-tracker.js:86）在钩子 process.exit 后仍活着——调试时别被"钩子退了导入还在跑"迷惑；导入完成的确认要看台账文件 mtime 而非进程表。
