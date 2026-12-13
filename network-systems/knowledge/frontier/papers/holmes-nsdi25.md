# Holmes: Localizing Irregularities in LLM Training with Mega-scale GPU Clusters（NSDI 2025）

## 元信息

- **作者**：Zhiyi Yao*、Pengbo Hu*、Congcong Miao*、Xuya Jia、Zuning Liang、Yuedong Xu（通讯）、Chunzhi He、Hao Lu、Mingzhuo Chen、Xiang Li、Zekun He、Yachen Wang、Xianneng Zou、Junchen Jiang（*共同一作；复旦 + 腾讯 + UChicago）
- **venue**：USENIX NSDI 2025，pp.523–534（本库语料 nsdi/2025）
- **本地 PDF**：`data/venues/pdf/nsdi/2025/0292-holmes-localizing-irregularities-in-llm-training-with-mega-s.pdf`（19 页）
- **读法**：✅ 全文级——pypdf 抽取全文（92,334 字符）通读正文 + 附录 A–F；图内数字以正文口径为准

## 一句话与向外行解释

**一句话**：万卡 LLM 训练里那些"不报错、只是迭代变慢"的无声异常（irregularity）比故障更耗 GPU 时——Holmes 只记通信算子日志（CommOps log），用 Random Forest 找异常算子、在通信算子图（COG）上 BFS/DFS 反推 straggler、再跨迭代 MAP 归因到具体设备；97.21% 定位精度、30.3 秒内完成（较传统 6.52×）。

**外行版**：上万张 GPU 合唱一首要唱几个月的歌，个别成员跑调（变慢）但从不缺席（不报错），指挥只能整团陪它慢——这种"无声跑调"每月白烧 30+ 小时 GPU，人工查一次要 4 小时以上。Holmes 不给每人戴昂贵心电仪（全算子 profiling），只记"谁在等谁说话"（通信算子的起止与耗时）：跑调者的邻居都会在通信处干等，顺着等待链回溯，就能把跑调的人、甚至坏掉的那段线路揪出来。

## 问题（§1–3 实证画像）

1. **无声 irregularity 比故障更贵**（>10,000 H800 生产集群 3 个月实测，352–8192 卡，LLaMA/LLaMA2/GPT3 类 + TP/DP/PP/SP/EP 混合并行）：
   - 频次碾压：irregularity 平均 778 次/天（3072 卡）、1047 次/天（4096 卡）；故障 ≤3 次/天、概率 <10⁻³、仅 40% 的天发生；
   - 浪费相当或更甚：8192 卡因 irregularity 月浪费 **32.38 小时**；
   - 人工定位 86.2% 超 4 小时（故障诊断 84.7% 在 2.5 小时内——诊断已标准化，定位仍靠经验）；
   - 成因谱系（附录 A，3 个月人工确诊 126 个异常设备）：GPU 58.7%、NIC 18.3%、link 9.5%、switch 4.8%、CPU 3.2%。
2. **静默性击穿现有工具**：不中断训练 → 无错误日志，error-log 驱动的诊断（含 MegaScale 式可视化）根本不触发；网络监控只见链路吞吐、GPU 监控粗且噪；torch profiler 记全算子则显著拖慢训练——粒度-开销两难。
3. **传播混淆**：集合通信强同步（All-Reduce 等最慢者），单点异常让同组乃至跨组 GPU 同时"变慢"，且可传播多跳——海量 GPU 的 irregular 日志互相干扰，难以指认源头。
4. **误报代价高 + 形态谱系宽**：错隔离正常设备浪费算力且问题仍在；三类形态——abnormal spike（随机偶发剧烈）、performance fluctuation（高频微弱、有周期性）、persistent degradation（持续退化）——成因横跨 GPU 执行（spike 的 34.6%）与机间网络（41.6%：fabric/link flapping/NIC）。

## 设计（§4，四件套）

1. **CommOps log + RF 异常算子检测**（§4.2）：
   - 只记通信算子（条目 = pattern/elapsed/timestamps/communicator/rank 等）——通信算子数远少于计算算子，开销近零（实测 0.19%@6144 卡、单算子 <2µs），且计算异常可见（GEMM 慢 → All-Reduce 起点推迟）；
   - 选型有诚实负结果背书（§6）：曾试 RNIC QP 遥测按 chunk 记录可完整重建通信，但 10,000 RNIC 产生 >10TB/迭代、超出实时处理能力——CCL 中心设计是被数据量逼出来的；
   - 检测用 **Random Forest**，特征 = 均值/std、z-score、四分位数、IQR、固定特征（rank/数据量/pattern）+ 全局信息（迭代时长、窗口内算子均值）——解决 3-sigma 失效场景（0.02ms→1ms 的 50× 小算子 vs 1000ms→3000ms 的 3× 大算子，单看比率会抓错人）；
   - **漂移自适应**：月度迭代时长漂移 +5.92%/+7.03% 使 RF 退化，Holmes 不重训而是定期**直接平移训练好树节点的属性阈值**（如 iteration_time 判据 +0.2s），免标注免增量训练。
2. **COG（Communication Operator Graph）与分组重构**（§4.3.1）：朴素二部图（算子×GPU）在 4096 卡×4000 算子/日志时边数达 6.71×10¹⁰ 不可行；利用 NCCL communicator 的**通信组**概念（DP/TP/EP 组有固定 GPU 集合；DP 与 EP 组通常重合故合并，PP 仅 2 卡不并）把 GPU 集换为组集合、边稀疏存储——图规模坍缩到可搜索。
3. **BFS/DFS 图搜索 + progressive fetching**（§4.3.2，Algorithm 1）：
   - **CC 用 BFS**：组内所有 GPU 的同一算子都异常 → 判网络因；若某 GPU 的该算子正常 → 它就是被等待的 straggler，回溯其前序算子（异常则递归，无异常则判该 GPU 计算慢）；
   - **P2P 用 DFS** 沿流水线段递归：peer 算子也异常 → 网络因；仅本端异常 → 本端在等 peer 就绪，回溯 peer GPU 前序算子；
   - 日志**只从被遍历的 GPU 拉取**：单次定位数据量 24.36GB → 0.84GB（-96.6%）。
4. **跨迭代 MAP 归因**（§4.4）：
   - irregularity rate R(x) = 异常算子时长序列与迭代时长序列的 Pearson 相关（窗口默认 100 迭代）；
   - 计算因直接把 R 累积到涉事 GPU，网络因沿通信路径遍历 link/NVLink/switch 累积；
   - 累积用 **MAP + Beta 先验** Be(α·p(d), α·(1−p(d)))（p(d)=生产经验的设备异常率），并加**拓扑衰减** H(d)=ln(C(d)+ε−1)/C(d) 防 spine 交换机吸收下级设备的 irregularity rate（I(C)≈I(A)+I(B) 的归因不公平问题）；
   - 输出 top-K 设备（默认 K=2）。

## 评估（§5，只写读到的数字）

- **RF 检测**：各规模 F1 >0.89；4096 卡 0.93（超 3-sigma +0.31、KNN +0.11、SVM +0.07）；Gini/Entropy 准则 F1 92.1%/92.7%@3072 卡，precision >0.9、recall >0.85。
- **漂移自适应**：3072 卡一个月、周级调参——Holmes F1 始终 >0.917，naive RF 从 0.922 跌到 0.906；调参特征 mean 优于 P75/P99（尾部延迟对 irregularity 过敏）。
- **端到端定位精度**（trace-driven，人工诊断为 ground truth）：2048 卡 **97.2%（headline 97.21%）**；8192 卡 88.2% vs RW（微服务随机游走 RCA 改造）78.0%、Seer（NN 检测器改造）80.7%。
- **按并行维度**：3D 中位 94.6%、4D 89.6%、6D 86.0%（并行越复杂通信图越难拆）。
- **监控数权衡**：单 pivot GPU 监控下 2048/3072/4096 卡精度 91.6%/88.0%/71.1%；4096 卡增加监控 GPU 可到 100%。
- **δ 敏感性**：有效区间 [1.06, 1.12]（<1.04 分不清正常波动，>1.12 漏掉轻微 fluctuation），默认 δ=1.1。
- **生产级 testbed**（9 台 CPU 机仿 GPU log writer + 真 Clos/TCS8400 数据面）：检测延迟单卡日志 <400ms（15min 窗 + 9–10K 算子 375.7ms）；端到端定位 2048→8192 卡 15.5→30.3s，3072 卡 21.2s（较传统 3-sigma 全量日志 -87.8%，Abstract 口径 6.52×）；96.2% <30s、P99 32.8s。
- **logger 开销**（真实集群）：0.064%@1024 卡、0.083%@3072、0.19%@6144。
- **分形态诊断精度**：spike 90.7%、fluctuation 93.0%、degradation 93.2%；MAP 先验较无先验线性累积极限 +3.3%@8192 卡。
- **案例**（DP96×PP8×TP4@3072 卡，irregular 迭代 10.1s）：从 GPU0 异常 Send 出发 DFS 穿 PP 组 → GPU2304 异常 All-Reduce → BFS DP 组 24 发现 GPU2572 的 All-Reduce 正常（=straggler）→ BFS TP 组 402 定位 GPU2574 计算慢；全程仅访问 106/3072 个 GPU；隔离其节点后吞吐 85.43→90.62 samples/s。
- **fluctuation 周期性**（附录 B）：DFT 谱峰 0.144/0.288/0.432（周期 6.94/3.47/2.31 迭代），与 spike 是不同性质的 irregularity。

## 批判性评估（Reviewer#2 视角）

- **headline 数字的语境**：97.21% 出现在 2048 卡；8192 卡降到 88.2%；单 pivot 监控下 4096 卡仅 71.1%（靠加监控 GPU 才回 100%）——精度对规模/监控数的完整权衡面只局部披露。ground truth 是人工诊断（126 设备/3 月），而人工定位自身 86.2% 超 4 小时且依赖经验，标签质量与标签成本未被讨论。
- **原型是 CPU 仿真而非真实训练**：30.3s/6.52× 的时延数字来自"CPU log writer 模拟 GPU 训练"的 testbed（保通信日志时间保真），检测/分析延迟在真实 GPU 负载与真实日志规模下的表现未验证（logger 开销 0.19% 倒是真实集群测的）。
- **RF 标签来源语焉不详 + 基线错位**：训练集称"几小时日志手工构建"，异常算子标签如何产生未详述；与 Minder（字节，同问题空间的生产系统）等无任何在线对比，基线是从微服务领域搬来的 Seer/RW——同为生产系统却缺同域对照。auto-tuning 只平移属性值（mean-shift 情形），对方差/形状漂移是否有效未验证。
- **算法正确性建立在强假设上**："组内同算子全异常=网络因"在 ring/recursive doubling 等算法拓扑下未必成立（链路异常可能只慢部分 rank）；"多类型异常不同算子共现概率低"支撑的逐算子独立处理在多异常并发（K≥2）时未系统评估；Discussion 自认未建模算子内部实现、未融合资源指标。

## 与知识库关联

- **megascale-nsdi24.md**：MegaScale 的可观测性（心跳 + CUDA 级热图）面向**报错类故障**，Holmes 是其 straggler/异常定位叙事在"无声 irregularity"上的专门化——megascale 笔记的 snowball 清单已点名本文"补第 3 条批评"；§3.1 的频次/浪费时长实测（778–1047 次/天 vs 故障 ≤3）正是 MegaScale 稳定性讨论的量化延伸。
- **可靠性三部曲定位**（对齐 mycroft-sosp25 / minder-nsdi25 的分工表）：

| 维度 | Minder（NSDI'25，"判"） | Holmes（NSDI'25，"定位"） | Mycroft（SOSP'25，"看"） |
|---|---|---|---|
| 信号 | 机器级监控指标**相似性** | 通信算子日志**依赖回溯** | NCCL 内部 chunk/flow **状态追踪** |
| 粒度 | 秒级指标（无训练过程感知） | 算子级（训练过程感知） | CCL 内部（组件级） |
| 回答 | 哪台机器坏 | 哪个算子/哪台 GPU/哪段网络是源 | 通信卡在哪个组件/哪一跳 |
| 侵入度 | 旁路拉取 | 通信库之上加 logger（插桩细节未详述） | 直接改 NCCL 源码 |

  Holmes 的"等待关系反推 straggler"与 Mycroft 的依赖链传播分析同构；三方对照给出"观测侵入度 vs 归因层级"的设计光谱。
- **TOPICS T6（运维演进）**：Holmes 是"结构化遥测→自动根因定位"阶梯在训练域的实例——遥测锚在**应用语义**（通信算子）上而非包级/指标级；**TOPICS T8（硬件-网络交叉）**：训练网络可观测性——spike 成因 41.6% 在网络（link flapping/fabric/NIC），网络健康度直接换算成训练吞吐，是"网络=LLM 血液循环系统"叙事（LLM-x-NETWORKING）的故障侧注脚。
- **方法论对照**：与 Mooncake 同走"生产实测画像（§3）先行→设计跟随实证"的工业系统论文范式；δ-irregularity 的窗口相对值定义与 Minder 的 continuity 确认同属"用时间持续性压噪声"家族手法。

## snowball 待读清单

- **Seer**（本文 ML 基线 [16]，微服务 QoS 违例的 NN 检测定位）与 **Weng et al., IEEE/ACM ToN'18**（[59]，微服务图随机游走 RCA，RW 基线）——理解"微服务 RCA 移植到训练域"改了什么；
- **MegaScale（NSDI'24）**（本库已精读）——报错故障 vs 无声 irregularity 的可观测性分工；
- **Minder（NSDI'25）/ Mycroft（SOSP'25）**（本库已精读）——三部曲对照重读，重点比"信号粒度-侵入度-归因层级"三轴；
- **NCCL communicator/通信组机制**——COG 分组重构的工程基座，也是 Holmes 灵活适配多维并行的原因；
- **C4（HPCA'25）**（minder 笔记引入）——"检测→定位→优化"谱系的第三环，与本文互补验证。

## 实验扩展设计（挂 labs，E 级草案）

**E-HO1 CommOps 合成日志上的检测器复算**（挂 `labs/T6-automation-labs.md`，纯 CPU）
- 假设 H1：RF 对 3-sigma 的 F1 增益主要来自"窗口全局特征（迭代时长/算子均值）+ 固定特征"的联合，而非 RF 模型本身；
- 方法：合成 3D 并行算子时间线（正常 + 注入 50× 小算子 / 3× 大算子两类异常），实现 RF / 3-sigma / 3-sigma+全局特征三路对比，复测 F1 差；
- 判据：复现 0.2–0.3 的 F1 差距量级；证伪点：若 3-sigma 加全局特征后追平 RF，则论文贡献主要在特征工程而非检测模型。

**E-HO2 COG 图搜索的传播混淆压力测试**（挂 `labs/T8-hardware-labs.md`，离散事件仿真）
- 假设 H2："组内正常算子所在 GPU=straggler"的推断规则在级联传播与双异常并发下 top-K 定位精度仍 >85%；
- 方法：生成 4096 卡多维并行 COG，注入单/双异常设备（GPU 慢/链路慢/交换机慢），跑 Algorithm 1 的 BFS/DFS，扫异常持续时长与传播跳数；
- 判据：top-K 命中率曲线；证伪点：传播超一跳或多异常时精度崩塌（论文单 pivot 监控 4096 卡仅 71.1% 已暗示此风险面）。

**E-HO3 MAP 归因的先验敏感性**（挂 `labs/T8-hardware-labs.md`，在 E-HO2 之上）
- 假设 H3：无 Beta 先验/无拓扑衰减时 spine 交换机系统性吸收下级 irregularity rate（I(C)≈I(A)+I(B)），MAP+衰减贡献 ≥3%（论文只报 +3.3%@8192）；
- 方法：在仿真拓扑上加 R(x) 累积与衰减模块，对生产经验先验 p(d) 扰动 ±50%，比较 top-1 设备归因正确率；
- 判据：正确率对 p(d) 扰动的敏感度；证伪点：若结果随 p(d) 大幅波动，说明"生产经验先验"是隐藏的强依赖，跨集群迁移性存疑。
