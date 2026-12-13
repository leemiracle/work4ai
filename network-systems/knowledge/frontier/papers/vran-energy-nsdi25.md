# RENC：Towards Energy-efficient 5G vRAN Servers（NSDI'25）— 精读笔记

## 元信息

- **论文**：Towards Energy Efficient 5G vRAN Servers（系统名 **RENC**）
- **作者**：Anuj Kalia、Nikita Lazarev（MIT）、Leyang Xue（Edinburgh）、Xenofon Foukas、Bozidar Radunovic、Francis Y. Yan（MSR & UIUC）——微软系；Foukas/Radunovic 即 Concordia/Janus 作者， lineage 见 snowball
- **venue**：USENIX NSDI 2025，pp. 1205–1216（本库语料 nsdi/2025）。**作者含 Kalia，站点抓取页畸形，本笔记以本地 PDF 正文为准**（pypdf 抽取质量良好，仅 "ff" 连字丢失，全文 16 页可读）
- **本地 PDF**：`data/venues/pdf/nsdi/2025/0298-towards-energy-efficient-5g-vran-servers.pdf`；presentation 页：`https://www.usenix.org/conference/nsdi25/presentation/kalia`
- **读法**：精读（全文：动机测量/设计三挑战/slack 测量/时序耦合/控制面尖峰/评估+微基准）
- **定位**：商用黑盒 vRAN（FlexRAN）DU 服务器的第一个完整 CPU 节能系统——把"deadline slack 测量"做成对厂商二进制近乎透明的外挂（eBPF + binary rewriting），并用 MAC 限流与变频的**严格时序耦合**创造安全的低频窗口

## 一句话与向外行解释

**一句话**：5G 基站的"大脑"跑在通用服务器上，但因为它每 500 µs（TTI）必须交一次作业、迟交就整个崩溃，今天运营商干脆让 CPU 永远全速空转——RENC 在服务器外部测出每个线程的"提前交卷余量"（deadline slack），先用 MAC 层限流把流量闸住再降频（升频前绝不放闸），把空闲时段 CPU 功耗打下来。

**外行版**：基站服务器像一名每半毫秒就要交一次卷的考生，现在的做法是让他全程保持最兴奋状态（CPU 满频），哪怕半夜没人打电话。RENC 是一个外挂监考员：它掐表算出考生每次实际用了多少时间（不改动考卷——厂商代码是密封的），发现 90% 时间在发呆后，先让门卫限制新访客（限流），再让考生放慢节奏（降频）；一旦有真实来电，先叫醒考生、再放门卫——顺序绝不能反，否则考生在打瞌睡时被塞满试卷，直接崩溃。

## 问题

1. **能效账巨大但被放弃**：RAN 占蜂窝网络能耗 73%（GSMA 引用）；China Mobile 已部署 210 万 5G 基站，按 240 W/服务器计，**服务器能耗每省 1% = 每年 4400 万 kWh**。但今天 vRAN（如 FlexRAN）禁用 P/C-state，恒定高频运行。
2. **亚毫秒硬实时排除了通用节能机制**：sub-6 GHz 的 TTI=500 µs（mmWave ~125 µs），且逐 TTI 负载可从近零跳到满载；OS 调频与深睡工作在几十 ms 粒度。实测 **HWP（硬件自主调频）在单核仅 27 µs 活跃/TTI 时就选最高核频**（uncore 42 µs 即顶格），且对负载尖峰要 60 ms 才反应；C6 深睡 600 µs residency + 170 µs 唤醒 > 500 µs TTI，不可用（C1E 只省 <1%）。
3. **黑盒软件挡住了经典实时节能方法**：实时系统节能的标准做法是测 deadline slack 再降频，但 DU 是厂商闭源二进制，运营商无法插桩；且 FlexRAN 的 PHY 缓冲仅按 deadline 期设计，**一旦 miss 只能 crash**（掉话到小区下线），不容试错。
4. **全程测 slack 会测到零**：低负载 TTI 有大量富余、高负载 TTI 用满 deadline，混在一起取最小值 = 无 slack 可用——必须先把低/高负载区间**分隔开**，只对低负载区间测 slack、降频。

## 设计（四件套）

### ① 负载分隔：MAC 限流与 CPU 变频的时序耦合（§6）

- 低负载判据：最近 50 ms 内全部流量样本 < 最大值的 1%（UL 用 per-UE BSR——数据到来前的早期信号，DL 用 DU-CU 接口吞吐；上限 M = 150 kB BSR / 450 Mbps）；任一样本超 1% 立即转高负载。低负载窗口内 MAC 限流到 **10% RB**（3GPP slice 接口）。
- **严格定序**（核心安全论证）：低→高先升频（uncore MSR 最慢 2300 µs = d_cpu）、同步把 eBPF 负载类型置高（15 µs），等 max(d_cpu, d_ebpf) 后才解除限流（RB 生效 = UDP 600 µs + 1 TTI = 1100 µs）；高→低先上限流、等 d_rb、再降频。
  **任何时刻"高频必先于流量、限流必先于低频"**——升降两个方向的不对称定序是全部安全论证的支点。

### ② 黑盒透明的 slack 测量（§5）

- **中断驱动线程**（DU 7 类线程中的 5 类，MAC/RLC/F1 层）：挂 Linux 调度器 `sched_switch` 的 eBPF 钩子，按核记录活跃区间数组（双份：低/高负载各一）。坑 1：每事件上报 userspace = 200K 消息/秒（10 切换/TTI × 10 核），既费核又致 deadline miss 甚至内核死循环——**测量全部留内核内**，agent 每 5 s 才读一次。坑 2：eBPF 无 CLOCK_REALTIME（墙钟经 PTP 与 RU 同步、是 TTI 心跳；2020 年补丁被放弃）——退而求其次定义 **relaxed slack**：任一 TTI 长度滑窗内最大活跃占比取补，因 DU 任务集中在 TTI 开头执行，该估计保守安全。
- **busy-polling 线程**（PHY 层，不让出 OS）：dyninst 改写厂商二进制的少数顶层函数（FlexRAN 的 `ebbu_pool_event_set_state()`/`sym_ota_cb()`）call/return，插 userspace eBPF（可用墙钟）测 slack；需厂商给线程名、deadline、函数签名三样"易得信息"。
  有一类线程（PHY SHM rings，工作散在 4 个函数）作者放弃插桩——其负载与流量无关，人工确认可跑最低频后静态配置了事，暴露了"外挂测量"的能力边界。

### ③ 迭代频率调谐：uncore 优先（§5.4）

- 每档频率下累计低负载时长 ≥ V（真实部署数小时、实验 5 s）采满样本；所有核 slack > 10% 阈值时优先降 **uncore**（单值、影响全核、功耗占比大），按 100 MHz 步长；到最低后再逐核降核心频率。相比 CRT 的静态预标定（人工观察报错），RENC 全程运行时自动化，天然适配站点异构（小区数/无线参数/硬件不同）。

### ④ 控制面尖峰的响应式处理（§7）

- UE attach/detach 等控制操作引发突发 CPU 尖峰，与流量无关，但**控制面时延容忍度高**，可反应式处理。发现方法：FAPI（MAC-PHY，截 WLS 公共库）抓 RACH Indication、pcap 解码 F1AP 抓 UE Context Release——只依赖形式化接口，不看内部实现。实测尖峰滞后触发消息 21 ms（attach）/435 ms（detach），RENC 见触发即转高负载并驻留 200 ms / 1 s。事件-尖峰相关目前手工完成，handover 等留未来。

## 评估要点（只写读到的数字）

- **测试床**（商用级）：HPE DL110 telco 服务器，Xeon 6338N 32 核 + 8×32 GB DDR4，RT-Linux v6.1，Intel FlexRAN PHY（22.11/22.03 两版本）+ CapGemini DU/CU + 商用 5G 核心；2 小区（FoxConn 4×4 RU，3.5 GHz/100 MHz/30 kHz SCS/TDD DDDSU）、9 台树莓派 UE（13 个实时核）与 1 小区 + 5G 手机（11 核）两个实验室；DL 500 Mbps / UL 30 Mbps TCP，对标商用网。实现量：2500 行 C/C++ + 100 行 eBPF。
- **空闲模式**（9 UE 附着且空闲，Fig.8）：默认 131 W CPU / 242 W 整机 → C1 119/225 → C1+RENC **66 W / 160 W**（论文口径：较 C1 基线 CPU −45%、整机 −29%；较默认实为 −50%/−34%）。C1+HWP 反而 123/229 W——HWP 下 CPU 功耗为 RENC 的 1.8×，强锁 uncore 800 MHz 也只降到 83 W（仍高 26%）。
- **有流量场景**：9 UE 720p 视频流平均 CPU 功耗 83 W vs 无 RENC 121 W；混合流量（3 视频流+2 下载+2 上传+3 iperf3）121→109 W；1 MB 周期下载时功耗曲线正确跟随负载升降。
- **网络性能无损**（SpeedTest+ping）：DL 486–520 vs 499–520 Mbps，UL 29.6–29.7 vs 29.7 Mbps，ping 27.1(σ3.3) vs 27.9(σ3.4) ms。1 MB 下载耗时仅比静态 100% RB 高 <2%；1 kB IoT 上传三者无差。阈值放宽到 10% 则 256 kB 上传均值 200→231 ms。
- **slack 实证**（Table 5，恒定低频 1000/800 MHz 无 RENC vs 有 RENC）：F1 worker 0%→64%、RLC worker 0%→76%、MAC 调度器 8%→79%、MAC-to-PHY 0%→72%；无 RENC 时该配置频繁 crash DU。**`top` 显示这两线程仅 <9%/<27% 利用率，真实 TTI 利用率却是 100%/92%**——粗粒度代理指标完全失真。反例细节：PHY timer 的 slack 反而从 72% 降到 56%（其耗时随频率而非流量变化）——slack 不是流量的单调函数，逐线程实测不可省。
- **C6 附录事实**：Ice Lake 上需 `usleep(650)` 才真正进 C6（返回最迟 820 µs）；FlexRAN 的半成品 C6 用 `usleep(500)`，疑似为 276 µs residency 的 Cascade Lake 设计——厂商节能特性与当代硬件错位的实证。
- **节能分解**（Table 6，12 核）：3400/2400 MHz = 117 W；只降 uncore 到 800 = 80 W（**−32%**）；再降核到 1000 = 67 W（再 −16%）。uncore 是单值、零迁移成本的最便宜旋钮。核心低于 1000 MHz 省电甚微却损 20% 性能。
- **开销**：userspace agent 占 0.2 核（低频时）；eBPF 程序 70 ns/次（1 GHz 下），每次上下文切换调用 2 次，< 上下文切换成本（~3 µs）的 4.6%。
- 功耗结构（Fig.4a）：CPU 129 W + DIMM 14 W + 其他 93 W = 236 W；RU 每个 ~45 W，RU:DU 从近均分到 9:1（massive MIMO）——RENC 只做 DU，RU 留未来。

## 批判性评估（Reviewer#2 视角）

- **headline 数字的语境**：45%/29% 全部来自 idle 模式（9 UE 附着无流量）；有流量即缩水——视频流 −31%（CPU 口径）、贴近真实的混合流量只剩 −10%（121→109 W）。且实验负载全部自制，没有用任何生产 trace 驱动（作者也承认无公开亚秒级基站 trace），"多数时间低负载"的动机证据是两个 LTE 小区的 Falcon 抓包（17 分钟与 2 小时各一段）。
- **规模与覆盖**：2 小区 9 UE（作者自认 limitation，虽引用每小区 10–20 活跃用户为其辩护）；只处理 attach/detach 两类控制事件，handover 明确留未来；事件-尖峰相关靠手工。安全论证是经验性的（10% slack 阈值 + 长观测窗 headroom），无形式化界——而 FlexRAN miss 即 crash 的故障模型下，一个未覆盖事件 = 小区下线，风险不对称。
- **"透明"的成色**：仍需厂商供线程名/deadline/函数签名（busy-polling 还要枚举参数语义）；dyninst 改写厂商二进制的支持责任与版本脆弱性只以 FlexRAN 22.03/22.11 两版本验证；relaxed slack 的保守性依赖"任务集中在 TTI 开头执行"的实现习惯，换一家 DU 实现未必成立。
- **系统级账本不完整**：整机电表（iLO）只有 10 s 粒度；限流会拉长 RU 活跃时间，作者承认**缺乏 RU 功耗测量无法量化**这笔对冲账；低负载窗口内用户被限到 10% RB，"低负载≠零负载"场景（IoT 周期流量）的体验代价只测了一个 256 kB 上传用例。忙时（G-1 明确留未来）完全不省——而功耗峰值恰恰在忙时。

## 与知识库的关联

- **[scalo-ran-infocom24.md]（同域能耗切面，层次与时标互补）**：ScalO-RAN 在 O-Cloud 层管 AI 应用的摆放与伸缩（秒-分钟、能耗进目标函数但只有仿真），RENC 在单台 DU 内管核频（TTI/亚秒、能耗是实测瓦特）；共同纪律：**拒绝 CPU 利用率做拥塞/安全代理**（ScalO-RAN："利用率不反映推理时延"；RENC："top 显示 9% 而真实 TTI 利用率 100%"），把 deadline 满足度当一等公民货币。两篇并读恰好覆盖"O-RAN 能效"从编排层到硅层的两级阶梯。
- **[ran-slicing-assurance-nsdi24.md]（Zipper；能效 vs 保障的权衡面）**：同款商用 vRAN testbed、**同一个旋钮反向使用**——Zipper 用 RB 切片最大化每 app 吞吐/时延保障，RENC 用 RB 上限主动限流换能耗；有趣的是 Zipper 的 50 ms 控制周期与 RENC 的 50 ms 低负载判据窗口同拍。合并提问：低负载窗口内被压到 10% RB 的 app 的 SLA 谁负责——两篇各自都没回答，是天然的帕累托边界问题。
- **[megascale-nsdi24.md]（观测驱动运维的对照）**：MegaScale 用 CUDA 级时间线把 MFU 变成可运营真值，RENC 用 sched_switch 钩子把 TTI slack 变成可测真值——同一教训的两域重演："粗粒度代理指标会把生产系统带进沟里"；同为"为最坏情况而非均值设计"（万卡训练防故障 / vRAN 防崩溃）的生产系统气质。
- **TOPICS T8（成本/能耗阶梯）**：210 万基站 × 240 W 的基数放大效应（1% = 4400 万 kWh/年）是"成本阶梯乘部署规模"的教科书例；uncore 降频单独 −32% 且是单值旋钮——成本阶梯上最先摘的低垂果实，论文明确建议运营商可先单独滚动采用；整机 −29% vs CPU −45% 的差值即"非目标组件（93 W 杂项恒定）稀释收益"的阶梯现实。

## snowball 待读清单

1. **CRT**（Pawar, Tamma, Antony, GLOBECOM 2021, "Traffic-Aware Compute Resource Tuning for Energy Efficient Cloud RANs"）——直接前驱与主要对比对象：静态预标定各 MCS 安全频率（人工观察报错），读它可核"静态 vs 运行时"差距的真实幅度。
2. **Concordia**（Foukas & Radunovic, SIGCOMM 2021, "teaching the 5G vRAN to share compute"）——两位共同作者前作：PHY 任务执行时间预测用于 DU 核心共享；RENC 的 C6 讨论直接引用其预测思路。
3. **Janus**（Foukas, Radunovic et al., MobiCom 2023）——厂商提供的 eBPF hooks 进 vRAN 二进制：RENC"二进制内插桩"技术路线的直接上游，预示"厂商内建钩子"的标准化未来。
4. **Nuberu**（Garcia-Aviles et al., MobiCom 2021）——重设计 PHY 以容忍 deadline 违约/共享平台干扰；RENC 承认 DU 若内建 Nuberu 式机制可大幅简化自身——"外挂式 vs 重设计"两条路线的对照样本（本库 scalo 笔记已列，尚未读）。
5. **vrAIn**（Ayala-Romero et al., INFOCOM 2019）——DRL 联合调计算/无线资源、best-effort 无 deadline 保障路线的代表，RENC 批评其"不满足商用硬实时"。

## 实验扩展设计（挂 labs，E 级草案；需 Linux 物理机 root + 本机 CPU 即可，零 GPU/零远程依赖）

**E-VR1 周期性微活跃对 HWP 的误导复现**（动机核验，最便宜）

- 假设 H1：周期 500 µs、活跃仅 30–50 µs 且集中在周期开头的定时器线程，足以让 HWP（energy-performance bias 偏省电档）把核频钉在 ≥80% 峰值，而滑窗法 relaxed slack > 90%——复现论文 Fig.3 的核心动机；
- 方法：`timerfd`/POSIX timer 造负载，MSR/intel_pstate 读实选频率，eBPF（或 perf sched 录制降级）算活跃区间与 relaxed slack，扫活跃时长 {10, 30, 50, 100} µs；
- 判据/证伪：若活跃 50 µs 时 HWP 仍把频率降到 <50% 峰值，则该动机在新一代硬件/固件上已失效，RENC 的必要性叙事需要重估。

**E-VR2 relaxed slack 的保守税量化**（设计敏感性，纯本机）

- 假设 H2：负载集中在 TTI 开头时 relaxed slack 与真实 TTI slack 差 <5 个百分点；负载均匀铺开时差值随占空比上升而放大，直接折算成"放弃的降频档位"；
- 方法：用户态合成线程按可参数化分布（前置/均匀）产活跃段，内核侧记录区间并同算两种 slack，输出差值 vs 占空比曲线；
- 判据/证伪：若前置分布下差值也 >10 个百分点，则论文"DU 任务在 TTI 开头"假设的依赖性比声称的更强，保守税不可忽略。

**E-VR3 uncore/核心频率能耗阶梯复测**（T8 成本阶梯的硬件迁移性）

- 假设 H3：在服务器 SKU 上单独降 uncore 的 CPU 封装功耗降幅 ≥ 单独降全核频率的降幅（复刻 Table 6 的 −32% vs −10% 次序：117→80 W vs 117→105 W）；
- 方法：MSR uncore 限频 + cpufreq 定频 × 合成 vRAN 型负载（若干内存/L3 密集"PHY 核" + 轻量"MAC 核"），RAPL 读 pkg 功耗，扫 {uncore, core} × {高, 低} 四格；
- 判据/证伪：若本机 SKU（尤其客户端 CPU）uncore 份额反低于核心份额，则"先降 uncore"的部署建议不可迁移，Table 6 结论是 Ice Lake 服务器特有——为 T8 阶梯补一条边界条件。
