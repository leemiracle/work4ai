# Quicksand：用细粒度计算收割搁浅的数据中心资源（NSDI'25）— 精读笔记

## 元信息

- **论文**：Quicksand: Harnessing Stranded Datacenter Resources with Granular Computing
- **作者**：Zhenyuan Ruan、Kaiyan Fan、Adam Belay（MIT CSAIL）、Shihang Li、Malte Schwarzkopf（Brown）、Seo Jin Park（USC）、Marcos K. Aguilera（VMware Research by Broadcom）
- **venue**：USENIX NSDI 2025（第 22 届，2025-04，Philadelphia；论文集 pp.147–165）；开源代码：[NSDI25-Quicksand/Quicksand](https://github.com/NSDI25-Quicksand/Quicksand)
- **本地 PDF**：`data/venues/pdf/nsdi/2025/0236-quicksand-harnessing-stranded-datacenter-resources-with-gran.pdf`（20 页；pypdf 抽取约 93K 字符，段落质量良好——全文深度精读，非摘要级；图内数字以正文与图注叙述口径为准）
- **读法**：全文通读——Abstract/§1 动机、§2 Alibaba trace 测量、§3 概览、§4 设计（库/auto-sharding/proclet 三层）、§5 实现、§6 四应用、§7 评估、§8 局限、附录 A（compute intensity 敏感性与 API）
- **谱系定位**：一作 Ruan 即 Nu（NSDI'23，微秒级资源可互换）的一作——Quicksand 是 Nu 的直接后继：保留快速迁移底座，补上"按资源类型解耦 + 免手动分解"两块短板

## 一句话与向外行解释

**一句话**：机器上"CPU 有富余但内存满了"（或反过来）时，剩余资源被**搁浅**（stranded）——Quicksand 把应用拆成只主要消耗**单一资源**的细粒度单元（compute/memory **resource proclet**），在毫秒内 split/merge/migrate 它们，让计算流到有闲置 CPU 的机器、数据流到有闲置内存的机器，同时用 C++ STL/MapReduce 式高层库把分解细节从程序员手里拿走。

**外行版**：一排工位，有的座位空着人手不够、有的桌子空着地方不够，而每件活儿都被钉死在"一个人配一张桌"的整体上，谁也塞不进剩余的空位。Quicksand 的办法：把活儿拆成"纯人手"和"纯桌面"两种零件，人手搬去缺人的工位、材料堆去有空桌的工位，中间用传送带（数据中心网络）送料；零件太大搬不动就再拆、太小管理贵就合并——全程自动，工人只管按老办法写工单（熟悉的容器和 MapReduce 接口）。

论文自述三个关键想法：①resource proclet 按资源类型独立调度（跨机经 400GbE 级网络 RPC 通信 + 预取藏时延）；②用 split/merge 把 proclet 尺寸维持在"可毫秒迁移"的甜点区（太大迁移慢、太小则通信与元数据开销占主导）；③高层库内部完成分解，用语义信息保局部性。

## 问题

1. **资源搁浅的双重根源**（§2.1，Alibaba trace 实测，Fig.1）：
   - ①在线服务为扛突发而**超配**——即使峰值负载（t=540k s）机器平均仍有 **56% idle CPU、10% idle memory**；Alibaba 虽已 overcommit 仍吃不掉这部分，因为闲置量难预测且随时间波动；
   - ②即使假设完美预测未来 + 理想 bin-packing（idealized pack：迭代地用与 trace 中批任务平均资源需求/执行时长相同的任务填满每台机器），峰值时仍剩 **14% idle CPU、3% idle memory**，且点簇贴着坐标轴分布（一种资源富余、另一种稀缺）——批任务与机器的 **CPU:内存需求比错配**是结构性余量；
   - 旁证：Microsoft Azure 报告高达 **30% 搁浅内存**，Google 用 best-effort 任务填闲余算力却常 OOM。
2. **内存分离（disaggregation）路线的两难**（§2.2）：透明 paging 让程序员失去本地/远程的控制权，低 compute intensity 负载被远程访问拖垮——Hermit 在 web 服务上只拿到非分离吞吐的 **9%–11%**；且内存分离只池化内存、**救不了搁浅的 CPU**；生产因此只敢把最冷页放到远端（Google 远存实践）。
3. **细粒度编程（granular computing）路线的两难**（§2.3）：Nu 类系统的可迁移单元**捆绑 CPU 与内存**，迁移得再快也解不了搁浅；且要求开发者**手动分解**应用并维护粒度——初始粒度选错、或单元随内存增长变胖（migration 慢、负载失衡）都是常态而非例外。
4. **反应速度是被遗漏的维度**：搁浅资源可能只存在毫秒级（如共享 GPU 的突发空窗），Slicer/Shard Manager 类自动分片系统反应时间在分钟级、shard 尺度大，接不住短命余量；Spark/MapReduce 等分析框架粒度与时标同样粗且耦合资源。

## 设计（四件套）

1. **Resource proclet——按功能定义的单资源抽象**（§4.4）：
   - compute proclet 承载线程：lambda API，`MakeCompProc(Fn)` 或 `MakeCompProc(Range, Fn)`——range 版在 split 时对半切区间、新 proclet 接管另一半；可创建子 proclet 并等待完成，但**不能直接读别的 proclet 的内存**，共享结果必须经 memory proclet；
   - memory proclet 承载几 MB 堆：`Read/Write`（含异步版），`Read` 返回元素拷贝（因为可能远程）；`Seal()` 封存为只读后，runtime 可利用高层抽象提供的语义预测访问模式、后台预取后续元素，**把远程访问时延藏进流水**；
   - hybrid proclet：不得直接创建，只能对 memory proclet 显式 `Hybridize` 提升（`Offload` 把 lambda ship 到数据处）、`Dehybridize` 降级——API 刻意设卡，因为它牺牲放置自由度换局部性；
   - 实测资源画像（Fig.19）：compute proclet CPU:内存比 **0.1–10 core/MiB**、memory proclet **0.0001–0.001**（差 4–5 个数量级）——"按功能定义"确实等价于"按资源类型解耦"；runtime 监控越界则告警。
2. **高层库——熟悉接口换采纳率**（§4.2）：
   - sharded data structure：C++ STL 风格（`emplace_back`/迭代器/`seal`），按结构特定键分片（vector 按索引区间、map 按键区间）；用户可用 `ShardedDS<VectorShard<T>>` 模板包一个 `std::vector` 自造新结构——只需实现 `Split/Merge`；
   - batch computing：`ForAll/Map/Reduce` + 可插拔 scaling policy；`MinimizeQueue` 每 **2 ms** 查输出队列长度，低于阈值加 compute proclet，否则按队列收缩率比例调整——生产速率对齐消费速率；
   - service：stateless 用请求内随机 64 位数当分片键均匀散开；stateful 用 per-client/session ID 做粘性路由；CPU 利用率超一核即分裂、 winding down 即合并。
3. **Auto-sharding 层——粒度的自动维护**（§4.3）：`AutoSharder` 维护"分片键区间 → proclet"映射（中央 mapping proclet + 客户端缓存；缓存过期时 shard 拒收、回中央重取重试——**一致性靠拒绝而非失效广播**），`Route` 把 lambda 派发给正确 shard 并按 `ShouldSplit/ShouldMerge` 调用 shard 各自的 `Split/Merge`（ShardedMap 对半切键区间并选择性搬 KV、ShardedQueue 只在尾部裂出空 proclet、排序分区用 quickselect 均分）。快 proclet 先完成时反应式细分在跑的 proclet——**straggler 自动缓解是分片机制的免费副产品**。
4. **运行时——Nu 之上的 10k 行 C++**（§5）：借用线程调度器与 slab allocator 信息精确监控每 proclet 资源用量（开销 <1%）；中央 controller 收集各机用量与闲置做放置/迁移决策；split/merge 用 **RCU 锁**（读侧零开销、同步开销移到不频繁的写事件）；映射变更写 append-only log；小对象 mutation 本地攒批后用大网络包 flush，并支持并发 flush/并发预取以贴合应用生产速率。

## 评估（只写读到的数字）

- **测试床**：8 台 Xeon E5-2680 v4 / 64GB / **100 GbE** / Linux 5.10，1 台跑 controller。四应用移植成本（Fig.8）：ML 训练流水线 21/307 LoC（1 天）、Social Network 98/1800 LoC（2 天，原版 6.8k LoC 压到 1.8k）、排序 22/98 LoC、视频编码改 203/6083 LoC（4 天）——移植存量应用只动 **3%–5%** 代码。
- **搁浅资源利用**（§7.1，78 CPU/36 GiB 六机的三种不平衡切分 + 理想均衡对照）：ML 流水线理想 26k img/s，Quicksand 在不平衡设置下吞吐**相当**（脚注：甚至最多高 10%，系 LLC 争用更轻的假象）；Hermit 理想下为 Quicksand 的 92%，mem-unbalanced 下 83%，CPU-unbalanced/both 下被 Quicksand 超 **2×**；Nu 在不平衡下被超 **2–4×**。Social Network（低 compute intensity）：理想 810k ops/s（auto-sharding 层 ≈6% 开销），不平衡下 Quicksand 拿到理想的 **40%–84%**，Nu 打平，Hermit 只有 **4%–11%**（mem-disaggregated 设置仅 4%）。摘要口径汇总：比 Hermit 好 **2–8×**、比 Nu 好 **2–3×**。
- **资源可用性变化**（§7.2）：GPU 数每 200ms 在 5–10 间跳变时，Quicksand 饱和 GPU（static-low 基线平均利用率 75%），平均用 105 核 vs static-high 140 核（**省 25% CPU**）。内存对抗实验：p99 稳态 ≈0.3 ms；Quicksand 分片维持 <2 MiB 快速迁移，比 static-large-table **省 37% 内存**；static-small-table 长出 ≈14 MiB 大分片迁移慢、尾延迟尖刺。动态分片数 1,086–19,034（平均 1.7 MiB）。
- **资源需求变化**（§7.3）：视频编码相位切换（并行→串行）中比 ExCamera **省 60% CPU** 且完成时间相同（ExCamera 的 lambda 因计算与状态耦合在 1.2–3.7s 空占 CPU）。倾斜数据排序：动态分裂免去采样阶段，比 sample 基线**快 1.4 s**（省 0.5% 输入采样一轮）；但均匀分布下 static 最优、Quicksand 反因分裂开销略慢——**分裂不是免费午餐**。摘要声称的"利用率 +25%–60%"即由 §7.2.1 的 25%（105 vs 140 核）与 §7.3.1 的 60%（视频编码 CPU 面积）两点拼接而成。
- **消融**（§7.4）：反应时间从 2 ms 放宽到 20/200 ms 即无法饱和 GPU；分片阈值从 2 MiB 放宽到 20/200 MiB，p99 在分裂期间出现破坏性尖刺（大分片分裂停顿更久、且停一个分片影响的请求比例更大）。四应用 proclet 数量级（Fig.8，峰值）：ML 158 compute + 1,340 memory；Social Network 91 + 19,034；Sorting 182 + 4,108 + 4,108 hybrid（唯一用 hybrid 的应用——低 compute intensity 的原地排序）；Video 168 + 625。
- **资源画像逐应用**（Fig.18）：ML 训练 memory proclet 低至 **0.00012 core/MiB**（31 MB 均值仅耗 0.0038 核）——论文据此换算"解搁 1 GiB 内存平均只花 0.3 核"、"compute proclet 解搁 1 核只花 2 MiB 内存"。
- **附录 A.1 边界量化**：两台不平衡服务器（20 核+1 GiB 与 6 核+15 GiB）上 26 个 compute proclet 迭代远端 sharded vector（共 ≈15 GiB）：100 B 元素需 **3 µs 计算/元素**才达 99% 效率（1 KB→30 µs、10 KB→100 µs）——中等 compute intensity（每次远程访问摊 μs 级计算）以上才解耦得起；这正是 Social Network（低强度）必须靠 ShardedMap 局部性而非盲目分离的原因。

## 批判性评估（Reviewer#2 视角）

- **头条数字的对照构造**：
  - 2–8× vs Hermit 跨两应用拼接（ML 侧其实只有 1.2–2×，2–8× 主要来自 Social Network 的 4–8×）；Hermit 本为单机扩展的内存分离系统，作者自认需**每机一实例 + 手工均分任务**才能跑起来——这恰好抵消了 Hermit 的透明性卖点，对照是否公平存疑；
  - vs Nu 的 2–3× 只在高 compute intensity 的 ML 流水线成立（不平衡下 2–4×），Social Network 上 Nu 打平（同为理想的 40–84%）——"优于细粒度前代"的叙事有条件依赖，真正的增量在"免手动分解 + 资源解耦"而非全面性能。
- **规模与真实性的断层**：8 机/100GbE 测试床 vs 论文设想的 rack 级 400GbE 过配网络；动机用生产 trace（Alibaba），评估却全是合成负载；ML 例子的"GPU 训练级"是**模拟**的（0.2 ms/img 消费率，测试床无 GPU）；GPU 每 200ms 跳变远快于真实日级/小时级波动——毫秒级反应的必要性论证（§7.4.2）建立在自己构造的高频波动上，未给出"波动周期 × 反应时间"的收益敏感性曲线。
- **理想化上限的诚实解读**：Fig.1 自己证明错配型搁浅天花板只有 14% CPU/3% 内存——Quicksand 能赎回的主要是这部分加超配余量的**瞬态部分**，而 56%/10% 的超配余量大头属于容量规划问题，不是应用分解能解的；论文未区分这两部分各自的可达收益。
- **中心化与覆盖面**：中央 controller + 中央 mapping proclet 的吞吐上限与单点语义未评估；proclet 本身不容错（论文只说 Nu 的容错技术适用，未实验）；动机例子以 GPU 为中心，却只有 CPU+内存两种 proclet（SSD 留作愿景）；Split/Merge 仍需为每种新数据结构手写（负担转移而非消除）；§8 自认 HPC 型低时延内存应用、加速器直访应用、遗留单体都不适配。

## 与知识库关联

- **[cassini-nsdi24.md]（集群余量的两个来源）**：Cassini 收割的是**时间余量**（错峰——同一容量上把通信高峰旋开），Quicksand 收割的是**容量余量**（闲置收割——把搁浅的 CPU/内存拼给能用的负载）；两者面对同一张超配集群账单的不同列，正交可叠加。
- **[gpu-disagg-rec-nsdi25.md]（Prism，错配/碎片化视角）**：同一诊断（资源形态错配：Prism 是 `48 CPU + 1 GPU` 请求塞不进 `96C/8G` 训练机，Quicksand 是 CPU:内存需求比 vs 机器供给比），两条路线：Prism 在算子图级分离、生产规模（10k+ GPU）验证；Quicksand 在编程抽象级分离、通用框架、8 机验证——"分离粒度选在哪一层"的对照样本。
- **[megascale-nsdi24.md]（独占 vs 共享两个世界）**：MegaScale 优化单作业独占万卡内部的 MFU 与稳定性；Quicksand 站在共享机器世界，赎回别人剩下的零头。但 ML 流水线例子（GPU 饿死/预处理跟不上）恰是 MegaScale 数据流水线停滞问题在共享场景的重演——两个世界在"data pipeline 喂饱昂贵加速器"上汇合。
- **[mooncake-fast25.md]（远端内存谱系）**：Mooncake 用语义知识（prefix 哈希）把 KVCache 池化到集群闲置 DRAM 并预取，Quicksand 用 seal/prefetch 把数据结构访问模式交给 runtime——同为"用语义信息换远程访问可摊销"，前者 LLM 服务专用、后者通用抽象；知识地图"CXL/远端内存（合流 Mooncake/TraCT/Beluga）"一行（TOPICS T8+T3）可把 Quicksand 收编为该谱系的"通用编程抽象"分支。对照 Hermit/FastSwap/Infiniswap（透明 paging）与 LegoOS/CXL（硬件总线路线）：Quicksand 自我定位是**商品硬件上的软件中间步**。
- **TOPICS T8**：附录 A.1 的 3 µs/100B 盈亏平衡点正是 T8 延迟数量级坐标系的直接应用——"每次远程访问要摊多少计算"先于一切精确建模；DMA/零拷贝与互连谱系（InfiniBand/以太网）是"网络当软件总线"的物理底座。**T7**：proclet 把"远程"显式化为 RPC 一等公民、拒绝透明隐藏，与 T7 协议博物馆里"显式暴露网络结构给程序员"的设计品味同源——但本文不涉 P2P 寻址/覆盖网络机制，T7 仅作设计哲学参照，主锚在 T8。
- **学习提示**：与 Prism/Mooncake 并读构成"分离三支"：按**算子图**分（Prism）、按**缓存语义**分（Mooncake）、按**资源类型**分（Quicksand）——同一个错配问题的三种切法，各自的粒度选择与开销边界（Prism 的 SLO/ms 级、Mooncake 的 prefix 命中、Quicksand 的 µs 级计算摊销）是互相印证的坐标系。

## snowball 待读清单

1. **Nu**（Ruan et al., NSDI'23）——直接前作与实现基座：logical process、μs 级迁移、fungibility 定义；不读 Nu 无法评估"Quicksand 增量在哪"。
2. **Hermit**（Qiao et al., NSDI'23）——主要对照系：feedback-directed asynchrony 如何逼近透明远存的极限，理解 9–11% 数字的上限来自哪。
3. **Monotasks**（Ousterhout et al., SOSP'17）——"单资源任务"思想的最早样本（以性能可解释为目标），对照 Quicksand 为何要跨机组合 + 毫秒粒度。
4. **Slicer**（OSDI'16）/ **Shard Manager**（SOSP'21）——服务自动分片的分钟级路线，厘清"毫秒级反应"是否真实需求面的缺口。
5. **Software-Defined Far Memory in Warehouse-Scale Computers**（Lagar-Cavilla et al., ASPLOS'19）——[32] 的原始出处：生产环境"只敢远置最冷页"的证据，衡量透明路线的天花板。

## 实验扩展设计（挂 labs，E 级草案）

**E-Q1 compute-intensity 盈亏平衡点的本机复测**（挂 `labs/T8-hardware-labs.md`，仪器验证级）
- 假设 H1：附录 A.1 的"99% 效率阈值"（100B→3 µs、1KB→30 µs、10KB→100 µs）主要由网络每字节的传输/往返成本决定，阈值/元素大小近似常数（约 10–30 ns/B 量级），而非 Quicksand 原型特有的软件开销；
- 方法：两进程 + loopback/本机双端口，`tc netem` 注入 100GbE 量级时延，模拟"计算 proclet 迭代远端 sharded vector"，扫描每元素计算量 × 元素大小（100B/1KB/10KB），找本地基线 99% 效率点；
- 判据：本机平衡点与论文同数量级（±2×）且随元素大小近线性增长；
- 证伪点：若 loopback 下平衡点 <1 µs 或不随元素大小增长，说明论文阈值由原型的 RPC/序列化栈主导，"商品硬件可达"的声明要打折扣。

**E-Q2 反应时间 × 波动周期的收益敏感性仿真**（挂 `labs/T8-hardware-labs.md`，离散事件仿真，纯 Python）
- 假设 H2：毫秒级 split/merge 的收益仅在资源波动周期 <1 s 时显著；波动周期到分钟级后，秒级反应的调度器（现成 K8s 类）能拿到 ≥80% 的增益——论文 §7.4.2 只测了 200ms 周期一个点；
- 方法：合成集群（CPU/内存双资源、日级基线 + 可参数化周期/幅度的突发），比较反应时间 2ms/200ms/2s/20s 四档调度器的平均利用率与 SLO 违约，split/merge 建模为带成本的操作；
- 判据：给出"增益-反应时间-波动周期"曲面，检验 25%–60% 利用率增益 claim 的适用域；
- 证伪点：若秒级反应在所有波动周期下都能追平 2ms 档，则毫秒级机制对真实（日/小时级为主）负载是过度设计。

**E-Q3 分片阈值-迁移带宽-尾延迟的解析模型**（挂 `labs/T8-hardware-labs.md`，微基准）
- 假设 H3：2 MiB 阈值的最优性由"分裂/迁移停顿 ≈ 分片大小 / 可用带宽"决定（2 MiB @100GbE 单向 ≈0.16 ms，恰在 p99≈0.3 ms 同量级）——粒度选择是网络带宽的函数，而非通用常数；
- 方法：本机 sharded KV 服务 + 内存对抗进程，扫阈值 2/8/20/200 MiB × 模拟带宽（netem 限速），测迁移窗口内 p99 停顿，拟合 停顿=f(大小,带宽)；
- 判据：停顿与大小/带宽比值吻合（R²>0.8），400GbE 下最优阈值应按比例上移；
- 证伪点：若停顿主要来自 RCU 同步与映射更新而非传输，则粒度选择与网络代际解耦，"rack 级 400GbE 过配"假设对设计不构成约束。〔行为观察级结论，纪律同 labs README〕
