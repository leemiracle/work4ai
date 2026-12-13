# 书籍元信息

- **书名**：Computer Networks: A Systems Approach（《计算机网络：系统方法》）
- **作者**：Larry L. Peterson（普林斯顿，PlanetLab 创始人）& Bruce S. Davie（前 Cisco Fellow，曾任职 VMware/Broadcom，约 2024 年起为独立研究者）
- **版本**：第五版，Morgan Kaufmann / Elsevier，2011/2012（ISBN 978-0-12-385059-1；本 PDF 共 921 页，含目录、习题解答、术语表与参考文献）
- **定位**：研究生/高年级本科"综合网络"教材，是三大经典网络教材（Tanenbaum、Kurose&Ross、Peterson&Davie）中最偏系统工程与设计原理的一本
- **核心主张**：网络不是协议条文的堆砌，而是"复杂系统 + 工程设计原则"的产物。全书以七个属性定义"系统方法"：第一性原理（First Principles）、非分层主义（Non-layerist）、真实协议案例、软件实现视角、端到端关注、性能量化实验、设计原则提炼〔已核·pp.xvi-xvii：与原书一致——前言 Approach 节恰列七条：First Principles / Non-layerist / Real-world examples / Software / End-to-end focus / Performance / Design Principles〕
- **编辑背书**：David D. Clark（MIT，Internet 架构元老）两度作序，第一版序言即点明"严格按 OSI 分层组织的书有意大利面条式代码的气味"——本书按"问题"而非"层"组织跨切主题（拥塞控制、安全）〔已核·p.xi：两度作序属实——本书并收 Clark《第五版序》（2010-11，pp.vii-ix）与重印之《第一版序》（pp.xi-xii）；原文为 "Indeed, a book organized strictly according to a layered model has some of the attributes of spaghetti code."，笔记引语系大意转述〕
- **配套**：每章有 Problem 开场、What's Next 展望、Further Reading 经典论文列表（含 RFC 与 SIGCOMM 名篇）、"Where are they now?" 协议兴衰史侧栏；配套 OPNET 仿真实验与 socket 编程作业

## 全书结构脉络（第五版实际目录）

第五版的显著改动：把"入门"与"进阶"分离——交换/路由基础进第 3 章，BGP/IPv6/组播等进阶进第 4 章；传输基础进第 5 章，TCP 拥塞控制进第 6 章。〔已核·p.xv：与原书一致——前言 Changes in the Fifth Edition 节自述 "One of the most significant changes in this edition is the separation of material into 'introductory' and 'advanced' sections"，第 3/4 章、5/6 章分拆表述逐句对应；Clark 五版序（p.vii-ix）另证交换/路由整合为五版所为（"The previous edition dealt with switching and routing in two chapters"），审计之"第 4 版误记"疑不成立〕ATM 与令牌环降为历史脚注。主线是"自底向上解决一个个问题"，但序言同时给出一条自顶向下的替代阅读路径（1→9→7.2→5→3→2）。〔已核·p.xxi：与原书一致——A Top-Down Pathway 节恰为 Ch1→Ch9（§9.1/§9.2，可选 §9.3.1 DNS）→§7.2→Ch5→Ch3→Ch2〕

1. **Foundation（基础）**：问题="建造一个网络"。应用分类 → 需求（可扩展连通性、成本有效的资源共享即分组交换、公共服务、可管理性）→ 网络架构（分层/封装/复用、Internet 沙漏架构）→ 网络软件实现（socket API + 完整示例代码）→ 性能度量（带宽、时延、时延×带宽积、高速网络中的应用性能）。What's Next：云计算
2. **Getting Connected（直接链路）**：问题="连入网络"。链路分类 → 编码（NRZ/NRZI/Manchester/4B/5B）→ 成帧（面向字节 BISYNC/PPP/DDCMP、面向比特 HDLC、基于时钟 SONET）→ 差错检测（二维奇偶校验、Internet 校验和、CRC）→ 可靠传输（停等、滑动窗口、并发逻辑通道）→ 以太网与多路访问 CSMA/CD（802.3）→ 无线（802.11 Wi-Fi、蓝牙、蜂窝 3G/4G）。What's Next：物联网
3. **Internetworking（交换与基础路由）**：问题="并非所有网络都直接相连"。数据报 vs 虚电路 vs 源路由三种交换模型 → 网桥与 LAN 交换（学习网桥、生成树、VLAN）→ IP 基础（服务模型、全局地址、数据报转发、子网/无类 CIDR、ARP、DHCP、ICMP、隧道）→ 路由（图模型、距离向量 RIP、链路状态 OSPF、度量）→ 交换机/路由器实现（端口、交换结构 fabric、软硬件路由器）。What's Next：未来 Internet
4. **Advanced Internetworking（规模化）**：问题="扩展到数十亿"。路由区域 → 域间路由 BGP（策略、对等关系）→ IPv6 → 组播（DVMRP/PIM/MSDP）→ MPLS（目的转发、显式路由、VPN 与隧道）→ 移动路由（Mobile IP）
5. **End-to-End Protocols（端到端协议）**：问题="让进程互相通信"。UDP（简单多路分解）→ TCP 全解剖（端到端问题、段格式、连接建立/拆除、滑动窗口再现、发送触发、自适应重传 Jacobson/Karn、记录边界、扩展、性能、替代设计）→ RPC（原理 + SunRPC/DCE）→ RTP（实时应用的传输层设计）
6. **Congestion Control and Resource Allocation（拥塞控制与资源分配）**：问题="分配资源"——跨切层主题。资源分配议题（网络模型、分类法、评估准则：公平指数/功率）→ 排队纪律（FIFO、公平队列 Fair Queuing 及其加权版本）→ TCP 拥塞控制（AIMD、慢启动、快重传/快恢复）→ 拥塞避免机制（DECbit、RED、基于源的拥塞避免 Vegas 思路）→ QoS（应用需求、IntServ/RSVP、DiffServ EF/AF、基于方程的拥塞控制 TFRC）。What's Next：重构网络（SDN 伏笔）
7. **End-to-End Data（端到端数据）**：问题="数据本身怎么办"。表示格式（分类学、XDR/ASN.1/NDR、XML 标记语言）→ 多媒体数据（无损压缩：行程/字典编码（GIF 即 LZW 字典编码）；有损变换编码：JPEG 8×8 DCT；MPEG 视频 I/P/B 帧与网络传输、MP3 心理声学）
8. **Network Security（安全）**：问题="安全攻击"——又一个跨切层主题。密码学构件（对称/公钥密码、认证器 MAC/签名）→ 密钥预分发（公钥证书链、对称密钥密钥服务器）→ 认证协议（新鲜性、公钥/对称协议、Diffie-Hellman）→ 实例系统（PGP、SSH、TLS/SSL/HTTPS、IPsec、802.11i）→ 防火墙
9. **Applications（应用）**：问题="应用需要自己的协议"。传统应用（邮件 SMTP/MIME/IMAP、Web/HTTP、Web Services SOAP/REST）→ 多媒体应用（SDP/SIP/H.323 会话控制、资源分配）→ 基础设施服务（DNS 域名系统、SNMP 网络管理）→ 覆盖网络（路由覆盖、P2P 网络 Gnutella/BitTorrent/Chord DHT、CDN）

## 核心知识提炼

### 1. 性能量化——系统方法的度量基础（Ch.1）

- **带宽与时延是两个独立轴**：带宽（链路或端到端）回答"每秒多少位"，时延回答"一位要多久"。总时延 = 光速传播时延（光纤 2.0×10⁸ m/s，横贯北美约 24ms）+ 传输时延（分组大小/带宽）+ 排队时延
- **时延×带宽积（Delay×Bandwidth Product）**：全书最重要的单一指标——"管道里能装多少位"。它同时决定：滑动窗口大小下限、协议吞吐上限、缓存需求、反馈回环的滞后度。跨大陆 1Gbps 链路的 BDP≈8MB，意味着"发完等 ACK"的停等协议彻底失效，这也是 TCP 设计（大窗口、自适应重传）的动机
- **应用性能需求**：吞吐敏感（视频）vs 时延敏感（交互），抖动可由接收端回放缓解——为 Ch.6 QoS 和 Ch.7 压缩埋线

### 2. 分组交换 vs 电路交换——从资源共享推出整个架构（Ch.1）

- 用"有效共享链路"这一需求**推导**出统计复用：电路交换每连接预留峰值带宽（浪费），分组交换按需竞争（需处理拥塞）。这个取舍贯穿全书——Ch.6 的资源分配本质上是"把电路交换的好处用软件做回来"（IntServ 就是软电路）
- **Internet 沙漏架构**：IP 是细腰，腰上可换传输/应用，腰下可换链路技术——"hourglass" 是架构演化能存活 30 年的解释

### 3. 链路层三部曲：编码、成帧、检错（Ch.2）

- **编码**：NRZ 的时钟漂移问题 → NRZI（跳变表 1，4B/5B 保证跳变密度）→ Manchester（自时钟但带宽效率减半）——讲清"为什么"而非罗列
- **成帧**：字节计数法（DDCMP）的重同步灾难 → 字节填充（PPP 转义）→ 比特填充（HDLC，连续 5 个 1 插 0）→ SONET 时钟成帧。核心矛盾：识别帧边界 vs 透明性
- **CRC**：用模 2 多项式除法讲透生成多项式 G(x) 的检错能力（能抓所有单比特错、所有奇数个错、突发错），比"记住算法"更深一层的是"为什么数学上成立"
- **滑动窗口**：以"发送窗口/接收窗口/序号空间"三元组统一帧协议，并发逻辑通道作为无需 ACK 的优化技巧
- **以太网 CSMA/CD**：指数退避的二进制指数算法，及其"经验教训"（全双工交换以太网使其消亡）；**802.11**：CSMA/CA + 分布式协调 DCF/集中式 PCF + 隐藏终端与 RTS/CTS，最后是蜂窝从 3G 到 4G

### 4. 交换与桥接——把交换机和路由器当同一类机器讲（Ch.3-4）

- 三种交换模型对照：**数据报**（无状态、每分组独立转发、鲁棒）vs **虚电路**（有状态、按连接转发、可做 QoS）vs **源路由**。本书独有视角：它们是"在哪儿放状态"这一个问题的三种答案
- **网桥/LAN 交换机**：学习网桥（泛洪+源地址学习）、生成树协议（分布式无环拓扑计算）、VLAN。桥接 = 用链路层地址转发；路由 = 用网络层地址转发——功能同构，实现位置不同，这正是第五版合并讲授的理由
- **IP 服务模型**：尽最大努力投递（不可靠、无序、不保证带宽）不是缺陷而是**刻意的设计选择**——把复杂性推到边缘，对应端到端论证
- **地址**：CIDR 打破 A/B/C 类、最长前缀匹配、层次化地址使路由表可聚合（可扩展性的根源）；ARP/DHCP/ICMP 是让 IP 可用的配套服务
- **路由协议**：把网络抽象为图。距离向量（RIP）的计数到无穷与水平分割；链路状态（OSPF）的可靠泛洪 + Dijkstra + 区域分层。**BGP** 是策略路由而非最短路径——AS 间商业关系（transit/peer）决定选路，本书第五版大幅扩充（政策、路由泄露问题）
- **实现**：交换结构的演变（共享总线→共享内存→ crossbar）、输入/输出排队与 HOL 阻塞、线速查表——很少教材讲到硬件这一层

### 5. TCP 全解剖与自适应重传（Ch.5）

- 端到端问题清单：可靠按序字节流 vs 网络不可靠无序——于是需要序号、ACK、重传、流量控制
- **自适应重传**：Jacobson 算法（EWMA 估计 RTT 与偏差，RTO = Mean + 4×MeanDev）、Karn 算法（重传分组不采样 + 指数退避）——把"超时设多少"这个工程难题讲成系统案例
- 发送触发策略：糊涂窗口综合症与 Nagle 算法、延迟 ACK；记录边界（URG/PSH）；TCP 扩展（窗口缩放、时间戳、SACK）
- **RPC**：将"远程调用像本地调用"作为另一个传输抽象（stub、marshalling、调用语义的取舍：CHAN 式至多一次 vs SunRPC 默认至少一次并配幂等操作）；**RTP**：应用级成帧思想，实时不追求可靠而追求及时

### 6. 拥塞控制——本书最负盛名的一章（Ch.6）

- 跨层定性：拥塞是资源分配问题，网络（队列）与端系统（窗口）都要参与
- **排队纪律**：drop-tail FIFO 的 lockout（队列被少数流垄断）与流间无隔离、全局同步 → **公平队列**（按比特轮转的近似，max-min 公平性），加权版本是 DiffServ 的基础
- **TCP 拥塞控制细节**：AIMD 的收敛性论证（"加性增、乘性减"为何收敛到公平）、慢启动/拥塞避免的 ssthresh 状态机、快重传（3 个重复 ACK）与快恢复；高 BDP 网络下窗口不足问题与无线网络下误判丢包问题（性能与鲁棒性挑战；TCP 流间不公平的经典来源是 RTT 异构与版本混布）
- **拥塞避免（在饱和之前行动）**：DECbit 显式通知；**RED**——Floyd & Jacobson：按平均队列长度概率性早期丢包，避免全局同步与队列振荡，是 AQM 的原型；基于源的机制（TCP Vegas 的时延信号）
- **QoS 谱系**：IntServ/RSVP（每流预留、软状态、可扩展性差）→ **DiffServ**（per-class 而非 per-flow，EF 加速转发/AF 确保转发，把复杂性移到边缘标记）→ TFRC（基于方程的公平拥塞控制，流媒体用）。教训：尽力而为 + 端到端拥塞控制赢得了市场

### 7. 数据表示与压缩（Ch.7）

- 表示格式三路：XDR 与 ASN.1/BER 同属规范中间格式，分居类型轴两端——XDR 隐式类型（定长规范格式、流中无类型标签，格式由 stub 编译期约定）vs ASN.1/BER 显式类型 TLV（自描述）；NDR 则是发送方附架构标签的 multi-canonical（receiver-makes-right 变体，以架构标签免去协商握手）；XML 与标记语言
- JPEG：8×8 DCT + 量化 + 熵编码；**MPEG**：I/P/B 帧的预测结构（运动补偿）、VBR/CBR 编码与网络传输的匹配；MP3：心理声学掩蔽效应 + 子带编码

### 8. 安全协议的系统化讲法（Ch.8）

- 先建工具箱（对称密码 AES/3DES、公钥 RSA、认证器 MD5/SHA-MAC/签名），再解密钥分发（证书链、KDC），再讲认证协议的新鲜性攻击（重放、中间人）与 Diffie-Hellman——每个实例系统（PGP/SSH/TLS/IPsec/802.11i）都是工具箱在不同层的组装，体现"安全是跨切层属性"
- 802.11 WEP 的失败案例作为侧栏教训

### 9. 经典设计原则（全书高亮段）

- **端到端论证**（end-to-end argument，Saltzer/Reed/Clark）：功能若只能端到端正确完成，底层别做（IP 不可靠 + TCP 端到端可靠是典范）；但本书也指出该规则并非绝对——允许低层为性能优化而不完整地提供同一功能（书中反例为逐跳 CRC 检错，另 Ch.6 What's Next 重申对入网功能须"very selective"）〔已核·p.399：原文为 "This rule is not absolute… It does allow for functions to be incompletely provided at a low level as a performance optimization"；原记"TCP 卸载、MPLS"二反例未见书载——"offload"全书零见，§4.3 MPLS 节亦无论及〕
- **分层与封装**：分层是"好仆人坏主人"——协议分层带来复用与解耦，但严格分层掩盖设计权衡（拥塞、安全都是跨层的）
- 其他反复出现的原则：〔已核：原列"乐观并发（先做再查）"非书内高亮原则，已删——"optimistic"全书仅两处（p.180 脚注：连接请求后即发数据；p.425：TCP 悲观/乐观重传策略），均非设计原则；"concurrency"全书零见〕软状态（RSVP，超时自动清理：以周期刷新开销与瞬态不一致换取故障鲁棒与实现简单，在路径/节点失效常态的 Internet 语境下是比硬状态更适配的选择，非普遍优越）、谨慎使用广播、为规模而设计（Kleinrock 的可扩展性论证——层次化控制 vs 平面控制）、保持简单（KISS）

## 本书独特视角

1. **把网络当分布式系统**：网络 = 一组由不可靠信道连接的节点，要解决状态同步、故障检测、共识（生成树、路由收敛本质上都是分布式算法）。本书讲 RIP 的计数到无穷、OSPF 的可靠泛洪、BGP 的策略振荡，全部用分布式系统语言（状态、消息、收敛性、稳定性）
2. **性能量化与实验方法**：不是给公式，而是给"如何测量、测量结果如何反过来指导设计"的方法论——BDP 分析贯穿、x-kernel 与真实协议栈代码片段、正文的时延/吞吐数字全部来自真实实验
3. **协议实现细节**：少有教材给出**可运行的实现级代码段**（前言自述含"取自工作协议栈的代码段"p.xvii；第五版实际为纯 C/socket——§1.4 simplex-talk 客户端/服务器完整示例 pp.41-43、§2.5 滑动窗口 C 数据结构与例程 p.112；x-kernel 仅存于第 1 章 Further Reading 文献指引 [HP91][HMPT89] pp.59-60）〔已核·pp.41-43/59-60：审计疑属实，五版代码非取自 x-kernel；"x-kernel 起源于亚利桑那大学、后随 Peterson 至 Princeton、PLab 属 Princeton"之溯源本书无载（已尝试回书，PDF 无法定位：Arizona/PlanetLab/PLab 全书零见）〕；讲交换机 fabric 与 HOL 阻塞、TCP 发送触发的工程权衡
4. **非分层组织 + 设计原则提炼**：跨切主题（拥塞、安全）独立成章；每条经典设计原则（端到端论证、软状态、沙漏架构）以高亮框出现并配真实案例；"Where are they now" 侧栏让读者看到协议的生态竞争史（ATM 之死、以太网逆袭）
5. **问题驱动叙事**：每章以一个 Problem 开场（"并非所有网络都直接相连""应用需要自己的协议"），知识是"被问题逼出来的答案"而非清单

## 与 Tanenbaum / Kurose 对比

| 维度 | Peterson & Davie | Tanenbaum（Computer Networks）| Kurose & Ross（自顶向下）|
|---|---|---|---|
| 组织方式 | 自底向上为主（提供自顶向下备选路径），按"问题"组织跨切主题 | 严格分层，自底向上 | 自顶向下（应用→物理），以应用动机开场 |
| 核心气质 | 系统工程师：设计原则 + 实现细节 + 性能实验 | 百科全书式：广度最大，技术谱系最全（含大量历史/非 TCP IP 技术），笔调诙谐 | 教学法最优：分层剥离（"剥洋葱"）、Socket 编程驱动、动画配套 |
| 深度标杆 | TCP 自适应重传、RED、公平队列、交换机 fabric、BGP 策略 | 物理层与无线最细；第 5 版起补充材料多 | 读者最友好；习题与 Wireshark 实验最成熟 |
| 适合人群 | 研究生/工程师/协议设计者 | 想要全面地图、喜欢历史脉络者 | 本科首课、自学者 |
| 独有内容 | x-kernel 代码、设计原则高亮框、"Where are they now"、OPNET 实验 | 卫星通信、大量非 Internet 技术考古 | 应用层最新（SDN 章、视频流/CDN 叙事） |

一句话：Kurose 教你**用**网络，Tanenbaum 教你**认识**网络，Peterson 教你**设计**网络。三者在拥塞控制上的讲法差异最能体现：P&D 从公平队列排队论一路推到 RED 再到 DiffServ（最深）；Kurose 用 AIMD 图解讲清直觉；Tanenbaum 则铺开各种流的控制变体。

## 推荐精读章节

1. **Ch.1 Foundation（全文）**——全书方法论浓缩：需求推导、沙漏架构、BDP；哪怕老手重读也有收获
2. **Ch.3 Internetworking（全文，本书最强章之一）**——三种交换模型对照 + 网桥/交换机 + IP 转发与路由实现，"交换机和路由器是同类机器"的整合视角
3. **Ch.6 Congestion Control（全文，第五版精华）**——从公平队列到 RED 到 DiffServ 的完整推演，拥塞控制最佳教材章节，工程师必读
4. **Ch.5 §5.2 TCP**——TCP 实现细节最深入的教科书论述（自适应重传、发送触发）
5. **Ch.8 Network Security**——"密码工具箱 → 密钥分发 → 认证协议 → 五个实例系统"的层次化讲法，比多数安全教材清晰
6. **进阶选读**：Ch.4 §4.1 BGP（域间策略路由，面试与研究高频）、Ch.9 §9.4 覆盖网络/P2P/CDN（分布式系统视角的前瞻章节）
7. **搭配**：每章末 Further Reading 指向原始论文（Jacobson TCP、Floyd RED、Clark 端到端论证等），研究生应按图索骥
