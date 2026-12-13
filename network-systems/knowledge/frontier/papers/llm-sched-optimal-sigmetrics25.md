# Optimal Scheduling for LLM Inference：理论与实战（SIGMETRICS/PACMNET'25）

## 元信息

- **论文**：Optimal Scheduling Algorithms for LLM Inference: Theory and Practice
- **作者**：Agrim Bari, Parikshit Hegde, Gustavo de Veciana（UT Austin——排队论重镇 de Veciana 组）
- **venue**：PACMNET Vol.9 No.3（SIGMETRICS 2025；本库语料 sigmetrics/2025；本地 PDF：`data/venues/pdf/sigmetrics/2025/0155-optimal-scheduling-algorithms-for-llm-inference-theory-and-p.pdf`，43 页含附录）
- **读法**：本地 PDF pypdf 前 25 页精读（正文 §1-8 全部 + 相关工作 + 附录 A/B 开头；理论证明附录 B/C 逐行细节未核）

## 一句话与向外行解释

**一句话**：把 LLM 推理调度（prefill/decode 两相混批、KV 内存约束）纳入排队论框架，提炼"最优 tiling + 动态资源分配"两原则，证明 RAD 调度器吞吐最优；工程版 SLAI 靠"decode 临近 TBT 截止期就插队 + prefill 按提示长度排序"，中位 TTFT 比 Sarathi-Serve 再降 53%。

**外行版**：餐厅有两种订单——整桌大菜（prefill：一次上全）和每位客人一口口续的小碟（decode：边吃边上）。GPU 是后厨：大菜占灶猛但快，小碟占灶轻但一直占。本文先用排队论证明"怎么混灶吞吐最大"（RAD），再造一个懂得"哪桌客人快饿急了就先给他上菜、新单按好做的先排"的实际管家（SLAI）。

## 问题

1. prefill 与 decode 的**跷跷板**：偏 prefill 降 TTFT 但伤 TBT，偏 decode 反之；批的组合决定 GPU 算力/带宽利用率；
2. 输出长度未知 → KV cache 内存管理是"开盲盒"约束；
3. 异构用户层（不同 TBT/TTFT SLO）下的可满足边界；
4. LLM 推理的排队论分析刚起步（Mitzenmacher 综述指路），缺吞吐最优性参照系。

## 设计

1. **理论框架**（§3-4）：请求路由+调度的统一模型（可表达文献中实用策略族）+ GPU 推理计算时间模型；提炼两条最优性原则——**optimal tiling**（批内 prefill/decode 的最优切分粒度）与 **optimal dynamic resource allocation**（两相间的动态资源分配）；
2. **RAD 调度器**：简单负载均衡路由 + 资源感知动态调度，温和假设下**严格证明吞吐最优**（稳定域达到容量域）；
3. **SLAI 调度器**（§6）：在线测量判定 decode 迭代是否"临期"（临近 TBT 违约）→ 提优先级插队；prefill 请求按已知 prompt 长度排序压中位 TTFT；目标 = TBT 约束下最小化在线中位 TTFT。

### 理论框架的模型要素：假设清单（§2-3 重读补充）

- **系统模型**：g 个同构推理节点 + 中央 resource planner；节点内多 GPU 以张量/流水并行构成固定管线，故 WLOG 建模为单 GPU；planner 收 prompt、派队、可监控节点状态、可迁移半处理请求（迁移要搬 KV cache、有代价）；Dynamo 式节点开关机明确不在范围（聚焦平稳到达）。
- **调度器类**：非抢占式"迭代批"调度——prefill-iteration PI(r,s,i) 为第 s..s+i−1 个 prompt token 算 KV（前置：s−1 之前 KV 已缓存；末块顺带产出首 token），decode-iteration DI(r,s) 生成第 s+1 个 token，**每请求每批至多一个 DI**；该框架可表达 Orca/vLLM/Sarathi 等实用策略族（附录 E 逐一对照）。
- **到达过程**：速率 λ 的 Poisson 点过程；第 k 个请求的 (prompt 长度, output 长度) 服从有界联合分布、跨请求 i.i.d.。
- **GPU 计算时间模型**（本文理论身位所在）：GeMM 按 tile 切给 V 个 SM，输出 tile 维度 ∈T_out、归约维度 ∈T_red（均为 2 的幂；A100 例 T_out 含 (256,128)/(128,256)/(128,128) 等 8 组、T_red={32,64}）；GeMM 时间 = 1/(V·c(b)) × 行×列×归约三个维度 tile 数（天花板函数）乘积。**假设 1**：矩阵够大且完美切 tile → 达峰值 FLOP/s（A100 最优输出 tile 如 128×256 或 256×128、b_red=32）；**假设 2**：同批 token 堆成一个 GeMM 比拆成多个 GeMV 快——decode 自注意力因每请求 KV 独立只能逐个 GeMV，是天然效率短板。批执行时间 = 线性变换项（∝⌈token 数/b_col⌉）+ 非线性项 + decode 注意力逐请求求和项 + prefill 注意力 GeMM 项；**天花板函数正是实践中批时间"阶梯行为"的来源**。这是与引文 [17]（Li/Dai/Peng：把阶梯近似成线性、据此得 work-conserving 即吞吐最优）的分野——本文用核级显式模型保住阶梯结构，才长出 tiling 与资源分配两条新原则。Remark 1 自认 FlashAttention 融合核未建模（留作未来工作）。
- **附加假设 3/4**：prompt 长度几乎必然是 LCM(b_row,b_col,b_red) 的倍数（否则任何调度器都免不了一段非最优 tiling 的 prefill），且 prompt/output 长度有上界（上下文长度天然有界）；GPU 内存按 b*_col 个最大长度请求的 KV 预留（b*_col 典型 64 或 128，paged attention 下是温和假设）。

### 最优 tiling 原则的表述与直觉（§4.2 补充）

- **表述**：让批内所有 GeMM 都落在最优 tile 上——要么一批恰排 b*_col 个 decode-iteration（每请求一个），要么排一个 chunk 大小 = LCM(b*_row, b*_col, b*_red) 的 prefill-iteration；对齐只在周期收尾处可能被打破。
- **直觉**：假设 1 说"够大+完美切分=峰值算力"，而最优 tile 又取 T_out 中最大一档（算术强度最高、最省带宽）；LCM 对齐让批 token 数恰好填满 tile 网格（⌈n/b_col⌉ 无残料零头），decode 攒满 b*_col 个则把逐请求的 GeMV 拼成满秩 GeMM。一句话：**tile 边界对齐 = 消灭 GPU 时间的取整零头**。

### RAD 的算法结构与吞吐最优论证骨架（§4 细读）

- **路由侧**：均匀随机路由到 g 个同构节点——同构设定下这就足以吞吐最优（即便半处理请求迁移成本为 0 也不需要更聪明的 planner）；异构/突发/延迟敏感场景才需要更复杂路由（作者明说是奠基性简化）。
- **算法**（Algorithm 1）：按周期运转，每周期最多"开始"N 个请求；维护 P（prefill 集，随到达更新）/D（decode 集）/本周期已开始计数器。每批完成后的分叉：若 |D|=b*_col 或 P 空 或 计数器=N → 排 decode 批（D 中每请求一个 DI；采到 stop token 的出队；D 空则周期结束、计数器清零）；否则 FCFS 从 P 取一个请求、按 LCM chunk 逐块排完其 prefill、移入 D。宏观上是 **Prefill Mode（补满 b*_col 个活跃 decode 请求）⇄ Decode Mode（满批 decode 直到至少一个请求完成）** 的两态振荡；活跃请求上限 = b*_col 同时就是 KV 内存防溢出机制。
- **定理 1（上界=任何策略的容量域）**：若 λ·d̄a > g，任何 planner+调度器的积压几乎必然线性发散。d̄a 是按 GPU 时间模型推出的单请求期望服务时间（线性+非线性+两个注意力项取期望）；论证直觉=把节点视作期望服务时间 d̄a 的单服务器系统，负载超容即不稳。附录 B 三步：服务任意请求集的时间下界 → 积压数下界 → 容量域上界。
- **定理 2（RAD 吞吐最优）**：若 λ·d̄a ≤ g(1−ε)（留任意 ε>0 裕量），N 超过一个由 b*_col、最坏单请求完成时间 d_max 与期望周期时长给出的下界后 RAD 稳定——每节点积压过程为正回归生成过程（有限期望时间内回到 0）。证明骨架（正文概述）：对每节点构造"周期开始时请求数"的离散时间马氏链 → 证正常返 → 证期望周期时长有限 → 再生成过程理论收尾。N 下界的精确常数〔V：PDF 数学符号抽取受损，未逐项核对〕。
- **§5 理论-工程对账**：同时保 tiling 与资源分配最优会与 TTFT/TBT 冲突——极端例：若每个 decode 批都有一两个请求 stop，就得在相邻 decode 批之间整段插入长 prompt 的 prefill，全体 TBT 恶化。现实系统各弃一条：**单节点 Sarathi-Serve 弃 tiling 保分配**（token budget 取 b*_col 倍数、动态混批，但 chunk 不强制 LCM 对齐）；**分离式 DistServe 弃分配保 tiling**（prefill/decode 专机可最优切 chunk，但静态划分在"短 prompt/长输出"负载下 decode 机过载、prefill 机闲置）。SLAI 选单节点路线，理由是动态分配对异构到达更鲁棒。

### SLAI 临期判定与 prefill 排序细节（§6 细读）

- **临期判定（last schedulable time）**：对请求 j 的第 k 个 decode-iteration，t_LS = s_(k−1,j) + TBT_j − δ·t̄_batch——s 为上一个包含该请求第 k−1 个 decode-iteration 的批的结束时刻，t̄_batch 为已观测批执行时间的滑动均值，δ 为安全裕量参数。构批时刻 t_m ≥ t_LS 即标 **critical**（必须进本批），否则 non-critical（可推迟）。δ 小=decode 判 critical 晚=偏向 prefill；δ 大=偏向 decode。
- **四步构批**：① 给每个活跃 decode 请求算 t_LS 并打标；② critical 者按 t_LS 升序进批（最临期先上）；③ 加 prefill——已开始过的（active）优先且非抢占，新请求按 **SPF（短 prompt 先，压平均/中位 TTFT）或 FCFS（保公平）** 二选一排序；④ 预算有余再按 t_LS 升序补 non-critical decode。三重约束：token budget n_budget（批 token 上限）、活跃请求上限 K（防 KV 逐出引发重算）、每批 decode 上限 D（decode 自注意力逐请求 GeMV，多了批时暴涨）。
- **动态 δ 规则**：GPU 内存利用率 <96% 用 δ=5（激进收 prefill）、≥96% 用 δ=10（提前转 critical、加速清内存）；96% 阈值来自实测——新 prefill 准入即分配 KV、单个最多吃 4% 显存。固定 δ=10 过度保守（免费层尾部 TBT 远低于目标=批容量浪费）；固定 δ=5 在 1.6 rps 下显存打满、decode 的 KV 滞留阻塞准入、TTFT 爆炸撑不住该负载。
- **非单调曲线指纹**：免费层 P99 TBT 随负载先升（被推迟让位 prefill）→ 降（批变长使 non-critical 窗口缩短、提前转 critical）→ 再升（批执行时间主导）——这条 U 形曲线是"临期推迟"机制的直接证据；vLLM 低负载即破 TBT 尾约束（prefill 优先的代价）。

## 评估（要点）

- openchat_shareGPT4 + Mistral-7B，单卡 RTX ADA 6000；
- vs Sarathi-Serve（当时的 SOTA 调度器）：**中位 TTFT −53%** 且 TBT 全达标；
- 中位 TTFT ≤0.5s 的硬约束下**服务容量 +26%**。

### 实验配置与数字的确切口径（§7 细读）

- 配置：Mistral-7B-Instruct-v0.2、单卡 RTX 6000 Ada 48GB、CUDA 12.1/Python 3.10；SLAI 建在 Sarathi-Serve+vLLM 开源实现之上。openchat_shareGPT4 每轮对话=一请求，prompt 长度中位/P90/标准差 = 1730/5696/2088 token、decode = 415/834/101，总长截 8192；Poisson 合成到达 λ∈{0.2,…,1.6} rps，每轮 35 分钟、固定种子。
- 双层用户：付费 TBT SLO 0.1s、免费 0.5s（作者自述比生产阈值放宽，因 Python 实现含遥测开销）；主实验付费占 5%（对齐 ChatGPT 式免费主导分布）；全员 token budget 512，SLAI 活跃上限=每批 decode 上限=128。
- 核心数字原文口径：高负载下中位 TTFT 从 Sarathi-Serve(FCFS) 的 1.5s 降到 0.7s（−53%）；中位 TTFT≤0.5s 约束下最大可服务速率 1.15→1.45 rps（+26%）。对照面还包括 Sarathi-Serve(SPF)、SLAI(FCFS, 固定 δ)、SLAI(SPF, 固定 δ)、vLLM——**SPF 排序单独用在 Sarathi 上也能改善中位 TTFT**，SLAI 的增益=SPF+临期推迟+动态 δ 三层叠加。
- 附录 F 另报：不同 prompt 长度下的策略表现、prefill 阶段付费用户优先的影响、付费占比升到 50%/95% 的对比〔V：前 25 页未含，未核〕。

## 批判性评估（Reviewer#2 视角）

1. **单卡单模型的世界**：43 页理论的全部分析在单节点，多节点路由只有"简单负载均衡"一笔——而多 GPU/分离式架构（Mooncake/Splitwise）恰是 prefill/decode 跷跷板的真正主战场；
2. **吞吐最优 ≠ SLO 最优**：RAD 的最优性是稳定性意义上的；SLAI 是工程启发式（无 SLAI 的理论界），两半之间存在证明断层——题目里的"Theory and Practice"缝合痕迹明显；
3. **计算时间模型的光滑假设**：tiling 最优性依赖 GPU 时间模型（roofline 式），真实 SM 争用/量化核的离散跳变可能破坏"温和条件"；重读补一刀：Remark 1 自认 **FlashAttention 融合核未建模**——实践系统标配的注意力实现与模型的差距未被量化，(6) 式的注意力时间项在真实栈上的保真度存疑；
4. **对照面窄**：Sarathi-Serve 之后 vLLM 的 chunked-prefill 演进、及 2025 系调度器（FastServe 的 SJF 族）未入对照。

## 与知识库关联

- **调度理论双子星**：[mell-infocom25.md](mell-infocom25.md)（竞争比，GPU 间迁移）↔ 本文（吞吐最优，批内混排）——两种最优性口径正交互补；
- **prefill/decode 跷跷板**的实测痛点在 [symphony-nsdi26.md](symphony-nsdi26.md)（KV 预取藏搬运）与 [jupiter-infocom25.md](jupiter-infocom25.md)（相位差异化）都出现过——本文给出该权衡的理论坐标；
- **SIGMETRICS 方法论**：排队论进 LLM 系统（Mitzenmacher 综述路线）——网络侧排队论传统（TOPICS T7）对 AI 系统的反向输入，与 TE-CCL 的"TE 方法进 ML"同构；
- [spin-infocom25.md](spin-infocom25.md) 的 MAB 匹配是"请求→模型"维，本文是"请求→批位"维；
- **LLM 服务栈两端的缓存/调度双视角**：[mobilegpt-mobicom24.md](mobilegpt-mobicom24.md) 在端侧用三层记忆复用**砍掉查询次数本身**（需求侧：warm-start 成本 −68.8%，等效整形到达率），本文在服务器侧用 tiling 对齐+临期插队**扩给定到达率下的可支撑容量**（供给侧：稳定界 λ·d̄a≤g）——同一服务栈的两端、同一"每次交互成本"指标的两只手，机制正交可叠加（端侧缓存降 λ、服务侧调度抬容量界），两文互不引用；

## snowball 待读清单

- Mitzenmacher et al. LLM 推理排队论综述（本领域的地图；重读核实：即引文 [19] Mitzenmacher & Shahout, "Queueing, Predictions, and LLMs: Challenges and Open Problems", arXiv:2503.07545）；
- Sarathi-Serve / FastServe（被对照与漏掉的对照）；
- 引文 [17]（先行的排队论模型工作；重读核实：Li, Dai, Peng, "Throughput-optimal scheduling algorithms for LLM inference and AI agents", arXiv:2504.07347——其线性近似 vs 本文阶梯模型的分野见设计节）与其续作；
- de Veciana 组在无线调度方面的经典（maxWeight/backpressure 谱系——RAD 的理论血亲）。

## 实验扩展设计（挂 labs，E 级草案）

**E-LS1 跷跷板的解析前沿**（stdlib 仿真）
- 假设 H7：prefill 优先权重 λ 在 (TTFT, TBT) 两指标上存在可解析的帕累托前沿，且 SLAI 的"临期插队"近似该前沿；
- 方法：两相 M/G/1 近似 + 离散事件仿真（prefill 批构造、decode 迭代、TBT 期），扫 λ 画前沿，叠加"临期插队"策略点；
- 判据：SLAI 型策略距前沿 gap <15%；证伪点：若 gap 随负载 →1 发散，则启发式在重载下失位。
**E-LS2 tiling 粒度的屋顶模型校验**（本机 GPU tiny smoke 可选）
- 用论文式 roofline 近似 + 公开 benchmark 数字，检验"最优 tiling"原则在量化核/不同 batch 下的稳健性；
- 证伪点：若最优粒度对 SM 占用率不敏感假设的偏离 >20%，理论温和条件存疑。
**E-LS3（远期）RAD×MELL 跨层联合**：批内混排（本文）与跨 GPU 迁移（MELL）的两级调度稳定性交互——上层迁移改变下层到达率，吞吐最优性是否可组合。
