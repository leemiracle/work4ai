# 08 · mooncake-store-rs：C++ 服务的 Rust 重写线

## ① 角色定位

mooncake-store-rs 是经典 C++ mooncake-store 的**同语义重写**，不是替代演练：同一套协议（store_c C ABI）、同一批后端（经典 TE / tent 传输）、同一个 Python 包面（`mooncake.store.rs`），但用 Rust 的类型系统重做控制面。它存在的理由写在 crate 分工里——C++ 线的历史包袱（巨类、手工内存）在 Rust 侧被拆成 **route（路由）/ core（域模型）/ metadata（元数据后端）/ runtime（服务运行时）/ client（数据面引擎）** 五个 crate，每个 crate 有清晰的唯一职责。例如 `mooncake-store-core/src/traits.rs` 的 `MetadataBackend` trait 是元数据层的唯一抽象，Redis/etcd 后端与测试替身都实现它——这在 C++ 侧是靠约定而非编译器保证的。

与 C++ 线的关系是"双实现等价性验证"：e2e 脚本用同一份 pytest、仅靠 `MOONCAKE_STORE_BACKEND` 环境变量切换后端做 A/B 对拍。写本文时口径要钉死：store-rs 的数据面主力 `extent_store_engine.rs` 有 6480 行，比 C++ 侧对应物更激进地内联了 io_uring、mmap 缓存与 packed 编码。

## ② 内部结构

**route crate——directory.rs 与 DeleteMarker**。`mesh/directory.rs`（3943 行）是路由层的心脏，三段分界清晰：生产码到 L2140，之后是 `#[cfg(test)] mod owner_page_contract_tests`（L2142 起）等两组契约/快照测试。全局版本规则由 `value_from_authority_record`（L109）实现：权威记录里的 `delete_version` 被映射为 `RouteAuthorityValue::DeleteMarker`（L119），**活路由仅在版本严格高于删除标记时可见**。这条规则在 `mesh/read_repair.rs` 的读修复冲突消解中被再次钉死：同版本的 `(existing, DeleteMarker)` 无条件覆盖（L111-113），而 `(DeleteMarker, Route)` 分支是空的（L117）——同版本下删除标记胜，防止已删对象借旧路由复活。两处代码合起来构成"防复活"的双保险：目录层版本比较 + 修复层冲突规则。

**core crate——ObjectKey 百分号编码**。`core/src/route.rs` 的 `encode_key_component`（L45）对非默认作用域的 key 成分做全量百分号编码（L54 写 `%{byte:02X}`），组合出三段式（tenant+key，L27-28）或四段式（tenant+domain+object_set+key，L33-36）存储键。效果：任何 URI 形 checkpoint 名、带 `::` 或 `/` 的键都不会撞分隔语义——编码是成分级的，解码不需要逃逸歧义。

**metadata crate——单槽与 Lua 原子分配**。`keyspace.rs` 的文件头注释钉版了硬前提：所有生成的 Redis 键内嵌 `{prefix}` hash-tag，使同 keyspace 落同一 Redis Cluster 槽（L9-10 注释，L26 `slot_tag = format!("{{{raw_prefix}}}")`）——这是 Lua 多键原子性的前提，Redis Cluster 跨槽脚本会被拒绝。`redis_backend.rs` 的 `ALLOCATE_CLIENT_LEASE_SCRIPT`（L309）就是那个多键脚本：**KEYS[1]-KEYS[6] 共六个键**（lease_key_prefix / by_stable_index / hwm_key / global_index / expiry_index / stable_key，L310-315）在一段 Lua 内完成"活跃 epoch 扫描（SMEMBERS+HGET，L329-343）→ HWM 取 max（L345-354）→ new_epoch = floor+1（L355）→ 六键联写（HSET/PEXPIRE/SADD/SADD/SET/ZADD，L361-369）"的客户端租约原子分配。顺带甄别：交接口径里"五键联写"与源码不符——实际是六键，ZADD 的 expiry_index 是第六参与者。epoch 单调契约（活跃+历史高水位取 max+1）写在 `core/traits.rs` 的 `MetadataBackend::allocate_client_lease` 文档注释里，etcd 后端（`etcd_backend.rs`，生产/测试分界 L2638）与内存后端（`in_memory.rs`，分界 L1308）共享同一组语义测试名。

**runtime crate——健康通道与 hot_cache 代次**。`dispatcher.rs` 把 `HealthChannel` 作为独立字段（L156/L167），心跳循环 `start_heartbeat_loop`（L305）与状态发布 `run_health_update`（L979）/`health_publisher`（L994）走专属通道，多个 `does_not_block_shared_requests` 测试钉版"心跳/状态更新不与共享请求争锁"。`hot_cache.rs` 的 `CacheBlock`（L109-114）带 `generation` 计数，`acquire`（L185-198）把当前代次拷进 `HotCacheHandle`（L32-37，含 block_id/generation/offset/len）——块被逐出复用后 generation 递增，旧句柄拿代次比对即失配，防的是 ABA：句柄还指向同一 block_id，但内容早已换人。配置全走环境变量（`MC_STORE_LOCAL_HOT_CACHE_SIZE` 等，L11-13），默认块 16MiB（L14）。

**cold_tier——include!() 架构**。`state_core.rs:3` `include!("cold_tier_state.rs")`、admin 的 `http.rs:260` `include!("cold_tier_http.rs")`——冷分层逻辑以文本包含方式并入宿主编译单元，而非独立 mod。这带来两个后果：scanner 对被包含文件的 use 导入解析为空（同模块作用域），以及 `state_adapters.rs` 能给外部 crate 类型 `impl mooncake_store_route::{...}`——孤儿规则下的同 crate 内聚手法。

**client crate——extent_store_engine**。6480 行的数据面引擎：`ExtentStoreEngine`（L160）持 `ExtentStoreMmapCache`（L167），`ExtentStoreEngineInner`（L875）管理 `packed_blocks: BTreeMap<(u64,u64), PackedBlockLiveState>`（L895）的 packed 布局活跃状态，读路径直接 `libc::mmap`（L1008），mmap 上限按段数（默认 256，L963）与字节双维度限制，指标面把 mmap 命中/失败/pinned 回退全数打点（L580-588）。

## ③ 外部连接

- 向下：`mooncake-store-rs-transport-sys` 经 dlopen/静态双模式桥接 C++ 传输引擎（classic_shim.cc / tent_shim.cc）；`mooncake-store-rs-metadata` 连 Redis/etcd。
- 向上：`mooncake-store-py`（PyO3，python.rs 4359 行）把 runtime 暴露给 Python；`mooncake-store-rs-admin` 提供 HTTP 管理面（不用任何框架，route_request match 表驱动）。
- 横向：与 C++ mooncake-store 共享 store_c 协议与同一批 e2e 脚本；`mooncake-store-rs-tensor` 处理张量分片元数据（repr(C) 裸字节重解释，WIRE_SIZE=304 有测试钉死）。

## ④ 数据流

以一次"客户端注册→写对象→读修复"为例：

1. client 启动：runtime 经 `ALLOCATE_CLIENT_LEASE_SCRIPT` 六键联写拿到单调 epoch 的租约，心跳循环开始向 HealthChannel 定期续租。
2. 写路径：`extent_store_engine` 把对象按 packed 布局压进 extent，选择 mmap（热）或 io_uring 直写（冷）落盘；控制面把路由记录写进 metadata 后端。
3. 其他副本的读视图过期时，read_repair 拉取权威记录，`value_from_authority_record` 按版本规则裁决可见性；同版本 Route 与 DeleteMarker 相遇，删除标记无条件胜（read_repair.rs L111-113），不复活。
4. 读热数据：`LocalHotCache::acquire` 返回带 generation 的句柄，消费方校验代次后直接从共享内存偏移读，零拷贝。
5. 冷分层：宿主模块（state_core / http）经 include!() 展开的冷分层代码把 extent 迁往冷介质，`ColdTierDeviceUpdate` 的 `Option<Option<T>>` 双层结构区分"不更新"与"更新为 None"。

## ⑤ 设计决策

- **DeleteMarker 双保险**：目录层"版本严格高于墓碑才可见"（directory.rs L109-119）+ 修复层"同版本墓碑胜"（read_repair.rs L111-117）。单靠任何一处都不够：前者防新读，后者防并发写把旧路由修回来。
- **单槽 hash-tag 换 Lua 原子性**：Redis Cluster 的脚本限制被 keyspace 设计直接消解，代价是整个 keyspace 无法水平分片——对元数据这种小体量、强一致需求的数据是正确取舍。
- **epoch 分配放 Lua 而非 WATCH/MULTI**：六键联写若用事务重试，活跃集合扫描的代价会被放大；Lua 单线程执行天然原子，且顺路清理过期成员（L338-342 的 SREM 分支）。
- **include!() 而非 mod**：冷分层代码需要访问宿主模块的私有项与实现外部 trait 组合，mod 边界做不到；代价是被包含文件失去独立编译单元身份，IDE 与静态分析需要宿主上下文。
- **generation 防 ABA 而非 epoch 重扫**：hot_cache 句柄校验只需一次整数比较，不回表查租约——热路径上这是微秒级的差别。
- **语义测试三后端共享测试名**：Redis/etcd/内存后端跑同一组函数名（如 reservation_finalize_and_abort_follow_versioned_state_machine），等价性由测试结构而非文档保证。

## ⑥ 新人提示

1. 读 directory.rs 先看 L109 的 `value_from_authority_record` 再看 L928 附近的消费点，3943 行里生产代码只占前 2140 行，后半是契约测试——改生产码时记得跑这两组测试。
2. 改 metadata 键结构必须同步改 Lua 脚本里的 KEYS 约定（redis_backend.rs L309-377）：键序是隐式契约，加键不改脚本是运行时才炸的错。
3. extent_store_engine 里的 mmap 上限默认 256 段——大批量小段场景会频繁驱逐，先看 `MC_EXTENT_STORE_PINNED_MAX_MMAP_SEGMENTS` 类环境变量再怀疑代码。
4. include!() 文件的修改要在宿主（state_core.rs / http.rs）的编辑上下文里理解，单独看 cold_tier_state.rs 会误判其导入缺失。
5. 版本兼容判定刻意不含 minor（core/compat.rs 的能力集合协商）——升级依赖时别指望版本号挡住行为差异，能力探测才是正道。
6. e2e 的 A/B 对拍脚本（test_hicache_storage_mooncake_store_rs.sh）是判断"我的改动是否偏离 C++ 语义"的最快工具，任何数据面改动都先跑它。
