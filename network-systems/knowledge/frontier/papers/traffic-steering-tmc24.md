# ns-O-RAN：O-RAN 上可编程的用户级 Traffic Steering 智能（TMC'24）— 精读笔记

## 元信息

- **论文**：Programmable and Customized Intelligence for Traffic Steering in 5G Networks Using Open RAN Architectures（系统名 **ns-O-RAN** + TS xApp）
- **作者**：Andrea Lacava（Northeastern 无线 IoT 研究所 + Sapienza）、Michele Polese（Northeastern，共同贡献）、Rajarajan Sivaraj 等（Mavenir 四人）、Tommaso Zugno、Francesca Cuomo（Sapienza）、Tommaso Melodia（Northeastern，Fellow）——学界×厂商（Mavenir）合作；资助 Mavenir + NSF CNS-1923789/2112471
- **venue**：IEEE TMC 2024（本库语料 tmc/2024）；arXiv:2209.14171v3（2022-10-14 水印）
- **本地 PDF**：`data/venues/pdf/tmc/2024/0020-programmable-and-customized-intelligence-for-traffic-steerin.pdf`（15 页，pypdf 抽取质量良好，摘要/设计/评估全文可读，无降级）
- **代码**：O-RAN SC gerrit `sim/ns3-o-ran-e2`（ pledged 进 OSC 与 OpenRAN Gym 生态）
- **读法**：本地 PDF pypdf 全文通读（§1–6 主文 + 超参表；公式编号 Eq.1–12、Algorithm 1/2 均核对）

## 一句话与向外行解释

**一句话**：把一个真实生产级 near-RT RIC 通过标准 E2 接口接到 3GPP 全栈 ns-3 仿真 RAN 上（ns-O-RAN 沙盒），在 RIC 上用离线 RL（REM+CQL 的保守 DQN 变体 + 按小区排布的 Conv1D 网络）做**每用户粒度**的 NR PSCell 切换决策——126 UE / 8 基站规模下平均吞吐与频谱效率比三种切换启发式好约 50%，且切换次数不比基线多。

**外行版**：传统蜂窝网里"手机什么时候换基站"是基站里写死的小规则（信号比当前好 3dB 就换、或者再等 110ms 确认）。O-RAN 把这些决策权收进一个叫 RIC 的"总调度台"，第三方可以装应用（xApp）替它动脑。但训练这种 AI 不能拿真网络做实验——用户会掉线。本文造了个"仿真陪练"：调度台是真的、基站是高保真仿真，跑 2000+ 次仿真攒下千万级经验数据，**离线**教会 AI 一种特别保守的 Q-learning（防止它高估没试过的动作），再上线只做推理微调。结果：人均网速快约五成、最差的 10% 用户也快三成、最好的用户快六成，而换基站的频率没有上升。

## 问题

1. **黑盒 RAN 无法做用户级控制**：经典蜂窝网是单体基站跑黑盒硬件，RRM 决策 cell-centric、基于局部信道质量/负载阈值的启发式；同一小区内 UE 的信道、需求、业务差异被平均掉，无法按单个 UE 的 QoS 定制（eMBB 流视频与 URLLC 自动驾驶的切换优化目标本应不同）。
2. **O-RAN 给了钩子但没有沙盒**：near-RT RIC + xApp + E2 接口（10ms–1s 控制环）在架构上支持 UE 级闭环，但 ML 方案需要大规模数据训练与安全探索——在生产网上做在线探索会让用户掉线/劣化，研究界缺少"开发数据驱动 xApp + 大规模数据采集"的工具链。
3. **TS 优化无闭式解且带切换成本约束**：目标是加权累计对数吞吐（proportional-fair 风格效用）关于 PSCell 分配的最大化，吞吐与 5G KPI 之间没有确定性闭式关系；频繁切换增加信令开销、损伤 UE 性能，需要把指数衰减的切换成本压进约束。
4. **已有 AI 切换工作落不了地**：Q-learning/多智能体/DNN 监督等先行工作要么不做 per-UE 优化、要么仿真不基于 3GPP 随机信道模型（结论难外推到真网）、要么无法直接部署进 O-RAN/3GPP 网络（如 [30] 在 RIC 内嵌非 3GPP 仿真器做功控）。

## 设计（四件套）

1. **系统模型 + 自建 near-RT RIC 平台**：EN-DC NSA option 3X 双连接（LTE eNB 主节点 + 分解式 gNB 辅节点，PDCP-U 层分流 bearer）；云原生 RIC 带 E2 Termination（SCTP + ASN.1 编解码）、Subscription Management、Data Pipeline/KPM job control（替 xApp 去重订阅）、ETL 聚合服务（把 UE 级 KPM 与 L3 RRC 测量对齐成时间序列，缺参用 ε 回看窗取近期历史补齐）。TS xApp 走 **E2SM-KPM** 收数（40 种 UE/小区/节点级 KPM，100ms 周期）+ **E2SM-RC** 下发切换控制并周期/事件上报 RSRP/SINR。
2. **ns-O-RAN（核心贡献）**：扩展 O-RAN SC 的 e2sim 封装成 ns-3 模块，解决三个真伪混合的工程鸿沟——①单进程多端点：RIC 期望多个 DU/CU 各有独立 IP，而 ns-3 全在单进程，靠同 IP 不同 port 区分基站、每 E2 终端独立线程+收发回调；②时间同步：离散事件仿真时钟与真实墙钟解耦，用 Unix 毫秒基线 + 仿真流逝时间构造 happened-before 一致性；③3GPP 信道/全栈 EN-DC 模型保证 KPM 数据可信，xApp 零改动从仿真迁到真网。
3. **MDP 形式化**：状态 = 每 UE 的（服务+邻区）逐小区 SINR、PRB 利用率、活跃 TTI UE 数、MAC 传输块总数、QPSK/16QAM/64QAM 调制占比、假想切换成本 k(c)；动作 = {HO(c1)…HO(c7), HO(不换)}；奖励 = βu·(log R_{t+1} − log R_t) − k(c_{u,t+1})；切换成本 K_{u,t} = K0·e^{−δ(t−t′u)}·X_{u,t}（K0=1、δ=0.1），经 Lagrangian 松弛并入目标。**单 agent 控全网所有 UE**，多 UE 多维状态共享一套权重。
4. **离线 RL：REM + CQL + 定制 CNN**：用任意行为策略（三种启发式）产生的离线数据训练 DQN——**REM**（Random Ensemble Mixture，J=200 heads）在 (J−1)-单纯形上取随机凸组合强制 Bellman 一致性，抗离线数据不平衡与离群点；**CQL**（Conservative Q-Learning）压 out-of-distribution 动作的 Q 高估（目标分布下压 Q、行为分布下抬 Q），学保守下界 Q 函数。CNN 把输入按 C 个小区×每小区 8 参数排布：Conv1D（32 滤波、kernel=stride=8，恰好对齐单小区参数数）→ Flatten 225 → 拼 t−t′u → Dense 128→32→1400（= 200 heads × 7 动作）。Algorithm 1 离线训练，Algorithm 2 在线推理 + 追加经验继续值迭代。

## 评估（要点，只写读到的数字）

- **场景**：密集城区 1 eNB + 7 gNB（六边形 + 中心 co-located），random walk 2.0–4.0 m/s，UE 数 42/63/84/105/126；两配置：850 MHz（ISD 1700m）与 C-band 3.5 GHz（ISD 1000m）；eNB 10MHz + gNB 20MHz，numerology 2；正文称 3GPP UMa 信道而 Fig.5 表标 UMi Street Canyon（原文两处不一致）。4 类流量各占 25% UE：full buffer MBR 20Mbit/s、突发 3Mbit/s（视频）、750Kbit/s（网页）、150Kbit/s（IM/GBR）。
- **数据与训练**：>2000 次仿真采集；400 iterations × 100K steps = **40M 训练步**（batch 32、γ=0.99、Adam lr 5e-5、replay 容量 1M、target 更新 8000 步）；在线评估约 600,000 条记录（850MHz）/ 300,000（C-band）。
- **结果（850MHz，vs RAN RRM / SON1 / SON2 三基线；RL 测试时关闭基线 HO 逻辑）**：平均 UE 吞吐（PDCP 层，LTE+NR 合计）约 **+50%** 且随 UE 数增加保持；10 分位吞吐 **+30%**、95 分位 **约 +60%**；per-UE 频谱效率 **+52%**、per-cell 频谱效率 **+35%**；PRB 利用率同步改善（RL 借 100ms 粒度小区级 KPM 把 UE 换到剩余 PRB 多的小区）；移动性开销 Hu 与基线趋势一致——唯一例外 42 UE 时 RL 触发更多切换（作者归因：用户少时对数吞吐增益大、盖过切换成本）。
- **C-band（Fig.9，RIC RL/SON2 相对比值）**：平均 PRB 利用率一项低于基线（比值<1 的唯一项，具体落点从文本无法判定〔V〕），其余 KPM 一致改善。
- **vs CMAB [29]**（同数据集重训的 contextual bandit xApp）：10 分位吞吐在两频段、各 UE 数下均更高——只优化 RSRP 不等于优化吞吐。
- **分流量类型**（105 UE，850MHz）：video/web/IM 类频谱效率显著增益，而基线策略无法优化这些流量类型。
- 结论口径：平均吞吐与频谱效率增益 30%–50%；摘要另称 "less mobility overhead"，正文口径是 Hu 与基线持平（非更少）。

## 批判性评估（Reviewer#2 视角）

1. **RAN 侧全程仿真**：RIC 是真的、基站是 ns-3——50% 增益的可信度完全押在 3GPP 随机信道 + random walk 的保真度上，无真机/OTA 交叉验证（对照同库 EExApp 已上商用 RU OTA）；2–4 m/s 恰好把高速移动（HO 真正难的区域）排除在评估外。
2. **对照系偏弱 + 口径混用**：三基线全是 A3 型阈值/TTT 启发式（3dB、110ms、动态 TTT），没有与任何同期 DRL 切换方法对比（唯一 ML 对照是 [29] CMAB）；摘要"40M data points"与正文"40M training steps（batch 32）"口径不同；摘要 "less mobility overhead" 与正文"Hu 与基线趋势一致（42 UE 反例）"不一致。
3. **架构绑死规模与超参无敏感性**：输出层 1400 = 200 heads × 7 动作——动作空间即小区数，模型对 N=7 写死，扩小区/换拓扑需重训重构；单 agent 集中式在几十上百小区网络里 100ms 环是否闭合未讨论；βu 权重形式化里有、评估中如何设置未见说明〔V〕；K0/δ（1/0.1）无敏感性分析；行为策略产生的数据覆盖边界（CQL 保守下界在覆盖稀疏区系统性低估新动作）未量化。
4. **在线适应未验证**：Algorithm 2 名义上支持在线精调，但评估只有"训练收敛 + 在线推理"的静态场景，没有 distribution shift（负载突变/新业务/故障小区）下的适应实验——离线 RL 的安全性主张恰恰最需要这类实验支撑；另有小硬伤：正文 UMa vs 图 5 UMi、eNB 10MHz vs 图表 20MHz 的标注冲突。

## 与知识库关联

- **无线接入选路族**：[wifimlo-ton24.md](wifimlo-ton24.md)——MLO 在链路层选"哪条信道先空"，本文在 RAN 层选"哪个小区服务你"；两者同属无线多接入择优，但 MLO 论文用真实频谱占用数据实测收益边界、本文用仿真+RL 学策略，构成"实测刻画 vs 学习优化"的方法论对照；MLO 的静态指派反噬（+112%）在本文的 learned 择优里是否同样存在未测。
- **多路径编排族**：[otter-nsdi25.md](otter-nsdi25.md)——Otter 在两张 WAN 上按每流 QoS 做线性化 LP 选路，本文在 RAN 内按每 UE 对数效用做 RL 切换：同一个 "customized steering" 问题的两层实例（有线 overlay vs 无线接入）与两种求解器（Gurobi LP vs 离线 RL）；Otter 的 tolerance coefficient 线性化与本文的 log 效用+切换成本约束互为镜像。
- **智能选路族**：[netllm-sigcomm24.md](netllm-sigcomm24.md)——NetLLM 用低秩适配让 LLM 输出合法网络动作（head 限制输出空间 ≈ 本文 {HO(c), HO} 的离散动作设计）；本文是"专用 DRL+域内特征工程"路线、NetLLM 是"通用底座+轻适配"路线，网络智能的专用-通用谱系两端，共同课题都是"遥测输入→离散决策"的模态鸿沟。同族近亲：[eexapp-infocom26.md](eexapp-infocom26.md)（near-RT RIC + RL 范式用于 RU 节能，且已上商用真机——正好补本文全仿真短板）、Zipper（RAN 切片 per-app SLA 闭环，admission control 视角）。
- **TOPICS T2（拥塞控制与性能）**：T2 的核心叙事"尽力而为网络里端系统只能从丢包/时延里猜拥塞"在 O-RAN 里被改写——E2SM-KPM 100ms 流式上报让负载（PRB 利用率、传输块数）从隐式探测信号变成显式遥测，控制点从端系统上移到 RIC；per-UE 对数吞吐效用即 proportional fairness，与 T2 的公平性议程同源。
- **TOPICS T6（网络自动化）**：T6 四级阶梯第四级"流式遥测"（SNMP 轮询→gNMI Subscribe push 亚秒级）在 RAN 的化身即 E2 周期 KPM 上报；E2SM-RC 下发控制 ≈ 模型驱动的 Set RPC；xApp 把自动化从"配置即代码"推进到"决策即代码"（闭环控制自动化）；ns-O-RAN 的"仿真陪练再上线"与 T6 的 CI/CD 先验证后发布流水线同构。

## snowball 待读清单

1. Kumar et al., "Conservative Q-Learning for Offline RL"（NeurIPS 2020，本文 [41]）——CQL 保守下界机理与超参（本文未报 CQL 自身权重），判断其在低风险切换决策里的实际贡献；
2. Agarwal et al., "An Optimistic Perspective on Offline RL"（REM，本文 [40]）——ensemble 一致性正则的原始设计，200 heads 的训练/推理代价是否必要；
3. Bonati/Polese et al., ColO-RAN（本文 [10]）+ OpenRAN Gym（[13]）——本文所属 Northeastern 生态的前作：ML xApp 闭环平台与数据采集工具箱，理解 ns-O-RAN 在其中的位置；
4. Yajnanarayana et al.（Ericsson），"5G Handover using Contextual Bandits"（本文 [29]）——唯一 ML 对照基线的完整设计，核实"只吃 RSRP"的刻画是否公平；
5. Chinchali et al., "Cellular network traffic scheduling with deep RL"（AAAI 2018，本文 [5]）——蜂窝网 DRL 控制的早期代表，本库智能选路族的史前层；另可 forward 查 ns-O-RAN 被引面（该沙盒已成为 O-RAN 研究常用工具〔V——被引未在本任务内核验〕）。

## 实验扩展设计（挂 labs，E 级草案）

**E-TS1 离线 RL 切换的桌面复现：保守性何时值钱**（挂 [labs/T2-congestion-labs.md](../../../labs/T2-congestion-labs.md)，stdlib 离散事件仿真，无需 ns-3）
- 假设 H1：在"小区=PRB 有限资源池 + UE 漫游"的简化模型里，REM+CQL 相对 vanilla DQN 的优势随行为策略数据覆盖度下降而增大（保守性在覆盖稀疏处防 OOD 高估）；
- 方法：8 小区×PRB 池，UE random walk 生成 SINR 轨迹；行为策略 = 3dB 阈值启发式，扫探索率 ε∈{0.05, 0.2, 0.5} 采集三档覆盖度的离线数据（各 10^5 步）；分别训 vanilla DQN / REM / REM+CQL（小型 MLP），在线评估吞吐效用与切换次数；
- 判据：低覆盖档 REM+CQL 的 OOD 动作 Q 高估幅度与性能塌缩显著小于 vanilla DQN；证伪点：若三者在任何覆盖度下差距 <5%，说明本文算法复杂度不必要、增益来自特征工程而非保守化。

**E-TS2 切换成本-吞吐帕累托前沿**（同仿真，检验 K0/δ 设定）
- 假设 H2：切换成本参数（论文取 K0=1、δ=0.1，无敏感性分析）存在可测前沿：成本权重上调 → 切换频次 Hu 单调下降，但 p95/p10 吞吐先升后降，存在帕累托膝点；
- 方法：扫 K0∈{0.1, 1, 10} × δ∈{0.01, 0.1, 1} 共 9 组重训（或仅改奖励函数重训），输出 (Hu, p10/p95 吞吐) 前沿；检验论文 42 UE "RL 切换更多"反例是否位于膝点左侧；
- 判据：膝点存在且 42 UE 场景操作点方向一致；证伪点：若前沿对 K0/δ 不敏感（吞吐变化 <10%），说明成本函数形同虚设、论文对反例的归因不成立。

**E-TS3（远期）遥测周期 vs 控制环闭合性**（挂 [labs/T6-automation-labs.md](../../../labs/T6-automation-labs.md)）
- 假设 H3：E2 KPM 上报周期从 100ms 放宽到 1s，RL 增益的衰减非平稳——UE 速度越高，信息陈旧化对 p10 吞吐的伤害越大于对平均值的伤害；
- 方法：同仿真框架改变 KPM 周期与决策节拍（100ms/500ms/1s）× UE 速度三档（2/10/30 m/s），测增益保持率；
- 判据：增益-周期曲线存在拐点且拐点随速度左移；证伪点：若 1s 周期增益仍保持 >80%，说明 near-RT 100ms 环对该任务过设计——为 T6 流式遥测采样率选型提供量化依据。
