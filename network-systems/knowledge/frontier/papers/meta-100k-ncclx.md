# Meta 10 万卡 RoCE 集群通信体系精读：NCCLX + Connecting 100K+ GPUs

## 元信息（两篇的关系）

| | A：Collective Communication for 100k+ GPUs（NCCLX） | B：Connecting 100K+ GPUs（SIGCOMM 2026） |
|---|---|---|
| 出处 | [arXiv:2510.20171](https://arxiv.org/abs/2510.20171)，Meta PyTorch 团队（30+ 作者，Min Si、Hongyi Zeng 等），开源 [torchcomms/ncclx](https://github.com/meta-pytorch/torchcomms/tree/main/comms/ncclx) | SIGCOMM 2026（DOI 10.1145/3789240.3829152），Meta 基础设施团队 |
| 角色 | **软件栈**：集合通信库 NCCLX + 自研传输层 CTran | **网络架构 + 运维**：RoCE fabric 拓扑、可扩展初始化、资源管理 |

两篇是同一枚硬币的两面：B 定义"网有多难"，A 定义"库怎么适应这张网"。论文 B 的启动时间 −11×、内存 −2× 等数字在 A 中同样出现（初始化与资源管理由 NCCLX 实现），故合并精读。

- **补深（2026-10）**：A 篇 arXiv v1 HTML 全文（约 12.9 万字符）二次通读，§4.5/§5/§6/§7 的量化评估与机制细节（CTran 微基准、FTAR 流水线、AllToAllvDynamic 端到端表、初始化与内存逐项账目）均已并入本笔记；B 篇（SIGCOMM 2026）无公开预印本，其数字继续以 A 篇交叉印证。

## 一句话（向外行解释）

在把十万块 GPU 连成一台计算机的工程里，老牌通信库 NCCL 的"先拷贝再发送"模式和百万级连接初始化成了瓶颈；Meta 重写了通信栈——CPU 直接从用户缓冲发 RDMA、启动时"先建组后补信息"、坏了不整体重启——才让 Llama4 级训练在 10 万卡上跑得起来。

## 问题：10 万卡 RoCE fabric 的物理现实

1. **多楼栋 30× 延迟差**：同机架最低；跨机架/跨 AI Zone/跨楼栋延迟依次为 7×/15×/30×（交换累计时延 + 线缆长度）。消息必须"够大以填满 BDP、又不能太大导致拥塞"——这个平衡是 CTran 设计的核心约束。
2. **MoE all-to-all 突发**：训练（EP 域）与推理都是几 MB 级小消息高频 all-to-all，造成瞬时拥塞热点；且 CPU 准备网络请求的指令序列化，比数据传输本身还慢。
3. **故障从异常变常态**：10 万卡规模下硬件故障是日常，必须"no-hang、弹性、灵活重启"。
4. **多维并行的流量画像**：TP（内层、完全暴露、高带宽域内）→ EP/PP（中层、部分隐藏、中等消息）→ FSDP/DP（外层、大流量但可被内层隐藏）——通信库必须按域定制而非一刀切。

## 网络架构（论文 B）

- **楼内**：三层 Clos——RTSW（机架内）→ CTSW（AI Zone 内）→ ATSW（楼内跨 Zone）。
- **楼间**：ATSW 层全连接 mesh，与跨 Zone 相同的 1:2.8 oversubscription（较 Llama3 时代的 1:7 大幅降低）；同一 RoCE fabric 可增量扩至数十万 GPU。
- 延迟分层是集合算法选择（拓扑感知路由、跨域消息切分粒度）的依据。更早的组网细节见同组 SIGCOMM'24 论文（RDMA over Ethernet at Meta scale，Gangidi et al.）。

## NCCLX 通信栈（论文 A 核心）

### 设计基点：为什么推翻 NCCL 的两个假设

- **kernel-driven 设计**：集合算法在 CUDA kernel 里执行，定制算法难、动态参数（如 MoE 路由结果在 GPU 上）要先拷回 CPU 才能当参数——与 CUDA graph 不兼容，常需昂贵 padding。
- **copy-based 传输**：发送端先把用户缓冲拷进预注册的内部 FIFO、RDMA 到对端 FIFO、对端再拷出到用户缓冲——两侧各一次 D2D 拷贝，消耗 SM 与 HBM 带宽，与计算争资源。

### CTran：host-driven + 零拷贝 + SM-free

- **host-driven 框架**：每个 communicator 一个专用 CPU 后台线程跑集合算法；用户流上只挂一个轻量 stall kernel 维持流序语义；两侧用 host-pinned 标志位同步（开销 <1μs，可被流水线隐藏）。三种协调模式：
  - *fully-host-driven*：纯网络传输（FSDP 跨节点 AllGather、PP send/recv）——RDMA 直接从 CPU 线程 post，零同步，中小消息延迟显著降低；
  - *host-kernel 协调（无依赖并行）*：NVLink 拷贝由 kernel 并行做、RDMA 由 CPU 驱动（MoE AllToAll）；
  - *host-kernel 协调（生产者-消费者）*：kernel 内 reduce 与网络 RDMA 流水（DP 域跨节点 AllReduce）。
- **零拷贝**：RDMA 直接从用户源缓冲发到对端目的缓冲（配合张量注册机制与 PyTorch 内存管理协同，处理隐式生命周期）；消灭两次 D2D 拷贝——SM-free，把 SM 还给计算。
- **三类 API**：Host-initiated（训练主力）/ Host-initiated + GPU-resident metadata（元数据驻留 GPU：MoE 按当前路由动态决定集合算法，兼容 CUDA graph、免 padding）/ Device-initiated（开发中，对标 NVSHMEM 的细粒度低延迟场景）。
- **后端**：NVLink / IB-RoCE / socket 三后端；经典集合可经环境变量选择走 baseline NCCL 或 CTran，配合离线自动调优选算法。

### CTran 微基准：零拷贝到底值多少（§4.5/§5.5）

- **拷贝税是常数项**：copy-based 每次传输叠加一段与消息大小无关的常量延迟，跨 Host 场景下可使总传输时间最多翻倍（2×）；大消息带宽也因算法级切块受损——即便精细调参（`NCCL_P2P_NET_CHUNKSIZE=1MB` + `NCCL_NCHANNELS_PER_NET_PEER=4`）也只能在微基准里追平，生产不可用：这类超参是全局生效的，会拖累同模型的其它集合（如 MoE AllToAll）。
- **中等消息 P2P（1–128 MB）**：ctranSend 对 copy-based 取得 1.09×–2.7× 加速，与 NCCL 自家 zero-copy 路径性能相当——但后者因 PyTorch cache allocator 的 expandable segments 模式下缓冲注册支持不佳，生产负载根本开不起来。"能跑"与"能上线"的差距值得记住。

### 动态 QP 负载均衡（DQPLB，§4.4 细读）

- **设计动因**：Meta fabric 不跑 DCQCN——深缓冲交换机吸收突发 + 集合库内接收端驱动流控（承自同组 SIGCOMM'24 RDMA 论文）。零拷贝把整条消息一次交给网卡，等于把流控全押在 fabric 上，实测性能反而次优；copy-based 的隐式小块切分反而是天然流控。DQPLB＝零拷贝＋库内再切分＋按连接限流：四类连接（同机架/同 Zone 跨机架/同楼跨 Zone/跨楼）分别配置数据 QP 数、每 QP 最大在途消息数与最大段长——近者保守（低 BDP）、远者激进（高 BDP）。
- **保序机制**：1 个控制 QP 换地址 + 多数据 QP 轮转分发；发送用 `IBV_WR_RDMA_WRITE_WITH_IMM`，把序号编进 32 位立即数（bit 0–23 消息序号、bit 30 快路径标志、bit 31 尾包通知位），接收端哈希表暂存乱序包 + 滑动窗口推进；高频小操作可走专用 QP 快路径，免乱序跟踪开销。
- **效果**：配合既有网络负载均衡与 spine 交换机 VOQ 调优，Llama4 训练网的交换机缓冲积压较 Llama3 时代**降一个数量级**。配套 QueuePairProfiler 度量每 QP 空闲率与 post 频率，支撑限流参数调优。

### 训练专项（§5 细读）

- **PP（§5.1）**：baseline copy-based send/recv 只能切 128–512KB 小块——不够掩盖 CTSW/跨 Zone 7–15× 的额外时延；而 staging 拷贝要占 4 线程块×640 线程的 GPU 资源与并发 GEMM 抢 SM。CTran 版由接收端 CPU 线程交换接收缓冲的 RDMA 注册、发送端直接从用户缓冲 RDMA write 到对端用户缓冲——几十 MB 级中等消息即可打满网络峰值带宽、SM 占用为零；针对 PP 收发张量地址错位带来的注册爬坡，用内存池模式摊销。30× 延迟的跨楼栋 PP 路径是最大受益者。
- **TP（§5.2）**：自建 **CtranWindow + 单边 Put**（对齐 MPI-2 window/单边语义）——各 rank 预注册等大窗口互发地址+key，Put 在节点内映射 NVL CopyEngine、节点间映射 RDMA write；AllGather/ReduceScatter 各配一个窗口即可做细粒度重叠。先前方案的两难被点破：TE/Async TP/Flux 依赖 CUDA IPC 只能单机（TP≤8），xFormers/Flux 的 device-initiated 要改 GEMM kernel（自定义 kernel 打不过 cuBLAS）；CtranWindow 两条都不沾。算法上把 Ring-pipeline 推广为**拓扑感知 Tree-pipeline**：跨节点 RDMA 速率约为机内 NVLink 的 1/8，8 卡/机时跨机 chunk 的到达可被全部机内传输+计算掩盖，后续流水阶段还能在更大张量上跑 GEMM 提效率。
- **FTAR 容错 AllReduce（§5.3）**：纯 FSDP 无冗余分片、弹性难做——Meta 与模型团队把最外层改 **HSDP（2D）**：内层 replica group 内 FSDP 分片，组间仅步末 AllReduce 同步梯度；坏机组 shrink（只停该组）、换机后 grow（重组 4K GPU 组并入），全局 coordinator 经专用信道与各 replica lead 协调。跨 Zone/跨楼链路高超订，故选 Ring（并发在途流量最小）；固定 chunk 大小与数量（8MB 恰好打满带宽）换来确定性并发流量 + kernel 侧与网络侧解耦调优，再合并 Reduce 与转发拷贝（ReduceCopy）、省中间 HBM 写。**结果**：与 NCCL AllReduce 时延相当但线程块减半（2×512 vs 4×544）；限定同线程块数时 FTAR 低 9%–18%；极低 SM 占用使其对内层域计算零可见干扰。
- **拓扑感知（§5.4）**：调度器（MAST，OSDI'24）按网络距离聚拢连续 rank，用户可按机架/Zone/楼约束各级 GPU 数以对齐 TP/EP/PP；集合算法弃 Ring（线性复杂度）取 recursive doubling/halving（对数复杂度），实证 farthest-first 装载顺序对超订网络最优。

### 推理专项（§6 细读）

- **GPU-resident collectives / AllToAllvDynamic**：传统 ncclAllToAllv 的 metadata（send counts 等）按值拷入、入队即冻结——eager 模式被迫 GPU↔CPU 同步，cudagraph 模式只能按 maxcounts 发最坏情况填充（随 token 数线性膨胀）。AllToAllvDynamic 改为**按引用**取 metadata，kernel 启动前随时可被 router kernel 改写，按真实 counts 传输，并回填 recv counts/send indices 等新元数据——配合 MetaShuffling（按专家 ID 直接排序 token）实现 MoE AllToAll 零 padding。
- **小消息 AllToAll 的 CPU 开销解剖（§6.2）**：按 LogP 模型，N-rank AllToAll 时延 ≈ N·s + m/B——host-driven 由 CPU 线程发 RDMA、s 要串行 N 次，小消息下准备开销成主导（NVSHMEM/DeepEP 靠 device-initiated 用 GPU 线程把 s 摊平；NCCLX 证明 host-driven 认真做软件优化同样可达标）。32 节点 128×H100、每 rank 128KB 实测分解：**控制消息交换 50%、发 RDMA put 20%、等完成 30%**。三处下手：激进内联/条件化错误检查/C++ 模板传低时延标志；CUDA graph 捕获期一次性交换内存句柄、重放期复用，配 MoE 双缓冲去掉同步屏障；小消息快路径绕过簿记与负载均衡逻辑直发专用 QP，scatter list 把多段不连续缓冲并成一次锁+doorbell。
- **端到端（§6.3，Table 3；基线同样开 CTran 的 2×AllGather+1×AllToAll，公平对比）**：decode 时延在分布式推理档全面下降——k=1 时 4/8/16 机各降 19.0%/34.6%/56.5%；k=4 时 22.2%→83.3%（16 机 batch 256：164.29ms→27.43ms）。**增益随 k 与机器数单调放大**：传的数据越多、maxcounts padding 税越重，动态 counts 省得越多（初读记录的"15%–80%"实为 19%–83.3%）。

## 启动与资源管理（论文 B 核心数字 + A 篇 §7 账目）

- **可扩展初始化 −11×（96K 规模）**：协调开销随规模平方增长——baseline 在 100K 档仅连 bootstrap server，最后一个 rank 就要干等 100 秒；拓扑计算 O(N²) 在 48K 耗 10 秒量级、外推 100K 约 100 秒；96K 规模默认初始化超 4 分钟（高频故障重启下不可接受）。NCCLX 组合拳：eager 建全局进程组 + `ncclCommSplit` 派生子组复用全局状态；TCPStore 异步 I/O 做 peer 发现（16K 档拓扑形成 18.45s→4.1s）；双向 AllGather 步数减半、AllGather 调用 7→4 合并；关键算法 O(N²)→O(N)。CTran 另走按需动态建连，不在启动期全连接。
- **资源管理 −2× GPU 内存（逐项账目，Table 4）**：早期 Llama4 实测 NCCL 内部缓冲吃掉约 10GB HBM（H100 的 12.5%，跨 10+ 个并行域 communicator）；元数据每 peer 每 communicator 约 600B（v2.27 口径），但 cuMem 对齐要求使每 channel 元数据占 2MiB、100K 规模可累积超 1GB。三项修复：lazy algorithm connect（首次使用才建连，省约 2.8GB）、lazy channel（只给实际用到的 channel 配资源，再省约 1.2GB）、slab allocator（一个 2MiB 页装 3000 个 peer 的元数据，省约 400MB）——合计近 2×；QPs 同时压到每 NIC 2000 以内（CX-7 级 HCA 无回退可承载）。NVIDIA 官方 NCCL 自 v2.22 起吸收同类 lazy 特性。
- **训练步时延 −12%**（Llama4 各规模）。
- **故障定位（Fault Analyzer）**：NCCL v2.24 的 RAS 子系统两大局限——分不清首发与级联故障、看不到 kernel 起止。NCCLX 以 CollTrace（每集合+每 RDMA 打点，PTP 对时）补齐，依两条假设（挂起作业已跑完能跑的集合；未启动的 kernel 依赖该 rank 正在跑的集合）推理集合间依赖，定位"第一个失败的集合"→ 定位停发数据的主机；8K GPU 作业的 NIC 故障分钟级定位，模型 bug（某 rank 未加入 TP 集合）同样可诊。
- **性能可观测（Perf profiler）**：AlgoProfiler（分阶段时延分解：注册/控制同步/数据传输；每条记录带 job/设备/组/消息大小/迭代号标签，可下钻定位）、SlowRankDetector（读 WQE 完成事件算每 rank 滚动窗口总线带宽找慢者）、QueuePairProfiler（QP 级空闲与 post 频率）。
- **CPU 仿真（§7.5，方法论级贡献）**：经 LD_LIBRARY_PATH 注入 mock CUDA/RDMA 共享库，不改一行 NCCL 代码即可跑在 CPU 机群，32 进程/主机、3072 台 CPU 服务器模拟 96K rank；提前暴露 64K rank 处 TCP listen 队列溢出静默丢连接（指数退避重连解决）——"无 GPU 测超大规模初始化"使大规模验证从特权资源变为常备工具。

## 批判性评估（Reviewer#2 视角）

1. **生态绑定**：开源版与 Meta 内部 fabric/调度深度协同，社区在通用集群上复现收益存疑；Llama4 之外的模型形态验证有限。
2. **Baseline 公平性**：对比主要针对旧版 NCCL；NVIDIA 同期也在改（Fast-Init PR、PAT 算法），论文未与最新版对齐。
3. **Device-initiated 尚未交付**：对标 NVSHMEM 的关键能力仍是 future work，"统一双语义"的承诺未完全兑现。
4. **评估依赖生产 trace**：数字真实但不可复现（无开源 96K trace 级数据集）；CPU 仿真框架有效性本身未系统验证。
5. **拥塞治理是局部解**：DQPLB 解决 QP 级分流，但 fabric 级 ECN/死锁（BST 一类拓扑级方案）不在射程内。

## 生态意义与路线对比

- **对 NCCL 事实上垄断的挑战**：继 MSCCL/TACCL（微软 DSL 合成算法）、UCCL（vendor 无关传输层）、DeepEP（DeepSeek 的 MoE 专用 NVSHMEM 库）、Flux（细粒度重叠）之后，NCCLX 是"整机厂自研栈"路线的最大样本——通信库与自家网络 co-design 的复利。
- **与 BST 对比**：BST 改拓扑（省 50% 成本），NCCLX 改软件（榨干现有 Clos）；两者正交且互补——BST 论文同样强调集合通信亲和部署，方向殊途同归。
- **与 HPN 7.0 对比**：阿里路线是"架构先行"（双平面双 ToR + Solar-RDMA/ACCL），Meta 路线是"库先行"（通用 Clos + NCCLX）；共同点：端网融合、把传输层从 GPU kernel 拿回 host。

## 与知识库的关联

- **UNP1 的 zero-copy 传统**：从 sendfile/splice、mmap 共享缓冲到 RDMA 用户缓冲直发——"消灭拷贝"是网络编程三十年不变的主线；CTran 的 host-pinned 标志同步与 stall kernel 协同，本质是 UNP1 第 15–16 章"非阻塞 + 事件通知"模式在 GPU 流水线上的重演。
- **Mycroft（SOSP'25）呼应**：NCCLX Fault Analyzer 与 Mycroft 同题——集合通信黑盒化导致根因分析困难，一个从库内打点、一个从依赖追踪，殊途同归。
- **与 MegaScale（NSDI'24）对位（补深）**：初始化是同一战场的两代战斗——字节在 2K 卡把 torch.distributed 初始化 1047s→<30s（TCPStore 换 Redis + 砍全局 barrier），Meta 在 96K 卡打出 −11×（全局 PG+split + O(N) 算法），两案同指 O(N²) 握手是规模化死穴。拥塞治理则分道扬镳：字节 Swift+DCQCN 混合、Meta 无 DCQCN 深缓冲+库内流控——RoCE 两大流派的活对照。MegaScale 心跳+诊断套件与 NCCLX Fault Analyzer 同题（自动定位坏机），前者在作业框架层、后者在库内打点。
- **与 TE-CCL（SIGCOMM'24）互补（补深）**：NCCLX 的拓扑感知集合（recursive doubling + farthest-first）是人工挑选的启发式；TE-CCL 的 MILP/LP 恰好给出"给定拓扑+demand 的最优调度"参照——NCCLX 启发式离最优差多少，是 TE-CCL 模型可直接回答的问题；反向地，TE-CCL 静态假设在故障常态下的重解代价，要靠 NCCLX 这类 10 万卡运维数据来量化。
- **与 LLM 开发现场实测（NSDI'24）互证（补深）**：该 trace 实测基础设施故障以 11% 失败件数吞掉 82% 故障 GPU 时、无声卡死靠人巡检（取消作业占 60%+ GPU 时的动因之一）——正是本文"故障从异常变常态"命题与 FTAR/Fault Analyzer 存在理由的独立量化背书。
- **Peterson 的性能量化方法**：BDP、延迟分层、oversubscription 全是 Systems Approach 第 1 章"性能才是设计空间坐标"的直接应用。

## 实验扩展设计（挂 labs，E 级草案）

- **E-NX1 DQPLB 限流的收益复算**（离散事件仿真，纯 CPU）：按四类连接（机架/Zone 跨机架/楼内跨 Zone/跨楼）建 BDP 分层拓扑，对比"不限流 vs 平坦限流 vs 按 BDP 分级限流"在 MoE AllToAll 突发下的交换机缓冲积压与集合完成时间；判据：分级限流能把积压压一个量级则论文机制成立；证伪点：若平坦限流同样达标，说明收益主要来自切分本身而非按 BDP 分级。
- **E-NX2 初始化 O(N²)→O(N) 的 CPU 仿真复现**：仿论文同款 mock 思路（LD_LIBRARY_PATH 注入），几十台 CPU 机扫 rank 数 {4K, 16K, 64K}，分别回归握手/拓扑计算/建环三段的复杂度斜率是否为 O(N)；顺带复现 64K listen 队列溢出的触发条件与指数退避的收敛性。
- **E-NX3 AllToAllvDynamic 增益模型**：按 §6.2 的 LogP 分解（N·s + m/B）拟合 Table 3 的 k×host 扫描面，检验"增益随 k 单调放大"能否由 maxcounts padding 的线性膨胀单独解释；残差大则说明收益另有来源（如双缓冲去掉的同步屏障、快路径省的 doorbell）。

## 精读结论

这是"Networking for LLM"方向工程含金量最高的一组论文：论文 B 回答"10 万卡的网络长什么样、故障怎么活"，论文 A 回答"通信栈要重写哪些三十年假设"。对网络方向研究者的启示：**未来的"网络协议栈"正在从 TCP/IP 栈迁移为"RDMA/NVLink/CXL 传输 + 集合算法 + 拓扑感知调度"的新栈**——经典知识库（UNP/04 卷1）的语义分析工具完全适用，只是对象换了。
