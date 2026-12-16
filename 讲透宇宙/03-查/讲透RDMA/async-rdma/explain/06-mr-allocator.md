# 06 MrAllocator 与 memory_region：分配即注册的内存引擎

> 对象：`src/mr_allocator.rs`（1131 行）+ `src/memory_region/`（mod/raw/local/remote 四件）+ `.cargo/config.toml` 的编译期契约。这是全库正确性前提最隐蔽的模块。

## ① 角色定位

RDMA 传输的内存必须先 `ibv_reg_mr` 注册（pin 页+发放 lkey/rkey），这个动作是 μs 级开销。若用全局堆，每次 alloc 都付一次注册税。`MrAllocator`（mr_allocator.rs:132）的做法是把注册摊销到 **jemalloc 页粒度**：为每类 (PD, access) 组合开一个专属 arena，通过 extent hook 劫持 jemalloc 的"要页/还页/合页"三个时机——要页时 `ibv_reg_mr`（mr_allocator.rs:461）、还页时 `ibv_dereg_mr`（:507）、合并时先拆两笔再注册一大笔（:525）。于是 `alloc_local_mr`（lib.rs:2880）在用户视角是普通分配，拿到的内存却已是"预注册"的 MR。

`memory_region/` 提供三级视图：`RawMemoryRegion`（raw.rs:11，ibv_mr 指针+Drop 注销）、`LocalMr`/`LocalMrInner`（local.rs:369/540，用户可切片可锁定的本端视图）、`RemoteMr`（remote.rs:24，纯 token 视图）、以及跨端钥匙 `MrToken`（mod.rs:46）。

**这一切只在 `.cargo/config.toml:20 的 `narenas:1,tcache:false,retain:false` 三参数下才正确**——库的编译期硬契约。

## ② 内部结构

**三 hook 与两张静态表**：`RDMA_EXTENT_HOOKS`（mr_allocator.rs:65-75）只挂 alloc/dalloc/merge 三个回调；原始 hook 备份在 `ORIGIN_HOOKS`（:98，从 arena0 `mallctl` 读出，:324）。`EXTENT_TOKEN_MAP`（:101）是 `BTreeMap<usize, Item>`——地址到 `(addr,len,raw_mr,arena_ind)` 的台账（Item 定义 :110-119）；`ARENA_PD_MAP`（:103）记 arena→(pd,access)，hook 里反查注册参数（:640）；`ACCESS_PD_ARENA_MAP`（:105）记正向 (access,pd)→arena_ind。`MrAllocator` 本体四字段（:132-141）：default_pd/default_arena_ind/strategy/default_access，`new`（:145）按策略分流——Jemalloc 走 `init_je_statics`（:426：`create_arena`（:401，`arenas.create` mallctl）→登记 ARENA_PD_MAP→`set_extent_hooks`（:374））。

**分配主干 `alloc_inner`**（:239-295）：size 超 `isize::MAX` 拒绝（:247-252）；Jemalloc 分支先选 arena——默认组合直接用 default_arena_ind（:256），新组合查表 miss 则当场 `init_je_statics` 开新 arena（:261-271），**一个 (access,pd) 组合一个 arena，静态存在不回收**；随后 `alloc_from_je`（:303）`mallocx` 带四 flag：`MALLOCX_ALIGN|MALLOCX_ARENA|MALLOCX_TCACHE_NONE|zero`（:305-309）；最后 `lookup_raw_mr`（:439）——BTreeMap 按 `range(0..=addr).next_back()` 找到包含该地址的 extent，断言 arena 匹配与区间包含（:450-451），返回其 raw_mr。Raw 策略分支（:286-294）则 std `alloc` + 每次 `register_from_pd`（raw.rs:50），Drop 时 std dealloc（local.rs:561-566）——不做摊销，对照基准。

**memory_region 类型网**：`LocalMr`（local.rs:369）是 `Arc<RwLocalMrInner>`+addr+len 的轻壳，切片家族（LocalMrSlice/SliceMut，:663/729）共享同一 inner——锁的是 inner，切片天然继承互斥；`take`（:507）消费自身返回子区间（Agent receive_data 用它裁掉 padding，agent.rs:261）。`LocalMrInner::Drop`（:551-569）按策略 free：Jemalloc→`tikv_jemalloc_sys::free`（触发 dalloc hook 注销），Raw→std dealloc。`RawMemoryRegion::Drop`（raw.rs:106-114）`ibv_dereg_mr` 失败即 `assert_eq!(errno,0)` panic——MR 注销失败意味着 HCA 仍在引用，静默继续必是内存损坏。

## ③ 外部连接

- **上游**：`Rdma::new` 创建（lib.rs:1295）；`alloc_local_mr` 四兄弟（lib.rs:2880/2946/2974/3015）全是它的包装；Agent 替对端分配时也用它（agent.rs:437）。
- **下游 verbs**：`register_from_pd`（raw.rs:59）直调 `ibv_reg_mr`；hook 链在 jemalloc 内部触发。
- **CQ 引擎**：LocalMr 的 `Arc<RwLocalMrInner>` 即篇 03 的注册单位——分配器产出的 inner 结构直接决定了并发保护模型。
- **测试**：`test_extent_hooks`（:788）把 hook 换成带断言的 test 版本观察 alloc/dalloc/merge 全过程；`multi_je_allocator`（:1008）专测双分配器共存的 tcache 场景。

## ④ 数据流

**分配→注册**：`alloc_local_mr`（lib.rs:2880）→`alloc_zeroed_default_access`（mr_allocator.rs:225）→`alloc_inner`→`mallocx`。jemalloc 发现 arena 缺页 → `extent_alloc_hook`（:461）：先调原始 alloc 拿裸页（:473-481）→`register_extent_mr`（:638：ARENA_PD_MAP 查 (pd,access)→`ibv_reg_mr`→包 Item）→ 成功则 `insert_item` 入台账（:498）；失败则回滚（调原始 dalloc 还页，:488-494）并留 "check if JEMALLOC_RETAIN defined" 提示（:492）。

**释放→注销**：LocalMr drop → tikv free → jemalloc 还 extent → `extent_dalloc_hook`（:507）：`remove_item`（:515）先摘账——**台账先于物理归还摘除，此后 `lookup_raw_mr` 对该地址失明**——再调原始 dalloc；raw_mr 的 Arc 若无他人持有则此刻 dereg。

**合并→重注册**：jemalloc 合并相邻空 extent → `extent_merge_hook`（:525）：原始 merge 成功后（:541-549）锁表校验两段同 arena（:558-564）→摘掉两笔记账（:566-567）→对合并后的大区间重新 `register_extent_mr`（:569）→插回新 Item（:575）。合并不是零成本：一次注销+一次注册，换来后续大块分配免注册。

**跨端**：`token_with_timeout`（local.rs:180-193）把 LocalMr 的 (addr,len,rkey,ddl,access) 打包成 MrToken 走 Agent 协议；对端 `RemoteMr::new_from_token`（remote.rs:83）凭 token 直写远端内存——rkey 的有效性完全依赖两端台账一致。

## ⑤ 设计决策（三参数为何是正确性前提）

`.cargo/config.toml:20` `JEMALLOC_SYS_WITH_MALLOC_CONF = "narenas:1,tcache:false,retain:false"`，逐项对照源码：

- **narenas:1**：jemalloc 默认按 CPU 数开自动 arena。虽然专属 arena 由 `arenas.create` 显式创建，但 narenas 收紧自动池可避免分配被路由进未挂 hook 的 arena——config 注释直言 "async-rdma doesn't need that many automatic arenas"。
- **tcache:false**：线程缓存会把分配绕过 arena 专属路径。多 MrAllocator 场景下（`multi_je_allocator` 测试注释，mr_allocator.rs:1002-1004），tcache 命中可能给出**错误 arena 的内存**，`lookup_raw_mr` 的 arena 断言（:450）随即 panic。注意代码层还有第二道防线：每次 `mallocx` 都带 `MALLOCX_TCACHE_NONE`（:307）——编译期关+分配时关的双保险。
- **retain:false**：retain 让 jemalloc 保留已弃用的虚拟地址待复用。**复用已注销 MR 的页不会再触发 alloc hook**——HCA 手里的 rkey 指向未注册内存，单边写直接总线级错误。config 注释因此写明：要开 retain，"we will need to reconsider the retain logic of jemalloc and ensure that MR is re-registered and the metadata is re-inserted in `EXTENT_TOKEN_MAP` before being reused"——重注册机制是 retain 的前置条件，当前并未实现（与篇 05 的"无重注册"结论互证）。

其他取舍：**静态全局表而非 per-allocator**（EXTENT_TOKEN_MAP 是 lazy_static，:96-106）——多 Rdma 实例共享一张账，靠 arena_ind 区分归属；**BTreeMap 而非 HashMap**——extent 查找要按地址做 range 前驱查询（:441），有序结构是刚需；**合并 hook 返回 1 拒绝跨 arena 合并**（:562-564）——不同 (pd,access) 的内存物理相邻也不能共享注册。代价面：专属 arena 不与普通分配共享 locality、放弃 tcache 加速、频繁大块分配时每 extent 一次 reg/dereg 仍是开销——`MRManageStrategy::Raw`（:123-128）保留旧行为作逃生门。

## ⑥ 新人提示

1. **换分配器=改全局行为**：任何绕过 `alloc_local_mr` 的内存（Box/Vec/静态缓冲）都不能直接喂给 `send`/`write`——未注册内存进 verbs 是 RemAccessErr 或总线错误。要传输就得 `MR_manage_strategy::Raw`+手动注册，或拷进 LocalMr。
2. 出现 "can not find raw mr with arena_id" panic（:279）先查三参数是否被构建环境覆盖——嵌入式交叉编译常丢 `.cargo/config.toml`。
3. 大块（>32MB）分配会显著推高 extent 注册成本（测试 :830 的 32MB 用例即为此设计）；高频大块场景评估 Raw 策略或对象池。
4. 多 access 组合会各自开 arena（:261-271）：`alloc_local_mr_with_access`（lib.rs:2974）每换一种 access 就多一份页池，权限组合别当枚举滥用。
5. `LocalMrSlice` 与父 MR 共享锁（local.rs:667）：对切片做 RDMA 操作会锁住整个底层 extent 区间内的 inner——切片不是隔离单位，inner 才是。
6. 排查 MR 生命周期开 tracing debug：四个 hook 全有日志（:310/514/534/449），配合台账 insert/remove 日志可复盘一页的生死。
