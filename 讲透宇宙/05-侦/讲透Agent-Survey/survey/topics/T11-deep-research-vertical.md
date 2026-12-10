# T11 · Deep Research 与垂直领域 agent（agent 知识分册）

> **一句话定位**：把调研变成 agent 闭环工作流的 Deep Research 线＋金融/科研/教育等垂直落地。本机十二层 L11垂直领域 共 18 仓（A 0／B 4／C 14）——没有深研档仓，资产集中在 deer-flow/TradingAgents/Alibaba-NLP DeepResearch/open_deep_research 四份图谱＋讲透 DeepResearch 教程（立项态）＋两个实战案例（性能优化 Agent、Prover 数学 Agent）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **定位一句话**：Deep Research＝多跳检索×迭代推理×证据管理×综合成文；「RAG 的尽头是 Agent，Agent 的落地形态是 Deep Research」——检索-推理-写作三件套的第一次工业级整合（`work4ai/讲透宇宙/01-学/讲透Agent/讲透DeepResearch/README.md L3、L19`）。
- **它防的陷阱**：把调研当一次性问答——单轮 RAG 在开放性调研任务上有极限；被多跳、证据互相矛盾、需全局综合三件事攻破（同上 `L13-L15`）。
- **80 系统综述骨架可用**：基础模型/工具利用/任务规划/知识综合四维×单体/流水线/多agent/混合四架构（arXiv:2506.12594），另有 2506.18096 的 static/dynamic workflow 二分（同上 `L28`）。
- **失败四模式**：引用幻觉（头号失败模式）/来源偏差/过度检索/过早收敛；基准谱系 GAIA/BrowseComp/HLE，且 2506.18096 对基准本身有批评（外部知识受限/顺序执行低效/指标错位）（同上 `L31-L32`）。
- **核心洞察（假说态）**：Deep Research 不是「更大的 RAG」而是「带工作记忆的调研循环」——差异化全在把笔记/大纲/证据卡外化；四架构选型＝在一致性/可复现/并行/灵活四轴上选妥协点（同上 `L69-L71`）。注意该系列是 2026-08-17 立项、README 落「目录宪法」8 章（同上 `L77、L23-L34`），本目录当前只有 README 落盘，章节未建成。
- **deer-flow 架构勘误（源码级）**：双进程＝FastAPI gateway＋LangGraph Server harness；harness 核心是 langchain create_agent＋11 环 AgentMiddleware 栈＋subagents，**不是**旧版 LangGraph planner/researcher/reporter 流水线——上游 README 残留旧叙事（`work4ai/讲透宇宙/01-学/讲透Agent/讲透agent-projects/deer-flow/README.md L16-L17`）。
- **deer-flow 文档三方代差**：中间件计数 README 9 vs CLAUDE.md 10 vs 磁盘 11；README/CONTRIBUTING 仍写旧布局——**CLAUDE.md 是唯一当代准确文档**（同上 `L20`）。
- **deer-flow 两个死规格/口径实例**：generate_spreadsheet SKILL.md 称 26 图但 CHART_TYPE_MAP 仅 25 键、调用必败；skills「13 技能」口径实为 17 个（磁盘实证）（同上 `L22、L28`）。
- **垂直行业落地铁律（方法论侧）**：行业形态各有先例——helpdesk 走 check→redact→route；autonomous ops＝runbook 状态机＋内置刹车（LLM 拿不到钥匙）；零售按业务节律做多时钟架构（战术层按周、实时层按小时）；研究者工作站是合法极小形态，不为叙事升级为平台（`aiplus/agentic-books/AGENT-METHODOLOGY.md L286、L296`）。
- **可验证垂直场景的经验**：性能优化是可验证性最强的 agent 场景（编译/数值/跑分三重裁判全机器可判、毫秒级反馈、零标注成本），但「可验证性最强＝Goodhart 风险最高，一体两面」；PerfAgent 六层全链路（感知→诊断→决策→执行→裁判→记忆）经 154 次真评估验收（`work4ai/讲透宇宙/01-学/讲透Agent/实战案例-性能优化Agent/README.md L4、L136、L18-L19`）。
- **数学域实战**：Prover-V2 逆向蒸馏——MiniF2F-test 88.9%（Pass@8192，SOTA）、PutnamBench 49/658；十条规律之首 R1：**难度在跨度（一步要跨多远）不在深度（要跨多少步）**，7B 端到端证不出、拆成小跨度子目标后就能证出（`work4ai/讲透宇宙/01-学/讲透Agent/实战案例-Prover数学Agent/README.md L7、L14-L16`）。

## 2 · 关键仓（18 个，数据取自 REPOS.tsv）

筛选：`layer12=L11垂直领域`（18 仓全列）。

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| TauricResearch/TradingAgents | 122355 | B | 多 agent 交易研究框架 | 讲透agent-projects/TradingAgents（图谱 189n/416e 在仓内）＋讲透Finance 镜像 |
| bytedance/deer-flow | 85296 | B | 字节 Deep Research 框架（DR 起家 harness） | 讲透agent-projects/deer-flow（onboarding＋explain 12 篇） |
| ZhuLinsen/daily_stock_analysis | 71134 | C | 每日个股研报生成 | 仅 DeepWiki：讲透agent-projects/daily_stock_analysis |
| sansan0/TrendRadar | 63615 | C | 热点趋势聚合监控 | 仅 DeepWiki：讲透Agent/sansan0_TrendRadar |
| HKUDS/DeepTutor | 58733 | C | 深度辅导教育 agent | 仅 DeepWiki：讲透AI-10K/HKUDS__DeepTutor |
| HKUDS/Vibe-Trading | 38124 | C | 交互式交易研究 | 仅 DeepWiki：讲透AI-10K/HKUDS__Vibe-Trading |
| Fincept-Corporation/FinceptTerminal | 33750 | C | 金融数据终端 | 仅 DeepWiki：讲透Finance/Fincept-Corporation_FinceptTerminal |
| feder-cr/Jobs_Applier_AI_Agent | 32501 | C | 求职申请自动化 | 仅 DeepWiki：讲透Agent/feder-cr_Jobs_Applier_AI_Agent |
| assafelovic/gpt-researcher | 30659 | C | 最流行开源 DR 之一 | 仅 DeepWiki：讲透AgentEco/assafelovic_gpt-researcher |
| virattt/dexter | 27828 | C | 财报分析 agent | 仅 DeepWiki：讲透Agent/virattt_dexter |
| RasaHQ/rasa | 21384 | C | 对话机器人老平台 | 仅 DeepWiki：讲透Agent/RasaHQ_rasa |
| Alibaba-NLP/DeepResearch | 20138 | B | 阿里 DeepResearch 实现 | 讲透agent-projects/DeepResearch（图谱 500n/856e） |
| dzhng/deep-research | 19894 | C | 轻量 DR CLI | 仅 DeepWiki：讲透Agent/dzhng_deep-research |
| emcie-co/parlant | 18334 | C | 行为契约对话引擎 | 仅 DeepWiki：讲透AI-10K/emcie-co__parlant |
| microsoft/RD-Agent | 15358 | C | 微软研发自动化 agent | 仅 DeepWiki：讲透AI-10K/microsoft__RD-Agent |
| botpress/botpress | 14995 | C | 对话平台 | 仅 DeepWiki：讲透AgentEco/botpress_botpress |
| aiming-lab/AutoResearchClaw | 14864 | C | 自动科研 claw | 仅 DeepWiki：讲透AI-10K/aiming-lab__AutoResearchClaw |
| langchain-ai/open_deep_research | 12676 | B | LangChain 官方 DR 参考实现 | 讲透AI-10K/langchain-ai__open_deep_research（图谱 194n/373e） |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：理解 DR 是什么 | `讲透Agent/讲透DeepResearch/README.md`（00→01 路线） | 三问＋一句话＋四维四架构骨架，一页入门 |
| 动手：自己搭一个 DR | 同上 README「想自己搭一个」分流（02→03→06→07） | 检索-推理协同→笔记证据→最小回路→选型的既定路线 |
| 评测/采购 DR 系统 | 同上 README 01→05→07 路线 | 四架构＋失败四模式＋开源/商业横评 |
| 深挖：DR 框架真实内部 | `讲透agent-projects/deer-flow/explain/01-lead-agent装配.md`＋`02-中间件栈全景.md` | 11 环中间件栈精讲，纠正 README 旧叙事 |
| 做 agent 评测链 | `讲透agent-projects/deer-flow/explain/11-chart与评测深读.md` | analyzer/grader/comparator 三件套＋反幻觉闸门 |
| 学垂直落地形态 | `AGENT-METHODOLOGY.md §2 D14`（L282-L296） | helpdesk/ops/零售多时钟/极小形态的行业铁律 |
| 学可验证垂直场景 | `实战案例-性能优化Agent/README.md`＋`04-全链路PerfAgent设计.md` | 三重裁判＋六层架构＋154 次真评估 |
| 学数学/科研 agent | `实战案例-Prover数学Agent/README.md` | 十条可操作规律（递归分解/ZPD 策展/一致性奖励） |

## 4 · 未决与盲区

- **L11 层 A 档为 0**：18 仓里深研 0、图谱 4、知识层 14（`STATS.md L42`）——垂直领域没有一份源码级审计卡或能力卡。
- **教程是立项态**：讲透DeepResearch 只有 README（目录宪法＋假说），00–07 章未落盘（README `L23-L34、L69-L71`）；「带工作记忆的调研循环」仍标「待章节验证」。
- **最流行的 gpt-researcher 只有知识层**：图谱未建（`LAYERS.md L236`）；RD-Agent、daily_stock_analysis 同样停知识层（同上 `L230、L242`）。
- **deer-flow 是单夜全链快照**：图谱 fingerprints 258 文件@76803b8（`讲透agent-projects/deer-flow/README.md L8`），上游滚动快须重校。
- **主题标签噪声**：18 层是关键词规则分类，rasa/botpress 这类对话平台混进垂直层——单仓标签建议看 README 原文（`repos/agent-repos/SYNTHESIS/REPORT.md L117`）。
- **实战案例的引语多为 2026-08 websearch 快照**：性能优化案例生成于 2026-08-24、引用全部来自当日一手结果（案例 README `L7`），时效敏感。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（`layer12=L11垂直领域`，18 仓全列）、`STATS.md`（12 层表 L42）、`LAYERS.md`（L11 段 L224-L245）。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。本页未用 digest 锚。
- 转述声明：结论转述自上述源件，未重跑任何基准；C 档仓定位转述自 DeepWiki 知识层。
