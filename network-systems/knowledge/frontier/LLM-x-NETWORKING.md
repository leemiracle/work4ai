# 网络 × 大模型（LLM）前沿研究论文集（2024–2026）

> 检索日期：2026-09-23（网络检索 + 会议官网核验；本会话 arXiv MCP 检索接口异常，arXiv 条目经网页版核验）。
> 本文档按「LLM for Networking / Networking for LLM / 智能体网络 / 智算网络架构 / 无线与6G / 量子网络 / 综述」组织，每条给出出处与一句话贡献，标注【精读候选】的为该方向代表作。

## 一、LLM for Networking（用 LLM 优化网络）

| 论文 | 出处 | 贡献 |
|---|---|---|
| **Large Language Models for Networking: Workflow, Advances and Challenges**【精读候选·总览】 | [arXiv:2404.12901](https://ar5iv.arxiv.org/html/2404.12901) | 提出 LLMN 六阶段工作流（任务定义→数据表示→提示工程→模型进化→工具集成→验证），按网络设计/配置/诊断/安全四域综述，并给出六大挑战（智能规划、多模态理解、网络专用 LLM、自主工具使用、可靠性安全、效率实时性） |
| **MeshAgent: Enabling Reliable Network Management with LLMs**【已精读（摘要级，全文待核验），见 papers/meshagent-sigmetrics26.md】 | SIGMETRICS 2026 摘要版（DOI 10.1145/3801489.3806880）；期刊版 [PACM MACS 9(3) Art.52, DOI 10.1145/3771567](https://dl.acm.org/doi/10.1145/3771567)（UMD + MSR + AWS） | 从样本查询提取领域不变量编码为约束，同时引导 LLM 生成与校验（替代数据密集微调）；准确率 >95%、配微调 agent 达 100%、较基线 +26%；显式弃答机制；与 NetLLM 构成"约束引导 vs 低秩适配"两路线 |
| **Proteus（SIGCOMM'20）→ Hercules（LANMAN'24）→ GenCC（2026）**【谱系已精读，见 papers/proteus-sigcomm20.md 与 papers/pcc-hercules-cc.md】 | Proteus: [DOI 10.1145/3387514.3405891](https://dl.acm.org/doi/10.1145/3387514.3405891)（Tong Meng, Neta Rozen Schiff, Godfrey, Schapira） | 同一作者（Rozen Schiff）的三级跳研究纲领：PCC 效用框架上首个可靠 scavenger CC（延迟偏差作竞争信号、scavenger/primary/hybrid 效用谱实时调优先级）→ Hercules 多连接异构需求（回应 Proteus 的混跑均衡缺口）→ GenCC 用 LLM 生成效用函数；PCC-Uspace 仓库默认实现即 Proteus 架构 |
| **AI-Native Network Controller (AI-NNC)** | [arXiv:2606.20565](https://arxiv.org/abs/2606.20565) | 安全 agentic 控制框架：三平面架构（控制/注册/数据，ZMQ+Redis），AI 代理只经校验过的控制应用下发命令；面向 6G 多域（RAN/光传/核心网） |
| **RepLLM: Toward Automatically Reproducing Network Research Results**【已精读，见 papers/repllm-sigcomm26.md】 | [arXiv:2509.21074](https://arxiv.org/abs/2509.21074)，SIGCOMM 2026（厦大+上交+北邮+清华） | 多智能体复现网络系统论文（CPA 解析/ADA 架构/CGA schema-first 代码生成/ARA 沙箱修复）；7/7 可运行+真实数据集，token 效率 ~9.4× 于裸 Claude Code，端到端 82–138 分钟（含人工修复 23–93min）；批判：跨裁判语义分 6.18 实际低于 Claude Code medium 的 6.34——优势在数据加载保真/token/稳定性；复现危机数字：SIGCOMM/NSDI 开源率仅 38.95%/37.37% |
| **Agora: A Scalable Communication Protocol for Networks of LLMs**【智能体网络·精读候选】 | [arXiv:2410.11905](https://arxiv.org/pdf/2410.11905)（牛津） | LLM 互连元协议：直面「智能体通信三难困境」（多功能/效率/可移植），常规流量走高效例程、长尾走自然语言、高频模式由智能体自主协商协议 |

| **NetLLM: Adapting Large Language Models for Networking**【已精读，见 papers/netllm-sigcomm24.md】 | [arXiv:2402.02338](https://arxiv.org/html/2402.02338)，SIGCOMM 2024 | 最早把 LLM 适配到网络任务的框架之一：多模态编码器（复用 GNN/ViT/1D-CNN）+ networking head（构造性保证输出合法）+ DD-LRNA 低秩适配（LLM 冻结，0.31% 可训参数）；VP/ABR/CJS 提升 10.1–41.3%，GENET 泛化场景胜 MPC（预训练知识是泛化根源）；正式版仅三任务 |
| **Trailblazer: LLMs as Generalist Policies for Network Optimization** | arXiv 2025 | LLM 作"通才策略"：NIOKA 输入输出知识对齐 + APC 自适应协作（简单流量走规则、困难流量走 LLM，控制延迟 345ms→61ms）；ABR QoE +14.5–36.6%，已在抖音 15 万用户部署；关键洞见：0.5–1B 参数即够用、预训练知识是泛化根源 |
- **OpsHarness: From General Agents to RCA Experts**【已精读，见 papers/opsharness-rca.md】 | [arXiv:2608.25661](https://arxiv.org/html/2608.25661)（CUHK+字节） | 自进化 RCA harness：复用通用 agent（裸 Codex 44.9% 实胜专用 RCA-Agent 31.8%，同骨干）+ 外部 harness 沉淀诊断经验（idea-card + 双门验证）；59.0% top-1 = 冷启动 +5.3 + 自进化 +17.6 分；no-verify 消融显示双门是命门（无门先升后崩）。 |
- **TENT: A Declarative Slice Spraying Engine**【已精读，见 papers/tent-elephant-spray.md】 | [arXiv:2604.00368](https://arxiv.org/abs/2604.00368)（清华+Mooncake 团队，已开源进 kvcache-ai 生态） | 对 Mooncake TE 的自我批判（命令式早绑定/状态盲分条/每月 382 起生产故障）；声明式意图 + 64KB 切片喷雾 + "绝对偏移单边写"实现乱序容忍免 CPU 重排；1.36× vs Mooncake TE（纯传输层收益）、RL 权重更新 −20~26%、生产千卡 5000 万 token/min；与 ARK 构成整流预留 vs 切片喷雾双路线。
| **已核验补录（第二批核验，2026-09-23）**：

- **ARK**【已精读（摘要级），见 papers/ark-sigcomm26.md】 — [SIGCOMM 2026, DOI 10.1145/3789240.3828750](https://dl.acm.org/doi/10.1145/3789240.3828750)（全名 ...Avoiding Routing Collisions for KV Cache Transfer...）：分离式推理中 KV Cache 传输为巨型象流，无状态 ECMP 哈希冲突致 spine 过载；核心洞察"象流长寿命使协调成本可摊销"——协调发送方选源端口使哈希分散到不同 spine（不改交换机）；FCT mean/P95 −27.3%/−34.0%、TTFT −12.9%（up to 口径，包级仿真）。正面竞品：**TENT**（arXiv:2604.00368，Mooncake 团队，象流切片喷雾+链路质量动态路由，H800 生产 1.36× vs Mooncake TE）——下一批精读候选。
- **ChatGosen** — [IWQoS 2026](https://doi.org/10.1109/IWQoS70441.2026.11661280)（东北大学）：语义-计算解耦的配置合成——LLM 只做意图推理/分解/生成，OSPF/BGP 等协议参数由确定性模块经厂商无关 IR 解析；Topology Zoo 64 路由器单意图 100% 正确、多意图 >85%。
- **PlanetServe** — [NSDI 2026, arXiv:2504.20101](https://arxiv.org/abs/2504.20101)（UCSC）：去中心化 LLM 服务 overlay 首项系统研究（overlay 组织/通信隐私/转发/质量管理）；较无转发基线延迟 −50%+。
- **Connex** — SIGCOMM 2026, DOI 10.1145/3789240.3829200, pp.46–59：动态 LLM serving 的端点移动性原语。
- **INT-LLM**（ICIC 2025）与 **LLM-based Agentic Framework for Accessible Network Control**（SIGMETRICS PER 2025，NL→YANG→SONiC）：注意——原趋势报告所称「Intent-LLM（意图→Python）」经多轮检索无法溯源，疑为误名，以上两篇为已核验替代。
- **PINC** — [SFU UGRS](https://journals.lib.sfu.ca/index.php/ugrs/article/view/7756)：⚠️ 本科研讨出版物而非顶会：微调 P4 专用 LLM + 编译验证，可编译率 80–98%（裸模型 10–36%）。
- **ComLLM** — [arXiv:2604.07148](https://arxiv.org/abs/2604.07148)：主题修正——实为 MEC 任务卸载（GRPO + Look-Ahead 协同仿真，零样本拓扑可扩展），非"无线语义智能体"。
- **量子网络代表论文**（IEEE Network 40(4) 2026 QCN 专刊，[编者按](https://ieeexplore.ieee.org/document/11611432)）：① Quantum-Safe Scalable Networks（SDN 化 QKD 密钥管理 vKMS+QuSeC，[DOI 10.1109/MNET.2025.3636584](https://ieeexplore.ieee.org/document/11299406)）；② Quantum Internet Architecture（纠缠分组交换 ebits+量子寻址，[IEEE 11322738](https://ieeexplore.ieee.org/document/11322738)）；③ QKD in a packet-switched network（经典-量子混合帧，[arXiv:2302.14005](https://arxiv.org/html/2302.14005)，Cisco）。

## 二、Networking for LLM（为 LLM 优化网络）

### 2.1 大规模训练网络

| 论文 | 出处 | 贡献 |
|---|---|---|
| **Balanced Sparse Tree (BST)**【已精读，见 papers/bst-sigcomm26.md】 | [SIGCOMM 2026](https://dlnext.acm.org/doi/10.1145/3789240.3829208)（华为 + 上交） | 基于超图理论与 Steiner 系统的三层对称稀疏拓扑，度-直径逼近二部双正则图的 Moore 界；同规模较 Clos 成本 -50%，集合通信 +3.9–11.8%，较 SOTA 拓扑 +13.4%；容错主要靠 DiffR 路由（≤4–5% 链路失效）；作者自认大规模全面对比仍是未来工作 |
| **Connecting 100K+ GPUs: Building the Communication Stack for Large-Scale LLM Training**【已精读，见 papers/meta-100k-ncclx.md】 | [SIGCOMM 2026](https://dl.acm.org/doi/10.1145/3789240.3829152)（Meta） | 全球最大 RoCE fabric 之一（>10 万 GPU、多楼栋 7×/15×/30× 延迟分层）；急切进程组创建 + O(N) 拓扑发现使启动时间 -11×，按需资源分配省 2× GPU 内存，动态 QP 负载均衡解决 MoE all-to-all 突发热点 |
| **NCCLX: Collective Communication for 100k+ GPUs** | [arXiv:2510.20171](https://www.emergentmind.com/papers/2510.20171)（Meta） | 主机驱动零拷贝集合通信栈（CTran 传输层直连 RDMA 用户缓冲、不占 SM），三类执行 API 覆盖训练到 MoE 推理，Llama4 上验证 |
| **Towards Network Infrastructure Research for the Era of LLMs**（HPN + Crux）【精读候选·工业实践】 | [《计算机研究与发展》/CCF](https://crad.ict.ac.cn/en/article/doi/10.7544/issn1000-1239.202440576)（阿里云） | LLM 训练流量三挑战（负载均衡/多任务通信争抢/故障敏感）；HPN 双平面双 ToR 架构支撑单 Pod 1.5 万 GPU，Crux 通信感知调度提升 GPU 利用率至多 23%，已上线 8 个月+ |
| **HPN 7.0: Alibaba's Data Center Network for Large Model Training**【已精读，见 papers/hpn7-sigcomm24.md】 | [SIGCOMM 2024, DOI 10.1145/3651890.3672265](https://dl.acm.org/doi/10.1145/3651890.3672265) | "双上联+多轨+双平面"两层架构单 Pod 15K GPU（等价传统三层 Clos）；非堆叠双 ToR 根除单点故障（堆叠双 ToR 占传统严重故障 40%+ 的教训）；9 网卡/rail 设计每 GPU 专享 400G RDMA；学术扩展版含 Crux 调度（GPU 利用率 +23%） |
| **Dragonfly-Ultra / Delphinus / 链路级无损评测**【Ultra 已精读，见 papers/dragonfly-ultra-sigcomm26ws.md】 | SIGCOMM 2026 正会 pp.1981–1987, [DOI 10.1145/3789240.3828737](https://dl.acm.org/doi/10.1145/3789240.3828737)（中国移动+北大） | 两层组间全连接支撑 >26 万 GPU，成本 82%/功耗 81%（vs 三层 Clos，模型外推）；4K 节点仿真：AllReduce −18.8%/All-to-All −39.2% vs Clos，−27.9%/−62.1% vs Dragonfly+；三层机制（双水线自适应路由/虚拟链路死锁规避/统一亲和编排）；⚠️ 四路线中唯一无物理实验验证；同批另有 Delphinus 故障检测与无损机制实测（NAIC/MOSAIC WS） |

**可靠性/可观测性子方向（训练网络运维）**：

- **Minder: Faulty Machine Detection for Large-scale Distributed Model Training**【已精读，见 papers/minder-nsdi25.md】 — [NSDI 2025, arXiv:2411.01791](https://arxiv.org/abs/2411.01791)（清华+字节，Mycroft 同组前置作）：机器级相似性（3D 并行均衡→"离群=坏"）+ 独立 LSTM-VAE 去噪 + 指标优先级决策树；平均 3.6 秒报警（人工 500×）、precision 0.904；七个月实证：硬件 55.8%/ECC 38.9% 独大、无单一指标保证指示故障；与 Mycroft/C4 构成"检测→定位→优化"三件套。
- **Mycroft: Tracing Dependencies in Collective Communication**【已精读，见 papers/mycroft-sosp25.md】 — [SOSP 2025](https://dl.acm.org/doi/10.1145/3731569.3764848)（CUHK+字节，arXiv:2509.03018）：CCL 黑盒打开器——NCCL 源码插桩记"状态不记事件"（chunk 三计数 GPU_ready/transmitted/done），每 DP 组采样 1-10 rank 常开监控；字节生产 6 个月+：Coll 级问题检出 100%、15s 内检出 90%、20s 内定位 60% 根因。
- 相关：XPUTimer（千卡+集群 LLM 训练异常诊断，arXiv:2502.05413）、C4（实时异常检测与通信优化，HPCA 2025，阿里）。

### 2.2 分布式推理网络与 KV Cache

| 论文 | 出处 | 贡献 |
|---|---|---|
| **Mooncake: A KVCache-Centric Disaggregated Architecture for LLM Serving**【精读候选·FAST'25 最佳论文】 | [FAST 2025 Best Paper](https://arxiv.org/abs/2407.00079)（清华+月之暗面） | Kimi 生产平台的 KVCache 中心化分离架构：prefill/decode 集群解耦 + CPU/DRAM/SSD 分级 KV 池；缓存感知调度 + 早拒绝策略 + 分块流水并行（CPP）/逐层 prefill；长上下文吞吐最高 +525%，生产承载 +75% 请求；Transfer Engine 支持 RDMA/CXL/NVMe-oF，已进 PyTorch 生态 |
| **TraCT: Disaggregated LLM Serving with CXL Shared Memory KV Cache**【已精读，见 papers/tract-cxl-kv.md】 | [arXiv:2512.18194](https://ar5iv.arxiv.org/html/2512.18194)（SK hynix + Virginia Tech） | CXL 共享内存替代 RDMA 做机架级 KV 传输与 prefix 缓存（两级锁/offset 寻址/元数据发布为可见性边界）；实验语境：Niagara 2.0 仅 10.1GB/s、2 节点、8B 模型，TTFT −9.8×/P99 −6.2×/吞吐 +1.6× 且 hit rate 低于 LMCache（结构性收益） |
| **Beluga: A CXL-Based Memory Architecture for LLM KVCache**【已精读，见 papers/beluga-kv.md】 | [arXiv:2511.20172](https://arxiv.org/abs/2511.20172)（Utah，Feifei Li 组，基于 XConn 商用 CXL 2.0 交换机 XC50256） | 交换机级多主机 CXL KV 池 + 表征优化九准则 O1–O9（ntstore/CLFLUSH/RC 26GB/s 瓶颈/2MB 交错等系统调优手册级发现）；cache-hit 全命中 TTFT −89.6%、QPS 7.35× vs Mooncake（最佳剧本；populate 首轮仅 +21.5%）；与 TraCT（两节点原型）构成 CXL 路线两个尺度，与 Mooncake 汇合于"机架内 CXL/机架间 RDMA 分层" |
| **Splitwise（ISCA'24）+ DistServe（OSDI'24）**【已精读，见 papers/splitwise-distserve.md】 | [arXiv:2311.18677](https://arxiv.org/abs/2311.18677) + [arXiv:2401.09670](https://arxiv.org/abs/2401.09670) | 分离式推理奠基石双作：Splitwise 三池弹性 + MSCCL++ 逐层 KV 传输（开销 0.8%，吞吐 1.4×@−20% 成本或 2.35×@同功率）；DistServe 定义 goodput 指标 + M/D/1 排队论指导并行选型与放置（7.4× 请求或 12.6× 更紧 SLO）——Mooncake/ARK/TraCT 的前置谱系 |
| **ARKV: Adaptive KV Cache Management under Limited Memory** | [arXiv:2603.08727](https://www.arxiv.org/abs/2603.08727)（CCGRID 2025） | 按 attention 动态给 token 分配 原精度/量化/逐出 三态，长上下文内存 -4× 保 97% 精度 |
| Connex: Endpoint Mobility Primitives for Dynamic LLM Serving | SIGCOMM 2026（录用，DOI 未及核验） | LLM 服务中的端点移动性原语（弹性扩缩容的网络层支持） |
| ARK（KV Cache 传输路由冲突）、PlanetServe（去中心化 LLM 服务覆盖网） | 趋势报告提及，原文出处待核验 | 分离式推理网络方向 |

### 2.3 综述与系统视角

- **Efficient Training of LLMs on Distributed Infrastructures: A Survey** — [arXiv:2407.20018](https://arxiv.org/html/2407.20018)：基础设施（GPU 集群/高性能网络/分布式存储）×并行策略×计算/通信/内存优化×容错的全景综述。
- **Distributed Learning and Inference Systems: A Networking Perspective** — [IEEE Network 39(6), 2025](https://ieeexplore.ieee.org/document/11015802)（华为）：提出 DA-ITN 网络感知分布式 AI 服务架构。

## 三、无线/6G × LLM

- **LLMs for Next-Generation Wireless Network Management: A Survey and Tutorial** — [arXiv:2509.05946](https://arxiv.org/html/2509.05946)（北邮+NTU）：自然语言→优化模型（MILP）自动建模、CoT/RAG 分解、可验证性与人在环；6G 场景下超 DRL 的频谱效率改进。
- 边缘 LLM 推理（IEEE TWC 2025, OT-GAH 算法：批次+资源分配最大化吞吐）、无线感知引导生成（IEEE TMC 2024）等，见 [IEEE Network 专栏扫描](https://ieeexplore.ieee.org/document/11002630)。
- ComLLM 等从求解器到语义智能体的范式转变（趋势报告提及，原文待核验）。

## 三B、网络数字孪生（NDT，AI 原生网络的载体）

- **Network Digital Twin for 6G and Beyond: An End-to-End View** — [arXiv:2506.01609](https://arxiv.org/abs/2506.01609)（40 页综述）：覆盖 RAN/传输网/5G 核心/云边/NTN/量子网络全域的 NDT 学术+工业视角。
- **Generative AI Empowered Network Digital Twins** — [ACM Computing Surveys 57(6), 2025](https://dl.acm.org/doi/10.1145/3714263)（清华李革等，被引 90+）：NDT 四步架构（数据→数字复制/仿真→优化器训练→Sim2Real/控制）与 GenAI 赋能路径。

## 三C、网络可编程与网内计算（Networking for AI 的数据面根基）

- **AIRP: Accelerating Multi-tenant Distributed Learning with In-network Resource Pooling** — [IEEE/ACM ToN 2026](https://www.computer.org/csdl/journal/nw/5555/01/11449354/2f0Tp5AdLSU)（复旦）：全网视角池化网内聚合交换机内存并多租户分配，多租户吞吐最高 7×。
- **P4FL: Federating Learning With In-Network Processing** — [IEEE](https://ieeexplore.ieee.org/document/10258272)：P4 交换机作边缘代理做联邦学习梯度聚合（MPLS 封装参数）。
- 谱系参考（经典前置工作，文中引用）：SwitchML、GRID——网内聚合的奠基工作，连接本书库 Peterson 的交换机设计传统。

## 三D、LLM × 网络安全

- **LLMs for Security Operations Centers: A Comprehensive Survey** — [arXiv:2509.10858](https://arxiv.org/html/2509.10858)：SOC 场景全谱（告警分诊、威胁情报、NIDS/DDoS 检测、FL+LLM 的 FedLLMGuard、RAG 式 RLFE-IDS）。
- **Transformers and LLMs for Efficient IDS: A Comprehensive Survey** — [arXiv:2408.07583](https://arxiv.org/abs/2408.07583)：Transformer/LLM 架构（BERT/GPT/混合/ViT）在入侵检测的应用、数据集与挑战。

## 四、量子网络（IEEE Network 2026 专刊方向）

- IEEE Network 2026 年 7 月量子通信网络（QCN）专刊：量子安全密钥管理、量子启发零信任信任评分、量子路由的包交换原理（经趋势报告转述，具体篇目建议后续在 IEEE Xplore 核验补录）。

## 五、趋势小结（与知识库经典部分的对接）

| 前沿方向 | 知识库对接 |
|---|---|
| GenCC/LLM 拥塞控制 | TOPICS T2（Reno→CUBIC→BBR 之后的"生成式"路线） |
| BST/HPN/NCCLX 训练网络 | T8（硬件-网络交叉）+ 03 Peterson 交换拓扑章 |
| KV 传输/CXL/分离式推理 | 07 UNP1（零拷贝语义）→ 新的"内存即网络"边界 |
| Agentic 控制器（AI-NNC/ADN） | 12 零信任（PDP/PEP 的 agentic 化）+ 10 TAOUP 策略机制分离 |
| RepLLM 复现自动化 | 研究方法论：网络系统复现成本（2.29 个对比系统/篇） |

**两句话总结**：LLM 正在成为网络的控制平面"大脑"（配置/诊断/拥塞控制），网络正在成为 LLM 的"血液循环系统"（训练拓扑/集合通信/KV 传输）——两者深度融合是 2025–2026 网络研究的核心叙事。

## 待办 / 维护

- [x] 精读候选 7 篇全部完成（papers/ 目录）：Mooncake、BST、Meta-100K+NCCLX、GenCC、NetLLM、Mycroft、HPN7.0
- [x] 待核验条目核验完成（2026-09-23）：ARK/ChatGosen/PlanetServe/Connex/ComLLM（主题修正）/量子 3 篇均已补录；Intent-LLM 判定无法溯源；PINC 确认为本科出版物
- [ ] 下一批精读候选：Hercules/PCC（补齐 online-learning CC 主线，GenCC 笔记建议）、TraCT、Splitwise/DistServe（分离式推理主线，Mooncake 笔记建议）、MeshAgent、Dragonfly-Ultra
- [ ] 可用 arxiv watch_topic 建立持续追踪（如 `"large language models" AND cat:cs.NI`）
- [ ] 扩展方向：DPU/SmartNIC 卸载（SIGCOMM'26 热点）、QUIC 与 LLM 推理服务、卫星/NTN 网络×AI、6G 语义通信
