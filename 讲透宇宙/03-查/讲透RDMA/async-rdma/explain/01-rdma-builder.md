# 01 RdmaBuilder：连接三法与服务端的统一入口

> 对象：`src/lib.rs` 中 `RdmaBuilder`（lib.rs:330）及其四方法族 `connect`/`ibv_connect`/`cm_connect`/`listen`，连带旧式兼容层 `Rdma::connect`/`Rdma::cm_connect`/`RdmaListener`。

## ① 角色定位

`RdmaBuilder` 是 async-rdma 的"总装车间"：它不执行任何数据传输，只负责把设备名、CQ 尺寸、QP 属性、MR 策略、Agent 参数五组配置（lib.rs:331-340 的 `dev_attr`/`cq_attr`/`qp_attr`/`mr_attr`/`agent_attr`）聚合成一个 `Rdma`（lib.rs:361 `build()` 转手 `Rdma::new`，lib.rs:1265），再用四种连接方式之一把 QP 推到 RTS 可通信状态。它是用户接触的第一个类型——`RdmaBuilder::default().connect(addr).await?` 一行即完成设备打开、资源栈搭建、带外握手、后台任务拉起（CQEventListener 在 `Rdma::new` 内、Agent 在 `init_agent` 内）。

它与 `Rdma`（lib.rs:1242）、`RdmaListener`（lib.rs:4063）并称 lib.rs 三大类型：Builder 负责"建"，Rdma 负责"用"，Listener 负责服务端旧式等连。

## ② 内部结构

Builder 本体只是一组属性容器，真正的结构在五组 InitAttr：

- `DeviceInitAttr`（lib.rs:216）：仅 `dev_name: Option<String>`，None 时取系统第一个 RDMA 设备。
- `CQInitAttr`（lib.rs:223）：`cq_size` 与 `max_cqe`（单次 poll 上限）。默认值取自 completion_queue.rs 的 `DEFAULT_CQ_SIZE=1024`（completion_queue.rs:26）与 `DEFAULT_MAX_CQE=32`（completion_queue.rs:29）。**勘误**：lib.rs:348 的 `new()` 文档写 "complete queue size: 16"，与实际常量 1024 不符，属过期注释。
- `QPInitAttr`（lib.rs:243）：连接类型、raw 开关，内嵌 `QueuePairInitAttrBuilder`/`SQAttrBuilder`/`RQAttrBuilder` 三层嵌套 builder（queue_pair.rs:152/468/398），默认 RCSocket+非 raw（lib.rs:268-269）。
- `MRInitAttr`（lib.rs:279）：access 默认四权限全开（lib.rs:258-261 的 `DEFAULT_ACCESS`：LocalWrite|RemoteWrite|RemoteRead|RemoteAtomic），strategy 默认 Jemalloc。
- `AgentInitAttr`（lib.rs:299）：max_message_length（默认 `MAX_MSG_LEN=512`，agent.rs:46）、max_rmr_access、cc_event_timeout（默认 100ms，cq_event_listener.rs:37）、pt_type。

40+ 个 setter（lib.rs:633-1062）几乎全是对嵌套 builder 的透传：QP 深水区参数如 `set_min_rnr_timer`（lib.rs:848，附 0-31 档完整换算表）、`set_retry_cnt`（lib.rs:874）、`set_timeout`（lib.rs:903，`4.09*2^timeout` μs 公式）、GRH 参数 `set_flow_label`/`set_hop_limit`（lib.rs:948/965）。特殊三个：`set_imm_flag_in_wc`（lib.rs:1013）用 `INIT_IMM_FLAG` 互斥锁保证进程级只许设一次（completion_queue.rs:23，SoftRoCE 默认 3、部分设备为 2）；`set_cc_evnet_timeout`/`set_polling_trigger`（lib.rs:1044/1059）控制完成事件引擎的触发方式。

## ③ 外部连接

- **下游**：`build()`→`Rdma::new`（lib.rs:1265）按固定顺序组装资源栈：`Context::open`→`create_event_channel`→`create_completion_queue`→按 `pt_type` 分流 AsyncFd/Channel 触发器（lib.rs:1280-1286）→`CQEventListener::new`→`create_protection_domain`→`MrAllocator::new`→`pd.create_qp`（lib.rs:1310）。
- **横向**：四个连接方法都依赖三个握手 helper——`tcp_connect_helper`（lib.rs:1076，先写本端 endpoint 再读对端）与 `tcp_listen`（lib.rs:1099，先读后写，TCP 仅做一次 bincode 化 `QueuePairEndpoint` 交换）；`cm_connect_helper`（lib.rs:1133）走 rdma_cm。`qp_handshake`（lib.rs:1435）统一执行 `modify_to_rtr`+`modify_to_rts` 两跳（queue_pair.rs:642/685）。`init_agent`（lib.rs:1443）在非 raw 模式下拉起 `Agent::new` 并 `sleep(1s)` 等待对端 Agent 就绪（lib.rs:1458）。
- **上游**：examples/ 六对示例与 tests/ 全部以 Builder 开场。

## ④ 数据流

以默认 `connect(addr)`（lib.rs:408）为例：

1. `match conn_type`——仅 RCSocket 分支放行，RCCM/RCIBV 直接报 "ConnectionType should be XXSocket"（lib.rs:423-426）。这个模式在四个方法里镜像出现，**conn_type 是方法族的通行证**。
2. `build()` 产出 Rdma（此时 QP 处于 INIT）。
3. `tcp_connect_helper` 借一次 TCP 换回对端 endpoint（qp_num/lid/gid，queue_pair.rs:593）。
4. `builders_into_attrs`（lib.rs:414，实现 queue_pair.rs:1347）把对端 qp_num/lid/gid 注入 RQAttr。
5. `qp_handshake` 推 RTR→RTS。
6. `init_agent` spawn 后台 Agent 并睡 1s。

四方法族差异一览（这是本篇核心）：

| 方法 | 行号 | conn_type | 握手载体 | 特殊点 |
|---|---|---|---|---|
| `connect` | lib.rs:408 | RCSocket | 一次 TCP | 默认路径 |
| `ibv_connect` | lib.rs:436 | RCIBV | 无——`remote: QueuePairEndpoint` 直传 | 适合自带服务发现的系统 |
| `cm_connect` | lib.rs:547 | RCCM（`#[cfg(feature="cm")]`，lib.rs:546） | rdma_cm | 由 cm 代管状态迁移 |
| `listen` | lib.rs:601 | RCSocket | TcpListener | 末尾把 listener 存进 `clone_attr`（lib.rs:618-620）供后续 `Rdma::listen()` 复用 |

cm 路径最精巧：`cm_connect_helper` 先 `rdma_getaddrinfo`+`rdma_create_ep` 造出 cm_id，然后**把 cm_id 的 qp/pd/verbs/recv_cq 等指针逐个偷换成我们已建好的 Rdma 资源**（lib.rs:1176-1182），再 `rdma_connect` 让内核态 cm 搬运握手——cm_id 只是"司机"，车还是 Builder 造的。小瑕疵：lib.rs:1179-1180 对 `recv_cq_channel` 连赋两次值，`send_cq_channel` 始终为 null。

## ⑤ 设计决策

- **同方法名双实现并存**：0.4 引入 Builder 后旧 API 未删。`Rdma::connect(addr, port, gid, max_len)`（lib.rs:2688）内部其实也是先造 Builder（lib.rs:2694-2697），末尾多一个 `sleep(1s)`（lib.rs:2710，注释 "wait for server to initialize"）。**甄别 onboard"builder 版无隐式 sleep"的说法**：lib.rs:2710 那次额外 sleep 确为旧式独有，但 builder 路径经 `init_agent`（lib.rs:1458）同样睡 1s——旧式 connect 总计 2s、builder 版 1s，慢网络下两者都可能有握手竞态。
- **"cm 强制 raw"只指旧式**：`Rdma::cm_connect`（lib.rs:2800）内部固定 `set_raw(true)`（lib.rs:2810），随后 `init_agent` 因 raw=true 直接跳过 Agent 创建（lib.rs:1448 的 `if !self.raw`）——cm 连接无 Agent 协商，只能 `send_raw`/`receive_raw`（需 `raw` feature）。而 Builder 版 `cm_connect`（lib.rs:547）**不强制 raw**，其文档示例（lib.rs:473-477）要求用户手动 `.set_raw(true)`，责任移交调用方。
- **conn_type 编译期不隔离、运行期 match 拒绝**：好处是四方法共享同一 Builder，代价是错误延迟到运行时。
- `RdmaListener`（lib.rs:4063）只是 `TcpListener` 薄包装：`bind`（lib.rs:4104）+`accept(port, gid, max_len)`（lib.rs:4144），accept 内联了 tcp_listen 的读端逻辑并自带一次 `init_agent`（lib.rs:4193）。

## ⑥ 新人提示

1. 永远显式 `set_port_num`+`set_gid_index`（lib.rs:352 官方建议；gid 0=ipv6、1=ipv4，见 lib.rs:2651）。
2. `connect`/`listen` 是配对的；`ibv_connect` 的两端 endpoint 要自己想办法交换（doc 示例用硬编码传递）。
3. raw=true 时所有 Agent 依赖 API（`send`/`request_remote_mr`/`receive_local_mr` 等，lib.rs:1668/3146/3431）都会报 "Agent is not ready"——不是 bug，是设计。
4. 想二次接受连接，用 `Rdma::listen()`（lib.rs:1506）/`new_connect`（lib.rs:1585）：它们通过 `clone_attr` 复用父 Rdma 的 allocator 与 CQEventListener，新 QP 独立。
5. Builder 是消耗型（setter 按值返回 self），链式调用要在 connect 之前完成全部配置。
