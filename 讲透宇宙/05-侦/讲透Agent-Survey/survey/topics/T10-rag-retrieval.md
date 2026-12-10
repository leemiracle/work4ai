# T10 · RAG 与检索底座（agent 知识分册）

> **一句话定位**：给 agent 接外部知识的检索线——爬取/解析、混合检索、图谱 RAG、企业知识平台。本机十二层 L5RAG检索 共 17 仓（A 1／B 2／C 14）；深研档唯一代表是 firecrawl（能力卡 25 条），WeKnora 与 RAG-Anything 有图谱全链，讲透 RAG 教程五篇全部实验跑通。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **默认配方是混合检索**：semantic 0.7＋keyword 0.3 加权重排——理由是纯向量是弱检索信号（不知时间不知新旧）；同时 RAG 权限要在检索层做权限穿透，防向量检索成为越权旁路（本书主张，书中无源；`aiplus/agentic-books/AGENT-METHODOLOGY.md L204`）。
- **RAG vs 微调本维不裁决**：书卡无足够锚，方法论留待回流——引用「RAG 还是微调」结论时不要拿 D9 当出处（同上 `L212`）。
- **决策铁律（教程侧）**：改行为/风格/格式→微调（LoRA）；注知识/事实/最新→RAG；临时适应/可溯源→Prompt；常组合使用（`work4ai/讲透宇宙/01-学/讲透Agent/讲透RAG/README.md L52-L56`）。
- **工业流水线三步**：chunk 切分＋混合检索（词面+语义融合召回）＋rerank 精排；检索与生成要分开评估——检索差（召回率低）与生成差（忠实度低）优化方向完全不同，先定位瓶颈（同上 `L44-L50`）。
- **讲透 RAG 五篇全部完成且实验跑通**（00 原理＋01 检索数学＋02 工程组件＋03 高级架构＋04 评估），纯 CPU＋sklearn/numpy 可跑；真实 RAG 换神经 embedding＋向量库，原理一致（同上 `L5、L36-L42、L59`）。
- **WeKnora 是企业级三合一**：RAG 快速问答（摄取→分块→嵌入→混合检索→引用生成）＋ReAct Agent（Think-Act-Observe，编排检索/MCP 工具/沙箱/搜索）＋Wiki 模式（Agent 从原始文档自治生成互链知识库，支持人工编辑与版本回滚）；图谱 12951 节点/112010 边/12 层，洋葱结构、types 层零反向依赖（`work4ai/讲透宇宙/02-透/讲透WeKnora/README.md L4、L6-L7、L45`）。
- **WeKnora 前端勘误**：UI 库是腾讯 TDesign（同上 `L9`）。
- **多模态文档 RAG 的代表是 RAG-Anything**：24.5k★，定位「基于 LightRAG 的 All-in-One 多模态 RAG」——LightRAG 解决「文本→知识图谱→检索」，RAG-Anything 补「任意格式文档→多模态内容块→图谱索引」前半段；PDF/Office/图片/HTML/音频/视频统一解析，图表公式交视觉模型描述后与文本一起进图谱（`work4ai/讲透宇宙/05-侦/讲透HKUDS/RAG-Anything/onboarding/ONBOARDING.md L5-L9`）。
- **firecrawl 是本层唯一 A 档**：图谱 3135n/7400e/16 层＋能力卡 25 条（a/b/c/d/e＝6/5/4/4/6）、9/10 直列 9 条为 13 仓之最（`work4ai/讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md L16`）。
- **firecrawl 的可迁移审计发现**：宣传/文档/实测三口径脱节（redis 依赖三重叙事不一致，可复核枚举为准、README 徽章是营销口径）；治理配比上 GHSA 钉版＋12h 冷却属「机器锁」档（同上 `L45-L46`）。
- **HKUDS 组覆盖**：org 24 仓收录 21 仓全部 DeepWiki 真一百分，其中 RAG 相关有 LightRAG/MiniRAG/RAG-Anything/DeepCode/DeepTutor（`work4ai/讲透宇宙/05-侦/讲透HKUDS/README.md L3、L14-L23`）。

## 2 · 关键仓（17 个，数据取自 REPOS.tsv）

筛选：`layer12=L5RAG检索`（17 仓；任务书追加的 HKUDS/LightRAG、Tencent/WeKnora 已含在内）。

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| firecrawl/firecrawl | 201345 | A | 网页转 LLM 干净数据的抓取底座 | 讲透CrossBorder/firecrawl_firecrawl（图谱＋CAPABILITY 能力卡） |
| microsoft/markitdown | 195154 | C | 各类文件转 Markdown 的转换器 | 仅 DeepWiki：讲透AI-10K/microsoft__markitdown |
| D4Vinci/Scrapling | 102258 | C | 智能网页抓取库 | 仅 DeepWiki：讲透CrossBorder/D4Vinci_Scrapling |
| infiniflow/ragflow | 94098 | C | 深度文档理解的 RAG 引擎平台 | 仅 DeepWiki：讲透agent-projects/ragflow |
| unclecode/crawl4ai | 87294 | C | 为 LLM/agent 优化的爬虫 | 仅 DeepWiki：讲透CrossBorder/unclecode_crawl4ai |
| HKUDS/LightRAG | 40680 | C | 轻量图 RAG（文本→知识图谱→检索） | 仅 DeepWiki：讲透HKUDS/LightRAG |
| chatchat-space/Langchain-Chatchat | 38716 | C | 中文 RAG 问答老牌平台 | 仅 DeepWiki：讲透AI-10K/chatchat-space__Langchain-Chatchat |
| Tencent/WeKnora | 37342 | B | 腾讯企业级知识管理（RAG＋ReAct＋Wiki） | 讲透WeKnora（onboarding＋explain 12 篇） |
| microsoft/graphrag | 36639 | C | 微软图谱 RAG 参考实现 | 仅 DeepWiki：讲透AI-10K/microsoft__graphrag |
| getzep/graphiti | 32787 | C | 时序知识图谱记忆框架 | 仅 DeepWiki：讲透mem-bench/getzep__graphiti |
| ScrapeGraphAI/Scrapegraph-ai | 32753 | C | LLM 驱动的爬取管线 | 仅 DeepWiki：讲透AI-10K/ScrapeGraphAI__Scrapegraph-ai |
| labring/FastGPT | 30033 | C | 知识库问答平台 | 仅 DeepWiki：讲透agent-projects/FastGPT |
| HKUDS/RAG-Anything | 24507 | B | 多模态文档 RAG（基于 LightRAG） | 讲透HKUDS/RAG-Anything（onboarding＋explain 6 篇） |
| arc53/DocsGPT | 18375 | C | 文档问答助手 | 仅 DeepWiki：讲透AI-10K/arc53__DocsGPT |
| HKUDS/DeepCode | 16843 | C | 代码库问答 RAG | 仅 DeepWiki：讲透HKUDS/DeepCode |
| llmware-ai/llmware | 14821 | C | 企业 RAG 工具箱 | 仅 DeepWiki：讲透AI-10K/llmware-ai__llmware |
| StarTrail-org/PixelRAG | 10917 | C | 像素级视觉 RAG | 仅 DeepWiki：讲透Agent/StarTrail-org_PixelRAG |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：RAG 原理与直觉 | `讲透Agent/讲透RAG/00-为什么需要RAG.md`→`01-检索数学.md` | 五篇教程头两篇，实验 0.40/0.33/0.22 命中可复跑（README 章节表） |
| 动手：搭工业流水线 | `讲透Agent/讲透RAG/02-工程组件.md`＋`experiments/02_engineering.py` | chunk＋混合检索＋rerank 核心三步＋可跑实验 |
| 选型：企业知识平台 | `work4ai/讲透宇宙/02-透/讲透WeKnora/README.md` | 三大能力＋12 层架构＋15 步导览一页速览 |
| 深挖：多模态文档解析 | `讲透HKUDS/RAG-Anything/explain/02-parser.md`（parser.py 3726 行全仓最大） | 任意格式→内容块的解析中枢精讲 |
| 深挖：检索质量与容错 | `讲透HKUDS/RAG-Anything/explain/05-resilience.md` | 重试/降级等韧性机制 |
| 抓取底座工程审计 | `讲透Understand队列/`下 firecrawl 的 `CAPABILITY.md` | 25 条能力萃取＋三口径审计发现 |
| 查混合检索参数与权限穿透 | `aiplus/agentic-books/AGENT-METHODOLOGY.md L204`（§2 D9） | 默认配比与安全边界的方法论出处 |
| 评估 RAG 效果 | `讲透Agent/讲透RAG/04-评估.md` | RAGAS 四指标、检索/生成分开评 |

## 4 · 未决与盲区

- **LightRAG 只有知识层**：45 页 DeepWiki、图谱 NO（`LAYERS.md L117`）——「文本→图谱→检索」这条最流行路线本机没有源码级深读。
- **大仓图谱欠账**：ragflow/graphrag/FastGPT/graphiti 全部停在知识层（图谱列标记未建或 NO，`LAYERS.md L115-L123`）；star≥1 万缺图谱清单里 ragflow、crawl4ai、Scrapling 在列（`STATS.md L101、L106、L110`）。
- **RAG vs 微调不裁决**：D9 明示书卡无足够锚、本维留待回流（`AGENT-METHODOLOGY.md L212`）——别引用本机任何「RAG 优于微调」的结论。
- **WeKnora 是 2026-09-20 快照**：v0.8.0、commit 5c5d46d9（`讲透WeKnora/README.md L3`），与上游当前版本有代差。
- **14 个 C 档仓的结论全部出自 DeepWiki 二手文档**：章节骨架可能把愿景写成现实，引用前回源码（口径见本页 §5）。
- **firecrawl 的「三口径脱节」发现是能力卡单一出处深读**：跨仓复现表里只有 ponytail 一例同型（`CAPABILITY-INDEX.md L45`），未见第二仓独立复核。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（`layer12=L5RAG检索`，17 仓全列）、`STATS.md`（12 层表 L36）、`LAYERS.md`（L5 段 L108-L128）。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。本页未用 digest 锚。
- 转述声明：结论转述自上述源件，未重跑任何基准；C 档仓定位转述自 DeepWiki 知识层。
