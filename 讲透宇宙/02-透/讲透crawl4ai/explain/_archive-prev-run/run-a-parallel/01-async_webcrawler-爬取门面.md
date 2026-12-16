# 01 · async_webcrawler.py —— 爬取门面与编排核心

> 源码：`crawl4ai/async_webcrawler.py`（1262 行）· 图谱节点 `file:crawl4ai/async_webcrawler.py` + `class:...:AsyncWebCrawler` · 14 层图谱中位于 **L06 爬取编排核心**（导览 step-03「一次 arun 的完整旅程」）

**篇首勘误（源码核实）**：
1. 本文件 `arun_many`（L990）、`aseed_urls`（L1144/L1147）、`amap_domain`（L1238）的签名注解使用了 `Union`/`Dict`/`Any`，但全文件只有 `from typing import Optional, List`（L7），未导入这三个名字。Python ≤3.13 在执行 `def` 语句时会立即求值注解 → `import crawl4ai` 即抛 `NameError`（该机制已在 Python 3.12 上独立复现）；只有 Python 3.14+（PEP 649 惰性注解）能侥幸跑过，而 `pyproject.toml` L10 声明 `requires-python = ">=3.10"`。也就是说声明支持面与实际可导入面不一致，这是新人最先会撞上的版本坑。
2. 类属性 `_domain_last_hit = {}`（L113）全仓只有定义、零消费（`async_dispatcher.py:96` 的同名实例属性属于另一个类自己的字段），是死变量。

## 1. 角色定位

一句话：**AsyncWebCrawler 是整个库对外的总门面——把浏览器策略、缓存数据库、抓取策略、markdown 生成、结构化抽取、深度爬取装饰器全部拼装成一条 `arun()` 流水线**，用户 90% 的使用场景只接触这一个类。

在 14 层图谱里，它承上启下：向上承接 L02 包入口 `__init__.py` 的 re-export（用户 `from crawl4ai import AsyncWebCrawler` 即得），向下同时踩住 L03（数据库/日志/缓存）、L04（浏览器策略）、L07（内容抓取）、L11（深度爬取装饰）四个层——是全库扇出最宽的编排点，图谱中仅 `imports` 出边就有 18 条。

## 2. 内部结构

### 2.1 模块头部：命名空间平铺（L1-55）

L22/L24/L25/L40 对四个模块使用 `import *` 再显式复导入关键名（`# noqa: F403`）：

- `from .chunking_strategy import *`（L22）+ `IdentityChunking`（L23）
- `from .content_filter_strategy import *`（L24）
- `from .extraction_strategy import *`（L25）+ `NoExtractionStrategy`（L26）
- `from .async_dispatcher import *`（L40）+ `BaseDispatcher, MemoryAdaptiveDispatcher, RateLimiter`（L41）

这是**旧 API 兼容的命名空间平铺**：早期用户直接 `from crawl4ai.async_webcrawler import RegexChunking`，星号导入保证旧名字可见，代价是命名空间被污染（图谱上表现为到四个策略模块的粗粒度 imports 边）。其余关键导入：`AsyncPlaywrightCrawlerStrategy`（L27-31）、`CacheMode/CacheContext`（L32）、`DeepCrawlDecorator`（L37）、五个配置类（L39）、`CacheValidator`（L54）、`is_blocked`（L55）。

### 2.2 `__init__`（L115-174）：组装顺序即依赖顺序

组装链条刻意安排了顺序：logger 先行（L141，"其他组件可能需要它"）→ 爬取策略（L150，未传入则默认 `AsyncPlaywrightCrawlerStrategy`）→ 目录初始化（L160-162，`~/.crawl4ai` + `cache/`）→ robots 解析器（L165）→ **装饰 arun**（L170-171）：

```python
self._deep_handler = DeepCrawlDecorator(self)
self.arun = self._deep_handler(self.arun)
```

注意这是**实例级方法替换**而非类级装饰——每个 AsyncWebCrawler 实例的 `arun` 都被深度爬取装饰器包过。DeepCrawlDecorator 内部用 `deep_crawl_active` ContextVar 防递归：策略内部再调 `crawler.arun` 时直接走原始路径（见组内第 11 层相关笔记）。`url_seeder` 与 `_domain_mapper` 声明为 `Optional=None`（L173-174），真正用到才懒初始化。

`thread_safe=True` 时创建 `asyncio.Lock`（L157），配合 `arun` 里的 `async with self._lock or self.nullcontext()`（L261）实现同实例串行化；`nullcontext`（L211-214）是手写的异步空上下文——标准库 `contextlib.nullcontext` 不支持 `async with`，这是实用的本地替代。

### 2.3 生命周期四件套（L176-214）

`start()`（L176）：`crawler_strategy.__aenter__()`（L183，浏览器在策略层启动）→ 打版本日志 → **函数体内延迟导入** `cloud_notice.show_once`（L186-189，try/except 包裹，云服务横幅失败不拖垮主流程）→ `ready=True`。`close()`（L194）只是对称地调 `__aexit__`。`__aenter__/__aexit__`（L205-209）桥接 `async with` 用法。`arun` 首行还有自动启动兜底：`if not self.ready: await self.start()`（L253-254）——所以裸调 `arun` 不报错，但每次都付启动浏览器的代价。

### 2.4 `arun()`（L216-727）：全旅程主循环

这是全库最重要的 500 行，完整旅程分七段：

**(a) 缓存上下文与读取**（L265-282）：`cache_mode` 为 None 时默认 `ENABLED`（L266-267）——**不显式传 BYPASS 时新用户往往读到旧缓存**，这是最常见的"为什么结果不更新"问题。`cache_context.should_read()` 命中才查 `async_db_manager.aget_cached_url`。

**(b) Smart Cache 新鲜度判定**（L285-325）：`check_cache_freshness` 开启时进 `CacheValidator`（L288），拿存储的 etag/last_modified/head_fingerprint 与线上 HEAD 对比。三态：FRESH → `hit_validated` 并回写新元数据（L296-310）；ERROR → `hit_fallback` 降级用旧缓存（L311-317）；STALE/UNKNOWN → 置空强制重爬（L319-325）。

**(c) 缓存命中直通**（L329-347/L690-705）：命中还要过一道闸——请求了 screenshot/pdf 而缓存里没有（L343-347）则放弃缓存重爬；直通时 `success = bool(html) or bool(downloaded_files)`（L699），让缓存的二进制下载也能以成功姿态回放。

**(d) 代理轮换**（L357-383）：有 `proxy_rotation_strategy` 时两支——`proxy_session_id` 走粘性会话 `get_proxy_for_session`（L360-373），否则每请求 `get_next_proxy` 轮换（L376-383）。

**(e) 反爬重试双层循环**（L405-553）：外层 attempt（`1 + max_retries` 次，L411）× 内层 proxy（`config._get_proxy_list()`，L412）。每轮把当前代理写回 `config.proxy_config`（L455）再调 `crawler_strategy.crawl`（L465-466）。`raw:` 前缀 URL 跳过一切反爬逻辑（L409/L514）。成功判定考虑二进制下载（L508）；被拦记入 `_crawl_stats` 换下一代理（L518-531）；**单代理单尝试下异常直接 re-raise**（L549-550），保证调用方拿到真实错误；循环结束恢复原始 `proxy_config`（L553）。

**(f) 兜底抓取**（L559-615）：重试+代理全耗尽后若配置了 `fallback_fetch_function`，调用它拿 HTML 再走一遍 `aprocess_html`；处理失败（浏览器已死时 consent 清理需要 Page.evaluate）降级为只含原始 HTML 的最小结果（L599-604）。

**(g) 终检与落缓存**（L617-688）：fallback 成功后**跳过** block 复查（fallback 结果权威，真页面里的反爬 JS 标记会误报，L628-635 四个 skip 条件）；计算 head 指纹供下次新鲜度判定（L663-667）；`should_write()` 则 `acache_url`（L685-686）；包进 `CrawlResultContainer` 返回（L688）。

### 2.5 `aprocess_html()`（L729-985）：内容加工流水线

五段：**prefetch 短路**（L756-775，`quick_extract_links` 只抽链接不做清洗，为播种/深度爬取提速）→ **抓取策略执行**（L797-798，`config.scraping_strategy.scrap(url, html, **params)`，params 来自 `config.__dict__.copy()` 加 kwargs 补充，L788-792）→ **三源 markdown**（L841-856，按 `content_source` 从 raw_html/cleaned_html/fit_html 三路选输入，dict+lambda 分派）→ **结构化抽取**（L909-955，按 `input_format` 选内容、HTML 输入强制 `IdentityChunking`（L936-940）、有 `arun` 用异步否则 `asyncio.to_thread` 兜底（L945-951））→ **prettify**（L966-967）后组装 CrawlResult（L970-985）。base 标签提取在清洗前从原始 HTML 抓（L881-883），保证相对链接解析。

### 2.6 批量与播种三入口（L987-1263）

- `arun_many`（L987）：deep_crawl_strategy 存在时**绕过 dispatcher 直接循环 arun**（L1045-1066，dispatcher 只认单结果返回类型）；否则默认组装 `MemoryAdaptiveDispatcher + RateLimiter`（L1068-1080）；`transform_result` 把任务统计回填为 `dispatch_result` 属性（L1082-1097）；流式/批量两形态（L1122-1140），finally 里自动释放粘性代理会话（L1108-1120）。
- `aseed_urls`（L1142）：懒初始化 `AsyncUrlSeeder`（L1188），config 与 kwargs 以 clone 方式合并（L1194），单域/多域分派（L1209-1229）。
- `amap_domain`（L1233）：懒初始化 `DomainMapper`（L1254），八源发现（sitemap/Common Crawl/Wayback/CT 日志/路径探测/robots 挖掘/feed/首页链接）。

### 2.7 组合关系：AdaptiveCrawler 的 `_owns_crawler` 代管

`adaptive_crawler.py` 的 AdaptiveCrawler 把 AsyncWebCrawler 当内嵌引擎：构造时记录 `self._owns_crawler = crawler is None`（L1313），`digest()` 里没传 crawler 才自建并 `__aenter__`（L1349-1351），finally 中**只有自己拥有的才 `__aexit__` 关闭**（L1471-1472）。这是"组合优先于继承 + 所有权契约"的教科书实现——外部传入的 crawler 生命周期归调用方，绝不代杀。

## 3. 外部连接（图谱边对照）

图谱中 `file:crawl4ai/async_webcrawler.py` 出边 18 条 imports + 2 条 contains/exports + 3 条 calls，几乎全部是 import 聚合边（平铺 star import 的直接后果）。核心依赖方向：

- → L03 基础设施：`async_database.py`（async_db_manager，L21）、`async_logger.py`（L38）、`cache_context.py`/`cache_validator.py`（L32/L54）
- → L04 引擎：`async_crawler_strategy.py`（L27-31）
- → L07/L09/L10 策略：`content_filter_strategy.py`（L24）、`chunking_strategy.py`（L22）、`extraction_strategy.py`（L25）、`markdown_generation_strategy.py`（L33）
- → L11 深度爬取：`deep_crawling`（L37）
- → 组外但值得记：`cloud_notice.py`（depends_on 边，L186/L643 两处函数体内延迟导入）、`antibot_detector.is_blocked`（calls 边，L518/L636）
- 入边方面，`__init__.py`、`adaptive_crawler.py`、`extraction_strategy.py`、`install.py` 等反向依赖本文件（后者均为函数体内延迟导入，见 NOTES-DIGEST batch-1/6/7 条目）。

## 4. 数据流：一次典型 arun 调用

```
arun(url, config)                        L216
 ├─ 自动 start（浏览器启动）               L253
 ├─ CacheContext(url, cache_mode)         L270
 ├─ [读缓存] aget_cached_url               L282
 │   └─ check_cache_freshness → CacheValidator   L288
 │       ├─ FRESH → hit_validated 直通返回  L296/L705
 │       └─ STALE → cached_result=None     L325
 ├─ [代理轮换] rotation.get_next_proxy     L376
 ├─ robots.txt 检查（可 403 短路）          L391
 ├─ attempt × proxy 双层循环               L425/L442
 │   ├─ crawler_strategy.crawl()           L465   ← 真正的浏览器交互（L04/L04'）
 │   ├─ is_blocked(status, html)           L518   ← 反爬判定（L05）
 │   └─ aprocess_html()                    L480/L729
 │       ├─ prefetch 短路                   L757
 │       ├─ scraping_strategy.scrap()      L797   ← 清洗/媒体/链接（L07）
 │       ├─ markdown_generator.generate_markdown  L885  ← 三源选择（L07/L08）
 │       └─ extraction_strategy.arun()     L946   ← LLM 抽取（L10）
 ├─ fallback_fetch_function（可选）        L573
 ├─ head_fingerprint 计算                  L667
 ├─ [写缓存] acache_url                    L686
 └─ return CrawlResultContainer(result)   L688
```

命中缓存时整条右子树全部跳过——`cache_mode` 是性能的第一杠杆。

## 5. 设计决策

1. **门面 + 策略全委托**：本类不做浏览器操作/清洗/抽取，全部委托给 config 携带的策略对象。替代方案（构造参数族）会让"同浏览器不同抽取配置"需要多个 crawler 实例；现状是配置进 `arun`、引擎进构造。
2. **配置对象迁移 + kwargs 残留**：docstring 保留 Old way/New way 对照（L225-240），`aprocess_html` 里 merge 进 params（L791-792）。代价是参数溯源困难——config 优先，kwargs 只补缺席键。
3. **CrawlResultContainer 单结果代理**：返回容器而非裸 CrawlResult（L248-250），属性访问委托底层单元素，让 arun/arun_many/深度爬取的用户代码形态统一。
4. **两级容错的静默度控制**："仅剩一条路时 re-raise"（L549-550）是精心校准的——多条路时错误记入 crawl_stats 继续，单路时绝不吞异常。
5. **import * 平铺 vs 显式 re-export**：前者保旧命名空间，与 `__init__.py` 的显式 `__all__` 白名单形成"包面干净、模块面宽松"双轨。

## 6. 新人提示

- **第一坑就是版本**：篇首勘误 1 的 `Union` 未导入意味着 Python ≤3.13 环境 `import crawl4ai` 理论上直接 NameError。修复只需在 L7 补 `Union, Dict, Any`。
- **缓存默认 ENABLED**：调试期永远显式 `cache_mode=CacheMode.BYPASS`，否则你在排一个已被修好的旧 bug。
- `arun` 被 DeepCrawlDecorator 实例级替换（L171）：调试器里单步会先进装饰器；`deep_crawl_strategy=None` 时透传等价于原函数。
- `raw:` 前缀 URL 是"喂 HTML 假装爬取"的测试通道：跳过 robots/反爬/代理全套（L409/L514）。
- `arun_many` 与深度爬取互斥地绕过 dispatcher（L1045-1066）：配了 deep_crawl_strategy 就没有内存自适应/限流保护。
- 排障第一现场：`crawl_result.crawl_stats`（L417-423 初始化、L648 回填）记录 attempts/retries/proxies_used/fallback_fetch_used/resolved_by。
