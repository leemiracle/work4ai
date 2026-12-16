# 03 · async_webcrawler.py：AsyncWebCrawler 编排核心

> 源码：`crawl4ai/async_webcrawler.py`（1262 行）。行号锚基于 commit cae74b2 源码核实。

## 一、角色定位

图谱 **L06「爬取编排核心」** 顶点、全库门面——`async with AsyncWebCrawler() as crawler: await crawler.arun(url, config)` 写的就是这里。imports 入边 4 条（__init__/install/deep_crawling.crazy/adaptive_crawler），出边却多达 18 条，横跨 L02/L03/L04/L06/L07-L10/L11/L05——**全库唯一同时 import 五个层的模块**。tour step-03「一次 arun 的完整旅程」以此为锚。单类 `AsyncWebCrawler`（58）+ 六方法族：生命周期、`arun`（216）、`aprocess_html`（729）、`arun_many`（987）、`aseed_urls`（1142）、`amap_domain`（1233）。

## 二、内部结构

**构造与自启（115-174）**。策略缺省 AsyncPlaywrightCrawlerStrategy；建 `.crawl4ai/` 与 `cache/` 目录；最关键一行 **`self.arun = self._deep_handler(self.arun)`，handler 即 DeepCrawlDecorator(self)（async_webcrawler.py:170-171）**——实例级方法替换，给了 deep_crawl_strategy 就透明变深爬。thread_safe=True 配 asyncio.Lock，否则 nullcontext（212）空转。

**arun 主循环（216-728）**五段：

①**缓存段（270-329）**：cache_mode 缺省补 ENABLED；`CacheContext.should_read()` 才查 async_db_manager；命中且 `check_cache_freshness=True` 进「Smart Cache」——`CacheValidator` 用 etag/last_modified/head_fingerprint 三信号验新鲜（282-313），FRESH 置 `hit_validated` 并回写元数据，ERROR 降 `hit_fallback`，STALE 丢弃强制重爬。缓存还要过资格检查：请求 screenshot 但缓存没有则作废（339-341）。

②**代理轮换段（356-385）**：有 proxy_rotation_strategy 时，给了 proxy_session_id 走 `get_proxy_for_session`（粘性会话），否则每请求轮换。

③**抓取重试段（401-569）**：`_max_attempts = 1 + max_retries` 外层重试 × `_proxy_list` 内层代理轮转。每轮设代理 → `strategy.crawl` → `sanitize_input_encode` 洗响应 → 进 `aprocess_html` 加工 → 回填 status_code/redirected_url/ssl_certificate 等十余透传字段（489-506）→ `is_blocked(status_code, html)` 判封锁（510-521，raw: URL 与 placeholder_html 豁免）→ 未封锁 `_done=True` 跳出。异常分级：单代理单次尝试直接 re-raise 保真（551-555），有余量则吞掉换下一个。`_crawl_stats` 全程记账（attempts/proxies_used/resolved_by），最终挂 `crawl_result.crawl_stats`（636）。

④**兜底段（572-625）**：重试与代理全灭后 `fallback_fetch_function`（用户注入的异步取页函数）是最后手段；其结果**跳过 is_blocked 复查**——注释点名 Walmart 页带 PerimeterX JS 标记会误报，fallback 结果权威（628-632）。blocked 置 `success=False` 并触发 `cloud_notice.show_blocked`（每天至多一次的云服务横幅，641-646 函数体延迟 import）。

⑤**落缓存段（677-679）**：`should_write() and not cached_result` 才 `acache_url`。异常兜底用 utils 的 `get_error_context` 把行号+源码上下文塞进 error_message（690-703）——报错自带案发现场。

**aprocess_html（729-986）**：入口先 **prefetch 短路**（749-768）——`config.prefetch=True` 时只跑 `quick_extract_links` 抽链接就返回，markdown/抽取全跳过，为深爬省预算。正常路径：`scraping_strategy.scrap(url, html, **config.__dict__)`（806，配置字典直接摊开传参）→ 拆 cleaned_html/media（tables 从 media pop）/links/metadata → `preprocess_html_for_schema` 生成 fit_html（855）→ markdown 按 `content_source` 三选一（raw/cleaned/fit，874-880 的 dict-lambda 分发）→ `generate_markdown`（885-890）。抽取段（916-963）：input_format 从五键字典选输入，`fit_markdown` 缺失回落 markdown；HTML 系输入用 IdentityChunking 免切块；优先 `extraction_strategy.arun`，否则 `asyncio.to_thread` 兜底（949-955）——**有无 arun 是能力探测而非类型断言**。

**arun_many（987-1140）**：deep_crawl_strategy 在场则绕开 dispatcher 逐 URL 调被装饰的 arun（1043-1066）；否则缺省 `MemoryAdaptiveDispatcher + RateLimiter(base_delay=(mean_delay, mean_delay+max_range), max_delay=60, max_retries=3)`（1071-1081）。`transform_result` 给每结果挂 DispatchResult（task_id/内存/耗时，1083-1099）；finally 里 `maybe_release_session` 自动释放粘性代理会话（1108-1121）。

**hook 体系——澄清**：AsyncWebCrawler **不持有 hooks**。生命周期钩子在策略层：AsyncPlaywrightCrawlerStrategy 建 `self.hooks`（async_crawler_strategy.py:101-102），set_hook/execute_hook（186-203）；HTTP 策略另有 before_request/after_request/on_error（async_crawler_strategy.py:2539-2544）。而 async_configs.py:277 把 `"hook"/"hooks"` 列为 UNTRUSTED 禁字段——网络请求体永远不能注册钩子。

## 三、外部连接（图谱边）

出边 18 条（见角色定位）；入边 4 条，其中 adaptive_crawler 继承包装它做自适应深爬。与 dispatcher 是反向控制：arun_many 把 `crawler=self` 交给 dispatcher，运行时传引用而非 import——图上看不见的动态耦合。

## 四、数据流

单 URL：arun → 缓存读段 → RobotsParser.can_fetch 门禁（391-404，被拒返回 status 403）→ 重试×代理双循环 → strategy.crawl（Playwright 或 httpx）→ aprocess_html（scrap → markdown → extraction）→ 回填元数据 → is_blocked 复查 → head_fingerprint 计算（663-669，为下次 Smart Cache 做准备）→ 缓存写段 → CrawlResultContainer 包装返回（代理属性访问保旧 API）。URL 三形态同走 arun：`file://` 本地、`raw:` 内嵌 HTML（全程豁免 antibot 与 fallback，414-417 注释）、常规 http(s)。

## 五、设计决策

1. **实例级方法装饰而非继承**——深爬装饰用户无感、子类不被侵入；代价是 arun 装饰后可能返回 List[CrawlResult]，arun_many 的 isinstance 分支在还这笔债。
2. **重试矩阵外层重试×内层代理 + 异常分级**——保真调试信息与最大化成功率的折中。
3. **Smart Cache 三信号验证 + 分级 cache_status**——缓存命中不再是二值语义。
4. **能力探测式异步**——第三方策略只实现同步 run 也能工作；HTML 输入自动 IdentityChunking 免得对 DOM 无意义切分。
5. **prefetch 短路放 aprocess_html 而非 arun**——缓存命中的 HTML 也能走 prefetch 抽链接，复用最大化。

## 六、新人提示

- **勘误（任务书口径）**：本文件没有 `aprocess_url`，内容流水线叫 **`aprocess_html`**（729）；arun 是唯一单 URL 入口。
- **cache_mode 默认 ENABLED**（268-269）：调试期反复 arun 同一 URL 拿的是 SQLite 旧页，要 `cache_mode=CacheMode.BYPASS`；五态语义见 cache_context.py。
- **is_blocked 的下载盲区**：PDF/压缩包等 html 为空是设计行为（内容在 downloaded_files），失败判定认 `bool(html) or bool(downloaded_files)`（498-503 注释）。
- **`config.__dict__.copy()` 摊传参（798-803）**：给 CrawlerRunConfig 加自定义字段会静默流进 scrap，命名冲突被吞。
- **arun 被装饰后可能返回 List 或 AsyncGenerator**：深爬配置下直接 `result.markdown` 会炸，先 isinstance 判类型。
- **thread_safe 只是 asyncio 级锁**（170）：跨线程共享同一实例不安全，多线程各起实例或用 dispatcher。
- **错误消息里的「_crawl_web」是历史残留**（693）——方法早已改名 arun，文案没跟着改，代码库搜不到该函数属正常。
