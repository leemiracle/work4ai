# UNIX Network Programming, Volume 1: The Sockets Networking API（第3版）

- **作者**：W. Richard Stevens, Bill Fenner, Andrew M. Rudoff
- **版次**：第 3 版（2003，Addison-Wesley）；第1/2版为 Stevens 独著
- **定位**：Unix/网络编程的"操作圣经"——不是教材式的协议原理，而是每一行 socket API 的精确语义、边界条件与工程陷阱。所有现代网络库（libevent/libuv/Boost.Asio/Go net/Redis/NGINX）的底层都建立在这本书定义的知识之上。
- **适合谁**：写过 socket 但被 TIME_WAIT、EINTR、半开连接、epoll 边缘触发折磨过的工程师；面试后端/基础设施岗的核心知识来源。
- **配套**：书中源码 unpv13e（公开可下载），第1章即教如何编译。

## 全书结构脉络

全书 31 章 + 附录，可分六大块：

1. **简介与 TCP/UDP 基础**（Ch.1–6）：环境搭建、传输层概览、基本 TCP 客户端/服务器、基本 UDP 套接字
2. **高级套接字编程**（Ch.7–14）：套接字选项、UDP 外出接口、域名解析（getaddrinfo 时代）、IPv4/IPv6 互操作、守护进程与 inetd、高级 UDP/广播/多播、SCTP
3. **I/O 模型与并发**（Ch.15–18/30）：非阻塞 I/O、select/poll（第 6 章）、路由套接字、密钥管理套接字、非阻塞 connect/accept（Ch.15–16 的展开在 24–30 的 C10K 语境）
4. **名字与地址解析**（Ch.9/11）：getaddrinfo/getnameinfo 取代已废弃的 gethostbyname 族
5. **高级主题**（Ch.20–30）：信号驱动 I/O、线程（pthread 服务器模型）、IP 选项、原始套接字、数据链路层访问（BPF/PF_PACKET）、客户/服务器的心跳与死锁范式、非阻塞 connect 的移植性处理
6. **附录**：IPv4/IPv6 对照、调试技术、杂项（daemon 化、源码移植）

## 核心知识提炼

### 1. 套接字基础与地址结构

- 三族地址结构：`sockaddr_in`（IPv4）、`sockaddr_in6`（IPv6）、`sockaddr_storage`（通用、能容纳任意族的类型安全的对齐容器）。传参一律强转 `struct sockaddr*`。
- 字节序：网络字节序=大端。`htons/htonl/ntohs/ntohl`；x86 小端所以必须转换。`inet_pton/inet_ntop` 取代 `inet_addr`（后者失败返回 INADDR_NONE 与 255.255.255.255 混淆）。
- **TCP 回声服务器全流程**：`socket → bind → listen → accept → read/write → close`；客户端 `socket → connect → …`。服务端并发两代模型：fork-per-conn（Ch.4）、pthread-per-conn 或预派生/预线程（Ch.26/30）。
- `listen(backlog)`：历史上是"未完成连接队列+已完成队列"之和的提示值；SYN 到达→未完成队列，三次握手完成→移入已完成队列，`accept` 从后者取。队列满时新 SYN 被忽略（客户端重传），**accept 不一定是三次握手的参与者**。
- `bind` 端口 0 = 内核任选临时端口；`bind` 失败 EADDRINUSE，除非 `SO_REUSEADDR`（服务器重启立刻绑定处于 TIME_WAIT 的端口——TCP 服务器必设）。

### 2. 三次握手 / 四次挥手与状态机（结合 tcpdump）

- connect 触发 SYN（阻塞到收到 SYN-ACK）；accept 在握手完成后返回。
- close 触发 FIN；主动关闭方进入 FIN_WAIT_1/2 → TIME_WAIT（2MSL）。**TIME_WAIT 存在的两个理由**：①让旧连接的重复报文在网络中消亡；②保证最后一个 ACK 丢失时能重发 ACK（响应对端重传的 FIN）让对端正常关闭。
- SO_LINGER 选项可以改变 close 语义（abortive 发 RST 或等待指定时间）——发送 RST 的副作用：对端 read 立即返回 ECONNRESET，**排队数据全部丢弃**。
- 套接字五元组唯一；TCP 无法发起连接时返回的错误类型（ECONNREFUSED=对端无监听、ETIMEDOUT=超时、EHOSTUNREACH/ENETUNREACH=路由）。

### 3. 缓冲区、窗口与数据边界

- TCP 是字节流：`write n` 字节可能被拆成多个分节、多个 write 可能合并；`read n` 返回的是"当前可用的 min(n, 缓冲)"。**readn/writen（读满 n）/ readline（逐行）必须自己实现**——这是 UNP 源码第一批工具函数。
- 写大块数据时 SO_SNDBUF 满导致 write 阻塞/非阻塞返回 EAGAIN；接收方不读→窗口为 0→发送方持续 zero-window probe。
- UDP 保留报文边界：`recvfrom` 一次一个完整数据报，缓冲不足则截断（`msg_flags` 中的 `MSG_TRUNC` 只指示发生了截断，不返回丢弃字节数；Linux 私有扩展：`recv` 传入 `MSG_TRUNC` 标志时返回值才是真实数据报长度）；UDP 无流量控制——**bursts 丢包要靠应用层**。
- UDP `connect`：不做握手，只固定对端，收益=异步错误（ICMP port unreachable）能递回套接字、内核做来源过滤（只投递来自所指定对端的数据报，其余丢弃）、省去每次查路由。

### 4. 套接字选项（Ch.7 核心清单）

- `SO_REUSEADDR`（重启绑定 TIME_WAIT 端口；TCP 服务器事实标准）
- `SO_KEEPALIVE`（2小时默认周期的保活探测；周期太长，**应用层心跳才是正解**，Ch.7/21）
- `SO_RCVBUF`（决定窗口通告，须在连接建立、SYN 携带 Window Scale 之前设置才能生效）；`SO_SNDBUF`（发送缓冲，不参与窗口通告协商，设置时机不影响通告）
- `SO_REUSEPORT`（第3版未及；现代 Linux 的多进程同端口负载均衡——补充知识）
- `SO_LINGER`、`SO_BROADCAST`（UDP 广播必须显式开）、`IP_TTL`、`IP_MULTICAST_TTL/LOOP`、`TCP_NODELAY`（关 Nagle——与 delayed ACK 组合会造成 40ms 级延迟死锁，交互式协议必设）
- `TCP_MAXSEG`、SSTHRESH 等选项的不可移植性提醒。

### 5. 名字解析：getaddrinfo 体系（Ch.11）

- 旧的 `gethostbyname/gethostbyaddr` 不可重入且不支持 IPv6，已被 `getaddrinfo/getnameinfo` 取代——**唯一正确的新代码写法**：按 hint 指定 AI_PASSIVE/AI_ADDRCONFIG，遍历返回链表逐个尝试 bind/connect。书中 tcp_listen/udp_client 封装是标准范式。
- DNS 与解析器行为（resolv.conf、nsswitch.conf）对网络程序的影响。

### 6. IPv4/IPv6 互操作（Ch.10 补充，双栈要点）

- IPv4 客户端 ↔ IPv6 服务器：IPv4 映射地址 `::ffff:a.b.c.d`，双栈主机上绑定 in6addr_any 即可同时接受两种连接（受 `IPV6_V6ONLY` 控制）。
- `getaddrinfo + AI_ADDRCONFIG`（只在有 IPv4 地址时返回 IPv4 地址）是便携程序不踩坑的关键。

### 7. 守护进程与 inetd（Ch.13）

- daemon 化规范步骤：fork → setsid → 再 fork（防止重新取得控制终端）→ chdir("/") → umask(0) → 关闭/重定向 0/1/2。书中 `daemonize()` 是所有后台服务鼻祖级实现。
- inetd/xinetd 超级服务器：监听一批端口，连接到达才 fork+dup2 到 0/1/2 再 exec 服务程序——单连接小服务的零成本并发模式（现代对应物：systemd socket activation）。

### 8. 广播与多播（Ch.20–21 前后的 UDP 高级主题）

- 广播：目的 255.255.255.255/子网定向广播；广播风暴问题；必须 SO_BROADCAST。
- 多播：224.0.0.0/4，`IP_ADD_MEMBERSHIP` 加入组，IGMP 维护组成员；多播在局域网高效但**跨网段依赖路由器支持**——实战中大多退化为应用层分发（CDN/overlay）。

### 9. I/O 五种模型与 select/poll（Ch.6 概览、Ch.15–18 展开）

- 五模型：阻塞、非阻塞、I/O 复用、信号驱动（SIGIO）、异步（aio_*）。POSIX 定义：前四者是同步 I/O，只有 aio 是真异步。
- select 的 fd_set 三个集合 + timeout 语义（返回时集合被就地改写为就绪集）；FD_SETSIZE=1024 的历史局限；poll 无 1024 限制但仍是 O(n) 扫描。
- 书中强调的可移植细节：select 返回后必须遍历所有 fd 判断 FD_ISSET；timeout 返回后 Linux 会改写为剩余时间（不可重用）。另注：多线程各持自身 fd_set 副本对同一 fd 调用 select 并非 POSIX 未定义行为（真实代价是惊群/唤醒归属，Ch.30 预派生模型讨论过）；真正危险的是多线程共享同一 fd_set 被就地改写（数据竞争），与 fd 是否同一无关。
- （背景补充）epoll/kqueue/io_uring 是本书逻辑的直系进化：把 O(n) 扫描变 O(1) 事件表、支持 ET 边缘触发——本书教的"读写条件判断 + 非阻塞 + 循环到 EAGAIN"范式在 ET 模式下是**必需**而非优化。

### 10. 非阻塞 connect 与 accept（Ch.16）

- 非阻塞 connect 立即返回 EINPROGRESS；用 select 判断可写后，**必须再用 getsockopt(SOL_SOCKET, SO_ERROR) 查连接结果**（可写不代表成功，可能是 RST）。
- Berkeley 实现的坑：非阻塞 connect 期间不能再次 connect（EALREADY）；select 成功后立即 read 也不可移植。
- 非阻塞 accept 处理"连接已完成后客户又 RST"的 aborted connection（select 报可读但 accept 返回 ECONNABORTED，必须忽略重试）。
- Berkeley-derived 的 select 满队列时返回可读、SVR4 持有的连接会被忽略等方言差异——跨平台代码的清醒剂。

### 11. 线程服务器模型（Ch.26）

- pthread-per-conn 与进程池对比：线程共享全局带来方便与坑（共享 fd 表意味着 close 影响所有线程）。
- 生产者/消费者与条件变量范式（与 UNP 卷2 的 pthread 章互补）。
-（背景）线程模型之后的历史：C10K → 单线程事件循环 + 非阻塞（nginx/redis 路线，正是本书第15/16章技术栈的组合拳）。

### 12. 原始套接字与数据链路访问（Ch.28–29）

- 原始套接字 SOCK_RAW：可读 ICMP/自写 IP 头（ping/traceroute 的实现原理；IP_HDRINCL）；书中 ping/traceroute 程序是理解这两个工具的最好材料。
- BPF（BSD）/DLPI（SVR4）/Linux 三种数据链路访问方式；Linux 分两代 API：`SOCK_PACKET`（2.0 时代旧式包套接字，UNP 3e 成书时所用）与 `PF_PACKET`（2.2+ 的现代等价物，`AF_PACKET`+`SOCK_RAW`/`SOCK_DGRAM`，libpcap 现用）。libpcap 的底层即此——**抓包工具族的原理性章节**。

## 经典工程陷阱（面试高频）

1. **EINTR**：慢系统调用（accept/read/wait）被信号打断返回 EINTR，必须显式重试（除非装了带 SA_RESTART 的 handler，书中建议不依赖它而显式处理）。
2. **SIGPIPE**：对端关闭后继续 write 触发 SIGPIPE 默认杀死进程——服务器必 `signal(SIGPIPE, SIG_IGN)` 并把 EPIPE 当普通错误。
3. 猝发信号不排队：SIGIO/SIGCHLD 类信号处理器里必须循环处理（`while (waitpid(-1,NULL,WNOHANG)>0)` 处理僵尸；SIGIO 里把就绪 fd 记下来返回后处理）。
4. accept 返回前客户 RST（ECONNABORTED）、服务器派生进程关闭多余 fd（共享 fd 的引用计数语义）、fork 后 stdio 缓冲复制（fork 前 fflush）。
5. TCP 写-读死锁：双方同时写满缓冲互相等待——全双工不是免费的，需要事件驱动或独立线程处理读方向。
6. SIGCHLD 未收割 → 僵尸进程耗尽；inetd 模型下 SIGCHLD 处理器必须重入安全。

## 对现代代码的意义

- epoll/io_uring、libevent/libuv、Go runtime netpoller、Rust tokio：全部构建于本书定义的语义之上（非阻塞 fd + 就绪通知 + EAGAIN 循环）。读懂本书，异步框架的"魔法"（waker、超时、连接错误处理）就透明了。
- SO_REUSEPORT + 预派生进程池 = 现代 SO_REUSEPORT 多 worker 模式（nginx/后端标配）。
- getaddrinfo、EINTR/SIGPIPE、TIME_WAIT/SO_REUSEADDR、非阻塞 connect+SO_ERROR——这四件事至今每天都在生产环境被踩。

## 与其他书目的关联

- **前置**：APUE（文件 I/O、进程、信号、线程的底座）。
- **姊妹篇**：UNP 卷2（IPC：管道/共享内存/同步——构建多进程服务器需要）。
- **协议侧**：TCP/IP 详解卷1 提供同一批 TCP 行为的协议视角（TIME_WAIT/RST/窗口），UNP 给 API 视角，两者互为印证。
- **工程落地**：《Linux 高性能服务器编程》把本书与卷2 的技术合成为 epoll+线程池的实战。

## 推荐精读章节

1. **Ch.2 + Ch.5–6**（TCP/UDP 基础与 connect/accept 的真实时序）
2. **Ch.7 套接字选项**（排错时直接翻的参考章）
3. **Ch.11 getaddrinfo**（新代码的唯一合法解析方式）
4. **Ch.13 守护进程**（daemonize 的原始出处）
5. **Ch.15–16 非阻塞 I/O 与 connect/accept**（异步编程的语义根基）
6. **Ch.30 客户-服务器范式**（心跳、死锁、紧急数据的集大成收尾章）
7. 次优先：Ch.28–29（想懂 tcpdump/ping 原理时读）。
