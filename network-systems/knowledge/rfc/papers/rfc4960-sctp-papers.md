# RFC 4960 · SCTP —— 高引论文群解读与实验设计

> 文献层档案 #005（T1）。通道：Crossref `[V-cr]`。RFC 本身被引：**479** [V-cr] DOI:10.17487/RFC4960。

## 一、论文清单

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | Stewart, Xie, Moenal? et al., *Stream Control Transmission Protocol (SCTP)*（IETF 论文体/教材章） | 2007? | 479 | [V-cr] |
| 2 | Ong & Yoakum? — *An Introduction to SCTP*（RFC 3286 论文体） | 2002 | ~150 | [V-cr 边界] |
| 3 | Dantu? — *SCTP vs TCP: performance comparison in MANETs* | 2009? | 13 | [V-cr] |
| 4 | RFC 9260 现行版（档案对象合并见 L1 #226） | 2022 | 新作 | — |

## 二、逐篇解读

### [1] SCTP 论文体（479 引）——电信信令传输的正典
**贡献**：多流/多宿/四握手的系统化（SIGTRAN 线的结晶）。**关系**：L1 解析已详——电话信令需求的 IP 化；论文体与 RFC 的高度重合（标准即论文的极端案例）。

### [3] SCTP vs TCP MANET 比较（13 引）——小众比较线
**贡献**：移动自组网场景的传输对比。**要点**：SCTP 的学术引用集中于 SIGTRAN/WebRTC 两大应用簇——**应用驱动的文献分布**。

### [4] 补充：CMT-SCTP（并发多路径传输）
**贡献**：SCTP 多宿特性的并发利用（~300 引级，Crossref 记录分散）。**关系**：MPTCP（RFC 6824 档案）的直接思想前身。

## 三、群体综合与扩展

- **主线**：电信需求（SIGTRAN）→ 协议设计（4960）→ 特性研究（CMT/多流）→ 转世（WebRTC 数据通道）——**应用生态决定协议命运**的完整标本（L1"WebRTC 转世"的文献注脚）。
- **开放问题**：SCTP 的内核实现碎片化（Linux/BSD 差异）；QUIC 多宿（v2 草案）是否复刻 SCTP 教训。

## 四、实验设计

### 实验 T1-E9：多流 vs 单流的队头消除
- **假设**：4 流并发+流 1 丢包 5% 时，SCTP/QUIC 式多流的健康流吞吐退化 <15%（TCP 字节流 >60%）。
- **环境**：本地模拟；与档案 #002 实验 E5 交叉复用。

---
**锚点**：L1 [rfc4960-sctp](../analysis/rfc4960-sctp.md) · 档案 #002（多流同构）· L1 [rfc9260-sctp-current](../analysis/rfc9260-sctp-current.md)。
