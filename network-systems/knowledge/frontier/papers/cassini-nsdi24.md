# Cassini：网络感知的 ML 集群作业调度（NSDI'24）— 精读笔记

## 元信息

- **论文**：Cassini: Network-Aware Job Scheduling in Machine Learning Clusters
- **作者**：Sudarsanan Rajasekaran、Manya Ghobadi（MIT）、Aditya Akella（UT Austin）
- **venue**：USENIX NSDI 2024（本库语料 nsdi/2024；会议论文集 pp.1403–1415）；源码：cassini.csail.mit.edu
- **本地 PDF**：`data/venues/pdf/nsdi/2024/0300-cassini-network-aware-job-scheduling-in-machine-learning-clu.pdf`（19 页含参考文献；pypdf 抽取约 91K 字符，正文段落质量良好；图内数字以正文叙述口径为准）
- **读法**：全文通读——Abstract/Intro、§2 动机测量、§3 几何抽象与优化式、§4 Affinity graph 与调度器集成、§5 评估、§6 局限、§7 相关工作
- **定位**：多作业共享 GPU 集群场景下"通信感知调度"的代表作——把调度问题从"放哪"（placement）扩展到"放哪+何时说"（placement + phase）

## 一句话与向外行解释

**一句话**：利用 DNN 训练通信需求的**周期性**（同一作业每个 iteration 重复相同的 Up/Down 相位），把各作业的网络需求"卷"到周长=iteration time 的**圆**上，旋转圆盘使共享链路的各作业通信高峰错开（time-shift），再用二部 **Affinity graph** 在全集群范围解出每作业唯一 time-shift——以 ≈1000 行代码插进 Themis/Pollux，不改拥塞控制协议、不需要交换机/NIC 的预留或优先级支持。

**外行版**：多条生产线共用一条运输轨道，各自每隔固定周期发货。发货时段撞在一起就堵车，谁也跑不快。Cassini 先摸清每条线的"发车时刻表"（训练通信是周期性的），把时刻表画到钟面上，然后**旋转各家的钟**让发货高峰互相错开——只需某条线下一班晚几分钟开工（一次性对表）。轨道还是那条轨道、司机还是那些司机（不动交换机、不动协议），纯靠"排班"消除堵车。

## 问题

1. **调度器对网络失明**：
   - SOTA ML 调度器（Gandiva/Tiresias/Themis/Pollux/Optimus）放置 worker 时只做 rack 局部性之类的粗粒度 slowdown 罚项，不建模作业通信模式；
   - 动机实测（论文 Fig.2）：两个 VGG19 数据并行作业同时启动、共享 50Gbps 链路，DCQCN 公平分享下各得 ~22Gbps；把 j2 启动错开 **120ms** 即可让两作业轮流独占带宽，90 分位 iteration time 加速 **1.26×**——"调度即可赎回"的性能证据。
2. **零基础设施要求的约束**：必须以"插件"形式叠加在现有调度器上——不要求交换机/NIC 的预留与优先级，不改 DCQCN 等拥塞控制协议（这是与其前期 workshop 版的关键区别：workshop 版依赖不公平的 CC）。
3. **跨链路一致性**：
   - 一个作业跨多条链路、在不同链路上与不同作业竞争，逐链路解出的 time-shift 互相矛盾（j2 在 l1 与 l2 上各得一个 shift）；
   - 而把优化直接扩到全集群，统一圆周长=各作业 iteration time 的 LCM 会组合爆炸、约束数指数增长——需要新抽象。
   - 作者也承认：靠迁移作业"打包同机架避免共享"在动态调度下不可持续（碎片化放置是常态）。
4. **部分兼容是常态**：并非所有作业对都存在完美错峰——BERT+VGG19 无解，WideResNet101+VGG16 错 150ms 完美交错。需要连续的 **compatibility score** 度量而非二值判断，并据此排序放置候选。

## 设计（四件套）

1. **几何抽象（unified circle，§3）**：
   - 在无拥塞环境 profile 每个作业的时序网络需求（PyTorch + Infiniband port counters，离线跑若干 iteration），把时间卷到周长=iteration time 的圆上——各 iteration 的 Up/Down 相位落在相同角度区间（VGG16：255ms 周长圆，Down 相位 141 单位/200° 弧）；
   - 异周期作业放到周长=各作业 iteration time **LCM** 的统一圆（40ms/60ms 两作业 → 120 单位圆，各重复 3/2 个周期）；
   - 模型并行/hybrid 并行的多相位负载表示为多个弧：弧长=相位时长、色深=带宽需求（如 hybrid GPT-3 的 6 个 Up-Down 相位，论文 Fig.6）。
2. **旋转优化（Table 1）**：
   - 输入：链路上竞争作业集的统一圆（角度→带宽需求 bw_circle_j(α)）、链路容量 C_l；离散角度集 A；
   - 目标：`max score = 1 − Σ_α Excess(demand_α)/(|A|·C_l)`，Excess 为超容量需求；除以 C_l 使 score 成无量纲指标；score=1 完全兼容，重超容时可取负（严重不兼容）；
   - 兼容性不要求严格交错：需求小的作业可与两个交错作业同时共存（Fig.15(b) 的 ResNet 案例）——score 是"超容惩罚"而非"形状匹配"；
   - 输出每作业旋转角 Δ_j（约束在第一个 iteration 周期内以消重复解），经 Eq.5 换算 time-shift：`t_j = (Δ_j/2π × p_l) mod iter_time_j`；
   - 角度离散化精度是精度/耗时旋钮：5° 为甜点。
3. **Affinity graph + 带符号遍历（Algorithm 1，§4.1）**：
   - 二部图 G=(U,V,E)：U=与其他作业共享路径的作业，V=承载多于一个作业的链路，边 (j,l) 存在当且仅当 j 穿越 l，边权=该作业在该链路上的 time-shift；
   - BFS 变体：只让作业节点入队；遍历方向决定符号——作业→链路边权取**负**、链路→作业取**正**；随机选参考作业 t=0，逐个推出全局唯一 time-shift（tk = (tj − we1 + we2) mod iter_time）；
   - **Theorem 1**（归纳证明，Appendix A）：loop-free 的 Affinity graph 上保证正确且唯一——维护所有作业对的**相对** time-shift 不变；有环的 placement 候选直接丢弃。
4. **可插拔调度模块（Algorithm 2，§4.2，以 Themis 为例）**：
   - **Step 1 候选发现**：让 Themis arbiter 在拍卖后返回最多 N=10 个 finish-time fairness 等价、但 worker 摆放不同的 placement 候选（改 Themis ≈300 行；总共 Themis+Pollux ≈1000 行）；
   - **Step 2 唯一 shift**：对每个候选并行（多线程）构图+逐链路解优化，按平均 compatibility 排序取 top_placement，再跑 Algorithm 1 得唯一 time-shift；
   - **Step 3 施加**：agent 在 epoch 边界（Themis epoch=10 分钟）延迟**下一个** iteration 的启动——一次性对表成本，非每迭代等待；非兼容作业不受任何约束；
   - **漂移校正**：通信相位起点偏离理想 iteration time 的 5% 才触发调整（噪声/straggler 兜底）。

## 评估（要点，只写读到的数字）

- **测试床**：24 台 ASUS ESC4000A-E10，每台 1×A100（40GB HBM2）+ ConnectX-5 50Gbps RDMA NIC；RoCEv2 + DCB/PFC + DCQCN；一台 Tofino 用流表+物理环回线模拟 13 个逻辑交换机、48 条双向链路、**2:1 oversubscription**；ECN 用 WRED（阈值 1000/2000 cells）、PFC skid buffer 4000 cells；PyTorch 1.8.0 / CUDA 11.1 / NCCL 2.11.4。
- **负载与 trace**：13 个模型（VGG11/16/19、ResNet50、WideResNet101、BERT、RoBERTa、XLM、CamemBERT、GPT-1/2/3、DLRM）等概率出现，训练时长 200–1000 iterations 随机；三类 trace：Poisson（负载 80–100%）、dynamic（新作业陆续到达）、snapshot（全量在场）；作业初始请求 1–12 GPU 随机。
- **摘要口径**：平均/尾部完成时间最高提升 **1.6×/2.5×**，ECN 标记包最高降 **33×**（Intro 另报尾部 vs Themis 2.2× / vs Pollux 2.5×）。
- **Poisson trace（数据并行混合，Fig.11/12）**：Th+Cassini vs Themis 平均 **1.6×** / P99 **1.8×**，且接近 Ideal（独占集群）基线；模型并行作业 **1.2×/1.6×**；Po+Cassini vs Pollux 类似。
- **Dynamic trace 压力测试（Fig.13，DLRM+ResNet50 到达）**：vs Themis **1.5×/2.2×**，vs Pollux **1.6×/2.5×**；DLRM 每迭代 ECN 标记比 Themis/Pollux 平均多 **27×/33×**。
- **全模型并行 dynamic（Fig.14）**：Th+Cassini **1.2×/1.6×**；GPT-2 的 ECN 标记降 **29×**（Fig.14(d)）。
- **多 GPU 服务器（6 台×2 GPU，Fig.16）**：**1.4×/1.9×**——单作业需求超单机时网络竞争仍不可避免。
- **部分兼容（Table 2 五个快照）**：score=1.0 → WideResNet101 138ms vs Themis 205ms、VGG16 148 vs 199（shift 150ms）；score=0.8 → RoBERTa 164 vs 210 仍有增益；score=0.6 → BERT 209 vs 213、VGG19 294 vs 292，增益趋无——Cassini 会主动避免低分共置。诚实细节：snapshot 2 的 ResNet50 为 59 vs 55ms 轻微变差（其需求小，被安排与两作业重叠共存，Fig.15(b)）。
- **开销（§5.7）**：time-shift 调整频率 <**2 次/分钟**（三种快照实测）；128° 离散化档求解耗时数十秒量级（Fig.18 坐标轴口径，精确幅度见原文），5° 档达到 100% time-shift 精度且开销低。

## 批判性评估（Reviewer#2 视角）

1. **指标错位**：标题/摘要讲 "job completion time"，评估主体却是 **iteration time 的 CDF**——无端到端 JCT/完成时间的直接报告；在 Themis 10 分钟 epoch 动态重放置下，iteration 改善如何兑换成作业级完成时间（含被 shift 作业一次性延迟、epoch 级公平性代价）未量化。
2. **规模与时代错配**：24 服务器/50Gbps/2:1 模拟拓扑，最大负载是 8 服务器 hybrid GPT-3（96 层 155GB）——2024 年发表但负载画像偏 2021 世代；LLM 时代单作业跨数百链路、每链路多作业高密度竞争，恰是论文自认"score 随共享作业数下降、留作 future work"的盲区（§6 末段）。
3. **周期性假设的脆弱面**：需离线 profile 每个（模型×batch size×worker 数）组合；而宿主 Pollux 的卖点正是**动态调整** batch size/worker 数——超参一变圆即过期，只能靠 <2 次/分钟漂移调整兜底（5% 阈值为经验值）；dataloader 抖动、梯度压缩、动态 shape 等非周期因素未讨论（§6 只假设不与遗留负载混流、GPU 不多租户）。
4. **对照缺口**：与最直接的同代竞品 Muri/Synergy（多资源 interleaving）只有定位论述、无实验对比；有环候选直接丢弃在定理保证与"候选空间塌缩"间的代价（大规模下多少候选被弃、多少作业退回无 shift）无测量；"避免共享的拓扑感知打包"这一显然替代方案未单独对照（只有不做任何感知的 Random 与 Ideal 两个边界）。

## 与知识库关联

- **[megascale-nsdi24.md](megascale-nsdi24.md)**：万卡**单作业独占** vs 本文**多作业共享集群**——训练网络效率问题的两个世界。MegaScale 在作业**内**做算通重叠/straggler 治理（MFU 55.2% 是独占基线），Cassini 在作业**间**做通信相位错峰；两者合成 compute-communication overlap 的完整两尺度谱系：单作业流水线重叠 ↔ 多作业链路级错峰。
- **[te-ccl-mcf-sigcomm24.md](te-ccl-mcf-sigcomm24.md)**：集合通信调度（job 内 collective 的路由/时序，MCF-MILP）vs 作业放置调度（job 间链路共享的相位编排）——**通信感知的两个层次**，Cassini 明言与 TACCL/BytePS/CLOPT 正交。方法论对照亦有教益：两者都用优化式表述并各有一招"降规模"（TE-CCL 的 AllToAll 特例降纯 LP；Cassini 用 Affinity graph 逃 LCM 爆炸）。
- **[scalo-ran-infocom24.md](scalo-ran-infocom24.md)**：另一域（O-RAN 推理负载）的准入/伸缩调度，方法论三段式同构——**profile 特性曲线 → 数学优化 → 插到现有编排器**；判据从 deadline 预算换成 compatibility score，同样面对"profile 过期即失效"的共享软肋。
- **TOPICS T8**（硬件-网络交叉 / AI 集群网络主题线）：调度侧入口案例——拥塞在成本阶梯上就是"废算力"，Cassini 证明不动硬件、不动协议也能赎回一部分；与 [llm-sched-optimal-sigmetrics25.md](llm-sched-optimal-sigmetrics25.md) 并读可见调度理论的两种随机性假设（排队论式随机到达的**速率分配** vs 周期确定性需求的**相位分配**）。
- **TOPICS T7**（分布式资源组织谱系，用法同 [spin-infocom25.md](spin-infocom25.md) 的 T7 条目）：time-shift 本质是应用层重造**时分复用**——与 TDM/TDMA 信道化思想同构，作用对象从无线时隙换成训练 iteration；调度器"选候选+排序"的插件架构也是机制/策略分离（T4）的一次当代重演。

## snowball 待读清单

1. **Themis（NSDI'20）与 Pollux（OSDI'21）**：两个宿主调度器原始设计（finish-time fairness 拍卖 / goodput 模型）——全部增益在其上叠加，须回读才能校准"调度器本体 vs Cassini 增量"的贡献切分。
2. **Muri（ASPLOS'22）**：同代多资源 interleaving（Blossom 匹配，要求作业共享同一资源组）——本文最强对照却无实验对比，值得独立核验其适用边界。
3. **作者前期 workshop 版（论文引文 [53]）**：单链路几何抽象 + 依赖不公平 CC——对照 NSDI 版增量路径（优化式/Affinity graph/Theorem 1/去掉 CC 假设）是 workshop → 会议进化的范文。
4. **Shockwave（NSDI'24）**：related work 点名的同会同代 RDMA 网络感知调度器，横向校准 2024 年网络感知调度的水位。
5. **TACCL（ATC'23）/ CLOPT**：job 内通信调度线的上下游（TE-CCL 笔记谱系的延伸），检验"正交性"声明在组合系统中是否真的成立。

## 实验扩展设计（挂 labs，E 级草案；挂 T8-hardware-labs / T7-p2p-labs）

- **E1 相位错峰收益边界的模拟刻画**（纯离线模拟，零硬件）：
  - 假设 **H1**：compatibility score 与实际增益单调但非线性，且 score<0.6 存在增益断崖（论文 Table 2 仅 5 快照、≤3 作业的样本量）；
  - 方法：合成周期波形作业（随机 iteration 时长、多 Up/Down 相位、随机带宽占比），实现 Table 1 的离散角度扫描优化，在容量约束下把逐角度超容需求线性折算成 iteration 拉长，扫 score 网格画 gain-score 曲线；
  - 判据/证伪：若 0.6–1.0 区间增益平台化或非单调，则"按 score 排序选放置"的决策规则在本设定下不成立。
- **E2 共享作业数 K 的可扩展性**（trace 驱动模拟）：
  - 假设 **H2**：单链路共享作业数 K 增大时统一圆相位密度饱和，最优 score 随 K 单调下降、求解耗时超线性上升（论文自认未研究的因子，§6 末段）；
  - 方法：随机生成 K=2..16 个作业（iteration 时长 50–500ms），解 Table 1，记录 score 与求解时间随 K 的曲线；
  - 判据/证伪：若 score 不随 K 显著下降（随机相位天然错峰），则"必须显式调度"的前提弱化——拥塞若只来自少数重合，随机放置已够，Cassini 的价值区间需重新界定。
- **E3 最小动机实验的降级复现**（单机 2 进程 + tc 塑造瓶颈；无 RDMA 属降级，只验定性方向）：
  - 假设 **H3**：论文 Fig.2 的错峰收益方向（1.26× 幅度环境依赖）在 NCCL Ring-AllReduce + 人为瓶颈下可定性复现；
  - 方法：单机两进程 DP 训练两个小模型，`tc` tbf/netem 塑造共享瓶颈，作业启动前 sleep(t) 实现 time-shift，对比 P90 iteration 时长分布；
  - 判据/证伪：若错峰后无改善，则结论限定于 RDMA+DCQCN 场景（TCP/NCCL 流控行为不同），并如实记录 tc 瓶颈下 ECN 不可观测对度量的影响。
