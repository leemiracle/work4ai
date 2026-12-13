# Differentiated FRL Traffic Offloading on SAGIN（IEEE TMC'24）— 精读笔记

## 元信息

- **论文**：Differentiated Federated Reinforcement Learning Based Traffic Offloading on Space-Air-Ground Integrated Networks
- **作者**：Yeguang Qin、Yilin Yang、Fengxiao Tang（通信作者）、Xin Yao、Ming Zhao（中南大学计算机学院）；Nei Kato（东北大学（Tohoku），IEEE Fellow）
- **venue**：IEEE TMC 2024（本库语料 tmc/2024）；本地 PDF 为 arXiv 版（arXiv:2212.02075v4，2024-07-18，14 页），TMC 终版卷期页码未读〔V〕
- **本地 PDF**：`data/venues/pdf/tmc/2024/0582-differentiated-federated-reinforcement-learning-based-traffi.pdf`
- **开源**：论文正文未见代码/数据发布声明〔V〕
- **读法**：pypdf 全文抽取（约 7.19 万字符）质量良好，Abstract/§I–§VI 及参考文献通读；图 6–15 坐标轴数字抽取受损，仅作区间级直读并逐处标注
- **资助**：国家重点研发计划 2021ZD0140301 / 2020AAA0109602、长沙市自然科学基金 kq2208284、湖南省自然科学基金 2023jj40774、NSFC 62302527

## 一句话与向外行解释

**一句话**：指出传统 FRL「聚合出一个全局策略模型、下发给所有区域推理」在环境异构的 SAGIN 里必然次优（各区域状态转移概率天然不同），于是把每个 agent 的学习拆成**永不外传的 policy model（Actor）+ 用于联邦共享的 trend model（Critic）**，中心只聚合 trend model 再下发，让各区域策略「和而不同」——实例化为 DFSAC（离散动作 SAC 的差异化联邦版），用于四层 SAGIN 的流量卸载。

**外行版**：连锁店（各区域基站）原来请总部统一培训店长（全局模型），可北京店和拉萨店客流完全不同，一份教案到处都用不好。新办法：各店只上交「市场趋势报告」（trend model），教案（policy model）留在店里自己写，但写的时候参考总部汇总的全国趋势——既懂全国大势，又贴本地行情。

## 问题

1. **local strategy trap（局部策略陷阱）**：动态异构网络里单 agent 只见局部信息做决策，忽略全局变化，IoT/车联网/SAGIN 频繁踩坑；SAGIN 因节点高速移动、传输范围广、多形态网络交融，区域间差异（网络状态、样本分布、动态特性三轴）尤其显著。
2. **传统 FRL 的「同源环境」假设失效**：FedAvg 式全局聚合的正确性依赖「各设备环境同源、状态转移概率相同」；异构网络中 P(s^i_{t+1}|s^i_t,a) ≠ P(s^j_{t+1}|s^j_t,a)（i≠j），全局策略模型对每个区域都只能次优（论文 Fig.1 的核心论据）。
3. **SAGIN 流量卸载的多层资源选择**：业务密集区 BS 过载，需把流量卸载给 UAV 中继或 LEO/GEO 卫星；UAV 覆盖有限且可载流量有限（超容量丢包、飞离覆盖区断连），卫星时延高——目标是在四层图 G=(V,E) 上经卸载决策最小化全网包时延（Eq.9–10）。
4. **隐私与通信开销**：SAGIN 现有 RL 卸载方案（含本组前身 JSAC'21 的 DDQN 工作）忽略隐私；集中式 RL 传输环境信息开销大——需要分布式训练且共享得越少越好。

## 设计（四件套：网络建模、传输模型、DEC-POMDP 形式化、DFRL/DFSAC 算法）

1. **四层 SAGIN 图模型**：UE（源/目标节点，random-waypoint 移动）+ BS（静态，**卸载决策点=RL agent**）+ UAV（飞行基站中继，定速飞行、周期性任意转向）+ LEO（周期性覆盖目标区）+ GEO（恒覆盖、视为稳定连接）；全网建模为无向图，节点带属性与网络状态参数，buffer 溢出或连接断开即丢包；默认路径走 OSPF，卸载动作则改道经 UAV/LEO/GEO 中继。
2. **传输模型**（Eq.1–8）：UAV–BS 用既有路径损失公式 + Shannon 容量；星地链路计入 Weibull 分布雨衰 F_rain（信道增益含天线增益、波长、距离与 10^{−F_rain/10} 因子）；GEO–LEO 星间用自由空间传播模型——三类链路各给速率闭式，这是「环境差异化」的物理来源之一。
3. **DEC-POMDP 形式化**（Eq.11）：S=全网节点网络状态；动作 A_i={0, op_j}（沿预设路径转发 / 选 UAV、LEO、GEO 之一作中继开新路径）；奖励（Eq.12）到达=1/D_t（时延倒数，越快越高）、丢包=−(T_drop−T_born)；观测 Ω_i=Hello 协议收集的一跳+两跳邻居信息（Eq.13）；转移概率不可建模→model-free（神经网络预测未来奖励和）。
4. **DFRL 概念与 DFSAC 算法**：DFRL 的关键动作是把本地学习**隔离**为两半——trend model（Critic 网络，Algorithm 1 中两组 trend 参数 θ1、θ2）是与中心通信的「窗口」，policy model（Actor）永不共享。联邦中心（edge BS 节点）聚合各 agent 的 trend 网络（Eq.17：χ̄ ← εκ_k+(1−ε)χ̄，ε=1e-2 的 soft update）再下发。DFSAC 建立在离散动作 SAC（Christodoulou'19）上：trend 网络 loss（Eq.16）的 TD 目标里 soft state value V̄_θ 用**全局** trend 网络计算——这是「全局知识注入本地」的唯一通道；policy loss（Eq.18）与温度 α 的约束优化（Eq.19–20，target entropy）按标准 SAC；agent 本地留存全局 trend 网络备份、每 k 轮迭代才上传一次，以省通信。

## 评估（要点；只列正文/表格实际读到的数字）

- **设置**（Table I）：8 BS / 6 UAV / 2 LEO / 1 GEO，100 km² 二维平面；包生成率 N(1e6, σ²) Mbps；带宽 BS–UAV 20 MHz、BS–LEO 37.5 MHz、BS–GEO 25 MHz、UAV–LEO 10 MHz、UAV–GEO 5 MHz；γ=0.99、ε=1e-2、lr=5e-4、α 的 lr=1e-3、target entropy=−4.0；(φ, ω_0, η, γ, k_0)=(3.04, −3.61, −23.29, 4.14, 20.7)、F_rain=6 dB。基线四条：greedy 最短路径 conventional、分布式 DDQN（JSAC'21 同组前身 [8]）、传统 FRL、no offloading。
- **源节点 200→380 扫描**（Fig.6–8）：本方法吞吐随负载**持续上升**而其余方法持平；丢包率全线上升但本方法最低；平均时延最低且最稳。正文未给任何具体差值数字；图轴直读：吞吐量程约 0–240 Mbps、时延量程约 500–1100 ms〔图轴抽取受损，仅区间级〕。
- **UAV 速度 5→30 m/s 扫描**（Fig.9–10）：丢包率升、吞吐降为共同趋势，本方法全程占优——高移动性鲁棒性论证。
- **DFRL 框架有效性**（Fig.11–13）：DDQN vs DDQN+FL vs DDQN+DFRL 三线对照，DFRL 版在吞吐/丢包/时延三指标一致最优（图轴直读吞吐约 140–210 Mbps〔同上〕）——作者以此论证增益来自 DFRL 框架、可移植到非 SAC 底座。
- **CartPole 差异化环境**（Fig.14–15）：用不同杆长改变环境转移概率、构造差异化环境族；DFSAC 奖励平稳收敛（图轴直读纵轴至约 250〔同上〕），FedAVG SAC 与 centralized RL 波动大且更低；policy loss DFSAC 收敛至 0 附近、他法在负值区震荡。通信开销仅定性称「减少」，无量化数字〔V〕。

## 批判性评估（Reviewer#2 视角）

1. **统计纪律缺席**：全部对比只给曲线不给差值，无 seeds/置信区间/重复次数；「consistently outperforms」式叙述在 8 个 agent 的小仿真上难以排除随机性。更根本的是，「环境差异化」本身没有量化指标——8 个 BS 所处环境到底差多远（状态分布距离？转移概率差异度？）全文未测；同 venue 的 Flash（TMC'24）用 136k 真机 trace 给异构定价，本文连仿真异构的刻度尺都没有。
2. **DEC-POMDP 名实不符**：形式化搬出 DEC-POMDP（Eq.11），解法却没有任何联合动作/信用分配机制——agent 间唯一耦合是全局 trend 网络这个共享 value target，决策时无 agent 间通信、训练时无联合奖励分解，实质是「独立 SAC + 共享 critic target」；「以全网包时延为 joint reward」如何分摊到单个 agent 的 transition 上也未说明。
3. **聚合语义与奖励量纲双可疑**：Eq.17 写作对每个 k 的链式 soft update（χ̄←εκ_k+(1−ε)χ̄），既非 FedAvg 平均也不见 N 归一化——N=8、ε=0.01 时一轮聚合全部上传对全局的净移动仅百分之几量级；上传周期 k 在 Table I 里无值〔V〕；无收敛性分析。奖励 Eq.12 的量纲未说明：若 D_t 按毫秒计，到达奖 ~10⁻³ 而丢包罚 ~10²–10³，不对称可达五个数量级，未见归一化——这会系统性把策略推向「宁绕路勿丢包」。
4. **隐私动机单薄 + 个性化 FL 基线缺位**：共享 critic 参数本身可被梯度反演类攻击利用，且 SAGIN 卸载场景里「私密数据」究竟是什么（队列状态？拓扑？）从未界定；related work 自己列出 personalized FL 三篇 [25]–[27] 却一个不比——「trend/policy 分离」相对 Hanzely 的 global+local mixture、Moreau envelope 个性化路线的增量边界没有实验切割。另外联邦中心=单个 edge BS，单点故障与聚合通信成本均未讨论。

## 与知识库的关联

- **[te-ccl-mcf-sigcomm24.md](te-ccl-mcf-sigcomm24.md)（TE 方法论的多商品流根基）**：同一「给流量选路」问题的两个极端——TE-CCL 在 demand 已知时用 MILP 换可证最优与可复现，本文在 demand 未知、环境非平稳时用 model-free RL 换适应性。TE-CCL 对「传统 TE 最长路时延估计在有限传输下是错的」的批评在此同样成立：本文卫星路径的闭式 Shannon 速率模型正是最脆的一环。两篇并读可拼出「优化论 TE vs 学习论 TE」的完整谱系。
- **[mutant-nsdi25.md](mutant-nsdi25.md)（RL 进传输决策的近亲）**：mutant 在传输层学「何时切换到哪个既有 CC」，本文在网络层学「何时把流卸载到哪层中继」——同属「控制面决策学习化」谱系的不同层位。mutant 的实测教训（专家太多反而劣化、数据集/子集选择比算法更重要）为本文极简动作空间（只选 relay 类型）提供了另一种解释：可能不是设计洞察，而是幸存的选择。
- **[flash-fl-tmc24.md](flash-fl-tmc24.md)（联邦家族——「联邦×RL×TE」组合位）**：同 TMC 同年。Flash 用真机 trace 实证「忽略设备/状态异构的代价」，本文是「承认环境异构→差异化联邦」的算法端回应，合起来首次填上知识库「联邦×RL×TE」组合位：Flash 管训练基础设施的异构（谁在线、多快），本文管环境动力学的异构（每处转移概率不同）。Flash 的成对对照与归因纪律，正是本文最该抄而没抄的作业。
- **TOPICS T6 文字引用**：网络自动化谱系（CLI→API→SoT→NaC）管配置面，本文代表另一支——**数据面决策的学习化**（路由/卸载决策交给 RL），是「意图→自动化」在转发面上的镜像样本；其不可解释、无回滚的特性也反衬 T6 确定性纪律（PR+CI 门禁）为什么存在。
- **TOPICS T7 文字引用**：SAGIN 是「新型网络协议」的空天地样本——四层中继选择本质是 overlay 多路径路由思想（T7 覆盖网络谱系）在天基/空基网络的变体；agent 间只经周期性联邦聚合弱耦合、决策时零通信的架构，也是 P2P「去中心协作但无实时协调」困境的一次当代重演。
- **labs 落位**：无 RL/TE 专题 labs，实验草案回落 labs/py 通用槽（承 age-scheduling-mec-tmc24 惯例）。

## snowball 待读清单

1. **Tang et al., IEEE JSAC 2021 [8]**："A Deep Reinforcement Learning-based Dynamic Traffic Offloading in SAGIN"——同组直接前身（本文的分布式 DDQN 基线），读懂增量边界（DDQN→SAC、分布式→差异化联邦）的必读。
2. **Bernstein et al., Mathematics of OR 2002 [39]**：DEC-POMDP 复杂性源头（NEXP-complete）——检验本文「形式化 DEC-POMDP、解法却退化为独立学习」是否名实相符的标尺。
3. **Hanzely & Richtárik [23] + Dinh et al. NeurIPS 2020 [14]**：global+local 混合与 Moreau envelope 个性化 FL——「trend/policy 分离」在监督学习界的直系亲戚，切割本文增量必读。
4. **Haarnoja et al. ICML 2018 [43] + Christodoulou 2019 [42]**：SAC 原文与离散动作版——本文的温度自适应约束（Eq.19–20）直接来自这条线。
5. **Zhang et al., IEEE IoT-J 2023 [35]**：多智能体轨道边缘卸载（SAGIN IoRT）——同期 SAGIN 卸载的 MARL 平行工作，对照「无联邦版本」的表现。

## 实验扩展设计（挂 labs/py 通用槽，E 级草案 3 个；纯 CPU 可做——CartPole 级环境族 + 小网络）

**E-T1｜DFRL 增益解剖：共享 target critic 到底贡献了多少（消融复现）**

- **假设 H1**：DFSAC 对 FedAVG-SAC 的优势主要来自「共享全局 target-critic + 独立 actor」这一结构先验，而非论文叙事的「差异化联邦」机制整体。
- **方法**：按论文 §V-D 复现 CartPole 差异化环境族（杆长离散扫描改变转移概率）；四组对照：DFSAC / FedAVG-SAC / 完全独立 SAC（无任何共享）/ 消融组（共享 target 网络、去掉周期性聚合）。≥5 seeds，量收敛回合数、终态奖励、环境间性能方差。
- **判据/证伪点**：若「只共享 target」追回 DFSAC 大部分增益（差距 <10%）→ 增益应归因于结构而非联邦机制，论文叙事高估；若独立 SAC 在环境数少时打平 → 「联邦必要性」本身存疑。复现不出论文差距（其无 seeds/CI）即为高价值负结果入库。

**E-T2｜聚合语义与 ε 敏感性：链式 EMA 的有效步长（纯模拟）**

- **假设 H2**：Eq.17 的链式 soft update 在 agent 数 N 增大时有效聚合步长按 Nε 缩放，存在「全局 trend 漂移跟不上环境变化」的失速区。
- **方法**：固定环境族，扫 ε∈{1e-3, 1e-2, 1e-1} × N∈{2, 8, 32} × 上传周期 k∈{1, 10, 100}；量全局 trend 网络对各本地环境的预测误差、策略收敛速度。
- **判据/证伪点**：若 ε、k 全面不敏感 → 聚合机制「免费」，论文漏写 k 值无伤；若出现失速区（大 N+小 ε 显著变慢）→ 论文 8-agent 规模恰在安全区，其对大规模 SAGIN 的适用性声明被证伪。

**E-T3｜奖励量纲不对称的行为后果（离散事件仿真）**

- **假设 H3**：到达奖 1/D_t 与丢包罚 −(T_drop−T_born) 的量纲不对称（按毫秒计可差五个数量级）使策略系统性偏向避丢包、牺牲时延——论文报告的「最低时延」可能部分是丢包重罚下保守卸载的副产品。
- **方法**：labs/py 写小型四层中继队列仿真（源节点泊松流、UAV 容量受限、卫星高时延），固定 ε-greedy 选层策略族，扫丢包罚缩放系数 λ∈{1, 1e-2, 1e-3}，量（平均时延, 丢包率）Pareto 前沿的位移。
- **判据/证伪点**：若 λ 变化使前沿显著平移 → Eq.12 是一个隐藏超参，论文全部对比实验的公平性存疑；若不动 → 奖励稳健性意外成立，作为对本文的一条「免罪」证据入库。

---

*依据：arXiv:2212.02075v4 全文 14 页（pypdf 抽取 71,907 字符，Abstract 至 Conclusion 及参考文献通读）；锚点笔记 3 份（te-ccl-mcf-sigcomm24 / mutant-nsdi25 / flash-fl-tmc24）+ knowledge/TOPICS.md T6/T7 定义。图 6–15 坐标轴数字抽取受损，仅作区间级直读并逐处标注；TMC 终版卷期、上传周期 k、通信开销量化〔V〕未读到。注：任务侧论文标题作「Traffic Engineering」，实际论文为「Traffic Offloading」，笔记按实际标题记录。*
