# 03 Transport 抽象基类与后端子类体系

对应文件：`mooncake-transfer-engine/include/transport/transport.h`（829 行）+ `src/transport/` 下 22 个后端子目录。

## 一、角色定位

`Transport`（transport.h:49）是全部传输后端的**抽象基类与并发契约层**。它定义了四组核心数据类型——TransferRequest/TransferStatus/Slice/TransferTask/BatchDesc——以及后端必须实现的纯虚接口。它的特殊之处在于：这不仅是个接口，还是**完成发布协议的规范**。所有后端（RDMA、TCP、NVLink、昇腾、鲲鹏 UB……）的 CQ 线程都用同一套 `Slice::markSuccess/markFailed` + seal 位协议上报完成，MultiTransport 因此能对 25 种异构传输做统一批管理。图谱摘要的评价是"Transfer Engine 核心契约；Slice 以 completion_state 密封位协议发布完成，CompletionCallbackPin 防 freeBatchID 竞态释放"。

## 二、内部结构：四核心类

**TransferRequest**（transport.h:65-89）：一次传输的最小描述——opcode（READ/WRITE）、source 本地地址、target_id+target_offset 远端定位、length。可选字段全是调度提示：`task_group_id`（相邻同组请求可并为一个 task）、`transport_hint`/`intent_type`/`priority`（TENT 专用，经典 TE 忽略）、`nic_hint`（建议 RNIC 下标，-1 走拓扑选择）、`advise_retry_cnt`。七态 TransferStatusEnum（WAITING/PENDING/INVALID/CANCELED/COMPLETED/TIMEOUT/FAILED，:91-99）。

**Slice**（transport.h:173-476）：一次传输被切成若干 slice，每个 slice 是**堆分配、自删除**的对象（"will delete self on markSuccess or markFailed"，:171-172）。公共头携带 source_addr/length/target_id/peer_nic_path（经进程级 intern 池驻留避免每 slice 一次 std::string 分配，:187-195）；随后是**按传输后端变化的匿名 union**（:225-287）：rdma 分支带 dest_addr、lkey/rkey、qp_depth 指针、retry_cnt/max_retry_cnt、endpoint 指针与 auto_gid_token；ub 分支带 jetty_depth（鲲鹏 UB）；local 分支带 cuda_stream/hip_event（NVLink/HIP 异步）；nccl 带 cudaEvent；nvmeof 带 cufile_desc 与 file_path；ascend_direct 带 engine_id——一个 union 装下 11 种后端的私有状态，这是性能优先（单次分配、cache 友好）对类型安全的让步。EFA/CXI 的 MR key 是 64 位而 verbs 是 32 位，用条件编译别名 `mr_key_t` 统一（:199-206）。

**TransferTask**（transport.h:537-601）：一组请求的逻辑聚合。计数器全部用 `__atomic` 内建而非 std::atomic（成员变量注释解释：std::atomic 不可移动，而 task 会被 emplace 进 vector 再取址）。`transport_` 反向指针由 MultiTransport 写入，供轮询时委托传输自查（NVLink 必需，:555-559）。`completion_state` 默认带 seal 位（:549）——"默认密封"让不走 seal 协议的老传输也能发布。

**BatchDesc**（transport.h:620-729）：批描述符。除 task_list 外，为 RFC #5164 事件路径准备了一整套：`event_enabled`（opt-in 标志）、`pending` 闩（armed 到 N+1，每个完成的 task 释放一 token，submit 尾部成功才释放额外 token——失败提交永不归零故不发布，不变量写在 :675-685 注释里）、`publishTerminalSnapshot`（:705-713）、`active_completion_callbacks` 引脚计数（:652）。

## 三、外部连接与继承链

基类接口分两层：公有层 allocateBatchID/freeBatchID/submitTransfer（纯虚，:746）/getTransferStatus（纯虚，:778）+ 可选能力位 `supportsGroupedScatter`/`supportsBatchCompletionCounter`（:765-771）；私有纯虚层 registerLocalMemory 四件套 + getName（:810-825）——内存注册被设计成只能由 friend 的引擎层驱动，调用方无法绕过元数据。基类还内置 `ThreadLocalSliceCache`（:478-535）：每线程 4096 个 slice 的延迟删除环，回收时先清 cleanup_callback 与拥塞控制许可再入环（:505-522）。

直系子类（均为 `: public Transport`）：RdmaTransport（rdma_transport.h:45，最重的一个，内部再分 RdmaContext/RdmaEndPoint）、TcpTransport（tcp_transport.h:152）、ShmTransport（shm_transport.h:76）、NvlinkTransport（nvlink_transport.h:95，MNNVL 跨节点）、IntraNodeNvlinkTransport、UbTransport（kunpeng ub_transport.h:36）、AscendDirectTransport（ascend_direct_transport.h:34）、HeterogeneousRdmaTransport、EfaTransport、CxiTransport、CxlTransport、MusaTransport/MacaTransport/HipTransport/HylinkTransport、RdmaTwoSidedTransport、NVMeoFTransport、NcclHostTransport、FlagCxTransport、SunriseLinkTransport、UBShmemTransport；另有 device 命名空间的 P2pTransport/RdmaTransport(IBGDA)/NcclTransport，以及一个"全部 NotImplemented"的 TentCompatibilityTransport（transfer_engine.cpp:467）——后者是继承链被用作兼容垫片的活例。

## 四、数据流：slice 完成发布协议

CQ 线程拿到完成事件后调 `slice->markSuccess()`（transport.h:298-314）：①CompletionCallbackPin 给 BatchDesc 引脚 +1（防等待方看到完成立刻 freeBatchID 把对象删了，:452-475）；②累加 transferred_bytes 与 success_slice_count；③对 `completion_state` 做一次 RMW 加 1，末片落入 `finishIfComplete`（:371-444）：检查 seal 位与 done 计数是否等于 slice_count，用 completion_published 交换保证只发布一次，然后按 event 与否走 eventfd 闩或 EDC 条件变量路径。markFailed（:316-334）同构，但 event 批要先把 has_failure 可见性置于 completion_state 之前（release store，:325-330）。提交侧的 `sealTaskSubmission`（:340-345）与之握手：MultiTransport 在 submitTransferTask 返回后补 seal，使"提交中 CQ 已完成"与"提交完成后不再新增 slice"两个并发方向在同一字上排序——注释称之为避免 Dekker 对（:291-293）。

## 五、设计决策

- **union 而非继承 Slice 子类**：slice 数量巨大（每 batch 数十上百），继承会带来 vtable 指针与逐堆分配；union 让公共头紧凑、后端字段零开销。代价是新增后端要动核心头文件、且只能有一个活跃解释。
- **BatchID=指针重解释**（:156-169）：热路径零查表，注释同时明示调用方必须保证 BatchDesc 存活——与 CompletionCallbackPin、deferred cleanup 共同构成这一激进取舍的安全网。
- **引脚协议**：把"完成回调可能晚于用户释放"这一竞态显式建模为计数引脚，而不是给批加全局锁，CQ 线程无锁快进。
- 批判点：Transport 类既是接口又是协议规范还带 slice 缓存，职责三合一；TENT 版把 SubBatch/device_mask/Capabilities 拆成独立小类型（tent/runtime/transport.h:37-70），承认了这一设计过重。

## 六、新人提示

写新后端先抄 TcpTransport（最简），再读 markSuccess 的注释三遍——seal 协议理解错会出现"批永远不完成"或"双重发布"。记住两条铁律：slice 必须 heap 分配且恰标记一次；submitTransferTask 返回前必须把所有 slice 发布完（:749-751 契约）。改 union 加字段时同步检查 EFA/CXI 的 mr_key_t 宽度与各后端 reset 逻辑（很多测试用 `slice = Transport::Slice()` 重置，SliceTaskPtr 因此被做成可移动不可拷贝，:115-154）。调试用 `getSliceCache()` 的 from_cache 标志区分复用 slice 的脏数据问题。
