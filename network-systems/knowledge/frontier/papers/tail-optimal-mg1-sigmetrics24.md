# 尾最优调度（SIGMETRICS'24）：Light-Tailed M/G/1 的 Strongly Tail-Optimal 调度

## 元信息

- **论文**：Strongly Tail-Optimal Scheduling in the Light-Tailed M/G/1
- **作者**：George Yu, Ziv Scully（Cornell ORIE；Scully 是 M/G/1 调度理论 SOAP 框架的核心作者）
- **venue**：PACMNET Vol.8 No.2, Article 27（SIGMETRICS 2024；本库语料 sigmetrics/2024；本地 PDF：`data/venues/pdf/sigmetrics/2024/0286-strongly-tail-optimal-scheduling-in-the-light-tailed-m-g-1.pdf`，33 页；arXiv:2404.08826v2；DOI 10.1145/3656011）
- **读法**：pypdf 抽取质量良好；正文 §1–7 全读（含 Thm 3.1/4.3/5.1 的证明正文与 §6 仿真设置）；附录 A–D 只读陈述与动机，证明未逐行核

## 一句话与向外行解释

**一句话**：在 job size 轻尾（class I）的 M/G/1 里，作者构造 **γ-Boost** 策略——"每个 job 假装自己比真实到达时间早 b(s) 到达，按最早'虚拟到达时间'优先服务"——并证明其尾常数达到全体策略的下界，解决了 Boxma–Zwart (2007) 的 strong tail optimality 开放问题；boost 函数有闭式 b_γ(s) = (1/γ)·log(1/(1−e^{−γs}))。

**外行版**：银行排队想让"极少数被服务超久的倒霉客户"（尾延迟）尽可能少。纯先来后到（FCFS）已经不错，但小单其实可以稍微插队——关键是插多少才不会把大单拖得更惨。本文给出数学上最优的插队量：每个小单按公式把到店时间往前"虚报"一段，虚报多寡随单子大小连续变化；理论上证明这是全局最优折中，仿真里对混合指数分布能砍掉一半以上的超长等待概率。

## 理论框架

**M/G/1 设定**

- 到达率 λ，job size S，负载 ρ = λE[S] < 1；响应时间 T = 到达→离开；work W 对所有 work-conserving 策略同分布（分析支点）。
- **class I 轻尾**（Def 2.1）：MGF 最左奇点 θ\* > 0 且 E[e^{θS}] → ∞ 当 θ ↑ θ\*；此时 W 的 MGF 在 γ 处为 simple pole，P[W>t] 渐近指数（Abate et al.）。指数、均匀、有界 Lomax皆属此类。
- 信息模型用 label-size pair (L,S)：L=S 即全信息；L 为粗类型（如 A/B 两类）即部分信息——boost 定义在 label 上，一套理论覆盖两种设定。

**尾最优的强弱口径（Def 2.2，承 Boxma–Zwart [7]）**

- π **弱尾最优** ⟺ ∃ 有限 c ≥ 1 使 sup_{π'} limsup_{t→∞} P[T_π>t]/P[T_{π'}>t] = c；sup 遍历**所有**抢占式全知策略（含可利用未来到达信息者）；c = 1 即**强尾最优**。
- 两层分解：decay rate γ 无人能超（[7,44] 已知），故弱尾最优者之间只竞争**尾常数** C_π = lim_{t→∞} e^{γt}P[T_π>t] = lim_{θ↑γ} (γ−θ)/γ·E[e^{θT_π}]（终值定理，[21, Thm 4.3]）；γ 是 γ = λ(E[e^{γS}]−1) 的最小正根（式 2.2）。

**与既有最优性口径的差分**

- heavy-tail 侧：SRPT/LAS 已弱尾最优，且 Wierman–Zwart 结果蕴含一大类 heavy-tail 分布下的强尾最优（本文附录 A 补记坐实）——问题基本解决。
- light-tail 侧：SRPT/LAS 是 **tail-pessimal**（未来小 job 的延迟量 R(S) 尾比 W 还重，decay rate 劣于 γ，[31]）；FCFS 长期是唯一已知弱尾最优（C_FCFS = C_W·E[e^{γS}]）；Nudge 族 [21,45,9] 打破"C_FCFS 不可改进"但未达下界。
- 结构性障碍：Scully–van Kreveld [39] 证明 SOAP 类策略（除 FCFS）decay rate 劣于 γ，全类不可能改进尾常数——γ-Boost 必须**走出 SOAP 类**：它用到达**时刻**（连续量）而非仅到达**次序**排序，这是与 Nudge 的本质区别（Fig 1.1：间隔近则短单先走、间隔远则保持原序）。

## 主结果（定理清单式）

- **Boost 策略族（§2.3）**：boost 函数 b: L→R⁺，job 的 boosted arrival time = a − b(l)，调度规则唯一："按 boosted arrival time 从小到大优先"。
  - 两个极端校准理解：b≡0 退化为 FCFS；b(s)=r/s（大 r）近似 SRPT——Boost 族在两极间连续插值；
  - 抢占/非抢占/中间版本全部结果通用（Remark 3.4）；仿真用非抢占版。不需要未来到达信息即可实现。
- **Thm 3.1（Boost/Cheat 尾常数闭式）**：若 E[b(L)(e^{γS}−1)] < ∞（式 2.4；全信息下即 b(s)=O(1/s)(s→0) 且 O(1)(s→∞)），则
  C_Boost = C_Cheat = C_W·E[e^{γ(S−b(L))}]·exp(λE[b(L)(e^{γS}−1)])，特别地 Boost 弱尾最优；
  - 直觉：tagged job 的 boost 等价于给自己一份 size 折扣（第一因子）但招来"穿越工作量"（第二因子指数项）；两因子的乘积在 b=b_γ 处取到全局最优平衡；
  - 证明已读（§3.3）：tagged job 以 boosted arrival time = 0 的 Palm 视角（W 仍平稳）+ crossing work V(u) 的上下界夹逼（Lemma 3.3）+ Campbell 定理算 V 的 Laplace 泛函（Lemma 3.5：E[e^{θV(u)}] = exp(λE[(e^{θS'}−1)min{B',u}])，全篇计算引擎）；
  - 式 2.4 是"boost 不能太猛"的门槛：小 job boost 过大时长 job 会被无穷多小 job 穿越，连弱尾最优都保不住。
- **Cheat 工具（§2.4）**："作弊版 Boost"可服务当前 busy period 内**尚未到达**的 job（release time = busy period 起点，响应时间可为负）。Thm 3.1 显示作弊不改变尾常数——上界（诚实 Boost）与下界工具（作弊 Cheat）在同一常数处会师。
- **Thm 4.3（batch 最优性，下界来源）**：全信息下 θ-Cheat 最小化任意有限批的 θ-cost Σᵢ E[e^{θTᵢ}]，从而 E[e^{θT_{θ-Cheat}}] ≤ inf_π E[e^{θT_π}]。
  - 直觉：boosted arrival time 恰是 WDSPT（加权折扣最短处理时间优先，Pinedo Thm 3.1.6）优先级的 −(1/θ)log 单调变换——即**负折扣率**的单机调度变体（作者称文献未见，folklore 级 interchange argument，正文给出证明梗概）；
  - 拼装：busy period 当 batch，renewal-reward 拼回 M/G/1（E[|B|]=1/(1−ρ) 与策略无关，所以"每 job 平均 θ-cost 最优 ⇒ 稳态期望最优"）；
  - 两个技术障碍（§1.6，已读）：(i) batch 松弛允许提前服务，须证"诚实版不显著劣于作弊版"——按 busy period 切 batch 恰好够用；(ii) E[e^{γT}] 恒为无穷，只能全程用 θ ↑ γ 的极限工作。
- **Thm 5.1（主定理）**：令 C\* := liminf_{θ↑γ} (γ−θ)/γ·E[e^{θT_{θ-Cheat}}]，则：
  - (a) C_{γ-Boost} = C\* = C_W(E[e^{γS}]−1)·exp(λE[b_γ(L)(e^{γS}−1)])——E[e^{γ(S−B_γ)}] 恰好化简为 E[e^{γS}]−1，是 b_γ 设计精妙之处；
  - (b) 全信息（L=S）下 **γ-Boost 强尾最优**（C\* ≤ C_π 对一切 π 成立来自 Thm 4.3，C_{γ-Boost} = C\* 来自夹逼）；
  - 其中 θ-optimal boost（Def 2.3）：b_θ(l) = (1/θ)·log E[e^{θS}|L=l] / (E[e^{θS}|L=l]−1)；全信息时化归 (1.2) 式；
  - 证明已读（§5）：Lemma 5.3（由 x·log(1+1/x) ≤ 1 推出 E[B'_θ(e^{θS'}−1)] < 1/θ，保证式 2.4 对 b_γ 成立）+ Lemma 5.4（b_θ 与 θb_θ 均随 θ 单调降，支撑 θ→γ 的单调收敛换序）。
- **附录 A–D（陈述采信、证明未核）**：
  - A：regularly varying heavy-tail 下 SRPT/LAS 等强尾最优，坐实 [7,46] 猜想；
  - B：部分信息下 batch 最优性（WDSEPT 版）成立但推不出 M/G/1 版（busy period 内 job size 相依）；
  - C：部分信息下 γ-Boost 优于一切 Boost 实例；D：双标签设置下 γ-Boost 尾常数优于 Nudge-M（任意 K）。
- **数值锚点（§6 仿真，5000 万到达/配置；分布：Uniform(0,2)、Exponential、Hyperexponential[Exp(2)/Exp(1/3), p=0.8]、Bounded Lomax[α=2, 上界 4]，均值皆 1）**：
  - 尾常数改进：Exponential 约 30%，Hyperexponential 超过 50%（摘要：中等波动即达 50%，波动更大改进更大）；
  - 全分布全负载（ρ=0.5/0.8/0.95）对 FCFS **随机占优**（所有 t 处 TIR>0），且预渐近改进常超渐近 TIR；
  - 鲁棒性：γ 高估比低估稳（Fig 6.4a，建议保守设 γ̂>γ）；size 估计加 LogNormal 乘性噪声 sd=0.5 时 TIR 仍 >20%（Fig 6.4b）；
  - 高 CoV²（8.5/20.25，Fig 6.3）：SRPT 在 t_0.99 前胜、γ-Boost 在 t_0.999 反超——渐近最优与预渐近实用的交叉点实证；
  - 部分信息双类（均值比 2/5，ρ=0.75）：γ-Boost 的渐近 TIR 均优于取最优 K 的 Nudge-K/Nudge-M。
- **作者自列的开放方向（§7，采信）**：部分信息+抢占下的强尾最优（猜需 Gittins 型 boost）；M/G/k 与 dispatching；G/G/1（猜想仍成立）；均值-尾常数 Pareto 前沿；多类加权尾常数与 decay rate 平衡（accumulating priority 路线 [44]）；PIFO/SP-PIFO 硬件部署；γ 的经验测量法（直接测 work 分布的衰减率，免估整个 S 分布）。

## 批判性评估（Reviewer#2 视角）

1. **class I 覆盖面**：全部理论押在"MGF 最左奇点是 simple pole"上；真实服务时间（LLM 输出长度、流大小）常见重尾/次指数，落出 class I 即无任何保证（附录 A 只救回 regularly varying）。作者自己只说"likely generalize"到同为 simple pole 的 (λ,S) 组合——半重尾区是空白。
2. **强尾最优是纯渐近口径**：最优性只锁 t→∞ 的常数项；论文自己的 Fig 6.3 显示高波动分布上 SRPT 在 t_0.99 之前全面占优——SLO 若定在 p99 而非 p99.9，"最优"策略反而不是最优。渐近理论与预渐近实践的断层只靠仿真弥合，无预渐近界。
3. **γ 与 size 的可获性**：b_γ 需要 (λ,S) 的 MGF 根；全信息要求到达即知 size。LLM 推理恰好两端都缺：输出长度未知（部分信息）且分布漂移。鲁棒性实验（§6.4）是单一平稳分布上的孤立扰动，未测漂移/在线估计 γ；部分信息下的强尾最优性整体只是猜想（Remark 5.2）。
4. **单队 Poisson 世界**：M/G/1 + Poisson 输入；多服务器（M/G/k）、dispatching、非 Poisson 到达（作者仅"猜想 G/G/1 仍成立"）、多优先级类的加权尾常数（§7.2 自列）全部留白——而这些恰是真实 serving 集群的形态。

## 与知识库关联

- **最优性口径三棱镜**：[llm-sched-optimal-sigmetrics25.md](llm-sched-optimal-sigmetrics25.md)（吞吐/稳定性最优，RAD）↔ 本文（尾延迟最优，γ-Boost）↔ [mell-infocom25.md](mell-infocom25.md)（在线竞争比，MELL）——同一"调度"名词下三种互不可替代的最优性维度；LLM 推理若同时挂 SLO 尾延迟，本文是缺失轴的理论锚点。
- **排队论传统（TOPICS T7 语料锚点）**：纯理论 SIGMETRICS 谱系样本——与 llm-sched-optimal 同属"排队论进 AI 系统"路线的基座层（那篇走的 Mitzenmacher 综述路线，本文是其单队理论极限）。
- **部分信息调度**：label-size pair 模型 + b_γ(label) 直接对应"已知 prompt 长度/用户类型、不知输出长度"的 LLM serving 实例——与 spin-infocom25 的 MAB 匹配同属"信息不完全下的排序"，但工具（指数矩 vs 学习）不同。

## snowball 待读清单

1. Grosof, Yang, Scully, Harchol-Balter, "Nudge: Stochastically Improving upon FCFS"（SIGMETRICS'21 [21]）——前身与 tagged-job 分析技术源头；
2. Boxma & Zwart, "Tails in Scheduling"（PER 2007 [7]）——强弱口径定义与开放问题原典；
3. Nuyens, Wierman, Zwart, "Preventing Large Sojourn Times Using SMART Scheduling"（OR'08 [31]）——light-tail 下 SRPT/LAS tail-pessimal 的证明；
4. Charlet & Van Houdt, "Tail Optimality ... Nudge-M"（arXiv:2403.06588 [9]）——并行工作，Nudge 族内部最优；
5. Alcoz, Dietmüller, Vanbever, "SP-PIFO"（NSDI'20 [3]）——作者自荐的硬件部署路径（PIFO 抽象的近似）。

## 实验扩展设计（挂 labs，E 级草案）

**E-T1 γ-Boost 进 LLM serving 队列（trace 驱动，stdlib 离散事件仿真，桌面级）**

- 假设 H1：单 GPU serving 队列上，以"预测输出长度"为 label 的部分信息 γ-Boost，在轻尾化截断（cap 长度于 p95 外）的 trace 上，p99.9 JCT 尾对 FCFS 的改进 ≥ Thm 3.1 闭式预测的渐近 TIR 的 70%；
- 方法：公开 LLM serving trace（ShareGPT 长度谱）+ M/G/1 离散事件仿真，对照 FCFS/SRPT/Nudge-K；扫 ρ∈{0.5,0.8,0.95} 与 CoV；γ 由式 2.2 数值求根，b_γ 按 Def 2.3 的 label 版计算；
- 判据/证伪点：若原始重尾 trace 上改进 <10%（class I 假设失效主导）、截断后才恢复，则把"轻尾假设覆盖面"这一 Reviewer#2 洞转为实证结论；若 SRPT 在 p99 前全面占优、γ-Boost 仅 p99.9+ 反超（复现 Fig 6.3 交叉），则标注适用边界。

**E-T2 γ 的在线估计与优先级量化鲁棒性（同仿真平台）**

- 假设 H2：按 §7.3 建议从经验 work 尾衰减率在线估 γ̂（滑窗），只要 γ̂ ≥ γ（高估侧）且相对误差 ≤2×，TIR 保持 oracle 的 80% 以上；
- 方法：对 E-T1 平台注入分布漂移（两分布分段切换），比较在线 γ̂ vs 离线 γ；同时仿真"boosted arrival time 量化为 k-bit 优先级"（PIFO/SP-PIFO 硬件约束），扫 k∈{8,12,16}；
- 判据/证伪点：漂移快于估计窗时若 TIR 跌破 FCFS 平价（<0），则"经验测 γ 即可部署"的作者断言被证伪；若 k=8 量化损失 >10% 渐近 TIR，则 SP-PIFO 部署路径可行性存疑。
