# NegotiaToR：按需重配置光 DCN 的极简调度（SIGCOMM'24）

## 元信息

- **论文**：NegotiaToR: Towards A Simple Yet Effective On-demand Reconfigurable Datacenter Network
- **作者**：Cong Liang, Xiangli Song, …, Shizhen Zhao, Yong Cui（清华 + 华为 + 上交）
- **venue**：ACM SIGCOMM 2024（本库选取 sigcomm/2024 rank 170；本地 PDF：`data/venues/pdf/sigcomm/2024/0170-negotiator-towards-a-simple-yet-effective-on-demand-reconfig.pdf`；arXiv 2407.20045）
- **读法**：全文精读（本地 PDF 18 页逐页抽取通读；2026-10 补深：Matching 协议细节、两相 epoch 参数、评估与附录 A 数字均复核自原文）

## 一句话与向外行解释

**一句话**：光交换 DCN 里不做集中式流量感知调度，而是让 ToR 之间**用带内控制面互发"二值需求"**，分布式协商出不冲突的直连配对；incast 场景给了绕过调度等待的旁路——mice 流 FCT 比 traffic-oblivious 方案好 1–2 个数量级。

**外行版**：会议室（光路）要不停地重新分配给要谈话的两拨人。老办法要么"定时轮换座位"（不看需求，简单但经常空聊），要么"经理统一排表"（流量感知，但要收集所有人的聊天意愿、算得慢）。NegotiaToR 让每拨人**直接朝想聊的对象喊一嗓子**，大家按同一个规则自己配对，配不上的下轮再喊；特别急的小事（mice/incast）可以搭别人的便车先递纸条，不用等排座。

## 问题

1. 快速光交换无缓存 → 必须同步调度 + 重配置，动态流量（尤其 incast）下容错差；
2. traffic-oblivious（RotorNet/Opera/Sirius）简单可扩展但容量错配：重负载下 mice 流 FCT 崩、goodput 掉；
3. 已有 on-demand 方案复杂（集中式/全流量矩阵收集），实用化差。

## 设计（极简主义三件套）

1. **按需分布式调度**：ToR 间通过带内控制面交换调度消息，仅用**二值需求信息**（想/不想通信），运行 NegotiaToR Matching——分布式算出无冲突路径集；无需流量矩阵与集中器；
2. **网络栈协同**：调度与数据面流水线化（in-band pipelined scheduling）+ 单跳数据传输，压缩重配置开销进常态转发路径；
3. **incast 旁路**：预定义阶段的数据捎带（piggybacking）+ mice 流优先队列，让小流绕过调度延迟——incast 是分布式训练/参数拉取的致命场景；
4. 兼容主流扁平拓扑（论文评两种代表性 flat 拓扑：high port-count AWGR 的 parallel network 与 low port-count AWGR 的 thin-clos），容错见下方补深三（链路失败微观测评 §A.4）。

### 补深一：NegotiaToR Matching 三步协议（§3.2——消息类型/轮次/终止条件）

三步 REQUEST → GRANT → ACCEPT，消息各约 30B，借 predefined phase 的 all-to-all 时隙传递：

- **REQUEST（ToR 级，源→目的）**：每 ToR 为其余每个 ToR 维护一条 per-destination FIFO，查队列有无 pending 数据即得本地需求，有则向目的发请求。请求是 **ToR 级而非端口级**、**纯二值**（不含大小/流级信息），所有请求表达同等链路需求——这是后续极速分布式计算的前提简化。
- **GRANT（端口级，目的→源，消解多对一冲突）**：目的 ToR 用轮转环（借自 crossbar 端口调度 RRM 的思想）为本站每个端口挑一个请求：指针位置=最高优先源，顺时针递减；授出后指针转到下一源——等价"最久未授者优先"，保证公平防饿死。环结构按拓扑连通能力分化：parallel 拓扑一端口可收任意 ToR 数据，故**每 ToR 一个共享 GRANT 环**（跨端口共享调度态，公平性更好）；thin-clos 一端口只能收部分源，故**每端口一个独立小环**，只能在可达子集内挑选。
- **ACCEPT（端口级，源→目的，消解一对多冲突）**：一个端口可能同时收到多个目的的 grant，源 ToR 用**每端口一个 ACCEPT 轮转环**为每端口只接受一个 grant。
- **终止条件就是"固定三步"**：无迭代、无收敛判定——ACCEPT 后所有 ToR 本地即持有一组无冲突匹配；发送方直接读本地 accept 结果调可调激光器波长，**调度结果无需再分发**。复杂度分摊原则：每 ToR 只管自己的进出流量。
- **匹配效率有闭式下界**（§3.2.2）：n 个 ToR 各 m 口、请求均匀随机时，某端口收到的竞争 grant 数 X∼B(n−1, 1/n)，接受概率 E[1/(X+1)] = 1−(1−1/n)^n，随 n 增大单调降至 1−1/e ≈ **63%**；thin-clos 因连通受限竞争者更少、效率反而略高（附录 A.1 仿真复核：parallel n=128 实测 match ratio ≈0.634，thin-clos n=16 ≈0.644，与理论一致）。63% 的缺口用 **2× 链路加速**（上行:下行带宽 2:1，光交换惯用做法）补，而非迭代——论文实现了迭代版（1/3/5 轮）对照：每加一轮迭代调度延迟 +3 个 epoch，需求信息过期使 goodput 不升反降、FCT 全面变差（附录 A.2.1）。

### 补深二：两相 epoch 与带内流水线调度（§3.3——数据面流程）

- **predefined phase（控制面）**：若干等长短时隙按预定轮转给出 all-to-all 连通；网络重配置**只发生在此相**，时隙间插 guardband（默认 10ns）。N 个 S 口 ToR：parallel 拓扑用 S 台 N 口 AWGR 需 ⌈(N−1)/S⌉ 个时隙；thin-clos 用 W 口 AWGR（W ≥ ⌈N/S⌉）需 W 个时隙。评测配置（128 个 8 口 ToR）下两拓扑都是 16 时隙 ×60ns = 0.96μs，其中每时隙 = 10ns guardband + 50ns 传 30B 调度消息 + 595B 捎带数据载荷（100Gbps/端口下恰满）——"带内"的量化含义即控制消息与数据共用同一光路时隙。
- **scheduled phase（数据面）**：按本地匹配结果调波长，单跳直发；此相无重配置无 guardband，默认 30 时隙 ×90ns = 2.7μs（每时隙发一个含 10B 头的数据包）。整个 epoch 3.66μs，guardband 仅占 4.37%。数据路径：per-destination FIFO → per-port 队列 → 单跳直传，发到 epoch 结束或队列排空；固定按低端口号优先移包即可保序（§3.6.5）。
- **为什么要流水线**：REQUEST→GRANT→ACCEPT 严格前后依赖，每步要等上一步消息走完单向延迟（半 RTT）；若在一个 epoch 内跑完三轮 all-to-all，predefined phase 会长到使网络退化成 traffic-oblivious。解法：把一个调度过程的 request/grant/accept **摊到三个 epoch**（epoch n 同时跑 request_n、grant_{n−1}、accept_{n−2}），每 epoch 只需一轮 all-to-all。单向传播 2μs + 计算延迟 < 1 个 epoch（3.66μs）时，最小调度延迟 ≈ 2 个 epoch（约 7.3μs）；若时延更长，流水线自动拉宽到更多 epoch 而不破坏正确性。

### 补深三：incast 旁路的触发条件细节（§3.4）与容错机制（§3.6.1）

- **piggyback 的粒度与保证**：predefined phase 每次调度消息交换**恰好捎带一个小数据包**（载荷 595B），于是**每对 ToR 每 epoch 保底至少传一个包、与调度结果无关**——"绕过调度延迟"的确切含义：mice 流可在调度尚未完成时走 unscheduled 连接先行抵达。
- **REQUEST 阈值随之上移**：加 piggyback 后，请求触发条件从"队列非空"改为"积压数据 **> 3 个 piggyback 包**"。理由：调度延迟约 2–3 个 epoch，期间三个连续 predefined phase 已保底送走 3 包；不调阈值就会给快被捎带排空的 pair 白配直连、浪费带宽。这是旁路与主调度耦合的关键细节。
- **优先队列防队头阻塞**：大象流会占掉宝贵的 unscheduled 机会，故 ToR 内用 PIAS 式多级反馈队列（信息无关、不需预知流大小）让 mice 先走；评测配置三级：前 1KB 最高优先、次 9KB、其余最低。baseline 的 MLFQ 只在源端开（中间节点不适用）。
- **容错**：predefined phase 即使无调度消息也强制发 **dummy 消息**——区分"链路失效"与"无流量"，并捎带反向是否收到比特的反馈与端口信息，从而**分别定位 egress/ingress 故障**；检出后告警运维并全网广播、把故障链路排除出调度。parallel 拓扑还周期性轮换 predefined phase 的轮转规则，让同一对 ToR 的调度消息轮流走不同链路；thin-clos 则靠中间 ToR 中继调度消息与数据。丢包恢复交给上层 TCP 重传。

## 评估（要点与实测数字）

- **设置**（§4.1）：YAPS 包级仿真，128 个 8 口 ToR（每 ToR 下主机聚合 400Gbps；上行 2× 加速 = 8×100Gbps）；parallel 用 8 台 128 口 AWGR，thin-clos 用 64 台 16 口 AWGR；ToR 间单向传播 2μs。负载取自 Meta Hadoop trace（60% 流 <1KB、>80% 字节来自 >100KB 大象流），Poisson 到达、均匀随机收发，负载 10%–100%；mice 定义 <10KB，指标为 99p mice FCT + 归一化 goodput（以 400Gbps 为 1），仿真 30ms 真实时长。baseline 为按 Sirius 复现的 traffic-oblivious（Sirius 本为 thin-clos 设计、其轮转+中继在 parallel 上无增益、两拓扑表现相同，故只展示 thin-clos 一条线）。
- **旁路消融**（Table 2，100% 负载，mice FCT 以 epoch 计，99p/均值）：parallel 无优化 732.4/42.1 → 只 PB 418.5/19.9 → 只 PQ 21.0/5.7 → PB+PQ **6.0/1.6**；thin-clos 1216.4/75.0 → 847.9/45.3 → 26.4/5.7 → **6.5/1.6**。PB+PQ 后均值 1.6 个 epoch，**低于 ~2 epoch 的调度延迟本身**；CDF 上 >80% mice 流在 2 个 epoch 内完成（即多数完全绕过调度），两拓扑小 FCT 段完全重合（predefined phase 连通相同）。
- **主结果**（Fig 9 + 附录 Table 3/4 的 base 列）：99p mice FCT 在全部负载、两种拓扑上比 traffic-oblivious 好 **1–2 个数量级**（PQ 开启时恒成立；关 PQ 在轻载仍显著）。绝对值：parallel 99p mice FCT 15.3μs@10% 负载 → 22.0μs@100%；thin-clos 13.2μs → 23.8μs；归一化 goodput 9.1%→89.0%（parallel）/ 9.1%→85.6%（thin-clos）。goodput 交叉规律：轻载下 traffic-oblivious 靠空链路中继也能拿到高 goodput；重载下中继流量翻倍挤占接收端带宽而崩，NegotiaToR 反超。thin-clos 全程略低于 parallel（连通受限，流完成期链路利用率下滑）。
- **incast / all-to-all 微基准**（Fig 7）：incast 完成时间对 1–50 的并发度基本持平（两拓扑重合），traffic-oblivious 随度数显著增长；all-to-all 等大流下 NegotiaToR 吃满 2× 加速，parallel 好于 thin-clos（前者链路维持更高利用率），traffic-oblivious 被中继流量淹没。
- **容错实测**（§4.3）：1% 链路同时失效 → 带宽利用率降至 98.9%；10% → 75.3%；修复后回到失效前水平。注意损失对失效比例**超线性**（10× 失效换 22× 损失）——单条链路承载聚合流量，且 A.4 微观显示：当某对 ToR 恰好依赖失效链路传调度消息时，该 epoch 带宽占用直接归零（收不到 grant 就不发数据）。
- **负结果台账**（§3.5 + 附录 A.2 五小节，罕见的自觉留档）：①迭代匹配——goodput 恒 ≤ 非迭代 2× 加速版、FCT 一致更差；②traffic-aware selective relay——thin-clos 100% 负载 goodput 85.6%→86.8% 仅 +1.2pp，不值中继的复杂度；③带大小的请求——100% 负载 99p FCT 22.0→44.2μs 反而劣化；④带 HoL 等待延迟的请求——仅 100% 负载降 29.9% 至 15.5μs，其余负载近零收益；⑤有状态调度——差异可忽略。另将 ProjecToR 算法移植对照：99p FCT 54.4μs、goodput 84.7%，全面劣于 NegotiaToR。
- **参数与负载稳健性**：重配置延迟 10–100ns 扫描结论不变（Fig 8，scheduled phase 相应加长控开销）；predefined 时隙 20–120ns、scheduled 相 10–500 时隙扫描性能变化小（Fig 12）；去掉 2× 加速结论仍成立（Fig 11）；Hadoop 混 2% incast、web search（>80% 流 >10KB）、Google DC（>80% 流 <1KB）三种负载下优势一致（Fig 13）。

## 批判性评估（Reviewer#2 视角）

1. **仿真为主**：光学重配置的端到端时延（§3.6.3 有讨论）在真实器件抖动下的方差未实测——补深后可精确化：论文已做 10–100ns 重配置延迟的确定性扫描（Fig 8 结论稳健），真正缺的是真实 CDR/波长调谐抖动的**分布**影响与光器件失效模式的实物验证；
2. **二值需求的表达力上限**：重度不均衡（少数大象统治容量）时 binary 信息丢失权重，matching 可能次优；论文的 selective relay（§A.2.2）被否掉，但大象流的补丁仍是开放位；
3. **调度消息本身占带内带宽**：控制面流水线的开销随 ToR 数增长的趋势未给出 scaling 定律（predefined 时隙数 = ⌈(N−1)/S⌉ 随 N 线性涨，epoch 占比如何演化论文未答）；
4. **与电分组网的关系**：实际部署是光+电混合（below-ToR §3.6.5），两层间流的归属决策未深入——恰好是与 CC（TOPICS T2）联合的接口；
5. **容错的隐性代价**（补深新增）：A.4 微观观察显示调度消息丢失会使整个 epoch 零带宽——轮换轮转规则只是缓解而非消除；且 10% 失效掉 24.7 个百分点带宽的超线性放大，意味着故障影响与链路数不成比例，生产环境的大故障域下的行为仍是未知数。

## 与知识库关联

- **拓扑主线**：[bst-sigcomm26.md](bst-sigcomm26.md)（电的拓扑创新）↔ 光交换路线的调度问题；RotorNet 谱系（traffic-oblivious）→ **NegotiaToR 是"按需"阵营的极简代表**；与 [dragonfly-ultra-sigcomm26ws.md](dragonfly-ultra-sigcomm26ws.md) 同属"拓扑×流量"联合设计。
- **调度域（TOPICS T7）**：分布式 matching 的思路与 HTLC/gossip 的局部协商同构。
- **incast 旁路**：与 TOPICS T2 拥塞控制里的 incast 缓解（DCQCN 谱系）互补——一个调路、一个调窗。
- **"网内边界参与"双子星（互指 [sidekick-nsdi24.md](sidekick-nsdi24.md)）**：两篇同属"网内设备在不破坏端到端语义下的边界参与"——NegotiaToR 的 ToR 只在带内控制面互发二值需求、数据单跳直传，可靠性/重排序交给上层 TCP（§3.6.5 明言丢包靠上层重传）；Sidekick 的中间盒只在旁边发 UDP 助手包，base 连接线上字节一字不动、可靠性只认端到端 ACK。两者还共享"最小信息表示"哲学：二值需求 vs 幂和 quACK，同为信息受限下的最小充分表示；piggyback 保底时隙 vs sidecar 侧流，同为参与方开辟的不触碰主语义的专用通道。一个在 DCN 光网做控制面协商，一个在 WAN 加密路径做侧信道辅助——同一设计公理的两个域实例。

## snowball 待读清单

- RotorNet (Mellette'17) / Opera / Sirius (Ballani'20)——被对照的 traffic-oblivious 三代；
- ProjecToR (Ghobadi'16)——同为 request-grant 式按需光调度（per-port 粒度 + 等待延迟测速定优先级），附录 A.2.5 移植对照全面劣于 NegotiaToR（100% 负载 99p FCT 54.4μs vs 22.0μs），是"极简设计"论证的最佳反衬；
- Sirius 的_runtime 论文（Google 光 DCN 生产化）与 Gemini/OPSquare 的混合调度；
- 2023-24 快速光开关器件综述（论文引 Shi'19/Clark 系列）——重配置延迟参数的现实区间。

## 实验扩展设计（挂 labs，E 级草案）

**E-NT1 二值 matching vs 全信息调度的差距刻画**（stdlib 离散仿真）
- 合成 Zipf 流量矩阵，实现 NegotiaToR Matching 与贪心全信息配对两版，扫偏斜度：量 goodput 差与 mice FCT 差随 skew 的曲线；
- 判据：找出 binary 信息损失的"翻转点"（skew 超过某阈值差距 >15% 即证伪"极简无代价"）。
**E-NT2 重配置延迟敏感性**：扫 reconfig delay {10μs…10ms} × epoch 长度，复现"1–2 个数量级"优势的成立区间——把论文结论参数化（回应 Reviewer#2 第 1 条）。
**E-NT3（远期）光调度 × 拥塞控制联合**：below-ToR 电网用 DCQCN 类 CC、光层用 NegotiaToR，两层争流时的策略交互仿真——挂 T2×T7 交叉。
