# TECC：QUIC 隧道的协同传输控制（NSDI'24）— 精读笔记

## 元信息

- **论文**：TECC: Towards Efficient QUIC Tunneling via Collaborative Transmission Control
- **作者**：Jiaxing Zhang*、Furong Yang*、Ting Liu*（共同一作，Alibaba Group，一/三位兼 UCAS）
  Qinghua Wu（通信作者，UCAS + Purple Mountain Laboratories）、Wu Zhao、Yuanbo Zhang、Wentao Chen、Yanmei Liu（通信作者）、Hongyu Guo、Yunfei Ma（以上 Alibaba）、Zhenyu Li（UCAS + PML）——淘宝 Android 端 × 中科院大学联合团队
- **venue**：USENIX NSDI 2024（本库语料 nsdi/2024；本地 PDF：`data/venues/pdf/nsdi/2024/0315-tecc-towards-efficient-quic-tunneling-via-collaborative-tran.pdf`，正文 253–266 页共 14 页 + 封面）
- **读法**：本地 PDF pypdf 全文抽取通读；正文自述 trace 详解在附录，该 PDF 未收录——数字只引正文实际读到的

## 一句话与向外行解释

- **一句话**：MASQUE 造就 QUIC-in-QUIC 双层嵌套后，外层（隧道）与内层（E2E）连接各自为政的丢包恢复与拥塞控制互相打架——TECC 把边缘隧道服务器探测到的瓶颈带宽、重传率、队列长度，经 "tunnel server→client→server" 的 ACK 通道捎带回源站，让源站 pacing rate 直接对齐隧道服务器（Sr(t)=U(t)·Tr(t)+MSS/Ts），同时抑制双层重复重传。
- **外行版**：包裹走"远端卖家→菜鸟驿站→你家"，烂路在最后一段（无线 last mile），驿站比卖家更早知道路况。TECC 让驿站把实时路况写进你的签收回执捎给卖家，卖家发货速度直接跟着驿站的发货能力走——既不把货压在驿站（排队），也不让驿站断货（欠速）。以前的方案是驿站自己偷偷补发丢件（RMDT），但卖家不知情会重复补发，两边抢着发货把烂路挤得更堵。

## 问题

0. **背景**：iCloud Private Relay 用 MASQUE 做两层代理保匿名（client→ingress→egress→目标站），产生 QUIC-in-QUIC 模式；淘宝 Android 的边缘隧道同构——瓶颈（无线 last mile）恰在 client↔tunnel server 段，tunnel server 比 E2E 源站更近、感知更快，这是全部协同机会的来源。
1. **嵌套丢包恢复的重复重传**：隧道内重传（MST/RMDT）加速短流恢复，但外层与内层对同一丢包各补一次，浪费带宽并加剧隧道拥塞；
2. **嵌套 CC 的速率失配**：内外两层各跑 BBR，源站速率高于隧道速率时在 tunnel server **持续积压**，E2E SRTT 被吹大，又反过来拖慢 BBR 的带宽更新周期（§3.3 实测：带宽骤降时 tunnel server 秒级降速、源站无感）；
3. **ACK 语义被隧道重传污染**：隧道补发后源站测得的包延迟混入 T′_Retrans 分量（§4.2.1 推导 Delay=T′_Retrans+Ts vs Ts），CC 的延迟评估失真；
4. **测量空白**：MASQUE（RFC 9297/9298）只定义隧道机制，隧道化对 E2E 性能的影响无系统测量——本文先补测量、再据测量立设计。

## 设计（四件套）

1. **测量先行（§3，Mahimahi）**：
   - Obs 1 实验设置：E2E RTT 200ms / 隧道 RTT 100ms / 隧道段丢包 10% / 隧道 CC 关闭（E2E 跑 BBR），对比 MST/MDT/RMDT 的 FCT 与包延迟 CDF（Fig.2）；
   - 三模式对比：MST（QUIC stream 承载，可靠但 HoL blocking——一个包丢失→后续全部滞留→源站误判"巨型突发丢包"而砍速；自扩的 MSGT 多流组延迟介于中间）、MDT（QUIC datagram，无重传无 HoL，短流最差）、RMDT（datagram+隧道选择性重传，快恢复且无 HoL，胜出）；
   - 第二动机（Obs 2，E2E RTT 140ms / 隧道 40ms / 丢包 10% / 30MB 流，Fig.3）：RMDT 隧道加 BBR 后重传率大降**但 FCT 无感**——嵌套 CC 的速率失配吞掉了收益；
   - Obs 3（Fig.4 时间序列，20–30s 窗口）：长流下源站与 tunnel server pacing rate 失配→QLen 攀升至 ~0.7MB 量级（轴程 0–0.8MB）、E2E SRTT 膨胀至 ~3s（轴程 0–3.5s）——由此引出"必须协同"。
2. **协同反馈框架（§4.1–4.2.2）**：
   - 架构三件（Fig.5）：client（App 的 E2E QUIC 栈 + tunnel 模块，兼任反馈中转）、tunnel server（data forward / retransmission / network sampler 三模块）、server（E2E App + feedback parser + pacing rate updater）；
   - tunnel server 的 network sampler 每 τ=Tt（隧道 RTT，实验调得）生成 TUNNEL_INFO frame（Tr(t)、q(t)、r(t)、Tt）→ client 封装成 QUIC_INFO frame 捎带进 E2E QUIC 包 → 源站解析；
   - 反馈走接收方向信道，无需 proxy↔server 直连（与 Sidecar 的差异点）；两大目标＝快速感知瓶颈带宽 + 按队列/重传状态降速排空队列。
3. **源站 pacing rate 更新（Algorithm 1，HPCC 血统）**：
   - Sr(t)=U(t)·Tr(t)+MSS/Ts；U(t)=max{1−(q(t)+δr(t)Tr(t))/(θTr(t)), 1−max_pf}；
   - 常数：θ=2/3·Ts、δ≈0.95、max_pf=1/2，EWMA 平滑防过反应；MIMD 快速响应隧道变化 + AI 项（MSS/Ts）保公平（合成 MAIMD）；
   - 设计哲学：链路快速响应用 MIMD、多流收敛公平用 AI——控制与公平解耦，作者明言 inspired by HPCC；max_pf 下界防速率骤降（带宽突降时 U 趋 0 的保护）；
   - 核心恒等式：Sr≈Tr 对齐，队列与隧道重传折算成惩罚项；另支持窗口形态 W(t)=Sr(t)·Ts。
4. **重复重传抑制与工程化（§4.2.5、§4.3）**：
   - 源站 time-based fast retrans 阈值 9/8·SRTT 基础上再加 Tt；packet-based 阈值随乱序自适应（实测重复重传 <1%）；
   - tunnel server 做 tunnel channel ID↔五元组映射转发（Fig.8）、自有 DNS 选近边缘节点、NGINX 多 worker + tunnel/E2E 连接 CID 一致性编码做负载均衡（QUIC-LB 思路，适配 QUIC 地址迁移）。

## 评估（只写读到的数字）

- **模拟网（Mahimahi）设置**：5 条真实移动 trace（cellular driving/outdoor/home/subway + wifi office，即 C1–C4/W1）+ 10Mbps 稳定带宽；隧道↔服务器 RTT 100ms；基线 MDT/RMDT（vanilla MASQUE）与 MFT（Apple 建议的 QUIC-aware forwarding 模式，≈iptables 直转）。
- **总体**：vs vanilla MASQUE，FCT 平均降 30%、P99 降 53%（摘要/引言口径）。
- **移动 trace**："部分场景平均降超 30%、P99 降超 53%"，P99 平均降超 15%。
- **丢包敏感性**：丢包率 >10% 时 P99 FCT 比 MFT 降超 21.7%；低丢包时隧道额外开销反而输 MFT。
- **流长**：短流（<10M）隧道方案全胜 MFT；30M 长流收益收窄（丢包延迟占比下降）。
- **Client-Tunnel 延迟敏感性**：延迟越大收益越小——RMDT 到 50ms 仍比 MDT 好 2%+ 但开始输给 MFT（速率失配），TECC 到 60ms 仍保正收益。
- **开销**：建连延迟增量 <2%；额外字节 vs MFT 从 100K 的 ~5% 降至 10M 的 ~3%。
- **公平性**：同 RTT 多流 Jain >0.99（去掉 AI 项则现 BBR 启动抢带宽的吞吐抖动）；跨 RTT 实验＝同一 10Mbps 隧道段上 8 条流、server/client 延迟各 10–80ms、每配置跑 10 轮取平均：不同服务器延迟 Jain 0.9916（MFT/BBR 0.8039）、不同客户端延迟 0.8620（MFT 0.6759）——控制环缩短反而缓解 BBR 的 RTT 不公平。
- **真实 A/B（>1000 万用户，同区域边缘节点，以 MDT 完成时间为基线）**：TECC 的 RPC 完成时间平均降 3.9% / P95 4.5% / P99 13.3% / P999 36.0%（MST 仅 2.7% / 1.9% / 6.0% / 17.5%）；TECC 比 MST P99 再好 7.3%、P999 再好 18.5%。
  - 基线合理性说明（原文口径）：MDT 不做边缘优化、等价于 MFT 式直转，故 A/B 数字≈"隧道协同 vs 不隧道"。

## 批判性评估（Reviewer#2 视角）

1. **魔法常数无敏感性曲线**：τ=Tt、θ=2/3Ts、δ=0.95、max_pf=1/2、ewma_weight 全是"大量实验"调出的经验值，论文未给任何敏感性分析；CC 只测了 BBR（无 CUBIC 变体），换 Ts/Tt 比例或换 CC 后常数是否仍最优不可知。
2. **部署前提是三端全可控，与立论场景错位**：client、tunnel server、server 都要改（自定义 TUNNEL_INFO/QUIC_INFO frame），只有阿里这种"App+边缘+源站一条龙"玩家可用；而引言立论的 iCloud Private Relay 场景里，源站恰是**第三方网站**——讨论一节自认"需要 MASQUE 标准化支持"，等于承认立论场景无法直接落地。
3. **评测维度留白**：以每隧道单 E2E 连接为主，一条隧道承载多 E2E 连接的带宽探测协调推给 discussion；无与 Sidekick/split-CC 类方案的定量对比（related work 只定性批 Sidecar"部署难、开销大"——但 TECC 同样要求源站显式配合，五十步笑百步）；瓶颈假设固定在 client↔隧道段，瓶颈在段外时收益存疑（长流数据已显收窄）。
4. **反馈通道的信任与计量盲区**：网络信息帧经 client 转交，client 篡改/丢帧的行为未讨论（自家 App 可忽略，标准化后即攻击面）；上行捎带开销虽小也未单独计量。

## 与知识库关联

- **QUIC 生态三切面**（与 [sidekick-nsdi24.md](sidekick-nsdi24.md)、[otter-nsdi25.md](otter-nsdi25.md) 并读）：同一"加密传输让中介失效/重生"命题的三条路线——Sidekick 不改两端、用 aquACK 侧路指认密文区间（部署透明性最大化）；TECC 三端协同显式反馈（信息最大化、部署最重）；Otter 在更高层用 overlay 编排绕开传输层细节。TECC related work 对 Sidecar 的批评与自身需求的对照，是"中间盒协作光谱"的好案例。
- **CC 谱系**：U(t)·Tr(t) 的 MIMD+AI 更新规则直接承 HPCC（SIGCOMM'19）——把 in-network telemetry（INT）换成"隧道服务器遥测"，本质是**应用层重造 INT**；控制环从 E2E 缩到 client↔tunnel 与 Zhuge（SIGCOMM'22 shortest control loop）同原则；挂 TOPICS T1（传输域：嵌套 CC / split connection / PEP 复兴主题）。
- **PEP 复兴脉络**：RFC 3135 的 TCP PEP 被 QUIC 加密终结后，RMDT/TECC/Sidekick 是三条 QUIC 时代补位路线；与 [mutant-nsdi25.md](mutant-nsdi25.md)（端侧分诊）、[frcc-nsdi26.md](frcc-nsdi26.md)（形式化公平）构成端/中间/理论三足。
- **T5 安全视角**：QUIC 隧道的立论是 privacy-preserving（"加密上的再加密"）；labs/py t5 的 TLS1.3 实验基础（TOPICS T5）是理解 TECC 所依赖的 QUIC 机制（0-RTT、CID 迁移、datagram 扩展 RFC 9221）的前置。

## snowball 待读清单

1. RFC 9297/9298 + draft-yang-masque-dgram-retrans（RMDT 的 IETF 基石，作者自家 draft）——追踪 RMDT 标准化走势；
2. HPCC（SIGCOMM'19）：U(t) 更新规则的直系祖先，INT 反馈 vs 隧道遥测的系统性对照；
3. Zhuge（SIGCOMM'22）：shortest control loop 原则的原始论证与无线 AP 场景；
4. Sattler et al.（IMC'22）+ Trevisan et al.（PAM'23）：iCloud Private Relay 实测——TECC 立论场景的真实负载画像；
5. Kühlewind et al.（ANRW'21）：QUIC-based MASQUE proxying 早期评测——本文测量章节的直系前身。

## 实验扩展设计（挂 labs，E 级草案）

**E-TC1 嵌套 CC 失配的定量复现**（labs/py t2_cc 观测脚本 + WSL2 netem/Mahimahi 双段链路）

- 假设 H1：内外层速率差导致的 tunnel server 稳态队列 ≈ ∫(Sr−Tr)dt，E2E SRTT 膨胀与队列同阶；
- 方法：quiche/quinn 搭 QUIC-in-QUIC，扫隧道 RTT（10–100ms）× 丢包（0–10%），记录 QLen/SRTT/pacing rate 时间序列，复现 Obs 3；
- 判据/证伪：若 BBR×BBR 嵌套下队列不持续增长（<1 BDP），§3.3 动机不具普适性。

**E-TC2 τ 与 θ 敏感性地图**（离散事件仿真，stdlib 即可，无需真实协议栈）

- 假设 H2：FCT(τ) 存在内点最优且随 Ts/Tt 比值漂移——τ=Tt、θ=2/3Ts 并非普适最优；
- 方法：把反馈控制环建模为速率耦合流体模型（Sr=U·Tr+AI，EWMA，τ 反馈延迟），扫 τ/Tt∈[0.25,4]、θ/Ts∈[1/3,1]；
- 判据/证伪：若全域平坦（FCT 变化 <5%），魔法常数无关紧要（批判#1 落空）；若最优漂移，论文常数不可迁移。

**E-TC3 协同收益的消融分解**（Mahimahi，TOPICS T1 主场）

- 假设 H3：TECC 相对 MFT 的增益中，隧道本地重传（RMDT 部分）贡献大于协同 pacing（TECC 增量）——即源站不可改的第三方场景仍可拿走大头；
- 方法：同拓扑四档消融 MFT → +隧道重传（RMDT 无 CC）→ +隧道 CC（RMDT+BBR）→ +协同反馈（TECC），分短/长流统计；
- 判据/证伪：若协同增量 <30% 总增益，"改三端"的部署成本对非一条龙玩家不成立；若 >50%，Sidecar 式单侧方案的价值需重估。

（实现基础：labs/py t5 的 TLS1.3/QUIC 栈实验经验（TOPICS T5）+ t2_cc 的 CC 观测脚本可复用。）
