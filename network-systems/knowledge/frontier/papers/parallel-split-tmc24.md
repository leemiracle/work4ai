# EPSL：资源受限无线边缘上的高效并行分裂学习（IEEE TMC'24）— 精读笔记

## 元信息

- **论文**：Efficient Parallel Split Learning over Resource-Constrained Wireless Edge Networks
- **作者**：Zheng Lin（港大 EEE，一作，原复旦）、Guangyu Zhu（UFL）、Yiqin Deng（山大控制学院）、Xianhao Chen（通信作者，港大 EEE + HKU Musketeers 数据科学研究院）、Yue Gao（复旦）、Kaibin Huang（Fellow，港大）、Yuguang Fang（Fellow，CityU）——[hsfl-tmc25.md](hsfl-tmc25.md) 同一作者群（Lin/X.Chen/Gao），**本篇即 HSFL 的前身/单层版**：EPSL 结论自认的 future work（收敛分析）两年后由 HSFL 兑现
- **venue**：IEEE TMC 2024，DOI 10.1109/TMC.2024.3359040；本地 PDF 带 arXiv:2303.15991v4（2024-01-24，cs.LG）水印，期刊终版卷期页码未读〔V〕。引用数：任务口径 253（未独立核验〔V〕）；本库侧车 crossref 记 176（`data/venues/metadata/tmc-2024.jsonl`）
- **本地 PDF**：`data/venues/pdf/tmc/2024/0013-efficient-parallel-split-learning-over-resource-constrained-.pdf`（15 页，pypdf 抽取 77.8k 字符，质量良好）
- **抽取质量**：全文通读 Abstract/§1–§8 与参考文献；公式上下标轻度乱码但结构可辨（Eqn.5 聚合系数向量逐项核对）；图 4b/7–13 为曲线+标注级数字，25.5%/51%/50%/75.5% 等按图注与正文直读口径引述
- **读法**：框架+无线优化论文——先读 Fig.1/Table 1 五框架对照与 Fig.4 动机实验，精读 §4 七步训练协议（Eqn.5/6）、§5 时延模型（Eqn.13–23）、§6 三变量块 BCD（Algorithm 2/3）、§7 仿真（Table 3–5、Fig.7–13）

## 一句话与核心贡献（向外行解释）

在 parallel split learning（PSL）的反向传播起点插一步"**先按客户端加权平均末层激活梯度、再做 BP**"（average-then-backprop），把服务器需回传的梯度维度从 C·b 压到 ⌈φb⌉+C(b−⌈φb⌉)（φ=1 时即 C·b→b）、顺带免去 SFL 的模型交换，再把子信道分配/功率控制/切点选择（cut layer selection）联合优化为最小化每轮时延的 MINLP，BCD 分解求解。外行版：手机算不动大模型，就把模型按层切开——手机算前几层、把中间结果（activations）发给基站边的服务器算后几层，这就是 split learning；多手机并行后，能力有限的边缘服务器反成瓶颈。本文让服务器"合并同类项"：各手机送回的误差信号先加权平均再往回推，回推次数从"每手机每样本一次"降到"平均后一份+少量保留份"，精度几乎不掉、每轮时延省一半；另配一套"哪个手机用哪个频段、发多大功率、刀切在第几层"的联合调优，再省约一半。

## 问题定义

- **动机链**：FL 纯端侧训练对资源受限设备不可行——VGG16 有 138M 参数（32bit 下 528MB）、单次 FP 需 15.5G MACs；vanilla SL 串行轮训设备导致时延过大；SFL/PSL 并行化后，瓶颈转移到**资源受限的边缘服务器**（5G 基站/AP 算力有限）与**大体量 cut-layer 数据交换**（PSL 交换 activations 及其梯度，SFL 还要叠加模型交换）。
- **Table 1 五框架对照**（FL / vanilla SL / SFL / PSL / EPSL × 五属性）：EPSL 是唯一同时做到"部分计算卸载 + 并行训练 + 免模型交换 + activations' gradients 降维"的框架；PSL 是 EPSL 在 φ=0 时的特例。
- **straggler 问题**：异构信道条件与设备算力使每轮瓶颈由最慢者决定，资源管理与切点选择是同一枚硬币——切点决定通信载荷（ψj/χj）与两端计算量（ρj/ϖj）的分配，资源分配决定最慢者的传输时间。
- **优化问题 P（Eqn.24）**：min T(r, µ, p)——r 子信道分配（C1/C2：每子信道独占一设备，避免同频干扰）、p 各子信道发射 PSD（C5 每设备功率上限 pmax、C6 总功率阈值 pth、C7 非负）、µ 切点（C3/C4：唯一切层）；非凸混合整数非线性规划，NP-hard。注意 **φ 不在决策变量里**（批判点）。

## 架构解剖：七步训练协议

模型按层切为 W=[Ws; Wc]，服务器初始化、切分并广播客户端模型；此后每轮七步（Fig.2/Fig.5）：

1. **客户端 FP（并行）**：设备 i 从本地数据抽 mini-batch（b=64），算得 cut layer 激活 Si=f(Xi; Wc,i)；
2. **上行传输**：把 activations **连同标签**发给服务器；
3. **服务器 FP**：拼接全体激活 S=[S1;…;SC]∈R^{bC×q} 走服务器侧 FP（脚注 2：串行/并行执行不影响时延式）；
4. **末层梯度聚合 + 服务器 BP（核心步）**：每设备取 ⌈φb⌉ 份末层激活梯度，按 λi=Di/D 加权跨设备平均（Eqn.6：z^{ℓs}_{s,j}=Σᵢλᵢz^{ℓs}_{s,i,j}）得聚合份，其余 (b−⌈φb⌉) 份保持未聚合；两类梯度拼接后走一次 BP 得 Gs 并更新 Ws——**回传梯度维度从 C·b 降到 ⌈φb⌉+C(b−⌈φb⌉)**；
5. **聚合梯度广播**：BP 到达 cut layer 后，服务器把聚合梯度在共享信道上广播给全部设备（速率 R^B 取全系统最弱信道增益 γw=min γ(Fk,di)，保守建模）；
6. **未聚合梯度单播**：其余梯度按设备定向发送；
7. **客户端 BP（并行）**：各设备用收到的梯度更新本地 Wc,i。

**每轮总时延**（Eqn.23）：T = maxᵢ{T^F_i+T^U_i} + T^F_s + T^B_s + T^B + maxᵢ{T^D_i+T^B_i}——前后两个 max 即 straggler 项；服务器 BP 时延 = [(⌈φb⌉+C(b−⌈φb⌉))κsΦB_s + CbκsΦL_s]/fs，其中**末层 BP 仍需对全部 Cb 样本执行**（末层梯度是聚合的原料），聚合本身的计算时间被忽略（脚注 3）。φ∈[0,1] 的语义：φ 越大时延越低但"个性化特征被聚合成共享特征"的信息损失越大，论文按任务分级（虚拟助手可高 φ、医疗诊断宜低 φ）。

## 关键机制

1. **average-then-backprop vs backprop-then-average**：传统 PSL mini-batch SGD 先各自完成 BP 再平均梯度（Pal et al. 在 cut layer 平均 local gradients 属此列）；EPSL 反向——先平均回传梯度再 BP，直接减少 BP 次数。两者在激活函数非线性时**数学不等价**，论文的辩护是 ReLU/Sigmoid 在一定区间内线性或近似线性（无定量误差界）；这一"合并回传"同时消灭了 SFL 所需的模型交换——客户端模型只靠广播回的聚合梯度隐式互学（"learn the shared features from each other"），免聚合防过拟合。
2. **EPSL-PT 分阶段训练**：前期 φ=1 冲速度、接近收敛区切回 φ=0（即 PSL）保精度——展示 φ 的灵活性，但**切换时机无判据**（"close to the convergence region"一语带过）。
3. **贪心子信道分配（Algorithm 2）**：目标函数只由 straggler 的首尾两段时延决定，故每轮优先服务 max{TF+TU, TD+TB} 的设备；第一轮把**低中心频率**（传播特性好）的子信道分给**算力最弱**的设备，逐设备保底一个子信道后，剩余子信道迭代补给当前 straggler，每次分配检查 C5 功率约束、违反者出局。
4. **速率空间凸化 + 三块 BCD（Algorithm 3）**：固定 r 后，把功率变量替换为速率变量 θ=B log₂(1+pG/σ²)（Eqn.28），功率约束化为速率的凸形式；epigraph 辅助变量 T1/T2 线性化两个 max。随后交替：θ 块是凸问题（CVX 可解）、µ 块是 MILP（**直接穷举**——理由是层数小：AlexNet 8 层、GoogLeNet 22 层）、T1/T2 有闭式解（Eqn.33/34）。BCD 对非凸混合整数问题**无理论收敛保证**（自认），实践少数迭代收敛且多初始点同解。
5. **静态网络假设与鲁棒性**：切点决策长期不变（仿真中直到收敛不更新）；Fig.13 对比每轮随机信道实现与理想静态增益，性能几乎无差——意味着不必频繁重跑 BCD，部署友好；移动性留 future work。

## 评估要点

- **设置**：C=5 设备（默认）均匀分布于半径 200m 小区、服务器居中；M=20 个 10MHz 子信道（共 200MHz）；fs=5×10⁹ cycles/s、fi∈[1,1.6]×10⁹；κs=1/32、κ=1/16 cycles/FLOP；b=64；pmax=31.76dBm、pth=36.99dBm、pDL=−50dBm/Hz、噪声 −174dBm/Hz；信道模型 LoS/NLoS 路损指数 2.1/3.4 + 阴影衰落 3.6/9.7dB。模型 ResNet-18（输入 64×64，Table 4 给出逐层参数量/FP FLOPs/激活大小画像——时延模型的输入）；数据集 MNIST（60000/10000）与 HAM10000（8000 训练/2015 测试，7 类皮肤病）；non-IID 设定为每设备仅 2 类。
- **精度（Table 5，HAM10000 IID，第 300 epoch，C=5/10/15）**：vanilla SL 77.58/77.65/77.62%，SFL 77.37/77.21/77.24%，PSL 77.33/77.29/77.12%，EPSL(φ=0.5) 77.24/77.11/76.93%，EPSL(φ=1) 77.12/**76.37/74.29%**——小 C 下五者相当；φ=1 在 C 增大时精度塌陷（聚合梯度"too general"难以拟合各本地数据），降 φ 或 PT 可救回。并行化本身有 ~0.2–0.3pp 的小代价（PSL vs vanilla SL），EPSL 再叠加一点点。
- **时延（Fig.4，动机实验，HAM10000 IID，C=5，ResNet-18）**：per-round 时延 EPSL(φ=1)/EPSL(φ=0.5) 较 PSL 分别降 **51%/25.5%**（图中标注，对照柱按布局为 PSL）；同等轮数下精度曲线几乎重合。
- **达标总时延**：Fig.9（达到 75.5% 精度，M=20、D=8000）——vanilla SL 时延随设备数 5→20 **上升**（固定带宽被摊薄），SFL/PSL/EPSL 反而**下降**（每设备样本变少 + 并行），EPSL 降得最快：梯度降维直接对冲频谱稀缺；Fig.10（数据集 2000→8000，C=5）EPSL 增长最慢（降维 + 免模型交换），vanilla SL 恒最差。
- **资源管理消融（四基线：a=RSS 分配+均匀功率+随机切点；b=贪心+功率+随机切点；c=RSS+切点+功率；d=贪心+切点+均匀功率）**：Fig.11（带宽 100–300MHz，φ=0.5）完整方案较 baseline a 省**约 50%** 每轮时延；带宽增大时功率控制收益递减（瓶颈转向计算），而贪心分配（对 straggler 定向）与 baseline c 的差距反而拉大；**切点优化的贡献 > 功率控制+子信道分配之和**（Fig.11/12 一致）。Fig.12：服务器算力 3→13×10⁹ cycles/s 时延从 ~1s 降至 ~0.2s，服务器越强资源管理收益越大。Fig.13：随机信道 vs 理想静态几乎无差（见机制 5）。
- **性质**：全部时延数字来自解析模型（FLOPs/cycles 折算 + 统计信道），精度曲线来自真实训练（平台未披露〔V〕），两者拼成 accuracy-vs-time 图——**纯仿真/半实物，无 testbed**。

## 批判性评估（Reviewer#2 视角）

- **无收敛性分析（自认）**：average-then-BP 与 BP-then-average 的偏差只有"ReLU 分段近似线性"的直觉论证，无误差界、无定标；φ 对精度的作用只有经验曲线（Table 5 的塌陷现象本身就没有理论解释——为什么 C=15 时掉 3pp 而不是 0.3pp？）。后继 HSFL 补了收敛论，但那是"时间维聚合周期 I_m"的版本，样本维聚合率 φ 的理论至今缺位。
- **φ 不进优化问题**：Eqn.24 只优化 r/µ/p，而 φ 是论文自己定义的"精度-时延第一旋钮"——框架贡献（φ 机制）与优化贡献（资源管理）两半身脱节：最优切点 µ* 显然依赖 φ（φ 大→服务器 BP 轻→切点应更深），论文却始终把 φ 当外生常数（仿真固定 0.5）。
- **理想国时延模型**：FDMA 每子信道独占、全员每轮参与、无 dropout/partial participation、无排队与协议开销；下行广播速率取全系统最弱信道（保守但粗糙）；激活不压缩。对照 [flash-fl-tmc24.md](flash-fl-tmc24.md) 用 13.6 万真机轨迹实证的 FL 世界（设备失败与参与偏差主导），本篇所有"50% 时延节省"都是在无故障世界里量出的。
- **外部效度窄**：数据集小（HAM10000 仅 8000 训练样本）、单模型 ResNet-18（64×64 输入）、C≤20、MILP 穷举切点依赖"层数小"（8–22 层）——对百层 Transformer，BCD 每轮穷举 + Table 4 式逐层离线画像的成本论证缺位；无误差棒/多种子方差报告〔V〕，77.x% 级别的 0.2pp 差异显著性存疑。
- **标签明文上交**：第 2 步 activations 连同标签上传，与 SL 家族"隐私增强"的开题动机相抵（conclusion 自认 label privacy 未解，引 [40] 差分隐私线却未整合）。
- **贪心无近似比、BCD 无保证**：均为实践有效（自述 + 引用经验证据），复杂度分析缺席〔V〕。

## 与知识库的关联

- **[hsfl-tmc25.md]（直系前身）**：同一作者群（Zheng Lin 一作/Xianhao Chen 通信/Yue Gao），本篇（TMC'24）→ HSFL（TMC'25）的演进把"单层 client-server 分裂 + 样本维聚合率 φ"升级为"M 层云边端 + 时间维聚合周期 I_m"，并补上本文缺的收敛论。对照读可提取该团队方法论：先工程框架后理论补全；两个旋钮（φ：每轮对多少账；I_m：隔几轮对一次账）是同一"同步量 vs 信息损失"权衡的样本维/时间维投影。
- **联邦家族（承接 hsfl 建立的切面地图）**：[flash-fl-tmc24.md]（规模化异构切面：真机实证通信非主导、失败率才是）——EPSL 恰在 Flash 未覆盖的"每轮必达"世界里给频谱定价，两篇拼合的完整图景是：无线资源优化的收益上界由参与可靠性决定；[filling-missing-tmc24.md]（数据切面：生成式 AI 补缺数）与本篇（算力/通信卸载切面）正交——联邦家族"缺什么补什么"的两条轴。本篇可登记为分裂切面的**单层基点**。
- **[galaxy-infocom24.md]（切分思想跨域）**：Galaxy 在推理侧按算力异构切 Transformer 层，本篇在训练侧按层切并调聚合率——共同第一性是"切点 = 通信载荷与算力卸载的交换点"；训练侧独有自由度是 BP 梯度流的形状（回传什么、回传多少），φ 旋钮在推理侧不存在；库内 [dnn-partition-tmc25.md](dnn-partition-tmc25.md) 可作车联网 inference 侧第三样本，三者可成"切分家族"系列卡。
- **TOPICS T7 文字引用（P2P 与新型网络协议）**：末层梯度聚合本质是把分布式训练的同步协议问题——哪些梯度需要跨客户端对账、多少保持本地——压进 BP 起点，与 T7 overlay/gossip"多久对一次账"母题同构（承 hsfl 的 I_m 口径，本篇是"每轮对多少账"的样本维样本）；正交子信道分配是 FDMA 信道化传统的直接继承，与 [cassini-nsdi24.md](cassini-nsdi24.md) "应用层重造时分复用"同款观察：训练时延目标重写了频谱分配的语义。labs 无 FL/SFL 专题条目，实验草案按 T7-p2p-labs 行为观察级纪律执行（承 hsfl/flash 挂法）。

## snowball 待读清单

1. **Vepakomma et al., Split Learning for Health（arXiv:1812.00564，本文 [14]）**——vanilla SL 源头，串行协议与隐私动机的出处。
2. **Thapa et al., SplitFed（AAAI'22，本文 [18]）**——SFL 底座：并行化 + fed server 模型聚合，"模型交换"开销的来源。
3. **Pal et al., Server-side Local Gradient Averaging（arXiv:2112.05929，本文 [41]）**——最近邻先行工作：cut layer 处平均 local gradients 解 server-side large batch 与 backward client decoupling；对照分清"在哪一层平均、先 BP 还是先平均"的差异即本篇增量。
4. **Wu et al., Split Learning over Wireless Networks: Parallel Design and Resource Management（JSAC'23，本文 [44]，即 hsfl 笔记的 [32]）**——联合资源管理+切点+设备聚类的先行者，本篇指其穷举复杂度受阻，BCD 是对其的效率增量。
5. **Kim/DeRieux/Saad（本文 [19]，切点-能耗-隐私交换）+ Joshi et al.（本文 [20]，无客户端同步的 SplitFed——PSL 一词的出处）**——PSL 定义与切点优化的两条背景线。
6. **自家谱系 forward**：Lin et al. [15][16][17]（6G edge SL 综述、U-shaped PSL 资源分配、LLM 到 6G 边缘）与 [hsfl-tmc25.md]（已在库）；本篇被引 253（任务口径）未扫〔V〕。

## 实验扩展设计（挂 labs，E 级草案）

> 挂 **T7**（labs/T7-p2p-labs.md 行为观察级纪律，与 hsfl/flash 一致）；均为本机 CPU 小模型 tiny smoke，不构成正式实验结论。

- **E1｜average-then-BP 偏差定标与自适应 φ（本机小 CNN + MNIST/HAM10000 子集）**：假设 H：φ-精度曲线平滑可预测，且可用训练损失曲率在线定位 EPSL-PT 的切换点——若成立，"φ 手工按任务分级"可升级为自适应旋钮。方法：固定切点，扫 φ∈{0,0.25,0.5,0.75,1}×non-IID 度（每设备类数 2/5/10），记录精度损失与每轮 FLOPs 省比的实际 Pareto 前沿；再实现"损失二阶差分触发 φ 降档"的 PT 变体对照固定轮数切换。判据：曲线平滑且 PT 自适应 ≥ 固定切换则 H 立；若出现阈值型断崖（某 φ 后精度崩塌，呼应 Table 5 的 C=15 塌陷），记录为负结果——并检验 BN 层（ResNet 的非线性主力，论文"ReLU 近似线性"论证未覆盖 BN）是否是断塌诱因。
- **E2｜频谱稀缺假设的稳健性（纯解析，stdlib 数值计算）**：假设 H：Fig.9"EPSL 降维对冲带宽稀缺"的结论在竞争信道（非正交独占）模型下仍稳健。方法：实现 Eqn.13–23 时延公式（逐层画像按 Table 4 口径自算），对比"FDMA 独占"与"共享时隙/竞争冲突"两种信道模型下最优 (µ, φ) 的漂移；扫描设备数 C 与带宽 B 的比值平面。判据：最优切点漂移 ≤1 层且 EPSL 优势排序不变则 H 立；若竞争信道下通信项被冲突时延放大到淹没降维收益，则本篇正交假设的适用边界需标注入库。

---

*依据：arXiv:2303.15991v4（TMC 2024 接收版）全文 15 页，pypdf 抽取 77.8k 字符，通读 Abstract–§8 及参考文献；锚点笔记 4 份（hsfl-tmc25 / filling-missing-tmc24 / flash-fl-tmc24 / galaxy-infocom24）+ knowledge/TOPICS.md T7 定义。Fig.4b/7–13 仅曲线与标注级数字（51%/25.5%/50%/75.5%/74.29% 等均按正文与图注直读口径引述）；TMC 终版卷期页码、训练平台硬件、当前引用数（任务 253 vs 侧车 crossref 176）、Algorithm 2 中循环上界 N 的定义〔V〕未读到。*
