# 10 示例三件：client、server（数据面 API 导览）与 rpc（最小 RPC）

> 对象：`examples/client.rs`（157 行）、`examples/server.rs`（133 行）、`examples/rpc.rs`（277 行）。前两个成对使用：六种数据面操作各走一遍，再换三条新连接各重走一遍；第三个把同一套 API 组织成一个最小的 RPC，`send`/`receive` 与 `read`/`write` 两条通道各实现一次加法。README 的示例代码（README.md:131-178）是 client.rs 的 `request_then_write` 与 server.rs 的 `receive_mr_after_being_written` 的浓缩版。

## ① 角色定位

三个示例是库里“可以运行的那部分使用说明”。`rpc` 是 README 推荐的第一次运行（README.md:114）：单进程单文件，服务端跑在一个普通线程里、客户端跑在主任务里（rpc.rs:264-269），不需要第二个终端。`server` 与 `client` 要开两个终端、各带 `<server_ip> <port>` 两个参数（server.rs:99、client.rs:127），先起服务端再起客户端：服务端在 `RdmaBuilder::listen` 里等 TCP 连接（lib.rs:607-608），客户端在 `connect` 里主动连（lib.rs:412）。

它们的价值不在“跑通”，而在把 `Rdma` 的操作按“客户端做什么、服务端看到什么”成对摆出来（对照表见②）。真实的运行方式见 `scripts/run.sh`：先 `ulimit -l unlimited`（run.sh:65），`cargo build` 之后先起服务端、睡 1 秒、再起客户端（run.sh:71-73）。README 提示失败时用 sudo 重试（README.md:117-121）——锁定内存上限会挡住内存注册，是这类失败的常见原因。

## ② 内部结构

**client.rs / server.rs**：各六个异步函数加一个 `main`，两两配对：

| 客户端（client.rs） | 服务端（server.rs） | 用到的操作 |
|---|---|---|
| `send_data_to_server`（client.rs:21） | `receive_data_from_client`（server.rs:17） | `send` / `receive` |
| `send_data_with_imm_to_server`（client.rs:32） | `receive_data_with_imm_from_client`（server.rs:27） | `send_with_imm` / `receive_with_imm` |
| `send_lmr_to_server`（client.rs:48） | `read_rmr_from_client`（server.rs:44） | `send_local_mr` / `receive_remote_mr` + `read` |
| `request_then_write`（client.rs:74） | `receive_mr_after_being_written`（server.rs:58） | `request_remote_mr` + `write` + `send_remote_mr` / `receive_local_mr` |
| `request_then_write_with_imm`（client.rs:90） | `receive_mr_after_being_written_with_imm`（server.rs:68） | `write_with_imm` / `receive_write_imm` + `receive_local_mr` |
| `request_then_write_cas`（client.rs:110） | `receive_mr_after_being_written_by_cas`（server.rs:83） | `atomic_cas` / `receive_local_mr` |

两边的 `main` 结构相同：检查参数、建连、按表顺序把六个函数各 `unwrap` 一遍（client.rs:137-142、server.rs:109-116），然后进入一个三次的循环——客户端每次 `rdma.new_connect(addr)`（client.rs:146-155），服务端每次 `rdma.listen()`（server.rs:120-131），新连接上把六步重走一遍。client.rs:135、server.rs:107 的 `rdma` 因此都声明成 `mut`：`new_connect` 与 `listen` 接收 `&mut self`（lib.rs:1585、lib.rs:1506），循环里再用同名的新变量遮蔽它（client.rs:147、server.rs:121）。

服务端六个函数的函数体都是“取数据、打印、断言”，断言就是示例的验收标准（如 server.rs:22、server.rs:53、server.rs:89）。

**rpc.rs**：`Request`/`Response` 两个枚举（rpc.rs:14-24），各带 `Add` 与 `Sync` 两个变体；`Server`（rpc.rs:27-123）含 `start`（rpc.rs:30）、`sync_with_client`（rpc.rs:42）、`wr_task`（rpc.rs:56）、`sr_task`（rpc.rs:86）、`add`（rpc.rs:112）、`process_request`（rpc.rs:117）；自由函数 `transmute_lmr_to_response`（rpc.rs:125）；`Client`（rpc.rs:134-258）只有字段 `rdma_stub`（rpc.rs:136），方法 `new`（rpc.rs:140）、`handle_req_sr`（rpc.rs:156）、`handle_req_wr`（rpc.rs:188）、`sync_with_server`（rpc.rs:243）；最后是 `main`（rpc.rs:260-277）。

## ③ 外部连接

三个示例只依赖门面：`RdmaBuilder`、`Rdma`（client.rs:12）与四个能力 trait——`LocalMrReadAccess`（local.rs:33）、`LocalMrWriteAccess`（local.rs:246）、`RemoteMrReadAccess`（remote.rs:8）、`RemoteMrWriteAccess`（remote.rs:20）。`as_slice`、`as_mut_slice`、`as_mut_slice_cursor` 都是 trait 方法，不把 trait 引入作用域，`lmr.as_mut_slice()`（client.rs:25）这样的调用编译不过。

建连走 builder 的两条路：`connect`（lib.rs:408）与 `listen`（lib.rs:601），共同步骤是 `build` 出一个 `Rdma`（lib.rs:361）、经 TCP 用 bincode 交换 `QueuePairEndpoint`（lib.rs:1076、lib.rs:1099）、把 QP 推到 RTS（lib.rs:1435）、再起 Agent（lib.rs:1443）。`listen` 多做一件事：把 TCP listener 存进 `clone_attr`（lib.rs:620），之后的 `Rdma::listen` 才能在同一个端口上继续接受连接。`Rdma::listen` 与 `new_connect` 都以 `clone`（lib.rs:1409）为底（lib.rs:1509、lib.rs:1588）：新 QP，共享 context、PD、内存分配器与完成队列监听器；Agent 每个连接各一个。

示例调到的数据面 API 分三类。不经 Agent、直接落在 QP 上的四个：`atomic_cas`（lib.rs:1746）、`read`（lib.rs:2504）、`write`（lib.rs:2574）、`write_with_imm`（lib.rs:2646）。纯本地的一个：`alloc_local_mr`（lib.rs:2880）。其余都要 Agent 在岗，否则报 “Agent is not ready”（lib.rs:1670）：`send`（lib.rs:1667）、`send_with_imm`（lib.rs:1944）、`receive`（lib.rs:2012）、`receive_with_imm`（lib.rs:2361）、`receive_write_imm`（lib.rs:2431）、`request_remote_mr`（lib.rs:3079）、`send_local_mr`（lib.rs:3214）、`send_remote_mr`（lib.rs:3348）、`receive_local_mr`（lib.rs:3431）、`receive_remote_mr`（lib.rs:3494）。

## ④ 数据流

**(a) `send` → `receive`。** 客户端 `rdma.send(&lmr)`（client.rs:27）落到 `Agent::send_data`（agent.rs:215）：按最大消息长度（默认 512 字节，lib.rs:320、agent.rs:46）切块，每块发一个 `SendData` 请求（`receive` 一次只拿到其中一块）——请求头由 bincode 序列化到一块单独的内存，数据作为第二个 SG 元素跟在后面，一次 `send_sge` 发出（agent.rs:641），然后等对端 Agent 的应答，最多 5 秒（agent.rs:43、agent.rs:677）。服务端 Agent 的主循环（agent.rs:339）始终挂着一块头缓冲和一块数据缓冲的接收，按消息种类分派：`SendData` 交给 `handle_send_req`（agent.rs:555），把装着数据的 `LocalMr` 与实际长度放进 `data_recv` 通道；`receive_data` 再按长度截出 `0..len`（agent.rs:253）。所以 `receive` 拿到的不是发送端那块内存的句柄，而是接收端分配器里的一块新内存；`receive` 本身只是 `receive_with_imm` 丢掉立即数（lib.rs:2013）。

**(b) 借内存再写回去。** `request_remote_mr`（client.rs:76）是一个 `AllocMR` 请求：服务端 Agent 在自己的分配器里分配、登记并回传 token（agent.rs:435），客户端据此构造 `RemoteMr`（agent.rs:616）。随后的 `rdma.write(&lmr.get(4..8)…, &mut rmr.get_mut(4..8)…)`（client.rs:82）是一次单边 RDMA WRITE，服务端用户代码毫无感知。让它“看见”的是 `send_remote_mr`（client.rs:85）：客户端 Agent 发 `SendMR(Remote)` 请求并 `mem::forget` 掉手里的 `RemoteMr`（agent.rs:163，否则两边的析构会重复释放同一块内存）；服务端 Agent 从 `rmr_manager` 里取出这块内存，交给 `local_mr_send`（agent.rs:495），`receive_local_mr`（server.rs:60）于是拿回一个内容已被改写的 `LocalMr`，断言前四字节为 0、后四字节为 1（server.rs:63）。

**(c) 带立即数的 WRITE。** `write_with_imm` 不经过 Agent 协议，只是把立即数交给 QP（lib.rs:2646）。按 RDMA 语义，带立即数的 WRITE 会消耗接收端一个接收请求，所以它落在服务端 Agent 预先挂好的那对缓冲上，而头缓冲一个字节都没被动过；Agent 主循环据此识别——`imm.is_some()` 且头缓冲等于全零的 `CLEAN_STATE`（agent.rs:366，常量在 agent.rs:731），把立即数转进 `imm_recv`（agent.rs:422），`receive_write_imm`（server.rs:70）取到的就是它。客户端传的立即数是 4（client.rs:101），恰好是“被写的后半段”的起始下标，服务端据此断言 `data[3] != data[4]`（server.rs:78）。

**(d) rpc 的两条通道。** `handle_req_sr`（rpc.rs:156）：请求写进一块按 `Layout::new::<Request>()` 分配的内存，`send` 出去（rpc.rs:167），再 `receive` 应答（rpc.rs:173）。`handle_req_wr`（rpc.rs:188）：请求写进本地内存 → `request_remote_mr` → `write` → `send_remote_mr` → 等一次 `Sync`（rpc.rs:216）→ `receive_remote_mr` 拿到应答所在内存的句柄 → 再等一次 `Sync`（rpc.rs:230）→ `read`。两次 `Sync` 对应服务端 `wr_task` 里的两次 `sync_with_client`（rpc.rs:64、rpc.rs:77）：服务端感知不到单边操作，只能在“客户端写完之后”和“自己把应答放好之后”各发一个 `Request::Sync`（rpc.rs:48），客户端在 `sync_with_server` 里把它读成 `Response::Sync` 并校验（rpc.rs:249）。服务端的两个任务共用同一个 `Arc<Rdma>`（rpc.rs:34）。

## ⑤ 设计决策

- **借来的内存由出借方分配。** `request_remote_mr` 把分配放在对端，每一方只碰对方已注册并授权的内存；借出的内存带期限（默认 60 秒，rmr_manager.rs:15），到期后经它发起的操作会报错。
- **命名按“我发的是什么”，而不是“对方收到什么”。** `send_local_mr` 的对端是 `receive_remote_mr`，`send_remote_mr` 的对端是 `receive_local_mr`（lib.rs:3214、lib.rs:3494、lib.rs:3348、lib.rs:3431）：同一份元数据，在两端的名字里“本地/远程”正好互换。
- **可移植性留了一个开关。** 判断完成项是否带立即数，用的是与一个静态值的相等比较（completion_queue.rs:189）；这个值默认为 3、为 Soft-RoCE 而设，别的设备可能是 2，并且只能改一次（completion_queue.rs:20、lib.rs:1013）。服务端示例在 `receive_with_imm` 返回的 `Option` 上直接 `expect`，panic 文案把这个开关的名字写了出来（server.rs:34）——把库的已知限制放进示例当护栏。
- **rpc 用一个 QP 承载两条逻辑通道。** 能这么做，是因为 Agent 协议按消息种类分派，`receive` 只交出 `SendData`，元数据走另外几个通道（agent.rs:54、agent.rs:56、agent.rs:60）。代价是 `Sync` 与普通应答共用 `receive`：示例里两条通道先后使用（rpc.rs:271、rpc.rs:275），并发混用要自己加区分。
- **用 `#[tokio::main]` 修饰关联函数。** `Server::start` 上的这个宏（rpc.rs:29）把它变成阻塞到结束的普通函数，于是可以直接丢进 `std::thread::spawn`（rpc.rs:264），线程里跑着一个独立的 runtime。
- **两处各睡一秒。** 示例在连之前睡 1 秒等服务端起来（rpc.rs:267）；`init_agent` 在起 Agent 之后再睡 1 秒等对端（lib.rs:1458）。

## ⑥ 新人提示

1. 头注里的运行命令缺参数：client.rs:6、client.rs:10 的 `cargo run --example server` / `client`（server.rs:6、server.rs:10 同文）其实都要带 `<server_ip> <port>`——两个 `main` 要求恰好三个参数，否则打印用法并以 −1 退出（client.rs:125、server.rs:97）。
2. 读示例前先分清三类内存：`alloc_local_mr` 出来的是本地内存；`request_remote_mr` 出来的是对端的；`receive` 出来的是对端 `send` 过来的数据在本端的新落点。
3. 示例里的指针转换（如 rpc.rs:67、rpc.rs:94、rpc.rs:127）之所以成立，是因为每块内存都按 `Layout::new::<T>()` 分配且清零（lib.rs:2880）。换尺寸的内存不要照抄。
4. rpc.rs:48 写进去的是 `Request::Sync`，rpc.rs:249 读出来却按 `Response::Sync` 匹配。两个不同的枚举解释同一段字节，只有判别值恰好相同时才成立，语言并不保证——示例能跑，不代表这个写法可以复用。
5. `transmute_lmr_to_response` 只认 `Add`，别的应答直接 panic（rpc.rs:130）。
6. “Agent 未就绪”有两套文案：`send`/`receive` 一族是 “Agent is not ready”（lib.rs:1670），元数据一族多一句 “please wait a while”（lib.rs:3151）。全文搜索时两套都要搜。
7. 旧名字 `send_mr` 还留在两处文字里：README 的说明（README.md:128）与 rpc.rs:217 的注释；API 现名 `send_remote_mr`（client.rs:85）。
8. 注释里有几处拼写错误（client.rs:20 的 serer，client.rs:31、client.rs:89、server.rs:26 的 immdiate，rpc.rs:4 的 requets，rpc.rs:224 的 Redponse），按正确拼写全文搜索会漏掉这些行。
