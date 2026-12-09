# DISPATCH-digest · model-ops 知识库逐单元 digest 派发任务书（5 组；2026-12-09）

> 规格全文见 `/usr-data/data2/aiplus/agentic-books/KB-PACKAGE-SPEC.md`（§4 模板＋8 条写作规矩是硬条款）。本文件＝公共部分＋分组表。派发提示只指明「读本文件＋你的组名」。
> **适用范围（2026-12-09 收官后补注）**：下方分组表是 2026-12-09 首轮 25 单元这一轮的（KB-A…KB-E），**下次给新单元打包时分组表要重写**；公共部分可沿用。三条已踩过的坑：①新单元先写进 `units.tsv` 再派工（否则工人跑不了 `kb_tool.py check`）；②族卡等源件若会被主会话追加内容，只追加、不改旧行；③验收不能只看闸——用 `tools/kb_digest_dump.py --id <id>` 把每条结论所引的行整行打出来对读（闸查不出「锚指到别的行」与数字抄错）。经验卡的派发任务书另见 `../TASKBOOK-EXPERIENCE.md`。
> 语料根＝`/usr-data/data2/aiplus/model-ops/`（下文相对路径都相对它；`units.tsv` 里的路径才是准的，本文表格只作速览）。

## 公共部分（每组都适用）

**目标**：给分到的每个单元各写一份 digest（`_kb/digest/<id>.md`），让别的 agent（以及人）不读原件就能判断「该不该读、读哪一段」。这批语料是「模型操作」研究线的档案：六族深研卡（改造／压缩／Mapping 族／理解／安全合规／自动化管理／部署获取）、许可审计、形式勘误账、11 个核心仓的 understand 图谱单元（ONBOARDING 八节）、以及 understand 流水线的流程件。

**开工前必读**：
1. `/usr-data/data2/aiplus/agentic-books/KB-PACKAGE-SPEC.md` §4（模板＋8 条写作规矩）。
2. 本目录 `units.tsv`（全部 25 个单元的 id／类型／路径／标题——`related` 只能写这里面存在的 id）。
3. 范例（另一条线已验收，**只读**，照这个水准与版式写）：
   - 族卡 → `/usr-data/data2/aiplus/agentic-books/_kb/digest/card-p1-claudecode-rea-harness.md`
   - 图谱单元 → `/usr-data/data2/aiplus/agentic-books/_kb/digest/audit-codex.md`
   - 文档 → `/usr-data/data2/aiplus/agentic-books/_kb/digest/doc-agent-design.md`
   - 勘误账 → `/usr-data/data2/aiplus/agentic-books/_kb/digest/ledger-feedback.md`
4. `ls -la _kb/digest/`：**盘上已有的你组 id 不要重写**（前任可能死前落了盘），只补缺的。

**做法**：每个源件先 `grep -n '^#' <path>` 取章节地图（本目录 `_kb/SECTIONS.tsv` 已有机算行区间，`grep -P '^<id>\t' _kb/SECTIONS.tsv` 直接用）→ 用 Read 工具按 offset／limit 分段读 → 按模板写 → **立即用 Write 落盘到 `_kb/digest/<id>.md`** → 用 Bash 追加一行进度到 `_kb/_progress/<组名>.txt`（`日期时间｜id｜字节｜行锚数`，时间用 `date` 现取）→ 下一个。**组内按表格顺序做**。

**硬约束**（摘要；与规格冲突以规格为准）：
- **只读源件**：不联网；不运行仓内任何脚本；不改源件；只写 `_kb/digest/<id>.md` 与 `_kb/_progress/<组名>.txt`。
- **行锚必须来自 `grep -n` 或 Read 工具的真实行号**（源件自己的行，1 起），每条结论要能在所引行区间里找到支撑；主会话会整行回源抽验。
- **本语料的行很长**（族卡单行最长约 3KB）：`sed -n 'Np' <path>` 打印整行，别用 `cut -c` 截断；关键句常在行尾。
- **多分句的结论，每个分句各挂各的锚**：一条结论里用「；」分开几个分句时，不能只在句尾挂一组锚。写完每条结论，回头把它引的行逐条打印出来，确认每个分句都能在所引行里找到。
- 数字、引语照源件原文；源件没有的不写；拿不准写「源件未说明」，不编。源件里的可信度标注（✅ 一手核实／⚠️ 二手待核／⚡ 推断）照抄，**不升级**。
- 禁出现「待补」「TODO」「FIXME」字样（源件里有的也不转述进 digest）。
- **内网地址、账号、凭据不入 digest**：源件里若有内网 IP 或主机名，写「见源件 L<行号>」。
- front-matter：`unit`（＝id）、`title`、`type`（照 units.tsv）、`source`（＝units.tsv 的 path，逐字符照抄）、`level`（族卡按内容写「入门／进阶／前沿」，许可审计／勘误账／图谱单元／流程件一律写「工程」）、`topics`（≥5 个，中文为主、含英文术语）、`related`（units.tsv 里存在的 id，可空）。
- digest 字节 800–6000 B；`去哪查` 一节按章节地图列（**H2 全列；H3 只列关键的**——全景表／选型速查／勘误／验收记录一类，别把字节撑爆），每行 `L起-止 节名：一句话`，起点必须是源件标题行。
- 「何时来查」写具体的问句，例如「问『我要做 X，选哪个仓』→ 先读本 digest，再读 L…–…」。
- 「局限与勘误」：写源件自带的边界说明／勘误／验收记录；没有就写「源件未见验收 caveat」。
- 需要脚本用 `/home/lwz/miniforge3/bin/python`（系统 python3 是 3.8）；写文件用 Write 工具，别用 heredoc。
- 遇到 429／1302 限流：等 45–60 秒后原样重试当前这一步，不停工、不跳过单元；连续三次仍被限流再停下回报。
- 超过 30 分钟还没落第一份 → SendMessage 向主会话报一句进度。
- **13:45 是硬停线**（14:00–18:00 禁跑窗，工具会被拦）：到点没写完就停手，回报「已落盘清单＋未做的 id」，不要抢工。

**回执**（只报事实，数字用命令现数）：
1. 你写的每个 digest 的路径、字节数、行锚数（`grep -c` 现数）。
2. 每份你最有把握的 1 条结论＋它引用的源件行号区间（主会话抽验用）。
3. 源件里自身标注的未核实项／边界说明（「局限与勘误」一节的来源），各一句话。
4. 你认为规格或任务书里说不通的地方（没有写「无」）。

## 本语料的读法（按单元类型）

**族卡（`card-01a`…`card-06`，43–84KB）**：结构统一——头部 3–5 行是核实日期／素材／**审收记录**（局限与勘误的来源之一）→ `## 0. 结论速览`（≤5 条）→ `## 1. 问题地图` → `## 2.` 起每个子家族一节（选型表＋逐仓要点）→ 「与原清单的勘误」→ 「开放问题与趋势」→ 「引用清单」→ 「📌 下一步」。digest 的「关键结论」以 §0 的几条为主、各挂锚；「去哪查」每个子家族一节一行；引用清单只写一行（条数与核实口径）；勘误节与审收记录的要点进「局限与勘误」。**注意**：主会话可能在你工作期间往族卡**末尾追加**一节〔图谱补核〕（只追加、不改旧行）——写每份 digest 前重新 `grep -n '^#' <卡>` 取最新章节地图；若末节已出现就把它列进「去哪查」，没出现也不用等。

**图谱单元（`unit-*`）**：源件＝该仓的 `onboarding/ONBOARDING.md`，固定八节（1 这是什么项目／2 五分钟架构／3 目录地图／4 核心子系统深读／5 新人第一周路线／6 构建与测试／7 设计哲学与坑／8 深入索引）。「关键结论」取 §2 架构与 §7 坑里的事实（带行锚）；「去哪查」八节全列。次源＝同单元目录下的 `README.md`（上一级目录），里面有「覆盖缺口／勘误／验收口径」——只转述进「局限与勘误」，**不挂行锚**（行锚只能指 ONBOARDING 自己的行），并写明「见单元 README」。`explain/` 的篇目清单与图谱文件位置（`.understand-anything/knowledge-graph.json`，在本地克隆里）写进「去哪查」末尾，同样不挂行锚。

**许可审计／勘误账／流程件**：照模板；勘误账按「勘误编号／类别」给准行区间；流程件写清「复用这条流水线时按什么顺序读」。

## 分组表（25 个单元；字节为 2026-12-09 盘上实测；`REL`＝`../../../..~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps`）

### KB-A——族卡 01a／01b／02／03（4）

| id | path | 字节 |
|---|---|---|
| `card-01a-peft-align-edit-unlearn` | `research/01a-peft-align-edit-unlearn.md` | 54857 |
| `card-01b-compress-merge-context` | `research/01b-compress-merge-context.md` | 69283 |
| `card-02-mapping-family` | `research/02-mapping-family.md` | 71971 |
| `card-03-understanding` | `research/03-understanding.md` | 62483 |

### KB-B——族卡 04／05／06＋许可审计（4）

| id | path | 字节 |
|---|---|---|
| `card-04-safety-compliance` | `research/04-safety-compliance.md` | 66310 |
| `card-05-automation-management` | `research/05-automation-management.md` | 83610 |
| `card-06-deploy-acquire` | `research/06-deploy-acquire.md` | 81732 |
| `audit-license` | `research/LICENSE-AUDIT.md` | 11554 |

提示：`audit-license` 是 agent 最常来查的一份——要写清「宽松／非宽松／附条件／无许可文件」各怎么读、合规红线的仓有哪几个（以源件为准）。

### KB-C——图谱单元 6（改造／压缩／Mapping 族对应的仓）

| id | path | 字节 |
|---|---|---|
| `unit-vec2vec` | `REL/rjha18_vec2vec/onboarding/ONBOARDING.md` | 21505 |
| `unit-git-re-basin` | `REL/samuela_git-re-basin/onboarding/ONBOARDING.md` | 18138 |
| `unit-sn-net` | `REL/ziplab_sn-net/onboarding/ONBOARDING.md` | 19684 |
| `unit-openrlhf` | `REL/OpenRLHF_OpenRLHF/onboarding/ONBOARDING.md` | 18859 |
| `unit-mergekit` | `REL/arcee-ai_mergekit/onboarding/ONBOARDING.md` | 14323 |
| `unit-bitsandbytes` | `REL/bitsandbytes-foundation_bitsandbytes/onboarding/ONBOARDING.md` | 35726 |

### KB-D——图谱单元 5＋总纲（6）

| id | path | 字节 |
|---|---|---|
| `unit-guardrails` | `REL/guardrails-ai_guardrails/onboarding/ONBOARDING.md` | 25209 |
| `unit-open-unlearning` | `REL/locuslab_open-unlearning/onboarding/ONBOARDING.md` | 18412 |
| `unit-interpret` | `REL/interpretml_interpret/onboarding/ONBOARDING.md` | 19902 |
| `unit-huggingface-hub` | `REL/huggingface_huggingface_hub/onboarding/ONBOARDING.md` | 23226 |
| `unit-art` | `REL/trusted-ai_adversarial-robustness-toolbox/onboarding/ONBOARDING.md` | 26172 |
| `doc-00-overview` | `research/00-overview.md` | 43438 |

提示：`doc-00-overview` 放最后做——主会话会在 12:00 前给它末尾追加 §9「D 阶段增量」；写它之前先确认 §9 已在（`grep -n '^## 9' research/00-overview.md`），不在就先回报、不要自己写内容。

### KB-E——勘误账＋流程件（5）

| id | path | 字节 |
|---|---|---|
| `ledger-errata-formal` | `ERRATA-FORMAL.md` | 32952 |
| `doc-proposal-d-queue` | `PROPOSAL-D-understand-queue.md` | 11483 |
| `doc-taskbook-gate-addendum` | `TASKBOOK-D-GATE-ADDENDUM.md` | 14888 |
| `doc-notes-art-merge` | `NOTES-D-art-merge-20261202.md` | 7685 |
| `doc-notes-hf-merge` | `NOTES-D-hf-merge-20261130.md` | 5960 |

全表合计 4＋4＋6＋6＋5＝25，与 `units.tsv` 逐 id 对账一致（派发前已机算核对）。
