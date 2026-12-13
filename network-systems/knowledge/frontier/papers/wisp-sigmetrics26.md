# WISP：抑制浪费与干扰的分布式投机解码边缘服务（SIGMETRICS'26）— 精读笔记

## 元信息

- **论文**：WISP: Waste- and Interference-Suppressed Distributed Speculative LLM Serving at the Edge via Dynamic Drafting and SLO-Aware Batching
- **作者**：Xiangchen Li、Jiakun Fan、Bo Ji、Ali R. Butt、Dimitrios Nikolopoulos（Virginia Tech）、Qingyuan Wang、Deepu John（UC Dublin）、Dimitrios Spatharakis（NTUA）、Saeid Ghafouri、Hans Vandierendonck（Queen's Belfast）——**即 SLED（SEC'25）同班人马，本文是其前作的系统性升级**
- **venue**：PACMNET（Proc. ACM Meas. Anal. Comput. Syst.）Vol. 10, No. 2, Article 55, 2026-06（SIGMETRICS 2026；本库语料 sigmetrics/2026）｜DOI: 10.1145/3805653
- **本地 PDF**：`data/venues/pdf/sigmetrics/2026/0330-wisp-waste-and-interference-suppressed-distributed-speculati.pdf`（pypdf 抽取 32 页/105K 字符，正文与附录 A–D 数字完整，图仅曲线无刻度）

## 一句话与向外行解释

让手机打草稿、让云端 GPU 批改：把 LLM 生成拆成"边缘小模型投机草稿 + 云端大模型验证"，输出分布与纯大模型完全一致（无损）。WISP 首次识别并命名了这个范式的两个扩展性瓶颈——边缘端"白打的草稿"（**Wasted Drafting Time, WDT**）与云端"批改时短请求被长请求拖堂"（**Verification Interference**）——用一个草稿侧拒绝预测器（早停）加一个 SLO 感知的验证批调度器（急件快速通道 + 效用装包）同时压制两者：同一块 A100 在 token 速度 SLO 下可容纳的并发边缘设备数提升至集中式服务的 **2.1×**、SLED 的 **4.1×**。

## 问题（四条）

1. **投机协作范式缺 SLO**：SLED 等前作把验证服务器当 best-effort/FCFS 后端；但用户感知的响应速度由验证服务器返回并提交结果的速度决定。人类默读 175–300 wpm ≈ 4–6 tokens/s，对话/代码/工业指令类应用期望异构 → 分成 {2,4,6,8} tok/s 四个 SLO 类。核心代数：token 速度 s = N_v/(T_draft + T_network + T_queue + T_verify)，前两项在请求到达服务器时已定，服务端唯一可控的是 T_queue + T_verify，于是应用级速度 SLO 化为每请求相对 deadline d_i = a_i + τ_c(i)。
2. **WDT**：固定窗口 K 的投机中验证停在首个拒绝位，后缀 (K−L) 个 token 的边缘算力全部白费（W = (K−L)₊，WDT = W/s_d，把 T_draft 分解为有用部分 + 浪费部分）。实测（draft 吞吐固定 50 tok/s，接受长度 L ∈ {1,6,11,16,20} 五档、每配置 3 次试验）：浪费 token 从 0 涨到约 1750 时 device goodput 从 ~16 跌到 ~4 tok/s，二阶趋势拟合清晰（Fig.1）——浪费直接吞噬固定草稿产能。且 WDT 代入速度公式后直接拉低 s 触发 SLO 违例：FCFS 下 8 tok/s 类违例率 98.35%、6 tok/s 类 94.15%，而 2 tok/s 类 0%（Table 1）——服务能力在紧 SLO 下崩塌正是本文要修的病。
3. **Verification Interference**：批处理收益是算子依赖的——GEMM 主导的 QKV/MLP 随聚合 token 数扩展良好，self-attention 受异构序列长度与 KV-cache 读带宽限制扩展弱；异构长度的验证请求同批时微批成为同步屏障，完成时间被最慢请求锁定。vLLM + LLaMA-70B（2×A100）profiling（Fig.4）：孤立执行时短请求（500 prefix + 5 新 token）时延几乎平坦，与长请求同批后被拉平到长请求水平。
4. **可预测的接受率**：draft logits 的 confidence/entropy/top-2 margin/std 四个统计量与逐 token 接受率单调相关（Pearson 0.377/−0.410/0.386/0.393，总体接受率 0.732，Fig.2/3）——白打草稿可以在边缘侧在线预判，这是设计一的实证地基。

## 设计（四件套）

1. **Intelligent Drafting Controller（早停草稿）**：轻量二分类器读每步 draft logits 统计特征，预测"下一个位置是否首个被拒"，采取 stop-at-first-predicted-rejection 策略动态触发验证而非固定窗口。**Theorem 1（附录 A 证明）**：若预测器在首拒绝位的 false alarm 概率逐点更低，则 E[WDT] 单调不增——把"降 FPR"与"降浪费"用数学钉死。模型遴选：四候选中 3 层 MLP（512-128-64）把 Rejected 类 FPR 压到 **0.425**（XGBoost/LightGBM/RF 为 0.80–0.86，约 2×差距），且单样本推理 RPi5 仅 0.46 ms、RPi4B 2.04 ms（RF 42.6/114.4 ms 直接出局）。
2. **SLO-aware Batch Scheduler（急件优先的效用装包）**：把验证批调度建成长程 goodput 最大化（约束：GPU 内存 + 每请求 deadline），证明 NP-hard 后每 dispatch epoch 归约为 knapsack：效用 U_i = N̂_v/v̂_i（期望接受 token ÷ 边际验证成本）。双队列：t ≥ LST_i = d_i − v̂_i − δ（δ 为吸收估计误差的守护时间）即入 **urgent queue 按 EDF 排序**，其余按 U_i 降序在 utility queue；Algorithm 1 先走时间紧要快速通道、无违例再用效用序列填充，每次试探性加请求都过 FeasibleAdd（内存 + 批完成时间 ≤ 批内最早 deadline）双校验，见违例即停。
3. **Verification Time Estimator（三正交分量加性模型）**：T̂_batch = a·N_linear + b_compute·N_interactions + b_read·N_cached + c。N_interactions = Σ L_total·L_new 用"query-key 交互数"统一冷启动（二次自注意力）与暖缓存（对长 prefix 的线性交叉注意力）两种形态；N_cached 捕捉 HBM 读带宽。OLS 拟合于 A100 + Qwen3-32B 的 173 个配置（123 训/50 测，覆盖 compute/memory-bound 与混合区）：a = 33.14 μs/token、b_compute = 0.0345 μs/interaction、b_read = 4.62 μs/cached token、c = 14.86 ms。profiling 教科书细节：prompt 复用曾造成 >60% 伪加速，用时间戳种子生成唯一 prompt 修掉，变异系数控制在 5% 内。
4. **Verification Engine（无损验证 + 缓存）**：one-step 批量验证只对新 draft 块做 prefill/extend，返回首拒绝位 (R,L) 与拒绝位采样的 extra token（保分布无损，承 Leviathan 证明）；配 PageAttention 分页 KV 与 per-session prefix cache 跨轮复用，使连续验证不重算前缀。通信走 gRPC。

## 评估（要点，只写读到的数字）

- **设置**：verifier = 单块 A100-80GB（vLLM + PageAttention + prefix cache）；目标模型 Qwen3-32B/14B、Llama3.1-70B-Instruct；边缘 draft = Qwen3-0.6B/1.7B/4B/8B；多设备负载由可扩展 verification-workload **仿真器**产生（逐步记录 drafting/network/queueing/verification 四段耗时，端到端 token 速度低于类目标即计违例）；SLO 类 {2,4,6,8} tok/s；容量定义为违例率 ≤ ε 的最大 N（**ε 取值正文未给出**〔V〕）。
- **系统容量（Table 2，Qwen3-32B）**：WISP 164/142/103/86 台 vs 集中式 97/80/54/41 vs SLED 83/42/27/21 → 对集中式 **1.69–2.10×**、对 SLED **1.98–4.10×**，SLO 越紧差距越大。Qwen3-14B：1.24–1.79× / 2.06–2.96×；Llama-70B：1.51–2.46× / 2.56–3.14×。对 SLED 优势的部分解释：SLED 无缓存每轮重算 prefix。
- **系统 goodput（Table 3）**：Qwen3-32B 631.86 vs 326.12（集中式）vs 170.82（SLED）tok/s，即 1.94×/3.70×；Qwen3-14B 1044.92 vs 552.34 vs 276.38；Llama-70B 348.40 vs 191.52 vs 103.25（摘要口径"up to 1.94×/3.7×"）。测量条件（N 取值）表中未标明〔V〕。
- **突发鲁棒性（Fig.9）**：110/155/215 三次峰值叠加 10–55 昼夜基线（Qwen3-32B）：首个 burst 下 8 tok/s 类合规率比 FCFS 高 **18pp**；最大 burst（215 并发）下 2/4 tok/s 类仍高 **17/6pp**，且每次 burst 后恢复全合规更快。违例归因（Fig.8，queue–compute 平面，ρ = t_verify/滑窗均值 > 1.5 判 compute-dominant）：多数违例伴随 t_verify 尖峰而非纯排队积压。
- **Predictor 消融**：draft 接受率 0.31→0.48（0.6B，+54%）、0.42→0.63（1.7B，+50%）、0.47→0.66（4B，+44.7%）、0.53→0.71（8B，+34%）——draft 越小（基线对齐越差）收益越大；系统 goodput 在 N ∈ {2,4,8,16} 下 +20.45%→+30.03%，增益随 N 增大（主因减少验证端无效 FLOPs 与批拉长）。分布漂移（Dolly/Alpaca/CodeAlpaca/GSM8K/MMLU 五源交叉）：测试精度差 ≤2.2pp，混合训练距最优 in-distribution ≤1.9pp。训练集 17,510 样本（73.22% accepted）。
- **Estimator 精度**：R² 训 0.986/测 0.992（差 0.006，无过拟合），MAE 3.85/3.38 ms，MAPE 8.91%/4.93%，5 折 CV 0.982±0.008；compute-bound 配置 N_interactions 占预测时延 >70%，memory-bound 时 N_cached 占 30–50%。误差经 δ 守护时间吸收：适度低估只损失 slack、高估只降利用率——graceful 而非灾难。
- **无损性（Table 13，200 样本×3 次，temp=0.6）**：GSM8K/MMLU/ARC-C 上 WISP 与 AR 精度差 ≤1.5pp 且方向互有胜负（如 Qwen3-32B MMLU 79.50 vs 77.00 反超）。

## 批判性评估（Reviewer#2 视角）

1. **头条数字是仿真产物**：容量与 goodput 全部来自"scalable verification-workload simulator"，真机部件只有单 A100 验证引擎、RPi 上的 predictor 时延微基准、A100 上的 estimator profiling；"prototype system"仅在贡献列表出现一次，多边缘设备端到端真机验证缺失。2.1×/4.1× 的可信度取决于仿真器对 T_network（RTT 分布）与 T_draft（设备异构）的建模，而这两处的参数化细节正文着墨很少。
2. **对 SLED 的 4.10× 有"补课"成分**：论文自己指出 SLED 不用缓存、每轮重算 prefix——PageAttention + prefix cache 是 vLLM 现成能力而非本文贡献，增益中缓存/调度器/predictor 三者无分解消融（predictor 消融只做到 N=16 的 goodput）。干净的对照应是"SLED+cache"；现成的干净对照只有"WISP 关调度器 = FCFS"（Fig.7）。
3. **Predictor 信号偏弱且覆盖损失未量化**：Pearson |r| ≈ 0.38–0.41、Acc 0.751、FPR 仍 0.425——四成真拒绝漏检；MLP 对 accepted 类 FN 19.89%，即约五分之一的本可接受 token 被提前截断 → 每轮接受长度变短 → 同样输出需要更多 speculate-verify 轮次与网络往返，这个 RTT 放大效应论文只以"waste-vs-coverage 权衡"一句话带过、未量化。另：特征数正文写 4（confidence/entropy/margin/std）、Table 8 写 5，笔误级不一致。
4. **适用域收窄**：SLO 类 {2,4,6,8} tok/s 整体宽松（人均 8 tok/s 已算紧类），对 TTFT 型交互或长输出场景未讨论；verifier 固定单 GPU，加性系数绑定部署栈（换卡/换 kernel/换量化需重 profile，论文自认），多 verifier 集群扩展、调度器与缓存的单点故障均未触及。

## 与知识库关联

- **[spin-infocom25.md](spin-infocom25.md)**：SPIN 在推理引擎层调度异构 draft 模型（选哪个小模型），WISP 在多租户服务层决定"何时停、怎么批"——投机解码从"单流加速"到"多用户服务化"的两级推进；两者回答的是投机解码调度问题的不同轴（模型选择 vs 停止时机），天然互补可组合。
- **[jupiter-infocom25.md](jupiter-infocom25.md)**：Jupiter 做边缘设备间协作推理（PP/请求级并行，静态规划），WISP 做边缘-云投机协作（在线调度）——"边缘 FLOPS 不可浪费"同一命题的两条路线；Jupiter 的静态 profiling 规划 vs WISP 的在线 feasibility check 恰成方法论对照组。
- **[sageserve-sigmetrics25.md](sageserve-sigmetrics25.md)**：SageServe 是纯云侧多时间尺度优化（实测负载 → 框架 → 在线），WISP 是边缘-云变体；两者共享同源目标函数——"SLO 约束下最大化 goodput"（仅计验证提交的 token），且都靠"实测画像 → 解析/ML 模型 → 在线调度"的方法链条，可视为同一 serving 谱系在云内与云边的两个采样点。
- **TOPICS T8（硬件-网络交叉）**：加性时延模型是"算术强度与带宽决定行为"的工程化样本——b_read = 4.62 μs/cached token 即 HBM 读带宽项、compute-bound 时 interactions 项占 70%+，与 T8 的延迟数量级坐标系/算子-带宽权衡同构；TOPICS T7（新型协议样本）：边缘-云"草稿-批改"往返本质上是一个应用层协议（接受/拒绝规则 + 拒绝位额外采样保分布无损），可作为分布式推理协议设计的当代样本旁挂在 T7 的协议思想谱系旁。

## snowball 待读清单

1. **SLED**（Li et al., ACM/IEEE SEC 2025，[26]）——本文同团队前作与主要基线；读其系统假设与 FCFS 设计，判断 WISP 增益的"补课"边界（对应批判第 2 条）。
2. **SpecServe**（Huang et al., arXiv:2503.05096，[21]）——单服务器 SLO-aware 自适应投机解码；logits 统计-接受率相关性这一实证线与其同源，需对照其自适应窗口与 WISP 早停的差异。
3. **DSD**（Yu et al., arXiv:2511.21669，[40]）——Adaptive Window Control 的分布式投机解码：同为"窗口控制"问题，吞吐导向（AWC）vs WISP 的 SLO 导向（早停），正面对照样本。
4. **DSSD**（Ning et al., arXiv:2507.12000，[31]）——把验证阶段在 device-edge 间切分省上行带宽；与 WISP 的服务器端批调度正交，可读其同步依赖设计。
5. **P/D-Device**（Jin et al., arXiv:2508.09035，[22]）——云-设备 prefill/decode 分离；与"模型切分/投机协作"合流成边缘 LLM 三条路线的完整拼图。

## 实验扩展设计（挂 labs，E 级草案；主题锚 T8-hardware-labs，兼 frontier 惯例）

- **E-W1｜早停的 RTT 放大效应**（纯 stdlib 仿真，零 GPU）：
  - 假设 H1：stop-at-first-predicted-rejection 的 FN（19.89%）把接受长度截短，同样的输出需要更多 speculate-verify 轮次；在蜂窝级 RTT（≥200ms）下网络往返开销抵消 WDT 节省，存在"固定窗口反超"的临界 RTT*。
  - 方法：按论文 Table 5 的 acceptance 数字（0.42→0.63 等）与 FN 率校准轨迹生成器，扫 RTT ∈ [50,1000] ms × FN ∈ [0,30%]，比较固定窗口 K 与动态停的 per-device goodput。
  - 判据：若 RTT* < 100ms 则早停只适用于低时延接入（WiFi/固网）；证伪点：任何 RTT 下固定窗口都不反超，则"覆盖损失无害"，批判第 3 条不成立。
- **E-W2｜加性 estimator 的跨硬件可迁移性**（挂 T8，本机单 GPU 可做）：
  - 假设 H2：三分量结构（N_linear/N_interactions/N_cached）跨 GPU×模型可迁移，仅重拟合 4 个系数即可达 R² > 0.95。
  - 方法：复刻其 173 配置 profiling 设计（含时间戳去重防缓存污染的 >60% 伪加速陷阱）在本机 GPU + 小型目标模型上重跑，OLS 重拟合并留出验证。
  - 判据：留出配置 MAPE < 10%；证伪点：若必须引入 batch×cached_length 交互项才能达 R² > 0.95，则"三正交分量"只是单部署巧合，跨部署重 profile 的成本被低估。
- **E-W3｜对 SLED 4.1× 的贡献分解**（仿真消融，修批判第 2 条）：
  - 假设 H3：PageAttention + prefix cache（vLLM 现成件）贡献对 SLED 增益的 ≥ 一半。
  - 方法：给 SLED 基线补上缓存重跑容量扫描，得到调度器 + predictor 的净增益曲线（四 SLO 类 × 三目标模型规模按论文 Table 2 网格）。
  - 判据：若净增益 < 2×，头条数字应改口径为"含基础设施升级"；证伪点：若补缓存后 SLED 仍差 3×+，则调度器贡献被本文低估，结论反而加强。
