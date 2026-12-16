# 07 · mooncake-store 存储后端三线：文件 / NVMe io_uring / 分布式对象存储

## ① 角色定位

mooncake-store 的 master 与 client 之间隔着一条精心设计的缝隙——`StorageBackend`（数据放哪、怎么读写）与分配策略（放哪一段、放几副本）解耦。本篇讲的是缝隙以下的三条物理介质线：

1. **文件线**（file_storage + segment）：本地文件系统与共享内存段的 Mount/Unmount 生命周期，是默认后端，也是一切对比实验的基线。
2. **NVMe io_uring 线**（uring_file + nvme_kv/executor_io_uring）：单机本地 NVMe 的两条高速通道——普通文件的 `io_uring` 读，以及走 NVMe passthrough（`IORING_SETUP_SQE128`）的 KV 盘命令直通。
3. **分布式对象存储线**（kvcs / OSS / S3）：跨节点共享的冷层，把 KVCache 段当对象写进远端存储，用 V4 签名族打通公有云与自建 EFC 集群。

三线汇合点是 `storage_backend.cpp:6451` 的 `CreateStorageBackend` 工厂：`kBucket / kFilePerKey / kOffsetAllocator / kNvmeKv / kDistributed` 五分支（`storage_backend.cpp:6452-6539`），其中 `kDistributed` 再按 `fs_adapter_type` 细分为 posix / hf3fs / oss / s3 / kvcs（L6497-6532）。工厂返回 `shared_ptr`，上层 `FileStorage` 只认统一接口。

## ② 内部结构

**文件线**。`FileStorage`（`include/file_storage.h:18`）自身几乎不做 IO——`FileStorage::Init()`（`file_storage.cpp:192`）在启动时委托 `storage_backend_->Init()`（L199），把自己定位成"存储后端 + 段生命周期管理"的组合门面。段生命周期落在 `ScopedSegmentAccess`：`MountSegment`（`segment.cpp:167`）把客户端注册上来的 segment 接入本机视图（mmap 或 fd 表），`ReMountSegment`（L327）支持崩溃后重挂，`PrepareUnmountSegment`（`segment.cpp:452`）是两阶段卸载——先排空在途操作再摘除。NoF（no-fault file system）路径有一套独立的 `ScopedNoFSegmentAccess::MountSegment`（`segment.cpp:855`），与经典路径平行而非复用。文件线还有个易被忽视的守卫：`PromotionStateGuard`（`file_storage.cpp:1291`）用 RAII 包住"SSD→内存晋升"的状态一致性，构造时记录、析构时清理，杜绝晋升中断后条目卡在中间态。

**NVMe io_uring 线**。两个层次：
- `UringFile`（`include/file_interface.h:201`，实现全在 `src/uring_file.cpp`，整文件 1401 行被 `#ifdef USE_URING` 包裹）——普通文件的异步读写，`io_uring_prep_read_fixed`（`uring_file.cpp:326`）优先用 registered buffer 省去每次 pin 页的开销，无固定缓冲时回退裸 `io_uring_prep_read`（L329）。它与 `PosixFile`（`file_interface.h:173`）实现同一个 `StorageFile` 基类（L57），编译期由 `USE_URING` 决定 file_storage 实际走哪条。
- `SharedNvmeUringRing`（`executor_io_uring.cpp:72`）——NVMe KV 盘的 passthrough 通道。它是 thread_local 单例（`Instance()`，L88-95）：每线程一个 ring，深度变了就重建。内嵌 `BatchCommand` 结构（L73-82）携带 `nvme_uring_cmd` 加全套状态标记（submitted/completed/observed_result/mapped_error）。关键在 ring 参数：`IORING_SETUP_SQE128 | IORING_SETUP_CQE32`（L292）——NVMe uring_cmd 需要 128 字节 SQE，老内核头没有定义时用 `(1U << 10)` 回退定义（L17-18）。上层执行器 `NvmeKvIoUringExecutor`（L377）继承 `NvmeKvCommandExecutor`，把 KV 语义（put/get/delete batch）翻译成 passthrough 命令。

**分布式线**。`KvcsLowLevelDriver`（`kvcs_capi_driver.cpp:165`）是 KVCS SDK 的薄绑定：`kvcs_ll_create`（L183）建 client，`kvcs_ll_batch_put / batch_get_into / batch_delete`（L250/L297/L349）做批量 IO，EFC socket 由环境变量 `MOONCAKE_KVCS_EFC_SOCKET` 指定（L42）。头文件的钉版注释说清了绑定粒度："PR1 binds one Low-Level client to one validated EFC mountpoint"（`kvcs_capi_driver.h:13`）——一个 client 一个挂载点，不做多路复用。OSS 侧 `OssObjectStorageAdapter`（`oss_adapter.h:18`）直接继承 `ObjectStorageAdapter`，自带 libcurl 批量通道（每批独立 CURLM，`oss_adapter.h:105-107` 注释明确并发批不共享连接池）；S3 侧则走 `S3Helper` 包 AWS SDK（`s3_helper.cpp:96` 构造函数从 `S3ClientConfig::FromEnvironment()` 读全部 `MOONCAKE_AWS_*`）。

## ③ 外部连接

- 向上：三条线都终结于 `StorageBackend` 接口，被 master 的段分配器、client 的 Put/GetBatch（`file_storage.cpp:396`）与 eviction（`storage_backend.cpp:240` 的 `InitQuotaEvict`）统一消费。
- 向下：文件线依赖 POSIX 与可选 io_uring 系统调用；NVMe 线依赖内核 ≥5.19 的 uring_cmd 支持；kvcs 线 dlopen 外部 SDK（`kvcs_ll_*` 符号仓内无实体，静态分析不出边属预期）；OSS 线依赖 libcurl + OpenSSL HMAC；S3 线依赖 aws-sdk-cpp。
- 横向：`hf3fs` 适配器（L6499，`USE_3FS` 守卫）是 3FS 实验线；`rest_object_storage_adapter.h:27` 提供了 `RestObjectStorageAdapter` 共享引擎抽象 URL 构造与 curl 传输——但 OSS 适配器**没有**复用它（源码注释明示可后续迁移），这是当前代码里一处已知的技术债。

## ④ 数据流

以一次「KVCache 段落盘到 NVMe KV 盘、随后被晋升回内存」为例：

1. client 调 PutBatch → FileStorage 校验段归属 → NvmeKvStorageBackend（工厂 L6485 创建）。
2. `NvmeKvIoUringExecutor` 把对象编码为 KV 命令，打包进 `SharedNvmeUringRing::BatchCommand`，经 128 字节 SQE 提交 passthrough——内核驱动直接下发 NVMe 命令给盘，绕过块层。
3. CQE 回来后 `mapped_error` 置位，批量结果回填 client。
4. 命中热数据需要晋升时，`PromotionStateGuard` 先行接管状态（`file_storage.cpp:1371` 处使用点），文件线/对象线把数据读回，guard 析构保证无论成败状态机都回到一致态。
5. 若段来自 OSS 冷层：`OssObjectStorageAdapter::Get` 走 `Request()` → `PrepareRequest` 构 URL 与 `x-oss-*` 头 → `BuildAuthorization`（`oss_adapter.cpp:413`）生成 V4 签名。

## ⑤ 设计决策

- **工厂五分支而非继承树自描述**：后端选择集中在 `CreateStorageBackend` 一处 switch，代价是这个函数必须 include 所有后端头；换来的是加新后端（如 kvcs）只动一个文件加一个 case。
- **thread_local ring 而非全局 ring**：`SharedNvmeUringRing` 名字里有 Shared 却按线程隔离——锁竞争被彻底消除，代价是每线程一组 SQ/CQ 内存。对 store 这种"每 worker 独占 IO 线程"的模型是正确取舍。
- **passthrough 而非块设备读写**：KV 盘的语义是"带 key 的命令"，走块层要自己编布局；uring_cmd 直通让盘固件自己管 KV 索引，主机侧零元数据。
- **OSS 自带 curl 栈而不复用共享引擎**：`RestObjectStorageAdapter` 抽象的是 S3 风格 REST；OSS 的 V4 与 AWS V4 同形但不同魂——`OSS4-HMAC-SHA256` 签名串（`oss_adapter.cpp:433`）签的是 Content-Type/Content-MD5/`x-oss-*` 头（L426 注释），且支持 `UNSIGNED-PAYLOAD`（L472）。短期内双实现 duplicated，长期注释里留了迁移承诺。
- **checksum 模式可配**（`s3_helper.cpp:59-60`）：`when_required/when_supported` 直通 AWS SDK 枚举（L105-114），无效值 WARNING 降级而非失败——对象存储的兼容性配置错误不应阻断服务启动。
- **文件线保留 PosixFile 后门**：io_uring 需要新内核，生产环境长尾决定 `USE_URING` 必须可关。

## ⑥ 新人提示

1. 读 `CreateStorageBackend`（`storage_backend.cpp:6451`）是理解全图的最短路径——五分支对应五篇配置文档，先看分支再看实现。
2. `executor_io_uring.cpp` 与 `uring_file.cpp` 都整体包在条件编译里，IDE 静态分析经常给假阴性（图谱批分析时 tree-sitter 对这两文件零提取、全部手扫重建）；grep 行号请以 `#ifdef` 内实际代码为准。
3. 测试 KVCS 线需要真 EFC 挂载点，无 SDK 环境下工厂会落到 NOT_SUPPORTED（`kvcs_capi_driver.cpp:397` 降级工厂），CI 里只跑得了 kvcs 之外的线。
4. `SharedNvmeUringRing::Instance(queue_depth)` 换深度会静默重建 ring——在途命令必须先排空，调用方代码对此有隐式约定。
5. OSS 与 S3 的"V4 共用基座"说法要精确理解：共用的是**签名算法骨架**（HMAC-SHA256 派生链）与对象语义，不共用传输实现；写跨云逻辑时别假设两边 header 行为一致。
6. 段卸载永远走 `PrepareUnmountSegment` 两阶段，直接 Unmount 是 master 侧只为崩溃恢复保留的路径——新代码在 Unmount 里加副作用会在恢复路径上意外触发。
