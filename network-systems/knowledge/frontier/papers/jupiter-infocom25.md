# Jupiter：边缘设备上生成式 LLM 的协作推理（INFOCOM'25）— 精读笔记

## 元信息

- **论文**：Jupiter: Fast and Resource-Efficient Collaborative Inference of Generative LLMs on Edge Devices
- **作者**：Shengyuan Ye、Bei Ouyang、Liekang Zeng、Tianyi Qian、Xiaowen Chu、Jian Tang、Xu Chen（中山大学 + 港中文 + HKUST(GZ) + 美的集团；Ye/Zeng/Chen 即 Galaxy/Asteroid/CoEdge 一脉的边缘协作团队，通信作者 Xu Chen）
- **venue**：IEEE INFOCOM 2025（**本库选取 infocom/2025 rank 110，引用 44**）｜**arXiv**：[2504.08242](https://arxiv.org/abs/2504.08242)（v1，2025-04-11）
- **本地 PDF**：`data/venues/pdf/infocom/2025/0110-jupiter-fast-and-resource-efficient-collaborative-inference-.pdf`（pypdf 抽取 10 页/60K 字符；Table I–VII 与正文数字完整，图 10–12 仅曲线无刻度值）
- **精读范围**：Abstract/Intro/§II 动机/§III 总览/§IV prefill 并行/§V decoding 并行/§VI 评估 全文通读；本笔记全部数字经 PDF 源文本逐项核对。

## 一句话与向外行解释

家里那台旧笔记本跑不动大模型？把同一局域网里闲着的手机、笔记本、智能家电凑成一个"合伙计算团"：模型按层切成几段分给各设备（各自只扛 1/N 参数），再把长问题剪成几截同时塞进这条流水线——加速"读题"；"写答案"时先列提纲、各要点并行展开，再配合"一次猜多个词、一次验证"的投机解码。核心主张：**在边缘这种低带宽环境，pipeline parallelism（PP，只与相邻设备传激活）比 tensor/sequence parallelism（TP/SP，每层多次张量同步）天然合适**；且 prefill 与 decoding 计算性质迥异，必须两套并行策略分别对付，而非一套架构打天下。

## 问题定义

1. **单设备资源墙**：LLM 下沉边缘的动机是隐私（引 Personal LLM Agents survey：80%+ 业界专家认为个人 LLM 应完全/主要驻留边缘），但单设备算力/内存不足，时延与内存双双爆炸。
2. **既有协作系统的通信病**：
   - Galaxy/DeTransformer 等 TP/SP 路线每 decoder 层需多次张量同步（TP 在 MHA 与 FFN 后各一次 all-reduce；SP 每 layer 两次 all-gather）。
   - 实测 4×Jetson Xavier NX 单序列 prefill 的通信:计算比（Table II）：Llama2-7B@100Mbps 下 SP 8.16、TP 6.96、Galaxy 5.19、DeTransformer 3.48——**通信本身比计算慢数倍**；1Gbps 下才降到 1 以下。
   - EdgeShard 等 PP 路线通信最省（(N-1)SH），但**单序列请求下退化为串行**，多设备白闲着——而边缘场景以单序列低时延为主（智能家居意图理解），非数据中心式高吞吐。
3. **被集体忽略的 decoding 阶段**：所有前作只优化 prefill；token-by-token 自回归生成难以并行，恰是生成式 LLM 时延的大头，且逐 token 下 TP/SP 的通信:计算比进一步恶化。
4. **异构与负载不均**：边缘设备算力/内存异构（NX/TX2/Nano）；self-attention 计算量随前缀增长，**等长子序列切分并不均衡**；输入长度逐请求变化，规划不能一刀切。

## 设计四件套

1. **PP 为纲的架构选型（Table I 复杂度对比）**：
   - 各方法死穴：DP 单序列无并行且内存 O(P)；SP/TP 每层同步、通信 2LSH/4LSH；PP 单序列无加速。
   - Jupiter 组合：每设备内存 O(P/N)、单序列计算 O(C/N)、通信量仅 (N-1)·S·H（相邻传激活，L≫N 故远小于 SP/TP）——唯一同时满足三项设计目标（单序列并行/内存分摊/最小化张量交换）。
   - 实测通信:计算比 0.08（7B@100Mbps）/0.01（1Gbps）vs Galaxy 5.19。**一张复杂度表 + 一张实测表完成"为什么不 TP"的论证**，是全文最硬的部分。
2. **Intra-sequence pipeline parallelism（prefill 加速）**：
   - 关键观察：causal decoder 的单向注意力掩码——t_i 只 attend t_1..t_{i-1}（Fig.6a 单向 vs 双向对比），序列内部存在天然的分段依赖结构。
   - 做法：输入切 M 个子序列依次注入流水线，**每 stage 缓存各子序列的 hidden states**，s_i 计算时取出 s_1..s_{i-1} 缓存做 attention 保证正确性（Fig.6b）。
   - 定位：这是 hidden-state 层面的跨子序列依赖消解，与 EdgeShard 的 KVCache 分片不同；思想直承 TeraPipe（训练侧 token-level pipeline，作者自引 [40]），搬到边缘推理。
3. **双 DP 并行规划**：
   - **LLM 划分**：A(1→y,Dn)=min max{A(1→l,Dn-1), T(l+1→y,dn)}，平衡各 stage 耗时；stage 内存（参数+KVCache）超设备预算则 T=∞；复杂度 O(L²|D|)。
   - **序列划分**：注意力负载随前缀增长 → 子序列应**前长后短**（Fig.7 左：等长 vs Jupiter 切分）；W(1→y,k)=min max 慢子序列延迟，约束子序列≥b（b 由各设备加速器利用率画像定，防欠利用）、k≤4|D|（控规划运行时）；复杂度 O(S²max|D|)。q(x,y)（长 x 子序列在总前缀 y 下的延迟）实测画像 + 插值近似。
   - 整个规划**一次性离线，边缘设备上 <5 分钟**，跨数千次推理摊销。
4. **Decoding 两级加速**：
   - **协作投机解码（self-drafting，实装 Medusa token-tree：5 个 FFN draft head、top-1 预测）**，六步工作流：
     ① prefill 末 token 前向得 logits → ② draft head 并行出候选 token → ③ 候选从末 stage **回传首 stage** 再整流水线前向、中间结果精确存 KVCache → ④ 末 stage 评估后验概率定接受/拒绝 → ⑤ 通知所有 stage **从 KVCache 删除被拒 token** → ⑥ 从已接受 token 的 logits 再 draft。每轮 draft+verify 仅一次 LLM 推理；**投机解码 × 流水线的 KVCache 回滚一致性协议**是工程亮点。
   - **Outline-based pipeline parallel decoding**：用（离线预填充并缓存进 KVCache 的）directive prompt 引导先生成答案提纲 → 每个要点包装成独立 point-extending 请求**并发注入流水线**（共享 prefill KVCache 消重复计算）→ 拼接输出。明说 pluggable：数学/代码等链式推理或短答案不适用，"系统自动决定或用户选择"，不适用时降级纯投机解码。

## 评估要点（只录读到的数字）

- **设置**：Homo Env A = 4×Jetson Xavier NX（384 核 Volta，8GB，20W）；Hetero Env B = 1×NX + 2×TX2（Pascal）+ 1×Nano（Maxwell）；带宽 100/500/1000Mbps；模型 Llama2-7B/13B（均 INT4）；LiMA 测时延（prompt 平均 260 token、最大生成长度 64 token）、Vicuna-80/WizardLM/LiMA 测质量。
- **端到端时延（Table IV，秒）**：
  - 7B@100Mbps Homo：SP 53.5 / M-LM 431.2 / DT 228.5 / Galaxy 427.6 / EdgeShard 42.2 / **Jupiter 16.5**。
  - 13B@100Mbps：SP OOM、M-LM 503.4、Galaxy 496.5、EdgeShard 66.2、**Jupiter 26.3**；异构 13B@100Mbps：Jupiter 38.8（次优 EdgeShard 102.4）。
  - **headline 26.1× = M-LM 431.2/16.5**（vs TP 系上限）；vs SP 至多 3.3×；vs EdgeShard 至多 2.7×；异构环境整体 2.6×–21.9×。
- **分阶段**：prefill 每 token 处理时延降 1.4×–7.4×；**decoding 每 token 生成时延降 2.9×–33.2×**（TP/SP 逐 token 通信:计算比恶化 + PP 串行闲置叠加所致）。
- **可扩展性**：4 节点 NX 集群 @100Mbps，vs DT/Galaxy/EdgeShard 至多 23.7×（图 12 曲线，绝对值未标）。
- **解码消融（Table V，vs naive 顺序生成的加速比）**：7B——只开 SD 1.8×、只开 OP 2.3×、全开 3.6×；13B——2.0× / 2.4× / 3.9×（两模块近正交可乘）。
- **质量（Table VI/VII，FastChat + GPT-4o 打分 1–10）**：
  - 总体全线略低于 naive：Vicuna-80 7B 6.59 vs 7.05、13B 6.85 vs 7.19；WizardLM 6.21/6.70 vs 6.26/6.85；LiMA 6.20/6.25 vs 6.72/6.77。
  - 分类别（Vicuna-80）：Generic/Knowledge/Counterfactual 持平或反超（7B Generic 7.33 vs 6.17）；**Coding 4.07 vs 7.07（13B 4.29 vs 7.07）、Math 3.16 vs 4.33（13B 2.33 vs 4.83）——断崖式下跌**。

## 批判性评估（Reviewer#2 视角）

1. **26.1× 是通信崩溃对照组的产物**：分子 M-LM 在 100Mbps 下被每层张量同步拖垮（431s），本质测的是"TP 在边缘网络下有多惨"；架构最近的 EdgeShard 只有 2.7×、SP 只有 3.3×——headline 与公平对照差一个数量级。且所有基线 decoding 均为 naive 逐 token，**给 EdgeShard 装上投机解码**（Medusa 与 PP 正交、可直接叠加）的对照缺失，decoding 增益无法归因于 Jupiter 的独有贡献。
2. **流水线本身不加速 decoding 单步**：verify 每轮跑完整流水线（候选从末 stage 回传首 stage 再前向），单步时延 = 各 stage 之和 + 通信，加设备反而拉长单步；decoding 并行增益全部来自 outline 的**请求级并发**与投机接受率。论文未做"流水线贡献 vs 机制贡献"的归因拆解，2.9×–33.2× 的表述有误导性。
3. **outline 并行改变生成分布，非无损**：投机解码有验证步骤保输出分布（近无损），outline 没有——它改写了 prompting 结构本身；Table VII 的 Math/Coding 崩盘（接近腰斩）是硬证据。"系统可自动决定是否启用"的**路由器无任何实现、特征与准确率数据**；摘要"on-par generation quality"对总体小幅落差（-0.2~-0.5 分）成立，但掩盖了类别性失效。
4. **评估规模偏小且偏离自身动机**：
   - 动机强调长 prompt 下 prefill 超线性增长，实验却用平均 260 token 短输入 + 64 token 截断输出——outline 固定开销（directive 额外 prefill + 提纲生成）在真实长输出下能否摊销未验证；S²max 序列规划与 q(x,y) 画像在真长上下文（数万 token）下的开销未讨论。
   - 工程黑箱一：静态 profiling 假设设备性能恒定，Jetson 20W 持续负载的热降频漂移未处理。黑箱二：Medusa 5 个 draft head 需按目标模型训练，边缘侧由谁训、成本多少只字未提。

## 与知识库的关联

- **mooncake-fast25.md（平台级 vs 算法级镜像对照）**：Mooncake 在数据中心把 prefill/decode 分到**不同机群**（空间分离，优化 goodput/SLO），Jupiter 在边缘四台设备**同一流水线内按阶段换机制**（边缘内存稀缺，付不起分离架构的复制成本）。两者 prefill 加速竟同宗：都源自 TeraPipe 的 causal-mask 子序列流水线——Mooncake CPP 向集群规模放大（多请求 chunk 流水），Jupiter 向设备粒度缩小（单请求切分），**同一思想在两个资源尺度上的投影**。
- **spin-infocom25.md（正交的投机编排）**：同属"资源受限下的推理编排"，SPIN 在**单设备序列上调度异构 draft 模型**（算法级投机编排；注意 SPIN 与 MELL 同属一个作者群），Jupiter 把 Medusa self-drafting 嵌入**多设备流水线**并设计 KVCache 回滚协议（系统级投机编排）。组合题：SPIN 的 draft 选择器放进 Jupiter 的 draft stage，增益是否叠加。
- **splitwise-distserve.md（分离架构的边缘退化）**：Splitwise/DistServe 靠复制内存换相位隔离；Jupiter 表明"相位差异化设计原则"在内存约束下退化为"同流水线内机制差异化"。三篇连读可画出该原则从 ISCA/OSDI（数据中心）到 INFOCOM（边缘）的资源尺度谱系。
- **T7（P2P 与新型协议，分布式域）**：可信空闲设备组成无中心资源池，本质是局域网内的 P2P 聚合语义；Jupiter 之于 Galaxy 的架构转向，如同 P2P 谱系里"换拓扑换协议"式的重新设计。
- **T8（硬件-网络交叉，成本阶梯）**：Table II 的通信:计算比（100Mbps 下 8.16 vs 0.08，差两个数量级）是成本阶梯上"网络带宽↔算力"套利分析的标准范例——架构选型（TP vs PP）完全由硬件比率决定，"网络慢的物理边界在硬件"的实证注脚。
- **mell-infocom25.md（同届内存视角）**：MELL 从 serving 侧压内存占用（注意 SPIN 与 MELL 同作者群），Jupiter 从协作侧分摊内存（O(P/N)/设备）——同一"内存是推理第一约束"判断在服务端与边缘端的两条路径。
- **团队脉络**：CoEdge（ToN'20）→ EcoFL（ICPP'22）→ Asteroid（MobiCom'24）→ Galaxy（INFOCOM'24）→ Jupiter：同一团队把"边缘协作"从 CNN 推理/训练一路做到生成式 LLM，Jupiter 是该谱系从 TP 转向 PP 的转折点（把自家前作 Galaxy 列为被超越基线，对照诚意尚可）。
- **学习提示**：本文的范文价值在"复杂度表驱动的架构论证"——Table I（理论复杂度）+ Table II（实测通信:计算比）先钉死选型，再展开机制；这种"先算账后设计"的写法值得系统论文借鉴。

## snowball 待读清单

1. **Galaxy**（INFOCOM 2024，[8]）——同团队前作、TP+SP 混合路线，读它才能看全"为什么转向 PP"的完整论证链。
   - 顺带核对其后续 DeTransformer 扩刊版（TPDS 2024，[35]）的通信-精度权衡是否改变 Table II 的比值结论。
2. **EdgeShard**（arXiv:2405.14371，[10]）——最近的 PP 基线，其 layer 划分与 KVCache 分片策略 vs Jupiter 双 DP 的差异值得细读。
3. **TeraPipe**（ICML 2021，[40]）——intra-sequence pipeline 的思想源头（同时喂出 Mooncake CPP 与 Jupiter 两条谱系）。
4. **Medusa**（arXiv:2401.10774，[23]）——Jupiter 实际嵌入的投机解码实现；draft head 训练成本是本文未谈的黑箱。
5. **hPipe**（NAACL 2024 Industry，[41]）——异构廉价设备上的长上下文流水线，与 Jupiter 的异构 DP 规划直接可比。

## 实验扩展设计（挂 labs，E 级草案）

- **E1｜通信:计算比交叉点模型**（挂 T8，纯本地可做，无需 Jetson）：
  - H1：Jupiter 对 TP/SP 系的优势随带宽单调收窄，存在交叉点 B*，超过后 Galaxy 式细粒度通信-计算重叠反超。
  - 方法：Table I 解析式 + 本机 GPU 实测每层耗时与激活大小，扫带宽画"PP vs TP 端到端时延"曲线族，求 B*。
  - 判据/证伪：若模型预测 B*<100Mbps 或无交叉点（PP 恒优），则与 Table II 实测的 TP/SP 恶化趋势矛盾，说明解析模型漏了重叠项。
- **E2｜outline 并行的质量-时延前沿**（单 GPU 模拟即可）：
  - H2：outline 的时延收益随输出长度增长而收窄（请求级并行上限 4|D|、固定开销不变），质量损失随推理链深度单调放大。
  - 方法：point-extending 请求并发喂 vLLM（共享 prefix cache 等价于请求级流水线），对照 naive 生成；输出 64/256/1024 token 三档 × 任务类别（Generic/Math/Coding），LLM-as-judge 盲评。
  - 判据/证伪：若长输出下时延收益仍 >2× 或 Math 质量差 ≤0.5 分，H2 被证伪——outline 并行比论文承认的更通用。
- **E3｜静态规划的漂移鲁棒性**（挂 T8）：
  - H3：双 DP 规划基于静态 profiling，持续推理下热降频/后台争用使 stage 失衡随时长增长，流水线气泡单调放大。
  - 方法：本机 GPU 持续推理记录频率与单层耗时漂移曲线，注入序列划分模拟器，量化（实际−规划）时延 gap 随时间演化。
  - 判据/证伪：若 30 分钟持续负载下单层耗时方差 <5% 且 gap 不增长，则静态规划足够鲁棒，H3 证伪。
