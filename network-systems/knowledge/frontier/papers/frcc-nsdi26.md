# FRCC：可证明公平且鲁棒的拥塞控制（NSDI'26）— 精读笔记

## 元信息

- **作者**：Anup Agarwal（CMU）、Venkat Arun（UT Austin）、Srinivasan Seshan（CMU）；shepherd：Srikanth Sundaresan；扉页题献 Prateesh Goyal
- **会议**：USENIX NSDI 2026（第 23 届，2026-05-04~06，Renton WA，ISBN 978-1-939133-54-0），pp. 2755–2778
- **本地 PDF**：`data/venues/pdf/nsdi/2026/0975-frcc-towards-provably-fair-and-robust-congestion-control.pdf`（**无 arXiv 版**，本笔记唯一文本源；USENIX 页 /conference/nsdi26/presentation/agarwal-anup）
- **代码**：[108anup/frcc](https://github.com/108anup/frcc)（主仓 + frcc_kernel 内核模块 + cc_bench 基准三仓库，含 Z3 证明代码；未含 BBRv3 与 parking lot 复现脚本——分别在独立 VM 跑）

## 一句话与向外行解释

- **一句话**：第一个在**最坏情况 jitter 模型下可证明避免饿死**的端到端 CCA——不再用拥塞信号协调"公平速率"，改为只协调"流数（公平链路份额）"，链路容量由各流独立探测估算。
- **向外行解释**：现有 TCP 分带宽像靠"水位"约定各拿多少：水位尺（丢包率/时延）上的刻度决定每人的速率。但尺子有渐近线——容量越大，同一格噪声对应的速率差越离谱，于是有人被饿死。FRCC 换了约定：水位只广播"屋里应该有几个人"（份额天然 ≤1，噪声影响有界），"房间多宽"由每人定期发一大摞包自己探。代价：必须故意制造比噪声更大的时延波动——这正是绕开不可能定理的钥匙。

## 问题定义

1. **饿死不可能定理（Arun 等，SIGCOMM'22 [3]）**：端到端 CCA 无法同时满足：
   - (P1) 避免饿死（吞吐比有界，s-fairness）；(P2) 扩展到任意大链路容量（f-efficiency）；(P3) 自诱导时延波动小（delay convergence）。
   - 所有抗 bufferbloat 的 CCA（BBR/Copa/Swift 等）满足 P3 或波动随容量消失，于是在常见 Internet 抖动下饿死流——开场实验：RTprop 10/20/30ms 三流下 BBR 饿死 10ms 流（Fig.1）；R=32ms 且一条流有 32ms ACK 聚合时 Copa/Cubic 饿死流（Fig.2）；附录 E 补充 BBRv3、Reno 同样饿死。只针对端到端方案——XCP/公平队列等网内机制因部署难（改头部、加密不兼容）被排除。
2. **根因是契约（contract）里的渐近线**：CCA 用"速率=拥塞信号函数"协调公平——Reno：rate∝1/√loss；Vegas：α/delay；Swift：1/√delay。小噪声被放大为大速率误差 → 各流对"公平速率"分歧 → 饿死且随容量恶化（Fig.3/4 的两场景不可分辨论证）。
   - **为什么几十年没解决**：不存在同时无渐近线、可扩展、单调下降的速率-信号曲线（单调性防正反馈）；调参只搬移渐近线——Vegas 增大 α 能在 100Mbps 忍 10ms jitter，但 1Mbps 时排队涨到 1s、1Gbps 时渐近线复现；改契约形状（1/delay²）不行；Cmax·e^{-delay} 只能靠放弃扩展性消渐近线。
3. **容量估计是独立的老大难**：packet-pair/train 与 max-ACK-rate 在有竞争流时测的是可用带宽/渐近色散率而非容量（Dovrolis 等）；探测必须 > C·ΔR 才能从噪声里分辨排队，而 C 恰是要估的量——鸡生蛋。
4. **立场声明**：同 CCA 同 dumbbell 的 per-flow 吞吐公平都普遍失败，coexistence/应用级公平等"更高理想"之前，先把基本盘做对。

## 设计四件套

1. **流数契约换掉速率契约（insight 1）**：
   - 协调量改为 fair link fraction / 流数（变量代换 current/target_flow_count = 1/link_fraction）；契约 `NT = 排队时延/θ`（即 target_link_fraction = min(1, D/delay)）。
   - 稳态：NT=NG（真实流数）、每流排队 θ·NG、吞吐 C/NG、利用率 100%。份额有界 ⇒ 噪声 ΔR 只造成加性误差 ΔR/θ。
   - **契约形状的三角权衡**：形状同时决定 (M1) 时延随流数增长、(M2) jitter 容忍、(M3) 多瓶颈公平。线性契约（FRCC）时延随流数线性涨但保多瓶颈性质；对数契约 delay=θlog(NC) 是 M1/M2 最优（乘性误差有界 e^{±ΔR/θ}）但破坏 M3——弃用。
2. **"够用即可"的容量探测（insight 2）**：
   - 估计只需准到能判断"当前份额在目标之上还是之下"。probe 尺寸 `E = γ·ĉNT·rtput·D`，制造 γD 秒超额时延；实测超额时延与 γD±D 比较：>γD+D 说明吞吐超份额，<γD−D 说明不足。误差界 `ĉNT/ĉNC = γR·(cNT/NC) ± 1/γ`（γD≥ΔR 时）。
   - **探测生命周期**（Fig.8）：cwnd 在一个 RTT 内缓升缓降（压振荡，Fig.11）；等 2 个 RTT 让多跳/反馈延迟瞬态消散；再取 probe 内 min-RTT 与前槽 min-RTT 之差作超额时延。
   - **副产品（独立贡献）**：首次记录 cwnd 型 CCA 的 ACK-clocking 瞬态——多跳下 probe 初始超额时延大于探测包传输时延（Fig.9）；异 RTprop 流在 probe 期出现衰减振荡（Fig.10）。与 jitter 无关、包级仿真可复现、此前无文献。
3. **BBR 式轮/槽随机化（对付错误源 E3）**：
   - 错误三分法：E1 网络抖动；E2 多跳+异 RTprop+包交错（非抖动也出现）；E3 自诱导探测波动。E3 单侧（探测只升 RTT、只降吞吐）→ min/max 滤波消化；吞吐必须在**包定时 RTT 对齐区间**测（非对齐区间可测出 0 或 C，§B.3；多区间平均最坏情况下无增益）。
   - 时间结构：轮内分槽，每流每轮均匀随机选恰一个 probe 槽、其余 cruise 槽；槽长 4×maxRTT；槽数动态 k·ĉNT（k=2）clamp [Kmin=6, Kmax=20]（BBR 用 8 槽）。
   - 碰撞时超额时延叠加 → 低估容量 → 该流让带宽，但碰撞对称等概率，期望公平；特定流不碰撞概率 → e^{-1/k}。RTprop 探测每 TR=30s 把 cwnd 降到 4 包、持续一个"max RTT"（Rmax=100ms + 最大槽时延）排空队列——**假设 NTP 时钟同步**（<10ms 精度；BBR 式隐式同步 empirically 总对齐但无证明）。pacing 2·cwnd/R̂。
4. **比例式 cwnd 更新 + 分层形式化分析**：
   - 更新规则（Alg.1）：按 ĉNC 与 ĉNT 之差比例更新（α=1）；主线更新只缩放排队部分 `target_cwnd = cwnd·(R̂+θĉNC)/(R̂+θĉNT)`（比备用全缩放更稳、不需 θNT>R 条件）；clamp [ĉNT/δL, ĉNT·δH]（δH=1.3/δL=1.25）压制噪声误动作——无 jitter 收敛到不动点，有 jitter 收敛到不动点邻域，clamp 越紧区域越小但收敛越慢。
   - **证明方法论**："流体参考执行"（无 E1/E2 的平行执行）定义真值 → 推估计界 → 代入更新规则得状态转移函数 → 四种设定分别分析：① 理想链路 NG 流（定理 6.1：精确收敛 C/NG、RTT=R+θNG，指数快）；② jittery 链路 2 流（定理 6.2：**Z3 SMT** 验证收敛到 6.6× 区域；主更新的 Z3 超时，定理被迫用备用更新）；③ 探测碰撞（五种对齐情形相图，Fig.14/16：不碰撞/同步/顺序更新收敛，全重叠不改份额，部分重叠一让一得但等概率抵消）；④ 流体模型异 RTprop/多瓶颈（sympy secant 法数值求偏置固定点）。收敛 O(NG·log BDP) 个 RTT。

## 评估要点（只列读到的数字）

- **实现/环境**：Linux 内核可插拔模块；mahimahi + mininet；对照 Cubic、Reno、BBRv1（内核 5.15.0）、BBRv3、Copa。
- **默认设置**：dumbbell C=48Mbps、R=50ms、3 流、buffer=∞（Reno/Cubic 给 3BDP 防 cwnd→∞）；每实验 5 分钟、第 3 分钟起取稳态；tcpdump 在发送端测吞吐/RTT；指标 JFI + 吞吐比 + RTT + 收敛时间。
- **参数**：γ=4、α=1、δH=1.3、δL=1.25、D=θ=10ms、TR=30s、TP=1RTT（作者注明：设计目标是容忍最坏 10ms jitter，实验实际能忍更多）。
- **无抖动扫参**（流数 1–8、容量 12–96Mbps、RTprop 10–200ms——作者称已是 mahimahi 极限）：除 Copa 高 RTprop 外全员 JFI≈1、利用率约 100%。
  - RTT-vs-RTprop 斜率：Reno/Cubic=4、BBR=2、FRCC/Copa=1；FRCC 的 RTT **不随容量变**、随流数线性 +θ/流（RTT=R+θNG）。
  - 对照机理直读：BBR（αBBR 包/流，RTT=2R+NG·αBBR/C）与 Copa（RTT=R+NG/(δ·C)）的排队时延随容量消失——正是其饿死机理。
- **抖动场景一（异 RTprop）**：RTprop 10/20/30ms 三流扫容量：FRCC 比≈1；BBR 随容量饿死短 RTprop 流；Copa 不公平随容量上升。
- **抖动场景二（ACK 聚合）**：R=32ms、f0 有 32ms 聚合，扫聚合量：FRCC 在 jitter 达 **128ms（调参值 D=10ms 的 10×）**仍大致公平；Copa/Cubic/Reno 饿死（方向各异）；BBR 轻微不公平。
- **悬殊 RTprop**：两流 RTprop 比最高 64×：FRCC 吞吐比介于 1 与 RTT 比之间，优于所有对照。
- **Parking lot**（C=100Mbps、RTprop=10ms）：FRCC 比落在 hops 与 hops² 之间（与 §6.5 固定点分析一致）；Copa≈hops（比例公平）；BBR/Cubic 差于 hops²。
- **理论-实验对照**：定理 6.2 界 6.6×（若 jitter 使一流 RTT 翻倍可放大至 13.2×），实测比≈1——界松但实测好。
- **收敛速度**：8 流错峰进入（90s 间隔、共 720s、96Mbps/50ms），实际收敛数十秒；4 流时一轮 = 8 槽 × 360ms ≈ 3s（BBR 一轮 8·R=0.4s）。
- **多流上限**（附录 E，RTprop 降至 10ms 跑）：≤10 流 JFI≈1；>10 流撞 Kmax=20 clamp，碰撞增多出现不公平。
- **buffer 需求**：稳态排队 O(NG·D)，相对 jitter 而非 RTprop——例：RTprop=100ms、4 流、D=10ms 只需 40ms 缓冲（Reno/Cubic/BBR 需 O(RTprop)=100ms）。

## 批判性评估（Reviewer#2 视角）

1. **定理覆盖面窄于叙事**：6.6× 界仅对 **2 流**（Z3 求解时间随 NG 爆炸），NG>2 与带碰撞情形是 conjecture；证明依赖附录 C.2 的 7 条化简假设——槽/轮对齐、同步更新、RTprop 已知（A1/A7）、RTT/吞吐误差单侧（作者自己承认 A7 现实不成立、"历史遗留希望移除"）、定理还被迫用更不稳的备用更新。6.6× 离工程意义的"公平"很远——真正撑结论的是实测比≈1：理论给的是"饿死不可能"级保证，不是公平性保证。
2. **实用化三缺口（作者自认 L1–L3）**：浅 buffer/丢包处理/短流与应用受限流未做；与其他 CCA 共存未做；**收敛数十秒**在流 churn 场景接近不可用（作者称最致命）。叠加：θNG 排队随流数线性涨（10 流 +100ms）；RTprop 探测的 NTP 同步是部署硬假设；>10 流进入不公平区。
3. **评估规模与 P2 主张脱节**：扫参 12–96Mbps、parking lot 100Mbps；"扩展到任意大容量"全靠理论背书，无高速率实验、无真实 Internet 验证；多瓶颈偏置最坏 hops²（差于 Copa 的比例公平），只能加大探测 γD 换公平——时延-公平张力未闭环。
4. **方法论亮点（反向公允）**：最坏情况非确定 jitter 模型 + Z3/sympy 形式验证 + "先定保证再倒推设计"，与同组 CCmatic（NSDI'24）一脉相承；§5.3.2 ACK-clocking 瞬态是独立新贡献；假设、失败路径、参数敏感性的披露诚实度高（含"deprecated 硬编码槽长"这类过程性记录）。

## 作者自述的未来方向与影响（§8 Discussion）

- **三个未来方向**：① 浅 buffer——改用基于丢包的契约（但 Reno 锯齿在 buffer<BDP 时利用不足，需重设计）；② 把公平率编码进时延的**频率/模式**而非幅度（AIMD-on-delay 提案 [3] 在多瓶颈无 jitter 时也会饿死 [2]）；③ 加速收敛——缩短探测槽/减少槽数，用"特定场景的轻度不公平"换收敛时间，保住 Fig.1/2 的核心饿死问题的解。
- **四条影响宣言（takeaways）**：FRCC 可在补齐局限后部署；其部件（份额协调/容量估计/瞬态分析）可复用于其他 CCA 设计；若后续证明端到端公平的代价不可承受，反而**加强网内方案或 Internet 过度供给的部署论证**；以及方法论声明——"先假设网络模型与性能保证、再倒推设计"值得推广到其他网络控制算法。

## 与知识库的关联

- **[pcc-hercules-cc.md]（谱系定位）**：FRCC **不是**学习型/优化型 CC——是 delay-based 家族（Vegas/Copa/Swift）的契约理论改宗者。PCC 七代主线把"目标"装进效用函数（学什么），FRCC 把"协调信道"装进拥塞信号本身（什么能被鲁棒通信）——正交：前者答"优化什么"，后者答"信号里还能可靠传什么"。可在该笔记谱系表加一行：**契约理论+形式化验证｜FRCC｜排队时延｜流数契约+容量探测｜s-fairness（6.6× 界）**。部署叙事也相反：学习型押 QUIC 用户态，FRCC 押 Linux 内核模块。
- **[gencc-llm-cc.md]（对照）**：GenCC 让 LLM 进化效用函数冲性能；FRCC/Contracts（[2]）证明**契约形状本身**才是饿死根底——生成式 CC 若不做契约级形式检查，jitter 饿死就潜伏在 30s 测试窗口外（正是 GenCC 批判第 2 条"收敛性零证明"的精确理论版）。两篇 2026 工作括住"设计自动化 vs 形式保证"光谱两端。
- **TOPICS T2（knowledge/topics/T2-congestion-control-and-performance.md）**：饿死定理与契约透镜是教材（AIMD/max-min 公平）之后的前沿延伸——"公平性问题不是收敛到哪个点，而是噪声下能否就点位达成一致"。
- **labs/py/t2_cc**：e13 Reno / e14 RTO / e15 bufferbloat 是天然复现挂点（实验草案见下）。

## snowball 待读清单

1. **Starvation in End-to-End Congestion Control**（Arun/Alizadeh/Balakrishnan，SIGCOMM'22 [3]）——FRCC 绕开的不可能定理原文（CBR-delay 最坏模型）。
2. **Towards Provably Performant Congestion Control / CCmatic**（Agarwal 等，NSDI'24 [1]）——同一第一作者的反例引导 CCA 综合，方法学前作；浅 buffer 的额外权衡也在此。
3. **Contracts: A Unified Lens on Congestion Control**（Agarwal/Arun/Seshan，arXiv:2504.18786 [2]）——FRCC 所用契约框架的完整理论（有 arXiv 版，可走核验通道）。
4. **Copa**（Arun/Balakrishnan，NSDI'18 [5]）——被证饿死的 delay-based 基线，δ 参数的原始权衡。
5. **Prudentia: Findings of an Internet Fairness Watchdog**（Philip 等，SIGCOMM'24 [29]）——Internet 尺度不公平实证，问题规模的外部佐证。

## 实验扩展设计（挂 labs/py/t2_cc，E 级草案）

> **实现状态（2026-10-31）：e16/e17 已落地为 labs/py/t2_cc/e32_contract_noise.py 与 e33_frcc_lite.py（labs 全局编号顺延为 e32/e33），run_all 33/33 exit 0。e18 尚未实现。** 实测战果：①流体解金标准（FRCC-lite 固定点 q²−18q−30=0 → 比值 1.102）与离散仿真**逐位吻合**；②e16 金标准先行纪律纠正手算 1 处（Reno 均衡丢包 l*∝N²/C²，C=100 时为 0.032 而非 0.32——丢包信号随容量平方收缩，Reno 在高速下比 Vegas 更脆弱，E(1000)=0.9435）；③AIMD 对纯时延 jitter 免疫属模型范围注记（饿死定理对 AIMD 需 ACK 乱序对手模型），按负结果协议入账。

- **e16 契约误差放大的数值实验**（纯 stdlib，零网络依赖，小时级）：
  - **H1**：速率型契约（Vegas α/d、Swift d^{-1/2}、Reno loss^{-1/2}）在固定噪声 ΔR 下，推断目标速率的乘性误差随容量 C 无界增长（渐近线效应，对应 Fig.4 左）；FRCC 分数契约（NT=delay/θ）误差有界（加性 ΔR/θ，对应 Fig.4 右）。
  - **方法**：对四类契约函数注入 ±ΔR 噪声，扫 C∈[10,1000]Mbps × ΔR∈{1,5,10}ms，输出"推断速率误差 vs C"曲线族。
  - **判据**：速率契约误差随 C 上扬、分数契约水平。**证伪点**：分数契约误差亦随 C 发散（θ 与 C 出现隐耦合）则 H1 不成立。
- **e17 FRCC-lite 离散仿真**（仿 e13_reno_sim 的 RTT 级 stdlib 模型 + 非确定 jitter box）：
  - **H2**：dumbbell + 延迟 ≤D 的对抗性 jitter box 下，简化 FRCC（流数契约、E=γ·ĉNT·rtput·D 探测、随机 probe 槽、比例更新+clamp）的吞吐比不随 C 增长；AIMD 基线比随 C 上升（饿死趋势）；槽数 clamp Kmax=20 且流数 >10 时不公平重现（附录 E 结论）。
  - **判据**：吞吐比/JFI 两条曲线（vs C、vs 流数），FRCC-lite 比值与 C 无关且 ≤6.6×。**证伪点**：FRCC-lite 比值与 C 同阶增长、或基线在异 RTprop 下不出现不公平放大。
- **e18 parking-lot 偏置固定点复算**（sympy；可选 WSL2 netem 真网验证）：
  - **H3**：数值解论文式 (D.1)/(D.2) 的偏置固定点，吞吐比落在 hops 与 hops² 之间、随 γD/R 增大趋近 1（复现 Fig.18 趋势）。
  - **判据**：单调性与包络形状同论文。**证伪点**：secant 法不收敛或固定点不唯一——数值稳定性问题本身按负结果协议登记。**真网可选**：netem 给一条流的 ACK 路径加 burst 聚合，复现 Cubic 饿死（Fig.2 缩小版），与 e15 bufferbloat 并读。
