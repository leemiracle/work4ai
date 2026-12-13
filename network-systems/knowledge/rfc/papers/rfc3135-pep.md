# RFC 3135 · PEP —— 高引论文群解读与实验设计

> 文献层档案 #011（T1-4 批次）。通道：Crossref `[V-cr]`。RFC 本身被引：**291** [V-cr] DOI:10.17487/RFC3135。

## 一、论文清单

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | Border et al., *Performance Enhancing Proxies*（RFC 3135 论文体） | 2001 | 291 | [V-cr] |
| 2 | *On TCP performance enhancing proxies in a wireless environment* | 2008 | 30 | [V-cr] |
| 3 | RFC 793（被代理篡改的母体） | 1981 | 1456 | [V-cr] |
| 4 | Jacobson 1988（被 PEP"帮助"的拥塞控制） | 1988 | ≈3990 | [V-cr]（档案 #001 复用） |

## 二、逐篇解读

### [1] RFC 3135 论文体（291 引）——中间盒补丁的百科全书
**贡献**：PEP 的分类学——TCP ACK 控制/ACK 拦截/TCP 头压缩/本地重传/隧道分裂。**关系**：L1 已详——中间盒在协议**外**打的补丁——"帮 TCP 但害 TCP"的自反性工程。**要点**：引用分布极广（卫星/无线/移动/卫星通信各领域）——**跨界引用是问题普遍性的信号**。

### [2] 无线 PEP（30 引）——场景深化
无线高误码（非拥塞丢包）下 PEP 的本地重传收益。**要点**：PEP 的问题定义=TCP 混淆丢包原因（拥塞 vs 链路误码）——QUIC/RACK 的信号改良部分取代了该场景的 PEP 需求。

## 三、群体综合与扩展

- **主线**：TCP 端到端假设太强 → PEP 生态在协议外疯长 → PEP 成为协议僵化的共犯（加密/新选项被 PEP 拦截）→ 部署加密（TLS/QUIC）反过来杀死 PEP。**中间盒的自毁循环**。
- **开放问题**：QUIC 加密下卫星通信的性能依赖新方案（代理不可见 QUIC 内容）。

## 四、实验设计

### 实验 T1-E15：分裂代理 vs 端到端的 RTT 敏感性
- **假设**：地面-卫星双段路径（RTT=550ms）中 PEP 分裂后短 RTT 段的 cwnd 收敛速度 > 端到端 10×。
- **方法**：模拟器对比端到端 vs 分裂（地面段 RTT=20ms）的稳态吞吐与收敛时间。
- **判读**：分裂方案收敛时间 < 端到端 15% 即支持。

---
**锚点**：L1 [rfc3135-performance-enhancing-proxies](../analysis/rfc3135-performance-enhancing-proxies.md) · 专题 [tcp-patch-archaeology §四](../synthesis/tcp-patch-archaeology.md)（失败博物馆中的"生态外补丁"）。
