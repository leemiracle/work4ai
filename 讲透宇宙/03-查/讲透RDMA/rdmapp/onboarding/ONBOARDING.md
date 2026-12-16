# rdmapp（RDMA++）新人上手指南

> liuhaohua/rdmapp @ def70e7（本地 `/usr-data/data2/kylin/network/rdma/rdmapp`）；图谱 176 节点/387 边/14 层/16 步；行号锚已核实源码（2026-11-12）。

## 一、项目定位：把 verbs 回调式 API 变成 co_await 直线代码

README.md:7 一句话自述：封装 IB 队列对构建细节，提供带协程的现代 C++ 接口。它消掉的是原生 ibverbs 的三重负担：一次 write 要 `ibv_reg_mr`→填 `ibv_send_wr`→`ibv_post_send`→轮询线程 `ibv_poll_cq`→`wr_id` 手工配对→注销 MR；QP 有 RESET→INIT→RTR→RTS 状态机；两端要带外交换 lid/qpn/psn/gid。rdmapp 全收进库内，用户侧只剩：

```cpp
co_await qp->send(buffer, sizeof(buffer));   // README.md:34
```

协程不是语法糖：挂起后恢复发生在 executor 工作线程的完成回调里（qp.cc:293）。库本体 10 头+8 cc（CMakeLists.txt:45-54）编译为静态库（:58），API 收口伞头 rdmapp.h（3-10 行八个公开头）；要求 C++20（README.md:9）。

## 二、快速上手：五件套初始化

README quick example（README.md:18-26）五件套：①`device(0, 1)` 开 0 号设备 1 号端口选 gid_index（device.h:60-61）；②`pd` 保护域（pd.cc:18）；③`cq` 默认 128 CQE（cq.cc:20）；④`cq_poller` 轮询线程搬 CQE（cq_poller.cc:21）；⑤`event_loop::new_loop()`+独立线程跑 `loop()`——epoll 引擎，管建链 TCP 描述交换（event_loop.cc:114-159）。

服务端（README.md:41-47）：`acceptor(pd, cq, loop, 2333)` 后循环 `co_await acceptor.accept()`+`handle_qp(qp).detach()`。客户端（README.md:60-68）：`co_await connector.connect()` 后直接 recv/send。

构建：装 libibverbs-dev 后 cmake 两步（README.md:86-93）；examples 默认构建三可执行（CMakeLists.txt:114-135）；建议回环+soft-roce 先跑 helloworld。

## 三、架构总览：14 层读法

图谱 14 层归并为五个子系统（自底向上即依赖方向）：

- **L01-03 构建配置**：伞头 rdmapp.h、CMakeLists.txt+cmake/Findibverbs.cmake、CI 双流水线；
- **L04-05 基础底座**：task.h 协程帧、blocking_queue.h、debug.h/error.h/noncopyable.h、serdes.h；
- **L06-08 verbs 资源**：device/pd/mr/cq 四类资源 + cq_poller/executor 完成引擎；
- **L09-11 QP 与连接**：qp 全 verb 封装、event_loop/channel、tcp_connection/listener、qp_transmission 线格式；
- **L12-14 侧翼示例**：acceptor/connector 与三 example。

三条主链：**所有权链** device←pd←(mr,qp,srq)、cq←cq_poller←executor 全 shared_ptr；**完成链** 回调指针塞 `wr_id`→cq_poller 轮询→executor 执行回调恢复协程；**建链链** connector/acceptor→tcp_connection→qp_transmission→rtr/rts。L04 枢纽被引最密，先读再进 verbs 层。

## 四、核心链路：一次 `co_await qp->write(...)` 全链走读

1. **构造**：`qp::write` 返回 send_awaitable（qp.cc:357-361），构造即 `shared_from_this()` 保活 qp、对裸 buffer 即时 `reg_mr`（218-222）。
2. **挂起投递**：`await_suspend`（qp.cc:290-332）`make_callback` 堆分配闭包捕获 `[h, this]`，指针当 `wr_id`（qp.cc:303），按 opcode 填 remote_addr/rkey（306-322）后 `ibv_post_send`（325）；失败存异常 `return false` 不挂起（326-330）。
3. **轮询**：cq_poller 专职线程循环批量 `poll`（cq_poller.cc:28-37；底层 cq.cc:25-38）交 `executor_->process_wc`。
4. **回调恢复**：executor 默认 4 工作线程（executor.h:33）pop 出 wc（executor.cc:14-21），`wr_id` 转回回调指针执行——回调体仅 `wc_=wc; h.resume();`（qp.cc:291-294），**协程在 executor 线程复活**。
5. **取结果**：`await_resume`（qp.cc:344-350）重抛异常、`check_wc_status` 校验 25 种完成状态（error.h:31-89）、返回 `wc.byte_len`；析构时 local_mr 注销 MR（mr.cc:27-42），闭环。

**建链链路**：客户端 `connector::connect`（connector.cc:49-55）→`tcp_connection::connect` 非阻塞建连（EINPROGRESS 挂起、epoll 可写唤醒后 `getsockopt(SO_ERROR)` 定论，tcp_connection.cc:25-84）→`from_tcp_connection`（connector.cc:22-34）：本地建 QP→`send_qp` 发 lid/qpn/psn/gid（qp.cc:65-75）→`recv_qp` 两段式收对端（qp_transmission.cc:23-60）→rtr+rts（qp.cc:127-183）。服务端 `acceptor::accept`（acceptor.cc:47-58）镜像：先 recv_qp，再用远端参数构造 QP（自动 rtr+rts，qp.cc:40-47）后回发。

## 五、关键模块深讲

**task.h（106 行任务库）**：`value_returner<T>` 桥接 promise/future（task.h:11-15），void 特化 17-21；`promise_base::initial_suspend` 返回 `suspend_never`（task.h:25）——**eager 协程**，创建即执行，README 的 `server()` 死循环依赖此语义；`final_awaiter`（26-44）对称转移：有 `continuation_` 恢复父协程，否则销毁 detached 帧后 noop；`unhandled_exception` 异常塞 future（56-58）；`task_awaiter`（67-75）使 `co_await task` 成父子链；析构（81-90）默认阻塞等待；`detach()`（99-103）转分离自毁帧。

**mr 的 tag 特化双胞胎**：空标签（mr.h:14-19）；`mr<local>`（mr.h:34-102）持 `ibv_mr*`+`shared_ptr<pd>` 保活、析构注销；`mr<remote>`（mr.h:108-174）仅 addr/length/rkey 值三元组、可 deserialize（167-173）；`using` 成 local_mr/remote_mr（176-177）；`serialize` 输出 addr/length/rkey（mr.cc:44-50）即"把本端内存句柄发对端"。

**其余三件**：blocking_queue（blocking_queue.h:11-45）mutex+cv+closed，close 后 pop 抛 `queue_closed_error`；serdes（serdes.h:26-60）三组 enable_if——整型走大端、gid 原字节、`void*` 转 uint64 再大端（47-53）；event_loop（event_loop.h:18-37）epoll+eventfd+fd→weak channel 表，channel（channel.h:22-33）是"fd+读写回调"注册单元。

## 六、设计决策

1. **shared_ptr 全链 RAII**：awaitable 捕获 qp 的 `shared_from_this()`，qp 持 pd/cq/srq，local_mr 持 pd，pd 持 device——verb 在飞时整条资源链活着（内部访问用 friend+裸指针，pd.h:22、cq.h:23）。
2. **自研 epoll 循环而非 rdma_cm**：建链走普通 TCP+自定义线格式（qp_transmission.cc），不依赖 rdma_cm 服务，协议自控（user_data 可夹带应用数据，qp.h:31-32）。边界：**库只管 verbs，建链组件放 examples/**。
3. **编译兼容矩阵**（CMakeLists.txt:82-101）：GNU<11 加 `-fcoroutines`、Clang<17 加 `-fcoroutines-ts`；CI（build.yml）在 ubuntu-20.04 强制 gcc-10；`-flto` PUBLIC、`-fno-rtti` PRIVATE（60-76）。
4. **不用 ODP**：全库零命中 `IBV_ACCESS_ON_DEMAND`（grep 实证），MR 全显式注册——对照提供 ODP 的 rust-ibverbs，选最保守可移植路径。代价：裸 buffer 每次即时 reg/dereg（qp.cc:218-222），高频有 pin 开销，应改用预注册 local_mr 重载（qp.h:326-404），send_bw/write_bw 即如此。
5. **每 WR 必签名**：`sq_sig_all=0`（qp.cc:87）但 send_wr 带 `IBV_SEND_SIGNALED`（qp.cc:304）——每操作一 CQE，语义最简。

## 七、新人学习路径（按 16 步导览）

①全景：README+伞头；②构建与编译器分支；③task.h 全文精读，画 eager 启动→挂起→对称转移时序；④工具底座 noncopyable/debug.h/error.h；⑤device：gid 选择与原子能力探测（device.h:120/128）；⑥pd 与 reg_mr；⑦mr 双特化；⑧cq 四种 poll 重载（cq.h:45-64）；⑨executor 与 wr_id 技巧；⑩qp（心脏）：先状态机（qp.cc:77-183）再 send_awaitable（289-350）；⑪event_loop；⑫tcp 三 awaitable；⑬两段式协议；⑭acceptor/connector 顺序镜像（客户端先发后收、服务端反之）；⑮示例三部曲：helloworld 全 verb（17-107）→send_bw 多 worker（46-64）→write_bw；⑯外围：CI、Doxygen、pre-commit。检验：能默写第四节全链并说出对象归属。

## 八、已知坑与勘误（含图谱制作期勘误）

**用库之坑**：
- `qp::recv` 返回 `pair<byte_len, optional<imm>>`（qp.cc:467-477），write_with_imm 的 imm 从 second 取（helloworld.cc:34）。
- 裸 buffer 须存活到 co_await 返回（qp.h:228）：MR 到析构才注销，提前释放即 UB。
- 两类 qp 构造：带远端参数的直接 RTS（qp.cc:40-47），只给本地资源的停 INIT（53-59）。
- rtr/rts 硬编码 `path_mtu=4096`、`min_rnr_timer=12`、`timeout=14/retry=7/rnr_retry=7`（qp.cc:132-136、165-168），MTU<4096 链路或旧网卡在此踩雷。
- 回调指针裸放 `wr_id` 64 位：混入非本库 WR 会整数当指针解引用（executor.cc:18）。

**图谱制作期勘误**：
- **scanner 引号 `#include "..."` 系统性漏抓**：源码 89 条引号 include（grep 实测），手补 25 条边后 imports 边达 118。
- **tree-sitter 三类盲区手补**：①协程帧类嵌在类体内（promise_base/task_awaiter/promise_type 与 send/recv/rw/connect/accept_awaitable，末者 tcp_listener.h:19）；②模板显式特化（task.h:17、mr.h:34/108）；③SFINAE（serdes.h:26-60 enable_if 组）。
- **前向声明伪类甄别**：channel.h:10、pd.h:14、cq.h:16 的 `class event_loop;`/`class qp;` 均为单行前向声明非定义，不作类节点展开（已核实）。
- **CMakeLists.txt 归类**：曾误归 docs，终判 config（另四件 config：Findibverbs/Doxyfile/.clang-format/.pre-commit）。
- **Doxyfile 模板占比实测修正**：2658 行仅 335 行生效（约 87% 模板注释/空行），制作期"96%"口径偏高 9 个百分点，以实测为准。
- 无 LICENSE 文件但 badge 标 Apache-2.0（README.md:3）；上游维护地址 howardlau1999/rdmapp（README.md:87）。

——完。第四节 write 全链×第七节 16 步 tour=本库最短理解闭环。
