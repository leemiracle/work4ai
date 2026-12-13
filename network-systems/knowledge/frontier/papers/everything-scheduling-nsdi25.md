# Everything Matters in Programmable Packet Scheduling（NSDI'25）— 精读笔记

## 元信息

- **论文**：Everything Matters in Programmable Packet Scheduling
- **作者**：Albert Gran Alcoz（ETH Zürich，SP-PIFO 一作）、Balázs Vass（BME-TMIT）、Pooria Namyar（USC）、Behnaz Arzani（Microsoft Research）、Gábor Rétvári（BME-TMIT）、Laurent Vanbever（ETH Zürich）——ETH 网络系统组（nsg-ethz）+ 布达佩斯 BME 理论组联队
- **venue**：USENIX NSDI 2025（22nd，Philadelphia，2025-04-28~30，proc. pp.1467–1485；本库语料 nsdi/2025）
- **本地 PDF**：`data/venues/pdf/nsdi/2025/0291-everything-matters-in-programmable-packet-scheduling.pdf`（20 页；pypdf 抽取约 90K 字符，正文/Algorithm 1/附录 A 三定理一命题/附录 B MetaOpt 对抗输入分析/附录 C 资源表均完整可读，图内数值以正文叙述口径为准）
- **系统名**：PACKS（Programmable PACKet Scheduler）；代码开源（脚注 1：github.com/nsg-ethz/packs），另有 Java 实现
- **原型**：P4₁₆ 实现 439 行、12 stages，跑在 Intel Tofino 2（Edgecore DCS810，AS9516-32D）上线速验证
- **读法**：全文通读——§2 SP-PIFO/AIFO 双谱系动机、§4 设计（US/UD 双损失函数形式化 + 在线 Algorithm 1 + MetaOpt 分析）、§5 Tofino 实现（滑窗寄存器/对数级聚合/ghost thread）、§6 三段评估（rank 分布敏感性 → pFabric+公平排队 → 硬件带宽分配）
- **定位**：可编程包调度"存量硬件近似"路线的收官之作——首个**同时**逼近 PIFO 排序（scheduling）与准入（admission）双行为的调度器；与 ClubHeap（造新硅的"地基件"）构成 PIFO 议程两翼，见文末关联

## 一句话与向外行解释

**一句话**：PIFO 队列（按 rank 任意插位、按序出队的理想可编程调度抽象）有两个必需行为——出队按 rank 完美排序、入队只接纳最低 rank 的包；此前在现有交换芯片上的近似全都只做到一个：SP-PIFO/QCluster/AFQ/PCQ/Gearbox 只近似排序（丢包是设计的副产品），AIFO 只近似准入（单 FIFO 无法排序）。PACKS 在一组 strict-priority 队列上，用"滑窗监测的 rank 分布 + 实时队列占用率"算分位数，同一套分位数同时驱动**准入决策**与**队列映射**——rank 逆序最多降 7×（vs SP-PIFO）与 15×（vs AIFO），丢包最多降 60%（vs SP-PIFO，摘要口径），pFabric 场景小流平均 FCT 降 33%/2.6×。

**外行版**：完美的银行叫号系统应同时做到两件事：队满时把座位留给号码更靠前的新客（准入），且永远先叫最靠前的号（排序）。现有两派各修一半：一派把客户按号码段分进几条优先队伍（顺序大致对，但满员时胡乱拒客）；另一派只开一个窗口但严格按号码拦人（拦人对，可进了门完全不排序）。PACKS 先统计"最近到的客户号码分布"，实时算出"剩余座位该留给几号之前的人"，同时决定每个进门者站哪条队——一张分布表同时回答"让谁进"与"站哪排"。

## 问题

- **PIFO 双行为的拆解**：可编程调度 = rank 计算（策略）+ 按 rank 排序的排队结构（机制）。PIFO 是理想结构，但硬件难实现：需线速排序（入队后仍可能重排）、且可能丢弃**已入队**的高 rank 包给后到的低 rank 包让位——现有 ASIC 的 priority queue 既不能丢已入队包也不能改其顺序。于是所有近似方案都必须在 enqueue 时刻"预演"PIFO 的行为。
- **单边近似的系统代价**：只做排序的 SP-PIFO 一族不主动控制丢包——低优先包占着缓冲、高优先包反被挤掉，loss-sensitive 应用受损（§2.3 动机实验：uniform rank 下 SP-PIFO 从 rank 20 就开始丢包，而 PIFO 只丢 rank>90）；只做准入的 AIFO 跑在单 FIFO 上，无法近似任何依赖排序的算法（FCT 类目标全废）。
- **在线化的两难**：理想化分析假设批量到达且分布已知；真实场景包是流式到达、分布未知且非平稳。任何滑窗估计都面临"窗口够大才能覆盖分布 vs 够小才能快速跟进分布突变"的矛盾——这是 PACKS 自认的阿喀琉斯之踵（§4.5）。
- **附带丢包（collateral drops）问题**：priority queue 满时入队即丢。SP-PIFO 在同 rank 突发或单调递增 rank 流上会把包映进同一队然后大量丢弃（附录 B：全 rank-1 流让 SP-PIFO 丢 >60% 高优先包且 66% 缓冲空着）；近似 PIFO 的第三维度是**缓冲空间的有效利用**。

## 设计（四件套）

1. **分位数准入控制（approximate PIFO admission）**：批量模型下 PIFO 接纳的是分布 W 中分位数不超过可用缓冲比例 B/A 的最低 rank 包——即求最大 rdrop 满足 `W.quantile(rdrop−1) ≤ B/A`（式 1），凡 r≥rdrop 全丢；同 rank 超容量时再加时间阈值 tdrop 只留最早到者。在线版：用滑窗 W 估计分布、用队列占用率 b 估计拥塞，准入条件 `W.quantile(r) ≤ 1/(1−k·(B−b)/B)`，k 为突发余量参数。
2. **分位数队列映射 + 双损失函数（approximate PIFO scheduling）**：给每个 priority queue 设 rank 上界 qi（queue bound），包自最高优先级向下扫描（top-down，注意 SP-PIFO 是 bottom-up），进第一个满足 r≤qi 的队。定义两个"unpifoness"损失：**U_S**（排序误差）= 同队内不同 rank 对的概率和 Σp_W(r)·p_W(r′)，最优解 q*_S 让各队的分位数区间最均衡；**U_D**（映射丢包）= max(m_i−B_i, 0)，最优解 q*_D 让映射进各队的包数不超过队容量。两者不总一致，PACKS **选 q*_D**——因为当分布未知时，按队列容量比例分桶恰是排序误差的 worst-case 最优，即 q*_D 是 q*_S 的鲁棒上界，"选泛化性最强的那个"。
3. **在线算法（Algorithm 1）**：每包一次 top-down 扫描：若 `W.quantile(r) ≤ 1/(1−k·Σ_{j≤i}(B_j−b_j)/B)` 且队 i 未满则入队返回；扫完全部队列则丢。妙处有三：最低优先队列的映射条件 qn=rdrop−1 已隐含准入控制（一个条件双用）；所选队满则顺延到下一有空间的队（消灭附带丢包，SP-PIFO 在此直接丢）；top-down 顺延保序。理论上（附录 A）：Theorem 1 证明 |W|、B、T→∞ 且 rank 概率上下界为正、出队率 v<1 时，各 rank 的准入率与 PIFO 完全一致、丢包集合差 Δ(T)≤δ⁺；Theorem 2 证明同配置下 PACKS 与 AIFO 丢**完全相同**的包；Theorem 3 证明最高优先包的逆序数不多于 AIFO；Claim 1 给出相对 PIFO 的逆序上界 Θ(B·S)（且紧——单调递减 rank 序使其退化为 FIFO）。
4. **Tofino 2 数据面落地**：滑窗用 |W|=16 个寄存器 + 环形计数器（4 stages、每 stage 并行访问 4 寄存器，可用采样扩展）；分位数 = 统计窗口内 rank 更小的寄存器个数，两两求和需 log₂|W| 级、窗口取 2 的幂使除法变移位；队列占用率本来只在 egress 可见，用 **ghost thread**（Tofino 2 特性）周期性把占用率写回 ingress 可读寄存器（每队 2 clock cycles、一次一队，4 队共 8 cycles），扩展到更多队列时退用总缓冲占用率近似；准入/映射条件改写成 `B·(1−k)·n·W.quantile(r) ≤ (B−b)·i` 用 math unit + 移位实现。资源开销（附录 C，平均每 stage）：Stateful ALU 23.8%、SRAM 2.4%、TCAM 0%、Logical Table ID 10.9%。

## 评估（要点，只写读到的数字）

- **分布敏感性（Netbench 模拟，11Gbps CBR 过 10Gbps 瓶颈 1 秒，rank∈[0,100)，PACKS/SP-PIFO 8 队×10 包、AIFO/FIFO 1 队×80 包，|W|=1000、k=0）**：uniform 下逆序比 SP-PIFO/AIFO/FIFO 降 >3×/10×/12×；丢包总量各方案差 ±0.03%，但丢包分布差距巨大——PIFO 只丢 rank>90，SP-PIFO 从 rank 20 就丢，AIFO/PACKS 分别从 77/79 才丢。Poisson 下逆序降 5×/15×/17×，最低丢包 rank：PIFO 59、PACKS/AIFO 56、SP-PIFO 36、FIFO 20；逆指数（重尾）下逆序降 >7×/14×/15×，SP-PIFO 比 PACKS/AIFO **多丢 42%** 的包（无准入控制在偏斜分布下的代价）。
- **窗口大小**：|W|>100（覆盖全分布）才进甜点；1000 比 100 再降 22% 逆序、最低丢包 rank 69→78；10000 只再降 1%（78→80）；|W|=15（仅覆盖 15% 分布）仍比 SP-PIFO 少 30% 逆序、丢包起点 34 vs 18——窗口变小 PACKS 行为收敛向 SP-PIFO 但始终占优。
- **分布漂移（人为把滑窗内 rank 整体平移；作者自认非真实场景）**：正向漂移（新包优先级更高）较鲁棒——+25 时逆序比 SP-PIFO 少 34%、最低丢包 rank 46 vs 12；+50 时丢包在 rank 58 以下少 162×；+100 退化为 FIFO。**负向漂移是硬伤**：−25/−50/−75/−100 直接按比例丢 25%/50%/75%/100% 的包；对策只有加大 k 或缩窗。
- **pFabric 场景（144 服务器、9 leaf+4 spine、1G/4G 链路、web-search 负载、PACKS/SP-PIFO 4 队×10、|W|=20、k=0.1）**：小流平均 FCT 距 PIFO 仅差 5–9%（只用 4 个队），比 SP-PIFO 好 11–33%、比 AIFO 好 2.25×–2.6×、比 FIFO 好 3.2×–9.2×（重载收益最大）；p99 距 PIFO 差 8–49%，仍好于 SP-PIFO 2.2–12%、AIFO 1.8×–3.3×、FIFO 5–10×；全流平均 FCT 与 PIFO 打平甚至低 2–5%（长流未完成传输所致）；完成流比例距 PIFO ±0.01–0.2%。
- **公平排队（STFQ rank，32 队×10 vs 单队 320，|W|=10、k=0.2，对照 AFQ）**：短流平均 FCT 距 PIFO 10–24%，比 FIFO/AIFO/AFQ 好 2.5–5.5×/1.12–2.4×/9–27%；对 SP-PIFO 仅 ±6%（低载略输、80% 载好 6%）；70% 载分流量级看，距 PIFO 平均 17–26%、p99 15–54%，与 SP-PIFO 打平（±10%/±20%），**但 p99 被 AFQ 反超最多 31%**。
- **硬件（Edgecore DCS810 Tofino 2，100G→10G 瓶颈，4×20Gbps UDP，MoonGen，按优先级升序起流、降序停流）**：FIFO 均分带宽，PACKS 把带宽正确分给最高优先流——仅行为验证，无硬件 FCT 数字。
- **MetaOpt 对抗输入（rank 1–11 全部 15 包序列、缓冲 12、|W|=4、3 队×4）**：使 SP-PIFO 丢 >60% 高优先包的序列（全 rank-1 流）对 PACKS 无效；PACKS 最坏只比 SP-PIFO 多丢 3 个高优先包（对方最坏丢 8，2.33×）；逆序最坏案例 24 vs SP-PIFO 的 20（略差）；PACKS 自身的对抗输入 = 极高/极低 rank 的突发污染滑窗分布。

## 批判性评估（Reviewer#2 视角）

- **证据链错位：性能结论全在模拟、线速结论只在硬件**。所有 FCT/公平性数字出自 Netbench；§6.3 硬件实验仅是 4 条 UDP 流的带宽分配演示。更尖锐的是**配置断层**：模拟甜点 |W|>100（1000 用得最多），Tofino 原型 |W|=16——恰在作者自己画的"窗口太小、行为趋近 SP-PIFO"区间，靠采样扩展的提议〔V〕未实现未评估。"close-to-PIFO"与"runs at line rate"两组主张出自**不同配置**，同时成立的版本论文里不存在。
- **Theorem 2 是双刃剑**：同配置下 PACKS 与 AIFO 丢包完全相同——意味着相对 AIFO 的增益**纯粹**来自多队列排序、相对 SP-PIFO 的增益纯粹来自准入。贡献实质是"AIFO 准入 + SP-PIFO 式映射"的分位数化融合，真正的增量在形式化（U_S/U_D 双损失 + q*_D 作为 q*_S 鲁棒界的选择论证），机制上是组合而非突变。组合本身有价值（首个全行为近似），但摘要的"everything matters"叙事把这层包装得过重。
- **非平稳性处理停留在受控实验**：分布漂移实验是人为整体平移滑窗 rank（作者自认不反映真实场景——真实突变是渐进流入、滑窗逐步适应），可负向漂移仍暴露"按漂移量等比丢包"的脆弱性；pFabric/公平场景的 rank 分布本身大且非平稳（作者承认 challenging），却无真实 trace 的突变段（incast、流量切换）测试。调参面跨场景跳变剧烈：|W|/k = 1000/0 → 20/0.1 → 10/0.2，无自适应机制，运维者面对未知流量该如何设置论文未答。
- **公平场景增益微弱且被专项方案反超**：对 SP-PIFO 仅 ±6%，p99 被 AFQ 反超最多 31%——headline 增益几乎全押在 pFabric 一个场景。且 starvation 继承自 PIFO（脚注 7），PDA 等解法"可以叠加"但未实测；对硬件新路线（BBQ/Sifter）只做 related-work 分类无对比。多跳拓扑、与拥塞控制（DCTCP/Swift）的交互均未触及。

## 与知识库关联

- **[clubheap-nsdi25.md](clubheap-nsdi25.md)（PIFO 议程的对偶路线）**：ClubHeap 是"造新硅"的地基件——真排序数据结构、CPR=1、无需估计分布；PACKS 是"存量硬件"的全景件——不动 Tofino 一根硅线，用滑窗分位数估计换"今天就能部署"。两者互为镜像：ClubHeap 消灭的正是 PACKS 的全部近似误差源（排序误差 U_S、附带丢包 U_D、窗口估计漂移），而 PACKS 的 MetaOpt 对抗输入（突发污染分布）在真 PIFO 硬件上根本不存在——**近似路线的性能下界由数据结构路线免费超越**。ClubHeap 笔记提出的可编程数据面四件套（Empower 包处理/Horus 调度/MTP 传输/ClubHeap PQ）可把 PACKS 补为"调度"块在存量硬件侧的第五件：四件套讲"能做什么"，PACKS 讲"不换芯片能做到多好"。
- **[horus-nsdi24.md](horus-nsdi24.md)（调度决策下沉的两种对象）**：Horus 把**任务派发**（JSQ/power-of-2 选工人）下沉进数据面，PACKS 把**包的次序与丢弃**下沉进数据面；共享同一动机——微秒尺度下控制面来不及，数据面当场决策。Horus 需要 idleNodes 状态分发，PACKS 需要滑窗分布与占用率状态，都是"把调度器所需的状态搬进流水线"的工程。
- **[empower-nsdi24.md](empower-nsdi24.md)（有状态流水的手工编织 vs 通用化）**：PACKS 的滑窗寄存器 + log₂|W| 级两两聚合 + ghost thread 反向回写占用率，正是 Tofino 约束下"有状态跨 stage 计算"的极致手工版；RAPID 的 side ring/muTable 要把这类模式变成一等公民。PACKS 反过来证明：12 stages、Stateful ALU 23.8% 就能装下一个分位数调度器——给"通用有状态原语该省多少"提供了具体参照点。
- **[mtp-nsdi25.md](mtp-nsdi25.md)（占用率信号的两次实例化）**：MTP 的 8-bit pathlet 占用反馈与 PACKS 的队列占用率驱动准入，是同一"占用率即拥塞信号"思想（CoDel/AQM 传统，论文脚注 5 自认）分别在传输层与调度器上的实例化；两者都把准入/改道决策压到状态产生的那一层。
- **TOPICS T4（机制/策略分离）**：rank 怎么算是策略（端侧或上游 stage 决定），PACKS 只做机制（分位数准入 + 映射）；标题"everything matters"实为对"单目标优化"的否定，而 q*_D 取代 q*_S 的选择（放弃排序最优、换取分布未知时的 worst-case 鲁棒）是 [TOPICS.md](../../TOPICS.md) 可编程数据面→T4"机制不偏袒单一策略"的教科书案例——机制层主动选择更钝但更通用的那个解。

## snowball 待读清单

1. **SP-PIFO: Approximating Push-In First-Out Behaviors using Strict-Priority Queues（NSDI'20，Alcoz 等）**——队列映射谱系源头、同一作前作；PACKS 的 push-up/push-down 自适应 bounds 是它要替代的对象，bottom-up vs top-down 扫描的差异值得回读。
2. **AIFO: Programmable Packet Scheduling with a Single Queue（SIGCOMM'21，Yu 等）**——准入谱系源头；Theorem 2 证明 PACKS 与其丢包等价，其滑窗+占用率准入的原始论证（含采样扩展）是 PACKS 硬件化的直接依据。
3. **Programmable Packet Scheduling at Line Rate（SIGCOMM'16，Sivaraman 等）**——PIFO 抽象原点；九年议程的起点，与 ClubHeap 笔记的"SIGCOMM'16→NSDI'25"线索衔接。
4. **MetaOpt: Finding Adversarial Inputs for Heuristics using Multi-level Optimization（NSDI'24，Namyar 等）**——本文 §4.5/附录 B 的方法论工具；"启发式的最坏输入自动搜索"对本库评估任何启发式（含 labs 系列）都可借用。
5. **Spring/SP-PIFO theory（INFOCOM Workshops'22，Vass 等）**——式 (2) 最优 bounds 的 Bellman-Ford 变体多项式解法出处，BME 理论组同源；U_S/U_D 形式化的理论前驱。

## 实验扩展设计（挂 labs，E 级草案）

**E-P1 模拟甜点与硬件配置的断层测量**（挂 labs/py/t2_cc，stdlib 离散事件仿真，无外部依赖）
- 假设 H1：PACKS 对 SP-PIFO 的逆序优势随"窗口有效覆盖度"（|W| 相对一个调度间隔内到达包数）单调增长，且优势翻转点出现在覆盖度 <1 的区域——即 Tofino 原型 |W|=16 的真实配置落在优势消失的边缘。
- 方法：复刻 §6.1 设置（11Gbps CBR 过 10Gbps、rank uniform[0,100)、8 队×10、总缓冲 80），stdlib 实现 Algorithm 1 + SP-PIFO + AIFO + 理想 PIFO 四参照；扫 |W|∈{8,16,32,64,100,1000} × 到达率∈{0.5–1.1}，按 rank 分桶统计逆序与丢包。
- 判据：复现"|W|=15 仍比 SP-PIFO 少 30% 逆序"；证伪点：若到达率→1.1 时 |W|=16 的逆序劣势翻转（劣于 SP-PIFO），则"线速配置同时保有 close-to-PIFO"的主张在拥塞区不成立——论文最关键的实用性质疑成立。

**E-P2 真实形态的分布漂移：阶跃 vs 渐变 vs 污染**（挂 labs/py/t2_cc）
- 假设 H2：作者"真实突变是渐进流入、滑窗逐步适应"的辩护只对渐变（线性漂移）成立；阶跃切换与对抗性突发污染（附录 B 形态：极高/极低 rank 突发）各损失 >50% 平稳期优势，且损失量随 k 增大线性恢复。
- 方法：构造三类非平稳 rank 流——(a) 瞬时分布切换（uniform→逆指数）、(b) 线性漂移的混合权重、(c) 突发污染（每 1000 包注入 50 个极端 rank）；对每类扫 k∈{0,0.1,0.2,0.5}，以平稳期 PACKS/PIFO 逆序比为基线，量化优势保留率。
- 判据：渐变保留 ≥80%、阶跃/污染 <50% 则 H2 成立；证伪点：若线性漂移也跌破 50%，则滑窗路线对一切非平稳流量系统性失效，"窗口会逐渐适应"的核心辩护被推翻——论文适用边界比自称的更窄。

**E-P3 双贡献可加性消融（Theorem 2 的经验面）**（挂 labs/py/t2_cc）
- 假设 H3：PACKS 相对 AIFO 的 FCT 增益全部来自队列映射、相对 SP-PIFO 的全部来自准入，且两者可加（无交互项）——分位数框架把两个行为正交化了。
- 方法：消融网格——{AIFO 准入+FIFO 映射}=AIFO、{无准入+PACKS 映射}=SP-PIFO 变体、{AIFO 准入+PACKS 映射}=PACKS，跑 pFabric web-search 负载（复刻 §6.2 拓扑参数 144 服务器），对小流平均 FCT 做两因素分解。
- 判据：交互项 <10% 则"combine both worlds"叙事成立；证伪点：若准入控制改变了映射器所见的 rank 分布（被丢的高 rank 包不再进窗口/队列），产生 >10% 的协同或拮抗，则 U_S/U_D 独立优化的形式化遗漏了耦合，Theorem 2 的等价性只在丢包维度、不在端到端性能维度说明问题。
