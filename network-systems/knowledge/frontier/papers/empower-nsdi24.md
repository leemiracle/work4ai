# Empower/RAPID：可编程流水线的高级有状态包处理（NSDI'24）— 精读笔记

## 元信息

- **论文**：Empower Programmable Pipeline for Advanced Stateful Packet Processing（注意：标题里 "Empower" 是动词——"给可编程流水线赋能"；**系统名是 RAPID**，Ring-Augmented PIpeline Dataplane）
- **作者**：Yong Feng†、Zhikang Chen†（清华，共同一作）、Haoyu Song（Futurewei）、Yinchao Zhang、Hanyi Zhou、Ruoyu Sun、Wenkuo Dong、Peng Lu、Shuxin Liu、Chuwen Zhang（清华）、Yang Xu（复旦）、Bin Liu（清华，通信作者）
- **venue**：USENIX NSDI 2024（21st，Santa Clara，2024-04-16~18，proc. pp.491–508）
- **本地 PDF**：`data/venues/pdf/nsdi/2024/0352-empower-programmable-pipeline-for-advanced-stateful-packet-p.pdf`（19 页；pypdf 抽取约 78K 字符，正文/附录/语言示例完整可读；吞吐/时延对比多为图，正文无 headline 数字处以定性口径记录）
- **原型**：FPGA（Xilinx UltraScale+ XCVU13P）+ C++ ASIC 仿真器（2,557 行）+ 增强版 P4 编译器（5,606 行 C++）+ Python 控制器（1,967 行）；RAPID 硬件描述 4,676 行 Scala（其中 ring 1,822 行）
- **读法**：全文通读——§2 动机（五个用例 + trace CR 分析）、§4 架构、§5 语言与编译器、§6/§7 实现与评估、附录 A–H（trace 表 / 哈希碰撞 / 回写率推导 / 参数与补充结果 / muTable 示例）
- **定位**：可编程数据面"包处理本体"补完之作——P4/RMT 生态十年悬而未决的"有状态函数跨 stage 回写"问题给出硅层答案；与 Horus（调度）、MTP（传输）构成本库可编程数据面三件套的第三块

## 一句话与向外行解释

**一句话**：给 MAT（Match-Action Table）流水线加一条**反向侧环（side ring）**承载跨 stage 状态写回与失败包重提交，配合**推测执行**（同流后包不被阻塞、读旧态失败经环拉回重做而非 recirculation），再用 **muTable**（数据面可写表）语言抽象把任意 EFSM 型有状态函数变成 P4 的一等公民——ASIC 面积/功耗仅比无状态 PISA 多约 5%/4%。

**外行版**：芯片里的流水线像单向传送带，只能往前传；而防火墙记账、负载均衡记连接这类"有状态"活儿需要"把算出的结果送回前面工位去改表格"。以前只能把整个包裹从传送带头重绕一圈（recirculation，白白占带宽），或打电话给办公室职员代改（controller，慢）。RAPID 在传送带旁修一条**逆行天桥**——改表格的小纸条和"拉回来重做"的指令走天桥一两步就到；同时大胆让后面的包裹先继续往前走（赌它们不受影响），发现看错账了再经天桥把包裹拽回来重做。

## 问题

1. **流水线单向性 vs EFSM 回写**：
   - 任意有状态函数可泛化为 Extended Finite State Machine——状态查找（读流表）→ 状态计算（多 action/多表访问）→ 状态更新（写回流表）；更新点在读取点之后的**更早 stage**，而 Tofino/Trident 及 PANIC/nanoPU/RingLeader 等 NIC 流水线均无原生反向数据路径；
   - 状态表超单 stage 内存容量时（如 LB/重命中检测场景），连逻辑简单者也要跨 stage 回写；为保一致性，可能受影响的包被阻塞到回写完成。
2. **现有出路全部昂贵**：
   - recirculation（回绕整个流水线）拉低吞吐；controller 代写造成队列积压、只能低吞吐；
   - 单 stage 原子操作（Banzai/FlowBlaze）限制函数范围，且阻塞保一致——即便只阻塞同流包、单 stage 函数也能造成 >20% 吞吐损失（论文引 [24]）；FlowBlaze 式"阻塞所有可能改态的包"对多数只针对流子集的函数过度保守；
   - RTC 架构（dRMT/Trio）要复杂访存调度、依赖核停顿（conflict-avoidance halts）或每线程状态表副本（内存翻倍 + 同步）；解耦式"所有表放独立内存池"则互联成本高、调度复杂且停顿仍在。
3. **真实流量证据（CR 分析）**：10 条 campus/DC/IoT trace 灌入 1GHz×64B 流水线，定义 Conflict Ratio（同流包被其他流间隔 <n cycles 的比例，n=16）：
   - campus/IoT 类 CR 高达 46–85%（CTU4 五元组 68.81%、sIP-dIP 84.27%；CIC-IoT 46.46%/56.81%）；DC 类低（Equinix 1.47%/1.49%、ISP DC 11.16%/20.79%）；流规格越粗（sIP-dIP vs 五元组）冲突越重；
   - 4 队列×32 包的阻塞方案实测：状态更新延迟 cycles 升高 → 队列打爆、丢包、吞吐下降、时延平台化（Fig.3）——阻塞方案在真实流量上不可行，推测执行"不仅有益而且必要"。
4. **一致性需求分层**：NAT/MAC learning 要 strict，有状态防火墙可容忍瞬态陈旧，sketch 类 DDoS 检测介于其间——一刀切 strict 白付性能（三档分类承 SwiSh）。

## 设计（四件套）

**1. 侧环 + dTable（架构骨架）**：
- 有状态函数占 PR（首 stage，持流状态表 + Read Scheduler）到 PW（末 stage，Write Scheduler）一段；环上数据**逆流水线方向**流动，过每个环节点仅 1 cycle——远快于流水线数据流；
- 环总线 4,114 bit = dst1(8) + dst2(8) + ctrl_tag(2) + payload(4,096：PHV 或"函数 ID + 流表索引 + 状态值"，状态值用例仅 128 bit)；ctrl_tag 区分状态回写/cancel_dirty(0b01)、重提交 PHV(0b10)、纯心跳(0b11)；cancel_dirty 仅 64-bit 索引，多个可合并进一个 payload；
- **dTable**（rd/wr 两端各一份小 CAM，键 = 流表索引的哈希）登记"脏流"：在 PW 命中 = 读了旧态 → 经环重提交；在 rd_sched 命中 = 拦住新到包；环节点调度器给控制信号高于重提交 PHV 的优先级并合并信号。

**2. 推测执行三过程 + 定时器工程**：同流后包照常进流水线；状态变更后读了旧态的包须重做——
- **backhauling**：失败 PHV 经环送回 PR（哈希模块前的 RB 缓存）；
- **buffering**：新到脏流包存 rd_sched 的 PB，每流两条链表（重提交/新到）由 dTable 维护链指针；
- **releasing**：三 FIFO 队列 Block（定时未满）→ Suspend（重提交包未到齐）→ Schedule（round-robin 放行）；调度条件 = 定时到期 + 重提交包全部落 PB（由包计数器保证）；
- 等待时间 **T = c(m) + m + 2** cycles（m = 占用 stage 数、c(m) = 其流水延迟、2 = 上下环开销）；用 FIFO 序 + **两个时钟**（I.clk/D.clk）实现每流定时器；环上竞态延迟由 **heartbeat**（dst1 单热位，PW 每周期向 PR 报活）补偿——心跳缺一拍则双时钟停一拍，调度时刻自动顺延。

**3. 多级一致性 + 高回写率降级**：
- wr_sched 内 FSM 三档——STRICT（每次 dTable 命中都重提交）、WEAK（只回写不登记，适用限速器等状态可收敛场景）、**BS(K) bounded staleness**（放行 K 包后强制同步，适用 sketch 类，K 逐表可配）；
- 理论边界：同流 n 个背靠背包、回写率超过 **a = (2T−3)/(2T+n)** 时 RAPID 劣于阻塞方案（n=60、T=60 时 a=65%）；对策 = dTable 加 resubmit_cycle 计数，超阈值把**单流**降级为阻塞模式（Fig.9 FSM），PB 清空后恢复——回写率检测下沉到 per-flow 粒度。

**4. muTable 语言抽象 + field renaming**：
- P4₁₆ 上的最小扩展：`muTable` 声明 keys/values/type(exact|ternary|lpm|direct)/**consistency(STRICT|WEAK|BS(K))**/size，配 `read(hdr)` / `write(hdr, new_state)` 原语；编译器按复杂度自动决定单/多 stage 布局（寄存器 vs 流状态表）；
- **field renaming**：重提交会使"先读后写"（RAW）字段被二次修改（如 ttl 递减两次），编译器对 RAW 字段重命名为 D₁——作者自比对 CPU 的 **register renaming**；TCAM 表项插入（保序需计算与重排）留作 future work。

## 评估（只写读到的数字）

- **FPGA 资源**（单 processor，XCVU13P）：RAPID 20.22% LUT / 2.35% FF / 19.55% BRAM——高于 PISA(13.91%/1.71%/14.08%)、低于 FlowBlaze(27.32%/2.48%/25.99%)；各原型均 4 stage（FlowBlaze 因资源只做 3）、512B PHV、100MHz；单 stage 周期数 PISA/Banzai/FlowBlaze/RAPID = 16/16/21/18（RAPID 每级 +2 cycle）。
- **ASIC 成本**（45nm 开源库 + Design Compiler 综合，1GHz）：RAPID 99.45mm² / 67,500mW vs PISA 94.33 / 65,000、Banzai 95.17 / 66,100、FlowBlaze 176.08 / 86,900；**调度器总开销仅占整个 processor 的 4.18% 面积 / 1.2% 功耗**（4.15mm² / 812.7mW）。
- **功能验证**：3 个用例（port knocking 防火墙 2 stage、cookie 式 SYN flood 检测 3 stage、SilkRoad 式 NAT 负载均衡 4 stage）硬件 + 仿真器双实现；100Gbps 真实 trace（ISP DC/Equinix/MAWI22）灌 FPGA 原型**无丢包**。
- **无失败零开销**：无推测失败时流水线时延与吞吐不受影响——dTable 与三队列和主处理引擎（MAU）并行工作，调度不占额外时钟周期（§7.1/7.2 结论）。
- **敏感性**（ASIC 仿真器，16×100G 口；合成 trace 256/384/512B，状态更新率固定 30%）：2/3/4 stage 函数状态更新延迟 = 36/54/72 cycles；stage 数与更新率增大时两方案吞吐均降、**RAPID 持续占优且时延稳定低**（幅度见原文 Fig.13–14）；流内包间隔增大时两方案吞吐回升，RAPID 渐近满吞吐、时延收敛到无状态处理（Fig.15）。
- **一致性分档收益**：STRICT → BS(1..4) → WEAK 逐档放宽，吞吐升至满、时延下降（Fig.16；54/72-cycle 版本结论同，附录 G）。
- **参数尺度**：RB=16、dTable=64、PB=32、三队列各 64 的配置在 90% 流水线吞吐假设下够用（组件需求随更新率/stage 数增长但在可接受范围，Fig.12）；dTable 64-bit 哈希碰撞概率 5.42×10⁻²⁰，影响可忽略（附录 B）。

## 批判性评估（Reviewer#2 视角）

- **基线面窄且偏旧**：唯一实测架构基线是 2019 年的 FlowBlaze（且因资源消耗只能配 3 stage、队列深 64 的不对称设置）；dRMT/Trio（RTC 路线）、MP5（crossbar 互联）、RIBOSOME（外挂 CPU）均止于 related work 定性；"blocking scheme" 是自构基线；对真实 Tofino 上 recirculation 实现的实测对比缺失——那才是从业者今天的实际选项。
- **ASIC 数字是综合估计不是流片**：1GHz/45nm 面积功耗来自 Design Compiler 推算；FPGA 原型仅 4 stage@100MHz，与商用芯片（数十 stage、更高频）的 gap 全靠仿真器外推；use case 最复杂只到 4 stage，"arbitrary stateful functions" 的 arbitrary 未被压测。
- **最坏情形的处理停留在机制层**：同流背靠背、每包改状态的场景有明确理论交叉点（65% 回写率），per-flow 降级机制（resubmit_cycle）被提出但**主评估未量化其触发率与开销**；吞吐/时延增益大量只在图中、正文几乎无 headline 数字，增益幅度难以引用。
- **已知缺口**：TCAM 表项插入未解（MAC learning 类需要）；多 pipeline 共享 ring、重提交包优先级调整留在 discussion；CR 动机分析用 n=16 cycles 而实际函数延迟 36–72 cycles（Fig.3 有敏感性曲线弥补，但 Table 8 数字与设计点错位）。

## 与知识库关联

- **[horus-nsdi24.md](horus-nsdi24.md) / [mtp-nsdi25.md](mtp-nsdi25.md)——可编程数据面三件套**：Horus 管调度（把派活决策下沉重写地址）、MTP 管传输（为被网内改写的消息重造协议）、Empower/RAPID 管包处理本体（让交换芯片原生跑任意 EFSM）——三者共用同一约束语言（每 stage 一次内存访问、无浮点、有界时延），是"可编程数据面能承载什么"的三块互相咬合的拼图。
- **与 Horus 的直接咬合**：Horus 的"任意位置删除须两遍 resubmit + 单内存位置逻辑锁防重排序竞态"正是**没有反向路径与硬件级重提交支持时的软件 workaround**——RAPID 的环 + 推测失败重提交恰是在硅层面消灭这两类补丁；MTP 的 pathlet mutation/intercept 若落在 RAPID 类芯片上，其状态机部分可原生数据面化。
- **[netdiffusion-sigmetrics24.md](netdiffusion-sigmetrics24.md)——上下游关系**：RAPID 的评估吃"流内碰撞结构"（CR 分析、合成 trace 的同流间隔分布），NetDiffusion 的 packet 级合成流量恰能供给带可控同流间隔/攻击结构的测试输入——DDoS SYN flood 检测正是两者共同的应用域（见 E-E3）。
- **TOPICS T4**（`knowledge/topics/T4-unix-design-philosophy.md`，机制/策略分离）：环 + 推测执行 + dTable 是纯机制，一致性策略以 `consistency = STRICT|WEAK|BS(K)` 逐表声明、可换——X11 教训（机制稳定则生态长青）在数据面语言上的重演；muTable 只加一个抽象不动 P4 语义主体，也是"节俭 Parsimony"的样本。
- **TOPICS T8**（硬件-网络交叉）：论文是"延迟数量级表"式推理的范文——环节点 1 cycle vs 流水线级 16–18 cycles 的数量级差是整个设计成立的前提；推测执行 + 寄存器重命名 = CPU 体系结构方法论向包处理器的迁移（作者自引 register renaming）；面积/功耗定价（+5.4%/+3.8% vs PISA）是罕见的"数据面能力-硬件成本"显式兑换率。

## snowball 待读清单

1. **FlowBlaze（NSDI'19，Bianchi 等）**——主要基线与 EFSM 抽象源头；不回读无法校准 RAPID 相对"单 stage 原子操作"路线的真实增量。
2. **SwiSh（NSDI'22）**——strict/weak/bounded-staleness 分类法出处；其"跨交换机共享状态"与 RAPID 的"单芯片跨 stage 状态"构成一致性问题的两个正交维度。
3. **dRMT（SIGCOMM'17）与 Trio（SIGCOMM'22，Juniper）**——RTC 路线代表，论文声称其"有状态性能劣化"但未实测；Trio 是商用可编程芯片的现实锚点。
4. **PIFO / Packet Transactions（SIGCOMM'16，Dominino 谱系）**——"原子有状态操作"抽象的源头，muTable 是对该约束的正面突破宣言。
5. **SilkRoad（SIGCOMM'17）**——NAT 负载均衡用例的直接来源；其"状态表放 Proc1 + 跨 stage 回写"的改造展示了老应用向新架构的移植路径。

## 实验扩展设计（挂 labs，E 级草案；挂 labs/py/t8_hw，E3 兼挂 labs/py/t5_sec）

- **E-E1 最坏情形交叉点的负载依赖性**（纯 Python 离散事件仿真，零硬件）：
  - 假设 **H1**：回写率交叉点 a=(2T−3)/(2T+n) 随同流背靠背长度 n 增大显著左移——DC 长大象流（顺序传输、逐包更新连接级状态如字节计数）日常越过交叉点，RAPID 增益区间比论文 30% 更新率设定窄；
  - 方法：cycle 级仿真 PR/PW/环/dTable/三队列全机制（按 §4 参数：T=c(m)+m+2、心跳补偿），负载 = Poisson 背景流 + 可控长度/速率象流，扫 n∈{8,32,64,128}×更新率∈{10–80}%，对照 blocking 与 recirculation（带宽减半建模），测吞吐/时延/重提交次数/降级触发率；
  - 判据/证伪：若 n≥64 时 RAPID（不降级）吞吐低于 blocking 超 10%，"罕见最坏情形"叙事须改写为"长流常见场景"；若降级把差距压回 5% 内，则 per-flow 降级有效但有时代价——两条都是可写结论。
- **E-E2 CR 动机分析与设计点的错位**（trace 解析 + 仿真回放）：
  - 假设 **H2**：CR 的 n 从 16 cycles 提到实际函数延迟 36/54/72 后，campus/IoT 类 trace 的 CR 显著上升（同流间隔分布重尾），Table 8 低估动机强度，同时 RB=16/PB=32 在高 CR 下易溢出；
  - 方法：取库内语料 CAIDA/MAWI 类 pcap，按五元组与 sIP-dIP 两档流规格计算 CR(n) 曲线，再以 E-E1 仿真器重放真实 trace，统计 RB/PB 溢出率；
  - 判据/证伪：若 CR 随 n 饱和（增量 <10%），错位论不成立；若高 CR 下 RB 溢出率 >1%，则"§7.3 配置足够"只在 DC 低冲突流量成立。
- **E-E3 BS(K) 的精度-吞吐前沿**（挂 t5_sec 域，与 NetDiffusion 上下游联动）：
  - 假设 **H3**：sketch 式 SYN flood 检测在 BS(K) 下 FPR/FNR 随 K 单调劣化但吞吐线性上升，存在可标定的 K* 前沿（精度损失 <5% 换吞吐增益）；
  - 方法：实现 cookie 型 SYN 检测用例（§6.4 的 3 stage 版）+ count-min sketch，流量 = 真实 trace 底噪 + NetDiffusion 式合成攻击叠加（可控攻击速率/流数），在 K∈{1,2,4,8,∞(WEAK)} 与 STRICT 下测检测 ROC 与流水线吞吐；
  - 判据/证伪：若 K≤4 内精度损失 <5% 且吞吐增益 ≥10%，"bounded staleness 是 sketch 类最优档"成立；若 WEAK 与 BS(小 K) 精度无差，则分级一致性对 sketch 类冗余、档位可简化——负结果同样入库。
