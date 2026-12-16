# 05 · content_scraping_strategy.py —— 内容抓取主力管线

> 源码：`crawl4ai/content_scraping_strategy.py`（1048 行），姊妹 `processors/pdf/__init__.py`（PDF 分支）· 图谱节点 `file:crawl4ai/content_scraping_strategy.py` 及 ContentScrapingStrategy/LXMLWebScrapingStrategy class 节点 · 14 层图谱中位于 **L07 内容抓取与多格式转换**（导览 step-07「HTML 到 Markdown 的主力管线」与 step-08「表格与 PDF」）

**篇首勘误（源码核实）**：任务线索"WebScrapingStrategy 族"在源码中的准确形态——`ContentScrapingStrategy` 是 ABC（L121），`LXMLWebScrapingStrategy` 是**唯一在产实现**（L131），`WebScrapingStrategy = LXMLWebScrapingStrategy` 只是文件尾的向后兼容别名（L1048，`__init__.py:11` 显式注释 "Backward compatibility alias"）。"族"的第二名成员在 `processors/pdf/__init__.py:79` 的 `PDFContentScrapingStrategy`——本篇一并覆盖。

## 1. 角色定位

一句话：**把"原始 HTML"加工成"干净 HTML + 媒体清单 + 链接清单 + 元数据"的清洗车间**——第 01 篇数据流里 `aprocess_html` 的 `scraping_strategy.scrap()`（L797）就是进入本车间的那一步。

在 14 层图谱 L07 层，它上承 arun 编排（L06），下供 markdown 生成（L07 内的 markdown_generation_strategy 以本产物 cleaned_html 为默认输入）与 LLM 抽取（L10 以 cleaned_html/fit_html 为输入格式）。模块顶部即重装出击：bs4（L5）+ lxml 双解析器（L29-30）+ requests（L7）同文件并存——历史上这是从 BeautifulSoup 实现迁往 lxml 实现的现场，`_scrap` 里 `extract_metadata_using_lxml(...)` 旁的注释"Using same function as BeautifulSoup version"（L733-734）是迁移的化石。

## 2. 内部结构

### 2.1 双入口与同步内核（L121-229）

ABC `ContentScrapingStrategy` 约定 `scrap()`/`ascrap()` 两个抽象方法（L123/L127）。`LXMLWebScrapingStrategy` 的实现模式是**同步内核 + 线程桥**：`scrap()`（L152-215）是纯同步主入口，`ascrap()` 一行 `asyncio.to_thread(self.scrap, ...)`（L229）——NOTES-DIGEST 点名的"同步实现由 ascrap 经 asyncio.to_thread 包装复用"。这个选择决定了：清洗逻辑完全不必考虑事件循环，代价是 link_preview 这种子步骤想跑异步就得自己造桥（见 2.4）。

`__init__`（L141-144）预编译两个正则：`DIMENSION_REGEX`（图片宽高解析）与 `BASE64_PATTERN`（data URI 内联图，L144）。`_log`（L146-150）以 `getattr(self.logger, level)` 动态分派——logger 可为 None，方法级容错。

### 2.2 `scrap()` 的外壳（L152-215）

用 `kwargs.get("redirected_url", url)` 取实际 URL（L164，重定向后域名才准）；`_scrap()` 返回 dict；外壳把 dict 组装成 pydantic 模型 `ScrapingResult`（media 拆 images/videos/audios/tables 四列表，links 拆 internal/external，L176-207）。`_scrap` 返回 None 时给全空但形状完整的失败结果（L167-173）——与 models.py 的设计纪律一致（失败也保持形态稳定）。

### 2.3 `_scrap()` 内核：清洗流水线（L649-1006）

按执行序的九站：
1. **解析**：`lhtml.document_fromstring(unwrap_orphaned_noscript(html))`（L663）——孤儿 noscript 先解包。
2. **链接评分上下文**（L670-695）：`score_links` 开启时在**任何删除前**抽 title/h1-h3/meta 组装 page_context——顺序关键，先删后抽就把评分素材删了。
3. **早期图片全删**（L697-702，exclude_all_images 处理前整树摘除）。
4. **排除三连**：excluded_tags（L711-716）→ excluded_selector（L719-728）→ 注释（L705-708）。
5. **元数据抽取**（L730-737）：趁内容过滤前抽。
6. **内容定位**：css_selector 选区（L740-750，deepcopy 进新 div）与 target_elements 并集（L752-762），失败回退整 body。
7. **mermaid SVG 转文本**（L766-768，剥离前抢救）。
8. **元素遍历**：`_process_element`（L261 起，递归收集 media/links/tables——真正的脏活）。
9. **收尾五连**：表抽取（见 2.4）→ only_text 压扁（L895-902）→ base64 清洗（L904-908）→ 空元素删（L547）→ 属性删（L611）→ `lhtml.tostring`（L919-926）。

### 2.4 两个运行时注入的子系统

**table_extraction（L883-892）**：`table_extraction = kwargs.get('table_extraction')`（L885）——**不是 import 而是参数注入**。CrawlerRunConfig 携带 TableExtractionStrategy 实例（默认 DefaultTableExtraction），经 webcrawler 的 params 铺开（第 01 篇 L788-792 的 `config.__dict__.copy()`）流到这里。logger 顺路补挂（L888-888）。策略三层实现（Default/NoTable/LLM 版，含 1082 行 LLM 分块再平衡）在 `table_extraction.py`，但依赖方向是"实现模块不知道本模块"——控制反转避免了 strategy ↔ extraction 的循环。`excluded_tags` 含 'table' 时整段跳过（L884）。

**link_preview（L934-998）**：`from .link_preview import LinkPreview` **函数体内延迟导入**（L939）。这里的精彩在**事件循环桥接**（L962-977）：`_scrap` 是同步函数，但 LinkPreview.extract_link_heads 是 async。先 `asyncio.get_running_loop()` 探测——异常（RuntimeError）说明当前线程没有循环，直接 `asyncio.run()`；有循环则开 ThreadPoolExecutor 在新线程里 `asyncio.run()`（L972-974）。实际运行时几乎总走后者……不对——`ascrap` 已经把 scrap 甩进 to_thread 工作线程，工作线程无运行循环，所以常态是 L975-977 的直接 asyncio.run 分支；L969-974 的线程桥是给"有人同步直接调 scrap 且自己在循环里"的兜底。另有个匿名配置类 `TempCrawlerRunConfig`（L954-959）——为不 import 整个 CrawlerRunConfig 就地伪造鸭子类型对象。失败兜底是"继续用未增强的原始 links"（L996-998），头抽取失败不炸主管线。

### 2.5 PDF 分支：占位与真身的两段式（processors/pdf/）

设计核心是 **placeholder 协议**：`PDFCrawlerStrategy`（pdf/__init__.py L49）的 `crawl()` 不做真活——返回 `AsyncCrawlResponse(html="...", placeholder_html=True)`（L61-67，注释明言真内容必须由 PDFContentScrapingStrategy 产出、MUST be paired）。消费端在 arun 主循环：`placeholder_html` 跳过反爬判定（第 01 篇 L514）。**真身 `PDFContentScrapingStrategy`**（L79）：`scrap()` 里 `_get_pdf_path(url)` 下载/定位 → `pdf_processor.process_batch()`（NaivePDFProcessorStrategy，线程名标记防嵌套线程池死锁）→ 每页 HTML 拼成 `<div class="pdf-page">` 结构（L152-159），图片/链接带页码（L164-174）→ finally 删临时文件（L176-183）。

**安全双钩子**：模块级 `_url_validator`/`_peer_ip_validator`（L33-34）+ setter（L37-46）。注入方 `deploy/docker/server.py`（L174 导入、L191-192 启动时注入）。消费语义（L28-29 注释）：**_url_validator 每一跳都跑**（初始 URL + 每个重定向 Location 头，防"首 URL 合法、302 跳内网"）；**_peer_ip_validator 跑在实际连接的 IP 上**，防 DNS rebinding。另有 per-instance `url_validator`（L113/L117-119）：Docker API 层按请求再设，与模块级**叠加而非替换**。资源上限 `DEFAULT_MAX_PDF_BYTES/PAGES/REDIRECTS`（L110-112）限定不可信调用方拉取规模——与第 02 篇钳制是同一上限的配置层/实现层两面。

## 3. 外部连接（图谱边对照）

图谱中本文件出边：→ `models.py`（L32 ScrapingResult/MediaItem/Link/Media/Links 五模型）、`utils.py`（L20-28 的 metadata/context/noscript 工具族）、`config.py`（L8-15 常量）；**负空间**：不 import `table_extraction.py`、不 import `link_preview.py`（前者参数注入、后者函数体内延迟导入 L939——图谱上 link_preview 对本文件是弱依赖边）。入边：`async_configs.py`（默认 scraping_strategy=LXMLWebScrapingStrategy()，第 02 篇 L1991）、`__init__.py` re-export（LXMLWebScrapingStrategy + WebScrapingStrategy 别名）、`cli.py`。PDF 子包出边：→ `async_crawler_strategy.py`（L5，ABC 来源）+ `content_scraping_strategy.py`（L7）+ `async_logger`/`models` + `processor.py`（NaivePDFProcessorStrategy，L8）；入边唯一且关键：`deploy/docker/server.py`（depends_on，安全钩子注入方）——**库本体零出口策略、安全策略由部署层注入**的架构在图谱上表现为 PDF 子包对 deploy 的反向依赖边。

## 4. 数据流：一次 scrap 的经过

```
aprocess_html → params(config.__dict__ ∪ kwargs)      （第 01 篇 L788-798）
 └─ scraping_strategy.scrap(url, html, **params)        L152
     ├─ actual_url = redirected_url or url              L164
     └─ _scrap(actual_url, html, word_count_threshold,  L649
               css_selector, target_elements, **kwargs)
         ├─ lxml 解析（noscript 解包）                    L663
         ├─ [score_links] page_context 先于一切删除       L672
         ├─ exclude_all_images / comments / tags / selector  L697-728
         ├─ 元数据抽取                                     L732
         ├─ css_selector / target_elements 选区           L740-764
         ├─ mermaid SVG→文本                              L767
         ├─ _process_element 递归收集 media/links         L872
         ├─ [table_extraction 注入实例].extract_tables    L885-891
         ├─ only_text / base64 清洗 / 空元素删 / 属性删    L895-916
         ├─ cleaned_html = lhtml.tostring                L919
         ├─ [link_preview_config] 延迟导入+事件循环桥      L939/L962-977
         └─ return dict                                   L1000-1006
 └─ 外壳组装 ScrapingResult（四媒体列表+两链接列表）        L176-215

[PDF URL 分岔]
arun → PDFCrawlerStrategy.crawl → placeholder_html=True   pdf L61-67
    → aprocess_html → PDFContentScrapingStrategy.scrap     pdf L139
        ├─ _get_pdf_path（每跳过 _url_validator；连 IP 过 _peer_ip_validator）
        ├─ NaivePDFProcessorStrategy.process_batch
        └─ 页式 HTML + 带页码媒体/链接 → ScrapingResult
```

## 5. 设计决策

1. **同步内核 + to_thread 桥**：清洗是 CPU 密集（lxml 解析/遍历），天然适合线程池；async 版免费获得。替代方案（全异步重写）对 lxml 无收益——lxml 本身无异步 API。
2. **table_extraction 参数注入而非 import**：把"用哪个表抽取实现"的决定权推迟到运行时配置，同时切断 strategy ↔ table_extraction 的编译期依赖。代价是签名里看不见（kwargs.get），IDE 无法导航——新人常搜 "extract_tables 调用点" 找不到 import 语句。
3. **placeholder 协议解耦获取与解析**：PDF 的"获取"（下载/重定向/安全校验）与"解析"（pypdf 分页）分属两个策略家族，placeholder_html 标志让上层（arun 的反爬跳过、models 的注释 L348）知道"html 不是最终内容"。替代方案（在 crawler 策略里直接解析）会让 AsyncCrawlerStrategy 依赖 pypdf——获取层被解析层绑架。
4. **安全策略模块级全局 + 实例级叠加**：库本体不内置任何出口策略（零默认拒绝），server 启动注入模块级底线，请求级再叠加实例校验。两层独立失效不互拖——库单独用不设钩子也全功能（信任本地调用方）。
5. **失败兜底全部"降级不炸"**：css_selector 错误回退整 body（L748-750）、link_preview 失败用原始 links（L996-998）、_scrap 异常产出带错误 div 的完整结果（L1008-1014）——清洗车间的哲学是"永远交回形状完整的产物"。

## 6. 新人提示

- **改 kwargs 名要三处同步**：webcrawler 把 config.__dict__ 铺成 kwargs，本文件按字符串取——字段改名（比如重命名 `excluded_tags`）会静默变成"无效果"而不是报错。排这类问题先打印 `params.keys()`。
- `excluded_tags=['table']` 会连带跳过 table_extraction（L884）——想要"清掉页面表格但保留抽取结果"做不到，二者同生共死。
- link_preview 是**同步管线里跑异步网络**的异类：每个链接一次 head 抓取（BM25 打分见 adaptive_crawler 的 `_crawl_with_preview`），页面链接多时这一步比清洗本身还慢；`LinkPreviewConfig.max_links/concurrency/timeout` 是它的刹车（Docker 不可信场景还有第 02 篇的钳制上限）。
- PDF 链路的 `html` 参数被无视（真内容从 URL 重新下载）——给 PDFContentScrapStrategy 喂本地字节的"正确"方式是本地路径 URL，不是 html 参数。
- `placeholder_html=True` 的响应在 arun 里跳过反爬检查（第 01 篇 L514）——自己实现占位式策略时记得对齐这个协议，否则空 html 的 PDF 响应会被 `is_blocked` 误判（"0 字节 html"读作被拦，L624-632 注释专门解释过）。
- 迁移化石：文件里 bs4 的 import（L5/L16-17）大部分服务于 utils 的共享函数，新的清洗路径全走 lxml；读代码时看到 BeautifulSoup 别以为主力还是它。
