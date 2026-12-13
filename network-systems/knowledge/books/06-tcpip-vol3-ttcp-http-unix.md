# 书籍元信息

- **书名**：TCP/IP Illustrated, Volume 3: TCP for Transactions, HTTP, NNTP, and the UNIX Domain Protocols（《TCP/IP 详解 卷3：TCP 事务协议、HTTP、NNTP 和 Unix 域协议》）
- **作者**：W. Richard Stevens（Addison-Wesley，1996 年出版；中文版由人民邮电出版社引入，胡谷雨等译〔待核（已尝试回书，PDF 无法定位：本 PDF 为英文原版，扉页/版权页（PDF p.7–8）仅含 Addison-Wesley 1996 年英文版信息（ISBN 0-201-63495-3，2003 年 3 月第 13 次印刷），无任何中译本出版信息，无法据此核实）〕）
- **定位**：Stevens "TCP/IP 详解三部曲" 的收官之卷。卷1 用 tcpdump 逐行讲解协议本身，卷2 用 4.4BSD-Lite 源码讲解实现，卷3 则转向"TCP 之上的事务化应用与本地 IPC"——T/TCP 扩展、HTTP/1.0 与 NNTP 应用协议剖析、Unix 域协议，并附 API 与测量方法。
- **本书 PDF**：338 页扫描版（CCITTFaxDecode 图像、无文本层），本笔记基于全书结构与各章核心内容提炼。
- **全书特色**：延续卷1 的"用 tcpdump 报文跟踪来讲协议"方法论；附录 A「Measuring Times」（p.291–300）讲测量方法：A.1 用 ping 测 RTT（p.292）、协议栈耗时测量、时延与带宽；附录 B「Coding Applications for T/TCP」（p.303）为 T/TCP 客户/服务器编程〔已核·p.291–292/303：A.1 明言 ping 程序 "described in detail in Chapter 7 of Volume 1"（实现详解在卷1 第7 章），附录无 traceroute、无测量程序源码；ttcp 系 §16.3（p.222）所用的测量工具（修改版公共域 ttcp 程序），非附录内容——原"附录给出 ttcp、ping、traceroute 实现要点"与原书不符〕；对 HTTP/1.0 的逐字段剖析是后来无数 Web 著作的原型。

## 全书结构脉络

全书四大部分 + 附录：

1. **T/TCP：TCP 上的事务协议（第 1–14 章，约占一半篇幅）**
   - 从"事务 = 请求 + 响应"的模型出发，指出 UDP 快但不可靠、TCP 可靠但三次握手（3WHS）+ 关闭时延（2MSL 或 TIME_WAIT）对短事务开销过大。
   - 讲解 T/TCP（RFC 1379 / RFC 1644，Braden 提出）：TAO（TCP Accelerated Open）测试、连接计数 CC（Connection Count）与 CCnew/CCecho 选项、TCP 的状态机精简（精简到 3 次报文交换完成事务：请求带数据、响应带 FIN、最后 ACK）、TIME_WAIT 截短至约 8×RTO（RFC 1644；秒级，而非标准 TCP 2MSL 的可达 4 分钟），期间保留最小控制块维持对端 CC 缓存（tao_cc）供后续事务继续 TAO。
   - 给出 T/TCP 参考实现（在 4.4BSD-Lite（Net/3）网络代码之上的扩展，Net/3 公开版本身不含 T/TCP；TAO 缓存按对端经 `tcp_gettaocache(tp->t_inpcb)` 获取（Ch.8 tcp_output 代码，约 p.99），全局 CC 计数器为 `tcp_ccgen`（§4.7，约 p.61），书中无 tcpcb 内 `tcp_cc` 字段〔已核·p.26–27（§1.9 Implementations）："the publicly available Net/3 release does not include the T/TCP modifications covered in this text"；实现谱系为 Braden 与 Liming Wei 在 USC ISI 为 SunOS 4.1.3 做出（1994-09）→ Olah 移植 FreeBSD 2.0 → 作者移植 BSD/OS 2.0（书中示例主机 bsdi/laptop 所跑代码）——书两处均写 BSD/OS **2.0** 非 2.1，且方向是 FreeBSD 在前，待核所述"BSD/OS 2.1 后入 FreeBSD 2.x"与原书不符〕）与客户端/服务端代码示例（`client_ttcp`/`server_ttcp`）、性能对比测量：T/TCP 相比 UDP+超时重传与 TCP+3WHS 的 RTT 节省。
   - 讨论 T/TCP 的兼容性、安全性（CC 回绕、伪造 CC 的风险）与实施状态。

2. **HTTP：超文本传送协议（第 15–24 章）**
   - HTTP/1.0 的报文语法：请求行（方法 GET/HEAD/POST、URI、版本）、状态行、首部字段；逐个剖析通用首部、请求首部（Accept、Authorization、Referer 等）、响应首部（Server、WWW-Authenticate）、实体首部（Content-Type/Length/Encoding、Expires、Last-Modified）。
   - 典型交互的 tcpdump 时序分析：并行连接、持久连接雏形（keep-alive 非标准扩展）、代理（proxy）与网关（gateway）的区别、缓存（caching proxy）与命中判定。
   - HTTP 与 NNTP 的写法均为"协议 + 真实报文样本 + 客户端实现（如 Netscape/Mosaic 的行为差异）"。

3. **NNTP：网络新闻传送协议（第 25–30 章）**
   - RFC 977 的命令/响应模型（LIST/GROUP/ARTICLE/POST/NEWNEWS/IHAVE 等）、状态码 1xx–4xx 语义、新闻分发拓扑（feed、被动/主动取流；innfeed 式流模式 MODE STREAM 与 CHECK/TAKETHIS 扩展〔笔记作者延伸，非书中内容——该流式扩展随 1998 年后的 INN 2.x/innfeed 出现、2006 年才标准化（RFC 3977/4644 系列）；书成于 1996 年，书中 NNTP 部分基于 RFC 977 + INN 1.x 的 nntpd（IHAVE 推送）〕）。

4. **Unix 域协议（第 16–18 章，Part 3）**〔已核·目录 p.xii–xiii（PDF p.13–14）：原书 Unix 域部分为 Part 3＝第 16 章 Unix 域协议导论（p.219–225）、第 17 章实现（p.227–261，uipc_usrreq.c 逐函数讲解）、第 18 章 I/O 与描述符传递（p.263–289）；全书共 **18 章**＋附录 A（Measuring Times，p.291）/附录 B（Coding Applications for T/TCP，p.303）＋Bibliography＋Index，其余为 Part 1 T/TCP＝Ch.1–12、Part 2＝Ch.13 HTTP（p.159）/Ch.14 HTTP 服务器报文分析/Ch.15 NNTP——原"31–37"与审计所猜"31–33"均误〕
   - Unix 域套接字（`AF_UNIX`/`AF_LOCAL`）：字节流（SOCK_STREAM）与数据报（SOCK_DGRAM）两种服务、命名（路径名绑定与文件系统权限即访问控制）、无路径名绑定（匿名/隐式 bind）、描述符传递（SCM_RIGHTS）与凭据传递（BSD 的 SCM_CREDS + `struct cmsgcred`，含 pid/uid/euid 与组列表）。
   - 性能：同主机上 Unix 域 vs TCP/UDP 回环 vs 管道的吞吐与时延测量（Stevens 的著名结论：Unix 域字节流通常比 TCP 回环快约 2 倍，数据报比 UDP 回环快）。

## 核心知识提炼

### 1. T/TCP：跳过三次握手的 TAO 与 CC

- **动机**：一次事务（如 DNS over TCP、HTTP 单请求）若用标准 TCP，需要 3WHS 的 1 个额外 RTT，加上主动关闭方 2MSL（可达 4 分钟）的 TIME_WAIT 占用控制块。事务型负载下这两项开销不成比例。
- **CC（Connection Count）**：每台主机的全局单调递增计数器，随 SYN 携带（`CC` 选项），配合 `CCnew`（缓存失效时用）与 `CCecho`（回显对方的 CC）。每个缓存 `<peer, CC>` 记录"我见过的该对端最大 CC"。
- **TAO（TCP Accelerated Open）**：服务端收到带数据的 SYN 时，若其中 CC 大于缓存的该客户端旧 CC，则判定"这不是旧重复报文"，直接跳过 3WHS 接受数据并生成响应——事务压缩为 3 段报文（SYN+data+FIN / SYN+ACK+data+FIN / ACK），最少 1 个 RTT 内完成。
- **状态机改造**：引入新状态（SYN_SENT*、SYN_RCVD*、LAST_ACK*、CLOSING*），允许 SYN 携带数据并被应用立即读取；TIME_WAIT 被赋予新语义——截短至约 8×RTO（RFC 1644，秒级而非 2MSL 的分钟级），期间保留最小控制块维持对端 CC 缓存（`tao_cc`），使同客户后续事务可以继续 TAO。
- **为什么 T/TCP 未普及（本书出版时已见端倪，后被历史证实）**：
  1. **部署协调问题**：TAO 依赖两端与中间设备都容忍 SYN 携带数据并正确处理新 TCP 选项；NAT/防火墙崛起后 SYN 载荷与非常规选项常被丢弃，实际环境中 TAO 命中率骤降。
  2. **安全顾虑**：CC 是每主机计数器，伪造 CC 令攻击者可绕过 3WHS 完成欺骗事务（对换 CC 的强弱认证讨论贯穿第 4、14 章），TCP 序列号加密（RFC 1948 ISN 生成）与后来 SYN cookie 的普及消解了部分动机。
  3. **应用侧替代方案更便宜**：HTTP keep-alive（持久连接）复用同一条 TCP，把握手成本摊薄到多个请求；HTTP/1.1（RFC 2068/2616，1996–1999）把持久连接默认化并加入 pipeline，配合缓存命中，收益接近 T/TCP 而无需改内核 TCP。
  4. 真正"跳握手"的需求后来由 **TCP Fast Open（RFC 7413, 2014）** 以更保守的 cookie 方式实现——T/TCP 的思想遗产，而 T/TCP 本身（RFC 1644）已被 RFC 6247（2011 年）标记为 Historic（此前实际早已弃用）。
- **历史地位**：T/TCP 是"在传输层为短事务优化"的最系统实验，其测量方法（第 14 章的计时对比）和"缓存隐式状态换取握手省略"的思路直接启发了 TFO、QUIC 0-RTT、TLS session resumption 等现代设计。

### 2. HTTP/1.0：报文、方法、状态码、MIME、代理与网关

- **报文模型**（文本行 + CRLF，实体与首部以空行分隔）：
  - 请求：`Method URI HTTP/1.0\r\n` + 首部；响应：`HTTP/1.0 Status-Code Reason\r\n` + 首部 + 实体。
  - 方法：`GET`（取实体，应幂等）、`HEAD`（只取首部，用于校验/测速）、`POST`（提交数据给服务器处理）。PUT/DELETE 等在 1.0 时期尚未标准化（HTTP/1.1 引入完整方法集）。
  - 状态码分族：1xx 信息、2xx 成功（200 OK、201 Created、204 No Content）、3xx 重定向（301、302；304 Not Modified 配合 If-Modified-Since 实现条件 GET——本书重点剖析的缓存机制）、4xx 客户端错（400、401 认证、403、404）、5xx 服务器错（500、501、502 网关、503）。
- **MIME 承载**：`Content-Type: type/subtype`（text/html、image/gif…）、`Content-Encoding`（gzip 压缩）、`Content-Length` 与定界（无长度时依赖连接关闭）、`charset` 参数；`Accept:` 协商；`Content-Type: multipart/form-data` 由 1.0 后期表单提交引入。
- **代理 vs 网关**（第 13 章，仅 §13.6 一句带过）：代理对客户呈现服务器角色、对服务器呈现客户角色，转发请求并可缓存；网关则代表服务器终止协议（或做协议转换，如 HTTP→NNTP 网关让浏览器读新闻组）〔已核·p.166/167/173：图 13.3（p.166）列出 HTTP/1.0 全部 17 个首部（含 Expires、If-Modified-Since、Last-Modified、WWW-Authenticate，**无** Via/Proxy-Authenticate/Proxy-Authorization）；§13.6（p.173）仅一句提及"commonly called proxy [servers]"并注明"discussed in Chapter 4 of [Stein 1995]"，502 Bad Gateway（图 13.4，p.167）提及 gateway——Via/407/代理认证/逐跳首部系 HTTP/1.1（RFC 2068，1997-01）概念，书中并无，原待核判断成立〕。
- **缓存**（第 13.3 节，p.169）：过期模型（Expires、Last-Modified/If-Modified-Since → 304）、启发式新鲜度（取 Last-Modified 的 10% 这类经验规则〔已核·p.169：书中 §13.3 "Example: Client Caching" 仅讲客户磁盘缓存＋If-Modified-Since 条件 GET→304（ telnet 报文样本实证），Expires 只作为首部名列于图 13.3（p.166），全书无 10% 启发式——该规则系 RFC 2616 §13.9 示例，非书内实有内容，原待核判断成立〕）——这些 1.0 时代机制演化为 1.1 的 Cache-Control 与后来的 CDN 体系。
- **tcpdump 视角**：本书把一次页面加载拆成 DNS 查询 → TCP 连接 → 请求/响应 → 连接关闭，量化了"每个对象一次连接"的 RTT 浪费——正是这个测量为 keep-alive 与 1.1 持久连接提供了实证依据。

### 3. Unix 域协议：本地 IPC 的正解

- **两种服务**：SOCK_STREAM 提供可靠有序字节流（无 TCP 的握手/拥塞开销，不丢不重），SOCK_DGRAM 提供保留报文边界的数据报（且**不保证有序**——与 UDP 一致的语义，但在本机不丢失）。Unix 域没有"半关闭"标准语义上的端口耗尽问题，也没有 2MSL。
- **命名与权限**：bind 将套接字绑定到文件系统路径名；该路径文件的权限位（如 0700）即成为访问控制——这是 Unix 域独有的"用文件系统做 ACL"能力。也可不命名（客户端隐式 bind 自动分配），适合同主机父子进程间匿名通信（socketpair）。连接时对服务器路径的写权限即连接资格，服务端 accept 后可进一步核验对端凭据。
- **描述符传递 SCM_RIGHTS**：通过 `sendmsg`/`recvmsg` 的辅助数据（`struct cmsghdr`，level SOL_SOCKET, type SCM_RIGHTS）把一个打开的文件描述符**复制**进接收进程——不是传数字，而是内核在接收进程中真正建立新的描述符表项。注意 cmsg 对齐（CMSG_SPACE/CMSG_LEN 宏），且 Unix 域数据报/字节流均可承载；应用如 rmtcmd、长连接服务把监听套接字传给工作者进程。Linux 上这是 systemd socket activation、sshd 分离特权进程、容器运行时把 fd 递给容器 init 的底层机制。
- **凭据传递**：接收方可要求发送方身份随消息附带——BSD 的 `struct cmsgcred`（SCM_CREDS，pid/uid/euid 与组列表），Linux 的 `struct ucred`（SCM_CREDENTIALS，pid/uid/gid），由内核担保不可伪造，用于本地服务的免认证授权（例如 systemd、dbus 的身份核验）。
- **性能**：Stevens 的测量（§16.3 Performance，p.222–223：修改版公共域 ttcp 程序、16,777,216 字节、五系统对比图 16.2；§18.11 Performance (Revisited)，p.288–289）显示：Unix 域字节流吞吐约为 TCP 回环的 2 倍（省去 TCP/IP 全套头部处理、校验和、协议状态机与拥塞控制；报文不再分片、拷贝路径更短）；Unix 域数据报显著快于 UDP 回环；与管道相比，Unix 域套接字以略低的吞吐换取全双工与网络 API 同构——同一份代码 `AF_INET`/`AF_LOCAL` 切换即可。另有一条著名细节：Unix 域数据报路径历史上无接收缓冲耗尽的复杂拥塞控制——接收队列满时发送方的输出操作直接返回 ENOBUFS〔已核·p.265（§18.2）：书中与 Ch.17/18 目录函数清单均无 `unp_dg` 符号，数据报 PRU_SEND 由 uipc_usrreq.c 的 `uipc_usrreq`（switch 分支，图 18.2 区域）处理；书原文为 ENOBUFS 而非 EAGAIN（"the sender receives an error return from its output operation if there is not enough room on the receive queue"），并引 [Rago 1993]：SVR4 可在编译期选择是否为 Unix 域数据报提供流控；又 p.223/288 证实"2 倍"结论原文为 "more than twice as fast as a TCP socket on a Berkeley-derived kernel"（SVR4/Solaris 增幅较小）〕。
- **协议族细节**：地址结构 `sockaddr_un`（108 字节路径名限制 sun_path；末字节必须为 NUL，否则 EMSGSIZE）〔已核·p.241–242（§17.8 PRU_CONNECT 与 unp_connect）：原书仅以 NDINIT/namei 查找 sun_path（FOLLOW 符号链接、vnode 须为 VSOCK、核验进程写权限），全书无"路径名必须是绝对路径/绝对路径表现更好"之说——该句系记忆杂讯已删；POSIX 相对路径之辨超出本书可核范围〕；未 connect 的数据报套接字发送会得到 EDESTADDRREQ 等。

## 对今天的启示

- **Unix 域套接字是现代本地服务的事实标准**：Docker/containerd 的 `/var/run/docker.sock`、PostgreSQL 的 `/var/run/postgresql/.s.PGSQL.5432`、MySQL、Redis（unixsocket 配置）、X11/Wayland、systemd journald 的 `/run/systemd/journal/socket`，以及 macOS 的 `launchd` 激活套接字——全部是本书第 16–18 章内容的工程化。同主机容器间通信用 volume 挂载共享 Unix 套接字（如 K8s sidecar 与主容器共享 socket 目录）常优于走 TCP 回环+NAT。
- **描述符传递的传承**：systemd 的 **socket activation**（PID 1 创建监听套接字，按需传给服务进程，LISTEN_FDS 协议）本质就是 SCM_RIGHTS + 环境变量约定；CGI/FastCGI 把连接 fd 交给应用进程、OpenSSH 的 `sshd -D` 与分离式 per-connection 进程、甚至 io_uring 时代一些 fd 寄存服务，都依赖同一机制。Rust/Go 生态中 `go-systemd`、`sd_listen_fds` 封装即其现代面貌。
- **凭据传递 → 本地身份认证**：Linux `SO_PEERCRED`（getsockopt 一侧）+ SCM_CREDENTIALS 构成本地 IPC 的免密信任链，被 dbus/polkit/systemd 大规模使用——这是"本地协议不需要 TLS"的底气来源。
- **T/TCP 的教训比它的机制更有价值**：传输层优化若要求全网协调升级则难以落地；应用层的 keep-alive/HTTP 持久连接以零内核改动的成本赢得了市场。"跳过握手"的正当需求最终由 TCP Fast Open（SYN 携数据 + cookie 防欺骗，正是吸收了 T/TCP 被 spoof 的教训）、TLS 1.3 0-RTT、QUIC 早期数据以更安全的形式满足。读 T/TCP 一章等于读一部"0-RTT 设计的史前史"。
- **HTTP 章 = 理解 Web 演化的坐标原点**：今天调试缓存（304/ETag）、代理（Via/X-Forwarded-For）、内容协商，全部能在本书 1.0 时代的报文样本里找到原型；NNTP 章虽已冷门，但其"命令-响应流协议 + 邻居分发拓扑"的设计模式仍在邮件交换（SMTP routing）、RSS/feed 同步和消息队列拓扑中回响。
- **测量文化**：Stevens 用 ttcp/tcpdump/traceroute 把每一个性能断言落成数据。这种"先抓包、后结论"的工程习惯，是本书三卷共同的方法论遗产，今天对应于 wireshark/ebpf 时代的同一纪律。

## 推荐精读章节

1. **第 3–4 章（T/TCP 协议与 TAO/CC 语义）**——理解 0-RTT 类设计的原型与陷阱，是全书的智力核心。
2. **第 13–14 章（T/TCP 实现 API 与性能测量）**——看 Stevens 如何量化"省一个 RTT 值多少"。
3. **第 15–17 章（HTTP 概述、报文语法与首部详解）**——Web 协议的语源，与现代 RFC 对照阅读收益极大。
4. **第 19–20 章（代理、网关与缓存）**——CDN/中间盒体系的起源论述。
5. **第 16–18 章（Unix 域协议：API、实现与描述符传递）**——今天仍然每日运转的技术，工程价值最高。
6. **第 16.3 节与 18.11 节（Unix 域性能测量）**〔已核·p.222–223/288–289：全书仅 18 章，无第 34 章；性能基准在 §16.3（图 16.2，ttcp 五系统对比）与 §18.11 "Performance (Revisited)"〕——本地 IPC 选型（管道 vs Unix 套接字 vs 回环 TCP）的经典基准。
