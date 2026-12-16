# 09 · chunking 与 deep_crawling —— 分块器族与深爬策略族

> 勘误注记：①NOTES-DIGEST 称 CompositeScorer"支持 min-max 归一化后按权重合成"——源码核实其 `normalize=True` 的实际语义是**按评分器数量求平均**（scorers.py:139-140 `total_score / count`），无 min-max 归一化，批阶段笔记与源码不符；②`TopicSegmentationChunking.extract_keywords` 存在拼写 bug：chunking_strategy.py:122 `nl.toknize.word_tokenize`（toknize→tokenize），该方法一调用即 AttributeError，属死代码级缺陷；③任务书"TYPE_CHECKING 17 条"精确口径：types.py:88-193 的 TYPE_CHECKING 块共 18 条 from-import、覆盖 **17 个不同模块**（models 占两条，L100/L147）。

## 1. 角色定位

一句话：两个正交的"规模控制器"——chunking 决定**单页内容**切给下游的粒度，deep_crawling 决定**多页之间**怎么走（广度/深度/最优优先）。

14 层图谱中：chunking 位于内容处理层中游（markdown 之后、extraction 之前，async_configs.py:1855 默认 `RegexChunking()`）；deep_crawling 是独立子系统，经 DeepCrawlDecorator 织入 arun 主循环，横向连接 filters/scorers 工具族。

## 2. 内部结构

**chunking_strategy.py（255 行，1 ABC + 7 分块器）**：

- **ChunkingStrategy（ABC，L8-24）**：单方法契约 `chunk(text) -> list`。
- **IdentityChunking（L28）**：`f(x)=[x]`——html 族 input_format 强制（async_webcrawler.py:929-931）。
- **RegexChunking（L38-61）**：多模式串行切分（L54-60），默认 `\n\n`，是默认分块器。
- **NlpSentenceChunking（L65-88）**：构造时 load_nltk_punkt（L74），chunk 时局部 import sent_tokenize（L83）。
- **TopicSegmentationChunking（L92-142）**：TextTiling 分割+extract_keywords（有 L122 拼写 bug）+chunk_with_topics（L135-142）。
- **FixedLengthWordChunking（L146-170）**：定长词块。
- **SlidingWindowChunking（L174-211）**：window/step 滑窗，尾部补块（L208-209 用循环尾变量 i，脆弱）。
- **OverlappingWindowChunking（L214-255）**：window/overlap 滑窗（L253），与 SlidingWindow 同族两种参数化（step = window - overlap 可互换，并存是历史兼容）。

**deep_crawling/（7 文件 3064 行）三级策略族**：

- **base_strategy.py**：`DeepCrawlDecorator`（L10-43）：ContextVar `deep_crawl_active`（L12）防递归——wrapped_arun（L19-42）检测策略且未激活时置 token 转发策略 arun；策略内部再调 crawler.arun 时标志已 True 走 original_arun（L42 兼作递归逃逸口）。stream 经生成器 finally 复位（L30-36）；batch 用 try/finally（L37-41）。`DeepCrawlStrategy`（ABC，L45-158）：`_arun_batch`/`_arun_stream`（L56-80）+ shutdown/can_process_url/link_discovery 抽象面；公共 arun（L82-105）按 stream 分派。
- **bfs_strategy.py（441 行）**：逐层批处理。`link_discovery`（L133-205）枢纽：normalize 去重（L170）→ 过滤（L173）→ 打分阈值（L178-184）→ 超容量按分降序截断（L190-196）。`_arun_batch`（L207-）每层 `config.clone(deep_crawl_strategy=None, stream=False)`（L262 切断递归）后 arun_many 批抓（L263）；resume_state 断点续爬（L221-228）；cancel+should_cancel 双路取消（L103-131）。
- **dfs_strategy.py（333 行）**：**继承 BFS**——复用过滤/打分/限额，只换层队列为栈（L12-15）。`_dfs_seen`（L22）发现期去重不污染 visited（L27-29）。
- **bff_strategy.py（437 行）**：Best-First 平行实现（直接继承 ABC）。`_arun_best_first`（L200-）用 `asyncio.PriorityQueue`（L215），队列项 `(score, depth, url, parent)` 元组序保同分浅者先；"已更浅入队则跳过"保护（L169-175）；`_queue_shadow`（L63）供 on_state_change。

**filters.py（697 行）**：URLFilter ABC（L40）+ FilterChain 组合根（L69 串行 AND）+ **5 实现**：URLPatternFilter（L119，`_categorize_pattern` L165 分 4 档走字符串/fnmatch/re）、ContentTypeFilter（L260）、DomainFilter（L426）、**ContentRelevanceFilter（L508，异步）**——`await HeadPeekr.peek_html(url)`（L537）抓 head 再手写 BM25（L565）、**SEOFilter（L587，异步）**——head peek+七因子加权（L596-604）过阈值（L643-646）。
**scorers.py（518 行）**：URLScorer ABC（L63）+ **6 实现**：KeywordRelevance（L160）、PathDepth（L190）、ContentType（L247）、Freshness（L332）、DomainAuthority（L414）、CompositeScorer（L91：预分配 array('f') L109-110+lru_cache(10000) L115+按数量平均 L139-140）。全部纯 URL 启发式零网络 IO。

## 3. 外部连接（图谱边对照）

- chunking_strategy 出边仅 1 条 imports → model_loader（L5）；被 async_webcrawler（import *）与 async_configs（默认 RegexChunking，L1855）消费。
- deep_crawling/__init__.py 导出 20 符号（L1-41）是簇出口面。
- 策略四文件均 `from ..types import ...`（base L7/bfs L12/bff L13/dfs L7）——**运行时拿到的是 Union 占位而非真类**，只用于注解；真身在 types.py:88 TYPE_CHECKING 块（17 模块 18 条 import，L87 注释"avoid circular imports"）。types.py 运行时零依赖，但 **runtime isinstance 对占位 Union 静默失败**。
- BFS L263 arun_many 是策略→爬虫回连边；utils.normalize_url_for_deep_crawl（BFS L170/BFF L172）共享；ContentRelevance/SEO → HeadPeekr.peek_html（filters.py:537/622 异步网络边）。
- DeepCrawlDecorator 由 CrawlerRunConfig.deep_crawl_strategy 字段驱动挂载。

## 4. 数据流（一次典型深爬）

`BFSDeepCrawlStrategy(max_depth=2, filter_chain=FilterChain([DomainFilter(...)]), url_scorer=CompositeScorer([...]))`：

1. `crawler.arun(start, config)` → Decorator 置 ContextVar → 转发策略 arun；
2. batch：clone 配置摘除策略 → arun_many 批抓 → 逐结果记 depth/parent metadata（L267-271）；
3. 成功页进 link_discovery：normalize → 去重 → 过滤 → 打分 → 超容量截断 → 装下一层；
4. 循环至空层/max_depth/max_pages/cancel；finally 复位 ContextVar；
5. 每页照常跑 chunking→extraction——深爬只管"去哪些页"。

## 5. 设计决策

- **chunk() 同步签名**：纯 CPU 操作异步化无收益；下游线程池并发天然并行。
- **DFS 继承 BFS**：过滤/打分/限额同构只差容器语义；对比 crazy.py（独立实现+mmh3/bitarray/numpy）是实验版分叉样本。
- **BFF 平行实现**：按层批 vs 按优先级单发控制流差异大到继承绕远；元组序免比较器是堆标准手法。
- **ContextVar 而非实例标志**：并发多任务下实例标志串扰；stream finally 复位保证弃用能解锁。
- **filters 异步 scorers 同步**：filter 要看页面内容（网络 IO）；scorer 排序 URL 已够用。
- **vs scrapy Rule DSL**：显式对象组合可单测可序列化（resume_state）。

## 6. 新人提示

- 分块器：LLM 长文→OverlappingWindow；主题→TopicSegmentation（extract_keywords 坏的，L122）；不切→Identity（html 抽取自动用）。
- BFS/DFS/BFF：全覆盖→BFS；目标深处→DFS；有 scorer→BFF 配 score_threshold（默认 -inf）。
- ContentRelevance/SEOFilter 的 apply **每候选 URL 发一次 head 请求**——先 URLPatternFilter 粗筛。
- CompositeScorer lru_cache 同 URL 零成本，但**改参不失效缓存**，调试后换 URL 或新实例。
- `_dfs_seen` ≠ visited：发现期去重 vs 已爬记录，resume_state 分存（dfs_strategy.py:52-54）。
- 别对 `types.AsyncWebCrawler` 做 isinstance——占位 Union；判型 import 真类。crazy.py 类名同名实现独立，import 指生产路径。
