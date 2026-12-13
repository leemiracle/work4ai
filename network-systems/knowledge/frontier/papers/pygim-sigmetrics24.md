# PyGim：真实 PIM 架构上的 GNN 库（SIGMETRICS'24）

## 元信息

- **论文**：PyGim: An Efficient Graph Neural Network Library for Real Processing-In-Memory Architectures（注意：标题中的 "Real" 指**真实 PIM 硬件**，不是 real-time——任务派发时的标题转写有此歧义，以 PDF 原题为准）
- **作者**：Christina Giannoula（Toronto/ETH Zürich/Vector/CentML）、Peiming Yang、Ivan Fernandez（BSC/UPC/ETH）、Jiacheng Yang、Sankeerth Durvasula、Yu Xin Li、Mohammad Sadrosadati（ETH）、Juan Gomez-Luna（NVIDIA）、Onur Mutlu（ETH）、Gennady Pekhimenko（Toronto/Vector/CentML）——CMU-SAFARI 系（开源库挂在 CMU-SAFARI 名下）与 UPMEM 官方合作团队
- **venue**：ACM SIGMETRICS/POMACS（本库语料编目 sigmetrics/2024）；arXiv:2402.16731v7（2025-04-06），致谢中写的是 "reviewers of SIGMETRICS 2025"，具体卷期号〔V〕未在 PDF 中读到
- **本地 PDF**：`data/venues/pdf/sigmetrics/2024/0280-pygim-an-efficient-graph-neural-network-library-for-real-pro.pdf`（35 页）
- **读法**：pypdf 全文通读（正文 + 附录 A.1–A.7 全读，含 Table 1–9 精确数值），抽取质量良好，无降级
- **开源**：github.com/CMU-SAFARI/PyGim

## 一句话与向外行解释

**一句话**：第一个面向**真实商用 near-bank PIM 系统**（UPMEM，16 根 PIM DIMM、1992 个 PIM core）的易用 GNN 库——memory-bound 的 aggregation（SpMM）交给 PIM core、compute-bound 的 combination（GEMM）留在 Host CPU 的协同执行（CoA），配三级并行融合（PaF）与一个约 33 秒的"微基准 + 解析模型"自动 tuner；GNN 推理（int32）比 Host 上的 SOTA PyTorch 快 3.04×、比先前 PIM 方案快 4.38×，能耗分别省 1.55× / 2.86×。

**外行版**：GNN 是在"关系图"上做预测的模型（推荐系统、药物发现都在用），最耗时的环节是"每个节点收集邻居的信息再汇总"。这一步 90% 的时间在搬数据而不是计算——论文实测 RTX 3090 上 aggregation 占 3 层 GNN 推理时间的 ~91%，卡在内存带宽上。有一种新硬件把几千个小处理器直接塞进内存条（UPMEM PIM，每 64MB DRAM bank 配一个核），数据不用搬家、就地算，聚合带宽 1.39TB/s，是那台服务器 CPU 的 60 倍。但两个代价：这些核又慢（350MHz）又没有浮点单元，而且编程极难——要手工把图切成几千份塞进几千个 bank。PyGim 就是"自动挡"：程序员看到的是 PyTorch 风格的 Python 接口，底层自动决定怎么切块、怎么在核间和线程间分负载，装好机器先跑 30 秒微基准，之后每个新图用解析公式直接预测最优切法。同样的 GNN 推理，比 CPU 快 3 倍、省电 1.5 倍——而且论文诚实附上了"跟 GPU 比仍慢一个数量级"的完整数据。

## 系统架构（做了什么优化、为实时性牺牲/获得了什么）

### 三个挑战（论文 §1）

1. GNN 层内 sparse/dense kernel 交替出现，全放 PIM 则 combination 慢（PIM 核弱），分放两侧则要压住层间传递开销；
2. 真实图特征多样（度分布差异大），稀疏 kernel 没有 one-size-fits-all 的并行策略；
3. 真实 PIM 系统编程难：软件栈早期、要把数据细粒度分布到数千 DRAM bank、只有低级 C API。

### CoA（Cooperative Acceleration）：异构 kernel 各归其位

每层 GNN 的 SpMM（aggregation）跑在 PIM core 上吃带宽，GEMM 等 compute-heavy 算子（combination）跑在 Host（PyTorch 现成 kernel），CPU/GPU Host 都支持（GPU-PIM 面向未来 HBM-PIM 类产品）。**代价**：两套系统完全串行——PIM 跑 aggregation 时 Host 空转，反之亦然，作者自认未做重叠、留作 future work。aggregation 在 PIM 侧分四步：Host-PIM 传输 → kernel 执行 → PIM-Host 回传 → Host 上 merge 部分结果（OpenMP，第一 tile 行做 2D copy、其余做 2D 加法归约）。邻接矩阵预加载一次、跨层复用。

### PaF（Parallelism Fusion）：三级并行各管一件事

- **第一级（across PIM clusters）——压传输**：把 PIM core 分组成 cluster（同 device 内），混合两种切法：邻接矩阵竖切 s 份（sparse partitions，edge-level）+ 特征矩阵竖切 d 份（dense partitions，feature-level），特征矩阵因此变成 s×d 个 2D tile、每 cluster 认领一块。设 R 个 cluster、特征矩阵分 L 份，则每 cluster 的 Host-PIM 传入量为 (N/(R/L))×(K/L) 的 tile，PIM-Host 回传量为 N×(K/L) 的 partial 结果——s 和 d 的配比就是在"kernel 时间"与"传输+merge 时间"之间找平衡。变量尺寸分块试过、负载不均被弃用。
- **第二级（within cluster）——压 kernel 时间**：CSR 格式走 vertex-level 并行（按行分核），负载均衡可选"均衡顶点数"（RV）或"按行粒度均衡边数"（RE）；COO 格式可选 vertex-level（CE）或 edge-level（CP，允许把一行拆给相邻核，partial 结果由 Host merge）。
- **第三级（within core，≤24 线程）**：同第二级的均衡方案；COO edge-level 需要线程同步，给两案：**coarse-grained locking**（一把全局 mutex）或 **lock-free**（冲突行数与线程数同量级、很少——partial 结果暂存 scratchpad/WRAM，单线程合并后一次写回 DRAM bank）。
- **kernel 数据通路**：非零元素以 128/256B 大块流式读入 scratchpad 再逐元素处理（沿用 SparseP 的建议）；特征矩阵按行粒度 K/L 元素成块搬运；同一输出行的累加驻留 scratchpad 直至该行全部边处理完。

### Tuner：30 秒微基准 + 查表解析模型

装机时跑 4 类微基准（<30 秒，每台服务器一次）：Host↔PIM 双向带宽（16 档尺寸）、Host 带宽（9 档）、PIM core 的 FMA 吞吐（9 档 chunk）、Host ADD 吞吐（9 档 block）。对每个候选配置用 T_total = T_Host-PIM + T_Kernel + T_PIM-Host + T_Merge 估计，每项 = （该配置的字节数/操作数）÷（尺寸最接近的那档实测吞吐）。搜索空间：PIM device 数的因数 × 每 device 1/2/4 个 cluster × 约束 dense partitions ≤ hidden size × 两级负载均衡各 2 选 1，全枚举约 33 秒、读图时一次性完成。预测配置与穷举 oracle 的差距：CSR 平均 0.72%、COO 平均 1%。

### API 与集成

Host 端 C 实现分区/传输逻辑，kernel 用 UPMEM C 接口写（作者称可平移到接口相似的其他 PIM 系统）；暴露为 Python API（`pim_init_devices` / `load_graph_pim` / `pim_run_aggr` / `tune`），与 PyTorch 组合执行（Alg. 2：GCNConv 的 forward 里 aggregation 调 `pim_run_aggr`、linear 层交给 Host）；声称也可接 TensorFlow/Keras/MXNet/Caffe。支持 CSR 与 COO 两种压缩格式。

### 牺牲与获得的清单

- **获得**：聚合带宽 1.39TB/s（vs Host CPU 23.1GB/s）；aggregation 资源利用率 int32 下 12.32–14.09%（vs CPU MKL 0.63–0.74%、三代 GPU 0.62–3.03%）；能耗模型下 kernel 段功耗按 DIMM 恒功率计也净省。
- **牺牲/边界**：①UPMEM 无硬件浮点，fp32 全软件模拟——fp32 端到端推理**比 PyTorch 慢 41.6%**，主结果全部转 int32（借 CTranslate2 量化方案，3 层小模型上精度损失 <1%）；②int32 乘法本身也无完整 32×32 硬件乘法器，靠移位加法 ~32 cycles；③Host/PIM 串行不重叠，每层 4 步开销全在关键路径；④并行传输要求各 bank 等尺寸，edge-balance 方案要 zero-padding 补齐（PIM-Host 传输量比 vertex-balance 高 2.63× 的来源）；⑤库深度绑定 UPMEM 私有接口。

## 基准结果（只写读到的数字）

**系统**（Table 1/§4.1）：Host = 2× Intel Xeon 4215（2×8 核、32 线程；Table 1 标 2.5GHz、正文 §4.1 写 2.10GHz，两处不一致，照录）+ 128GB DDR4；PIM = 16 根 UPMEM DIMM、124.5GB、1992 个 350MHz PIM core（另有 56 个坏核不使用）、聚合带宽 1.39TB/s；int32 峰值 115.93 GOPS、fp32 峰值 24.85 GFLOPS、工艺 ≥20nm。

**数据集**（Table 9）：ogbn-proteins 132,534 顶点 / 79,122,504 边；Reddit 232,965 / 114,615,892；AmazonProducts 取 cluster 切分后最大子图 403,598 / 156,149,176（原始数据集单机放不下）。单核/单簇分析另用 SuiteSparse 矩阵 9 个（Table 8，raefsky4 到 mycielskian15）。

**动机数字**：RTX 3090 上 3 层 GNN 的 aggregation 占推理时间 ~91%；roofline 上 aggregation 深陷 bandwidth-bound 区（GPU DRAM 936.2GB/s）；aggregation 资源利用率 CPU 平均 0.44%、GPU 平均 1.19%。先前 PIM-GNN 方案直接移植会崩：GNNear（PACT'22）按顶点均分并复制特征矩阵到每个 bank，64MB bank + 256 hidden 下最多支撑 ~64K 顶点；G-NMP（JSA'22）按 hidden 维分布特征矩阵，K=128/256 远小于 2560 个核、大量核闲置；GraNDe（IEEE TC'23）的 2D 分布在真实 near-bank 系统上比 PyGim 慢 6.3×（最高 7.2×）。

**端到端 GNN 推理**（int32，3 层、hidden 256，GCN/GIN/SAGE，32 PIM device + tuner）：vs PyTorch（pytorch_sparse + Intel MKL，32 线程）**平均 3.04×、最高 3.44×**；vs SP1/SP2（SparseP 的 SpMV 方案改造）2.46×（最高 2.68×）；vs GraNDe 6.3×（最高 7.2×）；摘要口径"vs 先前 SOTA PIM 工作平均 4.38×（最高 7.20×）"。能耗：vs 先前 PIM 方案 2.86×（最高 3.68×）、vs PyTorch 1.55×（最高 1.75×）——能耗增益小于性能增益，作者归因于 PIM 芯片工艺（≥20nm vs CPU 14nm）。

**单算子 aggregation**：vs PyTorch 平均 3.09×（最高 4.00×）；vs SP1/SP2/GraNDe 平均 4.10×（最高 7.70×）；能耗 4.08× / 1.39×。

**数据类型敏感性**（附录 A.3）：int8/int16（UPMEM 硬件原生支持乘法）下 vs PyTorch 4.49×（最高 5.54×）/ 4.03×（最高 4.63×），vs 先前 PIM 方案 3.59×（最高 9.89×）/ 3.60×（最高 8.90×）；**fp32 端到端比 PyTorch 平均慢 41.6%**。

**资源利用率**（Table 2，hidden 256，口径 = edges×hidden_size / 时间 / 系统理论峰值）：PyGim int32 = 14.09%/13.86%/12.32%（OGBN/RDT/AMZ），fp32 = 8.21%/9.13%/8.84%；pytorch_sparse CUDA 在 GTX 1080Ti = 2.15%/0.62%/0.71%、RTX 2080Ti = 1.45%/0.68%/0.71%、RTX 3090 = 3.03%/1.56%/1.32%（int32）；CPU MKL = 0.74%/0.63%/0.67%。即 PyGim 对三代 GPU 的利用率优势分别为 12.9×/13.2×/8.8×、对 CPU 29.4×（摘要取平均 11.6×）。GPU 代际观察：2080Ti vs 1080Ti 算力/带宽升 1.30×/1.55×，int32 利用率反而 0.95% vs 1.13%；3090 vs 2080Ti 升 2.1×/1.68×，fp32 利用率 1.01% vs 0.94%——**三代 GPU 演进没有改善 memory-bound 负载的利用率**。

**对 GPU 的绝对差距**（附录 A.6，论文自述"供完整性、非竞赛用途"，因 PIM 上市仅 ~1.5 年、初代 ≥20nm 工艺）：aggregation int32 下 GPU+pytorch_sparse 比 UPMEM+PyGim 快 9.9×/10.5×/25.8×（1080Ti/2080Ti/3090），能耗好 5.0×/5.3×/11.6×；int8 下（Reddit、256 hidden）差距缩到 2.5×/4.0×/9.5×。端到端推理（Table 7）RTX 3090 比 UPMEM 快 37.2×（OGBN-GIN int32）到 238.2×（OGBN-GCN fp32）不等。

**消融/机制**：核内线程 16 线程即饱和（流水线占满）；RV（按顶点均衡）kernel 时间比 edge-balance 高 1.96×，但 edge-balance 的 PIM-Host 传输因 padding 高 2.63×——单用任何一种策略都不优，这是 PaF 多策略并存的动因；规则矩阵 Dubcova2 上 RV 反而好 1.11×。跨 cluster：每 device 2 簇（~28 核/簇）比 1 簇（~56 核）kernel 时间高 1.30×；最佳配置下 Host-PIM + PIM-Host 传输占总时间 ~14%、kernel 占 ~67%；ogbn-proteins 最优是 CP + 1 个 sparse partition，Reddit 是 CP + 2 个（比 1 个好 1.11×）——最优策略随图特征漂移，tuner 因此必要。设备从 8→16→32 翻倍，kernel/总时间平均改善 1.47×/1.38×。训练（2 层 GCN、10 epochs、int32）：PyTorch 203.982/339.023/440.899s vs PyGim 164.709/242.789/400.998s，平均 1.25×，1000 epochs 后精度完全相同（70.34%/84.25%/26.04%——AmazonProducts 26.04% 这个数本身就低，见批判节）。

**论文给硬件/系统设计者的 5 条建议**：R1 PIM 核弱→算法要省算力+高均衡；R2 用量化绕开精度支持缺失；R3 DRAM 各级层次（DIMM/rank/bank）应各自配不同加速单元，软硬件按层协同设计（PaF 即范例）；R4 需要传输-计算重叠机制与更省的 padding 方案；R5 稀疏负载性能强依赖输入特征→需要输入敏感的自动调优工具。另预告 UPMEM 二代：28 DIMM、3584 核（~1.8×）、600MHz（~1.7×）、Ice Lake Host；引 [80] 称 HBM-PIM/AiM 峰值 1.2/1 TFLOPS，比本代 UPMEM fp32 峰值高 48.3×/40.2×。

## 批判性评估（Reviewer#2 视角）

1. **headline 加速比的基线选择**：3.04× 的主结论是"16 根 PIM 内存条 + 整台服务器"对"同一台服务器的 16 核 Xeon 4215 入门 CPU 跑 pytorch_sparse"。Xeon 4215 是 2019 年的 8 核 SKU，而论文自己的附录显示随便一块 1080Ti 就能把整套 PIM 系统反超 9.9×（aggregation int32）。"资源利用率 11.6×"是把两边各自除以自己的理论峰值——PIM 利用率高，一半功劳来自它的峰值定得低（115.93 GOPS 的 int32 峰值本来就好达成）。作者在附录里坦白了这一点（"not for competition purposes"），但正文结论"more cost-effective solution than PyTorch on Host"没有给出任何成本数据（16 根 PIM DIMM 的价格 vs 一块 GPU），cost-effective 判断〔V〕证据不足。
2. **int32-only 的现实边界**：主结果全部建立在 int32 上，精度论证只有"3 层小模型 × 3 数据集、<1% 精度损失"（且 AmazonProducts 的精度是 26.04%、训练 1000 epochs 精度纹丝不动——该子图上模型基本没在学习，这个数据点对"量化无害"几乎不构成证据）。真实 GNN 工作负载更深、有 GAT 式注意力 softmax（对量化敏感）、常需混合精度训练；fp32 下整套方案直接输给 PyTorch 41.6%，等于承认方案价值完全绑定在"未来 PIM 硬件补上浮点"这一假设上。
3. **串行 CoA 的空转与绝对延迟缺失**：Host 与 PIM 完全不重叠（作者自认），每层 4 步传递+merge 全在关键路径；最佳配置下传输+merge+Other 已占 ~19% 时间。更关键的是全文没有给出端到端推理的**绝对毫秒数**（图全是归一化 stacked bar / speedup），无法判断这套系统离"在线服务"延迟要求多远——对要把 GNN 塞进网络数据面/控制面的读者，这是最大的信息缺口。
4. **tuner 的外推性与生态位**：解析模型是"最近尺寸查表 + 四项线性相加"，忽略 partition（"Other"）时间、DPU launch 开销、以及传输-计算重叠的可能性；搜索空间硬编码（1/2/4 簇、整除约束、两级各 2 选项），换一个 near-bank 系统（HBM-PIM 的 bank 数、WRAM 容量、线程数都不同）模型和空间都要重写——而 §2.2 明确声称方案"一般适用于 HBM-PIM/AiM"，这个通用性主张只有 UPMEM 一个实例的证据。生态位上：库的 kernel 层直接用 UPMEM 私有 C 接口，UPMEM 二代多年未规模出货，单一厂商绑定使"长期维护/复现"风险高于一般开源库；对比基线 SP1/SP2、GraNDe 分别是 SpMV 库与模拟器工作，被移植到真实硬件上当基线本身就有利 PyGim（作者也承认 GraNDe 是为 near-rank 设计的）。

## 与知识库关联

- **[tao-microarch-sim-sigmetrics24.md](tao-microarch-sim-sigmetrics24.md)**（同 corpus、同"工具链加速研究"家族）：TAO 加速"架构模拟"环节、PyGim 加速"库执行"环节，共同母题是**配置/输入敏感 → 自动选择**——TAO 用微架构无关嵌入+迁移学习，PyGim 用 30 秒微基准+解析模型查表；两篇对照可提炼"轻量代价模型何时够用"的判断框架。
- **[melting-point-mobicom24.md](melting-point-mobicom24.md)**（测量基准家族）：MELT 用拆电池接功率计的手机农场诚实报告端侧 LLM 的绝对瓶颈，PyGim 用 RAPL + 厂商 DIMM 功率模型诚实报告第一代 PIM 对 GPU 的绝对差距（10–26×）——同一姿态："第一代硬件上的系统论文，绝对值自曝、相对值才是贡献"。
- **[eexapp-infocom26.md](eexapp-infocom26.md)**（GNN 进 RAN——PyGim 的潜在用户画像）：EExApp 把 2×2 GAT + Transformer 塞进 Near-RT RIC 做 RU 节能，其 GNN 推理正是 PyGim 目标场景（内存受限平台上的 GNN inference）。但 EExApp 的图只有 2×2、决策周期 10ms 级，而 PyGim 的优势要在数十万顶点的大图 SpMM 上才兑现——"RAN 侧是否存在足够大的图使 PIM 划算"是个开放问题（见实验草案 E-B）。
- **TOPICS T8（硬件-网络交叉）**：PyGim 是 T8"数据搬运瓶颈→让计算靠近数据"主线的又一实证：GNN aggregation 是网络数据面之外的 memory-bound 负载新证据（三代 GPU 利用率原地踏步 0.94–1.13%），与 T8 的 DMA/零拷贝、延迟数量级坐标系同构——本篇可作 T8 主题页"内存侧计算"分支的语料。

## snowball 待读清单

1. **SparseP**（Giannoula et al., POMACS/SIGMETRICS 2022）[39]——同团队 SpMV-on-UPMEM 前作，PyGim 的 SP1/SP2 基线与 128/256B 搬运建议出处；读它可分清"PyGim 的增量"与"SparseP 的存量"。
2. **Gómez-Luna et al., IEEE Access 2022**（Benchmarking a Real PIM System）[48]——UPMEM 微基准方法论底座（PyGim tuner 的四类微基准直接沿用其口径），真实 PIM 硬件特征的第一手数据。
3. **GraNDe**（Yun et al., IEEE Trans. Comput. 2023）[141]——先前 SOTA PIM-GNN 工作（near-rank、模拟器评估），被 PyGim 压 6.3×；读它可核实"near-rank 策略在 near-bank 上失效"的归因是否公平。
4. **Hyun et al., HPCA 2024**（Pathfinding Future PIM Architectures by Demystifying a Commercial PIM Technology）[55]——UPMEM 硬件局限的深挖（PyGim 多处引用其可扩展性论据），评估生态位风险的关键参考。
5. **PIM-DL**（Li et al., ASPLOS 2024）[80]——HBM-PIM/AiM 1.2/1 TFLOPS 数字出处与 DRAM-PIM 深度学习扩展路线；若未来 PIM 补上浮点，PyGim 类方案价值重估的依据。

## 实验扩展设计（挂 [labs/T8-hardware-labs.md](../../../labs/T8-hardware-labs.md)，E 级草案）

**E-A · 本机复现"SpMM 利用率坐标系"（无 PIM 硬件，行为观察级）**
- **假设 H1**：在本机 CPU（torch/scipy + MKL）与 GPU（若有，cuSPARSE）上，GNN aggregation 的资源利用率按论文口径（edges×hidden_size ÷ 时间 ÷ 峰值）计算落在 <5% 区间，且与后端算力标称值弱相关——即论文"GPU 三代利用率不变"的形态可在单机双后端复现。
- **方法**：取 ogbn-proteins/Reddit 规模的公开图（OGB 可下），固定 hidden 256，分别测 SpMM 与 dense GEMM 的时间，用论文同口径算利用率并画 roofline（算术强度 = FLOPs/bytes）；后端扫 torch-dense-scatter、scipy CSR、torch_sparse（可得时）。
- **判据**：SpMM 算术强度 <10 FLOPs/Byte 且利用率比 GEMM 低至少一个数量级 → 与论文动机节同构。
- **证伪点**：若任一后端 SpMM 利用率 >15%，则"通用处理器拿 SpMM 没办法"的动机叙事在该设置下不成立，需检查该后端是否做了采样/融合等算法级规避（那本身就是一个知识点）。
- **约束**：遵守本库规则——WSL2/虚拟化下绝对值不外推，只看数量级与相对差异。

**E-B · PyGim tuner 查表解析模型的离线检验（纯软件，零硬件依赖）**
- **假设 H2**：PyGim 的"最近尺寸查表 + 四项线性相加"代价模型，其 top-1 配置预测质量主要败于 merge 项与传输-计算不重叠两项；在只复现模型本身（不跑 UPMEM）的条件下，用其开源库中的微基准数据与三个数据集（Table 9）离线运行 Alg.1，能复现论文正文报告的最优配置形态（ogbn-proteins→CP+1 sparse partition；Reddit→CP+2）。
- **方法**：clone CMU-SAFARI/PyGim，抽出 tuner 的模型常数与搜索空间；对三图 × hidden {64,128,256,512} 枚举预测，与论文 Fig.12/16 报告的 oracle 差距（0.72%/1%）对照；再人为去掉 T_Merge 项重算，观察 top-1 翻转率。
- **判据**：预测配置与论文正文陈述的最优配置一致；去掉 merge 项后 top-1 命中率显著下降（说明 merge 项是模型必要的）。
- **证伪点**：若离线模型选出的配置与论文 oracle 排序不一致率 >1/3，或去掉 merge 项预测基本不变，则"简单解析模型足够"的结论不可迁移，PyGim tuner 的有效性更可能依赖 UPMEM 特定的传输行为——这本身要写进知识库的〔V〕标注。
