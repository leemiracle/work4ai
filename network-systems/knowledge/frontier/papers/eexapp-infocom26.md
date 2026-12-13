# EExApp: GNN-Based RL for Radio Unit Energy Optimization in 5G O-RAN（INFOCOM'26）— 精读笔记

## 元信息

- **论文**：EExApp: GNN-Based Reinforcement Learning for Radio Unit Energy Optimization in 5G O-RAN（系统名 **EExApp**，正文亦写作 EExAPP）
- **作者**：Jie Lu、Peihao Yan、Huacheng Zeng（Michigan State University, CSE）
- **venue**：IEEE INFOCOM 2026（本库语料 infocom/2026）；arXiv:2602.09206v2 [eess.SY]，2026-02-24；源码 [41]：github.com/EExApp/EExApp；资助 NTIA PWSCIF 26-60-IF010、NSF CNS-2312448
- **本地 PDF**：`data/venues/pdf/infocom/2026/0188-eexapp-gnn-based-reinforcement-learning-for-radio-unit-energ.pdf`（10 页，pypdf 抽取质量良好，全文含参考文献可读，无降级）
- **读法**：精读（全文：动机实测/系统建模与 MDP 化/双 actor-critic 设计/商用 RU 真机评估）
- **定位**：在**真实商用 RU + 商用智能手机 + 空口（OTA）** testbed 上，第一个联合优化 RU 睡眠调度（时域节能）与 DU 资源切片（QoS 保障）的 DRL xApp——决策放在 Near-RT RIC（时延约束比 DU 宽松）。

## 一句话与向外行解释

**一句话**：把"基站每 10ms 帧内哪些时隙关发射机睡觉"和"频谱怎么在三类业务切片间分"这两件互相打架的事，交给 Near-RT RIC 上一个**双 actor-双 critic 的 PPO** 智能体在线同时决策——Transformer encoder 吃下数量随时变的 UE 观测，一个 2×2 二部 GAT 在两对 actor-critic 之间学出协调权重。

**外行解释**：5G 基站像一台永远全速空转的对讲机——没人说话射频电路也在烧电。全球已部署 350 万+ 5G 基站，5G RAN 年耗电预计超 131 TWh，其中射频单元（RU）占最高可达 80%（GSMA 口径）。论文实测发现空中接口收发呈**梳状**：突发与空闲交替，中位小区超过一半运行时间在空转（此数字引自 Kairos [5]）。EExApp 就是装在 RAN"小脑"（Near-RT RIC）里的节能管家：流量少时让 RU 在帧内打盹，同时动态调整 URLLC/eMBB/mMTC 三条"专用车道"（PRB 切片）的宽度——车道砍太狠会堵车（时延超标），睡太久会漏接（吞吐不够），它用强化学习在线找平衡点。

## 问题（为什么难）

1. **双控制旋钮的耦合**：RU 睡眠调度（时域，节能）与 DU 资源切片（频域，QoS）强耦合——睡得多 QoS 掉、QoS 卡死则没机会睡。形式化为 max E[lim (1/T)Σ b_t/N_ts]（睡眠时隙占比长期平均），约束 q_{t,k}≥Q_i（吞吐）、d_{t,k}≤D_i（时延），且 f(·)/g(·)（动作→QoS 的映射）未知黑箱——式(1) 是混合整数约束随机优化，静态确定性方法不可行，转 model-free DRL。
2. **变长输入状态**：UE 随进入/离开/切换时变，而 PPO 的 actor/critic 要求固定输入维度；all-UE 观测是 K×F 的 KPI 矩阵，K 漂移即维度违约。
3. **双目标的训练协调**：两对 actor-critic 完全独立训练会忽略目标间相互作用（睡久了伤 QoS、QoS 死板没机会睡）；简单加权进单一 critic 又牺牲模块性——需要一个**可学习的耦合器**。
4. **仿真—现实的赤字**：既有 DRL-for-5G 工作大多依赖仿真数据（作者强调本文用真实数据建模 DRL 框架），且决策若放 DU 则受硬实时约束；xApp 放 Near-RT RIC 是 O-RAN 给学习类控制留的生态位。

## 设计（四件套）

1. **Transformer Encoder（变长→定长）**：per-UE KPI 向量 s_{t,k}∈R^F（KPM 项：PDCP SDU、RLC SDU 时延、吞吐、PRB；MAC 项：TBS、RB、PUSCH/PUCCH SNR、CQI、MCS、PHR、BLER——全部经 E2 接口标准可得）→ 线性嵌入到 d=64 → 2 层 self-attention（4 heads，FFN 隐藏 2d=128）→ **mean pooling** 得定长 64 维全局状态 ŝ_t。刻意缩小模型以满足近实时推理。
2. **双 actor-双 critic PPO**：EE Actor 输出离散睡眠决策 α_t=[a_t,b_t,c_t]（categorical 策略；a+b+c=N_ts=2^µ×10，µ∈{0..4}，即**每帧一个连续睡眠块**的位置与长度；timestep 可跨多帧，同决策重复施加）；RS Actor 输出连续切片决策 β_t（Gaussian 策略，Σβ_{t,i}=1）。奖励按 Lagrangian 松弛分解：r_{t,α}=b_t/N_ts，r_{t,β}=−λq·Σ(1−q_{t,k}/Q_i)⁺−λd·Σ(d̂_{t,k}/D_i−1)⁺，其中 d̂=min(d,2D_i) 截断防大时延包主导目标，λq/λd 经验设定。训练用 GAE + PPO clip（ε∈[0.1,0.2]）+ Huber loss。
3. **二部 GAT critic 聚合**：图 G=(S,T,E)，S={S_α,S_β} 源节点特征为两个 critic 的**原始标量值** V_α/V_β，T={T_α,T_β} 目标节点初始 query 同为原始值；聚合 Ṽ_j=Σ_i γ_ij·w_s·V_i，注意力分数 e_ij=LeakyReLU([w_s·V_i, w_t·Ṽ_j]·p^T)。**本质是一个 2×2 可学习混合矩阵**：每个 actor 的 advantage 用两个 critic 值的加权组合计算，建模"睡觉↔切片"相互影响而保持模块化。
4. **系统落地**：FlexRIC（E2AP v2.03 + KPM v2.03）承载 xApp；为支持细粒度睡眠与切片，修改 OAI 的 openair2/E2AP/RAN_FUNCTION（切片服务建模）与 openair2/LAYER2/NR_MAC_gNB（实时 gNB 发送控制）。

## 评估（要点，只写读到的数字）

- **testbed**：室内；OAI CN5G + OAI 5G RAN（Intel i7-12700）+ 商用 RU Pegatron PR1450（4×4 MIMO、n78 频段 TDD、30 kHz SCS）+ FlexRIC（i7-10700）+ 8 台商用智能手机（OnePlus Nord AC2003、Motorola G54 5G、Samsung Galaxy A15 5G；Android 11–15）。流量 iPerf UDP 三档：light 0.1–1 / medium 1–5 / heavy 5–10 Mbps（per-UE 目标）；2/4/8 切片，8 UE 均分——共九个负载×切片场景。
- **收敛（Fig.5）**：EExApp 约 **500 timesteps** 稳定，SASC 约 **750**；负载与切片数升高时双方 reward 波动都加大（资源碎片化削弱统计复用、高 buffer 占用挤压睡眠机会）。
- **消融（Fig.6/7）**：三个变体 w/o Trans（换 2 层 MLP）、w/o GAT、w/o Both；全模型 reward CDF 一致最高、QoS violation 一致最低，双移除最差"逼近可达 reward 下界"；高负载+密切片下差距拉大。〔V〕图上具体数值文本提取不到。
- **SOTA 对比（Fig.8/9）**：基线 Kairos（xApp 单 actor-多 distributional critic，arXiv:2501.15853）、O-RAN DRL（CCNC'25，取其最优 PPO-1 变体）、SASC，均适配到本文问题形式化与 reward。结果：EExApp 累计 reward 最高；**Kairos 的 QoS violation 最低**（保守限睡换合规），EExApp 靠双 actor "safely extend sleep durations" 找到更优权衡边界；SASC 与 O-RAN DRL 在高负载/多切片下明显劣化。
- **缺失项〔V〕**：全文无瓦特级功耗绝对值、无节能百分比——"节能"完全由 reward（睡眠槽占比）代理；timestep 的实际时长（控制周期）未明确给出。

## 批判性评估（Reviewer#2 视角）

1. **"GNN-based" 名实错位**：标题挂 GNN，但 GAT 的"图"只有 2 源 + 2 目标节点、节点特征是**标量** critic 值——既不对 UE/slice 拓扑建模，也无消息传递意义上的表示学习；真正的表示重活是 Transformer encoder + mean pooling。更诚实的命名是 "Transformer-encoded dual-actor PPO"。消融证明 GAT 有增益，但增益更可能来自"可学习的 critic 混合权重"这一自由度，而非图结构本身。
2. **节能证据链断在最后一环**：目标函数与全部评估都用 b_t/N_ts 做代理，从未测量 RU 实际功耗，也未建模睡眠→唤醒的过渡能耗与退出时延；"睡得多"到"省电多"之间隔着未验证的线性假设（对比之下基线 Kairos 反而有能耗建模）。另外 Fig.1 的真实业务测量（网页/视频/消息/通话）只用于动机，评估阶段全是 iPerf UDP 合成流量，摘要里 "live traffic" 的说法偏强。
3. **动作空间自我设限**：α=[a,b,c] 强制每帧只有一个**连续**睡眠块，而动机里的梳状空闲天然是多段的；SSB/CORESET 等公共信道占空的真实约束论文只字未提——读者无法判断单块是 PHY 硬约束还是设计简化，也无从知道损失了多少睡眠机会。
4. **mean pooling 的信息瓶颈 + 对比公平性**：64 维全局均值把 per-UE/per-slice 身份抹平——RS Actor 要输出 slice 级 β，状态里却已分不清哪个 UE 属于哪个 slice，8 切片时 QoS 信号必然稀释，论文未讨论；与 Kairos 的"更优权衡边界"结论在本文自定 reward（λq/λd 手工经验值）下得出，λ 扫出 Pareto 前沿才站得住，单点比较可被超参选择左右。规模上限 1 小区/8 UE/室内静止，移动性与切换未触及（作者引自家 xdiff [8] 处理小区间干扰，等于承认边界）。

## 与知识库的关联

- **[vran-energy-nsdi25.md](vran-energy-nsdi25.md)（RENC）**：同一 RAN 能耗问题的两层解法对撞——RENC 在 **DU 计算侧**（deadline slack 测量 + DVFS，系统/测量驱动，µs 级时序耦合），EExApp 在 **RU 射频侧**（帧内睡眠槽，学习驱动，10ms 帧级）。两者都吃"突发-空闲"结构（RENC 吃处理 slack，EExApp 吃流量梳状空闲），叠起来才是完整 RAN 节能栈；RENC 的"外部化测量、不采信代理"纪律恰是 EExApp 缺的功耗计环节。
- **[scalo-ran-infocom24.md](scalo-ran-infocom24.md)（ScalO-RAN）**：本文 related work 直接引用（[39]）；同属 O-RAN 能耗家族但缩的对象不同——ScalO-RAN 缩**控制面 AI 推理计算**，EExApp 缩**数据面射频发射**；optimization/conformal 路线 vs 端到端 DRL 路线，正好对照"学习 vs 非学习"在 O-RAN 控制上的 adaptability—可解释性权衡。
- **[ran-slicing-assurance-nsdi24.md](ran-slicing-assurance-nsdi24.md)（Zipper）**：RS Actor 的 slice 级 PRB 分配 + Q_i/D_i 约束 = 弱化版 RAN 切片保障；Zipper 用 admission control + 资源预测做"契约式硬保障"（开发者声明、运营商兑现），EExApp 用 Lagrangian 罚项做"软满足"（violation ratio 可容忍）——同一 slice 资源分配问题上两种保障哲学。
- **[netllm-sigcomm24.md](netllm-sigcomm24.md)（NetLLM）**："学习进网络决策"族谱的两端——NetLLM 走基础模型适配（LLM 读遥测直接出决策），EExApp 走任务专用 DRL（PPO + 架构微创新）；两者共享"**变长网络状态→定长模型输入**"的编码难题（NetLLM 多模态对齐 vs EExApp Transformer+pooling），对读可见 2024–2026 该族从专用 RL 向基础模型迁移的轨迹。
- **TOPICS T6（网络自动化）**：E2/KPM 遥测 → xApp 决策 → RAN 控制的闭环，是"遥测驱动自动化"（CLI→API→闭环）在 RAN 的标准化落地；**T8（硬件-网络交叉）**：RU 空载仍占 80% 电耗 = 无线硬件缺失 energy proportionality，软件调度在补硬件的课——能耗成为容量之后无线网络的第二物理边界。

## snowball 待读清单

1. **Kairos**（Lozano, Ayala-Romero, Garcia-Saavedra, Costa-Pérez；arXiv:2501.15853）——最强基线，advanced sleep modes + 能耗建模，补本文断掉的功耗证据链。
2. **O-RAN DRL**（Bordin et al., IEEE CCNC 2025）——PPO/DQN 变体家族的系统对比，理解 "PPO-1 为何被选为对照"。
3. **本组前作：Near-RT resource slicing xApp**（Yan, Lu, Zeng, Hou；arXiv:2509.14343）——EExApp 的 RS 半体（无睡眠调度）；对比可精确圈出本文增量。
4. **xdiff**（Yan, Zeng, Hou；IEEE Transactions on Networking 2025）——作者自己指出的多小区干扰延伸（在线 diffusion），验证单小区边界外的路线。
5. ES-xApp（Wang et al., CAMAD 2024）——DQN 开关射频部件的早期 xApp，作为"单目标 DQN vs 混合动作 PPO"的参照点（次优先）。

## 实验扩展设计（挂 labs，E 级草案；labs/ 暂无 RAN 专题条目，按 TOPICS.md 惯例回落 T6 自动化 / T8 硬件交叉关联）

- **E1｜reward 代理 vs 实测功耗的校准实验（节能证据链补全）**
  - 假设 H1：睡眠槽占比与 RU 整机功耗近似分段线性，但唤醒过渡（PA 重启/AGC 重收敛）存在固定开销，使实际节能系统性低于 b_t/N_ts 代理预测。
  - 方法：智能 PDU/功率计串入 RU 供电回路；固定 iPerf 三档流量回放，策略固定为扫 b_t∈{0,2,…,N_ts}（µ=1 时 20 槽），记录稳态功耗与过渡波形，拟合 W(b_t)。
  - 判据/证伪点：线性拟合截距即过渡成本；若 W(b_t) 非单调或小 b_t 区间过渡能耗>节省，则 reward 代理在该区间排序失真，EExApp 的消融与对比结论需在功耗口径下重估。
- **E2｜mean pooling 信息瓶颈与"GNN 正名"实验（UE-slice 二部图 GAT）**
  - 假设 H2：把 GAT 从"两个 critic 标量"搬到真正的 UE-slice 二部图（UE 节点=KPI 嵌入，slice 节点=注意力聚合），slice 级 QoS 信号得以保留，在 8 切片/heavy 负载下 reward 与 violation 均优于 mean pooling。
  - 方法：复用开源代码，三臂替换 ŝ_t 构造（mean pooling / attention pooling / UE-slice GAT），九场景复测；同时统计 RS Actor 输出 β 对 slice 的区分度。
  - 判据/证伪点：若 mean pooling 在 8 切片下不劣（差异落在置信区间内），则信息瓶颈假设不成立，Transformer 已充分编码；若 GAT-on-critic 与 GAT-on-graph 无显著差，则本文"GNN"贡献叙事进一步弱化。
- **E3｜单段 vs 多段睡眠的动作空间放宽实验**
  - 假设 H3：梳状空闲天然多段，允许 K≥2 个睡眠块（或 per-slot 掩码 + 公共信道避让）可在同等 QoS violation 预算下提升睡眠占比。
  - 方法：改 OAI NR_MAC_gNB 控制接口支持 slot 级开关掩码（SSB/CORESET 所在 slot 强制激活），RL 动作改为 slot 位图；与单段基线同流量对比。
  - 判据/证伪点：若公共信道占空比加过渡开销使多段增益 <5%，则单段设计已是甜点、动作空间合理；若增益显著，则本文动作空间自我设限，权衡边界的"优势"部分来自弱动作空间而非算法。
