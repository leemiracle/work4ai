# 12 测试十件：同进程双端的测试骨架与失败断言

> 对象：`tests/` 下 10 个文件，共 781 行、21 个测试——`test_utilities.rs`（46 行）、`atomic.rs`（100）、`cancel_safety.rs`（47）、`device.rs`（10）、`imm.rs`（84）、`loop.rs`（52）、`mr_slice.rs`（219）、`rmr_access.rs`（77）、`rmr_timeout.rs`（102）、`time.rs`（44，不含测试）。它们只走对外接口；前面各篇讲的机制，在这里能看到哪些被测试钉住了。

## ① 角色定位

这 10 个文件是集成测试：每个文件单独编成一个测试二进制，只用 `async_rdma::…` 的公开接口驱动库，不引用内部模块。被钉住的行为有六类：两端收发与并发（`loop.rs`）、立即数（`imm.rs`、`device.rs`）、原子操作（`atomic.rs`）、内存切片（`mr_slice.rs`）、远端内存的权限与期限（`rmr_access.rs`、`rmr_timeout.rs`）、操作被取消后的内存保护（`cancel_safety.rs`）。

21 个测试里有 13 个带 `#[should_panic]`。测试把两端各写成一个函数，让其中一端在库返回错误时 `unwrap`，用 panic 表示“库确实拒绝了”。读本目录先记住这一条：多数测试验证的不是“能跑通”，而是“不该成功的操作没有成功”。

两端并不在两台机器上：服务端与客户端是同一进程里的两个线程（test_utilities.rs:37、test_utilities.rs:39），建连走回环地址（test_utilities.rs:45），RDMA 流量走本机设备——持续集成调用 `scripts/run.sh`，用的是 Soft-RoCE 设备（run.sh:59）。

## ② 内部结构

| 文件 | 模块（所在行） | 测试数 | 内容 |
|---|---|---|---|
| `test_utilities.rs` | 无 | 0 | 两端对跑的骨架 |
| `atomic.rs` | `cas::success` / `wrong_align` / `wrong_len`（atomic.rs:8、atomic.rs:38、atomic.rs:70） | 3 | 比较并交换 |
| `cancel_safety.rs` | 无 | 1 | 取消后的锁状态 |
| `device.rs` | `imm_flag`（tests/device.rs:1） | 1 | 立即数标志只能设一次 |
| `imm.rs` | `send_with_imm` / `write_with_imm`（imm.rs:6、imm.rs:51） | 2 | 带立即数的发送与写 |
| `loop.rs` | 无 | 1 | 10 个并发接收对 10 次发送 |
| `mr_slice.rs` | `local_mr_slice` / `local_mr_slice_overbound` / `remote_mr_slice` / `remote_mr_slice_overbound`（mr_slice.rs:10、mr_slice.rs:48、mr_slice.rs:111、mr_slice.rs:147） | 8 | 切片的地址换算与越界 |
| `rmr_access.rs` | `send_local_mr` / `request_remote_mr`（rmr_access.rs:7、rmr_access.rs:37） | 2 | 权限不足的远端内存 |
| `rmr_timeout.rs` | `send_local_mr` / `request_remote_mr` / `timeout_check`（rmr_timeout.rs:7、rmr_timeout.rs:36、rmr_timeout.rs:66） | 3 | 过期的远端内存 |
| `time.rs` | `time`（time.rs:1） | 0 | 两种取时间方式的微基准 |

骨架只有 46 行。类型别名 `RdmaFn<R> = fn(Rdma) -> R`（test_utilities.rs:7）规定每个端函数拿走一个 `Rdma`；`server_wrapper` 与 `client_wrapper` 各带 `#[tokio::main]`（test_utilities.rs:9、test_utilities.rs:18），分别用 `listen`（test_utilities.rs:14）与 `connect`（test_utilities.rs:23）建连，再调用端函数；`test_server_client`（test_utilities.rs:29-42）起线程并等待；`get_unused_ipv4_addr`（test_utilities.rs:44-46）挑端口。除 `device.rs` 与 `time.rs` 外，每个文件首部都有一句 `mod test_utilities;`（atomic.rs:1、mr_slice.rs:4），骨架因此被编进每个二进制；`test_utilities.rs` 自己也是一个二进制，里面 0 个测试。

## ③ 外部连接

建连只用到 `RdmaBuilder::default()` 加 `listen` 与 `connect`，唯一改配置的地方是 `set_max_rmr_access`（rmr_access.rs:58）。数据面用到 `send`、`receive`（loop.rs:13、loop.rs:40），带立即数的四个方法（imm.rs:17、imm.rs:26、imm.rs:62、imm.rs:70），`read`、`write`（cancel_safety.rs:17、cancel_safety.rs:27）与 `atomic_cas`（atomic.rs:16）。内存的来去用到 `alloc_local_mr`（cancel_safety.rs:11）、`alloc_local_mr_with_access`（rmr_access.rs:23）、`request_remote_mr`（atomic.rs:13）与带超时的版本（rmr_timeout.rs:47）、`send_local_mr`（mr_slice.rs:115）与带超时的版本（rmr_timeout.rs:23）、`send_remote_mr`（atomic.rs:18）、`receive_local_mr`（atomic.rs:24）、`receive_remote_mr`（mr_slice.rs:119）。访问内存还要引入 `LocalMrReadAccess`、`LocalMrWriteAccess`（cancel_safety.rs:2、cancel_safety.rs:3）与 `MrAccess`（loop.rs:2）。

外部依赖只有两件是测试专用的：`portpicker` 负责挑端口（Cargo.toml:44），`minstant` 只被 `time.rs` 用到（Cargo.toml:43）。异步运行时固定在 tokio 1.29.1（Cargo.toml:33）。

运行方式分两步：先 `cargo test --features="cm raw"`（run.sh:68），再单独跑取消安全性那一个（run.sh:69）。后者被文件首行的 `#![cfg(feature = "cancel_safety_test")]`（cancel_safety.rs:1）整体挡住，feature 定义在 Cargo.toml:52；不带它时这个二进制里是 0 个测试。`raw` 与 `cm` 是为示例准备的（篇 10、篇 11），`tests/` 里没有用到只有它们才提供的接口。

## ④ 数据流

**(a) 骨架的一次运行。** `test_server_client` 先挑一个地址（test_utilities.rs:36），把服务端函数放进一个线程（test_utilities.rs:37），睡 1 秒（test_utilities.rs:38），再把客户端函数放进另一个线程（test_utilities.rs:39）；然后先等客户端结束，再等服务端结束（test_utilities.rs:40-41）。两次 `unwrap` 的含义不同：外层处理“线程 panic 了”，内层处理“函数返回了 `Err`”——两种情况都会让测试 panic。

所以 `#[should_panic]` 有两条到达路径。带消息的三个测试（atomic.rs:64、atomic.rs:95、tests/device.rs:5）断言的是 panic 负载里的子串：库返回 `Err`，错误文案原样出现在 `io::Error` 的调试输出里，断言于是落在库的文案上。例如 `wrong_len`（atomic.rs:78）：客户端用 `?` 把错误交给包装函数，panic 发生在测试线程的第二个 `unwrap` 上；`wrong_align`（atomic.rs:46-47）同理。两者的检查都在提交之前——`atomic_cas` 先看长度（lib.rs:1734-1738）再看对齐（lib.rs:1739-1743），都通过了才借一块 8 字节缓冲（lib.rs:1745）交给 QP（lib.rs:1746）。`imm_flag_double_set`（tests/device.rs:6-9）是同一类：第二次设置返回 `AlreadyExists`（lib.rs:1013-1030）。

**(b) 权限与期限。** `rmr_access.rs` 的两个测试让对端拿到一块不可远端写的内存。`send_local_mr` 模块里，客户端借内存时限定为 `LocalWrite | RemoteRead`（rmr_access.rs:22-23）并发给服务端（rmr_access.rs:24），服务端收到后 `write`（rmr_access.rs:14-16）。`request_remote_mr` 模块反过来：服务端把可借出内存的访问上限设成同样两个标志（rmr_access.rs:56-60），客户端申请（rmr_access.rs:47）后 `write`（rmr_access.rs:49）；对端处理申请时按这个上限分配（agent.rs:437-442），标志随令牌传回（local.rs:214）。库在提交前不检查远端权限——`write_sge` 只有登记、提交、等完成三步（queue_pair.rs:1027-1038）——错误是完成项带回来的（`RemAccessErr`，completion_queue.rs:245）。

`rmr_timeout.rs` 的前两个测试换成“过期”。`send_local_mr` 模块里，客户端借出内存时给出 100 毫秒（rmr_timeout.rs:23-25），持有方的代理登记这块内存并启动一个定时器（agent.rs:153）；到期后定时器通知管理器把它从账上摘掉（rmr_manager.rs:108-131、rmr_manager.rs:160），内存随之下线，服务端 200 毫秒后的 `read` 得到错误完成项（rmr_timeout.rs:13-15）。`request_remote_mr` 模块是另一个方向：客户端带 100 毫秒申请（rmr_timeout.rs:46-49），200 毫秒后 `write` 同样失败（rmr_timeout.rs:52-54）。只有 `timeout_check` 是正向测试（rmr_timeout.rs:66-102）：`timeout_check()` 直接比对令牌的截止时间（remote.rs:12-14），过期后 `send_remote_mr` 返回 `Err`（rmr_timeout.rs:83-84）。这一次是软件检查：对端在账上找不到这块内存，回一个“超时”应答（agent.rs:495-507），本端转成错误（agent.rs:177-179）。没过期的那块则写、发都成功（rmr_timeout.rs:92-94）。

**(c) 切片。** 本地切片由 `get` / `get_mut` 产生：区间不合法就返回 `None`（local.rs:434、local.rs:472），合法则用起始地址加偏移得到新地址（local.rs:437-442）。正向测试核对四个切片的地址与长度（mr_slice.rs:24-31），再借可变切片写入五个字节（mr_slice.rs:32-34）。三个越界测试分别给出倒序区间（mr_slice.rs:56）、空区间（mr_slice.rs:76）、多一个字节的区间（mr_slice.rs:95），测试对 `None` 做 `unwrap` 而 panic。远端切片同理，但返回的是 `io::Result`，错误文案是 “wrong range of rmr”（remote.rs:96-99）；三个越界测试在客户端（mr_slice.rs:163、mr_slice.rs:186、mr_slice.rs:209），每个先睡 1 秒（mr_slice.rs:160），等对端把内存发过来。

**(d) 取消。** `cancel_safety.rs` 把两次操作放进 100 毫秒的超时里（cancel_safety.rs:16-20、cancel_safety.rs:26-30）。为了确定超时先到，`cancel_safety_test` 这个 feature 让完成事件监听器每次轮询到完成项后先睡 1 秒再分发（cq_event_listener.rs:148-150；常量在 cq_event_listener.rs:41-42）。操作登记时对本地内存取锁：`write` 的本地侧是数据来源，取读锁（queue_pair.rs:1027-1029）；`read` 的本地侧是落点，取写锁（queue_pair.rs:1002-1004）。两种锁都是试探式的，取不到就返回 “is locked by other ops”（cq_event_listener.rs:203-205）。锁的持有者不是 Future，而是登记表里的那一条（cq_event_listener.rs:223-226），要等对应完成项被轮询到才随表项一起释放（cq_event_listener.rs:152）。Future 被丢弃后表项还在，完成项迟到时只打一条警告（cq_event_listener.rs:155-157）。

于是第一次 `write` 超时后，这块内存不可写、可读（cancel_safety.rs:21-22；两个判断分别来自 local.rs:356-358 与 local.rs:225-227），`read` 立刻被拒（cancel_safety.rs:23），`write` 照常成功（cancel_safety.rs:24）。第二次换成 `read` 超时后，读写都被拒（cancel_safety.rs:31-34）。

**(e) 立即数与并发。** `imm.rs` 先发两次带立即数的 `send`，再发两次普通的 `send`（imm.rs:17-20）；服务端交替用 `receive_with_imm` 与 `receive` 接收：前者拿到 `Some(123)`，后者忽略立即数，再次 `receive_with_imm` 时得到 `None`（imm.rs:26-39）。原因在完成项的判定：`receive` 只是 `receive_with_imm` 丢掉立即数（lib.rs:2012-2015），而有没有立即数取决于完成项里的标志位是否等于 `IBV_WC_WITH_IMM`（completion_queue.rs:189）。`write_with_imm` 模块由对端用 `receive_write_imm` 取回立即数（imm.rs:70-71）。`loop.rs` 让服务端并发挂 10 个 `receive`（loop.rs:10-17），客户端发 10 次、每次发送前睡 1 毫秒（loop.rs:36）；注释解释了原因：同机运行时接收方忙不过来，发送方网卡会反复重传（loop.rs:31-35），对应的完成错误是 `RnrRetryExc`（completion_queue.rs:251）。

## ⑤ 设计决策

- **两端同进程，各带一个运行时。** 两个线程、两个 `#[tokio::main]`（test_utilities.rs:9、test_utilities.rs:18），测试不需要第二台机器，也不需要配置地址。代价是有些行为在这里成立、跨机器并不成立，见⑥第 4 条。
- **失败用 panic 表达，而不是断言 `is_err()`。** 13 个 `should_panic` 里 3 个带消息，能落到库的文案上；其余 10 个不带消息，任何 panic 都算通过。
- **“取消”只取消等待，不取消操作。** 超时丢弃的是 Future；工作请求已经交给网卡，照样执行——第一次被取消的 `write` 实际上已经写到了对端。库里选择让这块内存在完成之前保持上锁：被取消的操作之后内存不会被误用，但也用不了，直到完成项到来。
- **用一个 feature 放慢监听器来测取消。** feature 本身是空的（Cargo.toml:52），只在库里两处 `#[cfg]` 生效（cq_event_listener.rs:41、cq_event_listener.rs:148）；默认构建里没有这 1 秒。
- **本地切片返回 `None`，远端切片返回 `Err`。** 前者是纯内存上的地址换算；后者要带着令牌交给对端使用（remote.rs:101-108），错误类型因此更正式。对调用方来说是两套写法。
- **`time.rs` 留的是一次取舍的记录。** 它比较“用 TSC 换算”与“`SystemTime` 相加”两种算法（time.rs:25-35、time.rs:37-43），注释说明期限要跨机器传递，所以库选了 `SystemTime`（time.rs:11-14）。令牌里的截止时间就是这个类型（memory_region/mod.rs:56），生成表达式与基准里的相同（local.rs:205-218）。

## ⑥ 新人提示

1. 不带消息的 `should_panic` 有 10 个（mr_slice.rs:65、mr_slice.rs:84、mr_slice.rs:104、mr_slice.rs:168、mr_slice.rs:191、mr_slice.rs:213、rmr_access.rs:30、rmr_access.rs:65、rmr_timeout.rs:29、rmr_timeout.rs:59）。建连失败、线程 panic 都会让它们通过；排查时不要只看“测试过了”。
2. 失败测试的另一端常常永远在等：`wrong_align` 与 `wrong_len` 里服务端停在 `receive_local_mr` 上（atomic.rs:24），`rmr_access.rs:61`、`rmr_timeout.rs:40` 同样。测试能结束，是因为出错的一端先返回、测试线程随即 panic、进程退出。给这些测试补上“等两端都结束”的代码会挂死。
3. 骨架先等客户端、再等服务端（test_utilities.rs:40-41），所以服务端的 panic 要等客户端结束后才显现。本地越界测试里 panic 的一端是服务端（mr_slice.rs:56），它能被看到，是因为客户端是空函数、立即返回（mr_slice.rs:60-62）。
4. `imm.rs` 把一个装着 `String` 的结构体整块写进内存（imm.rs:8、imm.rs:15），服务端直接把其中的字节当指针解引用（imm.rs:28）。这只有在两端同进程时才成立，别把这种写法搬进示例。
5. 端口先挑后用，中间有窗口（test_utilities.rs:44-46）；起线程前固定睡 1 秒（test_utilities.rs:38）。机器负载高时这两处都可能出问题，复现失败先单独重跑。
6. `tests/device.rs` 名不符实：名字像在测设备，实际只测立即数标志（tests/device.rs:6-9），而且第一次设置会把进程级的静态变量改成 2（lib.rs:1024-1026；默认值 3 的由来见 lib.rs:1011 的注释）。它独占一个二进制，不要把这些用例并进别的文件。
7. `atomic.rs` 有三处注释写“分配 8 字节”，实际代码分配的是 16 字节与 4 字节（atomic.rs:42-43、atomic.rs:74-75）；`wrong_len` 的服务端断言 8 个字节（atomic.rs:89），而那块内存只有 4 个字节——客户端先失败，这一行从未执行。比较值 0 之所以成立，是因为对端申请路径分配的内存是清零的（agent.rs:437-442）。
8. 空区间也被拒绝：`i.start >= i.end` 就返回 `None`（local.rs:434），拿不到长度为 0 的切片。倒序区间 `2..0` 在两个文件位置都要加 `#[allow(clippy::reversed_empty_ranges)]`（mr_slice.rs:55、mr_slice.rs:162）才能过 lint。
9. 提交失败时锁不释放：`QueuePairOps` 在提交返回不可重试的错误后直接返回，留下一行 “TODO: deregister wrid”（queue_pair.rs:1313-1316），登记表里的表项连同锁一起留下。在监听器存活期间，对同一块内存的操作会一直收到 “is locked by other ops”。
10. `read_sge` 与 `write_sge` 等待完成时如果通道关闭，错误文案是 “agent is dropped”（queue_pair.rs:1010、queue_pair.rs:1035），说的其实是完成事件监听器。
11. `time.rs` 不是测试：属性被注释掉了（time.rs:18），那个二进制里是 0 个测试，改它不会让持续集成变红。
12. 本篇的结论来自读源码，没有在设备上运行这些测试。(b) 里完成项的具体错误状态是按 verbs 语义对照枚举得出的。
