# 10 · rdmacm.rs：连接管理——CmId 状态机与阻塞 helper 的双层 API

> 源码：`ibverbs/src/rdmacm.rs`（2132 行；裸 `:N` 均指此文件）｜行号锚全源码核实

## ① 角色定位

rdmacm 解决 handshake 的带外交换痛点：`PreparedQueuePair::handshake`（qp.rs:1364）要求两端自己传 `QueuePairEndpoint`，而连接管理器在 **IP 地址**上跑——选设备、解析路途、协商 QP 参数全由内核 rdma_ucm 代劳（:3-7 模块文档）。文件是全库**唯一的两个半层级 API**：底层 `CmId`（:603）暴露状态机每一步 + 非阻塞 fd（:1217-1231，可挂 epoll/tokio）；上层 `Connector`/`Acceptor` 阻塞 helper（:1604/:1754）把交换驱动完还你 `Connection`（:1967）。模块文档（:1-77）本身就是双范式教程。**关键设计立场**（:15-17）：刻意不用 `rdma_create_qp`/`rdma_create_ep`——那会把 QP 生命周期绑死在连接上并锁死属性控制；这里你自建普通 QP，连接建好才还给你。feature 门控 lib.rs:326-327（Cargo.toml:35 `rdmacm = ["ffi/rdmacm", "nix/socket", "nix/net"]`）。

## ② 内部结构

- **枚举层**：`PortSpace`（:100-110，TCP=RC 常规选）；`CmEventType` 20 态 + Unknown（:128-176），From/Display 全量（:178-204/:221-250，Display 输出 C 头原名）。
- **限额表**：私有数据按调用与端口空间三档（请求 56/180 :290-296、应答 196/136 :300-306、拒绝 148/136 :310-316）——**56 = IB CM REQ 92 字节减 36 字节 IP 头**（:284-289：内核对 IP 寻址的 id 一律前置该头，IB 端口空间也是）。
- **通道层**：`EventChannel`（:375，`Arc<EventChannelInner>`）；inner（:379-388）持 `chan` 指针 + `shared` 标志（:384，**共享通道上到达的连接请求留在原地；独占通道上的迁去新通道**）+ `ids: Mutex<HashMap<usize, Weak<CmIdInner>>>`（:387，**事件路由表，Weak 不延寿 id**）。`poll_cm_event`（:456-496）三细节：errno 预清零（:460）、**status==-1 时从 errno 抢救真实原因**（:473-479，librdmacm 自身失败置 -1 留 errno）、CONNECT_REQUEST 按 `listen_id` 路由（:482-488）。
- **id 层**：`CmIdInner`（:562-565）；Drop（:571-580）**先摘路由表再 destroy**（:576→:578）——destroy 会等事件 ack，先摘保证余下事件无主可归。`CmId::on`（:652-659）注册 Weak 进路由表。
- **事件层**：`CmEvent`（:1241-1254）持事件指针+修正后 status+关联 id；**Drop 即 ack**（:1428-1446），未接走的 ConnectRequest **drop 时自动 reject+destroy 新 id**（:1431-1440，对端立刻知道而非重试到超时）；`connection_request`（:1401-1425）共享通道直接接管（:409-413），独占通道走 `rdma_migrate_id`（:1417）。`CmFailure`（:1267-1283）带 reject reason 词典（28=对端拒绝/8=无监听/4=超时/10=stale，:1272-1276）。
- **参数层**：`ConnectionParameter`（:1461-1467）**私数内联 196 字节数组**（:1466，自含可 Copy）；指针在 `as_raw`（:1590-1598）调用现场才瞄准——不存储、借用随 self，绕开自引用。默认 0xFF/0xFF/7/7（:1473-1484，0xFF=协商到设备上限 :277-282）。
- **helper 层**：`Connector::resolve`（:1642-1650）两步各自 `wait_for`（:771-785，跳过不匹配事件、失败即 `into_error`）；`Resolved::connect_with`（:1719-1748）九拍：deadline→私数检查→`init_qp`（:1172-1183，**QP 必须在连接的设备上**，否则 CM 算的属性静默错配另一台设备 :1169-1171）→自动 `set_qp_num`+`set_srq`（:1729）→connect→等 ConnectResponse→**二次 Init**（:1739，连接前算的 Init 无远端访问位 :1736-1738）→ready→`prepare` 钩子（:1741，**建连前 post 接收的地方**，否则首消息撞 RNR 退避 655ms :1710-1713）→establish。被动侧 `Incoming::accept_with`（:1921-1945）对称。`Connection`（:1967-1972）Drop（:2018-2027）主动 disconnect——clone 可能长期延寿 id，等 Drop 链不可靠（:2020-2022）。

## ③ 外部连接（图谱节点）

| 邻居 | 关系 |
|---|---|
| qp.rs | 消费 `PreparedQueuePair<Rc>`/`QueuePair`/`QueuePairAttribute`/`QueuePairState`（:90-93 导入）；`init_qp_attr`（:741-760）包 `rdma_init_qp_attr` 并把 rd_atomic 上限**封顶到本设备**（:753-758，对端默认报它自己设备的最大值可能超本机）|
| context.rs | `CmId::context`（:707-709）走 `Context::shared`（context.rs:80）——**同设备 ids 共享一个 Context**，异步事件混流（:698-700 文档警示：每连接一个等待循环会互相偷事件）|
| completion.rs | 复用 `wait_readable`/`set_nonblocking`/`deadline_after`（:431/:504/:1726）|
| examples/rdmacm_connect.rs | 完整 client/server 范例（:45-46 指路）|| tests/rdmacm.rs | 1464 行 17 测试全覆盖两层级（第 12 篇详述）|

## ④ 数据流：状态机两视角

**低层主动侧**（tests/rdmacm.rs:572-736 实证）：`CmId::create(Tcp)` → fd 非阻塞断言（:655-659）→ `resolve_addr`（:828）→pump `AddressResolved`→ `resolve_route`（:849）→pump `RouteResolved` → 此刻 `context()/port_num` 可用（:692-695 文档：**设备只在地址解析后才存在**，这就是两阶段设计的根因 :13-14）→ 建 QP+`init_qp_attr(Init)`+modify → `connect(param)`（qp_num 必须手设 :684-687，否则**对端瞄向 QP 0** :1119-1131）→ 等 `ConnectResponse`（**外挂 QP 的专属事件**，:139-141）→ 取对端私数（:695-703）→ **二次 Init**（测试 :704-714 验证此时才有 REMOTE_WRITE）→ RTR→RTS → `establish`（:950）→ 数据面自由。被动侧：bind→listen→等 `ConnectRequest`→`connection_request()` 拿新 id→建 QP 走 Init/RTR/RTS→`accept`→等 `Established`。

**helper 视角**：上面九拍全被 `connect_with/accept_with` 内联，唯一新增自由度是 `prepare` 钩子。**竞态关闭点**：solicited 发送 vs 接收就绪——`receives_posted_while_connecting_catch_the_first_messages`（tests/rdmacm.rs:220-288）用 `set_rnr_retry_count(0)`（:225）把"首消息没接收就即死"变成可断言的探针。

**共享通道路由**（tests/rdmacm.rs:764-849）：listener/client/被接受连接三个 id 同一 `EventChannel`，所有事件出同一 fd，`CmEvent::id` 按路由表指回归属（`next_on` :740-752 断言 id 指针相等）——服务器单 reactor 驱动千连接的形态。

## ⑤ 设计决策

1. **外挂 QP 而非 rdma_create_qp**（:15-17）：保住 QP 属性控制权与生命周期独立（`dropped_incoming_is_rejected_while_its_resources_live` 集测证明 id 死不牵连资源）。
2. **Weak 路由表 + drop-即-语义**：事件天然短暂、id 生命周期归用户——HashMap<usize,Weak> 让"持有通道不持有 id"成立；ConnectRequest 不接走就拒绝，把 C API 最常见的资源泄漏变成正确行为。
3. **限额表复刻内核**（:284-316）：56/180/196/136/148 五个数与 wire 格式一一对应，前置检查避免半个报文进了内核才失败。
4. **二次 Init 显式化 + device_or 守卫**：librdmacm 的隐秘行为（连接前 Init 无远端访问位）被文档+代码双重点名（:1736-1744/:719-721）——单边操作静默失败的头号坑；而 `resolve_route/connect/accept` 在 librdmacm 里**不检查就解引用设备指针**，`device_or`（:1150-1164）全部前置拦截（集测 :1310-1327 逐个断言 InvalidInput）。

## ⑥ 新人提示

- 读序：模块文档（:1-77）→ tests/rdmacm.rs:175 `connect_and_send` 对照 `connect_with`（:1719）→ 低层 `low_level_connect_and_send` → 共享通道（:764）。练习：把 connect_and_send 的私数换成 `QueuePairEndpoint::to_bytes()`（集测 :690 已示范）。
- **三个超时语义不同**：`resolve` 的 timeout 由内核执行（:1631-1632）；`connect/accept` 的 timeout 是本地 deadline（TimedOut :1697）；`set_ack_timeout` 是 QP 传输层重传定时器（:1047）。
- 私数是 padded 的：transport 按 wire 格式补零（:1361-1363），读前按已知长度截取（集测 :599-603 的 WIRE_LEN 前缀解码法）。
- DeviceRemoval 后 id 即死（:153-157）：等待只会在超时结束、触内核的调用报 ENXIO——立即 drop 重建，别等。
