# SkyCastle：驯服 LEO 移动性以支撑无缝低时延卫星互联网（INFOCOM 2024）— 精读笔记

## 元信息

- **论文**：SkyCastle: Taming LEO Mobility to Facilitate Seamless and Low-latency Satellite Internet Services
- **作者**：Jihao Li（清华计算机系）、Hewu Li（李贺武，通信作者）、Zeqi Lai（赖泽奇，通信作者）、Qian Wu、Weisen Liu、Xiaomo Wang（中国电子科技集团电子科学研究院）、Yuanjie Li、Jun Liu、Qi Zhang——清华大学网络研究院 + 中关村实验室
- **venue**：IEEE INFOCOM 2024（本库语料 infocom/2024，编号 0217）｜**arXiv**:2407.06623v1（2024-07-09，cs.NI，PDF 页脚戳）
- **本地 PDF**：`data/venues/pdf/infocom/2024/0217-skycastle-taming-leo-mobility-to-facilitate-seamless-and-low.pdf`（10 页，pypdf 抽取质量良好：正文/公式/算法伪码/Table I 完整可读；Fig.8–10 为 CDF/柱状图，具体数值不可逐点提取，本笔记数字仅取自正文文字与表格，图内曲线值一律标〔V〕）
- **读法**：pypdf 全文通读（Abstract/§III 定量分析/§V–VI 设计/§VII 评估全部读完）。资助：国家重点研发计划 2022YFB3105202、NSFC 62372259/62132004——与同库 [slim-constellation-infocom24.md](slim-constellation-infocom24.md) 同组（清华 SpaceNetLab）同基金。

## 一句话与向外行解释

**一句话**：ISTN（天地一体化网络）里不只是用户在动、核心网本身（LEO 卫星路由器）也在高速动——把网络层移动管理（MM）的锚点（anchor）从地面站搬上天、按"卫星簇"分布式部署，簇内换星不换 IP 保 TCP 不断，GS（地面站）的位置变化广播给全网锚点以消灭路由收敛，再用一个星座级 anchor manager 贪心决定锚点部署与用户-锚点分配（NP-hard 问题分解求解）——trace 驱动仿真里连接不间断率（CUR）达 **98.7%/99.1%**（双向），时延最高降 **47.8%**。

**外行版**：飞机上的乘客要用卫星上网，传统办法是在地面某个"接线总机"（锚点）登记你的位置，别人找你就先打给总机。麻烦在于：卫星每 90 分钟绕地球一圈，"你→总机"的电话线本身不停被拆改线（路由收敛），总机时常找不到你（位置更新失败→连接中断）；把总机搬上卫星，线是稳了，可总机自己也跟着卫星满地球跑，你越飞离总机越远，通话绕路越来越长（时延涨）。SkyCastle 的方案：在天上布一批"片区总机"（每簇卫星一台），你在片区内怎么换卫星都不换号码（TCP 不断）；同时让每个地面站把自己的最新位置广播给所有总机，这样找人的路径永远算得出来、不用等重新布线；最后由一个调度中心决定总机设在哪几颗星、你归哪个总机管——原则是"能不换总机就不换，绕路超过阈值就换"。

## 问题（§III 定量分析揭示的三层缺口）

1. **双重移动性是 ISTN 独有**：传统网络层 MM（MIP/RFC 3344、MIPv6/RFC 6275、HMIPv6、PMIPv6、DMM/RFC 7429 谱系）全部假设"锚点是固定节点"；ISTN 里用户（飞机/邮轮/RV，Starlink 已开放 global roaming）与基础设施（参与路由计算的卫星路由器）**同时**在动。论文选网络层而非链路层/传输层（QUIC connection ID）的理由：不依赖无线接入技术假设 + 切换效率更高（§II Research scope）。
2. **锚点放地面站 → 频繁且漫长的连接中断**：在 StarryNet（同组 NSDI'23）仿真器上复现 Starlink 一期壳（1584 星、+Grid 拓扑、约 200 GS）：GS 锚点方案的 server-to-user CUR 平均仅 **79%**（≥20% 时间不可用）。根因：星地切换（space-ground handover）触发路由收敛，收敛期内位置更新消息会丢——锚点拿不到用户最新位置，服务器流量发不过去。且所有现有机制 user-to-server 方向 CUR 只有约 **50%**——路由不稳不只毁信令，也直接毁用户→服务器方向的数据面。
3. **锚点放卫星 → 时延失控**：把用户初始接入卫星当锚点（NDMM 式），CUR 上去了，但锚点与用户都在高速移动，user-to-anchor 路径随时间拉长——实测 25 分钟内 RTT 涨约 **100ms**。关键洞察（论文的力学地基）：同轨道前后星、邻轨道左右星的相对位置稳定（同高度同速度），**星间拓扑稳定而星地拓扑不稳**——所以"ingress 卫星→卫星锚点"的更新路径永远有效。
4. **形式化缺口**：锚点部署与分配（ADA）要同时做到——最小化锚点切换次数（=最大化 CUR）、绕路不超过最短路 H 跳（时延约束）、每星恰归一锚点管理。Theorem 1 证明 ADA 是 NP-hard（归约到 disjunctively constrained knapsack，DCK）。

## 设计（四件套）

1. **分布式卫星锚点 + 簇划分（§V-A 位置管理）**：全网卫星划分为若干不相交簇（地理相邻卫星集合），每簇选一颗当锚点，管理该簇所有用户与 GS 的移动性。位置信息 = KV 二元组（节点 IP → 其 ingress 卫星 IP）。**用户与 GS 分治**：用户的位置更新只发给本簇锚点（星间路径稳定，更新必达）；GS 是基础设施节点（IP 运营商固定配置、参与路由计算），其位置更新**广播给 ISTN 全部锚点**——让每个锚点都持有全网 GS 的实时位置，从根上避免拓扑变化时的路由收敛。
2. **双层切换管理（§V-B）**：**簇内切换**——用户在簇内移动只换 ingress 卫星，锚点与 anchor 分配的 IP（DHCPv6）都不变，TCP 等高层连接保持活跃；**簇间切换**——user-to-anchor 路径拉长、时延超阈值时触发，新簇锚点分配新地址（这是残余的 IP 变化来源，由 anchor manager 尽量压低频次）。CUR 与时延的张力被显式拆进这两层。
3. **无收敛路由（§V-C，convergence-free route）**：不同锚点分配的地址带不同前缀，前缀即路由指引。GS→用户：GS 的 ingress 卫星按目的前缀判出管理锚点、建隧道（Segment Routing/RFC 8402 实现）送到锚点，锚点查位置库再隧道到用户当前 ingress 卫星，最后查 FIB 直达。用户→GS：目的地址非任何锚点分配（=地面固定地址）时默认路由到本簇锚点，锚点查 GS 位置库、隧道到 GS 的 ingress 卛星，直连送达——**GS 移动性被锚点位置库接管，切换不再触发路由重算**。
4. **ADA 求解（§VI，两级分解 + 三算法两定理）**：Lemma 1 给绕路上界——经锚点 sA 从任意 sj 到 si 的额外跳数 ≤ **2·D(A,i)**（+Grid 环形度量下的圆弧不等式证明），Algorithm 1（Pattern Discovery）据此对每个候选锚点收集满足 2·D(j,i)≤H 的可见卫星集、取最大者为"卫星簇模式"（实例内卫星相对位置固定——把传统网"用户惯常活动区域"映射为"一段时间内可见卫星集"）；Algorithm 2 贪心部署（每轮选覆盖剩余未管卫星最多的实例，集合覆盖式）；用户侧贪心分配=尽量留在本簇、被迫换簇时选"未来可见时间最长"的簇，**Theorem 2 用交换论证证明该贪心在给定部署下最优**。评估中 H 取 (X+Y)/2（X=轨道面数，Y=每面星数）。

## 评估（要点：只写正文与表格读到的数字）

- **环境**：容器化 ISTN 仿真器（StarryNet 底座）；原型全功能实现——ingress 卫星与锚点间建 TCP 连接保位置更新可靠、DHCPv6 分配地址、SR 隧道、Python 实现部署/分配算法、TLE 取自 Celestrak。成本实验把仿真器中一个容器换成 **Raspberry Pi 4** 实机（论文称该设备曾在真实空间环境测试过）。
- **星座与负载**：Starlink 一壳 1584 星/72 轨道/540 km，GS 取公开地理分布 201 个；Kuiper 一壳 1296 星/36 轨道/610 km，GS 用 12 个 AWS ground station + 105 个 AZ（共 117）；对照 Inmarsat（GEO，已商用机载互联网）。用户=Starlink availability map 每 1°×1° 格人口 0.1%；机型轨迹两条真实航班：United 857（跨北太平洋）与 Virgin Atlantic 138（跨北大西洋）；目的服务器=每 GS 最近的 Akamai CDN 节点。
- **基线**：REM（SIGCOMM'20，蜂窝地面锚点，扩展为就近 GS 当锚点）、ATOM（MobiCom'14，接口选择）、NDMM（RFC 7429 分布式 MM，锚点=全体卫星）。
- **CUR（Fig.8a）**：REM/ATOM 双向 CUR 仅 **43.2%–79.3%**；NDMM 改善 server-to-user 但 user-to-server 只到约 60%（不管 GS 移动性）；**SkyCastle 双向 98.7%/99.1%**。
- **航班场景 CUR（Fig.8b）**：所有机制 user-to-server CUR 不随用户移动显著下降（该方向取决于星地路由不稳，GS 固定故不变）；移动使 REM/ATOM 的 server-to-user CUR 平均再降 **4.3%/4.7%**；SkyCastle 仍 **>97.4%**；Inmarsat（对地静止）也只比 SkyCastle 高 **1.9–2.4%**——用户高速移动仍会造成 GEO 方案的锚点更替。
- **RTT（Fig.9）**：NDMM 长尾高达 **414.56 ms（Starlink）/622.72 ms（Kuiper）**（锚点随时间远离用户）；SkyCastle 通过带时延约束的换锚最高降时延 **47.8%**（摘要口径：平均降 21.5%；不间断时间最高 +55.8%、平均 +34.5%）。航班场景：NDMM 最高时延达 Inmarsat 的 **86.3%**；SkyCastle 在 United 857 上全场最低；Virgin Atlantic 138 上 SkyCastle 最大时延**略高于** REM/ATOM（该航线沿途 GS 密集，地面锚点天然近）——论文自己披露的反例。
- **IP 变更/切换频次（Table I，次/小时）**：Starlink+United 857：REM 5.5/50.3，ATOM 5.5/47.3，NDMM 0/50.3，**SkyCastle 1.7/39.8**；Virgin Atlantic 138：REM 3.2/54.7，ATOM 3.2/51.2，NDMM 0/54.7，**SkyCastle 1.6/41.5**；Kuiper 两航线：REM 6.5/38.5 与 2.4/43.5，**SkyCastle 1.1/33.9 与 1.1/34.8**。汇总口径：IP 变更较 REM/ATOM 最高降 **69.1%（Starlink）/83.1%（Kuiper）**，切换次数降约 **23.5%**；NDMM 零换 IP 的代价是时延比 SkyCastle 高 **46.6%**。
- **开销（Fig.10，柱状图数值〔V〕不可提取）**：控制开销（每秒控制消息传输跳数）上 SkyCastle 位置管理开销更低（更新大多限制在簇内）且无路由管理开销（GS 切换由锚点机制吸收，不再有路由更新消息）；Raspberry Pi 4 上 CPU 占用更低（无需同时做路由重算与位置更新）。
- **〔V〕未读到/未报告**：簇的数量与每簇规模；anchor manager 的决策更新周期；Fig.8–10 的 CDF 中位数与柱状具体值；55.8%/47.8% 相对于哪个基线的哪个量取到（应是对最强基线的相对改善，正文未展开）。

## 批判性评估（Reviewer#2 视角）

1. **全仿真 + 跳数 proxy 的保真度**：延迟统一用星间跳数表示（§VI-A 明言 Di,j 为最小跳数），无毫秒换算、无排队/链路容量动态/ISL 负载——而同组 D2C 论文（NSDI'24）恰恰用 RIPE 真实探针数据校准过假设，[hitchhiking-leo-sigmetrics24.md](hitchhiking-leo-sigmetrics24.md) 更实测出"最流行 LEO 仿真器可失真至多 80%"。CUR 98.7% 的成色完全取决于仿真假设（ISL 理想稳定、位置更新消息走可靠 TCP 不丢）。
2. **"seamless"是有条件的，且 trade-off 的另一端被弱化**：簇间切换仍换 IP（航班上 1.1–1.7 次/小时），TCP 四元组照断；NDMM 零换 IP 但时延爆炸——SkyCastle 实际站在 trade-off 曲线中间，论文叙事只强调两端占优。§II 自己声明 QUIC connection ID 等高层方案是 complement，却没做任何量化对比（换 IP 对 QUIC migration 几乎无害的话，整套簇内保 IP 设计的价值要重估）。
3. **集中式 anchor manager 与全网广播的扩展性**：决策集中在运营商控制中心（单点，故障/更新节奏未讨论）；GS 位置更新要发给**所有**锚点，开销 O(锚点数×GS 切换率)——201 GS/1584 星的实验里被"簇内限制"的红利盖住，42,000 星多壳异构（非 +Grid）下 Lemma 1 的环形度量与簇模式是否成立、广播是否击穿控制面，论文零讨论。
4. **安全与理论保证的局部性**：锚点=全网位置数据库 + 流量必经的隧道端点，伪造位置更新/恶意锚点即可劫持或黑洞流量，全文无安全分析（同组 MOSAIC 有整章密码学设计，反差明显）。理论上，Theorem 2 的最优性只在"给定部署"下成立，部署本身是贪心集合覆盖（无近似比），NP-hard 归约也在 H=2、单星可见的简化设定下完成。

## 与知识库的关联

- **[hitchhiking-leo-sigmetrics24.md](hitchhiking-leo-sigmetrics24.md)**：HitchHiking 的实测发现"用户时延由附近 POP（地面侧）可用性决定、星间段近似稳定 ≈10 ms"——这正是 SkyCastle 双洞察的实证地基：星间稳（锚点间/ingress→锚点更新可靠）+ 星地/POP 侧不稳（GS 移动性必须被管理）。同时 HitchHiking 的"ISL 增加路径长度与时延"实测提醒：SkyCastle 的 SR 隧道绕锚点路径在真实毫秒尺度下的代价未被论文定价。
- **[d2c-leo-nsdi24.md](d2c-leo-nsdi24.md)（MOSAIC）**：同组对"LEO 移动性信令"的两条对立路线——SkyCastle 把状态**集中**到锚点（有状态、网络层、换锚换 IP），MOSAIC 把状态**清零**到代币（近无状态、预付离线结算、地理编码 IP 不随星变）。MOSAIC 用真实 RIPE/Iridium 数据打底、SkyCastle 纯仿真——两篇并读可见同组方法论的演进，也可互为对方的 threat model。
- **[service-migration-tmc25.md](service-migration-tmc25.md)（SR-CL）**：地面版对照——车联网里迁"服务实例"vs 卫星网里迁"连接锚点"，同构的"迁移成本 vs 绕路时延"跨时隙决策；SkyCastle 的贪心分配（留在本簇/选可见最久的簇）+ 最优性证明，恰是 SR-CL 里"外层决策靠学习"想要替代的那类可证贪心——把 ADA 的用户分配换成 actor-critic 是显然的后续。
- **[slim-constellation-infocom24.md](slim-constellation-infocom24.md)**：同组同 venue 同基金——Slim 回答"要几颗星"（设计期），SkyCastle 回答"星动了连接怎么保"（运行期），共享 StarryNet 底座与跳数 proxy，E 级实验可复用同一套仿真资产。
- **TOPICS T1**（TCP 连接管理与可靠性）：整套网络层 MM 的意义就是守住 TCP 四元组——簇内不换 IP=四元组不动=连接状态机不重置；簇间换 IP=RST 重来，慢启动代价落在 goodput 上。评估"seamless"的成色，T1 的连接状态机/保活语义是直接尺子（见 E-SK2）。
- **TOPICS T7**（P2P 与新型协议——硬约束下重造协议的谱系）：MIP→HMIPv6→PMIPv6→DMM 的 RFC 锚点谱系，加上 HIP/ILNP/LISP-LEO 的 identifier-locator 分离路线，正是"协议思想博物馆"在移动性维度的展线；SkyCastle 是该谱系在"基础设施也在动"这条硬约束下的最新一环，其"改卫星不改终端/不改 GS"的边界选择，映照了 HIP/ILNP 因部署成本未能流行的历史教训。

## snowball 待读清单

1. **Lai et al., "StarryNet"（NSDI 2023）**——本文仿真底座与 [16]，理解其容器化星上网络抽象才能判断 CUR 数字的成色；同组前作必读。
2. **Li et al., "Beyond 5G: Reliable Extreme Mobility Management"（SIGCOMM 2020，REM）**——最强基线与地面锚点 MM 的代表作，需核对其在地面网的原设计以判断"扩展到 ISTN"的改动是否公平。
3. **Hu et al., "LISP-LEO"（GLOBECOM 2022）**——related work 唯一深讨的 anchorless 路线（位置内嵌 IP），其 last-hop ambiguity 缺陷是 SkyCastle 前缀方案的直接对照面。
4. **Dai et al., "NDM: Network driving IP mobility support in large scale LEO satellite network"（ISCC 2020）**——同组更早的 LEO MM 前作（批量切换管理），看清本文相对自家演进的增量。
5. **Kassing et al., "Hypatia"（IMC 2020）+ Bhattacherjee & Singla（CoNEXT 2019）**——+Grid 拓扑与 LEO 仿真的方法论源头（本文 [27][28]），Lemma 1 的度量假设出自这一谱系。

## 实验扩展设计（挂 labs，E 级草案）

**E-SK1 GS 位置全网广播的扩展性压力测试**（仿真，复用 StarryNet/Hypatia 资产，与 [slim-constellation-infocom24.md](slim-constellation-infocom24.md) 的规模扫描共用管线）
- 假设 H-SK1：GS→全部锚点的位置广播开销随锚点数与星座规模超线性增长，在万星级（42K Starlink 远期）+GS 密集场景击穿控制面或 ISL 容量预算。
- 方法：参数化扫描锚点数（=簇粒度）、卫星总数（1.5K→42K）、GS 数（117→1000），按论文 Fig.10a 同口径（控制消息跳数/秒）测广播分量占比。
- 判据：广播开销占比随规模增速显著（如 42K 星时 >50% 控制面总量或绝对值逼近链路预算）→ 设计需分层广播/聚合；证伪点：若开销亚线性且绝对值始终 ≪ 链路容量，全网广播在该规模内稳固，批判降级为"远期疑虑"。

**E-SK2 残余 IP 变更的真实传输层代价**（挂 [labs/T1-tcp-labs.md](../../../labs/T1-tcp-labs.md) 的连接管理实验框架）
- 假设 H-SK2：航班场景 1.1–1.7 次/小时的簇间换 IP 触发 TCP RST+慢启动，实际 goodput 损失远大于 CUR 数字所暗示（97.4% CUR ≠ 97.4% 吞吐）。
- 方法：容器/mininet 拓扑按 SkyCastle 节奏注入换锚事件（换 IP + 新路径），跑 iperf3 长流与短流混合负载，对比三种传输方案：裸 TCP、QUIC（connection migration 天然抗换 IP）、MPTCP。
- 判据：裸 TCP 的 goodput 缺口显著大于 CUR 缺口（如 CUR −2.6% 但 goodput −>10%）→ "seamless"叙事对 TCP 用户不成立；同时若 QUIC 几乎无损 → 簇内保 IP 机制的价值上限被压缩（高层方案吸收了问题）；证伪点：若各方案 goodput 缺口均与 CUR 缺口同量级，则论文叙事在传输层尺度自洽。

**E-SK3 跳数 proxy 与毫秒时延的锚点选择一致性审计**（TLE 推轨 + HitchHiking 实测先验，联动 slim E-SC3 的校准曲线）
- 假设 H-SK3：anchor manager 在 H=(X+Y)/2 的宽松约束下，按跳数选出的簇/锚点与按真实传播毫秒（含高度差、GSL 仰角、POP 接入）选出的显著分歧，尤其在 Kuiper（610 km，比 Starlink 高 70 km）与高纬度航线。
- 方法：Celestrak TLE 推轨，对采样用户逐时隙计算两种度量下的最优锚点与端到端 RTT，统计选择分歧率与 RTT 差分布；用 HitchHiking 的 POP 时延先验加权地面段。
- 判据：分歧率或 RTT 差超阈值（如 >10% 时隙选不同簇、分歧时隙 RTT 差 >15%）→ 47.8% 时延改善的绝对量级需重估；证伪点：两度量选择基本一致 → 跳数 proxy 在锚点选择粒度上可辩护，E-SK3 产出校准曲线供后续 LEO 论文复用。
