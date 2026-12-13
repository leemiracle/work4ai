# d-HNSW：分离内存上的高性能向量检索引擎（SIGMETRICS'26）

## 元信息

- **论文**：d-HNSW: A High-performance Vector Search Engine on Disaggregated Memory
- **作者**：Fei Fang、Yi Liu、Chen Qian（UC Santa Cruz；Liu/Qian 亦是分离内存 KV 索引 Outback [PVLDB'24] 作者——同组脉络）
- **venue**：PACMNET（SIGMETRICS 2026；本库语料 sigmetrics/2026）；arXiv:2603.13591v1 [cs.DB] 2026-03-13；匿名仓库 anonymous.4open.science/r/dhnsw-E122
- **本地 PDF**：`data/venues/pdf/sigmetrics/2026/5436-d-hnsw-a-high-performance-vector-search-engine-on-disaggrega.pdf`（28 页；pypdf 全文抽取 99K 字符通读，含 §4 设计、§5 评估与附录四段伪代码；图 11–18 为矢量图，数字以正文文字为准）
- **实现**：18.4K 行 C++，基于 Faiss；CloudLab 上 4 台 Dell R650（2×36 核 Xeon Platinum、256GB RAM、ConnectX-6 100Gb NIC），3 台 compute pool + 1 台 memory instance，最多 30 workers、300 个 sub-HNSW 分区

## 一句话与向外行解释

把 RAG 时代的"语义检索底座"（向量数据库）搬进算存分离的数据中心：向量索引全部躺在远端内存池里，计算节点用单边 RDMA 直接读取、不惊动内存节点的 CPU——为此把 HNSW 图索引切成均衡小分区（meta-HNSW 路由 + sub-HNSW 逐块拉取），用预留间隙的序列化布局保住"一次 RDMA_READ 拉走整个分区"，批内去重取数，再用三段流水线把网络搬运藏在计算后面。向外行类比：原本查字典要一页页翻（指针追逐，每次翻页都是一趟跨国快递），现在先查目录锁定几册（meta-HNSW），整册打包一次寄回（大块读取），同宿舍想看同一册的人拼单（批内去重），收快递的时候上一册已经在读了（流水线）。

## 问题（动机四连，皆有实测背书）

1. **图索引的 pointer-chasing 天敌于网络**：HNSW 贪心搜索每步依赖上一步结果决定下一跳，作者实测 SIFT1M 上每查询的追逐操作达数百到数千次、重尾逼近 ~3,000 ops/query（Fig.2，e_search=16/48 两条 CDF）——在分离架构里每次追逐≈一次网络 RTT，不可接受。
2. **动态插入打碎紧凑布局**：远端内存按密排序列化存储，插入只能全局 append，同分区数据散落非连续区域，查询要多次 RDMA_READ。微基准（插入 10K 向量后测延迟）：doorbell 批量能挽回 ~2×，但 d-HNSW 布局仍稳定快 1.8–2.1×（SIFT1M/GIST1M，batch 1k–5k，Fig.3）。
3. **批内重复取数**：同批多查询命中相同分区，无协调则反复拉取同一 sub-HNSW（Fig.4 显示相当比例分区被批内访问 ≥2 次），挤爆计算侧有限 DRAM 缓存。
4. **串行执行浪费资源**：取数时 CPU 闲着、计算时网络闲着——分离系统里网络传输时间显著，串行交替的空转代价被放大。

背后机会叙事：向量负载的算力需求（查询波动）与内存需求（索引规模）独立变化，单体服务器两头浪费；分离架构天然匹配——但此前无人把 RDMA 分离内存用到向量库上（KV/树索引有 ROLEX/Sherman/SMART 等先例，图索引空白）。

## 设计（四件套 + 两个机制件）

1. **均衡分区 + 代表索引（§4.1）**：离线用近似 K-Means++（采样初始化）+ 全局优先队列做容量约束聚类，每分区向量数≈N/P（可预测的传输量与计算量）；在 P 个质心上建三层 meta-HNSW 缓存在每个计算节点（TEXT10M 仅 227.8KB，可全量缓存），查询时本地搜 meta-HNSW 选出 top-R 候选 sub-HNSW，网络访问从"整图追逐"坍缩为"R 次整块读取"。
2. **RDMA 友好布局（§4.2）**：远端内存首块放全局 offset 元数据，余下按"组"切分，每组恰好装两个 sub-HNSW（一个正放一个倒放）；两级预留空间——sub-HNSW 内部各数组（levels/offsets/neighbors/向量）之间留 internal gap 供原地扩张，组内两簇之间共享一个 overflow gap 兜底大额增长。效果：插入再多次，整分区（含溢出区）仍一次 RDMA_READ 连续读回。插入走 UpdateCommit 差分提交（元数据覆写 + 数据追加），doorbell batching 打包 RDMA 写——每批 WQE 只需一次 MMIO（对比逐 WQE 的 MMIO 默认路径，省 CPU/PCIe 开销，承 Kalia 设计准则）。
3. **查询感知批量装载（§4.3）**：对 B 个查询的 R×B 次分区访问做在线分析，每个 sub-HNSW 每批只拉一次；高查询负载分区优先装载（其更长计算时间正好用来掩护后续传输）；LRU 缓存最近 c 个 sub-HNSW 跨批复用；到达稀疏时按最大等待阈值截断 doorbell 批次保 SLO。
4. **三段流水线（§4.4，附录 Algorithm 1/2）**：Fetch Worker（RDMA 取）→ Deserialize Worker（DirectMemoryIOReader 就地反序列化）→ Search Worker（sub-HNSW 搜索）三条常驻线程经线程安全队列衔接；批延迟模型 T = T_meta + T_pipeline，T_pipeline ≈ max{T_net, T_deser, T_comp}（P_fetch 大时 fill/drain 可忽略）。
5. **在线重建（§4.5）**：overflow 打满触发 rebuild——master 计算节点在影子缓冲区重建新 epoch，旧 epoch 继续服务查询，期间新插入进 LSH bucket 辅助结构（与旧索引一起被搜到，保可见性）；原子切换 epoch 后各计算节点刷新路由元数据、失效过期缓存，最后释放旧索引。
6. **解析性能模型（§4.6）**：索引时间 T_build = O(N·P·d + (N/P)·log(N/P)·e_build·d)（聚类与子图构建主导）；serving 模型把批延迟拆成 meta 搜索与三段流水线之和——SIGMETRICS 口味的模型化自觉。

## 评估（只录正文读到的数字）

- **总览（Fig.11，五数据集 × @1/@10）**：d-HNSW 查询延迟 140–7,800μs（亚毫秒到低毫秒），"比分离内存基线低 2–3 个数量级"。对 d-Pyramid 加速 150–730×：SIFT1M@1 为 142.00μs vs 97.65ms（656×），GIST1M@1 为 1172μs vs 862.87ms，DEEP10M@10 为 1824.21μs vs 342.90ms（188×）。对 d-HNSW RPC 加速 40–2,100×：SIFT1M@1 为 142.00μs vs 265.76ms（1871×），DEEP10M@10 从 134.08ms 降到 1824.21μs（74×）。
- **recall 不掉反升**：SIFT1M@1 94.24% vs d-Pyramid 84.87%（同分区数、同 e_search）；GIST1M@1 79.63% vs 73.30%（RPC 78.92%）；DEEP10M@10 93.93% vs Pyramid 80.30%（RPC 92.76%）。
- **对 distributed-faiss（gRPC）**：SIFT1M@1 上后者 91% recall 需 2.32ms、99.3% 需 >14ms；TEXT10M@10 上 >200ms 才到 88% recall，d-HNSW 7–8ms 达相似 recall（>一个数量级）。
- **吞吐扩展（Fig.12）**：SIFT1M 30 workers 达 202K qps（为 5 workers 的 2.58×，25 workers 前近线性）；TEXT10M 从 1,324 q/s（5 workers）到 4,952 q/s（30 workers，~4×）；对基线最高 124× 吞吐优势。基线各有天花板：d-Pyramid 分区装载与网络争抢、RPC 卡内存节点 CPU、distributed-faiss 卡服务端 CPU 与 TCP。
- **混合读写（Fig.13，batch=8000）**：SIFT1M 批延迟 438Kμs（纯搜索）→ 1.46Mμs（50% 插入），宣称高插入率下仍有界。
- **消融（Fig.14）**：SIFT1M 从 Naive 34.8ms → +Regroup → +Doorbell → +Pipeline 后 80.9μs（>430×）；GIST1M 107.9ms → 924.5μs（117×）。
- **缓存比例（Fig.15）**：SIFT1M 0% 缓存 120.6μs → 10% 缓存 75.6μs；权衡后默认 10%。
- **流水线验证（Fig.16）**：各阶段时间之和 SIFT1M >144μs 而实际 81.0μs；GIST1M >1050μs vs 617.8μs——重叠确实发生。
- **分区均衡（Fig.17）**：GIST1M/DEEP10M 上 d-HNSW 簇尺寸分布紧凑，KaHIP 与 k-means 显著偏斜。
- **rebuild（Fig.18，1 内存节点 + 2 搜索节点 + 1 master，20% 插入混合负载，800s 窗口）**：稳态 ~190K qps；t≈480s 触发 rebuild（窗口 ~120s），先短暂上升（插入转为本地缓冲、省掉到内存节点的 RDMA_WRITE），epoch 切换时骤降至 ~70K qps，随后恢复到重建前水平。

## 批判性评估（Reviewer#2 视角）

1. **基线全是"自建稻草人"**：分离内存向量引擎确实不存在（论文自认 first），于是 d-Pyramid 是作者把 2019 年的 Pyramid 搬上 RDMA 的自行改造，d-HNSW RPC 是朴素 RPC 换 RDMA，distributed-faiss 是 TCP/gRPC 架构错位——656×/1871× 的漂亮数字都来自这些弱对照。CXL-ANNS（ATC'23）、Chameleon 等近数据检索方案只在 related work 里以"需要专用硬件"一句话打发，无定量对比。诚实的说法是"空生态位的先发者"，而非"碾压 SOTA"。
2. **批中心设计与缺失的尾部延迟**：所有延迟均为大批量摊销后的均值（混合负载实验 batch=8000），查询感知装载、doorbell 批量、流水线掩护全都以批为前提——交互式 RAG 的单查询路径（一问一答、到达稀疏）没有单独评估；SLO 只有"按最大等待阈值截断批次"一句话，全文无 P99/P999 尾延迟分布，而尾延迟恰是检索作为 TTFT 组成部分时服务方最关心的指标。
3. **分离的核心卖点未验证**：实验只有 1 个内存节点，30 个 worker 共享其 100Gbps——内存池的独立扩展性（加内存节点线性扩容）、故障处理、多租户隔离一概未测；"memory 可以独立扩展"停留在动机叙事。此外只支持插入，无删除/无带过滤查询；rebuild 是全局 epoch 切换，坑深 63%（190K→70K）、窗口 ~120s，持续插入下周期复发，论文未给摊销成本分析。
4. **规模与召回的软肋**：数据集止步 10M 向量（最大 47.3GB），对照向量库时代的 billion-scale 叙事（SPANN/DF-GAS 等）差距明显；GIST1M@1 recall 仅 79.63% 暴露高维硬例；meta-HNSW 全量缓存的 O(P) 前提在 P=300 成立，P 上万时的路由代价与 R（每查询搜索的分区数）对 recall/延迟的敏感性均无系统扫描。摘要的 "<10⁻²× query latency" 表述也偏营销（正文实为 2–3 个数量级区间）。

## 与知识库关联

- **分离式家族第五成员**：此前四形态——算力（[gpu-disagg-rec-nsdi25.md]，Prism 的 GPU 池）、状态（[mooncake-fast25.md]，KVCache 池）、算子（[symphony-nsdi26.md]，Symphony 的算子级存算分离）、存储（DeepSeek 3FS 等）——本文补上**检索/索引数据**这一 RAG 时代关键负载：索引驻内存池、计算无状态漂移，与 Mooncake"数据引力拉向内存池"是同一设计哲学在向量域的重演。四篇合读即"分离架构负载谱系"完整拼图。
- **三段流水线 = "I/O 与计算重叠"的再临**：fetch/deser/search 与 Mooncake 的 layer-wise prefill 异步 load/store（该笔记所称 UNP1(07) 非阻塞 I/O 纪律）同构——图索引与 KVCache 两个领域各自发现了"把传输藏进计算"这同一条纪律；doorbell/MMIO 批量则是 T8 延迟数量级坐标系里"路径长度换吞吐"的教科书操作。
- **语义缓存近亲**：[semantic-caching-infocom26.md] 在 query→answer 一跳做 embedding 相似度复用（命中即免检索），d-HNSW 在 query→docs 一跳做索引加速——RAG 成本曲线的两端；缓存命中率越高，底层检索引擎越该按"未命中批量"的负载形态设计（恰是本文批中心的隐含假设，可互为对方的存在条件）。
- **云上推理服务生态**：[sageserve-sigmetrics25.md]（同 venue 前作）优化混合负载下的推理效用，其服务路径中 RAG 检索是 TTFT 的组成部分——d-HNSW 这类亚毫秒检索把该环节从"数百 ms 的 gRPC 环节"压到可忽略，两篇构成 SIGMETRICS 视角下"检索+推理"的服务栈上下游。
- **TOPICS 挂点**：T8（硬件-网络交叉）主挂——单边 RDMA、WQE/doorbell/MMIO、延迟数量级、DMA 零拷贝全数命中，且是前沿映射表"CXL/远端内存 → T8+T3"行的向量库新样本；T7（新型协议样本）作文字引用——"为上层语义（图搜索的批量化）重排通信结构"与语义/goal-oriented 通信"按上层需求 redesign 交换"的母题呼应（labs 无内存分离/ANN 条目，实验草案回落 labs/py 通用槽，承 symphony/age-scheduling 惯例）。

## snowball 待读清单

1. **Pyramid（IEEE BigData 2019, Deng et al.）**——主基线源头：通用分布式相似度搜索框架（分区 + meta 路由思想出处），评估其"自行 RDMA 化"与原版的差距才能校准 656× 的成色。
2. **CXL-ANNS（USENIX ATC 2023, Jang et al.）**——CXL 路线对照：软硬协同的内存分离 billion-scale ANN，与本文"商品 RDMA NIC 不加专用硬件"主张正面相撞，缺的定量对比就在这两篇之间。
3. **Chameleon（Jiang et al., arXiv:2310.09949）**——分离式加速器 RALM 检索系统（同作者群还有 RAGo/PipeRAG），代表"FPGA/SmartNIC 近数据"路线，是 d-HNSW related work 里被一句话打发的最强假想敌。
4. **Outback（PVLDB 2024, Liu, Qian 等——同组前作）**——分离内存上计算重/内存重索引拆分的 KV 存储：看同一课题组如何从 KV 索引走到图索引，两篇的布局技巧互为注脚。
5. **SPANN（NeurIPS 2021, Chen et al.）**——均衡分区思想在内存/SSD 分层上的先例（本文 index balancer 的精神同源），backward 补"分区式 ANN"设计空间全貌。

## 实验扩展设计（挂 labs/py 通用槽，E 级草案）

**E-DH1 pointer-chasing vs 整块读取的 RTT 相变仿真**（纯 stdlib 蒙特卡洛，参数取自本文 Fig.2 与 T8 延迟坐标系）
- 假设 H1：查询延迟由"网络往返次数"而非"传输字节数"主导的区间真实存在，且 d-HNSW 的落点在正确一侧——chase 模式延迟 ≈ ops×RTT（ops 从 Fig.2 形态合成，数百~3000），整块模式延迟 ≈ P_fetch×S/(B×W_net)（S=N×d×4/P），扫 RTT 2–20μs、batch B、分区数 P。
- 方法：两条解析式 + 蒙特卡洛抖动，画等延迟分界线（RTT×ops = 摊销传输时间），代入 SIFT1M 实测参数（142μs@10% 缓存）校准。
- 判据：实测工作点落在整块模式占优区且余量 >3×；证伪点：若典型交互式 batch（B≤8）下分界线翻到 chase 一侧，则本文全部收益依赖大批量摊销，单查询叙事不成立。

**E-DH2 分区数 P 的三难权衡扫描**（faiss + 合成/公开向量集，CPU-only）
- 假设 H2：recall 随 P 增大单调下降（跨分区近邻丢失），单分区传输量随 P 减小、meta 搜索随 P 增大——存在膝点 P* 使三者同时可接受，且论文的 P≤300 落在膝点邻域。
- 方法：对 SIFT1M/GIST1M 做容量约束 K-Means 分区（P∈{50,100,200,300,600}），逐分区建 HNSW，测 recall@1/@10 与 R（每查询搜的分区数）的联合曲线；叠加 T_meta=O(B/n_threads×d×e_meta×log P) 与 T_net=P_fetch×S/W_net 模型。
- 判据：recall(P) 存在平缓膝区且 P=300 在其内；证伪点：若 recall 随 P 近似线性跌穿（无平缓区），则"300 分区够用"是数据集特调，billion-scale 外推无依据。

**E-DH3 rebuild 悬崖的摊销成本模型**（离散事件仿真，参数取自 Fig.18）
- 假设 H3：全局 epoch 切换的吞吐坑（稳态 190K→坑底 70K、窗口 ~120s）在持续插入下周期复发，摊销吞吐损失存在关于插入率的解析上界，且典型 RAG 增量率（如 5–10% 文档日更新折算）下损失 <10%。
- 方法：仿真 overflow 容量-消耗-触发循环，扫插入率 0–50%、坑深 30–70%、rebuild 时长 60–300s，输出摊销吞吐与坑频率；再对比"分区级局部 rebuild"假想策略（只重建打满的组）的收益上界。
- 判据：5–10% 插入率下摊销损失 <10% 且坑间隔 >5×窗口时长；证伪点：若坑随插入率线性加密、典型率下损失 >20%，则"支持动态插入"的主张在真实增量负载下显著打折，局部化 rebuild 成为必要而非可选。〔仿真级结论，纪律同 labs README：不构成系统结论，仅方向判据〕
