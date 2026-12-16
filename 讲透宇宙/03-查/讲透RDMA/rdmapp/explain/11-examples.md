# 11 · examples——示例三部曲：库的使用文档、压测样板与"物理在 examples、命名空间在 rdmapp"的分层

> 文件：`examples/`（helloworld.cc 128 行 / send_bw.cc 98 行 / write_bw.cc 95 行 / acceptor.cc 65 行 / connector.cc 56 行 / qp_transmission.cc 61 行 + socket/ 四件 + include/ 七头）。建链机制（socket 家族/QP 交换协议）见组1 05 篇；本篇讲 examples 作为**库门面**的形态学。

## ① 角色定位

examples 目录承担三重身份：**使用文档**（README.md:80 直接指路过来学库）、**压测样板**（send_bw/write_bw 是两种口径的基准）与**建链参考实现的家**（acceptor/connector/qp_transmission/socket 七个 .cc 编为 `rdmapp_examples` 静态库，CMakeLists.txt:115-124）。

任务书前提甄别："examples 侧 acceptor/connector 双份实现，与 src 侧的关系"——**不存在双份**。src/ 只有 8 个 .cc（CMakeLists.txt:45-54），acceptor/connector/qp_transmission/socket 在全仓**只有 examples/ 这一份**，且全写在 `namespace rdmapp` 里（acceptor.cc:26、connector.cc:8、qp_transmission.cc:5）——**物理在 examples、命名空间在 rdmapp** 是本库最有特点的分层：install 只装库本体（CMakeLists.txt:138-139 装 rdmapp 静态库+include/rdmapp 头），acceptor/connector 不随安装发布——它们是"可替换参考实现"而非库契约（ONBOARDING 决策 2）。RDMAPP_BUILD_EXAMPLES 主仓默认 ON、被 add_subdirectory 引入时默认 OFF（CMakeLists.txt:16-20）。

三个可执行（CMakeLists.txt:129）：`helloworld send_bw write_bw`。qp_transmission 无 main 不是可执行，它是 examples 库的一部分（122 行）。

## ② 内部结构

**helloworld.cc（128 行）——单文件双角色全 verb 教学**：`main` 组装五件套资源链（110-115），argc 分流 1 参=服务端/2 参=客户端（116-125）。服务端 `server` 死循环 accept+detach（58-64）——detach 的"发射后不管"依赖 task 的 eager 语义（initial_suspend 返回 suspend_never，task.h:25）与 final_awaiter 自毁分支（task.h:35-37）。`handle_qp` 三幕剧：①send/recv 握手（19-23，`char buffer[6]="hello"` 含 \0 恰 6 字节）；②MR 交换+read/write_with_imm（26-37）；③原子操作（40-53，counter_mr 交换后等 fetch_and_add 与 compare_and_swap 各回执一次）。客户端 71-104 行把六类 verb 一文件演齐（send/recv/read/write_with_imm/fetch_and_add/compare_and_swap）。

**send_bw.cc（98 行）——send/recv 带宽总量式基准**：常量四件（17-20：2MB 缓冲/4 worker/8192 次/每 1024 打印），总量 `kTotalSizeBytes = 2MB×8192×4 = 64GB`（21 行）。核心模式是**模板协程 + future 汇合**：`worker<Client>` 用 `if constexpr (Client)` 按角色选 recv 或 send（31-35，服务端发/客户端收）；`handler` 起 4 个 worker、收集各自 `task::get_future()` 指针、逐个 `detach()`（46-52），再 `fut->get()` 等全（54-56）。**计时口径**：`tik` 在全部 detach 之后（53）、`tok` 在全部 get 之后（57），吞吐=总量/秒（58-62）——首包延迟与启动开销排除在计时窗外，量**稳态聚合带宽**；两端各自计时（对称跑 handler），报告本端视角。

**write_bw.cc（95 行）——单边 write 采样式 IOPS 基准**：口径完全不同——`std::atomic<size_t> gSendCount`（17 行）+ 独立 reporter 线程每秒 `exchange(0)` 采样输出 IOPS（75-80 行），无总耗时统计。负载：`kSendCount=2^30` 次 8 字节 write（19-20 行），终止协议用 `write_with_imm(0xDEADBEEF)`（37 行）——服务端被动侧只 post 一次 `recv(local_mr)` 等 imm 到来（52 行），校验存在且等于 0xDEADBEEF 否则抛异常（53-58）。被动侧全程零轮询零循环：单边 write 不消耗接收缓冲，服务端唯一的 recv 就是为了接 imm 终止信号。

**支撑件**：acceptor.cc 四个构造重载全委托最全七参版（28-49）；connector.cc 两构造+static `from_tcp_connection`（22-34）；qp_transmission.cc 的 send_qp/recv_qp（05 篇详析）；socket/ 四件是独立小 epoll 引擎。

## ③ 外部连接

- **对库本体的依赖面即"公开 API 实测清单"**：examples 总共用到 device/pd/cq/cq_poller/qp/local_mr/remote_mr/task/acceptor/connector/event_loop 十类——伞头 rdmapp.h 八头经传递包含（pd.h:8 带进 mr.h、cq_poller.h:11 带进 executor.h）即可 `#include <rdmapp/rdmapp.h>` 全拿（三个 main 均 13 行单 include）。
- **Doxygen 文档联动**：Doxyfile `EXAMPLE_PATH = examples`（988 行）+ qp.h 末尾两条 `\example` 指令（qp.h:470-479，点名 helloworld.cc 与 send_bw.cc）——这两个示例被吸收进 API 文档的示例页（pages.yml 部署的 GitHub Pages 上可查）；write_bw 无 \example 指令，只随目录收录。
- **CI 联动**：build.yml 的 Build 步骤（25-26 行）构建全部 examples——三个示例在 ubuntu-20.04+gcc-10 上是**兼容矩阵的活体测试**（无单元测试的库里，示例编译通过即 smoke test）。
- **README 的镜像关系**：README.md:41-47 的 server 片段与 helloworld.cc:58-64 逐句同构（accept 循环+detach）、README.md:18-26 五件套与 helloworld.cc:110-115 同构——README 是浓缩版，examples 是可运行版。注意 README.md:51 的 acceptor 参数序与实际签名不同（实为 loop,port,pd,cq，acceptor.h:40-42），示例代码才是权威。

## ④ 数据流：send_bw 一次完整跑分的对象编队

```
main (78-97)
  device ─pd─ cq ─cq_poller(内建 executor×4)          资源链：一份
  event_loop::new_loop + looper 线程                   建链引擎：一条
  └─ argc==2: acceptor(loop,port,pd,cq) ─server(acceptor)   （eager 启动）
  └─ argc==3: connector(loop,ip,port,pd,cq) ─client(connector)

server 协程                                  client 协程
  accept() ──TCP+30B QP 交换──► connect()     ← 单 QP：四 worker 共享
  co_await handler(qp)                        co_await handler<true>(qp)
    │ worker<false>×4 各持 2MB local_mr         │ worker<true>×4 各持 2MB local_mr
    │ loop 8192 次: co_await qp->send(local_mr) │ loop 8192 次: co_await qp->recv(local_mr)
    │   ↑ MR 复用：免裸 buffer 版的即时 reg/dereg（对照 ONBOARDING 决策 4）
    │ detach 后各自飞                          │ 同
    ▼                                          ▼
  tik=now (53) ── 4×fut->get() ──► tok=now (57)
  64GB / seconds → "Throughput: N MB/s" (58-62)
```

线程编队全景：main 组资源、looper 跑 epoll、cq_poller 忙轮询、executor 4 线程复活协程——**8 个 worker 协程（两端各 4）全部复活在这 4 条 executor 线程上**，吞吐由 HCA 流水深度而非线程数决定。

## ⑤ 设计决策

1. **一个二进制双角色（argc 分流）**：三示例全用"1 参=server、2 参=client"（helloworld.cc:116-125 等）——部署只需拷一个文件，两端同版本线格式天然一致。代价是 main 里的 if-else 模板在三文件重复（约 20 行×3）。
2. **两种基准口径覆盖两类负载**：send_bw 的**总量式**（起止计时+总吞吐）适合带宽型（大块、双端参与）；write_bw 的**采样式**（每秒 IOPS+imm 终止）适合时延/IOPS 型（小块、单边无对端参与）。终止信号选 imm 而非再发一条消息，是 imm 捎带在数据操作上零额外消息的典型用法（write_with_imm，qp.cc:310-312）。
3. **示例代码故意"不装库"**：业务协程满页裸 co_await 无 try-catch——异常直穿到 main 让进程死给你看。这是文档策略：示例展示 happy path 全貌，错误处理留给用户。
4. **MR 复用对照的活教材**：helloworld 用裸 buffer 版（每 co_await 即时 reg/dereg，qp.cc:221/435），send_bw/write_bw 用 local_mr 版（循环外注册一次）——两版 API 差异即 ONBOARDING 决策 4 说的 pin 开销，跑两示例对比即得体感。
5. **examples 库与主库同编译选项**：rdmapp_examples 继承同一套 RDMAPP_COMPILE_OPTIONS（CMakeLists.txt:125）——包括 gcc-10 下的 -fcoroutines 与 -flto，保证示例不会在"库能编而示例不能编"的编译器上假绿。

## ⑥ 新人提示

- **跑法**：两终端同机即可（soft-roce 回环）——`./helloworld 2333` 与 `./helloworld 127.0.0.1 2333`；先起 server。send_bw 输出的 MB/s 是**本端**视角，两端数字可能不同（计时窗不同）。
- **helloworld 的 buffer 模式别照抄**：`char buffer[6]="hello"` 后 recv 到的数据直接 cout（23/72 行）——能工作纯因对端发来的也是含 \0 的定长 6 字节；换任意长度消息就是缺终止符的越界读样板。自己写时 recv 后先 `buffer[n]=0` 或用 string。
- **send_bw 的 kSendCount 改大要同步想内存**：worker 的 local_mr 是常驻 MR（4×2MB 注册内存固定），但 CQE 积压上限看 cq 的 num_cqe（默认 128，cq.h:34）——极端并发下先撞 CQ overrun。
- **write_bw 的 2^30 次是小时级跑量**：8 字节×2^30≈8GiB 传输量、按百万级 IOPS 也要十几分钟——想快验改 kSendCount（20 行）即可，terminate 协议不受影响。
- **给示例加自己的协议时**：user_data 通道（qp.h:31-32/420）随建链交换，helloworld 未用；要传身份/版本号，塞进 `qp->user_data()` 再 connect/accept 即可，两端各拿一份（connector.cc:31/acceptor.cc:58 的搬运）。
- **改线格式要两端同 build**：示例双角色设计意味着新旧版本混跑时线格式（30B 头）两边不同才致命——升级库后先两端重编再联调。
