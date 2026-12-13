# ScalO-RAN: Energy-aware Network Intelligence Scaling in Open RAN — 精读笔记

## 元信息

- **论文**：ScalO-RAN: Energy-aware Network Intelligence Scaling in Open RAN（注意正式标题是 "Open RAN" 非 "O-RAN"）
- **作者**：Stefano Maxenti（PoliMi + Northeastern）、Salvatore D'Oro、Leonardo Bonati、Michele Polese、Antonio Capone（PoliMi）、Tommaso Melodia——Northeastern WIoT 实验室 O-RAN 系列（ColO-RAN/NeutRAN/OrchestRAN/dApps 均出自该组）
- **venue**：IEEE INFOCOM 2024, Vancouver（**本库选取 infocom/2024 rank 203**）；arXiv:2312.05096v2
- **本地 PDF**：`data/venues/pdf/infocom/2024/0203-scalo-ran-energy-aware-network-intelligence-scaling-in-open-.pdf`（10 页，pypdf 抽取质量良好，全文可读）
- **读法**：精读（全文：架构/系统模型/延迟模型/优化/数值+实验评估）
- **定位**：O-RAN 控制面的"AI 推理工作负载管理器"——第一个把**计算伸缩、能耗最小化、控制时序约束**三者放进同一个优化框架的 O-RAN 工作（作者自称，对比过 VNF scaling/能耗两支相关工作后成立）

## 一句话与向外行解释

**一句话**：给 O-RAN 云平台（O-Cloud）造一个"节能调度员"（以 rApp 形式部署），决定租户请求的 AI 应用（xApps/rApps/dApps）该部署到哪台服务器、部署多少、拒绝谁——判据不是 CPU/内存利用率，而是**推理时间预算**（Near-RT RIC 必须在 1s 内闭环）+ 能耗成本。

**向外行**：5G 基站的"大脑"（各类 AI 控制器）现在跑在共享的云计算集群上。现成的容器平台（Kubernetes/OpenShift）只会看"CPU 用满了没有"来决定加不加机器——但 AI 控制器的问题是"想得慢了决策就过期"，而不是"内存不够"。实测 50 个 AI 应用挤在一起，决策就超时。ScalO-RAN 先实测出"应用数量 → 推理耗时"的拐点曲线，再把它写进一个数学优化问题：在"每类应用的 deadline"和"开机耗电"之间算出最优摆放，宁可少接单也不超时。

## 问题

1. **控制面时序无保障**：RAN 云化后，RIC 里的 xApps 以微服务形式共享硬件；实测（OSC Near-RT RIC on OpenShift）**xApp 数量超过 50 时推理时间突破 Near-RT RIC 的 1s 红线**（Fig.1）——而真实部署（数百基站）下 50 还只是保守估计。时序违约意味着控制决策到达时已过期（obsolete）。
2. **现有伸缩机制错位**：Kubernetes/OpenShift 伸缩基于资源利用率（CPU/RAM），论文实测 **20 个 xApp 就吃满 100% CPU**，且同样 RAM 占用下不同模型推理速度不同（Fig.4）——利用率指标既饱和过早又不反映推理时延，"CPU/RAM-based scaling alone is unsuitable to ensure timely RAN control"。
3. **无约束伸缩费电**：次优的摆放/扩容浪费资源，推高能耗与运营成本（capex+opex），削弱 O-RAN 对运营商的吸引力。时延与能耗构成一个此前没被组合优化过的 trade-off。
4. **对照缺口**：已有 deadline-aware 伸缩工作（Atoll、Mao et al. 等）只处理长时/随机延迟指标且多用启发式；O-RAN 侧的 VNF scaling/编排工作（含作者自己的 OrchestRAN）不考虑伸缩与能效——三者的交集是空的。

## 设计（三件套）

### ① 架构：作为 rApp 的控制框架

- **流程**：租户经 SMO 控制接口提交请求（每 T 秒批量转发给 ScalO-RAN，T 覆盖求解与实例化耗时）→ 优化引擎算出实例化/伸缩策略 → 部署引擎从 App Catalog 部署到目标 worker → 节点周期性回报运行时延迟（闭环）。
- **放置规则**：rApp→Non-RT RIC 所在服务器、xApp→Near-RT RIC、dApp→租户指定的 CU/DU 共位服务器（δ 变量）。
- **app descriptor**：每个应用声明功能/AI 类型（DRL/LSTM/CNN）/输入输出格式与形状/延迟画像；新应用先在空闲 worker 上 **profiling** 再入册——"先测量后部署"。
- **原型**：8 台 Dell PowerEdge（3 control + 5 worker，其中 2 台专用）的 Red Hat OpenShift 集群，跑 OSC RIC、Open5GS 核心、srsRAN/OAI 基站；CI/CD 复用 NeutRAN，部署用 dms_cli + Helm；优化引擎 MATLAB + Gurobi。

### ② 数据驱动延迟模型（Sec. V）

- **三类代表负载**：分类 = 231,875 参数 CNN；预测 = 49,987 参数双向 LSTM；控制 = >50,000 参数 DRL agent。用 ColO-RAN 数据集造 E2 流量，逐实例加压，测 queuing / execution / inference 三段时延 + CPU/RAM。
- **关键观察**：inference time 是"肘形"曲线——y 小时由 texec 主导（缓增）、y 大时排队拥塞主导（陡增）；且 CPU 利用率无法单独建模（20 个 xApp 即 100% 饱和）。
- **2 段分段线性回归**拟合 t̃inf(y)：y ≤ ỹ 走 λI·y+bI，否则 λII·y+bII；Table I 给 average / conservative 两套参数（conservative 用分段线性上界包络，防低估导致违约；数值单位在 PDF 抽取文本中不可见，幅度见原文）。
- **服务器级推广**：ls = (1/As)·Σₐ t̃inf(Ys)·π_{a,s}——对机器上在场的应用类型取期望；模型按 xApp 打包测得，作者称对 dApp/rApp 打包同样成立。

### ③ QCQP 优化引擎（ISP 问题，Sec. VI）

- **决策变量**：服务器开关 x_s、分配量 y_{r,a,s}、请求满足指示 z_r、辅助指示 w/π（big-M 串起条件约束）。
- **目标**：U = Σ_r ρ_r·z_r − σ·Σ_s E_s（租户付费 − 电费）；能耗 E_s = x_s·E^base_s + Σ y_{r,a,s}·e_{a,s}——服务器开关的固定能耗 + 随应用实例数线性的负载能耗（引 Fan et al. 数据中心功耗线性证据）。
- **关键约束 (8)**：ls·w_{r,s} ≤ L^MAX，L^MAX 取租主要求与 O-RAN 规范下限的 min（xApp=1s、dApp=10ms、rApp=∞）——服务器必须满足其上最严苛应用的时延要求。
- **复杂度**：定理 1 证明 ISP **NP-hard**（归约自 quadratically-constrained knapsack：单服务器即一个背包，容量=时延预算，请求=物品，值=ρ_r，体积=λ_r）。
- **求解**：branch-and-bound（Gurobi）得精确解；另有 early-stopping 近似（底层对偶问题的 reduced cost 全部 < 0.01 即停）。

## 评估要点（只写读到的数字）

**数值仿真**（MATLAB+Gurobi，i9-9980HK/16 核/64GB，50 次平均）：

- 参数：E^base_s = 360 J（R750 空载）；e_{a,s} = {8.77, 16, 22} J 对应 CNN/LSTM/DRL（由 Fig.5 推理耗时 × [48] 每推理能耗合成）；σ = 0.165 $/kWh（美国均价）；ρ_r = $2；延迟档 RT 0.2s / Near-RT 1s / Non-RT 10s 按 10%/60%/30% 抽取；R = 5。
- **求解时间随 I 先增后降**：到阈值 I* 后反转——大 I 下引擎直接丢弃 RT/Near-RT 请求（它们压制整台服务器的时延上限），剪枝更快收敛；early-stopping 在 S=40 提速 **2.16×**，代价是更低接纳/激活率（能耗也更低，因为少接单）。
- **接纳与激活**：最优解接纳率 **>90%**（S=40 时激活 65% 服务器）；**S=2 时 RT 请求被完全抛弃**（Fig.8）。
- **共存概率**（Fig.9）：RT 极少与他人同机；Near-RT/Non-RT 在 I≤300 同机概率 >0.5，大 I 时掉到 ~0.2。
- **对比基线**（S=10，Fig.10）：ScalO-RAN 在 I=300 接纳 ~98%、I=1500 只 52%；对照组（load balancing / no scaling）全接纳但全线违约时延。no scaling 只开 1 台、推理时间爆表；load balancing 开满全部服务器；ScalO-RAN 平均开 90% 服务器，能耗与时延双低于 load balancing。

**原型实验**（2 台 R340 worker，R=3 租户，I=123 个 xApp，Near-RT 档 [350,1000] ms，仅 r1 要求 350ms，ρ_{r1}=30ρ_{r2}=30ρ_{r3}）：

- ScalO-RAN 只接 r1+r2（共 82 个实例），**非对称摆放**：WN1 = 85% r1 + 15% r2（守住 350ms），WN2 = 100% r2（1000ms 档）；OpenShift 均分全部 123 个，**连 1000ms 要求都满足不了**。
- CPU 除部署期外接近 100%；部署阶段故意慢（一次一个实例，为采可靠数据）。CDF/箱线图显示 ScalO-RAN 的期望推理时间贴合租主要求（Fig.12-13）。

**中心结论**：O-RAN 应用的伸缩是 **time-constrained 而非 resource-constrained** 问题——拥塞的度量是"AI 多快能出结果"，不是"占了多少资源"。

## 批判性评估（Reviewer#2 视角）

- **基线太弱**：只对比 OpenShift 原生 load balancing 和 no scaling 两个"躺平"基线；论文自己引用的 deadline-aware 调度（Atoll、Mao et al.）和预测式 VNF scaling（Ali et al.）一个都没跑——"第一个三者组合"的声明回避了"两两组合"强基线的检验。
- **延迟模型是静态快照**：分段线性参数来自单 worker 离线 profiling；负载时变（流量高峰）、模型更新、profiling 硬件（能耗按 R750 标定）与实验硬件（R340 worker）不一致的迁移性均未验证；分配后的再配置/缩容动态没讲——名为 scaling，实际是周期 T 的静态准入+摆放，T 的取值权衡也未研究。
- **能耗侧只有仿真没有测量**：E_s 线性模型 + 每推理能耗借自 [48]（FPGA 流式平台论文，硬件不同）；实验章节只测时延，"energy-aware" 的实证支撑全部停在数值层。
- **RT 饿死是特性还是缺陷**：S=2 时 RT 请求被清零、I=1500 时总接纳率 52%——作者说这是利润目标的理性结果，但没讨论公平性/饥饿旋钮（σ 与 ρ 的定价如何塑造服务歧视），对运营商的 SLA 语义偏粗暴。

## 与知识库的关联

- **[netllm-sigcomm24.md]（模型侧 vs 系统侧互补）**：NetLLM 解决"LLM 能不能干网络任务的活"（模态编码/决策头/单次回答 3.84s 超时问题）；ScalO-RAN 解决"一堆 AI 应用放进 RAN 后怎么托管"（时延预算下的摆放与能耗）。一个往模型里压时延，一个在系统侧给时延定价——合起来才是"网络智能化"的完整成本账。
- **[agentic-ai-tutorial-jsac26.md]（通信学派 RAN 智能化落点）**：综述讲 LAM/Agentic AI 进 6G 的谱系；ScalO-RAN 是控制面的具体工程样本，且是"自动化的自动化"：一个 rApp 管理其他 AI 应用的生命周期，本身构成零触闭环里的一层。
- **[genai-agents-satellite-jsac24.md]（无线域 LLM 的另一种形态）**：卫星论文把 LLM 当建模/求解器塞进优化环节；ScalO-RAN 把 AI 推理当**可测量的工作负载**（时延/能耗）交给经典优化调度——"AI 作为组件"与"AI 作为被管对象"两条路线的对照样本。
- **TOPICS T6（意图与自动化）**：租户只声明意图（"4 个切片 xApp，≤100ms"），ScalO-RAN 编译成放置决策——intent-driven 自动化在蜂窝域的实例；SMO/请求收集器/周期回报闭环即零触自动化的标准形。
- **TOPICS T8（成本阶梯——能耗即成本）**：σ·ΣE_s 把电费写进目标函数、ρ_r 把收益写进另一端；"CPU/RAM 利用率是糟糕的拥塞代理，推理时延才是真货币"与 T8"测量真值优于间接指标"的纪律同构。

## snowball 待读清单

1. **OrchestRAN**（D'Oro et al., INFOCOM 2022）——同组前作：O-RAN 智能的编排（无伸缩/能效），本文直接上游，两篇并读可见问题演化。
2. **dApps: Distributed Applications for Real-Time Inference and Control in O-RAN**（D'Oro et al., IEEE CommMag 2022）——10ms 档 dApps 的出处，本文模型的三类对象之一。
3. **ColO-RAN**（Polese et al., IEEE TMC 2022）——本文 E2 流量生成所用数据集与平台，O-RAN 机器学习实验的方法学底座。
4. **Nuberu**（Garcia-Aviles et al., ACM MobiCom 2021）——共享平台上可靠 RAN 虚拟化的用户面对照：同是"虚拟化时序保障"，用户面 vs 控制面视角互补。
5. **Atoll**（Singhvi et al., ACM SoCC 2021）——serverless 低时延平台的 deadline-aware 调度代表，云侧最接近的强基线（本文没比，读它补上）。

## 实验扩展设计（挂 labs，E 级草案；挂 T8 成本阶梯 / T6 自动化）

**E-SR1 利用率伸缩 vs 时延伸缩的错位复现**（单机 kind/minikube + ONNX 推理容器，零 GPU 依赖）

- 假设 H1：推理时延的"肘形拐点"出现在 CPU 饱和（100%）之前，故 k8s HPA 的 CPU 阈值触发扩容时 deadline 已违约；
- 方法：部署 K 个 CNN/LSTM 推理 pod（复刻论文三类负载），逐步加压，同时记录 per-pod 推理时延与 CPU/RAM，拟合 2 段分段线性并定位拐点 ỹ 与 CPU 到 100% 的先后；
- 判据/证伪：若拐点不早于 CPU 饱和点（利用率信号不迟到），则本文"time≠resource"核心论断在本环境证伪；若提前 N 个实例，量化这段"监控盲区"。

**E-SR2 静态分配在时变负载下的漂移**（同平台续做）

- 假设 H2：按静态分段模型求得的最优分配，在到达率突增（如 2× 流量脉冲）后、下一个重优化周期 T 之前出现成片时延违约；
- 方法：实现简化版 ISP（Python PuLP/OR-Tools，代入 E-SR1 自测参数），t0 求解分配，注入脉冲，测违约率随 T 的曲线；
- 判据/证伪：若违约率对 T 不敏感（任意 T≤60s 均可忽略），则静态模型+周期重解已够，在线学习不必需；反之给出 T 的安全上界。

**E-SR3 RT 饿死的定价边界扫描**（纯仿真，stdlib 即可）

- 假设 H3：存在 σ/ρ 的临界区间使 RT 请求从"被抛弃"翻转为"被接纳"，且该区间随 S 增大而展宽；
- 方法：复刻论文数值设置（RT/Near-RT/Non-RT = 10/60/30%），扫 σ ∈ [0.05, 0.5] $/kWh × S ∈ {2, 10, 40}，输出 RT 接纳概率 heatmap；
- 判据/证伪：若 S=40 + 合理电价下 RT 接纳概率仍 <10%，则"多服务器可救 RT"的结论依赖论文特定参数选择，泛化性存疑。
