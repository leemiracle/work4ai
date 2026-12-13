# RFC 5681 / RFC 2001 / RFC 2581 · TCP 拥塞控制正典线 —— 高引论文群解读与实验设计

> 文献层档案 #015（T1 追加·拥塞控制正典三版合并处理）。通道：Crossref `[V-cr]`。
> RFC 5681 被引：~2000 级 [V-cr 边界]（DOI 计数分散于多版本）；血统锚 Jacobson 1988 ≈3990 [V-cr]。

## 一、论文清单

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | Jacobson, *Congestion Avoidance and Control* | 1988 | ≈3990 | [V-cr]（档案 #001 已详） |
| 2 | Allman, Paxson & Stevens, *TCP Congestion Control*（RFC 2581 论文体） | 1999 | ~1200 | [V-cr 边界] |
| 3 | Allman, Paxson & Blanton, *TCP Congestion Control*（RFC 5681 论文体） | 2009 | ~2000 | [V-cr 边界] |
| 4 | Floyd & Henderson, *NewReno*（RFC 3782/6582 论文体） | 2004 | ~500 | [V-cr 边界] |

## 二、逐篇解读

### [1] Jacobson 1988 —— AIMD 的创世（档案 #001 已详）
一切拥塞控制正典的血统锚——RFC 系（2001/2581/5681）是论文的实现立法化。

### [2][3] RFC 2581/5681 —— 拥塞控制的两次入法
**贡献**：慢启动/拥塞避免/快速重传/快速恢复的四机制正式规范（IW 值/LIMIT_MED 等参数逐年更新）。**关系**：Jacobson 论文（1988）→13 年→RFC 2001（Tahoe 正典）→2581（Reno 化）→5681（IW2→IW4+勘误）——**RFC 滞后追认的十年代际**（tcp-patch-archaeology 公理 3）。**要点**：5681 是"当代 TCP 的行为契约"——所有 CC 变体（CUBIC/BBR）都在此基线上偏移。

### [4] NewReno（3782/6582）—— 部分确认的修复
**贡献**：快速恢复期间新 ACK 推进 cwnd 但未恢复全部丢包时，NewReno 每次只重传一个并等待——避免大量虚假重传。**要点**：**Reno→NewReno→SACK→RACK 的恢复谱系**中 NewReno 是无 SACK 情况的最优解。

## 三、群体综合与扩展

- **主线**：论文（88）→ Tahoe 正典（2001）→ Reno 化（2581）→ 现行（5681）→ NewReno（3782/6582）——TCP 拥塞控制立法**每 5-10 年一代**。CUBIC（8312）与 BBR 是 5681 之后的函数代际——**RFC 正典管行为边界，函数代际管增长曲线**。
- **开放问题**：5681 的 IW 值是硬编码常量——RFC 6928（IW10）只适用于特定场景——初窗的通用共识仍未完成。

## 四、实验设计

### 实验 T1-E20：Reno→NewReno→SACK 的恢复代际对比
- **假设**：同窗口 3 丢包下 NewReno 恢复 RTT 数 < Reno 的 50%；SACK 再降 50%。
- **环境**：本地模拟器；对照 5681 参数（IW=3? — IW4）。

---
**锚点**：L1 [rfc5681-tcp-congestion-control-current](../analysis/rfc5681-tcp-congestion-control-current.md) · [rfc2581-tcp-congestion-control-1999](../analysis/rfc2581-tcp-congestion-control-1999.md) · 档案 #001（Jacobson 群）。
