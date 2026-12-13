# Toward Inference Delivery Networks：把推理能力当内容来分发（TON'24）— 精读笔记

## 元信息

- **论文**：Towards Inference Delivery Networks: Distributing Machine Learning with Optimality Guarantees
- **作者**：Tareq Si Salem、Gabriele Castellano、Giovanni Neglia（Inria, Université Côte d'Azur；Castellano 兼 Nokia Bell Labs）、Fabio Pianese（Nokia Bell Labs）、Andrea Araldo（Télécom SudParis, IP Paris）——Inria×Nokia Bell Labs 共同实验室框架下的工作
- **venue**：IEEE/ACM Transactions on Networking（DOI 10.1109/TNET.2023.3305922，2023 录入、归于本库 ton/2024 语料）。**本库 TON venue 首篇笔记**。预印本 arXiv:2105.02510v4 / HAL hal-04385717——本地 PDF 即 HAL 开放存档版（2024-01-10 提交），首页带 HAL 与 arXiv 水印；正式期刊版卷期页码未见于本地文件〔V〕
- **本地 PDF**：`data/venues/pdf/ton/2024/0553-toward-inference-delivery-networks-distributing-machine-lear.pdf`（32 页；pypdf 抽取 126,657 字符，公式有乱码但正文/表格/算法伪码数字完整；抽取稿 `data/venues/.scratch/agent-bf/idn.txt`）
- **读法**：Abstract / Intro / Related Work / §III 系统模型 / §IV INFIDA 算法 / §V 理论保证 / §VI 实验 / §VII 结论全文通读；附录 A–H（次模性、NP-hardness、投影算法、regret 证明）只读定理陈述与思路，逐行推导未核

## 一句话与向外行解释

**一句话**：提出 inference delivery network（IDN），把 CDN 的"内容放置"翻转为"推理能力放置"——从基站到云的各层节点各自决定部署**哪些、多大的**模型，请求沿固定路由路径上行、被"够好且未满载"的最便宜模型就近截住；分布式在线算法 INFIDA（Online Mirror Ascent + 依赖舍入）在**对抗设定**下取得对最优静态分配的 (1−1/e−ϵ) 近似，恰好匹配该 NP-hard 问题在多项式时间内的最优可达近似比。

**外行版**：CDN 把视频副本放进离你最近的机房来省时间；IDN 则在从基站到云的每一层摆放"不同档次的聪明程度"——小模型快而糙，大模型慢而准。每个请求像快递沿固定路线往云端走，路上遇到"性价比最高且没排长队"的模型就地回答，全路都没接住的才由云端兜底。每个节点只需跟邻居交换少量"账单"信息，就能不断微调自己该装哪几个模型——而且有数学保证：长期效果不差于事后诸葛亮选出的最优固定摆法，差距随时间次线性消失。

## 问题

1. **设备-云二分法失效**：端侧只能跑简单模型（精度不够），云端 MLaaS 精度高但时延不可控——推荐/语音助手/广告投放需 <200 ms，车联网/工业机器人/AR/VR 常低于 10 ms，tactile Internet 达 ~1 ms 量级；edge-cloud continuum 上的推理编排成为一等公民问题。
2. **放置与选档耦合**：同一任务可由异构模型目录服务（不同架构、蒸馏/剪枝变体——图 2 示例：同一分类任务 0–600 MB 的模型对应 top-1 精度 65%–85%）。部署策略 = (i) 哪个节点放模型 + (ii) 选多大复杂度，两个决策耦合：**分配增益是次模的（边际收益递减）**，且在多背包（预算）约束下最大化是 NP-hard——论文归约链：dominating set → similarity caching → 本问题（即使只有 2 个节点 + 基数约束也 NP-hard），(1−1/e) 是任何多项式算法不可逾越的近似比（Nemhauser-Wolsey）。
3. **在线与分布式约束**：请求过程未知（不假设任何统计模型）、无全局视图、节点只能与（路径上的）邻居有限交换信息——这排除了所有"已知请求分布的静态优化"路线（视频多质量缓存文献的通病）。
4. **与 CDN/服务缓存的三个本质差异**（Related Work 的核心论证，也是本文存在的理由）：① CDN 里一个 item 只能由存它的服务器服务，IDN 里**多个模型都能答，但精度/代价不同**——落入 similarity caching 谱系而非精确匹配缓存；② CDN 服务代价随路径长度**单调递增**，IDN **不单调**：上游模型可能更准、同一模型在不同硬件上推理时延不同——**首跳节点未必是最优服务点**（图 3 的部分同步动机）；③ 模型有并发服务容量上限（每 slot 至多 L 个请求），请求间会争抢。

## 设计（四件套）

1. **系统模型（§III）**：加权无向图 G(V,E)（边权 = RTT）；任务集 N，每任务 i 有模型目录 Mi（互不相交）；节点 v 单一资源预算 b_v（如 GPU memory），模型 m 在 v 上占用 s_v^m——同一模型在不同节点占用可不同（GPU/CPU/TPU 异构）。每任务固定一组 **repository 节点**静态部署兜底模型（"minimal allocation" ω，结构上等同 CDN 的 origin）。请求 = (任务 i, 预定路由路径 p)，路径**独立于放置决策**；中间节点有合适模型即可截住，否则逐跳上传。服务代价 `C = Σ(路径前缀边权) + d(该节点上该模型的推理时延) + α(1−a_m)`——网络分量随跳数增、服务分量趋降，α 一个旋钮统辖精度/时延权衡。**服务策略是"按代价排序的饱和式填装"**：请求由路径上代价最低且未满载的模型服务，第 k 优模型只有在更优模型全部吃满后才开始接客——这要求节点知道"上游是否存在更便宜的替代"，靠沿路径的**控制消息**实现（论文脚注：现实设定中每个已部署模型至多有 6 个更优的上游替代，α=1 最坏情形）。
2. **INFIDA 主循环（§IV，Algorithm 1）**：每节点维护分数态 y_v^m = P[部署 m|v]；每 slot 末四步——① 用本 slot 收集的控制消息算分配增益 G 的次梯度分量（式 18：Σ_ρ 潜在容量 × (最差必需模型代价 γ_K* − 本模型代价)，只统计排名优于 K* 的项）；② **Online Mirror Ascent**：以加权负熵 Φ_v = Σ_m s_v^m·y log y 作 mirror map 映到对偶空间走梯度步再映回——选负熵而非欧氏范数的理由：次梯度无穷范数与维度无关，高维决策空间收敛更好；③ 负熵投影回落到可行域（改编自同组 No-Regret Caching 的投影算法）；④ **DepRound 依赖舍入**到整数分配：成对舍入保总占用不变、至多一个残差变量随机舍入——期望意义满足预算，最坏超出 ≤ 一个模型大小（作者认为偶发小超限可由 SLA/多应用资源再分配消化）。
3. **分布式次梯度协议（§IV-B，4 步）**：slot 末每节点为每个过境请求类型向上游发控制消息（携带请求计数 r_t^ρ 与累计器 Z）→ 中间节点按代价升序累加分数有效容量，直到 Z ≥ r（即找到第 K* 个"最差必需模型"）→ 反向下游回传 γ_K* 代价 → 各节点本地算 (19) 式并求和得次梯度。**对无偏次梯度噪声鲁棒**（E[ξ_t]=0 即可，引在线优化经典结果）——控制消息丢失/延迟被理论框架自然吸收。
4. **物理刷新节流（§VI-B 的机制部分）**：refresh period B——分数态每 slot 都学，物理分配每 B 个 slot 才采样一次；动态拉伸 B_init=1 → B_target=32（1 小时过渡）实现"先快收敛后省迁移"。

## 评估（要点，数字均读自原文 §VI）

- **场景**：ISP 5 层拓扑（tier4 基站 → tier3/2 中央机房 → tier1 ISP DC → tier0 云）；逐级 RTT 6/6/15/40 ms；Topology I = 24 基站/36 节点，II = 5 节点/2 基站；tier0/1 配 Titan RTX、tier2–4 配 GTX 980；预算 16/12/8/4 GB；模型目录 = YOLOv4 的 10 个变体（608p：mAP@0.5=65.7、1577 MB、41.7 fps@Titan/14.2 fps@980 → tiny-288p：34.4、160 MB、1272/433 fps；剪枝档数值取自 YOLObile）× 20 个检测任务 × 3 副本 = 每任务 |Mi|=30；slot=1 分钟；默认 7,500 rps；热度 = Zipf(1.2) 固定 vs 滑动（每 1 小时循环移 5 个任务）。
- **α 谱的行为（图 5/6）**：α=3 边缘层（tier1–3）大量堆小模型（低精度高速）；α=4 小模型骤减；α=5 基本不配小模型、改配高精模型多副本——大量请求回流云；α≈0 时端到端时延压到几 ms。精度要求提高时出现时延**跳变式恶化**（相变形态，作者原文 "sudden change"）。
- **NTAG（归一化时间平均增益，图 7/9）**：固定热度下 INFIDA 收敛到其离线版同一水平，7,083 rps 时比 OLAG **≈+10%**；滑动热度下离线策略集体劣化——SG 掉 **≈30%**、INFIDA_OFFLINE 仅 **≈8%**，只有在线策略能追热度漂移；OLAG 从 7,083→10,000 rps 明显恶化，INFIDA 对负载与热度变化均不敏感、始终最高。图 10：7,500 与 10,000 rps 两种负载下 INFIDA/INFIDA_OFFLINE 的时延-精度工作点均最优。
- **MU（迁移流量，图 8）**：B∈{4,8,32} 越大 fetch 越少但反应越慢；动态 B（1→32，Δt=60 min）收敛最快且更新成本衰减到与固定 B=32 持平；OLAG 很保守——早早锁定次优分配几乎不更新。
- **基线**：SG（事后静态贪心，边际增益/体积）+ OLAG（作者自造的在线负载感知贪心）——理由坦白：**INFIDA 是 IDN 里首个在线分配策略，没有现成基线可比**。
- **理论（§V）**：Theorem V.1——(1−1/e)-Regret ≤ A√T，A ∝ R̄·L_max·ΔC（请求类型数上界 × 容量上界 × repository 与任意节点服务代价差上界）；推论：时间平均期望增益达最优静态分配的 (1−1/e−ϵ)。积分域上近似 budget-additive 次模集函数的新结果（推广 [46–48]），作者自认独立于本文有价值（在线广告/市场均衡）。**全部为仿真，无原型实现、无真实 trace。**

## 批判性评估（Reviewer#2 视角）

1. **纯仿真 + 自造基线**：无原型、无真实工作负载；"每模型至多 6 个更优上游替代"出自其自设仿真（脚注），控制消息的真实开销（带宽/处理）从未测量；MU 只统计拉取字节数，**fetch 时延与带宽占用未计入代价模型**——迁移对服务质量的瞬时冲击被假设掉了。
2. **固定路由假设是可析性换实用性**：路径独立于放置决策，排除了放置-路由联合优化（现实中 anycast/调度完全可变）；repository 假设永不饱和（式 9 保证云兜底）——在真实过载场景（对照 Mooncake 的 early rejection 教训）这一假设直接失效。
3. **代价模型过度干净**：精度是模型的静态标量（与输入无关），推理时延与网络时延线性可加，单 α 全局缩放；无 batching 对时延的影响，模型容量是每 slot 硬顶；单资源维度预算（GPU memory 或算力二选一）；重训练/版本更新成本明说不考虑（脚注 4）。
4. **理论卖点与实验设定的错位**：对抗 regret 是核心贡献，实验却全用良性 i.i.d. Zipf + 周期移位——没有任何对抗性/恶意负载的实证；模型目录停留在 2020 年代 CNN/YOLOv4（百 MB 级），与 LLM 时代"权重即缓存对象"的 GB 级尺度差距未讨论——但思想平移价值恰好在这（见关联与 E3）。

## 与知识库关联

- **[mooncake-fast25.md](mooncake-fast25.md)（分离式推理的"内容分发"对照）**：同一"CDN 化"直觉的两端——Mooncake 缓存的"内容"是 KVCache（计算中间态，精确块哈希匹配 + LRU/LFU），IDN 缓存的是**模型权重本身**（能力，多模型可答故落入 similarity caching 谱系，作者自引 [54][66]）；两者的 repository/origin 兜底结构同构（IDN 的 tier0 云 ↔ Mooncake 的全量模型池）。Mooncake 证明"内容"是什么决定了缓存算法族：精确匹配用 LRU，能力匹配必须次模/在线学习。
- **[semantic-caching-infocom26.md](semantic-caching-infocom26.md)（缓存什么的三级光谱）**：答案级（语义缓存缓存 query→answer，失配代价 γ·d）↔ 权重级（IDN 缓存模型，失配 = 精度损失 α(1−a)）；semantic-caching 的"超模损失 + switching cost"与 INFIDA 的"次模增益 + refresh period B 节流"是**同一对"适应性 vs 切换成本"张力的两个实例**——两文连 regrets 框架都同源。光谱的第三级（特征级 KV/前缀缓存）IDN 未覆盖，恰是 Mooncake 补的位。
- **[llm-sched-optimal-sigmetrics25.md](llm-sched-optimal-sigmetrics25.md)（两层时间尺度）**：IDN 管"哪个节点放哪个模型"（分钟级 slot、离散 0-1 决策、次模近似），LLM 排队论调度管"请求进哪个队列/批"（毫秒级、连续）——正交两层；IDN 的容量 L_v^m 是服务速率的粗糙离散化，两层联合（放置影响排队状态、排队反馈改放置）两边都没做。
- **[jupiter-infocom25.md](jupiter-infocom25.md) / [galaxy-infocom24.md](galaxy-infocom24.md)（拆模型 vs 选模型）**：Galaxy/Jupiter 把**一个**模型切给多设备（模型内并行，攻单设备资源墙），IDN 在节点间**选模型档位**（模型间选择，攻放置问题）——一个"把大模型拆小"，一个"在大小之间选"；可组合：IDN 决定边缘节点放 tiny 档，节点内再用协作推理放大能力。
- **TOPICS 谱系（文字引用）**：[T7-p2p-and-novel-protocols](../../topics/T7-p2p-and-novel-protocols.md) 的 overlay 分类学把 CDN 收进"底层之上自建封装/命名/路由"（DNS 重定向/任播 + 边缘缓存，"部署换性能"）——IDN 是该框架里**第一个把缓存对象从字节换成智能**的样本，其"服务代价不随路径单调"正是 CDN 模型假设失效点的形式化；[T8-hardware-network-intersection](../../topics/T8-hardware-network-intersection.md) 的延迟数量级坐标系是本文成本模型的物理底座——逐级 RTT（6/6/15/40 ms）与同模型跨 GPU 一代之差（41.7 vs 14.2 fps，约 3 倍）就是"同模型不同节点时延不同"的来源。前沿映射表（TOPICS.md）"AI 集群网络（T8）"与"CXL/远端内存（T8+T3）"两条线是本文云端对应物。

## snowball 待读清单

1. **Jin et al., "Provisioning Edge Inference as a Service via Online Learning"（SECON 2020，本文 [31]）**——论文自认最接近的工作（单中间层 + 无网络时延代价模型）；IDN 的直接对照组，读它才能看清"一般拓扑 + 网络代价"的增量。
2. **Si Salem, Neglia, Ioannidis, "No-Regret Caching via Online Mirror Descent"（TOMPECS 2023，本文 [70]）**——同组技术母体：INFIDA 的 mirror map/投影直接改编自此，看"缓存版"如何推广为"推理版"。
3. **Si Salem et al., "Ascent Similarity Caching with Approximate Indexes"（TON 2023，本文 [66]）**——同组 similarity caching 系，本文 NP-hard 归约与 B-节流 regret 结论的源头。
4. **Hung et al., VideoEdge（SEC 2018，本文 [32]）**——层级集群上拆分析流水线最大化平均精度，静态优化路线的代表作，与 INFIDA 的动态性对照。
5. **Fairstein et al., "A (1−1/e−ϵ)-Approximation for the Monotone Submodular Multiple Knapsack Problem"（ESA 2020，本文 [68]）**——离线最优近似算法，INFIDA 在线保证比对的复杂度天花板。

## 实验扩展设计（挂 labs，E 级草案）

- **E-IDN1｜α 相变的边界扫描：分配跳变是结构性的还是目录离散化伪影（挂 T8，纯本机 stdlib 仿真，零硬件）**
  - 假设 H1：在论文成本模型（逐级 RTT 6/6/15/40 ms + 表 II 目录）下存在临界 α*，越过它最优分配从"边缘堆小模型"跳到"云端高精多副本"，且 α* 随边缘-云 RTT 差增大而**左移**（时延惩罚越重、越早放弃精度）；
  - 方法：复刻 5 层拓扑 + 10 档 YOLOv4 目录（数字全部已在论文表 II），小规模下对每档 α 用贪心/枚举求静态最优分配，扫 α∈[0,6] × RTT 缩放因子 ∈{0.5,1,2,4}，记录"边缘层分配占比"曲线与拐点；
  - 判据与证伪点：拐点随 RTT 差单调移动则 H1 立；若分配随 α 连续渐变、或拐点位置对 RTT 不敏感（仅由目录精度档位的离散间隙决定），则"相变"证伪为目录离散化伪影——图 6 的"sudden change"就不是网络结构性质而是模型目录太稀。
- **E-IDN2｜"非单调服务代价"到底值多少钱：CDN 单调假设强加实验（挂 T7，纯本机仿真）**
  - 假设 H2：把 IDN 代价强行改成 CDN 式单调（假设"离请求最近的未满载模型必最优"，即放弃部分同步与式 18 的排名逻辑），SG/OLAG 式贪心分配的 NTAG 损失在论文现实参数下 ≥5%——即论文宣称的关键差异真实可感；
  - 方法：同一仿真两套服务策略（真实非单调排序 vs 单调近似），其余全同，跑 SG 与简化在线策略对比 NTAG/MU；
  - 判据与证伪点：损失 <5% 则论文"CDN 模型在此失效"的核心动机在现实参数区不成立（证伪设计必要性，Fig.3 只是构造性例子）；损失大则首次量化"非单调性"的价值——顺带统计每模型更优上游替代数分布，检验脚注"≤6"的自洽性。
- **E-IDN3｜LLM 尺度平移可行性：权重级缓存的迁移流量墙（挂 T8，解析 + 本机模拟，tiny smoke 级）**
  - 假设 H3：目录从百 MB 级 CNN 换成 LLM 量化档（1B/3B/7B，单模型体积放大 1–2 个数量级〔V〕尺寸为公开常识、非论文数字），边缘预算 4–8 GB 下，任何 refresh period B 的设置都无法同时满足"NTAG 收敛"与"迁移流量 < 回程带宽 10%"——IDN 思想在 LLM 权重尺度撞上**迁移流量墙**，除非引入增量分发（LoRA 档位差）；
  - 方法：解析模型——收敛需要的分配变化次数 × 单次迁移字节 vs 带宽预算，用 E-IDN1 的仿真器换目录参数扫描；LoRA 变体作为"增量档位"缓解组对照；
  - 判据与证伪点：存在 B 使流量与 NTAG 双达标则 H3 证伪（IDN 直接平移可行）；LoRA 档位差使流量降一个数量级以上则"权重级缓存要按增量而非全量分发"成为可算结论——衔接 mooncake（KV 池）与 semantic-caching（答案池）构成三级缓存的容量-价值统一账本。
- **共同注记**：三个草案均为解析建模 + 本机 CPU 仿真级（无 GPU/远程算力依赖），符合运行边界约束；E-IDN1/2 的全部输入数字读自论文表 II 与 §VI 设定；E-IDN3 的 LLM 尺寸参数〔V〕跑通前需以公开模型卡核准；判据阈值（5%/10%）为预设工作假设〔V〕。
