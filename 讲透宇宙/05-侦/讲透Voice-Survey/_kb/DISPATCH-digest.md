# DISPATCH-digest · 讲透Voice-Survey 组逐单元 digest 派发任务书（2026-12-09）

> 规格全文见 `/usr-data/data2/aiplus/agentic-books/KB-PACKAGE-SPEC.md`（§4 模板＋8 条写作规矩是硬条款）。本文件＝公共部分＋单元表。派发提示只需指明「读本文件＋本轮做哪些单元」。

## 公共部分

**目标**：给分到的每个单元各写一份 digest，让别的 agent（以及人）不读原件就能判断「该不该读、读哪一段」。本组语料是「语音 agent／端侧语音栈」的知识包：总汇 README、智能体操作手册、学习路径、详版分册（知识 / 选型 / 仓库地图 / 引擎 / 坑 / 未决 / 概念卡）与两份台账。

**开工前必读**：
1. `/usr-data/data2/aiplus/agentic-books/KB-PACKAGE-SPEC.md` §4（模板＋8 条写作规矩）。
2. 本目录 `units.tsv`（全部单元的 id／类型／路径／标题——`related` 只能写这里面存在的 id）。
3. 范例（另一条线已验收，**只读**，照这个水准写）：`/usr-data/data2/aiplus/awesome-universe/_kb/digest/verify-04-gpt-sovits-cpu.md`（record 类）与 `/usr-data/data2/aiplus/awesome-universe/_kb/digest/card-rating.md`（doc 类）。
4. `ls -la _kb/digest/`：**盘上已有的、本轮名单里的 id 不要重写**（前任可能死前落了盘），只补缺的。

**做法**：每个源件先 `grep -n '^#' <path>` 取章节地图（本目录 `_kb/SECTIONS.tsv` 已有机算行区间，可直接用）→ 用 Read 工具按 offset／limit 分段读 → 按模板写 → **立即用 Write 落盘到 `_kb/digest/<id>.md`** → 用 Bash 追加一行进度到 `_kb/_progress/<组名>.txt`（`日期时间｜id｜字节｜行锚数`，时间用 `date` 现取）→ 下一个。**组内从字节最小的单元开始**（先出一个成品）。

**硬约束**（摘要；与规格冲突以规格为准）：
- **只读源件**：不联网；不运行 `detail/_tools/` 与 `detail/demos/` 下任何脚本（教学脚本的输出看 `detail/demos/expected/*.txt`）；不改源件；只写 `_kb/digest/<id>.md` 与 `_kb/_progress/<组名>.txt`。
- **行锚必须来自 `grep -n` 或 Read 工具的真实行号**（源件自己的行，1 起），每条结论要能在所引行区间里找到支撑；主会话会整行回源抽验。
- **本语料的行很长**（`README.md`、`detail/03-repos.md` 的表格行单行可达上千字符）：`sed -n 'Np'` 打印整行，别用 `cut -c` 截断；digest 里不要照抄整行表格，只引结论并挂行锚。
- **多分句的结论，每个分句各挂各的锚**：一条结论里用「；」分开几个分句时，不能只在句尾挂一组锚。写完每条结论，回头把它引的行逐条打印出来，确认每个分句都能在所引行里找到。
- 数字、引语照源件原文；源件没有的不写；拿不准写「源件未说明」，不编。
- 禁出现「待补」「TODO」「FIXME」字样（源件里有的也不转述进 digest）。
- **标识不外扩**：源件已按公开口径脱敏；digest 里不要出现内网地址、设备序列号、内部项目名与内部仓路径（源件若残留，写「见源件 L<行号>」即可，不抄）。
- front-matter：`unit`（＝id）、`title`、`type`（照 units.tsv）、`source`（＝units.tsv 的 path）、`level`（本语料：`survey-learning-path` 与 `detail-concepts` 写「入门」，`detail-knowledge` 写「进阶」，其余一律写「工程」）、`topics`（≥5 个，中文为主、含英文术语）、`related`（units.tsv 里存在的 id，可空）。
- digest 字节 800–6000 B（小源件写 800–1500 B 即可，不必凑长）；`去哪查` 一节按章节地图列全，每行 `L起-止 节名：一句话`，起点必须是标题行。
- 「何时来查」写具体的问句，例如「问『端点的等待窗和静音窗有什么区别』→ 先读本 digest，再读 L…–…」。
- 「局限与勘误」：写源件自带的边界说明／口径警告／勘误（详版各分册的「口径与局限」「已知残留」、README §8、坑分册的条目）；没有就写「源件未见验收 caveat」。
- 需要脚本用 `/home/lwz/miniforge3/bin/python`（系统 python3 是 3.8）；写文件用 Write 工具，别用 heredoc。
- 遇到 429／1302 限流：等 45–60 秒后原样重试当前这一步，不停工、不跳过单元；连续三次仍被限流再停下回报。
- 超过 30 分钟还没落第一份 → SendMessage 向主会话报一句进度。

**回执**（只报事实，数字用命令现数）：
1. 你写的每个 digest 的路径、字节数、行锚数（`grep -c` 现数）。
2. 每份你最有把握的 1 条结论＋它引用的源件行号区间（主会话抽验用）。
3. 源件里自身标注的未核实项／边界说明（「局限与勘误」一节的来源），各一句话。
4. 你认为规格或任务书里说不通的地方（没有写「无」）。

## 单元表（源件根＝`~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/`）

| id | type | path | 写法提示 |
|---|---|---|---|
| `detail-open` | doc | `detail/06-open.md` | 待裁决 / 等设备 / 三档续做；「66 仓补知识层」一条已标 ✅，读作历史 |
| `detail-pitfalls` | doc | `detail/05-pitfalls.md` | 38 条分六类；关键结论挑 8–10 条最常踩的，其余在「去哪查」给区间 |
| `detail-engine` | doc | `detail/04-engine.md` | 硬约束 / 架构 / 模型清单 / 四模块 / 门控 / 实测 / 棘轮 / 决策 / 手机对比 / 状态 |
| `survey-playbooks` | doc | `PLAYBOOKS.md` | PB-0…PB-8 每条给一行区间 + 一句话；命令只指路不照抄 |
| `detail-selection` | doc | `detail/02-selection.md` | 四场景表 / 配套 / 敏感性 / 落选 / 许可 Rule G / 缺口；数字带口径 |
| `survey-learning-path` | doc | `LEARNING-PATH.md` | level 写「入门」；§0 五题定位 + 阶段 0–7 + 附录 A 33 题 |
| `detail-readme` | doc | `detail/README.md` | 详版总览 + 与 voice-survey 对账表 |
| `survey-readme` | doc | `README.md` | agent 最常来查的一份：任务路由表 / §0 速览 / §3 证据表 / §4 仓表读法 / §6 坑 / §7 未决 |
| `detail-knowledge` | doc | `detail/01-knowledge.md` | level 写「进阶」；§1 端点与轮次是核心，§2 运行时事实次之 |
| `detail-repos` | doc | `detail/03-repos.md` | 表格型：只写总览计数（§0）+ 每层一段的结论 + 查表方法，不逐仓罗列 |
| `survey-ledger` | ledger | `PROGRESS.md` | 按节给区间：时间线 / 配方 / 抽验 / 新发现 / 分工公告；**最后做** |
| `detail-ledger` | ledger | `detail/PROGRESS.md` | 顶部节（战役 2 断点）优先；战役 1 各节给区间；**最后做** |

（`detail-concepts`＝`detail/CONCEPT-CARDS.md` 本轮不在名单里——源件还在写，主会话会另行通知。）
