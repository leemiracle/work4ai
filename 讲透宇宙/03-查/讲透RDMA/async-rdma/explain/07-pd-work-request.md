# 07 ProtectionDomain 与 WorkRequest：资源围栏与 verbs 请求的最后一公里

> 对象：`src/protection_domain.rs`（PD，全 89 行）与 `src/work_request.rs`（wr 封装，全 228 行）。前者是 verbs 资源的"户口本"，后者是所有数据面操作落成 `ibv_post_send`/`ibv_post_recv` 参数前的最终形态。

## ① 角色定位

这两个文件分别站在数据面的两端。`ProtectionDomain`（protection_domain.rs:14）包装 `ibv_alloc_pd` 分配的保护域：RDMA 规定 QP、MR、MW 必须挂在同一个 PD 下才能互相引用，PD 是硬件层面的资源隔离边界。它在 async-rdma 中的存在感极低——全库只有两个生产点：`Rdma::new` 里 `ctx.create_protection_domain()`（lib.rs:1294）和 `new_pd` 克隆路径（lib.rs:3710，文档明言"provide isolation"）——但每一次 QP 创建都必须经过它。

`SendWr`/`RecvWr`（work_request.rs:14/156）则是五类 verbs 操作（send/recv/read/write/cas）的"参数打包器"：把一组本地 MR 的地址、长度、lkey 打成 `ibv_sge` 数组，配上 opcode 与 wr_id，组装成 C 结构体 `ibv_send_wr`/`ibv_recv_wr`，交给 queue_pair.rs 的 submit 函数族投递。它们是纯数据结构，不含任何执行逻辑——执行在 `QueuePair::submit_send`（queue_pair.rs:707）等五个 submit 函数里，本篇③会把这个衔接走通。

## ② 内部结构

**ProtectionDomain** 只有两个字段（protection_domain.rs:16-18）：`ctx: Arc<Context>` 与 `inner_pd: NonNull<ibv_pd>`。核心方法 `create_qp`（protection_domain.rs:45-72）是四步流水：`qp_init_attr.build()` 校验出 attr → `attr.qp_cap_mut().check_dev_qp_cap(&self.ctx)` 对照设备能力上限（ibv_query_device 查回的 dev_attr，见 08 篇）→ `ibv_create_qp` FFI 拿裸指针 → 再用 `create_queue_pair_builder()`（protection_domain.rs:40）把裸指针包装成 Rust 侧 QueuePair，可选地 `modify_to_init` 直接推到 INIT 态（protection_domain.rs:67-69）。`Drop`（protection_domain.rs:75-84）调 `ibv_dealloc_pd`，errno 非零仅 `log_last_os_err` 不 panic—— verbs 生态里销毁失败是常见事（资源仍被 QP 引用），库选择容忍。

**SendWr**（work_request.rs:14-19）是 `#[repr(C)]` 结构，两个字段：`inner: ibv_send_wr` 与 `sges: Vec<ibv_sge>`。私有构造器 `new`（work_request.rs:23-42）先 `std::mem::zeroed` 出全零 wr，再把 `sg_list` 指向 Vec 的堆缓冲、`num_sge` 记条数（work_request.rs:39-40）。四个公开构造器只差 opcode 与联合体的填法：

| 构造器 | 行号 | opcode | 特有填充 |
|---|---|---|---|
| `new_send` | work_request.rs:45 | IBV_WR_SEND / SEND_WITH_IMM | `imm_data_invalidated_rkey_union.imm_data`（work_request.rs:55） |
| `new_read` | work_request.rs:63 | IBV_WR_RDMA_READ | `wr.rdma.remote_addr`/`rkey`（work_request.rs:85-86） |
| `new_write` | work_request.rs:92 | IBV_WR_RDMA_WRITE(_WITH_IMM) | 同上，imm 分支多一次填充 |
| `new_cas` | work_request.rs:119 | IBV_WR_ATOMIC_CMP_AND_SWP | `wr.atomic.compare_add`=旧值、`swap`=新值（work_request.rs:136-137） |

`RecvWr`（work_request.rs:156）没有 opcode 分支——接收是被动的，`new_recv`（work_request.rs:187）就是通用构造器 `new` 的直接转发。两者都提供 `AsRef`/`AsMut` 到对应 FFI 类型（work_request.rs:142-152/195-205），配合 `#[repr(C)]` 让 submit 函数可以直接 `send_attr.as_mut()` 把自己当 `*mut ibv_send_wr` 交出去。

自由函数 `sge_from_mr`（work_request.rs:215-227）负责 MR→sge 的转换：`addr`/`length`/`lkey` 三件套，其中 `lkey` 走 `unsafe { lmr.lkey_unchecked() }`（work_request.rs:225）——注释自陈"该函数本身不保证安全，取决于调用上下文"（无锁读 lkey 在 MR 被 concurrently 销毁时是 UB，靠 submit 路径持有的锁保护，见④）。它没有实现 `From<&LR> for ibv_sge`，源码注释（work_request.rs:209-214）详细解释了这是 rustc E0210 孤儿规则所致——对类型参数实现外部 trait 不被允许。

## ③ 外部连接

- **PD 上游**：`Context::create_protection_domain`（context.rs:133）→ `ProtectionDomain::create`（protection_domain.rs:28）→ `ibv_alloc_pd`。下游全量经手 `create_qp`：`Rdma::new` 的 `pd.create_qp`（lib.rs:1310）与 `new_connect` 克隆路径。`Rdma` 结构持有 `pd: Arc<ProtectionDomain>`（lib.rs:1246），`clone_attr` 同样持有（lib.rs:1226），`set_pd`（lib.rs:3665）允许克隆出的新 Rdma 换新 PD 做隔离。
- **wr 下游**是五个一一对应的 submit 函数：`submit_send`（queue_pair.rs:707，L723 调 `SendWr::new_send`）、`submit_receive`（queue_pair.rs:739，L757 调 `RecvWr::new_recv`）、read/write/cas 分别在 queue_pair.rs:794/836/878 调用对应构造器。所有 send 类 submit 都先 `self.cq_event_listener.cq.req_notify(false)?` 再 `ibv_post_send`（queue_pair.rs:731），`bad_wr` 出参指针接住失败时的 wr 位置（当前实现拿到后仅丢弃，用于错误定位的价值未兑现）。
- **wr_id 闭环**：`SendWr::new` 把 `wr_id.into()` 写进 `inner.wr_id`（work_request.rs:38），wr_id 来自 `WorkRequestId`（completion_queue.rs:283，newsize 由 `id::random_u64` 生成，见 09 篇）；完成事件回来时 `wc.wr_id()`（completion_queue.rs:168-169）原样读出，是发起端把 completion 与请求配对的唯一钥匙。

## ④ 数据流

以 `send_sge(lms, imm)`（queue_pair.rs:897）为例走完整链：

1. `send_sge` 先把 `lms` 与 `get_lmr_inners(lms)`（锁住 MR 内部状态防销毁竞态）打包进 `QueuePairOps<QPSend>` 状态机（queue_pair.rs:902-903）——这就是组1 钉版的"QP 双路径"：send/recv 走 Future 状态机（ENOMEM 时 1s 后重提），write/read/cas 走直连 async fn。
2. 状态机最终调 `submit_send`：构造 `SendWr`（此刻 sges Vec 在栈上的 SendWr 里活着）→ `req_notify` → `ibv_post_send(self.as_ptr(), send_attr.as_mut(), &mut bad_wr)`（queue_pair.rs:731）。**关键在于 post 是同步拷贝语义**：驱动在返回前已把 sge 内容与 wr 内容复制进 SQ，因此 SendWr 在函数返回后即可 drop，Vec 的存在只是保证 post 期间指针有效——这是"Rust 所有权托管 FFI 生命周期"的最小化做法。
3. 远端 RQ 的 RecvWr 早在对端调 `submit_receive` 时以同样方式挂入；数据落进 `lms` 各 MR 指向的内存（RecvWr 构造约束 `LW: LocalMrWriteAccess`，work_request.rs:166——接收缓冲必须可写；而 send/read/cas 约束 `LR: LocalMrReadAccess`，读写权限在类型层面就分开了）。
4. 两端 CQ 各出一个完成，发起端凭 wr_id 认领。

一个值得记录的瑕疵：`new_write` 的 `Some(imm)` 分支（work_request.rs:107-112）在 L104-105 已设置过 `remote_addr`/`rkey` 后又重复设置一遍，且 L111 的 `rm.rkey().cast()` 中 `rkey()` 本就返回 u32，`cast()` 是 no-op——与组1 钉版的 cm_connect_helper 重复赋值同款 copy-paste 残留，无功能危害。

## ⑤ 设计决策

- **sges 内嵌而非引用**：`Vec<ibv_sge>` 作为结构体字段（work_request.rs:18）而非裸指针/切片参数，使"构造 wr"成为自足操作——调用方不可能构造出悬空 sg_list。代价是每次构造都有一次小堆分配，对高吞吐场景可优化为 SmallVec。
- **全部 SIGNALED**：四个 send 构造器都置 `IBV_SEND_SIGNALED`（work_request.rs:50/84/103/131）。verbs 允许 unsignaled send 省完成事件，但 async 模型下每个请求都需要 Future 落点的完成通知，库直接放弃该优化——一致性优先。
- **imm 走联合体**：`imm_data_invalidated_rkey_union`（work_request.rs:55/109）是新内核 verbs 为 invalidated rkey 预留的复用槽位，库按 imm 语义使用，注释清楚。
- **PD 极薄**：PD 只做创建/销毁与 QP 工厂，不缓存任何 QP 列表——QP 归属关系由上层 Rdma 管理，PD 保持 verbs 语义的纯净映射。
- **create_qp 的 check_dev_qp_cap 前置**（protection_domain.rs:53）：把"用户要的 SQ/RQ 深度超设备上限"这类错误从 post 时才爆（EINVAL 难定位）提前到创建时给出明确 InvalidInput（check_dev_cap 的报错文案含属性名与两侧数值，context.rs:168-184）。

## ⑥ 新人提示

1. 记住铁律：**QP、MR 必须同 PD**。跨 Rdma 实例传 rkey 没用——对端没有对应 PD 上下文时硬件会拒（这也是 `new_pd` 隔离存在的意义，lib.rs:3665）。
2. 调试 post 失败时先看三个 errno（queue_pair.rs:710-720 的文档注释列了 EINVAL/ENOMEM/EFAULT 含义）；ENOMEM 在 send/recv 路径会被状态机自动重试，write/read/cas 不会——直接把错误抛给调用方。
3. wr_id 冲突理论上存在（random_u64 见 09 篇分析），发生时 `insert_until_success` 会换 key 重试（cq_event_listener.rs:226），不要手动缓存 WorkRequestId 复用。
4. `RecvWr` 的接收缓冲长度由 sge 的 length 决定：对端发来的消息若超过缓冲总长，多余部分……会被截断并触发对端 RNR/长度错——所以 receive 前的 buffer 分配要匹配协议约定（Agent 模式下 max_message_length 默认 512，agent.rs:46）。
5. 想扩展新的 verbs 操作（如 fetch_add）：照 `new_cas` 模板加构造器 + 在 queue_pair.rs 加 submit 即可，注意 atomic 操作的 local buffer 至少 8 字节对齐。
