# PeMI：面向 QUIC 的透明性能增强（SIGMETRICS 2026）— 精读笔记

## 元信息

- **论文**：PeMI: Transparent Performance Enhancements for QUIC
- **作者**：Jie Zhang*、Lei Zhang*、Chenxiang Sun、Xiaohui Xie、Zeqi Lai、Yong Cui（清华，Zeqi Lai 即 sidecar/middlebox 方向持续研究者）、Ziyi Wang（北邮）、Yuming Hu（明尼苏达双城）
- **venue**：ACM PACMET（SIGMETRICS 2026；本库语料 sigmetrics/2026）；arXiv:2602.12732v1（2026-02-13）；开源原型与工具：github.com/zhjie233/pemi
- **本地 PDF**：`data/venues/pdf/sigmetrics/2026/0275-pemi-transparent-performance-enhancements-for-quic.pdf`（25 页）
- **读法**：本地 PDF pypdf 全文通读（§1–§9 + 附录 A/B/C）；数字只引正文实际读到的

## 一句话与向外行解释

- **一句话**：QUIC 把包号和 ACK 全加密后，TCP 时代的性能增强代理（PEP）在中间盒上彻底失明——PeMI 证明不用端点配合、只在中间盒部署，靠"流量局部性"（flowlet 突发）在密文上**推断** sent-reply 对应关系，照样能持续测 RTT、推断丢包并在 UDP 层快速重传，再用改自 Copa 的时延型拥塞控制 + "重排/延迟回包"的黑盒反馈压住激进性。
- **外行版**：以前快递中转站拆箱看单号（TCP 明文序号/ACK），发现丢件就地补发；现在全程铅封（QUIC 加密），中转站理论上失业了。PeMI 的观察是：寄件人发货是**一阵一阵**的（每发一批歇一会儿），收件人回执也是一阵一阵的——把"第 N 批货"和"第 N 批回执"在时间上对齐，就能猜出哪批货没回执＝可能丢了，就地补发。猜错怎么办？只补一次、补量封顶 10%，宁可少帮不能帮倒忙。

## 问题（PeMI 要解的四件事）

1. **加密夺走了 PEP 的全部前提**：QUIC 加密包号与 ACK frame，中间盒既不能 ACK 式检丢，也不能拆分连接自立拥塞控制——先前测量（论文引 [19,29,55]）表明互联网上 ≥25% 路径存在 PEP 类行为，而这套红利在 QUIC 上归零，QUIC 在丢包链路上反而输给被 PEP 加持的 TCP。
2. **现有 QUIC 网内增强都不透明**：TECC（隧道三端协同）、Sidekick（quACK 带外协议）都需要端侧改 QUIC 栈 + 定义新交互协议——要么动标准、要么陷入"应用等中间盒、中间盒等应用"的鸡生蛋部署僵局。
3. **密文检丢的本质困难**：无包号无 ACK，传统"全局序号匹配"的 strawman 会**误差累积**——一次匹配错，后续全错，长期准确率趋零（§3.3 论证）。
4. **无协作下的拥塞控制**：中间盒既看不到端点拥塞信号、也无法直接执行 CWND，快速重传若不设防会把端点该感知的丢包"藏起来"，破坏 TCP 友好性甚至加剧拥塞。

## 设计（四件套）

1. **观察先行：ACK 行为的规律性是推断的地基（§3）**。QUIC 标准允许接收端攒 2 个 ACK-eliciting 包再回、受 max_ack_delay 约束、可捎带；作者用 QUIC Interop Runner 跑 5 个主流栈的 transfer 测试（表 1）：回包/发包比由**客户端栈**决定且二峰分布——quiche 客户端 ≈101%（eliciting_threshold=1），aioquic/msquic/quic-go/quinn ≈45%–53%（threshold=2）；读三个栈源码确认触发机制（表 2：握手包/threshold/乱序/ECN，唯一非收包触发的是 max_ack_delay 定时器）。再证流量局部性：Chrome 抓 amazon.com（突发间隔数 ms 到数百 ms）、moq.dev 的 MOQ 视频流（≈30ms 周期 flowlet）；Playwright 遍历 Tranco Top-100（2026-01-03 榜单，其中 18 个域名有 QUIC 流量）——flowlet timeout=20ms 时平均 ≈80 包/flowlet、平均时长 ≈30ms，包数与时长随 timeout 近线性（Fig.4）。
2. **flowlet 匹配：把全局匹配降维成局部匹配（§4.1–4.2）**。只保护"主导方向"（按去头部归一化的数据量比较，2:1 判定 + 滞回），因为双向大流量时 ACK 捎带会毁掉推断。收方向包全当潜在 ACK（RFC 9312 明说不鼓励按包大小区分）；回包按 t̃=t_reply−RTT 投影回发送时间轴、就近归入 flowlet，全局排除窗（Δmargin=0.5·Ftimeout，Ftimeout=2×平滑包间隔）滤掉对不上的回包；flowlet 内部分四种情况——等数按时间序一对一、回包更多则放弃匹配、回包更少用 **DP 最小偏差匹配**（最小化 Σ|(t_reply−t_sent)−dRTT|，dRTT 在时宽比 W_reply>0.8·W_sent 时取尾包时差、否则用 srtt）。误差被 flowlet 间隔挡住不跨段传播——这是对 strawman 误差累积的结构性解法。
3. **检丢 + 快速重传 + 两次保守修正（§4.3）**：无回包 flowlet 整段判丢；部分回包时对 DP 匹配后仍无回包的发送包判丢。但先做两步豁免：双指针扫描把"长度 < eliciting_threshold 的连续未回包区"（如 threshold=2 时隔一个 ACK 的孤立未回包）解释为 ACK 聚合而非丢包（threshold 由回包比在线估计：>60% 判 1 否则 2，数十到数百包内收敛）；间隔 <0.1ms（close_interval）的相邻包视为可能被同一回包批量确认、忽略推断丢包。匹配 DP O(mn)+扫描 O(n)，flowlet 包数上限 N=100 保证常数级每包开销。重传**只补一次**、不确认成败、重传量 > 转发量 10% 即暂停（放大系数 <1.1×，对比 QUIC 自身抗放大上限 3×）。
4. **黑盒拥塞控制（§4.4–4.5）+ best-effort 撤退（§4.6）**：初始 RTT 用握手长头包测（PEMI↔Server=t2−t1，PEMI↔Client=t3−t2）；持续 RTT 靠 flowlet 匹配样本；校准信号对比表（表 3）——spin bit 野生部署率仅 ~10%（IMC'23 实测）且每 RTT 一样本，故实现用 ICMP 探测（每 5 个 flowlet 一 ping ≈2% 包量、≈0.1% 带宽）。CC 改自 **Copa**（时延信号中间盒可见）：每次 RTT 更新调一次 CWND（补偿无法逐 ACK 调整，按 min(Δt,srtt)/srtt·ν/δ 缩放保持每 RTT ≈ν/δ 包的收敛速度）；执行不用 CWND 而用目标速率 rate=CWND/RTTmin 的反馈环——超速先停快速重传，仍超速则**重排/延迟回包**故意触发端点 RFC 9002 的丢包判定（kPacketThreshold=3 / kTimeThreshold=9/8）逼端侧降速，一 RTT 无效则阈值翻倍。选延迟/重排而非丢包：对数据传输伤害小、到达发送端更快。撤退条件：flowlet 超过 100 包（说明网络好或流量无局部性，不需要保护）、推断丢包率异常高。

**实现**：Rust ≈3K LOC，Linux TPROXY 截 UDP，四元组识连接（不支持 connection migration，connection ID 不保证全局唯一故未用；idle 超时 120s）；评估的三栈都不支持 spin bit，RTT 校准全部走 ICMP（采样频率与 spin bit 等价）。扩展条件宽松：能测初始 RTT + 能区分连接即可迁移到其他安全传输协议。

## 评估（只写读到的数字）

- **测试床**：Mininet 三主机两链路（Host1 服务端—Router1 跑 PeMI/PEP—Host2 客户端），Link1=(2ms, 丢包, 100Mbps)、Link2=(50ms, 0%, 10Mbps)；x86-64 8 核 3.6GHz/32GB；端点全 CUBIC。
- **下载（nginx+curl/quiche，TCP 侧对照 curl HTTP/2+PEPSAL）**：0% 丢包时 PEP/PeMI 都几乎无影响（协议本来就跑得好）；1% 丢包、5MB 文件——PeMI 把 QUIC goodput 提到 **2.5×**，PEP 把 TCP 提到 **3.2×**。
- **丢包率扫描（0–4.5%）**：PeMI-QUIC 在所有丢包率下稳定保持 ≈2× 于裸 QUIC，但显著低于 PEP-TCP（后者对中等丢包几乎免疫）——作者将其立为"不过分激进、保持 TCP 友好"的证据。
- **RTC（自建 dummy 应用 30fps/3000kbps，每 33ms 一帧，quic-go/quiche/quinn 三栈，20s×10 次）**：帧级 jitter 中位数降 **45%–70%**、p90 降 **20%–75%**；帧延迟中位数降 1%–94%、p90 降 59%–87%。
- **CellReplay 动态网络（NSDI'25 工具，行车蜂窝 trace + GE 模型注入突发丢包：约每 5s 进 100% 丢包坏状态、持续约 50ms；好→坏 p=0.069%、坏→好 p=6.93%；30s×5 次）**：quiche/quinn 的 jitter 中位数降 35%–90%、p99 降 ≈70%–80%，帧延迟中位数降 45%–70%、p99 降 >70%；quic-go 中位数 jitter/延迟**略有上升**但尾部分别仍降 ≈37%/≈40%。
- **CPU 开销**：握手跟踪/flowlet 记录/检丢/RTT/CC 全部计算 <3% CPU cycles，>97% 是收发包 I/O（PEP 同样要付）。

## 批判性评估（Reviewer#2 视角）

1. **全部证据来自 Mininet 仿真 + 单一瓶颈拓扑**：两链路、10Mbps WAN、一条可控丢包链——这是"PEP 最适用场景"的教科书形态，没有真实部署、没有 WAN testbed、没有多流竞争下的公平性对照实验（§6.3 是单流 goodput，"TCP 友好"只有间接论证）；3K LOC 原型的吞吐/并发连接容量未测，Gbps 级中间盒可行性存疑。
2. **推断链的鲁棒性建立在脆弱的 ACK 规律性上**：论文自己在 §7 承认——接收方可合法延迟 ACK 到 max_ack_delay；ACK 频率压缩研究（TACK、Custura 等）一旦普及，eliciting_threshold 的"1 或 2 二峰世界"假设崩塌，PeMI 直接失明；微抖动破坏 flowlet 内"每包时延近似均匀"的启发式；双向大流量被 dominant-direction 门控直接放弃（这恰是 MOQ/双向 RTC 的常态流量）。评估也只测了开源三栈 + quiche 下载——Chrome/Google 这个 QUIC 流量大头的行为未验证；flowlet 测量本身只覆盖 Top-100 中 18 个有 QUIC 的域名，样本偏薄。
3. **黑盒 CC 的干预是有副作用的外科手术**：故意重排/延迟回包去触发端点丢包判定，等于向端点注入伪丢包信号——会污染端点 RTT 测量（延迟回包抬高 srtt）、与延迟敏感应用的目标冲突；对重排容忍度高于 RFC 9002 推荐值的栈（或开了 packet tolerance 的部署）反馈会失效，论文只在回包方向单点验证。四元组识连接不支持 connection migration/NAT 重绑定——而"丢包链路"高发的移动场景恰恰最需要迁移。
4. **收益天花板被自己的诚实暴露**：对照 PEP-TCP 的 3.2× 与丢包免疫，PeMI 的 2.5×/≈2× 说明透明性税相当可观（不拆连接、不能主动 ACK、检丢是概率推断）；2.5× 还是 1% 丢包 + 52ms RTT 的特定工况，0% 丢包时归零。真正的问题应当是：在"端点零改动"约束下推断性能的理论与工程上限在哪——论文迈出第一步但未给出上界分析（如误判率与 flowlet 参数的解析关系）。

## 与知识库的关联

- **[sidekick-nsdi24.md]（正面对比的镜像）**：Sidekick 用 aquACK 幂和构造**精确**指认密文包区间，代价是端侧改栈 + 带外协议；PeMI 用 flowlet 时间对齐**概率**推断，换来零端点改动。两者构成"加密传输网内助力"的透明性—精度权衡两端点；论文 Discussion 直接点名：Sidekick 的 quACK 需按路径改造才支持 MPQUIC，而 PeMI 天然透明支持 MPQUIC——这是对 Sidekick 部署哲学的最有力反击点。
- **[tecc-nsdi24.md]（部署哲学三态补全）**：TECC=三端协同（client 中转反馈、源站改 pacing）、Sidekick=两端改+带外信道、PeMI=纯中间盒单边——加密时代网内增强的部署成本谱系至此三态齐备。PeMI 论文 §B 也直评 TECC"改帧格式、需隧道路径配合"。对照 Otter（[otter-nsdi25.md]）用 overlay 换取可编程性，PeMI 反其道用"什么都不改"换部署性。
- **TOPICS T1/T2**：检丢本质是 T1 可靠性（重传/ACK 语义）在密文旁路的重建；Copa 改款 + 反馈式 CWND 执行是 T2 拥塞控制的"黑盒化"变体——延迟/重排回包触发端点丢包判定，等于用 T1 机制执行 T2 目标。
- **labs/py t5_sec**：e21_tls13_flow 的"SH 之后全密文、只剩消息类型可见"正是 PeMI 只能靠长头包类型 + 时间戳推断的根因；e23_pmtud 同属"加密后中间盒能看见什么"的议题族。本笔记实验扩展草案挂此目录（e24–e26）。
- **方法论**：与 Mooncake 笔记同款的"测量先行"范文——先量化 ACK 触发规律（表 1/2）与 flowlet 普遍性（Fig.4）立设计合法性，再谈机制；开源 trace 采集与 ground-truth 工具链（附录 C，靠端点+中间盒双侧日志对账）是可复现性亮点。

## snowball 待读清单

1. **Copa（NSDI'18，Arun & Balakrishnan）**——PeMI 的 CC 母体，delay-based 信号与 ν/δ 收敛分析需回源。
2. **TACK（SIGCOMM'20，Li et al.）+ Custura et al. 2023（Reducing the acknowledgement frequency in IETF QUIC）**——ACK 稀疏化路线，对 PeMI 假设的威胁模型。
3. **Does It Spin?（IMC'23，Kunze et al.）**——spin bit 野生部署率 ~10% 的出处，QUIC 可管理性实证。
4. **RFC 9312（QUIC Manageability）**——IETF 对"中间盒该看什么"的官方立场，PeMI 两原则（最小识别/非破坏）的对标文献。
5. **CellReplay（NSDI'25）**——本文动态网络评估的工具，蜂窝 trace 回放方法本身值得入库。

## 实验扩展设计（挂 labs/py/t5_sec，E 级草案）

- **E24 · flowlet 局部性可观测性验证**：假设 H1=真实形态的 HTTP/3/RTC 流量在 5–50ms flowlet timeout 下可稳定切分，包数/时长随 timeout 近线性（复现论文 Fig.4 量级：20ms→≈80 包）。方法：回环跑 quiche/quic-go dummy 应用 + tc netem 注入间隔抖动，或直接用 pemi 仓库的中间盒视角 trace 工具采集；判据：包数–timeout 曲线斜率与量级。证伪点：若本地流量在全部 timeout 下 flowlet 内包数 >100（PeMI 的 N 上限），则 PeMI 在该工况必然放弃保护——论文 Fig.4 的可切分性不可迁移。
- **E25 · DP 匹配的检丢准确率（论文缺失的中间指标）**：假设 H2=RTT 抖动 σ<flowlet timeout/2 时，DP 最小偏差匹配的 sent-reply 对应准确率 >90%，且假阳性丢包（→多余重传）率 <5%。方法：纯 Python 模拟器——合成 flowlet 序列 + GE 突发丢包 + RTT 抖动，ground truth 由生成器直接给出，实现论文式匹配与两次豁免后统计混淆矩阵。判据：准确率/假阳性率 vs σ 与 eliciting_threshold 的二维曲线。证伪点：threshold=2（ACK 聚合）与丢包并存时假阳性若飙升，则"保守豁免"设计在该主流量形下失效。
- **E26 · 重排/延迟回包对端点 CC 的反作用实测**：假设 H3=≥3 包重排或 >9/8·RTT 的回包延迟确能触发 quic-go/quiche 端侧丢包判定并降速（PeMI 黑盒 CWND 执行的基石），且代价（端点 srtt 抬升）有界。方法：回环 QUIC 传输，tc netem 仅作用于反向路径（reorder/delay），读端点栈日志的丢包判定与速率轨迹。判据：触发率×降速幅度×srtt 污染量三元组。证伪点：若主流栈对重排容忍高于 RFC 9002 推荐值，或 srtt 污染反过来拖慢恢复，则反馈机制收益为负——这直接攻击 PeMI §4.5.2 的可行性。
