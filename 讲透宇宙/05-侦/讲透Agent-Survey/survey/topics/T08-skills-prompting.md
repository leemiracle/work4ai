# T08 · Skills 与提示词工程（agent 知识分册）

> **一句话定位**：prompt 的两个进化方向——向上变成「可版本控制、可分层加载、可跨 40+ 工具携带的程序性知识包」（Skills），向旁变成有后台与 API 的全栈平台（prompts.chat）；本机资产＝讲透Skills 九章知识站（每知识点配可跑实验）＋superpowers／ECC／prompts.chat 三深研＋泄露语料四仓 DeepWiki 基座。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **Skill 是 prompt 的进化形态不是打包**：`SKILL.md` 2025-10 诞生、一年膨胀到 11,492 仓（GitHub topic:skills 实测）；定义＝可版本控制、可分层加载、可跨 40+ 工具携带的「程序性知识包」（`讲透宇宙/01-学/讲透Agent/讲透Skills/README.md L3、L117`）。
- **杀手锏是渐进披露不是「写得好」**：三层加载——常驻上下文的只有 ~100 token 的 name+description，<5000 token 正文只在触发时装载，scripts/ 可不进上下文直接执行；装 100 个 skill 的固定代价 ≈ 装一个长 system prompt（`讲透Skills/README.md L15、L102`）；与 D4 主表的 skill 式懒加载（frontmatter 常驻约 100-200 tokens）互证（`AGENT-METHODOLOGY.md §2 D4 L128-132`）。
- **description 是唯一检索键，且模型天然「欠触发」**：官方 skill-creator 的解法反直觉——描述要写得 pushy（主动列举应触发的场合）；优化 eval 里最有价值的是 near-miss 负例（看着像但不该触发的 query）（`讲透Skills/README.md L103`）。
- **skill 装多了有 context rot 代价**（microsoft 官方警告同向），E2 实验用 token 账本量化三层加载到底省多少、全量装载的 rot 代价（`讲透Skills/README.md L34、L80`）。
- **披露策略要按三变量选**：工具数量×上下文预算×审计需求——skill 式懒加载／MCP 全量预载（反例：5 个 server 可达 50,000 tokens）／白名单动词薄客户端三备选各有适用面（`AGENT-METHODOLOGY.md §2 D4 L128-132`）。
- **「写 skill」正在从手艺变成学科**：自动优化三层工具栈（官方 skill-creator／trigger eval 优化／学术 MCE）；北大 MCE（arXiv 2601.21557）让 meta-agent 用 agentic crossover 自动进化 skills，5 域实测相对 SOTA +5.6~53.8%；Agent Harness Engineering Survey（CMU 等 8 校，2026）把 static skills 列为 harness 工程正式分支（`讲透Skills/README.md L20、L104`）。
- **superpowers（309k★）是技能生态的事实标准**：Creating Skills 独立成章说明其主价值是教用户造技能而非自带技能；Testing Infrastructure 成章（技能验收脚本化）是它在 30 万 star 竞争里的差异点；与 anthropics/skills、mattpocock/skills 构成 skills 三极，直接喂饱了 mcp-tools 主题 97% 的 DeepWiki 收录率（`SYNTHESIS/REPRESENTATIVE.md L11-15`）。
- **prompts.chat 代表提示词的「应用化」而非「集合化」**：177k★ 全栈提示词平台——Prompt System（数据模型）＋User System（账户/投票）＋Content Discovery＋Educational Content＋i18n＋Admin，与纯集合仓 leaked-system-prompts 形成对照；骨架证明提示词工程已产品化为完整 web 应用（`SYNTHESIS/REPRESENTATIVE.md L27-31`）。
- **泄露系统提示词是 prompt 工程的一手语料**：CL4R1T4S 14 页／jujumilk3 leaked-system-prompts 28 页／f/prompts.chat 75 页／asgeirtj system_prompts_leaks 35 页，四仓 DeepWiki 全 100%（`讲透宇宙/05-侦/讲透prompt/README.md L3、L7-10`）。
- **prompt engineering 已改名让位**：2025 年 Karpathy／Anthropic／Cognition 工程师不约而同改口「做的是 context engineering」；实测 user query 只占深度研究 agent 窗口的 1.0%，3 个工具的 JSON schema（238 tok）比 4 轮对话历史（135 tok）还贵（`讲透宇宙/01-学/讲透Agent/讲透Context/00-开场白.md L7-16、L24-36`）——提示词优化的杠杆在系统性上下文预算学（详见 T03 分册）。

## 2 · 关键仓（19 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| obra/superpowers | 308643 | B | Claude Code 技能生态事实标准：造技能＋验收脚本化（`SYNTHESIS/REPRESENTATIVE.md L11-15`） | 讲透AgentEco/obra_superpowers |
| mattpocock/skills | 306683 | B | skills 三极之一（`SYNTHESIS/REPRESENTATIVE.md L15`）；仅图谱层，未读 | 讲透AI-10K/mattpocock__skills |
| affaan-m/ECC | 302119 | A | everything-claude-code：图谱 1836n/2770e/16 层＋25 条能力卡（`CAPABILITY-INDEX.md L12`） | 讲透Understand队列/ECC |
| anthropics/skills | 193813 | B | Anthropic 官方技能仓（三极之一）；仅图谱层，未读 | 讲透anthropics/skills |
| f/prompts.chat | 176611 | A | 提示词应用化全栈平台：图谱 2176n/5025e/16 层＋25 条能力卡（`CAPABILITY-INDEX.md L19`） | 讲透prompt/prompts.chat |
| x1xhlol/system-prompts-and-models-of-ai-tools | 144640 | B | AI 工具系统提示词集合；仅图谱层，未读 | 讲透ai-trending/system-prompts-and-models-of-ai-tools |
| Shubhamsaboo/awesome-llm-apps | 144531 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/Shubhamsaboo_awesome-llm-apps |
| addyosmani/agent-skills | 116825 | B | 仅图谱层，未读 | 讲透ai-trending/agent-skills |
| datawhalechina/hello-agents | 86879 | C | 中文 agent 教程；仅知识层，未读 | 讲透agent-projects/hello-agents |
| dair-ai/Prompt-Engineering-Guide | 80024 | C | 提示词工程指南母仓；仅知识层，未读 | 仅 DeepWiki：讲透Agent/dair-ai_Prompt-Engineering-Guide |
| microsoft/ai-agents-for-beginners | 79526 | C | 微软 agent 入门课；仅知识层，未读 | 仅 DeepWiki：讲透Agent/microsoft_ai-agents-for-beginners |
| ComposioHQ/awesome-claude-skills | 79371 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/ComposioHQ_awesome-claude-skills |
| hesreallyhim/awesome-claude-code | 57891 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/hesreallyhim_awesome-claude-code |
| github/awesome-copilot | 41099 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/github_awesome-copilot |
| ashishpatel26/500-AI-Agents-Projects | 39793 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/ashishpatel26_500-AI-Agents-Projects |
| VoltAgent/awesome-agent-skills | 37133 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/VoltAgent_awesome-agent-skills |
| huggingface/agents-course | 34836 | B | HF 官方 agent 课程；仅图谱层，未读 | 讲透huggingface/agents-course |
| e2b-dev/awesome-ai-agents | 30917 | B | agent 清单母仓；仅图谱层，未读 | 讲透agent-projects/awesome-ai-agents |
| agentskills/agentskills | 27239 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/agentskills_agentskills |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：skills 到底是什么 | `讲透Skills/README.md L13-26`（九章站点地图） | 9 章＋实验室结构，每章标了回答什么问题 |
| 入门：渐进披露的三层数字 | 同 README `L102` | 「装 100 个 skill ≈ 一个长 system prompt」的完整表述 |
| 动手：写一个合规 SKILL.md | `讲透Skills/01-规范精读-SKILL.md解剖.md` | 6 字段逐条约束＋3 可选目录＋skills-ref 验证（`README.md L14`） |
| 动手：跑 token 账本实验 | `讲透Skills/experiments/02_progressive_tokens.py` | E2 渐进披露账本，tokenizer only 零依赖（`README.md L80`） |
| 排障：skill 不触发 | `讲透Skills/03-路由与触发-description即检索键.md` | 欠触发＋pushy 描述＋near-miss 负例协议（`README.md L16`） |
| 选型：skill 装多了会怎样 | `讲透Skills/02-渐进披露与上下文经济学.md` | context rot＋microsoft 官方警告（`README.md L34`） |
| 深挖：自动优化工具栈 | `讲透Skills/07-自动优化-从skill-creator到MCE.md` | 官方／trigger eval／MCE 学术三层（`README.md L20`） |
| 深挖：superpowers 为什么赢 | `SYNTHESIS/REPRESENTATIVE.md L11-15` | 12 页骨架逐章解读＋三极格局 |
| 素材：要泄露系统提示词语料 | `讲透prompt/README.md L7-10` | 四仓 152 页 DeepWiki 全 100%，按仓进 |
| 方法论对位：披露三备选 | `AGENT-METHODOLOGY.md §2 D4 L128-132` | 懒加载／全量预载／薄客户端的适用条件 |

## 4 · 未决与盲区

- 19 仓里 11 仓仅 C 知识层、6 仓 B 仅图谱未读——除 ECC／prompts.chat 两 A 档外，头部仓（superpowers／mattpocock／anthropics skills）均无源码级深研，「三极」格局结论转自 DeepWiki 骨架解读。
- anthropics/skills 星数口径不一致：`REPOS.tsv` 193813 vs `REPRESENTATIVE.md L15` 文中 185k（快照时点不同），本页以 REPOS.tsv 为准。
- 讲透Skills 是教程站（v1.0，2026-08-25 建站），11,492 仓统计为姊妹篇 2026-08-19 快照（`讲透Skills/README.md L91、L116`），时效有限。
- E1 触发精度实验基座是本地 Qwen2.5-0.5B（`讲透Skills/README.md L79`），欠触发／pushy 结论外推到大模型未验证。
- x1xhlol 集合仓的 DeepWiki 产物在 讲透ai-trending 组（`讲透prompt/README.md L3`），本分册未展开其内容层。
- MCE +5.6~53.8% 等学术数字为论文转述（arXiv 2601.21557），本机未复现（`讲透Skills/README.md L104`）。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（任务书指定 3 slug：obra/superpowers／f/prompts.chat／affaan-m/ECC，＋mattpocock/skills（skills 三极第三极，`REPRESENTATIVE.md L15`，layer12 为空不入层筛故强制纳入），＋第 6 列 layer12=L10技能资源 19 仓按第 4 列 ★ 降序取前 15；共 19 行——humanlayer/12-factor-agents 27137／agentsmd/agents.md 25469（已入 T04 表）／NirDiamant/GenAI_Agents 24946／NirDiamant/agents-towards-production 21891 落榜）、`STATS.md L41`、`LAYERS.md`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用；本页未用 digest 锚）。锚根路径：`AGENT-METHODOLOGY.md` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`SYNTHESIS/` 以 `/usr-data/data2/repos/agent-repos/` 为根；`CAPABILITY-INDEX.md` 以 `/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Understand队列/` 为根；`讲透Skills/`／`讲透Context/` 以 `/data/usershare/ai/work4ai/讲透宇宙/01-学/讲透Agent/` 为根；`讲透prompt/` 以 `/data/usershare/ai/work4ai/讲透宇宙/05-侦/` 为根；`STATS.md`／`LAYERS.md` 以 `/usr-data/data2/aiplus/agent-survey/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列。
