# 05 RemoteMrManager：远端 MR 的台账与 60 秒生死线

> 对象：`src/rmr_manager.rs`（175 行全文）+ 消费方 agent.rs 的三处调用 + `RemoteMr::drop` 归还链（memory_region/remote.rs:63）。关联 `MrToken`（memory_region/mod.rs:46）。

## ① 角色定位

`RemoteMrManager`（rmr_manager.rs:24）是"替对端保管的内存"的账房。RDMA 单边操作要求远端内存先注册并交出 rkey，于是产生一个分布式难题：**本端分配的 MR 交给了对端使用，对端崩溃或忘记归还怎么办？** 本地进程的 RAII 救不了跨机所有权。这个 175 行的小模块用"HashMap 台账+每 MR 一个定时器"给出答案：MR 交出去时挂账起表，60s（`DEFAULT_RMR_TIMEOUT`，rmr_manager.rs:15）内对端不认领/不归还，定时器引爆、账房自动清仓——内存与 ibv 注册随 LocalMr 的 drop 一并回收。

注意方向：它管的不是"我手里的远端 MR"（那是 `RemoteMr`，纯 token 视图），而是"我分配出来、正在被远端使用的本地 MR"。两侧各有一本账，通过 Agent 协议对齐。

## ② 内部结构

结构体五字段（rmr_manager.rs:24-35）：

- `mr_map: RmrMap`（:21）——`Arc<Mutex<HashMap<MrToken, (LocalMr, oneshot::Sender<()>)>>>`，键是 token（addr/len/rkey/ddl/access 五元组，mod.rs:46-63），值是 MR 本体加一个**取消定时器用的 oneshot Sender**；
- `timer_tx: mpsc::Sender<MrToken>`（缓冲 1000，:12）——定时器到点后把 token 汇报给 monitor 的通道；
- `handler: JoinHandle`——`timeout_monitor` 任务句柄，`Drop`（:171-175）abort；
- `pd` 与 `max_rmr_access`（:32-34）——对端请求分配 MR 时使用的 PD 与权限上限（由 `Agent::new` 传入，agent.rs:89）。

四个自由函数构成机制：`record_mr`（:53）挂账、`release_mr`（:81）销账、`mr_timer`（:102）定时竞速、`timeout_monitor`（:152）清仓循环、`remove_mr_from_map`（:135）公共销账原语。

## ③ 外部连接

- **创建**：`Agent::new`（agent.rs:89）以 `qp.pd()` 与 `max_rmr_access` 构造——每个连接一份账房，挂在 `AgentInner.rmr_manager`（agent.rs:594）。
- **三个业务入口**（全在 agent.rs `handle_request`）：
  1. AllocMR 分支（agent.rs:437-462）：对端 `request_remote_mr` 时，用本账房的 pd/access 分配 MR，`record_mr` 挂账（:457），token 回给对端——**挂账与交付原子完成**；
  2. ReleaseMR 分支（agent.rs:466-478）：对端 `RemoteMr::drop` 触发的归还，`release_mr` 销账（:467）；
  3. SendMR-Remote 分支（agent.rs:495-507）：对端 `send_remote_mr` 主动移交时，销账取出 LocalMr 推给上层 `receive_local_mr`（local_mr_send，:496）。
- **本端挂账入口**：`Agent::send_local_mr_with_timeout`（agent.rs:153）——把自己的 MR token 发给对端前先 `record_mr`，防对端收到 token 却永不 `receive_remote_mr`。
- **超时查询**：用户侧 `rmr.timeout_check()`（remote.rs:12-14）比对 token 的 ddl 字段（MrToken 默认 ddl=now+60s，mod.rs:55）。

## ④ 数据流

**挂账→竞速→回收**主线：

1. `record_mr(token, mr, timeout)`（rmr_manager.rs:53-78）：`insert` 进 mr_map；若 token 已存在报 "the MR used multiple times"（:71-76）——token 含地址与 rkey，重复即不变量破坏。插入成功后 spawn `mr_timer(timeout, release_rx, timer_tx, token)`（:67）。
2. `mr_timer`（:102-132）是一场 `tokio::time::timeout(timeout, release_rx)` 竞速：对端在 ddl 前归还 → `release_mr` 已把表项连 oneshot Sender 一起取出（:83）并 `release_tx.send(())`（:85）取消定时器，竞速落进"取消"分支（:116-122）仅 debug 日志；ddl 到了仍无人认领 → 落进"超时"分支（:110-115），`timer_tx.send(token)` 上报（:125）。
3. `timeout_monitor`（:152-169）单循环消费 timer_rx，`remove_mr_from_map` 摘账（:160）——被摘出的 `(LocalMr, oneshot)` 随作用域 drop：LocalMr→LocalMrInner Drop→jemalloc free→extent_dalloc_hook→`ibv_dereg_mr`（篇 06 的闭环）。摘不到（已被正常归还）仅 warn（:161-163）。

**正常归还链**（不踩定时器）：对端 `RemoteMr::drop`（remote.rs:63-78）spawn `AgentInner::release_mr`（agent.rs:629）发 ReleaseMR 请求 → 本端 handle_request 走 `rmr_manager.release_mr`（agent.rs:467）→ remove+cancel timer，返回的 LocalMr 由 debug 打印后 drop（agent.rs:474）。

**认领链**：对端 `send_remote_mr`（SendMRKind::Remote）→ 本端 `release_mr`（agent.rs:495）销账 → LocalMr 经 local_mr_send 递给 `receive_local_mr` 的等待者——**销账即移交所有权**，此后 MR 脱离 60s 生死线，回归普通本地 RAII。

## ⑤ 设计决策

- **为什么每 MR 一个定时器任务而不是一个扫描循环**：ddl 各不相同（token 带 timeout 参数，`request_remote_mr_with_timeout` 可自定义，lib.rs:3141），扫描需要最小堆与全局锁；spawn per-MR timer 把调度交给 tokio，代价是海量 MR 时的任务数——当前 60s 量级可接受。
- **"过期"没有重注册**（甄别任务书"rmr 过期与重注册"措辞）：源码中过期路径只有丢弃，没有任何 re-register 机制。`MrToken.ddl`（mod.rs:56）也只标注 "After ddl, this memory region **maybe** unavailable"——是软期限。真正会"复用已注销 MR"的场景在 jemalloc retain 侧（.cargo/config.toml:20 注释明言开 retain 须先实现 MR 重注册并回填 EXTENT_TOKEN_MAP），与本模块无关。换硬件想续期 MR：重新 `request_remote_mr` 是唯一正道。
- **QP 层不做 ddl 校验**：`write` 直用 rkey（work_request.rs:92），token 过期后的操作会得到硬件级 RemAccessErr（completion_queue.rs:245）而非优雅错误——`timeout_check()` 是留给用户的显式前置检查（doctest 用例 lib.rs:3113）。
- **表项与定时器双向持有**：map 存 oneshot Sender（取消权），timer 存 token（引爆权），二者只在一个 `Mutex` 临界区内交错，规避了"取消与引爆竞速"的第三态。
- `record_mr` 用 insert 返回值判重（:63-77）而非 contains+insert 两步——一次加锁内完成原子判重。

## ⑥ 新人提示

1. 看到 "can not find MR" 警告（rmr_manager.rs:138-141）先别慌：多半是 ReleaseMR 与 60s 超时撞车（定时器刚引爆、归还请求后到），monitor 的 warn 分支就是为此留的。
2. `request_remote_mr` 默认 60s 有效期是**对端账房的容忍期**，不是你本端的：拿到 RemoteMr 慢慢用没问题，但对端 60s 后已把真身释放——务必在自己的时限内完成 write/read 并让 Drop 触发归还（Agent 在 Drop 里异步发 ReleaseMR，remote.rs:73-74，**Drop 不保证送达**，进程退出时可能留账等超时兜底）。
3. 长生命周期远端内存请 `send_remote_mr` 移交（脱离台账）或干脆走 `alloc_local_mr`+`send_local_mr` 反向授权。
4. 调试 60s 行为：`request_remote_mr_with_timeout(layout, Duration::from_secs(1))`（lib.rs:3141）缩短周期，配合 tracing 的 "mr_timer is going to wake up rmr_manager" 日志（rmr_manager.rs:110-113）观察引爆。
5. 该模块的 Mutex 是 parking_lot（rmr_manager.rs:2），跨 await 不持锁——所有锁作用域都在同步代码内，无跨 await 锁守卫问题（lock_utilities.rs 防的是另一类场景）。
