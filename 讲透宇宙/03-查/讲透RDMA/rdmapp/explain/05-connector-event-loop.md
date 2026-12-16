# 05 · connector / event_loop / socket 家族——TCP 带外建链编队

> 文件：`examples/include/socket/`（event_loop/channel/tcp_connection/tcp_listener 四件）+ `examples/`（connector.cc/acceptor.cc/qp_transmission.cc 三件）。

## ① 角色定位

RC 队列对要工作，两端必须先交换 lid/qpn/psn/gid 四元组再各自迁 RTR/RTS——verbs 本身不管这件事。rdmapp 的答案：**普通 TCP + 自定义线格式做带外交换**。五层组件：

- **event_loop**：单线程 epoll 引擎，用户放独立线程跑（README.md:24）；
- **channel**："fd+读写回调"注册单元，epoll 事件到协程 resume 的粘合层；
- **tcp_connection / tcp_listener**：非阻塞 connect/read/write/accept 包成 awaitable；
- **qp_transmission**：QP 四元组线格式（serialize + 两段式接收）；
- **connector / acceptor**：编排层——建 TCP、换 QP 信息、迁状态机，产出 RTS 态 `shared_ptr<qp>`。

**组件位置**：全在 `examples/` 下编为独立 `rdmapp_examples` 静态库（CMakeLists.txt:114-128，7 个 .cc），库本体只有 verbs 封装（CMakeLists.txt:45-54，8 个 .cc）——"库只管 verbs，建链给参考实现"是有意分层：可换 rdma_cm 或自己的 RPC，qp 的两类构造（03 篇）正好对应两种接管方式。

## ② 内部结构

**event_loop（event_loop.h:18-37）**：`epoll_fd_` + `close_event_fd_`（eventfd，管优雅停机）+ `max_events_`（默认 10）+ `shared_mutex` 保护的 **fd→`weak_ptr<channel>` 表**（event_loop.h:19-23）。构造三步：epoll_create1、eventfd、close fd 注册进 epoll（event_loop.cc:50-61）。`loop()`（114-159）：`epoll_wait` 无限阻塞（118）→ EINTR 重试（119-121）→ 命中 close_event_fd 置退出标志（128-131）→ 其余事件查表 lock() 出 channel（132-137），EPOLLIN/ERR 调 `readable_callback()`、EPOLLOUT/ERR 调 `writable_callback()`（139-152）；weak_ptr 失效则清表（153-156）。`close()` 写 eventfd 唤醒 epoll_wait（161-165）。

**channel（channel.h:16-40）**：持 fd + loop + 两个 `std::function` 回调（初值 noop，channel.cc:24）。**一次性语义**是灵魂：`readable_callback()/writable_callback()` 触发前先把自己从 epoll 注销（channel.cc:36/41）再调用户回调——注册即等一次事件，用完自动摘除，不重复触发。`wait_readable()/wait_writable()` 用 `shared_from_this()` 注册（channel.cc:45-51），与 weak_ptr 表配合：channel 析构（63-72）后 epoll 残留事件 lock() 失败也安全。静态 `set_nonblocking`（26-31）。

**tcp_connection（tcp_connection.h:17-52）**：两个 awaitable。`connect_awaitable`（构造 tcp_connection.cc:25-68）：getaddrinfo AF_UNSPEC（32）遍历候选，逐个 socket→包 channel→非阻塞 connect（53）→EINPROGRESS 视为在途（55）→成功即 break（61-62）；`await_ready` 只在同步连上时为 true（70）；`await_suspend` 设 writable 回调=resume 后 wait_writable（72-76）；`await_resume` 用 `getsockopt(SO_ERROR)` 定论（78-87，82 行）。`rw_awaitable`（98-144）：`await_ready` **乐观先做一次 IO**（114-125）——成功立即完成免注册，EAGAIN 才挂起；`await_suspend` 按读写向注册回调（127-136）；`await_resume` 若挂起过补一次 do_io（138-144）。

**tcp_listener（tcp_listener.h:15-34）**：listen channel 的 accept_awaitable 封装（accept_awaitable 是 tree-sitter 盲区手补的嵌套协程类之一）。

**qp_transmission（qp_transmission.cc）**：`send_qp`（7-21）——qp.serialize 后循环 send 至发完，n==0 抛 "remote closed unexpectedly"（14-16）；`recv_qp`（23-60）**两段式**——先收满 30 字节定长头（qp.h:26-27），deserialize 出 user_data_size，>0 再收第二段（44-57）。

**connector（connector.cc）**：核心是 static 协程 `from_tcp_connection`（22-34）——本地建 INIT 态 QP（26）→ `send_qp` 发四元组（27）→ `recv_qp` 收对端（28）→ rtr（29-30）→ 搬 user_data（31）→ rts（32）。`connect()`（49-55）= TCP 建连 + 上述编排。**acceptor（acceptor.cc）**：`accept()`（51-61）镜像反向——listener accept（52）→ 包 tcp_connection（53）→ **先 recv_qp**（54）→ 用远端四元组直接构造 qp（55-57，构造内自动 rtr+rts）→ 搬 user_data（58）→ send_qp 回发（59）。

## ③ 外部连接

- **向库本体伸手**：connector/acceptor 构造收 pd/recv_cq/send_cq/srq（connector.h:40-43、acceptor.h:55-57），产 `shared_ptr<qp>`；qp_transmission 只用 qp::serialize/deserialize；connect/accept/send_qp/recv_qp 全是 `task<T>` 协程（01 篇），挂起/恢复发生在 event_loop 线程的 channel 回调里。
- **与 rdma_cm 的对照**：内核 rdma_cm 把地址交换+QP 迁移+事件通知全收进内核服务；rdmapp 选用户态 TCP 自控协议——user_data 可夹带应用数据（qp.h:31-32，随线格式透传），且不依赖 rdma_cm 部署。infinity 等库的 TCP 带外交换是同类思路——"控制面走 TCP，数据面走 RDMA"。

## ④ 数据流：两端建链完整时序

```
客户端 connector.connect()                服务端 acceptor.accept()
──────────────────────────                ────────────────────────
tcp_connection::connect                    tcp_listener::accept
 getaddrinfo→socket→非阻塞                  (listen fd 构造时已注册)
 ::connect → EINPROGRESS                   epoll 唤醒 → accept resume
 await_suspend: wait_writable              recv_qp(connection)
 event_loop: EPOLLOUT ──────────────────►   ①收 30B 头 ②收 user_data
 await_resume: SO_ERROR=0 ✓                构造 qp(远端四元组,pd,cqs) ← 即 RTS
from_tcp_connection:                        send_qp 回发 serialize
 ①make_shared<qp>(pd,cqs) ← INIT ───────►  co_return local_qp
 ②send_qp 发 30B+user_data
 ③recv_qp 收对端头+user_data ◄─────────
 ④rtr(对端 lid/qpn/psn/gid) ⑤rts()
 co_return qp_ptr (RTS)
此后两端 qp 均可收发；TCP 连接随协程帧析构关闭
```

顺序约定：**客户端先发后收，服务端先收后发**（connector.cc:27-28 vs acceptor.cc:54-59）——两端同跑 connector 会互等 30 字节头死锁；"角色不对称"由使用者选 connector/acceptor 保证。

## ⑤ 设计决策

1. **自研 epoll 循环而非 rdma_cm**：控制面协议完全自控（线格式、user_data、错误语义），无 rdma_cm 部署依赖；代价是手写非阻塞 connect 语义（SO_ERROR 定论，tcp_connection.cc:82）。分层放 examples 表明是**可替换参考实现**而非库契约。
2. **一次性回调 + weak_ptr 表**：channel 回调触发前自动注销（channel.cc:36/41），配 weak_ptr 表（event_loop.h:23）——消灭"事件触发时对象已死"和"重复触发"两类经典 bug；每个 awaitable 挂起前重设回调（tcp_connection.cc:128-135）。
3. **乐观 IO 快路径**（tcp_connection.cc:114-125）：await_ready 先试 read/write，命中连 epoll 注册都省——回环场景多数 IO 一次成功的零开销快路径。
4. **两段式线格式**（qp_transmission.cc:23-60）：30 字节定长头定界 + user_data 长度自知——无魔数无版本号，最简可用；扩展需自行加版本字段。
5. **eventfd 优雅停机**（event_loop.cc:161-165）：close() 写 1 唤醒阻塞的 epoll_wait，helloworld.cc:126-127 收尾即走此路径——比 pthread_cancel 优雅，比忙等省电。
6. **单线程 loop + 协程并发**：socket 协程共享一个 event_loop 线程（helloworld.cc:114-115），建链并发度受限于此；数据面完成走 executor 4 线程（06 篇）——控制面简单、数据面吞吐。

## ⑥ 新人提示

- **忘了跑 loop() 全部卡死**：`new_loop()` 后必须有线程执行 `loop->loop()`（README.md:24、helloworld.cc:115）。
- **收尾顺序**：先 `loop->close()` 再 `looper.join()`（helloworld.cc:126-127）。
- **user_data 夹带**：connect 前往 qp 里塞不行（qp 还没建）——它随线格式走（qp.cc:71-73 序列化、connector.cc:31/acceptor.cc:58 反向搬运），两端都拿到 `qp->user_data()`（qp.h:420）。
- **改协议先改 kSerializedSize**：qp_header 增删字段同步 qp.h:26-27 常量，两端不一致时 recv_qp 卡在等头。
- **TCP 连接生命周期**：建链完成即无用，随协程帧析构（channel.cc:63-72）——无连接池概念。
- **EINTR/EAGAIN 无处不在**：epoll_wait（event_loop.cc:119）与读写路径都处理了；写自定义协程同样先乐观 IO 再挂起（tcp_connection.cc:114-125 是模板代码）。
- **图谱注记**：accept_awaitable（tcp_listener.h:19-30）等嵌套协程类是 tree-sitter 盲区手补节点，与 task.h/mr.h 的补齐同源。

建链完成、QP 进入 RTS，剩下的最后一环：完成事件如何从 CQE 变成 `h.resume()`——第 06 篇 cq_poller。
