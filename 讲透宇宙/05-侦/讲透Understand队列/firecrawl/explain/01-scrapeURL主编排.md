# 01 · scrapeURL 主编排：2065 行的三层抓取总指挥

## 角色定位

`apps/api/src/scraper/scrapeURL/index.ts`（全文件 2065 行，`wc -l` 实测）是整个 firecrawl 的抓取总枢纽：v0/v1/v2 三代 API 的每一个 scrape 请求、crawl 的每一个子 URL、search/extract/agent 发现的每一条链接，最终都收敛到导出函数 `scrapeURL`（`index.ts:1315`，按花括号配平实测占 1315-2065 共 751 行）。它不亲自下载网页、不亲自解析 PDF——那是引擎层（第 02 篇）和 transformer 层（第 04 篇）的事；它做的是**编排**：解析安全策略、构建元数据、驱动引擎瀑布循环、按错误语义决定重试还是换引擎、组装最终 Document。

调用它的上游是队列工作者：`apps/api/src/main/runWebScraper.ts` 的 `startWebScraperPipeline`（`runWebScraper.ts:10`）从 NuQ 作业取出 `job.data.url`，经 `runWebScraper` 调 `scrapeURL`（`runWebScraper.ts:87`），crawl 子任务带 3 次重试（`runWebScraper.ts:65` 的 `tries = is_crawl ? 3 : 1`）。另一路是 `scraper/WebScraper/sitemap.ts:90` 的 sitemap 抓取。

## 内部结构

三层函数嵌套，职责单调递减：

**第一层 `scrapeURL`（`index.ts:1315`）——入口与策略面**。开头是 Safe Mode 的"通用执法瓶颈"（`index.ts:1327-1379` 注释自述）：controller 已为单次 scrape 预解析过 safe mode，但 crawl 子作业、search/extract URL 只带团队旗标，就在这里逐 URL 再解析，`applySafeMode` 剥离凭据头、过滤登录类 actions、剥 URL userinfo。随后 ZDR 强制 TLS 校验（`index.ts:1381-1385`）、US-only 地域预拒（`index.ts:1387-1394`）、威胁防护前置检查（`index.ts:1442-1471`，policy 为 null 时零开销）、robots.txt 检查（`index.ts:1472-1560`，爬虫上下文复用已缓存的 crawl.robots）。然后初始化 `ScrapeRetryTracker`（`index.ts:1562`，配置默认值见 `config.ts:504-506`：总尝试 6 次、feature 增删各 3 次）。

**第二层 `scrapeURLLoop`（`index.ts:850`，850-1313 共 464 行）——引擎瀑布循环**。`withSpan("scrape.engine_loop")` 内先 `buildFallbackList(meta)`（`index.ts:864`）拿到有序降级清单，然后进入 while 循环：每次 shift 一个引擎，算出 `waitUntilWaterfall`（`index.ts:919-920`，引擎 MRT + `SCRAPEURL_ENGINE_WATERFALL_DELAY_MS`，默认 0 见 `config.ts:501`），把引擎 promise 推入 `enginePromises`，再用 `Promise.race`（`index.ts:948-997`）同时竞速：所有已启动引擎、一个到点抛 `WaterfallNextEngineSignal` 的定时器（还有下一个引擎时才挂）、以及一个 scrape 总超时定时器（默认 5 分钟，`index.ts:980`）。**这是"慢引擎不阻塞快引擎"的核心**：引擎 A 超过合理时间还没出结果，信号触发后循环不等待 A 死亡，直接把 B 也启动，两者并行赛跑，谁先成功用谁。

**第三层 `scrapeURLLoopIter`（`index.ts:691`，691-836 共 146 行）——单引擎一次尝试**。调 `scrapeURLWithEngine`（`index.ts:695-703`，实现在 `engines/index.ts:1087`），然后做**格式级质量判定**：拼出 `checkMarkdown`（HTML 超 300KB 跳过 markdown 检查，`MAX_HTML_SIZE_FOR_MARKDOWN_CHECK` 定义在 `index.ts:689`；markdown 为空时先 onlyMainContent 再全页兜底），按四个成功因子判定——`isLongEnough`、`isGoodStatusCode`（2xx 或 304）、`hasNoPageError`、`isParsedImage`（`index.ts:772-790`，image 引擎的空白扫描是合法结果）。不达标抛 `EngineUnsuccessfulError`；401/403/429 且 proxy=auto 时抛 `AddFeatureError(["stealthProxy"])`（`index.ts:798-813`）请求升级隐身代理。

辅助层两件：`buildFeatureFlags`（`index.ts:301`）从 options 推导 feature 旗标集合，`buildMetaObject`（`index.ts:449`）把 id/url/options/internalOptions 组装成贯穿全程的 `meta` 对象。

`error.ts`（951 行，`grep -c "^export class"` 实测 41 个导出错误类）不是普通的错误堆栈，而是**瀑布的控制流协议**。代表性几类：引擎选择类（`NoEnginesLeftError`@46、`EngineUnsuccessfulError`@860、`WaterfallNextEngineSignal`@868）；feature 协商类（`AddFeatureError`@76、`RemoveFeatureError`@96）；站点拦截（`SiteError`@170、`SiteBlockNoRetryError`@282——fire-engine 标记"换引擎也没用"的即杀墙）；传输（`SSLError`@108）；PDF/文档专用（357-643 行区间）；安全合规（`ZDRViolationError`@503、`PaywalledContentError`@734）；取消与重试上限（`ScrapeRetryLimitError`@917）。多数继承 `TransportableError`（`error.ts:1` 从 `lib/error` 导入），可跨进程透传给 API 响应；纯内部信号（Sniped/WaterfallNext/FEPageLoadFailed@844）继承裸 Error，永不出现在 API 响应里。

## 外部连接

向内调 `engines/index.ts` 的 `scrapeURLWithEngine`（引擎分派表）与 `buildFallbackList`（清单构造）；向下调 `transformers/index.ts` 的 `executeTransformers`（`index.ts:1292`）跑 24 步转换栈。Loop 胜出后还有一道 postprocessor 环（`index.ts:1195`，目前只有 `youtubePostprocessor` 一个成员，`postprocessors/index.ts:11`）。向外读 `lib/safe-mode`、`lib/us-only`、`lib/threat-protection`、`lib/robots-txt`；重试预算由 `retryTracker.ts:21` 的 `ScrapeRetryTracker` 记账。

## 数据流

一次成功抓取的数据流：`runWebScraper` 解包 NuQ 作业 → `scrapeURL` 解析策略并构建 `meta` → 威胁防护/robots 两道闸 → Loop 取降级清单、逐引擎竞速 → Iter 调引擎拿 `EngineScrapeResult`（html/markdown/screenshot/actions 原始产出）→ 胜出结果过 postprocessor → 拼 `Document`（`index.ts:1239-1281`，metadata 含 statusCode/proxyUsed/cacheState/pdfMetadata 等）→ `executeTransformers` 增补派生格式 → 返回 `ScrapeUrlResponse`。失败流：Iter 抛语义错误 → Loop 查表——`SiteBlockNoRetryError` 直接 abort 所有在跑引擎抛 `NoEnginesLeftError`（`index.ts:1000-1015`）；约二十个"终态"错误类（`index.ts:1060-1098`）原样上抛不换引擎；其余（`EngineError`/超时）过滤掉该引擎继续竞速 → 全军覆没抛 `NoEnginesLeftError`（`index.ts:1166`）。第一层 catch 到 `AddFeatureError` 后修改 featureFlags 重跑整个 Loop（PDF/文档预取对象挂 `meta.pdfPrefetch` 等槽位，undefined/null/对象三分，`index.ts:1609-1635` 注释详述）；超预算抛 `ScrapeRetryLimitError`。大 PDF 超时还有专门升级：`meta.largePdfProcessing` 存在时把超时错误就地改写为"处理仍在继续"的复合信息（`index.ts:1866-1880`）。

## 设计决策

**错误即协议**：41 个错误类构成一张决策表，Loop/Iter/入口三层的 catch 分支全部查这张表——这是"先读 error.ts 再读 Loop"的原因，也是文件复杂度的主要来源。**竞速而非串行降级**：传统降级是 A 失败再试 B，这里是 A 到点未出结果就把 B 拉进来并行，最后统一 abort 输家（`snipeAbortController`，`index.ts:889-900`）——延迟最优但牺牲成本。**质量判定放 Iter 而非引擎内**：引擎只负责拿原始字节，"内容够不够长、状态码好不好"由编排层统一裁决，避免各引擎重复实现。**Safe Mode 收口在编排层**：即使 controller 漏了，crawl 子作业也会被逐 URL 兜底执法（`index.ts:1330-1338` 注释明言这是 universal enforcement choke point）。**重试是 feature 协商**：`AddFeatureError` 携带要加的旗标与预取文件，重跑等于"带着新信息再来一遍"，预算由独立 tracker 管控。

## 新人提示

读这个文件的推荐顺序：先 `error.ts` 通读 41 个类的注释（每个类的 doc comment 都写着它被谁捕获、语义是什么），再从 `scrapeURLLoop` 的 while 循环（`index.ts:916`）入手，最后才是入口函数。三个易迷路点：①`meta.pdfPrefetch === undefined`（浏览器从未跑过）、`=== null`（跑了但没拿到文件）、对象（拿到了）三分，多个分支依赖这个区分（`index.ts:1615-1635`）；②`WrappedEngineError`（`index.ts:837` 附近定义）只是包装层，真正的分支判断都看 `error.error`；③`FEPageLoadFailed`（`error.ts:844`）是 fire-engine 内部超时 bug 的兼容处理，被降格当作普通 EngineError 继续瀑布（`index.ts:1101-1107`）。改重试逻辑务必同步看 `retryTracker.ts` 的预算计数口径，`config.ts:504-506` 的默认值（6/3/3）是生产实测平衡点。
