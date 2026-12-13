# -*- coding: utf-8 -*-
"""build_selection.py — 策展谱系表 + index.jsonl 元数据 → SELECTION.md

用法: python build_selection.py --jsonl knowledge/rfc/index/index.jsonl \
        --out knowledge/rfc/SELECTION.md
校验: 编号不存在 → exit 1；跨域重复 → exit 1。
"""
import argparse
import json
from collections import Counter
from pathlib import Path

# 策展谱系表: (T域, 家族/说明, [(编号, slug, 一句理由), ...])
# 注: 原规划 ~480 篇为高估；策展自然边界 ~250，偏差理由见 SELECTION.md 头部。
FAMILIES = [
    ('时代', '时代标志', [
        (1, 'host-software', '起点：RFC 体系与 "Request for Comments" 精神本身'),
        (1925, 'twelve-truths', '十二网络真理：工程幽默外壳下的真实经验法则'),
        (1000, 'rfc-reference-guide', '千篇里程碑：前 1000 篇 RFC 的总目与目录学'),
        (1100, 'iab-protocol-standards', 'STD 1 谱系早期版：官方标准清单制度的起点'),
        (1287, 'future-internet-architecture', '1980s 末对互联网架构走向的前瞻讨论'),
        (5000, 'official-protocol-standards-2008', '五千篇里程碑：STD 1 制度下的全量标准快照'),
        (8700, 'fifty-years-of-rfcs', 'RFC 五十年（1969-2019）：制度史自述'),
        (1149, 'ip-over-avian-carriers', '愚人节经典：IP 数据报的信鸽传输'),
        (2549, 'ip-over-avian-carriers-qos', '信鸽 IP 的 QoS 扩展：1249 传统的续篇'),
        (6214, 'ip-over-avian-carriers-ipv6', '信鸽 IP 的 IPv6 适配：三连梗的完整性'),
        (2324, 'htcpcp', '超文本咖啡壶控制协议：超媒体控制的戏仿教材'),
        (2795, 'infinite-monkey-protocol', '无限猴子协议：组播与可靠性的荒诞演绎'),
        (3251, 'electricity-over-ip', '电力 over IP：Everything-over-IP 的愚人节戏仿'),
        (6921, 'ftl-communication', '超光速通信的设计考量：延迟下界的物理幽默'),
        (7511, 'scenic-routing-ipv6', '风景路由：把路径质量重新定义为观光价值'),
    ]),
    ('通用', 'IP/ICMP/链路基座', [
        (760, 'ip-1980', 'IP 谱系根（1980 版）：791 的直系前身，DoD 互联网协议定型现场'),
        (791, 'ip-v4', 'IPv4 正典：无连接数据报服务的根基文本'),
        (950, 'ip-subnetting', '子网划分：IP 地址结构的第一次重大修正'),
        (792, 'icmp', 'ICMP：差错的带内信令通道（ping/traceroute 之源）'),
        (4443, 'icmpv6', 'ICMPv6：差错+ND 承载二合一的 v6 版'),
        (768, 'udp', 'UDP：四页纸的极简数据报协议'),
        (826, 'arp', 'ARP：地址解析与广播域安全问题的根源'),
        (903, 'rarp', 'RARP：无盘站的地址自举（DHCP 前身之一）'),
        (894, 'ip-over-ethernet', 'IP over Ethernet：最主流封装格式的定义'),
        (1042, 'ip-over-ieee802', 'IP over IEEE 802：令牌环时代的封装经验'),
        (1071, 'internet-checksum', '互联网校验和：反码和的算法与实现技巧'),
        (1055, 'slip', 'SLIP：串行线 IP——拨号时代的最小封装'),
        (1661, 'ppp', 'PPP：点对点协议与协商状态机范本'),
        (1180, 'tcpip-tutorial', 'TCP/IP 教程：五层模型的标准教科书式综述'),
        (1122, 'host-requirements', '主机需求（通信层）：TCP/IP 实现的规范性总纲'),
        (1123, 'host-requirements-application', '主机需求（应用层）：应用侧协议实现要求'),
        (1812, 'router-requirements', '路由器需求：转发平面的规范性总纲'),
        (1918, 'private-address-space', '私有地址空间（BCP 5）：NAT 时代的地址制度'),
        (3927, 'ipv4-link-local', 'IPv4 链路本地地址：零配置网络的地基'),
    ]),
    ('通用', 'IPv6 谱系', [
        (2460, 'ipv6-spec-1998', 'IPv6 1998 版：地址结构定型的正典'),
        (8200, 'ipv6-spec', 'IPv6 现行版：2460 的正式继任'),
        (4291, 'ipv6-addressing', 'IPv6 地址架构：地址分类与接口标识'),
        (4861, 'nd-for-ipv6', '邻居发现：ARP 在 v6 的彻底重构'),
        (4862, 'slaac', '无状态地址自动配置：v6 零配置的核心'),
        (4941, 'privacy-extensions', '隐私扩展：SLAAC 的 MAC 可追踪性修正'),
        (6724, 'address-selection', '默认地址选择：多地址时代的选路规则'),
    ]),
    ('通用', 'DNS 体系', [
        (1034, 'dns-concepts', 'DNS 概念与设施：分布式名字空间的奠基'),
        (1035, 'dns-implementation', 'DNS 实现与规范：报文格式/RR/解析器细节'),
        (2136, 'dynamic-update', 'DNS 动态更新：DDNS 与集成安全的需求'),
        (2181, 'dns-clarifications', 'DNS 规范澄清：实现分歧的权威裁决集'),
        (2308, 'negative-caching', '否定缓存：NXDOMAIN 的语义修正'),
        (1996, 'dns-notify', 'DNS NOTIFY：主从同步的推送机制'),
        (2782, 'dns-srv', 'SRV 记录：服务定位标准的模式'),
        (8499, 'dns-terminology', 'DNS 术语表（BCP 219）：概念体系的当代校准'),
        (6891, 'edns0', 'EDNS0：DNS 扩展机制（OPT 伪记录）——512 字节之债的正式偿还'),
        (8484, 'doh', 'DNS over HTTPS：隐私化解析的现代路线'),
    ]),
    ('通用', 'DHCP 体系', [
        (2131, 'dhcp', 'DHCPv4：地址分配的事实标准'),
        (2132, 'dhcp-options', 'DHCP 选项：扩展机制的注册表制度'),
        (8415, 'dhcpv6', 'DHCPv6 现行版：与 SLAAC 的分工'),
    ]),
    ('通用', 'HTTP 谱系', [
        (1945, 'http-1-0', 'HTTP/1.0：从万维潮到正式规范'),
        (2616, 'http-1-1', 'HTTP/1.1 正典：持久连接/管道化/缓存语义'),
        (7230, 'http-1-1-message', 'HTTP/1.1 重构（报文）：六部曲的语法基础'),
        (7231, 'http-1-1-semantics', 'HTTP/1.1 重构（语义）：方法/状态码语义'),
        (7540, 'http-2', 'HTTP/2：二进制分帧与多路复用'),
        (9110, 'http-semantics', 'HTTP 语义现行版：版本无关语义的抽象'),
        (9112, 'http-1-1-current', 'HTTP/1.1 现行版：语法与 9110 语义的组合'),
        (9113, 'http-2-current', 'HTTP/2 现行版'),
        (9114, 'http-3', 'HTTP/3：QUIC 之上的 HTTP'),
    ]),
    ('通用', '邮件体系', [
        (974, 'mail-routing-mx', '邮件路由与 MX：域名时代的投递语义源头'),
        (821, 'smtp', 'SMTP：简单邮件传输协议原典'),
        (822, 'message-format', '邮件报文格式原典：头部语法影响至今'),
        (5321, 'smtp-current', 'SMTP 现行版：扩展体系与中继语义'),
        (5322, 'message-format-current', '邮件格式现行版'),
        (2045, 'mime-1', 'MIME（一）：报文体扩展与传输编码'),
        (2046, 'mime-2', 'MIME（二）：媒体类型体系'),
        (2047, 'mime-3', 'MIME（三）：非 ASCII 头部扩展'),
        (6532, 'i18n-email-headers', '国际化邮件头部：UTF-8 的最终和解'),
        (3501, 'imap4rev1', 'IMAP4rev1：服务器端邮件状态模型'),
        (9051, 'imap4rev2', 'IMAP4rev2：当代重构'),
        (1939, 'pop3', 'POP3：离线邮件模型'),
    ]),
    ('通用', '传输/会话辅助', [
        (959, 'ftp', 'FTP：双连接模型的经典（防火墙之敌）'),
        (854, 'telnet', 'Telnet：NVT 抽象与选项协商范本'),
        (1305, 'ntp-v3', 'NTPv3：时钟同步的经典版本'),
        (5905, 'ntp-v4', 'NTPv4：当代 NTP 的算法定义'),
        (3550, 'rtp', 'RTP：实时传输的会话模型'),
        (3551, 'rtp-avp-profile', 'RTP 音视频档案：编解码协商的最小集'),
    ]),
    ('通用', '路由协议', [
        (2453, 'rip-v2', 'RIPv2：距离向量协议的最终形态'),
        (2328, 'ospf-v2', 'OSPFv2：链路状态协议的 IETF 正典'),
        (5340, 'ospf-v3', 'OSPFv3：IPv6 适配'),
        (8362, 'ospfv3-lsa-extensibility', 'OSPFv3 LSA 扩展机制'),
        (1195, 'isis-for-ip', 'IS-IS 承载 IP：运营商域内标准'),
        (4271, 'bgp-4', 'BGP-4：域间路由的全球基石'),
        (1771, 'bgp-4-1995', 'BGP-4 经典版（1995）：与 4271 构成根+现行对'),
        (8402, 'segment-routing', '段路由架构：源路由思想的当代复兴'),
        (3031, 'mpls-architecture', 'MPLS 架构：标签交换范式'),
    ]),
    ('通用', '应用层通用件', [
        (3986, 'uri-generic-syntax', 'URI 通用语法：整个 Web 的命名系统'),
        (3629, 'utf-8', 'UTF-8：编码战争的事实终局'),
        (4122, 'uuid', 'UUID：分布式唯一标识的制度'),
        (3339, 'datetime-profile', 'ISO 8601 的互联网档案：时间戳书写规范'),
        (4648, 'base-encodings', 'Base16/32/64：二进制文本化的标准'),
        (6838, 'media-type-registration', '媒体类型注册制度：MIME 类型从哪来'),
        (8085, 'udp-usage-guidelines', 'UDP 使用指南：无连接之上的工程守则'),
        (2663, 'nat-terminology', 'NAT 术语与考量：地址转换的制度化描述'),
        (4787, 'nat-udp-behavior', 'NAT UDP 行为分类：穿透工程的事实基础'),
        (1191, 'pmtud', '路径 MTU 发现：用 ICMP 探测代替盲目分段的机制正典'),
        (2784, 'gre', 'GRE：通用路由封装——隧道协议的最小公共分母'),
        (6146, 'nat64', 'NAT64：IPv6 单栈访问 IPv4 的过渡支柱'),
    ]),
    ('T1', 'TCP 连接管理谱系', [
        (675, 'tcp-original-1974', '创世文档（1974）：互联网传输控制程序的原始规范，TCP/IP 一体时代'),
        (761, 'tcp-1970', 'TCP 前身：从网络控制协议到传输控制的过渡'),
        (793, 'tcp', 'TCP 正典：状态机/滑动窗/重传的奠基文本'),
        (813, 'tcp-window-ack', '窗口与确认策略：流控语义的早期澄清'),
        (879, 'tcp-mss', 'MSS 选项：分片边界的协商'),
        (1072, 'tcp-long-delay-paths', '长时延路径 TCP 扩展：高带宽时延积问题首曝'),
        (1185, 'tcp-high-seq', '高速序号回绕：千兆时代的隐患'),
        (1323, 'tcp-extensions', 'TCP 扩展：窗口缩放与 PAWS'),
        (7323, 'tcp-extensions-current', 'TCP 扩展现行版：1323 的合并继任'),
        (1337, 'timewait-hazards', 'TIME_WAIT 陷阱：旧重复报文的九种场景'),
        (2140, 'tcp-control-block', 'TCP 控制块共享：连接间状态复用'),
        (1644, 't-tcp', 'T/TCP：事务型 TCP 的失败实验（教科书案例）'),
        (6093, 'tcp-urgent', '紧急指针现况：被实践淘汰的字段'),
        (6528, 'isn-randomization', 'ISN 随机化：序号预测攻击的防线'),
        (3135, 'performance-enhancing-proxies', 'PEP：中间盒对连接语义的破坏'),
        (6824, 'mptcp', 'MPTCP：多路径 TCP 初始版'),
        (8684, 'mptcp-v1', 'MPTCP v1：多路径的当代形态'),
        (9293, 'tcp-current', 'TCP 现行版：793 的正式继任'),
    ]),
    ('T2', '拥塞控制与 AQM 谱系', [
        (896, 'nagle', 'Nagle 算法：小包凝聚与延迟 ACK 的纠缠'),
        (2001, 'tcp-congestion-control-1997', 'Tahoe 正典：AIMD 的规范化'),
        (2581, 'tcp-congestion-control-1999', 'Reno 时代：快速重传/恢复定型'),
        (3782, 'newreno', 'NewReno：部分确认下的改进恢复'),
        (6582, 'newreno-current', 'NewReno 现行版'),
        (5681, 'tcp-congestion-control-current', 'TCP 拥塞控制现行正典'),
        (2018, 'tcp-sack', 'SACK 选项：选择性确认'),
        (2883, 'tcp-dsack', 'DSACK：重复 SACK 与伪重传检测'),
        (6675, 'sack-loss-recovery', 'SACK 损失恢复算法现行版'),
        (6298, 'rto-computation', 'RTO 计算：Karn/RTT 估计的规范算法'),
        (8985, 'rack-tlp', 'RACK-TLP：基于时间的现代丢包检测'),
        (3390, 'initial-window', 'IW2→IW4：慢启动初窗的第一次修正'),
        (6928, 'initial-window-10', 'IW10：初窗扩展的论证与风险'),
        (3168, 'ecn', 'ECN：把拥塞信号放进 IP 头'),
        (8311, 'ecn-current', 'ECN 现行修订'),
        (2309, 'aqm-recommendation', 'AQM 建议：队列管理的立场声明'),
        (7567, 'aqm-recommendation-2015', 'AQM 建议修订：bufferbloat 时代的回应'),
        (8289, 'codel', 'CoDel：以时延为信号的 AQM'),
        (8290, 'fq-codel', 'FQ-CoDel：流队列+CoDel 的组合拳'),
        (9330, 'l4s-architecture', 'L4S 架构：低时延低损失的下一代实验'),
        (8257, 'dctcp', 'DCTCP：数据中心 TCP 的 ECN 精细化'),
        (8312, 'cubic', 'CUBIC：Linux 默认 CC 的函数化窗口'),
        (9002, 'quic-loss-recovery', 'QUIC 丢包恢复与拥塞控制'),
        (5682, 'frto', 'F-RTO：无线伪丢盘的 RTO 修正'),
        (4782, 'quick-start', 'Quick-Start：绕过慢启动的未竟尝试'),
        (2474, 'diffserv-dscp', 'DiffServ DSCP：六比特的 QoS 语义'),
        (2475, 'diffserv-architecture', 'DiffServ 架构：边界标记+逐跳行为'),
        (2597, 'assured-forwarding', 'AF PHB：保证转发的四类三级'),
        (3246, 'expedited-forwarding', 'EF PHB：加速转发的时延上界'),
        (1633, 'intserv-architecture', 'IntServ 架构：RSVP 与硬 QoS 的蓝图'),
        (2205, 'rsvp', 'RSVP：资源预留信令的巅峰设计'),
    ]),
    ('T3', 'I/O 与新型传输', [
        (6455, 'websocket', 'WebSocket：HTTP 升级握手与全双工帧'),
        (9000, 'quic-transport', 'QUIC 传输：UDP 上重建可靠传输'),
        (9001, 'quic-tls', 'QUIC-TLS 映射：握手与加密传输一体化'),
        (9204, 'qpack', 'QPACK：HTTP/3 头压缩'),
        (9298, 'proxying-udp-over-http', 'MASQUE CONNECT-UDP：UDP 代理的现代方案'),
        (4960, 'sctp', 'SCTP：多流多宿消息传输'),
        (9260, 'sctp-current', 'SCTP 现行版'),
        (3493, 'ipv6-socket-api', 'IPv6 套接字 API：编程接口的事实补充'),
        (3542, 'ipv6-socket-api-advanced', 'IPv6 高级套接字 API'),
    ]),
    ('T4', '架构哲学', [
        (1958, 'internet-architecture-principles', '互联网架构原则：端到端与简单性的宣言'),
        (3439, 'internet-architecture-guidelines', '架构指南（续）：原则在规模下的坚持'),
        (5218, 'protocol-success', '协议成功的要素：设计与生态的实证经验'),
        (6709, 'protocol-extension-design', '协议扩展设计考量：兼容性工程的方法论'),
    ]),
    ('T5', 'TLS/传输加密谱系', [
        (2246, 'tls-1-0', 'TLS 1.0：SSL3 的标准化'),
        (4346, 'tls-1-1', 'TLS 1.1：CBC IV 修正'),
        (5246, 'tls-1-2', 'TLS 1.2：AEAD 套件引入'),
        (8446, 'tls-1-3', 'TLS 1.3：1-RTT 握手与前向保密重构'),
        (9325, 'tls-secure-use', 'TLS 1.3 实施建议'),
        (7525, 'tls-recommendations', 'TLS 部署建议（BCP 195）'),
        (4347, 'dtls-1-0', 'DTLS 1.0：UDP 上的 TLS'),
        (6347, 'dtls-1-2', 'DTLS 1.2'),
        (9147, 'dtls-1-3', 'DTLS 1.3'),
        (5869, 'hkdf', 'HKDF：密钥派生的标准构造'),
        (8439, 'chacha20-poly1305', 'ChaCha20-Poly1305：无 AES-NI 环境的 AEAD'),
        (5116, 'aes-gcm', 'AES-GCM：AEAD 的基准套件'),
        (2104, 'hmac', 'HMAC：消息认证的通用构造'),
        (8018, 'pbkdf2', 'PBKDF2：口令派生现行版'),
        (7748, 'curve25519', 'Curve25519：椭圆曲线的工程优选'),
        (8032, 'ed25519-ed448', 'Ed25519/Ed448：爱德华兹曲线签名'),
    ]),
    ('T5', 'IPsec/AH-ESP-IKE', [
        (2401, 'ipsec-architecture-1998', 'IPsec 架构（1998）：安全 IP 的总纲'),
        (4301, 'ipsec-architecture', 'IPsec 架构现行版'),
        (4302, 'ipsec-ah', 'AH：无加密的完整性保护'),
        (4303, 'ipsec-esp', 'ESP：封装安全载荷'),
        (2409, 'ike-v1', 'IKEv1：两阶段协商的复杂遗产'),
        (7296, 'ike-v2', 'IKEv2：简约化的当代信令'),
        (8221, 'ipsec-crypto-suites', 'IPsec 加密套件现行建议'),
    ]),
    ('T5', 'PKI 与认证', [
        (2459, 'x509-pkix-1999', 'PKIX 证书与 CRL 档案（第一版）'),
        (3280, 'x509-pkix-2002', 'PKIX 第二版'),
        (5280, 'x509-pkix', 'X.509 PKI 现行正典：互联网信任链的规范'),
        (2560, 'ocsp', 'OCSP：在线证书状态'),
        (6960, 'ocsp-current', 'OCSP 现行版'),
        (6698, 'dane-tlsa', 'DANE：DNS 里的证书指纹'),
        (4120, 'kerberos', 'Kerberos V5：票据认证体系'),
        (4422, 'saslv2', 'SASL：认证框架的抽象层'),
        (6749, 'oauth-2-0', 'OAuth 2.0：委托授权框架'),
        (6750, 'oauth-bearer', 'Bearer 令牌用法'),
        (8252, 'oauth-pkce', 'PKCE：公共客户端的授权码保护'),
        (7519, 'jwt', 'JWT：令牌的签名容器'),
    ]),
    ('T5', 'DNSSEC 与网络安全', [
        (4033, 'dnssec-architecture', 'DNSSEC 架构：签区/验签/否定证明'),
        (4034, 'dnssec-records', 'DNSSEC 记录类型：RRSIG/DNSKEY/DS/NSEC'),
        (4035, 'dnssec-protocol', 'DNSSEC 协议细节：签名与验证流程'),
        (4251, 'ssh-architecture', 'SSH 架构：三层协议设计'),
        (4252, 'ssh-authentication', 'SSH 认证：口令/公钥/hostbased'),
        (4253, 'ssh-transport', 'SSH 传输层：二进制包协议与密钥交换'),
        (2385, 'bgp-md5', 'BGP-MD5：TCP 会话认证的第一代'),
        (5925, 'tcp-ao', 'TCP-AO：TCP 认证选项'),
        (4086, 'randomness-requirements', '随机性要求：安全协议的地基工程'),
        (2827, 'ingress-filtering', '入口过滤（BCP 38）：源地址伪造的防线'),
        (3704, 'ingress-filtering-multihomed', '多宿主入口过滤（BCP 84）'),
        (6265, 'http-cookies', 'HTTP Cookie：状态的容器与安全的靶子'),
        (7617, 'http-basic-auth', 'HTTP Basic 认证'),
        (3207, 'smtp-starttls', 'SMTP STARTTLS：机会加密'),
        (4880, 'openpgp', 'OpenPGP 消息格式'),
        (4511, 'ldap', 'LDAP：目录服务访问协议（轻量 DAP）'),
        (2865, 'radius', 'RADIUS：AAA 体系的事实标准'),
        (8555, 'acme', 'ACME：自动证书签发（Let s Encrypt 的协议根基）'),
        (6962, 'certificate-transparency', '证书透明度：公开审计日志约束 CA 信任'),
        (6480, 'rpki', 'RPKI：路由来源授权——BGP 劫持的制度化防线'),
    ]),
    ('T6', '网络管理谱系', [
        (1155, 'smi', 'SMI：MIB 定义的语法体系'),
        (1157, 'snmp', 'SNMP：轮询模型的网管正典'),
        (1213, 'mib-ii', 'MIB-II：标准接口对象集'),
        (2578, 'smi-v2', 'SMIv2：描述语言的第二版'),
        (3411, 'snmp-architecture', 'SNMP 架构现行版：框架描述'),
        (2863, 'interfaces-mib', 'Interfaces MIB 现行版：ifTable 语义'),
        (4741, 'netconf', 'NETCONF 初版：配置即数据的宣言'),
        (6241, 'netconf-current', 'NETCONF 现行版：capabilities 与操作'),
        (5277, 'netconf-notifications', 'NETCONF 事件通知'),
        (6020, 'yang', 'YANG 1.0：数据建模语言'),
        (7950, 'yang-1-1', 'YANG 1.1'),
        (7951, 'yang-json', 'YANG JSON 编码'),
        (8040, 'restconf', 'RESTCONF：REST 风格的配置接口'),
        (8342, 'nmda', 'NMDA：网络管理数据存储架构'),
        (8349, 'routing-management', '路由管理 YANG 模型'),
        (8639, 'yang-subscription', '订阅通知：从轮询到推送'),
        (8641, 'yang-push', 'YANG Push：数据订阅更新流'),
        (7011, 'ipfix', 'IPFIX：流信息的导出标准'),
        (8259, 'json', 'JSON：数据交换文本语法（I-JSON 相关）'),
        (5424, 'syslog', 'syslog：运维日志传输的协议化'),
        (5880, 'bfd', 'BFD：双向转发检测——毫秒级故障发现'),
        (5798, 'vrrp', 'VRRP：虚拟路由器冗余协议'),
    ]),
    ('T7', 'P2P 与新型会话', [
        (3261, 'sip', 'SIP：会话发起协议——信令层的教科书'),
        (4566, 'sdp', 'SDP：会话描述格式'),
        (3264, 'sdp-offer-answer', 'SDP Offer/Answer 模型'),
        (8825, 'webrtc-architecture', 'WebRTC 架构：浏览器即通信端点'),
        (8445, 'ice', 'ICE：NAT 穿越的候选协商'),
        (5389, 'stun', 'STUN：NAT 行为发现'),
        (5766, 'turn', 'TURN：中继穿透'),
        (6940, 'reload', 'RELOAD：结构化 P2P 的 IETF 蓝本'),
        (7252, 'coap', 'CoAP：受约束设备的物联网应用协议（REST over UDP）'),
        (1112, 'igmp-v1', 'IGMPv1：组播成员管理起点'),
        (3376, 'igmp-v3', 'IGMPv3：源过滤'),
        (4601, 'pim-sm', 'PIM-SM：稀疏模式组播路由'),
    ]),
    ('T8', '硬件与性能测量', [
        (2544, 'benchmarking-methodology', '互联设备基准测试方法：性能测量的规矩'),
        (6325, 'trill', 'TRILL：数据中心桥接的 IETF 方案'),
        (7348, 'vxlan', 'VXLAN：覆盖网络与数据中心分段'),
        (5040, 'rddp-protocol-spec', 'RDDP 协议规范：远程直接内存访问的 IETF 定义'),
        (5041, 'ddp-reliable-transports', 'DDP：可靠传输上的直接数据放置'),
    ]),
]

QUOTA_NOTE = ('原规划 ~480 篇为估算高估：策展发现深度值得 2000+ 字的 RFC 自然边界约 250。'
              '各域不注水凑数（规则 15），以实际策展值为准。')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jsonl', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    idx = {}
    for line in Path(args.jsonl).read_text(encoding='utf-8').splitlines():
        e = json.loads(line)
        idx[e['num']] = e

    seen = {}
    errors = []
    rows = []
    for tag, family, items in FAMILIES:
        for num, slug, reason in items:
            if num not in idx:
                errors.append(f'编号不存在: {num} ({slug})')
                continue
            if num in seen:
                errors.append(f'跨域重复: {num} 在 {seen[num]} 与 {tag}')
                continue
            seen[num] = tag
            rows.append((tag, family, num, slug, reason, idx[num]))

    if errors:
        for e in errors:
            print('ERROR:', e)
        raise SystemExit(1)

    tag_ctr = Counter(r[0] for r in rows)
    lines = [
        '# RFC 深度解析精选清单（SELECTION）', '',
        f'> 生成于策展+脚本校验；共 **{len(rows)}** 篇。',
        f'> {QUOTA_NOTE}', '',
        '| T 域 | 篇数 |', '|---|---|',
    ]
    for t in ['时代', '通用', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8']:
        lines.append(f'| {t} | {tag_ctr.get(t, 0)} |')
    lines += ['', f'总深度解析目标：**{len(rows)}** 篇（PDF-only 7 篇不适用；'
              '完成进度由 analysis/ 文件数对账得出）', '']
    for t in ['时代', '通用', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8']:
        lines.append(f'## {t}')
        lines.append('')
        lines.append('| 编号 | 题录 | 理由 | 文件 |')
        lines.append('|---|---|---|---|')
        for tag, family, num, slug, reason, meta in rows:
            if tag != t:
                continue
            cit = meta['citation'].replace('|', '\\|')
            if len(cit) > 60:
                cit = cit[:57] + '...'
            fn = f'rfc{num:04d}-{slug}.md'
            lines.append(f"| {num} | {cit} | {reason} | `{fn}` |")
        lines.append('')
    Path(args.out).write_text('\n'.join(lines) + '\n', encoding='utf-8')

    # 机器可读清单：编号 → 文件名
    mf = Path(args.out).parent / 'selection.numbers'
    mf.write_text('\n'.join(f"{num} rfc{num:04d}-{slug}.md"
                            for _, _, num, slug, _, _ in rows) + '\n',
                  encoding='utf-8')
    print(f'selected={len(rows)} domains={dict(tag_ctr)}')


if __name__ == '__main__':
    main()
