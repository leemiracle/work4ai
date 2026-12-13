# 主题层索引（T1–T8）

主题域地图的**索引页**：每主题的完整知识（体系叙述 + 速查 + 实验）在各主题文件中，此处只保留定位、摘要与入口链接。复习路线：先读主题文件 A 区建立体系 → B 区速查巩固 → 做对应实验落地。来源标注纪律见文末。

| # | 主题 | 一句话定位 | 深读 | 实验 |
|---|---|---|---|---|
| T1 | TCP 连接管理与可靠性 | 不可靠 IP 上的可靠字节流：握手/挥手/状态机/TIME_WAIT/RST/保活——排错第一现场 | [T1-tcp-connection-management](topics/T1-tcp-connection-management.md) | [labs](../labs/T1-tcp-labs.md) |
| T2 | 拥塞控制与性能 | 从拥塞崩溃到 BBR：AIMD 收敛、Reno→CUBIC→BBR 演进、QoS 与 bufferbloat | [T2-congestion-control-and-performance](topics/T2-congestion-control-and-performance.md) | [labs](../labs/T2-congestion-labs.md) |
| T3 | I/O 模型与高并发服务器 | 五种 I/O 模型→epoll/io_uring→Reactor/线程池→定时器/日志——C10K 的完整解法 | [T3-io-models-and-concurrent-servers](topics/T3-io-models-and-concurrent-servers.md) | [labs](../labs/T3-io-labs.md) |
| T4 | Unix 设计哲学 | 17 条原则、机制/策略分离、组合文化——网络工程的设计品味底座 | [T4-unix-design-philosophy](topics/T4-unix-design-philosophy.md) | [labs](../labs/T4-unix-philosophy-labs.md) |
| T5 | 网络安全 | 密码学工具箱→协议攻击面→零信任架构（四大信任域/七条 tenets/PDP-PEP）→经济惩罚式信任 | [T5-network-security](topics/T5-network-security.md) | [labs](../labs/T5-security-labs.md) |
| T6 | 网络自动化 | CLI→API→SoT→网络即代码：YANG/NETCONF/gNMI、工具栈分层、遥测与流水线 | [T6-network-automation](topics/T6-network-automation.md) | [labs](../labs/T6-automation-labs.md) |
| T7 | P2P 与新型网络协议 | DHT→覆盖网络→Lightning：通道/惩罚/HTLC/洋葱路由/gossip——协议思想博物馆 | [T7-p2p-and-novel-protocols](topics/T7-p2p-and-novel-protocols.md) | [labs](../labs/T7-p2p-labs.md) |
| T8 | 硬件-网络交叉 | 延迟数量级坐标系、摩尔/登纳德兴衰、DMA 与零拷贝、互连谱系——网络性能的物理边界 | [T8-hardware-network-intersection](topics/T8-hardware-network-intersection.md) | [labs](../labs/T8-hardware-labs.md) |

## 主题 ↔ 书籍速查

| 主题 | 主读书笔记 | 次读 |
|---|---|---|
| T1 | 04, 07 | 01, 02, 05, 11 |
| T2 | 04 | 01, 02, 03, 15 |
| T3 | 09, 07, 11 | 08 |
| T4 | 10 | 06, 07, 08, 09, 11 |
| T5 | 12 | 01, 02, 04, 14 |
| T6 | 13 | 05 |
| T7 | 14 | 01, 03 |
| T8 | 15 | 03, 07, 11 |

（书籍笔记全目见 [../README.md](../README.md) 第一~五层索引。）

## 前沿延伸（frontier/ ↔ 主题层映射）

frontier/ 的八条主题读法（见 [decade/README.md](frontier/decade/README.md)）与 T 域的对应锚点——读主题文件遇到"这十年推进到哪了"时按此跳转：

| frontier 主题线 | T 域锚点（各主题文件"前沿延伸"节） |
|---|---|
| 拥塞控制谱系（DCQCN→HPCC→Swift→Starvation；七代版 pcc-hercules） | T2 |
| 可编程数据面（P4 谱系→DUNE） | T4（原则当代重演）/ T6（自动化视角） |
| AI 集群网络（Jupiter→HPN→BST/Dragonfly-Ultra/Meta-100K） | T8 |
| CXL/远端内存（KV-Direct→DirectCXL→Ditto；合流 Mooncake/TraCT/Beluga） | T8 + T3 |
| 自适应流三代（BBA→BOLA→Puffer） | T2（速率与控制论视角） |
| 语义通信（JSAC 专刊五篇） | T7（新型协议样本） |
| 背散射/泛在感知、AoI/实时 | 暂无对应 T 域（回落 books/01 物理层、books/02 排队论） |
| 网络×LLM 全景（LLM for Networking / Networking for LLM / 智能体 / 6G / 量子） | [LLM-x-NETWORKING.md](frontier/LLM-x-NETWORKING.md)（横切各 T 域） |

## 高频跨书"三角形"（复习单元，已链接化）

1. **TIME_WAIT 三角**：[T1](topics/T1-tcp-connection-management.md) 汇合 04(协议为什么)+07(API 怎么办)+11(重启实战)
2. **epoll 三角**：[T3](topics/T3-io-models-and-concurrent-servers.md) 汇合 09(I/O 语义)+07(非阻塞纪律)+11(Reactor 工程化)
3. **拥塞控制三角**：[T2](topics/T2-congestion-control-and-performance.md) 汇合 02(算法演进)+03(公平性/QoS)+04(参数与 ECN)
4. **身份与信任三角**：[T5](topics/T5-network-security.md) 汇合 01/02(密码学)+12(零信任)+14(经济惩罚式信任)
5. **设计原则三角**：[T4](topics/T4-unix-design-philosophy.md) 汇合 10(哲学)+06(SCM_RIGHTS 机制组合)+11(现代综合实践)

## 来源标注纪律（全库统一）

- `[书号]`：知识来自该编号书笔记（01–15）；书籍笔记本身经全量审计与修正（[audits/AUDIT-REPORT.md](../audits/AUDIT-REPORT.md)）。
- `[YYYY·作者]`：成书年代标注——区分历史实现与现行行为（如 [1995·4.4BSD] vs 现代 Linux）。
- `〔延伸〕`：书外知识（现代演进、实验观察）——与书中内容严格区分，防"归属漂移"。
- `〔待核〕`：审计中未能闭合的存疑项——**已全部回书核对**（2026-09-24）：67 处落定为 `〔已核·p.NN〕`（带 PDF 页码引证），5 处合理残留（原书无载或属 PDF 外信息，均已注明原因）。诚实负结果的留档。
