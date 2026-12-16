# 03 完成事件引擎：从 comp_channel fd 到 Future 唤醒

> 对象：`src/completion_queue.rs`（CQ 封装）+ `src/cq_event_channel.rs`（事件通道）+ `src/cq_event_listener.rs`（监听任务）——异步性的心脏。配套设计文档 `doc/cq_event_listener_arch.md`。

## ① 角色定位

原生 ibverbs 是"提交即忘"的回调式 API：`ibv_post_send` 立刻返回，完成与否要用户自己 `ibv_poll_cq` 收割。这三件套把 poll 责任收归库内：CQEventListener 作为常驻后台任务盯着完成通道，poll 到 WorkCompletion 后按随机 `wr_id` 查表，把结果 try_send 给对应 Future。`rdma.write(&lmr, &mut rmr).await?` 能写成一行，全靠这条链。

它同时解决一个工程问题：comp_channel 是个裸 fd，怎么融进 tokio？答案是 `EventChannel::async_fd()`（cq_event_channel.rs:36）把它包成 `AsyncFd<RawFd>` 挂进 reactor——这是 async-rdma "完全融入 tokio" 卖点的落点（ONBOARDING §1，与 rdmapp 的 C++20 协程、rust-ibverbs 的用户驱动 poll 形成三态对照）。

## ② 内部结构

**`EventChannel`**（cq_event_channel.rs:10-15）最小：`ibv_comp_channel` 指针 + 保活的 `Arc<Context>`。`new` 调 `ibv_create_comp_channel`（:27），`async_fd()` 取内嵌 fd 构造 AsyncFd（:39），Drop 时 `ibv_destroy_comp_channel`（:51，失败仅记日志不 panic——与 CQ/QP 的 assert 策略不同）。

**`CompletionQueue`**（completion_queue.rs:33-42）持事件通道、`ibv_cq` 指针与 `max_poll_cqe`。`create`（:58）做两道校验：`max_poll_cqe > cq_size` 拒绝（:64-69）、`check_dev_cap` 对照设备 `max_cqe`（:73）。三个方法各司其职：`req_notify(solicited_only)`（:95）武装通知（`ibv_req_notify_cq`）；`poll_cq_multiple`（:109）一次 `ibv_poll_cq` 收割至多 `max_poll_cqe` 条——注意 :123-130 的 `set_len` 技巧：缓冲区由 NIC 直接填充、长度不增，须手工设 len；无完成时返回 `WouldBlock`（:133-137），这是上层循环的退出信号。`Drop`（:150-156）`ibv_destroy_cq` 失败即 `assert_eq!(errno, 0)` panic——CQ 泄漏属不可恢复错误。

**`WorkCompletion`**（completion_queue.rs:161）包 `ibv_wc`：`wr_id()`（:168）、`result()`（:174，成功返回 byte_len、失败经 `WCError::from_u32` 翻译，:179）、`result_with_imm()`（:185）——imm 的取法是先比对 `wc_flags == IBV_WC_WITH_IMM` 再读 union（:189-195）。`IBV_WC_WITH_IMM` 是 `static mut u32 = 3`（:20），进程级一次性初始化由 `INIT_IMM_FLAG`（parking_lot::Mutex<bool>，:23）保护，入口在 `RdmaBuilder::set_imm_flag_in_wc`（lib.rs:1013-1030）——SoftRoCE 为 3、部分硬件为 2，tests/device.rs 的防御测试保证二次设置报错。`WCError`（:225-272）是 21 个标准错误码+2 个内部码的完整翻译表，每条带官方成因说明，排障时直接当手册查。

**`CQEventListener`**（cq_event_listener.rs:46-64）：`cq`、`req_map`、`poller_handle`、`_cc_event_timeout`、`pt_type`。核心数据结构是 **`ReqMap`**（:34）——`wr_id → (Responder, LmrInners, LmrGuards)` 三元组表：Responder 是唤醒通道，LmrInners 是 MR 的 Arc（防提前释放），LmrGuards 是读写锁守卫（防并发误用）。

## ③ 外部连接

- **上游**：`Rdma::new` 创建（lib.rs:1288）并注入 PD 造 QP（lib.rs:1310）；QP 的每个收发原语都先经它的 `register_for_read`/`register_for_write`（queue_pair.rs:1029/1004 等）。
- **触发器双态**（策略模式，cq_event_listener.rs:249-314）：`PollingTrigger` trait 的两个实现——`AsyncFdTrigger`（:259，默认）等 comp_channel fd 可读；`ChannelTrigger`（:289）等 mpsc 消息，配套 `PollingTriggerType::{Automatic,Manual}`（:318）与用户侧 `Rdma::poll()`/`get_manual_trigger()`（lib.rs:3906/3982，ManualTrigger 包装见 cq_event_listener.rs:345）。Manual 模式适合自测延迟与特殊设备（用户驱动一切完成时机）。
- **锁基建**：守卫类型 `ArcRwLockGuard`/`MappedRwLock*Guard` 来自 lock_utilities.rs；`insert_until_success` 来自 hashmap_extension.rs（随机 wr_id 撞车自动重试）。

## ④ 数据流

**注册侧**（cq_event_listener.rs:189-228 `register`）：对每个参与操作的 `LocalMrInner` 按操作语义取锁——**写目标（recv/read 的落点）取 `try_write_arc`（:198），读源（send/write 的数据）取 `try_read_arc`（:210）**，锁被占用即报 "is locked by other ops"（:203-207）——MR 并发访问互斥在这里实现，而不是在 QP 层。锁守卫连同 Responder 以随机 `wr_id` 入表（:223-226），返回 `(wr_id, Receiver)`。

**收割侧**（cq_event_listener.rs:115-185 `start` spawn 的循环）：

1. `timeout(cc_event_time, trigger.call())` 等触发，默认 100ms（`DEFAULT_CC_EVENT_TIMEOUT`，:37）；超时也算"触发"（:127-130 "poll protectively"）——这是对不支持通知机制的设备与通知丢失的双重兜底。
2. 内层 `loop` 反复 `poll_cq_multiple`（:146）直到 `WouldBlock`（:169-171），把 wc_buf 抽干。
3. 每条 WC 按 `wr_id` 从 ReqMap `remove`（:152），`try_send(wc)` 唤醒等待 Future（:155）；无主 WC 记 error（:160-163）——比如 Future 已被取消撤退。
4. `req_notify(false)` 重新武装通知（:176）——经典 verbs 事件循环的"先 poll 后 arm"顺序，防窗口期丢事件。

**Future 侧**：queue_pair.rs:1032 的 `resp_rx.recv().await` 收到 WC 后 `result()` 校验，守卫与表项随作用域结束自动释放，MR 锁还给了用户线程。

cancel_safety_test feature 会在收割前插 1s sleep（:148-150）用于测试取消语义。

## ⑤ 设计决策

- **Mio vs Tokio AsyncFd**：doc/cq_event_listener_arch.md 记录了取舍——Mio 太底层，最终用 tokio AsyncFd（与 ONBOARDING §6 一致），让 comp_channel 与 TCP/Timer 共享同一个 reactor 事件循环。
- **100ms 兜底超时**而非纯事件驱动：注释（:58-59）明言这是"polling period for devices not supporting notification, and a protective measure in other cases"——通知机制在某些驱动上不可靠，超时轮询保证最坏 100ms 延迟。
- **wr_id 随机化**（completion_queue.rs:287-289 `id::random_u64`）：使哈希分布均匀、且不同连接的 wr_id 空间互不干扰；代价是 u64 撞车需 `insert_until_success` 重试。
- **CQ Drop assert 而 EventChannel Drop 仅日志**：CQ 销毁失败意味着内核资源泄漏且后续 destroy 不可重试，选择 fail-fast；comp_channel 销毁失败影响面小。
- `poll_cq_multiple` 把"返回条数"编码进 `set_len` 而非返回值，是为让 WC 缓冲区在整个 poll 会话复用（start 里 `Vec::with_capacity(max_poll_cqe)` 只分配一次，:122）。

## ⑥ 新人提示

1. **"先注册后提交"的顺序不可倒**：所有 `submit_*` 前都已 `req_notify`（queue_pair.rs:724/759/795/837/880），若注册晚于提交，WC 可能先到而 ReqMap 查无此人——错误日志 "Failed to get the responser"（cq_event_listener.rs:160-163）就是这种竞态的指纹。
2. MR 锁定期间（RDMA 操作进行中）用户调 `as_ptr()` 会阻塞、`try_as_ptr()` 返回 None（local.rs:39-53）——这不是死锁 bug，是数据面保护。
3. CQ 溢出会触发 `IBV_EVENT_CQ_ERR`，可经 `Rdma::get_last_ibv_event_type`（lib.rs:4049）观察；lib.rs:3999-4015 的 doctest 演示了 `set_cq_size(1)`+灌满触发路径。
4. 高并发请调大 `set_cq_size`/`set_max_cqe`（lib.rs:641/649）——`max_cqe` 是一次 poll 的批量水位，注释明言"the higher the concurrency, the bigger this value"（lib.rs:227-228）。
5. 手动 poll 模式下忘记 pull 会让所有 RDMA 操作悬停——`set_cc_evnet_timeout` 适当调大可当保险丝（lib.rs:3862 的用法）。
