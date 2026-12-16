# 07 · srq.rs：SharedReceiveQueue——跨 QP 的接收缓冲池

> 源码：`ibverbs/src/srq.rs`（185 行，全库最短模块之一；裸 `:N` 均指此文件）｜行号锚全源码核实

## ① 角色定位

SRQ 解决服务器侧的经典扩展性痛点：N 个连接各挂一路接收队列意味着 N×深度份接收缓冲内存，而任一时刻只有少数连接真有流量。SRQ 把接收缓冲收拢成**一个按 PD 共享的池**（verbs 语义，:40-41 文档），挂在其上的所有 QP 的入站消息都从池里取缓冲。文件角色是"共享资源的第三种所有权策略"的载体——Context 用 `Arc<ContextInner>`（context.rs:44）、**SRQ 用 `Arc<SharedReceiveQueueInner>`（:45，跨线程 clone 给多 QP）**、MR 不共享（泛型所有权，mr.rs:87）——三种策略各匹配 verbs 语义（onboard ⑥-2，勘误钉版：`Arc<RawIbvMr>` 不存在）。185 行 = RAII 外壳 + 查询/水位/扩容三控制面 + 一个 unsafe 数据面动词。

## ② 内部结构

- **`SharedReceiveQueueInner`（:8-11）**：`_pd: ProtectionDomain`（:9）+ `srq: *mut ibv_srq`（:10）。`_pd` 是反向持有——**父 PD 由类型系统自动延寿**，SRQ 活着 PD 就不能销毁（与 MR 的 `MemoryRegionInner._pd` mr.rs:59-60 同构）。`unsafe impl Sync/Send`（:13-14）。Drop（:16-24）调 `ibv_destroy_srq`，失败时 `destroyed(..., || keep(&self._pd))`——destroy 报错仍保留 PD 引用，宁泄漏好过 use-after-free。
- **`SharedReceiveQueue`（:44-48）**：`_inner: Arc<...>`（:45）+ **旁挂裸指针 `srq`（:47）**。旁挂注释（:46）点明动机："为数据路径保留，与 CompletionQueue 同款"——热路径读指针免穿 Arc 的依赖加载（completion.rs:1074-1075 同款注释）。`derive(Clone)`（:42）+ `#[must_use]`（:43，drop 即销毁）；指针是 inner 的副本，`unsafe impl Sync/Send`（:51-52）。
- **`SrqAttributes`（:29-38）**：`max_wr`（:32，设备授予的容量≥所求）/`max_sge`（:34）/`limit`（:37，当前已武装的水位或 0），`#[non_exhaustive]`。
- **方法面**：`new`（:56，pub(crate)，pd.rs:397 调）；`as_raw`（:67）逃生舱口；`query`（:77-88，`ibv_query_srq` :79）；`set_limit`（:101-107，`ibv_modify_srq`+`IBV_SRQ_LIMIT`）武装低水位；`set_max_wr`（:118-124，`IBV_SRQ_MAX_WR`）在线扩容且**保留已 post 的接收**（:110）；私有 `modify`（:127-133）统一错误映射。

## ③ 外部连接（图谱节点）

| 邻居 | 关系 |
|---|---|
| `pd.rs:379 create_srq` | 唯一生产入口：`ibv_srq_init_attr{max_wr,max_sge,srq_limit}`（pd.rs:384-389）→`ibv_create_srq`（pd.rs:394）→`SharedReceiveQueue::new`；**EFA 无 SRQ 返 Unsupported**（pd.rs:371-372）|
| `qp.rs:617 set_srq` | QP 挂接：builder 阶段把 SRQ 绑进 QP init attr；`uses_srq`（qp.rs:2545）供 rdmacm 的 `set_srq` 参数自动设置（rdmacm.rs:1729）|
| `qp.rs RecvRequest` | **类型复用**：SRQ 的 post_recv 直接吃 QP 的 `RecvRequest`（:6 导入）——同一个 `link`（qp.rs:1439）链表构造、同一个 `post_recv_error`（:6 导入，qp.rs:1958）错误翻译 |
| `AsyncEventType::SrqLimitReached` | 水位事件经 Context 异步事件通道上报（:92 文档；测试 loopback.rs:785 消费）|
| tests/loopback.rs | `shared_receive_queue`（:665）、`srq_limit_reached_async_event`（:731）、`post_recv_reports_how_many_were_posted`（:1288-1313 SRQ 半）|
| tests/rdmacm.rs:292 | `request_tells_the_peer_about_srq_and_flow_control`——连接请求把 SRQ 标志带给对端（`:304 conn.srq`）|

## ④ 数据流

**挂接与收发（对照 loopback.rs:665-697）**：`pd.create_srq(16,1,0)` → `create_qp::<Rc>` 后 `builder.set_srq(&srq)`（loopback.rs:674）→ 接收不再 post 给 QP 而是 **`srq.post_recv([RecvRequest::new(1, ...)])`**（loopback.rs:681）→ QP 自己的 `start_send().send(2,...)`（loopback.rs:684）→ 两个完成都落在同一 CQ（`drain(&cq,2)`，loopback.rs:687）。关键语义：完成仍按 wr_id 归属各自的 CQ 事件，SRQ 只是缓冲池，不是完成汇。

**post_recv 内部（:170-184）**：空批短路（:172-174）→`RecvRequest::link` 在**调用者存储上原地串链**（:175，栈数组或复用 Vec，零分配——:139-141 文档）→`ibv_post_srq_recv`（:178）→失败走 `post_recv_error(errno, recvs, bad_wr, false)`（:180）。第四参 `false` 是与 QP 版的区别标志：QP 的 post_recv 失败错误里会把挂 SRQ 的 QP 标成具名错误（qp.rs:1973），SRQ 版无此歧义。**错误恢复语义**（:156-158 文档）：失败前的请求已 post 进设备，error 的 `posted` 计数告诉你多少条在队，缓冲须活到对应 WC。

**水位循环（对照 loopback.rs:731-793）**：`set_limit(2)` → `query` 验证（loopback.rs:739-742）→ post 3 条接收 + 3 条 send 全部消费 → 池剩余跌破 2 → 设备抛一次 `SrqLimitReached`（**一次性、自动解除武装**，:92-94 文档）→ 用户在 `wait_async_event` 循环里等到（loopback.rs:781-792），re-arm 靠再调 `set_limit`。UD QP 消费 SRQ 时 GRH 落缓冲前 40 字节（:144-148 文档），payload 恒偏移 40。

## ⑤ 设计决策

1. **Arc+旁挂指针的折中**：clone 给 N 个 QP 共享（Send+Sync），热路径指针直读；Drop 顺序上指针只是副本无独立生命周期，全部权威在 inner——比 CompletionQueue 的双字段更简单，因为 SRQ 无需反向通知。
2. **水位设计成"一次性事件+手动 re-arm"**（:90-94）：设备只报一次，避免水位抖动时事件风暴；扩容 `set_max_wr` 与水位正交（mask 分开，:106/:123）。
3. **post_recv 复用 RecvRequest 而非另造类型**：QP/SRQ 的接收描述符本就是同一个 `ibv_recv_wr`，包装层不做假区分——类型诚实映射 C ABI。
4. **三个公开 unsafe 数据面动词之一**（onboard ⑥-3）：srq.rs:170 与 qp post_recv/submit 并列——unsafe 边界收敛在"缓冲须活到 WC"这一无法静态证明的契约上，文档即契约（:152-158）。

## ⑥ 新人提示

- 读序：先跑 tests/loopback.rs:665（最小闭环）→ 回读 :8-61（所有权）→ :101-124（水位/扩容）→ :170-184（数据面）。
- **水位设 0 是解除武装**（:94）；`set_limit` 要求低于容量 `max_wr`（:94-95），EINVAL 即越界（:99）。resize 在部分 provider 不可用（:117 Unsupported 是合法结果，测试 loopback.rs:744-750 对此 eprintln 而非 panic）。
- SRQ 不拥有缓冲（:152-158）：post 出去的 MR 必须活到对应 wr_id 的 WC 或 SRQ 销毁；错误路径同样算数。
- 与 rdmacm 组合时 `ConnectionParameter::set_srq` 由阻塞 helper 自动代填（rdmacm.rs:1729/:1937），手驱 CmId 才需要自己设——漏设对端不会预留 responder 资源语义。
