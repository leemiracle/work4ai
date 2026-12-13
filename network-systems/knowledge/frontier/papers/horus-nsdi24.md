# Horus：数据中心级网内微秒任务调度器（NSDI'24）— 精读笔记

## 元信息

- **论文**：Horus: Granular In-Network Task Scheduler for Cloud Datacenters
- **作者**：Parham Yassini*（Simon Fraser University）、Khaled Diab*（Hewlett Packard Labs，共同一作）、Saeed Zangeneh、Mohamed Hefeeda（SFU）
- **venue**：USENIX NSDI 2024（21st，Santa Clara，2024-04-16~18）；自述"文献中首个数据中心级（datacenter-wide）in-network 任务调度系统"
- **本地 PDF**：`data/venues/pdf/nsdi/2024/0231-horus-granular-in-network-task-scheduler-for-cloud-datacente.pdf`（23 页；pypdf 抽取约 116K 字符，正文/附录/伪代码均完整可读，图内数字以正文叙述口径为准）
- **artifacts**：开源（论文引 [3] 指向 SFU NMSL 实验室主页）；P4 调度器（仅用 ingress pipeline）+ Golang 控制器（~6K LoC）+ DPDK C API + ~100 行 C agent
- **读法**：全文通读——§1 动机、§2 RS-LB vs JSQ 动机模拟、§3 设计（策略/数据结构/状态分发/部署）、§4 Tofino 测试床、§5 大规模模拟、附录 A（伪代码/定点均值/故障/开销分析）与 B/C（补充结果）
- **定位**：granular computing（微秒任务）愿景在**网络层**的落地样本——调度决策下沉到交换机数据面、全数据中心规模

## 一句话与向外行解释

**一句话**：把微秒级短任务的"派活"决策从软件调度器搬进可编程交换机的数据面——用"有空闲工人就直接派 + 没空闲就随机抽两人选较闲者（power-of-2）"两情形策略逼近理论最优的 JSQ，靠 idleNodes 数据结构、load/drift 分解的 lazy state update、pod 内状态局部化三件工程发明，让调度在 leaf-spine 全数据中心规模上线速执行、不缓存任务、状态开销 <0.15 报文/任务。

**外行版**：快递站每秒来几十万张瞬间完成的小单子，请一个总调度员逐张分派根本来不及（光走过去问一句的工夫单子早做完了）。Horus 的办法是把"派单"嵌进所有分拣传送带的交叉口（交换机芯片）：哪条产线有空闲工人，传送带自己就知道，包裹路过时当场改写收件地址直接送达；没有空闲时就随机问两条产线的排队长度，把活派给短的那条——数学上这种"随机抽二选一"已接近全知全能的最优分派，而代价小到能在芯片里跑。

## 问题

1. **微秒任务 + 尾部敏感**：granular computing 愿景（HotOS'19）下交互式应用（KV store、微服务、NFV、web search）拆成 10s–100s µs 短任务，跨 100s–1000s 核并行；应用性能由最慢任务决定，须最小化尾部（99%）响应时间并支撑高调度吞吐。规模换算：20K 任务、均值 100µs 执行 → 每秒 2 亿次调度决策 + 同量级状态更新报文——软件调度器（Borg/Twine/Atoll；Sparrow 类 probe 至少 2 RTT）的时延有时比任务执行本身还长。
2. **现有 in-network 调度器只到单机架**：RackSched（OSDI'20）等止步 rack 内；而 Facebook 实测显示时延敏感应用流量多数**非 rack-local**，容错域也要求跨机架执行。"负载均衡器 + 机架调度器"的朴素组合（RS-LB）不行——LB 按哈希 oblivious 于工人队列，任务执行时长差异大时尾部爆炸：动机模拟（27,648 服务器）中 RS-LB 在负载 >50% 后尾部急升，理想 JSQ 到 ~90% 负载仍低（Fig.2）。
3. **JSQ 不可实现**：理论最优的 Join-Shortest-Queue 需知道所有服务器队列长度——探测要 1 RTT、被动更新异步滞后，等选出最闲者时局面已变；且引发 **task herding**（最闲者被持续派发直至更新到达，突发挤爆单节点）。
4. **可编程交换机的编程模型约束**：每 stage 只能原子访问一个内存位置、stage 数有限、无浮点——"读全表取最小"与"同包二次访问同一内存块"都做不了，必须发明新数据结构。

## 设计（四件套）

**1. 双时间尺度分解与架构**（核心 insight：派任务须 µs 级、追负载只须 ms 级）
- 调度拆成"策略执行"与"负载跟踪聚合"两个独立优化的组件，全部下放交换机数据面；leaf/spine 跑同一套调度程序与数据结构（无拓扑假设，以 leaf-spine 为例，core 不跑）。
- 集中式 controller 只管编址/分组/故障（假定 Paxos 复制）；把 leaf 调度器按 pod（32–64 机架）分成不相交组、每组挂一个 spine 成逻辑树——**状态局部化在 pod 内**（P3），spine-leaf 间报文只走一跳。
- 服务器上 agent（~100 行 C）不参与决策，只在任务完成后把 qLen 捎带回回复包头部。Horus 自定义 layer-4 头（type/poolID/srcID/qLen/taskID/dstID，共 **11 字节**），taskID = 应用 ID（路径名哈希+随机数）拼接 32 位单调序列号。
- 工作流：任务包发 anycast IP → 按**每 pod 工人数加权随机**选 spine（防 worker 分布不均）→ spine 选 leaf → leaf 选 worker，递归两级；完成后回复包反向捎带负载更新。

**2. 两情形策略 + idleNodes 数据结构**
- 有空闲节点 → 直接派（零排队、轻负载下响应时间低且恒定）；全忙 → power-of-2（随机抽两节点选负载小者；随机化天然防 herding——对执行时间极短、更新滞后的 granular 任务尤为关键）。
- 空闲跟踪三件：idleList（节点 ID 数组）+ 指针 p（首个非空闲项）+ idleIndex（反向索引），不变式"空闲节点连续存于表顶"：add 仅 3 个处理 stage（原子 read-modify-write 更新 p）。
- leaf 派单即弹出 idleList[p-1]（worker 即将不空闲）；spine 的节点是整个 rack，**不弹出**、等 leaf 显式 idleRemove——代价是留下一个 herding 缺口（见批判节）。
- 任意位置删除 = 与表尾空闲节点交换，因"同包不可二访同内存块"须两遍（resubmit）完成；用单内存位置逻辑锁防 resubmit 包重排序竞态（抢锁失败即丢、来新任务后重发）。

**3. lazy state update（load/drift 分解）**
- 真实队列 q_m = l_m（loadList 存的负载）+ d_m（driftList 存的漂移 = 已派出未反映进 loadList 的任务数）。重提交刷新的**必要条件**：d_m > (l_n−l_m)+d_n。
- 实现用更宽松的 d_m > (l_n−l_m)（省略 d_n，因原子性约束），仍保证选中两样本中较闲者，代价是少量多余重提交。
- busy 路径 6 个 stage：两份 loadList 副本（stage1/2 各读一个随机样本）→ stage3 比较求差 → stage4 查 drift 判定 → 转发或带真实 q 值 resubmit；resubmit 遍历里更新 loadList 并清零 drift。

**4. 状态分发与部署选项**
- worker→leaf：回复包捎带（零额外消息）；leaf→spine 只发两类——idleAdd/idleRemove（事件式）+ 机架平均负载（**聚合更新**：均值变化 ≥1 才发，因 1 是影响决策的最小整数变化）。
- 交换机无浮点，均值用 16.16 定点增量近似：controller 为每 pool 预算加法因子 1/w 下发（如 8 工人 = 0x00002000），leaf 按 poolID 查表加减。
- 多包任务用连接表保 task-worker 亲和（hash(poolID,taskID)→nodeID，超时 10s of ms 清除）——仅多包任务有此状态，单包 granular 任务零 per-task 状态。
- 渐进部署三档：部分可编程 spine 也行（controller 只用可编程的）；leaf 用内核旁路软件实现（Maglev 式，µs 级、额外时延确定且有界）；全软件版（leaf 软件 + spine 功能并入数据中心 LB）。

## 评估（只写读到的数字）

**测试床**：1 台 3.2 Tbps Intel Tofino（双流水线：1 真 spine + 4 仿真 leaf，逻辑 100G 互联）；7 台服务器 10G 接入（82599ES NIC）；worker 用改造版 Shinjuku 派发、每 worker 一核。负载两类：
- RocksDB 真任务：GET（60 对象，中位 40µs）/ SCAN（5K 对象，中位 650µs），离散度一个数量级；50-50（≈YCSB-A）与 90-10（≈Facebook USR）两种混合。
- TPC-C 合成（按 [32] profile）：5 类任务 21.6–378µs、占比 44/4/44/4/4%、离散度 1X–17.5X；服务时间相对 profile 模型**有缩放**以便客户端高速率生成（论文自注）。
- 到达为 Poisson（制造突发）；调度器对服务时间/负载/到达分布零先验。

**核心结果**：
- 单机架 vs RackSched：RocksDB 50-50、80 KRPS 下尾部响应时间最多降 **75%**——Horus 显式跟踪空闲 worker 且派单即更新负载，比 RackSched 靠完成回复更新更实时。
- 多机架 vs 两扩展（RS-LB = 随机 LB + 机架内 RS；RS-H = spine/leaf 两级 RS）：Uniform 50-50 下 80 KRPS 尾部较 RS-H 最多降 50%（RS-LB 支撑不到该负载）；目标尾部 2ms 时吞吐 80 vs 25（RS-LB）/40（RS-H）KRPS = **3.2X / 2X**。Skewed 50-50 维持 125 KRPS = 比 RS-H 高 60%、比 RS-LB 高 400%（附录 Fig.14b）。
- 开销：spine+leaf 合计调度时延 <**1.6 µs**（全部任务，硬件时间戳）；重提交任务占比最大 38%（Uniform）/13%（Skewed）——朴素方案会 100%；负载更新消息率最高负载下 <**0.15 条/任务**（先前工作 ≥1）。
- 动态性：加减客户端（30→90 KRPS）尾部随速率下降快速回落；加服务器 1–2 秒内生效（尾部降至 1,416/1,644 µs）；65 KRPS 下失败一个 leaf：1,444 任务失败（占当秒提交 2%），补一个 leaf 后 2 秒内恢复。
- 大规模模拟：Clos 拓扑 1,152 leaf × 24 服务器 × 32 核 = **27,648 服务器**、1,152 spine、1K 个 worker pool（指数分布 min 50/max 20K/mean 685，共 685K worker）；单跳 5µs、丢包 1e-3%。负载 Exp(100µs)/Bimodal(50,500)/Trimodal(50,500,5000)。
  - 单机架：接近理想 JSQ（零时延更新假想交换机），显著优于 RS；
  - 多机架：中等负载尾部最多降 **3X**；任务时长离散度越高增益越大（Trimodal > Bimodal > Exp）；队列不平衡（max/avg，每 50µs 采样）显著低于 RS-H/RS-LB；
  - 鲁棒性：单跳时延 10µs（真实均值 2 倍）仍低尾部，50–100µs 不现实高时延下陈旧更新开始伤性能；丢包 0.1%（正常的 10 倍）无显著影响（重传 idleAdd/Remove，消息率仅 +15%）；spine 故障最坏 r=10 时平均 306（最大 624）条控制消息、平均 <0.1% 任务中止；worker 分布方差 140 时尾部较两扩展最多降 94%/99%（原文此处写作 RS-R，疑为 RS-LB 笔误〔V〕）。
- 内存：W=10,000 worker 均匀分布 R=10 机架：spine ≤120 B、leaf ~1000 B（Tofino 有数百 MB）；**状态量与任务速率无关**（零排队设计的直接收益），只随应用数/worker 数增长。

## 批判性评估（Reviewer#2 视角）

- **基线陈旧且自构**：唯一实验基线 RackSched 是 2020 年系统；RS-H/RS-LB 两个"自然扩展"由作者构造（fairness 处理见 §4.1/§5.2——如为对比让 leaf 每任务后立即上报状态），无 2022–2023 年对照（Falcon 仅 related work 提及）；"outperforms across all metrics"的对照面偏窄。
- **测试床与数据中心的鸿沟**：物理上 1 台 Tofino（4 个 leaf 在同芯片流水线上仿真）+ 7 台 10G 旧 NIC 服务器、32–48 worker；数据中心级结论全依赖自写模拟器；模拟中 JSQ 是"零时延状态更新"的假想交换机，"接近 JSQ"只在模拟世界成立。
- **负载模型单一**：全程 Poisson 到达 + 三种给定分布，无真实生产 trace 回放；worker 端 FCFS、单核假设把机内调度（Shinjuku 的抢占等）排除在评估外；heavy-tail（对数正态等）与相关突发下 idle 追踪抖动（idleAdd/Remove 风暴）未测——丢包实验中 idle 消息率 +15% 已露苗头。
- **spine 空闲 rack 不弹出的 herding 缺口**：spine 派单后保留 idle rack 直到显式 idleRemove；机架只剩 1 个空闲 worker 时，idleRemove 往返期间后续任务仍涌向该 rack。论文以"rack 通常多空闲 worker"论证，未量化该边界情形；rack 粒度均值负载（定点近似）也掩盖 rack 内不平衡。

## 与知识库关联

- **[cassini-nsdi24.md](cassini-nsdi24.md)**：调度层次两极——Cassini 在**主机侧**做分钟级作业的放置+相位编排（不动网络），Horus 在**网内侧**做微秒级任务的逐包派发（不动主机）；合并覆盖"job→task→packet"调度粒度谱系，且都以"机制内嵌、策略可换"换部署可行性。
- **[credence-nsdi24.md](credence-nsdi24.md) / [reverie-nsdi24.md](reverie-nsdi24.md)**：同届 NSDI"交换机资源管理"家族——Credence/Reverie 管交换机的**缓冲**（共享内存准入/分配），Horus 借交换机管**集群的计算**（worker 队列视图）；三者共用同一约束语言（每 stage 一次内存访问、无浮点、有界时延），是"可编程数据面能承载什么"的三块试金石。
- **[llm-sched-optimal-sigmetrics25.md](llm-sched-optimal-sigmetrics25.md)**：调度理论的端侧对照——那边证明排队论最优 RAD 并工程化逼近，这边逼近 JSQ/power-of-2（Mitzenmacher 谱系）；共同主题是"理论最优不可实现时，选哪个可实现的近似、近似到什么程度可证"。Horus 的 drift 必要条件推导是硬件约束下近似决策的小型范例。
- **TOPICS T4**（Unix 设计哲学：机制/策略分离）：数据面只提供最小机制（空闲跟踪、双样本比较、drift 检查），策略语义（idle-first + Po2）与控制器逻辑（分组/故障）分离可替换；lazy state update 本质是"用可控的陈旧性换机制的简单性"。
- **TOPICS T7**（分布式资源组织谱系，用法同 [spin-infocom25.md](spin-infocom25.md)/cassini 的 T7 条目）：P3 状态局部化 = 分布式系统 locality 原则的当代重演；anycast + 加权随机 spine 选择 = 无协调请求路由；task herding 与逻辑锁 = 陈旧视图与并发控制的经典命题在 µs 尺度的重演。

## snowball 待读清单

1. **RackSched（OSDI'20，Zhu et al.）**：唯一被比较的 SOTA——不回读无法校准"Horus 增量 vs RackSched 本体"的贡献切分，也才能判断 RS-H/RS-LB 扩展是否公平。
2. **Granular Computing（HotOS'19，Lee & Ousterhout）**：Horus 明言要实现的目标愿景——任务时长假设（10s–100s µs）与应用画像均出自此文，须核原始论证。
3. **Shinjuku（NSDI'19）/ ZygOS（SOSP'17）**：Horus 直接改造 Shinjuku 做机内派发——机内抢占调度与网间任务派发的接口边界（每 worker 一核 bypass 了多少 Shinjuku 机制？）值得回读。
4. **Mitzenmacher, The power of two choices（TPDS'01）**：busy 情形策略的理论根基，含 herding/随机化的原始分析。
5. **Falcon（EuroP4'20）与 Sparrow（SOSP'13）**：网内调度与采样式调度的两条前置线（Falcon 是 related work 点名的 in-network 家族；Sparrow 的 power-of-d probe 是 Horus 随机采样策略的软件先祖）。

## 实验扩展设计（挂 labs，E 级草案；挂 T7-p2p-labs / T4-unix-philosophy-labs）

- **E1 heavy-tail 负载下的 JSQ 逼近差距**（纯离散事件模拟，零硬件）：
  - 假设 **H1**：任务时长达对数正态重尾（CV≥10）+ 相关突发（非 Poisson）时，Horus 相对理想 JSQ 的差距显著大于论文三种分布下的差距——idle 状态高频翻转使 idleAdd/Remove 开销上升、drift 阈值频繁误触发重提交；
  - 方法：复刻 §5.1 模拟设定（27,648 服务器、指数 pool 分布、5µs 单跳），替换服务时间分布与到达过程，扫负载画尾部响应时间/队列不平衡/重提交率三条曲线，对照组为理想 JSQ 与 power-of-2-only；
  - 判据/证伪：若重尾下 Horus 仍稳定逼近 JSQ（差距 <2X）且消息率不失控，则"两情形策略普适"成立；若 idle 消息率随 CV 超线性增长，则适用边界须写明"低翻转负载"。
- **E2 spine 空闲 rack 保留策略的 herding 量化**（bmv2 软件交换机或模拟）：
  - 假设 **H2**：机架空闲 worker 数为 1–2 时，spine 派单不弹出 idle rack 的设计在 idleRemove 往返时延内造成任务堆积，尾部响应时间相对"立即弹出"变体恶化；
  - 方法：构造 N 机架、控制单机架空闲 worker 数 ∈{1,2,4,8} 与 RTT ∈{5,50}µs 的网格，突发到达下测每 rack 任务偏斜度（max/avg）与尾部；
  - 判据/证伪：若偏斜度与空闲数≥2 时无显著差异，则 herding 缺口论不成立（rack 内多 worker 天然吸收）；若恶化随 RTT 增大，则高时延场景需要"弹出阈值"补丁——一个可写的 follow-up 机制。
- **E3 增益归因分解：idle 跟踪 vs drift 精度**（模拟消融）：
  - 假设 **H3**：论文 Fig.17 只分解了两情形贡献，未分离"派单即更新（drift 机制）"与"完成回复更新"的增益——高负载（>80%、几乎无空闲）下增益主要来自 drift 精度而非 idle 跟踪；
  - 方法：四变体对照——完整 Horus / 仅 idle+随机 / power-of-2（DU，RackSched 式延迟更新）/ power-of-2（drift 更新无 idle），负载 50–99% 扫描，测尾部与队列不平衡；
  - 判据/证伪：若高负载区 drift 变体追平完整版，则 idle 跟踪是中低负载专属机制，持续高载集群的收益预期须下调；若两机制增益在 >80% 负载区都消失（收敛于纯 power-of-2），则 Horus 价值区间应标注为"存在空闲余量的负载段"。
