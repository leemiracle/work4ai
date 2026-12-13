# USENIX NSDI 2016–2026 代表性/高影响论文目录

> 核验说明：🏆 来自 [USENIX 官方 best-paper 清单](https://www.usenix.org/conferences/byname/178)（抽样与官网一致）；MegaScale/Minder/Holmes/SimAI/LetFlow/Everflow/BURST 经官网或官方页面逐条核验。诚实缺口：QUIC 测量代表作（Taking a Long Look at QUIC）实为 IMC 2017 而非 NSDI、NVMe-oF 与 HostScope 未核验到可靠 NSDI 条目——均未列入。

| 年份 | 论文 | 一句话贡献 |
|---|---|---|
| 2016 | Passive Wi-Fi 🏆 | 背散射将 Wi-Fi 发射功耗降到 µW 级，低功耗无线里程碑 |
| 2016 | An Industrial-Scale Software Defined Internet Exchange Point 🏆 | 微软 SD-IXP：SDN 首次工业级进入商用 IX 交接点 |
| 2016 | PhyCloak 🏆 | 从通信信号中混淆感知，物理层隐私开创工作 |
| 2017 | mOS: A Reusable Networking Stack for Flow Monitoring Middleboxes 🏆 | 可复用流监控中间件栈，遥测基础设施 |
| 2017 | [Everflow](https://www.microsoft.com/en-us/research/?p=281951)（MSR） | 商用交换机 match-and-mirror 包级遥测 + 引导探测；微软 DC 6 个月生产部署 |
| 2017 | [LetFlow](https://www.usenix.org/node/201517) | flowlet 弹性随机选路：极简且对不对称拓扑鲁棒的 DC 负载均衡 |
| 2017 | Flowtune | flowlet 粒度集中速率分配，数包内收敛取代多 RTT |
| 2017 | 透明压缩数百 PB 图像文件（Facebook）🏆 | 存储网络工业级部署经验 |
| 2018 | NetChain: Scale-Free Sub-RTT Coordination 🏆 | 可编程交换机上的键值协调服务，微秒级 |
| 2018 | Beamer: Stateless Datacenter Load-balancing 🏆 | 连接可迁移的无状态 LB，故障/不对称鲁棒 |
| 2019 | Datacenter RPCs can be General and Fast（eRPC）🏆 | 通用数据中心 RPC 达 µs 级——内核旁路/零拷贝路线代表作 |
| 2019 | Understanding Lifecycle Management Complexity of Datacenter Topologies 🏆 | 微软 DC 拓扑生命周期管理复杂性实证 |
| 2019 | CommunityCellularManager 🏆+Community Award | 规模化社区蜂窝网络，发展中地区真实部署 |
| 2020 | Learning in situ: a randomized experiment in video streaming 🏆 | 生产环境就地随机实验（Puffer/ABR），在线学习部署范式 |
| 2020 | Understanding, Detecting and Localizing Partial Failures in Large System Software 🏆 | 大型系统软件部分故障的检测与定位 |
| 2021 | ATP: In-network Aggregation for Multi-tenant Learning 🏆 | 可编程交换机网内聚合多租户训练梯度 |
| 2021 | Segcache 🏆 | 内存高效的小对象 KV 缓存 |
| 2022 | Packet Order Matters! 🏆 | 刻意延迟重排包序提升应用性能 |
| 2022 | Graham 🏆 | 利用本地时钟性质的分布式时钟同步 |
| 2023 | CausalSim 🏆 | 因果框架无偏 trace 驱动仿真，网络仿真方法论 |
| 2023 | DOTE: Rethinking (Predictive) WAN Traffic Engineering 🏆 | 可学习预测重做 WAN TE（微软） |
| 2023 | Building Flexible, Low-Cost Wireless Access Networks With Magma 🏆 | 开源移动核心网 Magma，广泛真实部署 |
| 2024 | [MegaScale](https://www.usenix.org/conference/nsdi24/presentation/jiang-ziheng)（字节） | >10000 GPU 生产训练系统，175B@12288 GPU MFU 55.2%（被引 251+）——分布式训练网络代表作 |
| 2024 | Sidekick: In-Network Assistance for Secure End-to-End Transport 🏆 | 交换机辅助端到端安全传输 |
| 2024 | Democratizing Direct-to-Cell LEO Satellite Networks 🏆 | 星上直连手机 LEO 网络（实测） |
| 2024 | Autothrottle 🏆 | SLO 导向微服务双层资源管理 |
| 2025 | [Minder](https://www.usenix.org/conference/nsdi25)（字节）【已精读，见 papers/minder-nsdi25.md】 | 万卡训练坏机器检测：3.6 秒报警（人工 500×） |
| 2025 | [Holmes](https://www.usenix.net/conference/nsdi25/technical-sessions)（腾讯） | 通信算子图实时定位 LLM 训练不规则迭代（97.21% 精度/30.3s） |
| 2025 | SimAI（阿里） | 统一 LLM 训练仿真器，98.1% 对齐真实结果（已开源） |
| 2025 | ByteCheckpoint（字节） | 跨框架/并行度的统一 checkpoint 重分片系统 |
| 2025 | NDD: A Decision Diagram for Network Verification 🏆 | 网络验证决策图 |
| 2026 | BURST: Soft-RDMA（[pp.19-34](https://dlnext.acm.org/doi/10.5555/3833220.3833222)） | 用户态软件 RDMA（DPDK+DSA）：400G 线速 98.7%、3.2-6.3× 于内核 RXE、LLM 推理时延降至 TCP 的 25.2% |
| 2026 | OSCAR: O(1)-Step Convergence Congestion Control 🏆 | 一步收敛且可部署的拥塞控制 |
| 2026 | Attack of the Bubbles: Straggler-Resilient Pipeline Parallelism 🏆 | 大模型流水线并行掉队者容错 |
| 2026 | HyperEdge: Edge CDN Infrastructure 🏆 | 成本高效视频流边缘 CDN |
