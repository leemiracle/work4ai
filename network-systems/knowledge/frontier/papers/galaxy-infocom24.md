# Galaxy：资源受限边缘设备上的协作 Transformer 推理（INFOCOM'24）— 精读笔记

## 元信息

- **论文**：Galaxy: A Resource-efficient Collaborative Edge AI System for In-situ Transformer Inference
- **作者**：Shengyuan Ye、Jiangsu Du、Liekang Zeng、Wenzhong Ou、Xiaowen Chu、Yutong Lu、Xu Chen（中山大学 + HKUST(GZ)；Ye/Zeng/Chen 即 CoEdge→Galaxy→Jupiter 一脉的边缘协作团队）
- **venue**：IEEE INFOCOM 2024（**本库选取 infocom/2024 rank 101**）｜**arXiv**：2405.17245v1（2024-05-27，cs.DC）
- **本地 PDF**：`data/venues/pdf/infocom/2024/0101-galaxy-a-resource-efficient-collaborative-edge-ai-system-for.pdf`（pypdf 抽取 10 页/约 56K 字符，公式/表格/算法伪码完整，Fig.8–11 仅曲线无逐点刻度——图中数值以正文引述为准）
- **读法**：本地 PDF 全文通读（Abstract→§VI Conclusion），全部数字经源文本逐项核对；实现约 1500 LoC Python/C/C++ atop PyTorch（自称可移植 MNN/TF-Lite）
- **精读范围**：Abstract/Intro/§II 动机/§III 设计（HMP + 规划 + tile 重叠 + Algorithm 1）/§IV 实现（8 个小节）/§V 相关工作 全文通读；本笔记数字均出自源文本

## 一句话与向外行解释

- **一句话**：把局域网内互信闲置设备（平板/音箱/电视）组成协作计算团跑单发 Transformer 推理：层内 hybrid model parallelism（TP 管注意力头与 MLP 矩阵、SP 管逐元素 connective 块）+ 异构与内存预算感知的离线规划 + tile 级通信-计算重叠，在带宽受限边缘达至多 2.5× 时延降低。
- **外行版**：家里那台旧设备跑不动大模型？让同一 WiFi 下闲着的其它可信设备凑份子：模型一层内部按"注意力头/矩阵列/序列段"切给各设备同时算——纯 TP 切不了 LayerNorm 这类逐元素算子（每台都白算一遍），纯 SP 又要求每台存整份模型（内存爆），Galaxy 把两者杂交：既分权重又分序列。设备间同步本要"等数据到齐才能开算"，Galaxy 把矩阵切成小块，一边传一边算，通信时间基本藏进计算里。

## 问题

1. **云卸载三宗罪**：WAN 不可靠伤 QoS；海量边缘请求压骨干网与数据中心；传感数据（语音指令）外传伤隐私——引出 in-situ 推理动机。
2. **单设备资源墙（实测 Table I，seq=30）**：

   | 模型 | DistilBert | Bert-L | GPT2-L | OPT-L | OPT-XL |
   |---|---|---|---|---|---|
   | Nano-M 时延 | 0.37s | 2.43s | OOM | OOM | OOM |
   | A100 时延 | 5ms | 20ms | 29ms | 27ms | 38ms |
   | 内存占用 | 130MB | 680MB | 1.6GB | 2.6GB | 5.4GB |

   Bert-L 在 Jetson Nano-M 上 2.43s vs A100 20ms（**121×**）；GPT2-L 半精度 1.6GB 超单台 Nano-M 1.5GB 预算直接 OOM——算力与时延、内存与容量双重矛盾。
3. **单发请求（single-shot）判死两条老路**：DP 无 batch 可切，不适用；PP 层间依赖迫使逐 stage 串行等待，单请求下多设备白闲。
4. **MP 两条既有路线各有死穴**：TP（Megatron-LM）无法并行 MHA/MLP 之间的 connective 逐元素算子（冗余计算）；SP 每设备需整份模型权重（内存墙）。且 MP 每层插入的张量同步点在**带宽受限的边缘网**里成为瓶颈。

## 设计（四件套）

1. **HMP（hybrid model parallelism）**：一个 Transformer 层内 TP/SP 交替——TP 管 MHA（W_Q/W_K/W_V 沿 head 维切，头间天然独立免同步）与 MLP（第一 GEMM 列切/第二 GEMM 行切对齐，中间免同步）；SP 管 connective 块（Dropout/ResidualAdd/LayerNorm 沿序列维切，消除 TP 下的冗余计算）。同步点：TP 块尾 ReduceScatter、SP 块尾 AllGather，**每层 2×RS + 2×AG vs Megatron 2×AllReduce**——Ring-AllReduce 本身等价 RS+AG，总通信量不增，但换成小原语后便于 tile 重叠；相比 SP 参数分摊到各设备，破内存墙。
   - MHA 上的 TP：head 维切权重后 `[Q_i|K_i|V_i] = [W_Q^i|W_K^i|W_V^i]·A`，Self-Attention 各头本地独立算，输出投影沿行切对齐 head 划分——**块内零同步**。
   - MLP 上的 TP：`E_i = GELU(W_D^i·D)`、`F_i = W_E^i·E_i`，列切/行切配对使两个 GEMM 间无同步点（Megatron 经典手法）。
   - connective 块的 SP：`H_i = LN(ResidualAdd(Dropout(G_i)))`，逐元素算子沿序列独立；耗时由访存量主导（论文的判断依据），不可忽略。
   - 自述对纯 TP 的三点优势：消除 connective 冗余计算 / 不增通信量 / 大 AllReduce 拆成小 RS+AG 便于重叠；对纯 SP 的优势：参数分摊破内存墙。
2. **异构+内存预算感知规划（Algorithm 1，离线一次性）**：目标 min Σ max_d L(block_d)（straggler 决定块时延），约束 l·(M_att·a_d + M_mlp·b_d) < Budget_d（模型内存大头在 MHA/MLP 权重，l 为层数）。两步启发式：
   - ①BalancedPartition：按算力容量 V_d 比例切 MHA 与 MLP——V_d 定义为单块 MHA+MLP 执行时间之逆（校准数据在真实设备上 profiling 实测），保证各设备几乎同时完工；
   - ②MemoryAwareBalancing：递归把超内存设备（OOM Devices）的溢出负载按剩余设备容量比搬到有余量设备（Free Devices），先 MLP（列粒度细）后 MHA（head 粒度粗）；仍 OOM 则 Exit with Fail（无优雅降级）；
   - connective 块等分——理由是等分保证各设备同步通信量均匀，为 tile 重叠铺路。复杂度上界 O(D³)，4 台异构设备上 <1s（普通台式机）。
3. **Tile-based 通信-计算重叠**：利用"GEMM 可按序列行分 tile 独立算再拼接"的矩阵分块恒等式（`E_i = [H_0;H_1;H_2]·W_D^i = [H_0·W_D^i; H_1·W_D^i; H_2·W_D^i]`），解耦 AllGather→GEMM1 与 GEMM2→ReduceScatter 的严格依赖：
   - Ring-AllGather 重叠（3 设备例，D 步）：每步设备 i 对手上 tile 做 GEMM ∥ 把上一 tile 发给环上后继 ∥ 收前驱 tile；最后一步免通信；D 步 GEMM 拼接即完整 `E_i`；
   - Ring-ReduceScatter 镜像：`E_i` 沿行切 3 tile 分别乘 `W_E^i`，环上边传边 ReduceSum，终得本设备分片 `G_i`；
   - 净效果：**D−1 轮环通信全部藏进 D 轮 GEMM**，自称零额外开销、结果与非重叠版完全一致（矩阵分块是恒等变换）。
4. **三阶段工作流**：Preprocessing（Profiler 用校准集在真实设备录 run-time trace：各分区配置下的计算时延 + 模型信息）→ Parallelism Planning（Planner 生成 HMP 切分配置）→ Execution（协作推理 + tile 重叠运行时）。

## 评估要点（只录读到的数字）

- **设置**：Jetson Nano（四核 A53 + 128 核 Maxwell）**仅用 CPU** 模拟资源受限边缘；同构 A/B/C = 2/3/4×Nano-M（预算 1.5GB），异构 D=L+M、E=L+S、F=L+M+S（预算 1.5/1.2/0.7GB，频率 1.47GHz/825MHz/403MHz）；带宽用交换机流量控制调 125–1000Mbps；模型 66M（DistilBert）到 2.7B（OPT-XL）五档；QNLI(GLUE) 子集平均 seq=284。
- **基线**：Local（单机推理，衡量可扩展性）/ M-LM（Megatron-LM 式 TP：MHA 与 MLP 块后各一次 AllReduce）/ SP（序列分区：每个 MHA 块需两次 AllGather，且每设备持整份权重）——三者均无异构/内存预算感知。
- **同构环境（125Mbps，Table IV，端到端平均时延为指标）**：vs M-LM——DistilBert@A 1.37×、Bert-L@A 1.36×/@B 1.38×、GPT2-L@A 1.31×/@B **1.46×**、OPT-L@A/B/C 1.26/1.40/1.43×、OPT-XL@C 1.28×（@A/B 连 Galaxy 也 OOM，2 台 Nano-M 装不下 5.4GB 模型）；vs SP——DistilBert 1.08×、Bert-L 至多 **1.11×**，GPT2-L 起 SP 全线 OOM（每设备整份权重）。规律自述：模型越大通信:计算比越低、加速比随之下降；设备越多比值越高、通信优化收益越大。
- **带宽扫描（125–1000Mbps，Fig.8）**：各模型/环境下时延降低 1.04×–1.45×。
- **异构环境（125Mbps，Fig.9）**：时延降低 **1.3×–2.5×**（abstract 的 2.5× 出处）；M-LM/SP 不做异构与内存规划，频繁 OOM。
- **扩展性（env C，1000Mbps；为避 OOM 只加载单层反复推理）**：weak scaling（每设备固定 seq=96）4-way 达线性扩展 81%（GPT2-L）/ 86%（OPT-XL）；strong scaling（seq=384 固定）vs Local **3.05×**（GPT2-L）/ **3.24×**（OPT-XL）。
- **GPU 环境（2×Nano GPU 锁频 460MHz，env A，500Mbps，Table V）**：五模型 vs M-LM 依次 1.36/1.57/1.67/1.58/1.47×，vs SP 依次 1.12/1.24/1.35/1.26/1.19×；DistilBert 因矩阵 tiling 导致 GPU 欠利用，仍有 1.36×——说明 tile 重叠在算力较强的加速器上收益变薄（通信占比本就低）。

## 批判性评估（Reviewer#2 视角）

1. **headline 2.5× 的语境**：出自异构环境——那里基线根本没做异构/内存规划、动辄 OOM，"赢的是对手的缺席"；同构下 vs M-LM 仅 1.26–1.46×，vs SP 仅 1.08–1.11×。后作 Jupiter 实测 Llama2-7B@100Mbps 下 Galaxy 通信:计算比 5.19（vs Jupiter 0.08），坐实 TP/SP 系在低带宽下的天花板。
2. **encoder 式评估撑不起 voice assistant 叙事**：全部实验是单次前向（QNLI 分类，seq 284），GPT2-OPT 虽是 decoder 却按单发 encoder 用；无自回归 decode、无 KV cache、无真实语音负载。seq=1 的逐 token 生成下 tile 极小、重叠无从谈起——论文未触及（Jupiter 明说 decoding 被前作集体忽略）。
3. **静态离线规划的脆弱性**：容量画像 V_d 与带宽在部署时测一次即固化，无运行时自适应；后台负载抢核、WiFi 波动导致 profile 漂移时 straggler 效应如何放大未讨论（scaling 实验为避 OOM 只跑单层，也回避了全模型内存逼近预算时的行为）。head 维切分粒度粗（16/20/32 头分 3 台的整除与取整损失只字未提）。
4. **测试床与生态**：Nano 的 A53 是 2019 年级硬件且仅用 CPU；带宽靠交换机整形模拟而非真实 WiFi；无能耗测量（电池常是边缘第一约束）；OOM 即 Exit with Fail，无优雅降级（减设备/卸载回退）。对比基线止于 M-LM/SP，未与 CoEdge 类 CNN 边缘分区器做适配 Transformer 后的对照。

## 与知识库的关联

- **[jupiter-infocom25.md](jupiter-infocom25.md)（两代演进）**：同组续作。Galaxy'24 押注**层内** HMP（每层 4 次张量同步，靠 tile 重叠藏通信）→ Jupiter'25 用 Table II 实测通信:计算比（100Mbps 下 Galaxy 5.19 vs PP 路线 0.08）宣判层内并行在边缘低带宽的死穴，转向**层间** PP + intra-sequence 流水 + 投机解码，并补上 Galaxy 缺失的 decoding 阶段。谱系读法：两代论文合起来是一次"换并行轴"的完整架构转向（如 jupiter 笔记所言，P2P 谱系里"换拓扑换协议"式重设计的推理版）。
- **[halo-infocom26.md](halo-infocom26.md)（正交面）**：Galaxy 假设簇内链路可靠、用重叠**藏时延**；HALO 指出丢包网络下"通信-计算重叠类优化集体失效"，用语义重要性容忍**丢数据**。效率（带宽受限）与可靠性（有损链路）是边缘协同推理的两个正交约束面——Galaxy 只解了前者。
- **[d2moe-mobicom25.md](d2moe-mobicom25.md)（空间对照）**：D2MoE 在**单设备内**攻内存墙（套娃量化 + 双路由 + I/O-计算流水），Galaxy 在**跨设备间**攻（参数分摊 + 通信重叠）；D2MoE 的"搬专家 20ms vs 算 3.1ms"与 Galaxy 的 tile 重叠是同一条 I/O-计算重叠纪律，分别作用于存储层次与网络。
- **TOPICS T7/T8**：T7（P2P 与分布式）——可信空闲设备组无中心资源池，是局域网内 P2P 聚合语义的推理实例；T8（硬件-网络交叉/成本阶梯）——"通信:计算比决定架构选型"的实证样本：Galaxy 自述模型增大则比值降、加速比随之缩水，正是成本阶梯上带宽↔算力套利的边界显形；异构内存预算（0.7/1.2/1.5GB）规划是硬件约束驱动切分策略的小型范例。
- **相关工作定位（§V 自述）**：in-situ DNN 谱系里，Pipe-It/Asymo 做非对称 CPU 核调度、BlastNet/CoDL/µlayer 做单机 CPU+GPU 协同、Band 管多 DNN 异构处理器、CoEdge/DeepThings/DeCNN 把 CNN 摊到多边缘设备——Galaxy 的自定位是"首个面向 Transformer 的边缘协作 HMP"；通信优化侧只引 ZeRO++（量化通信）/Hermes（剪枝减量）/CoCoNet/ASE（重叠思想），未与它们实测对比。

## snowball 待读清单

1. **Megatron-LM**（Shoeybi et al.'19，本文 [24]）——TP 切法（列切/行切 + AllReduce）的直接源头，读它才能分辨 Galaxy 的增量在 connective 块与重叠。
2. **Reducing Activation Recomputation in Large Transformer Models**（Korthikanti et al.，本文 [25]）——SP 原语（RS/AG 与 TP 的配合）的出处，HMP 的另一半血统。
3. **CoEdge**（Zeng et al.，同组前作，本文 [10]）——CNN 时代的边缘协作分区，看团队如何从卷积谱系迁移到 Transformer；其运行时自适应分区与 Galaxy 的离线静态规划互为对照。
4. **EdgeShard**（PP 路线对照）——与 Jupiter 笔记并读，构成"层内 vs 层间"完整对偶；其单序列退化为串行的弱点正是 Galaxy/Jupiter 各自要打的靶。
5. **µlayer / CoDL**（本文 [15][38]）——单机 CPU+GPU 协同 DNN，检验"跨设备协同"相对"单机异构核协同"的真实增量；其算子级调度粒度比 Galaxy 的块级更细。

## 实验扩展设计（挂 labs，E 级草案）

- **E1｜通信:计算比 crossover 边界模型（挂 T8，纯本地解析+模拟，无需边缘硬件）**：
  - 假设 H1：由 HMP 每层 4 次同步的通信量（tile 重叠后残余 D−1 轮不可隐藏部分）与 GEMM/逐元素算子的 FLOPs/访存解析式，存在 (seq_len, 带宽, 参数规模) 三维边界，边界外 HMP 相对单机 Local 加速 <1（协同反而更慢）；论文"模型越大加速比越低、设备越多越高"只是该边界的一个切片。
  - 方法：建解析时延模型，用 Table IV 九个同构数据点（1.26–1.46×）与带宽扫描区间回拟合校准。
  - 判据与证伪点：预测的加速比符号/排序与论文 ≥8/9 数据点一致则 H1 立；若必须假设残余不可隐藏通信≈0 才能拟合（即 tile 重叠近乎完美），则边界消失、H1 证伪——这本身量化了 tile 重叠的真实有效性。
- **E2｜静态规划的漂移鲁棒性（挂 T7/T8，tiny smoke 本机可做）**：
  - 假设 H2：profile 时刻容量画像 V_d 与运行时实际容量偏差 30%（模拟后台抢核）时，Galaxy 式静态 plan 的端到端时延相对 oracle 重规划劣化 >15%，且劣化随环境异构度（D/E/F 型）放大。
  - 方法：本机多进程/多线程模拟 3–4 台虚拟设备（计算时延用 profiling 函数合成），注入容量漂移，static plan vs Algorithm 1 以真实容量重跑对照。
  - 判据与证伪点：劣化曲线超阈值则 H2 立；若 straggler max 算子对 30% 漂移不敏感（比例切分的负反馈吸收了扰动），则 H2 证伪——即"离线规划已够用"的正面证据。
- **E3｜自回归 decode 下 tile 重叠的退化（挂 T7/T8，tiny smoke 本机可做）**：
  - 假设 H3：逐 token 生成（每步 seq=1）时 tile 粒度塌缩，通信隐藏率从 prefill（seq≈284）的近全隐藏跌至 <20%，每层 4 次同步成纯开销，HMP 相对 Local 每层时延比 >1。
  - 方法：GPT2 单层 CPU 双进程模拟 2 设备，对比 seq=284 与 seq=1 两种输入下的 per-layer 时延（HMP vs Local vs M-LM）。
  - 判据与证伪点：decode 段 HMP/Local 时延比 >1 则 H3 立；若 head 切分在小 seq 下仍线性削减计算量使加速 >1，则 H3 证伪。注：Jupiter 已从侧面印证（通信:计算比在 decoding 进一步恶化），本实验把它变成可复现数字。
- **共同注记**：三个草案均为解析建模 + 本机 CPU tiny smoke 级（无远程算力依赖），符合运行边界约束；E1 纯解析零硬件，E2/E3 用合成 profiling 函数模拟设备，判据阈值（15%/20%）为预设工作假设〔V〕，跑通后按实测分布校定。
