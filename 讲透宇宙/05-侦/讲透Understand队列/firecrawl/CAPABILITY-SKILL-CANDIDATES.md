# firecrawl 技能候选（自评 9/10 直列）

> 用户令：处理仓库的目的=提升自己的能力；单仓完成即写技能候选节，自评 9/10 的模式直接列完整配方。
> 源账：CAPABILITY.md 25 条；本文取 9 条成卡直列，8/10 观察留档。全部锚证 2026-11-21 现场重核（commit 8e7e588）。
> 总落点建议：firecrawl 是「抓取/取数平台工程」的富矿，若建新 skill `scraping-platform-engineering`，条目 1/2/5/7 是骨架章节；否则按下述各自落点分流进现有体系。

## 9/10 直列

### 1. SSRF 双层防御配方（源自 a4）
- **完整配方**：①拦截器层——dispatch 前查 origin hostname，私网 IP 字面量（`ipaddr.js range() !== "unicast"`）或 localhost 变体直接抛 `InsecureConnectionError`，与 `interceptors.redirect` compose 保证**每一跳重查**；②socket 层——监听 agent `connect` 事件，用 Symbol 从 undici Client 内部取真 socket，`remoteAddress` 命中私网就 `socket.destroy(err)`，用**实际对端地址**在连接建立后终裁（掐死 DNS rebinding 的 TOCTOU 窗口）；③边界记账——配了正向代理时 socket 层看不到目的地，第一层成为唯一本地防线，要在注释里钉死。豁免开关（ALLOW_LOCAL_WEBHOOKS）两层都看。
- **为什么 9/10**：名字检查与连接时点检查的双层结构是 SSRF 防御的完备形态，`safeFetch.ts:40-58/:113-133` 给出 undici 生态下可直接照抄的实现（含 Symbol 取内部 socket 的技巧）；一切出站网关通用。
- **落点**：security-auditor agent 的 SSRF 审计 checklist+未来 web-fetch 安全 skill 章节。

### 2. canonicalize 同源性防线（源自 a5）
- **完整配方**：①裁决函数与条目存储**共用同一个规范化管线**（反复 unescape 定上限轮数→去首尾点/折叠连续点→小写→IP 归一→转义重编码）；②IP 归一覆盖 1-4 段、每段十进制/八进制/十六进制、最后一段填满剩余字节；③规则对着权威测试向量验证（Google Web Risk 公开向量），改动必跑；④对抗输入设上界（1024 轮 unescape）。
- **为什么 9/10**："a blacklist entry for 195.127.0.11 is not bypassed by http://3279880203/"（`verdict.ts:8-11`）一句话讲清整类绕过；双侧同函数是不变式级设计，任何字符串判等场景即插即用。
- **落点**：与条目 1 同宿主（安全 skill「规范化」章）；也适用于去重键/计费归因评审。

### 3. fail-open vs fail-closed 决策卡（源自 b2）
- **完整配方**：给每个外部依赖面问一句——"它答不上来时，错放和错杀哪个伤害不可逆？"throttle/限流类：失败=暂时不限，可接受（`api-key-concurrency.ts:15-17` 注释原文"this is a throttle, not a security boundary"→fail-open 返回 null）；安全边界/合规面：不可验证的请求绝不能溜过（`ip-restriction.ts:136-144`→fail-closed 500）；计费授权：不把供应商 outage 变成客户 outage（`shared.ts:215-222` null→Infinity）；计费资源预算：缓存形同虚设的伤害不可逆（`refresh-budget.ts:5-13`→fail-closed 回缓存）。
- **为什么 9/10**：四对镜像同仓互证，判据一句话可执行（伤害可逆性），适用于一切网关/中间件/风控的失败语义评审——这是比"背最佳实践"高一个层级的判断力。
- **落点**：ai-mentor 工程方案评审 arsenal；repo-scan/security-review 的审查问句。

### 4. FF1 格式保留加密配方（源自 c1）
- **完整配方**：结构化小整数（60bit：IPv4 32+surface 2+reason 3+23 恒零校验位）→写成 12 个 radix-32 数字→NIST SP 800-38G FF1（AES-128，tweak 固定 ASCII 串）加密→密文仍是 12 个 Crockford base32 字符。校验位解密恒零=合法性判据（伪造 ~1/8.4M）；密钥轮换第一把加密、解密逐个试；服务端零存储。`keyless-signup-link.ts:112` 起手写 FF1 本体，零依赖。
- **为什么 9/10**：完整可抄（设计注释 `:13-29` 把位布局/参数/轮换全钉死），解决"AES+base64 让 URL 变形"的真实痛点；对邀请链接/短 token/携带上下文的 slug 场景是唯一正解。
- **落点**：独立武器库配方卡（ai-mentor arsenal）。

### 5. 持久化队列设计模式卡（源自 a2/a6 合并）
- **完整配方**：①先问"作业即钱吗"——是则状态放 DB（PG 行/FDB 键）做真源，消息层全部可丢；②消息过期时间掐在 DB 侧兜底醒来之前（`expiration 50000 < lock reaper 1min`）；③积压要硬上界（quorum 队列 `x-max-length` drop-head）；④FDB keyspace 即数据模型：tuple 前缀分区+flags 位掩码编码并发门+哈希双旋转散列防索引热点相关+存储引擎事务上限（10MB）反向驱动分块预算（90KB/批 750KB）；⑤租约+sweeper：lease 盲写续约、选主单例锁、stall 计数保槽重排（<9 次不丢配额）；⑥健康检查不过自动回落旧后端。
- **为什么 9/10**：BullMQ→自研 NuQ 的完整替代论证+双后端同接口迁移路径都在仓里（`siem/transport.ts:1-13` 选型三问+`nuq.ts`/`nuq-fdb/` 全套实现），是"队列即状态机"的最完整单仓教材。
- **落点**：新 skill `scraping-platform-engineering` 队列章；短期先入武器库。

### 6. 设计论证注释考古读法（源自 d2）
- **完整配方**：读成熟仓时把注释按五类收集——论证类（为什么选 X 不选 Y）、被拒替代类、不变量类、事故复盘类、时序约束类；每则注释回锚行号归档，重建决策树而不读 Git 历史。本仓六则示范：哈希反相关（keyspace.ts:124-126）/CPU 密集扔线程池（pdf.rs:47-50）/fail-loud 不变量（engines/index.ts:762-773）/存储上限驱动分块（queue.ts:59-63）/传递依赖钉版（Cargo.toml:30-31）/遍历序不变量（images.ts:68-71）。
- **为什么 9/10**：注释密度=决策密度是可操作的读码策略，六则全部现场锚证可复核；反向也定义了写注释的标准（写为什么不写是什么）。
- **落点**：repo-scan skill 读码方法论章+understand 流水线 explain 派发模板条款。

### 7. 截断交接双窗口续接验证（源自 a3）
- **完整配方**：判定截断=字节数<声明的 Content-Length，或尾窗（规范保证位 1024B×4 余量）内无 EOF 标记；恢复=整文件重直连下载（不做 Range 续传——那要求服务器与中间代理都配合）+**双窗口字节证明**：新副本在旧文件头 64KB 与尾 4KB 两窗口逐字节一致才算同一文件的更长版本（拒绝 A/B 变体/无 cookie 页/区域变体）；代理/地理位置路径禁止重取（会离开原网络路径）；灰度百分比控暴露面。
- **为什么 9/10**：`truncatedHandoff.ts:11-13/:41/:83-89/:117-124` 把判定、恢复、反例、禁区、灰度五要素全部注释钉死，是文件完整性验证的教科书实现；agent 产物交接/断点重取直接复用。
- **落点**：武器库（文件完整性验证配方）。

### 8. 引擎竞速瀑布骨架（源自 a1）
- **完整配方**：①错误分类法先行——41 类错误分两轨（可透传 TransportableError vs 纯内部信号裸 Error），降级触发器本身是一个信号类（WaterfallNextEngineSignal）；②每引擎配 MRT（最大合理时间），到点未出结果不杀它、直接把下一引擎拉进来并行竞速（Promise.race）；③赢家确定后 snipe-abort 全部输家；④终态错误查表原样上抛、其余过滤该引擎继续；⑤重试是 feature 协商（AddFeatureError 带新旗标+预取文件重跑），预算由独立 tracker 管控。
- **为什么 9/10**：scrapeURL/index.ts:850-1313 的 Loop 是"竞速降级"的工业级实现，错误即协议的架构让 2000 行编排可维护；多模型 fallback/多 CDN/多数据源场景同构。
- **落点**：新 skill `scraping-platform-engineering` 调度章；agent 多后端路由设计参考。

### 9. 多异构存储单通道物化（源自 b3）
- **完整配方**：生产者只写一条发布/订阅通道且**发布即记录源**（发布失败=调用失败，不吞）；异构存储全在下游由管道物化；重试双投交给消费端按业务键去重（ClickHouse 按 row id）；出库前统一清理一次使两仓拿到相同字节（先 redact 后 sanitize 顺序钉死——顺序反了凭据会在错误路径漏出）。
- **为什么 9/10**：`log_job.ts:400-411`+`sanitize.ts:1-6` 把"消费者多样性"问题（PG 拒 NUL vs ClickPipes 拒孤代理）压成生产者侧一次清理，是日志/审计/CDC 管线的标准解法，注释把两仓分歧写成了文档。
- **落点**：武器库（可观测管线配方）；与 ai-deployment 的日志架构章互引。

## 8/10 观察（未达直列，留档）

- **三代 API sunset 治理**（b4）：RFC 8594/9745/8288 标准头三通道+surface 聚合+roundtrip 防假日期，配方完整；差在适用面窄（要有多代 API 的产品才用得上），留档待遇到 API 治理任务时取出。
- **错误分类法先行读法**（d1）：与条目 8 是一体两面（读法 vs 建法），骨架卡已含，单列增量有限。
- **事故复盘入注**（d3）：firebill 2100 次误告警注释是好案例，但作为"方法"一页纸可讲完，并入 practice-methodology 失败归因纪律即可。
- **时序约束钉版进构建脚本**（d4）：initdb 前 sed conf.sample 的解法漂亮，但属于"遇到才知道"型知识，留作 Docker 构建排查时的检索锚。
- **v1v2 副本两形态判别**（e1）：diff 定形态（1 行差异=拷贝型两边改，百行差异=分叉型判范围）是敏锐观察，通用性依赖多版本维护场景。
- **花括号配平函数边界实测**（c3）：understand 流水线内部工具方法，应固化进 explain 派发模板而非独立卡（本轮已验证与写手口径 146/464/751 吻合）。
- **巨表甄别逻辑密度判据**（c4）：22429 行价格快照的"数据资产 vs 设计灾难"三问有价值，但需要更多仓样本才能升格为卡。
- **mock 夹具孤岛+fn:/cls: 前缀坑**（e4/e6）：两者都是 understand 流水线结构性坑——前者进裁剪清单设计考量，后者（2246 函数节点仅 200 calls 边的症状判别法）应进 DISPATCH-TEMPLATE 硬条款+merge 后健康检查，属流水线工具修复项而非个人能力卡。

## 汇报线

九条 9/10 候选已给完整配方与落点（新 skill 候选 `scraping-platform-engineering` 吸收 1/2/5/8，其余分流 security-auditor/repo-scan/ai-mentor arsenal）；CAPABILITY.md 是完整五类 25 条底账。
