# firecrawl/firecrawl（仓一页）

> ★ 201345 · 深度 A · 图谱 3135 节点／7400 边 · 知识层 73 页 · 克隆 shallow
> **一句话定位**：网页抓取与结构化数据 API 平台（TS 主体 apps/api + Rust napi crate + Go html-to-md 微服务）——「给 URL/站点/查询，返回干净 markdown、结构化 JSON 或研究报告」的商品化服务（onboarding/ONBOARDING.md L8）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **引擎竞速瀑布是全仓最精巧的控制流设计**：不是"A 失败再试 B"，而是"A 超过合理时间（MRT）未出结果就把 B 拉进来并行赛跑，谁先成功用谁，输家统一 snipe-abort"（CAPABILITY.md a1 L11）——多后端取数场景可直接搬。
- **NuQ 自研双后端队列**：计费级作业不信 Redis 内存态——持久真源放 PG 行/FDB 键，消息层全部可丢、过期时间掐在"DB 侧兜底机制醒来之前"，"DB 是真源，消息只是提示"（CAPABILITY.md a2 L17-L18）。
- **能力卡 25 条且 9/10 直列 skill 候选（队列最多）**：FF1 格式保留加密、truncatedHandoff 双窗口字节续接、SSRF 双层防御、canonicalize 同源性防线等（README.md L22、L34-L36）。
- **错误分类法即协议**：error.ts 951 行、41 个 export class 构成引擎瀑布 Loop 的决策表——「先读 error.ts 再读 Loop」（onboarding/ONBOARDING.md L49）。
- **三代 API sunset 治理样板**：全部 v1 路由共享统一 sunset 头（2026-12-10），逐路由迁移目标各异（onboarding/ONBOARDING.md L10）。

## 2 · 关键机制
- **scrapeURL 三层编排**：scrapeURL（index.ts:1315，唯一导出入口）→scrapeURLLoop（:850，buildFallbackList 逐引擎迭代）→scrapeURLLoopIter（:691，单引擎一次尝试）（onboarding/ONBOARDING.md L45-L49）。
- **引擎池 15 变体**：Engine 联合类型 engines/index.ts:52-66——fire-engine 系 6 个+playwright/fetch 本地兜底+pdf/document/image 格式专用；index=缓存索引、wikipedia=维基企业版、exchange=第三方数据市场（onboarding/ONBOARDING.md L51；explain/02-引擎瀑布.md L5）。
- **PDF 五级瀑布**：①Rust 原生毫秒级抽取（confidence < 0.95 降级标记）→②fire-pdf by-reference 异步→③fire-pdf inline（<30MB）→④RunPod MU OCR（<19MB）→⑤pdf-parse 磁盘直读兜底（onboarding/ONBOARDING.md L53；explain/03-PDF五级瀑布.md L5）。
- **transformer 栈 24 条目**：transformerStack（transformers/index.ts:622）从 deriveHTMLFromRawHTML 到 coerceFieldsToFormats（onboarding/ONBOARDING.md L57）。
- **NuQ 双后端路由**：FDB 后端八文件，keyspace tuple 前缀+flags 位掩码+sweeper 租约单例锁选主；nuq-router.ts:81 FDB 健康检查不过回落 PG——「读队列代码先读 router 再看两后端」（onboarding/ONBOARDING.md L59；CAPABILITY.md a2 L18；README.md L33）。
- **SSRF 双层防御**：第一层 dispatch 拦截器每跳拒私有 IP 字面量；第二层 attachSecurityCheck（safeFetch.ts:117-133）挂 connect 事件从 undici socket 取真实 remoteAddress 终裁——DNS rebinding 的 TOCTOU 窗口压到 socket 层（onboarding/ONBOARDING.md L71）。
- **Rust↔TS 跨语言契约**：native crate 经 napi-rs 导出 17 个 #[napi] 函数；crawler.rs:155"Keep in sync with getCrawlScope()"——改 crawl 边界语义必须两边同改；firebill 计费 FirebillLockResult 三态 locked/denied/unavailable（onboarding/ONBOARDING.md L77、L85）。

## 3 · 已知问题与边界
- **RabbitMQ 双角色易混**：NuQ 中是通知/预取传输非作业真源（50s 消息过期"DB 是真源消息只是提示"）；siem 的 RabbitMQ 才是审计真源（README.md L23）。
- **redis 三重叙事脱节**：目录名/app 名 firecrawl-dragonfly/实际引擎 redis:8.8.3；setValue/getValue 底层复用限流专用连接——文件名会误导（README.md L24；onboarding/ONBOARDING.md L105）。
- **mock 图谱孤岛**：mock.ts 位于生产树但 loadMocksDirPath 直指 __tests__/snips/mocks——消费者 *.test.ts 已裁、夹具保留（onboarding/ONBOARDING.md L107；README.md L26）。
- **go.mod replace 锚点不一致**：:6 require 已用新 fork 版，:23 replace 还指旧版且左侧模块名不在 require——死配置（onboarding/ONBOARDING.md L106）。
- **_FO 双拼写**：目录名用数字 0（lib/extract/fire-0/）函数后缀是字母 O——grep 易漏（onboarding/ONBOARDING.md L109）。
- **图谱与页数口径**：9 语言 SDK/siem/examples 及全部 *.test.ts 已裁——瀑布降级用例不在图谱内，评审回仓看 __tests__/snips/；DeepWiki 页数 INDEX「结构 72 页」vs REPOS.tsv 73，引言块采后者（onboarding/ONBOARDING.md L14、L112；讲透CrossBorder/firecrawl_firecrawl/deepwiki/INDEX.md L4）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透Understand队列/firecrawl/onboarding/ONBOARDING.md（8 节 63 锚） |
| 抓取主链路 | 同目录 explain/01-scrapeURL主编排.md、02-引擎瀑布.md |
| 队列系统 | 同目录 explain/05-NuQ队列系统.md、06-队列工作者群.md |
| PDF/安全 | 同目录 explain/03-PDF五级瀑布.md、07-威胁防护与安全.md |
| 可复用模式 | 同目录 CAPABILITY.md（25 条 a6/b5/c4/d4/e6）+CAPABILITY-SKILL-CANDIDATES.md |
| 章节全貌 | 讲透CrossBorder/firecrawl_firecrawl/deepwiki/INDEX.md（结构 72 页） |
| 图谱基线 | ONBOARDING 头 L3：commit 8e7e5887cfd69e1db2d3f16be22a642a02370aec、737 文件入谱（README.md L15） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透Understand队列/firecrawl/{README.md、onboarding/ONBOARDING.md、CAPABILITY.md、explain/02 与 03、05（节选）}；讲透CrossBorder/firecrawl_firecrawl/deepwiki/INDEX.md。共 7 件。图谱 meta.json 未在 kg_path 命中，基线取 ONBOARDING 头与 README 状态表。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `error.ts:868`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
