# 近十年（2016–2026）CCF-A 网络顶会顶刊代表性论文目录

> **总计约 126 条**：SIGCOMM 38 + NSDI 35 + INFOCOM 31 + 期刊（ToN/JSAC/TMC）22。
> 检索/核验日期：2026-09-23。
> 检索/核验日期：2026-09-23。筛选纪律：以各会 **best paper / test-of-time / Community Award 名单**为一等筛选器，高被引与主题代表性为二等筛选器；条目经 ACM DL / USENIX / IEEE Xplore 核验，不确定处标注。
> 与本库其他层的关系：经典书层（`knowledge/books/`）提供原理底座；前沿精读层（`papers/`）对其中部分论文已有深度笔记，目录中以【已精读】标注互链。
> **逐篇扩写层（2026-09-23 建设中）**：`decade/<venue>/` 已落盘 140+ 篇独立笔记（每篇目标 ≥2000 汉字：元信息/向外行解释/问题/设计/评估/影响谱系/本库关联），进度与队列见 `decade/_STATUS.md` 与 `decade/PROGRESS.md`。

## 0. CCF-A 网络类 Venue 清单（以 CCF 官方目录为准）

- **会议**：SIGCOMM、NSDI、INFOCOM（网络三大 A 会；跨领域 A 会中的网络论文常出自 SOSP/OSDI/FAST/ATC/MobiCom）
- **期刊**：IEEE/ACM Transactions on Networking（ToN）、IEEE JSAC（专刊制）、IEEE TMC（移动计算）
- 注：MobiCom/MobiHoc 中 MobiCom 亦为 A 类（无线/移动方向），本目录以有线网络+系统为主，移动侧经 INFOCOM/TMC/JSAC 覆盖

## 目录结构（按主题域组织，各节内按年份）

分节文件（已核验入库）：
- SIGCOMM 2016–2026（38 条，🏆BP 14/⏳ToT 6，含 venue 修正）：[_sigcomm-decade.md](_sigcomm-decade.md)
- INFOCOM 2016–2026（31 条，🏅BP 全表 + ToT 追认）：[_infocom-decade.md](_infocom-decade.md)
- 期刊 ToN/JSAC/TMC（22 条 + venue 清单）：[_journals-decade.md](_journals-decade.md)
- NSDI 2016–2026（35 条，🏆 BP 为主 + 训练网络代表作）：[_nsdi-decade.md](_nsdi-decade.md)
- MobiCom 2016–2026（31 条，历届 BP 全收录 + ToT 追认）：[_mobicom-decade.md](_mobicom-decade.md)
- 系统类四会 SOSP/OSDI/FAST/ATC（网络主题 16 条）：[_systems-decade.md](_systems-decade.md)

主题域索引（跨节读法）：
1. 数据中心网络架构与拓扑（Jupiter→Solar→HPN→BST→Dragonfly-Ultra）
2. RDMA 与内核旁路 / 高性能传输（RDMA over Ethernet 系→NCCLX）
3. 可编程数据面（P4 系→DUNE）
4. 拥塞控制与传输协议演进（BBR/DCQCN/PCC 系，见 papers/pcc-hercules-cc.md 七代谱系）
5. 负载均衡与流量工程
6. 网络遥测、测量与诊断
7. 机器学习 × 网络（双向）
8. 大模型训练/推理基础设施（2023 后，见 papers/ 与两份 SYNTHESIS）
9. 边缘计算、移动与无线（AoI/RIS/语义通信/MEC 卸载）
10. 网络安全与隐私测量
11. 确定性网络 / TSN / 时间同步
12. 期刊代表工作（语义通信专刊/微突发 ECN/MEC DRL）
