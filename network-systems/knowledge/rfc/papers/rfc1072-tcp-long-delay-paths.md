# RFC 1072 · TCP 长时延扩展 —— 高引论文群解读与实验设计

> 文献层档案 #003（T1）。通道：Crossref `[V-cr]`。RFC 本身被引（S2/Crossref DOI 无独立高计数；其学术影响经由 1323→2018→2883 标准链传导）。

## 一、论文清单

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | Jacobson, Braden & Borman, *TCP Extensions for High Performance*（RFC 1323 论文体） | 1992 | 494 | [V-cr] DOI:10.17487/RFC1323 |
| 2 | Fall & Floyd, *Simulation-based Comparisons of Tahoe, Reno and SACK TCP* | 1996 | 734 | [V-cr]（档案 #001 复用） |
| 3 | Mathis, Mahdavi, Floyd & Romanow, *TCP Selective Acknowledgment Options* | 1996 | 668 | [V-cr] |
| 4 | Mathis & Mahdavi, *Forward Acknowledgment: Refining TCP Congestion Control* | 1996 | 72（Crossref 低估） | [V-cr] |

## 二、逐篇解读

### [1] RFC 1323 论文体（494 引）——窗口缩放/时间戳的立法文
**贡献**：PAWS（防回绕序号）+ 窗口缩放 + RTTM 三扩展——本 RFC 1072 的直系后继正典。**关系**：1072 定义问题（长肥管道 LFN 的 BDP 溢出），1323 交付解法（移位计数器扩窗）；7323 是合并现行版。**要点**：**问题定义与解法分册**的标准演化模式——1072 的价值在"首曝"而非"最终解"。

### [2] Fall & Floyd 1996（734 引）——SACK 的实证合法性
**贡献**：ns-2 仿真量化多丢场景下 Tahoe/Reno/SACK 的恢复差距。**关系**：为 1072→2018（SACK RFC）的立法提供证据——**仿真驱动的 RFC 化**的早期范本。

### [3] SACK Options 论文体（668 引）——选择性确认的原典
**贡献**：定义 SACK 块的 TCP 选项编码（接收方通告已收乱序块）。**关系**：长肥管道×高丢包的组合下，累计 ACK（793 原教旨）的重传风暴被 SACK 化解——1072 的"长时延"担忧的完整体。

### [4] Forward Acknowledgment（72 引）——SACK 的拥塞控制协同
**贡献**：SACK 信息如何驱动更智能的拥塞窗口管理（F-RTO 前身线）。

## 三、群体综合与扩展

- **主线**：LFN 问题（1072）→ 扩窗/时戳（1323）→ 选择性恢复（SACK 线）→ 现行合并（7323）——**一条 RFC 链对应一条论文链**的标准-文献共生。
- **开放问题**：万倍 BDP（星地链路）下窗口缩放 14 位移位的上限逼近；SACK 与 RACK（RFC 8985）的代际交替。
- **扩展**：`labs/py/t2-*` 可扩展 SACK 模拟器验证多丢恢复增益。

## 四、实验设计

### 实验 T1-E6：累计 ACK vs SACK 的多丢恢复
- **假设**：单窗口 3 丢包时 SACK 恢复时间 < 累计 ACK（回退 N）的 30%。
- **指标**：恢复完成时间、冗余重传数；对照 p∈{1,3,5%}×RTT∈{50,200ms}。
- **环境**：本地模拟器；5 种子。判读：冗余重传比 >3× 即支持。

---
**锚点**：L1 [rfc1072-tcp-long-delay-paths](../analysis/rfc1072-tcp-long-delay-paths.md) · 档案 #001（793 共享经典）。
