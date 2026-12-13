# Online-Learning 拥塞控制主线：PCC/Vivace + Hercules 合并精读

- **论文 A**：PCC Vivace: Online-Learning Congestion Control — Mo Dong, Tong Meng, Doron Zarchy, Engin Arslan, Yossi Gilad, Brighten Godfrey, Michael Schapira，[USENIX NSDI 2018, pp.343–356](https://www.usenix.org/conference/nsdi18/presentation/dong)（被引 570+）。前作 PCC Allegro（NSDI 2015）；后续 PCC Proteus（SIGCOMM 2020，多优先级效用函数）；[官方用户态实现仓库](https://github.com/DengYongBigo/PCC-Uspace)（基于 UDT 框架，QUIC 兼容 API）。
- **论文 B**：Hercules: Heterogeneous Requirements Congestion Control Protocol — Neta Rozen-Schiff, Amit Navon, Itzcak Pechtalt, Leon Bruckman（Ariel University），[LANMAN 2024, DOI 10.1109/lanman61958.2024.10621890](https://doi.org/10.1109/lanman61958.2024.10621890)；[arXiv:2403.00590](https://arxiv.org/abs/2403.00590)（v2 2024-06）。
- **来源说明**：Hercules 基于 arXiv 全文（33,179 字符，读到 §V-B 收敛实验）；Vivace 基于官方摘要/NSDI 页面 + PCC 项目仓库 + 对该经典的既有深入知识（论文 PDF 为 USENIX 排版，未逐页重读——关键机制描述以论文摘要与仓库文档为准）。

## 一句话与向外行解释

**一句话**：这条主线把拥塞控制从"手工设计的启发式规则"（Reno/CUBIC/BBR）换成"让每个发送方做在线学习"——发快点试试、看收益（效用函数）涨没涨、沿梯度走；Hercules 再把效用函数改造成能照顾"每条连接各自的带宽需求区间"，GenCC 则让 LLM 来写这个效用函数。

**向外行解释**：传统 TCP 调速像按祖传菜谱做菜（丢包就减半、慢慢加）。PCC 说：别背菜谱了，把菜的味道打分（效用函数），每次多放/少放一点盐，分数涨就继续。Vivace 把打分函数与探索方式打磨到能实战；Hercules 说不同客人咸淡需求不同，打分时先问清每位的需求区间；GenCC 说干脆让 AI 大厨看着需求现场发明打分函数。

## 主线脉络：从 AIMD 到 learning-based CC

1. **启发式时代**：Reno 的 AIMD（丢包=信号）→ CUBIC（三次函数窗增长）→ BBR（瓶颈带宽+RTT 模型，摆脱丢包信号）。共同点：速率控制规则是人类手工设计的固定逻辑。
2. **PCC 宣言（NSDI'15 Allegro）**：速率控制本质是**序贯决策问题**，应交给在线学习——发送方周期性探索速率、观测性能、沿效用梯度调整。放弃"丢包=拥塞"的语义假设，性能（吞吐/时延/丢包的加权和）本身成为目标。
3. **数学骨架**：时间切分为 update interval；每 interval 以恒定速率 r_t 发送，从 ACK/SACK 得到丢包率与 RTT 统计，喂给效用函数 U；所有发送方并发执行的过程构成**分布式（近似的）梯度下降/凹博弈**——效用函数的定义决定了均衡点（公平性+利用率）、收敛速度与可证的保证。
4. **谱系**：Vivace（NSDI'18，修正初代缺陷）→ MPCC 等衍生 → Proteus（SIGCOMM'20，多优先级：primary/scavenger/hybrid 效用函数切换）→ Hercules（LANMAN'24，连续需求空间的异构公平）→ GenCC（2026，LLM 自动生成效用函数）。

## PCC/Vivace 设计

### 初代 PCC（Allegro）的两个缺陷（Vivace 论文动机）

1. **持久拥塞下的振荡**：固定步长的梯度探索在高强度竞争中震荡不收敛；
2. **与 TCP 的敌对共存**：效用设计使 PCC 对 legacy TCP 过于激进/或被压制，friendliness 差。

### Vivace 的三项修正

1. **条件化效用函数（conditioned utility）**：不再是吞吐的固定函数，而是**关于当前速率、丢包、RTT 变化率的函数**——同一"探索结果"在不同条件下产生不同效用增量，使梯度方向在网络状态变化时保持正确。丢包进入效用（而非作为硬信号），配合对随机丢包的容忍设计。
2. **梯度探索的两状态机制**：probing（小步 ±δ 试探确定梯度方向）与 moving（沿既定方向持续移动直到效用下降）交替——这是 Hercules 直接继承的 rate-control 状态机原型；Vivace 又进一步把 moving 的步长与梯度大小解耦，缓解振荡、加速收敛（尤其大 RTT/深 buffer 场景）。
3. **理论+实验双验证**：论文证明收敛性质，实验覆盖与 CUBIC/BBR/初代 PCC 的对比——吞吐、时延、丢包、bufferbloat 缓解、条件变化的反应速度、对 legacy TCP 的 friendliness 全面占优；**只需发送侧改动即可部署**（这是这条路线的部署叙事支点）。

### 部署现实的注脚

Vivace 从未进入 Linux 内核主流；但其思想经 BBR（模型化而非学习，但同样摆脱丢包信号）与 QUIC 生态（用户态 CC 可插拔）间接影响产业——PCC 仓库实现即以"QUIC 数据结构与 API"重写，Hercules 索性直接做成 QUIC 模块。**学习型 CC 的真正落地载体是 QUIC，不是内核 TCP**。

## Hercules 设计（arXiv 全文精读）

### 问题：异构需求下的公平性定义失效

- 现有"不公平"CC 的三类局限：(i) 假设网络完美知识来定权重；(ii) 只有有限个优先级类；(iii) 单一应用特化（IoT/视频）。
- **关键例子**（论文 §II-B）：三连接需求 (20,30)/(40,60)/(60,90) Mbps、瓶颈 120Mbps——**MMF（最大-最小公平）给每人 40Mbps，恰好饿死第三条的最低需求 60**；而按需求归一化后的最优解 (20,40,60) 能全部满足。MMF 在 ≥3 个需求档位时系统性次优。

### HRF：异构需求公平

- 每连接 i 声明需求区间 (a_i, b_i)（最低/最高带宽；可由应用给出或流量分类推断）；
- 归一化速率 x̄=(x−a)/(b−a)；**HRF = 归一化速率向量的字典序 max-min**——优先抬高"相对最不满足"的连接。

### 效用函数（论文式 2，正是 GenCC 生成目标的同族函数）

```
U(x) = x^t − x·H(x̄)·[β·L − γ·max{0, dRTT/dt} − φ·σ(RTT)]
H(x̄) = arctan(D·(x̄−1/2))/π + 1/2        （需求惩罚，仿神经网络激活函数）
```

- 参数：t=0.9（凹增长项），β=11.35（容忍 ~5% 随机丢包），γ=25，φ=750（RTT 梯度与方差惩罚防 bufferbloat），**D=2**（经实验收敛性分析选定；D 过大惩罚函数趋阶梯状破坏收敛）。
- 直觉：无拥塞时 U=x^0.9 纯凹增长；需求惩罚项把"超出 b 的连接"的边际效用压下去、"低于 a 的连接"的梯度抬起来。
- **定理 III.1**：任意均衡都是 HRF（证明骨架：无拥塞则速率必涨→必达拥塞；拥塞期低需求未满足连接梯度更陡；不存在低需求连接以高需求连接为代价抬速率的均衡）。**定理 III.2**：速率控制模块收敛（效用凹→凹博弈有均衡）。

### 速率控制与实现

- 三状态机：slow-start（翻倍直至效用降或超 b）→ probing（±5% 试探梯度）→ moving（同向移动直至效用下降回 probing）。
- **QUICHE 扩展**（Chrome 同款 C++ QUIC 栈）：session 对象注入应用需求 (a,b)，CC 对象按定时回调算效用更新速率——工程上是"应用声明需求、传输层兑现"的干净分层。
- 评估（美欧真实互联网 + 实验室，70×30s 试验）：5 档需求 10Kbps–100Mbps 并存，全 unbounded 场景满意度超对手 1.5–3.5×；低拥塞下 100Mbps 连接：fair-share 协议只给 27%，Hercules 97%；随机丢包 ≤4% 与 0.5–5 BDP buffer 下稳健；利用率 ~94.2%（略低于 BBR/CUBIC 的 94.8%，换来异构公平）；动态到达 ~5s 收敛；容量阶跃（45↔135Mbps 每 60s）下稳定。注意 v1 摘要写"50–250% QoS 提升"、v2 改为"3.5×"，引用时以 v2 为准。

## 与 GenCC 的关系（引用 papers/gencc-llm-cc.md）

- GenCC 的全部基础设施建立在这条主线上：效用函数是黑盒 C++ 模块、可插进基于 Proteus 改编的测试床——**"效用函数=分布式梯度下降的控制器"这一定式由 PCC/Vivace 确立**。
- GenCC 直接选 Hercules 为参考函数（one-shot 示例与 evolve 初代），原因现在清楚了：Hercules 的效用函数是这条谱系中**参数化程度最高、语义最显式**的（需求区间 (a,b) 直接进入公式），最适合作为 LLM 的"改写底稿"。
- GenCC 评估基线只有 Hercules（LANMAN'24）的含义：它把"人类手工设计效用函数的天花板"设为 Hercules——超越它即宣称"生成式设计超过手工设计"；但也因此继承了单基线的批判（未与 Proteus/MPCC/Vivace 直接对比）。
- 主线的逻辑递进：Vivace 修好了"怎么学"（探索机制与条件化效用）→ Hercules 修好了"为什么目标学"（异构公平的形式化 HRF）→ GenCC 问"目标本身能不能不手写"。

## 批判性评估（Reviewer#2 视角）

1. **理论收敛性 vs 部署现实**：凹博弈均衡证明依赖"所有人用同族效用函数"的对称假设——现实中 Hercules 与 CUBIC/BBR 混跑的博弈没有均衡保证（论文自己展示的就是混跑实验，但只测满意度不测理论性质）。
2. **需求声明 (a,b) 的激励问题**：应用有动机虚报高需求（declare inflation）；论文只说"可由流量分类推断"，没有机制设计层面的防谎报方案——这是把 QoS 定价问题悄悄推给了端点。
3. **为何 ISP/内核生态仍未接纳**：(i) 用户态/QUIC-only 的部署面窄；(ii) 每连接维护状态机+定时回调的实现成本；(iii) 运营商偏好网内 QoS（DSCP/DiffServ，见 TOPICS T2 的 Peterson 侧主线）而非端点自律；(iv) "friendliness to TCP"在异构公平目标下定义变得微妙——公平对象是需求而非连接。
4. **Hercules 自身**：LANMAN 短文体的证明是 sketch 级（定理只给 outline）；满意度指标在极端拥塞（95Mbps 对 166.65Mbps 总需求）下所有人都不达标，比较的是"次优程度"；D=2 等参数的跨场景稳健性只有单一瓶颈实验支持。
5. **Vivace 的历史检验**：五年后被引用 570+ 但工业采纳为零，反而是 BBR（非学习）赢了部署——说明**性能优势不自动转化为部署**，生态位（内核 vs 用户态、语义兼容）才是决定变量；这对 GenCC 这类后续工作是普适警示。

## 与知识库关联：T2 拥塞控制演进完整谱系表

| 阶段 | 协议 | 拥塞信号 | 速率逻辑 | 公平目标 |
|---|---|---|---|---|
| 启发式 AIMD | Tahoe/Reno/NewReno | 丢包 | 加性增乘性减 | equal-share |
| 函数化窗增长 | CUBIC | 丢包 | 三次函数窗 | equal-share |
| 模型化 | BBR | 瓶颈带宽+RTT 估计 | pacing 到 BDP | equal-share（近似） |
| **在线学习** | **PCC/Vivace** | 效用（吞吐/丢包/RTT 导数的函数） | 梯度探索状态机 | 效用均衡（α-fair 族） |
| 学习+多优先级 | Proteus（SIGCOMM'20） | 同上 | 效用函数切换 | 分级 unfair |
| **学习+异构需求** | **Hercules** | 效用+需求惩罚 H(x̄) | 三状态机 | **HRF（归一化字典序 max-min）** |
| LLM 生成 | GenCC（2026） | LLM 生成效用 | 继承 Proteus 测试床 | 函数即目标 |

- 教材对照：[01 Tanenbaum]/[02 Kurose] 讲到 AIMD/公平性为止；[03 Peterson] 的 max-min 公平与经济学视角是 HRF 的理论前驱；[04 卷1] 的 BBR/ECN/bufferbloat 是本谱系的协议事实底座。本笔记补上了教材未覆盖的 2015–2026 学习型支线。

## 推荐延伸（snowball 清单）

PCC Allegro（NSDI'15，宣言原文）、Proteus（SIGCOMM'20，多优先级效用切换与 scavenger 设计）、MPCC（对 Vivace 收敛性的进一步改进）、BBRv2/v3（与学习型的现实对照）、Sivaraman 等的 PCC 理论分析系列、AQUA（同组 QUIC 多流带宽分配，MetaCom'23）。
