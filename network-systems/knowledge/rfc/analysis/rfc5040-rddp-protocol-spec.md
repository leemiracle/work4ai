# RFC 5040 · A Remote Direct Memory Access Protocol Specification（RDMAP）

> 通用 · RDMA 语义协议 · 2007-10 · 状态：PROPOSED STANDARD
> Obsoletes: 无 · Obsoleted by: 无 · DOI: 10.17487/RFC5040

---

## 一句话定位**

互联网的 RDMA 语义正典：**四动词的远程内存操作学**（RDMA Write/Read/Send/Send with Invalidate——网络接口直接操纵远端内存）、**Tagged/Untagged 的双消息模型**（带地址的消息 vs 队列消息——显式寻址与投递语义的分层）、**STag 的 Steering Tag 保护**（内存区域的远程访问凭证——零拷贝的安全基石）、**Invalidate 的凭证回收**——InfiniBand 语义的 IETF 化：内核旁路的网络直达内存——数据中心 RDMA 的协议语源。

## 历史坐标**

Recio（IBM）、Metzler（IBM）、Culley/Hilland（HP）、Garcia 2007 年 10 月——**RDDP WG 的使命**：RDMA 的 IP 标准化——**InfiniBand 的平行启示**：专用互连的 RDMA 先例（服务器集群的实践——**TCP 之上的 RDMA 困境**：内核栈的时延税（拷贝的 CPU 税——**iWARP 的产业联盟**：RDMA over TCP 的工程化（NetEffect/Chelsio 的硬件——**RDDP 的协议栈分层**：5040（语义层 RDMAP（+5041（放置层 DDP（+5042（MPA 的 TCP 适配（+5043（安全层——**四册的完整 RDMA 栈**——**与 RoCE 的路线分岔**（IBA 直接复用（vs iWARP 的 IP 适配——**数据中心的历史裁决**：RoCE 的后来居上（iWARP 的长尾——**HPC/AI 的当代复兴**：RDMA 的世纪价值兑现——**本文的语义正典地位**：一切 RDMA 的动词学源头）。

## 核心机制解析**

**其一，四动词的远程内存操作学（§5 名章）**.**RDMA Write**：远端内存的直写（目标 STag+地址——**RDMA Read**：远端内存的直读（请求/响应的语义——**Send**：队列投递（Untagged 的接收语义——**Send with Invalidate**：投递+凭证作废——**四动词的完备性**：远程内存的 CRUD 等价——**Write 的 Fire-and-Forget**（无需响应的高效——**Read 的双向交互——**Send 的队列语义（接收方主导——**远程操纵的抽象学**——**本地/远程的语义倒置**）。

**其二，Tagged/Untagged 双消息模型（§4? 名二分）**.**Tagged Message**（DDP 的显式地址：STag+TO 的直接定位——**Untagged Message**（队列投递：QN+MSN 的顺序接收——**Tagged=远端定址（Untagged=接收队列——**两种投递哲学的分层**：直接寻址（消息传递——**应用模式的映射**：DAX? — 直写场景 vs RPC 场景——**消息语义的二元完备**——**寻址模型的第一性分野**）。

**其三，STag 的 Steering Tag 保护学（§3.5? 名机制）**.32 位? — 位的内存凭证——**STag→内存区域的绑定——**远程访问的授权令牌（R_R/W_W 的权限位——**STag 的作用域**（关联级/连接级——**显式通告的前提**：对方持有 STag 才可访问——**零拷贝的安全前提**：直写内存的边界保护——**STag 的泄露风险面——**凭证式的内存安全学——**capability 模型的网络版**）。

**其四，Invalidate 的凭证生命周期（§4.1?）**.STag 的显式作废——**Send with Invalidate 的原子双操作——**Invalidate 的 RDMAP Header（R_INV 标志——**STag 的一次性（部分场景——**凭证的回收纪律——**最小授权的运行时执行——**网络协议的权限治理学**）。

**其五，RDMA Read 的两阶段学（§5.2）**.Read Request 的发起——**Read Response 的数据回流——**Initiator/Target 的角色学——**读的隐式确认——**读窗口的流控——**双向交互的协议学——**远程读的延迟经济学**）。

**其六，报文头的极简设计（§4 全节）**.RDMAP 控制字+各消息的头——**头部的 4-16B 精简——**与 DDP 段的协同分层（RDMAP 头在 DDP 载荷——**层的边界划分**：语义（RDMAP（与放置（DDP——**头部预算的工程学——**每字节都值钱的底层设计**）。

**其七，错误处理的类型学（§6?）**.Remote Protection Error（STag 无效——**Local Protection Error（本地越界——**STag Invalid（作废后再用——**错误的分类学**：保护类/顺序类/传输类——**错误的上报通道（Untagged 错误消息——**远程内存操作的安全审计面**）。

**其八，RDMA 的哲学革命（元层一）**.RDMA 的范式分析：**传统网络**：数据到内核（拷贝到用户（两次跳——**RDMA 网络**：网卡直写用户内存（零拷贝零内核——**CPU 的解放**：旁路的省税——**内存语义的网络化**：网络接口=内存接口——**"网络即总线"的架构理想——**InfiniBand 的 HPC 根源——**数据中心的原生需求**（AI/存储的世纪兑现——**零拷贝的经济学**（每 GB 的 CPU 节约——**RDMA 的历史耐心**：2007 立法（2020 爆发——**超前的正确性**——**范式迁移的时间尺度**）。

**其九，iWARP vs RoCE 的路线之争（元层二）**.IP 世界的 RDMA 双雄：**iWARP（本篇系）**：TCP 之上的适配（Internet 兼容（MPA 的桥接——**RoCE（IBA 系）**：以太网的 IB 直改（UDP 封装（无 TCP——**路线的哲学差**：Internet 友好（性能优先——**数据中心的市场裁决**：RoCE 的胜出（低延迟的刚需——**iWARP 的广域优势**（路由友好——**融合的当代格局**（两者并存——**路线之争的决策学**：场景匹配的胜利**）。

**其十，RDDP 四册栈的完成（谱系收官）**.iWARP 的完整协议栈：**5040（本篇·RDMAP 语义）——**5041（DDP 放置）——**5042（MPA·TCP 适配）——**5043（DDP/RDMAP 安全）——**四层的严格分层**：语义/放置/适配/安全——**IETF 的工程美学**：每层单册——**与 IB 单巨石的反差——**本知识库 258 篇的最后双件——**ForCES/RDDP 的知识收官**——**258/258 的最终拼图落成**）。

**其十一，RDMA Segment 的层封装几何（§4.2? 细读）**.RDMAP 消息的封装层次：**RDMAP Header+DDP Header+DDP Payload 的三层——**层间的头部叠加（总税的累加——**Segment 的 LLP 分段——**每层的字段最小化——**头部几何的字节账——**栈式封装的设计美学**）。

**其十二，IRD/ORD 的读窗口信用（§5.2? 细读）**.Read 资源的双向声明：**IRD（Inbound Read Depth）**：本端可容纳的未决读响应——**ORD（Outbound Read Depth）**：本端的未决读请求上限——**交换的流控协商——**读资源的死锁预防——**信用制的读窗口学——**资源声明式的流控家族**）。

## 协议细节精读

```
四动词: Write(直写·无响应)/Read(直读·两阶段)/Send(队列)/Send+Inv(投递+作废)
   远程内存的CRUD等价 — Fire-and-Forget的高效
双模型: Tagged(STag+TO直寻址) vs Untagged(QN+MSN队列)
   寻址(远端定) vs 传递(接收队列) — 应用模式的二元映射
STag: 内存凭证 → 区域绑定+权限位(R/W) — 零拷贝的安全基石
   显式通告前提 — capability模型的网络版
Invalidate: 凭证显式作废 — Send+Inv原子双操作 — 最小授权运行时
Read: Request/Response两阶段 — Init/Target角色 — 读窗口流控
头设计: 4-16B极简 — RDMAP头在DDP载荷的层边界
错误: Remote Protection(STag无效)/Local(越界)/STag Invalid
   三类错误学 — 错误消息的上报通道
哲学: 内核两次跳→网卡直写零拷贝 — CPU解放 — 网络即总线
   2007立法/2020爆发的超前正确性
双雄: iWARP(TCP·Internet友好) vs RoCE(以太直改·性能)
   数据中心RoCE胜出/广域iWARP长尾 — 场景匹配决策学
四册栈: 5040语义+5041放置+5042适配+5043安全 — 每层单册工程美学
```

**“STag 的凭证式内存安全”**是 RDMA 最精妙的安全设计——零拷贝的**安全悖论**：网卡直写远端用户内存（无 OS 介入（权限的真空——**STag 的解法**：内存区域+凭证+权限位（R/W）的三重绑定——**显式通告的前提**：STag 只能主动交付对端（无广播泄露——**作用域的限制**：关联/连接级的生命周期——**Invalidate 的运行时回收**：用完即废的纪律——**capability 模型的网络移植**：令牌=权能（object-capability 的网络版——**最小授权的运行时执行**——**零拷贝与安全的兼得证明**——**内存安全的令牌学范式**——**与 mmap/mprotect 的家族相似**——**一切"直接操纵"类协议的安全模板**——**AI 时代的多租户 GPU 集群仍在验证此设计**）。

## 设计权衡与批评**

5040 的批评：**复杂度的语义堆叠**（四动词+双模型+STag 的概念税——学习曲线的陡峭）；**RoCE 的市场碾压**（iWARP 的边缘化——数据中心部署的现实裁决）；**调试的黑盒深度**（网卡旁路的传统工具失效——可观测性的新挑战）；**安全的信任模型**（端到端的裸奔假设——内网的隐含前提）；**顺序保障的外包**（DDP/LLP 的依赖链——栈层的耦合现实）；**硬件依赖的门槛**（软件 iWARP 的性能折损）。遗产侧：**RDMA 动词学正典**、**STag 凭证安全**、**Tagged/Untagged 二分**、**iWARP 栈的语义基石**。

## 知识库锚点

- **通用/RDMA 族·语义册**：**5040（本篇·RDMAP 语义正典）**+5041（DDP 放置）/5042（MPA 适配）/5043（安全）——iWARP 四册完整栈；InfiniBand（平行巨石对照）；RoCEv1/v2（UDP 封装的市场赢家）；AI 集群 NCCL（价值兑现场景）。
- **T4**：STag 凭证安全学（capability 网络版·零拷贝与安全的兼得——mmap 家族的令牌学范式）；四动词的 CRUD 等价（远程内存操作的最小完备）；网络即总线的范式革命（内核旁路的 CPU 解放·2007 立法 2020 兑现的超前正确性）；iWARP/RoCE 的场景决策学（Internet 友好 vs 性能优先）。
- 谱系对读：InfiniBand（2000 专用巨石）→iWARP（2007 IP 化四册栈）的路线演化；RoCEv1/v2（以太直改的极简反叛）；MPA 5042 的 TCP 桥接工程；AI 时代的 RDMA 复兴（NCCL/存储的世纪兑现）；与 QUIC 的旁路哲学对照（应用层 vs 网卡层）。

## 实践速查**

- 考点：四动词语义与 CRUD 等价（Write 的 Fire-and-Forget/Read 两阶段/Send 队列/Inv 原子）；Tagged/Untagged 双模型与寻址哲学；STag 结构/权限位/作用域与 capability 学；Invalidate 生命周期；IRD/ORD 读窗口信用；RDMAP 段三层封装几何；错误三分类；iWARP/RoCE 场景对照。

- 实操法：rdma-core 的 librdmacm/ibverbs 实验（RDMA Write/Read 的 verbs 调用链）；soft-roce/iWARP 软件栈搭建（无硬件的实验路径）；Wireshark 的 RDMA 段解析（RDMAP/DDP 双头的分层观察）；perftest 的带宽/延迟测量（Write vs Read 的性能差）；IRD/ORD 的交换抓包；STag 作废后的访问错误复现。

- 考古法：iWARP 联盟（NetEffect/Chelsio/Ammasso）的产业档案；InfiniBand 1.0 规范（1999? — 2000）与本篇的动词对照（IBA→IETF 的语义移植差）；RoCEv1/v2 的 UDP 4789? — 4791 封装考（以太直改的极简主义）；AI 集群的 RDMA 普及报告（2007 立法的 2020 兑现实证）。
- 排错视角：RDMA 连接的 verbs 层诊断（rdma_cm 错误码语义）；STag 无效的 Remote Protection Error 复现（作废后访问的远程报错路径）；IRD/ORD 死锁的读窗口分析（未决响应堆积）；MPA 拒绝的握手失败（FPDU 协商的 5042 层）；零拷贝路径的 perf 剖析（内核旁路的验证）。

- 关联链：5040（本篇·RDMAP 语义册）+5041（DDP 放置册）+5042（MPA 适配册）+5043（安全册）——iWARP 四册栈；InfiniBand/RoCE（对照双雄）；QUIC 9000（旁路的另一路线）；AI 集群/NCCL（价值兑现场）。
