# TCP/IP Illustrated, Volume 1: The Protocols（第2版）

- **书名**：TCP/IP Illustrated, Volume 1: The Protocols（2nd Edition）
- **作者**：W. Richard Stevens（第 1 版作者）、Kevin R. Fall（第 2 版修订者，同时也是 TCP 名义作者）
- **出版**：Addison-Wesley，2011 年末 / 2012 年初（第 2 版）；第 1 版 1994 年
- **定位**：以"协议逐字段 + 抓包逐报文"的方式讲解 TCP/IP 协议族的核心经典。第 2 版相对第 1 版的最大变化：全面纳入 IPv6、更新至 2011 年的 RFC（如 ICMPv6/ND、SACK、CUBIC、TLS 1.2、DNSSEC），并将原第 2 版卷中部分内容（如 DHCP、NAT、安全协议概述）并入。
- **全书结构**：1059 页，18 章 + 缩略语表 + 索引。每章固定包含 "Attacks Involving ..." 安全小节与 Summary，是第 2 版的标志性编排。
- **配套**：阅读时建议同时开 Wireshark/tcpdump；书中所有图例均可用书末索引的示例网络复现。
- **难度与读者**：网络工程师、内核/协议栈开发者、SRE 排错必读；需要基本的操作系统与进制基础。

## 全书结构脉络

全书按"自下而上 + 由外及内"组织，可分为六大块：

1. **基础与架构**（第 1–2 章）：Internet 架构原则（分组交换、端到端论证、命运共享）、分层与多路复用/解复用、端口号与 RFC 标准化进程；IPv4/IPv6 地址结构（分类地址→子网→VLSM→CIDR/聚合、特殊用途地址、组播/任播、地址分配与 multihoming）。
2. **链路层与本地网络**（第 3–4 章）：以太网/802.3 帧格式、802.1p/q VLAN、802.1AX 链路聚合、双工/自协商、网桥与 STP、802.11 Wi-Fi、PPP/PPPoE、环回、MTU 与路径 MTU、隧道基础；ARP 帧格式、缓存、代理 ARP、免费 ARP 与地址冲突检测（ACD）。
3. **网络层核心**（第 5–9 章）：IP 首部逐字段、校验和、DS/ECN、IPv6 扩展首部、IP 转发与转发表、Mobile IP、主机模型与地址选择；DHCP/BOOTP 与 SLAAC 自动配置；防火墙与 NAT（含 STUN/TURN/ICE 打洞）；ICMPv4/ICMPv6（含 IPv6 ND 邻居发现）；广播与本地组播（IGMP/MLD）。
4. **传输层与名字系统**（第 10–11 章）：UDP 首部/校验和、IP 分片与重组、路径 MTU 发现、UDP 服务器设计；DNS 命名空间、区域、缓存、报文格式、资源记录类型、动态更新与区传送、mDNS/LLMNR。
5. **TCP 深水区**（第 12–17 章，全书精华）：TCP 预备（ARQ、滑动窗口、服务模型、首部）；连接管理（三次握手、状态机、选项、半开连接）；超时重传（Jacobson RTO、SACK、虚假超时检测 Eifel/F-RTO/DSACK）；数据流与窗口管理（延迟 ACK、Nagle、零窗口与 persist 定时器、SWS、自动调优）；拥塞控制（慢启动/AIMD/快速重传恢复、NewReno/SACK/FACK、HSTCP/BIC/CUBIC、Vegas/延迟基础算法、bufferbloat、AQM/ECN）；keepalive。
6. **安全概述**（第 18 章）：密码学基础、证书/PKI、802.1X/EAP、IPsec（IKEv2/AH/ESP）、TLS/DTLS、DNSSEC、DKIM。

## 核心知识提炼

### 1. 链路层：以太网、802 与 MTU

- **以太网帧（Ethernet II / DIX）**：前导码 7 字节 + SFD 1 字节（不计入帧长）；目的 MAC 6 + 源 MAC 6 + 类型/长度 2 + 载荷 + FCS 4。类型字段 ≥1536（0x0600）判为 EtherType（0x0800=IPv4、0x0806=ARP、0x86DD=IPv6）；≤1500 则为 IEEE 802.3 长度 + 后接 LLC/SNAP。802.3 与 DIX 帧可共存于同一网络。
- **最小帧长 64 字节**（含 FCS），不足需填充；Ethernet CRC-32 校验范围从目的地址到载荷末尾。经典数字：10/100M 以太网时隙 512 比特时间，冲突域内 64 字节最小帧与网络直径由此推导。
- **802.1p/q**：4 字节 tag 插在源地址后，含 2 字节 TPID（0x8100）+ TCI（3 位优先级 + 1 位 DEI + 12 位 VLAN ID）；最大帧因此达 1522。**802.1AX（原 802.3ad）链路聚合**：多链路捆绑为单逻辑链路，按哈希分流，要求同速率全双工。
- **双工不匹配**是经典故障：一侧自协商为半双工时会出现晚期冲突与性能骤降——排错时先查协商结果。802.3X 流控（pause 帧）仅在全双工有效，与 TCP 拥塞控制相互作用需谨慎。
- **网桥/交换机**：学习源 MAC、按目的 MAC 转发、未知帧泛洪；**STP（802.1D）**通过桥协议单元（BPDU）选举根桥、阻塞冗余路径消除环路；RSTP 加速收敛。
- **MTU**：以太网 1500（802.3）；802.11 可达 2304（加密前）；环回通常 16384。**路径 MTU（PMTU）** = 路径上最小链路 MTU。IP 分片低效（任一片丢失则整个数据报作废），故 IPv6 禁止中间路由分片、依赖 PMTUD。隧道封装会缩小有效 MTU（GRE 减 24，IPsec 视模式而定），是"大包卡小包通"故障的根源。

### 2. ARP：地址解析协议

- 功能：IPv4 地址 → 链路层地址（IPv6 对应 ND 的 NS/NA）。仅用于**直接交付**：目的 IP 在本网段（按子网掩码判断）时才 ARP 目的 IP，否则 ARP 默认网关。
- **工作流程**：请求帧以广播（ff:ff:ff:ff:ff:ff）发出，op=1（请求）/2（应答）；请求里含发送方 IP/MAC 与目标 IP（目标 MAC 置 0）；目标主机单播回应。请求方与被请求方都会把对方映射写入缓存。
- **帧格式字段**：硬件类型（1=以太网）、协议类型（0x0800）、硬件地址长度、协议地址长度、op、SHA/SPA/THA/TPA——设计成可变长以支持非以太网。
- **缓存（ARP cache）**：条目带生存期（完整条目典型 20 分钟，未完成条目 3 分钟）；多数实现每次使用条目时重启 20 分钟计时（RFC 1122 要求即使条目仍在使用也应超时，但许多实现不这样做）。〔已核·p.169/174：原文为"a timeout of 20 minutes for a completed entry and 3 minutes for an incomplete entry … normally restart the 20-minute timeout for an entry each time the entry is used"；"每 20s 保留"与原书不符，已按原文更正；"BSD 缓存满时缩短"原书无此表述，现代 Linux/Windows 取值原书亦未涉及，系外部知识〕未完成的请求排队（每主机一个待处理包，后续丢弃），请求以 1s 间隔重试（Linux 3 次）。
- **对不存在主机 ARP**：重试若干次后失败，可能触发 ICMP 主机不可达（旧 BSD 行为；现在一般静默丢弃并报 host down）。
- **代理 ARP**：路由器代替其他网段主机应答 ARP（用于不支持子网的旧主机），隐藏了子网化痕迹，与重定向（ICMP Redirect）配合把走错路的主机纠正回来。
- **免费 ARP（gratuitous ARP）**：主机 ARP 自己的 IP——用于检测 IP 冲突、更新他人缓存（failover 切换 MAC）。ACD（地址冲突检测，RFC 5227）以 ARP Probe/Announce 形式标准化。
- **攻击面**：ARP 无认证 → ARP 欺骗/中毒可劫持流量（中间人）；防御靠动态 ARP 检测（DAI）等交换机特性。

### 3. IP：首部、分片、路由、子网与 CIDR

**IPv4 首部（20 字节固定 + 最多 40 字节选项）逐字段**：
- 版本(4) + IHL(4)：IHL 以 4 字节为单位，最小 5。
- 总长度(16)：含首部，最大 65535。
- 标识(16)、标志(3：保留/DF/MF)、片偏移(13，以 8 字节为单位)——分片三件套。
- TTL(8)：每跳减 1，减到 0 丢弃并回 ICMP Time Exceeded（traceroute 的原理）。
- 协议(8)：1=ICMP、6=TCP、17=UDP、89=OSPF……
- 首部校验和(16)：**仅校验首部**，逐 16 位反码求和；每跳都要重算（TTL 变了）。
- 源地址、目的地址(各 32)。选项（记录路由、时间戳、源路由 Loose/Strict）基本已废弃/被防火墙拦。

**IPv6 首部固定 40 字节**：版本、流量类别(8)、流标签(20)、载荷长度(16，不含首部)、下一首部(8)、跳数限制(8)、源/目的地址(各 128)。扩展首部链（Hop-by-Hop、Routing、Fragment、DstOpt、AH/ESP）按"下一首部"串联；**分片仅由源节点执行**（Fragment 头含 ID、Offset、M 位）。

**分片与重组**：DF=1 禁分片（PMTUD 依赖）；MF=1 表示后面还有片；除最后一片外每片必为 8 字节倍数。重组按 (源 IP，目的 IP，标识，协议) 四元组识别同一数据报，在**最终目的主机**完成；**重组定时器默认 30s（RFC 1122 建议 60–120s，Linux 30s）**，超时丢弃所有已到分片。可用 `netstat -s`/`ip -s` 观察分片丢弃计数——分片丢一即全丢，是 UDP 大包性能差的根源。

**IP 转发机制**：主机/路由器查**转发表**（目的网络/前缀长度 → 下一跳/接口），采用**最长前缀匹配（LPM）**。转发动作：确定下一跳 → 直接交付则 ARP/ND 解析 → 减 TTL → 重算校验和 → 发出。路由决策是逐跳、每台路由器独立的。弱主机模型（接受任意接口上到本机任意地址的包）vs 强主机模型影响多宿主安全。

**子网/CIDR**：分类地址（A/B/C 类按首比特）早已被打破——子网划分从主机位借位（子网掩码，必须连续），VLSM 允许同网内不同掩码；CIDR 彻底消除类概念，地址 = 前缀 + 前缀长度（a.b.c.d/n），路由聚合把连续前缀合并以收缩全局路由表。特殊地址：127/8 环回、10/8、172.16/12、192.168/16 私有、169.254/16 链路本地、255.255.255.255 受限广播、主机位全 1 为定向子网广播。IPv6：::1、fe80::/10 链路本地、fc00::/7 ULA、2000::/3 全球单播。

### 4. ICMP

- 封装在 IP 内（协议 1；ICMPv6 为 58）。ICMPv6 还承载 ND、MLD——职责远大于 ICMPv4。
- **关键类型码（v4）**：0/8 Echo 应答/请求（ping）；3 目的不可达（code：0=网络、1=主机、2=协议、3=端口、4=需要分片且 DF 置位——**PMTUD 的核心**、5=源路由失败、13=管理性过滤、14=主机优先级违例）；5 重定向（更优首跳）；11 超时（0=TTL 耗尽，traceroute；1=重组超时）；12 参数问题。
- **ICMPv6**：1 不可达、2 Packet Too Big（取代 v4 的 code 4，PMTUD 必备）、3 超时、4 参数问题；128/129 Echo；133/134 路由器请求/通告、135/136 邻居请求/通告（NDP，替代 ARP+重定向+路由器发现）、137 重定向；130–132/143 MLD。
- 处理规则：ICMP 差错报文不引发另一个 ICMP 差错；对广播/组播、非首片、源地址非单播的包不回差错。防火墙常过度封 ICMP 导致 PMTUD 黑洞（表现为小包通、大包卡死）。

### 5. DHCP 与 BOOTP

- BOOTP：静态映射（MAC→IP，需手工配置），UDP 67/68。DHCP：动态地址池 + **租约**。
- 报文格式沿用 BOOTP（op、htype、hlen、hops、xid、secs、flags、ciaddr/yiaddr/siaddr/giaddr、chaddr、sname、file）+ **魔法 cookie 99.130.83.99** 后跟 TLV 选项（53 报文类型、1 子网掩码、3 路由器、6 DNS、51 租期、54 服务器标识等）。
- **DORA 四步**：Discover（广播，flags 置 broadcast 位以便无 IP 时收到）→ Offer → Request（广播，含服务器标识以示选择）→ ACK。续租：T1=0.5 租期时向原服务器单播 Request，T2=0.875 广播。Release/Decline/Inform 补全语义。客户机记录的是**租约而非配置**，重启时发 Request（INIT-REBOOT）。
- **DHCP 中继**：路由器监听 67 端口，填 giaddr 后单播给服务器——服务器据此选池并回给中继。DHCPv6 用 546/547，四步为 Solicit/Advertise/Request/Reply，支持 Rapid Commit 两步。
- DHCP Snooping：交换机只信任指定端口的 Offer/ACK，防私设 DHCP 服务器。
- IPv6 侧另有 SLAAC：主机用前缀通告（RA）+ EUI-64/随机接口标识自配地址，配合 RDNSS/DHCPv6 无状态选项获取 DNS。

### 6. UDP 与 IP 分片交互

- 首部仅 8 字节：源端口、目的端口、长度（含首部）、校验和。校验和覆盖伪首部（源/目的 IP、协议、UDP 长度）——UDP 校验和 IPv4 可选（历史上可关闭）、IPv6 必填；全 0 表示"未算"，结果为 0 时发送 0xFFFF。
- UDP-Lite：只校验部分载荷，适合可容忍误码的语音/视频。
- **最大数据报**：受 IP 总长 65535 与套接字缓冲限制；recv 可能截断。无连接、无拥塞控制——发送速率失控会加剧网络拥塞（QUIC 之前的时代教训）。
- UDP 服务器设计要点：绑定端口与可选本地地址（限制服务接口）、connected UDP 套接字限定对端、SO_REUSEPORT 多实例、IPv4/IPv6 双栈（V6ONLY 标志）。

### 7. DNS

- **报文格式**（UDP 53，超 512 字节用 TCP 或 EDNS0）：首部 12 字节 = 标识(ID)(16) | flags(16) | QDCOUNT | ANCOUNT | NSCOUNT | ARCOUNT。flags 位：QR（查询/响应）、Opcode（0=标准查询、4=NOTIFY、5=UPDATE）、AA（权威答案）、TC（截断，触发 TCP 重查）、RD（期望递归）、RA（服务器支持递归）、AD/CD（DNSSEC）、RCODE（0=NOERROR、2=SERVFAIL、3=NXDOMAIN）。
- 段落：Question（QNAME/QTYPE/QCLASS）+ Answer/Authority/Additional 三段资源记录。**RR 格式**：NAME（可压缩指针 0xC0 高两位）| TYPE | CLASS | TTL | RDLENGTH | RDATA。常用 TYPE：A(1)、NS(2)、CNAME(5)、SOA(6)、PTR(12)、MX(15)、TXT(16)、AAAA(28)、SRV(33)、OPT(41=EDNS0 伪 RR，在 Additional 段宣告客户端可收 UDP 缓冲上限)。
- **解析流程**：stub resolver → 递归服务器（RD=1）迭代查询根→TLD→权威；**缓存以 TTL 为准**（浏览器→OS→本地服务器多级缓存是排错时必须逐层清的）。negative caching 依据 SOA minimum。**响应源伪造防护靠随机化事务 ID + 端口**（Kaminsky 攻击后强化，DNSSEC 是根本解）。
- 区管理：AXFR/IXFR 区传送（TCP）、NOTIFY 触发、动态更新（RFC 2136）。拆分 DNS（split-horizon）、轮询负载分流。mDNS/LLMNR 用于免配置局域网名解析（.local）。
- 排错：`dig +trace +nodnssec` 手工复现迭代路径；`nslookup`/`host` 快查；TC=1 或截断即查 TCP 路径；SERVFAIL 常见原因之一是 DNSSEC 验证失败。

### 8. TCP 预备：服务模型与首部

- TCP 提供面向连接、可靠、按序字节流、全双工、带流控与拥塞控制的服务；收发均为"流"，不保留报文边界（应用层需自行分帧）。
- **首部 20 字节 + 选项（最多 40）**：源端口(16)、目的端口(16)、**序号 SEQ(32)**（数据首字节在字节流中的编号）、**确认号 ACK(32)**（期望收到的下一字节，隐含确认此前全部）、数据偏移(4)、保留、**flags(8：CWR/ECE/URG/ACK/PSH/RST/SYN/FIN)**〔已核·p.589：原文为"Currently eight bit fields are defined for the TCP header"；NS 系 RFC 3540（实验性）定义保留位最低位而成，原书仅以脚注提及、不计入标志位数，故按原书更正为 8〕、**窗口(16)**（接收通告，最大 65535，乘 WSCALE 后可至 1GB）、校验和（伪首部，必填）、紧急指针、选项。
- 关键选项：**MSS**（SYN 中声明，默认 = 出接口 MTU−40（IPv4）/−60（IPv6））、**SACK-Permitted + SACK**、**WSCALE**（仅在 SYN 中协商，移位 0–14）、**时间戳**（RTTM 测量 + PAWS 防旧序号回绕）、UTO、TCP-AO 认证。

### 9. TCP 连接管理（状态机）

- **三次握手**：CLOSED → 客户端 SYN（消耗一个序号）→ SYN_SENT；服务器 LISTEN → SYN+ACK → SYN_RCVD；客户端 ACK → ESTABLISHED（服务器收到 ACK 后进入）。SYN 不带数据但占序号；ACK 不占。
- **终止（四次挥手）**：FIN → FIN_WAIT_1；对端 ACK → FIN_WAIT_2；对端 FIN → ACK → **TIME_WAIT（2MSL，各实现 MSL 常取 30s 或 2 分钟）** → CLOSED。被动关闭方 LAST_ACK 等最后一个 ACK。**半关闭**：一端 FIN 后仍可收（shutdown 写半部）。
- **TIME_WAIT 的两个理由**：① 让旧连接的重复报文段在网络中自然消亡，避免污染新 incarnation；② 可靠地重发最终 ACK（若对方 LAST_ACK 的 FIN 重传，本端还能再 ACK）。服务器高并发出现海量 TIME_WAIT 属正常；大量 SYN_RCVD 才是半连接攻击征兆。**Quiet time**：崩溃重启后 2MSL 内不用同一四元组建连。
- **同时打开/关闭**：状态机有对应交叉路径（SYN_SENT 收到 SYN 等）。
- **ISN**：必须避免与旧连接序号重叠，经典为基于时钟计数器，现代要求可随机化（RFC 6528）防序号猜测注入。
- **RST 产生条件**：到达不存在端口的 SYN（回 RST+ACK）；异常中止（SO_LINGER l_onoff=1,linger=0）；接收到的段不在窗口/不匹配连接——半开连接（一方崩溃重启或网络分区恢复后）表现为"收到莫名数据，回 RST"。TIME-WAIT Assassination：旧重复数据在 TIME_WAIT 期间错误触发 RST 杀掉 2MSL 保护（TWA）。
- **SYN 洪泛与防御**：backlog/半连接队列耗尽 → SYN Cookie（把状态编码进 ISN，不占内存）、minshall 简化。
- 连接建立超时：典型 6 次重传（约 75s–2 分钟后 connect 返回超时；Linux tcp_syn_retries=6）。
- 服务器侧：listen backlog（全连接队列）、accept 从全队列取；限制本地地址/对端可做服务隔离。

### 10. TCP 超时与重传

- **经典方法（RFC 793）**：RTO = 平滑 RTT 的常数倍，性能差。
- **标准方法（Jacobson/Karels，RFC 6298）**：
  - SRTT ← (1−α)·SRTT + α·R'，α=1/8；
  - RTTVAR ← (1−β)·RTTVAR + β·|R'−SRTT|，β=1/4；
  - RTO = SRTT + 4·RTTVAR，下限 1s（实现可更低，如 200ms），首次测量时 SRTT←R'、RTTVAR←R'/2，RTO = SRTT + max(G, 4·RTTVAR) = 3R'（RFC 6298 §2.2；2R' 是 Jacobson 1988 原始论文口径）。
  - Karn 算法：重传的段不计入 RTT 样本（消歧）；重传后 RTO 指数退避（×2），上限常 64s（Linux tcp_retries2=15 ≈ 15–30 分钟）。
- **Linux 方法（具体见书）**：同时保留两个状态的加权移动平均（对应时钟滴答粒度），首样本特殊处理，RTO = SRTT + 4·RTTVAR + 20（tick 10ms 时代的痕迹），最小 200ms；`tcp_thin_linear_timeouts` 等细调。
- **RTTM**：时间戳选项让每个段都可测（否则一个 RTT 内只能采一个样本），并对重传消歧更稳。
- **快速重传**：收到 **3 个重复 ACK**（即同一 ACK 号连续 4 次）立即重传缺失段，不等 RTO。
- **SACK**：接收方在重复 ACK 的选项里列出已收到的非连续块（左/右边缘各 32 位，最多 3–4 块），发送方据此只重传真正缺失的段；配合 **Scoreboard** 状态机管理。**DSACK**：报告"重复收到"的块，用于检测乱序/虚假重传。
- **虚假超时（spurious timeout）检测**：Eifel（利用时间戳比较重传前后 ACK 的 TS），**F-RTO**（RTO 后先发新数据，看后续 ACK 是否为重传段的确认），Eifel Response/F-RTO 据此撤销不当的 cwnd 减半。**Repacketization**：重传时可合并多段（更接近 MSS）。
- 排错要点：重传率 = Retrans/Packets Out；持续高 RTO 且增长——看 RTTVAR 是否被乱序放大；区分超时重传（RTO 驱动，间隔指数退避）与快速重传（3 dup-ACK 驱动）。

### 11. TCP 数据流与窗口管理

- **交互式数据流**：小包成簇（每次击键立即发送），经典"每个方向 400ms 一簇"观察。
- **延迟确认（delayed ACK）**：等一小段时间（典型 ≤200ms，通常 40–50ms/一个 RTT 内的下一个段到达）再 ACK，以便捎带数据或累积确认。产生 delayed ACK 计数可用 `netstat -s` 查看。
- **Nagle 算法**：若有未确认的小段（<MSS）在途，则缓存后续小数据直到凑满 MSS 或收到 ACK——减少小包数量。**与延迟 ACK 的恶性交互**：写-写-读模式的请求/响应应用（如写头再写体）会被延迟最多 200ms〔已核·p.695：与原书一致——原文为"the delay must be less than 500ms. Many implementations use a maximum of 200ms"（200ms 系多数实现的典型上限而非协议上限；满尺寸段须每 2 段 1 ACK 见 p.699）〕——解法是合并写、或 **TCP_NODELAY 关闭 Nagle**（对延迟敏感的 RPC/游戏/SSH 需要关）。TCP_CORK 反向聚合。
- **滑动窗口**：接收方用窗口通告（rwnd）控制发送方在途未确认数据量；窗口可缩（收缩通告），不可收缩已通告的右边界（否则违法）。
- **零窗口与 persist 定时器**：rwnd=0 时发送方启动 persist 定时器周期发 **窗口探测（1 字节）**，坚持模式永不放弃（RFC 1122：首次探测在 1 个 RTO 后进行，后续按指数间隔退避；书中示例为 5s 间隔连发 3 次与 2s→4s→8s 秒级退避）〔已核·p.704/706/710：原文为"the first probe should happen after one RTO and subsequent problems should occur at exponentially spaced intervals"及"a normal TCP never gives up sending window probes"；原书无"5 分钟上限/分钟级间隔"表述，已删；Linux 具体参数（起探延迟/间隔上限）原书未涉及，系外部知识〕。接收窗口探测若仍为 0 继续等——死锁由 persist 避免于"探测丢包"场景。
- **糊涂窗口综合症（SWS）**：接收方避免通告小增量（等 rwnd ≥ min(MSS, 缓冲/2) 才通告非零窗口），发送方避免发送小段（Nagle 即发送侧对策）。
- **缓冲区自动调优**：现代系统按需增长接收缓冲（Linux tcp_rmem/tcp_wmem、tcp_moderate_rcvbuf），应用不必再设 SO_RCVBUF 40KB 时代的魔法数字。
- **紧急机制**：URG+紧急指针标记带外位置，但实现分裂（BSD vs 其他），现代应用应避免，改用带内转义。
- 窗口攻击：announce 大窗口 + 缩通告可制造 DoS。

### 12. TCP 拥塞控制

- 两个窗口取小者决定发送上限：`min(cwnd, rwnd) / MSS` 为在途段数上限。
- **慢启动**：cwnd 从 1（或 10，IW，RFC 5681 建议 IW=2–4，Linux 现行 IW10）MSS 起，每 RTT 指数增长（每收到一个 ACK cwnd+1MSS）；至 ssthresh 转拥塞避免。
- **拥塞避免（AIMD）**：每 RTT cwnd+1MSS（加法增大）；丢包（超时）时 ssthresh = cwnd/2，cwnd=1MSS 重回慢启动（乘法减小）。
- **快速重传**（3 dup-ACK 立即重传）+ **快速恢复**：Tahoe 无快速恢复（超时才恢复）；**Reno**：收到 3 dup-ACK → ssthresh=cwnd/2，cwnd=ssthresh+3MSS 进入快速恢复，新 ACK 结束恢复置 cwnd=ssthresh（AIMD 线性）。**NewReno**：一个窗口多包丢失时，partial ACK（确认部分而非全部在途数据）表明还有丢失，停留快速恢复继续重传，避免每个丢包一次 RTT。**SACK-based**：按 scoreboard 精确重传，恢复更快；**FACK**：用最高 SACK 边界更激进地控制在途量；Rate Halving 平滑减半。
- **Limited Transmit**：1–2 个 dup-ACK 后即可发新段，提高快速重传触发概率。
- **标准 TCP 的带宽上限**：吞吐 ≈ MSS×8/(RTT×√p)，C=1.22×MSS/(RTT·√p)——高带宽×长 RTT×10⁻⁸ 丢包率下 Reno 不够用 → **HSTCP**、**BIC/CUBIC**（Linux 默认 CUBIC：以三次函数在减半后凹增凸增，窗增长只取决于距上次丢包的时间而非 RTT，公平性更好）、Compound TCP（Windows：同时维护 loss-based 与 delay-based 窗取和）。
- **延迟基础**：Vegas（比较期望与实际吞吐差 α/β 阈值提前减速）、FAST（ Vegas 改进）、Westwood（用带宽估计设 ssthresh，无线误丢友好）。Vegas 被 Reno 流量"挤出"是经典公平性故事。
- **Bufferbloat**：过大的 FIFO 缓冲推高排队时延而不减吞吐，伤害交互流量；对策 AQM（RED/CoDel/FQ-CoDel）与 **ECN**（路由器在拥塞时置 CE，接收端回 ECE，发送端 CWR 减窗——一次不丢包的拥塞信号）。

### 13. TCP Keepalive

- 默认关闭；开启后（SO_KEEPALIVE）空闲 **2 小时**（tcp_keepalive_time）后发探测包，每 **75s**（tcp_keepalive_intvl）一次，**9 次**（tcp_keepalive_probes）无响应则断连。探测是不含数据的 ACK，对端必须响应。
- 语义是"检测对端主机是否还活着"（崩溃/断电/中间网络长期分区），**不能检测对端应用死锁**（应用挂起但内核活着仍会 ACK）。应用层心跳（心跳消息）才能覆盖后者。
- 中间设备（NAT/防火墙）的空闲连接回收会静默杀连接——客户端 keepalive 可部分缓解；幂等重连是工程正解。

### 14. 危险与攻击面汇总（各章 Attacks 小节浓缩）

- 架构层：IP 欺骗（无源认证）、放大反射（广播/组播请求伪造源）。
- ARP 欺骗、免费 ARP 抢占、DHCP 耗尽与私设（Rogue DHCP）、ICMP 重定向劫持、PMTUD 黑洞 DoS、IGMP 洪泛。
- TCP：SYN 洪泛（半连接队列耗尽；防御 SYN Cookie）；RST/序号猜测注入（ISN 随机化、窗口收缩攻击）；粘滞流量劫持（预测 ACK）；keepalive 探测可被用于空闲扫描。
- DNS：缓存投毒（Kaminsky）、随机化 ID/端口、0x20 编码、DNSSEC 根本解。
- 防火墙/NAT：打洞（STUN/TURN/ICE）本身也是隧道逃逸面；IPsec 旁路。

## 抓包与排错要点（tcpdump）

书中所有章节以 `tcpdump` 输出为例，核心用法值得背下：

```bash
tcpdump -i eth0 -n -vvv -s 0 -w file.pcap    # -n 禁解析、-s 0 全包、-w 存盘
tcpdump -r file.pcap -A                        # 回放，ASCII 看载荷
tcpdump host 10.0.0.1 and port 53              # 主机+端口组合
tcpdump 'tcp[tcpflags] & (tcp-syn|tcp-fin) != 0'      # 只看 SYN/FIN
tcpdump 'tcp[13] & 0x12 == 0x12'                     # SYN+ACK
tcpdump 'icmp[icmptype] == 3'                        # 不可达
tcpdump 'ip[6:2] & 0x1fff != 0'                      # 分片报文（非首片）
```

**分层排错套路**：
1. **链路层**：ARP 是否正常（`tcpdump arp`）、双工/错误计数（`ip -s link`/ethtool -S）；同网段不通先看 ARP 有无应答。
2. **网络层**：traceroute 看 TTL 耗尽点定位断点；ping 通但大包不通 → 怀疑 PMTUD 黑洞（封了 ICMP type 3 code 4）——用 `ping -M do -s 1472` 二分测试。
3. **ICMP 语义**：host unreachable vs network unreachable vs admin prohibited（code 13）区分路由缺失与防火墙拦截。
4. **DNS**：`dig +trace`、`dig @server name +dnssec`；mDNS 用 `tcpdump port 5353`。
5. **TCP 三板斧**：握手是否完成（SYN 重试=服务器不可达或 backlog 满；SYN+ACK 重试=回程不通）；挥手卡在 FIN_WAIT_2/TIME_WAIT 的语义；RST 出现即查端口未监听/进程崩溃/防火墙拒绝。
6. **性能类**：重传/乱序（Wireshark tcptrace 图 + expert info）、零窗口与 ZWP 探测、delayed ACK 与 Nagle 交互（成对的 200ms 延迟）、SACK 块、cwnd 不可直接看但可由突发间隔推断；RTT 用时间戳选项推算（Wireshark 自动）。
7. **经典定位口诀**：小包通大包死 = PMTU；连接能建不能传数据 = 中间设备空闲回收或 MSS/窗口异常；单方向通 = 回程路由/非对称路由。

## 与其他书目的关联

- **实现视角**：TCP/IP 详解卷2《The Implementation》以 4.4BSD-Lite 源码落地本书的协议行为（TIME_WAIT、persist、输入/输出例程），协议与代码互查。
- **API 视角**：UNP 卷1《The Sockets Networking API》给出同一批 TCP 行为的套接字接口侧（TCP_NODELAY、SO_KEEPALIVE、listen backlog），两者互为印证。
- **专题延伸**：卷3《TCP for Transactions, HTTP, NNTP, and the UNIX Domain Protocols》深化事务式 TCP（T/TCP）与 HTTP/NNTP 等应用协议。
- **教材推导**：Tanenbaum《Computer Networks》与 Kurose《自顶向下》提供原理推导与习题，本书提供逐字段/逐报文实证，互为表里。
- **实战合成**：《Linux 高性能服务器编程》把本书的 TCP/拥塞控制知识合成为 epoll+线程池的服务器工程。

## 推荐精读章节

按投入产出比排序：

1. **第 13 章 TCP 连接管理**——状态机 + 选项 + TIME_WAIT 深度剖析，排错与面试最高频。
2. **第 14 章 TCP 超时与重传**——Jacobson 算法、SACK、虚假超时，理解一切"变慢"问题的钥匙。
3. **第 15 章 TCP 数据流与窗口管理**——Nagle/delayed ACK/SWS/persist，交互延迟问题的答案全在这。
4. **第 16 章 TCP 拥塞控制**——从 Tahoe 到 CUBIC 的演进脉络，性能调优必读。
5. **第 5 章 IP**——首部逐字段 + 转发模型，一切网络层问题的地基（IPv6 扩展首部一并读）。
6. **第 3–4 章 链路层与 ARP**——动手实验最易复现，建立"帧"直觉。
7. **第 11 章 DNS**——报文格式 + 解析流程，运维日常。
8. **第 6–7 章 DHCP 与 NAT/防火墙**——现代网络排错（获取不到地址、打洞失败）的背景知识。
9. **第 8 章 ICMP**——与 ping/traceroute/PMTUD 配套精读。
10. 第 1、2、12、17 章可通读浏览；第 9、18 章按需查阅（组播与安全各成专题）。
