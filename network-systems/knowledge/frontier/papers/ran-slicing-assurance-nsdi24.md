# Zipper：应用级 5G RAN 切片服务保障（NSDI'24）— 精读笔记

## 元信息

- **论文**：Application-Level Service Assurance with 5G RAN Slicing（系统名 **Zipper**）
- **作者**：Arjun Balasingam（MIT CSAIL）、Manikanta Kotaru、Paramvir Bahl（Microsoft）——微软视角的"网络即云服务"路线
- **venue**：USENIX NSDI 2024（本库语料 nsdi/2024）；起页 841
- **本地 PDF**：`data/venues/pdf/nsdi/2024/0299-application-level-service-assurance-with-5g-ran-slicing.pdf`（18 页，pypdf 抽取质量良好，全文含附录可读）
- **读法**：精读（全文：问题形式化/MPC 设计/资源可用性预测/生产级 testbed 实现/评估）
- **定位**：把"云计费的确定性契约"（开发者声明资源需求、运营商可靠交付）搬进无线 last-mile 的首个完整系统尝试——频谱域的 admission control + per-app SLA 闭环

## 一句话与向外行解释

- **一句话**：第一个面向**应用级**（而非切片级）吞吐/时延 SLA 的 5G RAN slicing 系统——用 model predictive control（MPC）把"每 app 的信道/吞吐/时延"显式建模为状态空间、用"吞吐与时延随切片带宽单调"的洞察把带宽求解压成黑盒 MAC 上的二分搜索，再用一族离线训练的 DNN 预测"还剩多少带宽可接纳新 app"，在生产级 vRAN testbed 上 100 MHz 信道实时支撑 200 app / 70 切片。
- **外行版**：5G 基站把频谱切成几条"虚拟车道"（slice）卖给不同业务，但现有系统只保证"整条车道平均跑多快"——车道里信号差的用户照样卡顿。Zipper 把保证细化到车道里的**每一个 app**：每 50 ms 重新预测每个用户的信号质量、试探每条车道最少需要多宽才不亏待任何人；新 app 想进来时，先用一个学出来的模型判断"还塞得下吗"，塞不下就明确拒绝——像云平台卖虚拟机一样卖无线连接。

## 问题

1. **切片级 ≠ 应用级**：现有 RAN slicing（NVS/Orion/SCOPE/LACO/RadioSaber）保证聚合 slice 吞吐等 slice 级指标；同 slice 内用户信道条件差异巨大（toy 例 Fig.2：NVS 满足 slice 总量却让信道较差的 App 1 违约、给 App 2 过度补偿）。要兑现 slicing 愿景，保障必须下沉到每个 app 的 min throughput / max latency SLA。
2. **状态空间爆炸**：把 slice 级方法扩到 app 级（"每 app 当一个 slice"）→ 状态空间随 app 数（每 slice 几十到几百）指数增长，而非随 slice 数——实时控制不可解（Challenge #1）。
3. **资源可用性无法判定**：RAN 常是 last-mile 瓶颈且超售，运营上必须有 admission control；但 SLA→PRB 需求的解析换算/查表会高估带宽（Fig.3：新 app 的吞吐 SLA 直译成 RB 会多配带宽，而利用统计复用本可不加带宽），best-effort 试探 slice 又不能忠实代表目标 slice（Challenge #2）。近期 slicing 系统（Orion/RadioSaber）都没给出这个原语。
4. **形式化**：最小化总带宽分配 Σ B_s(t)，约束为带宽总量与每 app 吞吐/时延 SLA；不可行时松弛为惩罚函数 f_x/f_d（相对 SLA 的违约比例）。

## 设计（三件套）

### ① MPC：把预测与控制解耦以驯服状态空间（§4.1）

- **框架**：状态 = 每 app 在滑动窗 T_w 的平均吞吐/时延 + 每 user 平均 SNR + 流量需求；动作 = 每 slice 带宽 B_s。各状态变量用**独立预测器**（无需枚举状态空间内的未来状态），控制器只解经典优化——这是绕开 Challenge #1 的核心一步。
- **SNR 预测器**：seq2seq RNN（GRU encoder/decoder，各层 50 hidden neurons），输入过去 1 s 预测未来 150 ms；用商用网络大规模采集的 SNR trace 库训练。
- **关键韧性洞察**：3GPP 的 32 档 MCS 映射表按 2 dB 量化，故 ≤2 dB 的预测误差往往不改判 MCS——实验（40 MHz、10 个 2 Mbps/150 ms 视频会议 app、注入 0–20 dB 恒定误差）证实 2 dB 误差惩罚影响温和；EWMA 预测器中位误差同样达标（RNN 优势在误差分布更紧）。这一"MPC 对建模误差鲁棒"的论证是全文方法论的支点。
- **时序参数**：规划视界 T_h=150 ms、每 T_e=50 ms 重算（作者称对二者不敏感，取 50 ms 是因 SNR 预测在该视界最准）。吞吐/时延只需跟踪历史均值（免预测），流量需求假设=SLA（更细的流量预测留未来）。

### ② 单调性 + 黑盒二分搜索求最小带宽（§4.2）

- **单调性**：吞吐随时域带宽单调增、时延单调减（App. A.2 论证；Fig.7 直觉：带宽从 4→6 RB 使 round-robin 下包时延 3 slot→1 slot）→ 每 slice 存在满足全部 SLA 的最小带宽 → **各 slice 可独立求解**。
- **黑盒搜索**：Zipper 把 slice 的 MAC 调度器当黑盒：对候选带宽 B̃_s 喂入（各 app 队列快照 + SNR 预测）跑模拟，算惩罚 f_x/f_d 判断 SLA 是否全满足，用**二分搜索**在 [0,B] 内逼近最小 B̃_s（每轮砍半；App. A.3 给出递归伪代码 SearchBandwidth）。
- **冲突消解**：Σ B_s > B 时按原分配比例扣减各 slice（实践中因 admission control 前置而少触发）。注意：只决定 slice 的 RB **总量**，不挑选具体哪些 RB（信道感知的 RB 挑选承 RadioSaber，留未来；波束赋形等增容手段亦未建模）。

### ③ DNN 族预测资源可用性，接口 admission control（§4.3）

问题：合同期内接纳新 app 后各 slice 共需多少 PRB？直接跑数千次 micro-simulation 太贵 → 离线用 Zipper 自己的 slice manager 当模拟器（Rayleigh 信道）生成训练数据，为每类 slice 训一个 DNN（训练用启发式剪枝嵌入空间：55 个 poor SNR app 已需满 100 MHz → ≥56 个的全部丢弃）。

- **输入嵌入**：(slice 内 app 数, 各 SNR 桶 {poor/bad/good/great} 的 app 数)——新 app 先在 best-effort slice 待 5 s 测中位 SNR 归桶（明确区分：仅测 SNR，非试探资源可用性）。
- **结构与输出**：5 层全连接（512→10 neurons），输出带宽分布的 7 个分位点（p10–p99）；总需求分布 = 各 slice 独立分布的**卷积**，运营者按风险偏好选分位点（如保守策略：p99 < B 才接纳）。

### ④ 生产级实现与 O-RAN 兼容（§5）

Testbed：2× 32-core HPE DL110（Xeon-Gold 6338N）+ Intel eASIC ACC100 LDPC 旁路加速卡；Foxconn RPQN-7800 RU（100 MHz、n78 频段、4×4 MIMO、O-RAN 7.2x split）、Qulsar PTP grandmaster、Arista 7050 前传交换机、Azure Stack Edge Pro 跑 Azure Private 5G Core；FCC STA 实验牌照。软件栈：Intel FlexRAN v20.11（L1）+ Capgemini Altran 5G vRAN（L2/L3）。Zipper 本体约 **4,000 行 Go**，多线程并行算各 slice；经 Altran 定制 API 毫秒级粒度调 slice 带宽；O-RAN 部署下宿主 Near-RT RIC（遥测走 E2 Monitor、控制走 E2 Control）。

## 评估要点（只写读到的数字）

- **端到端 testbed**（单 slice 单 app）：OnePlus 手机 17 Mbps iPerf + 走动/静止，Zipper 稳定满足 17 Mbps 不过量交付；静止高 SNR 段带宽降到约 30 MHz（总 100 MHz）。
- **负载画像**（Table 1，按 3GPP QCI + 行业流量报告合成——作者明言**无真实蜂窝 trace**）：视频会议 2 Mbps/150 ms（30%）、语音 200 kbps/100 ms（30%）、V2X 200 kbps/50 ms（10%）、视频流 2 Mbps/300 ms（20%）、VR 卸载 10 Mbps/30 ms（5%）、文件同步 20 Mbps（5%）。100 MHz、4×4 MIMO、numerology µ=1、6 类 slice、每实验 3 分钟、20 条 20 Mbps iPerf 背景流。
- **SLA 合规**（vs Single Slice/QoS/NVS/Oracle）：Zipper 的 p95 吞吐惩罚接近 0%；NVS 在 50 app 时 p95 吞吐惩罚仍 25%（slice 级优化的天花板）；Single Slice 使 v2x/语音时延高达 200 ms；Zipper 低时延保持到 **150 app**，之后基站开始超售。**头条：相对 slice 级保障（NVS）尾部吞吐/时延惩罚降 9×**。与 Oracle（读真值信道）差距 <5%（<150 app），验证"对 ≤2 dB 预测误差鲁棒"的假设；200 app 时差距略扩（拥塞下错 MCS 后果放大）。
- **频谱代价**：比无 SLA 约束的调度器（Single Slice/QoS）多用约 30% 带宽，但比既有 slicing 系统（NVS）少用约 50%。Fig.13 细节（75 SLA app + 20 best-effort）：slice 级吞吐上 Zipper/Oracle/NVS 都贴近目标，Single Slice/QoS 低约 18%；含 best-effort 的总吞吐则是 QoS/Single Slice 最高（敢用满频谱），NVS 因时域独占分配完全不调度 best-effort，Zipper 把超额容量让给 best-effort——"保障与利用率之间取中"的定位即在此。
- **slice 数不变性**：固定 100 app 扫 6→72 个 slice，NVS 时域复用随 slice 数恶化（切片被调度间隔拉长），Zipper（频域+时域复用）惩罚不变。
- **slice 数不变性**：固定 100 app 扫 6→72 个 slice，NVS 时域复用随 slice 数恶化（切片被调度间隔拉长），Zipper（频域+时域复用）惩罚不变。
- **admission control**（FCFS + p95 < B+ε、ε=5 MHz）：DNN 估计器 vs"conditional"试探（best-effort 里测 10 s 惩罚）：两者都能把 p95 惩罚压到近 0；但高负载下 DNN 多接纳约 **15%** app（225 app 时），RAN 总吞吐约 150 app 后拉开——DNN 能推断"轻量 app 塞得进"，试探法因 best-effort slice 分不到空口而误拒。
- **微基准**：runtime CDF 显示 200 app / 70 slice 规模内 Zipper（含 MAC 模拟的二分搜索）均满足实时 deadline。

## 批判性评估（Reviewer#2 视角）

- **9× 的语境与基线成色**：对照的 NVS 是 WiMAX 时代算法（作者自己改造成信道感知版）；同为 NSDI 系的 RadioSaber（channel-aware，切片级）只作"互补/未来整合"讨论而未实测——最强的切片级基线缺席。且惩罚是相对 SLA 的比例口径，跨工作不可直接比。
- **负载与需求的合成性**：作者明言拿不到真实蜂窝 trace，负载混合按行业报告拼装、到达/合同时长随机；更根本的简化是**流量需求假设=吞吐 SLA**——突发性视频会议流量下"历史均值+单调性"论证是否还成立（队列深度会破坏二分搜索的单调前提吗？）未检验。实验里恰好排除了 app 加入/离开时段的统计。
- **同 slice 同 SLA 的强假设**：DNN 资源估计器假设 slice 内所有 app SLA 相同、SNR 四桶离散化——per-app 异质 SLA（论文标题卖的就是 app-level）在这条链路上被抹平；app-to-slice 匹配也留未来。UL 方向：时延定义是 DL 队列语境（首字节到基站→末字节上空口），上行未单独立节处理。
- **testbed 演示与评估规模脱节**：端到端真实空口实验只有单 slice 单 app 的 iPerf；200 app/70 slice 的性能全在仿真框架（真实 SNR trace + 合成流量）上。移动性/跨基站（切换时 SLA 谁负责）整体缺位，作者列为未来工作。

## 与知识库的关联

- **scalo-ran-infocom24.md**（同 RAN 域不同切面）：ScalO-RAN 管 O-Cloud 上**控制面 AI 工作负载**的算力/能耗（rApp 放置，周期级优化）；Zipper 管**用户面频谱资源**（PRB，50 ms 级 MPC）。两者同宿主 Near-RT RIC、同走 O-RAN 接口——对照可见"RAN 智能化"在算力平面与频谱平面的镜像结构：一边 deadline 约束下的离线优化，一边信道不确定下的在线滚动优化。
- **otter-nsdi25.md**（应用保障的网络侧 vs RAN 侧）：Otter 编排"运营商 WAN+云 WAN"的跨域路径满足每流 QoS，把无线 last-mile 当给定瓶颈；Zipper 反过来直接控制 last-mile 无线本身。方法论对照有趣：Otter 把 QoS 线性化成 tolerance coefficient 的 LP，Zipper 用 MPC+黑盒二分避开解析建模——都是"把不可解析的问题变成可解形式"但方向相反（线性化 vs 仿真搜索）。
- **agentic-ai-tutorial-jsac26.md**：6G 学派设想 LLM agent 接管 RRM/资源调度（WirelessAgent、O-RAN LLM agent 条目）；Zipper 是这些 agentic 方案必须对标或包裹的**经典控制论基线**——其 admission 原语（DNN 预测资源可用性）正是意图驱动系统可消费的"网络容量 API"。
- **TOPICS T6（意图/服务保障）**：app 以 (min throughput, max latency) 声明需求 = 意图的北向表达下推到 RAN；Zipper 的资源可用性估计 = 意图接入前的**可行性预检**——与 T6"配置即声明式意图"的阶梯（`knowledge/topics/T6-network-automation.md` A1）同构，只是对象从网元配置换成无线频谱。

## snowball 待读清单

1. **RadioSaber**（Chen et al., NSDI 2023）——channel-aware 切片、可定制调度器；本文承认未比的最强近邻，也是"RB 挑选"未来工作的承接者。
2. **NVS**（Kokku et al., "NVS: A substrate for virtualizing wireless resources"）——主要基线的原始论文，slice 级保障的源头，读它才能校准 9× 的含金量。
3. **LACO**（Zanzi et al., IEEE TWC 2021）——RL 驱动的时延保障切片编排，本文"状态空间爆炸"批判的直接对象（RL 训练复杂度）。
4. **BurstTracker**（Balasingam et al., MobiCom 2019）——同一作早期"检测 LTE 是否瓶颈"，本文问题动机（RAN 是 last-mile 瓶颈）的实证上游。
5. **Foukas et al., "Taking 5G RAN analytics and control to a new level"**（技术报告 2022）——本文 vRAN 控制钩子的出处，工程可行性的关键依赖。

## 实验扩展设计（挂 labs/T6-automation-labs.md，E 级草案）

**E-Z1 单调性前提在突发流量下的破绽扫描**（纯 Python 仿真，零硬件）

- 假设 H1：流量到达突发（bursty，如 ON/OFF 马尔可夫源）时，"时延随 slice 带宽单调"不再严格成立（队列深度耦合使二分搜索可能停在不满足 SLA 的带宽上），惩罚随突发度上升；
- 方法：复刻 round-robin MAC + 队列模拟器，固定 SNR trace，扫突发强度（峰值/均值比 1→10），对比二分搜索所得带宽 vs 穷举最小可行带宽的偏差与最终惩罚；
- 判据/证伪：若任意突发度下两者偏差 <5% 且 p95 惩罚近 0，则本文"流量需求=SLA"简化无害，核心搜索结构稳固；反之给出单调性失效的临界突发度，作为对论文最短一板。

**E-Z2 DNN 资源估计器的必要性检验**（同仿真平台续做）

- 假设 H2：在四桶 SNR + app 计数的低维嵌入上，梯度提升树/线性回归可达 5 层 FC DNN 的预测精度（分位点误差 <5 MHz），DNN 是过度设计；
- 方法：用自建模拟器生成同构训练数据（论文用 Rayleigh 信道 + 嵌入枚举），训练 DNN（复刻 5×512→10）与轻量模型，比较 p95 分位点预测的 MAE 与下游 FCFS 接纳决策的（接纳率, 惩罚）二维表现；
- 判据/证伪：若轻量模型决策轨迹与 DNN 重合（接纳率差 <2%），则该模块可降级、工程门槛大降；若 DNN 显著更优，则验证非线性映射的真实价值。

**E-Z3 EWMA 免 ML 化上限**（trace 重放，stdlib 即可）

- 假设 H3：在 2 dB MCS 量化容错下，EWMA 预测器与 GRU seq2seq 的端到端惩罚差距在任何负载下 <5%（论文只在 50–200 app 范围给了"comparable to Oracle"）；
- 方法：重放爱尔兰 5G SNR trace，固定 Zipper 二分搜索控制器，分别接 EWMA/理想预测器，扫 app 数与负载，画惩罚差曲线；
- 判据/证伪：若高负载（>150 app）或快衰落 trace 段差距 >5%，则"简单预测器即可"的讨论过度乐观，GRU 不可替换；若处处 <5%，本文的 ML 组件可全部免 GPU 化（作者讨论节已暗示，未给数字）。
