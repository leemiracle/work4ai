# 09 · deep_crawling —— 三策略遍历 + filter/scorer 双族 + crazy.py 死代码甄别

> 勘误注记（源码核实）：①图谱摘要称 CompositeScorer"可选 min-max 归一化加权求和"——`normalize=True` 实为**按评分器数量求平均**（scorers.py:141-143）；②图谱摘要称 PathDepthScorer"高斯型曲线"——实为 `1/(1+d)` 衰减（scorers.py:245）；③crazy.py 三重死证据：注释自述（L2-3）、不在 `__init__.py` 导出、mmh3/bitarray 不在 pyproject——且 `__slots__` 未含 `semaphore`（L312）构造器却赋值（L324），实例化即 AttributeError；④`ScoringStats` 的 min/max 追踪 bug：`update()` 只在非 None 时比较（scorers.py:41-46），首值永不落账，get_min/get_max 退化为均值（L52-62）。

## 1. 角色定位

图谱 L11「深度爬取与领域发现」共 9 节点，覆盖 deep_crawling/ 目录 8 文件（3064 行）。它把"单页爬取"变成"站点遍历"：`AsyncWebCrawler.__init__` 用 `DeepCrawlDecorator` 包装 `arun`（async_webcrawler.py:169-171），`config.deep_crawl_strategy` 非空时调用转交策略对象（base_strategy.py:21-28）；策略再以 `config.clone(deep_crawl_strategy=None)` 逐页回调 `crawler.arun_many`（bfs_strategy.py:262），"策略控图、爬虫执行"分工。filter 族管准入、scorer 族管优先级、策略族管遍历序。

## 2. 内部结构

**base_strategy.py（159 行）**：`DeepCrawlDecorator`（L10-43）以 `ContextVar` 防递归（L12/L21）；`DeepCrawlStrategy` ABC（L45-158）定契约——`_arun_batch`/`_arun_stream` 抽象入口、具体 `arun` 按 `config.stream` 分发（L102-105）、`can_process_url`/`link_discovery`/`shutdown` 三钩子。

**bfs_strategy.py（441 行，事实默认实现）**：构造器 max_depth/filter_chain/url_scorer/include_external/score_threshold(-inf)/max_pages(inf) + 断点续爬三钩子（L25-60）。`can_process_url`（L62-82）urlparse 三查（http/https、netloc 含点），**depth=0 起始 URL 豁免过滤链**（L79）。`link_discovery`（L133-205）：内链+可选外链→归一化→visited→过滤→打分淘汰（L178-184）→容量超限按分截断（L190-196）。`_arun_batch`（L207-310）/`_arun_stream`（L312-422）同骨架：逐层 while、层内批爬、每页写 depth/parent_url、成功页才发现新链。

**bff_strategy.py（437 行）**：`BestFirstCrawlingStrategy` 遍历核心改 `asyncio.PriorityQueue`，队列元组 `(score, depth, url, parent)` **取负分实现最大堆**（L235/L301/L333，读回 `-score` 还原）；`BATCH_SIZE=10`（L19）批量出队；`results_by_url` 把按完成序到达的结果**重排回优先序**（L290-292，防网络时序影响后续排序）；打分移到入队时（L325），并多一条 `queued_depth <= new_depth` 跳过规则（L186-188）——已在更浅深度排队就不重复入队。

**dfs_strategy.py（333 行）**：`DFSDeepCrawlStrategy` 继承 BFS 版（L10）复用过滤/评分/上限；遍历改栈式单页爬（`arun_many(urls=[url])` L79），新链 `reversed()` 入栈保"先发现先深挖"（L102-104）；自带 `_dfs_seen` 去重集（L22），`link_discovery` 重写后弃父类 visited 改用 seen（L251-253/L293）。

**filters.py（697 行，5 具体+链）**：`FilterChain` 责任链——同步过滤器依序短路（L97-103），异步结果 gather 全员判定（L105-113）；`URLPatternFilter` 模式归 SUFFIX/PREFIX/DOMAIN/PATH/REGEX 五型分别编译（L133-216），前缀带边界校验防 `/foo` 误配 `/foobar`（L242-246），`apply` 挂 `@lru_cache`（L218）；`ContentTypeFilter` 约 90 项扩展名→MIME 表，无扩展名放行（L414-415）；`DomainFilter` frozenset+子域判断（L462-465）；`ContentRelevanceFilter` 异步 peek head 做"BM25"打分（L532-548）——IDF 公式 L577 用**文档内词频**冒充语料文档频率，数学残缺；`SEOFilter` 七因子加权（noindex 一票零分，L593-697）。

**scorers.py（518 行，6 具体）**：`URLScorer` ABC 权重 float32 存储（L68）；`CompositeScorer` 聚合求均值（L141-143）；`KeywordRelevanceScorer` 命中数/关键词数归一（L180-188），`_url_bytes`（L169-172）零调用死方法；`PathDepthScorer` 衰减 1/(1+d)（L239-245）；`ContentTypeScorer` `.html$` 型模式拆精确表+正则兜底（L262-270）；`FreshnessScorer` URL 抽年份查表（L402-412），**current_year 默认 2024**（L335/L383）使 2025+ 页面得默认 0.5 分；`DomainAuthorityScorer` top-5 快道（L447-453）——快道留原始大小写而权重表全小写（L440-443），大写域名绕过快道。

**crazy.py（432 行，死代码）**：自述玩笑（L2-3）；自带与生产版**同名冲突**的三个类（L168/L227/L310），外加 BloomFilter(mmh3+bitarray) 与"量子批大小"黄金比例公式（L249-307）。

## 3. 外部连接（图谱边）

- **上行入口**：async_webcrawler.py:37/L170-171 包装 arun；`arun_many` 遇 deep_crawl_strategy **整体绕过 dispatcher** 逐 URL 串行调 arun（L1040-1066，注释言明 dispatcher 消化不了 List[CrawlResult] 返回型）。
- **模型/工具侧**：`TraversalStats`/`CrawlResult` 来自 models；`normalize_url_for_deep_crawl`/`HeadPeekr` 来自 utils；`AsyncWebCrawler/CrawlerRunConfig` 经 `..types` 延迟导入避免环（base_strategy L7）。
- **包出口**：`__init__.py` 导出三策略 + 全部 filter/scorer 公共类（L2-24），crazy 不在其中。

## 4. 数据流

以 BFS 批模式为例（bfs_strategy.py:207-310）：起始 (start_url, None) 入层 → while 层非空：容量截断（L254-256）→ clone 配置（L262）→ `arun_many(urls)` 整层并发 → 每结果写 depth/parent_url 进 metadata（L268-271）→ 成功页 `_pages_crawled += 1` 并 `link_discovery`（L275-280）：归一化→visited→filter→scorer→按分截断→入 next_level+depths。stream 差异：visited 爬前预登记（L360）、逐条 yield（L384）、零结果层告警防死循环（L404-407）。断点续爬：resume_state 恢复四元状态（L221-228），on_state_change 每页外吐快照（L283-293）。

## 5. 设计决策

1. **装饰器劫持而非 API 分叉**：用户仍调 `crawler.arun(url, config)`，深爬只是 config 多一个策略字段；`ContextVar` 防并发串扰（base_strategy.py:12）。
2. **策略控图 + 爬虫控页**：clone 掉策略再回调 arun_many，遍历与单页执行解耦；BFF/DFS 复用同批钩子只换队列结构。
3. **三层淘汰漏斗**：filter（硬准入）→ score_threshold（软淘汰）→ max_pages 按分截断——"要不要"与"先要谁"正交。
4. **公平性机制**：BFF 负分堆 + `_dfs_seen` 发现即去重；BFS 用 `dict(reversed(current_level))` 保"首父优先"（L259）。

## 6. 新人提示

- 三策略构造器都写 `filter_chain: FilterChain = FilterChain()`（bfs L28/bff L39）——**可变默认参数**，多实例共享同一 FilterChain（连带 stats）；要隔离请显式传。
- BFS/DFS 的 `link_discovery` 把 link 分数写进**来源页** `result.metadata["score"]`（bfs L199-204/dfs L328-331），同页多链接互相覆盖——与 BFF 写目标页自身（bff L301）不一致，排序分析别混读。
- `should_cancel` 回调异常 fail-open（bfs L127-129）：抛错只告警继续爬。
- FreshnessScorer 评当年页面必须显式传 `current_year`（默认 2024 会把新页面全打 0.5 分，L335/L383）。
- `arun_many + deep_crawl_strategy` 是逐 URL 串行深爬（async_webcrawler.py:1046-1066），dispatcher 的并发/内存管控不罩深爬。
- crazy.py 误 import 即撞 ImportError（mmh3/bitarray 未声明）或实例化 AttributeError——作者留的行为艺术。
- filter/scorer 挂 lru_cache（filters.py:218/scorers.py:115）——缓存命中时 `_update_stats` 不执行，重复 URL 不进统计，监控数字偏低先想到这。
