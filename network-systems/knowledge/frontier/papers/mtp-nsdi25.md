# MTP：网内计算的专属传输协议（NSDI'25）

## 元信息

- **论文**：MTP: Transport for In-Network Computing
- **作者**：Tao Ji（UT Austin）、Rohan Vardekar、Balajee Vamanan（UIC）、Brent E. Stephens（Google/Utah）、Aditya Akella（UT Austin）
- **venue**：USENIX NSDI 2025（proc. pp.959–977；本库语料 nsdi/2025；本地 PDF：`data/venues/pdf/nsdi/2025/0307-mtp-transport-for-in-network-computing.pdf`，20 页）
- **读法**：本地 PDF pypdf 全文通读（含附录 A–E：header 布局 / 连接状态表 / CC 伪码 / 补充 CC 实验 / mutation·intercept 仿真），抽取质量良好，图内数值以正文叙述口径为准
- **原型**：DPDK 用户态栈 + libmtp + 消息发生器共 ~6K 行 C/C++，middlebox wrapper + reference offload 600 行 C（论文未见开源 artifact 链接）

## 一句话与向外行解释

**一句话**：网内计算（INC）的 offload 会对消息**改写（mutation）、截留（intercept）、乱序（reordering）、长延迟（delaying）**，而 TCP/RDMA 的连续字节序号可靠性与 ECN/RTT 拥塞控制在这些操作下全部失效——MTP 是第一个把 L7 offload 当传输层一等公民的消息式传输：**可靠性从字节序号解耦**（发送端 per-message RTO + 双 RTO），**拥塞控制把 offload 实例"pathlet"资源化**（8-bit 早期占用反馈 + per-message pathlet 选择）。

**外行版**：快递系统原来假设"包裹从寄到收一字不变、单号连续"（TCP 字节流）。现在中转站要拆箱重组、代签收（缓存命中直接回件）、按内容重排投递、还可能压着货等齐一批——单号体系直接报废。MTP 的办法：把"一件货"（message）而不是"一个字节"当管理单位；中转站每收齐一件/发出一件都给寄件人回**独立便条**（PRX/PTX ACK），寄件人据此区分"货丢在路上"还是"还在中转站加工"（双 RTO，两档闹钟）；每个中转站还实时广播**仓库占用率**（8-bit），寄件人可逐件改道别的中转站（PPS）。

**核心贡献四条**：① 首个 INC 兼容传输（mutation/intercept/reorder/delay 四操作全覆盖 + offload 零状态）；② 消息级可靠性协议（被动 receiver + 双 RTO + virtual channels 的 exactly-once）；③ per-pathlet 早期 8-bit 反馈 + per-message pathlet 选择的 CC 框架（含 PPS）；④ DPDK 全功能原型 + 真实 INC 应用端到端验证。

## 问题

1. **L7 offload 的四类破坏性操作**（§2.1，均有实例背书）：
   - mutation：HTTP LB 注入 cookie 使响应变长、SwitchML 用聚合梯度替换 per-worker 梯度——消息长度乃至包数都变；
   - intercept：RPC LB 主动丢弃将违反 SLO 的请求——字节"凭空消失"；
   - reordering：事务 triaging 为凑批而重排、同型 offload 多副本并行导致完成顺序不同；
   - delaying：FPGA IDS 尾延迟 ~4x 中位数、wimpy SmartNIC 包 steering 尾延迟 ~80µs（~2x 均值）、INA 等 straggler 可达 10s of ms——与 fabric 延迟（10s of µs）同量级或远超，且不可预测。
2. **现有传输逐一失守**（§2.2）：TCP/QUIC/RDMA 的 per-connection 连续序号空间在 mutation/intercept 下连"该重传什么"都无法判定（ACK 计数与发送计数对不上），reordering 被误判丢包引发伪重传+缩窗；Homa 能扛 intercept/reorder（消息间无共享序号）但 mutation 后 receiver 请求的字节区间映射回原消息即错位；三者的 CC 全依赖穿越正路径的端到端测量（ECN/RTT）或 1-BDP credit 假设，被 offload 长延迟瓦解。
3. **现有 workaround 均不可推广**（§2.3）：在 offload 上终结传输（如 SHArP）需大量硬件资源，交换芯片根本放不下；"RPC ≤ 1 MTU、每 RPC 新建连接"等假设与实测矛盾（相当比例 RPC 超 MTU、连接通常复用）；NetReduce（ASPLOS'23）只支持定长 mutation、SwitchML/ATP（均 NSDI'21）不支持 intercept、事务 triaging 不支持 body mutation——逐案定制，无通用性。
4. **设计要求**（§2.4）：mutation/intercept/reorder 下保证可靠交付；对**所有瓶颈**（fabric + 慢 offload）有效 CC；不要求 offload 维护传输态/缓冲——覆盖从 Tofino 到 SmartNIC 的全部 INC 硬件。

## 设计（四件套）

1. **Pathlet 抽象 + 无状态 offload**（§3–4）：
   - pathlet = 路径上一个 offload 实例；同型实例共置于同 NIC/交换机、由本地调度器负载均衡的**视为一个** pathlet，异地部署的由发送端选择；发现靠 SDP + pathlet registry，路由用 IPv6 segment routing（SRH）源路由；
   - 默认 full buffering 模式（论文引 >90% 数据中心消息可装入单个 jumbo frame，SwitchML/ATP 均单包消息）；流式 offload 留 §9 讨论；
   - pathlet 零 MTP 状态，只需在收到消息后**生成 ACK 包**（Tofino 上加 69 行 P4 解析 header 即可）；intercept 的语义 = pathlet 自己代发 E2E ACK；每个输入消息至多产生一个输出消息（组播留未来）；
   - **工作流实例**（§4.2 Fig.2）：应用投递消息描述符 → 栈分配消息号、CC 选 pathlet 并放行 → 按 MSS（4096B）分段发出 → pathlet 先回拥塞反馈再做 mutation（示例：4092B 消息被加长到 4100B，1 段变 2 段）→ receiver 靠包内 msg_len 判断收齐、回 E2E ACK——全程发送端从不校验字节数是否对账；
   - 原型栈是 DPDK 用户态进程（Snap 式，可改库/内核/NIC 卸载），QP 式 API 仿 RDMA verbs，TX/RX 共享内存 + 无锁分配器应对乱序释放。
2. **消息级可靠性与双 RTO**（§4–5）：
   - 可靠性完全由**发送端 per-message RTO** 驱动——receiver 被动：只对"收齐所有 segment"的消息回 E2E ACK；段内 bitmap + 每包带 msg_len（除以 MSS 即段数），不查连续性/顺序，天然免疫消息乱序与包乱序（兼容细粒度网络负载均衡）；超时**整条消息重传**；不保证消息间有序（避免 HoL blocking，应用自建顺序）；连接式（三次握手 + 5 元组定义流，均类 TCP）；
   - **双 RTO**：pathlet 收齐消息发 PRX ACK → 发送端切到宽松 pathlet RTO（实验取 4ms）；发出消息发 PTX ACK → 切回紧的 fabric RTO（取重度拥塞下最远主机 RTT + 串行化延迟，数百 µs 量级）；PRX/PTX 丢失不影响正确性（E2E ACK 兜底），且被网络优先转发。
3. **Virtual channels 保证 exactly-once**（§5.2）：被动 receiver 识别不了重传副本 → 每连接固定数量 VC，每个 in-flight 消息占一条；VC 记录"最后完整收到的消息号"，新消息号更大即替换旧状态，≤ 即副本（丢弃并重发 E2E ACK）。常数状态、乱序容忍度高（任一 VC 前进连接就前进，规避了固定窗口被慢 HoL 消息钉死的 strawman）；VC 数 = 最大 in-flight 消息数，连接建立时协商（4KB 消息/40µs RTT/100Gbps 下 ~122 条打满线速）。
4. **面向 pathlet 的 CC 框架**（§6，机制/策略分离的教科书示范）：
   - 原语一：per-pathlet **早期拥塞反馈**——pathlet 收到包即回专用反馈包（不被自身处理延迟拖累、不走接收端反射路径），语义统一为 **8-bit 队列/缓冲占用分位**（256 级，扩展 2-bit 排队编码思想）；
   - 原语二：**per-message pathlet 选择**——同型多实例时逐消息决定走哪个；
   - CCA（非贡献点，Swift 改造）：feedback>127 乘性减 `0.4+0.6·128/fb`，否则按 `msg_seg_num/(2·cwnd)` 加性增；per-pathlet cwnd + 独立 link cwnd（链路用 DCTCP/ECN），全部 cwnd 有余量才放行消息；
   - **PPS**（proactive pathlet switching，思想承 PLB/SIGCOMM'22）：占用 >160 连续 3 次反馈未消 → 随机改选同型另一实例，消息粒度生效；
   - 协议头仅 20B + 可选 5B 反馈（附录 A：ports/len/checksum/msg_no/seg_no/flags/msg_len/vc + pathlet_id/feedback）。

## 评估（只写读到的数字）

- **NetCache 端到端**（§8.1：2 节点 25Gbps + Tofino 跑缓存 offload，读操作 50% 命中率，系统上限 ~2Mops，RTO=125µs≈25×RTT）：
  - MTP 客户端扛住 **>95% 系统吞吐**，UDP 超时重试基线 80% 负载起掉队；
  - p99 操作延迟 ≤**4x** 零负载（UDP 基线 75% 起飞——伪重传淹没服务器；MTP 靠 pathlet CC 使丢包/重传近乎为零）；低负载下 MTP 略慢（栈处理开销）；
  - 集成成本：cache +69 行 P4（Tofino +0.3% crossbar/+2.3% gateway），客户端 825→423 行（省掉重试逻辑），backend 323 行持平。
- **双 RTO**（§8.2.1：128KB 消息闭环，处理时间 exp 均值 100µs 或 bimodal 95%·50µs+5%·1ms，1% 丢包）：双 RTO 存在 **400–1050µs** 的 fabric RTO 区间同时 >90% goodput + 零伪重传，单一 RTO **不存在**这样的区间。
- **CC 收敛与 PPS**（§8.2.2：4 发 1 收 8 流过瓶颈 middlebox，32KB 缓冲≈4×BDP）：legacy ECN+DCTCP 多流下**无法收敛**，MTP 稳定收敛到公平份额（多 bit 早反馈无需等一个 RTT 攒信号）；PPS 双实例不对称配置下总 goodput ≈两 pathlet 平均总吞吐的 **~98%**，ECMP（100ms rehash）仅 ~90%（ECMP 哈希碰撞要到下次 rehash 才能恢复）。
- **开销**（§8.2.3）：ACK 带宽随 pathlet 数线性、随消息大小反比，最坏（4KB 消息×2 pathlet×ACK+反馈全开）**6% 链路带宽**；2 pathlet 时发送端 RX 例程 ~55% CPU 仍打满 25Gbps（2 核）。
- **大规模仿真**（§8.3：ns-3 fat-tree 128 节点/2:1 超订阅/100Gbps/packet spraying 制造乱序，双方都用 DCTCP）：p99 消息完成时间降 **~65%**（3.6x）；TCP 60% 负载饱和、MTP 80% 以上仍可运行（引言口径：多重载下多承载 10–20% 负载）；TCP 重传 10–15%，MTP 近乎消除。
- **附录 E**（dumbbell 8+8 节点）：mutation ±30% 仍 100% 链路利用率、公平性 ±20% 外开始劣化（作者归因 DCTCP 非 MTP 本身）；intercept 率 50–70% 完全不受影响。

## 批判性评估（Reviewer#2 视角）

1. **端到端评估单薄**：真实应用只有 NetCache 一个（2 节点、25Gbps、客户端"连到自己"穿过 cache+backend 两 pathlet 的特殊拓扑），"多异构 offload 串成链"的核心叙事仅由合成 reference offload（exp/bimodal 处理时间）支撑；LB→IDS→cache 式真实链路无演示。
2. **"pathlet 无状态"是精确定价后的推销**：不要求 per-connection 状态/缓冲为真，但每个 offload 仍须改造（解析 MTP header、生成 PRX/PTX ACK、把占用率量化成 8-bit），网络侧要求 SDP + pathlet registry + IPv6 SRH 全套基础设施；存量未改造 middlebox 要套 DPDK wrapper，且 wrapper 的 100µs 部分消息驱逐是论文自认的妥协——部署存在鸡生蛋问题。
3. **基线与覆盖面**：Homa/RDMA 只在 §2.2 定性讨论、从未实测对比；仿真的大规模结论只覆盖 reordering（mutation/intercept 退居附录 dumbbell）；CCA 自认非贡献（Swift+DCTCP 拼装，INC 专属 CC 系统研究留给未来）。
4. **假设的代价与开放问题**：整消息重传在大消息+高丢包下的带宽浪费未量化；full buffering 排除流式 offload；ACK 开销随 pathlet 数线性增长而只测到 2 个；±20% 外 mutation 公平性劣化只归因不改；安全完全开放——INC 恰恰在做 TLS 要防的事（检查/篡改载荷），mcTLS 只有一段展望。

## 与知识库关联

- **[sidekick-nsdi24.md](sidekick-nsdi24.md)——"网内 × 传输"的两翼**：Sidekick 面向"网络**看不见**明文"的世界（加密传输，助手只能旁路贴便条 aquACK）；MTP 面向"网络**必须看见并改写**载荷"的世界（INC，传输为被改写而设计）。共享同一深层判断——传统传输"中间设备透明"的隐含假设已破产——分歧只在往哪个方向重画边界。Sidekick 笔记的 E-SK3 已预埋与本文的组合实验（助手协议为网内计算回传结果）。
- **[horus-nsdi24.md](horus-nsdi24.md)——层次互补**：Horus 把微秒任务的**派活决策**搬进交换机数据面（网内调度器，in-network 的"控制面"功能），MTP 给承载网内计算的**消息传输**重新设计协议（in-network 的"数据面"配套）——两者共同构成 NSDI'24→'25 的 INC 系统化拼图；Horus 的调度本身即"逐包改写目的地址、不缓存任务"，恰落在 MTP 的 mutation 语义内。经查 MTP 正文与参考文献**均未引 Horus**（grep 无命中），此对比是本库自建而非论文自称。
- **TOPICS T1（传输层/可靠性）**：`knowledge/topics/T1-tcp-connection-management.md` 的核心命题"可靠性 = 序号+确认+重传的共享状态"在 MTP 里被**重走一遍**——停等思想（per-message 整体重传）+ SR 式段内 bitmap + 序号空间从连续字节换成消息号；论文自认是 application-level framing（Clark & Tennenhouse, SIGCOMM'90）在数据中心的复活。TCP 的重复报文/TIME_WAIT 忧虑被 VC"最后消息号"机制取代，可作 T1 教学的现代对照组。
- **TOPICS T4（机制/策略分离）**：`knowledge/topics/T4-unix-design-philosophy.md` 的 X11 教训（只提供机制、策略外置则生态长青）的直接重演——CC **框架**（反馈+选择两原语）与 CCA **策略**（Swift/DCTCP 可换、pHost/dcPIM 等可嫁接）显式解耦，作者明言"创新 CCA 非本文目标"；数据面可编程（INC/P4）视角与 T8 硬件-网络交叉域衔接（+0.3%/+2.3% Tofino 资源数字是少见的 P4 集成成本实测）。
- **T2 顺带**：8-bit 多 bit 早期反馈 vs 单 bit ECN 的收敛对比（§8.2.2）是 `knowledge/topics/T2-congestion-control-and-performance.md` "信号信息量决定 CC 上限"论点的又一支柱，与 Credence 笔记的 ABM 谱系相邻。

## snowball 待读清单

1. **Homa**（SIGCOMM'18）——消息式、接收端驱动传输的谱系上游，MTP 直接在其上补 INC 四操作；本库尚无精读笔记。
2. **Swift**（SIGCOMM'20）——被改造为 pathlet 反馈 CCA 的基底；"delay is simple"哲学与 MTP 的"占用率直读"对照读。
3. **PLB**（SIGCOMM'22）——PPS 的思想源头（拥塞信号驱动的随机重映射），与 ECMP/静态哈希的负载均衡谱系。
4. **ATP / SwitchML**（均 NSDI'21）与 **NetReduce**（ASPLOS'23）——"每应用自造传输"的 before 图景（MTP §2.3 的批判对象），也是网内聚合（INA）主线。
5. **Clark & Tennenhouse, Architectural Considerations for a New Generation of Protocols**（SIGCOMM'90）——application-level framing 原始文献，35 年后被 MTP 认领为思想源头。

## 实验扩展设计（挂 labs，E 级草案）

**E-M1 双 RTO 的"安全窗口"与 ACK 丢失敏感性**（挂 labs/py/t1_tcp，stdlib 离散事件仿真）
- 假设 H1：单一 RTO 的 goodput>90% 取值区间宽度随 offload 服务时间重尾度（CV）超线性收缩，双 RTO 保持宽区间——但 PRX/PTX ACK 自身高丢失率会重新收窄双 RTO 的优势区间；
- 方法：合成单 pathlet 链路（复刻 §8.2.1 参数：exp/bimodal 服务时间、1% 数据丢包，另扫 ACK 丢包率 0–20%），扫描 fabric RTO 画 goodput/伪重传图，对照论文"400–1050µs 区间仅双 RTO 存在"的定性结论；
- 判据：CV 增大时单 RTO 区间宽度收缩斜率 > 双 RTO 的 2x；证伪点：ACK 丢包 5% 时双 RTO 区间退化到与单 RTO 同宽——则"pathlet ACK 只影响性能不影响正确性"的实用性主张被削弱。

**E-M2 Virtual channel 数量 vs 乱序容忍度**（挂 labs/py/t1_tcp）
- 假设 H2：goodput 随 VC 数下降的拐点出现在 VC ≈ BDP/消息大小处，且 exactly-once 违规（副本送达应用）仅在 VC 数低于 in-flight 峰值时出现；
- 方法：消息号级仿真——发送端 N 条 VC 轮转分配，pathlet 服务时间可控方差制造消息乱序，接收端按 VC"最后消息号"规则去重，统计副本泄漏率与 goodput；
- 判据：拐点位置与 BDP 推算值同数量级（4KB/40µs/100Gbps→~122）；证伪点：乱序方差增大时出现"慢消息钉死一条 VC + 新消息覆盖旧状态"导致副本泄漏——论文未讨论的边界失效模式。

**E-M3 8-bit 占用反馈 vs 单 bit ECN 的收敛增益谱**（挂 labs/py/t2_cc，与 e15 bufferbloat 框架同源）
- 假设 H3：多 bit 早期反馈的收敛增益（公平收敛时间之比）随服务时间 CV 单调增长，CV→0 时增益消失（<10%）；
- 方法：把"瓶颈 pathlet"建模为带占用反馈的输出排队仿真器，同场景跑 DCTCP 式单 bit 标记（>50% 占用置 CE）与 Swift 式 8-bit 反馈（复刻 Algorithm 1 参数），扫 CV 与流数；
- 判据：CV>1 时收敛时间比 >2x；证伪点：任意 CV 下增益 <10%——则 §8.2.2 的收敛结论不可归因于反馈位宽（可能只是"早期"而非"多 bit"在起作用，需拆分消融）。
