# TASKBOOK · build_landscape.py（agent-survey 机算件生成器）

> 派发：2026-12-09，主会话（glm-5.4）规划，工人（glm-5.3）写码。任务书原文即本文件。

## 0. 一句话

写一个**纯标准库、python3.8 与 3.12 都能跑**的脚本 `/usr-data/data2/aiplus/agent-survey/tools/build_landscape.py`：把本机五张仓清单、work4ai 知识单元扫描结果、agentic-books 知识单元，连接成四件机读产物 `REPOS.tsv`、`UNITS.tsv`、`STATS.md`、`LAYERS.md`（外加副产物 `W4AI-UNITS.tsv`），全部写到 `/usr-data/data2/aiplus/agent-survey/` 根下。

## 1. 硬约束

1. 只用标准库；系统 `python3` 是 3.8——不用 3.9+ 语法（类型标注别用 `list[str]`／`dict | None`，用 `typing`）。
2. data2 挂载 noexec：一律 `python3 /usr-data/data2/aiplus/agent-survey/tools/build_landscape.py` 调用。
3. **不联网、不 clone、不跑任何仓内脚本、不改任何输入文件、不改 `seed/` 下三个种子文件**（种子有问题在回执里报，不自己改）。只允许写：`tools/build_landscape.py` 与上述五个产物。
4. IO 纪律：对 `/usr-data/data2/repos/` 与 `/usr-data/data2/aiplus/{agent,harness}/repos/` **只做单路径判断**（`os.path.exists / islink / isdir / realpath`、`os.stat`），**禁止 os.walk / os.listdir 整个 repos 集群**；work4ai 扫描按下文 §4 的剪枝规则，单线程；整次运行应在 5 分钟内。
5. 幂等：同输入跑两遍，`REPOS.tsv`／`UNITS.tsv`／`W4AI-UNITS.tsv`／`LAYERS.md` 四件**逐字节相同**；`STATS.md` 只有「生成时刻」一行会变。
6. 每个阶段结束 print 一行进度（阶段名、耗时、条数）。不要用 `/tmp`；临时件如需要放 `tools/_tmp/`，收工前删。
7. **规格与现实不符时以现实为准**：本任务书写的列名、取值若与文件实际不符，按实际改脚本，并在回执里逐条写明「规格原话 → 实际 → 处置」。
8. 被限流打断后继续前，先看盘上已有哪些文件，不重写已落盘且完好的部分。

## 2. 输入（全部只读；启动时校验首行列名，不符即打印差异并退出码 2）

| 代号 | 路径 | 说明 |
|---|---|---|
| S1 | `/usr-data/data2/repos/agent-repos/SYNTHESIS/DATA/repos-scored.tsv` | 2554 行。列：`path slug org name stars tier topic last_commit n_files lang1 lang2 dw graph host`。`path` 相对 `/usr-data/data2/repos/agent-repos/`。`dw`∈{TRUE_100,NOT_INDEXED,NO_DATA,''}；`graph`∈{'',graph,partial,-} |
| S2 | `/usr-data/data2/repos/agent-repos/deepwiki-batch/a-tier-queue.tsv` | 264 行。列：`slug stars path graph files`；`graph`∈{DONE,DOING,TODO}；`path` 是本地仓绝对路径 |
| S3 | `/usr-data/data2/aiplus/agent/_ua-scope-20261207.tsv` | 201 行。列：`layer slug star lang py ts rsgo other_code md total graph partial shallow git path`；`graph`∈{YES,NO}；`shallow`∈{true,false,-}；`git`∈{git,nogit}；`path` 相对 `/usr-data/data2/aiplus/agent/`（多为软链） |
| S4 | `/usr-data/data2/aiplus/agent/INVENTORY.tsv` | 201 行。列：`layer slug star lang license pushed flag status note`；`status`∈{VERIFIED,RENAME_OK,MISSING,FALSE_HIT}；`note` 对 VERIFIED 是本地仓绝对路径 |
| S5 | `/usr-data/data2/aiplus/harness/INVENTORY.tsv` | 80 行。列：`layer slug star status note`；另 S5b `/usr-data/data2/aiplus/harness/_source/harness-list-20261113.tsv`（80 行：`layer org/name star lang license last_commit flag`）。克隆落点 `/usr-data/data2/aiplus/harness/repos/<org>/<name>` |
| K1 | `/usr-data/data2/aiplus/agentic-books/_kb/INDEX.tsv` | 41 行（带表头）。取 `id type title path`（`path` 相对 `/usr-data/data2/aiplus/agentic-books/`） |
| K2 | `/usr-data/data2/aiplus/agent-survey/seed/card-covers.tsv` | 38 行。`<agentic-books 单元 id>|<slug>`；以 `#` 开头是注释；`alias=<旧slug>|<新slug>` 是改名别名 |
| K3 | `/usr-data/data2/aiplus/agent-survey/seed/units-seed.tsv` | 95 行，`|` 分隔六列：`id|kind|title|path|topics|covers`；`#` 开头是注释。`path` 前缀 `w4ai:`=`/data/usershare/ai/work4ai/`、`aiplus:`=`/usr-data/data2/aiplus/`、`repos:`=`/usr-data/data2/repos/`、`skills:`=`~/.claude/skills/` |
| K4 | `/usr-data/data2/aiplus/agent-survey/seed/groups.txt` | 20 个 work4ai 扫描根（绝对路径） |
| K5 | `/data/usershare/ai/work4ai/讲透总索引-deepwiki检索表.md` | 主表行形如 `\| 分类 \| [讲透X](<相对 work4ai 的路径>/INDEX.md) \| slug \| 页数 \| 层 \|`，用来给「INDEX 首行没有 slug」的单元补 slug |
| K6 | `/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md` | 首表 13 行：`\| # \| 仓 \| 图谱(如 4646n/8293e/16L) \| …`；仓列是简称（openclaw／everything-claude-code／ECC／hermes-agent／opencode (sst)／opencode (anomalyco fork)／firecrawl／ponytail／AutoGPT／prompts.chat／claude-code／tensorflow／claw-code）。图谱数字只在能按仓目录名对上时取，对不上就跳过，不要猜 |

## 3. 归一与口径

- **slug 键**：`slug.lower()` 作连接键；展示用规范大小写（来源优先级 S3 → S5 → S2 → S1 → K2）。别名先归并（K2 的 alias：旧 slug 并入新 slug，旧名记进 `aliases` 列）。注意 `badlogic/pi-mono` 既在 cover 行又在 alias 行：归并到 `earendil-works/pi`。
- **stars**：依次取 S4 → S5b → S3 → S2 → S1 的第一个非空值；`stars_src` 记来源代号。`tier` 由 stars 现算：≥10000=A，≥1000=B，其余 C，无 stars 留空。
- **本地路径**：依次取 S3.path（拼到 `/usr-data/data2/aiplus/agent/` 下）→ S4.note（以 `/` 开头才用）→ S5.note（同）→ `/usr-data/data2/aiplus/harness/repos/<org>/<name>` → S2.path → `/usr-data/data2/repos/agent-repos/`+S1.path，第一个 `os.path.exists` 的。`local_path` 记这个原始路径；是软链则另取 realpath 判 `clone_kind`。
- **clone_kind**：路径不存在→`none`；是软链→`symlink`；无 `.git`→`nogit`；有 `.git/shallow`→`shallow`；否则 `full`。再与 S3 的 `shallow/git` 列交叉，不一致的在 STATS 列出。
- **范围 scope**：
  - `core`：slug 属于 S3 ∪ S5 ∪ K2 的 cover 行 ∪ S1.topic∈CORE_TOPICS ∪ 扫描单元路径以 AGENT_GROUP_PREFIXES 任一开头。
  - `adjacent`：其余里 S1.topic∈ADJ_TOPICS，或属 S2。
  - 都不是的 S1 行不进 `REPOS.tsv`。
  - `CORE_TOPICS = {agent-framework, coding-agent, research-agent, browser-computer-use, rag-memory, mcp-tools, prompt-skills, apps-chat}`；`ADJ_TOPICS = {awesome-learn, eval-safety, training-data, infra-platform}`。
  - `AGENT_GROUP_PREFIXES`（相对 work4ai 根）：`讲透宇宙/05-侦/讲透Agent/`、`讲透宇宙/05-侦/讲透Harness/`、`讲透宇宙/05-侦/讲透AAIF/`、`讲透宇宙/05-侦/讲透browser-use/`、`讲透宇宙/05-侦/讲透HKUDS/`、`讲透宇宙/05-侦/讲透openJiuwen-ai/`、`讲透宇宙/05-侦/讲透OpenDCAI/`、`讲透宇宙/05-侦/讲透Understand队列/`、`讲透宇宙/05-侦/讲透memory-fleet/`、`讲透宇宙/05-侦/讲透Resources-agent-mcp/`、`讲透宇宙/01-学/讲透Agent/讲透AgentEco/`、`讲透宇宙/01-学/讲透Agent/讲透AwesomeAgents/`、`讲透宇宙/01-学/讲透Agent/讲透awesome-agent-skills/`、`讲透宇宙/01-学/讲透Agent/讲透agent-projects/`、`讲透宇宙/01-学/讲透Agent/讲透agent/`、`讲透宇宙/01-学/讲透Agent/讲透agents-from-scratch/`、`讲透宇宙/01-学/讲透Agent/讲透ai-agent-handbook/`、`讲透宇宙/01-学/讲透Agent/讲透awesome-agents/`、`讲透宇宙/01-学/讲透Agent/讲透awesome-deepseek-agent/`、`讲透宇宙/01-学/讲透Agent/讲透awesome-opencode/`、`讲透宇宙/01-学/讲透Agent/讲透dify/`、`讲透宇宙/01-学/讲透Agent/讲透agentgateway/`、`讲透宇宙/01-学/讲透Agent/讲透agent-router/`、`讲透宇宙/01-学/讲透Agent/讲透agents.md/`。这两个集合与该前缀清单放脚本顶部配置区，便于改。
- **知识深度 depth**（取最高）：
  - `A` 深研：被 K2 cover 行覆盖（审计卡／模式卡／论文精读），或其扫描单元含 `CAPABILITY.md`（能力卡）。
  - `B` 图谱：`graph` 状态为 S2.DONE／S3.YES／S1.graph，或本地仓存在 `.understand-anything/knowledge-graph.json`。S2.DOING／S1.partial 也记 B，但在 `graph` 列原样写 `DOING`／`partial`。
  - `C` 知识层：S1.dw=TRUE_100，或扫描单元 DeepWiki 页数>0，或 repo-docs md 数>0。
  - `D` 其余（只有克隆、软链或清单行）。
  - `graph` 列按 S2 → S3 → S1 的顺序取第一个非空：DONE／DOING／TODO／YES／NO／graph／partial／-；都不写就空。

## 4. work4ai 知识单元扫描（产出 W4AI-UNITS.tsv）

- 对 K4 的每个根做单线程递归 `os.scandir`，根以下最大深度 8；跳过名为 `.git`、`node_modules`、`__pycache__`、`.understand-anything`、`raw`、`readmes` 的目录。
- **单元**＝直接包含 `deepwiki/`、或 `repo-docs/`、或 `CAPABILITY.md` 的目录。
- 遇到 `deepwiki` 目录：不再深入；页数＝其中 `*.md` 数去掉 `INDEX.md` 与 `_coverage-check.md`；读 `INDEX.md` 首行，匹配 `—\s*([A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+)` 取 slug（`slug_src=index`）。
- 遇到 `repo-docs` 目录：不再深入；md 数优先取 `_filelist.txt` 的行数，没有就只数顶层 `*.md`（`repodocs_approx=1`）。
- slug 取不到时：①查 K5 主表（单元目录＝INDEX 相对路径的目录名）；②读单元 `README.md` 前 80 行里第一个 `github.com/<org>/<repo>`（`slug_src=readme`）；③目录名含 `_` 的按 `org_name`／`org__name` → `org/name`（`slug_src=dirname`）；④仍取不到则 slug 留空、`slug_src=unresolved`。
- `W4AI-UNITS.tsv` 列（带表头，路径相对 `/data/usershare/ai/work4ai/`）：`unit_path group slug slug_src dw_pages repodocs_md repodocs_approx has_onboarding has_explain has_capability has_readme`。`group`＝路径前两段（如 `讲透宇宙/05-侦/讲透Agent`；顶层组取第一段）。
- 同一 slug 可能有多个单元（跨组重复、改名仓新旧 slug 并存）：`REPOS.tsv` 里 `w4ai_unit` 用 ` ; ` 连接全部，`dw_pages` 取最大值。

## 5. 产物

**`REPOS.tsv`**（带表头，制表符分隔，按 scope→depth→stars 降序排序：core 在前；同 scope 内 A→D；同深度 stars 降序；无 stars 排最后；再按 slug）：
`slug aliases tier stars stars_src layer12 topic18 hlayer7 scope sources local_path clone_kind dw dw_pages w4ai_unit extras graph kg_nodes kg_edges depth deep_units license lang pushed`

- `layer12`＝S3/S4 的 `layer`（如 `L1框架`）；`hlayer7`＝S5 的 `layer`；`topic18`＝S1.topic。
- `sources`＝来源代号用 `+` 连接：`agent201`（S3/S4）`harness80`（S5）`atier`（S2）`ars`（S1）`kbcard`（K2）`w4ai`（扫描单元落在 AGENT_GROUP_PREFIXES 下）`cap`（能力卡）。
- `extras`＝`onboard`／`explain`／`capability`／`readme`／`repodocs` 中命中的，`+` 连接。
- `kg_nodes`／`kg_edges`：优先用 K6 能力索引里对得上的数字；否则本地仓 `knowledge-graph.json` **文件 ≤6MB 才** `json.load` 取 `nodes`／`edges` 的长度（可能是 list，也可能是带 count 的对象，两种都处理）；超限或没有就留空，不报错。
- `deep_units`＝覆盖该仓的 agentic-books 单元 id，`+` 连接。`license`／`lang`／`pushed` 取 S4，缺则 S5b。

**`UNITS.tsv`**（带表头）：`id kind title path bytes files topics covers source`。K3 的 95 行原样进（`path` 保留前缀记法，`source=seed`）；K1 的 41 行追加（`path` 写成 `aiplus:agentic-books/<path>`，`source=agentic-books`，`topics`/`covers` 留空）。`bytes`／`files`：文件取大小；目录用 `os.walk(followlinks=False)` 累加普通文件（只走这些单元目录自身）。

**`STATS.md`**（中文小标题；所有数字现算）：
1. 头部：生成时刻、各输入行数、扫描单元总数、知识单元数。
2. 仓库总表：scope（core／adjacent）× depth（A／B／C／D）交叉表与合计；tier（A／B／C）× depth 交叉表。
3. 按层：12 层每层仓数与深度分布；harness 7 层每层仓数与深度分布；核心仓里不在 12 层与 harness 线的，按 topic18 分组计数。
4. 缺口清单：①stars≥10000 且 depth=D（降序，最多 50）；②stars≥10000 且 `graph` 不属于 DONE／YES／graph 的（最多 50）；③S2 的 DOING 行；④S1.dw=TRUE_100 但 W4AI-UNITS 里没有同 slug 单元的（计数＋最多 20 例）；⑤`slug_src=unresolved` 且单元在 AGENT_GROUP_PREFIXES 下的（计数＋最多 30 例）；⑥clone_kind 与 S3 的 shallow/git 交叉不一致的（最多 20 例）。
5. 知识单元：按 kind 计数、总字节、总文件数；K3 里 path 不存在的（应为 0）。

**`LAYERS.md`**（机算分层仓表，给人读）：12 层各一节，表头 `仓 | ★ | 深度 | 知识层(页) | 图谱 | 去哪读`，按 stars 降序最多 40 行，超出写「另有 N 仓见 REPOS.tsv」；`去哪读`＝`deep_units`（有则写）否则 w4ai_unit 的最后两段（有则写）否则「—」。其后 harness 7 层各一节（最多 15 行）；最后「核心仓（不在 12 层与 harness 线）」按 topic18 分节（每节最多 25 行）。

## 6. 命令行

`python3 build_landscape.py` 生成五件；`python3 build_landscape.py --selftest` 只跑自检。退出码：0 正常，2 输入校验失败，1 其他异常。

## 7. 自检（`--selftest` 必做，逐条打印 PASS/FAIL）

1. 幂等：连跑两遍，四件 md5 相同，STATS 只有生成时刻一行不同。
2. 行数守恒：S3 的 201 个 slug、S5 的 80 个、S2 的 264 个、K2 cover 的全部 slug 都在 REPOS.tsv（按别名归并后计）；`REPOS.tsv` 无重复 slug；`depth` 只取 A/B/C/D。
3. 抽查（硬编码这几条，值以盘上为准，跑出来不同就打印实际值并判 FAIL）：
   - `a2aproject/A2A`：`w4ai_unit` 含 `05-侦/讲透Agent/a2aproject_A2A`，`dw` = TRUE_100，`layer12` = L4MCP协议。
   - `openai/codex`、`deepseek-ai/deepseek-harness`、`humanfia/qda`、`earendil-works/pi`：depth = A，`deep_units` 非空。
   - `langchain-ai/langchain`：`layer12` = L1框架，stars = 149429。
   - `affaan-m/ECC`：depth = A，`extras` 含 capability，`hlayer7` 非空。
   - `FoundationAgents/MetaGPT`：`aliases` 含 `geekan/MetaGPT`。
4. K3 的 95 行全部进 `UNITS.tsv` 且 path 存在；K1 的 41 行全部进。

## 8. 回执（最后一条消息里写）

- 五件产物的路径、行数、字节；`--selftest` 原样输出。
- STATS 的关键数：core／adjacent 仓数、A/B/C/D 各多少、未解析 slug 数、TRUE_100 无单元数。
- §1 第 7 条的「规格 vs 实际」差异清单（没有就写「无」）。
- 你认为主会话验收时该重点看的地方（3 条以内）。
