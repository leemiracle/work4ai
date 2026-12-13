# Mutant：从既有协议在线学习拥塞控制（NSDI'25）

## 元信息

- **论文**：Mutant: Learning Congestion Control from Existing Protocols via Online Reinforcement Learning
- **作者**：Lorenzo Pappone（Saint Louis U）、Alessio Sacco（都灵理工）、Flavio Esposito（SLU）
- **venue**：USENIX NSDI 2025（本库语料 nsdi/2025；本地 PDF：`data/venues/pdf/nsdi/2025/0294-mutant-learning-congestion-control-from-existing-protocols-v.pdf`，17 页）
- **读法**：本地 PDF pypdf 全文通读（一个 XObject 警告不影响正文）

## 一句话与向外行解释

**一句话**：不再训练"又一个新 CC"——在线 RL 学习**在当前网络状态下模仿哪个既有内核协议**（Cubic/Hybla/Vegas/BBR2…），用合作博弈的 team selection 理论挑专家子集，内核模块按状态"变形"切换，多场景常驻最优且对共存流 harm 极小。

**外行版**：老中医各有所长（BBR 擅长高带宽、Vegas 擅长低时延），没有全能神医。Mutant 不自己学医，而是学**分诊**：实时看病人的脉象（RTT/吞吐/丢包），决定此刻该请哪位老中医出手——而且系统里预先用博弈论算好了"留几位名医在堂"（太多反而互相搅）。病人换症状，主诊医生当场换人。

## 问题

1. 没有一刀切 CC：每个协议只在特定网络条件下表现好，出圈即劣化（论文 Fig.1 六场景实测）；
2. 纯 ML/RL 的 CC 需要海量训练 + 特定网络配置，离线样本在数据漂移下失效；
3. 即便"模仿最优协议"，**选哪个子集**（top-k）本身就是计算难问题——全带上开销大且探索过度反噬利用。

## 设计

1. **模仿式在线 RL**：状态→"变形"为某内核协议的行为（imitation learning 思路），不从零学控制律；
2. **Team selection 理论**（合作博弈 top-k 归约）：给定可用协议集，选出对当前环境最优的子集，带最优性间隙界——不是启发式挑 k 个；
3. **系统侧**：内核模块可在既有内核 CC 实现（Cubic/Hybla/Vegas…）间快速 mutate，开销极小；可扩展到任何返回 cwnd 更新的传输协议（含 ML 类）；
4. **两条实测教训**（作者明示）：①数据集与协议子集的选择比学习算法本身更重要；②专家太多适得其反（探索过度、利用不足）。

### 补深①：team selection 的合作博弈归约与 MPTS（§4、§5.2、附录 A）

- **博弈建模**：合作博弈 (N, ν)——玩家集 N={p1..pn} 即候选协议，价值函数 ν:P(N)→ℝ、ν(∅)=0，联盟 S⊆N 的"身价"ν(S) 即该协议子集在当前环境的联合表现。作者明确用合作而非竞争博弈框定：所有玩家（协议）目标一致（所有流的高吞吐低时延），要回答的问题是"这个博弈里最强的 top 玩家是谁"。
- **归约到 top-k 臂识别**：每协议=一支臂，臂 i 关联未知 reward 分布；问题变成 fixed-budget 多臂老虎机——给定评估预算 T，选出均值 reward 最高的 k 支臂组成联盟；learner 质量用误识别概率 eT=P(选错集合) 度量。复杂度度量 H1=Σ 1/Δi²、H2=max 1/Δi²（Δi=均值差），借 Audibert-Bubeck-Munos（COLT'10，Successive Rejects）的等价关系 H2≤H1≤log(2n)·H2；k-best 版本把 gap 改为 Δk_i（i≤k 时 μi−μ_{k+1}，i>k 时 μk−μi），Hk₁ 成为所需评估次数的下界。
- **MPTS 算法**：Successive Rejects 的 top-k 扩展，新增"提前接受"——T 轮切成 n−1 个相位，每相位内等频拉所有活跃臂；相位末按经验均值算 gap（活跃臂中 top-k(j) 名以内到第 k(j)+1 名的距离、其余到第 k(j) 名的距离），deactivate gap 最大的臂：若它恰是当前经验最优则 accept（k(j+1)=k(j)−1），否则 reject。
- **最优性界（Theorem 5.1）**：eT ≤ 2n²·exp(−(T−n)/(8·log(T)·Hk₂))——选队误差概率有闭式上界（Hoeffding 不等式+union bound+对相位归纳证明），误差随预算 T 指数衰减、随实例复杂度 Hk₂ 恶化。这就是"不是启发式挑 k 个"的实义。
- 谱系注记：team selection 原论 [31]=Kargar & An（CIKM'11，社交网络 top-k 专家组队）；特征选择的联盟博弈类比 [19]=Cohen-Dror-Ruppin（Neural Computation 2007）。

### 补深②：在线 RL 的状态/动作/奖励具体定义（§3.2、§5.1、Algorithm 1）

- **框架选择**：Contextual MAB + LinUCB，刻意不用 Q-learning——bandit 只观测所选动作的 reward、不维护 Q 表，换来在线轻量与快速适应（作者明说是为在线场景做减法）。
- **状态**：Table 1 的 15 个内核原始统计量（snd_cwnd、rtt_us、srtt_us、mdev_us、min_rtt、advmss、delivered、lost_out、in_flight、retrans_out、rate、prev_proto、crt_proto、throughput、loss_rate），对其中子集再在三个窗口（短 10/中 200/长 1000 样本）各算 min/mean/max → 共 55 维；再经预训练编码器（GRU 层+两个全连接层）压到 **16 维**潜空间嵌入 zt——LinUCB 的线性假设撑不住 55 维原始特征，嵌入后期望 reward 为 µa=θ*T·zt。
- **探索-利用**：LinUCB（贝叶斯线性回归在线估 θ*），置信上界 UCB_a=µa+√(2·log t / n_a)，每步选 UCB 最高的臂。
- **动作**：A={tcp_proto_i}，即切换到池中某内核 CC；原型支持 **11 个**内核协议：Cubic、Hybla、BBR2、Westwood、Veno、Vegas、YeAH、Bic、HTCP、Highspeed、Illinois。
- **奖励**：Rt=(thr_t−ζ·l_t)^κ / d_t——Power 度量（吞吐/时延）的推广：ζ 罚丢包率、κ 调吞吐相对时延的权重；thr 在内核直接按 delivery rate（r_t/s_t）计。另做动态奖励归一化：ADWIN 在线变点检测发现吞吐/RTT 漂移，即用自适应窗口内最大吞吐与最小时延重算 Rmax=thr_max/del_min，Rt 除以 Rmax——带宽突变时奖励尺度不失效。
- **切换机制（内核侧）**：Mutant 本体是包住 tcp_congestion_ops 的元协议 wrapper；收到用户态决策后先冻结当前协议的私有状态变量（可恢复），再插上新协议的 ops；各协议状态跨切换保留，新协议从前一协议的 cwnd 起步；每个 ACK 经 netlink 把特征送上用户态。决策步长 δ 默认 10ms。

## 评估（要点）

- 真实网络 trace + 真实流量 + 仿真混合，单流/多流两族场景；
- 各场景常驻最优协议之列（时延/吞吐同时），优于既有 learning-based 方案；
- 公平性用 **harm** 度量：对共存流伤害可忽略（这是很多 RL-CC 翻车的地方）。

### 补深③：场景、测试床与硬数字（§6、附录 B）

- **六场景与参数域**：固定带宽/低容量/高 RTT/大队列/混合（大队列+高 RTT）/step（周期性+突发带宽跳变）；带宽 12–96Mbps、min RTT 10–120ms、瓶颈队列 1–20×BDP。基线四族：e2e TCP（池内协议、PCC、Copa）、蜂窝（C2TCP、Sprout）、ML（Owl、Indigo、Orca、Sage、Antelope）、混合（LEDBAT）。测试床：Pantheon+Mahimahi 回放真实蜂窝 trace（AT&T/T-Mobile/Verizon LTE 与 5G Beach/Park 等；>200Mbps 用 ZEUS 改版 Mahimahi）；真实广域用 Fabric 测试床（美国+欧洲节点，单流 30s×10 次）；MPTS 预算 T=100、默认 k=6、δ=10⁻²s。
- **吞吐-时延硬数字**：真实网实测 Mutant 平均时延比 BBR2（池内最强）低 **3.85%**、比 ML 系均值（Sage/Orca/Indigo/Antelope）低 **3.60%**，吞吐同档保持；Fig.2 对照：离线 RL（Sage）需 7 天训练，Mutant 在 10s 量级的链路利用曲线上在线追平。附录 Fig.16：与"每步都选最优协议"的 oracle 相比 reward 曲线几乎贴合（1500 步、K=4 池），下凹仅出现在刻意探索步。
- **harm 数字**（Fig.10，蜂窝链路；五柱 Cubic/BBR2/Hybla/Vegas/Mutant 自伤，Solo vs 与 Mutant 共存）：吞吐伤害 ht 依次约 0.280/0.258/0.094/0.310/0.135，时延伤害 hd 依次约 0.016/0.033/0.097/0.062/0.015（自伤 0.015 为最低；柱-值逐条映射按 PDF 文本层顺序推断〔V〕）。与 Cubic 流共存 200s 收敛到链路公平份额——奖励函数不含公平项，但丢包率项会间接惩罚抢占行为。
- **专家池构成消融**（Fig.8/9）：k 从 1 扫到 11 的 best reward rate 为 20.21/30.42/50.61/60.37/65.58/**70.65（k=6 峰）**/50.27/55.54/54.28/45.98/43.42（%）——倒 U 型实锤：k≥7 陡降，k=11 比 k=6 低约 27 个百分点。选池策略三对照：MPTS(k=6) 在全部六个环境上优于随机选 6 个、也优于按四类各挑代表的 mixed（delay-based Vegas/BBR2 + loss-based Cubic/Westwood + hybrid Illinois + specialized Highspeed/Hybla）——"人为多样化"选池反而劣化，与集成学习"多样性有益"的直觉相反，是全文最反直觉的数据点。
- **其他消融**：切换频率 δ 扫六档（10⁻⁴s→1s）best reward rate 呈倒 U：14.12%→56.34%（δ=10⁻²）→12.92%（逐点-数值映射按文本层顺序〔V〕），高频切换本身不伤性能；输入特征四配置（完整/去窗口统计/去编码器/两者皆去）单调劣化；t-SNE 显示编码器在潜空间把六个场景清晰分开。

## 批判性评估（Reviewer#2 视角）

1. **"变形"切换的瞬态**：协议切换瞬间（不同 cwnd/RTT 估计语义）的窗口跳变与振荡风险，论文对切换代价的量化着墨少——而这恰是实用化门槛。补深后的间接证据：切换设计有"新协议继承前一 cwnd+各协议状态冻结/解冻"（§3.1），δ 消融显示 10ms 高频切换仍处峰值区间（56.34%），说明瞬态在实测中未成瓶颈，但论文确实没直接测切换前后瞬态扰动幅度；
2. **专家池的内核约束**：为性能只学内核已有协议（BBR2 是 2020 版），专家池的"代际更新"（新协议进来要重跑 team selection）与论文宣称的"最小改动容纳未来协议"有张力；
3. **评估规模**：桌面级 emulation + 有限 trace，缺少数据中心/高带宽长肥管道的极端场景（恰恰是专家池协议集体失能的地方）；
4. **与 PCC 族的关系**：PCC/Vivace 的在线效用函数优化早就主张"自适应"——Mutant 的增量是"离散专家切换 vs 连续效用搜索"，论文对这条最近亲缘的对照深度不足。

## 与知识库关联

- **CC 谱系最新节点**：[pcc-hercules-cc.md](pcc-hercules-cc.md)（PCC 在线效用）→ [gencc-llm-cc.md](gencc-LLM 生成）→ **Mutant（博弈论选专家 + 模仿切换）**——三代理各自的"元层"（效用/生成/选队）越来越厚，控制律本身越来越薄；
- **专家路由思想**：与 [spin-infocom25.md](spin-infocom25.md)（MAB 选投机模型）完全同构——"请求→专家"路由在传输层与解码层的两次独立出现，跨层方法论汇合的证据；
- **FRCC 对照**：[frcc-nsdi26.md](frcc-nsdi26.md) 走可证明公平的形式化路线，Mutant 走集成学习路线——同一 NSDI 季的两个互补答案；
- **端侧 vs 交换机侧分工（对照 [reverie-nsdi24.md](reverie-nsdi24.md)）**：同一拥塞事件（如多条 TCP 流突发打满瓶颈队列）上两层各管一段——Reverie 在交换机内按包粒度（µs 级）用 EWMA 平滑后的队列统计决定分组进不进缓冲/触发 PFC/丢弃，保的是**类间**缓冲份额；Mutant 在端主机按 10ms 步长决定"由哪个内核 CC 计算下一个 cwnd"，用端到端观测（RTT/delivery rate/丢包），保的是**流间**公平（harm）。Mutant 改变灌进队列的负载，Reverie 决定队列如何吸收负载。注意：两文实验域不相交（Mutant=广域/蜂窝 emulation+Fabric，Reverie=NS3 数据中心 leaf-spine+PFC），该分工是架构推论而非跨文实证。
- TOPICS T2（拥塞控制域）直接挂点；labs/py t2_cc 系实验可扩展。

## snowball 待读清单

- PCC/Vivace（在线效用搜索的近亲）与 Aurora/Sindi 类 RL-CC（被对照的 learning 系）；
- Team selection / cooperative game 论文 [31]（=Kargar & An，CIKM'11，社交网络 top-k 专家组队，选队理论原结果）与 Successive Rejects [7]（Audibert-Bubeck-Munos，COLT'10，MPTS 谱系源头）；LinUCB [34]（Li et al.，WWW'10）与 ADWIN [11]（Bifet & Gavalda'07，奖励归一化部件）；
- harm 公平性度量 [50]（多流共存评估口径）；
- TCP Hybla（长肥管道专家——本库 RFC/T1 层可挂钩）。

## 实验扩展设计（挂 labs，E 级草案）

> **实现状态（2026-10-31）：E-MU1 已落地为 labs/py/t2_cc/e34_expert_pool.py（34/34 exit 0），以机制分解+负结果形态结案**——清晰生态位（间隙 0.30≫噪声）下专家池扩大**近乎免费**（perf(11)≥0.95×峰，平台型弱 U）；模糊生态位（间隙≈噪声）下反噬出现但温和（4.2%）——**论文的剧烈倒 U（70.65→43.42%）不可由"覆盖收益×估计损失"两力独立复现，需模型外机制（切换瞬态/非平稳 trace），与本文批判第 1 条互为印证**。oracle 对照归因：完美估计下单调不降。E-MU2（netem 切换瞬态）与 E-MU3（Mutant×FRCC）未实现。

**E-MU1 专家池规模的探索-利用拐点**（stdlib 离散仿真，仿 labs/py t2 系）
- 假设 H9：集成性能随专家数 k 先升后降，拐点 k* 与状态空间大小正相关；
- 方法：合成六场景流（论文 Fig.1 参数化），实现"按状态选最优专家"oracle 与 ε-greedy 集成两版，扫 k∈{2..10} 画性能曲线；
- 判据：复现"倒 U 型"（论文实测锚点：k=6 峰 70.65%、k=11 跌至 43.42%，Fig.8）；证伪点：若单调上升，"专家太多反噬"不成立于该模型。
**E-MU2 切换瞬态成本量化**（WSL2 netem）
- 两个 CC 间强制周期切换（iproute2 setsockopt cc），测切换前后 1s 内的吞吐/RTT 扰动幅度；
- 与论文的隐含假设（切换近似零成本）对照——给 Reviewer#2 第 1 条一个数字。论文 δ 消融只证明 10ms 高频切换不劣化整体性能（56.34% 峰值区间），切换瞬态本身的扰动幅度（切换前后 1s 的吞吐/RTT 尖峰）是未测量的空白，E-MU2 正填这个洞。
**E-MU3（远期）Mutant×FRCC 混编**：可证明公平的"底盘协议" + Mutant 的分诊层——形式化保证与集成适应的组合，挂 T2 收官实验。
