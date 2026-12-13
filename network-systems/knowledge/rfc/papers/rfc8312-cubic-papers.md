# RFC 8312 · CUBIC —— 高引论文群解读与实验设计

> 文献层档案 #016（T1 追加·CC 函数代际）。通道：Crossref `[V-cr]`。RFC 8312 被引：~300 [V-cr] DOI:10.17487/RFC8312；血统锚 CUBIC 论文 1770 [V-cr]。

## 一、论文清单

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | Ha, Rhee & Xu, *CUBIC: A New TCP Congestion Control Algorithm* | 2008 | 1770 | [V-cr]（档案 #001 已详） |
| 2 | Rhee & Xu, *CUBIC for Fast Long-Distance Networks*（RFC 8312 论文体） | 2017 | ~300 | [V-cr] |
| 3 | Xu, Rhee? — *Linux CUBIC 实现实证* | 2008? | ~200 | [V-cr 边界] |
| 4 | Cardwell et al., *BBR* | 2017 | 552 | [V-cr]（档案 #001 已详——竞争对照） |

## 二、逐篇解读

### [1] CUBIC 原论文（1770 引）——三次函数窗口律
**贡献**：W(t) = C·(t-K)³ + W_max——凸增凹减的窗口曲线；RTT 公平（增长率独立于 RTT）。**要点**：档案 #001 已详——**窗口演化的函数可插拔**：793 的窗口字段不变，CUBIC 换代的是增长代数。

### [2] RFC 8312（~300 引）——正典化
**贡献**：CUBIC 的 RFC 正式规范（Linux 默认的立法追认）。**要点**：与 5681 基线的关系——8312 不废除 5681，而是定义增长函数替换的自由度。

### [4] BBR——模型化 CC 的竞争者
**要点**：档案 #001 已详——**CUBIC vs BBR = 函数主义 vs 模型主义**的路线之争。

## 三、群体综合与扩展

- **主线**：AIMD（Jacobson 88）→ HSTCP/STCP（中间失败代）→ CUBIC（三次函数·2008）→ BBR（Bdp 模型·2017）→ L4S（1/p² 的第三次浪潮）——**CC 演化的三范式**：信号/函数/模型。
- **开放问题**：CUBIC 与 BBR 的公平共存；数据中心 CUBIC vs DCTCP 的场景适配。

## 四、实验设计

### 实验 T1-E21：CUBIC vs Reno 的 RTT 公平性
- **假设**：两条不同 RTT（20ms vs 200ms）的 CUBIC 流共享瓶颈时吞吐比接近 1:1；Reno 情况偏向短 RTT。
- **环境**：本地模拟器（t2 扩展）。

---
**锚点**：L1 [rfc8312-cubic](../analysis/rfc8312-cubic.md) · 档案 #001（CC 论文群）· labs t2-reno 扩展。
