# 03 · async_crawler_strategy.py —— 页面获取双引擎

> 源码：`crawl4ai/async_crawler_strategy.py`（2903 行）· 图谱节点 `file:crawl4ai/async_crawler_strategy.py` 及 AsyncCrawlerStrategy/AsyncPlaywrightCrawlerStrategy/AsyncHTTPCrawlerStrategy 等 class 节点 · 14 层图谱中位于 **L04 浏览器引擎与网络策略**（导览 step-04「浏览器双引擎：Playwright 与 httpx」）

**篇首勘误（源码核实）**：
1. 本文件 L791 是**重定向链回溯**代码（`first_resp`/`req.redirected_from` 循环，L787-801），不是 Stealth 适配——"browser_manager→browser_adapter L791" 的 StealthAdapter 延迟导入实际在 `browser_manager.py` L791 附近（`from .browser_adapter import StealthAdapter`），属第 04 篇范围，勿把两个文件的行号混为一谈。
2. `link_preview` 的延迟导入（`from .link_preview import LinkPreview`）在本仓位于 `content_scraping_strategy.py:939`，不在本文件——link preview 是内容抓取期行为，不是页面获取期行为。

## 1. 角色定位

一句话：**定义"如何把一个 URL 变成 AsyncCrawlResponse"的策略层——同一抽象下两套引擎：Playwright 全功能浏览器引擎与 aiohttp 轻量 HTTP 引擎**，外加钩子系统、会话管理、截图/PDF/MHTML 捕获、JS 注入全家桶。

在 14 层图谱的 L04 层，它是 `async_webcrawler.arun` 循环里 `crawler_strategy.crawl()` 那一跳的真身（第 01 篇数据流的 L465）。向下它持有 `BrowserManager`（L115，浏览器生命周期，第 04 篇）与 `BrowserAdapter`（L96，evaluate/console 捕获的多引擎适配）；向上被 webcrawler 以策略注入方式消费。注意 L10-11 **顶层导入 playwright**：只要 import 本模块就必须装 playwright，这是"轻量 HTTP 模式"依然躲不开浏览器依赖的原因（HTTPCrawlerStrategy 与 Playwright 版同住一文件）。

## 2. 内部结构

### 2.1 抽象契约：AsyncCrawlerStrategy（L37-44）

ABC 只有一个 `@abstractmethod crawl(url, **kwargs)`（L44）。契约极薄是刻意的——Playwright 版和 HTTP 版的内部结构差异太大（page 粒度 vs 连接池粒度），共同面就是"进 URL 出响应"。图谱中 `models.py` 的 `AsyncCrawlResponse` 是两边共享的输出契约（`placeholder_html` 字段标记占位 HTML，真身由抓取策略如 PDFCrawlerStrategy 产出）。

### 2.2 AsyncPlaywrightCrawlerStrategy（L47-2482）：浏览器引擎

**组装**（`__init__` L76-119）：三个注入点——`browser_config`、`logger`、**`browser_adapter`**（L96，缺省 `PlaywrightAdapter()`）。九槽钩子表初始化（L102-112：on_browser_created/on_page_context_created/on_user_agent_updated/on_execution_started/on_execution_ended/before_goto/after_goto/before_return_html/before_retrieve_html）。关键一行 L118：`BrowserManager(..., use_undetected=isinstance(self.adapter, UndetectedAdapter))`——**适配器类型决定浏览器管理器的启动形态**，这是 adapter 家族对本模块的反向控制点。

**生命周期**（L121-163）：`start()` 委托 browser_manager 再触发 on_browser_created 钩子（L132-137）；`close()` 除委托外还**重置静态 Playwright 实例**（L145-146，除非 `_using_cached_cdp`——CDP 缓存连接要跨 close 存活）；`kill_session`（L148-163）在新版里只打警告——会话已由 manager 自动回收，保留方法纯为兼容旧调用。

**钩子执行**（`execute_hook` L191-209）：自动分辨协程/普通函数（L205-208）；无钩子时返回 `args[0]`（L209）——让"钩子可改写首个参数"的惯例有确定语义。

**入口路由 `crawl()`**（L437-513）：按 URL 前缀三路分派。`http/https/view-source` → `_crawl_web`（L461）。`file://` 与 `raw:` 先过 **13 条件的 `needs_browser` 判定**（L465-480：process_in_browser/screenshot/pdf/capture_mhtml/js_code/wait_for/scan_full_page/remove_overlay_elements/remove_consent_popups/simulate_user/magic/process_iframes/capture_console_messages/capture_network_requests）——任一为真走全浏览器管线（L485），否则快速路径直读文件/字符串打包成响应（L487-509）。这个判定的意义：**本地 HTML 也可以借浏览器跑 JS/截图**，代价是显式声明的。

**主战役 `_crawl_web()`**（L515-1238，约 720 行）逐段标记：
- **UA 同步**（L548-565）：config 覆盖或 magic/random 现造 UA 后，重生成 `sec-ch-ua` hint 并 `set_extra_http_headers`（L580-586）。L544-547 注释解释 persistent context 下为何跳过——`launch_persistent_context` 把 UA 烧进协议层，再改只会让 config 与现实脱钩。
- **取页与会话复用**（L568-576）：`browser_manager.get_page(config)`；session 复用前先 `page.evaluate("window.stop()")` 掐掉上一导航的未完成加载（L572-576）。
- **导航**（L749-801）：实验性 CSP nonce（L753-761）；`net::ERR_ABORTED` 在 `accept_downloads` 下被容忍（L768-777，下载触发导航中止是引擎预期）；**重定向链回溯**（L787-801）：Playwright 只给最后一跳，沿 `request.redirected_from` 走回最早响应取首跳状态码/头——反爬判定要的是"最初被拦时的状态码"而非 200 终态。
- **body 可见性等待**（L811-862）：超时但 `ignore_body_visibility=True` 时打 force_verbose 警告（L848-858，issue #2144：ng-cloak 页面每次白等满超时，且最需要看警告的批量任务恰恰 verbose off）。
- **JS 注入**：`navigator_overrider` 经 `add_init_script` 预热（L599-601）；按需 `load_js_script("update_image_dimensions")`（L1057）、`flatten_shadow_dom`（L1087）、`remove_overlay_elements`（L1552）、`remove_consent_popups`（L1596）。**js_snippet 动态加载**机制：`load_js_script(name)` 用 `os.path.realpath(__file__)` 定位自身目录读同名 `.js`——加新脚本=丢文件进目录，无注册表无配置。
- **虚拟滚动**（L1321-1490）：Twitter 式滚动容器分块捕获合并；`VirtualScrollConfig` 函数体内延迟导入（L1344，avoid circular import）。
- **媒体三件套**：`export_pdf`（L1624）、`capture_mhtml`（L1637）、截图四兄弟（L1812/L1841/L1877/L1994——常规/PDF 渲染/滚动拼接长图/朴素兜底）。

### 2.3 AsyncHTTPCrawlerStrategy（L2501-2903）：轻量引擎

无浏览器、纯 aiohttp。**异常族**（L2484-2499）先立：`HTTPCrawlerError` 基类 + `ConnectionTimeoutError`/`HTTPStatusError`。`__init__`（L2523-2540）的钩子系统只有三槽（before_request/after_request/on_error）且用 `partial(self._execute_hook, k)` 预包装。`start()`（L2583-2596）建 `TCPConnector`（连接池 limit/DNS 缓存 TTL/keep-alive）——与 Playwright 版最大的形态差：**这里是连接池粒度，那边是 page/context 粒度**（session_id 在 HTTP 版没有对应物）。

`_handle_http`（L2752-2869）细节质量很高：**文件下载识别**（`_is_file_download` L2704）后落盘 `~/.crawl4ai/downloads`（L2812-2814），路径经 `_safe_download_filepath` 清洗、开文件用 `_nofollow_opener`（L2820）防符号链接跟随；编码探测 `chardet.detect` 甩 `asyncio.to_thread`（L2829/L2836）；错误包装 `_wrap_error`（L2682）配合 `_redact_proxy_credentials`（L2664）**把代理凭据从异常消息抹掉再抛**。`crawl()` 入口（L2871-2902）的 `raw:` 切前缀特意绕开 `urlparse`（L2889-2891 注释：urlparse 在 `#` 处截断，CSS 内容常带 `#`）。

## 3. 外部连接（图谱边对照）

图谱中本文件出边：→ `browser_manager.py`（L25）/`browser_adapter.py`（L26）两条 imports 是引擎脊梁；→ `async_configs.py`（L21）/`models.py`（L19）/`async_logger.py`（L22）/`config.py`（L20）/`ssl_certificate.py`（L23）/`user_agent_generator.py`（L24）/`js_snippet/`（L18）。calls 边密集指向 `js_snippet.load_js_script`（六处加载点）与 `user_agent_generator.ValidUAGenerator/UAGen`（UA 现造与 hint 生成）。入边：`async_webcrawler.py`（策略注入）、`__init__.py` re-export。值得注意的**负空间**：本文件不 import `content_scraping_strategy`——页面获取与内容加工严格分层，HTML 到手即交还上层。

## 4. 数据流：一次浏览器型 crawl 的经过

```
crawler_strategy.crawl(url, config)                 L437
 ├─ 前缀路由：http(s)/view-source → _crawl_web       L460-461
 ├─ _crawl_web                                      L515
 │    ├─ UA 覆盖/magic 现造 + sec-ch-ua 同步          L548-565
 │    ├─ browser_manager.get_page(config)            L568  ←（第 04 篇）
 │    ├─ [session 复用] window.stop()                 L572
 │    ├─ page.goto → ERR_ABORTED+downloads 容忍       L763/L771
 │    ├─ 重定向链回溯取首跳状态码/头                   L787-801
 │    ├─ after_goto 钩子 → body 可见性等待             L803/L817
 │    ├─ [js_code] robust_execute_user_script         L2053
 │    ├─ [整页扫描/虚拟滚动]                           L1239/L1321
 │    ├─ [图片修复/overlay/consent 清理]               L1057/L1552/L1596
 │    ├─ [screenshot/pdf/mhtml]                       L1812/L1624/L1637
 │    └─ before_return_html 钩子
 └─ return AsyncCrawlResponse(html, status_code, response_headers, ...)
```

HTTP 引擎的数据流是它的极简版：`crawl → _handle_http → aiohttp 流式读 → 编码探测/下载落盘 → AsyncCrawlResponse`，全程无 page 对象。

## 5. 设计决策

1. **策略模式 + 薄抽象**：ABC 只约束 crawl()，两引擎内部自由演化。替代方案（统一 page 抽象）会迫使 HTTP 版伪造 page 概念，复杂度反噬。
2. **adapter 与 manager 双轴分权**：adapter 管"怎么和已存在的 page 说话"（evaluate/console 捕获差异），manager 管"浏览器怎么生怎么死"。UndetectedAdapter（patchright）经由 `isinstance` 检查改变 manager 启动参数（L118）——引擎选择的两个维度（生命周期/交互协议）各自有扩展点，互不绑架。
3. **needs_browser 的显式声明式路由**（L465-480）：file/raw 快速路径默认零浏览器开销，需要浏览器能力时按配置升级——而不是"全部走浏览器最安全"。性能默认、能力可选。
4. **重定向链回溯**（L787-801）：宁可多几次 `await prev_req.response()` 也要拿首跳状态码，因为反爬判定（`is_blocked`）依赖原始状态码；终态 200 会让 403 拦截页漏检。
5. **错误消息脱敏**（L2664/L2682）：代理 URL 含密码，异常直接 str(e) 会把凭据写进用户日志——HTTP 版在包装层统一 redact。Playwright 版对应场景少（凭据在 browser 层），不对称是合理的。

## 6. 新人提示

- **两引擎选择**：静态内容/高并发用 `AsyncHTTPCrawlerStrategy`（毫秒级、无浏览器），JS 渲染/反爬/截图才上 Playwright 版。但注意两者**同文件**且文件顶层 import playwright（L10）——HTTP 模式省的是运行时资源，不是安装依赖。
- 钩子是**单槽**不是列表：`set_hook` 二次调用覆盖第一次（L186-187）；要叠加行为自己组合函数。
- `wait_for` 的前缀语义在 `smart_wait`（L235-）：`js:` 走 JS 求值、`css:` 走选择器等待、裸字符串先试 CSS 失败回退 JS。Docker 不可信场景下裸串会被强制加 `css:`（第 02 篇 L501-509）——同一个字段两种安全语境。
- 排查"页面被拦"先看 `response_headers` 是不是首跳的（L800-801 保证是）；`status_code` 同理。别拿终态 URL 的 200 判断没被拦。
- `session_id` 复用页面前有 `window.stop()`（L572-576）：如果你在上一个会话页面里启动了长轮询/无限动画，它们会被掐掉——依赖页面后台任务连续性的场景要小心。
- 截图家族选型：普通页 `take_screenshot`；超长页要整页用 `take_screenshot_scroller`（滚动拼接，会有接缝风险）；已有 PDF 要图用 `take_screenshot_from_pdf`；极端兜底 `take_screenshot_naive`。参数传错家族得到的可能是半截图。
- `kill_session` 已经是 no-op 警告（L159-162）：老代码里调它的地方可以安全删除。
