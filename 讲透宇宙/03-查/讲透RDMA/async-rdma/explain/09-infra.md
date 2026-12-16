# 09 基础设施五件：异步事件监听、ID 生成、锁映射、HashMap 扩展与宏

> 对象：`src/ibv_event_listener.rs`（128 行）、`src/id.rs`（19 行）、`src/lock_utilities.rs`（201 行）、`src/hashmap_extension.rs`（86 行）、`src/macro_utilities.rs`（42 行）。五个不承担传输职责的支撑模块，被核心链路各取所需。

## ① 角色定位

这是 async-rdma 的"工具间"。`IbvEventListener` 是设备级异步事件（链路断、QP 致命错、LID 变更）的后台观察者，随 Agent 启动；`id.rs` 的 `random_u64` 生成 WorkRequestId 与 AgentRequestId 的随机底数；`lock_utilities.rs` 提供三类锁设施——跨完成周期钉住 MR 的 guard 映射器（本库并发安全性的基石）；`hashmap_extension.rs` 给"随机 key 插入防撞"补两个 trait 方法；`macro_utilities.rs` 三个 `macro_rules!` 消灭 Builder 错误类型转换的样板代码。它们彼此独立、零互相依赖，全部向下只碰 parking_lot/rand/rdma_sys。

特别标注：**macro_utilities.rs 的三个宏是本仓 understand 图谱阶段 tree-sitter 盲区的手补实证**——`macro_rules!` 展开后生成的 `impl From<X> for Y` 块（macro_utilities.rs:6/21/34）在静态分析里不可见，queue_pair.rs 里 10 处 `impl_into_io_error!`/`impl_from_buidler_error_for_another!` 调用点（queue_pair.rs:144-553）产生的类型转换边全靠人工补录。

## ② 内部结构

**IbvEventListener**（ibv_event_listener.rs:12-20）三字段：`_ctx`（持有 Context 保活）、`task_handle`、`last_event_type: Arc<Mutex<Option<IbvEventType>>>`（getset 派生 getter，ibv_event_listener.rs:18-19）。事件循环 `start()`（ibv_event_listener.rs:41-97）是经典 AsyncFd 模式：`ctx.get_async_fd()` 拿非阻塞 fd → `loop { async_fd.readable().await?.clear_ready(); ibv_get_async_event(...) }`——非阻塞模式下 `ret != 0` 表示暂无事件，由 readable waker 再唤醒（ibv_event_listener.rs:53-54 注释）。取到事件后一个 **19 分支的穷尽 match**（ibv_event_listener.rs:59-88）按严重级打 `error!`/`info!` 日志（文案源注释指向 rdmamojo 2012 年的 ibv_get_async_event 详解，ibv_event_listener.rs:58），再 `ibv_ack_async_event` 归还事件（ibv_event_listener.rs:91），最后把类型写进 `last_event_type`（ibv_event_listener.rs:93）。`Drop` 直接 `task_handle.abort()`（ibv_event_listener.rs:24）。`IbvEventType` 只是 `ibv_event_type` 的 type alias（ibv_event_listener.rs:101），`IbvAsyncEvent`（ibv_event_listener.rs:104）是为 ack 需要 `&mut` 而设的薄包装。

**id.rs** 只有 `random_u64()`（id.rs:9-19）：`SystemTime::now()` 取 `subsec_micros()`（微秒，<2^20）左移 32 位，拼上 `thread_rng` 的 u32 随机数。注释自供认两点：设计动机是 WorkRequestId 与 AgentRequestId 共用故独立成函数；"syscall may have some overhead, which can be improved later"（id.rs:8）。

**lock_utilities.rs** 三层设施：
- `MappedRwLockReadGuard<'a, T>`（lock_utilities.rs:10）/`MappedRwLockWriteGuard`（lock_utilities.rs:67）：手搓的 guard 映射器。parking_lot 不提供稳定的 guard map API，于是从 `RwLockReadGuard` 偷出 `&'a RawRwLock`（lock_utilities.rs:59，unsafe）、`mem::forget` 父 guard（lock_utilities.rs:61，防双重解锁），新 guard 的 `Drop` 手动 `unlock_shared`（lock_utilities.rs:28）；`map()` 用 `transmute_copy` 改载荷类型（lock_utilities.rs:48）。
- `ArcRwLockGuard` enum（lock_utilities.rs:132-137）：`read_arc()`/`write_arc()` 产物的统一壳，注释点明用途——插进 map、RDMA 操作完成时移除，"ensure that mr will not be misused during ops"。
- `MappedMutex` trait（lock_utilities.rs:140-168）：`map_read`/`map_write` 函数式锁——锁的获取与释放收进一个函数调用，杜绝"忘了 drop guard"。

文件自带两个回归测试（lock_utilities.rs:170-200）验证 map 链上锁始终持有、drop 后释放。

**hashmap_extension.rs** 给 HashMap 补两个方法（hashmap_extension.rs:15-39）：`insert_if_not_exists`——key 已占时**返回 Some(未被插入的 value)**（注意与标准 `HashMap::insert` 返回旧值语义相反，hashmap_extension.rs:18）；`insert_until_success`——撞 key 就调 `key_gen()` 换 key 重试直到插进，返回最终 key（hashmap_extension.rs:26-38）。测试区藏着一个自曝的玩具：`key_gen()` 用 `static mut` + unsafe 自增（hashmap_extension.rs:60-70），代码注释原文 "SAFETY: unsoundness / BUG: unsound internal api"，`#[allow(dead_code)]` 附言 "acturally not dead"（拼写错误，actual）——它确实只被测试引用，生产代码传入的 key_gen 是 `WorkRequestId::new` 这类闭包。

**macro_utilities.rs** 三宏：`impl_into_io_error!`（macro_utilities.rs:4-13，X→io::Error）；`impl_from_buidler_error_for_another!`（macro_utilities.rs:18-27，名字里 "buidler" 拼写错误随宏名钉死，改名是破坏性变更）——子 Builder 错误转父 Builder 的 ValidationError 变体；`impl_sub_builder_setter!`（macro_utilities.rs:32-41）——**全库零调用的死宏**，且宏体硬编码 `address_handler` 字段名与 `pub(crate)` 可见性，名字泛化、实现不泛化，是半途而废的抽象。

## ③ 外部连接

- **IbvEventListener**：由 `Agent::new` 创建并作为字段持有（agent.rs:113/68）——raw 模式（无 Agent）下整个异步事件监听**不存在**，链路级故障只能靠超时兜底。唯一的用户出口是 `Rdma::get_last_ibv_event_type()`（lib.rs:4054-4058）：锁住读最近一次事件类型，Agent 未就绪时报 "Agent is not ready"。
- **id.rs**：两路消费者——`WorkRequestId::new`（completion_queue.rs:288）与 `AgentRequestId`（agent.rs:832）。
- **lock_utilities**：`MappedRwLock*Guard` 是 LocalMrReadAccess/WriteAccess trait 的返回类型（local.rs:39-119/252-303 的 `as_ptr`/`as_slice`/`as_slice_cursor`/`as_mut_*` 全家族）——**用户每读一次 MR 内容就隐式持一次 MR 内部锁**；`ArcRwLockGuard` 在 cq_event_listener.rs:200/212 被收集进 `LmrGuards`（cq_event_listener.rs:31），从 submit 持到 completion；`MappedMutex` 只服务 mr_allocator.rs 的全局 `EXTENT_TOKEN_MAP`（mr_allocator.rs:440/558/602/616）。
- **hashmap_extension**：`insert_until_success` 两处关键调用——wr_id 注册表（cq_event_listener.rs:226）与 Agent 请求表（agent.rs:653），key_gen 都是 id.rs 随机数构造器。
- **宏**：queue_pair.rs 七处 `impl_into_io_error!` + 三处 `impl_from_buidler_error_for_another!`（queue_pair.rs:144/146/197/247/299/317/362/430/553），lib.rs:1238 一处（CloneAttrBuilderError）。

## ④ 数据流

**事件流**（被动）：内核驱动→ctx.async_fd 可读→`ibv_get_async_event` 取出→打日志→ack→写 last_event_type。注意这条流是**单消费者单事件**：循环一次只取一个事件，下次 readable 再取——事件风暴时逐个消化，`clear_ready()` 在每轮头部执行（ibv_event_listener.rs:49）。

**锁生命周期流**（本篇最重要的一条）：`rdma.send(&lm)` 一路到 `submit_send` 时，`get_lmr_inners` 拿到的 `ArcRwLockGuard` 与 (tx, inners) 一起 `insert_until_success` 进 wr_id 注册表（cq_event_listener.rs:226）；CQ 完成事件带回 wr_id → 查表 → 取出 guards → 处理完成后 drop → MR 内部锁释放。即 **MR 锁的持有窗口 = RDMA 操作的硬件执行窗口**，早于完成 drop 都是 use-after-free 风险，晚于完成 drop 则不必要地阻塞对该 MR 的其他操作——库把这两个时刻都钉死在 cq_event_listener 一处。

**ID 流**：`random_u64()` → WorkRequestId → 写进 wr（07 篇）→ 硬件原样回带 → 表查找 → 完成投递。ID 的唯一性兜底正是 hashmap_extension：万一同微秒内随机数也撞了，`insert_until_success` 换新 ID 重试（牺牲一次 FFI 前的构造，不影响正确性）。

## ⑤ 设计决策

- **事件只观察不处置**：19 种事件全部只打日志，QP_FATAL/DEVICE_FATAL 后不做 QP 重置、不通知上层 Future——上层表现为此后所有 await 卡死或报错。这是"库不替用户做恢复决策"的最小实现，但对生产用户意味着：**必须有应用层超时**（tests/rmr_timeout.rs 演示了带超时的 receive 用法）。`last_event_type` 只留最近一条，历史事件不留痕——排查间歇故障要靠 tracing 日志而非此 API。
- **guard 映射器的 unsafe 边界**：偷 raw 指针 + transmute_copy + forget 父 guard，三处 unsafe 的不变量是"同一时刻只有一个 guard 拥有 raw 锁引用"。相比引入 lock_api 特征泛型，这个 200 行的手搓版把复杂度锁死在一个文件里，且带测试——务实选择。
- **`insert_if_not_exists` 的返回值反直觉**：返回的是"没能插进去的新值"。这个设计让 `insert_until_success` 的循环可以把旧 value 传给下一轮（hashmap_extension.rs:31-32 `val_stub = old_value`），避免重复构造 value——为内部循环顺手牺牲了 API 直觉性。
- **宏的得与失**：10 处调用省掉 10 个手写 impl 块；代价是 IDE 跳转/静态分析（包括本仓图谱工具）看不见生成物，错误类型转换链路要人脑展开——宏收益本可更大（`impl_sub_builder_setter!` 想泛化 setter 注入但烂尾成死宏）。
- **随机 ID 的熵结构**：高位仅 20 位微秒 + 低位 32 位随机，同进程碰撞率约 2^-32 量级，配合 insert_until_success 兜底足够；跨进程不需要全局唯一（wr_id 只在本端 CQ 语义域内使用）。

## ⑥ 新人提示

1. 排查"连接 hang"先调 `get_last_ibv_event_type()`（lib.rs:4054）看最近事件：PORT_ERR/LID_CHANGE/SM_CHANGE 都指向网络层，QP_FATAL/QP_ACCESS_ERR 指向本端用法错（对齐/rkey/长度）。
2. 别在 Agent 模式外指望事件监听：raw 模式无 Agent 即无 IbvEventListener（agent.rs:113 是唯一创建点），`get_last_ibv_event_type` 会直接报 Agent is not ready。
3. 写自定义 MR 访问代码时遵守 guard 协议：拿到 `MappedRwLockReadGuard<&[u8]>` 后不要把内部指针存到 guard 之外——guard drop 后指针即悬空（这正是 type system 想阻止的事）。
4. `insert_until_success` 的 key_gen 闭包必须每次产生新随机 key，传固定值会死循环。
5. 给新 Builder 加错误类型时记得两宏配套：`impl_into_io_error!`（供 `?` 直接转 io::Result）+ 若是嵌套子 Builder 再加 `impl_from_buidler_error_for_another!`，参考 queue_pair.rs:317/362 的 AddressHandler→RQAttr 链。
