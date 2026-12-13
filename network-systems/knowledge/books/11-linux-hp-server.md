# Linux 高性能服务器编程（游双）知识笔记

## 书籍元信息

- 作者：游双；机械工业出版社，2013；ISBN 978-7-111-42519-9；约 631 页（电子版）。
- 定位：国内罕见的**实战向** Linux 网络编程进阶书，自序明言"主题和定位很明确——如何通过各种手段编写高性能的服务器程序"。作者自述本书是研读 Stevens《TCP/IP 详解》三卷与《UNIX 网络编程》两卷后"融入自己的理解和见解"的浓缩产物。
- 最大的特色是**一条主线贯穿全书**：从 TCP/IP 协议出发，逐章搭积木（socket API → 高级 I/O → 信号 → I/O 复用 → 定时器 → 进程/线程/池 → 有限状态机），最终在第 15 章合流为一个可运行的**简易 Web 服务器**，并用 webbench 压测验证（后经开源社区扩充为知名学习项目 qinguoyi 版 Linux-Web-Server（TinyWebServer）；本笔记他处所称 "spd" 名称来源不明，书中第 15 章示例并无此称）——"逐层构建 mini Web 服务器"是全书的教学骨架。
- 适用读者：已具备 C 语言与 Linux 基础、想从"会调 API"进阶到"懂协议、懂内核行为、能设计并发架构"的服务端工程师；也是国内后端/基础架构面试的高频参考书。

## 全书结构脉络

三篇十七章，层层递进：

**第一篇 TCP/IP 协议详解（1–4 章）**
1. TCP/IP 协议族：分层体系（应用/传输/网络/链路）、封装与分用、ARP、DNS、socket 与协议族的关系。
2. IP 协议：无连接不可靠服务、IPv4 头部逐字段、IP 分片、路由表与转发、ICMP 重定向、IPv6。
3. TCP 协议（全书协议核心）：头部结构、三次握手/四次挥手与状态转移图、复位报文段（RST）、交互流 vs 成块流、带外数据（URG/紧急指针）、超时重传（RTO、Karn 算法）、拥塞控制（慢启动、拥塞避免、快速重传、快速恢复）。
4. 综合案例：以访问一个真实 Web 服务器为线索，部署代理、用 tcpdump 抓包逐条分析 DNS/TCP/HTTP 交互——把前三章知识落到真实报文上。

**第二篇 高性能服务器编程（5–15 章，主体）**
5. Linux 网络编程基础 API：socket 地址（字节序、地址结构）、socket/bind/listen/accept/connect/close、TCP/UDP 读写（send/recv、readv/writev）、带外标记（SIOCATMARK）、SO_* 选项、getaddrinfo。
6. 高级 I/O 函数：pipe、dup/dup2（重定向与 CGI 基础）、readv/writev、**sendfile**（零拷贝）、**mmap/munmap**、**splice**（任意 fd 与管道间零拷贝搬移）、tee、fcntl。
7. 服务器程序规范：syslog 日志、用户信息（setuid）、进程组/会话/守护进程、资源限制、chroot 与工作目录、后台化（daemon 化的完整例程）。
8. 高性能服务器程序框架（理论枢纽）：I/O 模型（阻塞/非阻塞/I/O 复用/信号驱动/异步）、**Reactor 与 Proactor 两种事件处理模式**（含"模拟 Proactor"）、**半同步/半异步与领导者/追随者两种并发模式**、有限状态机思想。
9. I/O 复用：select/poll/epoll（create/ctl/wait）完整语义、三者对比（fd 上限、拷贝开销、遍历方式）、非阻塞 connect、聊天室实例、同时处理 TCP+UDP、xinetd 超级服务。
10. 信号：信号的产生与分类、signal/sigaction、信号集与 sigprocmask、**统一事件源**（信号+I/O 事件统一到 epoll，用管道/signalfd 思路把 SIGALRM/SIGCHLD 纳入事件循环）、SIGHUP/SIGPIPE/SIGURG 等网络相关信号。
11. 定时器：SO_RCVTIMEO/SO_SNDTIMEO、SIGALRM、I/O 复用超时参数、**高性能定时器三种实现：排序链表、时间轮、最小堆**（各自插入/删除/触发复杂度对比）。
12. Libevent 源码分析：I/O 框架库的通用结构（统一事件源、Reactor 回调、event/event_base），以 Libevent 为例讲解框架内部。
13. 多进程编程：fork 语义与 COW、exec、SIGCHLD 收割僵尸进程、管道、信号量、共享内存、消息队列、**在进程间传递文件描述符**（sendmsg/SCM_RIGHTS）。
14. 多线程编程：pthread 创建/属性、POSIX 信号量、互斥锁（含死锁）、条件变量（虚假唤醒）、同步机制 RAII 包装类、多线程环境下的 fork 与信号。
15. 进程池与线程池：处理多客户的模型、**半同步/半异步进程池**（+CGI 服务器实例）、**半同步/半反应堆线程池**（+Web 服务器实例——全书集大成）。

**第三篇 优化与监测（16–17 章）**
16. 最大文件描述符数（ulimit/RLIMIT_NOFILE）、内核参数调整（somaxconn、tcp 相关 sysctl）、gdb 调试多进程/多线程、**压力测试 webbench**。
17. 系统监测工具：tcpdump、lsof、nc、strace、netstat、vmstat/ifstat/mpstat。

## 核心知识提炼

### TCP/IP 协议要点速览

- **握手挥手状态机**：三次握手 SYN→SYN+ACK→ACK，主动打开方经 SYN_SENT，被动方 LISTEN→SYN_RCVD→ESTABLISHED；握手每一方都消耗序号。四次挥手 FIN→ACK→FIN→ACK，主动方经 FIN_WAIT_1/FIN_WAIT_2→TIME_WAIT，被动方 CLOSE_WAIT→LAST_ACK。**CLOSE_WAIT 堆积 = 应用层没调 close（代码 bug）；TIME_WAIT 堆积 = 主动关闭方过多**。
- **TIME_WAIT 持续 2MSL**，目的：让旧报文自然消亡、确保最后一个 ACK 可重传。服务器避免 TIME_WAIT 的正确姿势是**让对方先关闭**或开启 SO_REUSEADDR（而非盲目改 `tcp_tw_reuse`/`recycle`）。
- **RST 复位**三种典型场景：访问未监听端口、异常终止连接（SO_LINGER lingero=0 用 RST 关闭）、向对端已完全关闭的连接发送数据（对端回 RST）。向已收 RST 的 socket 写→第一次触发 SIGPIPE（默认杀进程，服务器必须 signal(SIGPIPE, SIG_IGN)）。
- **交互流 vs 成块流**：交互式（telnet）用 Nagle 算法与延迟确认，成块传输靠滑动窗口；两者对延迟敏感与吞吐敏感的场景要用 TCP_NODELAY / TCP_CORK 分别调优。
- **超时重传**：RTO 由 RTT 平滑估计（R=αR+(1-α)M）加 β 倍方差；Karn 算法对重传报文不采样 RTT 且指数退避。
- **拥塞控制**：慢启动（指数增长至 ssthresh）→拥塞避免（线性 +1）→超时则 ssthresh=cwnd/2、cwnd=1；快速重传（3 个重复 ACK）+快速恢复（cwnd=ssthresh=cwnd/2）。书中对带宽时延积、SACK 亦有展开。

### socket API 与 TCP 异常场景交互

- 三种事件驱动异常必背：**读缓冲空 + 再 read**（阻塞 vs 非阻塞（EAGAIN）差异）、**对端关闭 → read 返回 0**（唯一判断对端正常关闭的方式）、**对端 RST → read 返回 -1/ECONNRESET**；write 到已关闭对端：第一次成功（触发 RST 回来），第二次触发 SIGPIPE/EPIPE。
- accept 的惊群（多进程阻塞在 accept，内核唤醒一个）与 EPOLLEXCLUSIVE；EMFILE 处理（先 reserve fd 或接受后立即 close）。
- listen backlog 含义（未完成+已完成连接队列，Accept 队列满时内核丢弃/回 RST 视 tcp_abort_on_overflow）；SYN Flood 与 tcp_syncookies。
- 端口复用 SO_REUSEADDR/SO_REUSEPORT；SO_LINGER 控制关闭行为；SO_KEEPALIVE 默认 2 小时太慢，应用层心跳更可靠；SO_RCVBUF/SNDBUF 与窗口。
- SIGCHLD 必须循环 `while (waitpid(-1, NULL, WNOHANG) > 0)` 收割，防僵尸。

### 网络调试工具

- **tcpdump**：`tcpdump -i eth0 -w data.pcap 'tcp port 80'`，配合 Wireshark 分析；BPF 过滤表达式（host/src/port/tcp[tcpflags]）。第 4 章整个案例靠它落地。
- **netstat**：`-antp` 看连接/监听/进程，`-s` 看协议栈统计（重传、被动打开失败），`-i` 接口；结合 state 判断 TIME_WAIT/CLOSE_WAIT 问题。
- **lsof**：`-i :port`、`-p pid`，查 fd 泄漏与端口占用（"Address already in use" 定位）。
- **nc**：手动充当客户端/服务端收发数据、端口扫描、配合管道做简单文件传输。
- 辅助：strace 追系统调用（验证阻塞/重试行为）、vmstat/ifstat/mpstat 看系统级瓶颈。

### I/O 复用：select/poll/epoll 深入

- select：fd_set 位图（1024 上限）、每次调用全量拷贝、返回后需 O(n) 遍历；poll：pollfd 数组（fds/nfds）无 1024 限制，但每次调用仍全量拷贝该数组并线性扫描。
- **epoll**：内核维护红黑树 + 就绪链表；epoll_ctl 注册一次、epoll_wait 只返回就绪 fd，开销 O(就绪事件数)（不随总 fd 数增长）；fd 数量无 select 式硬上限（仍受 RLIMIT_NOFILE 约束），适合海量连接。
- **LT vs ET**：LT 只要缓冲区仍有数据就反复通知（编程简单、容忍不读空——未读完仍会再通知）；ET 只在状态跃迁通知一次，**必须一次性把缓冲区读空（循环读至 EAGAIN）**，且 fd 必须非阻塞，否则最后一次 read 会永久阻塞。ET 减少事件次数，性能更高。
- **EPOLLONESHOT**：一个 socket 的事件只唤醒一个线程，处理完必须 epoll_ctl(MOD) 重挂，防止多线程并发操作同一 fd 造成的竞态（读到半条消息各自解析）。
- **事件模式 Reactor/Proactor**：Reactor = "读事件到了我来读"（同步非阻塞），Proactor = "内核读完通知我"（真异步 I/O，Linux 原生缺 AIO）；书中给出**用 epoll+非阻塞 I/O 模拟 Proactor** 的实用方案（主线程负责读写、工作线程处理逻辑）。

### 定时器

- 统一事件源思路：SIGALRM 定期触发 → 定时器结构里找到期任务 → 信号处理函数只写管道，epoll 监听管道读事件，在事件循环主体处理（避免异步信号安全限制）。
- **排序链表**：插入 O(n)、到期 O(1)，适合定时任务少且到期密集的场景。
- **时间轮**：以 tick 为槽的环形数组+散列链，插入/删除 O(1)，只需一个滴答信号；多层时间轮（类似钟表进位）支持大范围超时——Linux 内核（级联时间轮）用此思路；Nginx 定时器则是红黑树（ngx_event_timer_rbtree，按到期时间排序，取最左节点即最近到期任务）。
- **最小堆**：插入/删除 O(log n)，每次只看堆顶，epoll_wait 的 timeout 取最近到期时间即可实现精确定时——Libevent 采用。
- Web 服务器中的应用：非活跃连接超时断开（书中每个连接节点挂在定时器上，HTTP keepalive 空闲即关）。

### 高性能日志系统

- 第 7 章：syslog(openlog/syslog/logmask) 是规范做法，可输出到 syslogd 统一管理。
- 社区完善版（qinguoyi TinyWebServer；笔记所称 "spd" 来源不明〔已核·PDF p.564（§15.6）+ 全书检索：与原书一致——第 15 章示例为基于 http_conn 类的无名"简单Web服务器"，全书 631 页文本检索 "spd"/"spserver" 均 0 命中〕）的日志：**单例模式**（全局唯一实例，懒汉 + 局部静态变量线程安全实现）+ **同步/异步两级**：同步（阻塞）日志 = 直接格式化写文件，简单但锁竞争在高并发下成为瓶颈；**异步日志 = 前端线程写定长环形缓冲区，后端单独线程批量落盘**（生产者-消费者 + 条件变量），大幅降低调用方延迟与锁争用（注意：这是逐条入队的环形阻塞队列，与 Muduo 双缓冲——两块大缓冲整块交换、仅换缓冲时短暂持锁——是两种不同机制）。
- 细节：按天+超行数滚动文件、`__VA_ARGS__` 可变参宏 `LOG_DEBUG/INFO/Warn/ERROR`、格式化用可重入的 localtime_r / vsnprintf，注意 snprintf 返回值截断处理。

### 进程池/线程池与并发模式

- **半同步/半异步（half-sync/half-async）**：异步层（主线程用 epoll 侦听并接受新连接）+ 同步层（多个工作线程阻塞式逐个处理请求）+ 同步队列衔接。是"事件驱动接收 + 线程池计算"的通用折衷。
- **半同步/半反应堆（half-reactor）**：主线程 Reactor 监听所有 socket 事件，可读则把连接对象插入请求队列，工作线程竞争取出处理——书中线程池 Web 服务器即此模型；缺点是主线程仍负责所有 I/O 事件分发，工作线程间要加锁。
- **领导者/追随者（Leader/Follower）**：多线程轮流当 Leader 等待事件、其余 Follower 睡眠；Leader 侦测到事件后推举新 Leader、自己作为处理线程处理该事件——避免了队列与锁，线程角色轮换，Thrift/libuv 有类似思想〔待核：报告疑点——libuv 为单线程事件循环+线程池，与 L/F 多线程角色轮换差异较大；Thrift C++ TNonblockingServer 较接近（已尝试回书：原书 §8.5.2 全节（PDF p.290–294）及全书文本检索均无 Thrift/libuv 之提及，此句系笔记延伸、无原文可核，疑点维持）〕。
- 进程池版本：父进程预先 fork 一组子进程，通过**共享内存 + 信号量/管道（含传递 fd）** 分发连接，配合 CGI（dup2 重定向到 pipe）执行外部程序。
- 池化的本质：**预创建避免运行期 fork/pthread_create 开销 + 复用上下文（fd、内存）+ 控制并发上限防止雪崩**。

### 进程间共享与 COW

- fork 后**写时复制（Copy-On-Write）**：父子共享物理页，写时才复制——这是"预 fork 池"高效的理论基础；引用计数的页在写触发缺页复制。
- 共享内存最快 IPC（shmget/mmap MAP_SHARED），但需信号量/互斥锁同步；管道为字节流、fifo 半双工；消息队列有系统上限。
- **传递文件描述符**：socketpair + sendmsg，以辅助数据（cmsg）携带 SCM_RIGHTS，让"接受连接的进程"把连接交给"处理连接的进程"而不经内核再拷贝。

### 压力测试与 webbench

- webbench：经典 fork 模型压测工具，`webbench -c 1000 -t 30 http://ip:port/`，输出吞吐（pages/min、bytes/sec）与成功/失败计数。用法要领：并发数逐步加码观察拐点、区分 CPU/IO/锁瓶颈（配合 vmstat/mpstat/strace）。
- 压测前的必要调制：`ulimit -n` 提高 fd 上限、sysctl 调 `net.core.somaxconn`、`tcp_max_syn_backlog`、`ip_local_port_range`、TIME_WAIT 相关参数；压测中用 netstat 看 SYN_RECV/重传比，用 top 看单核打满（惊群/锁竞争信号）。

### 有限状态机解析 HTTP

- 两级 FSM：**主状态机**（CHECK_STATE_REQUESTLINE → CHECK_STATE_HEADER → CHECK_STATE_CONTENT）驱动**从状态机**（逐字符 parse_line，处理 `\r\n` 行结束与不完整行 LINE_OPEN/LINE_OK）。
- 主状态机返回 NO_REQUEST（数据不足继续读）、GET_REQUEST（完整请求）、BAD_REQUEST、INTERNAL_ERROR 等给上层分发——**把"解析到哪了"编码进连接状态**，天然支持非阻塞读的分段到达，是处理流式协议的标准武器（后可扩展至 chunked、WebSocket 升级）。
- GET/POST 处理 + 分离 URL 查询串、POST 用 Content-Length 定位消息体、响应行/头部/体拼装与 sendfile 发送静态文件。

### 一致性哈希〔笔记作者延伸，非书中内容〕

- 哈希环（0~2^32-1）、节点与 key 顺时针映射、**虚拟节点**解决数据倾斜；节点增删只影响环上相邻区段，缓存迁移 O(1/n)。对比普通 mod N 全量重映射。是缓存集群（memcached client 一致性哈希）与分布式存储选址的基础。

### spd 服务器完整架构剖析〔"spd" 名称来源不明：书中第 15 章示例并无此称，社区版实名 qinguoyi Linux-Web-Server（TinyWebServer）〕

社区完善的版本（每个学过本书的人的"毕业设计"）的完整数据面：

```
main → 初始化(忽略SIGPIPE/守护进程化/日志)
     → 线程池创建(半同步/半反应堆, N工作线程阻塞在请求队列)
     → epoll(LT或ET, 可选EPOLLONESHOT) 注册 listenfd
事件循环(主线程 Reactor):
  EPOLLIN on listenfd → accept → 新 connfd 注册进 epoll + 绑定定时器节点
  EPOLLIN on connfd   → readv 读入用户缓冲 → 将连接对象插入请求队列
  EPOLLOUT on connfd  → writev 分散写回；keepalive 则重置定时器并回到 EPOLLIN，否则关连接
  SIGALRM(经管道汇入 epoll, 统一事件源) → 定时器链表 tick，关闭超时非活跃连接
工作线程: 从请求队列取任务 → process(HTTP FSM 解析) → 业务处理(静态 sendfile / CGI fork+exec / POST 逻辑) → 生成响应(含状态行/头部/体) → epoll_ctl(MOD) 改事件为 EPOLLOUT，交回主线程写回
```
关键协作点：**Reactor 只在主线程**（避免事件竞态）；connfd 用 EPOLLONESHOT 保证单线程独占一个连接的完整生命周期；定时器（升序链表，按 timeout 排）与连接对象绑定；异常路径（对端 RST、写缓冲 EAGAIN）都有明确分支。压测下（webbench -c 10000+）能稳定支撑数万并发，就是各章组件正确组装的证据。

## 逐层构建的工程路线图

1. **协议层**：读第 1–3 章，配 tcpdump 抓自己机器的包，手工对照握手/挥手/RST/重传报文（第 4 章方法论）。
2. **API 层**：第 5–6 章逐个写小 demo：echo server（阻塞版）→ 用 sendfile/splice 改造文件传输，对比 strace 系统调用数。
3. **规范层**：第 7 章把 echo server 守护进程化、加 syslog。
4. **事件层**：第 9–11 章，select→poll→epoll 三版 echo；再实现统一事件源（信号汇入 epoll）+ 排序链表定时器做超时踢除。
5. **并发层**：第 13–15 章，单线程 Reactor → 半同步/半反应堆线程池 + HTTP 有限状态机 → 完整 mini Web 服务器；进阶替换为时间轮/最小堆、异步日志单例。
6. **验证层**：第 16–17 章，调 fd/内核参数，webbench 阶梯压测，用 netstat/tcpdump/strace 定位瓶颈（惊群、锁、慢日志磁盘）。
7. **延伸**：第 12 章读 Libevent 源码对照自己手写的 Reactor；再读 Muduo（陈硕）/ Nginx 源码走通工业级版本。

## 与 UNP/Stevens 体系的互补

- Stevens《TCP/IP 详解》给出**协议的完备理论**（卷一协议行为、卷二实现、卷三事务/HTTP/NNTP），UNP 卷一给出 **API 的百科全书**（每个选项、每个边界条件、IPv6、原始套接字、进程间通信细节）；但两者体量巨大、偏手册式，且示例离散。
- 本书的价值是**中文实践桥梁**：只保留"写一个高性能服务器必需"的协议与 API 子集，用同一条构建主线串起来，并补上 Stevens 时代缺失或未强调的内容——epoll（2.6 内核后）、ET/LT 实践、EPOLLONESHOT 多线程竞态、零拷贝一族（sendfile/splice）、统一事件源、时间轮定时器、Libevent 源码、webbench 压测闭环。
- 推荐组合拳：**本书打骨架与工程直觉 → UNP 卷一查 API 细节与边界 → 《TCP/IP 详解》卷一深挖协议** → Muduo/Nginx 源码进阶。书末参考文献也直接指向 Stevens 系列，作者自认是其"浓缩+重述"。

## 推荐精读章节

- **第 3 章 TCP 协议详解**：状态机、RST、超时重传、拥塞控制——面试与排障的核心，配合 tcpdump 实操一遍价值最大。
- **第 8 章 高性能服务器程序框架**：Reactor/Proactor、半同步/半异步、领导者/追随者——全书理论枢纽，篇幅小密度高。
- **第 9 章 I/O 复用**：epoll 语义与 LT/ET、三种复用对比、非阻塞 connect——工程上使用频率最高。
- **第 11 章 定时器**：排序链表/时间轮/最小堆三实现与复杂度权衡——数据结构与网络的经典结合。
- **第 15 章 进程池与线程池**：半同步/半反应堆 + Web 服务器实例——全书集大成，建议逐行敲一遍。
- 次优先：第 4 章（抓包方法论）、第 6 章（零拷贝）、第 10 章（统一事件源）、第 16–17 章（压测与工具）。
