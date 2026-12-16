# 06 mooncake-store 内存分配器族：CacheLib 血统、Offset Allocator 与 pinned 缓冲池

对应文件：`mooncake-store/include/allocator.h`（482 行）+ `src/allocator.cpp`（741 行）+ `include/offset_allocator/offset_allocator.h`（src/offset_allocator.cpp 移植实现）+ `include/cachelib_memory_allocator/`（facebook 移植）+ `include/pinned_buffer_pool.h`。

## 一、角色定位

分配器族回答一个问题：**master 批准了副本，字节落在哪**。`BufferAllocatorBase`（allocator.h:181）是虚基类，每个已挂载 segment 背后一个分配器实例；`AllocatedBuffer`（allocator.h:77）是其 RAII 产物，携偏移、协议与端点信息，PutStart 的 AllocateAndInsertMetadata 最终就是在这些分配器上 carve 出副本描述符。三条实现线各有血统：**CachelibBufferAllocator** 移植自 Facebook CacheLib 的 slab 分配器（`namespace facebook::cachelib`，MemoryAllocator.h:27-28），**OffsetBufferAllocator** 移植自 Sebastian Aaltonen 2023 的 MIT offset allocator（offset_allocator.h:3-4 版权声明），**PinnedBufferPool** 是自研的宿主锁页缓冲复用池。图谱摘要同样强调"cachelib facebook 移植溯源/offset allocator MIT 移植"。

## 二、内部结构

**AllocatedBuffer**：持有 `weak_ptr<BufferAllocatorBase>`（allocator.h:159）而非强引用——分配器可先于缓冲消亡，`isAllocatorValid/isAvailable` 分别对应"资源仍有效"与"仍在服务"两级判定（:105-115）。`SegmentLifetime`（:57）绑定客户端会话化身（incarnation），注释区分"SUSPECTED 会话保留资源供恢复"与"是否接受新分配"两个正交维度。可序列化 Descriptor 用 YLT_REFL 反射四字段（size/地址/协议/端点，:146-153），`change_to_cxl()`（:155）支持注册后改走 CXL 语义。`offset_handle_`（:170）是 OffsetAllocator 的 RAII 释放句柄可选槽。

**CachelibBufferAllocator**（allocator.h:305）：Create() 工厂强制 base 与 size 按 slab 大小对齐（文档示例写明 4MB 对齐与反例，:288-304）。内部委托 `facebook::cachelib::MemoryAllocator`，slab 体系完整保留——kNumSlabBits=24 即 16MB 一 slab、kMinAllocSize=2^6=64B（Slab.h:82-88），AllocationClass/MemoryPool/MemoryPoolManager 分层照旧。移植做了**去 folly 化**：仓里带着 `fake_include/folly/` 与 `include/fmt/` 的替身头（file 节点清单可证），把 folly 依赖降到最小。其 getLargestFreeRegion 返回 kAllocatorUnknownFreeSpace（"approximation"，:337-347）——slab 内碎片不可精确回答，索性永远参与候选。

**OffsetBufferAllocator**（allocator.h:389）：包装 `offset_allocator::OffsetAllocator`。底层是 **两层 bin + 位图索引**的区间分配器：NUM_TOP_BINS=32 个顶层位图字、每字管 8 个叶子 bin（BINS_PER_LEAF=8，TOP_BINS_INDEX_SHIFT=3），共 256 个按 2 的幂分级的大小类（offset_allocator.h:27-31）；每个叶子 bin 内是成对红黑树节点数组。allocate/free O(log n)。OffsetAllocation 的 NO_SPACE=0xffffffff 哨兵（:35-37），真偏移可超 uint32 故 getOffset 转 uint64（:44-46）；RAII 句柄 OffsetAllocationHandle（:63）。它如实回答 getLargestFreeRegion——这是 master 过滤候选段时两种分配器的关键行为差。恢复线 ImportOffsetBufferAllocator（allocator.h:441-448 起）从 LiveAllocation 清单重建分配器与缓冲，供 standby/重启重放。

**PinnedBufferPool**（pinned_buffer_pool.h:25）：锁页宿主内存复用池，kDefaultMaxPoolSize=32（:27）封顶防锁页膨胀——池满时 Release 直接 free 不缓存（:21-23 注释）。Buffer 结构三态：pinned 宿主缓冲、pageable 退化缓冲（`Buffer::Pageable`，:44，无加速器上下文时用）、共享的 data/capacity 视图；Acquire（:77）按尺寸取或新配。头注释点明动机：pinned 内存 D2H 带宽较分页内存高 10-100 倍（图谱摘要同口径），实际分配委托 AcceleratorDevice 平台层。

## 三、外部连接

上游：MasterService 的 segment 挂载线（MountSegment→分配器注册，SegmentAllocatorRegistration/SegmentLifetime 携手）、驱逐释放线（Reclaimer 摘副本即 deallocate）。下游：`AttachUsageTracker`（allocator.h:233）把分配器接入 StorageUsageTracker 域用量记账（挂载前一次性注册、RAII 释放）；descriptor 流向客户端与 TransferEngine（协议/端点字段即选路输入，见第 02 篇）。DummyBufferAllocator（:258）是第四个实现：不分配任何内存，只为 standby 晋升保住元数据端点信息——"replicas constructed from this allocator are invalid for actual I/O"（:254-257 注释）。工厂函数 CreateBufferAllocator 按 BufferAllocatorType 分发（:452-456）。

## 四、数据流：一次副本分配到归还

PutStart→AllocateAndInsertMetadata 调 `allocate(size)`（allocator.cpp:280 起 Cachelib 版）：按副本类型走 MasterMetricManager 记账（inc_allocated_mem_size/nof_size，allocator.cpp:271-275），Cachelib 路径按 padding_size 向 pool 要槽（:286）；Offset 路径返回的 OffsetAllocation 被包成 OffsetAllocationHandle 塞进 AllocatedBuffer。缓冲 get_descriptor() 序列化给客户端，客户端直接向 buffer_address+协议端点发起传输。归还走 AllocatedBuffer 析构：allocator.cpp:102-107 显示析构时调 `alloc->deallocate(this)` 并 VLOG 用量。段卸载/客户端掉线时 SegmentLifetime 失效，缓冲的 isAvailable 转 false，驱逐线随后统一收尸。

## 五、设计决策

- **双分配器并存而非择一**：CacheLib slab 换内部碎片可忽略外部碎片（长生命周期 KV cache 的老问题），但答不出最大空洞；offset allocator 精确但大小类对齐有内部碎片。master 的候选过滤因此拿两种语义（kAllocatorUnknownFreeSpace vs 真值）——用类型系统而非运行时探测暴露这一差异，诚实。
- **血统明码标价**：两个移植都保留上游命名空间与版权头，fake_include 替换 folly 依赖而非 fork 重写，升级可 diff。
- **弱引用 + 会话化身**：AllocatedBuffer 用 weak_ptr 与 SegmentLifetime 双保险，把"分配器对象存活"与"客户端会话服务中"拆开，正是 master 重挂载/standby 晋升场景需要的细粒度。
- 批判点：SimpleAllocator（allocator.h:462）仍直接持有 facebook MemoryAllocator 成员，与 CachelibBufferAllocator 职责重叠，属于演进残留；AllocatorType 的选择散在配置层，段类型与分配器类型可错配（靠 Create 校验兜底）。

## 六、新人提示

对齐错误是最常见坑：Create() 的 INVALID_PARAMS 几乎都是 base 未按 16MB slab 对齐（allocator.h:288-304 的示例先抄一遍）。排查"副本可见但传不动"先查 AllocatedBuffer.isAvailable——SegmentLifetime 挂了而分配器健在是常态。读 offset_allocator 时注意它用"节点索引数组 + 成对红黑树"的经典技巧，NodeIndex 即数组下标，别按指针理解；NO_SPACE 与 0 偏移的区分靠 isNoSpace() 而非判零。standby 恢复相关改动先读 ImportOffsetBufferAllocator 的注释（"No state is exposed on validation or allocation failure"，allocator.h:446-448）——失败即整体放弃，没有部分恢复。锁页池调优看 Release 时池满直接 free 的行为，别假设缓冲总被复用。
