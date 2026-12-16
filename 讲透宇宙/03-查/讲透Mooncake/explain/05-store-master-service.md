# 05 MasterService：准入、复制与驱逐的元数据大脑 + HA 热备

对应文件：`mooncake-store/src/master_service.cpp`（11763 行）+ `include/master_service.h` + `src/hot_standby_service.cpp`（1378 行）。任务书所称 "PutBatch 协议"在代码中实为 **PutStart/PutEnd/PutRevoke 三段协议 + BatchPutEnd/BatchUpsertStart 批变体**（master_service.h:429-530），无名为 PutBatch 的 RPC——按实证口径写作。

## 一、角色定位

MasterService 是 mooncake-store 集群的**单点元数据大脑**：不存任何 KV 数据本体，只管三件事——**准入**（PutStart 判定配额与容量、挑副本落点）、**复制编排**（PutEnd 定稿、Copy/Move/Offload 任务、DFS/NoF 多级副本）、**驱逐**（内存→KVCS DFS→NoF 三级水位淘汰）。外加 soft-pin 管理、权重（weight）组管理、KV 事件发布、客户端存活监控、HA standby 恢复。图谱摘要列出的职责清单与之吻合。它运行在 master 进程内，经 rpc_service 暴露给 TransferEngine 客户端（DummyClient 的 batch_put_from 系列即其消费者，dummy_client.cpp:1710）。

## 二、内部结构

文件头 157-423 行是一个精心的**驱逐子系统嵌套类**：`MemoryEviction::Policy`（:163，eviction::EvictionPolicy 实现——受管权重组跳过、soft-pin 活跃时非 fallback 轮推迟）、`ImmediateReclaimer`（:216，当场摘副本+记账）、`OpLogReclaimer`（:259，HA 强一致：先记 OpLog 再标 REMOVED，durable 后才真释放——注释明言"records the object as it will be once the replicas are gone"）、`OffloadQueue`（:330）、`KvEventObserver`（:348）。驱逐三职责在此一层成型。后台线程族：EvictionThreadFunc（:9429）、TaskCleanupThreadFunc（:2678）、WeightReconciliationThreadFunc（:2711）、ClientMonitorFunc（:9987，客户端 TTL）、NofHeartbeatThreadFunc（:10160）、JobDispatchThreadFunc（:11136，drain 任务）。

**锁序是全文件的宪法**：master_service.h:85-103 写死七级顺序（session registry → 准入令牌 → master_state_mutex_ → namespace 单键 → recompute lock → quota 分片/segment_mutex_ → soft-pin 索引），并规定需要 quota 锁与 master_state 锁的路径必须先拿前者。

## 三、外部连接

上承 rpc_service/http_metadata_server（setHttpMetadataServer，:11372）；元数据落地 master_store_backend（etcd 或内存）；数据面完全外置——副本搬运由客户端按 descriptor 走 TransferEngine；KV 事件经 KvEventPublisher 发布（PublishKvStored :11245 / PublishKvRemoved :11285 / PublishKvRemovedAfterEvict :11299）；OpLog 由 OrderedOpLogWriter 批量持久化供 standby 复制。权重线（weight_manager_）对接模型权重分层驻留。

## 四、数据流：Put 三段协议与驱逐回路

**PutStart**（:5265-5348）：PrepareWriteStart 校验参数并做 writer_host 归属；受管权重组先拿组锁拒绝并发变更（:5276-5285）；admit 闭包内 shared_lock(master_state) → MetadataAccessorRW 以 CreateKey 模式持键 → `Grow(0)` 租户配额检查 → CleanupStaleBeforeWrite 清理残局 → **若对象已发布且有完成副本，直接拒绝并顺手授读租约**（:5303-5314，注释点破语义："A put of what the store already holds is a read of it"——写意图被当作 LRU 亲和信号）；陈旧 processing 副本摘下进 discarded_replicas_ 定时释放（:5323-5331），开 OpLog 时先持久化 REMOVE（PersistRemoveForHA，:5316-5322）；最后 AllocateAndInsertMetadata 选段插元数据返回副本 descriptor（客户端据此自行传数据）。外层 AdmitWithDfsRecovery（:5343）兜住 DFS 桶耗尽的恢复重试。**PutEnd**（:5350-）：校验 client_id 归属（:5363-5367）、按 replica_type 过滤目标副本、清 PROCESSING 标记；幂等重试仅在"目标副本全部 COMPLETE"时当 no-op（:5388-5394 注释）。**BatchPutEnd**（:5783）循环单键版，专供 batch_put_from 批量定稿。整条链路"master 只动元数据、数据面旁路"——master 永不成带宽瓶颈。

**驱逐回路**：EvictionThreadFunc 周期触发，按 watermark 生成候选 → Policy.Decide 出 plan → 按 HA 开启选 Immediate/OpLog Reclaimer → 需要下刷的进 OffloadQueue 转 DFS 副本；BatchEvict（:9796）与 NoFBatchEvict（:9837）是按比例的批量入口；KvEventObserver 把被逐键发布给订阅方（如训练侧缓存失效）。

**HA 热备**（hot_standby_service.cpp）：Start（:64）走显式状态机（StandbyEvent::START/CONNECTED/FATAL_ERROR，:106-146）→ PrepareBootstrapBaselineLocked（:171）三选一基线：本地有可恢复序号则续传、有快照 provider 则拉 BatchOpLog 快照、否则全量——"Discarding local metadata without recoverable sequence boundary"（:179-184）防脏基线；StartOplogFollowingLocked（:279）起 ReplicationLoop + VerificationLoop 双线程（:304-307）跟随 OpLog 应用；晋升前 FinalCatchUpForPromotionLocked（:495）停写追平；IsReadyForPromotion（:466）暴露就绪度；PreservePromotionBaseline（:632）保留晋升游标支持 standby 重启续跑。

## 五、设计决策

- **元数据/数据面分离**：master 每键只做 O(1) 决策，扩副本的带宽成本由客户端承担——这是 mooncake 万兆集群准入吞吐的前提，也把一致性责任压缩到单点（故有 HA 线）。
- **两段式 Reclaimer**：驱逐是否过 OpLog 由 HA 强一致需求决定，单机部署零 OpLog 开销——一致性级别成为部署期选项而非架构常数。
- **写即读信号**：重复 Put 授读租约这类小设计，把 KV cache 语义（写者=最近使用者）织入准入路径。
- 批判点：11763 行单文件 + 七级锁序说明复杂度已到极限，PutStart 内嵌 lambda 持锁跨越数十行，新人极易在中间插入新调用破坏锁序；RPC 批接口（BatchPutEnd）与单键接口语义有细微差（replica_type 默认 ALL），混用易踩幂等边界。

## 六、新人提示

改任何加锁代码前先把 master_service.h:85-103 的锁序抄在手边，review 时机械对照。追 Put 失败先分清错误来自哪段：INVALID_PARAMS 在 PrepareWriteStart、OBJECT_ALREADY_EXISTS 在已发布分支（且注意它带了读租约副作用）、UNAVAILABLE_IN_CURRENT_STATUS 多为权重组锁。读驱逐代码先理解 Candidate/Plan/Effect 三值结构与 SkipReason 语义（kSoftPinned/kDeferred 是推迟不是拒绝）。standby 排障看 GetSyncStatus（:435）与 HAMetricManager 指标，序号对不上先查 MarkAppliedCursorForRestart（:608）。BatchPutEnd 的返回向量与输入等长、逐键独立成败，别当事务用。
