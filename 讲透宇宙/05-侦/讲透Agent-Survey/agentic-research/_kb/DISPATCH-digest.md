# DISPATCH-digest · 逐单元 digest 派发任务书（8 组，2 槽滚动；2026-12-06）

> 规格全文见 `../KB-PACKAGE-SPEC.md`（§4 模板与写作规矩是硬条款）。本文件＝公共部分＋分组表。派发提示只需指明「读本文件＋你的组名」。

## 公共部分（每组都适用）

**目标**：给分到的每个单元各写一份 digest，让别的 agent 不读 20–250KB 的原件就能判断「该不该读、读哪一段」。

**开工前必读**：
1. `../KB-PACKAGE-SPEC.md` §4（模板＋8 条写作规矩）。
2. `units.tsv`（全部 41 个单元的 id／类型／路径／标题——`related` 只能写这里面存在的 id）。
3. 范例（主会话已验收，照这个水准写）：`digest/book-agentic-ai-for-dummies.md`。
4. `ls -la digest/`：**盘上已有的你组 id 不要重写**（前任可能死前落了盘），只补缺的。

**做法**：每个源件先 `grep -n '^#' <path>` 取章节地图 → 用 Read 工具的 offset／limit **分段读**（别想一次读完；最大 248KB／1054 行）→ 按模板写 → **立即用 Write 落盘到 `digest/<id>.md`** → 用 Bash 追加一行进度到 `_progress/<组名>.txt`（`日期时间｜id｜字节｜行锚数`，时间用 `date` 现取）→ 下一个。**组内从字节最小的单元开始**（先出一个成品）。

**硬约束**（摘要；与规格冲突以规格为准）：
- **只读源件**：不联网、不运行仓内任何脚本、不改源件；只写 `digest/<id>.md` 与 `_progress/<组名>.txt`。
- **行锚必须来自 `grep -n` 或 Read 工具的真实行号**（源件自己的行，1 起），每条结论要能在所引行区间里找到支撑；主会话会整行回源抽验。
- **多分句的结论，每个分句各挂各的锚**：一条结论里用「；」分开几个分句时，不能只在句尾挂一组锚——主会话全量复核 KB-B 时抓到 6 处「事实在源件里有、但所引行里没有」（数字或引语其实在别的行）。写完每条结论，回头把它引的行逐条打印出来，确认每个分句都能在所引行里找到。长行要看全（`sed -n 'Np'` 不截断），关键句常在行尾。
- 数字、引语照源件原文；源件没有的不写；拿不准写「源件未说明」，不编。
- 禁出现「待补」「TODO」「FIXME」字样（源件里转述到的也不写进 digest）。
- front-matter：`unit`（＝id）、`title`、`type`（照 units.tsv）、`source`（＝units.tsv 的 path）、`level`、`topics`（≥5 个，中文为主、含英文术语）、`related`（units.tsv 里存在的 id，可空）。
- `level` 口径：书按内容判（入门／进阶／前沿）；卡、审计、主文档、账本、实践记录写「工程」；论文写「前沿」。
- `去哪查` 一节按章节地图列全，每行 `L起-止 节名：一句话`。
- 需要脚本用 `~/miniforge3/bin/python`（系统 python3 是 3.8）；写文件用 Write 工具，别用 heredoc。
- 遇到 429／1302 限流：等 45–60 秒后原样重试当前这一步，不停工、不跳过单元；连续三次仍被限流再停下回报。
- 超过 30 分钟还没落第一份 → SendMessage 向主会话报一句进度。

**回执**（只报事实，数字用命令现数）：
1. 你写的每个 digest 的路径、字节数、行锚数（`grep -c` 现数）。
2. 每份你最有把握的 1 条结论＋它引用的源件行号区间（主会话抽验用）。
3. 源件里自身标注的未核实项／验收 caveat（「局限与勘误」一节的来源），各一句话。
4. 你认为规格或任务书里说不通的地方（没有写「无」）。

## 分组表（源件根＝`/usr-data/data2/aiplus/agentic-books/`；字节为 12-06 盘上实测）

### KB-A2（在途）——书 4

| id | path | 字节 |
|---|---|---|
| `book-agentic-ai-retail` | `books/agentic-ai-retail.md` | 72741 |
| `book-data-engineering-genai-aws` | `books/data-engineering-genai-aws.md` | 79484 |
| `book-mastering-langchain-langgraph` | `books/mastering-langchain-langgraph.md` | 84901 |
| `book-building-ai-systems-python` | `books/building-ai-systems-python.md` | 127295 |

### KB-B——书 5（含最大件 248KB）

| id | path | 字节 |
|---|---|---|
| `book-roadmap-agentic-ai-engineer-2026` | `books/roadmap-agentic-ai-engineer-2026.md` | 32078 |
| `book-agentic-coding-claude-code` | `books/agentic-coding-claude-code.md` | 54175 |
| `book-agentic-ai-theories-practices` | `books/agentic-ai-theories-practices.md` | 61147 |
| `book-building-agentic-ai-systems` | `books/building-agentic-ai-systems.md` | 95221 |
| `book-codex-cli-agentic-engineering` | `books/codex-cli-agentic-engineering.md` | 247651 |

### KB-C——书 5＋论文 1＋横向对比 1

| id | path | 字节 |
|---|---|---|
| `audit-cross-compare` | `audits/CROSS-COMPARE.md` | 20024 |
| `book-ai-security-engineering` | `books/ai-security-engineering.md` | 39593 |
| `book-new-sdlc-vibe-coding` | `books/new-sdlc-vibe-coding.md` | 39711 |
| `book-agentic-ai-data-architectures` | `books/agentic-ai-data-architectures.md` | 40989 |
| `book-enterprise-data-catalog` | `books/enterprise-data-catalog.md` | 54237 |
| `paper-mapping-networks-2602.19134` | `papers/mapping-networks-2602.19134-DEEPREAD.md` | 61803 |
| `book-agentic-mesh` | `books/agentic-mesh.md` | 63761 |

### KB-D——项目卡 4（P5 两册＋合并卡＋P6）

| id | path | 字节 |
|---|---|---|
| `card-p6-local-harness-lessons` | `projects/p6-local-harness-lessons.md` | 13141 |
| `card-p5-cross-topic-synthesis` | `projects/p5-cross-topic-synthesis.md` | 17806 |
| `card-p5a-substrate-topics` | `projects/p5a-substrate-topics-card.md` | 117248 |
| `card-p5b-agent-core-topics` | `projects/p5b-agent-core-topics-card.md` | 118499 |

### KB-E——项目卡 4（Liquid4All 两册＋MiniMind 两册）

| id | path | 字节 |
|---|---|---|
| `card-p8-minimind-deepdive` | `projects/p8-minimind-deepdive.md` | 54269 |
| `card-p10a-liquid-finetune-antidoom` | `projects/p10a-liquid-finetune-antidoom.md` | 73634 |
| `card-p9-minimind-panorama` | `projects/p9-minimind-panorama.md` | 85744 |
| `card-p10b-liquid-cookbook-leapsdk` | `projects/p10b-liquid-cookbook-leapsdk.md` | 96906 |

### KB-F——项目卡 6

| id | path | 字节 |
|---|---|---|
| `card-p1-claudecode-rea-harness` | `projects/p1-claudecode-rea-harness.md` | 34056 |
| `card-p3-understand-framework-compare` | `projects/p3-understand-framework-compare.md` | 43140 |
| `card-p4b-zju-gui-agent-rl` | `projects/p4b-zju-gui-agent-rl.md` | 48435 |
| `card-p7-closed-loop-search-agent` | `projects/p7-closed-loop-search-agent.md` | 50835 |
| `card-p2-ecosystem-pattern` | `projects/p2-ecosystem-pattern-card.md` | 72703 |
| `card-p4a-zju-agent-platforms` | `projects/p4a-zju-agent-platforms.md` | 75021 |

### KB-G——审计 4＋论文 1

| id | path | 字节 |
|---|---|---|
| `audit-pi-mono` | `audits/pi-mono-AUDIT.md` | 44716 |
| `audit-codex` | `audits/codex-AUDIT.md` | 58494 |
| `audit-deepseek-harness` | `audits/deepseek-harness-AUDIT.md` | 62972 |
| `audit-qda` | `audits/qda-AUDIT.md` | 70244 |
| `paper-qda-2611.23388` | `papers/qda-2611.23388-DEEPREAD.md` | 76270 |

提示：审计卡结构＝项目画像／优缺点 D1–D14／适合不适合场景／可行性／改进方案＋速查表＋未覆盖项清单＋主会话补注；速查表与「主会话补注」是 agent 最常来查的两段，`去哪查` 要给准行区间。

### KB-H——主文档 2＋账本 2＋实践记录 1

| id | path | 字节 |
|---|---|---|
| `doc-agent-design` | `AGENT-DESIGN.md` | 3208 |
| `ledger-feedback-promote` | `FEEDBACK-PROMOTE.md` | 14492 |
| `ledger-feedback` | `FEEDBACK.md` | 41790 |
| `doc-agent-methodology` | `AGENT-METHODOLOGY.md` | 82464 |
| `record-practice-record` | `PRACTICE-RECORD.md` | 114277 |

提示：
- `doc-agent-methodology` 的 L2 提炼已是 skill `~/.claude/skills/agent-methodology/`——digest 的「何时来查」要写明：**选型／设计先加载那个 skill，只有要证据索引、世界观原文、CHANGELOG 才读本文件**。
- `ledger-feedback` 没有 H2（文头 8 行＋数据行从第 9 行起的一张表）：`去哪查` 按行段写（文头口径／已升格行／待证行各自的大致行段，用 `grep -n` 现数），别硬套章节。
- `record-practice-record` 是战役的过程记录：digest 重点写「这场战役是怎么跑的」（阶段、验收方法、可复用的做法），给人/agent 复用流程用。
