# EdgeMoE：端侧 MoE LLM 推理引擎（TMC'25）

## 元信息

- **论文**：EdgeMoE: Empowering Sparse Large Language Models on Mobile Devices
- **作者**：Rongjie Yi、Liwei Guo（UESTC，STI 一作、Felix Lin 门下）、Shiyun Wei、Ao Zhou*、Shangguang Wang、Mengwei Xu*（北邮为主）
- **venue**：IEEE TMC 2025（本库语料 tmc/2025；arXiv:2308.14352v2，2025-03-07）｜代码：github.com/UbiquitousLearning/mllm（手机端 C++ 引擎即此库）
- **资助**：NSFC U21B2016 / 62032003 / 62425203 等；Index Terms: LLM, mobile devices, mixture of experts
- **本地 PDF**：`data/venues/pdf/tmc/2025/0028-edgemoe-empowering-sparse-large-language-models-on-mobile-de.pdf`（16 页，卷期页码为模板占位 0000–0000，以 arXiv v2 为准）
- **读法**：本地 PDF pypdf 全文通读（Abstract/pilot/设计/评估/相关工作/附录 A 全部读到，抽取质量良好）

## 一句话与向外行解释

- **一句话**：第一个端侧 MoE LLM 推理引擎——非专家权重（热、每 token 必用）永久驻内存，专家权重（冷、占参数大头）放外存按激活换入，配专家级混合精度量化（离线敏感度画像）与基于激活路径统计的预测预取（I/O-计算流水），首次让 >10B MoE 在 Jetson TX2 级 COTS 设备上可推理（精度损失 ≤2%）。
- **外行版**：MoE 模型像一柜子专家，每个词只请一两位出山。手机内存装不下整个柜子，EdgeMoE 把"公共工具"（注意力等非专家权重）留在桌上，把几百个专家锁进仓库，说话前先赌"下一层会叫哪位专家"提前去搬——赌对的概率出奇地高（专家接力有套路可统计）；搬不动的给压缩版（关键专家保高清、边缘专家存模糊版）。

## 问题（pilot 实验四观察，Switch Transformers 系列在 TX2/RPi 实测）

- 背景口径：decoder 自回归逐 token 生成占端到端时间至多 93%，是优化主战场；MoE 以近常量计算复杂度换参数规模（GLaM 105B 需 1TB 外存 <$100，但要 10 tok/s 需 5 卡 GPU ~$65K——存储便宜、算力贵的端侧倒挂）。

1. **专家权重撑爆内存**：ST-base-16 中专家占 86.5% 内存但仅 26.4% 计算——"大而冷"；专家数从 8 →128 峰值内存近线性涨（Fig.2），RPi 4B（8GB）只装得下最小 ST-b-8；就算内存勉强够（TX2 8GB），大模型也会被 OS 内存回收，服务几次推理即被逐出。
2. **逐层换页不可行**：自回归解码每 token 都要过全部层，layer-by-layer swapping 的 I/O 可达计算的 30.9×；即便只按需换专家（判别式换页），per-sample 延迟 TX2 上仍 >17s，per-token 延迟为无限内存 oracle 的 3.2×–3.9×（TX2）/3.3×–3.8×（RPi），I/O 占大头（Fig.3）。
3. **I/O-计算流水被数据依赖卡死**：MoE 要等上一层 router 算完才知道加载哪个专家，无法像 STI 那样顺序预取；且同层各专家激活频率被训练刻意均衡（load balancing loss，为最大化训练 GPU 利用率），按频率缓存热专家无效。
4. **转机：激活路径幂律**——逐 token 的"各层激活专家序列"高度偏斜，20% 最频繁路径覆盖 >99% 激活案例（ST-base-8/16 × SAMsum/GLUE，Fig.4）→ 跨层激活非 iid、强相关，可统计预测——这是全文两个机制（预取、位宽画像之外的第三条腿）共同立足的观察。

## 设计（四件套）

**运行形态**：runtime library 挂进用户 App；双内存 buffer——expert buffer（跨请求常驻，管理与缓存专家）+ working buffer（仅单次推理的中间结果，用完即弃）。两大阶段：offline expert quantization → online expert management。优化目标聚焦 decoder（占端到端时间至多 93%）；兼容静态路由（Hash layer、expert choice——激活只依赖输入 token，可按 token 直接预载无需预测）。

1. **专家中心存储分层**：非专家权重常驻内存（每 token 必用的"热权重"），剩余预算做 expert buffer（默认 10× 单专家大小，约 180MB 额外开销 vs 无缓存基线）；专家激活才换入、用完可逐出。输入两个参数：内存预算 M（1.5–3GB，可比模型小一两个数量级）+ 容差精度损失 P（默认 2%，软目标——MoE 本无精度保证）。位宽不在运行时选（无法预知专家对全局精度的影响）。
2. **Expert-wise bitwidth adaptation（离线）**：先枚举全专家统一位宽定上下界，再逐专家枚举量化到 INT2 的精度损失建敏感度 heatmap（如 ST-b-8 第 1 块第 1 专家 0.44% vs 第 2 专家 0.59% → 后者更重要）；从"最鲁棒"的 top-K 专家开始降到位、其余保高位宽，贪心推进直至损失逼近容差 P → 混合精度模型存储最小化（=加载最快）。量化选 channel-wise linear（解压比 Gaussian outlier-aware 快 1.1×–2.5×，解压时间仅为纯 I/O 的 2.7%，几乎可忽略）；非专家权重经 GPTQ 枚举 INT4/8/FP16/32 后经验上保 FP16（每 token 激活、损失不划算）。免训练免微调、不需训练数据。
3. **激活预测 + 机会式预取（在线）**：离线跑多数据集建统计字典（key=前两层激活状态，value=下层各专家激活概率）；在线在每层 router 结束前按概率顺序预载 1–3 个专家（数量取决于 compute-I/O 速度差）与当前层计算流水；预载持续到 router 出结果为止。最坏情形（作者称从未观测到全失败）退化为按需加载，不劣于被动换页。实测条件概率可达 P(E3=5|E1=3,E2=1)=87.1%。
4. **层感知缓存驱逐**：驱逐分 `L_{i,j} = -f_{i,j} / ((S-i+I) mod S)`（S 为 decoder MoE 层数、I 为当前层、f 为该专家历史激活频率）——同时惩罚低使用频率与"所在层离当前执行位置的环形距离远"；encoder 专家 f=0 优先逐出（re-batching 后只用一次）；encoder-only 模型则初始化为最高频专家。vs Random/FIFO/LRU/LFU 命中率全面占优（幅度见原文 Fig.14）。

**实现细节**：原型 1K 行 Python atop PyTorch/transformers；预载独立线程且**绑到 CPU 小核**防抢计算线程；TX2 上 GPU 反比 CPU 解量化慢，故 dequant 放 CPU；手机端用自研 C++ 引擎 mllm。

## 评估（要点，仅录读到的数字）

- **设置**：7 个 MoE 模型（ST-b-8/16/32/64/128、ST-l-128 26B、GPTSAN top-2 decoder-only）× Jetson TX2（SSD 550MB/s / HDD 50MB/s）+ RPi 4B（SanDisk SDCard）；Ubuntu 18.04；数据集 Xsum/SAMsum（ST 系摘要）+ Wikipedia-jp（GPTSAN 生成），精度口径 Rouge-2；离线画像在 8×A40 上 7.7–28.7 min（410 Xsum + 409 SAMsum 实例，batch 8）。基线五件套：IO-FREE（全驻留）/ IO-QFREE（INT8 全驻留，Quanto）/ IO-EXP（专家按需换页无量化）/ IO-QEXP（IO-EXP + MoQE INT4 专家）/ STI（层间弹性流水，对齐内存足迹）。
- **内存**：vs IO-FREE（全驻留）省 2.1×–38.6×；vs IO-QFREE 0.8×–24.3×（0.8× 即个别配置反而略差）；与 IO-EXP/IO-QEXP 相近、约多 180MB（缓存代价）。大模型（ST-b-128 起）多数基线直接 X——装不下，EdgeMoE 是唯一能跑的。
- **TPOT 加速**：vs IO-EXP 2.64×–3.03×（TX2）/ 2.55×–3.25×（RPi）；vs IO-QEXP 1.19×–2.12×；vs STI 1.22×–2.77×（STI 不区分专家/非专家，加载大量未激活参数故慢）；仍逊于 IO-FREE（预测非全中）；TX2 上胜 IO-QFREE 但 RPi 上反输（老旧 GPU 的 int→float 反量化慢）。**HDD 上 vs IO-EXP 达 4.49×–4.76×**（SSD 仅 2.63×–3.01×）——存储越慢收益越大。
- **存储+精度**（ST-b-8，Rouge-2）：Ours 0.81GB / 损失 0.89% / 0.219，vs IO-FREE 2.43GB / 0% / 0.221，vs STI 0.85GB / 损失 20.0% / 0.176（STI 连非专家一起量化故精度崩）；ST-b-16 同型：Ours 0.95GB / 1.95% / 0.240。存储比 IO-FREE 省 3.03×、比 IO-QEXP 省 1.11×。
- **per-sample CDF**（RPi，ST-b-8）：50 分位延迟 <46s vs IO-EXP <106s。**能耗**：vs IO-FREE 平均 +17%（最低 1.1%）；存储越快、模型越大，能耗开销越小（推理本就是 compute 主导）。
- **消融**（ST-b-8，TX2）：None 0.789s/2.5GB → +量化 0.392s/1.21GB → +预取流水 0.305s/0.78GB → +缓存 0.245s/0.81GB——量化贡献最大单项（延迟 −50%）。
- **手机**（Xiaomi 14 / 8Gen3 / 16GB / MiniCPM-MoE-8x2B，非专家 INT4 组量化、4 大核 4 线程）：vs IO-FREE 内存省 63%、vs IO-QEXP 快 25%——作者自认弱于 Jetson（手机 SoC 算力强，I/O 占比反而更大）。
- **敏感性**：内存预算 1.6–3.5GB 扫描延迟单调降，各预算下均胜 IO-QEXP 的 INT4/INT2 版（ST-base-16：1.8GB 缓存 11 专家 / 3.2GB 96 专家，缓存数与内存线性）；容差 2%→20% 换存储-延迟曲线平滑；离线数据集选择影响小（Xsum/SAMsum 互换差 <0.3%，MiniCPM 用 refinedweb/c4 差约 1%，Table IV）。附录 A 两例摘要输出对照可见量化导致的语义漂移（诚实展示了较差案例）。

## 批判性评估（Reviewer#2 视角）

1. **模型阵容停在 2023**：主力是 Switch Transformers（encoder-decoder、top-1、2021 模型）+ GPTSAN；当代端侧 MoE（Mixtral/DeepSeek/Qwen 系 top-2、decoder-only、共享专家）只补了 MiniCPM 一组手机实验。幂律路径与 2 层 Markov 可预测性是否在 top-2 + noisy gate 路由上保持，全文未验证——这是预取机制成立的前提，却只在单一架构族上观测。
2. **数字口径自相矛盾**：Intro 称内存比全驻留降 "1.05×–1.18×"，评估节同口径却是 2.1×–38.6×；vs IO-QFREE 有 0.8×（更差）配置——intro 的摘要级数字不可直接引用。
3. **预测机制刻画浅**：统计字典固定看前 2 层（Markov-2）、逐层条件概率只给单点示例 87.1%；预载 1–3 专家的带宽-准确权衡、预测失败的尾部延迟（CDF 尾部 vs IO-EXP）无专门分析；Rouge-2 单一精度口径，长生成误差累积未测。
4. **适用域自认收窄**：明确不适用 prefill 与多请求 batch（Applicability 节）——与当代端侧助手（多轮长上下文）核心负载错位；且 RPi 上 IO-QFREE（INT8 全驻留）反而更快，说明 8GB 内存装得下的模型上纯量化仍最优，增益依赖"模型 ≫ 内存"区段——手机端仅 +25% 已预示旗舰机 + UFS4 时代收益继续萎缩。
5. **离线成本与画像漂移被轻描淡写**：敏感度画像需逐专家枚举跑验证集（半小时级、8×A40），且画像与统计字典绑定离线数据集分布——部署后用户分布漂移时位宽分配与预取概率双双过期，无在线更新机制（对比 Spin 的 MAB 在线自适应）；驱逐公式中频率 f 为静态离线统计，同样不随分布漂移。

## 与知识库关联

- **[d2moe-mobicom25.md](d2moe-mobicom25.md)（端侧 MoE 双作）**：
  - 位宽分配：D2MoE 是 token 级在线决策（gating 微调出第二路由维度 + 套娃嵌套存储），EdgeMoE 是专家级离线决策（敏感度枚举贪心，免训练）——免训练 vs 需微调是根本取舍；
  - 预取：两者同用"最热/最可能专家优先"直觉，EdgeMoE 靠 2 层 Markov 统计相关性、D2MoE 靠位宽感知 I/O 重排（HEBF）；
  - 时间线：EdgeMoE（arXiv 2308）先行，D2MoE 可视为对其"离线静态画像"的在线化回应；评测设备也错位（D2MoE 用 RTX 3060/Orin，EdgeMoE 用更老的 TX2/RPi——口径不可直接对比）。
- **[melting-point-mobicom24.md](melting-point-mobicom24.md)（评测口径地板）**：
  - MELT 用物理旁路电池 + Monsoon 功率计 + 热像仪量吞吐/能耗/热/精度，重复 3 次报均值±方差；EdgeMoE 能耗仅"功率×时间"且无热约束与连续推理可持续性测试；
  - 模型基本不重叠（MELT 全 dense 1.1–13B vs EdgeMoE 全 sparse）——端侧 MoE 评测口径至今仍缺 MELT 级基准，两者互补而非可比。
- **[spin-infocom25.md](spin-infocom25.md)（专家选择的模型侧）**：Spin 用 MAB 在线学"哪个草稿模型配哪道题"，EdgeMoE 用离线统计字典学"哪个专家接下一层"——同一"路由可学习"命题，在线自适应 vs 离线静态两端；Spin 的 regret 上界框架恰是 EdgeMoE 静态字典缺的自适应与理论故事。
- **TOPICS T8（硬件-网络交叉）**：RAM vs SSD/HDD/SDCard 的存储层级成本阶梯即端侧的"网络拓扑"；I/O-计算重叠（preload 流水）是"搬运 vs 干活"问题在存储总线的化身，与 D2MoE（GPU-存储）、TE-CCL（训练通信）同族不同介质；挂 `labs/T8-hardware-labs.md` 内存层级条目。
- **师承链**：二作 Liwei Guo 即基线 STI（ASPLOS'23 elastic pipelining）一作——EdgeMoE 对 STI 的 1.22×–2.77× 是"层间流水如何进化为专家间流水"的直接对话。

## snowball 待读清单

1. **STI**（Guo, Choe, Lin, ASPLOS'23）——elastic pipelining 基线源头，理解"层间预取"到"专家间预取"的跨越；
2. **MoQE**（Kim et al. 2022）——IO-QEXP 基线的专家量化法，EdgeMoE 位宽自适应的直接前身；
3. **Kong et al., Serving MoE on resource-constrained edge via dynamic expert swapping**（arXiv:2308.15030）——同期端侧 MoE 换页工作，related work 里的"Edge-MoE"即此，两线对照可见 2023 端侧 MoE 独立发明潮；
4. **Switch Transformers**（Fedus et al., JMLR'22）——幂律路径观察的载体模型与负载均衡训练机制（专家频率均衡的根源，即观察 3 的反命题）；
5. **mllm 仓库**（UbiquitousLearning/mllm）——手机端 C++ 实现的真身，验证 MiniCPM 实验可复现性与当代模型适配进度。

## 实验扩展设计（挂 labs/T8-hardware-labs.md，E 级草案）

三个草案共用一个前置产物：公开 MoE 模型的逐 token 激活路径 trace（E-EM1 直接产出，E-EM2/EM3 复用）。全部可纯 CPU/仿真完成，不需要远程算力。

**E-EM1 激活路径可预测性的跨架构验证**（纯 CPU，HF 模型采样）
- 假设 H1：Markov-2 统计字典的 top-1 预测命中率在 top-1 路由（ST 系）>80%，但在 top-2 + noisy gate（Mixtral/DeepSeek/Qwen-MoE 系）显著衰减；
- 方法：跑公开 MoE 模型采集逐 token 激活路径，构建统计字典，测命中率 vs 条件层数（1/2/3 层）与 vs 预载专家数（1–3）；
- 判据：top-1 系复现出 >80% 命中率即验证论文观察可复现；
- 证伪点：若 top-2 模型命中率仍 >80%，EdgeMoE 预取可直接平移到当代模型；若 <50%，预取收益坍塌为纯缓存命中问题——E-EM 全线降级，同时也坐实批判性评估第 1 条。

**E-EM2 I/O-计算重叠收益的存储带宽扫描**（仿真，消融数字校准）
- 假设 H2：预取可隐藏的延迟比例 ≈ min(1, T_compute/T_load)，EdgeMoE 的有效带宽存在上界；
- 方法：以消融数据（0.305s→0.245s 于 SSD 550MB/s）校准简单流水模型，扫带宽 20MB/s（SDCard）→ 550MB/s（SATA SSD）→ 3GB/s（UFS4.0）画收益曲线；
- 判据：带宽越高收益越薄，显式画出收益跌破 10% 的带宽阈值；
- 证伪点：若 UFS4 带宽下收益 <10%，则预取设计对 2025 后旗舰机基本失效（与论文手机端仅 +25% 的自认一致）；同时把 HDD 4.76× 的收益逻辑显式建模为"慢介质放大预取价值"。

**E-EM3 层感知驱逐分式的对照复测**（离散事件仿真）
- 假设 H3：`L_{i,j}` 相对 LRU/LFU 的命中率增益主要来自层环形距离项而非频率项；
- 方法：合成 Zipf 路径 + E-EM1 采的真实路径，双变量拆解（只频率 / 只层距 / 全项）跑命中率；扫缓存大小 1–20 专家（对齐原文 Fig.14 横轴）；
- 判据与证伪：若全项 vs 只频率增益 <5%，层距项冗余，公式可简化——顺带检验 encoder 专家 f=0 驱逐规则的边界情形（decoder-only 当代模型上该项空转）。
