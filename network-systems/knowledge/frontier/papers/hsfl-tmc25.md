# 分层分裂联邦学习：收敛性分析与系统优化（IEEE TMC'25）— 精读笔记

## 元信息

- **论文**：Hierarchical Split Federated Learning: Convergence Analysis and System Optimization
- **作者**：Zheng Lin、Wei Wei、Xianhao Chen（通信作者，港大 EEE）；Zhe Chen、Yue Gao（复旦大学空间互联网研究院/计算机学院）；Chan-Tong Lam（澳门理工）；Jun Luo（NTU，IEEE Fellow）——与 [fedsn-tmc25.md](fedsn-tmc25.md) 同一作者群（Lin/Chen/Gao/X.Chen），本文引用 FedSN 为其参考文献 [4]
- **venue**：IEEE TMC 2025（本库语料 tmc/2025）；本地 PDF 带 arXiv:2412.07197v2（2025-04-21）水印，期刊终版卷期页码未读〔V〕
- **本地 PDF**：`data/venues/pdf/tmc/2025/0054-hierarchical-split-federated-learning-convergence-analysis-a.pdf`（15 页）
- **抽取质量**：pypdf 全文抽取（76.1k 字符）通读 Abstract/§I–§IX + 附录 A/B/C；公式排版有轻度乱码（求和号上下标移位），Theorem 1 第二项分母结构经附录 B 推导链（Eqn.30–33）反推核对为 (βγ/N)Σσ_l²；图 4–9 只有曲线与轴标签，数字以正文引述口径为准
- **读法**：理论+系统论文——先读 abstract/intro 与动机实验（Fig.2），精读 §IV 收敛性分析（含附录证明）、§V–VI 优化问题与算法、§VII–VIII 实验设置与结果

## 一句话与向外行解释

- **一句话**：把 split federated learning（SFL）从"客户端—服务器"两层推广到任意 M 层云-边-端系统（HSFL），推导出按层分解的收敛上界——陈旧度惩罚项 4β²γ²Σ_m 1{I_m>1}I_m²·Σ_{l∈第m层}G_l² 只落在"聚合不频繁且实体数>1"的层——并据此把模型切分点（MS）与各层聚合周期（MA）联合规划成"最小化达标训练时延"的混合整数规划，BCD 分解后两个子问题各自可解到最优（MA：Newton-Jacobi + 2^M 枚举；MS：Dinkelbach→MILP），仿真中比随机 MS/MA 快 ≥9 倍收敛。
- **外行版**：手机跑不动大模型，于是把模型按层切开：手机只算前几层，中间层交给基站边的服务器，重活交给云——这就是"分裂学习"。但它原本只有"手机—服务器"一级，手机一多服务器就累趴。本文把这套"接力"扩展成三级以上的层级制，并回答两个工程问题：刀切在哪里（切得浅、手机轻但中间结果传输变胖）、每一级多久"对一次答案"（对得勤学得快但费流量）。答案是先证一条数学不等式：不常对答案的层级会让模型"走样"，走样程度与该层所含参数的梯度大小成正比——然后让理论和时延公式联立，算出唯一的最优切点与各层对账周期。

## 系统与理论框架

**从 SL/SFL 到分层组织**。SL（Vepakomma'18）让客户端与服务器分工训练同一模型；SplitFed（AAAI'22，本文 [18]）把 SL 并行化并引入 FL 式周期聚合，但仍是两层——服务端单点成为规模瓶颈。HSFL 的系统模型（§III-A）：M 个计算层级，第 1 层是 N 台边缘设备，第 m 层有 J_m 个计算实体（边缘服务器/基站侧服务器），顶层 M 通常只有一个云（脚注：云内互联时延相对无线/骨干网可忽略，视为一个逻辑服务器）；一个位于云上的 fed server 负责按层聚合。全局模型按层切成 M 段：w = [w_1; …; w_M]，第 m 层子模型含 L_m 层，切点由决策变量 µ_{m,l}∈{0,1} 指定。

**每轮两阶段**（Algorithm 1）：
1. *split training*（每轮）：FP 自底向上——设备用本地 mini-batch 算前几层，把 activations+标签交给上层实体继续算，直到顶层的云；BP 自顶向下逐层回传 activations' gradients。关键结构性事实：一个上层实体同时持有多个客户端的子模型，可在**每轮免费**对其求平均（Eqn.3，实体内聚合零通信）；因此顶层与"单实体层"永远同步。
2. *sub-model aggregation*（每 I_m 轮）：第 m 层各实体把子模型上传 fed server → 加权聚合（Eqn.4）→ 下发。I_m 不是固定值，可随网络状态在线调整（§VI）。

**假设与主定理**（§IV）。假设两条标准光滑/有界条件：A1 每个本地损失 β-smooth；A2 每层随机梯度方差与二阶矩有界（σ_l²、G_l²），另设无偏梯度估计器。这组假设里**没有任何跨客户端梯度散度（non-IID 异构度）项**——这是后文批判的焦点。在此之上：

- **Lemma 1（客户端漂移）**：E[‖w_m^t − w_m^{t,n}‖²] ≤ 1{I_m>1}·4γ²I_m²·Σ_{l=L_{m-1}+1}^{L_m} G_l²。直觉：距上次聚合至多 I_m 步、每步漂移 ≤ γ·梯度二阶矩，两次放缩（(t−t₀)≤I_m 与求和项数 ≤I_m）相乘得 I_m²；I_m=1 时恒为零。
- **Theorem 1（收敛上界）**：γ≤1/β 时，(1/R)Σ_t E‖∇f(w^{t-1})‖² ≤ 2ϑ/(γR) + (βγ/N)Σ_{l=1}^L σ_l² + 4β²γ²Σ_{m=1}^{M-1} 1{I_m>1}I_m²·Σ_{l∈第m层}G_l²，其中 ϑ=f(w⁰)−f*。三项分别对应"望远镜求和的初始化项 / 采样噪声项（随 N 衰减）/ 层级陈旧度项"。
- **Corollary 1（达标轮数下界）**：达到精度 ε 所需轮数 R ≥ 2ϑ/(γ(ε − 噪声项 − 陈旧度项))——这是把收敛论"变现"为系统优化的桥梁。

**Insight 1/2**（正文自述）：I_m 越小收敛越快；切点 L_m 决定哪些层的 G_l² 落进哪一层的陈旧度项（切点即"梯度质量的层归属分配"）；J_m=1 的层该项消失（单服务器层永同步）。动机实验（Fig.2，CIFAR-10 non-IID + VGG-16）给出两个量化钩子：三层 client-edge-cloud 比两层 client-edge / client-cloud 分别快 **1.6×/4.6×** 收敛；I_1 从 20 放宽到 140 精度明显下滑、切点加深（L_1=3→5）精度同样下滑——MA 与 MS 各自非平凡。

## 主结果（定理清单式）

证明核对状态：Lemma 1（附录 A）、Theorem 1（附录 B）、Proposition 1（附录 C）的推导链均已逐步读完，骨架自洽；Corollary 1 为 Theorem 1 移项。未见独立的收敛率阶证明缺口，但若干严格性细节见批判节。

1. **Theorem 1 的结构性贡献**：把 FL 经典 K-step averaging 分析（Karimireddy'18 一脉）推广到"每层不同步频率"的设定，陈旧度惩罚按**层归属**分解——顶层（I_M=1）与单实体层自动免疫。与两层 SFL 前作 AdaptSFL（[26]）的差异在 M−1 个不同的 I_m 与切点耦合进同一求和。
2. **联合优化问题 P**（§V）：min_{I,µ} T(I,µ) = R·T_S(µ) + Σ_m ⌈R/I_m⌉·T_{m,A}(µ)，约束 C1（Corollary 1 精度 ε）/C2–C4（每层边界唯一切点、切点随层数单调加深）/C5（实体内存：activations+梯度+优化器状态+参数 < ρ）/C6（I_m 正整数）。时延模型解析式：T_S = max_n(ΣFP+Σ上行+ΣBP+Σ下行)，聚合时延 = 实体上传/下发的 max。这是非凸混合整数非线性规划，NP-hard。
3. **归约链**（§VI）：Corollary 1 取等号消去 R、⌈R/I_m⌉≈R/I_m、引入累积二阶矩 Ĝ_l² 把 Σ_{l∈第m层}G_l² 写成 µ 的线性组合、epigraph 辅助变量 T 线性化 max——得到 P″。
4. **Proposition 1（MA 子问题）**：目标对每个 I_m 先减后增（导数分母中的 Ξ(I) 对 I_m 单调递增、端点变号 ⇒ 唯一驻点），Newton-Jacobi 解 ∂Θ′/∂I=0 得实数解 Î，取整到 {⌊Î⌋,⌈Î⌉}；再对"哪些层 I_m=1"做 2^M 枚举兜底全局最优（M 小，如经典三层架构 M=3）。**结构洞察**：聚合通信开销小的层应更频繁聚合——实践中 fed server 在云上，低层的 b_m 更大，故 I_1 > I_2 > …（客户端子模型聚合最稀疏；实验典型值 I_1=140、I_2=20）。
5. **MS 子问题 P2**：给定 I，化为混合整数线性分式规划（MILFP），Dinkelbach 算法引入分数参数转 MILP 最优求解。
6. **Algorithm 2（BCD）**：交替解 P1/P2 直到目标变化 ≤ε；β/G_l²/σ_l² 的估计沿用 Wang et al.（JSAC'19 [28]）的方法；网络条件显著变化时重跑。
7. **实验结论**（§VIII，纯仿真）：三层（云 50 TFLOPS、5 台边缘服务器各 5 TFLOPS、20 台设备 [0.4,0.6] TFLOPS；上行 [75,80] Mbps、下行 370、边-云 [370,400]；batch 16、lr 5e-4；CIFAR-10/MNIST + VGG-16，non-IID 为 40 shard 每设备 2 片）：
   - HSFL 对五个基线（RMA+MS / MA+RMS / RMA+RMS / DAMA+RMS / RMA+AMS）全面占优；**MS 的影响 > MA 频率**（切点决定"整个模型的聚合节奏"）。
   - IID 下比无 MS 优化（MA+RMS）精度 +2.1%（CIFAR-10）/+1%（MNIST）、收敛加速 8.1×/8.5×；non-IID 下 +8.8%/+4%、加速 8×/7×；比完全随机（RMA+RMS）**至少 9×**。
   - 鲁棒性：计算/通信资源系数从 0.9 降到 0.3，HSFL 收敛时间仅微增，随机基线爆炸；三层比两层变体更耐资源收缩。
   - 消融：无任何聚合的 PSL（I₁=I₂=∞）最差，所提 MA 比 PSL 精度 +3.4%（IID）/+11.4%（non-IID）、提速 23.3%/10.1%，且逼近 I₁=I₂=1（等效集中式）；MS 消融 L₁=3,L₂=8 优于 5,8 与 3,10——与 Theorem 1 预测方向一致。

## 批判性评估（Reviewer#2 视角）

- **理论对 non-IID 全盲，却靠 non-IID 实验讲卖点**：A2 只有 per-layer 方差/二阶矩界，无 bounded gradient divergence（Γ）项，Theorem 1 在 IID 与极端 non-IID 下给出**同一个数值**；而实验中 non-IID 恰是最大的效应来源（加速比从 8.1× 跳到 8× 的同时精度增益 2.1%→8.8%，Fig.4 明显分层）。换言之，bound 无法解释自己实验里最显著的现象，最优 (I, µ) 在异构加剧时的外推无理论保障——理论是"收敛论背书的时延优化"，不是"异构感知的收敛论"。
- **评估是纯解析仿真的"理想国"**：20 设备/5 边缘/1 云、速率 uniform 采样、FLOPs 折算时延、latency 取 max_n 假设全员每轮参与；无 straggler/dropout/partial participation、无真实 testbed，客户端关联与资源分配先验固定（脚注 3 明示）。对照 [flash-fl-tmc24.md](flash-fl-tmc24.md) 用 136k 真机轨迹实证的失败率与参与偏差，本文的"1.6×/9×"都是在无故障世界里量出的；陈旧度项只建模 I_m 造成的"轮内漂移"，不建模"谁没来"。
- **严格性与一致性细节**：① Algorithm 1 第 28 行引 "Theorem 2" 但全文只有 Theorem 1（应为 Proposition 1，草稿残留）；② §VIII 出现 "HSFL and MA+RMA" 笔误（应为 MA+RMS）；③ Fig.2 caption 称参数 "consistent with Sec. VIII"，实际设置在 §VII；④ Proposition 1 的"唯一驻点"论证是逐变量的（Ξ 对单个 I_m 单调），**联合解 Î 的唯一性与全局最优性并未严格证明**，靠 2^M 枚举兜底时枚举的是"=1 vs >1"的粗粒度组合而非整数格；⑤ ⌈R/I_m⌉≈R/I_m 在 I_m 接近 R 时失真；⑥ BCD 只保证块内最优，联合解为次优（论文自述）。
- **隐私账本未结 + 估计成本未量化**：split training 每轮把 activations **连同标签**送高层实体——明文标签上交与 FL 的隐私动机相抵触，全文无一句隐私分析（SFL 谱系已知痛点，本文引言却以隐私开题）；β/σ_l²/G_l² 的估计开销、在线重估频率只说"follow [28]"，无量化。另 "HSFL" 缩写与 Xia et al.（CNSM'22 [21]）的同名层级 SFL 框架撞车——本文引用了它却沿用同名，检索与引用归属易混。

## 与知识库关联

- **联邦家族五切面补完**：[promptfl-tmc24.md](promptfl-tmc24.md)（参数切面：只传 prompt）、[fedcache-tmc24.md](fedcache-tmc24.md)（知识切面：logits 蒸馏免传参数）、[flash-fl-tmc24.md](flash-fl-tmc24.md)（规模化异构切面：真值测量"忽略异构的代价"）、[fedsn-tmc25.md](fedsn-tmc25.md)（星间切面：LEO 上按资源切子模型+staleness 补偿）、本文（**分裂切面**：按层切模型+分层聚合周期）。本文与 FedSN 同一作者群：FedSN 把"按预算切模型"写进卫星轨道约束，本文把"按层切+按层聚合"写进云边层级约束——两个域共享同一套"切分+陈旧度"理论骨架，对照读可提取该团队的通用方法论。
- **与 Flash 的正面对话**：Flash 实证"通信只占小头、瓶颈在训练轮数与设备失败"；本文的 MA/MS 优化正是在给"聚合频率 vs 收敛轮数"的交换率定价，但其无故障假设恰是 Flash 证伪的世界——两者的结论拼起来才是完整图景：分层聚合的收益需在 availability 约束下重估。
- **[galaxy-infocom24.md](galaxy-infocom24.md)（模型切分思想跨域）**：Galaxy 在推理侧按算力异构切 Transformer 层（HMP），本文在训练侧按层切+定聚合周期；共同的第一性是"切点=通信载荷与算力卸载的交换点"，本文的增量是切点还进入收敛率（G_l² 的层归属）——推理没有这个维度，这是训练侧切分独有的自由度。
- **TOPICS T7（P2P 与新型网络协议）**：分层聚合拓扑（fed server 周期性按层同步）是 P2P overlay/gossip"多久对一次账"问题在云边系统的重生——I_m 即各层的同步周期，实体内免费平均即"同机房 gossip 零成本"的层级化表达；层级化同步周期设计与 T7 关注的覆盖网络维护/churn 补偿同构。

## snowball 待读清单

1. **Thapa et al., SplitFed: When Federated Learning Meets Split Learning（AAAI'22，本文 [18]）**——SFL 协议底座（fed server、两阶段训练的出处）；读懂它才能分清本文哪些是 SFL 遗产、哪些是分层化增量。
2. **Lin et al., AdaptSFL（arXiv:2403.13101，本文 [26]）**——作者自家的两层 SFL 联合 MS+MA 前作；逐项对照定理形式，看"两层→多层"的理论增量到底有多大（本文自称"considerably more challenging"，值得核）。
3. **Xia et al., HSFL: An Efficient Split Federated Learning Framework Via Hierarchical Organization（CNSM'22，本文 [21]）**——撞名先驱：工程化层级组织、无收敛分析；对照"先工程后理论"与"理论驱动"两条路线的差异。
4. **Wang et al., Adaptive Federated Learning in Resource Constrained Edge Computing Systems（JSAC'19，本文 [28]）**——聚合周期自适应 + 收敛界驱动资源优化的经典模板；本文的参数估计法与 P1 的建模思路均源于此，回到源头核"层间补偿"洞察的出处。
5. **Wu et al., Split Learning over Wireless Networks: Parallel Design and Resource Management（JSAC'23，本文 [32]）+ Khan et al., IoT-J'24（本文 [34]）**——MS 优化不接收敛率的两条对照系（前者）与撞题的层级 SFL 联合通信学习设计（后者）；用来定位本文"MS 进收敛界"的独特卖点。

## 实验扩展设计（挂 labs，E 级草案）

> 挂 **T7**（`labs/T7-p2p-labs.md`：大规模分布式参与的同步周期/churn 观察纪律；FL/SFL 无专属 labs，按 T7"行为观察级"纪律执行，与 flash-fl-tmc24.md 的挂法一致）。两草案均为本机 CPU 小模型/tiny smoke（CIFAR-10 + 小 CNN 或 VGG-16 前若干层），不依赖远程算力、不构成正式实验结论。

- **E1｜non-IID 盲区的定量审判（挂 T7，本机小模型）**：
  - 假设 H1：Theorem 1 无跨客户端散度项，在 non-IID 加深时系统性低估所需轮数；由 bound 推出的最优 (I₁, I₂, 切点) 与经验最优发生漂移——理论"够用性"存在可测的异构阈值。
  - 方法：复刻论文协议的缩小版（若干虚拟设备 + 层级聚合模拟器 + 本机小 CNN），Dirichlet α ∈ {0.05, 0.1, 0.3, 1.0, ∞} 扫异构度；每个 α 下按 [28] 式估计 β/σ_l²/G_l² 代入 Corollary 1 得预测轮数 R* 与 BCD 推荐的 (I, µ)*，与网格搜索出的经验最优 (I, µ)_emp 对比（Kendall τ + 达标轮数比）。
  - 判据与证伪点：若所有 α 下推荐解与经验解排序一致（τ>0.8）且轮数预测偏差有界，则 H1 证伪——"无 Γ 项"不伤决策质量，bound 的工程实用性反而被加固（这是对论文有利的否定性证据，如实入库）；若 τ 随 α 减小跌破 0.5 且偏差单调恶化，H1 立，需补 bounded gradient divergence 项重推。证伪点：估计 G_l² 本身需跑若干轮训练，若估计方差大到不同 α 下 G_l² 分布重叠，实验降级为"估计噪声主导"观察并如实标注。
- **E2｜I_m² 陈旧度定标与层间补偿检验（挂 T7，本机小模型 + 解析拟合）**：
  - 假设 H2：Lemma 1 经三重柯西不等式放缩，I_m² 是过保守的定标——实测精度损失对 I_m 的指数 p≪2，意味着 MA 间隔还能再放宽、通信预算可省；且 Proposition 1 的"某层聚合慢可被其他层高频聚合补偿"（等精度曲线近似双曲线族）在实测中成立。
  - 方法：固定切点，扫 I₁×I₂ 网格（各 5–7 档），固定轮数测精度损失 δ(I₁,I₂)，双对数拟合每层指数 p₁/p₂；再取等精度水平集画 (I₁,I₂) 平面曲线，检验是否近似 I₁·I₂≈const 的补偿结构（对应 P′ 目标里 I_m 以乘积形式进入分子、I_m² 进入分母的形态）。
  - 判据与证伪点：p≥1.8 则 H2 证伪（bound 定标准确，BCD 解可信）；p≤1 则按 2^{1/p−1/2} 量化"可再放宽的聚合间隔"，同时论文 Proposition 1 的最优性声明要打折。若等精度曲线不是双曲线族（如出现阈值型断崖——超过某 I₁ 后精度崩塌而非平滑劣化），则"层间补偿"洞察在实践边界外失效，记录为负结果。证伪点：小模型上 σ_l²/G_l² 随训练进程漂移大，需在固定轮数窗口内取多次种子均值，否则拟合指数被训练噪声淹没。
