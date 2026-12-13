# RFC 深度解析精选清单（SELECTION）

> 生成于策展+脚本校验；共 **258** 篇。
> 原规划 ~480 篇为估算高估：策展发现深度值得 2000+ 字的 RFC 自然边界约 250。各域不注水凑数（规则 15），以实际策展值为准。

| T 域 | 篇数 |
|---|---|
| 时代 | 15 |
| 通用 | 87 |
| T1 | 18 |
| T2 | 31 |
| T3 | 9 |
| T4 | 4 |
| T5 | 55 |
| T6 | 22 |
| T7 | 12 |
| T8 | 5 |

总深度解析目标：**258** 篇（PDF-only 7 篇不适用；完成进度由 analysis/ 文件数对账得出）

## 时代

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 1 | 1 Host Software. S. Crocker. April 1969. | 起点：RFC 体系与 "Request for Comments" 精神本身 | `rfc0001-host-software.md` |
| 1925 | 1925 The Twelve Networking Truths. R. Callon. 1 April 1996. | 十二网络真理：工程幽默外壳下的真实经验法则 | `rfc1925-twelve-truths.md` |
| 1000 | 1000 Request For Comments reference guide. J.K. Reynolds,... | 千篇里程碑：前 1000 篇 RFC 的总目与目录学 | `rfc1000-rfc-reference-guide.md` |
| 1100 | 1100 IAB official protocol standards. Defense Advanced Re... | STD 1 谱系早期版：官方标准清单制度的起点 | `rfc1100-iab-protocol-standards.md` |
| 1287 | 1287 Towards the Future Internet Architecture. D. Clark, ... | 1980s 末对互联网架构走向的前瞻讨论 | `rfc1287-future-internet-architecture.md` |
| 5000 | 5000 Internet Official Protocol Standards. RFC Editor. Ma... | 五千篇里程碑：STD 1 制度下的全量标准快照 | `rfc5000-official-protocol-standards-2008.md` |
| 8700 | 8700 Fifty Years of RFCs. H. Flanagan, Ed.. December 2019. | RFC 五十年（1969-2019）：制度史自述 | `rfc8700-fifty-years-of-rfcs.md` |
| 1149 | 1149 Standard for the transmission of IP datagrams on avi... | 愚人节经典：IP 数据报的信鸽传输 | `rfc1149-ip-over-avian-carriers.md` |
| 2549 | 2549 IP over Avian Carriers with Quality of Service. D. W... | 信鸽 IP 的 QoS 扩展：1249 传统的续篇 | `rfc2549-ip-over-avian-carriers-qos.md` |
| 6214 | 6214 Adaptation of RFC 1149 for IPv6. B. Carpenter, R. Hi... | 信鸽 IP 的 IPv6 适配：三连梗的完整性 | `rfc6214-ip-over-avian-carriers-ipv6.md` |
| 2324 | 2324 Hyper Text Coffee Pot Control Protocol . L. Masinter... | 超文本咖啡壶控制协议：超媒体控制的戏仿教材 | `rfc2324-htcpcp.md` |
| 2795 | 2795 The Infinite Monkey Protocol Suite . S. Christey. 1 ... | 无限猴子协议：组播与可靠性的荒诞演绎 | `rfc2795-infinite-monkey-protocol.md` |
| 3251 | 3251 Electricity over IP. B. Rajagopalan. 1 April 2002. | 电力 over IP：Everything-over-IP 的愚人节戏仿 | `rfc3251-electricity-over-ip.md` |
| 6921 | 6921 Design Considerations for Faster-Than-Light Communic... | 超光速通信的设计考量：延迟下界的物理幽默 | `rfc6921-ftl-communication.md` |
| 7511 | 7511 Scenic Routing for IPv6. M. Wilhelm. 1 April 2015. | 风景路由：把路径质量重新定义为观光价值 | `rfc7511-scenic-routing-ipv6.md` |

## 通用

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 760 | 760 DoD standard Internet Protocol. J. Postel. January 1980. | IP 谱系根（1980 版）：791 的直系前身，DoD 互联网协议定型现场 | `rfc0760-ip-1980.md` |
| 791 | 791 Internet Protocol. J. Postel. September 1981. | IPv4 正典：无连接数据报服务的根基文本 | `rfc0791-ip-v4.md` |
| 950 | 950 Internet Standard Subnetting Procedure. J.C. Mogul, J... | 子网划分：IP 地址结构的第一次重大修正 | `rfc0950-ip-subnetting.md` |
| 792 | 792 Internet Control Message Protocol. J. Postel. Septemb... | ICMP：差错的带内信令通道（ping/traceroute 之源） | `rfc0792-icmp.md` |
| 4443 | 4443 Internet Control Message Protocol for the Internet P... | ICMPv6：差错+ND 承载二合一的 v6 版 | `rfc4443-icmpv6.md` |
| 768 | 768 User Datagram Protocol. J. Postel. August 1980. | UDP：四页纸的极简数据报协议 | `rfc0768-udp.md` |
| 826 | 826 An Ethernet Address Resolution Protocol: Or Convertin... | ARP：地址解析与广播域安全问题的根源 | `rfc0826-arp.md` |
| 903 | 903 A Reverse Address Resolution Protocol. R. Finlayson, ... | RARP：无盘站的地址自举（DHCP 前身之一） | `rfc0903-rarp.md` |
| 894 | 894 A Standard for the Transmission of IP Datagrams over ... | IP over Ethernet：最主流封装格式的定义 | `rfc0894-ip-over-ethernet.md` |
| 1042 | 1042 Standard for the transmission of IP datagrams over I... | IP over IEEE 802：令牌环时代的封装经验 | `rfc1042-ip-over-ieee802.md` |
| 1071 | 1071 Computing the Internet checksum. R.T. Braden, D.A. B... | 互联网校验和：反码和的算法与实现技巧 | `rfc1071-internet-checksum.md` |
| 1055 | 1055 Nonstandard for transmission of IP datagrams over se... | SLIP：串行线 IP——拨号时代的最小封装 | `rfc1055-slip.md` |
| 1661 | 1661 The Point-to-Point Protocol . W. Simpson, Ed.. July ... | PPP：点对点协议与协商状态机范本 | `rfc1661-ppp.md` |
| 1180 | 1180 TCP/IP tutorial. T.J. Socolofsky, C.J. Kale. January... | TCP/IP 教程：五层模型的标准教科书式综述 | `rfc1180-tcpip-tutorial.md` |
| 1122 | 1122 Requirements for Internet Hosts - Communication Laye... | 主机需求（通信层）：TCP/IP 实现的规范性总纲 | `rfc1122-host-requirements.md` |
| 1123 | 1123 Requirements for Internet Hosts - Application and Su... | 主机需求（应用层）：应用侧协议实现要求 | `rfc1123-host-requirements-application.md` |
| 1812 | 1812 Requirements for IP Version 4 Routers. F. Baker, Ed.... | 路由器需求：转发平面的规范性总纲 | `rfc1812-router-requirements.md` |
| 1918 | 1918 Address Allocation for Private Internets. Y. Rekhter... | 私有地址空间（BCP 5）：NAT 时代的地址制度 | `rfc1918-private-address-space.md` |
| 3927 | 3927 Dynamic Configuration of IPv4 Link-Local Addresses. ... | IPv4 链路本地地址：零配置网络的地基 | `rfc3927-ipv4-link-local.md` |
| 2460 | 2460 Internet Protocol, Version 6 Specification. S. Deeri... | IPv6 1998 版：地址结构定型的正典 | `rfc2460-ipv6-spec-1998.md` |
| 8200 | 8200 Internet Protocol, Version 6 Specification. S. Deeri... | IPv6 现行版：2460 的正式继任 | `rfc8200-ipv6-spec.md` |
| 4291 | 4291 IP Version 6 Addressing Architecture. R. Hinden, S. ... | IPv6 地址架构：地址分类与接口标识 | `rfc4291-ipv6-addressing.md` |
| 4861 | 4861 Neighbor Discovery for IP version 6 . T. Narten, E. ... | 邻居发现：ARP 在 v6 的彻底重构 | `rfc4861-nd-for-ipv6.md` |
| 4862 | 4862 IPv6 Stateless Address Autoconfiguration. S. Thomson... | 无状态地址自动配置：v6 零配置的核心 | `rfc4862-slaac.md` |
| 4941 | 4941 Privacy Extensions for Stateless Address Autoconfigu... | 隐私扩展：SLAAC 的 MAC 可追踪性修正 | `rfc4941-privacy-extensions.md` |
| 6724 | 6724 Default Address Selection for Internet Protocol Vers... | 默认地址选择：多地址时代的选路规则 | `rfc6724-address-selection.md` |
| 1034 | 1034 Domain names - concepts and facilities. P. Mockapetr... | DNS 概念与设施：分布式名字空间的奠基 | `rfc1034-dns-concepts.md` |
| 1035 | 1035 Domain names - implementation and specification. P. ... | DNS 实现与规范：报文格式/RR/解析器细节 | `rfc1035-dns-implementation.md` |
| 2136 | 2136 Dynamic Updates in the Domain Name System . P. Vixie... | DNS 动态更新：DDNS 与集成安全的需求 | `rfc2136-dynamic-update.md` |
| 2181 | 2181 Clarifications to the DNS Specification. R. Elz, R. ... | DNS 规范澄清：实现分歧的权威裁决集 | `rfc2181-dns-clarifications.md` |
| 2308 | 2308 Negative Caching of DNS Queries . M. Andrews. March ... | 否定缓存：NXDOMAIN 的语义修正 | `rfc2308-negative-caching.md` |
| 1996 | 1996 A Mechanism for Prompt Notification of Zone Changes ... | DNS NOTIFY：主从同步的推送机制 | `rfc1996-dns-notify.md` |
| 2782 | 2782 A DNS RR for specifying the location of services . A... | SRV 记录：服务定位标准的模式 | `rfc2782-dns-srv.md` |
| 8499 | 8499 DNS Terminology. P. Hoffman, A. Sullivan, K. Fujiwar... | DNS 术语表（BCP 219）：概念体系的当代校准 | `rfc8499-dns-terminology.md` |
| 6891 | 6891 Extension Mechanisms for DNS ). J. Damas, M. Graff, ... | EDNS0：DNS 扩展机制（OPT 伪记录）——512 字节之债的正式偿还 | `rfc6891-edns0.md` |
| 8484 | 8484 DNS Queries over HTTPS . P. Hoffman, P. McManus. Oct... | DNS over HTTPS：隐私化解析的现代路线 | `rfc8484-doh.md` |
| 2131 | 2131 Dynamic Host Configuration Protocol. R. Droms. March... | DHCPv4：地址分配的事实标准 | `rfc2131-dhcp.md` |
| 2132 | 2132 DHCP Options and BOOTP Vendor Extensions. S. Alexand... | DHCP 选项：扩展机制的注册表制度 | `rfc2132-dhcp-options.md` |
| 8415 | 8415 Dynamic Host Configuration Protocol for IPv6 . T. Mr... | DHCPv6 现行版：与 SLAAC 的分工 | `rfc8415-dhcpv6.md` |
| 1945 | 1945 Hypertext Transfer Protocol -- HTTP/1.0. T. Berners-... | HTTP/1.0：从万维潮到正式规范 | `rfc1945-http-1-0.md` |
| 2616 | 2616 Hypertext Transfer Protocol -- HTTP/1.1. R. Fielding... | HTTP/1.1 正典：持久连接/管道化/缓存语义 | `rfc2616-http-1-1.md` |
| 7230 | 7230 Hypertext Transfer Protocol : Message Syntax and Rou... | HTTP/1.1 重构（报文）：六部曲的语法基础 | `rfc7230-http-1-1-message.md` |
| 7231 | 7231 Hypertext Transfer Protocol : Semantics and Content.... | HTTP/1.1 重构（语义）：方法/状态码语义 | `rfc7231-http-1-1-semantics.md` |
| 7540 | 7540 Hypertext Transfer Protocol Version 2 . M. Belshe, R... | HTTP/2：二进制分帧与多路复用 | `rfc7540-http-2.md` |
| 9110 | 9110 HTTP Semantics. R. Fielding, Ed., M. Nottingham, Ed.... | HTTP 语义现行版：版本无关语义的抽象 | `rfc9110-http-semantics.md` |
| 9112 | 9112 HTTP/1.1. R. Fielding, Ed., M. Nottingham, Ed., J. R... | HTTP/1.1 现行版：语法与 9110 语义的组合 | `rfc9112-http-1-1-current.md` |
| 9113 | 9113 HTTP/2. M. Thomson, Ed., C. Benfield, Ed.. June 2022. | HTTP/2 现行版 | `rfc9113-http-2-current.md` |
| 9114 | 9114 HTTP/3. M. Bishop, Ed.. June 2022. | HTTP/3：QUIC 之上的 HTTP | `rfc9114-http-3.md` |
| 974 | 974 Mail routing and the domain system. C. Partridge. Jan... | 邮件路由与 MX：域名时代的投递语义源头 | `rfc0974-mail-routing-mx.md` |
| 821 | 821 Simple Mail Transfer Protocol. J. Postel. August 1982. | SMTP：简单邮件传输协议原典 | `rfc0821-smtp.md` |
| 822 | 822 STANDARD FOR THE FORMAT OF ARPA INTERNET TEXT MESSAGE... | 邮件报文格式原典：头部语法影响至今 | `rfc0822-message-format.md` |
| 5321 | 5321 Simple Mail Transfer Protocol. J. Klensin. October 2... | SMTP 现行版：扩展体系与中继语义 | `rfc5321-smtp-current.md` |
| 5322 | 5322 Internet Message Format. P. Resnick, Ed.. October 2008. | 邮件格式现行版 | `rfc5322-message-format-current.md` |
| 2045 | 2045 Multipurpose Internet Mail Extensions Part One: Form... | MIME（一）：报文体扩展与传输编码 | `rfc2045-mime-1.md` |
| 2046 | 2046 Multipurpose Internet Mail Extensions Part Two: Medi... | MIME（二）：媒体类型体系 | `rfc2046-mime-2.md` |
| 2047 | 2047 MIME Part Three: Message Header Extensions for Non-A... | MIME（三）：非 ASCII 头部扩展 | `rfc2047-mime-3.md` |
| 6532 | 6532 Internationalized Email Headers. A. Yang, S. Steele,... | 国际化邮件头部：UTF-8 的最终和解 | `rfc6532-i18n-email-headers.md` |
| 3501 | 3501 INTERNET MESSAGE ACCESS PROTOCOL - VERSION 4rev1. M.... | IMAP4rev1：服务器端邮件状态模型 | `rfc3501-imap4rev1.md` |
| 9051 | 9051 Internet Message Access Protocol - Version 4rev2. A.... | IMAP4rev2：当代重构 | `rfc9051-imap4rev2.md` |
| 1939 | 1939 Post Office Protocol - Version 3. J. Myers, M. Rose.... | POP3：离线邮件模型 | `rfc1939-pop3.md` |
| 959 | 959 File Transfer Protocol. J. Postel, J. Reynolds. Octob... | FTP：双连接模型的经典（防火墙之敌） | `rfc0959-ftp.md` |
| 854 | 854 Telnet Protocol Specification. J. Postel, J.K. Reynol... | Telnet：NVT 抽象与选项协商范本 | `rfc0854-telnet.md` |
| 1305 | 1305 Network Time Protocol Specification, Implementation ... | NTPv3：时钟同步的经典版本 | `rfc1305-ntp-v3.md` |
| 5905 | 5905 Network Time Protocol Version 4: Protocol and Algori... | NTPv4：当代 NTP 的算法定义 | `rfc5905-ntp-v4.md` |
| 3550 | 3550 RTP: A Transport Protocol for Real-Time Applications... | RTP：实时传输的会话模型 | `rfc3550-rtp.md` |
| 3551 | 3551 RTP Profile for Audio and Video Conferences with Min... | RTP 音视频档案：编解码协商的最小集 | `rfc3551-rtp-avp-profile.md` |
| 2453 | 2453 RIP Version 2. G. Malkin. November 1998. | RIPv2：距离向量协议的最终形态 | `rfc2453-rip-v2.md` |
| 2328 | 2328 OSPF Version 2. J. Moy. April 1998. | OSPFv2：链路状态协议的 IETF 正典 | `rfc2328-ospf-v2.md` |
| 5340 | 5340 OSPF for IPv6. R. Coltun, D. Ferguson, J. Moy, A. Li... | OSPFv3：IPv6 适配 | `rfc5340-ospf-v3.md` |
| 8362 | 8362 OSPFv3 Link State Advertisement Extensibility. A. Li... | OSPFv3 LSA 扩展机制 | `rfc8362-ospfv3-lsa-extensibility.md` |
| 1195 | 1195 Use of OSI IS-IS for routing in TCP/IP and dual envi... | IS-IS 承载 IP：运营商域内标准 | `rfc1195-isis-for-ip.md` |
| 4271 | 4271 A Border Gateway Protocol 4 . Y. Rekhter, Ed., T. Li... | BGP-4：域间路由的全球基石 | `rfc4271-bgp-4.md` |
| 1771 | 1771 A Border Gateway Protocol 4 . Y. Rekhter, T. Li. Mar... | BGP-4 经典版（1995）：与 4271 构成根+现行对 | `rfc1771-bgp-4-1995.md` |
| 8402 | 8402 Segment Routing Architecture. C. Filsfils, Ed., S. P... | 段路由架构：源路由思想的当代复兴 | `rfc8402-segment-routing.md` |
| 3031 | 3031 Multiprotocol Label Switching Architecture. E. Rosen... | MPLS 架构：标签交换范式 | `rfc3031-mpls-architecture.md` |
| 3986 | 3986 Uniform Resource Identifier : Generic Syntax. T. Ber... | URI 通用语法：整个 Web 的命名系统 | `rfc3986-uri-generic-syntax.md` |
| 3629 | 3629 UTF-8, a transformation format of ISO 10646. F. Yerg... | UTF-8：编码战争的事实终局 | `rfc3629-utf-8.md` |
| 4122 | 4122 A Universally Unique IDentifier URN Namespace. P. Le... | UUID：分布式唯一标识的制度 | `rfc4122-uuid.md` |
| 3339 | 3339 Date and Time on the Internet: Timestamps. G. Klyne,... | ISO 8601 的互联网档案：时间戳书写规范 | `rfc3339-datetime-profile.md` |
| 4648 | 4648 The Base16, Base32, and Base64 Data Encodings. S. Jo... | Base16/32/64：二进制文本化的标准 | `rfc4648-base-encodings.md` |
| 6838 | 6838 Media Type Specifications and Registration Procedure... | 媒体类型注册制度：MIME 类型从哪来 | `rfc6838-media-type-registration.md` |
| 8085 | 8085 UDP Usage Guidelines. L. Eggert, G. Fairhurst, G. Sh... | UDP 使用指南：无连接之上的工程守则 | `rfc8085-udp-usage-guidelines.md` |
| 2663 | 2663 IP Network Address Translator Terminology and Consid... | NAT 术语与考量：地址转换的制度化描述 | `rfc2663-nat-terminology.md` |
| 4787 | 4787 Network Address Translation Behavioral Requirements ... | NAT UDP 行为分类：穿透工程的事实基础 | `rfc4787-nat-udp-behavior.md` |
| 1191 | 1191 Path MTU discovery. J. Mogul, S. Deering. November 1... | 路径 MTU 发现：用 ICMP 探测代替盲目分段的机制正典 | `rfc1191-pmtud.md` |
| 2784 | 2784 Generic Routing Encapsulation . D. Farinacci, T. Li,... | GRE：通用路由封装——隧道协议的最小公共分母 | `rfc2784-gre.md` |
| 6146 | 6146 Stateful NAT64: Network Address and Protocol Transla... | NAT64：IPv6 单栈访问 IPv4 的过渡支柱 | `rfc6146-nat64.md` |

## T1

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 675 | 675 Specification of Internet Transmission Control Progra... | 创世文档（1974）：互联网传输控制程序的原始规范，TCP/IP 一体时代 | `rfc0675-tcp-original-1974.md` |
| 761 | 761 DoD standard Transmission Control Protocol. J. Postel... | TCP 前身：从网络控制协议到传输控制的过渡 | `rfc0761-tcp-1970.md` |
| 793 | 793 Transmission Control Protocol. J. Postel. September 1... | TCP 正典：状态机/滑动窗/重传的奠基文本 | `rfc0793-tcp.md` |
| 813 | 813 Window and Acknowledgement Strategy in TCP. D.D. Clar... | 窗口与确认策略：流控语义的早期澄清 | `rfc0813-tcp-window-ack.md` |
| 879 | 879 The TCP Maximum Segment Size and Related Topics. J. P... | MSS 选项：分片边界的协商 | `rfc0879-tcp-mss.md` |
| 1072 | 1072 TCP extensions for long-delay paths. V. Jacobson, R.... | 长时延路径 TCP 扩展：高带宽时延积问题首曝 | `rfc1072-tcp-long-delay-paths.md` |
| 1185 | 1185 TCP Extension for High-Speed Paths. V. Jacobson, R.T... | 高速序号回绕：千兆时代的隐患 | `rfc1185-tcp-high-seq.md` |
| 1323 | 1323 TCP Extensions for High Performance. V. Jacobson, R.... | TCP 扩展：窗口缩放与 PAWS | `rfc1323-tcp-extensions.md` |
| 7323 | 7323 TCP Extensions for High Performance. D. Borman, B. B... | TCP 扩展现行版：1323 的合并继任 | `rfc7323-tcp-extensions-current.md` |
| 1337 | 1337 TIME-WAIT Assassination Hazards in TCP. R. Braden. M... | TIME_WAIT 陷阱：旧重复报文的九种场景 | `rfc1337-timewait-hazards.md` |
| 2140 | 2140 TCP Control Block Interdependence. J. Touch. April 1... | TCP 控制块共享：连接间状态复用 | `rfc2140-tcp-control-block.md` |
| 1644 | 1644 T/TCP -- TCP Extensions for Transactions Functional ... | T/TCP：事务型 TCP 的失败实验（教科书案例） | `rfc1644-t-tcp.md` |
| 6093 | 6093 On the Implementation of the TCP Urgent Mechanism. F... | 紧急指针现况：被实践淘汰的字段 | `rfc6093-tcp-urgent.md` |
| 6528 | 6528 Defending against Sequence Number Attacks. F. Gont, ... | ISN 随机化：序号预测攻击的防线 | `rfc6528-isn-randomization.md` |
| 3135 | 3135 Performance Enhancing Proxies Intended to Mitigate L... | PEP：中间盒对连接语义的破坏 | `rfc3135-performance-enhancing-proxies.md` |
| 6824 | 6824 TCP Extensions for Multipath Operation with Multiple... | MPTCP：多路径 TCP 初始版 | `rfc6824-mptcp.md` |
| 8684 | 8684 TCP Extensions for Multipath Operation with Multiple... | MPTCP v1：多路径的当代形态 | `rfc8684-mptcp-v1.md` |
| 9293 | 9293 Transmission Control Protocol . W. Eddy, Ed.. August... | TCP 现行版：793 的正式继任 | `rfc9293-tcp-current.md` |

## T2

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 896 | 896 Congestion Control in IP/TCP Internetworks. J. Nagle.... | Nagle 算法：小包凝聚与延迟 ACK 的纠缠 | `rfc0896-nagle.md` |
| 2001 | 2001 TCP Slow Start, Congestion Avoidance, Fast Retransmi... | Tahoe 正典：AIMD 的规范化 | `rfc2001-tcp-congestion-control-1997.md` |
| 2581 | 2581 TCP Congestion Control. M. Allman, V. Paxson, W. Ste... | Reno 时代：快速重传/恢复定型 | `rfc2581-tcp-congestion-control-1999.md` |
| 3782 | 3782 The NewReno Modification to TCP's Fast Recovery Algo... | NewReno：部分确认下的改进恢复 | `rfc3782-newreno.md` |
| 6582 | 6582 The NewReno Modification to TCP's Fast Recovery Algo... | NewReno 现行版 | `rfc6582-newreno-current.md` |
| 5681 | 5681 TCP Congestion Control. M. Allman, V. Paxson, E. Bla... | TCP 拥塞控制现行正典 | `rfc5681-tcp-congestion-control-current.md` |
| 2018 | 2018 TCP Selective Acknowledgment Options. M. Mathis, J. ... | SACK 选项：选择性确认 | `rfc2018-tcp-sack.md` |
| 2883 | 2883 An Extension to the Selective Acknowledgement Option... | DSACK：重复 SACK 与伪重传检测 | `rfc2883-tcp-dsack.md` |
| 6675 | 6675 A Conservative Loss Recovery Algorithm Based on Sele... | SACK 损失恢复算法现行版 | `rfc6675-sack-loss-recovery.md` |
| 6298 | 6298 Computing TCP's Retransmission Timer. V. Paxson, M. ... | RTO 计算：Karn/RTT 估计的规范算法 | `rfc6298-rto-computation.md` |
| 8985 | 8985 The RACK-TLP Loss Detection Algorithm for TCP. Y. Ch... | RACK-TLP：基于时间的现代丢包检测 | `rfc8985-rack-tlp.md` |
| 3390 | 3390 Increasing TCP's Initial Window. M. Allman, S. Floyd... | IW2→IW4：慢启动初窗的第一次修正 | `rfc3390-initial-window.md` |
| 6928 | 6928 Increasing TCP's Initial Window. J. Chu, N. Dukkipat... | IW10：初窗扩展的论证与风险 | `rfc6928-initial-window-10.md` |
| 3168 | 3168 The Addition of Explicit Congestion Notification to ... | ECN：把拥塞信号放进 IP 头 | `rfc3168-ecn.md` |
| 8311 | 8311 Relaxing Restrictions on Explicit Congestion Notific... | ECN 现行修订 | `rfc8311-ecn-current.md` |
| 2309 | 2309 Recommendations on Queue Management and Congestion A... | AQM 建议：队列管理的立场声明 | `rfc2309-aqm-recommendation.md` |
| 7567 | 7567 IETF Recommendations Regarding Active Queue Manageme... | AQM 建议修订：bufferbloat 时代的回应 | `rfc7567-aqm-recommendation-2015.md` |
| 8289 | 8289 Controlled Delay Active Queue Management. K. Nichols... | CoDel：以时延为信号的 AQM | `rfc8289-codel.md` |
| 8290 | 8290 The Flow Queue CoDel Packet Scheduler and Active Que... | FQ-CoDel：流队列+CoDel 的组合拳 | `rfc8290-fq-codel.md` |
| 9330 | 9330 Low Latency, Low Loss, and Scalable Throughput Inter... | L4S 架构：低时延低损失的下一代实验 | `rfc9330-l4s-architecture.md` |
| 8257 | 8257 Data Center TCP : TCP Congestion Control for Data Ce... | DCTCP：数据中心 TCP 的 ECN 精细化 | `rfc8257-dctcp.md` |
| 8312 | 8312 CUBIC for Fast Long-Distance Networks. I. Rhee, L. X... | CUBIC：Linux 默认 CC 的函数化窗口 | `rfc8312-cubic.md` |
| 9002 | 9002 QUIC Loss Detection and Congestion Control. J. Iyeng... | QUIC 丢包恢复与拥塞控制 | `rfc9002-quic-loss-recovery.md` |
| 5682 | 5682 Forward RTO-Recovery : An Algorithm for Detecting Sp... | F-RTO：无线伪丢盘的 RTO 修正 | `rfc5682-frto.md` |
| 4782 | 4782 Quick-Start for TCP and IP. S. Floyd, M. Allman, A. ... | Quick-Start：绕过慢启动的未竟尝试 | `rfc4782-quick-start.md` |
| 2474 | 2474 Definition of the Differentiated Services Field in t... | DiffServ DSCP：六比特的 QoS 语义 | `rfc2474-diffserv-dscp.md` |
| 2475 | 2475 An Architecture for Differentiated Services. S. Blak... | DiffServ 架构：边界标记+逐跳行为 | `rfc2475-diffserv-architecture.md` |
| 2597 | 2597 Assured Forwarding PHB Group. J. Heinanen, F. Baker,... | AF PHB：保证转发的四类三级 | `rfc2597-assured-forwarding.md` |
| 3246 | 3246 An Expedited Forwarding PHB . B. Davie, A. Charny, J... | EF PHB：加速转发的时延上界 | `rfc3246-expedited-forwarding.md` |
| 1633 | 1633 Integrated Services in the Internet Architecture: an... | IntServ 架构：RSVP 与硬 QoS 的蓝图 | `rfc1633-intserv-architecture.md` |
| 2205 | 2205 Resource ReSerVation Protocol -- Version 1 Functiona... | RSVP：资源预留信令的巅峰设计 | `rfc2205-rsvp.md` |

## T3

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 6455 | 6455 The WebSocket Protocol. I. Fette, A. Melnikov. Decem... | WebSocket：HTTP 升级握手与全双工帧 | `rfc6455-websocket.md` |
| 9000 | 9000 QUIC: A UDP-Based Multiplexed and Secure Transport. ... | QUIC 传输：UDP 上重建可靠传输 | `rfc9000-quic-transport.md` |
| 9001 | 9001 Using TLS to Secure QUIC. M. Thomson, Ed., S. Turner... | QUIC-TLS 映射：握手与加密传输一体化 | `rfc9001-quic-tls.md` |
| 9204 | 9204 QPACK: Field Compression for HTTP/3. C. Krasic, M. B... | QPACK：HTTP/3 头压缩 | `rfc9204-qpack.md` |
| 9298 | 9298 Proxying UDP in HTTP. D. Schinazi. August 2022. | MASQUE CONNECT-UDP：UDP 代理的现代方案 | `rfc9298-proxying-udp-over-http.md` |
| 4960 | 4960 Stream Control Transmission Protocol. R. Stewart, Ed... | SCTP：多流多宿消息传输 | `rfc4960-sctp.md` |
| 9260 | 9260 Stream Control Transmission Protocol. R. Stewart, M.... | SCTP 现行版 | `rfc9260-sctp-current.md` |
| 3493 | 3493 Basic Socket Interface Extensions for IPv6. R. Gilli... | IPv6 套接字 API：编程接口的事实补充 | `rfc3493-ipv6-socket-api.md` |
| 3542 | 3542 Advanced Sockets Application Program Interface for I... | IPv6 高级套接字 API | `rfc3542-ipv6-socket-api-advanced.md` |

## T4

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 1958 | 1958 Architectural Principles of the Internet. B. Carpent... | 互联网架构原则：端到端与简单性的宣言 | `rfc1958-internet-architecture-principles.md` |
| 3439 | 3439 Some Internet Architectural Guidelines and Philosoph... | 架构指南（续）：原则在规模下的坚持 | `rfc3439-internet-architecture-guidelines.md` |
| 5218 | 5218 What Makes for a Successful Protocol?. D. Thaler, B.... | 协议成功的要素：设计与生态的实证经验 | `rfc5218-protocol-success.md` |
| 6709 | 6709 Design Considerations for Protocol Extensions. B. Ca... | 协议扩展设计考量：兼容性工程的方法论 | `rfc6709-protocol-extension-design.md` |

## T5

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 2246 | 2246 The TLS Protocol Version 1.0. T. Dierks, C. Allen. J... | TLS 1.0：SSL3 的标准化 | `rfc2246-tls-1-0.md` |
| 4346 | 4346 The Transport Layer Security Protocol Version 1.1. T... | TLS 1.1：CBC IV 修正 | `rfc4346-tls-1-1.md` |
| 5246 | 5246 The Transport Layer Security Protocol Version 1.2. T... | TLS 1.2：AEAD 套件引入 | `rfc5246-tls-1-2.md` |
| 8446 | 8446 The Transport Layer Security Protocol Version 1.3. E... | TLS 1.3：1-RTT 握手与前向保密重构 | `rfc8446-tls-1-3.md` |
| 9325 | 9325 Recommendations for Secure Use of Transport Layer Se... | TLS 1.3 实施建议 | `rfc9325-tls-secure-use.md` |
| 7525 | 7525 Recommendations for Secure Use of Transport Layer Se... | TLS 部署建议（BCP 195） | `rfc7525-tls-recommendations.md` |
| 4347 | 4347 Datagram Transport Layer Security. E. Rescorla, N. M... | DTLS 1.0：UDP 上的 TLS | `rfc4347-dtls-1-0.md` |
| 6347 | 6347 Datagram Transport Layer Security Version 1.2. E. Re... | DTLS 1.2 | `rfc6347-dtls-1-2.md` |
| 9147 | 9147 The Datagram Transport Layer Security Protocol Versi... | DTLS 1.3 | `rfc9147-dtls-1-3.md` |
| 5869 | 5869 HMAC-based Extract-and-Expand Key Derivation Functio... | HKDF：密钥派生的标准构造 | `rfc5869-hkdf.md` |
| 8439 | 8439 ChaCha20 and Poly1305 for IETF Protocols. Y. Nir, A.... | ChaCha20-Poly1305：无 AES-NI 环境的 AEAD | `rfc8439-chacha20-poly1305.md` |
| 5116 | 5116 An Interface and Algorithms for Authenticated Encryp... | AES-GCM：AEAD 的基准套件 | `rfc5116-aes-gcm.md` |
| 2104 | 2104 HMAC: Keyed-Hashing for Message Authentication. H. K... | HMAC：消息认证的通用构造 | `rfc2104-hmac.md` |
| 8018 | 8018 PKCS #5: Password-Based Cryptography Specification V... | PBKDF2：口令派生现行版 | `rfc8018-pbkdf2.md` |
| 7748 | 7748 Elliptic Curves for Security. A. Langley, M. Hamburg... | Curve25519：椭圆曲线的工程优选 | `rfc7748-curve25519.md` |
| 8032 | 8032 Edwards-Curve Digital Signature Algorithm . S. Josef... | Ed25519/Ed448：爱德华兹曲线签名 | `rfc8032-ed25519-ed448.md` |
| 2401 | 2401 Security Architecture for the Internet Protocol. S. ... | IPsec 架构（1998）：安全 IP 的总纲 | `rfc2401-ipsec-architecture-1998.md` |
| 4301 | 4301 Security Architecture for the Internet Protocol. S. ... | IPsec 架构现行版 | `rfc4301-ipsec-architecture.md` |
| 4302 | 4302 IP Authentication Header. S. Kent. December 2005. | AH：无加密的完整性保护 | `rfc4302-ipsec-ah.md` |
| 4303 | 4303 IP Encapsulating Security Payload . S. Kent. Decembe... | ESP：封装安全载荷 | `rfc4303-ipsec-esp.md` |
| 2409 | 2409 The Internet Key Exchange . D. Harkins, D. Carrel. N... | IKEv1：两阶段协商的复杂遗产 | `rfc2409-ike-v1.md` |
| 7296 | 7296 Internet Key Exchange Protocol Version 2 . C. Kaufma... | IKEv2：简约化的当代信令 | `rfc7296-ike-v2.md` |
| 8221 | 8221 Cryptographic Algorithm Implementation Requirements ... | IPsec 加密套件现行建议 | `rfc8221-ipsec-crypto-suites.md` |
| 2459 | 2459 Internet X.509 Public Key Infrastructure Certificate... | PKIX 证书与 CRL 档案（第一版） | `rfc2459-x509-pkix-1999.md` |
| 3280 | 3280 Internet X.509 Public Key Infrastructure Certificate... | PKIX 第二版 | `rfc3280-x509-pkix-2002.md` |
| 5280 | 5280 Internet X.509 Public Key Infrastructure Certificate... | X.509 PKI 现行正典：互联网信任链的规范 | `rfc5280-x509-pkix.md` |
| 2560 | 2560 X.509 Internet Public Key Infrastructure Online Cert... | OCSP：在线证书状态 | `rfc2560-ocsp.md` |
| 6960 | 6960 X.509 Internet Public Key Infrastructure Online Cert... | OCSP 现行版 | `rfc6960-ocsp-current.md` |
| 6698 | 6698 The DNS-Based Authentication of Named Entities Trans... | DANE：DNS 里的证书指纹 | `rfc6698-dane-tlsa.md` |
| 4120 | 4120 The Kerberos Network Authentication Service . C. Neu... | Kerberos V5：票据认证体系 | `rfc4120-kerberos.md` |
| 4422 | 4422 Simple Authentication and Security Layer . A. Melnik... | SASL：认证框架的抽象层 | `rfc4422-saslv2.md` |
| 6749 | 6749 The OAuth 2.0 Authorization Framework. D. Hardt, Ed.... | OAuth 2.0：委托授权框架 | `rfc6749-oauth-2-0.md` |
| 6750 | 6750 The OAuth 2.0 Authorization Framework: Bearer Token ... | Bearer 令牌用法 | `rfc6750-oauth-bearer.md` |
| 8252 | 8252 OAuth 2.0 for Native Apps. W. Denniss, J. Bradley. O... | PKCE：公共客户端的授权码保护 | `rfc8252-oauth-pkce.md` |
| 7519 | 7519 JSON Web Token . M. Jones, J. Bradley, N. Sakimura. ... | JWT：令牌的签名容器 | `rfc7519-jwt.md` |
| 4033 | 4033 DNS Security Introduction and Requirements. R. Arend... | DNSSEC 架构：签区/验签/否定证明 | `rfc4033-dnssec-architecture.md` |
| 4034 | 4034 Resource Records for the DNS Security Extensions. R.... | DNSSEC 记录类型：RRSIG/DNSKEY/DS/NSEC | `rfc4034-dnssec-records.md` |
| 4035 | 4035 Protocol Modifications for the DNS Security Extensio... | DNSSEC 协议细节：签名与验证流程 | `rfc4035-dnssec-protocol.md` |
| 4251 | 4251 The Secure Shell Protocol Architecture. T. Ylonen, C... | SSH 架构：三层协议设计 | `rfc4251-ssh-architecture.md` |
| 4252 | 4252 The Secure Shell Authentication Protocol. T. Ylonen,... | SSH 认证：口令/公钥/hostbased | `rfc4252-ssh-authentication.md` |
| 4253 | 4253 The Secure Shell Transport Layer Protocol. T. Ylonen... | SSH 传输层：二进制包协议与密钥交换 | `rfc4253-ssh-transport.md` |
| 2385 | 2385 Protection of BGP Sessions via the TCP MD5 Signature... | BGP-MD5：TCP 会话认证的第一代 | `rfc2385-bgp-md5.md` |
| 5925 | 5925 The TCP Authentication Option. J. Touch, A. Mankin, ... | TCP-AO：TCP 认证选项 | `rfc5925-tcp-ao.md` |
| 4086 | 4086 Randomness Requirements for Security. D. Eastlake 3r... | 随机性要求：安全协议的地基工程 | `rfc4086-randomness-requirements.md` |
| 2827 | 2827 Network Ingress Filtering: Defeating Denial of Servi... | 入口过滤（BCP 38）：源地址伪造的防线 | `rfc2827-ingress-filtering.md` |
| 3704 | 3704 Ingress Filtering for Multihomed Networks. F. Baker,... | 多宿主入口过滤（BCP 84） | `rfc3704-ingress-filtering-multihomed.md` |
| 6265 | 6265 HTTP State Management Mechanism. A. Barth. April 2011. | HTTP Cookie：状态的容器与安全的靶子 | `rfc6265-http-cookies.md` |
| 7617 | 7617 The 'Basic' HTTP Authentication Scheme. J. Reschke. ... | HTTP Basic 认证 | `rfc7617-http-basic-auth.md` |
| 3207 | 3207 SMTP Service Extension for Secure SMTP over Transpor... | SMTP STARTTLS：机会加密 | `rfc3207-smtp-starttls.md` |
| 4880 | 4880 OpenPGP Message Format. J. Callas, L. Donnerhacke, H... | OpenPGP 消息格式 | `rfc4880-openpgp.md` |
| 4511 | 4511 Lightweight Directory Access Protocol : The Protocol... | LDAP：目录服务访问协议（轻量 DAP） | `rfc4511-ldap.md` |
| 2865 | 2865 Remote Authentication Dial In User Service . C. Rign... | RADIUS：AAA 体系的事实标准 | `rfc2865-radius.md` |
| 8555 | 8555 Automatic Certificate Management Environment . R. Ba... | ACME：自动证书签发（Let s Encrypt 的协议根基） | `rfc8555-acme.md` |
| 6962 | 6962 Certificate Transparency. B. Laurie, A. Langley, E. ... | 证书透明度：公开审计日志约束 CA 信任 | `rfc6962-certificate-transparency.md` |
| 6480 | 6480 An Infrastructure to Support Secure Internet Routing... | RPKI：路由来源授权——BGP 劫持的制度化防线 | `rfc6480-rpki.md` |

## T6

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 1155 | 1155 Structure and identification of management informati... | SMI：MIB 定义的语法体系 | `rfc1155-smi.md` |
| 1157 | 1157 Simple Network Management Protocol . J.D. Case, M. F... | SNMP：轮询模型的网管正典 | `rfc1157-snmp.md` |
| 1213 | 1213 Management Information Base for Network Management o... | MIB-II：标准接口对象集 | `rfc1213-mib-ii.md` |
| 2578 | 2578 Structure of Management Information Version 2 . K. M... | SMIv2：描述语言的第二版 | `rfc2578-smi-v2.md` |
| 3411 | 3411 An Architecture for Describing Simple Network Manage... | SNMP 架构现行版：框架描述 | `rfc3411-snmp-architecture.md` |
| 2863 | 2863 The Interfaces Group MIB. K. McCloghrie, F. Kastenho... | Interfaces MIB 现行版：ifTable 语义 | `rfc2863-interfaces-mib.md` |
| 4741 | 4741 NETCONF Configuration Protocol. R. Enns, Ed.. Decemb... | NETCONF 初版：配置即数据的宣言 | `rfc4741-netconf.md` |
| 6241 | 6241 Network Configuration Protocol . R. Enns, Ed., M. Bj... | NETCONF 现行版：capabilities 与操作 | `rfc6241-netconf-current.md` |
| 5277 | 5277 NETCONF Event Notifications. S. Chisholm, H. Trevino... | NETCONF 事件通知 | `rfc5277-netconf-notifications.md` |
| 6020 | 6020 YANG - A Data Modeling Language for the Network Conf... | YANG 1.0：数据建模语言 | `rfc6020-yang.md` |
| 7950 | 7950 The YANG 1.1 Data Modeling Language. M. Bjorklund, E... | YANG 1.1 | `rfc7950-yang-1-1.md` |
| 7951 | 7951 JSON Encoding of Data Modeled with YANG. L. Lhotka. ... | YANG JSON 编码 | `rfc7951-yang-json.md` |
| 8040 | 8040 RESTCONF Protocol. A. Bierman, M. Bjorklund, K. Wats... | RESTCONF：REST 风格的配置接口 | `rfc8040-restconf.md` |
| 8342 | 8342 Network Management Datastore Architecture . M. Bjork... | NMDA：网络管理数据存储架构 | `rfc8342-nmda.md` |
| 8349 | 8349 A YANG Data Model for Routing Management . L. Lhotka... | 路由管理 YANG 模型 | `rfc8349-routing-management.md` |
| 8639 | 8639 Subscription to YANG Notifications. E. Voit, A. Clem... | 订阅通知：从轮询到推送 | `rfc8639-yang-subscription.md` |
| 8641 | 8641 Subscription to YANG Notifications for Datastore Upd... | YANG Push：数据订阅更新流 | `rfc8641-yang-push.md` |
| 7011 | 7011 Specification of the IP Flow Information Export Prot... | IPFIX：流信息的导出标准 | `rfc7011-ipfix.md` |
| 8259 | 8259 The JavaScript Object Notation Data Interchange Form... | JSON：数据交换文本语法（I-JSON 相关） | `rfc8259-json.md` |
| 5424 | 5424 The Syslog Protocol. R. Gerhards. March 2009. | syslog：运维日志传输的协议化 | `rfc5424-syslog.md` |
| 5880 | 5880 Bidirectional Forwarding Detection . D. Katz, D. War... | BFD：双向转发检测——毫秒级故障发现 | `rfc5880-bfd.md` |
| 5798 | 5798 Virtual Router Redundancy Protocol Version 3 for IPv... | VRRP：虚拟路由器冗余协议 | `rfc5798-vrrp.md` |

## T7

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 3261 | 3261 SIP: Session Initiation Protocol. J. Rosenberg, H. S... | SIP：会话发起协议——信令层的教科书 | `rfc3261-sip.md` |
| 4566 | 4566 SDP: Session Description Protocol. M. Handley, V. Ja... | SDP：会话描述格式 | `rfc4566-sdp.md` |
| 3264 | 3264 An Offer/Answer Model with Session Description Proto... | SDP Offer/Answer 模型 | `rfc3264-sdp-offer-answer.md` |
| 8825 | 8825 Overview: Real-Time Protocols for Browser-Based Appl... | WebRTC 架构：浏览器即通信端点 | `rfc8825-webrtc-architecture.md` |
| 8445 | 8445 Interactive Connectivity Establishment : A Protocol ... | ICE：NAT 穿越的候选协商 | `rfc8445-ice.md` |
| 5389 | 5389 Session Traversal Utilities for NAT . J. Rosenberg, ... | STUN：NAT 行为发现 | `rfc5389-stun.md` |
| 5766 | 5766 Traversal Using Relays around NAT : Relay Extensions... | TURN：中继穿透 | `rfc5766-turn.md` |
| 6940 | 6940 REsource LOcation And Discovery Base Protocol. C. Je... | RELOAD：结构化 P2P 的 IETF 蓝本 | `rfc6940-reload.md` |
| 7252 | 7252 The Constrained Application Protocol . Z. Shelby, K.... | CoAP：受约束设备的物联网应用协议（REST over UDP） | `rfc7252-coap.md` |
| 1112 | 1112 Host extensions for IP multicasting. S.E. Deering. A... | IGMPv1：组播成员管理起点 | `rfc1112-igmp-v1.md` |
| 3376 | 3376 Internet Group Management Protocol, Version 3. B. Ca... | IGMPv3：源过滤 | `rfc3376-igmp-v3.md` |
| 4601 | 4601 Protocol Independent Multicast - Sparse Mode : Proto... | PIM-SM：稀疏模式组播路由 | `rfc4601-pim-sm.md` |

## T8

| 编号 | 题录 | 理由 | 文件 |
|---|---|---|---|
| 2544 | 2544 Benchmarking Methodology for Network Interconnect De... | 互联设备基准测试方法：性能测量的规矩 | `rfc2544-benchmarking-methodology.md` |
| 6325 | 6325 Routing Bridges : Base Protocol Specification. R. Pe... | TRILL：数据中心桥接的 IETF 方案 | `rfc6325-trill.md` |
| 7348 | 7348 Virtual eXtensible Local Area Network : A Framework ... | VXLAN：覆盖网络与数据中心分段 | `rfc7348-vxlan.md` |
| 5040 | 5040 A Remote Direct Memory Access Protocol Specification... | RDDP 协议规范：远程直接内存访问的 IETF 定义 | `rfc5040-rddp-protocol-spec.md` |
| 5041 | 5041 Direct Data Placement over Reliable Transports. H. S... | DDP：可靠传输上的直接数据放置 | `rfc5041-ddp-reliable-transports.md` |

