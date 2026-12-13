# Herald：embedding 调度加速推荐模型训练（NSDI'24）

## 元信息

- **论文**：Accelerating Neural Recommendation Training with Embedding Scheduling（注意口径：本笔记文件名沿用了 "embedding-sharding"，但论文标题与全文术语均为 **scheduling**——系统名 **Herald**，全文没有 sharding 概念，引用时以论文原文为准）
- **作者**：Chaoliang Zeng*、Xudong Liao*（\*共同一作）、Xiaodian Cheng、Han Tian、Xinchen Wan、Hao Wang、Kai Chen（iSING Lab，HKUST）
- **venue**：USENIX NSDI 2024（pp.1141–1156，shepherd：Mohammad Alizadeh）；前身是 APNet'22 workshop 论文 [49]
- **本地 PDF**：`data/venues/pdf/nsdi/2024/0342-accelerating-neural-recommendation-training-with-embedding-s.pdf`
- **读法**：pypdf 全文抽取（17 页、82K 字符，抽取质量良好，图内数字只取与正文/图注可交叉印证者）通读：摘要、动机测量、§3 embedding scheduling 机会刻画与一致性证明、§4 Herald 设计、§5 实现、§6 评估、§7 讨论、附录 A（MDP 形式化）/B（P2P 同步）/C（brute-force 对照）均入笔记
- **代码**：https://github.com/HKUST-SING/herald（实现于 HET 之上，github.com/Hsword/Hetu；从 CUDA 10 升到 CUDA 11）

## 一句话与向外行解释

**一句话**：在完全不牺牲模型精度的前提下，把"哪个 worker 训练哪些 embedding"（where embeddings should be trained）与"哪些 embedding 需要同步"（which embeddings should be synchronized）变成调度器的主动决策——利用 in-cache embedding 访问的**可预测性**与**低频性**，把 BSP 训练中 48%–89% 的 embedding 传输直接消灭（不是加速传输，而是让传输根本不发生）。

**外行版**：一群工人（GPU worker）共用一个中央仓库（CPU parameter server）里的海量字典条目（embedding）。朴素做法是每人随机领任务，每次开工前后都得去仓库借还条目（pull/push），仓库门口的排队最多吃掉 63% 的工时。Herald 派了个调度员：领任务时先看每个工人手头已有哪些条目，把任务发给"最可能不用跑仓库"的那个人；同时发现绝大多数条目其实只有一个工人会碰——别人不会用，那根本不用还回仓库。省下的不是"跑得更快的路"，而是"根本不用跑的路"。

## 问题

1. **DLRM 双组件资源形态错配**：embedding 表（百万至十亿行、每条数 KB、总量数十 GB 到 TB 级）是内存动物，MLP 是计算动物；GPU HBM 装不下全表 → 业界通用 PS 架构：CPU PS 存全表，GPU worker 本地缓存热 embedding 加速 lookup，MLP 数据并行。
2. **embedding 通信是大头且随规模恶化**：四个真实 workload 上 embedding 通信最多占端到端训练时间 **63%**（Fig.4）；且大头不是 cache miss 而是 **cache update（占传输的 71%–95%）**——被别的 worker 更新过的缓存条目每轮都要重新拉。per-worker batch 从 64 增到 256，单迭代 distinct embedding 数增 **2.7×–4.0×**（Fig.3），而 MLP 同步量不变——weak scaling 下该问题越扩越尖锐。
3. **已有方案以精度换速度**：FAE [3] 过采样热 embedding、HET [31] 有界 staleness 更新——都偏离 vanilla BSP，无理论精度保证；而生产环境（Meta）连 **0.1%** 的精度损失都不可容忍 [2]，精度是硬约束。
4. **实时调度的预算约束**：在线训练用流式数据、迭代数不可预知 → 调度必须逐迭代实时做；调度时间不能超过迭代训练时间，且预算随 workload/设置大幅波动（necessary iteration time 的变异系数跨 workload 达 **78%**、跨设置达 **67%**，Fig.7）——静态调度算法不通用。

## 设计（四件套）

1. **机会刻画 + 一致性证明（§3）**：两个关键特性——**Predictability**（cache 快照与下一批输入在计算前都可见，给定一个样本划分，命中/未命中可被精确预知）；**Infrequency**（定义 DoI = 低频 in-cache embedding 占比，实测四个数据集在最多 120 workers 下 DoI **>99%**（Fig.6：0.99996/0.99998/1.00000），即绝大多数缓存条目的流行度低于单个 worker 一个 epoch 的样本数 → 可固定在单一 worker 训练、其更新无需全局同步）。**模型一致性**：SGD 的 batch 梯度 = 样本梯度之和（Eq.1），batch 划分成任意 micro-batch 组合不改变梯度（Eq.2）→ 与 vanilla BSP 收敛到**完全相同的模型**。问题本身可形式化为 MDP（附录 A：状态 = embedding 版本/位置矩阵，动作 = 样本分配矩阵 P / push 矩阵 Q / pull 矩阵 R，reward = 负的"最大 worker 传输负载"），但动态规划遭维数灾难 → 降级为逐迭代求局部高质量解。
2. **自适应 LAIA（location-aware inputs allocation，§4.3）**：贪心算法——score(i,w) = |cache(w) ∩ embs(i)|，样本发给分数最高且未满容量（size(Inputs)/size(Workers)）的 worker；平局随机选，顺带把 embedding 均匀摊到各 worker。**自适应版**：各表 DoI 差异巨大（既有 >99% 的表也有 <1% 的表，Fig.10）→ 只对 DoI 最高的 top-k 张表打分（打分是三层循环、占调度开销最大头）；table profiler 并行持续测各表 DoI，k 由调度预算（= 预先 profile 的 necessary iteration time − 通信计划生成时间）反推。
3. **最优通信计划生成器（§4.4）**：定义 **embedding dependency**——worker 缓存中持有最新版本 ∧ 下一迭代会被**其他** worker 训练；Dep_w = embs(下一批输入 − 分给 w 的部分) ∩ cache(w)。两个关键性质：**最优性**（两次迭代之间这是最小必需同步集合，算法只有 3 行）；**滞后一代**——t 迭代的依赖由 t−1 迭代的通信计划覆盖，靠 data loader 的下一批样本 prefetch（现代框架标配）实现。Herald 只接管 push 侧，pull 沿用底层缓存系统的一致性协议（HET 的版本检查），缓存一致性语义与原系统完全相同。
4. **实现要点（§5）**：调度在每个 worker 上本地执行（免调度结果分发），cache snapshot 在调度器内本地维护、与 worker 同策略同步更新；作为 HET 插件改造 data loader（返回样本+待同步索引），调度结果经共享内存传递；线程池（默认 16）并行化打分/快照更新/计划生成，worker 分配函数因分配动作间有依赖难以并行——单线程版仅 0.6ms，另有无锁多线程版（均匀切分样本，可能牺牲划分一致性）。

## 评估（只写读到的数字）

- **设置**：W1 Wide&Deep/Criteo AD、W2 NeuralCF/MovieLens 25M、W3 DeepFM/Avazu、W4 Deep&Cross/Criteo Sponsored Search。仿真 8 workers+1 PS、LRU 缓存 PS 侧 10% embedding；testbed：8×RTX 3090（20 核 Xeon Gold 5218R、worker 64GB / PS 256GB RAM）、100Gbps Ethernet（ConnectX-5）、默认 TCP + RDMA 对照、batch 256、embedding size 512；基线 HET/FAE 均开 prefetch、vanilla BSP。
- **传输削减**：整体 **−48%~−89%**（pull −43%~−88%，push −51%~−90%）。分解（W1，Table 2）：LAIA 单独 overall −35%（pull −54%/push −17%）、通信计划单独 −7%（push −13%/pull 0%）、合体 −59%（push −63%）——push 侧两者强协同，缺一不可。
- **调度开销**：7.7 ms/batch（16 线程），其中 scoring 3.2ms（42%）；92% 的开销可被多线程加速，单线程 worker 分配只占 0.6ms（8%）。自适应 LAIA：打分 ≥4 张表（Criteo AD 共 26 表）时传输相对 static 版增幅 **≤1.11×**（预算 18.2ms，扫到 104 workers）。
- **端到端加速**（vs HET）：TCP **1.09×–2.11×**、RDMA **1.02×–1.61×**；W1 最高——与其通信占比最高（Fig.4）自洽。scaling factor 从 0.42–0.60 提到 **0.52–0.90**。缓存缩到 4%–10% 仍稳定 **1.97×–2.15×**（W1，传输由 update 主导的格局不随缓存大小变）。vs FAE 式静态缓存 **1.67×–51.59×**（注意 FAE 实现差异：仅 1% 缓存、全 worker 缓存同一批、sum pooling 替代 concat——可比性打折）。
- **大规模**：10×8-GPU server（80 workers、80 线程）、自适应调度（用 77%–100% 的表）：1.02×–1.60×。PS 从 1 台加到 4 台，W1 加速降到 **~1.4×**——增益的一部分确实来自 PS 星型拓扑瓶颈被放大。
- **附录 C**：batch=1 的极小设置下，brute-force 搜索与 Herald 的传输量之比（论文定义的 scheduling quality）= **0.45–0.57**——贪心距最优还有约 2× 空间；brute-force 在 >10 workers 时要跑数秒，Herald 恒 <0.7ms。
- **精度**：未报告任何精度实验数字——论文立场是 §3.3 已证明与 vanilla BSP 完全一致，无需再测。

## 批判性评估（Reviewer#2 视角）

- **一致性证明的隐含边界**：Eq.1–2 明确以 SGD 为前提（"a parameter optimizer followed by the SGD algorithm"）；对按元素优化器（Adam 等）梯度求和不变性仍成立，但 on-demand 同步的正确性完全依赖"通信计划覆盖下一迭代全部跨 worker 依赖"——无 prefetch 的流式数据直接失配（§7 自己承认此时只剩 LAIA）。更实质的洞：按附录 A 的 Q 矩阵规则，push 仅在该 embedding 再次被分配训练时触发〔W：我对规则矩阵的解读，论文未明说〕——训练收尾时 PS 上可能缺少部分 embedding 的最终版本，checkpoint/模型导出需要一次全量 flush，论文未讨论。
- **增益的拓扑条件性**：论文自己的 Fig.19 显示 PS 扩容到 4 台加速即缩水到 ~1.4×；RDMA 下（1.02–1.61×）通信变快后增益同样变小。生产配置（多 PS + RDMA + 更高带宽）下收益大概率落在区间低端——48%–89% 的传输削减只兑换出 1.09–2.11× 端到端，通信被优化到不再主导后收益自然封顶。
- **贪心质量与负载均衡**：brute-force 对照（quality 0.45–0.57）诚实暴露单批贪心距最优约 2×；LAIA 不以计算负载均衡为目标（只保证样本数容量均衡，评分平局随机打散），通信计划大小不均会造成 barrier 处 worker 空转（§7 承认，留作 future work）；实验未报告每 worker 迭代时间方差/straggler。
- **规模与负载代表性**：主 testbed 8 workers，大规模 80 GPU 但未探索更大 PS 拓扑；数据集是公开 CTR 基准（最多 26 张表，MovieLens 仅 2 表——脚注自认 DoI 多样性不适用），生产 TB 级表、不同偏态分布下 DoI 是否仍 >99% 未验证；8 节点上 51.59× 这类数字来自 FAE 实现受限的对照，宣传价值大于工程价值。

## 与知识库关联

- **训练/推理两半拼出推荐全栈**：[gpu-disagg-rec-nsdi25.md](gpu-disagg-rec-nsdi25.md)（Prism，NSDI'25）是推理侧——按算子资源亲和把 embedding lookup 留 CPU 池、dense 计算送 GPU 池，跨 RDMA 分离部署；Herald 是训练侧的同一资源形态判断（embedding 归 CPU PS + worker 缓存、MLP 归 GPU）。两文合读即"DLRM 为什么天然是 CPU/GPU 分离负载"从训练到在线服务的完整论证；对照亦明显——Prism 是 10k+ GPU 生产系统（20k+ 实例），Herald 是 8–80 GPU 实验室原型，工程成熟度差一个量级。
- **通信优化的两个正交层次**：[te-ccl-mcf-sigcomm24.md](te-ccl-mcf-sigcomm24.md)（TE-CCL）回答 "how to efficiently transmit messages"（给定消息集合求最优路由/调度，MILP/LP 结构化）；Herald 回答 "which messages should be transmitted"（§8 Related Work 原话）——在传输优化之下先做**负载结构化**，把消息消灭在发出之前。TE-CCL 优化不可省的 dense collective，Herald 证明 sparse PS 流量本身可省，两者可叠加。
- **同届 NSDI'24 的两种训练通信答案**：[megascale-nsdi24.md](megascale-nsdi24.md)（MegaScale）代表 dense LLM 负载的通用解法——通信量不可减，只能靠全栈重叠与算子优化把 MFU 推到 55.2%；Herald 是特定负载的结构化解法——利用稀疏访问的 DoI>99% 直接削减通信量。前者"把必要的通信藏进计算"，后者"证明多数通信本不必要"——负载结构决定通信优化天花板。
- **TOPICS T8 文字引用**（硬件-网络交叉）：DLRM 双组件资源错配正是 T8"存储层次/延迟数量级坐标系"的应用题——TB 级表进不了 GPU HBM → PS+worker 缓存的分层存储；TCP→RDMA 增益从 2.11× 缩到 1.61× 是"传输提速后瓶颈转移"的教科书案例；Meta 头部模型吃掉 AI 云推理 cycles（Prism 笔记锚点）与本文引用的 Meta 训练效率测量 [2] 共同构成"深度学习本质上是体系结构的胜利"的推荐系统注脚。
- **TOPICS T7 文字引用**（P2P 与新型协议）：附录 B 的 P2P 同步提议——worker 间直接传递 embedding 依赖、两步（push+pull）并一步、顺带消灭 PS 星型瓶颈——正是 T7"去掉中心服务器后如何协作"谱系在参数同步域的重演；on-demand synchronization 本质是把全量广播式同步改成按需定向传输，与 T7 中 CDN/overlay"部署换性能"的按需分发思想同构。

## snowball 待读清单

1. **HET**（Miao 等，VLDB'21 [31]）——Herald 的实现基座与主要基线：cache-enabled PS 框架、有界 staleness 的版本检查协议（Herald 的 pull 侧直接复用它的缓存一致性），不读 HET 无法评估 Herald 的真实增量。
2. **FAE**（Adnan 等，VLDB'21 [3]）——"过采样热 embedding + 静态全同缓存 + all-reduce"的精度妥协路线原典，理解 Herald 所反对的另一极。
3. **Persia**（Lian 等，SIGKDD'22 [28]）——混合同步（MLP 同步 / embedding 异步）扩展到 100 万亿参数，异步路线在 worker 数增大时的精度退化 [34] 是 Herald 坚持 BSP 的论据来源。
4. **Understanding training efficiency of DLRM at scale**（Acun 等，HPCA'21 [2]）——Meta 生产 DLRM 训练效率的测量文献，本文"0.1% 精度不可容忍"与通信动机的出处；也是与 meta-100k-ncclx.md 笔记（Meta 通信栈）对读的桥。
5. **RecD / look forward not backwards**（Kwon & Rhu，ISCA'22 [25]）——worker 内部 embedding IO 与计算的调度（前向式缓存管理），与 Herald 的 worker 间调度正交，同属 [5][15] 一族缓存预取线。

## 实验扩展设计（挂 labs，E 级草案）

**E-ES1 传输削减带复现 + 输入亲和性消融**（labs/py 纯 stdlib 离散仿真，零网络零 GPU）
- 假设 H1：Herald 的传输削减来自样本-缓存亲和性调度而非缓存本身；把样本到达随机化（vanilla 划分）后，削减应塌缩到仅剩缓存命中收益。
- 方法：用 Kaggle 公开的 Criteo AD/Avazu 稀疏特征列构造访问序列，仿真 n workers + LRU 缓存（10%）+ LAIA 贪心 + 依赖交集通信计划，输出 pull/push/total 三组传输量；对照 vanilla 随机划分与全量同步。
- 判据：随机划分下传输削减显著小于 48%（下界）；LAIA+计划落在论文 48%–89% 带内。证伪点：若随机划分也能复现大部分削减，说明收益主要来自 10% 缓存的命中而非调度，论文核心主张不成立。

**E-ES2 自适应 k 的质量-预算曲线与 DoI 漂移**（同仿真轨）
- 假设 H2：传输量相对 static 版的增幅随打分表数 k 单调不增且边际递减（论文只报了 ≥4 表 ≤1.11× 一个点）；若各表 DoI 排名随训练进程漂移，profiler 周期更新滞后会额外劣化。
- 方法：26 表 Criteo AD 轨迹上扫 k=1..26，同时输出按 epoch 分桶的各表 DoI 时间序列与排名 Kendall τ；参数化 profiler 更新周期。
- 判据：k=4 处增幅 ≈1.11× 可复现、k≥8 后趋平。证伪点：若 DoI 排名在 epoch 间剧烈漂移（τ 低）导致 k=4 时增幅远超 1.11×，说明"选择性打分"只对稳态分布成立，流式/非平稳负载下自适应机制失效。

**E-ES3 PS 瓶颈归因与 P2P 同步收益**（挂 labs/T2，WSL2 netem 缩比带宽）
- 假设 H3：Herald 端到端增益中有一部分纯粹来自"减少对单一 PS 的访问密度"——PS 扩容即稀释（论文 Fig.19 的 ~1.4× 现象）；把同步改为一跳 P2P（附录 B 的设想）可在多 PS 配置下找回部分增益。
- 方法：2–4 个 docker 进程作 worker、1–4 个作 PS，netem 把链路限到缩比带宽模拟 100Gbps 拓扑，合成 Zipf 偏态 embedding 访问；对照 star（全经 PS）vs P2P 直传两版同步路径。
- 判据：增益随 PS 数增加单调下降的斜率，与 P2P 版增益曲线的分离点。证伪点：若 P2P 一跳同步在依赖稀疏（DoI>99%）场景下反而劣于经 PS（连接建立/查找开销压过省下的一跳），则附录 B 的扩展方向不成立，瓶颈归因应重新指向别处。
