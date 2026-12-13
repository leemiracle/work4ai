# HALO：有损边缘网络上的语义感知分布式 LLM 推理（INFOCOM'26）— 精读笔记

## 元信息

- **论文**：HALO: Semantic-Aware Distributed LLM Inference in Lossy Edge Network
- **作者**：Peirong Zheng（港理工）、Wenchao Xu*（港科大，通信作者）、Haozhao Wang（华中科大）、Jinyu Chen（港理工）、Xuemin (Sherman) Shen（Waterloo，Fellow IEEE）
- **venue**：IEEE INFOCOM 2026（本库语料 infocom/2026，编号 0636）｜**arXiv**：2601.11676v1（2026-01-16）
- **本地 PDF**：`data/venues/pdf/infocom/2026/0636-halo-semantic-aware-distributed-llm-inference-in-lossy-edge-.pdf`（pypdf 抽取 10 页/56K 字符；Table I–VI、算法 1–3、公式 1 完整，Fig 7–9 仅曲线无逐点刻度——图中数值以正文引述为准）
- **读法**：本地 PDF 全文通读（Abstract→§VII Conclusion + 参考文献），全部数字经源文本逐项核对
- **实现**：3.5k+ LOC C++（atop dllama v0.11.0）+ 1.4k+ LOC Python（atop gpt-fast）+ lm-eval wrapper

## 一句话与向外行解释

- **一句话**：边缘设备合伙跑 LLM（tensor parallelism）时不再苦等丢包重传——用轻量预测器提前判断哪些 neuron group 的激活不重要，把不重要分组派给高丢包设备，master 等满 10ms 就直接合并已到激活继续推理；配合 PLR 感知的异构负载均衡调度。8 台树莓派、5% 丢包下端到端 3.41x 加速，平均精度损失仅 0.067%。
- **外行版**：家里几台设备凑份子跑大模型，WiFi 一丢包全队就得停下来等重传（实测慢 4.26 倍）。HALO 发现模型里不是每块计算都同等重要——提前预判哪些块"丢了也行"，把它们分给网络最差的设备，超时后不等了、拿现有的拼出答案，照样基本答对；真正重要的信息走网络最稳的设备。

## 问题

1. **单边缘节点装不下 LLM** → 分布式并行是必经之路；边缘以单序列 one-shot 推理为主（聊天/智能家居），intra-layer TP 是降时延主流（Galaxy/EdgeShard/TPI-LLM 一线），但 TP 的块间激活同步让性能被 straggler 与网络状况绑架。
2. **现有方法集体预设稳定网络**：室内 PLR 可达 5%、蜂窝 10% 甚至更差。预实验（8×RPi + TinyLlama + dllama，Table I）：TCP 下 PLR 每增 1% TPOT 涨约 617.2ms，PLR=1% 时重传开销已占无丢包 TPOT 的近 70%；5% PLR 下 TCP 3983.52ms vs UDP+10ms 超时 934.95ms（4.26x）——**TCP 的可靠性与高 PLR 互斥**，而通信-计算重叠类优化在有损网络下集体失效。
3. **裸 UDP 会精度崩塌**：激活封装在包里，丢了就是模型损伤。Table II（10% PLR、丢 25% neuron groups，TinyGSM8K，Llama-3.1-8B-int4，baseline 71.6%）：随机丢 → 44.4%（-27.2pp）；丢高范数激活 → 24.4%（-47.2pp）；丢低范数激活 → 70.0%（仅 -1.6pp）。**重要性只在算完之后才可知**（鸡生蛋），且激活分布随输入动态变化、无法靠统计先验——需要运行时预测器。
4. **异构 + 丢包的联合调度**：naive TP 直接 OOM；只按内存分又制造 straggler（算力慢的内存大户被塞满）；直觉地"踢掉高 PLR 设备"又损失总算力、引出计算-通信权衡。

## 设计（四件套）

0. **Neuron group 划分**（分布的基本单元）：
   - MHA 的一个 head 及其输出投影 / MLP 的 up+gate+down 三元组 / LM Head 行，各自是独立可分布单元；
   - 固定组大小 256——为硬件友好实现与量化兼容；dim 6144 的 MLP → 24 组；
   - 权重是纯矩阵参数，对内存与计算的需求随组数**线性**——这是"按组数线性分负载"调度的合法性来源（Insight 2 的前提）。
1. **SAPs（Semantic-Aware Predictors）**——重要性先验的生产线：
   - 基于 DEja Vu 改造三处：①激活范数做回归目标（非 sigmoid 二分类）得细粒度重要性；②提前**一层**（非一块）预测以支撑跨层 overlap；③隐层降至 256/512（8B/13B，原 1000）；
   - 验证损失 2.1%（MHA）/2.4%（MLP）；离线一次性训练（SVAMP 校准集，13B 全程 10min22s）；
   - 合法性依据：semantic features 跨层缓变（引 [17]），前层输入足以预测当前层激活分布；但分布随输入动态变化（Fig 2 两样本差异），故不能用静态统计。
2. **松弛同步 + overlap 执行**：
   - master 在 10ms 超时后合并已到激活、不等重传（超时机制的必要性：否则接收方无限等待、整个推理死锁）；第一层（无语义先验）与 LM Head（logits 必须准）退回 TCP；
   - Pred/Load 两进程与 Comp/Comm 主循环并行（Fig 5）：Pred 用当前层语义特征本地预测下一 block 重要性排名，与 Comm 重叠；Load 提前**一层**（非一块）预载权重，与 Comp 重叠——同层内 Load/Comp 时间与组数同现线性关系，恰好可被 CPU 线程配比重叠（若只提前一块，慢的 MLP Load 会塞满快的 MHA Comp 窗口，浪费等待）；
   - 代价：每设备本地保留全量 KV cache（应对运行时改派 MHA 组），8B、seq 1024 时为 1024·L·2·D 元素、仅 3.3% 模型大小——序列极长时该假设松动。
3. **PLS（PLR-aware Load-balancing Scheduler）**：
   - 形式化：最小化 Σ 逐层 max_i(τk·W/c_i) + 2L(n-1)·Tc（计算 straggler 项 + 星型同步通信项；W 为逐设备逐层分组数分配）。内存预算为硬约束，D=4096、1Gbps 时单次同步 Tc=0.262ms 且对 W 近似常数；
   - ILP（NP-hard）松弛为 LP，三算法分工：Algorithm 1 **Comp-Greedy**（按算力降序贪心填满最快设备，可用最少设备数以削通信项）/ Algorithm 2 **Min-Max**（二分搜索利用率阈值 T_opt，u_i=min(m_i, T·c_i)，最大化全集群并行算力利用率、最小化 straggler）/ Algorithm 3 **PLR-aware 映射**（PLR 升序的设备拿优先级降序的分组——**最高 PLR 设备拿最不重要分组**；例：ρ=[0.0,0.5,0.1]、r=[0.4,0.4,0.2] → 分组 [1,2,3]/[6,7,8]/[4,5]）；
   - 设计哲学（Insight 2）：PLR 感知与负载均衡**正交分层**——调度器只决定"哪组去哪"的映射优先级，不干扰按算力/内存的负载比例；运行时开销约 11ms/次（推理前一次性，远快于解 ILP）。
4. **三阶段工作流**（Fig 4）：
   - **Profiling**：离线（先验数据集收集激活、训 SAPs）+ 每次推理前（用户给定内存预算、Linux 工具采算力与 PLR）——利用边缘环境的时段稳定性假设；
   - **Assignment**：解 PLS 生成各设备调度器，映射 neuron group priority indices；
   - **Generation**：master 发令 → 各 worker 按调度装模型 → Comp/Comm 主循环自回归逐 token，Pred/Load 旁路并行 → master 汇聚 logits 解码下一个 token。

## 评估（要点）

- **testbed 与设置**：
  - 8×Raspberry Pi 4B（1.8GHz 四核、8GB LPDDR4）+ 千兆交换机（Mercusys MS108G）+ workstation；其中 1 台 RPi 为 master（兼负计算量）；
  - tc 控制 master 链路 PLR 模拟丢包；调 CPU 频率（0.6–1.8GHz，步长 0.1）与内存预算（300–6300MB，步长 200）制造异构（随机生成，仅两条限制：总内存 ≥ 模型、平均频率 1.2GHz）；同构场景全 1.8GHz；
  - 模型 Llama-3.1-8B-Instruct / Llama-2-13B-Chat，均 int4；数据集 ARC-Easy/ARC-Challenge（loglikelihood）+ GSM8K（generate until，strict-match）；速度实验用 GSM8K 子集（seq 256 = prompt 128 + 生成 128）；4 seeds 取平均。
- **精度（Table V，25% neuron groups 可能丢）**：HALO 平均 ACC 损失 0.067% vs Random 2.91%。
  - upbound：LLaMA2 77.82/46.08/34.87（ARC-E/ARC-C/GSM8K）、LLaMA3 80.68/50.17/68.16；
  - LLaMA2 ARC-E @PLR 0.05：Random 73.23（-4.59）vs HALO 76.94（-0.88）；Random 精度随 PLR 0.01→0.05 普遍下滑，HALO 基本平稳；
  - 低 PLR（0.01/0.02）下 HALO 在 ARC-C/GSM8K 反超 upbound（LLaMA3 GSM8K +0.76% @0.01，作者推测为 Dropout 式正则化效应）。
- **鲁棒性（Fig 7，LLaMA3 ARC-E，NGLR=1−1/n 从 10% 扫到 100%）**：
  - 绝大多数场景保持 ~75%（upbound 80.68% 的 93%）；唯一显著退化点为 100% NGLR + 5% PLR——意味着整 block 以 5% 概率被跳过；作者论证实际不可达（分布式集群至少保住 master 自身激活）；
  - 对 Random 的优势峰值 +7.24%（5% PLR、87.5% NGLR）；Random 在 PLR≥2% 且高 NGLR 时即跌破 75% 阈值。
- **速度（Fig 8，同构，vs TCP）**：1.01x–3.41x；峰值 3.41x = 8 设备/8B/5% PLR；设备越多加速越大（通信占比更高），8B > 13B（大模型计算占比高、通信优化被稀释）；注意此实验只降通信时间、计算不变。
- **异构（Fig 9，n∈{4,6,8} 随机场景平均，vs Galaxy）**：Min-Max 最高 1.73x（6 设备 8B）；13B 下随设备数 1.23x→1.35x→1.62x（异构面越大 Min-Max 越显优势，利于扩展）；Comp-Greedy 仅在 100Mbps 低带宽下胜 Galaxy（靠减少参与设备数削通信项）；Vanilla TP 因 OOM 无数据。
- **Ablation（Table VI，3 线程 Comp/Pred + 1 线程 Load/Comm）**：Pred-Comm overlap 单开 1.18x / Load-Comp 单开 1.13x / 双开 1.22x(8B)+1.38x(13B)（平均 1.30x）；上界（假想无 Pred&Load 开销）1.47(8B)/1.77(13B)=1.62x，双开达其 81.25%——RPi 四核限制线程配置，多核 CPU 可更高。
- **开销小结**：SAP 内存 37MB（8B 4.5GB 的 0.82%；13B 7.3GB 的 0.32%）；PLS 11ms/次（推理前一次性）；SAP 训练一次性 10min22s（13B）。

## 批判性评估（Reviewer#2 视角）

1. **基线谱系缺中间点**：速度对照只有 Vanilla TP（直接 OOM 出局）与 Galaxy（通信朴素）；"3.41x" 的分母是 TCP——高 PLR 下的最差协议选择。缺失的天然对手是**差异化可靠性混合方案**（重要分组走 TCP/有限重传/FEC，不重要走 UDP 丢弃）：论文把"全可靠"与"随机丢"两个端点打得很漂亮，但没有证明自己站在帕累托前沿上。OmniReduce 只在 related work 划界（训练 vs 推理），未实验对比。
2. **双实现的效度缝隙**：C++（dllama）跑速度实验、Python（gpt-fast+lm-eval）跑精度实验——Table V 的 ACC 与 Fig 8 的 speedup 大概率不同系统产出，两条证据链能否复合成"又快又准"未在同一实现下验证；速度只报平均 TPT，无尾延迟/CDF；10ms 超时为经验值，敏感性分析缺席。
3. **丢包模型过简**：tc 只作用于 master 链路、i.i.d. 丢包；真实无线丢包有突发相关性，而 Algorithm 3 恰恰把重要分组集中到少数低 PLR 设备——单设备突发是否打穿"空间分散保护"未讨论。精度实验固定 25% NGLR、生成长度仅 128 token：自回归误差累积（丢激活的损伤逐 token 放大）在长输出场景完全未测。
4. **"超越 upbound"的解读冒险**：+0.76% 在 4 seeds 均值下大概率在噪声带内，作者用"We speculate"引 Dropout 类比——立论有趣但证据不足；若审稿人较真，这反而暴露缺少显著性检验与 seed 方差披露。UDP 无拥塞控制对共享边缘网的影响（公平性、self-competition）通篇未提。

## 与知识库关联

- **[jupiter-infocom25.md](jupiter-infocom25.md)**：同判"TP 每层张量同步是边缘之癌"，两个相反解法——Jupiter 换范式（PP 通信:计算比 0.08 vs Galaxy 5.19）但假设链路稳定；HALO 保 TP 但用语义信号给同步分级放权（重要的等、不重要的丢）。并读可见完整决策空间：{换并行范式 × 网络可靠性假设}。HALO 的 neuron group 分组粗粒度（256）恰是 Jupiter 批评的"细粒度同步"的反面。
- **[cachegen-sigcomm24.md](cachegen-sigcomm24.md)**：同一母题"有损/受限网络下按内容价值分级传输"——CacheGen 对 KV cache 按张量分布分层编码、按带宽切档（损质量换带宽）；HALO 对激活按重要性分配链路可靠性（损分组换时延）。两者合起来勾勒"语义价值→传输可靠性阶梯"的通用框架。
- **[semantic-caching-infocom26.md](semantic-caching-infocom26.md)**：同批 INFOCOM'26 的语义信号双生子——语义缓存用 embedding 相似度省算力，HALO 用激活范数省等待；"语义"在两文中都是"输出对输入扰动敏感度"的可学习代理。
- **mooncake-fast25 / spin-infocom25**：推理编排族对照——HALO 的 Load-Comp overlap 是 Mooncake layer-wise prefill（KV 异步加载与计算重叠）在边缘 CPU 集群的化身；"按分组重要性选链路"与 Spin"按请求难度选 draft model"同为 runtime 学习型差异化调度。
- **TOPICS**：T2（拥塞控制与性能）——HALO 把"丢包=拥塞信号需重传"的传输层教条翻转为"丢包=可容忍的语义噪声"，是端系统可靠性观的极端化；T7（新型协议）——"重要走 TCP、不重要走 UDP 尽力而为"本质是应用层重造 per-packet importance 的差异化可靠性协议；T8（硬件-网络交叉）——RPi 边缘硬件的延迟/带宽数量级决定了 Load-Comp overlap 可行性与四线程配置的 81.25% 上界达成率，异构内存/频率 profiling 是硬件边界驱动调度的小型样本。

## snowball 待读清单

1. **DEja Vu**（Liu et al., ICML 2023，[17]）——SAPs 的直接源头（contextual sparsity 预测器）；HALO 的三处修改（范数回归/提前一层/瘦身隐层）各自的必要性需回原文核对消融。
2. **Galaxy**（Ye et al., INFOCOM 2024，[3]）——直接 baseline 之一、Jupiter 团队前作；TP+SP tile-wise overlap 在稳定网络下的收益上限，是 HALO 动机实验的隐含对照组。
3. **EdgeShard**（Zhang et al., IoT-J 2024，[8]）——TP+PP 混合的边缘代表，HALO intro 点名的 SOTA 线但评估缺席的基线。
4. **OmniReduce**（Fei et al., SIGCOMM 2021，[31]）——梯度稀疏省传输的数据中心先行者；HALO 划界"减包数 vs 松弛同步"，其 in-switch 路线与语义重要性的组合是开放空间。
5. **TPI-LLM**（Li et al., arXiv:2410.00531，[13]）——70B 低资源边缘 TP 服务、低带宽设备亲和调度，最接近"PLR 感知调度"的前作。

## 实验扩展设计（挂 labs，E 级草案）

- **E1｜突发丢包 vs 重要性分级的空间保护**（挂 T2，trace 级模拟，纯本地）：
  - H1：突发相关丢包（Gilbert-Elliott 型）下 HALO 式"按重要性放置"相对随机放置的加权激活损失优势显著收窄——因为 Algorithm 3 把重要分组集中在少数低 PLR 设备，单一稳定设备的连续突发即可整段打穿保护。
  - 方法：模拟分组重要性分布（幂律，参 Fig 2 形态）+ 两种丢包模型（i.i.d. vs GE 突发），比较"重要性升序↔PLR 升序映射"与"随机映射"的期望加权激活损失。
  - 判据/证伪：若 GE 模型下两策略加权损失差 <10%，H1 成立（HALO 部署前提在真实无线突发下被削弱）；若差距保持，说明分组按 PLR 打散本身抗突发。证伪点：重要分组集中度（由 r 与 ρ 联合决定）是敏感性主参数，需扫 r 扫 ρ 画边界。
- **E2｜差异化可靠性混合基线的解析上界**（挂 T2/T7，桌面级）：
  - H2："重要分组走可靠通道（TCP/有限重传）、不重要走 UDP+超时"的混合方案，在 1–5% PLR 下能用 ≤HALO 1.1x 的 TPOT 换到零激活损失——若成立，HALO 的"直接丢弃"不在帕累托前沿。
  - 方法：用 Table I 的 TCP/UDP TPOT-PLR 曲线 + 重要性占比先验，解析估计混合方案期望 TPOT（重传开销只落在重要分组上）；不需要真实 RPi 集群。
  - 判据/证伪：若重要分组占比 >30% 使重传开销爆炸（混合 TPOT > HALO 1.5x），HALO 设计被佐证；占比阈值本身即"语义稀疏度够不够养活松弛同步"的定量答案。
- **E3｜长生成下的自回归误差累积**（挂 T8，tiny smoke 级，本机可做）：
  - H3：逐 token 激活丢失的精度损失随生成长度超线性累积，论文 128 token 窗口系统性低估长输出场景的退化。
  - 方法：本机 TinyLlama-int4（gpt-fast 路径）在 MLP 前向按 PLR 1–5% 随机 drop 低范数分组，生成 128/512/1024 token 三档 × GSM8K 子集，strict-match 对比；同时记录 SAP 替身（范数阈值）预测错误率随 token 位次的漂移。
  - 判据/证伪：若 1024 token 档与 baseline 差距比 128 token 档扩大 >2pp，H3 成立；若差距稳定，说明激活丢失误差不被自回归放大、论文结论可外推长序列。证伪点：重要性本身随位次漂移（预测错误率上升）与误差累积两个效应需用预测错误率曲线解耦。
