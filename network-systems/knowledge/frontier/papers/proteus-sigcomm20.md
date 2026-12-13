# PCC Proteus: Scavenger Transport and Beyond（SIGCOMM 2020）

- **作者**：Tong Meng, Neta Rozen Schiff, P. Brighten Godfrey, Michael Schapira（UIUC + 耶路撒冷希伯来大学）
- **出处**：SIGCOMM 2020, pp.615–631，[DOI 10.1145/3387514.3405891](https://dl.acm.org/doi/10.1145/3387514.3405891)；被引 85–109（ACM/Scopus/AMiner 口径不一）
- **⚠️ 作者署名勘误**：委派任务描述称"Schiff/Yao/Schmid 等"——实际作者如上（Schmid 是 GenCC 的作者，不在本文；无 "Yao"）。本笔记已据 ACM 官方记录修正。
- **来源等级**：**摘要+生态材料+官方代码级**（2026-10-11 升级）。全文 PDF 不可得：ACM 付费墙、作者站 ttmeng.net 的 PDF 直链失效；**arXiv 复核四连查均无结果**（all:"PCC Proteus"、ti:"scavenger transport"、ti:Proteus+cat:cs.NI、au:"Rozen-Schiff"+abs:proteus）——委派任务所称"有 arXiv 版"未获证实，维持"无 arXiv 预印本"结论（负结果如实记录）。本轮新增源材料 = **PCCproject/PCC-Uspace master 分支**：Readme.md + `src/pcc/pcc_utility_manager.h/.cpp`（777 行实现），README 明示"当前实现采用支持不同优先级效用函数的 Proteus 架构"。旧材料 = 三处一致官方摘要 + SIGCOMM'20 程序页 + Tong Meng UIUC 博士论文摘要 + 参考文献/引文数据。摘要明文事实标【实证】，官方仓库代码事实标【实证：代码库级】（注意：仓库可能含论文发表后的调参演进），领域知识重建标【推断】。零编造——评估数字本轮零新增。

## 一句话与向外行解释

**一句话**：在 PCC 在线学习框架上做出第一个真正可靠的"拾荒者"拥塞控制——后台大流量（如下载/同步）自愿给交互流量让路，且同一套代码可在"让路/主流量/混合"三种模式间实时切换。

**向外行解释**：网络像一条共用车道，下载任务不着急却占道，视频会议着急却被挤。Proteus 给下载装上"礼让规则"：一探测到有急客（延迟开始抖动）就主动减速，急客走了再慢慢吃满带宽。关键是它不是靠拍脑袋的固定规则，而是靠"尝试→看效果→学习"的在线学习自动学会让路。

## 问题定义【实证】

- 大量应用需要高带宽但对时间不敏感（软件更新、备份、P2P、大文件同步）——理想行为是**scavenger（拾荒者）**：自愿让位于高优先级应用，改善整体用户体验。
- 现有拾荒者协议 **LEDBAT** 的三宗罪：
  1. **经常让不了路**（fails to yield）——LEDBAT 以基准延迟与当前延迟之差为信号，路径固有延迟估计不准（首包采样偏差）时它会与主流量平起平坐甚至抢道（later 学界所称 "latecomer advantage" 类问题）；
  2. 性能缺陷（噪声敏感、收敛慢）；
  3. 需要独立于主协议的另一套代码库——运维与部署成本高。
- 需求：一个既能当有效拾荒者、又能当高性能主协议的**统一控制器**。

## 设计【实证为主，标注推断】

### 1. 承继 PCC 的在线学习骨架

PCC（Allegro, NSDI'15 / Vivace, NSDI'18）确立了"速率控制=在线学习"：时间划分为区间，每区间以恒定速率发送，用 SACK 统计丢包/延迟，把统计量喂给**效用函数**，其梯度方向决定下一区间加/减速——全体发送方并发执行即构成分布式梯度下降（见本库 [pcc-hercules-cc.md](pcc-hercules-cc.md) 的谱系梳理）。Proteus 直接扩展该效用框架。

### 2. 三个核心机制【实证】

1. **延迟偏差（latency deviation）作为竞争信号**：不用绝对延迟差（LEDBAT 的坑），而用延迟的偏离/波动模式判断"是否与主流量发生了竞争"——信号更鲁棒。
2. **动态环境下的噪声容忍技术**：针对蜂窝等噪声场景的稳健判断。
3. **柔性效用函数：scavenger / primary / hybrid 三模式谱**【实证+论文摘要明文】：应用可指定介于拾荒者与主流量之间的**混合模式**（hybrid），并（据 Meng 学位论文摘要）可在运行中**实时调节优先级**——模块化架构把两种优先级的效用部件组合起来。

### 3. 效用函数构造【实证：官方代码库级，2026-10-11 补深——原【推断】至此对表修正】

PCC-Uspace 的 `pcc_utility_manager.cpp` 给出可运行的答案：

- **Scavenger 效用**（`CalculateUtilityScavenger`）：**U = r^0.9 − 11.35·L·r − 900·max(0, ∇RTT)·r − c_dev·σ(RTT)·r**。前三项即 Vivace 效用（指数 0.9、丢包系数 11.35、时延梯度系数 900，与 Vivace 论文参数同源），**第四项 RTT 偏差（rtt_dev）惩罚是 Proteus 的新增信号**——摘要所说"latency deviation"落实为独立于梯度的偏差项，其系数 c_dev 正是 README 中"scavenger 效用默认系数 0.0015"（CLI 可调）。让路机理：偏差惩罚随速率 r 线性放大，竞争一旦推高 σ(RTT)，高速率的边际效用迅速转负，梯度循环主动退让。此前笔记推断"竞争信号触发对高速率重罚"方向正确，但信号实体是 RTT 偏差方差而非绝对延迟差（后者正是 LEDBAT 的坑）。
- **噪声容忍三层机制**（原待办#2 的代码级答案：不是单一假设检验）：① "trending gradient"由各监测区间平均 RTT 历史的**线性回归**给出，回归残差 RMSE 同步算出；② 判据一（`DetermineToleranceGeneral`）：|回归梯度| ≤ 回归误差 → 判为噪声，梯度清零——"信号不显著于自身拟合误差就不罚"的显著性思想；③ 判据二（`DetermineToleranceInflation`）：EWMA（α=0.1）在线维护梯度均值与偏差，容许限 = 均值 ± 2.0×偏差，β=100 迟滞地板防微幅误触发，另有 inflated 区间占比的 EWMA 跟踪。另对短区间加保护：波动容忍比 >50 且 |梯度| < 1000/区间时长(ms⁻¹) 时梯度置零。这正是摘要"动态环境噪声容忍技术"的实体——蜂窝场景的抖动不至于被误读为竞争。
- **Hybrid 语义**（原待办#1 部分）：README 与代码一致——hybrid 带一个 **Mbit/sec 单位的速率切换阈值**（utility_parameters_ 存"rate bound"）：速率低于阈值 → Vivace（primary）效用；达到阈值 → 切换 Scavenger 效用（硬切换版 `CalculateUtilityHybrid`）。另有平滑变体 HybridVivace/HybridVivace2：超过阈值后把速率做 bound+(r−bound)×0.1 的压缩变换代入"完美效用"（假设零丢包、零 RTT 变化的效用上界），以加法（+U_vivace−U_perfect）或乘法（×U_vivace/U_perfect）修正实际效用——**边际增益在阈值以上被压平而非截断**，效用曲线保持连续。此前推断的"权重插值"不成立，实际是阈值门控+增益压缩。
- **实现载体**（原待办#5 答案）：用户态、UDT 分叉（src/core 保留 UDT 库），传输算法层用 **QUIC 兼容函数 API 与 QUIC 数据结构**（src/pcc/quic_types/），README 明言"应易于 QUIC 采纳"；三段结构 = 应用（src/app，pccclient/pccserver）/ UDT 库 / PCC 核心（src/pcc：监测区间队列 + 效用管理器，按字符串标签 Vivace/Scavenger/Hybrid/HybridVivace/HybridVivace2/HybridAllegro 分发）。命令行接口：`pccclient send <ip> <port> Vivace [utility_function] [utility_parameter]`——**效用函数是一等命令行参数**，应用层切换优先级无需改码。
- **诚实边界**：以上为仓库 master（2026-10-11 抓取）级事实，或含论文后的调演进；论文正文的泛函记号、让路时延与吞吐对比数字仍待 PDF（评估数字本轮零新增）。

## 评估【实证，摘要口径】

- 仿真（emulation）+ 真实网络（real-world）评估：作为拾荒者**显著优于 LEDBAT**（让路可靠性与自身吞吐两方面），作为主协议达到高性能。
- 应用级实验：显著改善**页面加载时间**与 **DASH 视频交付**；带宽受限环境下 hybrid 模式**显著降低卡顿（rebuffering）**——这是"优先级谱"价值的直接证据（视频连接在拾荒与主流量之间动态取舍）。
- 具体数字（让路阈值、吞吐对比百分比）摘要未给，需全文补。

## 批判性评估（Reviewer#2 视角）

1. **让路的可欺性**：延迟偏差信号若被恶意/病态流量制造，拾荒者会被持续压制——协议缺少对信号伪造的对抗分析（【推断】自评审视角，非摘要内容）。
2. **同族互让问题**：多个 Proteus 拾荒者之间、以及与 LEDBAT 混跑时的均衡行为（都让→带宽空转？）摘要未涉及；Hercules（2024）后来正面处理多连接异构混跑，恰是对这条缺口的回应。
3. **部署路径仍窄**：延续 PCC 家族"用户态/QUIC 载体"路线（参考文献含 PCC_QUIC 仓库），内核生态未动——与 Vivace 输给 BBR 的部署教训一致（见 pcc-hercules-cc.md 生态位分析）。
4. **拾荒者场景的规模**：评估以页面加载/DASH 为锚，企业级备份/CDN 回源等真实拾荒负载的长时行为（让-回振荡）覆盖不明【推断】。
5. 摘要级材料的固有局限：效用函数公式与噪声容忍算法已获**代码库级**核验（见设计节补深），但**让路时延、吞吐对比百分比等评估数字仍未核验**（本轮零新增）；且需注意 FRCC 视角的新批评——噪声容忍是统计缓解而非最坏情况保证，拾荒者在对抗性 jitter 下的可欺性比原先推断的更结构性。

## 实验扩展设计〔W：提案未实施，挂 labs/py/t2_cc〕

现有 t2_cc 三实验（e13_reno_sim 窗口仿真 / e14_rto_karn / e15_bufferbloat）全部是**窗口型启发式**；可补一个**速率型效用梯度**实验 `e16_proteus_playground`，把上文的代码级事实变成可跑仪器：

- **控制环**：沿用 e15 的确定性链路（容量 C + 队列 B），但发送端改监测区间制——每区间固定速率 r_t 发送，按补深得到的公式 U(r_t)=r_t^0.9−11.35·L·r_t−900·max(0,∇RTT)·r_t−c_dev·σ·r_t 计效用，±5% 试探梯度（对应 Hercules 三状态机的 probing 段），下一区间按效用梯度方向移动速率。
- **四景**：A 单流收敛至容量 C；B 双 primary 流看公平份额；C primary+scavenger（c_dev=0.0015）测**让路幅度与触发滞后**——scavenger 稳态速率比、竞争出现到明显退让的区间数；D 扫 c_dev ∈ {0, 0.0015, 0.015} 画"让路强度–自身吞吐"tradeoff 曲线（c_dev=0 应退化为 Vivace 不让路，作对照锚）。
- **判读纪律**（沿用 T2 labs 两级制）：行为观察级——"偏差惩罚使竞争下高速率边际效用转负→梯度退让"可在时间序列辨识；性能结论级结论不得出自该玩具模型（需真 netem/真机另行立项）。
- **进阶对齐 GenCC**：把效用函数抽成黑盒模块，接 5 条异构 (a,b) 需求连接、复现"最坏连接满足率"指标——与 [gencc-llm-cc.md](gencc-llm-cc.md) 的同款实验提案共用底座。

## 与知识库的关联（七代谱系中 Proteus 一环）

挂接 [pcc-hercules-cc.md](pcc-hercules-cc.md) 的 T2 谱系（Reno→CUBIC/BBR→PCC→Vivace→**Proteus**→Hercules→GenCC）：

- **对上游（PCC/Vivace）**：Proteus 证明 PCC 效用框架不止能优化单流性能，还能表达**优先级语义**——把"应用想要什么"从硬编码规则搬进效用函数，这是该框架表达力的第一次大幅扩展。
- **对下游（Hercules）**：Proteus 的多模式效用谱是 Hercules"每连接需求区间 (a,b) + 异构公平（HRF）"的直接前身；Hercules 把 Proteus 的离散模式插值细化为连续需求区间，并补上多连接混跑的均衡理论。GenCC 选 Hercules（而非 Proteus）作参考函数与初始化基线，正因为 Hercules 是这条谱系的最新收敛点。
- **作者谱系的关键人物**：Neta Rozen Schiff 是贯穿 Proteus（2020）→ Hercules（2024）→ GenCC（2026）的连线作者——三个节点是同一研究纲领（Akamai 场景驱动的效用函数工程）的三级跳。
- **生态事实**：PCC-Uspace 官方仓库（GitHub PCCproject/PCC-Uspace）的当前默认实现**就是 Proteus 架构**——它从论文变成了 PCC 项目的运行时本体。
- **谱系新挂两节点（2026-10）：Mutant 与 FRCC**——本库新精读的 [mutant-nsdi25.md](mutant-nsdi25.md)（NSDI'25）与 [frcc-nsdi26.md](frcc-nsdi26.md)（NSDI'26）把"学习型效用函数"主线放进更大的三分坐标系：
  - **Mutant = 主线的外部镜像**：同喊"没有一刀切 CC"，但解的方向相反——Proteus 在固定效用梯度框架内学"速率该多大"，Mutant 学"此刻该变形为哪个既有内核协议"（池内 11 个内核 CC，LinUCB 上下文臂 + 合作博弈 top-k 选池，k=6 处 best reward 70.65% 峰、k=11 反降约 27 个百分点）。部署路径也相反：Mutant 是内核模块（包住 tcp_congestion_ops 按 10ms 步长 mutate），Proteus 是用户态/QUIC 载体。两线有一个实验交汇点：Mutant 把 PCC 列入对照基线池。对 Proteus 的启示：**"优先级语义"与"专家切换"是异构性的两种分解**——前者把应用意图编码进效用函数（Proteus/Hercules/GenCC 一脉），后者把意图编码进选择策略。
  - **FRCC = 主线的反方证据**：Arun 等（SIGCOMM'22）不可能定理证明端到端 CCA 无法同时做到防饿死、容量扩展、低自诱导时延波动；FRCC（NSDI'26）据此弃"速率=拥塞信号函数"契约，改协调**流数份额**（排队时延/θ 契约、γD 容量探测、Z3 验证收敛域 6.6×，jitter 达 128ms 仍公平）。Proteus 的延迟偏差信号恰属被证明在最坏情况 jitter 下会饿死流的那类"速率-信号"契约成员——其回归残差+EWMA 噪声容忍是对信号噪声的**工程缓解**，不是最坏情况保证。谱系由此三分：**经验自适应**（PCC→Vivace→Proteus→Hercules→GenCC）、**元学习切换**（Mutant）、**可证明契约**（FRCC）。Proteus 是第一支的中点，也是唯一把"优先级语义"写进效用函数的节点。

## 全文核验待办（拿到 PDF 后补；2026-10-11 部分关闭）

1. 三模式效用函数具体形式 → **代码库级已落实**（Scavenger 四项式 / Hybrid 阈值硬切换 + 两个平滑变体），论文记号与参数表待核；
2. 延迟偏差信号定义与噪声容忍算法 → **代码库级已落实**（回归梯度 + 残差显著性 + EWMA 容许限三层），论文形式化待核；
3. 让路时延、与 LEDBAT 的吞吐对比数字、DASH 卡顿降低幅度 → **仍缺**（本轮零新数字）；
4. 与 N/多个拾荒者互让的实验 → 仍缺（Mutant 的 harm 度量提供了将来对照的现成指标族）；
5. QUIC 载体实现细节 → **代码库级已落实**（UDT 分叉 + QUIC 兼容 API + quic_types/）。

## snowball 清单

LEDBAT（RFC 6817，问题源头）、PCC Allegro/Vivace（前两代）、Hercules/LANMAN'24（直接后继，本库已精读）、GenCC（谱系末端，本库已精读）、Copa（NSDI'18，同期延迟敏感路线）、Orca（SIGCOMM'20 同会场的 DRL 混合路线，谱系旁支）；**2026-10 新挂**：Mutant（NSDI'25，元学习切换支）、FRCC（NSDI'26，可证明契约支，含 Arun SIGCOMM'22 不可能定理源头）——两篇本库均已精读；MPCC（CoNEXT'20，Rozen-Schiff 作者线的效用家族多路径分支，GenCC related work 引 [18] 提及）。
