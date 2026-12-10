# The Enterprise Data Catalog（第二版 Early Release）逐章详解

- 书名：*The Enterprise Data Catalog: Scale AI with Metadata Using LLMs, MCP, and Agentic Architecture*
- 作者：Ole Olesen-Bagneux（图书馆与情报学 LIS 博士，哥本哈根大学讲授知识组织与信息检索，第一版写作时在 pharma 任 enterprise architect (p.16)；**现任数据管理软件厂商 Actian 的 Chief Evangelist**——About the Author p.120；本书是 O'Reilly 与 Actian 的合作出版物，版权页写明 "This work is part of a collaboration between O'Reilly and Actian" (p.6)，p.3 为 Actian 页。立场提醒见 Preface 批判性评估）
- 出版：O'Reilly Media，第二版 Early Release（版权页标 June 2027 正式版；Early Release 修订史：2026-02-18 / 2026-03-20 / 2026-06-05 三次发布）(p.6)
- 版本状态：作者边写边发的未定稿。全书规划 13 章（p.9 Brief Table of Contents），当前仅 Preface 与 Chapter 1-4 标注 available；Chapter 5-13（Access and Observe Data / Empower End Users / Data Domains / Data Architecture / Data Products and Data Contracts / Manage Data / The Data Catalog Is Now a Source in Itself / The LLM + KG Pattern / Standards and AI）全部 unavailable。每章开头有 "A Note for Early Release Readers" 模板文字。

**一句话定位**：一本从图书馆学与情报检索（LIS/IR）学理出发、主张"数据目录=企业内的搜索引擎、必须建在知识图谱上"的书；第二版在第一版"organize→search"主线上叠加 AI 双向视角——AI 如何增强数据目录（Part I），以及数据目录的元数据/本体如何反过来成为 AI 的数据源（Part II）。

**全书脉络（已写出的 4 章）**：四章构成一条完整论证线——Chapter 1 立论（数据目录是什么、AI 数据目录双重身份、核心功能=概览+组织+搜索）；Chapter 2 讲"组织"（domain 架构、元数据建模、知识图谱、data products/数据质量/分类），落实作者的核心公式 "how you organize data defines how you can search it"；Chapter 3 讲"搜索"的理论层（概念/功能/数学三段：in vs for、信息需求、serendipity、promptism；simple/browsing/complex/conversational 四类搜索功能；recall-precision 与 Zipf 定律）；Chapter 4 把搜索落成可复用的 10 种搜索模式（6 种关键词/会话式模式 + 4 种浏览模式，图谱浏览是四种浏览之一；另有一节讲用 DQL 直查图谱目录）。缺失的 Chapter 5-13 意味着"access/observe、domain 深水区、data contracts、LLM+KG pattern、MCP/Agent2Agent 标准"这些书名承诺的重头戏（尤其 MCP 与 agentic）在已发布部分只以伏笔形式出现——这是评估本书时必须记住的前提。

**页码口径**：引用一律标 `(p.N)`，N 为 PDF 物理页码，与文中 `<!-- p.N -->` 页锚一致、无偏移（已抽查核验）。Brief ToC 中印刷页码（vii/xi/17/37…）与 PDF 物理页不同，本文不采用。

---

## Preface（p.11-18）

### 章主旨

以 2023 年播客访谈的"悖论时刻"开篇，交代第二版的动机：第一版论证"数据目录是企业的搜索引擎"，恰在出版当口 ChatGPT 颠覆了搜索本身；第二版把 AI 视角叠加到仍然成立的第一版主线上，并收编 data mesh 运动留下的两件遗产——data products 与 data contracts。

### 核心内容

**It's A New Day in Search（p.11-14）**：作者上 Monday Morning Data Chat 播客（Joe Reis 与 Matt Housley 主持）被 Matt 追问"ChatGPT 怎么改变数据目录"(p.11)。2023 年初第一版出版时，书的核心信息是"数据目录就像搜索引擎，只是针对公司数据，所以必须建在知识图谱上"(p.12)——而真正的 web 搜索引擎恰在此时被挑战：2022-11 ChatGPT 3.5 发布，2023-02 Microsoft 联手 OpenAI 用会话式搜索改造 Bing，Nadella 宣称 "It's a new day for search"，Economist 2023-02-11 封面捕捉了这一 Zeitgeist（Figure P-1）(p.12-13)。作者承认当时无人能答，"但有些东西显然要变"(p.14)。

**Why I Wrote This Book（p.14-15）**：第一版成功（千计读者、翻译、全球会议演讲），其信息是：数据目录是 search **for** data 的引擎，让你之后能 search **in** data（直接查数据库）；静态、预构想的 metamodel 会导致灾难性实施与零 ROI，"因为那根本不是搜索引擎的工作方式"(p.14)。第二版的两部分：Part I = AI 如何增强数据目录；Part II = 数据目录（本体）如何成为 AI 的来源；"元数据本身成了源"(p.14-15)。另：data mesh 运动峰值已过、"没人再谈 data mesh"，但 data products 与 data contracts 经受住时间考验，因此纳入第二版 (p.15)。

**Who Should Read / Navigating（p.15-16）**：面向 data engineering/analysis/science/management/governance 五类人，外加 architects、information security、DPO。Part II 还预告了 "Model Context Protocol and Agent2Agent" 两个新兴标准，以及"大幅更新的未来愿景"(p.16)。

**Preface for the First Edition（p.16-18）**：作者自述 LIS 学统（BA/MA/PhD，p.16；在哥本哈根大学授课见 p.14）；pharma 时期深夜应对药监检查的 Records & Information Management 经历——检查官问"1992 年 6 月那台机器里那根管子的温度是多少"，团队靠"superpowers"式检索每次都能找到 (p.16-17)。贯穿生涯的指导原则首次亮出：**"How you organize data defines how you can search it"**（原文排斜体，主会话读 PDF 原页核实；粗体为本文所加）(p.16)。关键顿悟："This data catalog has the potential to become a search engine for companies! ... The data catalog is a search engine!"(p.17)。方法论上还有一条实用经验：向利益相关者推销数据目录时，把功能演示改写成"具体的人搜索具体的东西"的小故事（一页一张极简搜索栏幻灯片），才让管理层从无感到兴奋 (p.18)。

### 批判性评估

- 未定稿痕迹：版权页 ISBN `979-8-341-67290-1` 与 errata 链接的 `9798341672949` 两处不一致 (p.6)；"This second ends with..."（p.16）漏词（应为 this second *edition/part*）；Figure P-1 图注用 "figure x.1" 占位编号 (p.12)。
- 论证成立度：开场悖论（为"目录=搜索引擎"立传之时搜索引擎范式本身动摇）是真实且聪明的叙事选择，不是噱头；但 Part II 的 MCP/Agent2Agent 承诺在已发布 4 章里几乎无实质展开，读者目前只能买伏笔。
- 与 GenAI on AWS 类数据工程书对照：本书的差异化恰恰是 LIS 学统（组织/检索/Zipf/recall-precision），不谈云栈实现——这是它的价值，也限定了它的受众。
- 立场提示（主会话验收时补）：本书是 O'Reilly 与数据管理软件厂商 Actian 的合作出版物 (p.6)，作者现任 Actian 的 Chief Evangelist (p.120)。全文点名核对（大小写不敏感 grep）：没有任何数据目录厂商名（Alation/Collibra/Atlan/data.world/Informatica/Purview 零命中）；出现的厂商只有搜索叙事里的 Microsoft/Google/OpenAI (p.12)、AI assistant 代称 Claude/Mistral/OpenAI (p.20)、Slack (p.29-30)、Tableau/Qlik Sense/Power BI (p.52)、PubMed (p.110)、IBM/Palantir (p.116)。立场不体现在带货上，而体现在"目录必须建在知识图谱上"这一全书核心主张上——引用该书结论时记得这层出处。

### 金句

- "Data catalogs are engines to search for data, so that you could later search in data, directly in databases." (p.14)
- "How you organize data defines how you can search it."（作者生涯指导原则，全书主线；p.16，Chapter 3 末 p.82 原句再现，p.17 另有变体 "how you organize data defines how you search for it"）

---

## Chapter 1. Introduction to Data Catalogs（p.19-38）

### 章主旨

给数据目录下定义并立全书之纲：数据目录是公司 IT landscape 的元数据级"组织化清单"，核心功能三件套（概览/组织/搜索）中**搜索是第一功能**；并借 AI 浪潮论证数据目录的双重新身份——被 AI 增强（with AI）、成为 AI 的源（for AI）。

### 核心概念与方法

**The AI Data Catalog and as Source for AI (p.20)**：开篇即给出全书张力。*with AI*：目录的实施、使用、扩展因 AI 特性大幅变容易。*for AI*：目录加入更大的搜索基础设施——AI assistant 不仅搜目录、也搜接入它的所有源，于是"数据目录不再只是指向源的工具，它本身成了源"(p.20)。论据：建在知识图谱上的目录能显著提升 LLM 生成项目的 precision，agentic architectures 配合知识图谱也能更有效地执行任务 (p.20)。作者对治理/工程读者的卖点很直白：这波演化让你更容易拿到高管层的战略 buy-in (p.20)。

**The Core Functionality (p.21-23)**：定义极简——"数据目录是公司数据的组织化清单，就这样"(p.21)。只暴露 metadata、不暴露数据值，因此"人人可见一切"而无泄密之虞。核心组件=元数据库+搜索引擎+AI assistant (p.21-22)。作者明说搜索能力是数据目录**唯一最重要**的功能 (p.22)。三个子节：
- *Create an Overview (p.22)*：connector 逐源扫描抽取元数据；data product 架构成熟后可向目录自动发布（push）；业务术语以 glossary 形式挂到资产上。
- *You Will Always Be Able to See More Metadata than Data (p.23)*：IT landscape 中无人能看全数据、也无人知道别人能看什么（data silos 的定义），目录恰好反转为"人人可见一切（元数据级）"；silo 状态是劣质分析、不完整数据集、缺失安全标签等一大类问题的根因 (p.23)。
- *Organize Data (p.23-26)*：给出全书基本词汇——**asset**（文件/表/文档等数据实体）、**data source**（来源系统）、**data product**（自主的、已可消费的数据资产，与只"暴露存在性"的 asset 相对）(p.24)；**domain**（逻辑上同属一组的 assets/products）。重要学理声明：数据管理文献的 domain 通常搬 DDD，本书的 domain 架构基于信息科学"百年 domain studies 传统"，将给出比 DDD 更深的功能性理解 (p.24)。组织结构三轴（Figure 1-3）：**vertical**=domains/subdomains 定位数据归属；**horizontal**=data lineage 展示数据流转与变换；**relational**=用知识图谱渲染数据间关系——"这是强力组织与搜索数据的钥匙" (p.25-26)。作者提醒：目录不是组织一次就完事的仓库，要持续重组、提升元数据质量与覆盖 (p.26)。
- *Enable Search of Company Data (p.27-30)*：把目录当搜索引擎+AI assistant 用。虚构案例公司 **Hugin & Munin**（斯堪的纳维亚可持续木构建筑公司）首次登场 (p.27)：员工午餐偷听到数据科学家 Kris 的 data products，回头用自然语言搜目录——过去需手打 `Data Owner: "Kris*" AND business glossary: "Data Science" AND Asset Type: "Data Product"` 这样的算子串，现代目录由 AI 自动从自然语言抽取关键词与布尔算子、转成结构化查询 (p.28-29)，命中 Kris Kegelstrom 的 7 个住宅外墙长期耐久性 data products。第二幕是 MCP 首秀：目录数据与 Slack 数据都挂上 **MCP servers**，企业 AI assistant（Hugin & Munin chat）跨两者联合检索，汇总出"16 个 Slack 线程讨论这些产品逾一年"的上下文 (p.29-30)。

**Data Discovery (p.31-32)**：搜索并真正找到数据=data discovery，目录的全部意义所在。重申 for/in 之辨，目标态引 Peter Morville 的 **ambient findability**——"在任何时间从任何地方找到任何人任何物"，企业版即"在企业内任何时间任何地方找到任何数据" (p.31)。四个用途 (p.32)：①data engineering（借 observability 指标监控管道与质量）②data analytics（高薪数据科学家不再困在自己的 silo 里用"碰巧认识"的数据）③governance/risk/compliance（对全 IT landscape 的资产自动打 sensitivity 与 confidentiality 两个分类标签——"bedazzling feature"）④**as a source for AI generative search and agentic orchestration**——AI architect/engineer 把目录当企业级搜索与 agentic mesh 编排的源，但前提是目录建在知识图谱上，"只有知识图谱目录能为 AI 提供引导其采取更好行动的语义结构" (p.32)。四者合称 data intelligence。

**The Data Discovery Team (p.33-34)**：倡导把"数据目录团队"命名为 **data discovery team**（卖能力不卖技术）；其维护目录的高层总览=**metamodel**（目录中所有实体类型及关系模型，如 department has people/performs processes/is supported by technology，capability 定义 domain、domain 归组技术所含数据）(p.33-34)。知识图谱目录的 flexible metamodel 可视化/扩展/搜索无上限——"知识图谱目录已赢得市场" (p.34)。

**Data Catalog Ownership (p.34-35)**：三种挂靠的利弊三角——挂 governance=合规强但目录沦为纯开销；挂 CDO=理想而罕见的 staff function；挂 analytics=最出创新价值但有泄密与质量失控风险 (p.34-35)。

**End-User Roles and Responsibilities (p.35-37)**：三类终端用户（analytics & AI=ROI 主力、governance、everyday=未来最大群体）+ 八种角色：data source owner / domain owner / domain steward / asset owner / asset steward / term owner / term steward / everyday end user (p.35-36)。点睛：全部终端用户构成一个**社会网络**，能独立于 data discovery team 协作时目录价值最大 (p.36)。

### 批判性评估

- 未定稿痕迹密集：p.27 出现占位图号 "Figure 1.X"；p.33-34 正文两处引 "Figure 1-9" 而实际图注是 Figure 1-7；p.25 脚注是未翻译的丹麦语作者笔记 "reference til Serras bog"（意为"参 Serra 的书"）；p.26 讲 lineage 分层时句子中途截断（"you see the layers being divided into" 后无下文）且正文出现排版残渣 "Figure> 1-3"；p.19-20 有 "I'll learn how…"、"and in we will go deeper" 等笔误。
- 悬空引用：正文多次指向未发布章节（Chapter 5 的 metadata 补充、Chapter 8 的 data products/contracts、Chapter 7 的 term lifecycle），且 p.32 称 governance 优势将在 "Chapter 4" 深谈——而实际已发布的 Chapter 4 是搜索模式，章号按 13 章终稿规划写、与 Early Release 现状错位，读者无法自检。
- 论证成立度：核心论证（元数据级可见性=目录的治理优势）扎实；"搜索是第一功能"的主张在后续章有兑现。但 "agentic" 在本章基本是氛围词——全章该词 5 次：p.20 一处（"agentic architectures 配合知识图谱能更有效地执行任务"，脚注 1 称相关文献留待 Part II 再引）、p.32 三处（目录作为 agentic orchestration 的源，断言知识图谱为 agentic 架构/mesh 提供语义结构）、Summary p.38 一处（"agentic decisions"）；全是断言、没有一处展开机制，"agentic mesh" 未定义即使用。
- 与 AWS GenAI 数据工程类书对照：本书完全不谈 connector 实施栈/云组件，立论在概念层与组织学理层——同主题处它是"为什么"的书而非"怎么做"的书。

### 金句

- "The data catalog is not only a tool leading to sources, it has become a source in itself." (p.20)
- "Only a knowledge graph powered data catalog can deliver full potential for AI, because it provides a useful semantic structure, that guides AI, and help it take better actions." (p.32)

---

## Chapter 2. Organize Data: Design a Robust Architecture for Search（p.39-70）

### 章主旨

落实主线公式的左半边：怎么组织数据才配得上好的搜索。给出域架构参考框架（main entry→process/capability→generic→specific data source→data）、元数据的系统分类（来源派生 vs 目录内添加；三种 glossary）、知识图谱 metamodel 三特性、元数据质量双指标（exhaustivity/specificity）与三轴分类（content/confidentiality/sensitivity）。

### 核心概念与方法

**Using AI to Organize Data (p.40)**：先泼冷水再喝彩。两个 AI 陷阱：①**Tautologies**——让 AI 给名为 Customer 的列写"此列描述客户"式描述，看似可读实则零区分度；人工元数据的使命是 *positive discrimination*（让所有潜在搜索命中彼此区分开），复述式元数据反而是搜索的障碍 (p.40)。②**False ontologies**——警惕厂商兜售"扫描企业 SOP/邮件/Slack 自动生成知识图谱 metamodel"；metamodel 小而极其珍贵，值得手工打造，"回报巨大，且是好的 AI 用例的加速器" (p.40)。

**Organizing Domains (p.41-43)**：域架构参考（Figure 2-2）：顶层是 **data catalog main entry**——单一主入口，理由有二：每个数据源的数据只能存一处（全部是同一组织数据的细分）；data discovery team 需从唯一顶层向下分派全部角色职责 (p.41-42)。分类树（Figure 2-1）的出发点是企业**价值链**——"所有企业（公共/私营/NGO）都有价值链，找到它" (p.41)。

**Understanding Domains (p.44-46)**：本章学理核心。DDD（Eric Evans 2003）本为**软件**设计；data mesh 领袖 Dehghani 与 Strengholt 把 DDD 搬进数据，也承认 rescoping 并不容易 (p.45)。本书改用**信息科学**的域定义（Smiraglia）："共享知识、目标、方法与沟通的人群即构成一个域" (p.45)。由此域有四构件：knowledge（ontological base）/ goals（teleology）/ methods of operation / communication（social semantics）(p.45)。再加 **intension**（深度：academics 比 hobbyists 分得更深，winemaking→natural winemaking→organic/biodynamic winemaking）与 **extension**（广度：hobbyists 反而更宽，把 travel、pleasure 等相邻域并进来）(p.46)。对 data mesh 的关键批评：DDD 用于数据时 intension/extension 不自由——域被串成数据在软件组件间流动的链，"技术上正确但概念混乱：域与子域被迫围绕数据的物理移动而非主题性概念组织来结构化"，无法交付可搜索的全企业数据总览 (p.46)。

**Processes and Capabilities (p.47-51)**：域结构第一层二选一——**processes**（怎么做：价值链的直接过程 R&D/制造/销售 + 间接过程如 HR 的 Recruitment→Onboarding→Development→Self-Service→Offboarding→Resignation，Figure 2-4）或 **capabilities**（做什么：名词性、跨业务单元存在，如 Data Analytics 下的 Descriptive/Diagnostic/Predictive/Prescriptive 四问，Figure 2-5）(p.48-49)。选择准则：贴 enterprise architecture 用 capabilities，有成熟 process map 用 processes (p.48)。两条禁令/特权：不要按组织架构图建域（组织常年重组，域必须是稳定实体）(p.50)；受监管行业（food/pharma/oil & gas）有 QMS 官方 process map，应 1:1 镜像、只砍最细层 (p.51)。

**Data Sources (p.51-53)**：两层——**generic data source**（软件组件：Power BI/Tableau/Qlik Sense）→ **specific data source**（具体实例/订阅）(p.51-52)。信息科学方法的又一优势：DDD 域总为跨域共享的软件数据源挣扎，因为它根在软件过程思维 (p.53)。域视角的金句："你的数据源就是域的沟通方式"——收录多少源、多少数据，必须不多不少等于该域用来沟通的源 (p.53)。

**Metadata for Data (p.53-58)**：metadata 定义反潮流——不是"data about data"，而是**"同时存在于两处的数据"**（源+指向源的工具）(p.53)。三分法：①来源派生（technical metadata：source/creator/创建时间/文件格式；business metadata：表名列名的人话描述）——是"最小描述"，事实正确但不足以让搜索奏效 (p.54-55)；②目录内添加：descriptions（必须含 primary usage + secondary usage——后者是数据提供者对潜在消费者的用途建议）、people（七种 owner/steward 角色）、glossary terms (p.55)；③glossary 三型进阶（Figure 2-7）：**free glossary=folksonomy**（自由标签，#ootd #metoo 式，能捕捉中央团队想不到的独特视角）；**domain glossary=taxonomy**（层级 narrow/broad，可 facet 化如 blue+dress，域的正式自我描述）；**global glossary=thesaurus**（簇结构：preferred term 为心，VT 同义词、RT 自由关联、NT/BT 窄/宽词环绕，"从层级思维走向簇思维"）(p.56-57)。两记清醒剂：受控词表一样主观（引 Melissa Adler 对 Library of Congress 目录实践性别/种族偏见的研究）(p.57)；glossary≠data dictionary（后者只列字段与类型，前者是对数据的解释、把数据语境化进公司整体知识）(p.58)。

**Knowledge Graph Powered Data Catalogs (p.58-59)**：KG metamodel 三特性——**visual**（默认可视化，不必查图语言）、**extendable**（加实体加关系）、**searchable**（SPARQL/Cypher/GraphQL 直接查目录内一切）(p.58)。示例：Hugin & Munin 把 metamodel 扩展出木材实体——从砍伐、入库成 lumber 到最终建筑 (p.58-59)。"知识图谱是我们时代 AI 的关键元素"，详见未发布的 Chapter 11 (p.59)。

**Data Assets and Data Products (p.59-62)**：data asset 架构图（Figure 2-8）——**直线=lineage**（整个数据集的水平 ETL 流动），**曲线=graph relations**（数据的部件与其他数据部件的概念/语义关联）(p.59)。data product 直接挂在域下、脱离任何应用，是"完全自主的数据容器"，其存在意义是压缩 find/access/use 数据的时间——"data products 正在革命化数据 engineering" (p.61)。

**Metadata Quality (p.62-65)**：可搜索性只取决于**元数据质量**而非数据源质量 (p.63)。核心指标对：**exhaustivity**（域在深度+宽度上被完美表达的程度——若 Hugin & Munin 全局词表只有 Wood 一个词则不可接受，必须有 Beech/Oak/Pine 等对齐域深度的词）vs **specificity**（理想词实际被用到数据上的程度——词表有四种木材词但数据只标了 Wood：exhaustivity 高、specificity 低，"搜索本可以好用而实际不能"）(p.63-64)。2×2 矩阵（Figure 2-10）将贯穿 Chapter 3/4 (p.64-65)。

**Classification (p.66-68)**：开篇对话点题——CISO 说"高度机密"、DPO 说"毫不敏感"，两人都对：分类有三轴，必须自由组合，"高保密度不蕴含高敏感度，反之亦然" (p.66)。①**content**（数据是什么：基于域结构的表达式 `DA.DeA.RM.DT.Power BI`，可自动化）②**confidentiality**（多秘密：CISO+法务定，NATO 四级 COSMIC TOP SECRET→NATO RESTRICTED 按泄露损害定级；脚注引 2011 年 Congressional Research Service 结论——CIA/FBI 间过度保密的分类学失灵可能本可避免 9/11）③**sensitivity**（多个人：DPO 定，nonpersonal vs PII（personal data：姓名住址年龄；sensitive personal data：工会/政党/族裔/健康），很多目录能自动检测 PII）(p.66-68)。治理卖点：CISO/DPO 一贯反对"人人看全数据"，但目录只含元数据，于是他们转而支持——第一次能在真实 IT landscape（而非纸面政策）上控制保密与敏感 (p.68)。

### 批判性评估

- 未定稿痕迹全章最密：Figure 引用与图注系统性错位（正文 2-11/2-12/2-13/2-14 vs 实际 2-7/2-8/2-10/2-11）；Figure 2-6 图注残留丹麦语删除标记 "**SLET**"（=delete）(p.52)；脚注编号重复连写（"3 3"、"8 8"、"9 9"、"1314"）；全章大量 "an data" 语法错误与把 asset 说成 data 的术语漂移（p.53 "I defined data in Chapter 1 as an entity of data"，而 Chapter 1 的定义对象是 asset）——典型的初稿全局替换伤疤。
- 术语不一致一处：正文把 global glossary 定义为 thesaurus，Summary 却总结为 "folksonomies, taxonomies, and ontologies" (p.69)，且 thesaurus 段落中突兀地出现 "An ontology is highly controlled…" (p.57)——thesaurus/ontology 两个概念在作者脑中似未分家，对一本谈知识图谱的书是不小的瑕疵。
- 论证成立度：对 DDD/data mesh 的批评（intension/extension 不自由、域被物理数据流绑架）是全书最有力的学术贡献，有 Smiraglia/Tennis 的 KO 学理支撑；exhaustivity/specificity 指标对可直接操作。分类三轴的 CISO/DPO 对话是极佳的教学设计。
- 与 GenAI 数据工程书对照：本章相当于"元数据建模理论"层， AWS 系书基本不覆盖；但本书也停留在概念层——connector 怎么扫、PII 自动检测怎么做一律不谈。
- "agentic" 在本章零出现，AI 相关内容只有 p.40 的两坑、p.59 一句伏笔与 Summary 首条（"Data Catalogs are being augmented by AI"，p.69）——书名的 agentic 在已发布部分仍未兑现。

### 金句

- "Remember that you're always organizing your data so that you can search for it. AI is sometimes a tricky friend in that regard." (p.40)
- "The fundamental problem of applying DDD for data … domains and subdomains are forced to structure themselves around the physical movement of data, and not the conceptual organization of data, thematically, in domains." (p.46)

---

## Chapter 3. Search For Data: Concepts, Features, Mechanics（p.71-100）

### 章主旨

全书理论心脏：用 LIS 学理把"搜索数据目录"立成一门正经学科——概念层（for/in 之辨、information need、serendipity、promptism）、功能层（simple/browsing/complex/conversational 四类搜索）、数学层（recall/precision 与 Zipf 定律），三段层层落地。

### 核心概念与方法

**Concepts（p.72-81）**
- *Searching in vs for data (p.72-77)*：in data=在数据里找答案（"上周六多少人看了网站"→1340）；for data=找含数据的源。in 用 **DQL**（SQL 查 DBMS，data science 由此而生）；for 用 **IRQL**（information retrieval query languages，图书馆员/档案员/记录管理员/信息科学家开发——数据管理文献中完全缺失的平行维度）(p.74)。作者顺手刺了一针：DAMA-DMBOK 全书关于 searching for data 只有**一句话**（"Metadata repositories must have a front-end application that supports the search-and-retrieval functionality required"），无任何功能与技法讨论 (p.74)。LIS 的数据库二分：**source databases**（存数据）vs **reference databases**（存指向别处的元数据，"把用户引向信息源"）；传统三类 reference databases（bibliographic/catalog/referral）之外，作者郑重加上第四类——**the data catalog, the collection of data in an enterprise**：数据目录就是 reference database (p.75-76)。AI 对搜索谱系（Spectrum of Search, Figure 3-3）的两处增强：自然语言自动翻译成幕后的 IRQL 搜索串；AI Analysts 把自然语言译成 SQL 继续搜数据、把结果译回自然语言与 dashboards（留待 Part II）(p.76-77)。
- *Information Needs (p.77-78)*：Taylor 1962 年提出 information need。四型（借 Rosenfeld 等信息架构书的分组）：**everything**（复杂搜索、高 recall 牺牲 precision）/**a few good things**（recall 与 precision 折中）/**the sole right thing**（precision）/**a thing you need again**（precision 但更易）。需求决定搜索方式；搜索是多步长过程，"我们习惯 google 一切，那是 simple search 在骗你" (p.78)。
- *Serendipity (p.79-80)*：找到没在找的好东西（Google "I'm Feeling Lucky" 可内建于排序机制）。公式 **serendipity = insight + experience + luck + coincidence**（luck≠coincidence：前者=没把握的查询碰巧命中，后者=发现范围外之物）；serendipity 是把用户吸进目录的磁力。邪恶双胞胎 **zemblanity**（找到没在找的坏东西，如目录协作平台上对同事的恶意评论）要坚决驱离 (p.79-80)。
- *Promptism (p.80-81)*：引自 Sune Selbæk-Reitz 2026 年著作——"对 AI 提一个措辞漂亮的问题就能得到可靠客观答案的盲信；把机器回答当真相而不检查来源、语境与意图的习惯……阐释悄然坍缩为便利" (p.80)。作者判断：会话搜索给你的常常不是 truth 而是 *the feeling of truth*；会话式搜索是一门超越攒 prompt 的手艺 (p.81)。

**Features（p.81-92）**
- 前置概念 *syntax vs semantics* (p.82)：syntax=元素精确拼写（错则查询跑不起来）；semantics=查询整体含义（错则照样跑但结果错——更危险）。
- *Simple Search (p.83-86)*：悖论式开场——"第一，它真的很简单；第二，它并不简单"（后台是厂商 IP 级的数学）。六大幕后机制 (p.84-85)：**Autocomplete**（词表+NLP/ML 增强）、**String matching/fuzzy logic**（Dostoevsky/Dostoievsky、日期格式、NATO/OTAN）、**Synonym ring**（语义等价组：项目改名、pharma 跨销售区产品名）、**Thesaurus**（ synonym ring 扩展到全局词表整簇，影响命中选择与排序）、**Ontology**（KG 目录中邻近节点排名靠前）、**Search behavior**（记住你搜过什么、最终选了什么）。示例：`Capability: HR AND ClassificationOfSensitivity: Sensitive` (p.84)。
- *Browsing (p.86-89)*：三维——**vertical**（domains 上下钻浮）、**horizontal**（lineage 上下游，引 O'Neil & Fryman 称至少 14 种 lineage 方法、"lineage 是一种 mindset"）、**graphical**（KG 关联跳跃）。组织到位则三向无缝流动；"浏览把你放在完美发现位上……Serendipity!" (p.88-89)。
- *Complex Search (p.89-91)*：镜像悖论——"第一，它真的很复杂（syntax+semantics 双重把关）；第二，它其实很简单（对厂商）"。yin-yang：simple search 用户简单/计算复杂，complex search 用户复杂/计算简单（WYSIWYG、无幕后机制，只需解析执行算子）(p.89-90)。两个操作性提醒：搜错重查询零计算成本（不像搜数据）；结果要 **peruse**（细读）而非 skim (p.90)。
- *Conversational Search (p.91-92)*：全书对 LLM 最重要的判断——"会话搜索不是更快地做搜索引擎做的事，**它改变了搜索的性质**"：关键词语言无法表达的复杂主题终于可被表达，不懂 IRQL 的用户也能携带深层上下文 (p.91)。同时泼冷水：AI 时代尚在 infancy，别指望它完全取代 complex search (p.92)。

**Mechanics（p.92-98）**
- *Recall and Precision (p.93-96)*：从医生诊断的四象限（不止 yes/no，还会误诊）引出 **confusion matrix**：tp/fp/fn/tn 对应命中且相关/命中不相关/漏掉的相关/正确未命中。**Recall = tp/(tp+fn)**（fn 不可知只能估；作者给的务实目标 ~0.75）；**Precision = tp/(tp+fp)**（易算易改进；目标 0.9）(p.94-95)。对应关系：simple search 服务 precision、complex search 服务 recall，两者不可同时最大化 (p.95-96)。回扣 Chapter 2：glossary 高 exhaustivity 增加 recall 降低 precision (p.96)。
- *Zipf's Law (p.96-98)*：爬取型目录的宿命——"爬得越多，爬来的 metadata 越失义"：无数互不相干的表都有 Efficiency/Result/Score 列，全部涌进搜索结果 (p.96-97)。定律：**Frequency ∝ 1/rank**（"the" 每 10 词、"of" 每 20 词）；Zipf 两力 **unification**（泛义词）vs **diversification**（精确词），在搜索中分别对应 **description**（描述资产）与 **discrimination**（区分资产）(p.97)。爬取名天然偏向 description；唯一解药是用 glossary terms 打标恢复 discrimination——Score 表们分别标上 wood durability / customer satisfaction / employee performance (p.97-98)。脚注诚实：Zipf 没真正发明它、它也不是真定律 (p.97)。

### 批判性评估

- 学理贡献真实：IRQL/reference database 框架、recall-precision 与搜索功能的有向绑定、Zipf 定律对"裸爬取元数据"的诊断（description≠discrimination），都是数据管理文献里稀缺的检索学视角，且与 Chapter 2 的 exhaustivity/specificity 严密互扣——全书论证最完整的一章。
- promptism 一节是全书学理最弱处：把一部 2026 年商业出版物的概念与 Taylor 1962、serendipity（Merton）并列为"well established scientific concepts"，分量不对等；LeCun 引言（"我们是最后拥有这种眼睛的人类"）无出处脚注，且以 "technology entrepreneur" 称呼 LeCun 不当——更像氛围写作而非可核证的引用。
- AI 论断本身倒克制："性质改变而非替代"（p.91）、"AI 尚在 infancy 别指望取代 complex search"（p.92）、"会话搜索指向 truth 的感觉"（p.81）——与市面 LLM 书相比是清醒的声音。
- 未定稿痕迹：Figure 引用与图注再次系统性错位（p.81 文 3-5/图 3-4 起，p.93 文 3-11/图 3-12）；p.90 "in conversational search, . You have to write" 句中残点；p.97 脚注粘连 "16 .10"；Summary 里残留空列表项 "—" (p.98)。**更正（主会话验收）**：此前这里把 "Tesaurus" (p.85) 记为拼写错误，不对——那是抽取假象：PyMuPDF 把本书字体的 Th 连字抽成了 "T"，同一现象还有版权页与 p.12/p.14 的 "Te Enterprise Data Catalog"、p.112 脚注的 "Laws of Tought"；主会话读 PDF 原页核实 p.6、p.112 印的分别是 The、Thought，p.85 属同一模式（未单独目验），都不能当未定稿证据。
- 与 GenAI 数据工程书对照：那些书把"语义层/RAG"当工程问题，本书把同一问题还原为 75 年的 IR 数学（Zipf/recall-precision）——同主题处互补而非重复。

### 金句

- "Conversational search is not a faster way to perform what the search engine does. Conversational search changed the very nature of search." (p.91)
- "The more you crawl, the more your crawled metadata loses meaning." (p.96)

---

## Chapter 4. Search For Data Patterns（p.101-119）

### 章主旨

把前三章的概念/功能/数学落成 10 种可上手的搜索模式（6 种关键词+会话式模式、4 种浏览模式），每种绑定 precision/recall 取向与"是否已被 AI 重构"标记；并以"会话搜索正处于 Google 胜出前夜的开放时代"收束 Part I。

### 核心概念与方法

**Search Pattern Overview (p.101-102)**：Table 4-1 全景 10 模式：keyword+conversation 六种（Basic simple：高精低召；Detailed simple：高精低召、AI 可重构；Flexible simple：低精高召、AI 可重构；Range：高精低召；Block：低精高召；Statement：高精低召）+ browsing 四种（Glossary/Domain/Lineage/Graph，precision/recall 不适用）。两点诚实声明：作者保留第一版全部模式，"某些模式此刻看来过时——保留是为了让你知道 conversational search 正在取代什么" (p.102)；本章始终把读者当 human 对待，"AI agents 也搜索数据，它们如何搜索将在 Part II 描述" (p.101)——已发布部分里 agent 仍只兑现这一句承诺。

**Keyword Search and Conversational AI Search (p.102-113)**：作者定位当下的夹缝时刻——"在 pre-AI 的老派例子与 AI 时代几乎还不可能的例子之间来回穿行……我们正一起定义会话搜索的未来" (p.102-103)。
- *Basic simple search (p.103-104)*：日常一两个词的搜索，只求 top hit 是完美 precision 一击（瑞典销售代表搜 sales 拿最新 BI 报告）。KG 底座让 simple search 更强（对标 Google Knowledge Graph）(p.104)。点破行业话术：厂商销售材料只演示 basic simple search，但它不可能满足所有 information needs (p.104)。
- *Detailed simple search (p.104-106)*：带一个 Boolean 算子的慢而准的搜索，例 `GlobalGlossary:Ash Fraxinus AND DataSteward:John Miller`（glossary 用英文木材名+拉丁学名双写——ASH Fraxinus）(p.104-105)。已被会话式取代在即（Figure 4-3），但保留老例子的教学理由值得照录："读这些老派例子，是为了当你用会话方式搜数据时能 **prompt with precision**——那需要理解对话底下的逻辑" (p.105-106)。
- *Flexible simple search (p.106-107)*：双侧截断放宽语法（folksonomy 词 wood 命中 wooden floor / beautiful wood / woods），低精高召；通讯部找木材 CSV 的例子。会话式也行，但用户要完整结果集，保留为经典关键词搜索 (p.107)。
- *Range search (p.107-108)*：区间检索——研究项目编号 `> RES.100.7.1003 AND < RES.100.7.1837`；heartwood 照片时间段 `Unstructured Data product:Pictures of heartwood AND (< 01.31.2018 AND > 10.31.2012)` (p.107)。
- *Block search (p.108-112)*：全书最重模式。场景：客户起诉 Hugin & Munin（外墙开裂、木材不实），律师尽调必须拿到所有潜在相关资产——把大量词按相关组排成 blocks，maximize recall、接受海量 perusing（Figure 4-7，书中可见其前半：`(DomainTerm:((Pine OR Ash OR Beech OR Oak OR Wood) NOT Linden) OR FreeTerm:Wood OR GlobalTerm:(Pine…`）(p.108-109)。配套 **search builder**（point-and-click 构建器，PubMed 同款，灰色括号可选激活）解救不懂 IRQL 的律师 (p.109-110)。三条机理回扣：LIS 里 block search 本就是多阶段增删迭代法；specificity 越高 recall 机制越有效；**Zipf 定律回马枪**——只靠爬来的技术元数据 block search 成功率低，"需要人打的 glossary terms，不是机器" (p.110-111)。最妙的历史注脚：Boolean 逻辑源自 Boole 1853 年对语言中逻辑的数学化，"会话 AI 在某种意义上把布尔逻辑带回其起源——从技术查询语句到被不显式地内建进自然语言本身" (p.112)。
- *Statement search (p.112-113)*：人/系统/域大杂烩的最复杂组合，例：data discovery team 查"多少 Tableau 报告在 Legal/Finance/IT 没有 owner"→拿结果去催 steward 补 owner（Figure 4-10 已直接用会话形式呈现）(p.112-113)。

**Browsing Patterns (p.113-117)**：浏览也是搜索模式——"其他搜索类型之间的一个阶段"，让用户学会公司的语言与域 (p.113)。
- *Glossary browsing (p.113-114)*：新员工搜 paint 理解木屋涂料——三种 glossary（global 高控跨公司/domain 单域/free 随意加）的控制度与组织触达差异在点击中显形。
- *Domain browsing (p.114)*：缺上下文驱动的浏览（customer profiles 归 Customer Information Management 还是 Customer Preference Management？）；纯好奇的浏览"从不浪费时间"。
- *Lineage browsing (p.115)*：上游找 broken report 根因；下游测变更影响；找"只进不出"的弃用资产；时间跨度找老管道；DPO 记录敏感数据下游处理。提醒：lineage 功能厂商差异极大，选型时须专项评估。
- *Graph browsing (p.115-117)*：终极浏览=可视化探索知识图谱、最大化 serendipity；KG "把目录所有部分漂亮地连在一起，是 metamodel 全部真实节点的显现" (p.115)。行业例：军警情报（IBM/Palantir 的网络图破案/战场/监控极端分子）与学术 bibliometric maps（专利集群预测产业动向）(p.115-116)。实战案例收尾：PR 经理搜 promotion 结果偏斜→打开 top hit 的 graph 视图→发现有人把 promotion 当 free term 表"晋升"而非"促销"，且目录已自动检测其与 domain glossary 重复（! 标记）→过滤后搜索回正 (p.116)。"Search is a process"——一系列增删聚焦直到匹配 information need (p.117)。

**Searching a Graph-Based Data Catalog (p.117-118)**：搜索权力的天花板突破——厂商设计的 IRQL "永远不允许你搜一切"；KG 目录可用 **DQL（GraphQL/SPARQL/Cypher/Gremlin）直查 metamodel 中的一切**，lineage 若为图同样可查。"想怎么组织就怎么组织、想怎么搜就怎么搜，代价是这个"——需要技术技能，不是所有用例都需要 (p.117-118)。

**Summary (p.118-119)**：作者自称本章最大 takeaway 不是模式清单，而是时代判断——**"会话 AI 领域当前没有单一厂商控制市场；我们处在搜索引擎被 Google 赢下之前的同款局面，对数据目录也一样。没人有最终答案。趁这个罕有的时刻还在，享受它"** (p.118)。

### 批判性评估

- 结构完成度高：Table 4-1 的 precision/recall/被 AI 重构三列把前三章概念全部实例化，Block search 一节把 exhaustivity/specificity、Zipf、search builder、会话化前景拧成一股，是全书教学设计最好的部分。
- "agentic" 状态在已发布 4 章的最终盘点（主会话全文 grep 口径）：该词正文共 5 处——p.20（知识图谱让 agentic architectures 执行任务更有效）、p.32（三处，目录作为 agentic orchestration 的源）、p.38（Chapter 1 Summary 的 "agentic decisions"，此前漏计）；另有两处不带这个词的指针——p.101（"AI Agents search for data, too. I describe how they search, and will search, in Part II"）与 p.116（"Knowledge graphs with metadata … are excellent sources to enable AI use cases. We will discuss this further in part II"）。零机制描述、零架构图——书名里的 Agentic Architecture 目前是期票而非内容，这是对 Early Release 最要紧的如实结论。
- 未定稿痕迹：p.111 双年份 "(2020/2026)" 直接暴露第一版/第二版文本拼接（第一版写于 2020 语境）；p.112 "At this point, you get the logic underneath is doing, you are ready to go!" 语法破碎；p.102 "I have kept so that you know" 漏词；p.107 "Could this search search be performed" 重复词；两处指向未发布章节（Chapter 10 lifecycles、Chapter 6 lineage 实战）；Figure 4-7 的查询在页面上即被截断。
- 价值判断清醒：作者不吹"会话取代一切"——flexible search 被明确保留为经典关键词模式（要全结果集），block search 的会话化被判为"今日用户不这么搜"——与多数 LLM 叙事相比克制。

### 金句

- "In a sense, conversational AI is bringing boolean logic closer to its origins—from technical query statements to being discretely built into natural language itself." (p.112)
- "When it comes to conversational AI, no single vendor controls the market, right now. … Nobody really has the definitive answer. Before we know it, that rare moment in time is gone." (p.118)

---

## 对 Agent 设计的启示（D9：数据目录作为 agent 的数据知识底座）

1. **数据目录是 reference database，agent 的数据工具应保留 for/in 两层分工**：搜 for data 用 IRQL（目录层，返回数据位置）、搜 in data 用 DQL（源系统层，返回值）(p.72-76)。给 agent 设计数据发现工具时，`search_catalog` 与 `query_source` 应是两个接口，不要合并成一个"万能搜索"。
2. **MCP 是数据发现进入 agent 生态的通道，本书给出了第一个落地剧本**：目录元数据与 Slack 都挂上 MCP server，企业 AI assistant 跨目录+协作工具联合检索并汇总（Kris 的 7 个 data products + 16 个 Slack 讨论线程）(p.29)。数据目录天然适合作为最早一批企业 MCP server：只读、元数据级、无泄密面。
3. **自然语言→结构化查询的翻译是 agent 的职责而非用户的**：现代目录由 AI 从自然语言抽取关键词与布尔算子、转 IRQL 语句 (p.28-29, p.76)。但翻译者必须懂 syntax（错则不跑）与 semantics（错则静默给错结果）之分 (p.82)——agent 工具的返回值里应暴露生成的查询串供校验。
4. **要 prompt with precision，先懂底下的布尔逻辑**：作者保留老式算子搜索例子的理由，即会话搜索者需理解对话底下的逻辑才能精确表达 (p.105-106)。对 agent 工程的含义：LLM 调 search 工具前，其上下文里应有等价的 IRQL 逻辑示例（few-shot），否则语义错位无法自察。
5. **防 promptism 是 agent 治理需求**：会话搜索的产出常是 the feeling of truth 而非 truth (p.81)。数据目录恰好提供解药——每次命中都指向可验证的资产、owner 与 lineage；agent 的答案应携带目录 hit 的引用链，把"阐释坍缩为便利" (p.80) 拉回可溯源。
6. **裸爬取的元数据喂不饱 agent 的检索**：Zipf 定律下，爬得越多元数据越失义——无数互不相干的表共享 Result/Score 列名 (p.96-97)。靠自动抽取描述建的向量/关键词检索底座天然缺 discrimination；人工 glossary terms（wood durability vs customer satisfaction）才是区分度来源 (p.97-98)。
7. **LLM 生成元数据的验收标准是 positive discrimination**：tautology 式描述（"此列名为 Customer 的列描述客户"）是搜索障碍而非增强 (p.40)。agent 自动写描述/打标时，评估指标应是"使命中彼此区分"而非"读起来通顺"。
8. **核心本体（metamodel）拒绝 LLM 自动生成**：厂商的"扫全企业文本自动生成知识图谱"方案被明确劝退——metamodel 小而珍贵，手工打造回报巨大且是好的 AI 用例的加速器 (p.40)。KG 底座的三个接口特征（visual/extendable/searchable，可用 SPARQL/Cypher/GraphQL 直查）(p.58, p.117-118) 正是 agent 可编程利用的部分：**绕过厂商 IRQL 天花板、直查 metamodel 一切的 DQL 是 agent 的最强目录接口** (p.117-118)。
9. **搜索模式表=agent 工具面设计清单**：Table 4-1 的 10 种模式按 precision/recall 取向分层 (p.101-102)——basic（高精，取 top1）、flexible（高召，取结果集）、range（区间过滤）、block（主题级多词组合）、glossary/lineage/graph browsing（导航式）。agent 应按 information need（everything / a few good things / the sole right thing / a thing again）(p.77-78) 显式选模式，而非一个关键词搜索吃天下。
10. **recall 与 precision 不可兼得，agent 策略须显式取舍**：simple search 服务 precision（目标 0.9）、complex search 服务 recall（务实目标 ~0.75）(p.95)；glossary 高 exhaustivity 增 recall 降 precision (p.96)。agent 的搜索计划器应把这对指标当显式参数。
11. **元数据全员可见 + 三轴分类 = agent 的权限边界模型**：目录因只含元数据而人人可见一切 (p.21-23)，且每资产带 content/confidentiality/sensitivity 三个可自由组合的标签 (p.66-68)。给 agent 的权限设计可直接复用：元数据检索不设限、取数必须经 asset owner 审批 (p.36)、sensitivity/confidentiality 标签做前置过滤器（自动分类已是目录标配）(p.32, p.68)。
12. **agent 消费数据的单元应是 data product 而非裸表**：data product 是自主、可消费、直接挂域的容器，天然带契约语义，其存在意义就是压缩 find/access/use 的时间 (p.61)——对 agent 而言即"一个工具调用即可用的数据包"。
13. **agent 导航用 capability/process 层，不用 org chart**：域架构必须基于稳定的能力/过程（BIZBOK），组织架构常年变动会把目录拖入持续重构 (p.48, p.50)。agent 的数据地图同样应锚定能力分类。
14. **serendipity 可编程、zemblanity 要设防**：serendipity = insight+experience+luck+coincidence 可内建进排序机制，是目录拉力的来源 (p.79-80)；协作平台的恶意内容（zemblanity）要主动驱离 (p.80)。agent 做数据推荐时可引入受控的意外发现，同时内容治理不能外包给算法。

---

## 回执

- 章节数：Preface + Chapter 1-4 共 5 个部分全部完成（按任务书范围，About the Author 未做）。
- 总字数：`wc -m` 实测 27,794 字符；不计空格口径 25,165 字符。各章详解（含章主旨/小节/批判/金句）单章约 3,300-4,200 不计空格字符，超出任务书 1,500-2,500 上限——为满足"小节逐个带到"（Ch2 九节/Ch3 十节/Ch4 十二节）加批判评估与金句的完整产出要求，未删减覆盖面；如实报告，由验收方裁量。
- 页锚引用数：实测 207 处 `(p.N)`，覆盖 82 个不同页码（p.6 至 p.118），全部来自本次实际读到的页区间，无目录推断、无越界页。
- 各章实际写到的小节数：Preface 4 小节（New Day in Search / Why I Wrote / Who+Navigating / First Edition Preface）；Ch1 全部 9 个目录小节逐一带到；Ch2 全部 9 个目录小节；Ch3 全部 10 个目录小节（含三级结构）；Ch4 全部 12 个目录小节（含 Search Pattern Overview 与 Searching a Graph-Based Data Catalog）。
- 最有价值的 3 个发现：①数据目录=第四类 reference database、用 IRQL 而非 DQL 搜索的学理定位，补上了数据管理文献（DAMA-DMBOK 仅一句带过）的整体空白 (p.74-76)；②Zipf 定律对爬取式元数据失义的诊断（description≠discrimination），给"自动元数据+向量检索"热潮一记清醒的检索学耳光 (p.96-98)；③MCP 首个数据发现落地剧本——目录与 Slack 双 MCP server 供 AI assistant 跨源联查 (p.29)。
- 未定稿痕迹最明显的 2 处：①Figure 2-6 图注残留丹麦语删除标记 "SLET"、且 Ch2/Ch3 的图号引用与图注系统性错位（文 2-11~2-14 vs 图 2-7~2-11 等），是直接从写作稿流出的硬伤 (p.52 等)；②Ch4 正文 "(2020/2026)" 双年份并列暴露第一版/第二版文本拼接，同章还有整句语法破碎（"you get the logic underneath is doing"）(p.111-112)。
- 过程合规声明：本次任务未发生任何网络调用（无 urllib/requests/curl/wget/WebSearch/WebFetch，未 clone/fetch/pull，未 pip 安装，未调用任何外部大模型 API）；未派任何子代理（未用 Agent/Task/Skill 工具）；唯一写入的文件为 /usr-data/data2/aiplus/agentic-books/books/enterprise-data-catalog.md（新建一次 + 五次末尾追加，无其他文件读写）。


---

## 验收记录（主会话 glm-5.4，2026-11-27）

- **结论：验收通过**（就地更正 10 组）。Preface + Chapter 1-4 全覆盖（抽取件共 120 页，其中 7 页为空；About the Author p.120 任务书定为不做）、启示 14 条。
- **篇幅**（不计空格，含页码锚）：头部 1,426 / Preface 2,074 / Chapter 1 3,943 / Chapter 2 5,248 / Chapter 3 4,577 / Chapter 4 4,335 / 启示 2,535 / 回执 1,171，合计 25,309；去回执 24,138；去回执去页码锚 22,587。任务书窗口是 Preface 800-1500、每章 1500-2500，实际每章为上限的 1.6-2.1 倍。超出部分是原文引语与页码锚的密度，与 building-ai-systems-python、agentic-ai-data-architectures 两本的处置一致：按现状收，不删减不补写。任务书的篇幅条款对这类逐章详解实际不起约束作用，后续任务书若要控篇幅须另设硬上限。
- **核验范围**：页码锚机械扫描 248 个锚、111 个不同页码（p.6-119），按所在章节区间判越界 3 个，均为合法的跨章回指（头部 p.6、Chapter 4 的 p.20/p.32）。回抽取件对照了全部页码锚所在页：Preface p.11-18、Chapter 1 p.19-38、Chapter 2 p.39-70、Chapter 3 p.71-100、Chapter 4 p.101-119 逐页打印，引语逐句比对，图号错位清单与各处计数逐项点数；另查 p.3、p.5、p.6、p.120。另读 PDF 原页 3 页（p.6、p.16、p.112）核实文本层证不了的三件事：Th 连字假错字、指导原则的排版、版权页的合作声明。
- **纪律扫描**（子代理 transcript）：工具调用 Read 9 / Edit 6 / Bash 3 / Write 1；零网络调用；写入目标只有本文件（Write 1 次 + 追加 5 次 + 回执占位替换 1 次，与回执所述一致）；未派子代理。
- **就地更正 10 组**：
  1. 头部作者行补两条任务书范围外的事实：作者现任 Actian 的 Chief Evangelist（About the Author p.120——抽取件最后一行没有换行符，`wc -l` 计 3,437 行而实际有第 3,438 行）；本书是 O'Reilly 与 Actian 的合作出版物（版权页 p.6）。这是本书立场判断的硬证据，与 agentic-ai-data-architectures 的 PingCAP 一条同类。
  2. 头部脉络把搜索模式写成"15 种"，与正文"10 种"自相矛盾；按 Table 4-1（p.102）改为 10 种（6 种关键词/会话式 + 4 种浏览），图谱浏览属四种浏览之一。
  3. Preface 三处：BA/MA/PhD 在 p.16，哥本哈根大学授课在 p.14（原文 "Copenhagen" 只出现在 p.14 与 p.120）；"How you organize data defines how you can search it" 原文是斜体不是加粗（读 PDF p.16 核实）；金句补 p.82 的原句再现与 p.17 的变体。
  4. Preface 批判补"立场提示"：全文无任何数据目录厂商名，出现的厂商逐页列出（大小写不敏感 grep 核对）。
  5. Chapter 1 批判原写"只有 p.32 一处给了实质断言"，实际该词全章 5 处（p.20 一处、p.32 三处、Summary p.38 一处），已改写。
  6. Chapter 2 批判原写 AI 相关内容只有 p.40 与 p.59，漏了 Summary 首条（p.69），已补。
  7. Chapter 3 批判原把 "Tesaurus" (p.85) 记为拼写错误，撤销——抽取件把 Th 连字抽成 "T"，同一现象共 16 处（"Te Enterprise Data Catalog"、"Te Economist"、"Te Spectrum of Search"、"Laws of Tought" 等），读 PDF p.6、p.112 确认印刷正常。
  8. Chapter 4 Detailed simple search 的查询串在 p.104，页码由 p.105 改为 p.104-105。
  9. Chapter 4 未定稿痕迹补 p.107 的 "search search" 重复词。
  10. Chapter 4 的 agentic 最终盘点原写"仅三处提及"，实际该词 5 处（p.20、p.32×3、p.38），另有两处不带该词的指针（p.101 的 "AI Agents"、p.116 的 "enable AI use cases"），已按全文 grep 口径改写。
- **给后续引用的提醒**：
  - 本书文本层里 "Te"、"Tought"、"Tesaurus" 一类 Th→T 现象是抽取假象，不是作者或出版社的错字，不要引用为未定稿证据；同类还有 fi/fl 连字（"deﬁnes"、"ﬂexible"）与破折号被抽成 "â"。拿不准时读 PDF 原页。
  - 引用本书关于 agentic 的结论时注意：书名里的 Agentic Architecture 在已发布的 4 章里只有 5 处断言，机制、架构图、标准（MCP/Agent2Agent）都在未发布的 Part II。
