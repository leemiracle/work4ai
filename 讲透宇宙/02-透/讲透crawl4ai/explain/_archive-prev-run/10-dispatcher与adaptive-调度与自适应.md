# 10 · async_dispatcher 与 adaptive_crawler —— 调度与自适应

> 勘误注记：①任务书"SemaphoreDispatcher 四件套"口径核实：文件内实为 **RateLimiter + BaseDispatcher + MemoryAdaptiveDispatcher + SemaphoreDispatcher 四类**（L28/L89/L148/L639），Semaphore 本身只是其并发原语；②两实现 `run_urls` **参数序相反**——MemoryAdaptiveDispatcher 是 `(urls, crawler, config)`（L374-379），SemaphoreDispatcher 是 `(crawler, urls, config)`（L762-767），async_webcrawler.py:1136 全靠关键字调用调和；③EmbeddingStrategy 存在 prompt/解析不一致隐患：map_query_semantic_space 的 prompt 要 LLM 返回"JSON array of strings"（adaptive_crawler.py:739），但 L788 按 `variations['queries']` 取 dict 键——LLM 严格照指令返回数组时该行 TypeError（L763 注释掉的 mock 恰是 dict 形态）。

## 1. 角色定位

一句话：dispatcher 管"并发池"——多 URL 任务怎么排、限速、防内存爆；adaptive_crawler 管"爬多少才够"——置信度估计驱动的信息增益循环。

14 层图谱中：async_dispatcher 位于**编排层**（arun_many 之下的任务调度子层，async_webcrawler.py:991 dispatcher 参数注入）；adaptive_crawler 是**旁路子系统**（独立于 arun 主循环的 agent 式爬取器，自带策略对象与状态机）。

## 2. 内部结构

**async_dispatcher.py（788 行）四类**：

- **RateLimiter（L28-85）**：按域名状态机（DomainState 记时间/延迟/失败数）。`wait_if_needed`（L45-63）爬前等待；`update_delay`（L65-85）爬后调——429/503 命中 `×2×jitter` 退避封顶（L75-77），超 max_retries 判死；成功 `×0.75` 缓降。
- **BaseDispatcher（ABC，L89-145）**：抽象面 crawl_url/run_urls；`select_config`（L101-125）config 列表按 `is_match(url)` 首中——多站点路由器。
- **MemoryAdaptiveDispatcher（L148-637）**：旗舰。三阈值：90 进压力/95 critical 重排队/85 恢复（L151-153）。`_memory_monitor_task`（L175-215）后台协程采 `get_true_memory_usage_percent()`（L178，真身 utils.py:3708——按真实可用内存算，规避页缓存虚高）；**持续超阈 600s raise MemoryError 熔断**（L190-198），主循环见 monitor 死亡即取消重抛（L403-408）。公平重排：`asyncio.PriorityQueue`（L170）；`_get_priority_score`（L217-226）——等待超 fairness_timeout(600s) priority 变负插队补偿，常规按 retry 排；`_update_queue_priorities`（L471-528）周期 drain-and-refill（L483 5s 超时防卡死）。crawl_url（L228-372）在 critical 下重排队+retry+1 返回 "requeued" 占位（L289-317）；psutil 差值记内存（L271-272）。run_urls（L374-469）无压力贪心填槽（L411-437），`asyncio.wait(FIRST_COMPLETED, timeout=0.1)` 收割（L441-443）。run_urls_stream（L530-636）：requeued 不计数不 yield（L603-605），finally 逐个 cancel+gather+排空+await monitor（L620-634）——防关流后浏览器页泄漏。
- **SemaphoreDispatcher（L639-788）**：朴素版。`asyncio.Semaphore(semaphore_count)` 全局限流（L773），gather 收割（L785）；无监控/优先级/重排——对照组。

**adaptive_crawler.py（1922 行）**：

- **CrawlState（L27）**：状态机（crawled_urls/knowledge_base/pending_links/query+统计字段）；save/load（L53/L83）。
- **AdaptiveConfig（L154）**：max_depth/top_k_links/min_gain_threshold/coverage_tau 等。
- **CrawlStrategy（ABC，L277-298）**：四方法契约——calculate_confidence+rank_links+should_stop+update_state。
- **StatisticalStrategy（L301-613）**：零依赖纯统计。confidence = 0.4×coverage+0.3×consistency+0.3×saturation（L324）：coverage 查询词覆盖 sqrt 曲线（L328-367）；consistency 两两 Jaccard（L369-394，O(n²)）；saturation 新词率衰减（L396-411）。rank_links 三分量（L413-526）。
- **EmbeddingStrategy（L615-1290，约 670 行最大类）**：语义空间几何。构造收 embedding_model+双 llm_config（L618）；四处函数体延迟 import（L674/L728/L878/L1235）。`map_query_semantic_space`（L726-802）：LLM 生成 1.3×n 查询变体（L731 留 30% 验证）→ 嵌入点云。`compute_coverage_shape`（L804-827）：docstring 说 alpha shape，实现是"质心+标准差+最大半径"模型（L812-814）；`_sample_boundary_points`（L829-839）是空列表占位。`calculate_confidence`（L988-1014）：L2 归一化 `Q @ D.T` 每查询最佳余弦；L1018-1087 保留注释掉的旧版。should_stop（L1155）+get_quality_confidence（L1206）双通道。
- **AdaptiveCrawler（L1292-末）**：门面。`digest`（L1330-1449）：resume 或新建 → Embedding 策略先扩查询空间（L1356-1364）→ 初始页入库 → 循环 {confidence → should_stop → rank → min_gain 短路（L1404）→ top_k 批爬 → update_state}；export/import_knowledge_base（L1781/L1845）。

## 3. 外部连接（图谱边对照）

- async_dispatcher imports：async_configs/models/components.crawler_monitor/types/utils（get_true_memory_usage_percent L25）；被 async_webcrawler.py:40-41 消费——L1068-1073 默认构造 MemoryAdaptive，L1125 stream，L1136 关键字调 run_urls。
- dispatcher→crawler 回连：`self.crawler.arun(url, session_id=task_id)`（L320/L704）。
- async_webcrawler L1040-1043：**深爬绕过 dispatcher 直调 arun_many**（返回契约只认单页结果）。
- adaptive_crawler：models+AsyncWebCrawler（L1350 延迟实例化手动 `__aenter__`）+utils 四处延迟。
- CrawlerMonitor 被两 dispatcher 注入共享。

## 4. 数据流（一次典型运行）

批量：`arun_many(urls, dispatcher=MemoryAdaptiveDispatcher(rate_limiter=RateLimiter()))` →

1. 每 URL 生成 uuid task_id 入优先队列；
2. monitor 协程每秒采内存%；主循环贪心填槽；
3. crawl_url：select_config → 域级等待 → critical 则 requeue → 否则 crawler.arun → psutil 记内存 → 调退避 → CrawlerTaskResult；
4. 压力模式停取新只收割；每轮重排防饿死；
5. 完成 → cancel monitor → 返回结果。

自适应：`AdaptiveCrawler("embedding")` → `digest(url, query)` → LLM 造查询点云 → 首页入库 → 置信循环 → 饱和/min_gain 短路 → state 可 resume。

## 5. 设计决策

- **三阈值+迟滞**：单阈值 90% 附近抖动；85 恢复线造缓冲带。memory_wait_timeout 熔断是"宁可失败不可 OOM"。
- **drain-and-refill 而非堆更新**：asyncio.PriorityQueue 无 decrease-key；排干重排换公平性。
- **requeue 而非等待**：critical 下阻塞占协程槽位；占位结果+重排让调度器降速。
- **stream finally 逐个 cancel**：async 生成器弃用时不自动跑 finally；显式 gather 保证资源释放确定性（L616-624 注释自陈）。
- **adaptive 四方法契约**：统计/嵌入共享"评估-排序-停机-吸收"骨架但数学内核异构；_create_strategy（L1315）工厂化。
- **vs 原生 Semaphore**：MemoryAdaptive 是微型资源调度器（k8s 式压力驱逐），动机是 Playwright 页面对象内存峰值不可预测。

## 6. 新人提示

- 选型：常规批量→MemoryAdaptive（默认）；内存充裕小任务→Semaphore；参数序不同（勘误②），**关键字传参**。
- 三阈值是整机内存视角（非进程 RSS）——容器 cgroup 与宿主读数不一致时漂移。
- RateLimiter 域状态只增不减。
- Statistical 版 consistency O(n²)（L377-386），知识库过千换 Embedding 版。
- `map_query_semantic_space` prompt/解析不一致（勘误③），改 prompt 要 `{"queries": [...]}`。
- digest 的 resume_from 保留旧库但覆盖 query（L1338），embedding 版不重扩查询空间（L1356）。
- 不传 CrawlerMonitor 全静默跳过，无头合法。
