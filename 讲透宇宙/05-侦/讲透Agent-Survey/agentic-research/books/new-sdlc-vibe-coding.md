# The New SDLC with Vibe Coding：从随意提示到 Agentic Engineering（逐章详解）

**原书**：The New SDLC with Vibe Coding – From Ad-Hoc Prompting to Agentic Engineering，Addy Osmani / Shubham Saboo / Sokratis Kartakis，2026 年 5 月，51 页 whitepaper 形态短书（贡献者 Elia Secchi、Julia Wiesinger、Anant Nawalgaria，p.2）。
**作者**：Addy Osmani——Google Chrome 团队著名工程师、工程领导，软件工程方法论与前端性能领域高产作者，本书叙事主笔；Shubham Saboo——AI/agent 生态作者（endnote 29 即引其 awesome-llm-apps 仓库，p.51）；Sokratis Kartakis——Google 侧 ADK/A2A 相关工程师。全书属 Google Agents 白皮书/课程系列（反复引用 2025-11 "Introduction to Agents" whitepaper 与 Day-3/Day-5 姊妹篇），ADK、Agents CLI、Jules、Gemini Code Assist 等 Google 产品贯穿其中。
**一句话定位**：主张软件开发最深的转变是「从写语法到表达意图」，并用一条谱系——casual vibe coding ↔ disciplined agentic engineering——重新框定整个 SDLC：判别不在用不用 AI，而在 AI 输出周围有多少结构、验证与人类判断；开发者的核心资产随之从代码转向 context 与 harness。
**全书脉络**：概念地基（agent 循环与五部件 → vibe coding 谱系 → context engineering 六类上下文）→ 新 SDLC 逐阶段改造 + factory model → harness 工程（Agent = Model + Harness）→ 开发者双模角色与 80% problem → 工具实践（editor/terminal/background 三落点；用 coding agent 造 agent）→ 经济学（CapEx/OpEx 与 token 三杠杆）→ 个人/领导者/组织三层落地清单 → 三条 durable principles 收束。

（下文页码均为 PDF 物理页；引文为原书英文的中文译述，关键术语保留英文。）

---

## 第 1 章 Introduction（p.6-9）

**章主旨**：定调全书——软件工程正经历自高级语言以来最大的转变：从写代码转向表达意图，由 AI 把意图翻译成可运行的软件。

**核心概念与方法**
- 编程史的「翻译摩擦」（人的问题 → 抽象设计 → 机器语法）正在坍塌；开发者提供意图、架构与判断，机器承担实现（p.6）。
- 数据锚点：截至 2026 年初，85% 专业开发者常用 AI coding agent，51% 每天使用，估计全部新代码的 41% 由 AI 生成（p.7）。
- 演进阶梯：autocomplete → 整函数 inline 补全 → chat 式生成 → 全自治 agent（clone 仓库、规划多文件改动、沙箱执行、跑测试、提 PR，全程无人敲一行代码）（p.7）。
- 全书关键区分提前亮出：casual "vibe coding"（prompt 后照单全收）vs disciplined "agentic engineering"（AI 作为实现引擎，被约束系统、测试与反馈回路包裹，人类保留对架构、正确性、质量的监督）（p.8）。
- 立场声明：本文要给的不是几个月就过时的工具快照，而是可长期使用的原则与心智模型（p.9）；受众为工程师/EM/架构师/技术领导者，假设懂现代开发实践、不假设懂 AI/ML（p.9）。

**批判性评估**：开篇三个头牌数字（85%/51%/41%）引自 GetPanto、Index.dev 一类统计聚合博客（endnote 1，p.49），无方法学说明；「41% 新代码 AI 生成」更是近乎不可测的全局估计——全书「为什么是现在」的地基是软的。「告诉 CTO 你们在 vibe coding 支付系统会拉响警报」的对比修辞有力，但也把连续现实压成二元标签，为全书定下「vibe coding 妖魔化、agentic engineering 正统化」的叙事底色。

**金句**：「软件工程最深刻的转变不是新语言、框架或云服务，而是从写代码到表达意图、并信任智能系统把意图翻译成可工作软件的过渡」(p.6)；「告诉 CTO 你的团队在 vibe coding 你们的支付处理系统，会、也应该拉响警报；告诉同一 CTO 你们实践的是 agentic engineering……是根本不同的对话」(p.8)。

---

## 第 2 章 The Shift from Syntax to Intent & AI Agents: A Quick Refresher（p.10-11）

**章主旨**：进入 SDLC 讨论前先钉死两个词——agent 的本质是自持循环，vibe coding 有确切词源；本章先解决前者。

**核心概念与方法**
- Agent 定义：感知目标 → 规划步骤 → 经工具行动 → 观察结果 → 迭代直至达成或触发停止条件；与 chatbot 的本质区别是 agent 跑自己的循环（runs its own loop）——人在顶部给目标，每步「接下来做什么」由它自己决定（p.10，Figure 2）。
- Agent 五部件（速览版，深读指向 2025-11 Google "Introduction to Agents" whitepaper）：Model（推理引擎，产出下一个思考/工具调用/消息）、Tools（连接世界：API、可执行代码、数据库、可委派的其他 agent）、Memory（状态：跨会话记忆与项目规则，不从白板起步）、Orchestration（跑循环的代码：组装上下文、派发工具调用、捕获结果、决定是否继续）、Deployment（原型变服务：托管、身份、可观测性、生产基建）（p.11）。
- 循环即心跳：接受任务、扫描现场、想清楚、行动、观察、迭代——本文其余一切（以及整个课程其余一切）都是这个循环的变奏（p.11）。

**批判性评估**：五部件框架工整，但本页有一个编辑硬伤——先写 "Every agent… is built from five parts"，两段后又写 "These four parts work together"（p.11），五/四不一致，暴露快节奏成稿的校对缺失。同时「the rest of the course」字样说明本文本质是 Google agent 系列课程的导读册，框架与系列前作同构，本章独立信息增量有限；五部件中 Deployment 仅一句带过，恰是实践中最重的部分（后文 harness 章实际把它扩展为观测与基建）。

**金句**：「每个 agent……由五部分构成……这些部件在连续循环中协作：接受任务、扫描现场、想清楚、行动、观察、迭代——循环是每个 agent 的心跳」(p.11)。

---

## 第 3 章 What is Vibe Coding? 与谱系：从 Vibe Coding 到 Agentic Engineering（p.11-14）

**章主旨**：给 vibe coding 正名并止血——它只是谱系的一端；判别两端的不是「用不用 AI」，而是输出周围的结构、验证与人类判断的密度。

**核心概念与方法**
- 词源：2025-02 Karpathy 帖——"fully give in to the vibes, embrace exponentials, and forget that the code even exists"；用自然语言描述所要、照单全收、坏了就把报错贴回去让 AI 修（p.11-12）。
- 词义膨胀与矫正：几个月内 vibe coding 被泛化为「任何 AI 辅助开发」（资深工程师按规格实现也算？团队按既定架构执行也算？），词开始失去意义；2026 年初 Karpathy 自己承认原始框架太窄，引入 "agentic engineering" 指谱系中纪律严明的一端（p.12）。
- 谱系三档 × 六维度（Table 1，p.13）：意图规格（随手 NL prompt / 带示例与约束的详细 prompt / 正式 spec+架构文档+memory 文件）；验证（「看起来能跑？」/ 手测抽查 / 自动测试套件+CI/CD 门+LM judges）；代码库理解（不读生成代码 / 关键路径选择性评审 / 架构全面评审而 AI 管实现细节）；错误处理（贴报错回 prompt / 人诊断根因 AI 修 / agent 在定义边界内自诊断、人管架构问题）；适用范围（原型/脚本/个人项目/hackathon / 既有库内特性 / 生产系统与团队规模开发）；风险画像（高但对一次性代码可接受 / 中、关键检查点有人 / 低、每阶段系统化验证）。
- 验证双机制（谱系最大判别器，p.14-15）：tests 验证确定性部分（给定输入产给定输出）；evals 验证非确定部分（是否走了正确的步骤轨迹、选对工具、最终响应达标）。tests 由代码检查，evals 由标注数据集、评分 rubric 与 LM judges 检查。
- Applied Tip：谱位取决于风险——周末原型可纯 vibe coding，处理金融交易的生产 API 必须 agentic engineering；多数真实工作在两者之间，技能在于为每个任务划线（p.14）。

**批判性评估**：谱系表是全书被引用最多的资产，六维度三档干净可用；但它是理想类型学——真实团队在六维度上未必同档（可测试齐全却从不评审架构），表隐含「同档协调」假设。判据「没有 tests+evals 双轨就永远是 vibe coding」（p.15）极为干脆，却把 evals 的构造成本一笔带过（标注数据集、rubric 设计、LM judge 校准都是真工程），直到 leaders 建议里才补一句「无 rubric 的 eval 什么也测不了」。术语史上还有一处含混：endnote 3 把 "Agentic Engineering" 一词引到 Osmani 自己的博客、endnote 4 才是 Karpathy（p.49），「Karpathy 提出该词」的书内叙述与注释归属并不一致。

**金句**：「关键判别不是你是否用 AI，而是 AI 输出周围有多少结构、验证与人类判断」(p.12)；「没有 tests 与 evals 两者，无论 prompt 多精巧，这个实践永远只是 vibe coding」(p.15)。

---

## 第 4 章 Context Engineering: the Real Skill（p.15-18）

**章主旨**：真技能不是 prompt engineering 而是 context engineering——生成代码的质量更多取决于喂给 agent 的上下文质量；上下文设计的核心是 static/dynamic 边界与 Agent Skills 的渐进披露。

**核心概念与方法**
- 六类上下文（p.15）：Instructions（角色/目标/操作边界）、Knowledge（检索文档/架构图/领域数据）、Memory（短期会话日志+长期持久状态）、Examples（few-shot 行为示范与代码库参考模式）、Tools（可调用 API/脚本/外部服务的精确定义）、Guardrails（硬约束/格式规则/安全校验）。
- Static vs Dynamic（p.16）：static 恒在上下文（系统指令、AGENTS.md/CLAUDE.md/GEMINI.md 规则文件、全局 memory、persona 定义）——每个 token 出现在每次交互，贵且稀释信号；dynamic 按需加载（任务匹配触发的 skill 指令、执行中取得的工具结果、RAG 取回的文档、窗口化会话历史）——用到才付 token 成本。边界划分是真工程权衡：static 太多浪费 token 稀释信号，太少则 agent 忘记关键规则。
- Agent Skills：管理 dynamic context 的最强模式——结构化、可移植的程序性知识包，agent 只在任务需要时加载。渐进披露（progressive disclosure）三段式：启动只看轻量元数据 → 任务匹配时载入完整指令 → 显式需要时才拉深度参考材料；agent 因此可携带数十个专长而只付正在用的那个的 token 成本（p.17）。其快速流行因解决四痛点（p.18）：prompt 过载导致的 context rot、LLM 缺程序性记忆、multi-agent 架构的运维开销、跨工具与厂商的可移植性。
- 心法转向（p.18）：问题不是「怎么骗 AI 写好代码」，而是「新队员需要知道什么才能有效贡献，如何编码成 AI 可用的形式」；context engineering 是 vibe coding 与 agentic engineering 之间的桥。

**批判性评估**：本章是全书概念密度最高的一章，static/dynamic 权衡与 skills 渐进披露均可直接落地。局限：六类是分类学而非设计方法（怎么选、冲突怎么消解未讲）；「边界当一等架构决策、像配置一样评审与版本化」（p.16）在实践中维护成本高——谁审、多久审未展开，细节被推给 Day-3 姊妹篇（导流痕迹明显）；Agent Skills 论述与 2025-2026 各平台产品高度同步，白皮书在「模式」与「产品功能」之间的滑动需读者自辨；token 经济论证是线性计价假设，忽略 prompt caching 等对 static 成本的实质折扣。

**金句**：「模型需要的不是巧措辞的指令，而是一个熟练人类开发者做好工作所需的同样上下文」(p.18)；「static 与 dynamic 的边界是真工程权衡……最佳系统把它当一等架构决策，像其他配置一样被评审与版本化」(p.16)。

---

## 第 5 章 The New Software Development Life Cycle（p.19-25）

**章主旨**：AI 对 SDLC 的压缩剧烈而不均匀——实现从周到小时，需求/架构/验证仍是人类节奏；产物不是「更快的旧 SDLC」而是不同的工作流，开发者从 primary implementor 变为 system designer 与 quality arbiter。

**核心概念与方法**
- 传统 SDLC 已完成 waterfall→agile/CI/DevOps 一轮变革；AI 是第二轮且不均匀（p.19）。作者自注时效：本图景是 mid-2026 快照，团队已在试验「spec 直达 review、agent 在后台做实现/测试/部署」，12 个月后面目可能不同；不变的是人类判断、品味与验证技能（p.20）。
- Requirements：意图与实现差距史上最大的阶段。AI 直接参与需求精化——产品简报生成 user story、找出人类漏掉的 edge case、NL 出 API schema、spec 出交互原型，需求-原型反馈回路压缩至近零；需求不再是团队间交接的文档，而是「人与 AI 的对话，同时产出规格与初始实现」（p.21）。
- Design/Architecture：最 stubbornly 人类中心的阶段——架构本质是 trade-offs（一致性 vs 可用性、复杂度 vs 灵活性、build vs buy），依赖业务语境与长期战略，AI 无法完全把握；AI 擅长在决策既定后执行：scaffold 整个应用、跨模块生成一致模式、保证新代码守约（p.21-22）。
- Implementation：agent 可从 NL 描述生成整特性与正确协同的多文件改动；行业调查报 25-39% 生产力提升——但 METR 研究发现资深开发者用 AI 助手在某些任务上反而慢 19%，时间耗在验证/调试/纠正 AI 输出；实现工作不是被消灭，而是从「写」转型为「审、导、验」（p.22）。
- Testing/QA：双层评估——output evaluation 查最终产物（编译？测试过？），trajectory evaluation 查完整工具调用序列与中间推理；两者都必要，因为「跳过了验证步骤的流畅输出比有可见错误的输出更危险」（p.22）。测试生成本身被 AI 化（含 property-based 与人想不到的 edge case），更重要的是测试与 evals 反转为主要意图通信机制；持续质量飞轮（quality flywheel）：对基准套件评估 → 聚类根因诊断失败 → 优化致因 prompt/工具 → 回归套件验证修复 → 监控生产流量新失败模式，每轮复利（p.23）。
- Review/Deployment：AI 当首轮审（bug/风格/安全漏洞/性能先于人审），语境依赖的设计/可维护性/战略对齐判断仍归人；部署管线 AI-aware：监控部署健康、自动回滚问题版本、按改动性质预测风险（p.23）。
- Maintenance：最被低估的变革——以前新成员进不去的遗留库现在可被导航、理解、修改；因「只有原作者懂」而 too risky to touch 的代码可被安全重构与现代化；系统性框架迁移、弃用 API 更新——以前太繁琐太险而干脆不做的事现在可做（p.24）。
- Factory model（p.24-25）：统一心智模型——开发者的主产物不是代码，而是产出代码的系统：规格与上下文（定义做什么）+ agents（规格→实现）+ 测试与质量门（验证正确性）+ 反馈回路（失败路由回 agent 修正）+ guardrails（约束 agent 于安全可预期行为）。厂长不亲手装每个配件，而是设计产线与品控；成功来自给 agent 成功判据（success criteria）而非逐步指令，然后让它迭代（p.25）。

**批判性评估**：各阶段论述是「乐观蓝图+选择性证据」的混合。25-39% 与 METR -19% 被并置却无调和框架——任务类型、代码库熟悉度、验证负担等边界条件全部缺席；maintenance 章对「AI 能理解遗留库」的失败模式（领域密集、超大库、隐式不变量）零讨论；factory model 隐喻有力，但抹平了软件开发与制造的本质差异——需求本身在造的过程中演化，产线隐喻容易诱导过度刚性的流程。可贵的诚实是 p.20 的时效自注；需求章「对话即规格」的判断则可能是全书最有预见性的单点。

**金句**：「实现从过去的数周压缩到数小时，而需求、架构与验证仍顽固地停留在人类节奏上」(p.19)；「需求不再是团队间交接的文档，而是人与 AI 之间的对话，同时产出规格与初始实现」(p.21)；「开发者的主要产出不是代码，而是产出代码的系统」(p.24)。

---

## 第 6 章 Harness Engineering: What Surrounds the Model（p.26-31）

**章主旨**：Agent = Model + Harness；裸模型不是 agent，开发者体验与 agent 成败主要由 harness 决定——把投资与归因从模型层移到 harness 层。

**核心概念与方法**
- 反直觉命题（p.26）：把模型当系统是诱人的错误直觉（新模型=更强 agent、旧模型=更差 agent、模型解释一切好坏），它导致错误投资；模型只是运行中 agent 的一个输入，其余一切——prompts、工具、上下文策略、hooks、沙箱、子代理、可观测性——是 harness：包在模型外面、让它真正能完成事情的脚手架。
- 等式（p.27）：裸模型有了 state、工具执行、反馈回路与可强制约束后才成为 agent；开发者用 Claude Code、Cursor、Codex、Antigravity、Aider、Cline 的体验由 harness 主导，而非仅取决于底层模型。
- Harness 六件套（p.28）：① 指令与规则文件（AGENTS.md/CLAUDE.md/GEMINI.md、skill 文件、子代理 prompt——定义 agent 是谁、在乎什么、禁止什么）；② 工具（函数、MCP server、API 及告诉模型何时/如何调用的周边文本）；③ 沙箱与执行环境（agent 代码在哪跑、能访问什么、够不到什么）；④ 编排逻辑（子代理派生、模型路由、专家间交接及其触发规则）；⑤ Guardrails/Hooks（生命周期确定性代码：工具调用前、文件编辑后、commit 前——「agent 应永不忘却常忘的事放这里」）；⑥ 可观测性（logs、traces、evals、成本与时延计量）。收束一句：这是团队的表面积，不是模型厂商的。
- Harness × SDLC（p.29-30）：① 需求/规划/架构＝配置 harness（写规则文件、定义可用工具与不可破底线）；② 实现＝运行 harness（生成代码在隔离沙箱执行，读文件/搜网经 harness 工具）；③ 测试/QA＝反馈回路（harness 提供执行环境跑自动测试，编排逻辑把失败输出捕获并路由回模型重试——harness 制造了 think→act→observe 自纠循环）；④ 评审/部署/维护＝观察 harness（确定性 hooks 如拦截硬编码密码的 commit；观测层跟踪 token 成本/时延/agent drift，让工程师审计 agent 为何做出特定部署决策）。
- 同一 agent，两种实践（p.31）：vibe coding 与 agentic engineering 的差别不在工具——同一 agent 两者皆可做——而在于多刻意地配置与应用 harness：前者用最小/隐式脚手架求快速实现，后者用清晰广泛的 harness 抽象从第一份规划文档引导到生产监控。
- 硬证据（p.31）：Terminal Bench 2.0 上有团队只改 harness、模型零更换，把 coding agent 从 Top 30 外送进 Top 5；LangChain 固定模型、只调系统 prompt/工具/中间件，同基准 +13.7 分。日常推论：agent 出错的第一直觉是怪模型，但多数失败诚实检视后是配置失败——缺工具、模糊规则、缺席 guardrail、塞满噪声的上下文窗口。

**批判性评估**：harness 主义是全书最具工程价值的贡献——它给了团队一个可操作的归因次序与投资方向，两条 benchmark 证据方向明确。但证据强度有限：孤立案例、无基线细节、无消融（改的到底是 harness 哪一部分？）；「体验由 harness 主导」对短任务大体成立，对长程/高难任务模型能力差异仍真实存在，论述有一刀切之嫌；harness 是团队表面积＝团队负债（要维护、评审、版本化）的成本侧要到经济学章才补，本章先讲收益。

**金句**：「裸模型不是 agent；一旦 harness 给了它状态、工具执行、反馈回路与可强制约束，它才成为 agent」(p.27)；「多数 agent 失败，诚实检视之下，是配置失败」(p.31)。

---

## 第 7 章 The Developer's Evolving Role: Conductors and Orchestrators（含 The 80% Problem）（p.31-34）

**章主旨**：开发者角色在两种模式间流动——conductor（实时亲手指挥）与 orchestrator（异步多代理委派）；无论哪种模式都要直面 80% problem：AI 快速产出的 80% 之外，剩下 20% 吃掉全部判断力。

**核心概念与方法**
- Conductor（p.32-33）：与 AI pair-programmer 实时工作——在 IDE 里看代码出现、用 prompt 与纠正引导、对写入保持细粒度控制；适合复杂逻辑、疑难调试、陌生代码库（需要理解每个变更）；工具：GitHub Copilot、Gemini Code Assist、Cursor、Windsurf。这是传统背景工程师的天然模式，保留理解与控制感；风险是它本身成为瓶颈——若开发者亲自指挥每次击键，AI 的吞吐提升有限。
- Orchestrator（p.33）：在更高抽象层工作——定目标、派 agent、审结果，不看代码逐行出现；agent 可在后台并行处理代码库不同部分。适合良定义任务：bug fix、按既定模式实现特性、代码库迁移、测试生成；工具：Google Jules、Copilot agent mode、Cursor background agents、Claude Code（沙箱内全仓访问的异步执行）。所需技能从语法/语言惯用法转向四项（p.33-34）：Specification（把任务定义到 agent 可无歧义执行）、Decomposition（把大任务拆成适合 agent 的单元）、Evaluation（快速判定输出是否达标）、System design（设计让 agent 高产的约束、测试与反馈回路）。
- 80% problem（p.34）：AI 能快速生成特性的约 80%，剩下的 20%——edge case、错误处理、集成点、微妙的正确性要求——需要当前模型常缺的深度语境知识。AI 错误的性质已从语法错误演化为更隐蔽的概念性失败：对业务逻辑的错误假设、不对歧义需求寻求澄清、漏 edge case、制造长期维护负担的架构决定——这些更难检出恰因代码「看起来对」甚至能过基本测试。高效者的姿态：AI 用在其擅长处（良规约任务的快速实现），自己的注意力留给 AI 的短板（歧义需求、架构权衡、正确性验证）。

**批判性评估**：双模二分有解释力且工具映射务实，但真实工作更多是混合态（半异步、review-driven、conductor 中断接管 orchestrator 的任务）；四技能清单把 system design 当个人技能，弱化了 harness 是团队共享资产（后文 leaders 节自己纠正了这一点）。80% 是经验数字而非测量，但它承载的「错误性质迁移」论断（从语法错误到概念性失败）与 trajectory evaluation 主张（p.22）互为印证，是全书内部一致性较好的部分；短板是未给出「看起来对」失败的操作化检出手段，只停留在姿态号召。

**金句**：「AI 错误的性质已从简单语法错误演化为更隐蔽的概念性失败……更难检出恰因代码看起来对、甚至能通过基本测试」(p.34)；「他们不靠全盘接受 AI 产出来提速，而是靠把专长聚焦在最要紧处来提速」(p.34)。

---

## 第 8 章 Coding Agents in Practice（p.35-39）

**章主旨**：coding agent 在开发者的一天里有三个落点（editor/terminal/background）；更重要的反转是——当要造的东西本身是 agent 时，同一条终端工作流直接延伸为 build→evaluate→deploy 的生产 agent 流水线。

**核心概念与方法**
- 三落点（p.35-36）：① editor——inline 补全、chat 解释/改码、IDE 内全库感知，多数人初遇 AI 之处、心流所在（Copilot/Cursor/Windsurf/JetBrains AI Assistant）；② terminal——CLI 启动、自然语言交目标、跨库工作：全文件系统访问、多文件编辑、跑工具与测试并按结果迭代，「严肃 vibe coding 今天发生在这里」（Antigravity CLI、Claude Code、Codex CLI、Open Code、Cline）；③ background——接任务后在云沙箱自治跑数小时、常以 PR 为产出（Google Jules、Copilot agent mode、Cursor background agents、Google 专用 AlphaEvolve）。同一开发者常一天三用；起点按任务选，不按「自治阶梯」高低选（p.36）。
- 造 agent 本身（p.36-37）：当交付物是 agent（客服退款 bot、交叉引用来源的研究助理、合规监控内建工具），它不是终端里一次 coding 会话能解决的——需要自己的工具、记忆、评估与部署基建。一次性脚本场景「agent 是目的地」，普通 coding agent 就够；服务真实用户的规模场景「agent 是产品」，需要下面的基座（substrate）（p.37）。
- Google Agents CLI（p.37-38）：围绕上述理念的小 CLI——一次性安装（uvx google-agents-cli setup）给任意偏好的 coding agent（Claude Code、Codex 等）加七个 skill，覆盖 ADK 全生命周期：scaffold 项目、写 agent 代码、评估、部署到 Agent Runtime、接观测；开发者不学新 SDK，描述所求即可；偏好直接驱动时同样操作有裸命令（agents-cli create/playground/eval/deploy）。「昨天在笔记本上跑的原型，今天即可成为服务真实用户的生产 agent，无需重写」（p.38）。
- 多 agent 与协议（p.38-39）：ADK 提供 graph 工作流与多 agent 协作机制（共享 session state、LLM 驱动委派、显式调用）；协调走 MCP（工具访问）与 A2A（跨 agent 委派）。Anthropic 工程团队 2026 初实验：运行在此类架构上的 agent 团队两周造出用 Rust 写的可用 C 编译器，人类定方向、审产出但不写实现——「瓶颈从写代码移到规定它应该做什么、并验证 agent 做到了」（p.38-39）。

**批判性评估**：本章是全书最「产品手册」的一章——Agents CLI/ADK/Agent Runtime 是 Google Cloud 产品线，白皮书在此从分析滑向营销（七个 skill 的清单本身就是产品功能表）；AlphaEvolve 归入日常 background agent 类比勉强（它是研究型演化优化系统，非开发者日常工具）；最响亮的 C 编译器战果引注 ¹⁶ 指向 Lawfare 的安全风险文章（endnote 16，p.50），论据与引文错位，且「working C compiler」的完成度无从核验——全书最戏剧化的证据恰最不可考。注释编号管理也见混乱：¹⁴ 在 p.34 与 p.37 两处复用于不同论断。三落点分类本身（按交互模式而非自治度分）倒是务实的从业者视角。

**金句**：「对一次性脚本或个人自动化，普通 coding agent 就够了——agent 是目的地；对服务真实用户规模的 agent，agent 是产品，需要下面的基座」(p.37)；「瓶颈从写代码移到了规定它应该做什么、并验证 agent 做到了」(p.39)。

---

## 第 9 章 The Economics of AI Development（p.39-42）

**章主旨**：把对话从 developer velocity 拉到 TCO——vibe coding 是低 CapEx 高 OpEx，agentic engineering 是高 CapEx 低 OpEx；在 token economy 里，context engineering、dynamic context 与 model routing 是三个降 OpEx 杠杆。

**核心概念与方法**
- 框架（p.39）：对工程领导者更关键的指标是 Total Cost of Ownership；AI 时代的 OpEx 被 token economy 深度决定，需看 CapEx（事前构建投入）与 OpEx（运行/修复/维护的持续成本）之间的负担转移。
- Vibe coding 的隐性负债（p.40-41）：CapEx 近零（月订阅+随手 prompt，全靠模型基线能力、零系统设计投入），但 OpEx 复利式堆高——① Token burn rate：把大而不结构的文件倒进上下文、反复让模型修自己未验证的错误，形成低首过成功率的昂贵 prompting loop；② Maintenance tax：ad-hoc 生成的代码缺结构一致性，六个月后出 bug，人类工程师要花数天逆向工程 AI「意面」代码；③ Security remediation：没有自动评估 harness 时，快速生成代码＝快速生成漏洞，生产期修安全缺陷的成本比设计期捕获高指数级。
- Agentic engineering 的投资（p.41）：生成第一行生产代码前的事前投入——API schema 设计、确定性测试套件、（最重要的）结构化 agent 上下文；CapEx 高，但特性交付与维护的边际成本骤降，AI 在严格治理的「工厂」内运行，产出结构健全、预测试、合公司标准。
- 三杠杆：① Context engineering 是财务策略（p.41-42）——LLM 对你发的每条信息收费，把十万 token 整仓塞进每个 prompt 在规模上财务不可行；给高信号密度 payload（精确的 AGENTS.md、架构 guardrails）而非大而噪声的，大幅提高首过成功率、避开 vibe coding 的试错循环；② Dynamic context 与 skills/MCP 按需付费（p.42）；③ Intelligent model routing（p.42）——vibe coding 用单一巨型 frontier 模型应付一切（修 typo 也付溢价 token 价）；工厂模型用大模型打高复杂任务（需求/架构/初始实现），自动把确定性低复杂任务（测试生成/代码评审/CI 监控）路由给更小更快更便宜的模型，质量峰值不变而运营 token 成本系统性下降。

**批判性评估**：CapEx/OpEx 二分清晰、方向正确，是向管理层讲清两种实践差异的好语言。但全章零数字——没有 token 单价、没有案例 TCO 对比、没有 CapEx 回收周期，本质是定性框架穿了财务外衣；「vibe coding OpEx 高」依赖「代码会活过六个月」的隐性假设（真一次性原型的 maintenance tax 不存在）；model routing 假设任务复杂度可先验分级，而实践中误判任务难度恰是失败多发地；整章对模型 API 价格快速下降的曲线只字不提，而它直接侵蚀「省 token」论证的量级。

**金句**：「在 token 经济里，context engineering 不只是技术技能——它是财务策略」(p.41)；「没有自动评估 harness，代码的快速生成导致漏洞的快速生成」(p.41)。

---

## 第 10 章 Where to Start（p.43-46）

**章主旨**：把全书原则翻译成个人/领导者/组织三层的行动清单；总纲一句——AI 放大它所落入的工程文化。

**核心概念与方法**
- 个人六条（p.43-44）：① 给项目建 AGENTS.md（或等价物），从十行起步（栈/约定/硬规则/工作流），agent 每犯一次不该犯的错就加一条规则；② 为 coding agent 装 skills（如 Agents CLI）以 build/evaluate/deploy/optimize；③ 挑一个重复工作流做成第一个 agent，用 coding agent 出原型、证明价值后升级为生产 agent——「端到端做一个 agent 学到的比读一百篇多」；④ 先写 tests 与 evals 再生成代码——二者合起来是与 AI 的契约，比任何自然语言 prompt 更精确地传达意图，这一步把 AI 辅助开发从 vibe coding 变成 agentic engineering；⑤ agent 产出的每一行要上线的代码都审：警惕看似 clever 的东西、核查 import 是否真实存在的包、验证错误处理覆盖现实失败模式——「团队看不懂的代码就是团队付不起的调试成本」；⑥ 保持开发者技能——AI 管常规、人管挑战的分工，只在基本功（调试、系统设计、性能与正确性直觉）保持锋利时成立。
- 领导者五条（p.44-45）：① 把 context engineering 立为团队一等工程实践——AGENTS.md、系统 prompt、eval 套件、skill 库当代码：PR 评审、随项目版本化、具名 owner，否则 harness 漂移、agent 行为全队不可复现；② 「把门槛设在 eval 而非 demo」——demo 证明 agent 能成功一次，通过的 eval 套件证明它可靠地成功；无清晰 rubric 的 eval 什么也测不了，要定义评分维度（task success、tool use quality、trajectory compliance、hallucination、response quality），eval 覆盖+显式 rubric 作为 agent 进入共享工作流的前置条件，如同测试覆盖门禁服务部署；③ 为 AI 生成代码重塑评审——同等或更高强度审查，重点盯幻觉依赖、不足的错误处理、看似正确的正确性缺口，并培训评审者认识生成代码的失败模式；④ 在团队规范里显式区分原型与生产——vibe coding 是探索的正确速度，agentic engineering 是生产的正确纪律，明确哪些项目/分支/环境适用哪种模式；⑤ 把 harness 组件当团队共享资产投入——可复用系统 prompt、skill 库、MCP 连接、评估 harness 跨项目复利，「建一次、精炼多次」的团队复利最多。
- 组织五条（p.45-46）：① 把 AI 辅助开发当工程投资而非生产力特性——最大增益团队是 AI 工具+eval 覆盖+可观测性+清晰架构标准的组合；光发工具不配脚手架＝没有质量的速度＝比任何团队偿还得更快地复利成技术债；② 在规模化前投生产基座——CI 里跑 trajectory 与 final-response evals、每次 agent 运行的 trace、按 agent 收敛的权限、针对生成代码失败模式调校的安全评审，在第一个生产 agent 上线前建好而非之后；③ 采纳开放标准——MCP（工具）与 A2A（跨 agent 委派）正汇成多 agent 系统的结缔组织，现在选它们保住混搭厂商与框架的选择权；④ 为人类+agent 混合团队做规划——过去一年最强生产结果来自「人类定方向、agent 做实现、清晰交接协议治理边界」的架构，代码评审、on-call 轮值、团队结构都要把 agent 当参与者而非工具来演化；⑤ 招聘与技能培养围绕判断力——实现自动化后瓶颈移向 specification、evaluation、架构判断与评审。

**批判性评估**：这是全书可操作性最强的部分，「eval 而非 demo」「harness 当代码管」「界限模糊＝原型意外上线」三条尤其可直接抄进团队章程。局限：16 条平铺无优先级、无起步顺序（个人第 4 条「先写 evals」预设组织已有 eval 文化，对多数团队是冷启动难题）；组织层建议触及 on-call、招聘等劳动结构变化但浅尝辄止；全文对「谁来为 harness 建设付工时」这一预算问题没有答案。

**金句**：「把门槛设在 eval 而非 demo：能跑的 demo 证明 agent 能成功一次，通过的 eval 套件证明它可靠地成功」(p.44)；「界限模糊的团队，生产出的是意外上线的原型」(p.45)；「未来几年最有价值的工程师是指挥 agent 指挥得好的人，不是写代码最多的人」(p.46)。

---

## 第 11 章 Conclusion: Intent as the New Interface（p.47-48）

**章主旨**：从语法到意图不是预言而是现实；全书收束为三条 durable principles，并把新工艺命名为验证、判断与定向。

**核心概念与方法**
- 三条耐久原则（p.47-48）：① Structure scales, vibes don't——vibe coding 对探索、原型、个人项目合法，但组织依赖的软件必须 agentic engineering 的纪律（规格、测试、guardrails、人类对架构的监督）；「看起来能跑」与「在所有条件下正确运行」之间的鸿沟，正是生产事故、安全漏洞与维护噩梦的住址（p.47）。② AI 放大你的工程文化——测试实践强、架构标准清晰、代码评审健康的组织从 AI 获得的价值远高于反之；AI 是力量倍增器，强项与弱项一起放大（p.47）。③ 人类角色在演化而非萎缩——懂架构、能写精确规格、能批判性评估输出、能设计约束与反馈回路系统的建造者比以往更有价值；重要技能从实现移向判断，从写代码移向设计产出代码的系统（p.48）。
- 展望（p.48）：更小的团队能碰更大的问题；个人开发者能建过去需要整个部门的系统；开发门槛持续下降、人群扩大。胜者是把 AI 当强力工具、同时保住可靠软件工程纪律，并懂得设计让人类专长与 AI 能力各自贡献的系统。
- 终句：「Generation is solved. Verification, judgment, and direction are the new craft.」（p.48）

**批判性评估**：三律概括力强、可迁移性好，是全文最适合直接引用的收束；但 "Generation is solved" 是修辞性夸张——对样板/CRUD/既定模式代码大致成立，对算法、并发、领域密集与安全关键代码远未解决，而这恰与作者自己的 80% problem（p.34）和 METR -19%（p.22）形成书内张力：生成并没有「解决」，只是把成本移到了验证侧——有趣的是终句本身也正是这个意思，口号与论据之间隔着一步之遥。整体结论章诚实、少承诺，与正文质量最匹配。

**金句**：「Structure scales, vibes don't——『看起来能跑』与『在所有条件下正确运行』之间的鸿沟，住着生产事故、安全漏洞与维护噩梦」(p.47)；「生成已被解决。验证、判断与定向是新的手艺」(p.48)。

---

## 尾部：对 Agent 设计的启示

1. **Agent = Model + Harness**：设计资产投向 harness（指令、工具、沙箱、编排、hooks、观测），不要把成败归因于模型选型 (p.27)。
2. **验证双轨制**：tests 验证确定性输出，evals 验证轨迹与非确定性质量（步骤对不对、工具选对没、响应达不达标）；没有 evals，再精巧的 prompt 也只是 vibe coding (p.14-15)。
3. **static/dynamic 上下文边界是一等架构决策**：规则文件恒载、技能按需；边界要像配置一样被评审与版本化 (p.16)。
4. **渐进披露设计**：启动只载元数据、任务匹配才载全文、显式需要才拉深度参考——携带数十专长只付一个的 token 成本 (p.17)。
5. **Hooks 承载「应记住却常忘」**：在工具调用前/文件编辑后/commit 前挂确定性代码，把不可妥协的约束移出模型记忆 (p.28)。
6. **把失败路由回模型**：测试失败的输出被编排逻辑捕获并回送，think→act→observe 自纠循环是 harness 的功劳而非模型的天赋 (p.30)。
7. **归因次序**：agent 出错先查配置（缺工具、模糊规则、缺 guardrail、噪声上下文），再怪模型——多数失败是配置失败 (p.31)。
8. **给成功判据而非步骤指令**：规格+evals 是与 agent 的契约，比自然语言 prompt 更精确地传达意图 (p.25, p.43)。
9. **双模运行与四技能**：conductor 管复杂逻辑/调试/陌生库，orchestrator 管可规约任务；Specification/Decomposition/Evaluation/System design 是 orchestrator 的基本功 (p.32-34)。
10. **token 经济三杠杆**：高信号上下文提首过成功率、dynamic context 按需付费、按任务复杂度在大小模型间路由 (p.41-42)。
11. **观测最小集**：logs/traces/evals/成本/时延/漂移——没有观测就无法区分「做得好」与「安静漂移」，也无从审计 agent 的决策 (p.28, p.30)。
12. **混合团队协议**：人类定方向、agent 做实现、显式交接协议治理边界；把 agent 当参与者而非工具来设计流程 (p.46)。
