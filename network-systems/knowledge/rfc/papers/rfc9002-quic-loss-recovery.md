# RFC 9002 · QUIC 丢包恢复与拥塞控制 —— 高引论文群解读与实验设计

> 文献层档案 #014（T1-4 批次）。通道：Crossref `[V-cr]`。RFC 本身被引：**117** [V-cr] DOI:10.17487/RFC9002。

## 一、论文清单

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | RFC 9002 本身（QUIC 丢包恢复册） | 2021 | 117 | [V-cr] |
| 2 | Langley et al., *The QUIC Transport Protocol*（Google QUIC 正典） | 2017 | 770 | [V-cr]（档案 #002 复用） |
| 3 | RFC 5681 / RFC 6298（TCP 拥塞控制与 RTO 的被适配正典） | 2009/2011 | ~2000（L1 已述） | [V-cr 边界] |
| 4 | RFC 8985 RACK-TLP（QUIC 丢包检测的 TCP 前代） | 2021 | 新作 | — |

## 二、逐篇解读

### [1] RFC 9002（117 引）——TCP 恢复机制的 QUIC 重实现
**贡献**：丢包检测的 QUIC 化——**单调递增包号**（消除重传二义性→Karn 算法作废）、ACK frame 的 SACK 块原生支持、时间阈值默认（RACK 思想的直接内建）。**关系**：L1 已详——**TCP 补丁的总账本**：SACK（2018）+RACK（8985）+黑盒检测（无 ACK 也可判定）一体化。**要点**：为什么 QUIC 不用 DUPACK 计数？——TCP 三次 DUPACK 的经验阈值在加密+更频繁 SACK 的环境下失效，**时间驱动是唯一通用解**。

### [4] RACK-TLP（8985）——TCP 内部最后一补 → QUIC 内建
**关系**：8985 是 TCP 侧 RACK 的立法；9002 是同思想的 QUIC 原生——**一个思想的两代实现**：先在旧协议打补丁验证 → 再在新协议内建。

## 三、群体综合与扩展

- **主线**：TCP 恢复演化（累计 ACK→SACK→RACK）→ QUIC 一站式内建——补丁→ 默认值的完整弧线（tcp-patch-archaeology §六"QUIC 总账本"的丢包面）。
- **开放问题**：QUIC 无内核 TCP 的 ECN 反馈积累（L4S 适配进行中）；BBRv3 在 QUIC 上的部署正在追赶 TCP。

## 四、实验设计

### 实验 T1-E18：单调包号 vs 重传同号的 RTT 样本质量
- **假设**：QUIC 式单调包号下 RTO 的样本方差 < TCP 重传同号的 50%。
- **方法**：模拟两种包号方案（同丢包率 p=2%），统计 RTO 分布。

### 实验 T1-E19：时间阈值 vs DUPACK 阈值的乱序鲁棒性
- **假设**：乱序注入 1-3 包时时间阈值的假重传率 < 3-DUPACK 的 40%。
- **环境**：本地模拟器；5 种子×p∈{0.5,1,2%}。

---
**锚点**：L1 [rfc9002-quic-loss-recovery](../analysis/rfc9002-quic-loss-recovery.md) · 档案 #002（QUIC 群）· 专题 [tcp-patch-archaeology](../synthesis/tcp-patch-archaeology.md)（总账本）。
