# FedSN：异构 LEO 卫星网络上的联邦学习框架（IEEE TMC'25）— 精读笔记

## 元信息

- **论文**：FedSN: A Federated Learning Framework over Heterogeneous LEO Satellite Networks
- **作者**：Zheng Lin、Zhe Chen、Zihan Fang、Xiong Wang、Yue Gao（通信作者，IEEE Fellow）——复旦大学空间互联网研究院/计算机学院；Xianhao Chen（港大 EE）。资助：国家重点研发计划 2023YFE0116600
- **venue**：IEEE TMC 2025（本库语料 tmc/2025）
- **本地 PDF**：`data/venues/pdf/tmc/2025/0047-fedsn-a-federated-learning-framework-over-heterogeneous-leo-.pdf`（15 页）
- **语料状态与诚实声明**：本地 PDF 带 arXiv:2311.01483v5（2024-10-18）水印、IEEE 期刊模板版式；TMC 2025 归属按本库语料登记，期刊终版卷期页码未读〔V〕
- **抽取质量**：pypdf 全文抽取通读（82k 字符，正文/公式/图注可辨）；仅 Eq.4 中 r_i 取 min 时的分母符号 o 定义在抽取中丢失〔V〕，其余数字均直读原文
- **定位**：LEO-FL 谱系里首个同时建模**资源异构**（算力/内存/上行三合一预算）与**双层 staleness**（组内轨道周期失衡 + 组间版本差）的框架；对 FedSpace 一线的增量 = 从"时间补偿"升级到"时间 × 模型差异补偿"

## 一句话与向外行解释

**一句话**：在"每次过顶只能通 ~5 分钟、上行仅 ~12 Mbps、各星算力内存参差"的 LEO 星座上做联邦学习——把全局模型按隐层通道宽度切成多个"基本子结构"（粒度按组内最穷卫星的预算定），每颗卫星按自己的预算领一个子结构组合本地训练，地面站聚合成对角块拼装的定制全局模型；跨过顶窗口的模型陈旧度不再只看时间，而是用**权重余弦距离 × 时间加权**判"新旧"，低陈旧及时异步并入、高陈旧缓存到轮末小权重合并。

**向外行**：星座里每颗卫星都在采数据，但把原始数据传回地面太贵，于是让卫星各自用本地数据上课、只交作业（模型）。问题是卫星穷富不齐（算力/内存/上行三重受限），且只有飞过地面站头顶的几分钟才能交作业。FedSN 的办法：把一份大作业拆成几份小作业，穷卫星做一份、富卫星做三份，滚动轮换保证每份小作业都被所有卫星的数据练过；交回来的新旧作业按"和标准答案差多远"（而不仅是隔了多久）决定立即采用还是攒着慢慢消化。

## 问题（论文的三个挑战，均有 §2 测量背书）

1. **算力/内存异构 → under-training**：
   - 不同批次卫星资源不同；同一颗星运行时空闲资源随在跑任务优先级漂移——异构是静态+动态双重的。
   - FedAvg 实验（GBSense+VGG-16，10 星 VM 仿真）：under-training 卫星比例升到 20%/40%（算力）与 30%/50%（内存）时，精度显著劣于资源无约束的 Ideal（Fig.2）——静态 FL 框架直接不可部署。
2. **上行瓶颈（方向性与地面 FL 相反）**：
   - 实测 Starlink 商用链路（Iperf）：平均 downlink（星→地）≈100 Mbps、uplink（地→星）≈12 Mbps（Fig.3c）。
   - VGG-16 一个模型 528 MB，走 12 Mbps 上行分发一次需 ~5.87 分钟——模型分发（GS→星）卡在上行；而地面蜂窝 FL 卡的是反方向（端→服务器聚合）。**瓶颈方向翻转**是卫星 FL 的结构性特征。
   - 接触时间 Δt 取 5–15 分钟、出窗 100% 丢包（tc 仿真）：Δt=7 分钟比 14 分钟至少少一颗星完成上传，精度随之下降（Fig.3d）。
   - 论文并引 L2D2 一线回应"专用大 GS 不可怕"：专用 GS 虽有 Gbps/数百 Mbps 级速率，但多租户分摊后每租户所得仍然很窄——上行瓶颈是结构性的，不靠堆地面设施解决。
3. **双层 model staleness**（Fig.4：inter-group = 不同接触窗口可见星群；intra-group = 同窗口内不同轨道星群）：
   - inter-group 陈旧 = 窗口间歇导致的模型**版本差**；intra-group 陈旧 = 轨道周期差（默认 1:1.1:1.3）导致**参与频次失衡**。
   - 既有 LEO-FL 工作（FedSpace/Razmi/FedGSM/AsyncFLEO）只用时间依赖加权函数、不看模型权重差异：实验显示周期比 1:1.2:1.5 时第三 intra-group 的本地模型带来负梯度（Fig.5a）；10 个 inter-group 穷举发现只聚合最优 9 个反而优于纯时间补偿（Fig.5b）——模型间差异是必须建模的量。

## 设计（两件套：intra-group sub-structure scheme + inter-group 伪同步聚合）

0. **统一约束预算（Eq.2–5）**：算力 c_i（一个轨道周期能完成的训练比例）、内存 s_i（可用内存/模型大小）、上行 u_i（窗口内能上传的模型比例 r_iΔt/φ）统一映射为"能训全模型的几分之几"∈[0,1]；预算 b_i = min{c_i, s_i, u_i}——三类异构资源压成一个可比较的标量，是整套方案的地基。
1. **SCM 子结构定制**（partitioning + assembling）：
   - 按组内**最小**预算定粒度（min=0.25 → 全模型切成四个 ×0.25 基本子结构；只切隐层通道数，输入/输出层不变）；每星按 b_i 领对应数量（B={0.25,0.75,0.75} → 领 1/3/3 个）。
   - 组装：聚合后的子结构权重矩阵沿**对角**拼接、灰区置零（Eq.6，dropout 启发——牺牲部分权重换训练灵活性）。
   - 动机实验（Fig.8a）：无约束时宽模型收敛快、精度高；作者自造 VHeteroFL 变体（每星训所有付得起的固定宽度）下 ×0.25 反超 ×1——×1 只见到 1/4 卫星的数据，"每个子结构被全部卫星数据训练过"才是关键，"最宽"未必最优。
2. **SDM 自适应滚动分配**：随机分配（RD）→ 各子结构训练频次不均；静态分配（SD）→ 固定组合使子结构见不到分散数据。滚动窗口按各星预算定长、逐星前移起点（Fig.10），双保证：各子结构训练次数近似均等 + 每个子结构遍历所有卫星数据。
3. **SAM 组内聚合校正（Eq.7）**：短轨道周期卫星回传更频繁、全局模型偏向它们——聚合权重（按数据量比例）乘校正项 p_j/p_J，短周期者降权，平衡参与频次。
4. **PMAS 组间伪同步（Eq.8–12，Fig.11）**：
   - staleness 函数 S = d_k·s(τ_k)：d_k = 定制模型与最新模型的**权重余弦距离**（vec 后），τ_k = 两次聚合间隔的 inter-group 数，s(τ) 沿用 FedAsync 的 Constant/Polynomial/Hinge 族。
   - S ≤ γ_th 判为低陈旧 → 异步并入 W* = (1−S)W* + αS·W_k（及时并入促收敛）；S > γ_th → 入缓存，轮末按数据量聚成 W'、以小权重 (1−β) 并入（保泛化）。
   - Fig.11 走查（K=4）：A1 判高陈旧入缓存 → A2/A3 低陈旧即时并入 → A4 入缓存 → 轮末 A1+A4 聚合后小权重并入——"快的先走、慢的压舱"。
   - 卖点：自称首个把**模型权重差异**（而非仅时间）纳入 staleness 度量的 LEO-FL 聚合策略。
- **架构前提**：GS 单参数服务器，**不考虑星间链路**（脚注 1 引 Handley HotNets'19 与 FedSpace，称"没有证据表明 Starlink 的 ISL 在工作"）；一轮训练 = 最大轨道周期；五步工作流 partitioning → distribution（上行）→ on-satellite training → downlink 回传 → aggregation/assembling（Fig.6/7）。

## 评估要点（只写读到的数字）

- **设置**：
  - 测试床：Python 3.7/PyTorch 1.9.1，**一台 ThinkPad P17 笔记本**（Quadro RTX 3000、i9-10885H）以 VM 仿真卫星；
  - 星座：默认 N=24、J=3 轨道、周期比 1:1.1:1.3；预算 {0.25,0.5,0.75,1} 均匀分布；上行速率取自 Starlink 实测 trace；
  - 训练：VGG-16，lr=0.005，batch=128，cross-entropy，polynomial 加权函数。
- **数据集**：GBSense（空间调制识别，13 类，16k 训/4k 测）；EuroSAT（遥感图像，10 类，21.6k 训/5.4k 测）；non-IID 为按标签排序切 240 份、每星 10 份。
- **基线**：Ideal（无约束 FedAvg）/ SS+FedAsync / SS+FedAvg / FedSpace / FedAsync / FedAvg。
- **收敛精度（Fig.13；GBSense 第 250 epoch、EuroSAT 第 70 epoch）**：FedSN 达 98.19%（GBSense IID）/ 92.88%（non-IID）、94.11% / 83.26%（EuroSAT IID/non-IID），相对 Ideal 仅降 0.54 / 0.78 与 0.79 / 0.8 个百分点；non-IID 下所有框架收敛均慢于 IID（Fig.12 观察到的普遍现象）。
- **开销（Fig.14）**：与 Ideal 同精度前提下计算+通信开销降约 **38%**（量级：GBSense 通信总量 1–3.5 TB、计算 50–200 PFLOPs；EuroSAT 0.1–0.8 TB、20–80 PFLOPs）。
- **消融（Fig.17，GBSense IID）**：SCM+FedAvg 把 FedAvg 的 75.3% 提到 94.4%；SDM 优于 RD/SD、SAM 优于 FedAsync、PMAS 优于 SS+FedAsync（后三者仅曲线图，幅度见原文）。
- **扩展性（Fig.15/16）**：模型宽度 ×0.25–×1.0 全段 FedSN 贴住 Ideal、全面优于 VHeteroFL；卫星数 N∈{5,10,20} 对 FedSN 影响可忽略，VHeteroFL 随 N 增大精度下降。

## 批判性评估（Reviewer#2 视角）

1. **正文自相矛盾**：§5.1.1 声称"converged test accuracy … higher under non-IID setting than under IID setting"，但其自报数字处处相反（GBSense 98.19% IID vs 92.88% non-IID；EuroSAT 94.11% vs 83.26%）——写作硬伤，令读者对未见图表的数字一律存疑（另 Fig.7 图注预算 {0.25,1,0.75} 与正文示例 {0.25,0.75,0.75} 不一致）。
2. **"real-world LEO satellite networks" 名实不符**：全部训练实验在一台笔记本的 VM 上完成，真实成分只有 Starlink 速率 trace + tc 通断仿真；轨道动力学仅以"周期比 + 接触窗口门控"进入实验。单 GS、无 ISL 前提的引证停留在 Handley'19/FedSpace'22——Starlink 激光 ISL 公开在轨运行已多年，"没有证据 ISL 在工作"过时；多 GS/ISL 场景下两件套是否仍必要未讨论。
3. **对角块组装的容量天花板**：置零的非对角块意味着各 ×0.25 子结构之间**永不交互特征**，"全局模型"实为窄网宽度集成；"comparable to Ideal"只在 13/10 类 + VGG-16 上验证，跨通道特征要求更高的任务（更多类、更大模型、Transformer）是否仍 <1pp 完全开放；且推理期故事未交代——卫星上最终部署子结构组合还是组装模型？
4. **启发式与超参黑箱**：余弦距离作 staleness 代理是权重空间度量（非函数空间，non-IID 下有效性存疑）；γ_th "empirically determined"、α/β 无敏感性分析；全文无收敛性理论（对照 FedAsync 有分析）；最强对照 VHeteroFL 是作者自造变体而非已发表基线——宽度缩放路线的公平比较仍缺位。

## 与知识库关联

- **TMC 联邦三部曲（三瓶颈切面）**：[PromptFL](promptfl-tmc24.md) 攻"传什么"（prompt 替代参数）、[FedCache](fedcache-tmc24.md) 攻"传多省"（样本级 logits + 知识缓存），FedSN 攻"在什么链路上传、按预算传多少"（星地接触窗口 × 宽度切片）——三篇合读拼出"FL 交互对象 × 信道约束"的完整设计空间；FedSN 承 HeteroFL 的宽度缩放血脉，PromptFL/FedCache 则换交互物。
- **[GenAI Agents for Satellite](genai-agents-satellite-jsac24.md)**：卫星智能化两形态对照——JSAC'24 走控制面（LLM 建模 + MoE-PPO 决策资源分配），FedSN 走数据面（星上分布式训练）；同答"算力进卫星后放在哪一层"。
- **skycastle**：不在本库语料（grep 检索无命中），文字锚点——LEO 联邦训练调度线的相邻工作，后续入库可补 ISL/多 GS 视角对比。
- **TOPICS T7（分布式，用法同 [cassini-nsdi24.md](cassini-nsdi24.md)/[horus-nsdi24.md](horus-nsdi24.md) 的 T7 条目）**：GS 单参数服务器 + 组内同步/组间异步 = 半同步分布式训练的两级聚合层级（hierarchical FL 拓扑重演）；滚动窗口子结构分配 = 无协调下的轮转式块分配（round-robin 负载均衡）；接触窗口驱动训练节拍 = 机会调度（opportunistic networking）在训练域的化身。

## snowball 待读清单

1. **FedSpace**（So et al., arXiv:2202.01267）：直接基线，确定性时变连接下的 FL 调度——FedSN 的主要对话对象，须回读其问题建模。
2. **HeteroFL**（Diao et al., ICLR 2021）：宽度缩放 FL 源头；对比其通道幅度排序重构与 FedSN 朴素通道切分的代价差异。
3. **FedAsync**（Xie et al., arXiv:1903.03934）：异步聚合 + 加权函数族与收敛分析——PMAS 的地基。
4. **FedGSM**（Wu & Zhang, arXiv:2304.08537）与 **Razmi et al.**（IEEE WCL 2022 / EUSIPCO 2022）：LEO-FL staleness 缓解与 GS 访问调度线，related work 的另两个对手。
5. **Handley, HotNets'19**（megaconstellation 地面中继路由）：论文"无 ISL 证据"论断的出处，也是检验其前提时效性的入口。

## 实验扩展设计（挂 [labs/T7-p2p-labs.md](../../../labs/T7-p2p-labs.md)，E 级草案）

- **E1 对角块组装模型的容量天花板（单 GPU/纯本地，证伪"comparable to Ideal"）**
  - 假设 **H1**：置零非对角块使子结构间跨通道特征学习被结构性禁用；任务难度上升时 FedSN 与 Ideal 差距从 <1pp 显著扩大，且不能靠组装后短暂微调消除。
  - 方法：复刻 SCM（×0.25×4 切分 + 对角组装），在 GBSense(13 类) → EuroSAT → CIFAR-100(100 类) 难度梯度上跑 FedSN vs 同宽 Ideal（VGG-16 与 ResNet-18 各一组），另加"组装后微调 1 epoch"变体。
  - 判据与证伪点：差距随类数超线性增长 → "comparable to Ideal"须限定为简单任务域；若全难度段 <1pp 且微调无增益，容量质疑被证伪。
- **E2 余弦距离 staleness 代理的效度（重放训练轨迹，纯 CPU）**
  - 假设 **H2**：权重空间余弦距离与该组模型"并入后的真实效用"相关性弱（尤其 non-IID）；换函数空间距离（probe 集上预测 KL）会实质改变低/高陈旧分类与最终精度。
  - 方法：记录每个 (d_k, τ_k) 及对应组模型以不同权重并入前后的验证精度差（真实效用），算 d_k、函数距离、τ_k 三者与效用的秩相关（跨 seed/数据集）。
  - 判据与证伪点：d_k 秩相关 <0.3 而函数距离 >0.7 → PMAS 核心判据是 GBSense 上的巧合，升级路径明确；若 d_k 稳健 >0.6，启发式得到背书——两种结果都可写。
- **E3 γ_th/α/β 敏感性与双态退化（模拟扫参，零硬件）**
  - 假设 **H3**：阈值 γ_th 造成双态失效——过高则高陈旧模型污染异步最新模型（§2.3 自己实验过的负梯度），过低则缓存吞没一切、退化为慢速纯同步，收敛轮数大幅上升。
  - 方法：γ_th × α × β 网格扫描（GBSense non-IID 固定其余设置），测达到目标精度的 epoch 数与最终精度，画精度等高线，对照论文"empirically determined"的无指引状态。
  - 判据与证伪点：合理参数域内精度摆动 >10pp 或收敛轮数摆动 >2× → 可复现性缺口成立；若存在宽平台（参数 ±50% 扰动精度变化 <1pp），设计鲁棒性得到实证。
