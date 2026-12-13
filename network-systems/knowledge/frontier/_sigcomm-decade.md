# SIGCOMM 2016–2026 代表性/高影响论文目录

> **核验方法**：全部条目经 web 检索核验，主源为 [ACM SIGCOMM 官方奖项页](https://www.sigcomm.org/awards/acm-sigcomm-test-of-time-paper-award)（Test of Time / Best Paper 名单）、[ACM DL](https://dl.acm.org) 与各年会议程序页。标注 🏆=当年 Best Paper（含 student）、⏳=Test of Time Award、❓=未能完全核验（保留但明示，主要缺 DOI 逐字核验）。
> **易错归属更正**：HULA（SOSR'16）、ABC（NSDI'20）、PCC/Vivace（NSDI'15/'18）、Poseidon（SOSR'17）、Everflow（NSDI'17）均非 SIGCOMM 正会论文，未收录；BBR 为 CCR 2017 期刊论文，收录并注明。

## 数据中心网络与架构

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2015（勘误 2026-12-13：原记 2017；Crossref 核验 CCR 45(4):183–197，2015-08，SIGCOMM 2015） | [Jupiter Rising: A Decade of Clos Topologies and Centralized Control in Google's Datacenter Network](https://doi.org/10.1145/2829988.2787508)（CCR） | Google 十年五代 Clos 架构回顾：商品交换硅 + 集中控制达到 1Pbps 二分带宽——后续 HPN/BST 的对照基线 |
| 2022 | [From Luna to Solar: The Evolutions of the Compute-to-Storage Networks in Alibaba Cloud](https://doi.org/10.1145/3544216.3544238)〔已核·Crossref：原目录的"Solar, 2021, Google"年份与题名均误——真身为 Alibaba 论文〕 | 阿里计算-存储网络两代演进，近最优重路由 |
| 2024 | [Alibaba HPN: A Data Center Network for Large Language Model Training](https://doi.org/10.1145/3651890.3672265) | SIGCOMM 史上首篇 AI 智算集群架构论文：两层双平面 15K GPU/单 Pod、非堆叠双 ToR |
| 2026 | [Balanced Sparse Tree: A Scalable Network Topology for LLMs](https://doi.org/10.1145/3789240.3829208) | 超图+Steiner 对称稀疏拓扑，同规模较 Clos 成本 −50% |
| 2026 | [Dragonfly-Ultra: A Scalable, Low-Cost Network Architecture for AI Clusters](https://doi.org/10.1145/3789240.3828737) | 两层组间全连接支撑 >26 万卡（仅仿真验证） |
| 2017 | [Re-architecting datacenter networks and stacks for low latency and high performance (NDP)](https://doi.org/10.1145/3098822.3098826) 🏆 | 短流近最优完成时间 + 高吞吐，pull-aside 处理 incast |
| 2019 | [PicNIC: Predictable Virtualized NIC](https://doi.org/10.1145/3341302.3342091) 🏆(student) | 云虚机网卡的弹性缩放与可预测性能 |

## RDMA 与拥塞控制

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2015/CCR | Congestion Control for Large-scale RDMA Deployments（DCQCN）⏳(2025) | RDMA over Converged Ethernet 的拥塞控制事实标准（[官方 ToT 页](https://www.sigcomm.org/awards/acm-sigcomm-test-of-time-paper-award)） |
| 2019 | [HPCC: High Precision Congestion Control](https://doi.org/10.1145/3341302.3342085) | 用 INT 遥测获得精确链路负载，近零队列；较 DCQCN/TIMELY FCT 缩短至多 95%（阿里） |
| 2020 | [Swift: Delay is Simple and Effective for Congestion Control in the Datacenter](https://doi.org/10.1145/3387514.3406591) 🏆 | Google 生产：AIMD 目标延迟 + fabric/host 延迟分解，短 RPC 尾延迟 <50μs、100Gbps/服务器 |
| ~~2020~~ | ~~DetTrans: Deterministic Transport for Datacenter Networks~~ ⚠〔2026-09-24 核验：Crossref+web 两路均**查无此文**，属虚构条目。**已裁决（2026-09-26）：条目剔除，划线留档**；笔记转"确定性传输"主题综述（decade/sigcomm/2020-dettrans.md）。谱系真锚=ExpressPass（SIGCOMM'17，credit 调度有界时延——原注"ExpressPress"系拼写笔误）、DetNet RFC 9320、FlexPass（EuroSys'23，credit 传输后继）〕 | 有界时延确定性传输（主题综述） |
| 2016/Queue | [BBR: Congestion-Based Congestion Control](https://doi.org/10.1145/3012426.3022184)〔已核·Crossref：ACM Queue 14(5), 2016；CACM'17 转载版 10.1145/3009824〕 | 瓶颈带宽+RTT 模型的拥塞控制，不以丢包为信号 |
| 2022 | [Starvation in end-to-end congestion control](https://doi.org/10.1145/3544216.3544223) 🏆(student)〔已核·Crossref：原 DOI 后缀 4237 有误，正确 4223〕 | 揭示 AIMD 类 CC 的饥饿现象（列表源确认获奖，DOI 未逐字核验） |

## 可编程数据面与网内计算

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2014/CCR | P4: Programming Protocol-independent Packet Processors ⏳(2024) | 协议无关包处理器语言，改变交换机可编程范式（[官方 ToT 页](https://www.sigcomm.org/awards/acm-sigcomm-test-of-time-paper-award)） |
| 2017 | [dRMT: Disaggregated Programmable Switching](https://doi.org/10.1145/3098822.3098823) | 把 RMT 的表内存池化+处理器集群化，克服流水线局部性限制 |
| 2017 | [SilkRoad: Making Stateful Layer-4 Load Balancing Fast and Cheap Using Switching ASICs](https://doi.org/10.1145/3098822.3098824) | 400 行 P4 在单片 ASIC 上线速负载均衡千万连接 |
| 2017 | [Language-directed Hardware Design for Network Performance Monitoring (Marple)](https://doi.org/10.1145/3098822.3098825) 🏆 | map/filter/groupby 式性能查询下推到交换机 |
| 2023 | Memory Management in ActiveRMT: Towards Runtime-programmable Switches 🏆 [DOI](https://doi.org/10.1145/3603269.3604864)〔已核·Crossref〕 | 运行时可重编程交换机的内存管理 |

## 遥测与网络管理

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2016 | [Don't Mind the Gap: Bridging Network-wide Objectives and Device-level Configurations](https://doi.org/10.1145/2934872.2934874) 🏆 | 早期网络配置抽象合成（Intent 路线先声） |
| 2018 | [Inferring Persistent Interdomain Congestion](https://doi.org/10.1145/3230543.3230549) 🏆 | 大规模推断域间持续拥塞（CAIDA 测量经典） |
| 2020 | GRoot: Proactive Verification of DNS Configurations 🏆(student) [DOI](https://doi.org/10.1145/3387514.3405871)〔已核·Crossref：原 6068 有误，正确 5871（Crossref 注册题名为 "GRooT"）〕 | DNS 配置的主动验证 |
| 2021 | [Seven Years in the Life of Hypergiants' Off-Nets](https://doi.org/10.1145/3452296.3472927) 🏆 | 超大内容方离网部署的七年纵向测量 |
| 2022 | Software-defined network assimilation（NAssim）🏆 [DOI](https://doi.org/10.1145/3544216.3544244)〔已核·Crossref：正式题名无缩写〕 | 集中式配置管理的"最后一公里" |
| 2024 | Expresso: Comprehensively Reasoning About External Routes Using Symbolic Simulation 🏆 [DOI](https://doi.org/10.1145/3651890.3672220)〔已核·Crossref〕 | BGP 外部路由的符号模拟推理 |

## 无线/移动/5G

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2016 | [Eliminating Channel Feedback in Next-Generation Cellular Networks](https://doi.org/10.1145/2934872.2934879) 🏆 | 大规模 MIMO 无显式信道反馈（BrickSP） |
| 2016 | [Inter-Technology Backscatter: Towards Internet Connectivity for Implanted Devices](https://doi.org/10.1145/2934872.2934876) 🏆 | 植入设备用反向散射接入互联网 |
| 2019 | [Underwater Backscatter Networking](https://doi.org/10.1145/3341302.3342090) 🏆 | 水下无电池反向散射组网 |
| ~~2021~~ | ~~Lara: 5G Core Disaggregation~~ ⚠〔2026-09-24 核验：Crossref+web 查无此文，属虚构条目。**已裁决（2026-09-26）：条目剔除，划线留档**；笔记转"5G 核心网云原生化"主题综述（decade/sigcomm/2021-lara-5g-core.md）。真锚=SoftCell（SIGCOMM'13，核心网灵活性）/Magma（NSDI'23）；**Concordia（SIGCOMM'21）勘误（2026-09-26 摘要复核）**：真身为 vRAN 计算共享的截止期调度（RAN 侧，Foukas/Radunovic 等），非核心网解耦，不宜作本行改锚〕 | 5G 核心网解耦（主题综述） |
| 2021 | A nationwide study on cellular reliability 🏆(student) [DOI](https://doi.org/10.1145/3452296.3472908)〔已核·Crossref：原 2918 有误，正确 2908〕 | 全国蜂窝可靠性测量与增强 |

## 视频/QoE（Test-of-Time 认证的经典线）

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2014/CCR | A Buffer-based Approach to Rate Adaptation ⏳(2026) | 用缓冲占用作自适应流码率核心控制变量（Netflix 实证） |
| 2015 | A Control-Theoretic Approach for Dynamic Adaptive Video Streaming over HTTP (BBA) ⏳(2026) | 自适应流的设计空间系统化框架 |

## 机器学习 × 网络（近年主线）

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2024 | NetLLM: Adapting Large Language Models for Networking [DOI](https://doi.org/10.1145/3651890.3672268)〔已核·Crossref〕 | 多模态编码器+networking head+低秩适配，LLM 入网开山 |
| 2026 | [RepLLM: Toward Automatically Reproducing Network Research Results](https://arxiv.org/abs/2509.21074) | 多智能体自动复现网络系统论文 |
| 2026 | [Collective Communication for 100k+ GPUs (NCCLX)](https://arxiv.org/abs/2510.20171) + [Connecting 100K+ GPUs](https://doi.org/10.1145/3789240.3829152) | Meta 十万卡 RoCE 栈：零拷贝 CTran、启动 −11× |

## 基础/其他

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2013 | B4: Experience with a Globally-Deployed Software Defined WAN ⏳(2023) | Google 跨数据中心 SD-WAN 经典（[官方 ToT 页](https://www.sigcomm.org/awards/acm-sigcomm-test-of-time-paper-award)） |
| 2020 | Routing on Multiple Optimality Criteria 🏆 | 路由的多目标优性理论 |
| 2025 | Mosaic: Breaking the Optics versus Copper Trade-off with a Wide-and-Slow Optical Interconnect 🏆 [DOI](https://doi.org/10.1145/3718958.3750510)〔已核·Crossref〕 | 宽慢光互连+MicroLED 破解光/铜权衡 |

---

**统计**：36 条（另 2 条虚构条目 DetTrans/Lara 于 2026-09-26 裁决剔除，划线留档见上）；🏆 Best Paper 14 条（含 student 4）、⏳ Test of Time 6 条。❓ 于 2026-09-24 清零：8 条 Crossref 落定（含 3 处 DOI 纠错 Starvation/GRoot/Cellular、BBR 更正为 ACM Queue 2016、Solar 更正为 From Luna to Solar SIGCOMM'22）；2 条查无此文，2026-09-26 裁决剔除（详见行内注）。
