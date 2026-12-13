# Otter：5G 云化时代的多 WAN 传输编排（NSDI'25）— 精读笔记

## 元信息

- **论文**：Efficient Multi-WAN Transport for 5G with Otter（系统名展开：Overlay Traffic Transport and Efficient Resource allocation）
- **作者**：Mary Hogan（Oberlin College）、Gerry Wan（Google）、Yiming Qiu（University of Michigan）、Sharad Agarwal、Ryan Beckett（Microsoft）、Rachee Singh（Cornell University）、Paramvir Bahl（Microsoft）——微软主导，运营商×云协作视角
- **venue**：USENIX NSDI 2025（本库语料 nsdi/2025；本地 PDF：`data/venues/pdf/nsdi/2025/0289-efficient-multi-wan-transport-for-5g-with-otter.pdf`，26 页，起页 1243，提取到的末页脚 1267）
- **拓扑开源**：OTTER-5GWAN.github.io（论文脚注 1）
- **读法**：本地 PDF pypdf 全文通读（§1–10 主文 + 附录 B/F 关键数字）

## 一句话与向外行解释

- **一句话**：5G 网络功能（NF）上云后，用户流量必经"运营商 WAN + 云 WAN"两张网，各自为政的选路把 5G 的低时延优势耗在半路——Otter 在两张 WAN 之上用纯云原生件（VM/VPN 网关/UDR）搭可编程 overlay，按每条流各自的 QoS 需求（吞吐/RTT/jitter/丢包）联合编排"走哪条路 + 终结在哪块计算"；核心是把 QoS 偏好线性化成 tolerance coefficient 的 LP，加上求解空窗期的按需贪心。
- **外行版**：快递从小区（基站）发往外地仓库（云数据中心），中途要经两家快递公司（运营商网络和云网络）交接。现在两家各选各的"最优段"，拼出的全程路线常常绕远。Otter 当总调度：知道所有可行交接点与路线的实时路况（持续测量），每件包裹按自己的时效要求选全程路线和落脚仓库——生鲜要快、家具要大车。能这么干的前提是新商业模式：快递公司自己也把仓库租给了货主，两家利益一致，无需谈判。

## 问题

1. **WAN 成为 5G 瓶颈**：空口性能提升后，跨域有线路径的"untamed latency"可能中和 5G 时延优势（SIGCOMM'20 运营 5G 实测 [91]，原话主张 wireline 路径需与 5G 共同演化）；
   云化把 5G Core/应用放进云 DC（Nokia 5G Core on AWS、AT&T on Azure、Verizon on AWS），QoS 责任被劈到两张 WAN 上，而现有机制无法编排跨两张网的路径。
2. **域内 TE 与域间路由都管不了**：TE（SWAN/B4/OneWAN）按周期（如 5 分钟）批量优化利用率/公平性，不表达每流细粒度目标、不跨域；
   BGP 域间路由信息不透明，两网各自最优拼出次优 E2E 路径（论文 Fig.2：各自选优得 P1，实际存在更优 P2）。
3. **计算放置与选路耦合**：5G NF 云内位置动态（NRF 只看计算负载不看网络）；
   operator edge 离用户近（几 ms）但算力稀缺，DC 算力近无穷但时延高（几十至上百 ms）——只看网络会打爆目的地算力，只看算力性能差，必须联合决策。
4. **少数优先级类不够用**：现网 TE 只有少数 priority class，严格优先会把低优先流挤到不达标路径，即使存在全满足的分配
   （论文 Fig.3 两流反例：FA 20ms 时延流先占 10Gbps/10ms 短路，FB 10Gbps 流被挤到 1Gbps 路径；非优先的换位分配能让两流都满足）。

## 设计（四件套 + 立场声明）

1. **定位：TE 之上的 QoS overlay**。不改两网现有 TE/BGP、不要私有拓扑数据、可多云部署——只用公有云原生件拼转发；
   可行经济前提：运营商既是流量提供方又是云的客户，激励天然对齐（对比 Wiser/Nexit/P4P 需跨 ISP 谈判）；
   北向用 CAMARA Quality-on-Demand API（POST /sessions 建会话，DT/Orange 已有实现），支持 inter-RAT handover 后重建会话。
2. **Optimizer：线性化多目标 LP**（Gurobi，~500 LoC）。
   每流需求编码为 demand function D(σ)∈(0,1] 的 tolerance coefficient（分段线性，如 RTT≤100ms 取 1、≥200ms 取 ε、中间线性下降），使目标保持线性；
   目标 = 分配带宽 × 各指标 tolerance 之和 ÷ bw 归一化防大流偏置；指标间无内生优先级，优先级由应用经 demand function 表达，新应用零改动接入；
   决策变量 x_{f,p}（路径带宽）+ y（目的地 vCPU/RAM/存储三资源）；约束 c5 把"目的地资源占比 = 该目的地带宽占比"耦合，DC 容量视为 ≈∞；
   规模控制：同属性流聚合成 flow aggregate + 每流先裁剪到 n 个最优目的地。
3. **按需分配：GREEDY + 周期重优化（PER）**。LP 求解期间新到流走贪心（按 tolerance 排序放最佳可用路径/目的地），Optimizer 周期后台重排（如十分钟级）；
   对 RTT/jitter 敏感流可 pin 路径（PATHPIN）或只 pin 目的地（DSTPIN）防重排乱序——pin 约束缩小解空间反而缩短求解时间；
   四个可实现启发式中最终选 PER+PATHPIN（限制敏感流扰动，兼顾分配量与满意度）。
4. **Orchestrator：Terraform 全自动多 WAN 拓扑**（~4100 LoC HCL；GCP 顶替运营商 WAN、Azure 为云 WAN）。
   GCP 侧 8 区域：VPC 全互联（56 条 peering）+ 经典 VPN GW×32（每 VPC 4 个）+ 云 VPN 隧道×64 + 32 核 VM×8；
   Azure 侧 8 区域：VpnGw5×8（每 GW 8 接口）+ 32 核 VM×64 + spoke VNet×72 + VNet peering×64；
   转发控制 = UDR 用户自定义路由 + 目的区域多 VNet 选择，无需自建 BGP speaker；对称路径（双向可不同）；scale-out VPN GW/隧道即可线性扩吞吐；
   私有 VNet + VPN 加密，对齐业界 5G NF 演示的安全形态；
   Measurement Coordinator（C#，~1200 LoC）：iPerf3（TCP CUBIC 60 并发连接、2s 预热 + 5s 测量）测吞吐、UDP 模式测丢包，sockperf 测 RTT（jitter = RTT 标准差），滑动窗口中位数入 Cosmos DB 供 Optimizer SQL 查询。
5. **立场声明（§8 Miscellany）**：BGP 不会碍事——蜂窝运营商是大 ISP，与公有云多点直连，BGP 野外的策略怪路径不适用；
   不优化 WAN 货币成本（国内云价均匀、国家尺度部署 + 直连为主，留未来）；不会伤害现有 TE——Otter 只能改变 TE 所优化的 traffic matrix，反馈环存在但不可被利用（附录 H 另探 TE 建而不曝的路径价值）。

## 评估

- **测试床**：横跨美国大陆的两商用云（GCP×Azure 各 8 区域，规模"sized similarly to large 5G operators"）；
  512 条路径（8³ = 源×中继×宿组合）24 小时轮询测量 ~20 轮（2023-02-09 13:00 PT 起）；同源同宿路径对只取时间相邻测量保"apples-to-apples"；
  云内 VM 间 >25 Gbps 验证 VM 非瓶颈；共 64 个 GCP→Azure src-dst 对。
- **路径编排收益**（vs 默认路径中位数）：吞吐平均 +13%（最好 +136%，绝对增量 6–10 Gbps，跨云双 VM 峰值 >20 Gbps）；
  RTT 平均 -15%（最大 -56%，绝对最多省 42 ms）；jitter 平均 -45%（最大 -99%，个别省 >10 ms）；丢包从平均 0.06% 降至 <0.001%（个别降幅 >0.4%）；
  收益按指标分列——同 src-dst 无全能路径（实例：热土豆 40.6ms/13.6Gbps；绕 GCP us-south1 得 35.0ms/13.5Gbps；绕 GCP us-west4+AZ westus3 得 42.8ms/19.4Gbps），Otter 按流需求挑路。
- **私有拓扑红利**（附录 B）：公网 IP 直连吞吐 {min/avg/max} = {3.0/6.5/7.1} Gbps（GCP 对公网出站限 7 Gbps，私有 VNet/VPN 不受限）；
  默认私有路径 {6.3/14.0/16.8}；Otter 最优路径 {13.3/15.8/20.8}。
- **控制器仿真**（合成流：泊松到达 20K–40K flows/s、均值时长 10s；8 类 3GPP TS 22.186 应用 profile——如 Conversational Voice 0.3Mbps/100ms、AR 20Mbps/10ms、Remote Driving 1Mbps/5ms；需求函数 step/linear/rational，拐点 ±25% 随机）：
  PER+PATHPIN/DSTPIN 比 GREEDY 多分配 26–45% bytes，距"无限快求解器"（OPT 系）上界只差 ~10%；
  附录 F 扩到 512K flows/s 差距不塌（更大拓扑 64×64 节点、2M flows/s 时 OPT 因算力过大缺值）；
  分配时间序列呈锯齿（重优化后跳升、求解期贪行回落）；RTT 完全满足流占比 47%（GREEDY 41%），完全不满足 35% vs 44%（OPT 下仍有 ≥10% 流 RTT 不满足——部分 profile 需求本身过苛）；
  GREEDY 会把流堆到单一最优路，LP 系方法摊开到"同样满意"的备选路；消融：去掉目的地资源约束 c4 后有效分配少 23–50%（资源感知必要性的直接证据）。

## 批判性评估（Reviewer#2 视角）

1. **"5G"主要停留在 QoS profile 层**：运营商 WAN 用 GCP 顶替（论文自述为不影响运营网），无真实无线侧；控制器评估全是合成流跑在测量所得路径分布上，无端到端 5G NF 实负载——"sized similarly to large 5G operators"是拓扑规模声明而非业务真实性证据。
2. **收益来源可拆性**：吞吐增益相当部分来自"私有 VNet 绕开云对公网 IP 限速"这一云怪癖（附录 B：public 6.5 vs default 14.0 Gbps），而非跨域路径多样性本身；论文亦承认私有网络件偶发 RTT/jitter 恶化（推测云厂商软件栈所致）；13% 均值与 136% 极值的分布解释不足。
3. **贪心空窗与求解时间欠披露**：主文未给 solve time 数字（仅示例"更长周期如十分钟"），锯齿深度随负载/规模的变化只在附录；demand function 形状是假设输入（拐点 ±25% 随机），形状错误的敏感性分析未在主文。
4. **基线选择**：与 MPTCP/CRONets 式端点多路径无对照（§5 仅一句"MP-TCP …不同权衡"，related work 收尾"可在传输层被 multipath TCP 利用"带过）；与同样做"目的地选择"的 CDN/Anycast 调度、Teams 视频会议选路 [42] 只有文字区分；移动性只有 handover 重建会话一句，会话切换时延未量化；多运营商×单云等激励错位场景（结论自己提出）未评估。

## 与知识库关联

- **传输创新族**：[sidekick-nsdi24.md](sidekick-nsdi24.md)——同属"协议僵化后的旁路创新"：Sidekick 在 QUIC 加密下用旁路助手包救 PEP（连接内视角），Otter 在 BGP/TE 僵化下用云原生 overlay 救跨域选路（路径视角）；都回答"不动原协议时中间层还能做什么"，一个动包、一个动路。
- **CC 家族的异质路径视角**：[mutant-nsdi25.md](mutant-nsdi25.md)（按网络状态切换协议 = 时间维适配）与 [frcc-nsdi26.md](frcc-nsdi26.md)（异质竞争流可证明公平）都在**端上**适应路径异质性；Otter 直接**换路**（空间维适配）——"state→expert"与"demand→path"的同构路由思想（与 mutant 笔记中 SPIN 专家路由的跨层汇合观察同一谱系）；开放交叉：路径编排与路径感知 CC 的联合（Otter 测量栈用 CUBIC，跨路共存流的公平性未触及）。
- **LP/MCF 方法族**：[te-ccl-mcf-sigcomm24.md](te-ccl-mcf-sigcomm24.md) 同为"调度问题改写成可解线性规划"——Otter 用 tolerance coefficient 把 QoS 偏好线性化保纯 LP，TE-CCL 用 AllToAll 特例降纯 LP；两者降规模手艺（n-best 目的地裁剪/流聚合 vs 特例化）可互相印证。
- **TOPICS**：T1（TCP 连接管理与可靠性/传输）文字引用——Otter 两处 MPTCP 锚点：编排器设计中"MP-TCP on source/destination VMs"是被弃备选，related work 收尾明言暴露多路径的机制"could be utilized at the transport layer by multipath TCP"，是 MPTCP 谱系的控制面镜像（上层暴露路径、端侧消费路径）；T2（拥塞控制与性能）——overlay 选路与端侧 CC 是同一性能问题的两个把手，其测量口径（CUBIC 60 并发 iPerf3 + sockperf RTT/jitter）本身就是 T2 实验方法。

## snowball 待读清单

1. **Skyplane**（Jain 等，NSDI'23 [40]）——最近前驱：云间批量传输 overlay、价格-吞吐权衡、静态测量 + store-and-forward；Otter 的吞吐对比对象，也是"安全私有拓扑反而更快"反例的引用源。
2. **Understanding Operational 5G**（Xu 等，SIGCOMM'20 [91]）——动机文献："wireline 路径不受控时延可能中和 5G 优势"的运营网实测出处。
3. **OneWAN**（Krishnaswamy 等，NSDI'23 [45]，共同作者含 Rachee Singh）——被 Fig.3 点名的优先级类 TE 代表，看 Otter 所坐"下层"的真实形态。
4. **Wiser**（Mahajan & Wetherall，NSDI'07 [47]）/ **Nexit**（Mahajan/Wetherall/Anderson，NSDI'05 [48]）——跨 ISP 协作路由经典；Otter"激励已对齐故免谈判"论断的对照面。
5. **CAMARA QoD API**（Telco Global API Alliance [3]）——北向接口标准化现场，判断运营商网络 API 生态能否真承接按需流放置。

## 实验扩展设计（挂 labs，E 级草案）

**E-OT1 tolerance 线性化的分配质量收益**（labs/py 纯 stdlib 离散仿真，零网络依赖）
- 假设 H1：在论文 Fig.3 型拓扑扩展的随机图上，PER 式 LP（tolerance 目标）相对 GREEDY 的 allocated bytes 优势随流数/路径数增长而扩大；
- 方法：复刻 LP（PuLP/scipy.linprog，Windows 可跑）+ GREEDY + PER 周期重排，扫流数 10–1000、路径数 2–20，step/linear/rational 三种需求函数各一遍；
- 判据：LP-vs-GREEDY 比值的方向性与论文 26–45% 区间对照。证伪点：若 step 型需求下差距消失（可满足性由容量而非偏好主导），说明收益依赖软偏好建模。

**E-OT2 贪心空窗锯齿与 pin 策略权衡**（同仿真轨，时间维）
- 假设 H2：求解空窗占比（solve_time/period）上升时 PER 平均分配质量单调下降，且 PATHPIN 的 pin 损失 < 锯齿损失（敏感流 pin 是净收益）；
- 方法：固定 40K flows/s 到达率，参数化空窗占比，输出分配质量时间序列与均值（复现论文 Fig.9 锯齿形态）；
- 判据：锯齿深度随空窗占比近似线性。证伪点：若高到达率下 PATHPIN 反劣于不 pin（被 pin 流堵死路径），论文"最佳启发式"结论不迁移。

**E-OT3 路径编排 × CC 的分工边界**（挂 labs/T2，WSL2 netem 双路径）
- 假设 H3：两条 netem 路径（低 RTT 低带宽 vs 高 RTT 高带宽）上，按需求选路（Otter 式）相对固定路 + CUBIC 自适应的收益差，随两路性能差增大而扩大；
- 方法：iperf3/sockperf 双路测量，demand function 决定每流走哪条，对照全走单路基线；
- 判据：时延敏感流 RTT 达标率、吞吐流 goodput 两组数字。证伪点：若带宽差 <3× 时 CUBIC 能在劣路补偿到与选路无显著差，则"换路"收益仅存在于极端异质路径——为 mutant/frcc 的端侧路线反提证据。
