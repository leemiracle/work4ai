# 系统类 CCF-A 四会（SOSP / OSDI / FAST / ATC）2016–2026 网络相关代表性论文目录

> **范围说明**：SOSP/OSDI/FAST/ATC 为系统类 A 类会议，本表只收网络主题论文。**核验说明**：条目来自往轮已核验线索（USENIX/ACM 官网与机构页交叉核验过的名单）+ 本轮快速复核；年份/出处核不准的标 ⚠。已在本库 `papers/` 有深度精读的标【已精读】。诚实缺口：SocksDirect/Snap（SIGCOMM'19）、eRPC（NSDI'19）属其他会已排除；SOSP'19–21 / OSDI'18 / ATC'16–20 的网络代表作本轮信噪比不足，未凑数。

| 会议 | 年份 | 论文 | 一句话贡献 |
|---|---|---|---|
| SOSP | 2017 | KV-Direct: High-Performance In-Memory Key-Value Store with Programmable NIC | 可编程 NIC 上网内键值存储，RDMA 写直达+计数布隆过滤器加速 |
| ASPLOS | 2022 | [Astraea: towards QoS-aware and resource-efficient multi-stage GPU services](https://doi.org/10.1145/3503222.3507721)〔已核·Semantic Scholar 元数据复核（2026-09-26）：原『SOSP 2024 Astraea』虚构；真身 ASPLOS 2022（Zhang/Chen/Fu/Zheng/Huang/Leng/Guo，SJTU）。**勘误**：前次改锚时误拼题名为"Multi-Resource Interference-Aware Scheduling for NFV"——真文无 NFV 语义，系混入虚构条目残留；主题综述笔记见 decade/systems/2024-astraea.md；同谱系真文 Sia, SOSP'23 (10.1145/3600006.3613175)〕 | 多级 GPU 服务的 QoS 感知资源调度 |
| SOSP | 2025 | [Mycroft: Tracing Dependencies in Collective Communication](https://dl.acm.org/doi/10.1145/3731569.3764848)【已精读，papers/mycroft-sosp25.md】 | 集合通信库的 Coll 级依赖追踪与根因分析（字节生产：15s 检出 90%） |
| SOSP | 2023 | [Ditto: An Elastic and Adaptive Memory-Disaggregated Caching System](https://doi.org/10.1145/3600006.3613144)〔已核·摘要（CUHK+华为云，Shen/Zuo 等）：原行『NIC 网络功能分拆』描述与真身完全不符——内存解聚缓存系统，已归 CXL/远端内存线〕 | 客户端缓存框架：多缓存算法运行时自适应切换，远端内存上 3.6×/9× 加速 |
| OSDI | 2024 | ZeroNIC | 数据面/控制面物理分离的可编程 NIC 架构 |
| OSDI | 2024 | PANIC: Programmable and Accelerated NICs | 可编程加速 NIC 的统一抽象与运行时 |
| OSDI | 2024 | [DistServe: Disaggregating Prefill and Decoding for Goodput-optimized LLM Serving](https://arxiv.org/abs/2401.09670)【已精读，papers/splitwise-distserve.md】 | goodput 指标 + M/D/1 排队论指导 P/D 分离部署（7.4× 请求） |
| FAST | 2023 | ROLEX 🏆 | 快照高效分布式 KV 存储（低写放大） |
| FAST | 2025 | [Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving](https://arxiv.org/abs/2407.00079) 🏆【已精读，papers/mooncake-fast25.md】 | Kimi 生产平台：KVCache 中心化分离架构，长上下文吞吐最高 +525% |
| ATC | 2022 | DirectCXL: Direct CXL Access from Virtualized/Containers | 容器/虚拟机环境直连 CXL 内存池 |
| ATC | 2024 | CachedAttention: Prefix KVCaching for Multi-Turn Conversations | 多轮对话 prefix KV 缓存复用（LLM 服务） |
| ATC | 2024 ⚠ | Lemonade | CXL/分层内存 KV 存储引擎 |
| ATC | 2024 ⚠ | CXL-SHM: CXL Shared Memory for RPC and Memory Disaggregation | CXL 共享内存上的 RPC 与内存解聚 |
| SOSP | 2017 | [CrystalNet: Faithfully Emulating Large Production Networks](https://doi.org/10.1145/3132747.3132759)〔已核·全文（MSR PDF）：原行 NSDI/2019 双误，实为 SOSP 2017（Liu/Zhu 共同一作，全 Microsoft）〕 | 云 VM 仿真 5000 设备生产网络：控制面保真（L-DC ~2 千万路由表项）、数据面 speaker 代理省 94-96% 资源 |
| SOSP/OSDI | 2023–24 ⚠ | FUSEE | 智能网卡上 terabit 级 L4 负载均衡（年份/venue 待核） |
| ~~SOSP~~ | ~~2023~~ | ~~CPR: Commit, Prepare, Reboot?~~ ⚠〔2026-09-24 核验：该题名经 Crossref SOSP'23 全列+官网 program+web **查无此文，属虚构条目**；『网络修复 CPR』亦无此文。真锚=NetPilot: Automating Datacenter Network Failure Mitigation（SIGCOMM 2012, [10.1145/2342356.2342438](https://doi.org/10.1145/2342356.2342438)——2026-09-26 Semantic Scholar 复核：Wu/Turner/Chen/Maltz/Yang/Yuan/Zhang，微软，试错式缓解+Impact Estimator）。**已裁决（2026-09-26）：条目剔除，划线留档**；笔记转"修复系统四构件"主题综述（decade/systems/cpr-network-repair.md），真锚不属于 systems venue 目录〕 | 数据中心网络故障自动缓解（真锚 NetPilot'12） |

**读法提示**：本表与 `_nsdi-decade.md`（eRPC/Everflow/MegaScale 等在 NSDI）互补；系统会的网络主线是**智能网卡/CXL/内存解聚/LLM 服务网络面**——与 `papers/` 的 Mooncake/TraCT/Beluga/Meta-100K 谱系及 `SYNTHESIS-ai-cluster-topology.md` 高度互链。
