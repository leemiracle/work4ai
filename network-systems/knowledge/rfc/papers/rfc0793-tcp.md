# RFC 793 · TCP —— 高引论文群解读与实验设计

> 文献层档案 #001（T1 传输域）。检索通道：Crossref(curl) 逐篇核验（`[V-cr]`）+ S2 批量管线补充（`[V-s2]`）。
> RFC 本身被引：**Crossref 1456 次**（`[V-cr]` DOI:10.17487/RFC793）。

## 一、论文清单（按 Crossref 引用量降序）

| # | 论文 | 年份 | 引用 | 通道 |
|---|---|---|---|---|
| 1 | Floyd & Jacobson, *Random Early Detection Gateways for Congestion Avoidance* | 1993 | 4537 | [V-cr] |
| 2 | Jacobson, *Congestion Avoidance and Control* | 1988 | ≈3990（两版本 2347+1642） | [V-cr] |
| 3 | Ha, Rhee & Xu, *CUBIC: A New TCP Congestion Control Algorithm* | 2008 | 1770 | [V-cr] |
| 4 | Mathis, Semke, Mahdavi & Ott, *The Macroscopic Behavior of the TCP Congestion Avoidance Algorithm* | 1997 | 1046 | [V-cr] |
| 5 | Brakmo & Peterson, *TCP Vegas: End-to-End Congestion Avoidance on a Global Internet* | 1995 | 1175 | [V-cr] |
| 6 | Padhye et al., *Modeling TCP Throughput: A Simple Model and its Empirical Validation* | 1998 | 677 | [V-cr] |
| 7 | Cardwell, Cheng, Gunn, Yeganeh & Jacobson, *BBR: Congestion-Based Congestion Control* | 2017 | 552 | [V-cr] |
| 8 | Fall & Floyd, *Simulation-based Comparisons of Tahoe, Reno and SACK TCP* | 1996 | 734 | [V-cr] |
| 9 | Karn & Partridge, *Improving Round-Trip Time Estimates in Reliable Transport Protocols* | 1987 | 58（Crossref 大幅低估 1987 会议文献） | [V-cr] |

## 二、逐篇解读（与 RFC 793 的关系）

### [1] RED 网关（1993·4537 引）——TCP 的网络侧补救
**贡献**：在路由器用随机早期丢弃取代尾部丢尾，配合源端拥塞避免，消除全局同步与缓冲死锁。**与 RFC 793**：793 本身无拥塞控制（L1 解析已述"原罪"）；RED 证明拥塞治理必须两端协同——网络侧主动+793 侧被动。**要点**：丢包作为拥塞信号（in-band signaling）的鼻祖；ECN（RFC 3168）是其逻辑延续——把"丢"升级为"标"。

### [2] Jacobson 1988（≈3990 引）——TCP 的救世文
**贡献**：慢启动+拥塞避免+快速重传三件套，源自 LBL→Berkeley 7 字节崩溃的实战。**与 RFC 793**：事实上为 793 打了最大补丁却未改一个字段——拥塞控制全部在实现层（后由 RFC 1122/5681 追认）。**要点**：AIMD（加性增乘性减）自此成为 793 的"民间协议"；平方根吞吐公式是后续所有建模的基线。

### [3] CUBIC（2008·1770 引）——Linux 缺省的凸函数窗口律
**贡献**：用三次函数替代 AIMD 线性增长，高 BDP 链路友好。**与 RFC 793**：窗口字段语义不变，演化的是增长函数——证明 793 的"窗口框架"足够容纳一切代数。**要点**：窗口演化的"函数可插拔"文化；对照 BBR（无需拥塞窗口的传统）。

### [4] Mathis 1997（1046 引）——平方根律的形式化
**贡献**：`吞吐 ≈ MSS/(RTT·√p)` 的解析模型。**与 RFC 793**：把 793 的 ACK 时钟机制抽象为可预测的数学对象——理论 TCP 的起点。**要点**：模型的适用边界（reno 族）；对 CUBIC/BBR 的失效即新模型的论文生产线。

### [5] TCP Vegas（1995·1175 引）——时延反馈的先知
**贡献**：用 RTT 变化（排队时延增量）而非丢包作拥塞信号。**与 RFC 793**：证明 793 的 RTT 字段（时间戳的前提）可承载整套拥塞哲学。**要点**：与 Reno 的"竞争失配"（Vegas 饿死）；BBR 的 2017 复活验证其直觉。

### [6] Padhye 1998（677 引）——FIM 模型
**贡献**：含超时与受限窗口的改进吞吐模型（三次丢包+超时修正）。**与 RFC 793**：把 793+Reno 的全部路径（含 RTO）纳入公式——工程容量规划的依据。

### [7] BBR（2017·552 引）——模型化拥塞控制的换道
**贡献**：估计瓶颈带宽与最小 RTT（Bdp 模型），不依赖丢包。**与 RFC 793**：颠覆 793 时代的"丢包=拥塞"公理；窗口字段退化为输出而非驱动。**要点**：与非 BBR 流的公平性争议——AIMD 共识的瓦解。

### [8] Fall & Floyd 1996（734 引）——SACK 的实证推动
**贡献**：ns 仿真比较三代 TCP，推动 SACK 标准化（RFC 2018→2883）。**与 RFC 793**：793 的累计 ACK 在多丢场景的恢复低效被量化——选择性确认的立法前奏。

### [9] Karn-Partridge 1987（58 引·严重低估）——RTT 估计的基石
**贡献**：重传二义性与 Karn 算法（重传包不采 RTT 样本+指数退避）。**与 RFC 793**：793 只说"重传"，未解决"哪次发送的回声"——Karn 补上 RTO 的语义闭环（RFC 6298 前身）。

## 三、群体综合与扩展

- **纵向主线**：无拥塞（793 原教旨）→ 端到端补丁（Jacobson）→ 网络协同（RED/ECN）→ 函数替换（Vegas/CUBIC）→ 模型换道（BBR）。793 的**字段框架五十年未动**，全部演化发生在"解释函数"层——**RFC 的骨架稳定性=演化的平台价值**（与 L1 时代报告 I 的"四柱遗产"论互证）。
- **开放问题**：①异构 CC 共存（BBR vs CUBIC 的公平性仍是活跃战场）；②时延信号 vs 丢包信号的融合；③L4S（RFC 9330 线）对 1/p² 的修正边界。
- **扩展方向（本库对接）**：`labs/py/t1-gbn-sr` 与 `t2-reno/rto/bufferbloat` 实验正是该论文群的可执行版本——文献层→实验层的现成映射。

## 四、实验设计（预注册格式·遵守 labs 纪律：远程不可用仅本地 smoke）

### 实验 T1-E1：AIMD 三代（Reno/Tahoe/Vegas）的吞吐-公平性对照
- **假设**：同一瓶颈下 Vegas 与 Reno 共存时，Vegas 吞吐 < 单独运行的 50%（失配假设）。
- **指标**：每流吞吐、公平指数（Jain index）、队列时延。
- **对照**：{Reno,Reno} vs {Reno,Vegas} vs {Vegas,Vegas}，瓶颈 10Mbps/50ms、 buffer=1×BDP 与 4×BDP 两档。
- **种子**：5 个种子×2 档=20 runs；环境：本地 CPU（用户态模拟器）。
- **判读**：Jain<0.7 且 Vegas 占比<30% → 支持失配假设；负结果入档。

### 实验 T1-E2：CUBIC vs Reno 的收敛速度（高 BDP）
- **假设**：RTT=200ms、丢包 1% 时 CUBIC 达 90% 链路利用率的时间 < Reno 的 1/3。
- **方法**：`labs/py/t2-reno` 扩展 CUBIC 窗口函数；指标：t₉₀、稳态吞吐。
- **环境**：本地 CPU。

### 实验 T1-E3：Mathis 公式的实测偏差谱
- **假设**：RTT×√p 乘积模型在 p<1% 时高估吞吐 >15%（未建模超时项）。
- **方法**：扫描 p∈{0.1,0.5,1,2%}×RTT∈{20,100ms}，对比 Padhye FIM 修正。
- **判读**：偏差曲线→两模型适用边界的经验地图。

---
**锚点**：L1 解析 [rfc0793-tcp](../analysis/rfc0793-tcp.md)（原罪与四柱）· 时代报告 [I](../synthesis/era-1969-1989.md) · 实验层 [labs/py](../../../labs/py/README.md)。
