# HAT：帽形端云协同 LLM 推理框架（INFOCOM 2026）— 精读笔记

## 元信息

- **论文**：A Novel Hat-Shaped Device-Cloud Collaborative Inference Framework for Large Language Models
- **作者**：Zuan Xie、Yang Xu (Member, IEEE)、Hongli Xu (Member, IEEE)、Yunming Liao、Zhiwei Yao（中国科学技术大学计算机学院 + 苏州研究院）
- **venue**：IEEE INFOCOM 2026（本库语料 infocom/2026，编号 0209）｜PDF 页脚水印 arXiv:2503.18989v1 [cs.LG]，2025-03-23 挂出
- **本地 PDF**：`data/venues/pdf/infocom/2026/0209-a-novel-hat-shaped-device-cloud-collaborative-inference-fram.pdf`（pypdf 抽取 13 页/约 77K 字符；公式与 Table 1–5 完整，Fig.1–12 仅曲线无逐点刻度——图中数值以正文文字引述为准）
- **读法**：本地 PDF 全文通读（Abstract→§6 Conclusion）；本笔记数字均出自源文本；本人自行推算处单独标注 [W-推算]

## 一句话与向外行解释

- **一句话**：把 LLM 竖着切成三段——最底下的浅层和最顶上的输出头留在手机/开发板上（守住输入输出的隐私），中间绝大多层放云端（守住算力），再在端侧"浅层+头"之间插一个蒸馏出来的轻量 adapter 当草稿模型，用投机解码让"端侧打草稿、云端批改"一次往返确认多个 token；配上传输-计算重叠的 prompt 分块与动态 chunk size，实测 TTFT 降 41%–54%、TBT 降 41%–77%。
- **外行版**：云端大模型答得准但慢、还偷看你发的原文；把模型的首尾两截留在你设备上、只把中间"看不懂的中间表示"传上云，隐私就有了——可中间表示比原文胖得多，传一次等半天。HAT 让设备先用"首尾两截+一个小补丁"拼出的迷你模型自己猜一段答案，云端一次核对整段（猜对几个算几个），往返次数大减；长问题再切成小块边传边算，不用等整块传完。端侧草稿环+上行下行的验证路径画在一起像个礼帽，故名。

## 问题（四条）

1. **纯云服务双重失分**：自回归逐 token 生成天然慢；原始数据上云在传输与存储中暴露隐私，输出也可能泄密——引调查显示 81% 受访用户对云 LLM 的时延与隐私不满（自动驾驶、健康监测等场景尤甚）。
2. **三条既有端云路线各有死穴**（Table 1 的 G/# 对照）：Basic（Apple Intelligence 式端侧 SLM+云端 LLM 分流）牺牲精度；SD 式端云投机解码快且准，但输入输出 token 在端云之间明文共享，隐私裸奔；Split/U-shaped 推理保护输入输出双向隐私，但交换的是 hidden states——体量远大于 token，长 prompt 下 prefill 通信占 TTFT 80% 以上，decode 又逐 token 往返，慢。
3. **合体后的新病（本文真正的动机实验）**：U 形+SD 组合后，长 prompt 的 hidden states 整块上传造成 prefill 大块通信延迟；且云端连续批处理里 prefill（长 prompt）与 decode 混跑时，长 prompt 独占计算资源，拖慢所有 decode 阶段设备（Fig.1(c)：批内混入 512+ token 的 prefill 后，云端计算延迟随 prompt 长度近线性上涨；32-token 仅比 1-token 高 10.1%）。
4. **分块本身有双刃**：chunk 越小对 decode 越友好，但 prefill 碎片化、推理步数暴增——Fig.1(d)：2k prompt 按 32 切块，总计算延迟降 82.3ms，但 TTFT 涨约 6.6×。chunk size 必须自适应优化，不能拍脑袋固定。

## 设计（四件套）

1. **帽形本体：U 形切分 + 端侧草稿环（"帽"到底是什么）**。部署侧视图：LLM 的 n 层从下往上排，最底 m 层（m<10%·n，实验中 Vicuna-7B 取 2/32 层、Vicuna-13B 取 3/40 层）与最顶 LM head 留在端侧，中间层（7B 的 #2–#31 共 30 层）在云端。数据流两条：**验证路径**（实线）token→端侧浅层→hidden states 上行→云端中间层→deep hidden states 下行→端侧 head 出 logits——这条"上行-云端-下行"构成**帽冠**；**草稿路径**（虚线）完全本地：浅层→adapter→head 绕一圈——**帽檐**。U 形推理的 U 加底部本地草稿环 = 礼帽侧影。核心巧思：草稿模型不是独立 SLM，而是 `w_S = H_L∘Λ∘w_L^m`——**复用 LLM 自己的浅层与头**，只训一个 Λ（结构与 self-attention 模块同构，参数与计算都小于 FFN），新训练参数仅 67M/105M（7B/13B），远小于 Medusa 头的 591M/760M。SD 对 TBT 的收益机理：U 形每 token 一次完整往返，HAT 一次往返验证 μ_i 个草稿 token、平均接受 2 个左右，往返频率除以接受长度。
2. **状态监控 + chunk size 闭环（Eq.1–3）**。云端逐轮记录批 token 数 μ̂_t 与计算延迟 η̂_t，用移动平均（α=0.8）维护负载估计 μ_t 与预测函数 g_t(·)（批 token 数→延迟）；设备上报草稿时延 γ_i、上下行带宽 β_i,up/β_i,down。最优 chunk size 解方程：`X_i·A/β_i,up = g_t(μ_t) + g_t(μ_t+X_i)/P`（A=每 token hidden state 体量，P=云端流水线深度）——让"第 k+1 块的上行时间"恰好填满"第 k 块的排队+计算时间"，传输-计算流水线零气泡；P 来自云端多 GPU pipeline-parallel，每卡延迟除以 P。
3. **投机解码模块（Eq.4–5）**：Λ 用知识蒸馏学中间子模型，损失 = Smooth L1（对齐 LLM 与草稿模型喂给 head 前的 hidden states）+ 0.1×Cross-Entropy（对齐输出分布），训于 ShareGPT（承 EAGLE 的特征级蒸馏配方）。草稿自适应停止：草稿 token 的 softmax 概率最大值低于阈值 η=0.6 即停——避免把算力浪费在难题 token 上。
4. **并行草稿（Eq.6）**：验证阶段设备不闲着，取上轮草稿末步 top-k token 为候选分支起点，并行预生成候选草稿序列；若验证纠正出的新 token 命中某候选，对应预生成序列直接用于下轮。步数 λ_i=⌊(μ_i·A/β_up + g_t(μ_t) + μ_i·A/β_down)/γ_i⌋——恰好把"上行+云等+下行"窗口塞满，不与验证抢资源。

## 评估（要点，只写读到的数字）

- **测试床**：物理原型——云端 Xeon Platinum 8358P + 8×RTX A6000 + 512GB RAM；30 台 Jetson（20×AGX Xavier 32TOPS/Volta + 10×AGX Orin 200TOPS/Ampere，均 32GB）。软件栈 Docker Swarm + PyTorch + MPI（端云通信）+ FlashAttention/FlashInfer（page attention 与连续批处理）+ NCCL（GPU 间流水线）。异构性：设备模式分档（Orin mode0 推理比 Xavier mode1 快约 10×），每 5 个请求随机换档；WiFi 三组各 10 台、距路由 2/8/14m，iperf3 实测上行 5–10MB/s、下行 10–15MB/s。
- **数据与模型**：SpecBench（Vicuna-7B，prompt 均值 351.2/P90 891.0/标准差 397.3；其中摘要任务均值 877.3、翻译仅 82.5）；CNN/DM（Vicuna-13B，均值 1036.6/P90 1772.0，11490 篇新闻）。输出上限一律 128 token。请求泊松到达，默认云端流水线深度 4。
- **基线（全部强制套进 U 形以对齐隐私设定）**：U-shape（端 2/3 浅层+头）、U-Medusa（4 头+树验证 size 8）、U-Sarathi（Sarathi-Serve 移植，固定 chunk 128/256）。
- **总体**：SpecBench@6 req/s：HAT TTFT 384.2ms vs 609.2/644.6/646.2；@4 req/s TBT 降 31.9%/22.5%/41.3%。负载 4→9 req/s：HAT TBT 仅涨 5.3%（U-Sarathi 7.8%、U-Medusa 64.5%、U-shape 44%）——分块+SD 使时延对负载不敏感。CNN/DM@4 req/s：TTFT 1027.4ms vs 1750.6/2214.8/2140.8，TBT 降 40.8%/77.2%/74.7%（77% 大头来自 U-Medusa 树验证把云端打过载）。
- **每 GPU 计算延迟**：SpecBench 均值 6.8ms/标准差 1.3ms（U-Sarathi 6.5/1.2、U-Medusa 10.0/8.1、U-shape 8.4/7.1）；CNN/DM 12.4/1.1 vs 11.9/3.4、23.3/27.5、18.9/24.6——方差崩塌全是长 prompt 混批所致。
- **SLA 达标率**（流水线深度 1）：SpecBench prefill SLA 350ms→HAT 100% vs 76.8/78.8/86.6%；CNN/DM 300ms→100% vs 64.7/68.9/76.3%。Decode 侧：SpecBench 50% 请求满足 489.3ms（其余三基线同分位需 565.0/659.8/786.1ms）；CNN/DM 90% 分位 1352.7ms vs 1561.5/3109.6/3357.8ms。
- **SD 单机性能**（单设备消干扰）：SpecBench HAT 训练参数 67M、accept length 2.06、加速 1.65×，U-Medusa 591M/1.89/1.41×；CNN/DM HAT 105M/1.98/1.60×，U-Medusa 760M/1.75/1.45×——**参数省一个数量级，接受率反而更高**（阈值早停+特征蒸馏的功劳）。
- **消融（Table 5）**：SpecBench 上 U-shape 基线 655.6/52.3ms（TTFT/TBT）；+PC 单开 TTFT 655.6→384.0（−41.4%）；+SD 单开 TBT 52.3→38.3（−26.8%）；三件全开 384.2/26.4（TBT 共降 49.5%）。CNN/DM：基线 1989.0/128.1；全开 1039.9/43.5（SD+PC 无 PD 时 49.3）。
- **流水线深度扫描**：深度 1 时 SpecBench HAT 431.4/39.2ms vs U-Sarathi 1080.0/67.5 等；深度增至 4 各家 TTFT/TBT 均降、HAT 恒最优（CNN/DM@PL4：TTFT 降 36.9/40.7/40.1%、TBT 降 32.3/33.9/47.1%）。
- **动机实验补录**：2k prompt 下 U 形 TTFT 3.57s，其中通信 3.20s（89.6%）、云算 0.28s（7.8%）、本地 0.09s（2.5%）；512-token 通信延迟为 128-token 的 4×。〔V〕hidden state 每 token 体量 A 的显式数值论文未给；按 Vicuna-7B hidden 4096×fp16=8KB/token、2k token=16MB、5MB/s 上行=3.2s 推算，与 Fig.1(b) 的 3.20s 恰好自洽 [W-推算：我的算术核对，非论文数字]。

## 批判性评估（Reviewer#2 视角）

1. **隐私主张无威胁模型支撑**：上行的浅层 hidden states 是明文，相关工作自己引了 Split-and-Denoise（中间数据加噪）却未采用任何防御；"raw tokens 不出端"只是弱声明，对 inversion 攻击（从中间表示还原输入）零测试。隐私是本文与 U-Sarathi/U-Medusa 拉开定位的卖点，却是全文最未量化的一环。
2. **基线池被预先裁剪 + 关键消融缺席**：正式评估把纯云、纯 SD（动机实验 Fig.1(a) 出现过）全部排除，"专注隐私"的理由成立但代价是时延-隐私权衡前沿不可见；更尖锐的是：U-Sarathi 用固定 chunk（128/256），HAT 用自适应 chunk，但 Table 5 只拆 SD/PC/PD 三开关，**没有"自适应 vs 固定 chunk size"的对照**——Fig.1(d) 恰恰证明固定小 chunk 可把 TTFT 推高 6.6×，HAT 的核心贡献（Eq.3 动态求解）是否真正绕开这个坑，缺乏直接证据。
3. **精度零数字**：全文没有 perplexity 或任务准确率表，"maintaining promising accuracy" 完全押在 SD 理论上；且实现的接受规则是贪心匹配（与 LLM 推理结果相同才接受），只保 greedy decoding 的输出等价，采样式生成（温度>0）所需的 Leviathan 式拒绝采样未实现也未讨论。accept length 2.06/1.98 只在单设备无干扰场景测得，多设备混跑下接受率漂移未报。
4. **规模与带宽假设是收益放大器**：峰值 9 req/s@30 设备、输出一律 128 token——长生成场景 TBT 优势是否持续未知；30 设备共享同一只云 LLM，多租户/多模型未触及。收益结构高度依赖"WiFi 窄带宽 × hidden state 胖体量"：带宽越低 SD 摊薄往返越显著，5G/WiFi7 时代优势必然收窄，论文未给临界带宽分析。另：符号复用（η_t 既是云端计算延迟又是草稿阈值、μ 既是批 token 数又是草稿长度）、摘要里"thereby incurring substantial communication delays"把自家优点写成缺点的病句，暴露赶工痕迹。

## 与知识库关联

- **协同推理谱系三代对照**：[galaxy-infocom24.md](galaxy-infocom24.md)（设备间层内 TP/SP 横切）→ [jupiter-infocom25.md](jupiter-infocom25.md)（边缘 PP+SD，主张 PP 在低带宽边缘天然合适）→ 本文（纵向 device-cloud U 形切分+SD）。Jupiter 的"decode 阶段被前作集体忽视"论断在 HAT 中再次验证——HAT 的 TBT 改善全部来自 SD+PD 两件；Jupiter Table II 的通信:计算比分析方法可直接搬到 hidden state 交换场景。
- **SD 编排的正交两轴**：[spin-infocom25.md](spin-infocom25.md) 横向（一排异构草稿模型，MAB 按请求选）、HAT 纵向（单一草稿模型但与 LLM 共享浅层+头，训练参数省一个量级）——两篇并读可画出 SD 系统设计空间的两条轴；Spin 的"批处理与投机解码打架"问题在 HAT 中以 chunk 化混批缓解，是同一矛盾的两种解法。
- **端侧资源约束**：[d2moe-mobicom25.md](d2moe-mobicom25.md) 用量化+专家卸载对抗内存墙；HAT 端侧只驻留 m<10% 层+adapter（新增训练参数 67M），是"不下放整模型、只下放首尾"的第三条路。
- **prefill/decode 干扰同源问题**：[mooncake-fast25.md](mooncake-fast25.md) 用分离架构根除混批干扰，HAT/U-Sarathi 用 chunked prefill 在混批内止痛——Fig.1(c) 的"1 prefill+9 decode"混批实验与 Mooncake Fig.2 的两阶段特征刻画同构，可并读形成"分离 vs 分块"两条路线的对照笔记。
- **TOPICS T7（P2P 与新型协议/分布式域）文字引用**：端云协同推理本质是广域分布式资源组织——状态监控模块（设备上报 γ/β、云端维护 g_t）+云端集中决策 chunk size，是控制面/数据面分离（SDN 式）在推理服务上的重演，用法同 [cassini-nsdi24.md](cassini-nsdi24.md) 的 T7 条目。
- **TOPICS T8（硬件-网络交叉）文字引用**：全文核心约束就是一条硬件-网络算术——hidden state 每 token 体量（hidden_size×精度）乘以 prompt 长度，除以 WiFi 实测带宽，得通信秒数（见评估节 [W-推算] 的 3.2s 核对）；Jetson 模式分档模拟异构算力、iperf3 标定带宽梯度，是端侧硬件分层的标准实验法，可入 T8 的测量方法论案例。

## snowball 待读清单

1. **EAGLE**（Li et al., arXiv:2401.15077）——HAT 的 adapter 蒸馏配方（Smooth L1+CE 特征级对齐）直接承它；读 EAGLE 才能判 HAT 草稿模型的质量上限与接受率天花板。
2. **Sarathi-Serve**（arXiv:2403.02310）——chunked prefill 思想源头，U-Sarathi 基线的本体；对照可见 HAT 把"服务器内分块"改造成"跨 WAN 传算重叠"增量在哪。
3. **Sa et al., "Ensuring bidirectional privacy on wireless split inference systems"**（IEEE Wireless Communications 2024）——U 形推理的原始出处，看它如何论证双向隐私，反衬 HAT 隐私声明的薄弱。
4. **Split-and-Denoise**（Mai et al., arXiv:2310.09130）——中间表示加噪的隐私增强路线，HAT 未走的那条岔路，也是攻防实验的对象。
5. **Oh et al. uncertainty-aware hybrid inference**（arXiv:2412.12687）与 **Citer**（arXiv:2502.01976）——端云 SD 编排的另两种答案（不确定性门控/token 级路由），与 HAT 的固定 adapter+阈值早停构成完整设计空间。

## 实验扩展设计（挂 labs，E 级草案 3 个；全部纯本地可完成，止于机制观察级）

- **E1：Eq.(3) chunk size 闭环的最优性与鲁棒性**（挂 [labs/py](../../../labs/py) 通用槽，离散事件模拟）
  - **H1**：带宽/云负载平稳时，Eq.(3) 解与穷举最优 TTFT 的差距 <10%，且 TTFT–chunk size 曲线在解附近平坦（±20% chunk size → TTBT 变化 <5%）。
  - **方法**：用 Fig.1(b) 校准的参数（A≈8KB/token [W-推算]、β_up∈[5,10]MB/s、g(·) 分段：≤512 token 近平坦、>512 线性）搭 hidden-state 流水线模拟器，扫 chunk size 与并发设备数。
  - **证伪点**：多设备争抢使上行带宽时变，α=0.8 移动平均跟不上 → 固定点漂移，Eq.(3) 系统性偏离穷举最优；或曲线在解附近尖锐（chunk size 稍偏 TTFT 即翻倍）则"自适应"其实是对精度的赌博。
- **E2：隐私声明的攻击面测量——浅层 hidden state inversion**（挂 [labs/T5-security-labs.md](../../../labs/T5-security-labs.md)）
  - **H2**：Vicuna-7B 前 2 层输出的 hidden states 可被轻量 inversion decoder 以 >50% token 召回率还原 prompt 片段。
  - **方法**：冻结前 2 层，在 ShareGPT/CNN/DM 上训小型 seq2seq decoder（输入 hidden state 序列、输出 token 序列），测 token recall/BLEU；对照组加 Split-and-Denoise 式噪声再看退化曲线。
  - **判据/证伪点**：召回率高 → "隐私增强"只剩防 honest observer 的弱声明；若 2 层表示已抽象到还原率近随机，则 U 形/HAT 的隐私主张反被加固——两个方向都是可发表结论。
- **E3：accept-length × 带宽耦合的临界点分析**（挂 [labs/py](../../../labs/py)，解析+模拟）
  - **H3**：存在临界上行带宽 β*——β_up>β* 后 SD 验证多传 μ_i 个草稿 token hidden states 的开销不再被往返摊薄，HAT 对 U-shape 的 TBT 优势 <10%。
  - **方法**：解析式 TBT_HAT≈(μ·A/β_up+g(μ_t)+μ·A/β_down)/accept vs TBT_Ushape≈(A/β_up+g(1)+A/β_down)；扫 accept∈[1.5,3]、β∈[1,100]MB/s，用论文 Table 4（accept 2.06、加速 1.65×@5–10MB/s）反标定。
  - **证伪点**：若 β* 落在 50MB/s 以下，则 5G/WiFi7 时代 HAT 的 TBT 主张适用域比论文声称的窄得多——这直接限制其部署叙事；若 β* 很高（>100MB/s），则 SD 路线在可预见带宽内始终成立。
