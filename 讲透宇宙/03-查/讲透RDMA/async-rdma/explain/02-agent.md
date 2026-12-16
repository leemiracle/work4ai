# 02 Agent：后台 MR 协商代理与请求编排

> 对象：`src/agent.rs`（967 行全文）+ `src/lib.rs` 中 `Rdma` 的 agent 字段与协作 API（lib.rs:1242/3214/3079/3431）。

## ① 角色定位

`Agent`（agent.rs:50）是 async-rdma 区别于其他 Rust RDMA 封装的核心：一个跑在 tokio 线程池上的后台代理，用一套 bincode 序列化的 RPC 协议，替两端谈妥**远端内存的分配、传递与释放**。没有它，客户端想往服务端写数据，必须自己想办法让服务端先分配 MR 并把 rkey 送过来；有了它，`rdma.request_remote_mr(layout).await?` 一行即得一个可 `write` 的 `RemoteMr`——服务端的内存分配、`ibv_reg_mr`、台账登记全部被 Agent 在幕后完成。这是本库"框架"属性的来源（ONBOARDING §1）。

它同时还是**消息编排版**：数据面 `send`/`receive`（非 raw 模式）也借它的协议传输——用户数据被切片附在 `SendDataRequest` 后面走 SEND，对端 Agent 收下后通过 channel 递还给上层。

## ② 内部结构

双层结构：

- **外层 `Agent`**（agent.rs:50-69）：持有 `inner: Arc<AgentInner>`、四路输出 channel 的接收端（`local_mr_recv`/`remote_mr_recv`/`data_recv`/`imm_recv`，各为 `Mutex<Receiver<T>>`，容量 1024，agent.rs:90-93）、任务句柄集 `handles` 与 `ibv_event_listener`。`Drop`（agent.rs:71-77）abort 全部句柄。
- **内层 `AgentInner`**（agent.rs:588-599）：QP、`response_waits`（等待响应的 oneshot 表，agent.rs:822-823）、`rmr_manager`、`allocator`、`max_sr_data_len`。MR 对象（RemoteMr）只共享 AgentInner，不背整个 Agent——这是把"连接级资源"与"MR 级引用"解耦的关键。

**运行时拓扑**：`AgentThread::run`（agent.rs:305）不是起一个线程，而是 **spawn `MAX_RECV_WR=10` 个并发的 `main` 事件循环**（agent.rs:331-333，常量在 queue_pair.rs:45）——每个循环预先 post 一个 receive（header_buf+data_buf 两段 MR，agent.rs:340-353），收到消息后按类型 spawn 独立任务处理（`handle_request`/`handle_response`/`handle_send_req`/`handle_write_imm`，agent.rs:410/415/397/370），循环本体立刻换上新 buffer 继续收。10 个循环=10 个常驻 receive WR，恰好打满 QP 默认 RQ 深度。

**协议层**（agent.rs:836-967）：`Message::{Request,Response}` 顶层枚举（agent.rs:962）；`RequestKind` 四类（agent.rs:917-926）——AllocMR（size/align/timeout，agent.rs:838）/ReleaseMR（token）/SendMR（Local|Remote 两态，agent.rs:870）/SendData（len）；`ResponseKind` 四类镜像（agent.rs:940-949）。两个 lazy_static 在启动时实测各类消息的最大序列化长度（`REQUEST_HEADER_MAX_LEN`，agent.rs:734；`RESPONSE_HEADER_MAX_LEN`，agent.rs:789），前者还 assert 与 `CLEAN_STATE: [u8;56]`（agent.rs:731，全零哨兵）等长（agent.rs:786）——收到 imm 且 header 全零，说明这不是协议消息而是 `write_with_imm` 的纯通知，转 `handle_write_imm` 直送 imm channel（agent.rs:366-371）。

## ③ 外部连接

- **向 lib.rs**：`Rdma` 的 `agent: Option<Arc<Agent>>` 字段（lib.rs:1252）由 `init_agent`（lib.rs:1443）填充。十个上层 API 是 Agent 的薄包装：`send`（lib.rs:1667）/`send_with_imm`（lib.rs:1944）/`receive`（lib.rs:2012→`receive_with_imm` lib.rs:2361）/`receive_write_imm`（lib.rs:2431）/`request_remote_mr`（lib.rs:3079）/`send_local_mr`（lib.rs:3214）/`send_remote_mr`（lib.rs:3348）/`receive_local_mr`（lib.rs:3431）/`receive_remote_mr`（lib.rs:3494）——agent 为 None 时统一报 "Agent is not ready"。
- **向 queue_pair**：一切收发最终走 `qp.receive_sge`/`qp.send_sge`（agent.rs:363/676）。
- **向 rmr_manager**：`Agent::new` 时创建（agent.rs:89），handle_request 的 AllocMR/ReleaseMR/SendMR 三类都操作它（agent.rs:457/467/495）。
- **向 mr_allocator**：远端要内存时用本端 allocator 分配（agent.rs:437）。

## ④ 数据流

**请求方向**（本地发起，agent.rs:641 `send_request_append_data`）：

1. 建容量 2 的 channel，随机 `AgentRequestId`（u64，agent.rs:827-834）经 `insert_until_success` 挂进 `response_waits`；
2. 请求序列化进 `REQUEST_HEADER_MAX_LEN` 大小的 header_buf（agent.rs:660-671），用户数据 slice 追加其后；
3. `qp.send_sge(&lms, imm)` 发出（agent.rs:676）；
4. `tokio::time::timeout(RESPONSE_TIMEOUT, rx.recv())` 等 5s（agent.rs:43/677）——超时报 TimedOut，保证对端僵死时本端不死等。

**响应方向**：对端 Agent 的 `handle_response`（agent.rs:529）按 request_id 从 `response_waits` 摘表 `try_send` 唤醒等待者；找不到 id 报 "request id is missing in waiting list"（等待方已超时撤退）。

**三个典型 RPC 全链**：

- `request_remote_mr`（agent.rs:603→Agent 包装 lib.rs:3079）：AllocMR 请求 → 对端 `handle_request` 的 AllocMR 分支（agent.rs:435-465）：`allocator.alloc_zeroed`（用 `rmr_manager.max_rmr_access` 与其 pd，注意不是默认 pd）→ 造带 ddl 的 token → `rmr_manager.record_mr` 挂账 → 回 token；本端拿 token 构造 `RemoteMr::new_from_token(token, Some(AgentInner))`（agent.rs:616-619）。
- `send_local_mr`（agent.rs:138-160）：本端 MR 先 `record_mr` 挂账（防对端不认领时泄漏）再发 SendMRKind::Local(token)；对端转成 `RemoteMr` 推入 remote_mr_send（agent.rs:481-494）。
- `send_data` 分块传输（agent.rs:215-250）：按 `max_msg_len()` 把长 MR 切成 ≤512 字节的段循环发送——**Agent 数据面有 512 字节硬上限**（`assert!(data_len <= self.max_sr_data_len)`，agent.rs:648），大块传输请走 `write`/`read` 单边路径。

**归还链**：`RemoteMr::drop`（memory_region/remote.rs:63-78）发现自带 agent 时 spawn `AgentInner::release_mr`（agent.rs:629）异步发 ReleaseMR；对端 `rmr_manager.release_mr` 摘账后 MR 随 LocalMr drop 释放。`send_remote_mr` 里还有一处精细的 `mem::forget(mr)`（agent.rs:172-173）：SendMR-Remote 本身就会触发对端释放，跳过析构防止双重 ReleaseMR。

## ⑤ 设计决策

- **为何用 mpsc 而非 oneshot/LockFreeCuckooHash**：源码注释（agent.rs:33-34、cq_event_listener.rs:13-14 同款）直言——oneshot Sender 需要 ownership 才能 send，从并发哈希表里拿不出来；mpsc Sender 可 clone 可存取。
- **响应不重要就丢弃**：`send_local_mr` 对响应 `let _ =`（agent.rs:157），`send_remote_mr` 却要检查 Timeout/RemoteAgentErr（agent.rs:174-191）——前者本地已挂账有超时兜底，后者必须确认对端已收。
- **`handle_request` 的 AllocMR 分支用 `unreachable!` 处理 record_mr 失败**（agent.rs:454-462）：新分配的 MR 不可能已在表里，这是把不变量写进代码。
- **10 个常驻接收循环 vs 单循环**：单循环会被慢处理阻塞 RQ；detach 处理任务让接收面永不饥饿，代价是消息乱序到达（靠 request_id 配对，不靠到达顺序）。
- 5s `RESPONSE_TIMEOUT` 与 rmr 的 60s（rmr_manager.rs:15）构成两级兜底：前者管单次 RPC，后者管整个 MR 生命周期。

## ⑥ 新人提示

1. Agent 协议走的是 **QP 的 SEND/RECV 通道**——与你的 `send`/`receive` 数据共用一条 RQ，10 个常驻 receive WR 意味着 RQ 余量有限（默认 `max_recv_wr=10` 全被 Agent 占用，用户 raw 模式需自己调大 `set_qp_max_recv_wr`）。
2. `request_remote_mr` 得到的 RemoteMr 有 ddl；过期后 `write` 并不会在 QP 层被拦（timeout_check 要自己调，remote.rs:12），对端超时释放后写会得到 Remote Access Error（completion_queue.rs:245 WCError::RemAccessErr）。
3. 排查"Agent is not ready"：先查是否 raw 模式（lib.rs:1448）、再查是否在 connect 完成前调用。
4. 改协议结构体（如给 MrToken 加字段）必须同步更新 `REQUEST_HEADER_MAX_LEN` 的实测清单（agent.rs:734-788）与 `CLEAN_STATE` 长度断言，否则 56 字节哨兵失配。
5. 协议消息全部明文 bincode、无鉴权——Agent 端口即信任边界，不要暴露在不受信网络。
