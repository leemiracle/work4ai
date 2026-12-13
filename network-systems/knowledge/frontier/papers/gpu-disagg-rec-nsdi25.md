# Prism：推荐模型的 GPU 分离服务（NSDI'25）

## 元信息

- **论文**：GPU-Disaggregated Serving for Deep Learning Recommendation Models at Scale
- **作者**：Lingyun Yang、Qizhen Weng、Wei Wang（HKUST）+ Alibaba 大团队（Binzheng Fu/Liping Zhang 等约 20 人）
- **venue**：USENIX NSDI 2025（第 22 届，2025-04，Philadelphia；pp.847–859；shepherd：Seo Jin Park）
- **本地 PDF**：`data/venues/pdf/nsdi/2025/0305-gpu-disaggregated-serving-for-deep-learning-recommendation-m.pdf`（pypdf 全文抽取 84K 字符通读；Figure 14 柱状图数字标注与图例对应关系在文本抽取中错位，引用时已注明并只取量级）
- **系统**：Prism，2022 年末试点上线、生产部署 2 年+；截至 2025-01 运行于 **10k+ GPU / 800k+ CPU / 20k+ DLRM 实例**；已开源生产 DLRM 服务 trace（alibaba clusterdata `cluster-trace-gpu-v2025`，GitHub）
- **实现**：基于内部优化版 TensorFlow v1.12（图分区 2k 行 Python + FusedGraphOp 3.5k 行 C++）；K8s 调度插件 ~1k 行 Golang ×2；RoCEv2 扩展中间件 40k 行 C++；声称支持 PyTorch 但实验全部为 TF 版本
- **背景锚点**：据 Meta（Gupta et al.），头部推荐模型占 AI 云 **79% 的推理 AI cycles**——本文是"推荐推理吃掉 AI 云"命题在阿里巴巴的系统性回应

## 一句话与向外行解释

**一句话**：推荐模型推理"要海量 CPU 查表 + 只要点 GPU 算矩阵"，与训练服务器"8 GPU + 少 CPU"的形态天然错配——Prism 把计算图按算子资源亲和性拆成 CPU 子图（embedding lookup）与 GPU 子图（dense 网络），跨 RDMA 分离部署到两个独立扩缩的节点池，消除 GPU 碎片化并支持大促从训练集群"借 GPU"。

**向外行解释**：仓库工人（CPU）多、叉车（GPU）少的工作，被硬塞进一个"叉车多工人少"的物流中心——每派一单活就要占住一个工人，很快工人耗尽、一排叉车停在那里生锈。Prism 的办法：把"翻档案"和"开叉车"拆开，工人团队和叉车队分驻两地，中间修一条传送带（RDMA 网）送半成品。大促缺人手时直接借隔壁（训练集群）的叉车，不用连人带车整租。

## 问题

1. **资源形态错配（核心动机）**：典型 DLRM 服务请求 `48 CPU + 1 GPU`，而训练服务器普遍 `96 CPU + 8 GPU`——部署 2 个 DLRM 实例即耗尽全部 CPU，**6 块 GPU 搁浅**。生产 trace 中 **>90% DLRM 的 CPU:GPU 比 >20**，而所有多 GPU 训练节点该比值 <20（Figure 4）。
   - 根源在负载本身：embedding 表几十至几百 GiB、查表算术强度低且无规则，本就不适合 GPU；dense 网络（MLP/Transformer）GPU 比 CPU 快 **10–44×**——"什么放哪"在算子级早有答案，缺的是系统级的资源形态自由度。
2. **日常碎片化（C1）**：共享 GPU 集群（4k 节点 / 640k 核 / 11k GPU）CPU 与 GPU 分配率均达 90%，高 CPU:GPU 比的 DLRM 实例塞不进剩余资源——服务主视角有 **30k+ 碎片 CPU、200+ 碎片 GPU**，调度拖延甚至失败，实践中要人工搬迁运行中的任务来腾碎片。
3. **季节性峰值借不动（C2）**：DLRM 负载日峰谷比 **>6×**，大促峰值再比日常峰高 **1.3×**（Figure 1）；按峰值独占供给不经济，理想方案是从训练集群临时借节点（训练不敏感可中断），但错配使借来的 8-GPU 服务器 CPU 秒空、GPU 大量闲置。
4. **分离的代价**：CN↔HN 跨网通信引入时延——要守住几十 ms 级 SLO（4 MiB 参数传输 p50<3ms、p99<6ms），且多 CN 打少数 HN 形成 **incast**（不控流时失败率可达 ~100%，Table 1）。

## 设计（三件套）

**执行流程（Figure 6/7）**：用户请求先到 frontend CN 实例做 embedding lookup 等 CPU 计算 → 中间张量经 RPC over RDMA 送远端 HN 实例 → HN 算完返回 → CN 后处理回用户。RTP 框架出两个子图，资源管理器打包成容器化 CN/HN 实例按拓扑放置，通信调度器建 RDMA 连接并做 incast 控制。

1. **Resource-aware graph partitioner（RTP 框架，§4.1）**：
   - **透明性**：先让模型主的既有优化（JIT fusion、CUDA Graphs）跑完，分区作为工作流**最后一阶段**插入——手工改造模型有精度劣化风险，生产部署的硬要求是不打扰开发者。
   - **分区依据**（算子 profiling，Figure 8）：embedding lookup 占 CPU 计算的 **>70%** → CPU-intensive；MatMul 主导 GPU 时间、attention 在 transformer 化模型中可达 **40%** → GPU-efficient。
   - **分区启发式**：GPU-efficient 算子做种子，双向 DFS 着色向上下游扩展、尽量多圈进 GPU 算子，遇 CPU-intensive 算子停。
   - **两个传输优化**（合计**最多降 50% 跨网流量**）：常量子图（占 GPU 计算 10–20%）整体留在 HN 只算一次并缓存，避免跨机碎片化后反复重算重传；派生张量总量超过源张量时改传源张量。
   - **FusedGraphOp**：统一算子聚合待传张量、统一内存池 + GPUDirect RDMA 实现事实零拷贝（性能 +19–181%）；RPC 侧按 HN 实时处理延迟自适应均载（tail-at-scale 思路）。
   - **关键前提 O1**：参数天天更新但**计算图结构静态**，分区一次终身有效，无需动态重分区。
   - **路线选择**（Figure 5）：否掉 API-level（rCUDA：应用无关难优化、CUDA 升级前向兼容与异构加速器各维护一套 remoting 层）与 hardware-level（PCIe switch/CXL：部署门槛高、机架内距离受限），选 graph-level；硬件前提 O2：现代 RNIC 200–400Gbps 已追平或超过 PCIe 4.0 x16（256Gbps）。
2. **Topology-aware resource manager（§4.2）**：两级 clos 网络上的调度打分插件（K8s）。调度算法（Algorithm 1）四步：pod 过滤（同 app 已有实例的 pod）→ 选现有实例最多的 ASW → 滤除资源不足/超部署密度的节点 → 按 topo_score 取 argmax。两条放置铁律：同服务实例**锁在同一 pod**（跨 pod RDMA 性能降 >50%）、优先聚到同一 ASW；机内把 GPU 与 RNIC 绑到**同一 PCIe switch**（任意绑定损失 21–36%，Figure 11，含 intra-switch / inter-switch / inter-socket 三档），CN 的 CPU 分配在 RNIC 所挂 switch 下。另有部署密度上限与峰值期交换层带宽配额（安全阈值 80%）防突发；跨多数据中心分散实例保容错。
3. **SLO-aware communication scheduler（§4.3）**：窗口式 incast 准入——CN 先发通信请求，HN 检查 incast window 容量，不足则进 incast queue 延迟（Figure 12）。窗口自适应：用 **CNP 计数**估计网络/PCIe 拥塞度，超 Thigh 收窗、低于 Tlow 放窗（双阈值防抖）。排队请求按 **EDF**（deadline = now + SLO − 传输时间 M/B，Algorithm 2）出队，防松 SLO 早到请求堵死紧 SLO 晚到请求。因 RNIC 内标准拥塞协议是黑盒、不便快速迭代，另做软件层元包协商限制活跃连接数，与底层拥塞控制协同调参；配套预分配内存池 + slab 式分配器规避 RDMA memory region 注册开销与 buffer 碎片。

**运维教训（§4.3 末，值得单列）**：混部容器 overlay 网络下，离线任务的 TCP 流量干扰 RNIC 流表逻辑，**独占 RNIC 也出现 10× RDMA 延迟恶化**——当前只靠监控+驱逐离线任务的 workaround，作者明言是 open question。

## 评估要点（只写读到的数字）

- **负载与硬件**：五个生产模型（emb 100–700 GiB，每请求 RDMA TX 0.55–9 MiB）；HN=128 核+8×A100-80G+4×200Gbps RNIC，CN=128 核+1 RNIC+1024GiB 内存；30 workers 定频压测。三个基线：Baseline（自家优化版 monolithic 生产系统）/ Local Disaggregation（CN、HN 同机共置）/ Prism（Remote）。
- **延迟分解（Figure 15）**：不同服务瓶颈迥异——Model-XS 高 RPS 延迟增长主要来自 HN（GPU-bounded）、Model-L 均衡、Model-XL CPU-bounded；分离使 CN/HN 实例数可独立配比（如 Model-XS 加 HN、Model-XL 加 CN），这是 monolithic 做不到的自由度。
- **最坏情况**：单请求顺序执行，分离后平均延迟 **+10–38%**。两个来源（正文自述）：每请求跨 RDMA 网传输；顺序执行时 CN/HN 实例同一时刻只有一个在算，而 baseline 同机可 CPU/GPU 算子异步重叠。通信量最大的 Model-XL（9 MiB/请求但 GPU 时间 <1ms）损失至多 **6%**。
- **高 RPS 反超**：baseline 在高 RPS 下因 GPU FIFO 队头阻塞 + PCIe host-to-device 搬运恶化，Model-M 平均延迟 84.3ms / p99 111.0ms，分离后降到 13–25ms 区间（Figure 14 标注；柱-图例对应关系 PDF 文本抽取无法完全对齐，量级可靠）。
   - 反超两主因：FusedGraphOp 把每请求 GPU 算子融合为单次顺序执行（消跨请求 kernel 交错）；host-to-device 的 PCIe 搬运转为 device-to-device RDMA。Local Disaggregation 同享此增益，但 CN/HN 同机 CPU 争抢使其劣于 Remote——分离反而成了性能正项。
- **资源分离效果**：等 goodput 下 GPU 节点 CPU 消耗降 **15–84×**（Figure 16 五模型分别为 40/19/15/27/84×，总 CPU 消耗与 baseline 几乎持平）；单 HN 吞吐 **+5–9×**（baseline 在 HN 上最多塞 2 个 Model-XS 实例即 CPU 饱和、6 GPU 闲置；Model-XL 因 700 GiB embedding 内存限制 baseline 只能塞 1 实例直接 OOM；开 A100 MIG 后 24 个 HN 实例 = 9×）；CPU-bound 的 Model-XL 仅把 CN 1→4 即 +36%。
- **生产规模**：高分配率集群上 CPU 碎片 **−53%（18k 核）**、GPU 碎片 **−27%（60 GPU）**（模拟部署对照，碎片按 [64] 方法定义；分离后 HN 实例只需 `≤12 核 + <24 GiB`，CN 实例 `>48 核 + >240 GiB`，两者恰好分别塞进"GPU 有余 CPU 不足"与"CPU 有余 GPU 耗尽"的节点残余，Figure 18/19）；大促期三个服务（Table 3：CN 实例 48 核无 GPU ×15–25 个，HN 实例仅 `2–4 核 + MIG 2g.20gb` ×40–55 个）峰值出现在第 20 小时，整体延迟 <25ms、无请求超 35ms，GPU 需求从 70 个 A100 节点降到 **6 个**（省 >90%）。
- **传输画像（生产统计）**：80% 服务每请求 CN→HN 传输 <10 MiB（回传仅 ~100 KiB）；张量大小双峰——**44% <1KiB、仅 11% >0.25MiB**，故 ≤4KiB 走 RDMA send/recv、大张量走 RDMA write。
- **可复现性**：代码不开源，但开源了生产 DLRM 服务 trace（含一周 25k+ 实例的 CPU:GPU 比分布等）；碎片削减实验是**模拟部署**（把分离前后实例形态回放到集群 H 快照上统计），非在线 A/B。

## 批判性评估（Reviewer#2 视角）

- **无第三方系统对比**：baseline 是自家优化版生产系统，Hercules（HPCA'22）与唯一同主张的 DisaggRec（arXiv 2212.00939，memory-disaggregated）只在 related work 里口头比较——"first GPU-disaggregated DLRM serving system"的 first 靠领域空白撑起，效果横向不可校验。
- **高 RPS 增益的归因混杂**：反超 baseline 的两大因素（FusedGraphOp 融合消队头阻塞、PCIe→RDMA device-to-device）本质是**图优化**，与"分离到远端"正交（Local Disaggregation 也拿到大部分增益）——分离本身的净贡献没有干净消融；低 RPS 下分离是纯开销（+10–38%）这一边界也未系统刻画。
- **工程参数与开放问题**：incast 窗口 Thigh/Tlow 手工调（仅称"可按线上负载调"）；overlay 网络下 RDMA 10× 恶化这一生产级痛点只有"驱逐离线任务"的运维答案；全部实验基于 TensorFlow v1.12（2018 年的框架），PyTorch 支持一句带过零实验。
- **SLO 目标的来历模糊**：4 MiB 传输"p50<3ms、p99<6ms"的 SLO 换算自何处（业务 SLO 如何分解到传输预算）未见推导；Figure 14 各柱与图例的对应也需读者自行核对。
- **可迁移性主张未验证**：结论区称可推广到 GNN、RAG-LLM，但 LLM 类负载算子 CPU/GPU 交错、计算图未必有 clean cut，DFS 着色可能切碎成海量小传输——单请求 +10–38% 的开销在时延敏感的 LLM 推理上会不可接受；partition 静态假设也依赖 DLRM"图不变"这一特定工程惯例。

## 与知识库关联

- **[mooncake-fast25.md]（对照核心："分离什么"的另一答案）**：Mooncake 按**阶段**分（prefill/decode 算力池 + KVCache 池），Prism 按**算子资源亲和性**分（CPU 查表 vs GPU 矩阵）。Mooncake 的好敌人是动态调度与缓存命中，Prism 反而靠**计算图静态**把分区做成一次性离线步骤——两种分离对应两种负载的稳定性假设。
- **[symphony-nsdi26.md]**：算存分离 LLM 服务（分**状态**，advisory 预取藏搬运延迟）。三篇合起来是"分离什么"谱系的三个采样：阶段 / 状态 / 算子亲和性。Prism 与 Symphony 同样把"跨网搬数据"从关键路径上挪——Prism 靠流量本身小（<10 MiB/请求）+ 拓扑感知放置，Symphony 靠应用层预告。
- **[d2moe-mobicom25.md]**：同面对 embedding 表的内存怪兽，D2MoE 走**稀疏化压缩**减表，Prism 走**不搬表、只搬激活**（表永久驻留 CPU 大内存）——压缩路线与放置路线正交，理论上可叠。
- **TOPICS T8（成本阶梯）**：教科书案例——几百 GiB 的 embedding 表进不了 GPU HBM，就把"计算搬到数据旁"（CPU 池）+ 只把 0.5–9 MiB 的中间张量过 200Gbps RDMA；传输画像的双峰分布（44% <1KiB）进一步决定了 send/recv vs write 的协议选择，是"消息大小选路径"的成本阶梯思维。
- **与 Mooncake 的 goodput/压测方法对照**：两者都用生产 trace + 定频 worker 压测，但 Prism 未开源代码只开源 trace，可复现性弱一档。
- **学习提示**：与 Mooncake 并读的"工业系统论文"第二范本——问题的真实性（6× 峰谷、90% 分配率集群的 30k 碎片核）先于技术成立；三路线对比（API/硬件/图级）的选型论证、以及"运维教训"小节（RDMA 10× 恶化的开放问题）都是生产论文才写得出的段落。

## snowball 待读清单

1. **DisaggRec**（Ke et al., arXiv:2212.00939）——唯一同样主张 DLRM disaggregation 的工作，分离的是**内存**而非 GPU；对照"分离哪个维度"的取舍。
2. **Hercules**（Ke et al., HPCA'22）——monolithic 前提下的异构感知 DLRM 供给，Prism 的直接对照组、未比的基线。
3. **Beware of Fragmentation**（Weng et al., OSDI'24）——本文碎片量化方法论的来源，同组（HKUST×Alibaba）前作，读懂碎片定义才能审 53%/27% 这两个数。
4. **Lyra**（Li et al., EuroSys'23）——训练推理混部的弹性调度：capacity loaning 的对偶路线（让训练弹性缩 vs 让推理适配训练机）。
5. **Gupta et al.**（Meta DLRM 架构，ISCA'20）——"top recommendation models 占 79% AI cycles"的原始出处，DLRM 负载特征的第一手测量。

## 实验扩展设计（挂 labs，E 级草案）

**E-P1 碎片化-错配的蒙特卡洛模拟**（labs/py 风格，纯 stdlib）
- 假设 H1：在 90% 分配率的合成集群上重放 bin-packing，DLRM 的高 CPU:GPU 比请求形态导致搁浅 GPU 数随实例规模超线性增长；拆成 `CN(48C+, 无GPU) + HN(≤12C, 1 GPU)` 两种形态后，搁浅率下降幅度可达论文 27%/53% 量级；
- 方法：合成集群（训练型 96C/8G + 推理型 128C/1G 节点）× 开源 clusterdata gpu-v2025 trace 回放，对比 monolithic vs 分离两种请求形态下的调度成功率与碎片量（按 [64] 的碎片定义）；
- 判据：分离形态的碎片 GPU/CPU 相对下降 ≥25%/50%；
- 证伪点：若 best-fit + 简单重调度（不分离）也能达到同量级下降，则"分离是必要手段"的动机叙事显著弱化。

**E-P2 incast 窗口 + EDF 的离散事件仿真**
- 假设 H2：多 CN→少 HN 的 fan-in 下，窗口准入 + EDF 相比无控制/FCFS 显著提高 SLO 达标率，且无控制的失败率量级可复现 Table 1（incast size≈100 时 ≈100%）；
- 方法：纯 Python 离散事件模拟 K 个 CN 泊松到达发 8 MiB 消息至 1 个 HN（200Gbps），扫描窗口大小 × 到达率 × SLO 松紧，比较 FCFS / EDF / 无控制三策略；
- 判据：EDF 的 SLO 达标率 > FCFS 且吞吐损失有界；
- 证伪点：若 EDF 与 FCFS 无显著差异，或窗口控制需牺牲 >30% 吞吐才达标，则该设计的复杂度不划算。

**E-P3 算子亲和性分区的可迁移性 smoke**（本机 GPU，仪器验证级）
- 假设 H3：GNN / RAG 类负载的算子耗时同样呈"单一算子族占 >70% CPU 时间"的双峰分布，DFS 着色能切出传输量增量可控的两分图；
- 方法：对公开 GNN（DGL 示例）与 RAG pipeline 做 per-op profiling，模拟分区并统计跨边张量数与字节数；
- 判据：跨边传输 <10 MiB/请求量级即可沿用本文路线；
- 证伪点：若 CPU/GPU 算子在图上交错嵌入（无 clean cut）、跨边张量数爆炸，则本文"可推广到 GNN/RAG-LLM"的展望不成立，分离增益是 DLRM 图结构的特权。〔行为观察级结论，纪律同 labs README〕
