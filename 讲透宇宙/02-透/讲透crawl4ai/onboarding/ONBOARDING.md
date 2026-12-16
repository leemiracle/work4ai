# crawl4ai 新人导览（ONBOARDING）

> 图谱：490 节点/1108 边/14 层/16 步 tour @ `cae74b2`（v0.9.5）。行号锚均经源码逐条核实（2026-11-20），冲突以源码为准。

## 1. 一句话定位与读者

**crawl4ai 把"浏览器渲染后的网页"变成"LLM 直接可食用的产物"**：一次 `arun()` 同时产出清洗 HTML、Markdown、fit markdown（过滤后主体）、媒体链接与结构化 JSON（README.md L6 自述 Apache-2.0 且支撑 Crawl4AI Cloud，unclecode 出品，87.5k★）。

传统爬虫的产物是"数据"，crawl4ai 的产物是"上下文"——fit markdown、主体提取、token 感知分块都为让网页廉价喂进 LLM。爬取只是入口，**剪裁与抽取才是产品**，这是 LLM 时代值得重做一遍爬虫的理由。读者：给 RAG/Agent 喂网页的工程师、做合规采集的开发者、扩展策略族的二次开发者。

## 2. 安装形态与配置体系

Python 单包约 60 个顶层模块，全库 asyncio；核心依赖 playwright/lxml/httpx/aiosqlite/pydantic/rich/click，重 ML 走 pyproject.toml 六组 extras 按需装。

**三种形态**：⑴ **pip 库**——五控制台入口（pyproject.toml L78-83）：`crwl` 主 CLI、`crawl4ai-setup`/`crawl4ai-doctor`（install.py L42/L227）、`crawl4ai-download-models`、`crawl4ai-migrate`（migrations.py L180）。装后链：setup.py 建 `~/.crawl4ai` 骨架 → `post_install` 装 Chromium（install.py L157 起，playwright+patchright 双套）→ `run_migration`（L168）。⑵ **Docker server**——docker-compose.yml 起 Gunicorn（端口 11235），服务端在 deploy/docker/；客户端 `Crawl4aiDockerClient`（docker_client.py L28）JWT 登录（L49）、`crawl` 可流式（L126）。⑶ **配置文件**——CLI 四路选项吃 YAML/JSON（cli.py L1016-1019：-B/-C/-f/-e 对应 Browser/Crawler/Filter/Extraction）。

**两大巨类**（async_configs.py，2803 行）：`BrowserConfig`（L929，44 参数）管"怎么拿页面"，`browser_mode`（L942-947）一肩四挑——builtin（自起+自动置 use_managed_browser，L1172-1174）/dedicated（默认，L1045）/cdp/docker（L1176-1178），L1171-1184 翻译成内部标志（"cdp" 漂移见 §8⑥）；`CrawlerRunConfig`（L1592，899 行）管"拿到页面后的一切"，`__init__` 恰 100 参数（AST 实测）——**这 100 个参数就是全库能力目录**。配套小类 11 个（ProxyConfig L801、LLMConfig L2492 等）。

## 3. 目录导览（按 14 层）

| 层 | 名称 | 要点 |
|---|---|---|
| L01 | 配置打包安装 | 五入口；install.py 装后动作者 |
| L02 | 入口与公共契约 | re-export 全 API；双巨配置；models 产物族；utils 3786 行 |
| L03 | 日志数据库缓存 | rich 日志；aiosqlite 单例；CacheMode 五态 |
| L04 | 浏览器引擎网络 | 双引擎；CDP 管理；代理；SSL/egress |
| L05 | 反爬与 JS 注入 | 宁可误报检测（antibot_detector.py L7）；UA 合成；注入脚本 |
| L06 | 爬取编排核心 | AsyncWebCrawler 门面；双派发器；播种；自适应 |
| L07 | 抓取与格式转换 | LXML 抓取；markdown；表格；PDF 子包 |
| L08 | 内置 html2text | vendored 2024.2.26（L30） |
| L09 | 过滤与分块 | 三过滤+lxml 加速版；七分块器 |
| L10 | LLM 抽取提示词 | 十类抽取策略；提示词库；模型装载 |
| L11 | 深爬与领域发现 | Decorator 透明接入；BFS/DFS/BFF；过滤器+评分器 |
| L12 | C4A 脚本编译器 | Lark EBNF+五遍编译+no-exceptions 门面 |
| L13 | CLI 云服务插件 | click CLI；CrawlerHub；cloud/docker |
| L14 | 遗留实现 | Selenium 同步旧线，基本断链 |

主干 L02+L06（约六成理解成本），深水区 L04/L07，L14 只读历史语义。

## 4. 核心链路精讲：CLI arun 一次旅程

**入口**：`crwl <url>` → cli.py L629 click 组 → `crawl` 命令（L1014）组装配置 → `run_crawler`（L158）`async with AsyncWebCrawler(config=browser_cfg)`（L159）→ `await crawler.arun(url, config)`（L161）。另有 browser（L638）/config（L1310）/profiles（L1424）子命令组。

**arun 内部**（async_webcrawler.py）：⑴ `arun()`（L216）——构造期已被深爬装饰器包裹（L170-171，见 §5）；⑵ CacheContext（L270），`should_read()`（L281）命中取缓存，`check_cache_freshness` 时条件请求判 304/head 指纹；⑶ 未命中 `crawler_strategy.crawl(...)`（L465）——Playwright 引擎经 `BrowserManager`（browser_manager.py L697）拿页，`ManagedBrowser`（L58）以子进程+CDP 托管带 profile 的浏览器；⑷ `aprocess_html()`（L729）：`scraping_strategy.scrap()`（L797）→ markdown 生成（L836 取 `config.markdown_generator or DefaultMarkdownGenerator()`，L886 产 markdown+fit 双通道）→ 按需 `chunking.chunk()`（L941）→ `extraction_strategy.arun`（L945）；⑸ `should_write()`（L685）落缓存、包 Container 返回。`arun_many`（L987）经 dispatcher 扇出（MemoryAdaptiveDispatcher/SemaphoreDispatcher，async_dispatcher.py L148/L639），配深爬时绕开直调 arun（L1040-1057）。

**双引擎**（async_crawler_strategy.py）：ABC（L37）下 `AsyncPlaywrightCrawlerStrategy`（L47，约 2400 行重引擎）与 `AsyncHTTPCrawlerStrategy`（L2501，httpx 轻通道无 JS）同接口，构造注入更换（L117/L150，默认 Playwright）。

**产物与缓存**：`CrawlResult`（models.py L130）是超集容器（html/markdown/media/links/extracted_content/ssl）；`CrawlResultContainer`（L297）Generic 容器代理属性。CacheMode 五态（cache_context.py L16-20）；两级新鲜度：条件请求判 304，不新鲜再抓 `<head>` 比指纹；落库走 async_database.py 单例（内容哈希去重）。

## 5. 策略族全景：四族 ABC+深爬三级

- **Scraping**（content_scraping_strategy.py）：ABC `ContentScrapingStrategy`（L121）下唯一生产实现 `LXMLWebScrapingStrategy`（L131）——链接分流/媒体提取/SVG 占位/属性清理；PDF 分叉 `PDFContentScrapingStrategy`（processors/pdf/__init__.py L79）。
- **Filter**（content_filter_strategy.py）：ABC `RelevantContentFilter`（L34）三实现——BM25（L382）/Pruning（L542）/LLM（L822），为 fit markdown 提取主体；lxml 加速版在 content_filter_strategy_lxml.py。
- **Chunking**（chunking_strategy.py）：ABC `ChunkingStrategy`（L8）下七种——Identity/Regex/NlpSentence/TopicSegmentation/FixedLengthWord/SlidingWindow/OverlappingWindow。
- **Extraction**（extraction_strategy.py）：ABC `ExtractionStrategy`（L86）下十个类——NoExtraction（L149 空对象）/Cosine（BERT 聚类）/LLM（L533）/JsonCss（L1989）/JsonLxml/JsonXPath/Regex（L2558）等。结构稳定页面优先 JsonCss（零 token）。
- **深爬三级**（deep_crawling/）：`DeepCrawlDecorator`（base_strategy.py L10）外包 arun 透明改道（ContextVar 防递归，L12）；ABC `DeepCrawlStrategy`（L45）下 BFS（bfs_strategy.py L16，逐层+过滤链）/BestFirst（bff_strategy.py L22，评分出队）/DFS（dfs_strategy.py L10，**直接继承 BFS** 只改遍历序）。filters.py 八过滤器与 scorers.py 评分器决定"爬什么、先爬什么"。

## 6. 设计决策

**① 一切皆策略的 ABC 注册范式**：§5 四族 ABC 全部"极少方法+config 注入即插即换"，无中央注册表。插件中枢推到极致：hub.py `BaseCrawler.__init_subclass__`（L24-35）在子类化瞬间校验 run 必须 async 且签名合规，`CrawlerHub` 用 importlib 扫 crawlers/ 动态注册（L47/L61）——丢进目录就被发现。代价是 100 参数 RunConfig 成为组装总线，字段间有隐式约束（PDF 两策略必须配对，§8⑦）。

**② `@_with_defaults` 三级默认**（async_configs.py L41，应用于 L928/L1591）：给两大配置类加 `set_defaults/get_defaults/reset_defaults`，参数解析**显式传参 > 类级用户默认 > 硬编码默认**（docstring L47-49）——团队统一口径不动调用点。

**③ 不可信反序列化信任边界**：`Provenance`（L167）区分 TRUSTED/UNTRUSTED（网络请求体），白名单 L187 起刻意排除一切能执行代码/读密钥/改流量/递归爬取的类型（LLMConfig、ProxyConfig、深爬全家、Dispatcher 等），越权抛 `UntrustedConfigError`（L177）由 Docker 层映射 HTTP 400；compose `CRAWL4AI_ALLOW_DEEP_CRAWL` 默认 false 同思路。

**④ 浏览器 session 复用**：`BrowserManager.get_page`（browser_manager.py L1593）先清过期会话（L1602），`session_id` 命中即复用 page+context 并刷新时间戳（L1605-1609），新页才建上下文存回（L1758-1760）；`kill_session`（L1770）显式回收——登录态/多步交互免重复登录。

## 7. 新人上手路径（16 步 tour 提炼 7 步）

1. **安装链**：`pip install crawl4ai && crawl4ai-setup`；读 pyproject L78-83 与 install.py L12/L42/L157。
2. **API 面**：通读 `__init__.py` re-export 即全库目录；记四件套 AsyncWebCrawler/BrowserConfig/CrawlerRunConfig/CacheMode。
3. **首爬+跟读 arun**：跑通 example.com，对照 async_webcrawler.py L216→L270→L281→L465→L729→L685 走一遍。
4. **双引擎**：静态页注入 `AsyncHTTPCrawlerStrategy`，动态页默认 Playwright；登录态 `crwl profiles create` 收割 user_data_dir。
5. **打磨产物**：fit markdown 交 `DefaultMarkdownGenerator(content_filter=...)`；超 token 配分块器；抽取优先 JsonCss。
6. **全站与批量**：`deep_crawl_strategy=BFSDeepCrawlStrategy(...)` 透明变深爬（base_strategy.py L10/L12）；`arun_many` 配 MemoryAdaptiveDispatcher（async_dispatcher.py L148）。
7. **服务化与生态**：Docker 读 deploy/ 与 docker_client.py；写插件仿 crawlers/google_search 的 JsonCss 双 schema+script.js 范式；legacy 只认语义不抄代码。

## 8. 已知坑与死代码图（全部盘上实证）

**① legacy 子树基本断链**（全仓无人 import crawl4ai.legacy）：web_crawler.py 五断链——L6 `.models`、L8 `.utils`、L9 `.chunking_strategy`、L10 `.extraction_strategy`、L15 `.config` 所指模块 legacy/ 下全不存在（UrlModel 真身在父包 models.py L95）；legacy/cli.py L6 与 legacy/llmtxt.py L15 的 `.async_logger` 不存在；docs_manager.py L5 `crawl4ai.llmtxt` 反向错层（真身 legacy/llmtxt.py）；version_manager.py L4 `from . import __version__` 落空（legacy/__init__.py 0 行）。

**② amazon_product 插件是带 bug 的占位**：crawlers/amazon_product/crawler.py 只 import BaseCrawler（L1），except 分支 L17 却用 `json.dumps`——异常路径自身 NameError；错误对象 `self.meta` 也不存在（hub.py L14 只设 self.logger）；L5 正常路径返回硬编码测试 JSON。

**③ crazy.py 实验件**：deep_crawling/crazy.py L3 自述"I probably won't use this"——自包含 K&R C 风格深爬重写（PriorityQueue/BloomFilter/quantum 批大小+重复实现三主类），全仓零引用；深爬走 bfs/bff 正线。

**④ model_loader 自 import**：model_loader.py L5 `from .model_loader import *`——模块从自身星号导入，靠 module 缓存侥幸不炸，重构时是幽灵依赖。

**⑤ ProxyConfig 同名异类**：proxy_strategy.py L12 是四字段兼容 shim（头部注释自认已迁移），真身在 async_configs.py L801（多 DIRECT 哨兵+server 自动抽 IP）。`from crawl4ai.proxy_strategy import ProxyConfig` 拿到阉割版——应走 `from crawl4ai import ProxyConfig`（__init__.py L6 导出 async_configs 版）。

**⑥ browser_mode 文档-代码漂移**：docstring（async_configs.py L945）写 `"cdp"`，代码分支（L1180）比较 `"custom"`——传 "cdp" 静默落 dedicated；显式 CDP 须传 "custom"+cdp_url。

**⑦ 杂项**：PDFCrawlerStrategy 纯占位（processors/pdf/__init__.py L49 返回 `placeholder_html=True`），真干活的是 L79，须配对使用否则只拿占位文本；prefetch 短路（async_webcrawler.py L757）只抽链接不清洗，"空结果"先查它。
