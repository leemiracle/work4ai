# agent-survey 线 PROGRESS（agent 知识与仓库系统性汇总 · 2026-12-09 开线）

> 用户令（2026-12-09 10:0x）：「把调研过的 agent 相关的知识和仓库系统性的汇总；补充、优化、改善。用于智能体以及个人能力提升；最后迁移到 work4ai。」
> 档位（按 [[report-scale-before-long-campaigns]] 先报后做）：**最省档先走通全链**（机读仓表＋知识单元表＋人类手册＋路由 skill＋work4ai 镜像）→ 报一次 → 精简档（主题分册＋盲测＋`_kb` 入索引）→ 全量档另议。
> 断点先读本节，再读文末「下一步」。

## 状态速览（2026-12-10 18:40 续·最省档＋精简档＋全量档 A/D 块完成＋B/C 块最省档完成＋口径冲突全部裁决＋skill 十一轮定稿）

| 环节 | 状态 | 落点 |
|---|---|---|
| 盘点（只读索引表，未扫大仓） | ✅ | 见「盘点结论」 |
| 规模账报用户 | ✅ | 会话正文（三档，最省档先走） |
| 种子三件 | ✅ | `seed/units-seed.tsv` 98 行 · `card-covers.tsv` 43 数据行（34 封面＋9 别名）· `groups.txt` 20 根 |
| 机算五件 `tools/build_landscape.py` | ✅ | `REPOS.tsv` 2,006 行×25 列 · `UNITS.tsv` 139 单元 · `W4AI-UNITS.tsv` 12,844 单元 · `STATS.md` · `LAYERS.md`；`--selftest` **27 PASS／0 FAIL**（主会话复跑） |
| 人类手册 | ✅ | `Agent知识总汇手册.md`（11 节，数字全部回填、0 占位） |
| 路由 skill | ✅ | `~/.claude/skills/agent-atlas/SKILL.md`；盲测三轮见 `tools/BLINDTEST.md`（21→16→5 次调用，正确率 100%） |
| 既有 skill 交叉链接 | ✅ | `agentic-research-kb`（路由行＋清单 162→201）· `agent-development`（失效路径表＋「先查本机已有知识」节）· `aiplus/SKILL-MAP.md` |
| work4ai 镜像＋索引链 | ✅ | `讲透宇宙/05-侦/讲透Agent-Survey/`（survey 16＋agentic-research 184＋ecosystem 13 文件，7.2MB）；六处索引已登 |
| 附带修复 | ✅ | agentic-books `_kb` 41/41 digest（`kb_tool.py check` PASS）· browser-use 组 README 图谱合计数勘误 |
| **精简档：15 个主题分册** | ✅ | `topics/T01–T15`（156,762 字节、568 锚，五节结构）＋`topics/README.md` 索引；机检 `--check-topics` PASS；两个独立审查员逐锚抽 253 条（支撑 208／部分 38／不支撑 3／证据不足 4），23 条 P0／P1＋43 条 P2 全部处置 |
| 精简档：仓表三轮返修 | ✅ | 单仓成组前缀 bug、`core-extra` 种子（MCP 规范本体＋agent-RL 框架 9 仓）、按仓名候选根的属主校验（消除 17 个张冠李戴的假图谱）、p4b 文档档 10 仓入表 |
| 精简档：skill 定稿 | ✅ | 五轮盲测（21→16→5→10→4 次调用），答案正确率 100%；`tools/BLINDTEST.md` |
| **全量档 A 块：47 篇仓一页** | ✅ | `repo-pages/<owner>__<repo>.md`（286,713 字节、1,086 锚）＋`repo-pages/README.md`「按主题选页」；机检 `--check-repo-pages` PASS；三个独立审查员逐锚抽 657 条（P0 1／P1 14／P2 80 全处置） |
| 仓一页口径冲突回源码裁决 | ✅ | 8 处（审查挂起 7＋页面自挂 1）**全部定论**；全文在 `repo-pages/README.md`「哪些页材料薄」，磁带数的三份名单在 `tools/evidence/opencode-cassettes-20261210.json` |
| 全量档 D 块：kglab 对照表 | ✅ | `KGLAB.tsv`（核心 A/B 档 157 仓：命中 129／未命中 28）；28 个未命中全是只有卡片覆盖的研究仓 |
| 全量档：skill 再定稿 | ✅ | 加「仓一页」「kglab 对照表」两个入口；第六轮 3/3、第七轮 1/1，共七轮盲测 |
| skill 第三次定稿（12-10 06:41–06:55） | ✅ | 采纳第七轮两条建议＋第八轮暴露的两处真缺陷（`kglab_repo` 不列概念、`kg_path` 没给文件名）＋找全 slug 的查询；第八轮 3/3、第九轮 2/2、第十轮 1/1、第十一轮 1/1（验 `SELECT-EVIDENCE.md` 的指向），**共十一轮盲测**；留档七条非阻塞建议在 `tools/BLINDTEST.md` |
| 全量档 B 块（最省档，12-10 18:13–18:21） | ✅ | `repo-pages/graph-only.md`：核心 B 档里没有 onboarding／explain 的 46 个仓，筛掉 8 个非 agent 仓后入表 38（是什么／图谱规模／去哪读）；点名 14 个值得升档写整页的与 4 个 A 块清单漏掉的；升档待裁决 |
| 全量档 C 块（最省档，12-10 18:24–18:30） | ✅ | `SELECT-EVIDENCE.md`：11 个对象的 D1–D14 逐维源件行号＋20 个只有仓一页的对象的「关键机制」条目维度归类（168 条次，标题经脚本断言存在）；升档待裁决 |
| 数据漂移回填（12-10 18:31–18:36） | ✅ | 别的线 12:14 给 `lm-evaluation-harness` 补上图谱（C→B）：现行表述 8 处回填、T12 仓表行改准，三项机检 PASS |

**终值（`STATS.md` 12-10 18:31 现算；较 02:01 漂移一处＝别的线 12:14 给 `EleutherAI/lm-evaluation-harness` 补上图谱，C→B）**：仓 2,029＝核心 1,203（A 52／B 106／C 928／D 117）＋相邻 826（B 101／C 365／D 360）；深度 A 52／B 207／C 1,293／D 477；star≥1 万 422 仓里深研 16、图谱 122、仅知识层 284、仅克隆 0、无图谱 289；知识单元 **201**；`graph=kg` 99 行。

## 盘点结论（2026-12-09 10:0x，均为盘上实读）

本机「agent 相关」知识与仓库分五代、散在多处，此前没有统一入口：

| 代 | 资产 | 位置 | 规模 |
|---|---|---|---|
| G1 2026-08 讲透系 | 讲透Agent（00–05／设计总纲／实战 Checklist／五部全景综合／实战案例×4／实践阶梯）＋四部曲 Prompt→Context→Loop→Harness→Graph＋讲透 Skills／RAG／ClaudeCode-REA 14 册＋三镜全景（AI／LLM／Harness） | `work4ai/讲透宇宙/01-学/讲透Agent/`（64 项）及同层各讲透目录 | 约 90 份文档，实验 E1–E8 均本机跑通 |
| G2 2026-09~10 | agent-kb（anthropics／allenai／huggingface 782 仓知识库） | `work4ai/agent-kb/` | 295 仓 DeepWiki 8,115 页＋repo-docs 782 仓 |
| G3 2026-10~11-13 | agent-repos 2549 仓（SYNTHESIS 18 主题）／AgentEco 114／AAIF 7／browser-use 60／HKUDS 21／11-13 线：`05-侦/讲透Agent` 179 单元＋`aiplus/agent` 201 仓×12 层＋`aiplus/harness` 80 仓×7 层 | `repos/agent-repos/`、`aiplus/{agent,harness}/`、`05-侦/*` | 核心约 900 仓（相邻约 300） |
| G4 2026-11-20~12-07 | understand 图谱队列（a-tier 264：DONE 119／DOING 6／TODO 139）＋能力索引 13 仓（CAPABILITY-INDEX 跨仓模式 20 条） | `05-侦/讲透Understand队列/` 等 | 图谱仓 150+ |
| G5 2026-11-25~12-07 | agentic-books：15 书详解＋14 项目卡＋4 审计＋横向对比＋2 论文精读＋AGENT-METHODOLOGY v1.6（D1–D14／反模式 46 条）＋回流账本＋`_kb` 41 digest＋skill `agent-methodology`／`agent-project-audit`／`agentic-research-kb` | `aiplus/agentic-books/`、`~/.claude/skills/` | 41 单元，源件约 2.9 MB |

**缺口（本线要补的）**：①没有跨代统一入口（五个入口各自为政，`讲透Agent` 在 01-学与 05-侦各一个）；②仓库没有统一机读表（SYNTHESIS 只覆盖 agent-repos；201／80／a-tier 三张表互不打通）；③「某仓研究到哪了」没有统一深度口径；④agentic-books 的知识包不在 work4ai；⑤`agent-development`（旧学习轨 skill）与 `agent-methodology`／`agentic-research-kb` 触发词重叠、本体只有一段协作指针。

## 约束

- 14:00–18:00 禁跑窗（今日无豁免）：最省档目标 13:45 前收官。
- 舰队并发：10:10 实测另有 2 个无头 worker 在跑（他会话），本线派工须等空槽（全舰队子代理 ≤2）。
- work4ai 是公开镜像：合入内容脱敏（绝对路径、内网地址）；**commit／push 须用户点名**。

## 时间线

- 10:00–10:10 盘点（读 INDEX／检索表／SYNTHESIS／CAPABILITY-INDEX／KB-PACKAGE-SPEC／voice 两包，未扫仓）。
- 10:10 建线建目录；10:15 规模账报用户（三档，最省档先走）。
- 10:10–10:22 读 AGENT-METHODOLOGY v1.6 全文（515 行）＋P5／P6 digest＋SYNTHESIS 代表仓与盲区＋research-direction 索引。
- 10:22 种子三件落盘并校验：`seed/units-seed.tsv` 95 行（6 列、id 无重、路径 0 缺）· `seed/card-covers.tsv` 38 行 · `seed/groups.txt` 20 根。**坑**：Write 落盘后 ` | ` 两侧空格被吃掉，分隔符实为裸 `|`（od 查实）——种子格式按裸竖线定，验证脚本同步。
- 10:23 任务书 `tools/TASKBOOK-build.md` 落盘（输入列名与取值域全部盘上实测后写入）。
- 10:25–10:33 手册 `Agent知识总汇手册.md` 初稿（数字留 `«待回填»` 18 处）；入口 `README.md` 初稿；盲测题库 `tools/BLINDTEST.md`＋`_blindtest-key.md`。
- 10:10–10:33 **舰队 2 槽一直被他会话无头 worker 占着**（全舰队子代理 ≤2），fixer 与盲测基线都排队未派。
- 盘点中发现的既有缺陷（待修）：skill `agent-development` 的「本地资源」五条路径全部失效（`/data/usershare/ai/langchain-ai/` 等已迁到 `/usr-data/data2/repos/agent-repos/repo/…`）；skill `agentic-research-kb` 写「agent 线 162 仓」实为 201。
- 11:16 **派 fixer（glm-5.3）写 `build_landscape.py`**。占槽的 2 个无头 worker 是 papers 战役常驻（父进程 `_campaign`），不会自己空出；按 11-23 以来实际口径（papers 常驻 2＋单线 ≤2，合计不超 429 防线 4）本线只派 1 个写码工人。11:17 另派盲测基线（general-purpose，继承会话模型，cwd＝kylin，7 题＋1 题查 `agent-development` 路径）→ 本线合计 2、舰队合计 4。
- 11:40 fixer 交活（23 分钟）：五件产物 `REPOS.tsv` 2007 行／`UNITS.tsv` 137／`W4AI-UNITS.tsv` 12845／`STATS.md` 215／`LAYERS.md` 801；回执自检 20/20。**主会话验收**：11:42 复跑 `--selftest` 20/20 PASS；抽验 8 行（codex／langchain／firecrawl／WeKnora／MetaGPT／qda／HugAgentOS／mem0）连接语义符合预期；读 STATS 全文。
- 11:44 验收发现四处 → SendMessage 返修：①`graph` 列只读三张表，盘上实有图谱的仓显示 TODO/NO（langchain 4015n 队列写 TODO；firecrawl S3 写 NO）→ 以 kg 文件为准写 `kg`；②被卡片覆盖但五张表无路径的仓 `local_path` 空（qda／ZJU-REAL／Liquid4All／minimind）→ 加 EXTRA_ROOTS；③HKUDS／OpenDCAI 的 repo-docs 单元 slug 未解析 → 组名映射；④lint（`rc` possibly unbound 等）。主会话同步改种子：`seed/card-covers.tsv` 追加 5 行改名别名（缺口①的 5 行全是改名旧 slug）；`seed/units-seed.tsv` 追加 3 个单元（论文精读五篇／Agent 知识枢纽／agentbook 实验报告，均在 `agent-repos/repo/agent/awesome-agents/` 下）→ 98 行。
- 11:42 work4ai 新组目录 `讲透宇宙/05-侦/讲透Agent-Survey/` 建立并镜像 `agentic-research/`（agentic-books 核心件 182 文件；排除 text/ 书全文、drafts、_archive、PROGRESS、PDF）与 `ecosystem/`（SYNTHESIS 13 文件）。敏感扫描：内网地址 0、密钥 0（唯一命中「10.1.1」是书卡节号）。
- **新发现的既有缺口**：`kb_tool.py check` 对 agentic-books `_kb` 在源与镜像均 **FAIL=2**——`doc-agent-methodology`、`record-practice-record` 两份 digest 从未写（盘上 39/41；台账 `_ACCEPT.md` 停在「余 KB-H」）→ 待空槽派工人按 `_kb/DISPATCH-digest.md` 补写。
- 11:46 修 skill `agent-development`「本地资源」表：五条失效路径按 `ls` 实测改到 data2 新址（awesome-agent-papers 现只有清单与 repo-docs，PDF 不在该目录）。
- 11:51 work4ai 组 README 初稿（`«…»` 占位待回填）。
- 11:52–11:54 **盲测基线回：7/7 找到（21 次／9 分 12 秒）——基线没有失败**。原因＝手册已在盘上，受测者目录浏览就发现了 `agent-survey/` 与 `agentic-books/`。口径修正为「发现通道＋调用数」（同语音线 `voice-stack` 先例）。基线附带坐实 `agent-development` 三条路径失效。
- 11:55 写 skill `agent-atlas`（直达表一：深研资产；直达表二：按意图路由）；交叉链接三处：`agentic-research-kb`（新增「查某仓研究到哪一步」路由行、清单 162→201、相邻 skill）、`agent-development`（新增「先查本机已有知识」节）、`aiplus/SKILL-MAP.md` F 节。
- 11:57 派 GREEN 盲测（7 题＋1 题交叉链接）。12:00 fixer 二轮交活 24/24（A 42／B 217／C 1,271／D 476；缺口① 归零），主会话复跑 24/24、抽验 kg 行。
- 12:00–12:03 回填手册与 README 数字；SendMessage 第三轮（`Awesome/MLLMs_Reasoning` 错 org → GROUP_ORG 优先）。12:11 三轮回 25/25。
- 12:04 **GREEN 回：8/8，16 次／约 6 分 53 秒**；受测者报三处「仓表与盘上不符」→ 主会话核实两真一假（workflow-use／macOS-use 未标图谱＝真；WeKnora 图谱不在 `local_path`＝真；openclaw 能力卡不在 `w4ai_unit`＝假，在末项）。
- 12:04 派 digest 工人补 agentic-books `_kb` 的 KB-H 两份（盘上 39/41，check FAIL=2）。12:09 镜像 `survey/`、work4ai 组 README 填数。
- 12:11 SendMessage 第四轮前的第三轮返修回（补 `repos/browser-use/`、`aaif-projects/repos/` 两根＋新增 `kg_path` 列，24→25 列）：**B 219／C 1,269**，selftest 27/27，主会话复跑 27/27。手册／README／组 README 的 B、C 两数同步改。
- 12:12–12:16 索引链前半：`05-侦/README.md`（标题段、表头计数、表行、使用说明）与 `讲透宇宙/README.md`（计数段、五层导览行、跨层专题速查）与 `知识地图 §六`（计数段、表行）。**期间语音会话并发改同三件**（Voice-Landscape 入层，05-侦 计数 62、总数 373），两边改动并存无覆盖。
- 12:13 派 skill 改后复测（三题）。12:16 digest 工人交活（5,999／5,997 字节）。
- 12:17–12:20 验收 digest：`kb_tool.py check` 首跑 **FAIL＝`L0 < 1`**（digest 里「L0 素材层」层号被当行锚）→ 主会话就地改写三处层号表述 → `sections`／`index`／`check` 重跑 **PASS FAIL=0 WARN=1**；抽验 28/28＋6/6；`_ACCEPT.md` 记账；agentic-books `PROGRESS.md` 顶部记一节。
- 12:18 **复测回：3/3，5 次**。`kg_path` 对 WeKnora 只解决一半（空值没说在哪）→ SendMessage 第四轮补 `/usr-data/data1/<name>` 候选根，WeKnora `kg_path` 已填（27/27，四数不变）；skill 取值清单补 `graph`、`dw_pages` 口径。
- 12:19–12:22 索引链后半：检索表「群组型单元速查」行、顶层 README 增量登记、`aiplus/README.md` 行；`讲透宇宙/README.md` 的 05-侦 行数改准（91）。镜像三段终同步＋**镜像内双验收**（`kb_tool.py check` PASS、`build_landscape.py --selftest` 27 PASS）；组 README 相对链接 13 条全通；敏感扫描 3 处命中全是「10.1.1」节号误报、密钥 0；清掉镜像里残留的工人临时件。
- 12:23–12:25 `tools/BLINDTEST.md` 记三轮；本台账收口。
- 12:26 索引对账：`05-侦/README.md` 表行 63 对目录 62——多出的是空壳「讲透」行（该目录已不在盘上），删行后表行＝目录数＝62；六处索引均含 Agent-Survey；记忆卡 `agent-survey-synthesis` 落盘并登 MEMORY.md；镜像末次同步（共 213 文件）。
- 12:40–12:44 **fleet-kick 自动续跑消息到**（他会话巡检投递，非用户输入）。核对断点：最省档已全链完成，没有「已裁决而未完成」的任务；真实余项三类——①skill 第三轮补测（已交付改动的验证尾款，需 1 个新上下文子代理）；②精简档（约 15 个主题分册、学习路径是否独立成篇、修盲区——档位待用户裁决）；③work4ai commit／push（须用户点名）。舰队 2 槽仍被 papers 常驻 worker 占着（12:40 实测两个父进程都在 `_campaign` 下；12:40–12:43 轮询无空槽），kick 明示并发 ≤2 → **本轮不派工**。顺手核对：work4ai 镜像目录仍是未跟踪状态（`git status` 为 `??`，最近提交停在 11-12），没有被别的会话带进提交。收工，等下一轮踢或用户裁决。
- 14:0x 第二条 fleet-kick 落在禁跑窗内，工具调用被 hook 拦下，未做任何事（未绕窗）。
- 19:07 **用户令「继续」**（我对上一轮的说明是「精简档和提交等你一句话」）→ 开精简档；提交类不做（commit／push 仍须点名）。盘上断点未变（topics/ 空、镜像 213 文件未跟踪、`_kb` 41/41）。papers 常驻 worker 仍占 2 槽，沿用上午口径（本线 ≤2）。
- 19:08–19:13 任务书 `tools/TASKBOOK-topics.md` 落盘（15 个主题、五节固定结构、来源白名单、现算仓表、两组分工）。**派工前逐条核对任务书**，挖出三处：①任务书自身错 3 条（Context 两条路径、自建项目数 6→7、T13 筛选条件）——已改；②**仓表真缺口**：MCP 规范本体 `modelcontextprotocol/modelcontextprotocol` 与 agent-RL 训练框架（verl-tool／uni-agent／AReaL／TTRL／AgentGym-RL／AWorld-RL）不在五张源表里 → 新建 `seed/core-extra.tsv`（7 行）；③**脚本真缺陷**：`agentgateway/agentgateway`、`theagentrouter/agent-router` 两个 AAIF 全链仓不在仓表——单仓成组的讲透目录（单元路径＝组目录）被「前缀带尾斜杠」的匹配漏掉。②③ SendMessage 第五轮给 fixer。
- 19:22 **fixer 第五轮交活**（归因成立：单仓成组目录的单元路径无尾斜杠，被前缀匹配漏掉）：前缀判定改「等于去尾斜杠的前缀，或以带尾斜杠的前缀开头」；读 `seed/core-extra.tsv`（K7=7）。selftest 31/31，主会话复跑 31/31。**新终值**：仓表 2,016 行（核心 1,190＝A 42／B 120／C 912／D 116；相邻 826＝B 102／C 364／D 360）；A 42／B 222／C 1,276／D 476；`graph=kg` 114 行；L4MCP协议 层 17→18 仓。agentgateway／agent-router／MCP 规范本体三仓以 kg 档入表，agent-RL 六框架以 C 档入表（`topic18=agent-rl-training`）。
- 19:24 数字回填：手册 5 处、README 2 处、work4ai 组 README 1 处、六处索引里的「2,006 行」全部改 2,016（索引只动含 Agent-Survey 的行，核对过没有误伤别线）。
- 19:24 **派两个写作工人（general-purpose＋fable）**：A 组 T01–T08、B 组 T09–T15，任务书 `tools/TASKBOOK-topics.md`；本线并发 2。验收计划＝机器查（路径存在／篇幅／禁词／仓表行可回 `REPOS.tsv`）→ 独立审查子代理逐锚 → 主会话抽验；机器查打算让 fixer 做成 `--check-topics` 子命令（等写作工人空出槽再派）。Pyright 提示 L1321「`sources` is not a known attribute of None」（selftest 分支里可能为 None）留到下一轮一并清。
- 19:38 第三条 fleet-kick 到（工人正在跑，槽位占满，不新派）。盘上：A 组 T01–T04、B 组 T09–T12 已落盘（每篇 3–4 分钟）。
- 19:39–19:41 **早期抽读 T01**（趁工人还在，纠正成本低）：11 条锚逐条回源全部对得上（全景三镜 L10-16／L100-112／L160、方法论 L14-15／L18-19／L105／L220／L307／L330、四份 digest、REPRESENTATIVE、CAPABILITY-INDEX、distilled/METHODOLOGY、STATS L33、LAYERS L40；仓表 20 行与 `REPOS.tsv` 一致）。**查出一类系统性写法问题**：digest 锚后面跟了 digest 行内引用的「源件行号」，对 digest 文件越界（T01 两处、T02 四处、T03 五处；T04 与 B 组四篇干净）；另有错字「A 桔」应为「A 档」（T01 六处）。SendMessage 纠正 A 组（19:41 送达；首次发送被分类器限流挡下，等 50 秒重发）、预防提醒 B 组。
- 19:43 机检任务书 `tools/TASKBOOK-check-topics.md` 落盘（`--check-topics` 子命令：结构／篇幅／禁词／错字／仓表行回 `REPOS.tsv`／路径行锚与 digest 锚越界／写 `topics/_INDEX.tsv`），等写作工人空出槽再派 fixer。
- 19:44–19:58 **B 组交稿**（7 篇，33 分钟）：T09 10839B／T10 8767B／T11 9537B／T12 9839B／T13 12281B／T14 10735B／T15 10248B。主会话抽验它自报的 7 条锚（macOS-use onboarding L60／方法论 L204／deer-flow README L16-20／讲透Loop L22-34／digest p4b L18／全景 L12-14、L112／harness-engineering L16）**7/7 支撑**；通读 T13、T15。B 组回执报一处口径问题：`verl-project/uni-agent` 的 topic18 被 S1 旧标签 `gpu-systems-llm` 占着，种子的 `agent-rl-training` 没回填 → 记入 fixer 第六轮。
- 19:45 空出一槽 → **派 fixer 第六轮**（`--check-topics` 子命令＋种子 topic18 改为覆盖＋清 Pyright 提示），任务书 `tools/TASKBOOK-check-topics.md`。
- 19:55 T13 工人指出 torchrl／cleanrl／SkyRL 不在源表（它们在 RL 集群，但 AgentRL 生态深读有三件套）→ `seed/core-extra.tsv` 再补 3 行（`pytorch/rl`、`vwxyzjn/cleanrl`、`novasky-ai/skyrl`，共 10 行），待重算。
- 19:57 **A 组交稿**（8 篇，35 分钟；已按纠正改掉 digest 锚越界与「桔」错字）。主会话抽验它自报的 8 条锚（digest p1 L25／digest p3 L19-20／讲透Agent/讲透Context `00-开场白.md` L24-36／方法论 L122-127＋工具设计卡 L72、L95／digest cross-compare L23／多Agent全景 L34／持续进化 L9、L52-53／讲透Skills README L102）**8/8 支撑**。A 组回执报两处：①`earendil-works/pi` 在仓表查无行（规范 slug 仍是旧名 `badlogic/pi-mono`——别名归并后展示名取了先出现的旧 slug）→ 待 fixer 改；②T03 仓表因此缺 pi 一行。
- 19:59 空出一槽 → **派独立审查员（councillor，只读）逐锚审查 B 组 7 篇**（机检只查行号越界，查不出「锚在界内但不支撑」）。`seed/units-seed.tsv` 追加 15 行 topic 单元（共 113 行），待重算。
- 20:05–20:16 **fixer 第六轮交活**：`--check-topics` 子命令落地（结构／篇幅／禁词／仓表行回表／路径行锚与 digest 锚越界／写 `topics/_INDEX.tsv`），selftest 32/32；首跑 **FAIL 2／WARN 11**——两个 FAIL 都是「锚写法漂移」（点名了目标没带路径，链式解析挂到上一个锚），非内容捏造。种子 topic18 改为覆盖（uni-agent 归位）。
- 20:15 **主会话自摆一错**：想让 pi 的规范 slug 取新家，把 `card-covers.tsv` 的别名行注释掉 → 新旧 slug 变成两行、A 档多计 1（43）。原因＝别名行负责「归并」，删了就不并；规范名由 cover 行先后决定（那两行已换序）。恢复别名行后 A 回到 42，规范名＝`earendil-works/pi`、别名 `badlogic/pi-mono`。
- 20:16 重算终值（种子补 torchrl〔新家 `pytorch/rl`，B〕／cleanrl〔C〕／skyrl〔D〕）：仓表 **2,019 行**＝核心 1,193（A 42／B 121／C 913／D 117）＋相邻 826（B 102／C 364／D 360）；A 42／B 223／C 1,277／D 477；`graph=kg` 115 行；知识单元 **154**（seed 113＋41）。数字回填：手册 7 处、README 4 处、组 README 5 处、六处索引（2,019 行／154 知识单元）；主题分册登进手册 §0／§1／§9、README 导航与 TL;DR、组 README 状态表与目录树。
- 20:19 按机检与 B 组回执修分册：T09 的漂移锚补全路径；T13 七处过期表述改成重算后口径（九仓、torchrl 等已入表）；T03 仓表补 pi 一行（12→13）。`--check-topics` → **PASS FAIL=0 WARN=11**。
- 20:21 **独立审查员（councillor）对 B 组 7 篇的逐锚报告**（报告 20:20 到）：抽 114 条，支撑 82／部分 26／不支撑 2／证据不足 4；P0 4（T13 三条＝表重算后过期，已先改；T09 L17 一条＝分册推断挂在不含该判断的锚下）／P1 3（T12 丢「视觉」、T10 丢「本书主张，书中无源」、T10 页数口径）／P2 23（多为锚偏一两行、`AGENT-METHODOLOGY.md` D11／D14 表的锚指到表头或分隔行）。审查员按规则不能读 PROGRESS.md → T15 的 5 处锚由主会话逐行复核，全部支撑。`STATS.md` 现与仓表同步（agent-rl-training＝9）。审查员另查出 agentic-books 一处 digest 小错（p4b digest 把 σ_k 补注的源件行写成 L309，实在 L305）→ 就地更正并在该库 `_ACCEPT.md` 记一行。
- 20:22（`date` 实取）审查意见连同主会话核实的事实发回 B 组工人修改；同时派第二个审查员逐锚审 A 组 8 篇。本线并发 2。
- 口径自纠：本节前几行的时刻有估写（审查报告到达记成 20:22、派工记成 20:26），按 `date` 与通知时间改正；此后一律工具取时刻。
- 20:34 B 组按审查意见改完（22 处全处置；T13 叠加后超上限→工人压了 14 处修饰性冗词到 12,286B）；主会话抽验 P0／P1 各处与新换的锚（T09 L15→workflow-use ONBOARDING L71-72、T14 L16→openclaw README L13-14／L21、T12 L8「视觉」、T10 L8「本书主张」、T15 L13 路由表述）全部成立；`--check-topics` PASS。
- 20:35 `topics/README.md` 建索引（怎么选篇＋机算一览表〔由 `_INDEX.tsv` 生成〕＋哪里薄哪里厚＋验收＋口径＋维护），留一处「A 审查」占位待 A 组审查报告。
- 20:40 第四条 fleet-kick 到（审查员在跑，不新派）。用空槽做 skill 收尾：`agent-atlas` 三处加「按主题深入 → `topics/`」（语料表一行、三步定位第 2 步、直达表二首行）；派**第三轮盲测**（A 组审查员同时在跑，本线并发 2）——题覆盖：按主题找分册、agent RL 的 A／C 档、`kg_path` 与 `graph=kg` 语义、浏览器 agent 的「按需求去哪读」。
- 20:44–20:48 **A 组审查报告**（councillor）：抽 139 条，支撑 126／部分 12／不支撑 1；**P0 9**（8 条内容写错＋1 条锚错位）／P1 7／P2 20。集中在 T07——qda 四步循环名、「预算折算成步数」、「候选 3.1k→1.1k」（实为代码量）、D6「五元组」「三职」全是从记忆写的枚举名；T02 首条引号里的话不是源件原文；T01「升格 13 组」对不上口径。主会话独立复核主要 P0（p7 digest L17／L23／L25／L26、qda digest L22、方法论 L154、CAPABILITY-INDEX 27 行 7 升格）**全部成立**。20:49 审查意见发回 A 组工人重写。
- **教训（钉版）**：主会话上午抽的「工人自报最有把握」8 条全对，但出错的全是没被抽到的枚举类陈述——**抽验要专抽枚举名与数字（N 步循环／N 元组／N 职），不能只抽工人自己挑的**；全量逐锚的独立审查这一道不能省。
- 20:47 **第三轮盲测回：4/4，去重后 10 次／约 6 分钟**。受测者报四处（见 `tools/BLINDTEST.md`）：其中 **`kg_path` 同名碰撞是真缺陷**——主会话盘上核实：`ai-trending/skills` 真身是 `mattpocock/skills`，被算作 openai／microsoft／angular／android／SpecterOps 等 13 个 `*/skills` 仓的图谱来源（假 B 档）；`ai-trending/agent-skills`、`ai-trending/Understand-Anything` 两组同类。20:49 SendMessage fixer 第七轮：按仓名拼出来的候选根加属主校验（git remote owner 对 slug owner，多 org 根无兜底一律不认）。
- 20:50 种子 `card-covers.tsv` 补 p4b 卡「文档档」10 仓（GUI-RCPO／EasySteer／TTPO／Mind-the-Gap／Self-Braking-Tuning／TimeHC-RL／InftyThink／SpatialEvo／SpatialLadder／Code-A1；基准档 8 个数据集不入）；skill 的 `graph`／`kg_path` 释义按盲测反馈改准（改后还要再测一轮才算定稿）；`topics/README.md` 把机算表挪回标题下、回填 A 组审查结论。
- 20:52–20:57 **A 组按审查意见重写完成**（无「不改」项，另自查追加 4 处小修）。主会话逐条对源行抽验 P0 各处：T07 L16／L17 与 p7 digest L17／L23／L25／L26、方法论 L154 一致；T02 L8 引文已是 L34 原文；T01 L18「21 组／其中 3 仓以上 7 组」；agno 行两篇同改。
- 20:58 **fixer 第七轮交活**：按仓名拼出的候选根加属主校验（`git remote` owner 对 slug owner；多 org 根无兜底一律不认；受检 168、放行 134、拒绝 34）；它自己发现并修掉了中途引入的「表 0 行」回归（sec2 守卫）。selftest 35/35，主会话复跑 35/35。碰撞组核对：`openai/skills` 回到 TODO／无图谱，`mattpocock/skills` 独占 `ai-trending/skills`，仓表里不再有两个仓共用同一 `kg_path` 目录。
- 21:00 **重算终值**：仓表 **2,029 行**＝核心 1,203（A 52／B 105／C 929／D 117）＋相邻 826（B 101／C 365／D 360）；A 52／B 206／C 1,294／D 477（B 少 17＝消除的张冠李戴；A 多 10＝p4b 文档档仓入表）；`graph=kg` 98 行；star≥1 万无图谱 289；ZJU-REAL 23 行全 A。数字回填：手册 5 处、README 2 处、组 README 2 处、六处索引（2,029 行）；T13 四处「13 仓」改成 23 仓；`topics/README.md` 机算表刷新（15 篇 156,762 字节、568 锚）。
- 21:01 **镜像同步与镜像内三验收**：survey 37＋agentic-research 184＋ecosystem 13＝235 文件；`kb_tool.py check` PASS、`--selftest` 35 PASS、`--check-topics` PASS；组 README 相对链接 13 条全通；敏感扫描仍是那 3 处「10.1.1」节号误报、密钥 0。派 skill 第四轮小盲测（两题，验 `graph`／`kg_path` 释义改后是否够用）。
- 21:07 **第四轮盲测回：2/2，5 次**。释义够用；四条澄清建议全部采纳（`DONE`＝台账原值、`kg`＝盘上核实；点名三份台账；`DOING`／`TODO` 时 `kg_path` 可能非空；按 slug 查别按目录名猜仓）→ 21:03 改写 skill 第 1 步。
- 21:07 **第五轮微测回：1/1，4 次**（「`ai-trending/skills` 目录陷阱」题答得精确）。**skill 定稿**；受测者建议把 `graph`／`kg_path` 拆成小表更好读——未采纳，留作下次改 skill 时一并处理。
- 21:10 精简档收口。
- 21:36 **用户令「继续」→ 开全量档**，先报规模：拆四块——A 仓一页（有深资产但无导航页的仓各一页）／B 其余 A/B 档仓一页（49 个多为 NVIDIA 非 agent 仓，范围噪声待清）／C 20 框架选型对照（依赖 A）／D kglab 联动。默认从 A 做起。
- 21:39 候选盘点：核心 A/B 档 157 仓＝已有审计/模式卡 digest 40（跳过）＋仅有能力卡 12＋B 档有 explain 56＋仅图谱 49。清单 `seed/repo-pages-list.tsv` 定 **47 仓**（A1–A6 六批）——清单第 3／4 列「深资产目录／DeepWiki 目录」由主会话替工人 `ls` 好；派发前核对任务书时盘上剔除 `NVIDIA/personaplex`（其 explain 是语音运行时 Moshi/Mimi/RVQ，不是 agent 仓）、`tensorflow` 与 NVIDIA 非 agent 仓（Megatron-LM／stdexec／MatX／kvpress…）。任务书 `tools/TASKBOOK-repo-pages.md`（六节固定结构；第 3 行引言块的事实须与 `REPOS.tsv` 逐字一致）。**范围噪声记一笔**：这些 NVIDIA 仓被判 `scope=core` 是分类口径的问题，未改（改了数字又要全量回填），留给全量-B 块处理。
- 21:41–21:55 fixer 第八轮交活：`--check-repo-pages`（复用分册机检的解析器，加页面级根与圆括号裸路径词法）；selftest 35/35、分册机检无回归。它提的两处口径当场裁定：篇幅以写作任务书 6,500 为准（机检 6,800 留余量、只 WARN）；转述源码标记也不得写出「TODO」四个字母。任务书补第 8–11 条（路径写到能解析、禁词、第 3 节条数、收工自检）。21:42 派工人 P（A1／A3／A5，24 页）；首两页 2 分钟一页。**早期抽读 openclaw 页**：6 处锚 5 处逐字成立、1 处落在标题行；ECC 页超篇幅 700 字节 → 即时提醒工人（已压回 6,463）。21:55 派工人 Q（A2／A4／A6，23 页）。本线并发 2。
- 21:56 **核对公开仓状态（记忆索引提示别的会话今晚推过 main）**：work4ai HEAD＝`961d2800b`（21:46，他会话的合并提交）。**已提交的五份索引文件里有 11 处指向 `05-侦/讲透Agent-Survey/` 的登记行**（宇宙 README 3／05-侦 README 4／知识地图 2／检索表 1／顶层 README 1）——是别的会话提交索引时把工作区里我加的行一并带进去了；而 `讲透Agent-Survey/` 目录仍是未跟踪（`??`）。**后果：公开仓现在有指向该目录的悬空链接。** 处置待用户点名：做一个脱敏的公开版（替换绝对路径、剔除内部运维台账与盲测答案钥匙）再提交；在用户点名前不动 git。
- 00:16（12-10）**两个工人交稿：47/47 页、284,596 字节**（P：A1／A3／A5 共 24 页；Q：A2／A4／A6 共 23 页；各约 2.5 小时）。工人回执里的口径问题已记：清单里 Open-AutoGLM 的深资产目录不存在（实在 `实战案例-Open-AutoGLM手机Agent/`）；空值引言块要写「图谱 — 节点／— 边」才过机检；langchain 页数仓表 48 对 DeepWiki INDEX 47。
- 00:21 机检：`FAIL 8／WARN 181`——FAIL 全在 P 的页（sst 撞禁词 1、claw-code 与 Open-AutoGLM 锚指错文件 4、三页引言块深度写成 C 而仓表是 B）；「第 3 节条数」超限 10 页全在 P；153 条「路径未解析」多为 §4 表里「a＋b」全角加号没被机检词法切开（误报）。00:22 返修单发回 P；同时派**审查员一**逐锚审 Q 的 16 页（A2＋A4；范围＝引言块事实＋第 2、3 节全部条目）。
- 00:23 **主会话抽验四页「最有把握」的锚**（swarm 判分器 bug／MCP 假门禁／planning-with-files 96.7%／Jev-Mem 266 行 bug）**4/4 逐字成立**。
- 审查排班（本线并发 2）：〔P 返修＋审查员一〕→〔审查员二（A6＋A1）＋审查员三（A3＋A5）〕→ 工人按审查意见修 → 机检复跑 → 建索引、登记、回填、镜像。
- 00:40 **工人 P 返修完成**：机检 `PASS FAIL=0 WARN=165`；8 个 FAIL 全清（禁词 1、锚指错文件 4、引言块深度 3），10 页「已知问题」并条到 ≤6，3 页裸 `ONBOARDING.md` 补前缀；它还纠正了自己「清单目录不存在」的误判（`讲透agent-projects/Open-AutoGLM/` 实存）。00:41 派审查员二（A6＋A1，15 页）。47 页登进 `seed/units-seed.tsv`（kind=repo-page，种子共 160 行，待审查修完一起重算）。
- 01:04 **审查员一报告到**（时刻取通知；下文「01:22／01:24」两处是我先估写的，01:07 按 `date` 改正）：**Q 的 16 页（A2＋A4）抽 261 条锚——P0 0／P1 1／P2 23**；支撑 253、部分 7、死锚 1（browser-use 页 `dom-service.md L27`，事实为真、出处实在 `explain/watchdog.md L27`）、证据不足 0；引言块 16 页与仓表全一致。P1＝OpenHands 页把源件的「V0/V1 共享」写成「V0 侧」。P2 多为锚范围没盖住原话。审查员另报三件：源件内部矛盾被页面继承（mattpocock「八术语」只列 7 个；AI-Trader 表数 22 对 49；AutoGPT「799 行」归属不明）——要定论须回源码，记入未决；两页 §4 的 DeepWiki 页数与引言块差 1；`explain/_ipc.md` 这类以下划线开头的源件名属页面声明的深读源件、不是工作文件（后续审查规则已写明）。01:05 派审查员三（A3＋A5，16 页）；Q 的修改单等下一个空槽。
- 01:35 **审查员二报告到（A6＋A1，15 页）**：抽 209 条锚——支撑 198／部分 11／不支撑 0／证据不足 0；**P0 1**（firecrawl 页 L26 写「夹具已裁」，源件相反：被裁的是消费者 `*.test.ts`、夹具保留）／**P1 6**（langchain「仓根无统一环境」推断当事实；smolagents「不可混用」自加禁令；openwork「同进程域」；anomalyco/opencode 两处页面自行调和了互相矛盾的源件；firecrawl「格式专用」被扩大）／P2 40（主体＝一条多分句只给部分锚；另有系统性小毛病：6 页把 DeepWiki INDEX「结构 N 页」锚成 L3 实在 L4、7 页引言块「一句话定位」无锚、源件间口径冲突未披露）。横向规律三条已写进给工人的修改单。P1＋P0 共 7 条须改，其中 anomalyco/opencode 两处要回源码才能裁决（记未决）。修改单已发回工人 Q（01:35）。审查员三（A3＋A5）仍在跑。
- 01:40 **工人 Q 按两组审查意见改完**（P1 4＋P2 约 40＋机械活；字节回压 3 页）；机检 `PASS FAIL=0 WARN=166`。主会话抽验其 P1 各处与换过的锚（OpenHands「V0/V1 共享」、langchain 删推断句、smolagents 删自加禁令、openwork 删「同进程域」、browser-use L29 死锚改 watchdog L27、AI-Trader L27 表数两口径〔源行全文核实：30 张业务表＝database.py 49 表中的业务行为表〕、mattpocock「八术语只列七个」）**全部成立**。
- 01:41 **审查员三报告到（A3＋A5，16 页）**：抽 187 条锚——支撑 165／部分 22／不支撑 0／证据不足 0；**P0 0／P1 7／P2 17**（另有旁证 P1 2、P2 约 20）。最重的是 **WeKnora 页第 2 节七条的锚整体错位**（指到空行或无关段，像来自错位副本；事实都在同文件别处）；Open-AutoGLM 把源件 README L90 的自问句写成已证事实。横向规律：长条目只引一个锚区间（最普遍）、§4 的 explain 文件名不逐字（6 页，照名 `ls` 会落空）。
- 三组合计：**47 页抽 657 条锚——支撑 616／部分 40／不支撑 1／证据不足 0；P0 1／P1 14／P2 80**（另有范围外旁证约 P1 2／P2 40）。01:43 把 A1＋A3＋A5 的修改单发回工人 P；同刻派 **kglab 联动工人**（全量档 D 块：核心 A/B 档约 150 个 slug 逐个查 `kglab_repo` → `KGLAB.tsv`；派前主会话实调一次工具确认可用，样例写进任务书 `tools/TASKBOOK-kglab.md`）。本线并发 2。
- 02:00 **工人 P 按两组审查意见改完**（P0 1＋P1 8＋P2 约 50＋机械活）；机检 `PASS FAIL=0 WARN=137`（165→137）。主会话抽验其 P0／P1 各处与 WeKnora 七条重锚（逐条打印 ONBOARDING L45／L47／L49／L51／L53／L7／L76／L80 核对落点）、firecrawl L16／L26、anomalyco L25／L26、Open-AutoGLM L16——**全部成立**。
- 02:01 重算：`--selftest` 35 PASS、`--check-topics` PASS、`--check-repo-pages` PASS；**知识单元 201**（种子 160＝手维护 113＋仓一页 47＋agentic-books 41）；仓表 2,029 行不变。
- 02:03 建 `repo-pages/README.md`（按主题选页六组＋机算一览表＋哪些页材料薄〔含 7 处源件间口径冲突待回源码〕＋验收＋口径与维护）；知识单元数回填 154→201（六处索引里含 Agent-Survey 的行、组 README、手册与 README 各加仓一页入口；`讲透宇宙/README.md` 与检索表的登记行已无知识单元计数，系他会话改写，无残留 154）。kglab 工人在跑（02:04 已落 30 行、含概念数与 kglab 侧 DeepWiki 页数）。
- 02:29 `KGLAB.tsv` 写完（157 行数据＝核心 A/B 档全集：A 52＋B 105；命中 129／未命中 28）；工人的回执一直没到（两条 kick 之间会话空闲约 2.5 小时），**以盘上产物为准**：05:08 主会话核完整性（157 行、157 唯一 slug、与仓表核心 A/B 档集合零缺零多）并实调 `kglab_repo` 抽验两行（`humanfia/qda` → 无；`aaif-goose/goose` → 4437/9220、10 个概念）。
- **kglab 联动的发现**：129 个命中仓里 103 个带图谱数、**98 个有 ABOUT 概念**（我先写成「全部有」，kglab 工人回执到了之后按表核对改正——31 行概念数为 0）；**28 个未命中的全是 A 档**——ZJU-REAL 一族 23 个、`humanfia/qda`、`earendil-works/pi`、Liquid4All 两个、`cxg987/mapping-networks`（kglab 里只有 Repo 空壳）。即 kglab 的覆盖跟着 DeepWiki／understand 走，只有审计卡／模式卡覆盖的研究仓不进图谱——这些仓的概念追问要走 `agentic-books` 的 digest。同名异物候选十来条已记在表里备注列（如 `ZJU-REAL/Polaris` 对 `chenxinan-fdu/polaris`、`Liquid4All/cookbook` 对 `huggingface/cookbook`、几个 `*/skills` 互撞）。
- 05:09 skill 加两条入口（语料表两行＋直达表二两行：仓一页、kglab 对照表）；05:10 手册／README／组 README／六处索引同步登记 kglab 对照表与「知识图谱不含卡片研究」这条盲区；05:11 镜像同步（292 文件）＋镜像内四项验收全过＋敏感扫描（无密钥；53 个文件含绝对路径、`survey/PROGRESS.md` 与 `PRACTICE-RECORD.md` 属内部台账——**公开前要替换路径、取舍内部台账**，待用户点名）。
- 05:09–05:13 **第六轮盲测**（三题，验仓一页与 kglab 两条指引）：3/3，8 次调用；受测者给三条澄清（`N` 的含义／对照表列名／digest id 取自 `deep_units` 列）→ 全部采纳并改写 skill，05:13 加测第七轮一题（ClawGUI：kglab 无节点 → digest 在哪）。
- 05:16 **第七轮微测回：1/1，6 次**（「说清了，照做一次命中」）；受测者另提两点（按仓名 grep `UNITS.tsv` 对卡片仓零命中、digest 可能是组卡）未采纳，留作下次。**skill 定稿**。
- 05:14–05:15 实践记录补 §11（全量档 A／D 块：规模、做法、审查结果、kglab 发现、四义归因五条、下一步）并改准两处过期表述；记忆卡与索引更新；镜像末次同步。全量档 A／D 块收口。
- 05:16 **kglab 工人回执到**（02:44 被分类器限流卡住、05:10 才恢复——不是回执丢失，是 worker 被挡了两个多小时）。回执要点：①命中 129＝A 档 24＋B 档 105，其中带图谱 103、有概念 98（我的「全部有概念」写错，已按表改正三处）；②**仓表有图谱而 kglab 没入图 17 个**（A 档 12：ECC、everything-claude-code、hermes-agent、opencode×2、firecrawl、claw-code、AutoGPT、prompts.chat、claude-code、ponytail、tensorflow；B 档 5：langchain、swarm、SWE-agent、AI-Scientist、huggingface_hub——kglab 仍有文档与概念）；③**仓表 `kg` 列空而 kglab 有图 4 个**（WeKnora 12951/112010、jiuwenswarm 19290/39329、NeMo-Agent-Toolkit 8250/17475、agentgateway 7792/19479——原因是仓表对 >6MB 图谱不解析，已知口径，数字可从 kglab 或仓一页取）；④kglab 的 DeepWiki 页数系统性低于仓表（kglab 快照更早）；⑤**6 个仓在 kglab 有新旧两个 slug 节点、概念集合不同**（langchain／SWE-agent／MetaGPT／agentscope／OpenHands／hermes-agent），追问要两个都查；⑥同名异物：`ZJU-REAL/BEACON` 对 `allenai/beacon`、`ZJU-REAL/Polaris` 对 `chenxinan-fdu/polaris`，裸名搜 `skills`／`cookbook` 会串仓；⑦kglab 在任务期间被并发改写（huggingface/agents-course 页数 57→19），来源未查明。工人把核对脚本留在 `/tmp`（会被清），已拷进 `tools/kglab/`（`kglab_verify.py`、`kglab_build.py`，依赖 `/usr-data/data2/aiplus/kglab/bin` 的 `kglab_mcp`）。README 补三条口径（双 slug／大图谱不解析／重查工具）；记忆卡同步。
- 05:36（12-10）**fleet-kick 到，无子代理在跑**。已裁决的工作全部完成；B／C 块与 work4ai 提交不凭 kick 开工。只读回源码裁决仓一页挂起的口径冲突（七仓克隆的 HEAD 与各自图谱 commit 相同：f51a7fbc／8ad4151／1ec6bdc8／031f82a／d03ff6c0／e3d8b735／ef477ae4）。**共 8 处（审查挂起 7＋页面自挂 1）：7 处定论、1 处未重算**——①agentgateway `legacy-rmcp`：在 `[dev-dependencies]`（`crates/agentgateway/Cargo.toml:230`），全仓只有 `src/mcp/mcp_tests.rs` 引用它，生产 `src/mcp/sse.rs:9` 导入的是 3.1.0 的 `rmcp` → README 的「测试基建」成立，ONBOARDING 的「生产代码用旧版」不成立；②agentgateway provider 24／9（页面自挂）：UI `providerNames` 24 项（`ui/src/config.ts:47-72`），CRD `ExactlyOneOf` 9 项（`controller/api/v1alpha1/agentgateway/agentgateway_backend_types.go:215`）是 `LLMProvider` 必须恰好设一个的配置类型 → 两个枚举，不矛盾；③ECC `ecc2/src/session/store.rs`：`impl StateStore`（:158-4217）101 个 fn＝87 pub＋14 私有，全文件 pub fn 92（另 5 个在 `impl DaemonActivity`）→ 三个数都对，数法不同；④anomalyco/opencode 新包＝11（与上游 sst/opencode@031f82a 的 `packages/` 逐目录比对，新目录 11 个全带 `package.json`；ONBOARDING 的 12 把上游已有的 `effect-drizzle-sqlite`、`script` 算成新包、漏了 `tui`）；⑤sst/opencode 磁带：`packages/llm/test/fixtures/recordings/` 实有 40 个 json、11 个子目录，全仓三个 recordings 目录合计 45（llm 40＋opencode 3＋http-recorder 2）；README 的 45 没写口径、括号里的 10／30／9 又合计 49——**遗留磁带数 23（ONBOARDING 现场计数）／30（explain 静态推导）未重算**；⑥AI-Trader：`service/server/database.py` 建表 50 条、去重 49 张（`challenge_trades` 在迁移块里重建一次），`TABLE_ORDER` 的 22 张全在其内、另 27 张不在迁移清单 → 表数取 49；⑦mattpocock/skills 八术语成立，源件括号漏列的是 Implementation（`skills/engineering/improve-codebase-architecture/LANGUAGE.md:7-32`）；⑧AutoGPT「799 行」指文件 `autogpt_platform/backend/backend/blocks/_base.py`（`class Block` 占 :456–:795，:799 是模块级别名）→ 页面的归属写法成立。**归并看：5 处是数法不同或源件漏列，2 处是源件真错（①的 ONBOARDING 说法、④的 ONBOARDING 新包数）。** 05:44–05:47 写回：七页对应句子改写成裁决（标「回源码核」）、`repo-pages/README.md`「哪些页材料薄」改成 8 条裁决清单、口径节加一条；机检 `PASS FAIL=0 WARN=137`（WARN 不增；七页字节 5,675–6,774，均在 6,800 内）；47 页合计 286,696 字节／1,086 锚，机算表与合计行刷新。**自纠两处行范围**（都是想当然、被下一次核对推翻）：AutoGPT 的类起初写成「到文件末尾」，实为 :456–:795；ECC 的 impl 块起初按测试模块所在行当终点，实为 :4217。
- 05:48–05:49 镜像同步（`survey/` 96 文件、全组 294 文件；七页与源逐字节一致）＋**镜像内四项验收全过**（`--check-repo-pages` PASS FAIL=0 WARN=137／`--selftest` 35 PASS／`--check-topics` PASS／`kb_tool.py check` PASS FAIL=0）；work4ai 组 README 的仓一页行改准（286,696 字节／1,086 锚＋裁决说明），相对链接 13 条全通。核公开仓状态（只看不动）：HEAD 已被他会话推进到 `eefbeefa9`（12-10 01:40），本组目录仍是未跟踪，悬空链接状态未变。收工，等用户裁决或下一轮踢。
- 06:36（12-10）**fleet-kick 到**（上轮收工后无子代理在跑）。断点核对：已裁决工作全在盘；不需要裁决的余项两件——上轮标「未重算」的 sst/opencode 遗留磁带数、skill 第七轮留下的两条建议。**①遗留磁带数＝25**（06:37–06:40，只读、按源码规则静态推导、未跑测试）：磁带名＝`options.cassette ?? ${prefix}/${options.id ?? kebab(name)}`（`packages/llm/test/recorded-utils.ts:52-56`；golden 用例的 id＝`kebab(target.name)-scenarioId`，`recorded-golden.ts:77`），回放模式下盘上没有对应文件就 `test.skip`（`recorded-runner.ts:73-74`）；把 7 个消费文件的期望名 43 条（golden 表 18 个 target→35 条、其余 6 个文件→8 条）与盘上 40 枚对照——活跃 15／遗留 25／期望而缺失 28。两份源件都不成立：ONBOARDING 的 23 少算 2（`anthropic-messages` 两条带 `-with-default-patch`／`-without-patch` 后缀的旧磁带已无测试引用——该文件现行用例名是 `rejects malformed assistant tool order`，`anthropic-messages.recorded.test.ts:37`）；explain 的「10／30／9」期望集只有 19 条。**我自己的第一遍也漏了**：按 `*.recorded.test.ts` 文件名找消费者，漏掉 `provider/bedrock-converse.test.ts:587-651` 那组文件名不带 `.recorded` 的用例（3 枚 `bedrock-converse/*` 磁带是活的；初算 12／28），改按入口符号 `recordedTests(` 全目录 grep 才补齐。证据（规则＋三份名单）落 `tools/evidence/opencode-cassettes-20261210.json`（5.7KB）。写回：sst 页两条、`repo-pages/README.md` 第 5 条；机检 `PASS FAIL=0 WARN=137`；47 页合计 286,713 字节／1,086 锚。
- 06:41–06:55 **②skill `agent-atlas` 第三次定稿**（第七轮留下的两条建议＋盲测暴露的真缺陷，改后三轮重测）。06:41–06:43 改四处：`graph`／`kg_path` 释义拆成小表；`UNITS.tsv` 按仓名零命中时回退到 `deep_units`（组卡的 digest 里未必有仓名——Relay-OPD 在 digest 里零出现、源卡 L169 才有）；kglab 备注「另有旧 slug 节点」的六个仓要查两个 slug；`deep_units` 多值用 `+` 连接。**第八轮（06:43–06:47，三题）3/3、15 次／约 3 分 20 秒**，但暴露两处真缺陷（主会话现调工具核实成立）：①skill 写「全部概念用 `kglab_repo` 现查」——**这是我 05:13 采纳第六轮建议时未经核实写进去的**，`kglab_repo` 对 langchain／goose 都不列概念，概念要用 `kglab_query`（`(:Repo {slug})-[:ABOUT]->(:Concept)`）；②`kg_path` 只指克隆根、没给文件名（现值 218 行的图谱都在 `<kg_path>/.understand-anything/knowledge-graph.json`）。06:48–06:52 一并改六处（另：`KGLAB.tsv` 列名补全、读不到 digest 直接 grep 源件卡、直达表一 agent RL 行注明 ZJU-REAL 一族只在 P4b 卡、补「只打非空列」的 awk 命令、图谱文件结构、按仓名找全 kglab slug 的查询）。**第九轮（06:49–06:51，两题）2/2、9 次**——「一次照做通过」，采纳它两条建议（图谱文件结构、找全 slug 的查询，含大小写陷阱）后加测。**第十轮（06:53–06:55，一题）1/1、10 次／约 1 分 28 秒**——「没有卡住的地方」，四条均非阻塞 → **定稿**；十轮正确率 100%。**测试设计自纠**：盲测规则「不许读 `_` 开头的文件」把 `_kb/digest/` 也挡住了（第八轮受测者从严没进、靠回退句绕过，没卡住），第九轮起改成只挡 `tools/_*` 与 `PROGRESS.md`；`BLINDTEST.md` 写明停点（受测者报无卡住点即定稿，小建议进留档清单，不为单条建议加轮）。**受测者报的数据差异核实属实**：仓表里 `All-Hands-AI/OpenHands`、`modelscope/agentscope` 两行是改名仓的旧 slug 克隆（同一仓占两行，均 C 档，旧 slug 那份克隆更新）——已在 `README.md` §6 记口径；合并要动生成器并重算全表，留下一次数据刷新。
- 06:56–06:57 `README.md` §6 补两条口径（两套 A/B/C；仓表按「slug＋克隆」计行）与 kglab 两条操作口径（找全 slug 的查询、概念用 `kglab_query`），§7 登记 `tools/evidence/`；镜像同步（`survey/` 97 文件、全组 295 文件）＋**镜像内四项验收全过**（`--check-repo-pages` PASS FAIL=0 WARN=137／`--selftest` 35 PASS／`--check-topics` PASS／`kb_tool.py check` PASS FAIL=0）；敏感扫描无命中（密钥 0、内网地址 0）。收工，等用户裁决或下一轮踢。
- 07:34（12-10）**fleet-kick 到**。断点核对：已裁决工作全在盘、无子代理在跑；「下一步」六项里三项等档位裁决（B／C／修盲区）、一项等数据刷新（仓表两行重复）、一项等点名（work4ai 提交）、一项已办结（skill 定稿）——**本轮不派工、不动 git**。只读核了公开版的规模与先例，记进「下一步」第 6 项；顺手把「11 处悬空登记」按 HEAD 复核为 7 行 12 处提及。收工。
- 18:08（12-10）**用户令「继续」**（上一轮我列的是 B 块／C 块／work4ai 提交三件）→ 推进 B、C 两块；提交推送不在这句「继续」里，仍须点名。**B 块先量规模**：核心 B 档里没有仓一页的现算 70 个（不是上轮记的 49）＝仅图谱 46＋当初剔除的 24；那 24 个里 20 个确实非 agent（NVIDIA 系统库 19＋personaplex），**另 4 个是被「有 explain」这个筛选条件漏掉的 agent 相邻仓**（AI-Scientist／NeMo-Agent-Toolkit-UI／GenerativeAIExamples／LogSage）；46 个里再按 README 人工筛掉 8 个非 agent 仓（excelize／tiktoken／shap-e／gpt-oss／huggingface_hub／NVIDIA/OWL／Dependency-Patterns／一份 PyTorch 教程笔记）。**范围噪声的根因查清**：不是 a-tier 队列单独作祟（`sources` 从不只有 `atier`），而是 `topic18` 关键词主题误判（README §6 早有「±10% 噪声」）＋a-tier 行混在 `ars`／`atier+ars` 组合里；`scope=core` 的 1,203 里十二层无位置的 1,001 个并不全是噪声（含 harness 80、卡片覆盖仓）。档位三档已报：最省＝一页一览（不派工）／精简＝约 14 个框架各写整页／全量＝38 个全成页＋改分类规则重算全表。
- 18:13–18:21 **B 块最省档落盘** `repo-pages/graph-only.md`（38 个仓分 10 类；每行＝★、十二层／主题、图谱节点边·层·步、DeepWiki 页数、README 首句定位；「去哪读」38 条路径逐条验存在）。「是什么」首版自动抽取有十余格抓到标题行／赞助位／清单条目，改成按 README 原文手工取句 13 格；`cactus-compute/needle` 按其 README 是「45M 参数的工具调用小模型」而非评测工具，类别随之改。登记进入口 README（TL;DR 第 11 条＋导航表）、仓一页 README「怎么用」、组 README（状态表＋目录树）；镜像同步（survey 98／全组 296）。
- 18:24–18:30 **C 块最省档落盘** `SELECT-EVIDENCE.md`（选型证据索引）。§2 给 11 个对象的逐维源件行号：四份审计文末速查表的 D1–D14 行（codex L368–381／deepseek-harness L346–359／pi-mono L234–247／qda L367–380）、并排表 L32–45、p4a 卡 L198–211、p3 卡 11 维分节的行区间——抽验 14 个锚全部落在 D 行。§3 把 20 个只有仓一页的框架／agent 的「关键机制」条目按维度归类：**关键词粗映噪声太大，弃用**（「路由」一词把一条安全条目映到 D2、「组合」把 LCEL 映到 D7），改成逐页读条目标题加首句后人工判读——20 页 168 条次，脚本逐条断言标题在页内存在；D2–D14 每维都有条目（最少的是 D11 评测 1 条、D6 规划 3 条）。登记进入口 README（第 3 步＋导航表）、手册 §0 新行、仓一页 README、组 README（状态表＋目录树）。skill 直达表二「做选型」行加了一个指向——按规矩加测第十一轮：**18:32–18:35 一题 1/1、12 次（用满上限）／约 3 分 05 秒**——受测者经 skill 找到索引 §3 D7、取到 deer-flow 两条并回源到一手 `explain/05-subagents委派.md`，对 openclaw 只报「索引零条＋DeepWiki 章节级线索」而没有说成「没有多 agent 机制」。它提的五点均非阻塞，按停点进留档（仓一页相对锚怎么拼绝对路径、`SELECT-EVIDENCE.md` 在第 2 步也该有指向、grep 限输出、kglab 概念名是粗标签）——**skill 至此十一轮定稿**。
- 18:31–18:36 **机检抓出数据漂移**：`--check-topics` 报 T12 仓表行 `EleutherAI/lm-evaluation-harness` 写 C、仓表是 B。成因＝图谱文件 12:14 由别的线（模型操作线）落地；我 18:21 跑的 `--selftest` 把五件产物重算了，分册的旧数随之露出（18:21 那次 check-topics 读的还是旧仓表，是假 PASS）。处置：改 T12 该行；现行表述 8 处回填（入口 README、手册 2 处、组 README、台账终值、记忆卡 2 处）——B 206→207、C 1,294→1,293、核心 B 105→106／C 929→928、star≥1 万里图谱 121→122／仅知识层 285→284、`graph=kg` 98→99；三项机检复跑 PASS。
- 20:36（12-10）**fleet-kick 到**。断点核对：已裁决工作全在盘、无子代理在跑；按「先 `--selftest` 再机检」复跑——数字与 20:10 收工时一致（A 52／B 207／C 1,293／D 477，`graph=kg` 99），三项机检 PASS，无新的漂移。「下一步」六项：B 升档／C 升档／修盲区等档位裁决，仓表两行重复等数据刷新，skill 已定稿（留档七条），work4ai 提交等点名——**本轮不派工、不动 git**。收工。

## 下一步（待裁决项；未裁决不派工）

1. **全量档 B 块升档**（最省档已于 12-10 18:21 完成，见 `repo-pages/graph-only.md`）：**精简档**＝给点名的 14 个框架／agent＋A 块漏掉的 4 个（AI-Scientist／NeMo-Agent-Toolkit-UI／GenerativeAIExamples／LogSage）补整页——材料是 DeepWiki＋图谱 `layers`／`tour`＋README，两个写作工人约 2 小时＋独立审查；**全量档**＝38 个全部成页，并收紧 `scope=core` 的分类规则、重算全表（六处公开索引的计数要回填）。
2. **全量档 C 块升档**（最省档已于 12-10 18:30 完成，见 `SELECT-EVIDENCE.md`）：**精简档**＝给 10 个主要框架按 D1–D14 补判、每格带源件锚（两个写作工人约 2 小时＋独立审查）；**全量档**＝20 框架 × 14 维全矩阵＋场景矩阵＋反模式列。
3. **修盲区**：289 个 star≥1 万却无图谱的仓；第六层记忆仓 11 个零深研；**kglab 不含卡片研究**（28 个 A 档研究仓在图谱里只是空壳——要进图谱得把 agentic-books 的卡／审计灌进 kglab，属 kglab 线的工作）。
4. **skill 已于 12-10 18:35 第四次定稿**（十一轮盲测）；留档七条非阻塞建议在 `tools/BLINDTEST.md`「停点与留档建议」，下次改 skill 时一并处理，改后须再测。
5. **仓表两行重复（改名仓的旧 slug 克隆）**：`All-Hands-AI/OpenHands`、`modelscope/agentscope`——合并要动生成器并重算全表，六处公开索引里的计数要跟着回填；留下一次数据刷新（建议与全量-B 块清范围噪声时一并做），未裁决不动。
6. **work4ai**：镜像未提交；**公开仓的五份索引已被他会话提交、含 7 行登记（12 处提及；12-10 07:35 按 HEAD 复核，此前记的「11 处」是估数）指向本组目录，而本组目录已跟踪文件数为 0（悬空链接）**——须用户点名后才提交推送。**公开版规模（07:35 只读核，镜像 295 件）**：含本机绝对路径的文件——`/usr-data/data*` 116 件、`/data/usershare` 39 件、`~` 7 件；内部台账 10 件（`survey/` 的 `PROGRESS.md`、`PRACTICE-RECORD.md`、`tools/_blindtest-key.md`、四份 `tools/_progress-*`；`agentic-research/` 的 `PRACTICE-RECORD.md`、`_kb/_blindtest-key.md`；`ecosystem/PROGRESS.md`）。**先例**：同系 Voice-Survey 公开版用路径前缀约定（`SA:`）替代绝对路径、`PROGRESS.md` 照推、只把产品侧事实列为「内部件不进公开版」。**建议口径（待点头）**：公开版沿用 `UNITS.tsv` 已有的前缀约定（`aiplus:`／`w4ai:`／`repos:`／`skills:`）替换三类本机根路径；盲测钥匙与进度件（6 件）不推，其余照推。推送配方见记忆 `work4ai-safe-push-recipe`。

## 本线坑钉版（2026-12-09～10）

1. **Write 落盘会吃掉 ` | ` 两侧空格**——种子分隔符定成裸 `|`；验证别用 awk（mawk 对 `\|` 转义处理与 gawk 不同，整行当一个字段），用 python。
2. **占位符自己会写错闭合括号**（`»` 与 `」` 混用）——正则替换漏了两处，最后按行号兜底；回填后必须 `grep -c '待回填\|«'` 归零才算完。
3. **图谱队列状态会滞后于盘上**（a-tier 109 行写 TODO／NO 而图谱文件实有）——机器口径以盘上文件为准；`graph=kg`＋`kg_path` 两列区分「队列登记」与「哪份克隆里真有」。
4. **按仓名存放的集群根不在 `org/name` 候选里**（`repos/browser-use/<name>`、`aaif-projects/repos/<name>`、`/usr-data/data1/<name>`）——漏了就表现为「有图谱却未标」「local_path 为空」。
5. **digest 里的层号「L0」会被 `kb_tool.py check` 当行锚**（报 `L0 < 1`）——层号表述不要写 `L<数字>`，写「素材层／本档／skill 层」。
6. **受测者报的「不符」先核实再改**——三处里一处是把长单元格看漏；另两处才是真缺陷。
7. **盲测基线会被「手册已在盘上」污染**——这类总汇包的基线不会失败，验收口径改用调用数与用时，并在记录里写明。
8. **并发会话同改索引文件**——Edit 前重读；计数以对方并入后的现值为准（05-侦 62、五层 373），不要用自己半小时前读到的数。
9. **rsync `--delete` 不会删接收端被 exclude 的旧文件**——工人临时件要单独 `rm`，否则镜像里一直留着。
10. **判舰队并发不能只数 `claude -p`**——那是 papers 战役的常驻 worker（父进程 `_campaign`）；Agent 工具派的子代理不在 `ps` 里显形，要数自己派了几个。
11. **抽验要专抽枚举名与数字**（N 步循环／N 元组／N 职）——工人自报「最有把握」的 15 条全对，出错的全是没被抽到的枚举类陈述（T07 五处 P0）；全量逐锚的独立审查这一道不能省。
12. **按仓名匹配的候选路径必须校验属主**——`ai-trending/skills` 被算成 13 个 `*/skills` 仓的图谱来源；用 `git remote` 的 owner 对 slug owner，多 org 根没有兜底就一律不认。
13. **别名行负责归并，删了就变成两行**（pi 的 A 档多计 1）；规范名取哪個由 cover 行先后决定。
14. **数据定稿前不派写作**——审查期间仓表重算三轮，T13 的三条 P0 全是数据过期；先把机算件定稿再写分册，能省一轮返工。
15. **digest 锚只写 digest 自己的行号**——digest 行内括号里引用的源件行号跟在 digest 路径后面就会越界（A 组 11 处）；digest 里也不要写 `L0` 这类层号（`kb_tool.py check` 会当成行锚）。
16. **审查员按规则读不了的锚（PROGRESS.md）由主会话复核**——T15 五处；受测者／审查员报的「不符」先核实再改（盲测报三处里一处是看漏长单元格）。
17. **子代理的回执可能丢**——两条 kick 之间会话空闲约 2.5 小时，kglab 工人把表写完了但回执没到；以盘上产物为准（核完整性＋抽验）后采纳，不重派。
18. **清单替工人扫目录时，别只信一张表**——仓一页清单的深资产目录按 `w4ai_unit` 扫出来，Open-AutoGLM 的深资产却在 `实战案例-*/` 不在 `w4ai_unit` 里；让工人「清单与盘上对不上时自己 `ls` 核对并在口径节声明」是必要的兜底条款。
19. **任务书里的禁词与路径规则要写到字面**——「不出现 TODO」要说明「转述源码标记也不出现那四个字母」；「路径写全」要说明「裸写 `ONBOARDING.md` 解析不到，要带 `onboarding/` 前缀」——否则机检一出就返修一轮。
20. **审查员的「源件之间口径冲突未披露」是一类独立问题**——页面把两份源件的不同说法自行调和或只取其一（anomalyco 新包数、ECC 方法数、agentgateway 的 legacy-rmcp），比锚偏行更误导；处置是加注「两源口径不一，待回源码裁决」，不要替源件下结论。
21. **「待回源码裁决」的挂起项不该攒着**——仓都在本地，几条只读命令就能定论；8 处里 5 处只是数法不同或源件漏列（101／87／92、22／49、八术语、799 行、45／40），真错的只有 2 处。裁决时**行范围要量出来再写**（类到哪一行、impl 块到哪一行），两次想当然都被下一次核对推翻；回写页面后先看字节数（多页贴着 6,800 上限，裁决句要替换旧句、不能只追加）。
22. **找消费者要全目录 grep 入口符号，不能按文件名找**——算磁带遗留数时按 `*.recorded.test.ts` 找，漏了 `bedrock-converse.test.ts` 里那组用例（初算 12／28，实为 15／25）；仓一页两份源件的 23 与 30 也都不成立。
23. **写进 skill 的每条「怎么做」都要现调工具核实**——「全部概念用 `kglab_repo` 现查」是采纳受测者建议时顺手写的，没调过工具，两轮之后才被下一个受测者发现不成立（`kglab_repo` 不列概念）；新增的操作性语句逐条跑一遍再定稿。
24. **盲测规则要精确到文件**——「不许读 `_` 开头的文件」把 skill 指引里的 `_kb/digest/` 也挡住了，与被测对象冲突；规则只挡答案钥匙与进度件。
25. **收口顺序：先 `--selftest` 再跑两个机检**——`--selftest` 会把五件产物按盘上现状重写；先跑机检读到的是旧仓表，会假 PASS（18:21 那次就是）。数字随别的线补图谱而漂移（这次是 lm-evaluation-harness 由 C 转 B），每次收口都要对一遍现行表述。
26. **关键词粗映不能当归类交付**——把条目标题按关键词映到 D 维度，「路由」把安全条目映到 D2、「组合」把 LCEL 映到 D7，噪声一眼可见；量不大时（20 页 168 条）人工判读更快更准，再用脚本断言「条目标题在页内真实存在」兜底。
27. **README 首句不能自动当定位**——38 个仓里 13 个的 README 开头是标题行、徽章位、赞助语或迁移提示；自动抽取只能当草稿，逐格看过、按原文手工取句再入表。
