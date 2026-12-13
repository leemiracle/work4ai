# 分离式 LLM 推理双璧：Splitwise 与 DistServe 合并精读

- **A）Splitwise: Efficient Generative LLM Inference Using Phase Splitting** — Patel, Choukse, Zhang, Shah, Goiri, Maleki, Bianchini（微软 Azure），ISCA 2024，[arXiv:2311.18677](https://arxiv.org/abs/2311.18677)
- **B）DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving** — Zhong, Liu, Chen, Hu, Zhu, Liu, Jin, Zhang（北大 + 字节），OSDI 2024，[arXiv:2401.09670](https://arxiv.org/abs/2401.09670)，[开源](https://github.com/LLMServe/DistServe)
- **关系**：同一年（2024）在体系结构顶会（ISCA）与系统顶会（OSDI）独立提出的 prefill/解码分离方案，是分离式推理谱系的奠基双作——Splitwise 给出**硬件画像与集群供给视角**，DistServe 给出 **SLO 优化与自动规划视角**，二者共同把"KV 跨机传输可行且便宜"这个前提钉死，直接开启 Mooncake/ARK/TraCT 的后续赛道。
- 本笔记基于两篇 arXiv 全文（73K / 83K 字符）核心章节通读撰写。

## 一句话与向外行解释

**一句话**：把"读题"（prefill，算力密集）与"答题"（decode，内存带宽密集）分给不同机器做，各自用最合适的硬件与并行策略，中间把"读题笔记"（KV cache）通过高速互联传过去。

**向外行解释**：大模型回答分两步——先通读你的问题（耗算力），再逐字写答案（耗内存读取）。两步挤在同一批 GPU 上会互相踩脚：读题的拖慢写字的，反之亦然。这两篇论文各自证明：拆开到不同机器、只传一份"阅读笔记"，代价不到 1–7%，却能把同一预算下的服务能力提高一倍以上。

## 共同动机：资源画像冲突与 SLO 干扰

两篇的动机部分高度互补，可拼成完整论证链：

**1. 两阶段计算特征根本不同**（Splitwise §III 七条 Insight 是最完整的实测画像）：
- prefill 计算受限：TTFT 随 prompt 长度近线性增长（GPU 满载）；批处理 prompt 超过阈值（如 2048 token）吞吐反而下降（Insight IV）；
- decode 内存带宽/容量受限：批到 64 才打满、TBT 对批大小几乎不敏感（2×）；prompt 阶段吃满功耗预算而 decode 不吃（700W 压到 350W 对 decode 延迟几乎无影响，Insight VI）——**decode 可以跑在更便宜/更旧的硬件上**（A100 对 token 阶段的 Perf/$ 与 Perf/W 优于 H100，Insight VII）；
- E2E 大头在 decode（BLOOM-176B：1500 token 的 prompt ≈ 6 个输出 token 的时间，Insight III）。

**2. 耦合部署的两难**（DistServe 的量化最有说服力）：
- continuous batching 把 prefill 混进 decode 批：一个 prefill 步远长于 decode 步，同批 decode 的 TPOT 被拉长、TTFT 也被 decode 拖累（图 2：128/1024 输入下加一个 prefill 任务的批执行时间对比）；
- chunked-prefill + piggyback（当时的 SOTA 缓解手段）只是折中：chunk 小则 prefill 竞争资源变慢，chunk 大则没空位捎带 decode；且分 N 块的 prefill 需要反复加载前序 KV，**总内存访问 O(N²)**——上下文越长越糟；
- 关键实验（DistServe 图 1）：13B 模型单 A100，耦合系统 goodput 1.6 rps；prefill 单独跑 5.6 rps、decode 单独跑 10 rps——2 块 GPU 给 prefill + 1 块给 decode = 每 GPU 3.3 rps，**2.1× 于耦合**。
- 资源/并行策略被绑死：prefill 偏好 intra-op 并行（缩执行时间保 TTFT）、decode 大批量下 inter-op/复制更优——耦合时只能按更严的那个 SLO 配置，导致过度供给。

## Splitwise 设计（ISCA'24，微软）

- **三池架构**：prompt 池 + token 池 + **mixed 弹性池**（机器保留原身份，负载漂移时临时进 mixed 池按混合批处理，队列排干后回原池；长期偏离才做粗粒度 repurpose）。
- **两级调度**：集群级 CLS 用 JSQ（join shortest queue，队列长度按 pending token 数）同时指派 prompt+token 机器对（成对指派以便 KV 传输与计算重叠）；机器级 MLS：prompt FCFS 且总 token 上限 2048（可配）、token 尽量大批直到内存近满、mixed 池 prompt 优先 + 按年龄提权防饿死。
- **KV 传输优化**：MSCCL++ 零拷贝单向 put over InfiniBand + 信号量同步；**逐层异步传输**（每层 KV 生成即发起，与下一层计算重叠；小 prompt 反而用串行传输避免细粒度同步干扰）——实测非重叠传输时间常数化（A100 ~8ms / H100 ~5ms），E2E 开销 0.8%（串行版 3%），第二 token 延迟 +16.5%（串行 +64%）。
- **异构供给四变体**：AA / HH / **HA**（H100 做 prompt、A100 做 token，来自 Insight VII）/ **HHcap**（token 机功率压 50% 不损性能）；配合事件驱动模拟器 + 分段线性性能模型（MAPE < 3%）做二维（prompt 机数 × token 机数）空间搜索，输出 iso-throughput 成本最优配置（例：coding 负载 70 RPS 最优点 = 27 prompt + 3 token 机）。
- **收益**：较基线同成本 +20% 下吞吐 **1.4×**，或同功率同预算吞吐 **2.35×**。

## DistServe 设计（OSDI'24，北大+字节）

- **goodput 指标**：单位 GPU 上"满足 TTFT 与 TPOT 双 SLO（如 P90 达标率 ≥90%）的最大请求速率"——把 SLO 达标显式纳入优化目标（对比 vLLM 只优化裸吞吐）。注意 DistServe 用 **TPOT**（time per output token），Splitwise 用 **TBT**（time between tokens）——同一概念的两个名字。
- **分离后的排队论分析**（§3 是全文最漂亮的部分）：prefill 独立后近似 **M/D/1 队列**，闭式给出平均 TTFT = 执行项 + 排队项；据此比较两种并行的解析式：低到达率/紧 SLO 时 intra-op 占优（缩执行时间），高到达率时 inter-op 占优（线性扩容率、D² 排队项按 1/4 缩减）；decode 侧大批量逼近计算受限后结论镜像翻转。这组公式把"给每阶段选并行策略"从经验变成可计算。
- **两套放置算法**：
  - **高亲和集群**（跨节点 IB 带宽充足，KV 传输可忽略）：算法 1 两级——枚举各阶段 (inter_op × intra_op) 配置、模拟器+二分搜索求各阶段最大 goodput、再按目标流量复制实例，复杂度 O(NM²)，求解 <1.3 分钟；
  - **低亲和集群**（跨节点带宽受限）：算法 2 的关键洞察——KV 传输只发生在 prefill/decode 实例的**对应层之间**，故用 inter-op 把实例切成 stage 段，把同 stage 的 prefill/decode 段放同一节点内走 NVLink（600GB/s），175B 模型也能装下。
- **在线调度**：批组成按"新 token 数 ≈ 执行时间"的可靠指标凑齐 L_m（prefill 饱和长度）；**KV 用 pull 不用 push**（decode 侧按需拉，prefill GPU 内存充当缓冲，解突发下的 decode 内存过载）；workload profiler 检测分布漂移触发重规划（秒级）。
- **收益**：多模型/负载/SLO 下 **7.4× 更多请求或 12.6× 更紧 SLO**（>90% 达标率内）。

## 两篇差异与互补

| 维度 | Splitwise | DistServe |
|---|---|---|
| 会议/视角 | ISCA：硬件画像、功耗、成本、集群供给 | OSDI：SLO 建模、goodput、自动规划 |
| 核心资产 | 七条实测 Insight + 异构/功率封顶变体（HA/HHcap） | M/D/1 排队论分析 + 两套放置算法 + pull 传输 |
| 调度粒度 | 机器池弹性（mixed 池） | 实例级复制与并行度联合优化 |
| 传输实现 | MSCCL++ 零拷贝 put + 逐层重叠（做了硬件实测） | 系统约束下的放置（同节点 NVLink 方案） |
| 评价指标 | 吞吐/成本/功率三目标供给 | per-GPU goodput（SLO 达标内含） |
| 弹性 | 池间迁移、repurpose | 周期重规划 |

**互补结论**：Splitwise 证明"分离在经济上划算"（含功耗墙与异构硬件路线），DistServe 证明"分离在 SLO 上可自动规划"——生产系统（如 Mooncake）两者都要。

## 与 Mooncake 的谱系关系

（衔接 [papers/mooncake-fast25.md](mooncake-fast25.md)）Mooncake 笔记指出其"KVCache 为中心"的三步演进，本双作正是第一步的奠基石：

1. **Splitwise/DistServe（2023 末–2024 初）**：确立分离架构可行——KV 跨机传输开销 <1–7%，干扰消除带来 2×+ goodput；但 KV 仍是"一次性过路费"（prefill 算完就传走）。
2. **Mooncake（FAST'25）**：把 KV 从"过路费"升格为"系统中心"——CPU/DRAM/SSD 分级池 + 块哈希前缀去重 + 缓存感知调度（复用优先）+ 过载早拒绝；传输引擎泛化到 RDMA/CXL/NVMe-oF。Mooncake 笔记中的"layer-wise prefill 流式传输"正是 Splitwise §IV-C 逐层传输思想的延续放大。
3. **后续赛道分化**：KV 传输成为新瓶颈后——ARK（SIGCOMM'26）解 ECMP 象流哈希冲突、TraCT 用 CXL 共享内存消灭 NIC 跳、Mooncake Transfer Engine 泛化传输底座。

## 批判性评估（Reviewer#2 视角）

1. **两篇都低估了规模化后的 KV 传输问题**：单机对/单节点内的实测（8ms 级）不能外推到万卡集群——巨型象流 + ECMP 哈希冲突正是 ARK 要解的问题；DistServe 的"90Gbps 即可隐藏开销"假设在共享 fabric 上不成立。
2. **Splitwise 的 trace 代表性**：两个 Azure 服务（coding/conversation，2023.11）的输入输出分布（中位 1500/13 与 1020/129 token）——Agent/RAG 时代的超长上下文画像会改变池配比结论。
3. **DistServe 的仿真链**：goodput 依赖分布拟合 + 模拟器 + 二分搜索，对突发性（非泊松）负载与分布漂移的鲁棒性靠重规划兜底，重规划间隙的性能低谷未量化。
4. **两者都未处理故障恢复**（Splitwise 明确 out of scope，DistServe 同样承认）——分离引入了跨机依赖，单点故障的爆炸半径比复制型系统更大；这正是 Mooncake §10 与后续工作的空间。
5. **P/D 比例的外部有效性**：27:3 之类的最优比强依赖负载画像（DistServe 的算法 1 输出），"放缩律"不能当普适常数引用。

## 与知识库关联

- **T3 资源调度与并发模型**：三池弹性 ↔ 半同步半异步模式（11 号笔记）同构——专用 worker + 弹性混合层是服务器架构经典问题的 GPU 集群版；JSQ 调度是负载均衡最古老启发式的直接复用。
- **Peterson（03）性能量化传统**：DistServe 的 M/D/1 闭式排队分析是"系统方法"教科书式的量化论证——先建可解析的模型、再用实验校准（MAPE<3%），与 Peterson 的延迟三成分/BDP 分析一脉相承。
- **07 UNP1**：MSCCL++ 零拷贝 put + 信号量 = RDMA 时代对"零拷贝 + 就绪通知"语义（writev/epoll 的精神）的重写；Splitwise 逐层传输的"计算与通信重叠"即 UNP1 非阻塞写纪律的层间版本。
- **15 号（体系结构）**：Splitwise 表 I 的"计算 3.43× vs 带宽 1.64× 演进失衡"是分离架构的物理根源——HBM 墙驱动架构分工，与 DSA 趋势同源。

## snowball 待读清单

Orca（连续批处理，OSDI'23）、vLLM/PagedAttention（SOSP'23）、Sarathi/chunked-prefill、TetriInfer、MSCCL++（PPoPP'24）、Mooncake（本库已精读）、ARK/TraCT（论文集已收录）、AlpaServe（复制 vs 分离的对照系）。
