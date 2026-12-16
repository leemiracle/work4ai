# 04 QueuePair：QP 的异步封装与两条提交路径

> 对象：`src/queue_pair.rs`（1412 行）——QP 创建、状态机、send/recv/read/write/atomic_cas 五类动词的 Future 化，及 `src/work_request.rs` 的 WR 构造。

## ① 角色定位

`QueuePair`（queue_pair.rs:540）是 verbs 数据面的直接封装：RC 传输队列对的建立（RESET→INIT→RTR→RTS 状态迁移）、以及五种动词（send/recv/read/write/cas）从"构造 WR→post→等完成"的全流程。它与完成事件引擎（篇 03）是共生关系：每个操作在提交前必须先到 `CQEventListener` 注册 wr_id 与 MR 守卫，提交后由监听任务唤醒。

文件前半（:43-535）是配置宇宙：20 余个默认常量+六个属性结构（QueuePairCap/QueuePairInitAttr/QueuePairEndpoint/AddressHandler/GlobalRouteHeader/RQAttr/SQAttr）两两嵌套成三层 builder；后半（:718-1344）是动词与 Future 状态机。`QueuePairEndpoint`（:231，qp_num/lid/gid）是唯一带 Serialize 的结构——它是跨端交换的"名片"（lib.rs 的 TCP 握手载荷）。

## ② 内部结构

`QueuePair` 四字段（:540-551）：`pd`、`cq_event_listener`、`inner_qp`（裸指针）、`cur_state: Arc<RwLock<QueuePairState>>`——状态既本地缓存又可查询内核真值：`get_cur_qp_state` 读缓存（lib.rs:3755），`query_state`（:586）走 `ibv_query_qp`，doctest 里两者对照验证（lib.rs:3729/3774）。

**状态迁移**三方法：`modify_to_init`（:610，port/pkey/access_flags）、`modify_to_rtr`（:642，dest_qp_num/MTU/ah_attr/min_rnr_timer 等七项 mask）、`modify_to_rts`（:685，timeout/retry_cnt/rnr_retry/sq_psn/max_rd_atomic 六项）。每次成功后更新本地缓存（:631/664/705）。默认值集中在 :79-96：`min_rnr_timer=0x12`、`timeout=0x12`、`retry_cnt=6`、`rnr_retry=6`、MTU512——跨机不通时优先排查这几项与对端是否匹配。

**五个 submit 私有方法**是 verbs 调用点：`submit_send`（:718）/`submit_receive`（:753）/`submit_read`（:788）/`submit_write`（:824）/`submit_cas`（:866）。统一模式：构造 `SendWr`/`RecvWr`（work_request.rs:14/156）→ **`req_notify(false)` 先武装**（:724/759/795/837/880）→ `ibv_post_send`/`ibv_post_recv`。WR 构造器在 work_request.rs：`new_send`（:45）/`new_read`（:63）/`new_write`（:92）/`new_cas`（:119）/`new_recv`（:187），把 (addr,len,lkey/rkey) 编进 sge 数组。

**两条提交路径**是本文件最重要的架构分野：

- **Future 状态机路径**：`send_sge`（:891）与 `receive_sge`（:928）返回 `QueuePairOps<QPSend/QPRecv>`——一个手写 `Future`，带 ENOMEM 自动重提。
- **直连 async fn 路径**：`write_sge`（:1017）/`read_sge`（:997）/`atomic_cas`（:1044）/`send_sge_raw`（:905）/`receive_sge_raw`（:941）/`receive_sge_fn`（:969）——register→submit→`resp_rx.recv().await` 三步直书，submit 失败即报错，不重试。

## ③ 外部连接

- **上游 lib.rs**：`Rdma` 的数据 API 全是转发——`write`（lib.rs:2569）→`qp.write`（queue_pair.rs:1086）→`write_sge`；`read`（lib.rs:2499）→:1077；`atomic_cas`（lib.rs:1725）→:1044（前置 8 字节对齐与长度校验，lib.rs:1734-1744）。Agent 的 `receive_sge`（agent.rs:363）与 `send_sge`（agent.rs:676）也落在此。
- **横向 completion_queue/cq_event_listener**：每个动词开头 `register_for_read/write`（:1004/1029 等）；`QueuePairCap::check_dev_qp_cap`（:130-141）复用 context 的 `check_dev_cap` 做 sge/wr 上限校验。
- **配置回灌**：`builders_into_attrs`（:1347）是 lib.rs 四个连接方法共用的注入点——把对端 endpoint 的 qp_num/dest_lid/dgid 灌进 RQAttrBuilder。

## ④ 数据流

以 `rdma.write(&lmr, &mut rmr)` 全链（lib.rs:2569→:1086→:1017）：

1. `get_lmr_inners`（:1121）取出 lmr 的 `Arc<RwLocalMrInner>`；
2. `register_for_read`（cq_event_listener.rs:231）——写操作的本端源是只读的，取读锁；返回 `(wr_id, resp_rx)`；
3. `submit_write`（:824）：`SendWr::new_write`（work_request.rs:92）把 lmr 的 (addr,len,lkey) 与 rmr 的 (addr,rkey) 编进 `ibv_send_wr`，`req_notify` 后 `ibv_post_send`；
4. `resp_rx.recv().await`（:1032）等监听任务唤醒，`result()` 校验状态返回。

**Future 状态机**（:1297-1344，`QueuePairOpsState` 四态 :1260-1273）：

- `Init(inners)`：首次 poll 时 `register`（:1304），**注册被推迟到 Future 第一次被 poll**——`qp.send_sge(...)` 不 await 就不占资源；
- `Submit(wr_id, recv)`：调 `op.submit`；失败且 `should_resubmit`（匹配 `ErrorKind::OutOfMemory`，:1202-1204）→ 转 `PendingToResubmit(Box::pin(sleep(RESUBMIT_DELAY)), wr_id, recv)`（:1311-1312）——**重提复用同一 wr_id 与 receiver，不重新注册**；失败且不可重提→直接报错返回，但注意 :1315 的 `// TODO: deregister wrid`——该失败路径会在 ReqMap 留孤儿表项，已知技术债；
- `PendingToResubmit`：睡满 `RESUBMIT_DELAY=1s`（:1141）回 `Submit` 再试；
- `Submitted(recv)`：`recv.poll_recv` 等完成，`op.result(wc)` 输出（QPSend 输出 ()，QPRecv 输出 `(usize, Option<u32>)` 即长度+imm，:1239）。

QPSend/QPRecv 的 `is_write()`（:1211/1253）决定注册时取读锁还是写锁——Recv 是写目标故 true。

## ⑤ 设计决策

- **与同步库的提交路径差异**（本篇主题）：同步封装（rust-ibverbs 类）里 post 与 poll 都在用户手里、可在一个线程内"post 一批 poll 一批"批处理；这里每次 post 必须先注册 wr_id+锁 MR，poll 收归后台任务——**换取 await 语义，付出每次操作的注册开销与 MR 锁粒度**。好处是天然多任务并发：N 个 Future 可同时挂起等各自的 wr_id。
- **为何 send/recv 走状态机而 write/read 不走**：SEND 可能因 RQ 满（对端没 post recv）得到 ENOMEM/RNR，重提是常态需求；write/read 的 ENOMEM 只意味着本端 SQ 满即配置问题，立即报错暴露配置更合理。这是务实的不对称。
- **取消安全性**靠"注册先行"：Future 被 drop 时表项仍在 ReqMap，WC 迟到时 `try_send` 落空仅 warn（cq_event_listener.rs:155-157），守卫随表项 remove 释放——tests/cancel_safety.rs 专测此语义。
- `send/recv` 的 raw 变体（:905/941）跳过 Agent 直收直发，是 `raw` feature 的落点；`receive_sge_fn`（:969）在 submit 与 poll 之间插入用户回调（exp feature），为测量窗口期而设。
- QP Drop（:1108-1116）`ibv_destroy_qp` 失败仅记日志——QP 可能在连接残留期被反复销毁，fail-fast 反而脆弱。

## ⑥ 新人提示

1. **不要在同一个 MR 上并发两个 RDMA 操作**：第二个会在 register 处报 "is locked by other ops"（cq_event_listener.rs:203-207）——要么分 MR，要么串行 await。
2. 首包 Transport Retry Counter Exceeded（WCError::RetryExc，completion_queue.rs:248）九成是 RTR 参数不匹配（对端 qp_num/gid 错或 PSN 不齐）；RNR 重试超限（:250）则是对端没 post recv。
3. `send_sge` 不 await 就没提交（注册延迟到 poll）——拿它当"立即发送"会踩空。
4. 想压测 ENOMEM 重提：把 `set_qp_max_send_wr`（lib.rs:695）调小并发打满 SQ，观察 1s 重提节奏。
5. 嵌套 builder 改 GRH 参数的最短路径是 `RdmaBuilder::set_gid_index` 等顶层 setter（lib.rs:657），不要手搓 `AddressHandlerBuilder`——`address_handler()`/`grh()` 两级跳转（:434/289）极易漏字段。
