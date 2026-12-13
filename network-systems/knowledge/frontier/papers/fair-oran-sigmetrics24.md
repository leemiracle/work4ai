# Fair Resource Allocation in Virtualized O-RAN Platforms（SIGMETRICS/PACMNET'24）— 精读笔记

## 元信息

- **论文**：Fair Resource Allocation in Virtualized O-RAN Platforms（运行刊头题 "Online Learning for Fair vRANs"）
- **作者**：Fatih Aslan、George Iosifidis（TU Delft）、Jose A. Ayala-Romero、Andres Garcia-Saavedra（NEC Labs Europe）、Xavier Costa-Perez（i2CAT/NEC Labs Europe/ICREA）——NEC+Delft 的 O-RAN 资源管理长线（vrAIn/FluidRAN/Nuberu 同族）
- **venue**：Proc. ACM Meas. Anal. Comput. Syst.（PACMNET，SIGMETRICS 2024），Vol. 8, No. 1, Article 17, 2024-03；DOI 10.1145/3639043；arXiv:2402.11285v1
- **本地 PDF**：`data/venues/pdf/sigmetrics/2024/0220-fair-resource-allocation-in-virtualized-o-ran-platforms.pdf`（34 页含附录，pypdf 抽取质量良好：正文/算法/定理/评估数字全可读，仅图内数据点标注偶有错位——已按〔V〕标注）
- **读法**：精读（全文：动机实测 → 双侧公平建模 → 鞍点变换 → optimistic FTRL 算法与 regret 定理 → trace 仿真 + O-RAN 测试床）
- **定位**：理论（在线凸优化 OCO）与系统（O-RAN 测试床实测）的双面论文——把"公平"从逐 slot 指标提升为跨整个运行周期的 **long-term (horizon) fairness**，并在对偶空间用鞍点算法追踪

## 一句话与向外行解释

- **一句话**：为虚拟化 O-RAN 平台设计两个带性能保证的资源管理策略——非实时（non-RT，1–10 s slot）把 vBS 计算负载公平地分派到 O-Cloud 的 CPU/GPU 处理单元（PU），近实时（near-RT，100 ms slot）为每个用户动态设定最小传输块尺寸 minTB——两者都用 optimistic FTRL 在线学习求解，对未知且时可变（甚至对抗式）的参数给出次线性 regret，且公平性按**整个运行周期**而非单 slot 计。
- **外行版**：把基站搬进云机房后，"算这些数据要花多少电"成了新账单，且这笔账取决于用户信号好坏和机器类型——信号差（SNR 低）的数据在 CPU 上算得慢又费电，GPU 快但更耗能。本文做两件事：一是每秒重新决定"哪家基站的活分给哪台机器"，让各家基站的性能、各台机器的省电份额**长期看都一碗水端平**（多厂商 O-Cloud 里机器属于不同老板，这点变成商业需求）；二是规定用户"攒够多大的包才许发"（minTB），因为 GPU 处理一个包的耗电几乎与包大小无关——攒大包省电，代价是用户等更久，所以要公平地分摊等待。整套决策不依赖任何先验参数模型，预测准就学得快、预测烂也有保底。

## 问题

1. **vRAN 能耗成为一等公民且不可预测**：vBS 软件函数的能耗可超过无线发射本身；Fig.1（法兰克福运营 RAN，2023-05，毫秒粒度）显示小区负载剧烈波动，Fig.6 显示无线资源占用与 MCS 同样多变——静态策略必失效。基带处理有 1–3 ms 硬 deadline，违者丢数据且浪费已耗能源。
2. **PU 异构性产生的分派困境**：实测（Intel Xeon CPU core vs NVIDIA V100 GPU，Fig.2）表明 14 dB SNR 下 GPU 解一个 TB 比 CPU 快约 5× 却多耗 2.5× 能；LDPC 迭代解码在低 SNR 需要更多计算。小而"干净"（高 SNR）的负载给 CPU 更省电，大而低 SNR 的负载给 GPU 保 deadline——最优分派随时间漂移且依赖未知参数（负载 λ、容量 C、SNR、电价 p）。
3. **公平必须是长期的双侧概念**：现有公平在线学习只做 per-slot fairness（代价高、范围窄）；本文要求 horizon fairness，且同时两侧——对 vBS 是性能公平（α-fairness over 平均效用），对服务器是能耗节省分摊公平（β-fairness over 平均节省，α 可 ≠ β）。多厂商 O-Cloud 中这是可靠性（负载均衡）与商业公平的需要。技术障碍：F_α(1/T·Σu_t) 里的时间平均使标准 OCO 的时间分解失效。
4. **minTB 的节能-时延权衡**：GPU 对 TB 尺寸近不敏感（15 dB 下 20 kb→1.7 mJ、100 kb→2.8 mJ，TB 大 5× 能耗仅增 0.5×），小 TB 是纯浪费；但抬高 minTB 阈值迫使用户攒包等待。需在近实时尺度（xApp，100 TTIs/slot）逐用户决策，并把时延公平地分散到用户间。

## 设计（四件套）

### ① 双层问题的形式化（§3、§5）

- **负载分派（Algorithm 1，non-RT rApp at SMO，A1 接口下发）**：决策 x_ijt∈[0,1] 为 vBS i 的负载分给服务器 j 的比例，约束为每 vBS 一个 simplex（multi-simplex 集 X）。效用 u_t(x)（vBS 性能，凹，容量溢出时骤降）、能耗节省 h_t(x)（相对"独服全部负载"的基准，凹）。目标 max F_α(avg u) + F_β(avg h)，F 为广义 α-fair 函数（α=1 比例公平，α→∞ max-min）。对手模型：{λ_t, C_t, u_t, h_t} 可被 adversary 任意选择，仅事后揭晓。
- **minTB 策略（Algorithm 2，near-RT xApp，O1 接口逐 TTI 执行）**：决策 y_t∈[0,K]^I 为各用户最小 TB 尺寸；效用 = 用户 buffer 为空的时间占比（时延代理），成本 c_t(y) 为 HA 能耗（凸、随 y 递减）。目标 G_α = F_α(avg u) − avg c，用标量 φ 权衡节能与公平。

### ② 鞍点/Fenchel 变换解锁 horizon fairness（§3.2）

构造代理函数 Ψ_t(θ,φ,x) = (−F_α)*(θ) − θᵀu_t(x) + (−F_β)*(φ) − φᵀh_t(x)，利用双共轭等价 F(u_t(x)) = min_θ Ψ（凸共轭可解析写出：α≠1 时为 α(−θ)^(1−1/α)/(1−α) 项）。时间平均的公平目标由此变成**对 θ、φ、x 三组变量分别可时间分解的线性结构**——公平追踪被转移到对偶空间，θ、φ 恰好充当"长期公平记账本"。

### ③ Optimistic FTRL + 自适应正则 + 闭式解（§4）

- 对偶空间用二次正则（强度 σ_1:t ∝ √Σ‖κ_τ − κ̃_τ‖²，按历史预测误差累积缩放），原空间因 multi-simplex 结构用熵式正则（η_1:t ∝ √Σ‖·‖²∞，ℓ∞ 范数）。
- **optimistic 元素**：每 slot 用梯度预测（如上一 slot 负载外推）加速学习，预测准时 regret 变 O(1)，不准时最坏仍 O(√T)——Lemma 4.1 把二次正则 optimistic regret 在完美预测下改进到 O(1)（此前 [66] 只有 O(√T)），是理论增量之一。
- 全部更新有闭式解（Prop.1 对偶投影式截断、Prop.2 原空间 softmax 类多 simplex 推广），O(1) 内存 O(1) 计算，无需运行时求解优化问题——实测执行 <10 ms，满足 RIC 时限。

### ④ Regret 定理与扰动预算（Thm 4.3 / Thm 5.1）

双侧公平 regret 上界 = 原空间项（ℓ∞ 预测误差累积）+ 两个对偶空间项 + **残差项**（θ_t 偏离其周期均值与最优效用向量的内积）。残差在对扰动的 sublinear budget（budgeted/partitioned severity 两类预算）下保持次线性——比随机平稳假设弱得多。依赖度：对服务器数 J 仅 log（熵正则红利），对 vBS 数 I 线性（multi-simplex 结构代价）。minTB 定理结构类似（Thm 5.1）。

## 评估（要点，只写读到的数字）

- **测试床**：2× NVIDIA V100 GPU 作 HA + Intel Xeon Gold 6240R（32 核中 16 核做信号处理）；Intel FlexRAN 处理；DPDK BBDev 实现 O-RAN AAL（LPU 抽象）；能耗用 RAPL（CPU）与 nvidia-smi（GPU）测；异构 HA 用"GPU2 减半速度 + 能耗翻倍"仿真；流量按 FALCON 采集的真实 BS trace 生成、按 5G 规范调制加噪。所有算法执行 <10 ms。
- **分派策略仿真**（Scenario 1 平稳：I=5 vBS、J=4 服务器、各参数均匀抽取如 λ~U[4e6,6e6)、SNR~U[10,30)；Scenario 2 非平稳：容量按周期 √T 正弦、其余 vanishing 扰动）：fairness regret 次线性（图中甚至为负值），**几十个 slot 即收敛**到基准性能，5 次平均。
- **分派策略测试床**（5 vBS × 各 100 用户）：(α,β) 扫描表——(1,1)：41.92 mJ/Mb、吞吐 0.851；(1,2)：12.08 mJ/Mb、0.624；(2,2)：40.00 mJ/Mb、0.776；(0,0) utilitarian：23.12 mJ/Mb、0.847。utilitarian 把负载几乎全给 GPU1 和 CPU、完全弃用慢而贵的 GPU2；horizon-fair 几乎拉平两块 GPU 的能耗，比 slot-fair 的能耗分散更均衡。α 增大偏吞吐、β 增大偏节能，但二者交互非线性，φ_h 归一化须谨慎（作者明言）。
- **minTB 动机**（Fig.9）：GPU 处理时间对 TB 尺寸近无关；minTB=25 kb 时能耗最多降 4×、时延最多增 20 ms（对比无阈值的现行默认）。
- **minTB 仿真**（三场景：平稳 10 用户 / trace 驱动 5 用户 ρ 放大 1–8× / 对抗 ping-pong）：预测质量 good（噪声系数 0.001）比 moderate（0.3）收敛更快；trace 场景因无限制对手残差项不消失；受限对抗场景 T>1000 后 regret 归零；10 次平均。
- **minTB 测试床**（Fig.10）：相比无阈值默认策略，调 φ 可**省 67% 能耗、代价 ~15 ms 额外平均时延**；最多省 72% 而时延不超过 ~38 ms。逐用户时延分散上 α=1 与 α→∞ 更公平，但后者产生 >3× 能耗；三条能耗虚线 73.05/21.51/20.15 mJ/Mb 与各 α 的对应关系 PDF 抽取无法可靠确认〔V〕。
- 资助：EU SNS-JU BeGREEN / ORIGAMI / DAEMON；shepherd Igor Kadota。

## 批判性评估（Reviewer#2 视角）

1. **基线全是自家变体**：对照只有 slot-fair（按 [50,82,83] 的思路复现）与 utilitarian（α=β=0），且为公平比较特意关闭 optimistic 功能；与 vRAN 计算管理主线（Concordia/Nuberu/FluidRAN/vrAIn）或 [67] 的公平多租户 O-RAN 无正面端到端对比——"优于现有 vRAN 方案"实际未被检验，只检验了"优于两种朴素公平观"。
2. **"对系统状态无感"的叙事有折扣**：算法确实不需参数先验，但实验里效用/成本函数仍来自测试床测量的线性回归拟合（ζ、o、δ、γ 逐 SNR 拟合）加 (31)(32) 解析近似——端到端是"离线拟合 + 在线学习"混合，与 RL 系方案的差异被叙事放大了；附录称用平台真实验证了近似，但拟合误差对 regret 残差项的传导未量化。
3. **公平的代价与调参负担**：(1,2) 能耗 12.08 低于 utilitarian 23.12，恰恰因为 utilitarian 最大化"效用+节省之和"而非能效——公平参数的交互（(2,2) 反弹到 40.00）说明 α/β/φ_h 三旋钮非正交，作者承认需"attentively"选择；把调参问题转嫁给运营商而没有给自适应机制。
4. **规模与时延语境**：regret 对 J 仅 log 但对 I 线性，实验规模 I=5/J=4、用户 ≤10/100；真实 O-Cloud（几十上百 PU、成百 vBS）未验证。72% 节能的 headline 附带 ~38 ms 平均时延——对 eMBB 可谈、对 URLLC 直接不可用，而单一 α 无 per-service 区分（这恰是 Zipper 的准入层要补的位置）。两策略独立求解，跨层耦合（分派改变 minTB 的能耗输入）未建模。

## 与知识库关联

- **Zipper（[ran-slicing-assurance-nsdi24.md](ran-slicing-assurance-nsdi24.md)）——公平是保障的对偶面**：Zipper 把 SLA 保障做到应用级（谁该得多少、塞不下就拒绝），本文把代价公平地分散（谁该等多少、哪台机器该省多少）——同一 RIC 控制面里的两种"正义"；Zipper 的 admission control 正可补本文缺的硬 SLA 边界（批判 4）。
- **ScalO-RAN（[scalo-ran-infocom24.md](scalo-ran-infocom24.md)）**：同一 O-Cloud 能耗焦虑、同一 non-RT rApp 层，但工作负载是 AI 推理而非 L1 基带——两文并读可得"O-Cloud 上跑什么决定节能策略形状"的对照。
- **EExApp（[eexapp-infocom26.md](eexapp-infocom26.md)）——RAN 学习系对照**：GNN+RL 无最优性保证 vs 本文 OCO 有对抗场景 regret 保证；EExApp 优化 RU 睡眠+DU 切片、本文优化 PU 分派+TB 攒包，恰好不重叠——可拼成 O-RAN 能耗的"学习型/保证型"两路线全图。
- **FRCC（[frcc-nsdi26.md](frcc-nsdi26.md)）——"公平"两域同题**：FRCC 在拥塞控制里绕开不可能定理的办法是"只协调流数不协调速率"，本文是"在对偶空间跨 horizon 记账公平、不逐 slot 强求"——都是把公平从瞬时信号中解耦的思路；price of fairness（Bertsimas et al.）是共同引文。
- **TOPICS T7/T8**：T8（硬件-网络交叉）——CPU/GPU 的能耗-时延剖面（LDPC 可并行性、GPU 每 TB 能耗近常数）直接决定策略形状，是"硬件物理特性改写网络控制策略"的干净样本；T7（新型协议）——O-RAN RIC 的 A1/E2/O1/O2 控制接口与 rApp/xApp 闭环本身就是正在成形的新型控制面协议生态，本文是其一实例。

## snowball 待读清单

1. **Si Salem, Iosifidis, Neglia 2022**（[81]，Enabling Long-term Fairness in Dynamic Resource Allocation）——本文自认最近先行工作、被全面扩展的对象，backward 必读。
2. **vrAIn**（Ayala-Romero et al., MobiCom'19/TMC'22 [16,17]）——同组前作、深度学习 vRAN 编排，"学习型"路线的源头对照。
3. **Concordia**（Foukas & Radunovic, SIGCOMM'21 [38]）——vRAN 计算共享的实时系代表作，本文引用其 deadline/丢数据机制。
4. **Nuberu**（Garcia-Aviles et al., MobiCom'21 [40]）——共享平台上可靠 RAN 虚拟化，容量溢出→吞吐受损建模的出处。
5. **Mohri & Yang 2016 / Rakhlin & Sridharan 2013**（[66][76]）——optimistic learning 理论源头，Lemma 4.1 的改进基准。

## 实验扩展设计（挂 labs，E 级草案）

**E-FO1 双侧公平 regret 的最小复现与规模压力**（纯仿真，挂 labs/py 通用）
- 假设 H14：闭式鞍点 OFTRL 在合成场景下 fairness regret 次线性且几十 slot 收敛（复现 Fig.8(a)），且该性质在 I×J 放大 10× 后保持。
- 方法：只实现 Algorithm 1 数学核（Prop.1/2 闭式更新），按 Scenario 1/2 的分布造参数，预测质量三档（噪声系数 0.001/0.3/无）扫描，画 regret(T) 并拟合增长指数。
- 判据：regret 增长指数 <0.5（次线性）；预测质量单调改善收敛 slot 数。
- 证伪点：若 I=50/J=20 时 regret 线性化或 softmax 闭式更新数值溢出发散，则"轻量可扩展"叙事在规模端不成立——论文对 I 线性的 regret 依赖就从理论注脚变成实际墙。

**E-FO2 minTB 能耗-时延 Pareto 的解析沙盘**（挂 T8-hardware-labs，能耗-硬件剖面）
- 假设 H15：论文的解析近似 (31)(32) 生成的能耗-时延 Pareto 前沿能覆盖测试床锚点（67%@~15 ms、72%@~38 ms）。
- 方法：以 (31)(32) 生成能耗/时延曲面，扫 φ ∈ {25,50,75,100} 与流量放大因子 1–10，输出前沿曲线，叠读到的两个测试床锚点。
- 判据：锚点落在解析前沿 ±20% 带内。
- 证伪点：锚点偏离 >50% 说明测试床效应（PCI 传输延迟计入 GPU 处理、nvidia-smi 采样粒度）主导可解释部分，解析模型只配当趋势示意。

**E-FO3（远期，跨笔记）公平-保障联合：minTB × Zipper 式准入**
- 假设 H16：per-app 时延 SLA 硬约束下，α-fair minTB 的可行域收缩但仍有非平凡节能空间。
- 方法：在 Zipper 笔记的 MPC 准入框架上叠加 minTB 约束（URLLC app 阈值钉 0、eMBB 放开），混合负载仿真。
- 判据：URLLC 零违约前提下 eMBB 节能仍 >30%。
- 证伪点：若任何非零 minTB 都触发 URLLC 违约，则"公平分散时延"与"硬 SLA 保障"在此结构下不可同时成立——划出两篇论文能力域的真实边界。
