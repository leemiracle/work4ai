# P2 · agent-repos 生态模式卡（2500+ 仓里反复出现的架构与工程模式）

> 状态：已完成（2026-11-27，逐节落盘）。本卡基于 /usr-data/data2/repos/agent-repos/SYNTHESIS/ 综合报告与主数据表，为 agent 方法论 D1-D14 提供生态层实证参照。全程无网络调用、无子代理、未修改任何既有文件。

## 0. 头部：数据口径与本卡回答的问题

**数据口径**（本卡开写前用 python 标准库对 TSV 现算复核，与任务书给的实测值一致）：

- 仓群范围：`/usr-data/data2/repos/agent-repos` 全部 git 仓群。主数据表 `SYNTHESIS/DATA/repos-scored.tsv` 共 **2554 行 × 14 列**（path 口径；其中同 slug（不分大小写）多行 17 组、多出 17 行——除 e2b-dev/E2B 与 e2b-dev/e2b 是两个不同仓外，其余 16 组是同一仓跨集群双 clone，如 microsoft/autogen 在 microsoft/autogen 与 repo/agent/awesome-agents/repos/autogen-ms 两处各一行、两行均 dw=TRUE_100；crewAIInc/crewAI 不属于这一类，它只有一行 TRUE_100，另有一行旧 slug joaomdmoura/crewai 是 dw=NO_DATA 的镜像行。改名仓旧 slug 镜像行另算 9 行：旧 slug 行 dw=NO_DATA 7 行——joaomdmoura/crewai、hwchase17/langchain、jerryjliu/llama_index、princeton-nlp/swe-agent、cpacker/memgpt、phidatahq/phidata、allenai/mujoco，NOT_INDEXED 1 行——csunny/DB-GPT，TRUE_100 1 行——zechenzhangAGI/AI-research-SKILLs）。
- 本卡统计口径：**tier ∈ {A,B,C} 的 2543 行**；排除 11 行不参与主题统计——tier 空值 8 行（`meta/non-git-target`，自建/非 Git 目标）与 tier=`?` 3 行（GONE/上游改名删库）。下文凡写"TSV 统计"均指此口径，条件可复算。
- 截止日期：数据快照 2026-11-09（ars2 增量重探轮）+ star 补齐终态——主数据表最后写盘 2026-11-09 20:45，2026-11-10 只改了报告文档、没有重建 scored 表。
- star 分层：A（>10k）**243** / B（>1k）**391** / C **1909**。
- 主题分类方法：`classify_join.py` 关键词规则（仓名 ×3 权重 + README 正文 ×1 + DeepWiki INDEX 减半权重），18 主题 + 1 个 meta。**已知噪声**：REPORT §2 方法注自评 cross-cutting 仓有 ±10% 噪声、§7 另列误分例；本卡实测头部仓噪声远重于此（见各节"标签噪声"——eval-safety 与 science-bio 的 A 层头部大半是误分）。
- DeepWiki 覆盖（dw 列）：TRUE_100 **1325** / NOT_INDEXED **1211** / NO_DATA 18（path 口径）。
- graph 列：`-` 2481 / 空 66 / `partial` 4 / `graph` 3——**本仓群几乎没有 understand 图谱**。因此本卡的架构证据链 = DeepWiki 章节骨架（社区文档对架构的自我描述）+ readme_head（仓的自我定位），不是代码级验证；这一点计入第 6 节局限。
- 与任务书/REPORT 的不一致处：REPORT §2 主题表的 A/B 列是 star 补齐**前**的快照，普遍低于 TSV 现值（例：agent-framework REPORT 写 A16/B30，TSV 实为 A21/B38；eval-safety REPORT A7 vs TSV A9）。本卡一律以 TSV 现算为准，凡引 REPORT 数字处单独标注。

**这张卡回答什么问题**：在 2500 多个 agent 相关仓库里，每一类项目反复出现哪些架构与工程模式——为 agent 方法论（设计维度 D1-D14）提供生态层面的实证参照：什么做法是主流共识、什么是边缘路线、什么已被社区大规模验证。

**证据强度速评**：

| 级别 | 内容 | 可信度 |
|---|---|---|
| 全量统计 | 一切标"TSV 统计"的规模/分层/语言/活跃度数字（2543 行，条件写在正文） | 高，可复算 |
| 骨架级外推 | ~14 个代表仓的 DeepWiki 章节结构（章名=该项目文档对自身架构的划分） | 中——章名成立≠实现质量成立 |
| 个案深析 | REPRESENTATIVE.md 既有深析的回收（12+ 仓），单仓结论不外推到类 | 中弱 |
| 抽样核实 | 8 个仓的 INDEX + 1-2 个核心章节页精读（第 3 节） | 局部验证 |

## 1. 主题版图精读

以下各节的规模数字全部为 TSV 现算（条件：`topic == <类名> 且 tier ∈ {A,B,C}`）。"2026 活跃"= last_commit 年份 ≥ 2026；star 中位数只在有数字 star 的行上取；语言构成为 lang1 前三名。DeepWiki 覆盖率 = 该类 dw=TRUE_100 行数 / 类内行数。REPORT §2 预告的分类噪声已逐类实测，凡引 readme_head 判身份的仓均已实际读取该列。

### 1.1 agent-framework（n=83）

**规模与分层**：A 21 / B 38 / C 24；star 中位数 2841（全 18 主题最高——本类是"中位数贵族"，头部与长尾都不极端）；2026 活跃 69 仓（83%，仅次于 coding-agent）；lang1：Python 54 / TypeScript 15 / Markdown 5；DeepWiki 覆盖 64/83 = 77%（仅次于 mcp-tools）。

**反复出现的模式**：

1. **双编排范式并存**：2026 主流框架都长出"声明式多智能体编排"与"代码优先事件驱动工作流"两个引擎——crewAI 的 Crews（自主编排，含 A2A 协议、human-in-the-loop、Agent Skills 子章）与 Flows（事件驱动，Flow Decorators / State Management and Persistence / 组合 Crews）并列成章（crewAI DeepWiki §2/§3）；langgraph 以 graph API 承担同一角色（REPRESENTATIVE §13 对照 openclaw 的消息通道）。
2. **框架向"平台/OS"叙事升级**：agno 的 DeepWiki 骨架出现 Learning Machine / AgentOS Runtime / Company OS 三级递进章（REPRESENTATIVE §16）；crewAI 是 monorepo+workspace 架构（§1.1 Workspace and Monorepo Architecture）。单循环库已经不够差异化，A 层框架竞相把自己写成平台。
3. **集成层即产品**：run-llama/llama_index 64 页骨架里 Vector Store / Embedding / Data Connectors 三章 Integrations 占据核心——本质是"LLM 数据接入的适配器矩阵"，Agent System 与 Workflow System 反而是后加层（REPRESENTATIVE §14）。langchain 家族的 LCEL 自否定史（D12 证据）说明这条路线的 API 稳定性是真实痛点（此句不出自 SYNTHESIS 原料，出处在本战役书系 `/usr-data/data2/aiplus/agentic-books/books/mastering-langchain-langgraph.md` 第 39、215、402-404 行与 `/usr-data/data2/aiplus/agentic-books/books/roadmap-agentic-ai-engineer-2026.md` 第 55 行）。
4. **harness 参考架构开源化**：deepseek-harness 把 harness 本身当产品开源——capability seam 三角色协议（Service Definition + Provider + Consumer）、surface/log-only 持久事件二分（"模型可见⟺已记录"）、agent 循环本身也是插件（ctx.agentLoop 是唯一 bundle 角色）（REPRESENTATIVE §3）。

**代表仓**（身份均经 readme_head 核实）：

| slug | star | tier | 一句话（据 readme_head / DeepWiki） |
|---|---|---|---|
| deepseek-ai/deepseek-harness | 265,969 | A | "an open-source agent harness developed by DeepSeek AI"——harness 参考架构，TypeScript 7703 文件 |
| FoundationAgents/MetaGPT | 71,076 | A | "MetaGPT: The Multi-Agent Framework"——SOP 驱动多智能体 |
| microsoft/autogen | 61,624 | A | 多智能体对话编程框架（lang1=C#；同 slug 两行是跨集群双 clone，两行均 dw=TRUE_100） |
| crewAIInc/crewAI | 60,683 | A | "Open source Multi-AI Agent orchestration"——Crews/Flows 双引擎 |
| langchain-ai/langgraph | 44,123 | A | langchain 家族的 graph 编排库（521 文件，克制的小仓） |

**标签噪声**：本类相对干净，但镜像行虚增计数（hwchase17/langchain、joaomdmoura/crewai、jerryjliu/llama_index 三个旧 slug 行 dw=NO_DATA 占位）；而正主 run-llama/llama_index 反而被分进 eval-safety（见 1.8）——机制（主会话按 `classify_join.py` 的打分式复算）：agent-framework 正则只写了 `llamaindex`、没有下划线变体，仓名 `llama_index` 命不中，只靠 README 得 1 分；DeepWiki INDEX 头 1200 字符里的 "3.7 Evaluation Framework" 让 eval-safety 得到 2 分（INDEX 命中减半计），于是居首。

### 1.2 coding-agent（n=70）

**规模与分层**：A 16 / B 9 / C 45；star 中位数 **309**（A 层 30 万级与 C 长尾并存的强双峰——16 个 A 仓贡献了本类几乎全部 star）；2026 活跃 68 仓（**97%，全 18 主题最高**——coding agent 是 2026 最活跃赛道）；lang1：**Markdown 29** / Python 14 / TypeScript 12——代码主体之外，大量"方法论与技能"以 Markdown 仓形态进入本类；DeepWiki 覆盖 38/70 = 54%。

**反复出现的模式**：

1. **方法论/技能生态化**：obra/superpowers 自我定位是 "a complete software development methodology for your coding agents, built on top of a set of composable skills"（readme_head）——coding agent 的差异点已从模型/循环层转移到技能与方法论层；其 76 页 DeepWiki 骨架里 Testing Infrastructure、Writing Implementation Plans、Using Git Worktrees 各自成章，"教用户造技能"（Creating Skills）是主价值（REPRESENTATIVE §2）。
2. **多平台安装层成为标准配置**：superpowers 骨架第 2 章 Installing on Claude Code / Cursor / OpenCode / Codex / Gemini CLI 五平台并列 + Additional Harnesses（§2.1-2.6）；Devin / Kimi / Muse 等另见 §5.8——coding agent 外围生态的跨 harness 复用已是显式工程。
3. **内核工程深水区**：codex 用 Rust 写 CLI（8745 文件）；claw-code 把 "Rust Implementation + Python Porting Workspace" 并列成章，且 Session Management and Compaction / Recovery Recipes and Branch Management 各有独立页（INDEX"附：结构清单外的页"x3 / x2）——2026 coding agent 的真战场是上下文生命周期（会话压缩、恢复配方）（REPRESENTATIVE §4）。
4. **官方生态家族化与互操作桥**：openai org 形成 codex 子生态 5 连（codex / codex-universal / codex-action / codex-security / codex-plugin-cc）；codex-plugin-cc 34,712★ 的定位是 "Use Codex from inside Claude Code"（readme_head）——跨 harness 工具桥已是独立产品形态。

**代表仓**：

| slug | star | tier | 一句话 |
|---|---|---|---|
| obra/superpowers | 308,643 | A | coding agent 的软件工程方法论+可组合技能体系（147 文件纯 Markdown） |
| openai/codex | 131,583 | A | "a coding agent from OpenAI that runs locally on your computer"（readme_head），Rust |
| cline/cline | 71,040 | A | "The open source coding agent"（VS Code 形态，TypeScript） |
| Aider-AI/aider | 49,819 | A | "AI Pair Programming"（终端 pair programmer） |
| Lum1104/Understand-Anything | 91,678 | A | "Turn any codebase, knowledge base, or docs into an interactive knowledge graph"——**误分样本**（知识图谱工具，非 coding agent） |

**标签噪声**：本类混入大量 skills/提示词集合——superpowers（方法论库）、elder-plinius/CL4R1T4S（51,843★，泄露系统提示词集合）、zarazhangrui/frontend-slides（"A coding-agent skill for creating stunning HTML presentations"，readme_head 自述为 skill）、BloopAI/vibe-kanban（kanban 工具）。lang1 首名是 Markdown 即此症状的直接证据；Understand-Anything 是最明显的误分。
### 1.3 research-agent（n=50）

**规模与分层**：A 3 / B 4 / C 43；star 中位数 **39**（长尾极重——C 层 86%）；2026 活跃 23 仓（46%，偏低——大量论文 artifact 完成即归档）；lang1：Python 35 / Markdown 8 / JSON 2；DeepWiki 覆盖 15/50 = **30%（全 18 主题最低之一，仅次于 research-artifact 7% 和 other 0%）**。

**反复出现的模式**：

1. **"深度研究/自动科研"叙事的 A 层三家垄断**：Alibaba-NLP/DeepResearch（20,090★）、SakanaAI/AI-Scientist（14,824★，"The AI Scientist"全自动科研）、langchain-ai/open_deep_research（12,680★）——A 层全部集中在"自动做研究"这一条叙事线上，没有任何 A 层仓做垂直科研工具。
2. **轻封装 MVP 形态**：local-deep-researcher 仅 18 文件（readme_head："fully local web research assistant that uses any LLM hosted by Ollama … or LMStudio"）——研究 agent 的最小可行形态就是"迭代检索-综合"循环，不需要重框架；open_deep_research 也只有 45 文件。研究 agent 的工程重心不在框架在循环设计。
3. **长尾=论文 artifact 与老工具**：C 层 43 仓里混着 allenai/mmc4（多模态数据集）、allenai/pdffigures2（论文图抽取工具，Scala 项目；主数据表只有其最后提交 2023-11 可证）、microsoft/RPG-ZeroRepo（readme_head："turns Repository Planning Graphs into a control layer for long-horizon AI coding agents"——coding agent 控制层，不是 RL 论文仓）——"research"一词同时命中"研究 agent"与"科研配套资产"两个语义，是本类噪声的根源。
4. **产品面前端成章**（跨类证据）：bytedance/deer-flow（被分进 mcp-tools，实为 deep research 框架）的 DeepWiki 前端章有 14 节——Subtasks and Subagent Tracking、Artifacts and File Display、Custom Agent Studio、Scheduled Tasks UI——研究型 agent 的"过程可视化"是独立的工程量大头。

**代表仓**：

| slug | star | tier | 一句话 |
|---|---|---|---|
| bytedance/deer-flow | 84,675 | A | DeerFlow 2.0 deep research 框架（**标签在 mcp-tools，实为本类最大仓**） |
| Alibaba-NLP/DeepResearch | 20,090 | A | 深度研究 agent（论文配套起家） |
| SakanaAI/AI-Scientist | 14,824 | A | 全自动科研 agent（端到端"做科学"） |
| langchain-ai/open_deep_research | 12,680 | A | 开源版 deep research 复刻（45 文件） |
| langchain-ai/local-deep-researcher | 9,395 | B | 全本地 web 研究 assistant（18 文件，Ollama 驱动） |

**标签噪声**：allenai/mmc4（数据集）、pdffigures2（论文图抽取）不是 agent；google-deepmind/science-skills（3,360★）与 formal-conjectures（1,339★）是 skills/数据集合而非 agent；最大错位是 deer-flow 落在 mcp-tools。

### 1.4 rag-memory（n=44）

**规模与分层**：A 6 / B 8 / C 30；star 中位数 264；2026 活跃 23 仓（52%）；lang1：Python 28 / Markdown 7 / C++ 2；DeepWiki 覆盖 24/44 = 54%。HKUDS 实验室在本类富集（REPORT §1：HKUDS 24 仓 RAG 线富集）。

**反复出现的模式**：

1. **Providers 与 Storage 双解耦层**：LightRAG 的骨架是标准模板——§3 LLM and Embedding Providers（Completion Bindings / Embedding Bindings / **Role-Specific LLM Configuration**——抽取、摘要、问答用不同模型档位）+ §4 Storage Backends（Graph / Vector / KV / Document Status 四族 + Shared Storage and Multi-Process Concurrency）。"换模型不动引擎、换存储不动逻辑"是 RAG 仓反复出现的骨架（REPRESENTATIVE §9：双解耦层是可复用的架构模式）。
2. **图谱 RAG 成为独立路线**：LightRAG（Entity and Relation Extraction / Retrieval and Query Modes 成章）与 microsoft/graphrag（readme_head 自述 "a research project that explores the functional use of graphs to form a targeted context"）——实体关系抽取+多查询模式取代纯向量检索成为可复制的模板。
3. **记忆系统单点化、文档密度倒挂**：letta（"Build stateful agents with memory that can learn and improve over time"，readme_head）是记忆方向的旗手，但其 DeepWiki 只有 4 章（Overview / Repository Structure and Migration / Governance and Legal / Glossary）——**产品重要度与文档密度倒挂**，"Repository Structure and Migration"成章本身就是改名史的印记（REPRESENTATIVE §15）；记忆本体的知识要看代码不在 wiki。
4. **实验室谱系化**：HKUDS 以 LightRAG 为轴心长出 LightRAG → RAG-Anything（24,468★，多模态封装）→ VideoRAG 的演进光谱（REPRESENTATIVE §9-11）——单一实验室用同一解耦骨架覆盖 RAG 各形态。

**代表仓**：

| slug | star | tier | 一句话 |
|---|---|---|---|
| HKUDS/LightRAG | 40,614 | A | 图谱 RAG 参考实现（Providers+Storage 双解耦） |
| microsoft/graphrag | 36,496 | A | 微软图谱 RAG 研究项目 |
| letta-ai/letta | 25,390 | A | 有状态记忆 agent 平台（前身 MemGPT；cpacker/memgpt 旧 slug 行同 star 镜像） |
| HKUDS/RAG-Anything | 24,468 | A | 多模态 RAG 封装（150 文件） |

**标签噪声**：**本类 star 头名就是误分**——jeecgboot/JeecgBoot 48,334★ 的 readme_head 是 "JeecgBoot AI低代码平台"（Vue 低代码平台，与 RAG/记忆无关），却排在 LightRAG 之前；openai/openai-quickstart-node（2,647★，JS 示例仓）也在本类。按标签读"RAG 类 star 第一"会得出完全错误的结论——这是分类噪声扭曲结论的最尖锐实例。
### 1.5 mcp-tools（n=371）

**规模与分层**：A 70 / B 110 / C 191；star 中位数 928（B 层厚实——本类是中腰部仓最多的类）；2026 活跃 303 仓（81%）；lang1：Python 156 / Markdown 59 / TypeScript 53；DeepWiki 覆盖 361/371 = **97%（异常值——DeepWiki 对 mcp/skills 生态几乎来者不拒，REPORT §2/§3.3 钉版）**。注意 REPORT §2 写 373 仓（含 meta 行），本口径 371。

**反复出现的模式**：

1. **技能=版本化指令+脚手架成为一等公民**：skills 生态三极（obra/superpowers 309k、anthropics/skills 185k、mattpocock/skills 307k——第三个 30 万级）加上 everything-claude-code（300k）——"skill"作为分发单元已是独立产品类别；各主仓把 Skills 独立成章（openclaw §5.2 Skills System、crewAI §2.7 Agent Skills、superpowers 全书）。
2. **知识库型技能仓**：everything-claude-code（299,927★，1,903 文件的多语言知识库）、ui-ux-pro-max-skill（142,580★，readme_head 显示是有官网与 release 的产品化 skill）、taste-skill（105,603★，"Anti-slop Agent Skills for premium frontends"）——skill 从"一条提示词"进化为带版本、发布、官网的产品。
3. **杂生态被"mcp/skill"关键词吸附**：本类实际是 agent 生态的杂物间——hermes-agent（agent 框架）、claw-code（coding agent）、ghidra（逆向工程框架）、deer-flow（research agent）、hello-agents（教程）全在此类。REPORT §7 承认"mcp-tools 类吸入 MCP 兼容的框架仓"，实测吸入的不止框架。
4. **收录偏好的市场信号**：97% 收录率意味着"有 MCP 接口/技能目录"的仓被知识基础设施（DeepWiki）优先服务——生态位本身获得了基础设施加权。

**代表仓**（真属于本类的）：

| slug | star | tier | 一句话 |
|---|---|---|---|
| mattpocock/skills | 306,683 | A | skills 生态三极之一（72 文件 Markdown，aihero 系） |
| affaan-m/everything-claude-code | 299,927 | A | Claude Code 全知识库（1,903 文件，多语言 README） |
| nextlevelbuilder/ui-ux-pro-max-skill | 142,580 | A | 产品化的 UI/UX 技能（带官网/release） |
| Leonxlnx/taste-skill | 105,603 | A | "Anti-slop"前端审美技能 |
| ultraworkers/claw-code | 194,966 | A | **误分样本**：Rust coding agent（见 1.2 模式 3） |

**标签噪声（最重灾区，头部半数是误分）**：NationalSecurityAgency/ghidra 98,869★（Java 逆向工程框架）、datawhalechina/hello-agents 85,312★（中文教程仓）、bytedance/deer-flow 84,675★（research agent）、nousresearch/hermes-agent 261,927★（agent 框架）、anthropics/claude-code 153,878★（coding agent）——本类 371 仓里真实"工具/MCP server"仓占比需逐仓核对 readme_head 才能确证，**类名与内容的一致性在 18 类中最差**。

### 1.6 infra-platform（n=171）

**规模与分层**：A 27 / B 21 / C 123；star 中位数 88；2026 活跃 126 仓（73%）；lang1：Python 60 / TypeScript 21 / Go 21（Go 在本类占比显著高于 agent 各类——平台工程基因）；DeepWiki 覆盖 102/171 = 59%。

**反复出现的模式**：

1. **可视化工作流编排平台**：dify 的骨架是本范式模板——System Architecture（Service Topology and Docker Compose Stack / Core Data Models / **Application Types and Execution Modes**）+ Workflow Engine and Node Execution（工作流定义与执行模型）+ Knowledge Base and RAG System（9 个子节 4.1-4.9）——LLM 应用的低代码平台（REPRESENTATIVE §7：与 openclaw 消息范式、superpowers 技能范式并列的第三范式）。
2. **服务化三件套**：dify 骨架反复出现 Docker 服务拓扑 + Celery 后台任务（§3.4 Background Task Processing with Celery）+ 存储后端配置（§3.3 Storage Backends and Vector Database Configuration）——infra 仓的"标配"是平台工程而非 agent 工程：agent 循环只是其中一个可插拔执行器。
3. **agent 自动化的常青树**：huginn 50,187★（Ruby，"Your agents are standing by."，readme_head——2013 年代起的 agent 系统）证明"编排自动化 agent"早在 LLM 之前就是成熟形态；LLM 改造的是节点智能而不是平台骨架。
4. **自托管个人助理栈**：khoj（37,899★，个人 AI 第二大脑）与 OpenHands（93,024★，软件工程 agent 平台；新旧 org 双 slug 行 A 层并存）——"self-hosted 平台"是 infra 类的稳定子生态。

**代表仓**：

| slug | star | tier | 一句话 |
|---|---|---|---|
| langgenius/dify | 159,940 | A | LLM 应用可视化编排平台（TypeScript 7,297 文件） |
| infiniflow/ragflow | 93,132 | A | RAG 引擎平台化（deep doc 解析+检索+服务） |
| All-Hands-AI/OpenHands | 93,024 | A | 软件工程 agent 平台（OpenHands/OpenHands 新 slug 行 92,213★ 镜像并存） |
| huginn/huginn | 50,187 | A | pre-LLM 时代的 agent 自动化系统（Ruby） |

**标签噪声**：x1xhlol/system-prompts-and-models-of-ai-tools 144,343★（系统提示词泄露集合）是本类 star 第二——分类器把它打进 infra-platform 靠的是 DeepWiki INDEX 头里的 identity / infrastructure 两个词（主会话按现存 INDEX 复算：INDEX 贡献 2 分、README 贡献 0；"platform" 不是 infra-platform 正则的关键词）；HKUDS/DeepTutor 57,197★（readme_head："DeepTutor: Lifelong Personalized Tutoring"）是应用不是平台。star 头部（dify 之外）与类名一致性差。
### 1.7 browser-computer-use（n=12）

**规模与分层**：A 2 / B 4 / C 6；star 中位数 1342（小而中产）；2026 活跃 8 仓（66%）；lang1：Python 5 / TypeScript 4 / Markdown 3；DeepWiki 覆盖 9/12 = 75%。**重要口径警告：本类不含 browser-use 主仓集群**——REPORT §2 注明 "browser-use 集群在别处"（该 60 仓集群在独立目录 /usr-data/data2/repos/browser-use，未进本 TSV）。本节结论只覆盖 TSV 内 12 仓。

**反复出现的模式**：

1. **官方 sample app 形态主导**：openai/openai-cua-sample-app（readme_head："Computer-use agents are AI systems that operate software to complete a task. They inspect an interface, choose an action, execute…"）——大厂把 computer use 当示范工程而非产品发布；anthropics/claude-quickstarts 同理。
2. **垂直 web agent 是真实产品形态**：AIHawk 32,415★（"The first Jobs Applier AI Web Agent"，readme_head）与 invisible_playwright（反检测浏览器自动化，带 CI tests）——browser 主题里活下来的是"垂直任务自动化"（求职申请），不是通用浏览器 agent。
3. **能力 skill 化分发**：lackeyjb/playwright-skill（3,251★，11 文件）、LambdaTest/agent-skills、testdino-hq/playwright-skill——浏览器自动化能力被打包成 agent skill 跨平台分发，与 1.5 的技能生态合流。

**代表仓**：

| slug | star | tier | 一句话 |
|---|---|---|---|
| feder-cr/Jobs_Applier_AI_Agent_AIHawk | 32,415 | A | 求职申请自动化 web agent（62 文件） |
| anthropics/claude-quickstarts | 19,052 | A | **误分样本**：Claude 快速入门示例集合 |
| feder-cr/invisible_playwright | 2,533 | B | 反检测 playwright 自动化 |
| openai/openai-cua-sample-app | 1,914 | B | OpenAI computer-use 官方示例工程 |

**标签噪声**：star 头名是 feder-cr/Jobs_Applier_AI_Agent_AIHawk（32,415★，求职申请垂直 agent）；star 第二 anthropics/claude-quickstarts（19,052★）是示例集合——命中来自 DeepWiki INDEX 头的 "2 Computer Use Demo" 章，README 零命中，与 mcp-tools、infra-platform 同为 2.0 分、按正则表先后取胜（主会话复算）；notebooklm-skill / playwright-skill 系 skill 仓。**加上 browser-use 集群缺席，本类是全表对"浏览器 agent 生态"代表性最差的一节**——真实的 browser-use 主仓（含其 2026 图谱资产）不在此数据里，本节结论不外推到 browser-use 生态。

### 1.8 eval-safety（n=195）

**规模与分层**：A 9 / B 24 / C 162；star 中位数 94；2026 活跃 105 仓（53%）；lang1：Python 119 / Markdown 28 / JSON 21；DeepWiki 覆盖 106/195 = 54%。

**反复出现的模式**：

1. **评测框架与红队扫描器是主干**：openai/evals（19,675★，readme_head 显示重心已迁向 OpenAI Dashboard 配置化评测）与 NVIDIA/garak（9,773★，"LLM vulnerability scanner…checks if an LLM can be made to fail in a way we don't want"，readme_head）——真属于本类的头部形态是"框架/扫描器"，不是 benchmark 数据。
2. **论文 benchmark artifact 密集**：C 层 162 仓大量"一论文一 benchmark"——与 D11 的"基准腐烂"证据（SWE-bench 59.4%）同构：评测资产的工程寿命普遍短于评测意图。
3. **真评测仓的 star 天花板只有 2 万级**——A 层 9 仓逐仓核对 readme_head 后，真属于评测/安全的只有 openai/evals、garak（B 层）、needle 等少数；**评测类的社区热度远低于其工程重要性**（这是生态层的结构性信号：为 agent 做质检的人远少于做 agent 的人）。

**标签噪声（A 层几乎全军覆没，逐仓实测）**：anthropics/skills 184,821★（技能仓）、run-llama/llama_index 52,856★（数据框架——任务书预告的实例一）、microsoft/JARVIS 25,523★（arXiv 2303.17580 任务规划 agent 系统——任务书预告的实例二）、stanford-oval/storm 31,747★（STORM 写作大纲 agent）、openai/chatgpt-retrieval-plugin 21,272★（检索插件）、zechenzhangAGI/AI-research-SKILLs 14,384★（skills 库）、huggingface/skills 11,236★（技能仓）。**按 star 排序读 eval-safety 头部会 100% 读错主题。**

**代表仓**（真属于本类的）：

| slug | star | tier | 一句话 |
|---|---|---|---|
| openai/evals | 19,675 | A | OpenAI 评测框架（1,717 文件 YAML 主导） |
| NVIDIA/garak | 9,773 | B | LLM 漏洞扫描器/红队工具包 |
| cactus-compute/needle | 14,397 | A | needle（本卡未读其 readme 之外的细节，身份以 TSV/分类为准，未核实） |

### 1.9 prompt-skills（n=24）

**规模与分层**：A 7 / **B 0** / C 17——B 层为零的哑铃形分布（A 层 11,945-176,611★，C 层 6-414★，中间空档）；star 中位数 108；2026 活跃 15 仓（62%）；lang1：Markdown 11 / Python 6 / TypeScript 3；DeepWiki 覆盖 11/24 = 45%。REPORT §2 记 A6（star 补齐前）。

**反复出现的模式**：

1. **提示词的产品化两极**：prompts.chat（176,611★）是全栈提示词平台——DeepWiki 13 页骨架（REPRESENTATIVE §5 口径；现存产物结构 75 页，i18n 现为第 8 章 Internationalization）含 Prompt System（提示词数据模型）/ User System（账户投票）/ Content Discovery（检索）/ Educational Content（教学分层）/ i18n / Admin System / Developer Tools & APIs——"提示词工程"已产品化为有后台、API、主题系统的完整 web 应用（REPRESENTATIVE §5）；另一极是纯集合：system_prompts_leaks（71,051★，1,760 文件 markdown）/ leaked-system-prompts（15,013★，"a collection of leaked system prompts"，readme_head）。
2. **单技能微仓**：blader/humanizer 62,389★ 只有 **4 个文件**（readme_head："A skill for Claude Code and OpenCode that removes signs of AI-generated writing"）——一个 prompt 即一个仓一个产品，边际成本趋零。
3. **泄露考古成为子文化**：leaked-system-prompts 系列把厂商系统提示词当文物收藏/对比研究——与 REA 逆向（讲透ClaudeCode-REA）从两个方向逼近同一知识："文档 vs 实证差集"。
4. **方法论对接层**：muratcankoylan/Agent-Skills-for-Context-Engineering（18,247★，readme_head："A comprehensive, open collection of Agent Skills focused on context engineering and harness engineering principles"）——本卡所属的方法论线在生态里有直接对应物。

**代表仓**：

| slug | star | tier | 一句话 |
|---|---|---|---|
| f/prompts.chat | 176,611 | A | 提示词全栈平台（非集合） |
| asgeirtj/system_prompts_leaks | 71,051 | A | 泄露系统提示词集合（1,760 文件） |
| blader/humanizer | 62,389 | A | 4 文件的单技能仓（去 AI 味写作技能） |
| muratcankoylan/Agent-Skills-for-Context-Engineering | 18,247 | A | 上下文工程/harness 工程技能集 |

**标签噪声**：microsoft/PersonalizedFL 414★（readme_head："Personalized Federated Learning Codebase"——联邦学习，与 prompt 零关系的纯误分；机制是 prompt-skills 正则里的 persona 子串命中了 "Personalized"）；allenai/acl2022-zerofewshot-tutorial 291★（2022 教程）；Orchestra-Research/AI-research-SKILLs 与 zechenzhangAGI/AI-research-SKILLs 同 star 14,384 双行（同一仓跨集群双 clone——旧 slug 的 GitHub API 现回 301 迁到 Orchestra-Research/AI-Research-SKILLs；两行均 dw=TRUE_100，却被分进 prompt-skills 与 eval-safety 两类）。

### 1.10 apps-chat（n=42）

**规模与分层**：A 7 / B 11 / C 24；star 中位数 739；2026 活跃 32 仓（76%）；lang1：Markdown 17 / Python 15 / TypeScript 6（Markdown 首名又是技能仓混入的症状）；DeepWiki 覆盖 29/42 = 69%。

**反复出现的模式**：

1. **消息基础设施化（本类最强模式）**：openclaw 393,384★ 的骨架（REPRESENTATIVE §1 写 10 页；现存产物 2026-11-19 抓取、结构 62 页）是一个完整分层：Gateway（WebSocket Protocol & RPC / Authentication & Authorization / Session & State Management / **Multi-Agent Routing** / Service Lifecycle & Diagnostics / HTTP APIs / Client SDK / TUI）→ Agent Runtime（Execution Pipeline / System Prompt & Context / Model Providers / Tools System / Commands & Auto-Reply / **Context Compaction** / Automation & Cron / ACP & Sub-Agents / **Codex & CLI Backends**）→ Messaging Channels（Channel Architecture / Platform Integrations / Policy & Access Control / Message Flow & Delivery）→ Extensions（Plugin Architecture / Skills System）→ Native Clients & Nodes。个人 agent 被装进消息基础设施（REPRESENTATIVE §1），Security 单列一章——**个人 agent 的权限模型是第一公民**。
2. **常驻化与教学关系驱动**：DeepTutor（57,197★，readme_head："DeepTutor: Lifelong Personalized Tutoring"，Partners 持久陪伴实体独立成章）与 openclaw 的常驻路线对照（教学关系驱动 vs 消息通道驱动）（REPRESENTATIVE §11）。
3. **垂直领域多智能体**：TradingAgents 118,361★（金融交易多 agent 分析）与 HKUDS/Vibe-Trading 37,923★——"多角色辩论→决策"模板在金融场景落地。
4. **技能集合混入**（与 1.5 同症）：marketingskills 57,354★（readme_head："A collection of AI agent skills focused on marketing tasks"）等——Markdown 主导即症状。

**代表仓**：

| slug | star | tier | 一句话 |
|---|---|---|---|
| openclaw/openclaw | 393,384 | A | 个人 agent 操作系统：Gateway/Runtime/Channels/Extensions/Nodes 五层（32,618 文件 TS 巨仓） |
| TauricResearch/TradingAgents | 118,361 | A | 金融交易多智能体框架（79 文件） |
| HKUDS/Vibe-Trading | 37,923 | A | AI 交易应用（HKUDS 谱系） |
| Doriandarko/claude-engineer | 11,217 | A | claude 工程师 agent（33 文件早期形态，2024-12 后停更） |

**标签噪声**：marketingskills 57,354★ / pm-skills 27,527★ / AgriciDaniel/claude-seo 24,029★ 全是技能集合而非应用；openclaw 本身"apps-chat"标签也偏窄（REPRESENTATIVE §1 称其为"apps-chat 类目下的平台"）。
### 1.11 其余主题合观（与 agent 设计弱相关的八类）

这八类占 TSV 有效行的大头（376+253+205+153+83+49+38+324 = 1481 行，58%），但与 D1-D14 的直接相关性低，合并带过；数字均为同口径 TSV 现算。

- **gpu-systems-llm（n=376，A16/B50/C310，med 86，活跃 71%，覆盖 52%）**：最大类=NVIDIA 全栈+推理引擎+CUDA/通信/编译。上游根是 huggingface/transformers（168,333★）——其 10 页骨架（REPRESENTATIVE §8 口径；现存 `/data/usershare/ai/work4ai/讲透宇宙/02-透/讲透Transformers/deepwiki/` 是 2026-11-12 再生成版，章名已不同）（Core Architecture / Model Architectures / Tokenization / Text Generation / Training / Quantization / Distributed & Parallel Inference / **Attention Backends & Kernel Integration** / Pipelines）说明 2026 版 transformers 的复杂度重心已从"模型定义"移到"推理系统集成"（REPRESENTATIVE §8）。对 agent 方法论的间接意义：D2（模型档位）的物理底座。
- **training-data（n=253，A14/B31/C208，med 130，活跃 91/253≈**36%（全表第二低，仅高于 research-artifact 的 15/83=18%）**，覆盖 52%）**：训练/微调/数据集/合成数据。活跃度倒数第二（统计表按截断口径记 35%），与论文配套仓同属"发布即归档"型。
- **awesome-learn（n=205，A21/B34/C150，med 189，活跃 52%，覆盖 52%）**：教程/清单/cookbook——generative-ai-for-beginners 122,439★ 领衔，datawhalechina/hello-agents 85,312★（被分进 mcp-tools）。清单类仓贡献了 star 通胀的主要份额。
- **multimodal（n=153，A13/B24/C116，med 214，活跃 46%，覆盖 48%）**：视觉/语音/视频/世界模型。
- **research-artifact（n=83，A0/B0/C83，med 30，活跃 18%，覆盖 **7%——结构性盲区**）**：论文配套代码。全类无一个 A/B 仓；DeepWiki 几乎不覆盖（83 仓只收 6 个，BLINDSPOTS §3）。"研究型 agent 的工程实践"在这份数据里系统性欠代表。
- **robotics-sim（n=49，A3/B11/C35，med 99，活跃 57%，覆盖 51%）**：Isaac/MuJoCo/ROS/驾驶仿真。
- **science-bio（n=38，A5/B3/C30，med 162，活跃 71%，覆盖 55%）**：蛋白/分子/生信——但 **A 层 5 仓实测只有 1 个真属于本类**（google-deepmind/alphafold 14,914★）：sst/opencode 225,657★ 与 anomalyco/opencode 223,089★ 是同一 coding 工具的改名双行（REPORT §7 承认的"opencode→science-bio"误分）、K-Dense-AI/claude-scientific-skills 56,566★ 是技能仓、qax-os/excelize 21,025★ 是 Go 的 Excel 库。**science-bio 是标签噪声比例最高的类（A 层 4/5 误分）。**
- **other（n=324，A3/B9/C312，med 19，活跃 52%，覆盖 0%）**：NVIDIA 硬件杂项+无 README 空仓—— REPORT §2 写 other 327（A0/B4，star 补齐前口径）、BLINDSPOTS §1 未收录口径 other 325，与本口径 324 的差属快照先后，覆盖 0% 意味着本类全部依赖 repo-docs 兜底（README 收割）。

**八类合观的结构性结论**：仓库收集口径是"AI×agent 大生态"而非纯 agent——真正的 agent 框架/应用约 300 仓占 12%，其余是 LLM 系统栈、多模态、评测、学习材料与学术 artifact（REPORT §2 结构性观察 1）。读这份数据时必须时刻记得：**"agent-repos"名下的仓群 88% 不是 agent 仓**。

## 2. 代表项目深析要点回收

以下全部回收自 `REPRESENTATIVE.md`（选样逻辑：A 层 star 头部 × 主题多样性 × 本轮新收录），每项压成一段（它是什么 / 架构关键词 / 对 harness 设计的意义），出处节号随文标注；本节不新增调查。

1. **openclaw/openclaw（393k★，REPRESENTATIVE §1）**——个人 agent 操作系统。架构关键词：Gateway 收口多消息通道（Telegram/Discord/WhatsApp 类）、Agent Runtime 承载循环、Nodes 常驻宿主、Messaging Channels 与 Extensions 解耦、Security 单列一章。意义：把 agent 装进消息基础设施是"个人 AI 助理常驻化"路线的代表实现；个人 agent 的权限模型被当作第一公民设计——harness 设计里安全边界与通道层是同级的架构关注点。
2. **obra/superpowers（309k★，§2）**——Claude Code 技能生态事实标准。关键词：技能=版本化指令+脚手架、Creating Skills 独立成章（主价值是教用户造技能）、Testing Infrastructure 成章（技能验收脚本化）。意义：技能生态的差异化在"可教性"与"可测性"，不在技能数量——30 万 star 竞争里的活命差异点。
3. **deepseek-ai/deepseek-harness（266k★，§3）**——agent harness 的参考架构开源。关键词：capability seam 三角色协议（Service Definition+Provider+Consumer）、surface/log-only 持久事件二分（"模型可见⟺已记录"）、agent 循环本身也是插件（ctx.agentLoop 唯一 bundle 角色）。意义：这是本仓群 harness 结构知识最富的仓（DeepWiki 现存 46 页——REPRESENTATIVE 写的 39 页是 2026-09-04 抓取的 0.1.2 旧代，现存产物为 2026-11-04 世代刷新；另 onboarding+explain 14 篇），harness-engineering skill 即蒸馏自此线；D3/D4 的可直接引用样板。
4. **ultraworkers/claw-code（195k★，§4）**——Rust 内核 coding agent + Python 移植现场。关键词：Rust Implementation 与 Python Porting Workspace 并列成章（活体移植实验记录）、Session Management and Compaction 成章、Recovery Recipes and Branch Management。意义：2026 coding agent 的真战场是上下文生命周期（压缩/恢复配方）——D3 的上下文管理维度有生态级佐证。
5. **f/prompts.chat（177k★，§5）**——提示词的应用化（而非集合化）。关键词：Prompt System（数据模型）+User System（账户/投票）+Content Discovery（检索）+Educational Content（教学分层）+i18n+Admin。意义：提示词工程已产品化为完整 web 应用；与纯集合仓（leaked-system-prompts）形成"平台 vs 集合"的两极样本。
6. **openai/codex（132k★，§6）与 anthropics/claude-code（154k★，§6）**——两大厂商 coding agent 开源本体。关键词：codex 家族 5 连（universal/action/security/plugin-cc）；claude-code 9 页骨架（REPRESENTATIVE §6 口径；现存产物已再生成——`/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透anthropics/claude-code` 56 页、`/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/anthropics__claude-code` 48 页）（Core Systems / Built-in Mods / Official Plugins / GitHub Automation / Claude Gateway）。意义：厂商 coding agent 形态差异的一手对照材料；claude-code 另有本机 REA 逆向 14 册（工具 80/权限六模式/hooks 33 事件），**文档 vs 二进制差集是独有知识**。
7. **langgenius/dify（160k★，§7）**——工作流编排平台范式。关键词：可视化工作流编排（LLM app 低代码平台）。意义：与 openclaw（消息中心）、superpowers（技能）并列的第三条平台化路线——编排范式的三选一是 D12 框架选择的生态前提。
8. **huggingface/transformers（168k★，§8）**——分层教科书级骨架。关键词：Quantization / Distributed & Parallel Inference / Attention Backends & Kernel Integration 独立成章。意义：2026 推理栈的复杂度重心在"推理系统集成"而非模型定义——agent 层的 D2（模型档位）建立在别人已工程化的底座上。
9. **HKUDS/LightRAG（40.6k★，§9）**——图谱 RAG 参考实现。关键词：Providers+Storage 双解耦层、Document Ingestion Pipeline、Native DOCX Parser。意义：双解耦是可跨项目复用的架构模式（HKUDS 系 LightRAG→MiniRAG→VideoRAG→RAG-Anything 演进光谱共用）。
10. **HKUDS/CLI-Anything（58.5k★，§10）**——自动生成 CLI 工具的 harness。关键词：7-Phase Generation Pipeline / Generated CLI Architecture / CLI-Anything Hub、内建 Claude Code 与 Codex 双平台适配。意义：生成型工具×agent 平台桥接的独特样本——生成物直接以 skill/plugin 形态进入别的 harness。
11. **HKUDS/DeepTutor（57.2k★，§11）**——常驻 AI 学伴。关键词：Intelligent Agent Modules / Knowledge and RAG System / Partners（Persistent AI Companions 独立成章）。意义：常驻路线的"教学关系驱动"变体，与 openclaw 的"消息通道驱动"对照。
12. **NationalSecurityAgency/ghidra（98.9k★，§12）**——NSA 开源的逆向工程框架（61 页 TRUE_100）。意义：方法论层的教训是"枚举完整性>收录率"（漏收比未收录更值得防）；工具层与本机 REA 互为补充。
13. **crewAIInc/crewAI（60.7k★，§13）**——双编排范式并存。关键词：Crews（自主编排）与 Flows（事件驱动）并列成章、Memory and Knowledge Systems+Observability 独立成章。意义：2026 主流框架双引擎化的代表；生产化成熟度看"记忆与可观测是否独立成章"。
14. **run-llama/llama_index（52.9k★，§14）**——集成层即产品。关键词：Vector Store/Embedding/Data Connectors 三章 Integrations 为核心，Agent System 是后加层。意义：集成面=主产品面的架构（与 transformers 对照）——选框架时"适配器矩阵"本身就是产品价值。
15. **letta-ai/letta（25.4k★，§15）**——记忆系统的最小骨架。关键词：前身 MemGPT；DeepWiki 仅 4 章（Overview/Repository Structure and Migration/Governance and Legal/Glossary），"Repository Structure and Migration"成章是改名史印记。意义：**记忆系统本体的知识要看代码而非 wiki**——重要度与文档密度倒挂的样本。
16. **agno-agi/agno（43.1k★，§16）**——框架即操作系统叙事。关键词：Learning Machine / AgentOS Runtime / Company OS 三级递进章、100 页体量全五家最深。意义：市场差异化靠叙事升级（个人→运行时→组织 OS）——框架竞争已进入"平台故事"阶段。
17. **eosphoros-ai/DB-GPT（20.3k★，§17）**——数据库×LLM 的完整分层。关键词：dbgpt-core/SMMF（模型管理）/RAG/Agent/Datasource Connectors/Next.js 前端/REST SDK 九层。意义：垂直全栈自持路线——与 llama_index 的横向集成矩阵相反的生存策略。

**横向回收（§尾小结+§13-17 五连横向）**：头部项目呈三种平台化路线（消息基础设施化 openclaw / 技能生态化 superpowers / 工作流编排化 dify）+ coding agent 内核深水区（claw-code 移植现场、claude-code Mods-Plugins、codex 家族）；A 层 agent 框架的五个差异化生存策略=平台化（crewAI/agno）、集成矩阵（llama_index）、垂直全栈（DB-GPT）、单点（letta）。

## 3. 抽样核实（8 个有 DeepWiki 原料的代表仓）

方法：每仓读 INDEX.md（章节骨架）+ 1-2 个核心章节页正文，核实第 1 节所写模式是否真的成立。结论分三档：支持 / 部分支持 / 不支持。

| # | 仓（主题） | 核了哪章 | 核实的模式 | 结论 |
|---|---|---|---|---|
| 1 | openclaw/openclaw（apps-chat） | INDEX + §4.3 Policy & Access Control + §3.6 Context Compaction | 消息基础设施化+权限第一公民 | **支持一半（验收更正）**。§4.3 成立：DM 策略四模式（pairing/allowlist/open/disabled，`channels.<provider>.dmPolicy`）、群组 allowlist+mention gating、个人助理信任模型（原文 "a single trusted operator domain per gateway instance"）把访问控制做成了通道层的一等公民；durable ingress 写的是三件事——持久化重放缓存去重（平台消息 ID / webhook event ID + 有界 TTL）、stall watchdog（claim 后超时没进入 agent-turn adoption 就中止并放回队列）、崩溃恢复清扫（启动时把死 PID 的未提交 claim 重新入队），原文只承诺 "prevent message duplication and loss during gateway restarts"，没有 "exactly-once"、"nonce"、"bot 环路保护" 字样；§3.6 的实际内容是阈值/溢出双触发的摘要式压缩、safeguard 模式（默认开启，做严格摘要审计：校验精确 identifier 与必需标题）、摘要请求超时（HTTP 408/504）时无摘要确定性提交、跨压缩边界的 prompt cache 键稳定、压缩前延迟维护（memory flush 等回复送达后）与压缩后记忆同步——没有旧摘要 re-distillation、compaction 专用更便宜模型、写事务锁、自适应分块 |
| 2 | obra/superpowers（coding-agent） | INDEX + §3.1 What Are Skills | 技能=版本化指令+脚手架 | **支持**。skill=结构化 markdown（SKILL.md+YAML frontmatter），description 字段是 CSO（Claude Search Optimization）检索面、"只写触发条件不写流程"的写作规范；技能间有依赖图（executing-plans→using-git-worktrees→systematic-debugging）；平台工具映射文件（gemini-tools.md/codex-tools.md）落地跨 harness 适配 |
| 3 | HKUDS/LightRAG（rag-memory） | INDEX + §3 LLM and Embedding Providers（§4 章名见 INDEX） | Providers+Storage 双解耦 | **支持**。§3：`lightrag/llm/` 模块化绑定层把 RAG 核心逻辑与模型实现解耦，统一 async 接口（`*_complete_if_cache`），tenacity 指数退避处理 429/超时，本地推理（Ollama/HF/LMDeploy）与云（Gemini/Zhipu/Bedrock）平级适配；INDEX 确认 §3.3 Role-Specific LLM Configuration 与 §4 四族存储后端 |
| 4 | crewAIInc/crewAI（agent-framework） | INDEX + §2 Crews: Autonomous Agent Orchestration | 双编排范式并存 | **支持**。INDEX：§2 Crews（自主编排：A2A 协议/HITL/评测/技能）与 §3 Flows（事件驱动：Flow Decorators/状态持久化/组合 Crews）并列成章；§2 正文确认 Crew/BaseAgent/Task 三抽象（Pydantic 建模，role/goal/backstory 定义 agent），§3.3 State Management and Persistence 确认 Flows 有独立状态层 |
| 5 | bytedance/deer-flow（标签 mcp-tools，实为 research-agent） | INDEX + §3.2 Harness vs App Layer | harness 分层边界 | **支持**（且超预期）。DeerFlow 后端是严格两层：`deerflow-harness` 可发布包（lead agent factory/中间件链/SubagentExecutor 带超时/SandboxProvider 抽象 local-Docker-K8s/记忆引擎）vs `app/` 层（FastAPI Gateway/鉴权/IM 集成），**硬边界规则：App 可 import Harness、Harness 禁止反向依赖**——D3 的教科书级生态样本 |
| 6 | langgenius/dify（infra-platform） | INDEX + §5 Workflow Engine and Node Execution（验收补核 §5.2、§5.6） | 可视化工作流编排平台 | **支持**。§5：工作流是图（页面写 workflow graph / graph execution，全书没有 "DAG" 字样），节点类型含 LLM 调用/HTTP 请求/代码执行；**human_input 是登记在节点工厂里的一等节点类型（§5.2 的 `DifyHumanInputNodeRuntime`、§5.6 Human Input Node and Pause-Resume Mechanism）**；有队列管理器层次（base/message_based/pipeline/workflow 四种 app_queue_manager）、状态持久化、归档恢复（restore_archived_workflow_run）；INDEX 确认 Celery 后台任务+向量库配置章 |
| 7 | ultraworkers/claw-code（标签 mcp-tools，实为 coding-agent） | INDEX + §2.10 Policy Engine, Green Contract, and Approval Tokens | 内核工程深水区（权限/验证工程化） | **支持**。声明式策略引擎（PolicyRule=条件+动作+优先级；PolicyAction 含 MergeToDev/RecoverOnce/RequireApprovalToken/Escalate）+ Green Contract 四级绿度（TargetedTests→Package→Workspace→MergeReady）+ 证据结构记录精确命令与退出码（TestCommandProvenance）+ KnownFlake 追踪 + Approval Token 可审计例外 + PolicyDecisionEvent 审计轨迹——把"何时可合并/何时须升级人工"写成了代码 |
| 8 | letta-ai/letta（rag-memory） | INDEX + §1.2 Key Concepts | 记忆系统文档密度倒挂 | **部分支持**。倒挂判断成立一半：wiki 全书仅 4 章（vs crewAI 79 页），"Repository Structure and Migration"占了 10 页中的 2 节确实是改名史印记；但 §1.2 本身质量不低——MemGPT 范式（context=RAM/外部存储=disk）、三层记忆（Core[Persona+Human]/Archival 向量库/Recall 日志）、有状态 agent（identity+memory+toolbox）、App Server 生命周期都在；缺的是实现层细节（迁移目标 letta-code 只有一节） |

**核实小结**：8 仓中 6 支持、2 部分支持、0 不支持（openclaw 一行原判"支持"，经主会话对页更正为"支持一半"）——第 1 节的模式判断没有发现反例；两个"跨类标签"仓（deer-flow/claw-code）的架构证据反而 strongest，说明标签噪声不妨碍骨架证据可用。附带两个第 1 节未写的增量发现：①dify 把 human_input 做成工作流图的一等节点（§5.2/§5.6；HITL 的平台化形态）；②openclaw 的 durable ingress 用 claim/adoption/lease+重放缓存去重+崩溃恢复清扫保证重启期间消息不丢不重（原文没有 "exactly-once" 的承诺）。

## 4. 生态 → 方法论映射表（D1-D14）

| 维度 | 生态里的典型做法 | 代表仓（slug、star、主题） | 原料出处 | 一句话启示 |
|---|---|---|---|---|
| D1 定位边界 | 先选窄 job 再扩：求职申请/金融交易/学伴等垂直 agent 是存活主体；个人助理信任模型假定"每个 gateway 实例一个可信操作者域"（a single trusted operator domain） | openclaw/openclaw 393k★ apps-chat · feder-cr/Jobs_Applier_AI_Agent_AIHawk 32k★ browser-computer-use · TauricResearch/TradingAgents 118k★ apps-chat | deepwiki openclaw §4.3；REPORT §2 结构观察；TSV 统计 | 生态里没有跑通的"通用开放域 agent"——成功者全部先收窄任务域，openclaw 的通用性靠消息常驻场景而非任务泛化 |
| D2 模型推理 | Provider 绑定层+按角色分模型：EXTRACT / KEYWORD / QUERY / VLM 四个处理角色各配一档 | HKUDS/LightRAG 40.6k★ rag-memory | LightRAG deepwiki §3.3（四角色表，引 docs/RoleSpecificLLMConfiguration.md 第 11-14 行） | 模型路由已细化到"每个功能角色一个档位"——budget 控制粒度从会话级降到函数角色级 |
| D3 Loop/Harness | harness 做成可发布包并与应用层硬隔离；Session/Compaction/Recovery 独立成章 | bytedance/deer-flow 84.7k★（标签 mcp-tools）· ultraworkers/claw-code 195k★（标签 mcp-tools）· openclaw 393k★ | deer-flow deepwiki §3.2（App 可 import Harness、反向禁止）；claw-code INDEX（Session Management and Compaction / Recovery Recipes）；REPRESENTATIVE §3/§4 | 上下文生命周期（压缩/恢复/会话管理）是 2026 竞争主战场；harness 能否独立发布=工程成熟度的分水岭 |
| D4 工具层 | 技能=可检索的版本化指令（SKILL.md+frontmatter，description 即检索面 CSO）；跨平台工具映射文件；跨 harness 桥产品 | obra/superpowers 309k★ coding-agent · mattpocock/skills 307k★ mcp-tools · openai/codex-plugin-cc 34.7k★ coding-agent | superpowers deepwiki §3.1；REPRESENTATIVE §2/§10（CLI-Anything 双平台适配）；readme_head | 工具层重心从"接多少工具"转向"技能可发现性与跨平台映射"——轻量技能格式与 MCP 预载形成成本两极 |
| D5 记忆 | 分层记忆共识：上下文内 Core（Persona/Human）+Archival 向量库+Recall 日志；压缩后做记忆同步 | letta-ai/letta 25.4k★ rag-memory · crewAI 60.7k★ agent-framework · openclaw 393k★ | letta deepwiki §1.2；crewAI INDEX（Memory and Knowledge Systems 成章）；openclaw §3.6（post-compaction memory sync 与 memory flush triggers） | 记忆三层层级是共识模板，但旗手仓 wiki 极薄——实现知识在代码不在文档，选型须读源码 |
| D6 规划分解 | 规划被做成显式技能（写计划/执行计划/调试/收尾技能链）而非框架内置；多智能体任务用 Task 对象建模 | obra/superpowers 309k★ · TauricResearch/TradingAgents 118k★ · crewAIInc/crewAI 60.7k★ | superpowers deepwiki §3.1（技能依赖图 executing-plans→worktrees→debugging→finishing）；crewAI deepwiki §2（Crew/BaseAgent/Task） | 头部项目把"计划-执行分离"从架构降维成可教可测的技能资产——流程知识以技能而非代码的形式复用 |
| D7 多agent | 双编排引擎并存：自主多智能体（Crews）与事件驱动工作流（Flows）可互组；A2A 协议进框架；自组织 mesh 在头部项目缺席 | crewAIInc/crewAI 60.7k★ · langchain-ai/langgraph 44.1k★ agent-framework | crewAI deepwiki §2/§3（Flows 可组合 Crews）；REPRESENTATIVE §13 | 2026 共识是"自主编排与确定性工作流并存互补"，不是二选一——确定性外壳包住自主内核 |
| D8 安全 | 声明式策略引擎+可审计例外令牌（Approval Token）；通道层准入策略（DM pairing/allowlist/mention gating）；Security 独立成章 | ultraworkers/claw-code 195k★ · openclaw 393k★ | claw-code deepwiki §2.10（PolicyRule/ApprovalToken/审计事件）；openclaw deepwiki §4.3 | 权限被实现为"规则+令牌+审计轨迹"三件套，强制点在通道/运行时层——提示词不是安全边界的生态级印证 |
| D9 数据底座 | 存储抽象成可换后端的四族接口（Graph/Vector/KV/DocStatus）；图谱 RAG 成独立路线；外部知识库联邦 | HKUDS/LightRAG 40.6k★ · microsoft/graphrag 36.5k★ rag-memory · langgenius/dify 160k★ infra-platform | LightRAG deepwiki INDEX §4；graphrag readme_head；dify deepwiki INDEX §4.5 External Knowledge Base Integration | "换模型不换引擎、换存储不换逻辑"的双解耦是 RAG 类可复制模板；数据接入面即产品面 |
| D10 开发流程 | Green Contract 分级验证（TargetedTests→Package→Workspace→MergeReady）+证据结构（命令+退出码+KnownFlake 登记）；技能 TDD 化验收 | ultraworkers/claw-code 195k★ · obra/superpowers 309k★ | claw-code deepwiki §2.10；superpowers deepwiki §3.1（"Test-Driven Development (TDD) model adapted for documentation"，配 1% rule） | "何时算完成"已被编码为证据对象——验证工程从纪律升级为数据结构，头部项目靠它差异化 |
| D11 评测 | 评测框架迁平台（openai/evals→Dashboard）+红队扫描器化（garak）；框架内置 agent 评测子章 | openai/evals 19.7k★ · NVIDIA/garak 9.8k★ eval-safety · crewAI（§2.6 Agent Evaluation and Testing） | TSV 统计+readme_head；crewAI deepwiki INDEX | 真评测仓 star 天花板仅 2 万级且 A 层头部全被误分仓占据——生态给评测的贡献远低于其工程重要性，方法论须主动补账 |
| D12 框架选择 | A 层框架五差异化生存（平台化/集成矩阵/垂直全栈/单点）；harness 自研并开源化成参考架构 | deepseek-ai/deepseek-harness 266k★ agent-framework · agno-agi/agno 43.1k★ · run-llama/llama_index 52.9k★（标签 eval-safety） | REPRESENTATIVE §3/§13-17 五连横向；deepseek-harness 既有深读资产 | 框架层 API 不稳定（LCEL 自否定史）推动头部玩家转向"harness 可发布包"——自研 harness 优先有生态级佐证 |
| D13 部署运维 | 消息不丢不重（claim/adoption/lease+重放缓存去重+崩溃恢复清扫）；tenacity 退避重试；Celery 队列+归档恢复；沙箱三级抽象（local/Docker/K8s） | openclaw 393k★ · HKUDS/LightRAG 40.6k★ · langgenius/dify 160k★ · bytedance/deer-flow 84.7k★ | openclaw deepwiki §4.3；LightRAG deepwiki §3；dify deepwiki INDEX §3.4；deer-flow deepwiki §3.2 | 传统分布式工程件（幂等/重试/队列/沙箱分级）在 agent 头部项目全套复现——agent 运维≈分布式系统运维 |
| D14 落地形态 | 三条被 star 验证的形态：消息基础设施常驻（openclaw）/低代码编排平台（dify）/垂直多智能体（TradingAgents）；护栏=策略引擎+绿度合同 | openclaw 393k★ · langgenius/dify 160k★ · TauricResearch/TradingAgents 118k★ | REPRESENTATIVE §1/§7/尾小结；REPORT §2 结构观察 2；claw-code §2.10 | 个人常驻、平台低代码、垂直多智能体三条路线各有 10 万级验证；护栏代码化（业务不等式→PolicyRule）是落地成熟度标志 |

## 5. 对 Agent 设计的启示（15 条）

1. **先收窄任务域再谈泛化**：2543 仓生态里没有"通用开放域 agent"的存活样本——A 层全部是垂直场景（求职/交易/学伴/coding）或平台；唯一"通用"的 openclaw 靠消息常驻场景而非任务泛化立足。（出处：§1.10、§4 D1；TSV 统计）
2. **上下文生命周期是 2026 竞争主战场**：compaction/session/recovery 在头部项目独立成章成节——阈值/溢出双触发、摘要审计（safeguard 模式校验精确 identifier 与必需标题）、摘要超时的确定性兜底、跨压缩边界的 prompt cache 键稳定、压缩前延迟维护与压缩后记忆同步，每个环节都被工程化到策略级。（出处：§3 openclaw §3.6；REPRESENTATIVE §4 claw-code）
3. **harness 能否独立发布是成熟度分水岭**：deer-flow 把 agent 运行时做成 `deerflow-harness` 可发布包并用硬 import 边界（App→Harness 单向）隔离应用层——D3 的"出错修复归属 harness 组件"在生态里已有结构化实现。（出处：§3 deer-flow §3.2）
4. **模型路由粒度已降到功能角色级**：抽取/摘要/问答/compaction 各配一档模型是标配做法——推理预算控制的单位不是"会话"而是"功能角色"。（出处：§3 LightRAG §3.3、openclaw §3.6）
5. **技能是新的复用单元**：SKILL.md（frontmatter+触发式 description）+技能间依赖图+平台工具映射，把流程知识从代码里解放成可检索、可版本化、可跨 harness 分发的资产。（出处：§3 superpowers §3.1）
6. **权限=声明式规则+可审计令牌+事件轨迹三件套**，且强制点在通道/运行时层而非提示词层——"prompt 不是安全边界"有了两个头部项目的结构印证。（出处：§3 claw-code §2.10、openclaw §4.3）
7. **"完成"被编码为证据结构**：Green Contract 四级绿度+TestCommandProvenance（精确命令+退出码）+KnownFlake 登记——验证工程从纪律升级为数据结构。（出处：§3 claw-code §2.10）
8. **双编排引擎并存是共识而非选型**：Crews（自主）与 Flows（事件驱动）互组、langgraph graph 与消息通道并列——确定性外壳包住自主内核。（出处：§3 crewAI §2/§3；REPRESENTATIVE §13）
9. **HITL 已产品化/节点化**：dify 把 human_input 做成工作流图的一等节点类型（§5.2/§5.6），openclaw 用 pairing 码把陌生人准入变成显式人工审批——人机交接处都有独立的状态与协议。（出处：§3 dify §5、openclaw §4.3）
10. **agent 消息层的可靠性工程已与传统 MQ 同级**：claim/adoption/lease 三段准入+持久化重放缓存去重+崩溃恢复清扫——消息不丢不重是常驻 agent 的地基而非优化项。（出处：§3 openclaw §4.3）
11. **双解耦（Provider×Storage）是跨类通用骨架**：RAG 仓用它换模型换存储，agent 仓用同一形态换 LLM 提供方与执行后端（SandboxProvider local/Docker/K8s 三级抽象）。（出处：§3 LightRAG §3、deer-flow §3.2）
12. **按主题标签读生态数据会系统性读错**：A 层头部误分率极高——eval-safety A 层 9 仓大半是误分、rag-memory star 头名是低代码平台、science-bio A 层 4/5 误分；任何主题切片结论必须 readme_head 抽验。（出处：§1.4/§1.8/§1.11 实测；REPORT §7）
13. **评测是生态的结构性欠账**：真评测仓 star 天花板 2 万级、框架仓的评测只是一子章——做 agent 的人群远大于测 agent 的人群，评测方法论的边际价值因此更高。（出处：§1.8；TSV 统计）
14. **知识基础设施按社区热度加权，长尾只能自救**：mcp/skills 收录 97% vs research-artifact 7%——生态的集体记忆偏向已热门者，个人仓与论文仓的知识资产必须自建（understand 图谱/repo-docs 兜底）。（出处：REPORT §3.3；BLINDSPOTS §3）
15. **star 是热度不是质量**：清单/教程/泄露集合仓贡献了 star 通胀的主体（hello-agents 85k、prompts 集合 176k），方法论引用生态证据时应优先骨架证据而非 star 排名。（出处：§1.5/§1.9；TSV 统计）

## 6. 盲区与局限

**BLINDSPOTS.md 要点回收**（未收录≠无知识的三层分流之外）：

1. 1214 未收录 = 全判定仓的 47.9%；缺口几乎纯是 C 层长尾（star 分层单调）；主体是**大 org 的长尾仓**而非个人散仓（NVIDIA 362 / allenai 296 / google-deepmind 214；org≤2 仓的个人户仅 6%）。
2. **活跃≠被收录**：未收录仓中 45%（552 仓）2026 年仍活跃——收录看社区可见度（star/引用/讨论），不看 git 活性。
3. 规模上 59% 是 <50 文件小仓（论文配套/脚本/示例），但也有 189 个 200+ 文件中型仓被漏。
4. **research-artifact 覆盖率 7% 是结构性盲区**：83 仓只收 6——"一论文一仓、README 短、无文档站"的形态天然不被自动索引服务；allenai/google-deepmind 是重灾区。研究型 agent 的工程实践在这份数据里欠代表。
5. 收录转化率 ~0.04%/天（11 天窗口 0.41%）；短窗（<1 周）重探零收益，2-4 周一轮合理；匿名触发索引经三轮证伪。
6. B 层缺口 15+A 层 3（e2b/privateGPT/swe-agent，BLINDSPOTS §2 口径）已 repo-docs 兜底。主数据表 A 层 243 行按 dw 列分解 = TRUE_100 234 + 旧 slug 镜像行 NO_DATA 6 + NOT_INDEXED 3（csunny/DB-GPT、e2b-dev/e2b、imartinez/privateGPT）；卡面原写"deepwiki 240 + repo-docs 3"不成立，已更正。

**本卡自己的证据边界**：

1. **章节骨架≠实现质量**：DeepWiki 是社区生成的文档视图，可能滞后于代码、也可能把愿景写成现实；本卡的模式判断止步于"骨架成立"，未逐仓核对源码。
2. **零代码级验证**：graph 列 2543 行里只有 7 行非 `-`/空（graph 3 + partial 4）——本仓群没有 understand 图谱资产可用，D 级映射的"实现质量"一栏整体缺证。
3. **抽样核实只覆盖 8 仓 × 1-2 章**：模式外推到全类的置信度有限（如"双解耦是 RAG 类通用骨架"基于 LightRAG 骨架+REPRESENTATIVE 摘要，未验证 C 层 30 仓是否同构）。
4. **研究型 agent 欠代表**（research-artifact 7% + research-agent 类覆盖 30%）：第 1.3 节的"轻封装 MVP"结论主要来自 langchain 家族两家，对学术实现的外推要打折。
5. **国产仓深析薄**：REPRESENTATIVE 深析样本里国产只有 deepseek-harness 一家（openJiuwen swarm 26 仓、datawhalechina 等未入选深析）——国产 agent 生态的架构多样性在本卡欠代表。
6. **star 口径**：2026-10~11 快照；清单/教程/泄露类仓的 star 通胀未剔除，按 star 加权的任何结论都偏"社区热度"。
7. **n_files 是工作树实存计数**（depth≤6、剪 node_modules），与 git tracked 口径有差（REPORT §7.3）；本卡引用 n_files 仅作体量参考。
8. **主题标签噪声未全量清洗**：本卡只在 A 层头部与代表仓做了 readme_head 抽验（约 60 仓），C 层 1909 仓的标签一致性未验——按主题统计的 C 层数字含系统性噪声。

## 7. 未覆盖项清单

1. **browser-use 主仓集群**（60 仓，独立目录 /usr-data/data2/repos/browser-use，不在本 TSV）——浏览器 agent 生态最有代表性的部分整体缺席，§1.7 结论不外推到它。
2. **graph 列 7 个非空仓的 understand 图谱**（graph 3 + partial 4）未读——仓群内仅有的代码级资产未纳入本卡。
3. **未收录仓里的 research-artifact 83 仓（BLINDSPOTS §3）与未收录仓中 2026 年仍活跃的 552 仓（BLINDSPOTS §1）**的 repo-docs 兜底产物未抽样深读——研究型与长尾 agent 的工程实践未覆盖。
4. **cactus-compute/needle**（eval-safety A 层 14.4k★）只核了分类标签，readme 之外的架构细节未核实（卡内已标"未核实"）。
5. **claude-code 的 REA 逆向 14 册资产**（工具 80/权限六模式/hooks 33 事件）未与本卡交叉比对——只回收了 REPRESENTATIVE §6 的结论；"文档 vs 二进制差集"可以做但未做。
6. **八类弱相关主题**（gpu-systems-llm/training-data/awesome-learn/multimodal/research-artifact/robotics-sim/science-bio/other，合计 1481 仓）只做合观带过，未逐类精读。
7. **HKUDS 其余 A 层仓**（OpenHarness 16.2k★ / DeepCode 16.8k★ / AutoSwarm 等）未进代表深析——OpenHarness 这个仓名与本方法论线直接相关，值得后续单读。
8. **改名仓 5 新家的深读**只回收 REPRESENTATIVE §13-17 摘要，未读其 DeepWiki 章节正文（crewAI 79 页/agno 100 页只用了骨架清单）。
9. star 数为 2026-10~11 快照，未随时间序列分析（增长率/增速与架构模式的相关性未做）。
10. 主题分类的 **C 层标签一致性**未验（见 §6 边界 8）——需要时按 classify_join.py 规则复算或逐仓 readme_head 清洗。

## 验收记录（主会话 glm-5.4，2026-11-27）

**验收做法**：①纪律——工人 transcript 只读盘、无网络调用、无子代理、只写本卡一个文件；②数字——主会话用 python 标准库对 `/usr-data/data2/repos/agent-repos/SYNTHESIS/DATA/repos-scored.tsv`（2554 行，最后写盘 2026-11-09 20:45）现算 18 个主题类的规模、分层、中位 star、2026 活跃、语言与 DeepWiki 覆盖，与第 1 节各节统计逐格一致；卡内点名的约 100 个仓的 star、层级、主题逐个查表一致；第 2 节回收自 REPORT、REPRESENTATIVE、BLINDSPOTS 的数字回原文核对；③引语——英文引号引语 30 条逐条回到 readme_head、三份报告与样本页原文，不逐字的已在正文改掉；④骨架——17 个样本仓的 DeepWiki 章节页逐个对页；⑤机制——按 `/usr-data/data2/repos/agent-repos/SYNTHESIS/DATA/classify_join.py` 的打分式（仓名每词 3 分封顶 9、README 每词 1 分封顶 8、DeepWiki INDEX 头每词 0.5 分封顶 4，平分按正则表先后）复算了被点名的"标签噪声"仓。

**主要发现**：第 3 节 openclaw 一行把页里没有的机制写成了有。`/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/openclaw__openclaw/deepwiki/4.3-policy-access-control.md`（第 92、269-271 行）没有 "exactly-once"、"nonce"、"bot 环路保护"，写的是重放缓存去重、stall watchdog、崩溃恢复清扫；`/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/openclaw__openclaw/deepwiki/3.6-context-compaction.md`（第 139、175-176、184、219、231-232 行）没有旧摘要 re-distillation、compaction 专用更便宜模型、写事务锁、自适应分块，写的是 safeguard 摘要审计、超时兜底、prompt cache 键稳定、延迟 memory flush 与压缩后记忆同步。由它派生的 D2、D5、D13 三行与启示 2、10 一并更正，该行由"支持"降为"支持一半"，核实小结由 7+1 改为 6+2。

**就地更正 43 处**（头部 3、第 1 节 21、第 2 节 3、第 3 节 5、第 4 节 6、第 5 节 3、第 6 节 1、第 7 节 1；只换不成立或不精确的表述，结构与论点不动）：

1. 头部三行：同 slug（不分大小写）多行 17 组、多出 17 行，其中 16 组是同一仓跨集群双 clone、两行均 dw=TRUE_100，e2b-dev/E2B 与 e2b-dev/e2b 是两个不同仓；改名仓旧 slug 镜像行另算 9 行；scoring 表最后写盘是 2026-11-09 20:45，2026-11-10 只改了报告文档；±10% 出自 `/usr-data/data2/repos/agent-repos/SYNTHESIS/REPORT.md` 第 42 行的方法注，第 117 行起才列误分例。
2. 第 1 节 21 处。分类机制写准了四个：run-llama/llama_index 被分进 eval-safety，是因为 agent-framework 正则只写了 llamaindex、仓名 llama_index 命不中，而 DeepWiki INDEX 头里的 "3.7 Evaluation Framework" 给了 eval-safety 2 分；x1xhlol/system-prompts-and-models-of-ai-tools 进 infra-platform 靠的是 INDEX 头里的 identity / infrastructure（README 0 分，"platform" 不是该类关键词）；anthropics/claude-quickstarts 的命中来自 DeepWiki INDEX 头的 "2 Computer Use Demo" 章（README 0 分，与 mcp-tools、infra-platform 同为 2.0 分，按正则表先后取胜；INDEX 见 `/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透anthropics/claude-quickstarts/deepwiki/INDEX.md`）；microsoft/PersonalizedFL 是 prompt-skills 正则里的 persona 子串命中了 "Personalized"。其余是引语逐字化（local-deep-researcher、muratcankoylan/Agent-Skills-for-Context-Engineering 各一处，HKUDS/DeepTutor 的 readme_head 两处）、页数口径三处（REPRESENTATIVE 是 2026-11-10 的快照：openclaw 写 10 页而现存产物结构 62 页、prompts.chat 写 13 页而现存 75 页、transformers 的现存产物 2026-11-12 再生成且章名已变——正文三处都标明口径）、letta 四章写全名、dify 第 4 章 Knowledge Base and RAG System 是 9 个子节（卡面写 8）、allenai/pdffigures2 的起始年份不可证、microsoft/RPG-ZeroRepo 是 coding agent 控制层不是 RL 论文仓、prompt-skills 的 star 区间、training-data 活跃度是全表第二低（91/253，最低的是 research-artifact 15/83）、other 325 与 327 分属 BLINDSPOTS 未收录口径与 REPORT star 补齐前口径、superpowers 的 Devin / Kimi / Muse 在第 5.8 节、claw-code 两个专题是结构清单外的独立页、microsoft/autogen 双行两行都是 TRUE_100、AI-research-SKILLs 双行是同一仓（GitHub API 对旧 slug 回 301，主会话 2026-11-27 直连核对）、browser-computer-use 的 star 头名是 feder-cr/Jobs_Applier_AI_Agent_AIHawk、langchain LCEL 一句补了书系出处指针。
3. 第 2 节 3 处：deepseek-harness 现存 DeepWiki 是 46 页（REPRESENTATIVE 的 39 页是 2026-09-04 的 0.1.2 旧代，现存产物 2026-11-04 刷新）；claude-code 标明 REPRESENTATIVE 口径（现存两份产物 56 页、48 页）；letta 四章写全名。
4. 第 3 节 5 处：openclaw 行按上文更正；dify 行——wiki 全书没有 "DAG" 字样（页面写 workflow graph / graph execution），human_input 的证据补到第 5.2 节的节点工厂（DifyHumanInputNodeRuntime）与第 5.6 节 Human Input Node and Pause-Resume Mechanism，出处 `/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Agent/langgenius_dify/deepwiki/5-workflow-engine-and-node-execution.md` 第 152 行；核实小结改为 6 支持 + 2 部分支持。
5. 第 4 节 6 处：D1 行把 openclaw 信任模型改回原文语义（a single trusted operator domain per gateway instance）；D2 行去掉 openclaw，LightRAG 写实为 EXTRACT / KEYWORD / QUERY / VLM 四个处理角色（`/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透HKUDS/LightRAG/deepwiki/3.3-role-specific-llm-configuration.md` 的四角色表）；D5、D13 行随 openclaw 更正；D10 行的 superpowers 引语改为原文（第 3.1 节写的是 "Test-Driven Development (TDD) model adapted for documentation" 与 1% rule，该仓 wiki 没有 "Pressure-tested with TDD"）。
6. 第 5 节 3 处：启示 2、10 随 openclaw 更正；启示 9 的 "DAG" 改为工作流图。
7. 第 6、7 节 2 处：A 层 243 行按 dw 列是 TRUE_100 234 + NO_DATA 6 + NOT_INDEXED 3，卡面的 "deepwiki 240 + repo-docs 3" 不成立；research-artifact 83 仓与 2026 活跃 552 仓都是 BLINDSPOTS 的未收录仓口径（`/usr-data/data2/repos/agent-repos/SYNTHESIS/BLINDSPOTS.md` 第 30、14 行）。

**篇幅**：去锚正文（不计空格、去围栏代码块、去行号锚）验收前 34,179 字符、汉字 8,832，任务书写 12,000-18,000 字，超出约 2.8 倍；超出部分是逐仓证据与统计表、不是注水，按全量档现状收，不删。

**未核实而保留**：huginn "2013 年代起"（通识，主数据表没有首次提交年份）；khoj "个人 AI 第二大脑"（readme_head 只有 logo 行）；claw-code 的 "Rust Implementation + Python Porting Workspace" 是两个章名并写。

**验收后状态**：P2 ✅（已验收，含上述更正）。
