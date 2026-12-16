# async-rdma 中文导读（ONBOARDING）

> datenlord/async-rdma @ 9480131（v0.5.0，GPL-3.0）｜图谱 252 节点/507 边/11 层/16 步｜src 23 文件 10262 行

## 1. 项目定位：把回调式 verbs 翻译成 Future

async-rdma 是 Rust async 生态的 RDMA 高层封装。原生 ibverbs 是回调式 C API：`ibv_post_send` 提交即返回，用户须自行 `ibv_poll_cq` 收割完成。本库做法：调用方注册随机 `wr_id` 后 `await` 一个 receiver，后台 `CQEventListener` 任务 poll 到完成项按 `wr_id` 查表唤醒对应 Future，`rdma.write(&lmr, &mut rmr).await?` 一行即成。

生态位对照：**rust-ibverbs** 同步 RAII（资源包进 Drop 但 poll 仍由用户驱动）、**rdmapp** C++20 协程；async-rdma 差异化有二：一是完全融入 tokio（comp_channel 的 fd 包成 `AsyncFd` 挂进 reactor）；二是**自带内存协商层**——`Agent` 后台线程用 Serde 化协议替两端谈妥远端 MR 的分配与释放，独有的"框架"属性。代价是 27 个运行时依赖（骨架 rdma-sys/tokio/tikv-jemalloc-sys）与 4 个 feature（cm/raw/cancel_safety_test/exp，Cargo.toml:51）。

## 2. 快速上手：连接三法与服务端

客户端统一入口 `RdmaBuilder`（lib.rs:330），按 `ConnectionType` 分三条路：

- **connect**（lib.rs:408，RCSocket）：默认路径。`build()` 后借一次 TCP 交换 bincode 序列化的 QP endpoint，再推状态机到 RTR/RTS；TCP 只做带外握手，数据面纯 RDMA。
- **ibv_connect**（lib.rs:436，RCIBV）：不建 TCP，直接拿对端 `QueuePairEndpoint` 裸信息连接——适合自带服务发现的系统。
- **cm_connect**（lib.rs:547，`cm` feature，RCCM）：走 rdma_cm，由 cm_id 代管 QP 状态迁移，配套 examples/cm_client.rs/cm_server.rs。

服务端：`RdmaBuilder::listen(addr)`（lib.rs:601）一步到位；或 `RdmaListener::bind + accept(port, gid, max_msg_len)`（lib.rs:4104/4144）。无硬件用 README 的 SoftRoCE 五步（scripts/run.sh/CI 为全自动版）：

```rust
let rdma = RdmaBuilder::default().connect(addr).await?;              // 客户端
let rdma = RdmaListener::bind(addr).await?.accept(1, 1, 512).await?; // 服务端
```

## 3. 架构总览：11 层四段式

**① 构建与配置（L01-L02）**：build.rs 链接 ibverbs/rdmacm；`.cargo/config.toml` 编译期注入 jemalloc 三参数（§5，正确性前提）；四件文档（README/ChangeLog/Contributing/cq_event_listener_arch.md）。

**② 基础设施（L03-L04）**：五个通用工具：error_utilities 错误出口、id.rs 随机 wr_id、hashmap_extension 随机键重试、lock_utilities 跨 await 锁守卫、macro_utilities 批量 setter 宏+ 资源栈 device→context→protection_domain：`Context` 打开设备并充当事件通道/CQ/PD 工厂（check_dev_cap 能力校验比较器，context.rs:168），PD 划定 lkey/rkey 互通边界。

**③ 异步核心（L05-L08）**：memory_region 三视图（MrToken 线格式/local/remote）；mr_allocator+rmr_manager 内存生命周期引擎；completion_queue→cq_event_channel→cq_event_listener→ibv_event_listener 完成事件引擎（异步性心脏）；queue_pair+work_request verbs 数据面。

**④ 门面与验证（L09-L11）**：lib.rs 三大类型 + agent.rs 后台线程；examples 六件配对示例；tests 十件集成测试（需真机或软 RDMA）。

## 4. 核心链路：一次异步 write 全链

以 `rdma.write(&lmr, &mut rmr)` 为例（read 对称）：

1. **内存就位**：`alloc_local_mr`（lib.rs:2880）从 MrAllocator 专属 arena 拿内存，extent hook 已自动 `ibv_reg_mr`（§5）。
2. **注册等待者**：`Rdma::write`（lib.rs:2569）转手 `qp.write_sge`（queue_pair.rs:1017），先经 `CQEventListener::register`（cq_event_listener.rs:189）：对每个 `LocalMrInner` 取 `try_read_arc` 守卫防 Drop，连同 Sender 以随机 `wr_id` 入 ReqMap（cq_event_listener.rs:34）返回 receiver。
3. **构造与提交**：`SendWr::new_write`（work_request.rs:92）把 (addr,len,lkey/rkey) 编进 `ibv_send_wr`，`submit_write`（queue_pair.rs:824）调 `ibv_post_send`。
4. **后台唤醒**：建 Rdma 时 `CQEventListener::start`（cq_event_listener.rs:115）已 spawn 循环任务：`AsyncFdTrigger` 在 comp_channel fd 可读（或 100ms 兜底超时，cq_event_listener.rs:37）时触发 → `poll_cq_multiple`（:146）批量收割 WC → 按 wr_id 取 Sender `try_send` 唤醒（:151-165）→ `req_notify` 重新武装（:176）。
5. **回到 Future**：`resp_rx.recv().await`（queue_pair.rs:1032）收 WorkCompletion，`.result()` 校验后返回；守卫与表项随作用域释放；对端崩溃由 rmr_manager 60s 超时兜底。

## 5. 关键模块深讲

**lib.rs 三大类型**（lib.rs:330/1242/4063）：`RdmaBuilder` 聚合 Device/CQ/QP/MR/Agent 五组属性、40+ setter（PSN/重试/RNR/MTU/GRH）；`Rdma` 持 ctx/pd/allocator/qp/agent 五个 Arc，暴露 send/receive/read/write/atomic_cas（lib.rs:1667/2012/2499/2569/1725）与 MR 协作 send_local_mr/request_remote_mr/receive_local_mr（lib.rs:3214/3079/3431）；`RdmaListener` 是 TcpListener 薄包装（握手仍走 TCP）。

**mr_allocator——分配即注册与编译期前提**：为每个 (PD, access) 组合维护独立 jemalloc arena，extent hook（RDMA_EXTENT_HOOKS，mr_allocator.rs:65）在要页时 `ibv_reg_mr`（extent_alloc_hook，mr_allocator.rs:461）、还页时 `ibv_dereg_mr`（extent_dalloc_hook，mr_allocator.rs:507），EXTENT_TOKEN_MAP（:101）记账。**仅在 `.cargo/config.toml:20` 的 `narenas:1,tcache:false,retain:false` 下才正确**：tcache 会把内存分进错误 arena（多 mr_allocator 场景），retain 会复用已注销 MR 的页——开 retain 须先重做 MR 重注册逻辑（注释明言）。全库最难排查的隐式契约。

**rmr_manager 远端 MR 账房**：替对端保管的 MR 记入 `RemoteMrManager`（rmr_manager.rs:24）的 token→(LocalMr,oneshot) 台账；`record_mr`（:53）spawn 定时器，超时未认领由 `timeout_monitor`（:152）清扫——防对端崩溃泄漏，DEFAULT_RMR_TIMEOUT=60s（:15）。`RemoteMr::drop`（remote.rs:63）异步发 ReleaseMR 归还远端。

**agent MR 协商 RPC**：`Agent`（agent.rs:50）专属线程跑事件循环，`AgentInner`（agent.rs:588）持 QP/等待表/rmr_manager/allocator；协议四类 Request/Response（AllocMR/ReleaseMR/SendMR/SendData，agent.rs:917/940），bincode 走 SEND，响应 5s 超时（agent.rs:43）。

## 6. 设计决策

- **同方法名双实现**：`RdmaBuilder::connect`（lib.rs:408）与旧式关联函数 `Rdma::connect(addr,port,gid,max_msg_len)`（lib.rs:2688）并存（cm_connect/listen/ibv_connect 同理）。0.4 引入 builder 后旧 API 未删，两路汇到同一组 helper——按"builder 正道、Rdma 关联函数版兼容层"去重。
- **mr_allocator 自管内存而非全局堆**：RDMA 要求传输内存先注册（pin 页+发 rkey），全局堆则每次 alloc 付一次 μs 级 `ibv_reg_mr`；extent hook 把注册摊销到 jemalloc 页粒度，代价是绑定分配器（§5 三参数前提）。
- **memory_window.rs 半成品保留**：MW（内存窗口）只实现 `ibv_alloc_mw`（memory_window.rs:19），全文件 `#[allow(dead_code)]`+"TODO: not complete"（:5）——占 API 位，勿投入时间。
- **Mio vs Tokio**：doc/cq_event_listener_arch.md 记录取舍——Mio 太底层，最终用 tokio `AsyncFd` 包 comp_channel fd；ChannelTrigger 手动触发（cq_event_listener.rs:289）留给测试与特殊设备。
- **TCP 做握手**：RCSocket 用一次 TCP 交换 endpoint 而非自造协议，仅建连期。

## 7. 新人学习路径（16 步 tour 压成四段）

1. **入门（step1-3）**：README 四组件心智模型 → ChangeLog 0.1→0.5 演进 → SoftRoCE 环境跑通 scripts/run.sh → 精读 `.cargo/config.toml`。
2. **核心下行（step4-8）**：lib.rs 三大类型 → 五工具 → device/context/PD 栈 → memory_region 三视图（MrToken 是跨端钥匙）→ mr_allocator extent hook（结合三参数重读）。
3. **核心上行（step9-11）**：完成事件引擎（配 cq_event_listener_arch.md）→ queue_pair 状态机与 work_request 构造 → agent+rmr_manager 协商。
4. **验证（step12-16）**：examples/client.rs 六场景与 server.rs 配对=过完全部数据 API，rpc.rs 是最佳架构参考（write+read 单边路径绕过服务端 CPU）；tests 从 test_utilities.rs 双线程模板入手，mr_slice/rmr_access/cancel_safety 勾勒内存安全边界，最后看 §8 名不副实二文件。

## 8. 已知坑与勘误

- **图谱工程侧**：scanner 对七份文件的多行 `use crate::{...}` 全空，imports 系人工手补 54 条；merge tested_by 误杀 9 条已回补——引用图谱边数据须知。
- **tests/device.rs 名不符实**：与设备无关，实为 imm_flag 全局态防御：`set_imm_flag_in_wc` 进程级一次性初始化，二次调用按设计 panic（tests/device.rs:7）。
- **tests/time.rs 是被注释的实验**：minstant(TSC) vs SystemTime 对比实验，`#[test]` 已注释；结论：单机 elapsed TSC 快，跨机传 deadline SystemTime 反而更快。
- **memory_window.rs**：dead_code 半成品（§6），全仓唯一零消费者模块。
- **隐式 sleep**：旧式 `Rdma::connect` 末尾 `sleep(1s)` 等服务端初始化（lib.rs:2710），慢网络可能握手竞态；builder 版无。
- **cm 路径强制 raw**：`Rdma::cm_connect` 内部固定 `set_raw(true)`（lib.rs:2810），Agent 协商走裸 SEND，与 socket 路径不同。
- **tokio 锁死 `=1.29.1`**（Cargo.toml:33）：升级须全量回归。
- **软硬差异**：0.5.0 动机即"硬件默认配置不通用"（ChangeLog），换设备先查 imm flag/CQ 容量/QP 能力三类 set 接口。