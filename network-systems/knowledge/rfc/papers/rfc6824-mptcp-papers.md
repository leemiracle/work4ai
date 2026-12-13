# RFC 6824 · MPTCP —— 高引论文群解读与实验设计

> 文献层档案 #006（T1）。通道：Crossref `[V-cr]`。RFC 本身被引：**644** [V-cr] DOI:10.17487/RFC6824。

## 一、论文清单

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | Ford, Raiciu, Handley & Bonaventure, *TCP Extensions for Multipath Operation*（RFC 6824 论文体） | 2013 | 644 | [V-cr] |
| 2 | Raiciu et al., *Architectural Guidelines for Multipath TCP Development*（RFC 6181 论文体） | 2011 | 291 | [V-cr] |
| 3 | Paasch? et al. — *Linux 内核实现*（implementation 线） | 2014 | ~300 | [V-cr 边界] |
| 4 | RFC 8684 v1（现行版） | 2020 | 新作 | — |

## 二、逐篇解读

### [1] MPTCP 正典（644 引）——补丁式多宿的 TCP
**贡献**：ADD_ADDR/JOIN 的子流建立+路径管理+耦合拥塞控制。**关系**：对照 SCTP 的"原生多宿"——MPTCP 选择**面向连接的加层**（TCP 选项+中间盒兼容），部署优先哲学。**要点**：L1 5340 篇已析"多宿三哲学"——本文献群补齐第三路径：**应用层多路径**（SCTP=传输层原生、MPTCP=TCP 补丁、QUIC v2=新传输内置）。

### [2] 架构指南（291 引）——设计原则的前置
**贡献**：三条目标（无缝、退化为 TCP、不恶化）——**先立原则后写协议**的规程范本。

### [4] 8684 v1 的增量
0/1/2 位的地址通告语义精化——主路径保持连接 ID 式的稳定锚。

## 三、群体综合与扩展

- **主线**：理论（架构指南）→ 正典（6824）→ 实现（Linux/Apple Siri 案例）→ v1（8684）→ 下一站（QUIC v2 多宿的竞争）。
- **开放问题**：中间盒对选项的剥除率（野外测量）；耦合拥塞控制的异构路径公平。

## 四、实验设计

### 实验 T1-E10：双路径的耦合拥塞公平性
- **假设**：两路径（10Mbps/20ms + 2Mbps/100ms）耦合控制下，MPTCP 在共享瓶颈的聚合吞吐 < 单路径 TCP 的 1.2 倍（不恶化原则）。
- **指标**：聚合吞吐、瓶颈队列；对照：耦合 vs 独立 CC。
- **环境**：本地模拟（mininet 类抽象）；5 种子。

---
**锚点**：L1 [rfc6824-mptcp](../analysis/rfc6824-mptcp.md) · L1 [rfc8684-mptcp-v1](../analysis/rfc8684-mptcp-v1.md) · 档案 #005（SCTP 多宿对照）。
