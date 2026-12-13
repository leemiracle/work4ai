# FIMI：用生成式 AI 补齐联邦学习的缺数（IEEE TMC'24）— 精读笔记

## 元信息

- **论文**：Filling the Missing: Exploring Generative AI for Enhanced Federated Learning over Heterogeneous Mobile Edge Devices
- **作者**：Peichun Li、Hanwen Zhang、Yuan Wu（通信作者，澳门大学智慧城市物联网国家重点实验室）、Liping Qian（浙工大）、Rong Yu（广工）、Dusit Niyato（Fellow，NTU）、Xuemin (Sherman) Shen（Fellow，Waterloo）——Niyato/Shen 圈"生成式 AI 进边缘网络"谱系
- **venue**：IEEE Transactions on Mobile Computing 2024，DOI 10.1109/TMC.2024.3371772，Crossref 引用 75（取自 `data/venues/metadata/tmc-2024.jsonl` 侧车，2026-10-11 读）
- **本地 PDF**：`data/venues/pdf/tmc/2024/0437-filling-the-missing-exploring-generative-ai-for-enhanced-fed.pdf`——注意这是 **arXiv:2310.13981v2**（2023-10-29，cs.LG）预印本，公式/图表编号以 v2 为准，TMC 正式版或含增补〔V〕
- **抽取质量**：pypdf 全文 72,750 字符、13 页，正文完整可读；仅图内轴标为字形码（已解码关键标注：Fig.1 的 "~4 times"、Fig.4 的 CLSD 收敛精度标注）

## 一句话与向外行解释

联邦学习让每台手机只拿自己手头的照片练模型再汇总，但各家数据"偏科"严重（有人只有猫没有狗），全局模型学得又慢又差。FIMI（FIlling the MIssing）的思路：训练开始前，服务器用一个在公共数据集上预训练好的 diffusion 模型给每台设备"补缺"——算力强、信道好的设备多补几张合成图，本地偏科的类别重点补——把各家数据分布拉平到接近均匀以加速收敛；"每台设备补多少"由一个以设备侧总能耗最小化为目标的优化问题统一解出。外行版：与其让每个学生硬啃自己那摞歪教材，不如先由图书馆按各人书包容量和体力精准配发一批补充读物，全班的平均水平反而更快提上去——而且总耗电更少（摘要宣称最多省 50%）。

## 问题定义

- **数据异质性拖慢收敛**：动机实验（VGG9、20 台 Nvidia Jetson Nano、CIFAR100、Dirichlet 划分）显示 Dir(0.9) 的收敛精度显著优于 Dir(0.3)——non-IID 程度本身就是可操作的杠杆，"把分布补平"有实证空间。
- **增广的能耗代价被既有工作无视**：同一实验下半张图，固定时延下本地数据量翻倍 → 单轮训练能耗约 **4 倍**（计算能耗 ∝ 数据量 × f²）——生成式增广若不配套资源管理，会直接吃掉电池寿命；现有 GAN-based FL 数据补偿（[22][23]）生成质量差（模糊）且不管训练成本。
- **服务器看不到本地数据**：直接在目标任务上拟合"数据量-学习误差"关系会泄露隐私，需要公共代理任务绕开。
- **形式化**：混合数据集 Dmix = Dloc ∪ Dgen 下，最小化单轮设备侧总能耗（计算 + 上行通信），约束为全局学习误差上限 Δmax、单轮时延上限 Tmax、每设备合成量上限 Dmax 及频率/带宽/功率盒约束（P1）。

## 设计（四件套）

1. **学习性能的量化桥**：本地误差用幂律建模 δi = α(Dloc_i + Dgen_i)^−β − γ，三参数在公共 CINIC10 代理任务上一次性离线拟合（α=3.8196、β=0.1978、γ=0.2308，Fig.3）；再借凸 FL 分析把平均本地误差 δ 映射到全局迭代数上界 N = ζ·ln(1/Δ)/(1−δ)（Eq.3/4），于是"补多少数据"与"全局精度/能耗"之间有了可微的解析通道。
2. **FIMI 四步工作流**：(S1) 服务器集中优化各设备合成总量 {Dgen_i}，设备本地再做类别级分配；(S2) 服务器按类别标签驱动预训练 diffusion 模型（classifier-free guidance、300 步去噪、32×32×3）批量合成并分发；(S3) 设备用混合数据本地训练；(S4) FedAvg 式聚合，循环至 N 轮。合成/分发成本不计入目标函数（服务器算力与供电假设充裕），但 §5.1 给了实测开销兜底。
3. **三层求解结构**：Lemma 1/2 证明最优解处两个性能约束取等（否则可减数据/降频省能），把 P1 化为等式约束版 P2；按计算/通信拆成两个凸子问题——P3（数据量+频率）经变量代换化为对 δi 的凸问题，KKT 解呈注水形式（Theorem 1，Eq.25），对偶变量 ν* 二分搜索（Alg.1，复杂度 O(log(νmax−νmin))）；P4（带宽+功率）用 Lambert W 函数导出带宽下界（Eq.31），分层二分搜索（Alg.2，O(log²χ)）；顶层时间分割因子 ηi（计算/通信各占 Tmax 的比例）因目标无闭式而用**cross-entropy（CE）随机搜索**（Alg.3：正态分布采样 M 个解→取 top-K→平滑更新 μ/σ），约 30 轮收敛，总复杂度 O(JM·log²χ)。
4. **类别级增广 = 数据熵最大化**：每设备在总量 Dgen_i 给定下最大化混合数据集的 Shannon 熵（P8），闭式解为"注水到目标占比 πi"：dgen_i,c = [πi − dloc_i,c]⁺·Dgen_i（Theorem 3，Eq.47）——熵最大当且仅当分布均匀，即把偏科类别补到拉平为止。

## 评估要点（只写读到的数字）

- **环境**：20 设备、400 m 半径小区；B=20 MHz FDMA 上行，路损 128.1+37.6·log10(R/km)，N0=−174 dBm/MHz，Pmax~U(20,23) dBm，fmax~U(1,2) GHz，ε~U(4e-27,6e-27)，单样本负载 ω=5×10⁶ cycles；CIFAR10+GTSRB，VGG-9（上行 111.7 Mb），Dir(0.4)/Dir(0.6)，每设备本地 1250 样本，lr=0.02、batch=64、τ=1、Δmax=0.2、Tmax=60 s、N=200。
- **合成开销实测**：默认共合成 6659 张，8×RTX A5000 花 **7.17 分钟**；每设备平均约 333 张、下行约 **8.1 Mb**，远小于单次模型上传 111.7 Mb——"合成与分发开销可忽略"的论据。
- **Table 1 主结果（CIFAR10）**：Dir(0.4)@70% 精度下 FIMI 能耗 2361.78 J（0.5×，TFL 4858.64 J）、时延 1.13 h（0.4×）、上行流量 19.89 GB（0.4×）；最终精度 82.21% vs TFL 70.86%（**+11.35 pp**），Dir(0.6) 下 +4.46 pp（83.41 vs 78.95）；上行流量相对 TFL 省约 60%（Dir 0.4）/50%（Dir 0.6）。
- **Table 1（GTSRB）**：TFL/SEMI 在 200 轮内够不到 72% 精度（N/A，最佳仅 43.81%/57.33%）；@72% 时 FIMI 1146.16 J（0.2×，以 HDC 为 1.0×），最终精度 91.48%；@80% 时 1319.82 J、0.63 h、93.80%；相对 HDC 时延省 80%（0.63 vs 3.12 h）。
- **消融/机制**：CE 搜索约 30 轮收敛；均匀带宽分配比 FIMI 多耗 70% 能耗；Δmax 实用区间建议 [0.15,0.25]，更小 Δmax 换更高精度、更紧 Tmax 换更短时延但更耗能；设备 εi 与距离 Ri 越小分到的合成数据越多（与直觉一致）；diffusion 样例纹理比 GAN 基线更真实（Fig.5c 定性对比）。
- **机制解释**：定义虚拟 IID 设备，按层余弦度量梯度相似度（Eq.52，源自 dataset condensation [47]）——FIMI 的梯度与 IID 基准相似度最高（Fig.5g-h 箱线图），直接支撑"补平分布→梯度对齐→收敛加速"的因果链。
- **反例自证**：只用合成数据集中训练（CLSD）收敛精度仅 56.51%/62.59%（Fig.4 图内标注）——合成分布与真实分布有真实差距，生成数据只能当配菜。

## 批判性评估（Reviewer#2 视角）

- **正文与表格数字打架**：正文称 GTSRB Dir(0.6)@80% 时延相对 GAN 省 70%，但 Table 1 同口径 GAN=0.98 h、FIMI=0.63 h，实为 **36%**；相对 HDC 的 80%（3.12 h）才对得上。单点笔误还是口径漂移，投稿版应澄清——以表格为准时摘要级宣称需打折。
- **"一次拟合处处通用"未被证明**：幂律参数在 CINIC10 上拟合后声称可泛化到"many learning tasks"，但 CINIC10 本就是 CIFAR10 的 ImageNet 扩展，主实验两个数据集（CIFAR10/GTSRB）的类别空间恰被代理集覆盖；diffusion 模型同样只在 CINIC10 上预训练——私有任务的类别超出公共代理集时，合成端与拟合端**同时静默失效**，论文没有讨论这个边界。
- **熵最大化隐含"均匀=全局分布"假设**：P8 的最优是把本地拉向 uniform，而实验的 Dirichlet 划分其类别边际近似均匀——恰好避开了全局先验本身倾斜的反例区间；若全局 40% 是某类，均匀化反而制造新的分布偏移。收敛界（Eq.3）里的 ζ 同样未见标定方法。
- **服务器成本外部化 + 尺度乐观**：设备侧能耗叙事成立的前提是 server 算力免费——8 张 A5000 花 7.17 分钟只产 6659 张 32×32×10 类小图，分辨率/类别数/设备数任一维度放大，"negligible"结论和 SST 基线（server 每轮补训）的公平性都要重估；另 Table 1 能耗疑为模型计算值（Eq.5/9 + 仿真信道），论文未明示哪些数字实测（动机实验是 20 台 Jetson Nano 实测）哪些仿真〔V〕。

## 与知识库的关联

- **netdiffusion-sigmetrics24.md（生成补数的两域对照）**：同用 diffusion 做数据增广，但约束方向相反——NetDiffusion 向"真实协议约束"对齐（保真），FIMI 向"均匀分布"对齐（纠偏）；前者解决测量数据稀缺，后者解决训练数据偏斜，合起来是"生成式补数据"的正反两面。
- **联邦家族第六员**：[flash-fl-tmc24.md](flash-fl-tmc24.md)（客户端选择/系统异质性）、[promptfl-tmc24.md](promptfl-tmc24.md)（参数侧：只学 prompt）、[fedcache-tmc24.md](fedcache-tmc24.md)（知识缓存个性化）、[fedsn-tmc25.md](fedsn-tmc25.md)（LEO 拓扑）、[hsfl-tmc25.md](hsfl-tmc25.md)（split 级联）——FIMI 补上**数据侧**这块拼图，FL 六枢轴（客户端/参数/缓存/拓扑/分裂/数据）在库内齐了。
- **genai-wireless-tmc24.md（WiPe-GAI）**：同为 Niyato/Shen 圈 TMC'24 的生成式 AI×无线——WiPe-GAI 是"无线感知引导生成"（感知→生成），FIMI 是"生成补数引导训练"（生成→学习），方向互逆；两者共同引用 Du et al. 的 AIGC/diffusion-for-optimization 谱系（本文 [3][15][17]）。
- **TOPICS T7 文字引用（P2P 与新型协议）**：一次性 8.1 Mb 合成数据下发 vs 每轮 111.7 Mb 模型上行的悬殊对比，本质是"预分发/缓存换通信"——CDN 式前置分发思想在 FL 参数同步域的重演，与 embedding-sharding-nsdi24.md 的"按需定向同步替代全量广播"构成同一轴上的两个方向。
- **学习提示**：这是"无线 FL 资源优化"模板论文的生成式变体——收敛界引 INFOCOM'19 [38]、能耗模型引 TWC'20 [30]，创新点在把 Dgen 塞进决策变量；读懂它的最快路径是先读 [38] 的原始框架。

## snowball 待读清单

1. **Tran et al., "Federated Learning over Wireless Networks: Optimization Model Design and Analysis"（INFOCOM'19，[38]）**——N=ζ·ln(1/Δ)/(1−δ) 收敛界与"无线资源×FL"联合优化的理论母体，FIMI 整个优化层的模板来源。
2. **Azizi et al., "Synthetic Data from Diffusion Models Improves ImageNet Classification"（arXiv:2304.08466，[4]）**——"合成数据提升分类器"的实证源头，FIMI 立论的第一块砖；读它判断幂律拟合的稳健性边界。
3. **Zhao et al., "Dataset Condensation with Gradient Matching"（ICLR'20，[47]）**——Eq.52 梯度相似度的出处；数据侧 FL 优化的另一支（condensation/蒸馏数据），与"生成补数"是替代路线，值得对照。
4. **Ho & Salimans, "Classifier-Free Diffusion Guidance"（NeurIPS Workshop'21，[46]）**——服务器能按类别定量合成的技术地基，理解 300 步去噪与类别条件化的成本构成。
5. **Du et al., "Beyond Deep RL: A Tutorial on Generative Diffusion Models in Network Optimization"（arXiv:2308.05384，[17]）**——Niyato 圈 diffusion×网络总纲，衔接 genai-wireless 笔记的 E-GW 系列，判断这条路线后续是否兑现。

## 实验扩展设计（挂 labs，E 级草案；labs/ 无 FL×生成专题条目，回落 labs/py 通用槽，承 aoii-ton24 惯例）

**E-FM1「幂律三参数的跨域泛化检验」（labs/py，单卡 tiny smoke，符合运行边界）**
- **假设 H1**：δ(D)=αD^−β−γ 的 (α,β,γ) 跨数据集迁移时预测误差随域距离失控——FIMI"一次拟合通用"的主张只在 CINIC10 同域成立。
- **方法**：在 CIFAR10/CIFAR100/GTSRB（及 STL10 子集）上各跑 VGG9 多个数据量档位的训练曲线（数据量 1k–50k），各自拟合幂律，再与论文参数 (3.8196, 0.1978, 0.2308) 的预测对比相对误差。
- **判据**：同域（CIFAR10↔CINIC10 系）预测误差 <10% 而跨域（GTSRB→CIFAR100 方向）>30%，H1 成立。
- **证伪点**：若三参数跨数据集稳定（误差均 <15%），proxy-task fitting 是稳健工程，本条批判撤回。

**E-FM2「熵最大化 vs 全局先验感知分配」（labs/py，重采样即可，CPU 可行）**
- **假设 H2**：全局类别先验非均匀时，FIMI 把本地拉向 uniform 的策略在 FedAvg 下放大多数类梯度主导——"IID=均匀"隐含假设有明确的失效边界。
- **方法**：对 CIFAR10 施加可控倾斜的全局先验（max 类占比 20%→60% 梯度）+ Dirichlet 本地划分，对比三种合成分配：FIMI 熵最大化 / 按全局先验比例 / 不增广（TFL），测收敛轮数与最终精度。
- **判据**：先验倾斜超过某阈值（如 max 类 >40%）后 FIMI 相对 prior-aware 分配精度损失 >2 pp 或收敛轮数反超，H2 成立。
- **证伪点**：若全区间内均匀化不劣于 prior-aware，说明梯度平均对先验不敏感，隐含假设无害、批判不成立。

**E-FM3「静态 Dgen vs 周期性重优化」（labs/py，纯数值仿真，零外部依赖）**
- **假设 H3**：训练前一次性定死 Dgen 相对每 K 轮重跑 P1 的自适应方案，能耗差 <15%——静态决策在 FL 动态过程中够用。
- **方法**：按本笔记 §评估 环境段全部参数复刻 20 设备仿真（能耗走 Eq.5/9），用真实收敛轨迹驱动两版策略对比；顺带核验 Table 1 的 CIFAR10 Dir(0.4)@70% 能耗量级（2361.78 J）能否复现。
- **判据**：自适应版省能 >15% 或精度 +2 pp 以上，则静态性是实打实的洞，H3 被证伪；否则 H3 成立。
- **证伪点（对复现本身）**：若按论文参数复刻不出 0.5× vs TFL 的能耗比，说明仿真口径有未披露细节——这本身就是有价值的负结果。

---

*依据：本地 PDF（arXiv:2310.13981v2，pypdf 抽取 72,750 字符）摘要至参考文献全文精读；venue/DOI/引用数取自 `data/venues/metadata/tmc-2024.jsonl` 侧车（Crossref）。锚点：netdiffusion/flash-fl/promptfl/fedcache/fedsn/hsfl/genai-wireless + TOPICS.md T7。未读：TMC 正式版与 arXiv v2 的差异〔V〕；主实验实测/仿真成分论文未明示〔V〕。*
