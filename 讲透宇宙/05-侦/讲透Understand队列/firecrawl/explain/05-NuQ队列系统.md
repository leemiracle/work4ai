# 05 · NuQ 队列系统：自研双后端与 FoundationDB keyspace 设计

## 角色定位

NuQ 是 firecrawl 为抓取作业自研的作业队列，替代了 BullMQ 在 scrape 主链路上的位置（BullMQ 仍在 `services/queue-service.ts:1` 服务 deep-research/llms-txt 等低流量队列）。双后端同接口：**PG+RabbitMQ 后端**（`services/worker/nuq.ts`，1783 行）——`pg.Pool`（`nuq.ts:15`，可接 pgbouncer transaction pooler）存作业表做持久真源，RabbitMQ 只做唤醒与预取传输；**FDB 后端**（`services/worker/nuq-fdb/`，八文件）——作业状态全部编入 FoundationDB 的有序 keyspace。`nuq-router.ts` 统一分流：新 crawl 由团队旗标 `TeamFlags.nuqFdb` 或 `NUQ_BACKEND=fdb` 决定走哪个后端（`nuq-router.ts:87-100`），FDB 健康检查（500ms 超时 + 60s 节流告警，`nuq-router.ts:62-80`）不过则回落 PG。读队列代码先读 router 再看两后端。

## 内部结构

### FDB 后端八文件

`keyspace.ts`（383 行）是数据模型核心：所有键活在 tuple 前缀 `("nuq", queueName)` 下（`:6`），计数器是 8 字节小端有符号整数、原子 ADD 更新（`:7`）。**分桶与散列**：`fnv1a`（`:100`）哈希出 `timeBucket`（默认 16 桶，`config.ts:379-382`）分散时间索引写热点；`teamPendingShard`（`:124`）刻意用 `/tq` 后缀做第二旋转，避免与 timeBucket 相关。键布局按实体分区：作业记录 `j/{id}/m|s|d|r|f`（meta/status/data 分块/returnvalue/失败原因，`:146-166`）、团队门 `t/{tid}/limit|active|q/...`（`:171-207`）、API-key 门 `k/{kid}/...`（`:209-229`）、crawl 组 `g/{gid}/meta|rem|q|jobs|done`（`:231-284`）、就绪分片 `r/{shard}/q/{priority}`（默认 2048 分片，`config.ts:371-374`；`:286-298`）、sweeper 拥有的时间索引 `lease|bto|delay|jexp|gexp`（`:300-348`）、盲置任务键 `task/gfin|gcancel|traise|kraise`（`:350-374`）与 `sweep/lock` 选主锁（`:375`）。**flags 位掩码**（`:21-28`）：`F_GATED=1`（占团队槽）到 `F_KEY_GATED=64`，一个数字编码作业占用哪些并发门，QueueEntry/JobMeta 共用。

`queue.ts`（1470 行）是队列本体。**FDB 10MB 事务上限驱动分块预算**（`:59-66`）：FoundationDB 限制单事务影响数据 10,000,000 字节（commit 才报 transaction_too_large），所以数据按 `DATA_CHUNK_BYTES=90KB` 切块（`chunkBuffer`，`:132`），入队批按 `ENQUEUE_BATCH_BYTE_BUDGET=750KB` 预算切事务、单作业上限 8MB、每事务至多 250 个作业——`estimateEnqueueAffectedBytes`（`:276`）把每个作业的所有键写入量预估出来再分批，让大 payload 不可能在 commit 时爆掉。**取作业与租约**：从就绪分片头弹出条目（`:700-712`），读 data 分块拼回 JSON（`:736-742`），然后 `lock = randomUUID()`、`exp = now + leaseMs` 写入状态与 lease 索引（`:753-758`）；`renewLock`（`:775`）只做盲写（clear 旧 lease 键+set 新键），正确性由 sweeper 校验 lock 值兜底。

`sweeper.ts`（681 行）是后台清道夫兼选主：`tryAcquireLock`（`:149-160`）用第一个队列 keyspace 上的租约单例锁（TTL 15 秒，`:49`）保证多副本只有一个在扫；`sweepOnce`（`:165-179`）每秒（`start(1000)`，`:181`）过九类扫描：lease 到期（`:211-304`，作业还 active 且 lock 匹配且未续期——stall 计数 <9 就**保槽重排**进就绪分片（`MAX_STALLS=9`，`ops.ts:28`；`pushReady`+`setStatusQueued`，`sweeper.ts:246-252`），达 9 次标 failed）、backlog 超时、延迟到期、组完成/取消任务、团队/key 配额提升任务、作业过期、组过期，外加外部槽位过期扫描。`ops.ts`（567 行）是事务原语库（pushReady/admitThroughTeamGate/releaseSlotsAndPromote——槽位释放时一比一内联提升 pending 队头，`:316-331` 注释）。`groups.ts` 管 crawl 组生命周期；`slots.ts`（`NuqFdbExternalSlots`，`:24`）让非队列占用量（同步 scrape、浏览器会话）共享同一套团队配额；`client.ts` 惰性 require foundationdb 模块（libfdb_c，`client.ts:8-17`，PG-only 部署不装客户端库也能启动），`setAPIVersion(720)`；`index.ts`（barrel，63 行）实例化 `scrapeQueueFdb`（"scrape" 队列 + `crawl_finished` 完成队列，`:21-30`）与 `getNuqFdbSweeper`（`:58-63`）。

### PG+RabbitMQ 后端

`nuq.ts`：作业表状态机 `queued/active/completed/failed/backlog`（`:19-24`），完成/失败是 `UPDATE ... WHERE id=$1 AND lock=$2`（`:1408-1412`，乐观锁）。**RabbitMQ 只当传输层不当真源**：完成通知走 `sendJobEnd`（`:394`）——`sendToQueue` 到监听方专属队列（`queueName.listen.{podName}-{uuid}`，exclusive+autoDelete+60s TTL，`:145-157`），correlationId 带 jobId；等结果的 API pod 用 `waitForJob`（`:1174`）挂监听器（`channel.prefetch(5)`，`:144`），没有 RabbitMQ 时降级 pg_notify LISTEN/NOTIFY（`jobFinish` 里 `pg_notify`，`:1422-1426`；listener `LISTEN`，`:290`）或纯轮询（`nuqWaitMode` 三态，`:1169-1171`）。**预取通道**是性能关键：`queueName.prefetch` quorum 队列（durable，x-max-length 20000，`:346-351`），worker 消费者提前把作业拉进内存（`nuq-prefetch-worker.ts` 的 `prefetchJobs` 循环），消息 `persistent: true` 且 `expiration: "50000"`——注释（`:427`）明说必须小于 1 分钟的 lock reaper 超时，把"消息已过期但 DB 还 active"的死区压到最小：**DB 是真源，消息只是提示**。

## 外部连接

上游：`services/queue-jobs.ts` 的入队函数经 router 分流；`main/runWebScraper.ts` 从队列取作业跑 scrapeURL（第 01 篇）。下游：PG（作业表 + pgbouncer）、RabbitMQ（listen/prefetch 两类队列）、FoundationDB（FDB 后端）。横向：`services/worker/team-semaphore.ts`（同步路径的团队并发与 external slots 对齐）、`lib/concurrency-queue-reconciler.ts`（对账器，第 06 篇）。健康面：`nuqHealthCheck`/`nuqFdbGetMetrics` 暴露给 worker 的 /metrics。

## 数据流

入队流（FDB）：作业 JSON → 90KB 分块 → 估算影响字节 → 按预算分批 → 每批一个事务（data 分块 + meta + 门控队列条目 + 计数器）。调度流：团队/key/crawl 三道门先排队（pending 队列按 priority+createdAt 排序）→ 配额放行进就绪分片 → worker 弹出+锁+租约 → active → 完成写 returnvalue 分块 + 释放槽位 → pending 队头内联提升。故障流：worker 死亡 → lease 到期 → sweeper 校验 lock → stall<9 保槽重排 / ≥9 判死。PG 后端同构但状态全在行里：`UPDATE WHERE lock` 是原子交接点，RabbitMQ 消息加速"作业就绪→worker 看见"与"完成→等待者知道"两段。

## 设计决策

**为什么不用 BullMQ 扛 scrape 主链路**（设计读法，证据在配置注释里）：BullMQ 的作业状态住在 Redis——内存上限约束队深、主从切换有丢失窗口，而抓取作业是计费单位（丢一个=用户少一条结果）。NuQ 把持久真源放 PG 行/FDB 键，Redis/RabbitMQ 退化为可丢的加速层：prefetch 消息 50 秒过期（小于锁收割超时）就是"消息可丢、DB 补齐"哲学的实例。**FDB 后端的存在理由**：就绪分片 + 时间桶 + 原子计数把热路径全压进 FDB 的单事务线性化里，PG 的行锁竞争和 vacumm 压力消失；10MB 事务上限反着驱动出分块预算设计。**位掩码 flags**：一个 int 编码"这作业占哪些门"，QueueEntry 与 meta 复用同一语义，sweeper 不用查第二张表。**盲写续约**：worker 续 lease 不做读校验（省一半事务），把校验责任推给 sweeper 的 lock 比对——吞吐与正确性分工。**内联提升**：槽位释放与 pending 提升同事务完成，杜绝"槽空了但没人补"的窗口。

## 新人提示

读 FDB 后端的顺序：`keyspace.ts` 全文（键布局是字典）→ `ops.ts` 原语 → `queue.ts` 的 take/renew → `sweeper.ts`。三个坑：①改 flags 位掩码要同时核 `keyspace.ts:21-28` 的注释语义（每个位声明它占哪个门）与 estimateEnqueueAffectedBytes 里的默认位组合（`queue.ts:296-303`，新作业默认七位全开）；②lease 索引键含过期时间戳，续约=clear 旧键+set 新键——直接 set 新键会留孤儿旧键让 sweeper 空转校验；③PG 后端的 `waitForJob` 有 listen/poll 双模式（`:1169`），自托管没配 RabbitMQ 时走轮询，延迟特征完全不同，性能对比测试先确认模式。FDB 分片数（2048）与桶数（16）是 `config.ts:371-382` 的部署参数，本地小集群可以调小但团队 pending 分片调大等于放弃严格优先序（配置注释自己警告了）。
