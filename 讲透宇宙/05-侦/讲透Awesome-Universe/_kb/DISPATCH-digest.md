# DISPATCH-digest · awesome-universe 逐单元 digest 派发任务书（3 组；2026-12-07）

> 规格全文见 `/usr-data/data2/aiplus/agentic-books/KB-PACKAGE-SPEC.md`（§4 模板＋8 条写作规矩是硬条款）。本文件＝公共部分＋分组表。派发提示只需指明「读本文件＋你的组名」。

## 公共部分（每组都适用）

**目标**：给分到的每个单元各写一份 digest，让别的 agent（以及人）不读原件就能判断「该不该读、读哪一段」。这批语料是「开源宇宙弹药库」战役的档案：测绘报告、四线（finance／gameai／shortdrama／writing）弹药目录与评级、19 份验证记录、深度分析、台账。

**开工前必读**：
1. `/usr-data/data2/aiplus/agentic-books/KB-PACKAGE-SPEC.md` §4（模板＋8 条写作规矩）。
2. 本目录 `units.tsv`（全部 34 个单元的 id／类型／路径／标题——`related` 只能写这里面存在的 id）。
3. 范例（另一条线已验收，**只读**，照这个水准写）：`/usr-data/data2/aiplus/agentic-books/_kb/digest/book-agentic-ai-for-dummies.md`。
4. `ls -la _kb/digest/`：**盘上已有的你组 id 不要重写**（前任可能死前落了盘），只补缺的。

**做法**：每个源件先 `grep -n '^#' <path>` 取章节地图（本目录 `_kb/SECTIONS.tsv` 已有机算行区间，可直接用）→ 用 Read 工具按 offset／limit 分段读 → 按模板写 → **立即用 Write 落盘到 `_kb/digest/<id>.md`** → 用 Bash 追加一行进度到 `_kb/_progress/<组名>.txt`（`日期时间｜id｜字节｜行锚数`，时间用 `date` 现取）→ 下一个。**组内从字节最小的单元开始**（先出一个成品）。

**硬约束**（摘要；与规格冲突以规格为准）：
- **只读源件**：不联网；**绝对不运行本目录 `tools/` 下任何脚本**（它们会登录远程计算节点、起容器）；不改源件；只写 `_kb/digest/<id>.md` 与 `_kb/_progress/<组名>.txt`。
- **行锚必须来自 `grep -n` 或 Read 工具的真实行号**（源件自己的行，1 起），每条结论要能在所引行区间里找到支撑；主会话会整行回源抽验。
- **本语料的行很长**（`PROGRESS.md` 单行可达 1500 字符）：`sed -n 'Np'` 打印整行，别用 `cut -c` 截断；关键句常在行尾。
- **多分句的结论，每个分句各挂各的锚**：一条结论里用「；」分开几个分句时，不能只在句尾挂一组锚。写完每条结论，回头把它引的行逐条打印出来，确认每个分句都能在所引行里找到。
- 数字、引语照源件原文；源件没有的不写；拿不准写「源件未说明」，不编。
- 禁出现「待补」「TODO」「FIXME」字样（源件里有的也不转述进 digest）。
- **内网地址不入 digest**：源件里的内网 IP（形如 `10.44.x.x`）不要抄写，写「节点 13（内网地址见源件 L<行号>）」即可；节点别名（n13／节点 13）、容器名、仓名照抄。
- front-matter：`unit`（＝id）、`title`、`type`（照 units.tsv）、`source`（＝units.tsv 的 path）、`level`（本语料一律写「工程」）、`topics`（≥5 个，中文为主、含英文术语）、`related`（units.tsv 里存在的 id，可空）。
- digest 字节 800–6000 B（小源件写 800–1500 B 即可，不必凑长）；`去哪查` 一节按章节地图列全（源件有 H3 的，如 `verify/1-TradingAgents.md`，H3 也列），每行 `L起-止 节名：一句话`，起点必须是标题行。
- 「何时来查」写具体的问句，例如「问『我想做 X，有没有已验证的开源件』→ 先读本 digest，再读 L…–…」。
- 「局限与勘误」：写源件自带的边界说明／失败记录／勘误（验证记录里的「边界诚实记录」「坑钉版」、台账里的「勘误」行）；没有就写「源件未见验收 caveat」。
- 需要脚本用 `/home/lwz/miniforge3/bin/python`（系统 python3 是 3.8）；写文件用 Write 工具，别用 heredoc。
- 遇到 429／1302 限流：等 45–60 秒后原样重试当前这一步，不停工、不跳过单元；连续三次仍被限流再停下回报。
- 超过 30 分钟还没落第一份 → SendMessage 向主会话报一句进度。

**回执**（只报事实，数字用命令现数）：
1. 你写的每个 digest 的路径、字节数、行锚数（`grep -c` 现数）。
2. 每份你最有把握的 1 条结论＋它引用的源件行号区间（主会话抽验用）。
3. 源件里自身标注的未核实项／边界说明（「局限与勘误」一节的来源），各一句话。
4. 你认为规格或任务书里说不通的地方（没有写「无」）。

## 分组表（源件根＝`/usr-data/data2/aiplus/awesome-universe/`；字节为 12-07 盘上实测）

### AU-A——总览、方法、评级（11）

| id | path | 字节 |
|---|---|---|
| `doc-readme` | `README.md` | 2744 |
| `doc-brief` | `BRIEF.md` | 3319 |
| `doc-ai10k-report` | `ai-10k/REPORT.md` | 4268 |
| `doc-questions` | `QUESTIONS.md` | 5641 |
| `doc-inventory` | `INVENTORY.md` | 5596 |
| `record-practice-deep-analysis` | `PRACTICE-RECORD-20261119-deep-analysis.md` | 5622 |
| `doc-report-universe` | `REPORT.md` | 6746 |
| `doc-deep-analysis` | `DEEP-ANALYSIS-20261119.md` | 8362 |
| `card-rating` | `catalog/RATING.md` | 10479 |
| `record-practice` | `PRACTICE-RECORD.md` | 3597 |
| `ledger-progress` | `PROGRESS.md` | 26541 |

提示：`card-rating` 与 `ledger-progress` 是 agent 最常来查的两份——前者要写清「★已验证／悬置／放弃」各自怎么读，后者要按「状态总表／验证队列／关键钉版／工作日志（按日期倒序）／周扫记录」给准行区间。

### AU-B——finance 线＋writing／gameai 线（13）

| id | path | 字节 |
|---|---|---|
| `verify-11-h4-writing-zhipu` | `verify/11-h4-writing-zhipu.md` | 1054 |
| `verify-15-finance-weekly` | `verify/15-finance-weekly.md` | 1465 |
| `verify-09-screenwriting-skills` | `verify/9-screenwriting-skills.md` | 1784 |
| `verify-05-akshare` | `verify/5-akshare.md` | 1725 |
| `verify-07-novel-to-game` | `verify/7-novel-to-game.md` | 1991 |
| `verify-06-ccgs` | `verify/6-ccgs.md` | 2090 |
| `verify-14-serialization` | `verify/14-serialization.md` | 2530 |
| `verify-06-backtest-suite` | `verify/6-backtest-suite.md` | 2888 |
| `verify-02-ai-hedge-fund` | `verify/2-ai-hedge-fund.md` | 3339 |
| `verify-01-tradingagents` | `verify/1-TradingAgents.md` | 4359 |
| `card-writing` | `catalog/writing.md` | 7785 |
| `card-gameai` | `catalog/gameai.md` | 9349 |
| `card-finance` | `catalog/finance.md` | 10846 |

### AU-C——shortdrama 线（10）

| id | path | 字节 |
|---|---|---|
| `verify-17-volume2-ep2` | `verify/17-volume2-ep2.md` | 1318 |
| `verify-18-portrait-ep3` | `verify/18-portrait-ep3.md` | 1627 |
| `verify-08-wav2lip` | `verify/8-wav2lip.md` | 1736 |
| `verify-19-i2v-ep4` | `verify/19-i2v-ep4.md` | 1758 |
| `verify-16-episode1` | `verify/16-episode1.md` | 1904 |
| `verify-12-h2-huobao-text-pipeline` | `verify/12-h2-huobao-text-pipeline.md` | 1978 |
| `verify-13-end-to-end` | `verify/13-end-to-end.md` | 2490 |
| `verify-03-torch-maca` | `verify/3-torch-maca.md` | 3416 |
| `verify-04-gpt-sovits-cpu` | `verify/4-gpt-sovits-cpu.md` | 3792 |
| `card-shortdrama` | `catalog/shortdrama.md` | 8254 |

全表合计 11＋13＋10＝34，与 `units.tsv` 逐 id 对账一致（派发前已机算核对）。
