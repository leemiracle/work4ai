---
unit: book-enterprise-data-catalog
title: The Enterprise Data Catalog (2nd ed)
type: book
source: books/enterprise-data-catalog.md
level: 进阶
topics: [数据目录, 知识图谱目录, IRQL/DQL, reference database, recall-precision, Zipf 定律, 元数据质量 exhaustivity/specificity, MCP 数据发现, DDD/data mesh 批评, 会话式搜索, Early Release]
related: [book-agentic-ai-data-architectures, book-data-engineering-genai-aws, book-building-agentic-ai-systems]
---
# 从图书馆学/情报检索学理论证「数据目录=企业搜索引擎、必须建在知识图谱上」的未定稿书（Preface+Ch1-4）
Olesen-Bagneux（LIS 博士，现任 Actian Chief Evangelist；O'Reilly×Actian 合作出版）第二版 Early Release 逐章详解＋批判＋14 条启示＋回执＋验收记录。给做 agent 数据知识底座（D9）的 worker 当检索学理论源：IRQL/DQL 分工、Zipf 诊断、模式表可直接搬进 agent 工具面设计。

## 根本价值
解决「数据目录该长什么样、agent 怎么消费它」。独特之处是**用 75 年 IR 数学（recall-precision、Zipf）补数据管理文献空白**——DAMA-DMBOK 对 searching for data 只有一句话（L136）；同时详解把 Early Release 期票性质钉死：书名的 Agentic Architecture 在已发布 4 章只有 5 处断言、零机制，MCP/A2A 全在未发布 Part II（L6、L74、L198）。主线公式：「How you organize data defines how you can search it」（L42）。

## 关键结论
- 版本状态：规划 13 章仅发布 Preface＋Ch1-4；Ch5-13（Data Contracts、LLM+KG Pattern、MCP/A2A 标准等书名承诺的重头戏）全部 unavailable（L6）。
- with AI/for AI 双重身份：AI 增强目录的实施与使用；目录（本体）反过来成为 AI 的源——「数据目录不再只是指向源的工具，它本身成了源」（L54、L79）。
- 学理定位：数据目录＝第四类 reference database，用 IRQL 而非 DQL 搜索——搜 for data（找源）与搜 in data（查值）是两个接口，agent 设计时不要合并（L136、L211）。
- Zipf 定律诊断「裸爬取元数据喂不饱检索」：爬得越多爬来元数据越失义（无数表共享 Result/Score 列名），自动抽取缺 discrimination，人工 glossary terms 才是区分度来源（L150、L216）。
- recall 与 precision 不可兼得：simple search 服务 precision（目标 0.9）、complex search 服务 recall（~0.75）、glossary 高 exhaustivity 增 recall 降 precision——agent 搜索计划器应把这对指标当显式参数（L149、L220）。
- 会话搜索改变搜索的性质而非更快：关键词语言无法表达的复杂主题终于可被表达；但 AI 尚在 infancy、别指望取代 complex search（L146、L156）。
- 对 DDD/data mesh 的批评是全书最有力的学术贡献：DDD 域用于数据时 intension/extension 不自由、域被物理数据流绑架「技术上正确但概念混乱」，改用信息科学域定义（L96、L116）。
- LLM 组织元数据两陷阱：tautologies（复述式描述零区分度、是搜索障碍）与 false ontologies（警惕厂商自动生成 metamodel）——metamodel 小而珍贵、手工打造（L92、L217-218）。
- MCP 首个数据发现落地剧本：目录元数据与 Slack 都挂 MCP server，企业 AI assistant 跨两者联合检索（Kris 的 7 个 data products＋16 个 Slack 线程）（L60、L212、L234）。
- Ch4 十种搜索模式（6 关键词/会话式＋4 浏览）按 precision/recall/被 AI 重构三列实例化；时代判断「会话 AI 无单一厂商控制市场、处在 Google 胜出前夜」（L175、L193）。
- 元数据全员可见＋三轴分类（content/confidentiality/sensitivity 自由组合）＝agent 权限边界模型：元数据检索不设限、取数必须经 asset owner 审批（L110、L221）。

## 去哪查
- L1-13 头部：书目/作者与 Actian 立场/版本状态/一句话定位/页码口径（p.N＝PDF 物理页无偏移）
- L16-43 Preface：2023 播客悖论时刻、data mesh 两遗产、LIS 学统与 pharma 经历
- L46-81 Ch1 立论：with/for AI、核心功能三件套（搜索第一）、Hugin & Munin 案例、八角色
- L84-124 Ch2 组织：AI 两陷阱、域架构参考、信息科学域定义与 DDD 批评、glossary 三型、exhaustivity/specificity、分类三轴
- L127-164 Ch3 搜索理论：for/in 与 IRQL、information need 四型、serendipity、promptism、四类搜索功能、Zipf
- L167-206 Ch4 搜索模式：Table 4-1 十模式、block search、四种浏览、DQL 直查图谱、时代判断
- L209-224 对 Agent 设计的启示：14 条
- L228-236 回执：207 处页锚/小节覆盖/三大发现/纪律声明
- L241-260 验收记录：通过＋更正 10 组＋Th 连字假象提醒

## 何时来查
- 问「agent 数据发现工具怎么设计（for/in 分层、模式选择）」→ L211-220 启示
- 问「自动抽取元数据＋向量检索为什么效果差」→ L150 Zipf ＋ L92 两陷阱
- 问「MCP 在数据目录的落地剧本」→ L60 ＋ L212
- 问「DDD/data mesh 的域模型毛病、该怎么建域」→ L96-100

## 局限与勘误
- 验收记录（L241-260）：验收通过、就地更正 10 组（含头部补 Actian 立场两条硬证据、「15 种模式」改 10 种、agentic 词频按全文 grep 口径改写）。
- 引用提醒（L258-260）：文本层 "Te"/"Tought"/"Tesaurus" 是 Th 连字抽取假象、不是错字，勿引为未定稿证据；agentic 结论只有 5 处断言、机制与标准都在未发布 Part II。
- 源件自认未定稿痕迹：Figure 引用与图注系统性错位、丹麦语删除标记 "SLET" 残留、"(2020/2026)" 双年份暴露版本拼接（L114、L157、L199）；promptism 一节学理最弱（L155）。
- 立场：O'Reilly×Actian 合作出版、作者任 Actian Chief Evangelist——但全文零数据目录厂商名，立场体现在「目录必须建在 KG 上」核心主张（L4、L37、L248）。
