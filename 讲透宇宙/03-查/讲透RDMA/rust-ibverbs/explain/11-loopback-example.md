# 11 · examples/loopback.rs：74 行走完 RDMA 数据面最短闭环

> 源码：`ibverbs/examples/loopback.rs`（73 行 + 文档头；裸 `:N` 均指此文件）｜行号锚全源码核实

## ① 角色定位

这是 crate 的**门面示例**（模块文档 :1-2 自述"最小的完整数据面程序"）：一个 RC 队列对**连向自己的 endpoint**，post 一条接收一条发送，poll 两个完成。零带外交换、单机可跑——Soft-RoCE（`rdma link add rxe0 type rxe netdev <网卡>`，:4-6）即无硬件环境。74 行覆盖 L06-L10 全部安全层模块（device/context/pd/mr/qp/completion），是 onboard ④"核心链路"与 16 步 tour step-10 的载体，也是新人第一段该逐行敲掉的代码。与 tests/loopback.rs 的关系：示例是**叙述线**（每步一行注释讲为什么），测试是**穷举线**（同链路参数化成 60+ 用例）——见第 12 篇。

## ② 内部结构（73 行三段式）

- **环境引导（:8-16）**：`IBVERBS_TEST_DEVICE` 环境变量选设备（:9，空则取第一个 :13）；`ibverbs::devices()` →`.iter().find(...)`→`.open()`。设备枚举与匹配逻辑与测试基建 common/mod.rs:13-26 同款（示例内联、测试抽函数）。
- **资源搭建（:18-39）**：CQ/PD/GID/QP 四步，见第④节。
- **收发与收割（:41-72）**：16 字节 MR、先收后发、双 wr_id 轮询。

无 struct、无错误处理策略（全部 unwrap）——示例身份允许；测试版则全部 expect 带上下文消息。

## ③ 外部连接（图谱节点）

| 邻居 | 关系 |
|---|---|
| device.rs:14 `devices` | 入口；DeviceList Drop 调 ibv_free_device_list |
| context.rs:125/:230/:292 | `create_cq(16)`（builder 在 :125）；`alloc_pd()`（:230）；`routable_gid(1)`（:292，挑端口 1 的可路由 GID——RoCE 上是其 IPv4 RoCE v2 条目，:21-23 注释）|
| pd.rs:174/:255 | `create_qp::<Rc>(&cq,&cq,1)`（此刻即查端口要求 ACTIVE，pd.rs:182-183）；`pd.allocate(16, PERMISSIVE)` |
| qp.rs | `set_gid_index`（:600）/`build`（:895）/`endpoint`（:1175）/`handshake`（:1364）/`post_recv`（:2710）/`start_send`（:2751）/`send`（:1669）/`submit`（:1607）|
| completion.rs | `cq.poll()`（:1117）/`Completions::next`（:1039）/`wc.ok()`（:749）/`wc.wr_id()`（:742）|
| 其它示例递进 | devinfo（环境确认）→ **loopback（本篇）** → event_loop（通知驱动）→ doorbell_batching（批量收益）→ rdmacm_connect（免握手）/efa_srd |

## ④ 数据流：八拍全链

①**设备与上下文**（:10-16）：`devices()` 枚举→`open()` 建 Context。注意组1 勘误：`Device::open` 不真"打开"设备——设备由内核驱动持有，只建用户态上下文（device.rs:191-193）。

②**CQ 先行**（:18）：`ctx.create_cq(16).build()`——builder 模式（completion.rs:249/:321），16 是最小可演示容量。

③**PD 与 GID**（:19-27）：`alloc_pd()` 后 `routable_gid(1)`——**不是随便取 GID 表第 0 项**：RoCE 路由要挑真正可路由的条目（:21-23 注释），裸 Ethernet 环境即接口的 IPv4 RoCEv2 项。`.expect("no GID available")`（:26）是纯 IB 环境会撞的墙。

④**建 QP 自连**（:29-34）：`pd.create_qp::<Rc>(&cq,&cq,1)` 产 `QueuePairBuilder<Rc>`→`.set_gid_index(gid_index)`→`.build()` 产 `PreparedQueuePair`。收发共用一个 CQ（双 &cq）——loopback 单队列的最简选择。

⑤**握手**（:36-39）：`prepared.endpoint()` 打包 `{qp_num,lid,gid,psn,...}` → `prepared.handshake(endpoint)`——**"和自己交换"**（:36-37 注释）：两端本应是带外交换的两个 endpoint 是同一个。handshake 内部走完 RESET→INIT→RTR→RTS（qp.rs:134 状态机）。

⑥**缓冲**（:41-42）：`pd.allocate(16, PERMISSIVE)`——Box 所有权 MR；`mr.bytes_mut()[9] = 0x42`（:42）埋验证字节。**字节 9 的旅程**（:44-45 注释精讲）：发送 slice 从 8 起，故字节 9 = 发送片第 1 字节，落在接收片（0..8）的第 1 字节——:66 断言 `mr.bytes_mut()[1] == 0x42` 正是沿这条偏移链。

⑦**先收后发**（:46-49）：`post_recv([RecvRequest::new(2, &[mr.slice(..8)])])` wr_id=2 收半区；`start_send()`→`batch.op().signaled().send(1, &[mr.slice(8..)])`→`submit()`。**unsafe 只有两处**（post_recv/submit）——批量描述符由用户构造、缓冲生命周期无法静态穷尽验证，这是全库 unsafe 边界收敛设计的现场展示（onboard ⑥-3）。

⑧**收割循环**（:51-72）：`while !sent || !received` 双旗驱动；内层 `while let Some(wc) = completions.next()` 按需推进；`wc.ok().expect(...)` 把失败 WC 翻 WcError；`match wc.wr_id()` 分派——**1=发送完成、2=接收完成**，`_ => unreachable!()`（:69）钉死 CQ 上只有这两个来源。`assert!(!sent)`（:59）防重复完成。

## ⑤ 设计决策

1. **wr_id 当 IPC 用**：完成与请求的关联全靠这个 64 位用户值（post 时给、WC 时还）——示例用 1/2 字面量，测试用语义段（recv 千位/send 百位，如 loopback.rs:543/:553 的 1000+i 与 i）。
2. **先 post_recv 再 send**：RC 上对端 RNR 会退避重试，但 loopback 同一 QP 顺序执行，先收后发把窗口收为零——示例不引入任何时序悬念。
3. **同 MR 双 slice 分区**：一块 16 字节 MR 切收/发两半，演示 `slice()` 借出语义（mr.rs:160）而免两次 allocate——最小资源下最大化 API 展示。
4. **endpoint 自交换替代网络**：把"连接"抽象成 endpoint 值的交换而非网络动作——同一抽象在 rdmacm 里被换成内核代传（第 10 篇），在测试里被参数化成 connect_self 工具（tests/loopback.rs:76-91）。
5. **零 unwrap 之外的错误处理**：示例明确不教错误分支（那是 error.rs 与测试的事），保持"数据面最短路径"的叙述纯度。

## ⑥ 新人提示

- 跑前 `cargo run --example devinfo` 确认设备在；无硬件建 rxe（:4-6）。`IBVERBS_TEST_DEVICE=rxe0 cargo run --example loopback` 可指定。
- 改造练习（onboard ⑦）：①把两条 wr_id 对调观察 match 分派；②`<Rc>` 换 `<Ud>` 体会编译错（UD 无 endpoint/handshake，要走 activate——tests/loopback.rs:95-110 activate_self 是迁移模板）；③把单条 send 扩成 batch 3 条 + 只给最后一条 signaled，对比完成数。
- **poll 是忙等**（:53-72 循环无睡眠）：微秒级 loopback 无所谓，长等待要上 CompletionChannel（examples/event_loop.rs 是下一篇进化形态）。
- 与测试版差异速查：示例 unwrap vs 测试 expect 带语境；示例字面 wr_id vs 测试语义段；示例无 #[ignore]（随时可跑）vs 测试全 #[ignore]（需 `--ignored`）；示例硬编码 16 字节 vs 测试 `mr()` 工具（common/mod.rs:61-64）统一 PERMISSIVE。
