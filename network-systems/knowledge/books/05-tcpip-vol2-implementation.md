# 书籍元信息（4.4BSD-Lite 内核源码视角）

- **书名**：TCP/IP Illustrated, Volume 2: The Implementation
- **作者**：Gary R. Wright & W. Richard Stevens；Addison-Wesley，1995（咨询编辑 Brian W. Kernighan）
- **ISBN**：0-201-63354-X；PDF 共约 1174 页、32 章 + 附录（RFC 1122 合规性核对、源码获取）
- **研究对象**：4.4BSD-Lite（书中简称 **Net/3**）网络代码——CSRG 发布的"参考实现"，是 SunOS 4.x、SVR4、AIX 等"Berkeley 衍生实现"的共同祖先（连 bug 都一脉相承）
- **方法论**：**数据结构驱动（data-structures approach）**。每章先画出该模块的核心结构体（mbuf、ifnet、inpcb、tcpcb、radix_node……），再逐段讲解引用这些结构的 C 源码，全书穿插约 500 幅结构关系图与完整代码走读。卷 1 讲"协议做什么"，卷 2 讲"代码怎么做"。
- **阅读前提**：懂 TCP/IP 协议（卷 1）+ 操作系统基本概念（系统调用、中断、并发）。
- **分层总览**（书中图 1.3）：socket 层（协议无关）→ 协议层（domain/protosw 派发）→ 接口层（ifnet 驱动抽象）。自底向上讲解：数据链路 → 网络层（IP/ICMP/IGMP/单播与组播路由）→ socket 层 → 传输层（UDP/TCP/raw IP）。

## 全书结构脉络（mbuf、接口层、IP 层、UDP、TCP 的实现逐章）

- **第 1 章 导论**：BSD 版本史（Net/1→Net/2→Net/3）、socket API 与系统调用边界、一次 UDP daytime 请求在内核中的完整往返、**中断级别与网络层并发模型**（splnet/splimp 软件中断层），这是理解后文所有代码的钥匙。
- **第 2 章 mbuf**：内存缓冲——整个栈的"流通货币"。mbuf 结构（m_hdr + 108 字节内部数据 / 簇指针外部簇）、宏族 MGET/MCLGET/m_freem/m_copy/m_adj/m_devget、**m_pullup 的按需拉取契约**（`m_pullup(m, len)` 只保证调用方请求的 len 字节连续位于首 mbuf，各协议按需调用：ipintr 先拉 20B 基本头、再按实际 IP 头长 hlen（最大 60B）补拉；tcp_input 入口只拉 `sizeof(struct tcpiphdr)` = 40B（IP+TCP 基本头的叠加结构，并非"TCP 头 40B"），需要 TCP 选项时才补拉。失败返回 NULL，由各调用方计自己的协议统计如 `tcps_rcvshort++`；MPFail 计数是 FreeBSD 后世才加进失败路径的统计，4.4BSD 无）、簇引用计数、以及与 SVR4 STREAMS 等替代方案的对比。
- **第 3–5 章 接口层**：`ifnet`（每个网络接口一个：if_name/if_unit/if_output/if_ioctl/if_start 函数指针 + ifqueue 输入队列）、`ifaddr`/`sockaddr` 泛化、"通用结构开头 + 私有结构扩展"的 C 式继承（arpcom = ifnet + 以太网私有字段）。以太网驱动（le_softc/LANCE 芯片）走读：leread 输入中断 → ether_input 按类型分派；SLIP 与环回接口作对照，展示同一 ifnet 框架如何容纳完全不同的链路。
- **第 6–7 章 编址与协议注册**：in_ifaddr、sockaddr_in、SIOCSIFADDR 等 ioctl 地址配置路径；`domain`/`protosw` 结构——协议切换表是整个分派机制的枢纽（pr_input/pr_output/pr_usrreq/pr_ctlinput/pr_fasttimo/pr_slowtimo），pffindproto 按 (family, protocol) 查表，pfslowtimo/pffasttimo 驱动各协议定时器。
- **第 8–10 章 IP 核心**：ipintr 输入（校验和 in_cksum、选项、分片判断、按 protosw 交付）、**ip_forward 转发**（重定向生成、TTL 递减、向链路层广播的抑制）、ip_output 输出（路由查找 ip_rtalloc、分片 ip_output 内联、源路由/记录路由等选项 ip_dooptions、ip_insertoptions）；第 10 章专讲分片/重组：ipq 重组队列、ipasfrag、ip_reass 按序插入与 hole 管理、ip_slowtimo 超时老化。
- **第 11–14 章 控制与组播**：ICMP 输入分派与 icmp_error 生成；IP 组播（ether_multi/in_multi/ip_moptions、ip_setmoptions）；IGMP 成员报告；组播路由（vif 虚接口、mrouted 守护进程、ip_mforward 逆向路径转发）。
- **第 15–17 章 socket 层**：`socket`/`sockbuf` 结构、socket/bind/listen/accept/connect/close 系统调用全解、tsleep/wakeup 睡眠唤醒；**sosend/soreceive**——发送端锁 sb_lock、Nagle 相关的"最后一次小写单独触发"逻辑；select 的 selinfo 机制（epoll 的精神祖先）。
- **第 18–20 章 路由**：**radix 基数树路由表**（radix_node/radix_node_head/rn_match 逐位比较、掩码链、重复键处理）、rtentry/rt_metrics、rtalloc/rtrequest/rtredirect（ICMP 重定向改路由）、**路由套接字**（AF_ROUTE，rtnetlink 的原型）与 sysctl 转储路由表。
- **第 21 章 ARP**：llinfo_arp 与路由表的巧妙融合——每个 ARP 表项就是一条克隆的路由（rt_cloned），arpresolve 挂起待解析报文，arpintr/arpwhohas 请求-应答，20 分钟超时 + 不完整表项 1 秒重试。
- **第 22–23 章 inpcb 与 UDP**：协议控制块 `inpcb`（本地/远端四元组 + 对应 socket 指针）、双哈希查找（本地端口表 + 四元组连接表）in_pcblookup、in_pcbbind 端口分配（匿名端口从 1024 向上）、**connect 的实际序列**（PRU_CONNECT → in_pcbconnect（图 22.25–22.28）：校验参数并特判 0.0.0.0/255.255.255.255 → 本地地址未指定则由路由/出口接口选定（存 ifaddr）→ in_pcblookup 查四元组唯一性（命中返回 EADDRINUSE）→ 隐式绑定（lport 为 0 则 in_pcbbind 选临时端口、laddr 仍为通配则取 ifaddr）→ 最后才置 inp_faddr/inp_fport，无错则 soisconnected；先验证后赋值、失败即返回错误，不存在"先插四元组表、失败回滚"，Net/3 亦无 in_pcbladdr/in_pcbrehash〔已核·pp.756–762、p.809：原文为 "in_pcblookup verifies that the socket pair is unique" / "The final step of this function sets the foreign IP address and the foreign port number in the PCB" / "Otherwise in_pcbconnect does all the work. If no errors are encountered, soisconnected marks the socket structure as being connected"〕）。UDP 极薄：udp_output 直接组 udpiphdr 伪头、udp_input 端口分派、未匹配端口回 ICMP port unreachable。
- **第 24–30 章 TCP（全书重心，约 250 页）**：
  - **第 24 章**：tcpcb 控制块全景（snd_una/snd_nxt/snd_wnd/snd_cwnd、t_rtt/t_srtt/t_rttvar、状态标志）、TCP 状态机在代码中的实现（switch(tp->t_state)）。
  - **第 25 章 定时器**：**每连接 4+1 定时器数组 t_timer[]**——慢速 4 项（重传、persist、keepalive、2MSL；FIN_WAIT_2 空闲超时与 TIME_WAIT 的 2MSL 是同一定时器 TCPT_2MSL 的两种用途）由全局 500ms tick（tcp_slowtimo）轮询驱动，+1 项延迟确认（TCPT_DELACK）由 200ms 的 tcp_fasttimo 驱动（对比现代每连接高精度定时器）；Karels/Jacobson RTT 估计 `srtt = 7/8·srtt + 1/8·rtt`，`rto = srtt + 4·rttvar`，指数退避 t_rxtshift 上限 12 次。
  - **第 26 章 tcp_output**：是否发送的判定链（能发即发、Nagle 算法——`idle` 是布尔量（snd_max == snd_una，即无在途未确认数据），延迟条件为"有未确认数据（非 idle）+ 待发数据 < MSS + 非强制发送"，idle 恰是允许立即发小段的条件、无 MSL 比较（与 t_idle 时长比较的是 keepalive/FIN_WAIT_2 定时器逻辑，属定时器侧，与 Nagle 无关）、窗口/拥塞窗口 min(win=snd_cwnd,snd_wnd)、persist 探测 1 字节）；**慢启动/AIMD 代码级逻辑**：snd_cwnd 初始 1×MSS（MSS 确定后置为 1 段；完成三次握手的那次 ACK 也会走慢启动路径 cwnd += MSS，故首个数据窗口实际可连发 2 段），收到 ACK 时 `snd_cwnd += MSS`（慢启动指数增长），cwnd ≥ ssthresh 后每 RTT `cwnd += MSS·MSS/cwnd`（线性；每 ACK 实际增量为 `t_maxseg·t_maxseg/snd_cwnd`，其上再叠加常数项 MSS/8（书注引 Floyd 1994 指出该常数项错误但仍在 Net/3/4.4BSD 源码中），并受发送窗口上限封顶——此 ACK 侧增窗代码在 tcp_input 图 29.7 而非 tcp_output〔已核·p.1006：原文为 "it is increased by 1 divided by the congestion window, plus a constant fraction of a segment. The term incr * incr / cw is t_maxseg * t_maxseg / snd_cwnd … The constant fraction is the segment size divided by 8"〕）；超时则 `ssthresh = win/2, cwnd = 1 MSS` 重新慢启动。窗口缩放、时间戳、MSS 协商选项的构造。
  - **第 27 章 辅助函数**：tcp_reass 乱序重组（按序插入链表、FIN 合并）、tcp_mss 选项推导、tcp_drop/tcp_close。
  - **第 28–29 章 tcp_input（1100 行，全书最长函数）**：头部校验 → **header prediction 头部预测快路径**（下一序号 + 纯 ACK 或顺序数据，~90% 命中，跳过慢路径——Linux fast path 的思想源头）→ 慢路径完整状态机；PAWS 时间戳防回绕；裁剪窗口外数据；RST/乱序重复 ACK；**第 29 章 ACK 处理**：3 个重复 ACK 触发**快重传 + 快恢复**（ssthresh = cwnd/2, cwnd = ssthresh + 3·MSS，期间每收一个 dup ACK cwnd += MSS 允许窗口探测——正是 TCP Reno 行为的逐行出处）；紧急数据 tcp_pulloutofband；FIN 处理；Van Jacobson 头部压缩（SLIP 专用）。
  - **第 30 章 tcp_usrreq**：PRU_CONNECT 等用户请求的分派大 switch、tcp_usrclosed 按状态决定谁先关。
- **第 31–32 章 BPF 与 Raw IP**：BPF 包过滤器（bpf_d/bpf_if，tap 进驱动收发路径）、原始 IP 套接字（ping/traceroute 的内核基础）。
- **并发服务器 fork 模型**：listen 后 accept 返回已连接 socket，fork 子进程继承连接描述符、父进程继续 accept——全书示例服务器（如第 1 章 daytime 与各章 echo 例程）均基于此；内核侧对应 sonewconn 把已完成连接挂入 so_q 的两条队列。

## 代码阅读方法论（如何顺着数据结构读内核代码）

1. **先结构后函数**：每章的图（如 inpcb 与 socket、tcpcb 的三层嵌套：socket → inpcb → tcpcb）是地图；先弄清"谁拥有谁、谁指向谁"，再看函数如何遍历这些关系。
2. **沿一条数据的旅程走**：以一个 UDP daytime 请求为主线（第 1 章即如此示范）：write → sosend → udp_output → ip_output → if_start → 中断 → leread → ether_input → ipintr → udp_input → soreceive，一条线串起 2/3 的书。
3. **抓分派枢纽**：protosw 的函数指针表和 domain 表是"内核的多态"，看懂 pr_input/pr_usrreq 的注册与调用，就掌握了模块解耦的方式。
4. **注意并发边界**：splnet/splimp 抬中断优先级保护共享队列、tsleep/wakeup 的睡眠条件——每段代码先问"此刻谁还可能碰这个结构"。
5. **对照状态机读协议**：TCP 各状态在 tcp_input 的 switch 分支与 RFC 793 状态图一一对应，拿着 RFC 读代码、拿着代码读 RFC。
6. **利用书的交叉引用与习题**：每章习题引导修改代码（如加计数器、改算法），"Implementation Refinements" 一节提示性能与正确性改进点，是动手实验的入口。

## 现代意义（Linux 栈的差异、sk_buff vs mbuf、epoll 时代的变化）

- **mbuf vs sk_buff**：mbuf 是小固定块（128B：MSIZE=128，其中内部数据区 108B）+ 链表 + 外部簇，复制/拼接靠 m_copy；Linux **sk_buff** 把元数据做成独立大结构体，data 指针可双向 push/pull，避免 m_pullup 式物理搬移，共享靠引用计数（skb_clone/page frag）。FreeBSD 自己后来也转向 mbuf+簇为主的 jumbo 方案。思想上两者同源：不透明缓冲 + 元数据 + 链。
- **定时器**：Net/3 的 500ms 粗粒度全局轮询已被每连接、纳秒级定时轮/红黑树取代（Linux TCP 内建 RTO/persist/keepalive/delack 定时器，恰是对 t_timer[] 数组设计的语义继承）。
- **拥塞控制**：书中代码即 TCP Reno；此后 NewReno、SACK/FACK、CUBIC、BBR 逐代演进，但 ssthresh/cwnd/snd_una 这些变量与 slow start/AIMD 骨架仍原样存活在今天的 `tcp_congestion.c` 里。
- **头部预测**：tcp_input 的 header prediction 直接启发了 Linux 的 fast path/slow path 双路径与 prequeue 设计。
- **锁模型**：Net/3 靠"单处理器 + 抬中断优先级"实现伪并发安全；现代栈是每 CPU 统计 + 细粒度锁/RCU（路由表从 radix 树演进为 Linux 的 FIB/LC-trie 与 RCU 保护，路由套接字 AF_ROUTE → netlink）。
- **I/O 模型**：书中的 select/selinfo → poll → **epoll/kqueue**，fork-per-connection → 线程池/event-driven（nginx/Node/Go runtime）；但 accept 队列（so_q → accept queue）、SO_REUSEADDR、listen backlog 的语义仍可在第 15–16 章找到最清晰的定义。
- **仍值得读的理由**：它是唯一一本把一个完整生产级协议栈逐行讲透的书；读了它再看 `net/ipv4/tcp_input.c` 几乎是"换了变量名的老朋友"。

## 与其他书目的关联

- **协议面（04-tcpip-vol1）**：卷 1 给出同一批机制（RTO、Nagle、persist、快重传）的协议行为侧，本卷是 4.4BSD 源码实现侧；互查读法：拿着卷 1 的状态机读 tcp_input/tcp_output。
- **API 面（07-unp-vol1）**：UNP 卷1 展开 socket/bind/listen/accept/connect 的用户态语义，本卷第 15–17 章是同一批系统调用的内核侧（so_q0/so_q、sonewconn、sosend/soreceive），两面合读才完整。
- **现代对照（11-linux-hp-server）**：本卷"现代意义"一节的每条差异线都在 Linux 栈里有落点——mbuf vs sk_buff、select vs epoll、radix vs FIB/LC-trie、AF_ROUTE vs netlink。

## 推荐精读章节

1. **第 1 章**（全局鸟瞰 + 中断/并发模型，不可跳过）
2. **第 2 章 mbuf**（所有后续代码的字面基础）
3. **第 15–16 章 socket 层与 sosend/soreceive**（用户态与内核的分界）
4. **第 18–19 章 radix 路由树**（理解前缀匹配的标准解法）
5. **第 22 章 inpcb**（一切传输层协议的骨架）
6. **第 25–26、28–29 章 TCP 定时器/输出/输入**（全书精华：RTO 计算、Nagle、慢启动/AIMD、快重传快恢复的逐行出处）——若时间只够读一章，选 26+29。
7. 次优先：第 8–10 章（IP 转发与分片）、第 21 章（ARP 与路由表的融合设计，工程上极优雅）。
