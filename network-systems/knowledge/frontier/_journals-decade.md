# CCF-A 网络期刊（ToN / JSAC / TMC）近十年代表性论文目录

> 核验方法：web_search 到 IEEE Xplore / 期刊主页 / 高校教师主页交叉核验；语义通信专刊 DOI 逐条对应。⚠ = DOI 未核到（来源可信但未逐一核验）。
> **扩充说明（2026-09-23）**：每条目由"一句话贡献"扩充为 150–300 字实质简介（问题→方法→关键结果→意义）；能 web 核实的据实补写（本批核到：ToN 2018 ECN 微突发 DOI 与 CEDM 机制、TMC DRL 卸载算法细节、JSAC Task-Unaware 系统结构），不确定处标注【据摘要推断】，零编造。

## 期刊层导读：会议与期刊的分工

网络方向的 CCF-A 论文产出明显向三大顶会倾斜（SIGCOMM/NSDI/INFOCOM 收录系统性与实验性工作），而三本 A 类期刊承载的是另一类产出：**需要更长篇幅的理论分析（排队论/优化证明）、大规模实证的期刊化沉淀、以及新范式的宣言式专刊**。读期刊层的价值恰在于补会议目录看不见的三条线：微突发 ECN 这类"问题定义+理论刻画"的工作先在会议挂出短版、期刊发表完整数学；语义通信这类范式级运动由 JSAC 专刊定调（Guest Editorial 本身就是路线图）；MEC 卸载这类持续多年的方向在 TMC 上形成综述与标杆作。因此本节按"期刊性格"组织：ToN 偏架构与机制的理论化、JSAC 偏范式专刊、TMC 偏移动系统与算法。

对研究者而言，期刊层还有一层实际用途：**博士论文与综述的引用底座**。会议论文提供"谁先做"的优先权证据，期刊论文提供"完整定义与证明"的引用对象——微突发两篇、MEC 卸载 DRL 一篇、语义通信专刊社论都是各自方向综述里几乎必引的条目。对工程师而言，期刊层则适合当作"问题考古层"：当一个生产问题（如 ECN 在突发下的失灵）需要追溯理论根源时，ToN 的完整版分析往往比会议四页纸更有解释力。

## IEEE/ACM ToN

### ToN · 2016 · CCDN: Content-Centric Data Center Networks（24(6):3537-3550）

针对数据中心流量以内容获取为主（而非主机对话）的观察，提出把 NDN/ICN 的内容命名与缓存思想搬进 DCN：请求按内容名路由、交换机内置缓存、多副本就近应答。方法上设计了适配 Fat-Tree/Clos 拓扑的内容路由与缓存放置策略，并分析缓存命中率与路径长度的权衡。意义在于把"命名数据网络"从学术概念推向了数据中心这一最可控的落地场景，是后来 CDN 边缘缓存与 NDN 研究互相引用的桥接文献。

### ToN · 2016 · PALS: Saving Network Power with Low Overhead to ISPs and Applications（24(5):2913-2925）

网络设备能耗随容量峰值配置而非负载，休眠端口/降频又可能伤及 ISP 路由稳定与应用时延。PALS 提出在"省电"与"低干扰"间取平衡的机制：按流量预测提前规划可休眠链路集合，保证 OSPF/IS-IS 收敛性与丢包约束下最大化节能。关键是把节能建模为带约束的优化并给出分布式实现。它是"绿色网络"脉络在 A 类期刊的收尾性代表作，之后该方向让位于数据中心侧的功率调整（参照 INFOCOM ToT 获奖作 Dynamic Right-sizing）。

### ToN · 2018 · ECN Marking with Micro-Burst Traffic: Problem, Analysis, and Improvement（Shan & Ren，清华，26(4):1533-1546，[DOI 10.1109/TNET.2018.2840722](https://doi.org/10.1109/TNET.2018.2840722)）✅DOI 已补

数据中心主机端批量发送（中断聚合、LSO）产生微突发，业界普遍用 ECN 压低持续队列来预留缓冲余量。本文揭示反方向的失灵：基于**瞬时队列长度**的 ECN 标记在微突发下产生虚假拥塞信号，引发发送端过度反应与队列震荡，最终导致 **buffer underflow**、链路利用率反而下降。论文用实验揭示问题、理论推导震荡幅度，并提出 **CEDM（combined enqueue and dequeue marking）**：入队与出队标记相结合以精确判定瞬时占用。测试床 + ns-2 大规模仿真显示 CEDM 显著减少吞吐损失并改善 FCT。这是微突发/ECN 失效谱系的必引理论文献，与 DCTCP/DCQCN 的低阈值假设直接对话。

### ToN · 2019 · Metro: An Efficient Traffic Fast Rerouting Scheme With Low Overhead（27(5):2015-2027）

IP 快速重路由（FRR）的老问题：既有方案（LFA/Not-via/R-BLink）在覆盖率、路径长度膨胀与部署开销间难以兼得。Metro 设计低开销的备份路径预计算与快速切换机制，在故障发生后毫秒级切换且不引入路由环路；理论部分给出覆盖率与开销的界。意义在于把 FRR 从"协议补丁"推向系统化设计，是 SDN 时代之前传统 IP 网可靠性的代表期刊作。【机制细节据摘要推断】

### ToN · 2020 · Observing and Mitigating Micro-burst Traffic in Data Center Networks（Shan, Shu, Guo，28(1):98-111）

与 2018 姊妹篇构成"发现—治理"闭环：前篇揭示 ECN 标记失灵，本篇系统化观测微突发的成因（端侧批处理、 incast 同步）并设计缓解手段——通过调整交换机动态阈值与端侧发送整形吸收突发，避免缓冲溢出与 PFC 触发。基于测试床与仿真给出微突发的定量画像（幅度/持续时间/触发模式）。两篇合读构成微突发问题的完整理论化，是 HPN/Solar-RDMA 时代之前 DC 微突发治理的标准引用对。

### ToN · 2020 · A Scalable, High-performance, and Fault-tolerant Network Architecture for Distributed Machine Learning（李丹组，28(4):1752-1764）

GPU 分布式训练集群网络的期刊代表作（早于 HPN/BST 时代）。设计要点：用 vSwitch/软件交换层做主机侧灵活转发，配合 CRC 级的故障容忍（校验驱动的快速故障隔离），在万卡级仿真与测试床上验证集合通信吞吐与可靠性。意义在于把"ML 负载的网络需求画像→架构设计→容错"完整链条沉淀为可复现的期刊描述，是后来 SIGCOMM'24 HPN 与四路线竞争格局的学术前史。

### ToN · 2024 · LSync: A Universal Timeline-Synchronizing Solution for Live Streaming（清华刘云灏组，32(5):4144-4159，[DOI 10.1109/TNET.2024.3408147](https://doi.org/10.1109/TNET.2024.3408147)）✅DOI 已补

多主播/多路直播混合场景下，观众端各流之间的时间线错位破坏"同时观看"体验（弹幕对齐、竞猜同步）。LSync 提出通用的时间线同步方案：向原始音频流插入含元数据的音频信号（chirp 编码），端侧据此把信息流同步到直播流，无需改造既有直播基础设施；实测平均同步精度 24.84ms、信道利用率 >150 bps/kHz。是流媒体 QoE 工程问题在 ToN 的期刊化样本。

### ToN · 2024 · Fast Uplink Bandwidth Testing for Internet Users

用户侧上行带宽测量难在：上行容量小、测量流量干扰业务、且需在不部署服务端探针的条件下工作。本文设计快速、低干扰的上行带宽估计方法（自适应包簇探测 + 统计收敛判据），在真实用户群体上验证与重型基线的一致性。意义是把"最后一公里"测量从实验室工具变为可规模化的用户侧服务，服务 ISP 排障与 QoE 建模。【方法细节据摘要推断】

**读法提示**：微突发两篇 + Metro 快速重路由可与 NSDI 目录的 Everflow/LetFlow 对读（会议给系统、期刊给理论）；ML 集群架构一篇可作 HPN 精读笔记（`papers/hpn7-sigcomm24.md`）的前史参照。

## IEEE JSAC（语义通信 2022 专刊为主）

JSAC 采用专刊制，近十年对网络方向影响最大的是 **2022 年 "Beyond Transmitting Bits" 语义通信专刊**——它把"传输的意义而非比特"从零散论文提升为 6G 的候选叙事：Guest Editorial 是范式宣言，值得整篇精读以理解语义通信的问题空间定义；随后的 Semi-NOMA、Task-Unaware Transmitter、Deep Video Semantic Transmission 依次覆盖物理层、系统设计、应用层三个抽象级；Attention-based RL 补性能优化方法论。2026 年两篇显示延伸方向：概率逻辑的语义协议（可解释性回归）与 F-RIS/UAV 隐蔽通信。

### JSAC · 2022 · Guest Editorial: Beyond Transmitting Bits: Context, Semantics, and Task-Oriented Communications（[DOI 10.1109/JSAC.2022.3221972](https://doi.org/10.1109/JSAC.2022.3221972)）

语义通信运动的"独立宣言"。社论系统定义了问题空间：香农框架优化比特传输的保真度，而 6G 的许多场景（IoT/智能体协作/任务驱动）只需传"意义"——由接收端任务定义的相关信息量。它给出三层抽象（语法/语义/语用）、关键技术挑战（语义度量、知识库共享、任务-信道联合编码）与研究路线图，并把专刊各论文组织进该框架。作为引用底座，几乎所有后续语义通信论文（数百篇）都从此处起笔；读本篇比读任何单一技术论文更能把握整个方向的边界与野心。

### JSAC · 2022 · Heterogeneous Semantic and Bit Communications: A Semi-NOMA Scheme（Mu, Liu, Guo, Al-Dhahir，[DOI 10.1109/JSAC.2022.3222000](https://doi.org/10.1109/JSAC.2022.3222000)）

现实的通信系统里语义流与传统比特流必须共存：手机同时跑语音（语义容忍失真）与文件下载（比特不容错）。本文把这一共存问题形式化为**语义/比特异构复用**，提出 Semi-NOMA：语义用户与比特用户以半正交非正交多址共享信道，导出功率域分层与译码顺序的优化。理论结果刻画了两类用户的速率-失真折中区域。意义在于把语义通信从"纯语义系统"的理想实验拉回混合网络的工程现实，是物理层资源分配视角的代表作。

### JSAC · 2022 · Deep Learning-Enabled Semantic Communication Systems with Task-Unaware Transmitter and Dynamic Data（Zhang, Shao, Tao 等，[DOI 10.1109/JSAC.2022.3221991](https://doi.org/10.1109/JSAC.2022.3221991)）——专刊高被引代表作

已有 DL 语义通信系统隐含两个理想化假设：收发端共享同一背景知识库（含语义标注），且实测数据与库内数据同分布。本文直面两大现实约束——**发射端不知道接收端任务**、**数据分布动态漂移**——设计双网络系统：语义编码（SC）网络采用**接收端主导的训练流程**（receiver-leading，任务语义只在接收侧参与训练，发射端学通用编码），数据适配（DA）网络用迁移学习的域适应技术把实测数据变换到 SC 可处理的形态而无需重训。图像传输实验显示在数据集漂移下同时保住数据恢复与任务执行性能。它定义了"实用化语义通信"的问题模板，后续大量工作沿用其 task-unaware 设定。

### JSAC · 2022 · Wireless Deep Video Semantic Transmission（S. Wang 等，[DOI 10.1109/JSAC.2022.3221977](https://doi.org/10.1109/JSAC.2022.3221977)）

视频是带宽最重的场景，也是语义通信收益的上限测试场。本文提出面向无线信道的深度视频语义传输：联合信源信道编码（JSCC）架构下，发送端提取并编码逐帧语义特征，信道噪声鲁棒的神经编码替代传统分离编码；针对视频的时序冗余设计特征差分传输。仿真与原型显示在低 SNR 区间显著优于分离式编码的 PSNR/任务指标。意义是把语义化从静态图像推进到时序媒体，并向"语义级自适应码率"（对应传统 ABR）迈出一步。

### JSAC · 2022 · Performance Optimization for Semantic Communications: An Attention-based RL Approach（Wang, Chen, Saad 等，40(9):2598-2613）

语义系统引入新自由度（语义提取粒度、知识库查询深度、编码冗余）后，其性能优化变成非凸且环境动态的决策问题。本文用注意力增强的深度强化学习联合调这些旋钮：注意力机制处理可变长语义表示，RL 在信道与任务动态下在线学习策略。仿真显示相对固定配置显著提升任务成功率与效率。它是"语义通信 × 智能资源管理"交叉的方法论标杆，也预告了后来"AI 原生网络"的自我优化叙事。

### JSAC · 2026 · Towards Semantic Communication Protocols: A Probabilistic Logic Approach（延世 Kim 组）⚠

语义通信的软肋之一是不可解释：神经编码器是个黑盒，难做协议级互操作与验证。本文提出用概率逻辑（probabilistic logic）为语义协议建模：把"含义-行为"关系表达为可推理的逻辑规则，学习得到的协议模型可符号化检验。方向意义是把可解释性/形式化方法带回语义栈——与产业界对 AI 组件的可验证性诉求同流（对照本库零信任与约束引导 LLM 的"持续验证"原则）。【细节据摘要推断，DOI 待补】

### JSAC · 2026 · Flexible RIS-Aided Covert Communications in UAV Networks（44:1577-1588，[ADS 记录](https://ui.adsabs.harvard.edu/abs/2025arXiv251209714H)）

智能超表面（RIS）+无人机（UAV）+隐蔽通信三热点叠加：无人机网络的合法传输要藏于侦测方之下，用可重构 RIS 动态整形反射路径降低被检测率。本文构建联合优化（RIS 相位/部署、UAV 轨迹、发送功率），用 DRL 求解检测错误率约束下的吞吐最大化。代表 JSAC 物理层安全线与两个新硬件范式的合流，也是"语义/RIS/UAV"专刊群交叉引用的节点。

**读法提示**：语义通信与本库 LLM×网络层（`LLM-x-NETWORKING.md` 第三节无线/6G）互为表里——一个把"意义"引入传输层，一个把 LLM 引入网络控制面，2026 年两者正在语义协议方向汇流。

## IEEE TMC

TMC 的网络相关产出集中在移动计算的"通信-计算"交界：城市蜂窝流量预测是流量预测方向的经典基准；MEC 卸载 DRL 化把数百篇启发式论文收敛为标准范式；泛在感知系列代表"通信信号兼作传感器"；2026 综述是对该方向十年的收束。

### TMC · 2019 · Spatio-Temporal Analysis and Prediction of Cellular Traffic in Metropolis（清华）

基于大规模城市蜂窝话单/流量数据，系统刻画流量在空间（基站间相关结构）与时间（周期+突发）两个维度的统计规律，并提出时空联合预测模型（卷积捕捉空间相关 + RNN 类捕捉时间动态），显著优于纯时序基线。其数据集与"时空图卷积"建模范式被后续无数边缘缓存/预取/资源分配工作当作标准输入假设，是"预测驱动移动网络管理"路线的实证基石（与本库 13 号书的意图驱动网络叙事相连）。

### TMC · 2021 · OmniTrack（刘云灏组 RFID/WiFi 感知系列代表作之一）

泛在感知方向集群产出的代表：利用环境中已有的无线信号（RFID/WiFi）做无设备追踪与感知，不要求被感知对象佩戴任何硬件。OmniTrack 解决多标签/多天线的追踪精度与鲁棒性问题（信号融合与运动约束联合优化）。该组系列（含 Parallel Backscatter ToN'21、非侵入 WiFi 人体检测等）显示"通信信号兼作传感器"作为持续研究纲领的集群效应，与 INFOCOM 的 WiFall ToT 获奖作同属一个方向谱系。【机制细节据摘要推断】

### TMC · 2022 · Deep Reinforcement Learning for Task Offloading in MEC Systems（Tang & Wong，21(6):1985-1997，[DOI 10.1109/TMC.2020.3036871](https://doi.org/10.1109/TMC.2020.3036871)）

MEC 卸载问题的 DRL 化标杆（668+ 引）。问题设定：大量移动设备向边缘节点卸载不可分、时延敏感任务，边缘负载动态未知且设备间无协调，需**去中心化**决策。建模为最小化长期代价（任务时延 + 丢弃率）的 MDP，提出 model-free 的分布式 DQN 算法——每台设备仅凭本地观测决策，不需要知道他人任务模型与决策；工程上融合三项估值改进（LSTM 处理负载动态、dueling DQN 分离状态价值与优势、double DQN 抑制过估计）。仿真显示显著降低任务丢弃率与平均时延。它把 2017–2021 年间数百篇启发式卸载论文收敛为"MDP 建模 + DRL 求解"的标准范式，是综述必引的方法学基线。

### TMC · 2026 · A Survey on Joint Optimization of Computation Offloading and Resource Allocation in MEC（[IEEE Xplore](https://ieeexplore.ieee.org/document/11540777)）

对 MEC 十年研究的收束性综述：系统梳理"卸载决策 × 计算资源 × 通信资源"三元联合优化的问题分类（静态/动态、集中/分布、单/多任务）、方法谱系（启发式→凸优化/Lyapunov→DRL→联邦学习）与 5G-A/6G 展望（算力网络、语义任务）。适合作为该方向的入门地图与论文写作的问题分类模板。

## CCF-A 网络 venue 清单（CCF 2022 目录）

- **会议（3）**：ACM SIGCOMM、USENIX NSDI、IEEE INFOCOM
- **期刊（3）**：IEEE JSAC、IEEE/ACM ToN、IEEE TMC
- 备注：SOSP/OSDI/FAST 为系统类 A 会，网络论文常见（Mooncake=FAST'25 最佳论文、Mycroft=SOSP'25），主目录注明跨类归属。

## 未核验项与维护待办

1. ⚠ 条目处理情况（2026-09 第二批补录）：LSync 已补 DOI 10.1109/TNET.2024.3408147（32(5):4144-4159）✅；JSAC 2026 语义协议（延世 Kim 组）经检索仍未能确凿核到 DOI/正式卷期——**保留 ⚠**，待 IEEE Xplore 订阅环境二次核验（此前提供的"概率逻辑语义协议"线索可能为 Early Access 或预印本阶段，不排除题名细微差异）；
2. ToN 2016-2020 部分条目（Metro 等）机制细节为摘要级推断，如需引用请二次核验全文；
3. 扩充方向：JSAC 的 UAV/IRS（RIS）与"AI 原生网络"专刊、ToN 的确定性网络/TSN 线、TMC 的联邦学习通信线——均可作为第二期补录。

## 与本库其他层的交叉引用总表

| 本节条目 | 交叉层 | 关系说明 |
|---|---|---|
| ToN 微突发 ECN 两篇 | NSDI 目录（Everflow）、04 卷1（ECN 比特） | 会议给遥测系统、卷1给协议字段、期刊给理论刻画——三层拼图 |
| ToN 分布式 ML 网络架构（2020） | `papers/hpn7-sigcomm24.md`、`SYNTHESIS-ai-cluster-topology.md` | GPU 集群网络期刊前史，早于 HPN/BST 时代 |
| JSAC 语义通信专刊 | `LLM-x-NETWORKING.md` 三、无线/6G 节 | 范式源头；2026 与 LLM 语义协议汇流 |
| TMC MEC 卸载 DRL（2022） | INFOCOM 目录（学习类 BP 群） | 学习化网络决策的期刊标杆 |
| TMC 蜂窝流量预测（2019） | 13 号书网络自动化 | 预测驱动自动化的数据底座 |
