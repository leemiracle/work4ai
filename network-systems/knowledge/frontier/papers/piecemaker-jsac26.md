# Piecemaker 纠缠分发协议（JSAC'26）——精读笔记

## 元信息

- **论文**：Piecemaker: a resource-efficient entanglement distribution protocol
- **作者**：Luise Prielinger（QuTech / 代尔夫特理工 EEMCS，一作，负责数值实现、实验与写作）、Kenneth Goodenough、Guus Avis、Stefan Krastanov、Don Towsley、Gayane Vardoyan（后五位 UMass Amherst MCICS；作者贡献声明：协议构想出自 Goodenough 与 Towsley）。注意 Goodenough/Towsley 亦是本库 [entanglement-delay-jsac25.md](entanglement-delay-jsac25.md) 的作者——UMass 量子网络随机分析谱系与 Delft/Wehner 系在此合流
- **venue**：IEEE JSAC 2026（本库语料 jsac/2026，编号 **4898**——派单单号写 2517，与本地实际文件名不符，以磁盘为准取 4898；[entanglement-sched-infocom26.md](entanglement-sched-infocom26.md) 的语料清单也记为 4898）；本地 PDF 实为 **arXiv:2508.14737v1** [quant-ph] 2025-08-20 版（首页无期刊排版信息，与 JSAC 终稿差异未核〔V〕）
- **本地 PDF**：`data/venues/pdf/jsac/2026/4898-piecemaker-a-resource-efficient-entanglement-distribution-pr.pdf`（13 页：正文七节 + Methods + 数据声明 + 参考文献 59 条）
  - pypdf 抽取质量良好（公式断行/上下标粘连，语义完整可读）；Fig.1-12 为矢量图，曲线数值不可见于文本，本笔记引用数字均出自正文文字叙述
- **读法**：精读（abstract/intro → §II 网络与噪声模型 → §III related → §IV GHZ Piecemaker → §V general Piecemaker（MVC/LC/MLC 理论核心）→ §VI 数值评估全读 → §VII 结论 → §VIII Methods）
- **定位**：本库**第三篇量子网络方向**，量子三篇成族收官：[entanglement-sched-infocom26.md](entanglement-sched-infocom26.md) 管"何时给谁排资源"（调度面），[entanglement-delay-jsac25.md](entanglement-delay-jsac25.md) 管"用什么物理配置发"（优化面），本篇管"节点内用什么操作序列组装多体态"（**协议/机制面**）——三个问题面拼出量子网络资源分配的一个完整切片

## 一句话与向外行解释

**一句话**：星型量子网络里交换机要给 n 个端用户分发一个多体纠缠态（GHZ 或任意 stabilizer 态），主流 Factory 范式必须等所有用户的 Bell 对全部到齐、在中心节点造好目标态再逐 qubit teleport，先到的 Bell 对在量子存储器里干等腐坏；Piecemaker 反转为"**到一对、融一对、立即释放存储器**"，只把一个最小子集（目标图在 local complementation 等价意义下的 vertex cover）存到最后——保真度从不低于 Factory、最高提升 0.22，infidelity 相对最多压低 45%。

**外行版**（纠缠、退相干、no-cloning 的基础见首篇 [entanglement-sched-infocom26.md](entanglement-sched-infocom26.md) 的补课节，此处只讲本篇新概念）：

- **多体纠缠是什么**：前两篇的纠缠对是"两方共享随机性"；很多应用要"n 方共享同一个随机源"——GHZ 态就是 n 方版的命运绑定，用于会议密钥协商、量子秘密共享、分布式传感与计算。星型网络分发它的标准姿势（Factory）：中心交换机与每个用户先各攒一条 Bell 对（各自掷骰子、到点有先后），全部到齐后在中心把目标态造出来，再用 Bell 测量逐个 teleport 出去。
- **问题出在"攒齐"二字**：量子存储器不是仓库而是"腌菜缸"——先到的 Bell 对每多存一轮就多一分被环境搅浑的概率，且不可克隆定理禁止"检查坏了就补发一份"。n 条链路到齐的时刻由**最慢的一条**决定，早到的全部在缸里泡着：链路越差（p_link 低）泡得越久、最终态越烂，而且泡着的存储器也没法挪作他用。
- **Piecemaker 的流水线**：零件一到就装上产品。第一条 Bell 对到达时，交换机在它的交换机侧半边上开始"生长"目标态（初始化一个枢纽 qubit）；此后每条新到的 Bell 对立即用一次两 qubit 门"焊接"进生长中的态、其交换机侧存储器当场释放。n 人 GHZ 全程只有枢纽一个长驻 qubit；全部到齐后对枢纽做一次单 qubit 测量加经典修正，态就落在端用户手里。
- **推广到任意 stabilizer 态靠图论**：任意 stabilizer 态都可写成图态（顶点=qubit、边=CZ 门，多 qubit 纠缠结构画成一张图）。交换机"测掉某个 qubit"在图上等于删点，约束是**相邻点不能先删**——于是"最少要存哪些链路"变成"找最小 vertex cover"；更进一步，图在 local complementation 变换下等价（端用户事后可用单 qubit 门换回来），在等价类里挑 cover 最小的那张图又能再省一截：完全图的 cover 是 n−1 个（毫无增益），它等价的星图 cover 只要 1 个（满增益）——换张等价的图，协议收益天差地别。

## 问题（为什么值得做）

1. **"攒齐再组装"范式的退相干税**：heralded 链路生成是 Bernoulli 过程，n 条链路到齐时刻是 n 个几何随机变量的 max；Factory 把先到者全部存到最后一刻，存储噪声随时间累积直接污染最终态——多体分发天生比双方分发多付一笔"等待税"，链路越差税越重。
2. **存储占用锁死复用**：分发完成前交换机的存储 qubit 大量被占或闲置，稀缺量子存储无法投入并发分发或 entanglement distillation（作者在结论里明说相当比例的存储器在生成过程中处于闲置）。
3. **中心资源开销**：Factory 需要交换机 2n 个 qubit（n 条链路 + n 个造态辅助位）；资源高效的协议应逼近 n——论文注记 Factory 也可改造成 n-qubit 版（用目标态定义基的投影测量替代 teleportation），但那已不是被对比的基线（见批判条 2）。
4. **任意 stabilizer 态缺系统性判据**：GHZ 的"只存枢纽"是手工洞察；一般 stabilizer 态上"最少存哪些链路、何时能测掉哪些 qubit"需要与目标态结构绑定的可操作刻画——本文给出 vertex cover up to local complementation（即 minimal local cover）这一答案。

## 设计（四件套）

1. **系统与噪声模型（§II）**：星型拓扑；端节点 i 单存储 qubit l_i，只会单 qubit Clifford 门与 Pauli 测量（刻意最简：贴近当前实验节点的真实能力，NV center 类硬件）；交换机 n 个存储 qubit {m_1..m_n} 加 CZ/CX 双 qubit 门。链路生成是 Bernoulli(p_link^i) 过程，每次尝试固定耗时 Δt（含 heralding 往返，系统按 round 离散演化）；存储退相干用 depolarizing 信道 E(ρ)=(1−p_depol)ρ+p_depol·I/2，p_depol=1−e^{−Δt/τ}（τ 为相干时间，depolarizing 被当作最坏情形噪声），仿真实现为每 round 对每个在存 qubit 以 p_depol/4 各抽 X/Y/Z 的 Pauli 采样。**门与测量假设无噪且瞬时**——作者自认是为隔离存储退相干效应的简化，且承认 LC 变体引入的额外门"值得单独研究"（见批判条 1）。
2. **GHZ Piecemaker（§IV，Protocol 1）**：核心原语是 **gate-based fusion**（Def.1）：对 {a_1, b_1, b_2}（a_1 属于生长中的 GHZ、(b_1,b_2) 是新到 Bell 对）做 CX(a_1→b_1)、把 b_1 测于 Z 基、按结果 s 对 b_2 施 X 修正——b_2 就此并入 GHZ。协议：首条链路到达时把枢纽 qubit m_{n+1} 初始化为 |+⟩（此 qubit 纯为讲解方便，可用首条链路自己的交换机侧半边替代，故交换机实际仍只需 n 个 qubit）；此后每条新链路到达即融合、当场释放其交换机侧存储；全部到齐后对枢纽测 X 基、把修正发到一个端节点，即得 n-GHZ。任一时刻参与多体纠缠的平均 qubit 数远小于 Factory（Fig.2 三节点例：交换机占用 1 vs 2）。
3. **图态上的测点释放理论 + MVC 协议（§V，Protocol 2）**：任意 stabilizer 态 ↔ 图态（单 qubit Clifford 多项式可逆，[24]）；transpose trick 表明在交换机端对 stabilizer 生成元 K_v = X_v·∏_{u∈N(v)} Z_u 做投影，效果等于把态投影到端用户端（remote state preparation）。实现：对 v 的邻居逐个 CZ 到 v、再测 v 于 X 基即完成 K_v 测量，v 随之解纠缠、存储释放；**约束是相邻顶点的 K 不能在其之后测**。由此得 MVC 协议：到达集合 S 一旦构成目标图 G_t 的 vertex cover，其补集必是独立集——尚未到达者两两无边，可以随到随测；协议在 S 含 minimal vertex cover W 后立即开测补集、逐到逐放，最后测 W 内的 stabilizer 并发经典修正结果。
4. **general Piecemaker（§V-B，Protocol 3）**：动机案例是 complete graph——其 MVC 尺寸 n−1（零增益），却 LC 等价于星图即 GHZ（满增益），说明只看 vertex cover 浪费了等价类的自由度。定义 **local cover**（Def.5：U 是某个 LC 等价图的 vertex cover）与 **minimal local cover（MLC）**；协议流程：预计算 C(G_t)（全部 MLC）→ S 一旦构成 local cover 即选 MLC V、固定一张以 V 为 vertex cover 的 LC 等价图 G' → 对 G' 跑 MVC 式测量 → 端用户最后用单 qubit Clifford 把 |G'⟩ 换回 |G_t⟩（变换可由 [23] 的算法多项式求出；论文注记还可把这些修正吸收进交换机侧测量使端用户零操作，简化起见不做）。MLC 的生成借助 [45] 的 ILP 工具（判定 edgeless 图是否为 G 的 vertex-minor），作者自认**算法低效**、但 MLC 可离线预计算故对所评规模够用，LC 变体因此只评估到 n≤10；更快的精确/近似算法留开放。4-路径图示例：{3,4} 不是 vertex cover 但是 MLC（经由 LC 等价的 4-循环图），使 qubit 1 比 MVC 提前释放。

## 评估（要点，只写正文读到的数字）

- **仿真栈与设置**：QuantumSavory.jl（Julia）+ QuantumClifford.jl 的 stabilizer tableau（单 qubit Clifford 是常数时间列交换+相位更新，Pauli 噪声传播对 qubit 数线性，撑起 n=50）；Factory 基线从其原 NetSquid 实现复刻到同一仿真栈以保证语言环境一致的可比性。Δt=1 ms；(p_link, p_depol) 在 20×20 对数网格 [10⁻³,1]² 内取选定点；每点 N≥10⁴ 次 Monte Carlo（n=3,5 用 10⁵），误差包络为均值标准误。指标：F=⟨G_t|ρ|G_t⟩、ΔF=F_pm−F_factory、相对 infidelity 降幅 Δε=ΔF/(1−F_factory)。**速率不分析**（作者称与 Factory [9] 相同——见批判条 4）。
- **GHZ 同构设置（0.1<p_link<0.5、0<p_depol<0.02，Fig.6）**：平均保真度增量 ΔF 最大在 n={15,25}，约 **0.13**；单参数点最大增益在 n=50、p_depol≤0.006：**ΔF\*≈0.22、Δε\*≈0.45**（结论节表述为"最大平均改进 0.2"，与 §VI 的 0.22/0.13 口径略有不齐，原文如此）。
- **增益随 p_link 呈钟形（Fig.7）**：p_link 低时生成时间长、退相干主导，Piecemaker 无法超越 Factory；中段优势最大（早释放的收益显形）；p_link→1 时退相干可忽略、差距闭合。但**相对**降幅 Δε 在高 p_link 仍可观：p_depol=0.006 时 n=9 与 n=15 的相对 infidelity 降幅**超过 40%**（Fig.8）。
- **1/2 保真度阈值（GHZ 真多体纠缠 witness 的门槛，Fig.9）**：全系统尺寸下 Piecemaker 达标参数域更宽；p_depol≈0.005 时所需最小 p_link 约 **0.1**，而 Factory 需**至少 0.2**。0.9 阈值的结果存于数据仓库 [44]，正文举例 n=9：p_depol=0.001 时最小 p_link 从 **0.23 降到 0.16**；固定 p_link=0.7 时可容忍 p_depol 从 **0.004 升到 0.009**——作者强调这些"看似不大"的差距对当前硬件可行性可能是决定性的。
- **异构链路（Fig.10，n=5）**：物理化模型 L_i=25+(i−3)ΔL km、ΔL∈{1..10}、总光纤量守恒、衰减系数 γ=0.2 dB/km，且每次尝试仍固定 1 ms（作者自认简化：更短链路本可容纳更多次尝试）。结果：p_depol=0.001 时随 ΔL 增大保真度下降 **1.6%（Piecemaker）vs 2.5%（Factory）**；p_depol≥0.05（F 已低于 1/2）时差异消失。
- **完全图（§VI-B1）**：MVC 变体与 Factory 持平（MVC 尺寸 n−1，等无可等）；general Piecemaker 借 LC 等价取得与 GHZ 完全相同的增益 ΔF\*=0.22 / Δε\*=0.45——"换张等价图"把零增益翻成满增益的最强例证。
- **路径/网格图（Fig.11，p_depol=0.001；路径评到 n=50、网格到 n=25 用 MVC 变体；LC 变体只到 n=10，受 MLC 求解复杂度所限）**：MVC 变体增益最高 **ΔF\*=0.074、Δε\*=19%**，略低于 LC 变体但不可忽略。
- **示例图态（Fig.12，p_depol=0.002，取自 [47] 的轨道数据）**：2-cube（n=8）与 8-cycle（n=8）的 MLC 尺寸为 n/2 → ΔF\*≈**0.06**；6-wheel（n=6）的 MLC 尺寸 n−2 → 增益**低于 0.04**。增益大小由 MLC 尺寸决定——**图态的拓扑结构直接给协议收益定价**。
- **作者自认的局限（§VII）**：未引入 cutoff 时间（把存太久的 Bell 对直接丢弃，[55]）；大量闲置存储器可用于并发分发（提速率）或 distillation（提质量）；更现实的硬件约束（含门噪声）皆留未来。数据与脚本存档于 4tu.nl [44]，仿真代码并入 QuantumSavory.jl。

## 批判性评估（Reviewer#2 视角）

1. **无噪门假设对 LC 变体是结构性偏置，而 LC 变体承载了论文一半的贡献主张**。"推广到任意 stabilizer 态"的全部增益依赖端用户补做单 qubit Clifford 变换，但门噪声被整体抽象掉；作者自己承认"额外门引入额外噪声、其量依赖目标态、值得单独的仔细研究、超出本文范围"。headline 的 45% 属 GHZ 变体（无需 LC）不受伤，但完全图/路径/cube 的 0.04–0.074 增益在现实门错误率（10⁻³–10⁻² 量级）下可能被吃掉大半——论文没有给"门噪声-存储噪声"的 crossover 分析，读者无法判断 general Piecemaker 的适用边界在哪。
2. **基线对比未对最强形态**。作者明说 Factory 可改造为 n-qubit 版（投影测量替代 teleportation），这个"瘦身 Factory"才是资源效率维度上的公平对手，却没进实验——"resource-efficient"的对比是在 2n-qubit 的 Factory 上做的；同时 [9] 原文还分析了概率 BSM 的情形，本文只比确定性 BSM 一档。增益有多少来自协议智慧、多少来自基线选择，无法完全归因。
3. **"equal or higher fidelity" 是 20×20 采样网格上的经验断言，不是定理**。耐人寻味的是：Vardoyan/Towsley 组的招牌恰是量子 switch 的排队论/随机分析（[10][12][13][37] 全是解析工作），本文却全篇仿真零解析。GHZ 情形下 Piecemaker 每时刻的在存 qubit 集合直观上是 Factory 的"更少暴露"版本，哪怕只在 GHZ+同构链路特例上给一个 Markov 链耦合或随机占优论证，"always"的主张也会硬得多；ΔF 随 p_link 的钟形同样只有文字解释，没有与 max-of-geometric 尾结构挂钩的定量模型。
4. **速率问题被一句话打发，而早释放的价值恰恰在复用**。"distribution rates identical to [9]" 对单实例成立（两协议完成都被最慢链路的到达时刻锁定〔自析〕），但早释放的存储器在多请求/多组并发下的多路复用收益——论文结论里自己列为方向 i——才是资源高效协议的应有卖点，现在既没建模也没仿真。另 MLC 计算是 vertex-minor 型难题（[59] 的 NP-hard 谱系），LC 变体止步 n≤10，大规模任意 stabilizer 分发目前不可部署，"更快算法留开放"把可扩展性债留给了社区。

## 与知识库关联

- **[entanglement-sched-infocom26.md](entanglement-sched-infocom26.md)**：调度面↔机制面互补且互救。INFOCOM 篇把分发当"预约路径+攒够 q 对"的资源调度问题、完全抽象 fidelity；本篇证明"攒"这个动作本身要缴退相干税、并给出"边到边用"的节点内机制解——正是该篇批判条 2（"PGA 内无退相干直接讨好大预算"）在机制层的答案方向：若调度器的 PGA 内部也做 piece-wise 融合，大预算的腐坏代价会被大幅对冲。两篇合起来指向"调度器感知存储占用的协议协同"这个开放接口。
- **[entanglement-delay-jsac25.md](entanglement-delay-jsac25.md)**：同谱系（Goodenough/Towsley 均在列）、同星型场景、同以退相干为中心，但决策变量层不同：delay 篇优化"物理配置旋钮"（含 NV center 材料参数），本篇优化"协议操作序列"；delay 篇的 distillation 维度正是本篇 future work 提到的空闲存储用途之二——两篇正交，收益原则上可叠乘。
- **[tail-optimal-mg1-sigmetrics24.md](tail-optimal-mg1-sigmetrics24.md)**：随机服务时间的第三个回声。链路生成是 Geom(p_link)（轻尾），完成时刻是 n 个几何变量的 max（顺序统计量）；Factory 的存储代价近似 Σ(T_max−T_i)（早到者全泡着），Piecemaker 的机制本质是把求和项从 n 个砍到 |MLC| 个——**作用于顺序统计量结构的机制设计**，而非排队策略。低 p_link 时 max 的尾变重，正是 ΔF 钟形低端的成因〔自析〕；γ-Boost 式的尾常数分析机器在此完全未开发。
- **TOPICS T7**（P2P 与新型网络协议，用法同 [entanglement-sched-infocom26.md](entanglement-sched-infocom26.md) 的 T7 条目）：量子三篇成族（调度/时延/协议）在 T7"协议被物理约束逼回原点重造"的叙事下收官。本篇的展品价值：经典网络里"先到先缓存、攒齐再转发"（包重组、乱序重排缓冲）是天经地义的设计默认；量子存储的腐坏性把这个默认变成性能毒药——Piecemaker 即"重组缓冲区"的量子重造，与 INFOCOM 篇展出的"链路层重造"同属 T7 协议思想博物馆的一个展柜。

## snowball 待读清单

1. Avis, Rozpędek, Wehner, "Analysis of multipartite entanglement distribution using a central quantum-network node"（Phys. Rev. A 107, 012609, 2023, [9]）——**Factory 基线原文**：2n-qubit 设定、NetSquid 评估、速率分析（本文"rates identical"的转引源头）与概率 BSM 情形都在这里；不读无法检验批判条 2。
2. Sharma et al., "Minimizing the number of edges in LC-equivalent graph states"（arXiv:2506.00292, 2025, [45]）——MLC 发现算法的底座（ILP/vertex-minor 判定），general Piecemaker 的可扩展性瓶颈与 E1 实验 MLC 数据的来源。
3. Van den Nest, Dehaene, De Moor 两篇（PRA 70, 034302 与 PRA 69, 022316, 2004, [23][24]）——LC 等价识别与图态图形演算的经典理论根源，"任意 stabilizer 态 ↔ 图态 + 多项式变换"的出处。
4. Dahlberg, Helsen, Wehner, "How to transform graph states using single-qubit operations: computational complexity and algorithms"（Quantum Sci. Technol. 5, 045016, 2020, [59]）——vertex-minor 复杂度谱系，判断"更快 MLC 算法"的现实空间（对应批判条 4）。
5. Vardoyan, Guha, Nain, Towsley 量子 switch 系列（SIGMETRICS'19 [10]、Perform. Eval.'20 [13]、Queueing Syst.'22 [12]）——同组的解析传统；评估批判条 3"补一个耦合/占优证明"时可借的工具箱。

阅读顺序：1（基线与速率出处，最优先）→ 2（MLC 算法）→ 3/4（理论底座与复杂度边界）→ 5（解析工具）。

## 实验扩展设计（挂 [labs/T7-p2p-labs.md](../../../labs/T7-p2p-labs.md)，E 级草案 2 个；纯 stdlib Python 可做——Bernoulli 链路生成与 Pauli 噪声传播皆随机过程抽样，小规模 stabilizer tableau 可手写，无量子硬件依赖，仪器级验证不构成量子实验结论）

- **E1｜门噪声下 LC 增益的 crossover（检验批判条 1）**
  - 假设 H1：存在单 qubit Clifford 门错误率阈值 p_gate\*，端用户修正门的错误率超过它时，general Piecemaker 相对 MVC/Factory 的保真度优势消失甚至反转；且 p_gate\* 随目标态所需 LC 变换深度单调下降（变换越深、暴露的门越多）。
  - 方法：n≤8 手写 stabilizer tableau 仿真（Pauli 传播：每个门按概率 p_gate 追加随机 Pauli；存储噪声按论文口径每 round 以 p_depol/4 抽 X/Y/Z），先在 p_gate=0 复刻 Fig.12 的 cube/cycle/wheel 三图 ΔF 曲线作校准，再扫 p_gate∈{10⁻⁴..10⁻²}；端用户 LC 修正门序列从 [23] 类算法推出，拿不到就按协议步数上界近似并标注〔V〕。
  - 判据/证伪点：若 p_gate=0 复现不出 cube/cycle≈0.06 > wheel<0.04 的次序，先查实现再谈假设；若整个 p_gate 区间内 general Piecemaker 均不劣于基线（无 crossover），H1 证伪——说明 LC 门噪声在现实区间可忽略、论文的无噪门抽象在实用域无害（这本身是有价值的负结果，按协议标注入库）。
- **E2｜早释放存储器的多路复用红利（检验批判条 4 被打发的问题）**
  - 假设 H2：把网络扩为 N>n 端节点、交换机 n 个可灵活分配的存储 qubit、请求流为随机 k-子组 GHZ 分发的稳态设置后，Piecemaker 因逐步释放交换机存储，其稳态吞吐（完成态/单位时间）在**存储受限区间**（N/n 中等、请求强度高）显著高于 Factory，且保真度优势不因并发反噬；存储充裕区间两者持平。
  - 方法：离散事件仿真（heapq 事件堆 + 状态机：端节点 idle/generating/entangled、交换机存储器 free/reserved/held），Factory 与 GHZ Piecemaker 各套同一层"请求到达→分配存储→完成释放"调度壳（简单 FIFO+首次适应，机制面保持公平），扫 N/n∈{1.5..4}×负载强度；参数点取 Fig.9 边界附近（p_depol=0.005、p_link≈0.2——恰是 Factory 达不到 1/2 而 Piecemaker 能达到的域）。
  - 判据/证伪点：若所有 N/n 下两者吞吐相同（瓶颈全在最慢链路到达、存储从不构成 binding constraint），则"rates identical"在多路复用设定下也成立、H2 证伪——说明早释放释放掉的只是"账面资源"；若吞吐确有增益但并发实例因争用端节点/链路使保真度跌破单实例水平，则需重新划定机制边界，产出"吞吐-保真度"双指标曲面作为对该协议的改进输入。
