# firecrawl ONBOARDING（中文入门文档）

> 图谱基线：commit `8e7e5887cfd69e1db2d3f16be22a642a02370aec`，3135 节点 / 7400 边 / 16 层 / 15 步 tour。
> 本文所有行号锚均以 `cat -n` / `grep -n` 现场核实，路径相对仓根。

## 1. 一页总览

firecrawl 是一个**网页抓取与结构化数据 API 平台**：把"给一个 URL/站点/查询，返回干净的 markdown、结构化 JSON 或研究报告"做成商品化服务。仓内主体是 `apps/api`（TypeScript, Express），重活下沉到两个原生组件——`apps/api/native`（Rust napi-rs crate，包名 `@mendable/firecrawl-rs`，见 `apps/api/native/package.json:2`）与 `apps/go-html-to-md-service`（Go 微服务，`apps/go-html-to-md-service/go.mod:1`）。

对外 API 呈三代并存：v0（无前缀挂载，`apps/api/src/index.ts:154`）、v1（`index.ts:155`）、v2（`index.ts:156`）。**v1 已整体进入弃用倒计时**：全部 v1 路由共享同一个 sunset 日期 `Thu, 10 Dec 2026 15:00:00 GMT`（`apps/api/src/lib/deprecations.ts:32`，第 28 行注释明言"Every v1 route below shares one deprecation date"），迁移指向 `/v2/scrape` 的 `json` format 与 `/v2/agent`。读代码时以 v2 控制器（`apps/api/src/controllers/v2/`）为当前语义基准，v1 控制器（1753 行的 `controllers/v1/types.ts`）主要价值是新旧选项互转。

自托管拓扑由 `docker-compose.yaml` 串起：playwright-service（:62）、api（:95）、redis（:129）、rabbitmq（:146）、nuq-postgres（:164）、foundationdb（:195）+ foundationdb-init（:213），api 的构建上下文是 `build: apps/api`（`docker-compose.yaml:7`）。

**图谱裁剪说明**（`.understandignore`，2026-11-21 队列 driver #7）：9 语言 SDK（dot-net/elixir/go/java/js/php/python/ruby/rust-sdk，大多为生成代码）、`apps/test-site/`、`apps/siem/`、`apps/local/`、`/examples/` 及文档测试目录全部裁掉；`*.test.ts` 逐文件排除。因此图谱反映的是 **api 服务 + native crate + go 服务** 的核心生产面，SDK 层的调用契约要去各 SDK 目录现场看。

## 2. 架构分层（16 层）

图谱把仓库组织成 16 层，从基础设施到业务语义单调递进：

| 层 | 名称 | 一句话定位 |
|---|---|---|
| L01 | 构建配置与容器编排 | pnpm workspace、docker-compose、CI |
| L02 | 服务入口与路由装配 | `index.ts` 装配 Express，`config.ts`（874 行）zod 环境解析，`db/connection.ts` 三连接池 |
| L03 | scrapeURL 抓取核心 | 2065 行主编排 + 951 行错误分类法 |
| L04 | 引擎瀑布与外部引擎 | 15 个 Engine 变体，fire-engine 远程渲染主力 |
| L05 | PDF 抓取子系统 | Rust 原生抽取 → fire-pdf 三路 → RunPod OCR |
| L06 | 转换器栈与品牌增强 | 24 条目 transformerStack + branding 特性 |
| L07 | 结构化抽取子系统 | /extract 端点、Fire-0 副本、确定性沙箱抽取 |
| L08 | 搜索、数据交换与研究 | executeSearch 多腿检索、Exchange 数据市场、deep-research |
| L09 | Agent 托管与浏览器会话 | v2 agent 控制器群 + browser 会话 |
| L10 | 爬取遍历与队列系统 | WebCrawler 链接发现 + NuQ 双后端队列 |
| L11 | 计费、认证与团队治理 | auth.ts ACUC、Autumn 计费、keyless 免费层 |
| L12 | 监控、通知与安全防护 | 变更监控、threat-protection、safe-mode |
| L13 | API 控制器层 | v0/v1/v2 三代 HTTP 门面 |
| L14 | 横切基础库与可观测 | logger、otel-tracer、error.ts、ZDR helpers |
| L15 | 原生引擎与外围服务 | Rust napi crate、playwright-service、Go html-to-md |
| L16 | 测试样例与技能生态 | 仓根 firecrawl-skills / firecrawl-workflows 等技能目录 |

理解这 16 层的关键是抓住**一个纵切**：L02 收请求 → L03/L04 抓取 → L06 转换 → L10 异步化 → L11 计费 → L12 防护旁路贯穿。其余层（L05 PDF、L07 抽取、L08 搜索研究、L09 Agent）都是挂在这个主干上的特化分支。

## 3. 核心链路：scrapeURL 三层编排与引擎瀑布

整个仓库的枢纽是 `apps/api/src/scraper/scrapeURL/index.ts`（2065 行），内部三层函数各司其职（行号为函数声明行，段长按"声明行到下一声明行"口径现场测量）：

- **`scrapeURL`（`index.ts:1315`，约 750 行）**——导出的唯一入口：解析选项与团队旗标（ZDR/US-only/safe-mode）、构建 `featureFlags` 与 `meta` 对象、预处理 URL，最后调 Loop 并做格式后处理与 `meta` 组装。
- **`scrapeURLLoop`（`index.ts:850`，约 465 行）**——引擎瀑布循环：在 `withSpan("scrape.engine_loop")` 内先 `buildFallbackList(meta)`（`index.ts:864`）拿到有序降级清单，然后逐引擎迭代，按每一步的错误语义决定降级/重试/换引擎/直接失败。
- **`scrapeURLLoopIter`（`index.ts:691`，约 160 行）**——单引擎一次尝试：调 `scrapeURLWithEngine`（`apps/api/src/scraper/scrapeURL/engines/index.ts:1087`），再做 markdown/changeTracking 等格式级判断，产出 `EngineScrapeResult`。

**降级语言**由 `apps/api/src/scraper/scrapeURL/error.ts`（951 行、41 个 `export class`，`grep -c` 现场计数）定义。它不是普通的错误堆栈，而是瀑布的控制流协议：引擎选择类（`NoEnginesLeft`、`Sniped`、`WaterfallNextEngineSignal`——后者定义在 `error.ts:868`）、站点拦截类（`SiteError`/`Block`/`Restriction`）、传输类（SSL/DNS/Proxy）、PDF/文档专用、安全合规类（ZDR/PII/注入）以及取消与重试上限。Loop 捕获后查表决定下一步——理解这条链路时**先读 error.ts 再读 Loop**，否则满屏 catch 分支看不懂分支条件。

**引擎池**是 `Engine` 联合类型的 15 个变体（`engines/index.ts:52-66`）：`exchange`、`fire-engine` 系 6 个（chrome-cdp × stealth/retry 组合 + tlsclient × stealth）、`playwright`、`fetch`、`pdf`、`document`、`image`、`index`、`index;documents`、`wikipedia`。运行时按配置裁剪成有序清单（`engines/index.ts:78`）：fire-engine（远程渲染农场）是主力，playwright/fetch 是本地兜底，`pdf`/`document`/`image` 是格式专用引擎。质量权重与超时上限由 `getEffectiveQuality`（`engines/index.ts:1040`）与 `getEngineMaxReasonableTime`（`:1114`）控制。

**PDF 五级瀑布**（`apps/api/src/scraper/scrapeURL/engines/pdf/index.ts`）自成子系统：① Rust 原生快速抽取，置信度过门（`pdf/index.ts:82` 的 `confidence < 0.95` 降级标记）才直出；② 大文件走 fire-pdf **by-reference** 异步管线——GCS 引用流式上传、从不内联缓冲（`:553-562` 注释）；③ fire-pdf inline（<30MB 或强制）；④ RunPod MU OCR（<19MB 自有上限，`:660` 附近 `runpodMuUsable` 判定）；⑤ 磁盘直读 pdf-parse 兜底。`skipOCR` 门（`:546`）决定 fast 模式下是否跳过整条 OCR 链。

## 4. 关键子系统

**transformer 栈**（`apps/api/src/scraper/scrapeURL/transformers/index.ts:622`）：`transformerStack` 数组按序执行 24 个条目（22 常驻 + 2 条件展开 `useIndex`/`useSearchIndex`），从 `deriveHTMLFromRawHTML`、`deriveMarkdownFromHTML`、`performCleanContent` 起，经 `performRedactPII`、`performPromptInjectionGuard`、链接/图片/元数据推导，到 `performLLMExtract`、`performDeterministicJson`、`performSummary`、`performQuery`、`performAgent`，收尾于 `coerceFieldsToFormats`。执行器 `executeTransformers`（`:645` 附近）有两个早退捷径：sitemap 团队只做索引投递、`rawBase64` 格式直接跳过整条栈。TODO 注释（`:620`）表明部分步骤尚未并行化——这是理解抓取延迟的切入点。

**NuQ 自研队列双后端**：抓取作业不走 BullMQ 主干，而是自研的 NuQ。PG+RabbitMQ 后端在 `apps/api/src/services/worker/nuq.ts`——`pg.Pool`（`nuq.ts:15`，可接 pgbouncer transaction pooler）存作业表（状态机 `queued/active/completed/failed/backlog`，`nuq.ts:18-24`），RabbitMQ 做 LISTEN/NOTIFY 式唤醒（`nuq.ts:144` 的 `channel.prefetch(5)` + 专用 listen 队列）。FDB 后端在 `apps/api/src/services/worker/nuq-fdb/`（八文件：`client/keyspace/queue/groups/ops/slots/sweeper/index`），barrel（`nuq-fdb/index.ts:1-5`）汇出 `NuQFdbQueue`、`NuQFdbJobGroup`、`NuqFdbSweeper`、`NuqFdbExternalSlots` 与 client 健康检查，实例化 `scrapeQueueFdb`（`nuq-fdb/index.ts:19-22`，带 `crawl_finished` 完成队列）。两后端由 `nuq-router.ts` 统一成同一接口：FDB 健康检查不过则回落 PG（`nuq-router.ts:81`），新 crawl 由团队旗标 `TeamFlags.nuqFdb` 或 `NUQ_BACKEND=fdb` 决定（`:95`）。**读队列代码先读 router 再看两后端**，否则接口形状对不上。

**ZDR 清理链**（零数据保留）：`zdr-queue.ts` 用 RabbitMQ 拓扑实现 24 小时延迟队列——exchange `zdr.cleanup` + `delayed.24h`/`ready`/`retry`/`dlq` 四队列（`zdr-queue.ts:10-15`，延迟常量 `:9`），发布侧有 5 次重试预算（`:23-24` 注释算出最多 40s，须落在 API pod 关停 grace 内）。worker 侧 `services/zdr-worker.ts` 与 `lib/zdrcleaner.ts`（115 行）消费；GCS 作业日志同样在 ZDR 完成后入队清理（`lib/gcs-jobs.ts`）。

**Bigtable change-tracking**：`lib/change-tracking-store.ts` 开头注释（`:6-15`）钉版了最终架构（#4484 迁移）——**写只进 Bigtable、读走 Bigtable-primary + Postgres fallback**：Bigtable 行都是切换后写入的，miss 意味着最新抓取早于切换，冻结的 Postgres 归档仍持有；fallback 读率衰减到 ~0 后即可删归档。Bigtable 错误不 fallback，走 deriveDiff 的 warning 上浮。配套 `bigtable-client.ts:8` 的惰性单例与 `bigtable-row-key.ts` 的行键设计。

**Exchange 数据市场**（`apps/api/src/lib/exchange.ts`，1097 行）：第三方专业数据源的控制平面——目录拉取缓存、URL 归属判定、条款/账本接受校验、访问决策、计费上报与工具反馈转发。`engines/index.ts:715` 把 `exchange` 也注册为一个引擎，Exchange 命中的 URL 直接走数据源而不抓网页。

**作业日志中枢**：`services/logging/log_job.ts`（1514 行）提供 `logScrape/logCrawl/logSearch/logExtract/...` 共 14 类入口，统一经 redact（凭据脱敏）→ sanitize（NUL/孤代理清理）→ PubSub 发布 → GCS 归档管线。

## 5. 安全与治理

**SSRF 双层防御**（`apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts`）：第一层是 dispatch 拦截器 `rejectPrivateIPLiteralTargets`（`:49-56`）——在**初始请求与每一跳重定向**前拒绝私有 IP 字面量与 localhost 名；第二层 `attachSecurityCheck`（`:117-133`）挂在 `connect` 事件上，从 undici Client 的内部 socket 符号取**真实 remoteAddress**，`isIPPrivate`（`:40-45`，ipaddr.js 判 `range() !== "unicast"`）命中即 `socket.destroy(new InsecureConnectionError())`（`:132`）。第二层正是 TOCTOU 防线：URL 名字检查通过后 DNS 解析到私有地址（rebinding）会被连接时点的真实地址检查掐断。`ALLOW_LOCAL_WEBHOOKS` 开关可豁免。

**威胁防护与 canonicalize**：`lib/threat-protection/` 以 Web Risk provider 做 URL 安全判定，入口 `request.ts` 的 `resolveThreatProtection` 把团队旗标+组织配置+请求覆盖解析成生效策略（null=关闭，热路径零开销）。注意 `canonicalizeUrl`（`threat-protection/index.ts:236`）——判定与计费去重都锚定规范化 URL（`types.ts:115`）；`verdict.ts:85` 注释自述"lenient splitter the naive string handling"——规范化的宽松分裂器是**绕过攻击面**，改动前须评估与 Web Risk 侧的语义一致性。

**FF1 格式保留加密**（`lib/keyless-signup-link.ts`）：keyless 免费层的注册链接用 NIST SP 800-38G FF1 over AES-128、radix 32 编码标识（`:20` 注释），实现 `ff1()`（`:112`）与 `ff1Encrypt/ff1Decrypt`（`:176/:185`）——密文保持原文格式，链接不因加密变形。

**计费 firebill 三分类**：`services/autumn/firebill.ts:30-33` 的 `FirebillLockResult` 是三态联合——`locked`（拿到扣费锁）/`denied`（拒绝，细分 `out_of_credits/job_revoked/gate_unavailable` 三因，`:39-42`）/`unavailable`（服务不可达）。`firebillTrack`（`:372`）带幂等键与重试预算，失败进 `firebill-retry` 队列（`enqueueFirebillTrackRetry`，`:457`；队列工厂 `services/queue-service.ts:101`）。agent 侧的 `v2/agent-credit-gate.ts:40` 注释明确 **fail-open** 语义：Autumn 或 firebill 答不上来时 run 照常启动。

**agent 赞助键**：`services/agent-sponsor.ts:23` 的 `getAgentSponsorStatus` 在认证时被调用——`controllers/auth.ts:1354-1357` 检测到 agent-provisioned key 就把 sponsor 状态附到 ACUC chunk（`_agentSponsor`），数据库侧有 `agent_sponsors` 表（`db/schema/public.ts:38`）与 `AGENT_SPONSOR_CONFIRM` 特性码（`types.ts:171`）。

其余治理件：URL 黑名单 `WebScraper/utils/blocklist.ts`（DB blob + tldts 域匹配 + 命中缓冲批量落库）；组织 Safe Mode `lib/safe-mode.ts`（剥离 URL userinfo 与凭据头、拦截可输凭据的 actions）；US-only 区域治理 `lib/us-only.ts`。

## 6. 数据与契约：跨语言边界

**Rust↔TS 同步契约**：native crate（`apps/api/native`，9 个 `.rs` 模块）经 napi-rs 导出 17 个 `#[napi]` 函数（现场计数：`html.rs` 8、`crawler.rs` 5、`pdf.rs` 2、`engpicker.rs` 1、`document.rs` 1），TS 侧以 `@mendable/firecrawl-rs` 包名消费——`crawl-regex.ts:1`（validateRegexes）、`html-to-markdown.ts:8`（postProcessMarkdown）、`engpicker.ts:17`，以及 `WebScraper/crawler.ts:18` 直接把 **filterLinks** 委托给 Rust 实现。契约靠两处人工同步注释钉住：`native/src/crawler.rs:155`"Keep in sync with getCrawlScope() in apps/api/src/lib/crawl-scope.ts"，`lib/native-logging.ts:5`"Matches the NativeLogEntry struct from Rust"。**改 crawl 边界语义必须两边同改**，这是本仓最容易踩的跨语言坑。Go 侧则是纯独立 HTTP 微服务（`apps/go-html-to-md-service/Dockerfile:20` `CGO_ENABLED=0` 静态构建），无 cgo 面——所谓"导出配对"只存在于 HTTP 接口层（`converter.go:25` 的 `ConvertHTMLToMarkdown`）。

**双 Redis 渠道**：限流与通用 KV 走 `redisRateLimitClient`（`services/rate-limiter.ts:7`，`REDIS_RATE_LIMIT_URL`），爬虫状态走 `redisEvictConnection`（`services/redis.ts:76`）——后者 URL 是 `REDIS_EVICT_URL ?? REDIS_RATE_LIMIT_URL`（`redis.ts:75`），即可独立部署也可回落同一实例，`enableAutoPipelining: true` 全开。

**go.mod replace fork**：`apps/go-html-to-md-service/go.mod:23` 把上游 `JohannesKaufmann/html-to-markdown` replace 到 `github.com/firecrawl/html-to-markdown`——fork 的价值在 `converter.go:17-18` 启用的两个插件：`plugin.GitHubFlavored()` 与 `plugin.RobustCodeBlock()`（健壮代码块处理是 fork 内增强）。

**供应链治理**（`apps/api/pnpm-workspace.yaml`）：workspace 只收 `native` 一个包；`minimumReleaseAge: 720`（12 小时发布冷却门，带 GHSA 豁免白名单）；overrides 区近 50 条 GHSA/CVE 版本钉版（zod/express 系/undici/axios 等每条注明 GHSA 编号与"为何不能升到下个大版本"）；`allowBuilds` 显式裁决每个带原生编译的依赖（`@mendable/firecrawl-rs: true`、`foundationdb: true`，`sse4_crc32`/zstd 类标 `false` 用纯 JS 回落）。**读这份文件是理解本仓依赖风险面的最短路径**。

**数据库面**：`db/connection.ts` 按 pool-profile 预设建 main/replica/index 三池并注册进 /metrics；`db/schema/index.ts` 是两行 re-export 的 barrel（public 与 index-db 两模式）；drizzle RPC 层 `db/rpc.ts`（change-tracking 的 Postgres fallback 读 `diffGetLastScrape` 即在此，`change-tracking-store.ts:3`）。

## 7. 新人路线（按 15 步 tour 分三档）

**第一档 · 建立地形（tour 1-5）**：①README/SELF_HOST + docker-compose 七服务起盘；②`index.ts:154-156` 三代路由挂载 + `config.ts` 的 zod 配置根；③scrapeURL 2065 行主编排——先读 `error.ts` 的 41 个错误类再进 Loop；④`engines/index.ts:52-78` 的 15 变体与降级清单构造；⑤PDF 子系统五级瀑布。此档目标：能讲清"一个 URL 进来发生了什么"。

**第二档 · 业务纵深（tour 6-10）**：⑥transformer 栈 24 条目与 executeTransformers 早退捷径；⑦branding 特性（`lib/branding/logo-selector.ts:56` 的打分仲裁 `scoreHrefAndHeaderIndicators`）；⑧结构化抽取（Fire-0 副本 + `transformers/deterministicJson.ts:199` 的 `CODE_SANDBOX_URL` 远程沙箱——用生成代码替代 LLM 做确定性抽取）；⑨搜索与 Exchange 市场（`search/execute.ts:191` executeSearch、`lib/exchange.ts` 1097 行控制平面）；⑩NuQ 双后端 + zdr-queue 延迟清理。此档目标：接手一个子系统的改动。

**第三档 · 治理与外围（tour 11-15）**：⑪WebCrawler 链接过滤（注意 `crawler.ts:18` filterLinks 已下沉 Rust）；⑫计费治理（auth.ts ACUC、Autumn/firebill、keyless 免费层 `controllers/v2/keyless-eligibility.ts`）；⑬变更监控与威胁防护；⑭v2 控制器群（`controllers/v2/` 50+ 文件：agent 系八件、crawl 系、parse 系、token/credit-usage）；⑮原生外围（native crate 构建 `napi build --platform`、playwright-service-ts、Go 服务）。此档目标：能做跨子系统评审。

## 8. 坑与勘误（分析期发现）

1. **redis 三者叙事脱节**：`services/redis.ts` 名为通用 Redis 便捷层，但 setValue/getValue 底层直接复用限流专用连接 `redisRateLimitClient`（`redis.ts:3` 导入），仅 evict 连接是独立惰性单例；`lib/crawl-redis.ts:5` 又从前者借 evict 连接。三个模块的关系必须读源码才能理清，文件名会误导。
2. **go.mod replace 锚点不一致**：`go-html-to-md-service/go.mod:6` require 已直接用 firecrawl fork `v0.0.0-20260312013131`，而 `:23` 的 replace 还指向同 fork 的旧版本 `v0.0.0-20260305014655`，且 replace 左侧的上游模块名并不在 require 里——replace 实为死配置，版本锚点两处不一致。
3. **mock 图谱孤岛**：`scraper/scrapeURL/lib/mock.ts` 位于生产树且被 index.ts/fire-engine/fetch 等生产文件引用，但其 `loadMocksDirPath` 直指 `__tests__/snips/mocks`（`mock.ts:5-7`）——生产代码与测试夹具目录交叉，图谱里形成跨语义边；`FIRECRAWL_SAVE_MOCKS` 开关（`mock.ts:14`）开启时还会向 `src/scraper/mocks/` 录制新夹具。
4. **napi-rs 模板残留**：`apps/api/native/package.json:4` description 仍是"Template project for writing node package with napi-rs"，`:8` repository 指向 `napi-rs/package-template.git`，README.md:1 整篇是模板 README 未改写——考据包来源时不要被元数据骗到。
5. **_FO 拼写**：Fire-0 副本目录用数字 0（`lib/extract/fire-0/`、`url-processor-f0.ts`），但函数后缀是字母 O——`generateBasicCompletion_FO`（`url-processor-f0.ts:19`），目录名与函数后缀两种拼法并存，grep 时容易漏。
6. **build context=apps/api**：`docker-compose.yaml:7` 的构建上下文是 `apps/api` 而非仓根，api 的 Dockerfile 内相对路径均以 apps/api 为基——在仓根直接 `docker build` 会路径全错。
7. **v1 sunset 迁移口径**：`deprecations.ts:32` 只给 v1 一个统一 sunset（2026-12-10），但各路由的迁移目标不同（extract→v2/scrape json、deep-research→v2/agent），还有已提前移除的路由（research index GitHub 搜索 2026-11-03 下线，`:76-80`）——写迁移指引须逐路由核对 message 字段。
8. **测试覆盖偏斜**：图谱裁掉了全部 `*.test.ts` 与 `/tests/`（`.understandignore:18-19`），核心链路的测试语义（尤其 engines 瀑布的降级用例）不在图谱内，评审时需回仓库现场看 `__tests__/snips/`。
