# Credence：用 ML 预测增强交换机共享缓冲（NSDI'24）— 精读笔记

## 元信息

- **论文**：Credence: Augmenting Datacenter Switch Buffer Sharing with ML Predictions
- **作者**：Vamsi Addanki、Maciej Pacut、Stefan Schmid（TU Berlin；ERC consolidator 项目 AdjustNet 资助）
- **venue**：USENIX NSDI 2024（21st，Santa Clara，pp. 613–625）
- **本地 PDF**：`data/venues/pdf/nsdi/2024/0348-credence-augmenting-datacenter-switch-buffer-sharing-with-ml.pdf`（23 页；pypdf 抽取质量良好，Abstract/设计/评估核心段全文通读）
- **artifacts**：[inet-tub/ns3-datacenter](https://github.com/inet-tub/ns3-datacenter)（NS3 + 训练代码）
- **读法**：本库语料 nsdi/2024；论文自述"首个用预测增强缓冲共享的尝试"

## 一句话与向外行解释

- **一句话**：让 drop-tail 交换机"假装"拥有 push-out 能力——ML oracle 预测"这个包在 LQD（Longest Queue Drop）算法下最终会不会被挤出去"，是则在到达时刻直接丢弃（push-out ≡ 提前 drop），用预测换反悔权：预测完美时竞争比 1.707（=LQD），预测任意烂时退到 Complete Sharing 的 N 保底，中间平滑过渡。
- **外行解释**：交换机芯片里所有端口共享一块越来越小的缓冲。教科书最优的用法需要"反悔"能力——先收下包、必要时再挤出去（push-out）——但商用芯片只支持"到了就收或就丢"（drop-tail）。Credence 的洞察：如果机器能猜到"这个包反正会被挤出去"，当场丢掉它效果完全等价。猜得准就逼近最优，猜错了也有保底，不会比最笨的算法差。

## 问题（为什么难）

1. **缓冲萎缩 × 微秒级突发**：buffer-per-port-per-Gbps 随芯片代际持续下降（缓冲成本无法随容量线性扩展），数据中心流量在微秒尺度 bursty，共享缓冲的分配决策直接决定丢包与吞吐——大型数据中心测量研究（引文 [22]）明确呼吁更好的缓冲共享算法。
2. **push-out 的硬件鸿沟**（论文 Table 1 竞争比谱系）：
   - Complete Sharing N+1；Dynamic Thresholds O(N)（下界 Ω(√(N/log N))）；Harmonic ln(N)+2；
   - LQD（push-out）1.707；LateQD（clairvoyant）1；**Credence min(1.707·η, N)**；
   - 确定性 drop-tail 有 Ω(log N / log log N) 下界——drop-tail 存在性能天花板，天花板之上只有 push-out；但交换机（含可编程交换机）的 traffic manager 是黑盒，仅暴露 DT 的单参数，无 push-out 支持。
3. **drop-tail 两难是结构性的**：proactive drop（缓冲未满也丢、为未来突发留空间——突发不来即浪费，Fig.3 场景）vs reactive drop（满了才丢——长队列垄断缓冲、其他口短突发饿死，Fig.4 场景）。二者是同一枚硬币两面，在线性（未知未来）使然，调参无解。
4. **盲信预测的两个坑**（§2.3.2，全文最精彩的分析）：
   - 全 false positive → 丢光所有包，竞争比无界（∞-robust）；
   - **单个** false negative 即可造成永久伤害：队列被填到 B−1 后一个 FN 把它推到 B，此后每个 timeslot 该队以 1 包/s 速率维持满占用，其他口的包全被 reactive drop——误差随时间累积，N 个 FN 就能把朴素算法拖到 Complete Sharing 水平。

## 设计（Algorithm 1 三件套）

1. **核心观察**：每个 push-out 算法都可转化为 drop-tail 算法——"push out 一个包"等价于"该包到达时就丢弃"——只需对未来的有限可见性；数据面可编程化 + in-network ML 预测恰好提供了这种可见性。
2. **阈值 = 虚拟 LQD（影子算法）**：
   - Credence 把阈值当作"影子 LQD 的队列长度"维护：每包到达给本口阈值 +packet size；若阈值总和 Γ=B 则先减**最长**队列的阈值再加本口（复刻 LQD 的挤最长行为）；离开则减；纯加减法；
   - 丢包判据：`qi ≥ Ti` 直接丢；`qi < Ti` 且缓冲未满时才询问 oracle——预测"drop"则丢，否则收；
   - 即在 drop-tail 硬件的计数器里影子运行一个 LQD，预测只负责对齐"影子会挤掉谁"。
3. **Safeguard 兜底**：最长队列 < B/N 时无条件接受（依据：缓冲满时最长队列必 ≥ B/N，LQD 也挤不出比 B/N 短的队列）——保证任意大预测误差下仍 N-competitive。
4. **理论保证**（Theorem 1，证明在 Appendix C；Lemma 1 给吞吐 ≥ LQD(σ)/η，Lemma 2 给 ≥ OPT/N）：
   - 竞争比 = min(1.707·η, N)；η 为 Def.1 误差函数：LQD(σ) / FollowLQD(σ − φ′TP − φ′FP)——FollowLQD 是无预测的同阈值 drop-tail 算法（Appendix B），误差定义与算法自身状态/动作解耦（训练无需枚举算法状态）；
   - η 闭式上界 (φ′TN+φ′FP) / (φ′TN − min((N−1)·φ′FN, φ′TN))——false negative 权重更大（呼应 §2.3.2 单 FN 永久伤害）；
   - **与 B 无关**：浅缓冲、深缓冲通吃；
   - 满足 algorithms-with-predictions 三性质：1.707-consistent（完美预测）、N-robust（任意误差）、smooth（随 η 线性退化）。
5. **ML oracle 刻意极简**：
   - 任务 = 二分类：预测 LQD 是否会丢此包（TP/FP/FN/TN 四类，Fig.5 混淆矩阵）；
   - random forest（p4/可编程硬件已有线速 RF 实现先例，引文 [4,17,31]）；仅 **4 特征**：队列长度、共享缓冲占用、二者的 baseRTT 尺度 EWMA；深度 4、4–8 棵树（参数扫描后取 4 棵）；
   - 开销：找最长队列 O(N)（Tomahawk4 仅 64 口；可用 [52] 近似到 O(1)，或只维护 > B/N 的队列列表），阈值记忆 O(N)；
   - 作者明言：完整硬件落地需交换机厂商介入（缓冲管理是黑盒），本文意在唤起厂商注意基本组件。

## 评估要点（NS3 仿真，只列读到的数字）

- **环境**：NS3 内嵌 Python（pybind11 + scikit-learn RF）；leaf-spine 256 服务器 / 4 spine / 16 leaf，10Gbps 链路，4:1 超售，传播 3μs/链路（base RTT 25.2μs），5.12KB buffer/port/Gbps（对齐 Broadcom Tomahawk）。
- **负载**：websearch 流量分布，load 20–80%；合成 incast（分布式文件存储 query-response，每服务器 2 query/s，burst 10–100% B；脚注：burst > 100%B 时任何算法都救不了，该归 CC/调度管）；传输协议 DCTCP 与 PowerTCP；对照 DT（商用默认）、ABM、LQD。
- **oracle 训练**：LQD 采集包级 trace（每包 5 元组：队列长/均值队列长/占用/均值占用/accept-or-drop），train split 0.6，仅用 websearch 80% load + burst 75%B + DCTCP **单点**训练，全部实验共用同一模型（评估换 seed、换负载、换 burst）；accuracy 0.99、误差分 1/η=0.996、precision 0.65、recall 0.35、F1 0.45（作者注：高 accuracy 系数据偏斜——拥塞非持续）。
- **指标**：95-pct FCT 三分类——short（≤100KB）/ incast 流 / long（≥1MB），加 99-pct 共享缓冲占用（Fig.6d/7d 实际报 99.99-pct）；FCT CDF 在 Appendix D。
- **burst 吸收（incast 95-pct FCT 改善）**：
  - burst=50%B、load 20–80% 扫描（DCTCP）：vs DT 95.50%、vs ABM 95.53%；
  - load 40%、burst 10–100% 扫描（DCTCP）：平均 vs DT 95%、vs ABM 96.92%（小 burst 时与 DT/ABM 持平，大 burst 拉开）；
  - PowerTCP 下：平均 vs DT 93.27%、vs ABM 93.36%——高级 CC 也替代不了缓冲侧治理；
  - **吞吐声明 1.5x**（abstract/intro；正文主体指标是 FCT）。
- **long flows（95-pct FCT 改善）**：vs ABM 平均 28.49%（80% load 时 49.34%）；burst 扫描最高 22.02%（平均 12.02%）；PowerTCP 下 vs DT 3.31%、vs ABM 17.35%（burst=100%B 时 5.49% / 24.09%）；short flows 与现有方法持平。
- **缓冲利用**：DT（ABM）平均比 Credence 低用 3.77%（18.68%）缓冲空间——省下的缓冲换的是更差 FCT；Credence 随 burst 增大高效用满缓冲。
- **意外发现：ABM 的 RTT 敏感性**（Fig.9，RTT 64/32/24/16/8μs 扫描）：8μs 下 ABM 的 incast FCT 比 Credence 差 97.73%，与 ABM 原文结论相悖；归因：ABM 只优待首个 RTT 的包、视其余为稳态流量，而真实突发持续多个 RTT、CC 收敛也需多个 RTT。Credence 无参数、无此假设。
- **误差鲁棒性**（Fig.10，人工按概率翻转预测）：0.001 时贴住 LQD、0.005 内接近、**0.01 开始发散**、0.1 显著恶化；脚注 8 承认发散幅度受 minRTO（10ms）超时支配，**不受**理论 O(N) 界保护。

## 批判性评估（Reviewer#2 视角）

1. **训练-部署闭环断裂**（作者 §6.1 自认）：ground truth 是"同一流量下 LQD 会怎么丢"，但现实交换机跑不了 LQD、采不了 trace；补救愿景（虚拟 LQD 计数器从真实交换机导出、粗粒度即可）零实现零评估。单点训练（一个 load × 一个 burst × 一种 CC）的分布外泛化只靠"换 seed 换条件"隐式检验。
2. **oracle 质量与评估区间的错位**：F1=0.45 的模型落在理论谱系中段偏右——95% 级的改善全由这个平庸模型撑住，反证 robustness 兜底值钱；但"完美预测逼近 1.707"一端从未被实验触及（没有高精度 oracle 消融，consistency 只有理论值）。
3. **理论与实验目标错位**：竞争比是非响应式（non-responsive）流量模型下的吞吐保证，作者自认真实流量受 CC/重传影响是 responsive 的；FCT 退化由超时主导、无界。理论卖点与系统评估之间隔着一层未量化的映射。
4. **零硬件证据**：连 P4 原型都没有（"requires switch vendor involvement"），NS3 里预测查询走嵌入式 Python 解释器——每包 RF 推理的真实线速开销、SRAM 占用未测；256 服务器单租户、无 RDMA/大象流混合场景（那是姊妹篇 Reverie 的地盘）。

## 与知识库的关联

- **两端治理对照**：[mutant-nsdi25.md](mutant-nsdi25.md) 在端侧用在线 RL 选 CC 专家、[frcc-nsdi26.md](frcc-nsdi26.md) 在端侧做可证明公平的 CC——Credence 在**交换机缓冲侧**做可证明竞争比的分配；三者共同勾勒"传输层治本（少制造拥塞）vs 交换机层治标（拥塞来了怎么分缓冲）"的两端；FRCC 与 Credence 是"形式化保证 + 学习"混合范式在两层的平行展开。
- **ML 进网络的复杂度谱系**：[netllm-sigcomm24.md](netllm-sigcomm24.md) 是 LLM 通吃网络任务的激进端，Credence 是 4 棵深度 4 的 RF 极简端——后者证明"小模型 + 理论兜底"也能解锁大收益；与 SPIN/Mutant 的"约束下小 ML"取向一致。
- **TOPICS T2 bufferbloat 域**：`knowledge/topics/T2-congestion-control-and-performance.md` 与 `labs/py/t2_cc/e15_bufferbloat.py` 的教训是"大缓冲藏住拥塞信号、吞吐不涨时延爆涨"（512KB vs 64KB 实测 1037ms vs 124ms）——bufferbloat 论"缓冲别太大"，Credence 论"缓冲变小之后怎么分"，同一问题在缓冲谱系两端的政府学；ABM 在 8μs 低 RTT 崩掉正是 T2"缓冲量级由 BDP=带宽×RTT 定"的又一实证。
- **同会同作者姊妹篇 Reverie**（本地 PDF `data/venues/pdf/nsdi/2024/0296-reverie-low-pass-filter-based-switch-buffer-sharing-for-data.pdf`，Credence 正文引文 [2]）：同一作者群（Addanki/Schmid）在共享缓冲治理上的另一路线——低通滤波 vs ML 预测，可对比精读。

## snowball 待读清单

1. **ABM**（SIGCOMM'22，引文 [1]，同作者前作）——被对照的 SOTA；Credence 发现其 RTT 敏感性与原文矛盾，回读验证这一反例。
2. **Reverie**（NSDI'24，引文 [2]）——低通滤波缓冲共享（RDMA+TCP 场景），PDF 已在库，直接精读对比。
3. **Algorithms with predictions 理论线**（引文 [42,46] 及其所引）——consistency/robustness/smoothness 框架的源头，Credence 的理论骨架全出于此。
4. **in-network RF 可行性**（引文 [17] 多 Tbps 流量分类、[4,31]）——"RF 能上 p4 线速"这一部署前提的证据强度。
5. **微秒级突发测量研究**（引文 [22]）——问题设定的实证出发点（大型数据中心缓冲行为与丢包）。

## 实验扩展设计（E 级草案，挂 labs/py/t2_cc 域）

> **实现状态（2026-10-31）：E-草1 已落地为 labs/py/t2_cc/e35_credence_sim.py（35/35 exit 0）**——恶霸模式复现两难（CS 短口 0 vs LQD 450）与 DT 隔离效应；p=0 Credence 总吞吐 = LQD（比 1.000）且短口吞吐 ≥50%×LQD；p 扫描确认平滑退化（p=0.005 比仅 1.004）、有界保底（p=0.5 比 1.18 ≤ CS 1.30×1.5）。E-草2（RF 分布外泛化）与 E-草3（CC 交互）未实现。

- **E-草1 · 两难消除与理论曲线复验**（H1：drop-tail 两难可被"预言式预留"消除，退化服从 min(1.707η, N)）
  - 方法：纯 Python 离散时间 output-queued 模拟器（N 口 / 共享 B，与 e15 同框架），复刻论文 Fig.3/Fig.4 两类到达序列（单口大突发、多口突发+短突发），对照 DT / Complete Sharing / Oracle-Credence（用真实未来当预测）/ Noisy-Credence（按概率 p 翻转预言）。
  - 判据：吞吐比 vs p 曲线在 [0, 0.1] 内与理论界同数量级、0.01 附近出现拐点（对齐论文 Fig.10）。证伪点：实测退化斜率远陡于线性，或拐点位置随 N 漂移。
- **E-草2 · oracle 分布外泛化**（H2：4 特征 RF 的单点训练可跨负载迁移）
  - 方法：用 E-草1 模拟器造多组（load × burst × RTT）LQD ground-truth trace，留一法训练/测试同款 RF（depth 4、4 树），报告跨分布 precision/F1 与 η。
  - 判据：分布外 η ≤ 1.5 即"可迁移"。证伪点：分布外 η 爆炸（>10）——正中论文最大软肋（单点训练），对 §6.1 愿景构成负面证据。
- **E-草3 · 缓冲策略 × CC 交互**（H3：Credence 增益方向跨传输协议一致，即"oracle 与 CC 解耦"）
  - 方法：用官方 artifacts（inet-tub/ns3-datacenter）替换 CC（DCTCP/PowerTCP/BBR），测 short/long/incast 三类 95-pct FCT。
  - 判据：增益符号跨 CC 一致。证伪点：某 CC 下缓冲占用模式改变导致预测系统性失准、Credence 反而劣于 DT。远程算力不可用时降级为 E-草1（本地可跑；按运行边界，单机 smoke 不构成实验结论）。
