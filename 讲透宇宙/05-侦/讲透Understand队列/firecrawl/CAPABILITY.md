# firecrawl 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（3135n/7400e/16 层/15 步@8e7e588）+ ONBOARDING（63 锚）+ explain 01-12（401 锚）。
> **本文全部行号锚于 2026-11-21 本轮 `cat -n`/`grep -n`/`sed -n`/`diff` 现场重核**，数字口径（类数/行数/边数/diff 行数）均现场计数；与 ONBOARDING/explain 原口径有 1-3 行漂移处以本文为准。

## a) 工程模式

### a1. 引擎竞速瀑布+控制流信号错误分类法
- **本质**：降级不是"A 失败再试 B"，而是"A 超过合理时间（MRT）未出结果就把 B 拉进来并行赛跑，谁先成功用谁，输家统一 snipe-abort"——且"该启动下一个了"不是异常而是一个专用信号类。
- **锚证**：`apps/api/src/scraper/scrapeURL/error.ts:868` `WaterfallNextEngineSignal`（继承裸 Error 永不出现在 API 响应，与可跨进程透传的 `TransportableError`（`error.ts:1`）构成双轨）；`scrapeURL/index.ts:923-925` `waitUntilWaterfall = getEngineMaxReasonableTime + SCRAPEURL_ENGINE_WATERFALL_DELAY_MS`（`src/config.ts:501` 默认 0）；`index.ts:889-900` snipeAbortController 输家处刑；`index.ts:948` 起 Promise.race 竞速区；error.ts 全文 951 行、41 个 `export class`（`grep -c` 现场计数）构成 Loop 的决策表。
- **可迁移**：任何多后端取数/渲染/推理场景（多 CDN、多模型 fallback、多数据源检索）的延迟最优设计；代价是并行期间多份资源在跑（成本换延迟要有意识承担）。
- **去向**：**武器库**（多引擎调度骨架）。

### a2. NuQ 双后端队列：keyspace 即数据模型+"DB 是真源、消息只是提示"
- **本质**：计费级作业（丢一个=用户少一条结果）不信任 Redis 内存态——持久真源放 PG 行/FDB 键，消息层全部可丢且过期时间掐在"DB 侧兜底机制醒来之前"。
- **锚证**：FDB 侧 `services/worker/nuq-fdb/keyspace.ts:6-7`（所有键活在 tuple 前缀 `("nuq", queueName)`、计数器 8 字节原子 ADD）；`:21-28` flags 位掩码一个 int 编码作业占哪些并发门；`:120-126` timeBucket/teamPendingShard 用 FNV-1a 双旋转散列（注释明言"different rotation so the two don't correlate"）；`queue.ts:59-66` FDB 单事务 10MB 上限反着驱动出 90KB 分块+750KB 批预算；`sweeper.ts:147-160` 租约单例锁选主（多副本只有一个在扫）、`:178-185` 每秒 `start(1000)`、`:247-249` lease 到期 stall<9 **保槽重排**；`ops.ts:27-28` `LEASE_MS=90_000`/`MAX_STALLS=9`。PG 侧 `nuq.ts:13-16` `pg.Pool`；`:346-351` prefetch quorum 队列 `x-max-length: 20000`（积压硬上界）；`:428-429` 消息 `expiration: "50000"` 注释算死区："must be less than lock reaper timeout (1 min)"——**DB 是真源，消息只是提示**。路由 `nuq-router.ts:60-100`：FDB 健康检查 500ms 超时+60s 节流告警，不过即回落 PG。
- **可迁移**：任何"作业即钱"的持久化队列设计（爬虫任务、agent 工单、计费事件）；消息队列选型时先问"状态住哪儿、丢了谁补"。
- **去向**：**skill 候选**（队列设计模式卡）。

### a3. truncatedHandoff 双窗口字节续接验证
- **本质**：流式捕获的截断文件不做 Range 续传（要求服务器与中间代理都配合），而是**整文件重直连下载一次**，再用"新副本必须在旧文件的头部 64KB 与尾部 4KB 两个窗口逐字节一致"证明它是同一文件的更长版本才采纳；灰度控暴露面，代理/地理位置路径禁止重取（会离开原网络路径拿到不同副本）。
- **锚证**：`engines/pdf/truncatedHandoff.ts:11-13` `EOF_SEARCH_BYTES=4096`（PDF 规范只保证 EOF 标记在最后 1024 字节，留余量）；`:41` `isTruncatedPdf`（字节数<Content-Length 或尾窗无 `%%EOF`）；`:83-89` `SAME_FILE_TAIL_BYTES=4KB`+双窗口注释（列举 A/B 变体/无 cookie 页/区域变体如何被拒）；`:117-124` `networkSetupRequiresBrowser`；`:151` `completeTruncatedHandoff`；`:187`+`src/config.ts:607` `PDF_TRUNCATED_REFETCH_PERCENT` 默认 0 灰度。
- **可迁移**：任何流式下载/交接文件的完整性验证（agent 产物交接、断点重取、爬虫媒体文件）。
- **去向**：**武器库**。

### a4. SSRF 双层防御（dispatch 拦截器+socket 级 TOCTOU 终裁）
- **本质**：第一层在每一跳 dispatch 前拒私网 IP 字面量与 localhost 名，第二层挂在 connect 事件上、从 undici Client 内部 socket 符号取**真实 remoteAddress** 终裁——URL 名字检查通过后 DNS 解析到私址（rebinding）会被连接时点的真地址检查掐断，TOCTOU 窗口压到 socket 层。
- **锚证**：`engines/utils/safeFetch.ts:40-45` `isIPPrivate`（ipaddr.js `range() !== "unicast"`）；`:48-58` 拦截器注释钉边界（配 PROXY_SERVER 时 socket 层看不到目的地，第一层成为唯一本地防线）；`:113-115` 拦截器与 `interceptors.redirect({maxRedirections:5000})` compose——每跳重查；`:119-133` `attachSecurityCheck` connect 事件取 Symbol socket，`socket.destroy(new InsecureConnectionError())`。
- **可迁移**：一切出站抓取/webhook/URL 预览/SSRF 代理网关的安全设计；双层结构（声明层+连接层）适用于任何"名字≠实际目的地"的攻击面。
- **去向**：**skill 候选**（安全审计 checklist 条目）。

### a5. canonicalize 同源性防线（双侧同函数）
- **本质**：黑名单/裁决与被查域名必须过**同一个**规范化函数——否则"同一 IP 无数种写法"（十进制/八进制/十六进制 inet_aton 老语义）就是绕过面；条目侧也归一化，永不失配。
- **锚证**：`lib/threat-protection/providers/web-risk/canonicalize.ts:1-11` 头注释（规则对着 Google 公开测试向量逐条验证+全文件纯字节操作零网络 I/O）；`:64-68` `fullyUnescape` 1024 轮上限防对抗输入；`:100-128` `canonicalizeIp`（每段十进制/八进制/十六进制，最后一段填满剩余字节）；`verdict.ts:8-11` 原文注释："a blacklist entry for \"195.127.0.11\" is not bypassed by \"http://3279880203/\""；`verdict.ts:47-52` 条目匹配前也过 `canonicalizeHost`。
- **可迁移**：URL/IP 安全检测、去重键、计费归因——一切"拿字符串相等做决策"的地方都要先问规范化是否同源。
- **去向**：**skill 候选**（安全规范化章节）。

### a6. 消息队列选型论证三问（积压硬上界+审计真源+批处理）
- **本质**：选 MQ 不是选品牌是回答三个问题——积压能不能封顶（目的地宕机时队列会不会无限膨胀饿死 worker）、要不要"先落账再消费"的审计语义、要不要真批处理（prefetch+手动 ack 分组投递）。
- **锚证**：`lib/siem-logging/transport.ts:1-13`"Why RabbitMQ and not the BullMQ next door"注释三段论：`x-max-length` drop-head 给积压硬上界、prefetch+manual ack 按 org 分组一批发一个 gzip 批、固定延迟梯（TTL 死信回主队列）避免 per-message TTL 的队头阻塞；`services/worker/nuq.ts:346-351` quorum 队列 x-max-length 20000 同理；`lib/zdr-queue.ts:9-23` 24h TTL 死信拓扑+发布侧重试预算注释（"at most 40s, well inside the API pod's shutdown grace"）。
- **可迁移**：任何队列选型/审查场合——把"用哪个 MQ"变成需求三问，注释里的论证模板可直接抄。
- **去向**：**武器库**。

## b) 领域心智模型

### b1. 抓取平台组成学：三层编排+引擎四张表+24 步转换栈
- **本质**：一个抓取平台的能力面=「编排三层（入口策略/引擎循环/单次尝试）× 引擎四张表（清单/handler/MRT/能力质量分）× 转换栈顺序数组」——引擎只是取页机器，质量判定统一在编排层，加工统一在 transformer 栈，三者解耦。
- **锚证**：`scrapeURL/index.ts:691/:850/:1315` 三层声明行（花括号配平现场实测 146/464/751 行——本轮 python 重跑与 explain 01 口径吻合）；`engines/index.ts:52-66` Engine 联合 15 变体、`:78`/`:193`/`:213`/`:239` 四张表（清单表按部署条件展开、handler 表 6 个 fire-engine 变体共享 2 个 handler、MRT 表、能力表正负质量符号制）；`transformers/index.ts:620-621` `transformerStack` 顺序数组+TODO 并行化欠账自认。
- **可迁移**：读懂/解构任何抓取或取数平台（或自建一个）的地图；"变体名编码调度语义"（字符串联合而非对象）是低成本表达调度意图的技巧。
- **去向**：**纯认知**。

### b2. fail-open vs fail-closed 反差设计学（四对面基）
- **本质**：失败策略不按模块划分按**伤害可逆性**划分——throttle 类失败只是"暂时不限"（可接受，fail-open），安全边界/计费资源面失败会让伤害不可逆（必须 fail-closed）；同一仓里四对组件互为镜像，注释把判据说透了。
- **锚证**：`lib/api-key-concurrency.ts:15-17` 注释"Fails open (null): unlike the IP allowlist **this is a throttle, not a security boundary**"；`lib/ip-restriction.ts:136-144`"Fail closed: the team explicitly opted into IP restriction, so an unverifiable IP must not slip through"（500）；`routes/shared.ts:215-222` Autumn 计费授权 null→Infinity（"avoids turning an Autumn outage into a customer outage"）；`engines/pdf/fire-pdf/refresh-budget.ts:5-13` 计费解析预算"fails closed: when it is exhausted... served from the cache"（缓存形同虚设/计费解析被打爆的伤害不可逆）；`controllers/v2/agent-credit-gate.ts:38-43` agent 侧 fail-open。
- **可迁移**：任何网关/中间件/风控的失败语义设计评审——先给每个依赖面问一句"它答不上来时，错放和错杀哪个伤害不可逆"。
- **去向**：**skill 候选**（失败语义决策卡）。

### b3. 日志双仓架构：PubSub store-of-record+下游 ClickPipes
- **本质**：API 进程内只写一条 Pub/Sub 通道且**发布即记录源**（发布失败=log 调用失败），PG 与 ClickHouse 全在下游由管道物化——生产者不需要知道有几个消费者；出库前清理一次（NUL/孤代理），两仓拿到相同字节。
- **锚证**：`services/logging/log_job.ts:400-411` redact→sanitize→publish 顺序钉死+注释"Pub/Sub is the store of record: publish and wait for it"；`:134-139` 重试双投由 ClickHouse 表按 row id 去重的注释；`services/logging/sanitize.ts:1-6` 头注释"Log rows go to two stores that disagree"（PG 拒 NUL 22P05 vs ClickPipes 拒未配对代理）。
- **可迁移**：多异构存储的日志/审计/CDC 管线设计——单通道发布+订阅物化+出库前统一清理，是"消费者多样性"的标准解法。
- **去向**：**武器库**。

### b4. 三代 API sunset 治理（标准头协议+surface 聚合+逐客延期）
- **本质**：弃用是数据驱动的一张表：每条目带 message/replacement/sunset/surface，通知走 RFC 9745 Deprecation+RFC 8594 Sunset+RFC 8288 Link+Warning 299 四个标准头加 body warnings 三通道；surface 键让一代 API 的 27 个路由共享一个 team flag，sunset 后还能按客户粒度延期。
- **锚证**：`lib/deprecations.ts:29-35` V1 常量（"Every v1 route below shares one deprecation date"，sunset `Thu, 10 Dec 2026 15:00:00 GMT`）；`:313-327` 四标准头设置；`:348` `EXTENSION_UNTIL` 正则+`:356-367` `hasSunsetExtension` 的 `Date.parse` roundtrip 校验（防 `2026-02-30` 滚动到 3 月静默放行）。
- **可迁移**：任何多版本并存的产品 API 治理；"标准头而非自定义字段"让网关/CDN/APM 工具链直接识别死线。
- **去向**：**武器库**。

### b5. 跨语言重活外包三形态（napi 进程内/c-shared FFI/HTTP 边车+降级链）
- **本质**：微秒级热路径用 napi 进程内（零序列化）、"复用而不重写"用 c-shared（34 行 cgo 进 Node，代价是自己管内存）、要隔离与独立扩缩容用 HTTP 边车——同一功能（HTML→MD）同时押注两形态+纯 TS 兜底，把"单机易装"与"集群稳"分开押。
- **锚证**：`lib/html-to-markdown.ts:20-21` `koffi.disposable(cstn, "string", this.free)`（不给返回 CString 绑 free 回调就每次泄漏一块 C 内存）；`:68-110` 降级链 HTTP 服务→c-shared→Turndown（库缺失只 warn 静默降级）；`native/Cargo.toml:8` cdylib；`native/src/crawler.rs:154-155` 与 `lib/crawl-scope.ts:1` 双向 "Keep in sync" 契约注释。
- **可迁移**：任何 CPU 密集活的跨语言架构决策；降级链+双向同步注释是跨语言契约管理的最小方案。
- **去向**：**纯认知**（+降级链配方进武器库）。

## c) 工具配方

### c1. FF1 格式保留加密零依赖配方（结构化小 ID 进 URL 不变形）
- **本质**：要把"IPv4+surface+reason"这类结构化小整数编码进 URL 路径段且服务端零存储——明文排成 60bit（32+2+3+23 恒零校验位），写成 12 个 radix-32 数字，用 NIST SP 800-38G FF1（AES-128，tweak 固定串）加密，密文仍是 12 个 base32 字符：**长度与字符集由明文格式决定**，路由层当不透明 slug；校验位解密后必须恒零，伪造命中率 1/8.4M；多密钥轮换第一把加密、解密逐个试。
- **锚证**：`lib/keyless-signup-link.ts:13-29` 设计注释全量钉版（60bit 布局/FF1 参数/Crockford 字母表/1-in-8.4M/密钥轮换）；`:49-52` TOKEN_ALPHABET/PATTERN/TWEAK；`:112` `ff1()` 手写实现（零外部依赖）；`:176` `ff1Encrypt`/`:185` `ff1Decrypt`。
- **可迁移**：邀请链接、限流提示 token、携带轻量上下文的短 ID——一切"AES+base64 会把 URL 撑变形"的场合。
- **去向**：**skill 候选**（独立配方卡）。

### c2. base64 头窗魔数嗅探（4 字符编 3 字节定理）
- **本质**：服务器对 Content-Type 撒谎（octet-stream 里藏着 PDF/Office），判定依据从 header 转向字节魔数；而 base64 里 4 个字符恰好编码 3 字节——**只解码文件头前几个字符就覆盖最长签名**，不必解码整个文件。
- **锚证**：`engines/utils/specialtyHandler.ts:143-148` 注释"Servers mislabel freely... once the header has failed to name a parseable type the bytes decide"；`:150-160` `HANDOFF_FILE_SIGNATURES`（`%PDF-` 5 字节/OOXML 的 `PK\x03\x04` 全 4 字节防误判文本/OLE2 8 字节头）；`:205-218` `sniffHandoffFileKind` 的 `chars = Math.ceil(HANDOFF_SNIFF_BYTES / 3) * 4` 头窗解码。
- **可迁移**：任何 base64 传输流的内容类型判定（邮件附件/agent 交接产物/API payload 嗅探）。
- **去向**：**武器库**。

### c3. 花括号配平函数边界精确实测法
- **本质**：无 IDE/LSP 环境下要给大文件里某函数标注精确行号跨度——从声明行起跑字符级花括号栈（`{`+1/`}`-1，归零即函数尾），工程精度上字符串/注释干扰可忽略；本轮对 scrapeURL/index.ts 重跑实测：LoopIter 691-836（146 行）/Loop 850-1313（464 行）/scrapeURL 1315-2065（751 行），与写手口径完全吻合。
- **锚证**：实测对象 `scrapeURL/index.ts:691/:850/:1315`（本轮 python 花括号配平脚本现场输出 146/464/751）；文件 2065 行（`wc -l` 现场）。
- **可迁移**：understand 流水线 explain/onboarding 阶段的行号锚定；任何需要在无工具环境下精确归属代码段的场合（审计/评审/写文档）。
- **去向**：**武器库**（pipeline 工具方法）。

### c4. 巨表甄别（逻辑密度判据）
- **本质**：巨型常量表不一定是坏代码——按"每行是否携带独立语义×谁消费×更新节奏"三问判逻辑密度：22429 行的价格快照是**数据资产**（vendored 换零运行时依赖），22429 行的分支逻辑才是设计灾难；但代价要诚实记账：快照停在 2025-01-15，新模型漏登条目=成本静默按 0 记账。
- **锚证**：`lib/extract/usage/model-prices.ts` `wc -l` 现场实测 **22429 行**；`:1-3` 头注释"Last updated: 2025-01-15 / Thanks to AgentOps-tokencost / 291 kb"；消费方缺模型返回 0 的行为（explain 08 勘误 6 口径）。
- **可迁移**：code review 大文件评估；图谱分析对巨型单节点的语义判定（数据 vs 逻辑）。
- **去向**：**纯认知**。

## d) 方法论

### d1. 错误分类法先行读法（错误即协议）
- **本质**：编排型代码里错误不是失败报告而是控制流协议——先通读错误分类表再读主循环，满屏 catch 分支瞬间变成查表；41 个错误类分两轨：可跨进程透传（TransportableError 系）与纯内部信号（裸 Error 系永不上 API 响应）。
- **锚证**：`scrapeURL/error.ts` 951 行、41 个 `export class`（`grep -c` 现场）；`:1` TransportableError 导入；`:46` NoEnginesLeftError/@860 EngineUnsuccessfulError/:868 WaterfallNextEngineSignal/:844 FEPageLoadFailed（内部超时 bug 的兼容降格）；Loop 的终态错误查表区 `scrapeURL/index.ts:1060-1098`。
- **可迁移**：读任何瀑布/队列/重试型编排代码的第一步；自建多引擎系统时的错误面设计（先写错误分类法再写循环）。
- **去向**：**纯认知**。

### d2. 设计论证注释考古法（本仓六则金矿）
- **本质**：一流仓的注释是设计决策会谈纪要——写论证、写被拒的替代方案、写不变量、写事故；考古这些注释=不读 Git 历史也能重建决策树。本仓六则全实证：①哈希反相关论证（teamPendingShard 刻意与 timeBucket 不同旋转，防两个索引热点相关）；②CPU 密集活必须扔线程池的完整论证；③fail-loud 不变量论证（索引文档给不出 pageMarkdown/blocks，静默服务等于撒谎，宁可 4xx）；④存储引擎上限驱动分块设计（FDB 10MB→90KB 分块预算）；⑤传递依赖钉版论证（tinyvec 1.13.0 编译失败，区间钉死）；⑥遍历序不变量论证（shadow root 逆序入栈保 pre-order DFS 文档序，去重的 first-seen 平局判定依赖它）。
- **锚证**：①`nuq-fdb/keyspace.ts:124-126`；②`native/src/pdf.rs:47-50`（"extraction is CPU-bound...would otherwise freeze the Node.js event loop (and every in-flight request on the process)"）；③`engines/index.ts:762-773`；④`nuq-fdb/queue.ts:59-63`；⑤`native/Cargo.toml:30-31`；⑥`engines/fire-engine/branding-script/images.ts:68-71`。
- **可迁移**：读任何成熟仓的方法论升级（注释密度=决策密度）；写自己代码时的注释标准（写为什么，不写是什么）。
- **去向**：**skill 候选**（读码方法论章节）。

### d3. 事故复盘入注（firebill 2100 次误告警）
- **本质**：把事故的时间/机制/教训三要素写进 bug 现场注释——confirm 超时曾到达为普通 `success: false`，八天误报 2100 次"永不计费"告警而实际全部结算；现在超时正确归类 ambiguous 且注释里留着完整案情，后人重构该分支前必读。
- **锚证**：`services/autumn/firebill.ts:401-410`（"logged 2,100 times over eight days as usage that would never be billed, all of which had in fact settled"）；同构配套 `:142-164` FirebillCause 六因分类（timeout/connection 是"我们的"与 refused/ambiguous 的语义区分）。
- **可迁移**：一切事故复盘的落地姿势——复盘报告会丢，现场注释不会；与 practice-methodology 失败四义互引（先归因再行动的锚点）。
- **去向**：**武器库**。

### d4. 时序约束钉版进构建脚本（initdb 前改 conf）
- **本质**：有引导顺序依赖的运维需求（pg_cron 必须 shared_preload_libraries 预载、预载必须发生在集群首次 initdb 之前，而官方镜像 init 脚本在服务器启动后才跑）——解法是 sed 直接改 `postgresql.conf.sample` 模板让 initdb 生成的集群天生带预载，并把时序论证写成 Dockerfile 注释钉死。
- **锚证**：`apps/nuq-postgres/Dockerfile:13-21`（注释"This must be set before the first server start (init scripts run after start)"+sed conf.sample+`COPY nuq.sql /docker-entrypoint-initdb.d/010-nuq.sql`）；`nuq.sql:124-138` 四个 cron.schedule（clean completed/failed 各 5 分钟、lock reaper 15 秒、backlog reaper 每分钟）。
- **可迁移**：任何带 bootstrap 顺序依赖的镜像构建（数据库扩展/系统服务预载/首次初始化钩子）。
- **去向**：**武器库**。

## e) 反模式坑

### e1. v1v2 同构副本两形态（1 行差异 vs 真分叉）
- **本质**：多代 API 的同文件名是两副面孔——薄端点（status/usage 类）整文件拷贝只改版本字符串（收益：旧代死时直接删目录零耦合），业务核心真分叉（协议演化，两份各自长毛）；**改之前必须 diff 定形态**，拷贝型要两边各改一遍，分叉型要判断 bug 是否两边都有。
- **锚证**：现场 diff：`controllers/v1/queue-status.ts` vs `controllers/v2/queue-status.ts` **恰好一行差异**（两文件 :61 `version: "v1"` vs `version: "v2"`）；对照真分叉：`crawl-status` 316 行 vs 405 行（`wc -l` 现场）、`scrape.ts` diff 1264 行（`diff|wc -l` 现场）。
- **可迁移**：多版本 API 维护、跨模块同名文件的改动范围判定。
- **去向**：**武器库**。

### e2. redis 三重叙事脱节
- **本质**：同一基础设施在三处文档各说各话——源码（通用便捷层底层复用限流专用连接）、compose（自托管单实例无密码）、专用 app 目录（Fly.io 生产故事 noeviction+80% 内存），源码注释还透露生产真身是 Dragonfly 兼容层；排障前先确认自己在哪一档。
- **锚证**：`services/redis.ts:3`（导入 `redisRateLimitClient`——setValue/getValue 复用限流连接）与 `:75-76`（仅 evict 连接独立、`REDIS_EVICT_URL ?? REDIS_RATE_LIMIT_URL` 回落）；`apps/redis/start-redis-server.sh:16`（`MAXMEMORY_POLICY:="noeviction"`）+`:23-24`（maxmemory=80% RAM）；`docker-compose.yaml:129-138`（`redis:alpine` 浮动 tag+`--bind 0.0.0.0` 无密码+Valkey "untested" 注释）；`lib/cclog.ts:20`（"Dragonfly rejects commands with more than 2^16 arguments"）。
- **可迁移**：多环境仓的部署文档一致性审计；"文件名会误导"的读码警惕。
- **去向**：**纯认知**。

### e3. go.mod replace 锚点不一致（死配置）
- **本质**：require 块已直接用 fork 新版（v0.0.0-20260312013131），replace 还指向同 fork 旧版（v0.0.0-20260305014655），且 replace 左侧的上游模块名根本不在 require 里——replace 实为死配置，两处版本锚点不一致；fork 治理必须两处交叉核对。
- **锚证**：`apps/go-html-to-md-service/go.mod:6`（require `github.com/firecrawl/html-to-markdown v0.0.0-20260312013131-...`）vs `:23`（`replace github.com/JohannesKaufmann/html-to-markdown => github.com/firecrawl/html-to-markdown v0.0.0-20260305014655-...`，`cat -n` 现场）。
- **可迁移**：Go 仓 fork 治理审计；依赖配置的"死指令"排查。
- **去向**：**纯认知**。

### e4. mock 夹具孤岛（测试裁剪的结构性盲区）
- **本质**：生产文件直引测试夹具目录（loadMocksDirPath 指向 `__tests__/snips/mocks`）+录制产物不进 git（`scraper/scrapeURL/mocks/` 运行期生成）——生产↔测试跨语义边+不可见中间产物；`*.test.ts` 全裁后这类拓扑在图谱里只剩半边，是裁剪策略的结构性代价。
- **锚证**：`scraper/scrapeURL/lib/mock.ts:6-9`（saveMocksDirPath=`../mocks/`、loadMocksDirPath=`../../../__tests__/snips/mocks`）；`:11-12`（`saveMock` 开头的 `FIRECRAWL_SAVE_MOCKS !== true` 录制开关）。
- **可迁移**：understand 流水线裁剪清单设计（生产树直引测试目录要不要留）；仓库测试夹具拓扑评估。
- **去向**：**纯认知**（流水线线索）。

### e5. 元数据身份谎报（napi-rs 模板残留）
- **本质**：包的 description/repository/README 仍是脚手架模板原文（"Template project for writing node package with napi-rs"），但 binaryName 与构建流早已是自己的——考据包来源/构建方式时**绝不能信 package.json 与 README**，要看 scripts 与主 Dockerfile。
- **锚证**：`apps/api/native/package.json:4`（description 模板原文）、`:7-9`（repository 指 `napi-rs/package-template.git`）；`apps/api/native/README.md:1`（`# @napi-rs/package-template`）。
- **可迁移**：新仓 onboarding 的身份考据流程；脚手架起步项目的共性坑。
- **去向**：**纯认知**。

### e6. 命名不一致双坑：fn:/cls: 前缀误用致 calls 静默丢弃+_FO 双拼写 grep 漏检
- **本质**：两个"命名不一致→静默漏"的镜像案例——图谱侧：工人把函数/类节点写成 `fn:`/`cls:` 短前缀，merge 工具只认 `function:`/`class:` 规范前缀，节点与 calls 边**静默丢弃**（不报错不告警）；源码侧：目录用数字 0（fire-0）函数后缀用字母 O（`_FO`），grep 任一拼写都漏另一半。
- **锚证**：图谱现场统计：`knowledge-graph.json` 3135 节点中 function 前缀 2246 个、**calls 边仅 200 条**（0.09 条/函数；对照 imports 3168 条/663 文件≈4.8 条/文件——边型分布严重失衡即静默丢弃的存留症状），且终版图与 108 个中间批产物已零 `fn:` 前缀（grep 现场）——丢弃已发生且不可见，"静默"正是危险所在；`lib/extract/fire-0/url-processor-f0.ts:19`（`export async function generateBasicCompletion_FO`，grep 现场）。
- **可迁移**：understand 派发模板加"节点 id 前缀必须规范"硬条款+merge 后 calls 边密度健康检查（<0.5 条/函数节点即报警）；任何多拼写并存的检索场景用双模式正则。
- **去向**：**skill 候选**（流水线坑清单条目）。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a2（队列设计模式）、a4（SSRF 双层）、a5（canonicalize 同源）、b2（失败语义决策）、c1（FF1 配方）、d2（注释考古读法）、e6（流水线前缀坑） |
| 武器库 | a1、a3、a6、b3、b4、b5（降级链配方）、c2、c3、c4（纯认知收尾）、d1（纯认知）、d3、d4、e1 |
| 纯认知 | b1、c4、d1、e2、e3、e4、e5 |

> 终版 **25 条**（a=6, b=5, c=4, d=4, e=6）。全部锚证 2026-11-21 现场重核；详细配方见姊妹篇 CAPABILITY-SKILL-CANDIDATES.md（9 条 9/10 直列）。
