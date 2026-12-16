# 11 示例补遗：cm_client 与 cm_server（rdma_cm 建连演示）、devices（设备清单）

> 对象：`examples/cm_client.rs`（61 行）、`examples/cm_server.rs`（214 行）、`examples/devices.rs`（22 行）。前两个演示另一种建连方式：连接由 RDMA 通信管理器（`rdma_cm`，下称 CM）协商，不走 TCP；第三个与连接无关，只把本机 RDMA 设备列成一张表。三者互不依赖，都在 `scripts/run.sh` 的末尾出现（run.sh:75、run.sh:77），README 没有提到这两个示例与 `RCCM`。

## ① 角色定位

篇 10 的示例建连时经一条 TCP 连接交换 QP 信息（lib.rs:1076、lib.rs:1099）。`cm` 这一对改用 `ConnectionType::RCCM`（lib.rs:1213）：QP 信息由 CM 代为传递，库里不再有交换的步骤，也不再把 QP 手动推到 RTS（lib.rs:1435）。它回答的问题是：不借 TCP，这个库还能不能连上。

两端的角色并不对称，这是读这对示例先要看清的地方。`cm_client.rs` 用的是本库的 builder（cm_client.rs:21-26）。`cm_server.rs` 却是一个不经本库的裸 FFI 程序：全文只引入 `rdma_sys`（cm_server.rs:14），调用序列与 rdma-core 自带的示例程序 `librdmacm/examples/rdma_server.c` 相同（端口 7471、16 字节缓冲、逐个函数对应）。所以它证明的是互操作——库的 raw 模式能和一个普通的 CM 程序收发数据——而不是库与库之间的 CM 连接。

这两个示例不在默认构建里：`cm` 与 `raw` 两个 feature 默认都不开（Cargo.toml:53-54），`cm_client` 还声明了必需的 feature（Cargo.toml:47-49）。

## ② 内部结构

**cm_client.rs**：两个常量（cm_client.rs:16-17）；`run(node, service)`（cm_client.rs:19）建连、发一块、收一块；`main`（cm_client.rs:45-61）检查参数后调用它。

**cm_server.rs**：四个常量（cm_server.rs:17-20）；`run() -> i32`（cm_server.rs:22）是全部逻辑，每一步失败都带着非零值返回；`main`（cm_server.rs:198-214）把返回值转成系统错误打印（cm_server.rs:204）。

**devices.rs**：只有一个 `main`（devices.rs:5-22）。

**库这一侧**（`cm` feature 打开时才编译，引入的 FFI 见 lib.rs:190-194）：`RdmaBuilder::cm_connect`（lib.rs:546-562）、内部函数 `cm_connect_helper`（lib.rs:1132-1205）、旧式关联函数 `Rdma::cm_connect`（lib.rs:2799-2822）。raw 模式另有四个方法：`send_raw`（lib.rs:1804）、`send_raw_with_imm`（lib.rs:1869）、`receive_raw`（lib.rs:2071）、`receive_raw_with_imm`（lib.rs:2135）。

## ③ 外部连接

`cm_client.rs` 只依赖门面：`ConnectionType`、`LocalMrReadAccess`、`LocalMrWriteAccess`、`RdmaBuilder`（cm_client.rs:14）。`cm_server.rs` 依赖 `rdma-sys`（Cargo.toml:28，普通依赖而非可选依赖）导出的 librdmacm 与 libibverbs 函数：`rdma_getaddrinfo`（cm_server.rs:31）、`rdma_create_ep`（cm_server.rs:54）、`rdma_listen`（cm_server.rs:63）、`rdma_get_request`（cm_server.rs:72）、`ibv_query_qp`（cm_server.rs:83）、`rdma_reg_msgs`（cm_server.rs:105）、`rdma_post_recv`（cm_server.rs:129）、`rdma_accept`（cm_server.rs:145）、`rdma_get_recv_comp`（cm_server.rs:156）、`rdma_post_send`（cm_server.rs:169）、`rdma_get_send_comp`（cm_server.rs:188）。

`devices.rs` 依赖 `async_rdma::device::DeviceList`（devices.rs:1），它封装 `ibv_get_device_list`（device.rs:58）、`ibv_get_device_name`（device.rs:123）与 `ibv_get_device_guid`（device.rs:142）。

CM 路径与 TCP 路径在 `build` 之前没有分叉。`RdmaBuilder::cm_connect` 先看连接类型（lib.rs:549），然后是三步：`build`（lib.rs:556）、`cm_connect_helper`（lib.rs:557）、`init_agent`（lib.rs:558）。`build` 出来的 `Rdma` 与 TCP 路径是同一个构造函数（lib.rs:1265）：打开设备、事件通道、CQ、PD、内存分配器和 QP（lib.rs:1272-1315），QP 停在 INIT 状态（protection_domain.rs:68）。raw 模式下 `init_agent` 什么都不建（lib.rs:1448-1459），所以 cm_client 里没有 Agent——注释说的就是这个（cm_client.rs:20）。

## ④ 数据流

**(a) 主动端建连。** `cm_connect_helper`（lib.rs:1133）填好 hints（lib.rs:1137-1139），`rdma_getaddrinfo` 解析地址（lib.rs:1142-1148），`rdma_create_ep` 创建 CM 标识（lib.rs:1155）。这次调用传了 PD、没传 QP 属性：按 rdma-core 的实现，只有 QP 属性非空才会顺手建一个 QP（本地克隆 `librdmacm/cma.c` 第 2977–2982 行）。随后库把自己刚才建好的 QP、PD、设备上下文、CQ 与完成通道的指针逐个写进 CM 标识（lib.rs:1176-1182），再调 `rdma_connect`（lib.rs:1195）。`rdma_connect` 发现标识上有 QP，就直接取它的 QP 号去连接（`cma.c` 第 1807–1810 行）；之后的状态迁移由内核侧的 CM 完成，库代码里找不到任何手动迁移。失败时调 `rdma_disconnect`（lib.rs:1199）。

**(b) 被动端建连。** `cm_server.rs` 的对应步骤是手工写的：hints 带 `RAI_PASSIVE`（cm_server.rs:28-29），`rdma_getaddrinfo`（cm_server.rs:31-37），填一份最小的 QP 属性（cm_server.rs:47-53），`rdma_create_ep` 这次传了 QP 属性、PD 传空（cm_server.rs:54），于是 PD 与 QP 都由 CM 创建。`rdma_listen`（cm_server.rs:63）、`rdma_get_request`（cm_server.rs:72）拿到连接后，先用 `ibv_query_qp` 查这个 QP 实际支持的内联长度（cm_server.rs:81-89）：够 16 字节就用 `IBV_SEND_INLINE`（cm_server.rs:99-100），不够就退回 SG 列表发送并多注册一块发送缓冲（cm_server.rs:115-126）。注册接收缓冲（cm_server.rs:105）、挂一个接收请求（cm_server.rs:129），最后 `rdma_accept`（cm_server.rs:145）。

**(c) 数据。** 客户端分配一块 16 字节内存、填满 1（cm_client.rs:29-32），`send_raw` 把这块内存作为一个工作请求交给 QP，然后等完成（lib.rs:1808；queue_pair.rs:905）。服务端在 `rdma_get_recv_comp` 上轮询到完成（cm_server.rs:154-157），断言内容（cm_server.rs:165），再原样发回去（cm_server.rs:168-177）。客户端 `receive_raw` 分配一块新内存、挂接收、等完成（lib.rs:2071-2074），断言（cm_client.rs:41）。全程没有立即数，也没有 Agent 协议的头。

**(d) devices。** `DeviceList::available()` 取设备数组（devices.rs:6；device.rs:54），没有设备就打印一句提示（devices.rs:7-10），否则打表头（devices.rs:12-13），对每个设备打印名字与节点 GUID，GUID 按十六进制居中 24 列（devices.rs:15-19）。

## ⑤ 设计决策

- **让 CM 接管库自己建的 QP，而不是让 CM 建 QP。** 建连时 QP 属性留空（lib.rs:1155），再把现成的 QP 指针补进去（lib.rs:1176）。这样 CQ、PD、内存分配器都还在库的手里，raw 模式的方法才能照常工作；CM 只负责“把 QP 号告诉对面”这一件事。
- **CM 标识从此不销毁。** `src/lib.rs` 里没有 `rdma_destroy_ep`。这大概不是疏忽：rdma-core 的 `rdma_destroy_ep` 会销毁标识上的 QP 和 CQ（`cma.c` 第 3004–3019、1712–1717、1447–1469 行），而此刻那几个指针是库的，销毁一次之后 Rust 的析构还会再来一次。代价是每条 CM 连接泄漏一个 CM 标识；地址信息也只在失败分支释放（lib.rs:1159）。
- **C 字符串靠调用方手工补零。** `rdma_getaddrinfo` 要的是以零结尾的字符串，库的做法是直接把 `&str` 的指针交出去（lib.rs:1143-1144），`src/lib.rs` 里没有 `CString`。文档示例知道这一点，在 `main` 里手工拼了 `"\0"`（lib.rs:534、lib.rs:538）；cm_server 的常量也自带 `\0`（cm_server.rs:17-18）。cm_client 没有做这件事，见⑥第 2 条。
- **新旧两个 `cm_connect` 的约束不一样。** builder 版不强制 raw（lib.rs:553-560）；旧式关联函数固定打开 raw 与 RCCM（lib.rs:2810-2811），建完再睡 1 秒（lib.rs:2820）。两个都只在 `cm` feature 下存在。
- **cm_server 先问设备再决定发送方式。** 内联长度是设备的属性，示例不假设它，而是查（cm_server.rs:81-89）再分支——这是从 rdma-core 示例原样继承的写法。

## ⑥ 新人提示

1. 头注里的命令跑不起来：cm_client.rs:10 的 `cargo run --example cm_client <server_ip> <port>` 没带 feature，而 Cargo.toml:49 要求 `cm` 与 `raw`。完整写法在 run.sh:77。cm_client.rs:6 与 cm_server.rs:6 的服务端命令不需要 feature。
2. cm_client.rs:59 把命令行参数原样传给 `cm_connect`，没有补零——`rdma_getaddrinfo` 会越过字符串末尾继续读。自己写客户端时，传进去的地址和端口要以 `"\0"` 结尾。
3. cm_client.rs:12 说默认端口是 7471，但客户端没有默认值：参数不足三个就退出（cm_client.rs:51-54）。默认端口只在服务端的常量里（cm_server.rs:18）。cm_server.rs:12 的同一句话末尾多了一个字母。
4. cm_server 的注册失败分支（cm_server.rs:106-113）对空指针调用 `rdma_dereg_mr`。rdma-core 的原版在这里直接跳到清理段（`rdma_server.c` 第 102–107 行）。成功路径也不释放任何资源，靠进程退出（原版的清理段在 `rdma_server.c` 第 147–160 行）；它只服务一个连接，发完就结束。
5. 库里有三处复制粘贴的痕迹：`recv_cq_channel` 连续赋值两次而 `send_cq_channel` 从未赋值（lib.rs:1179-1180）；旧式 `cm_connect` 的断言文案写的是 `RCSocket`（lib.rs:2813-2816）；`cm_connect` 文档示例里 accept 的失败分支打印的是 “rdma_get_request”（lib.rs:523-527）。另外 `cm_connect_helper` 的注释说它交换元数据（lib.rs:1130），函数体里没有任何交换。
6. raw 模式的错误文案里有 “agent is dropped”（queue_pair.rs:921），而 raw 模式并没有 Agent——这里说的是 CQ 事件监听器。
7. `rdma-env-setup/` 是一个没有检出的子模块（.gitmodules:1-4），工作树里是空目录。环境搭建脚本要到 `scripts/run.sh` 里找，后者用 Soft-RoCE 设备跑全部测试与示例（run.sh:59）。
