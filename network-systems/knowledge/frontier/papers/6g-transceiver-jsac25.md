# 6G 收发机技术（JSAC'25 综述）——Next Generation Advanced Transceiver Technologies for 6G and Beyond

## 元信息

- **论文**：Next Generation Advanced Transceiver Technologies for 6G and Beyond（自述 "tutorial"，非系统论文）
- **作者**：Changsheng You（南方科技大学）、Yunlong Cai（浙江大学，通信作者）、Yuanwei Liu（QMUL）、Marco Di Renzo（Paris-Saclay）、Tolga M. Duman（Bilkent）、Aylin Yener（OSU）、A. Lee Swindlehurst（UC Irvine）——后五位 byline 标 Fellow；近场/RIS/语义三线各由一位牵头（近场 You/Liu 系、RIS Di Renzo 系、语义 Yener/Cai 系）
- **venue**：IEEE JSAC 2025（DOI 10.1109/jsac.2025.3536557；本库语料 jsac/2025，本库选取排名 9；Crossref 引用 140 / S2 引用 193，本库快照口径）
- **本地 PDF**：`data/venues/pdf/jsac/2025/0009-next-generation-advanced-transceiver-technologies-for-6g-and.pdf`——**实为 arXiv:2403.16458v3 预印本**（首页 arXiv 戳 2024-07-23，cs.IT），44 页、389 条参考；与 JSAC 终稿差异未核〔V〕
- **读法**：综述型索引（非单点深读）——摘要/引言/全节标题通读 + 四节精读（§II 近场、§III.A RIS、§III.B 柔性天线、§IV 语义通信）；§III.C HMIMO、§V 其他技术、SC 安全小节做结构扫描
- **定位**：6G 物理层收发机的"三维坐标"总图——按**新场（near-field 信道模型）/新形（天线硬件形态）/新度量（语义目标函数）**切分 NGAT 谱系；是本库第三篇物理层精读、第一篇综述型物理层笔记（波形侧 afdm-im、天线侧 6d-movable 之后的地图侧）

## 一句话与向外行解释

**一句话**：一篇 44 页教程把 6G 收发机的增量归纳为三个"换"——换信道模型（远场平面波→近场球面波，波束能聚焦到"位置"而非只对准"角度"）、换天线硬件（焊死的金属→可编程超表面/可搬家的天线/连续孔径全息面）、换优化目标（传对比特→传对意思），再附 NOMA/感知/电路理论三个补丁包。

**向外行**：5G 基站的天线阵假设用户都站得足够远，电波到达时近似"平直波前"——像一排平行的手电筒光。6G 把天线阵做到几百上千根、频段推到毫米波/太赫兹，"足够远"的距离门槛（Fraunhofer 距离，按口径平方膨胀）被推到几十米开外，用户多半落进门内：波前变成球面，能量可以被聚焦到**某个具体位置**（同方向、不同距离的两个用户能被分别照亮——这是 5G 做不到的新多址维度）。硬件侧，天线从"出厂即定型"变成三类可塑形态：贴在墙上像镜子一样调反射相位的超表面（RIS）、装上滑轨能在小区域内"搬家"找好信号的天线（FA）、以及把天线密到近似连续的一整张"全息胶片"（HMIMO）。目标侧，语义通信主张只传"任务需要的意思"而不是全部比特——一张检索任务的图从 50 万符号压到 128 个。综述最后自己承认：语义信息理论还在婴儿期，协议栈怎么改没人知道。

## 谱系地图（5G→6G 收发机技术分层：本综述怎么切）

**起点：IMT-2030 KPI 与场景**（§I）：峰值 1 Tbps、时延 0.1–1 ms、cm 级定位、10^8 设备/km²、1000 km/h 移动性、AI 服务准确率 90%+；5G 三场景（eMBB/mMTC/URLLC）进化为沉浸式/海量通信/HRLLC，另加泛在连接、ISAC、AI 与通信融合三个新场景。作者判断：massive MIMO + mmWave 的 5G 存量技术吃不下这些 KPI，需要"革命性收发机"。

**三维切分**（本综述的组织原则，也是它与既有 6G 总览的差异化主张，Table II 对照 [3][5][6][25][26]）：

| 轴 | 5G 基线 | 6G 增量 | 综述章节 |
|---|---|---|---|
| **new-field（场）** | 远场平面波前 + 空间平稳 | 近场球面波前（USW/NUSW）+ 空间非平稳（VR 可见区）| §II |
| **new-form（形）** | 固定位置、半波长间距、离散阵元 | RIS（近无源/有源/STAR）、柔性天线 FA（fluid/movable）、HMIMO（离散→连续孔径）| §III |
| **new-metric（度量）** | 比特可靠传输（Shannon 框架）| 语义/任务导向（source recovery / task execution / multitask）| §IV |
| 补丁包 | — | NOMA、定位与感知（L&S/ISAC）、电路理论端到端建模 | §V |

**切分方式评价**：三轴实际回答的是"**用什么信道模型 × 用什么天线硬件 × 优化什么目标函数**"。引言宣称 NGAT "comprises ... modulation and channel coding, waveforms, channel estimation, detection, interference management"，但正文**没有波形/调制编码轴**——全文 "waveform" 仅 7 次命中且多在 ISAC 与 SC 兼容性语境，AFDM/OTFS 零命中（grep 实测）。"新形"指天线之形而非波形。这是它作为"transceiver 总览"的最大结构性缺口，也是本库波形笔记（afdm-im）在其分类法外的根本原因。另一缺口：三轴全是链路级/物理层视角，RAN 架构、协议栈、控制面成本无一席之地（唯一触及是 §IV.E.5 承认 SC 需要跨层重构 5GNR 协议）。

## 核心技术节精读

### 1. §II 新场：近场收发机（全综述最大一节，机制密度最高）

- **机制**：XL-MIMO（天线几十→数百上千）+ 高频段迁移 ⇒ Fraunhofer 距离 r=2D²/λ 二次膨胀（例：0.5 m 口径 @30 GHz ≈ 50 m），用户落入辐射近场。三区划分（reactive/radiative/far-field）+ 三套边界判据：方向相关 Rayleigh 距离 2D²sin²θ/λ、均匀功率距离 ≈1.2D、有效 Rayleigh 距离 0.367·2D²cos²θ/λ（按阵列增益一致性定义）。信道建模两族：确定性（USW 均匀球面波/NUSW 非均匀球面波阵列响应矢量 + 多径叠加）与随机（协方差矩阵 + PLS 功率位置谱）；空间非平稳由 VR 掩码向量 p(Ψ)∈{0,1}^N 刻画（每根天线对每条径可见与否）。核心红利是 **beamfocusing（波束聚焦）**：能量聚到位置而非角度 → LDMA 位置分区多址（同角异距用户近零干扰）、WPT 能量泄漏减少、近场定位免大带宽/多锚点、物理层安全。设计挑战三线：① 波束成形——模拟聚焦 + 数字侧 RK/SwoR-RK 迭代免矩阵求逆 + 混合架构中 TTD（true time delay，真时延）器件对抗宽带 **beam-split**（波束分裂，不同频率聚焦到不同角度×距离；并行/串行/混合三种 TTD 拓扑）；② 波束训练——码本从 DFT 角域换极域/斜坡域，开销从穷举 O(US) 降到两相 O(U+S) 再到分层 O(logU+logS)（Table IV）；③ 信道估计——角域稀疏失效、**极域稀疏**成立（P-SOMP），混合场估计与 VR 感知 JACE 跟进。
- **证据**：全节为解析结果与文献转述的汇编：渐近正交性、SNR scaling（NUSW 下 MRT 波束成形的 SNR 由用户对阵列两端张角决定）、3-dB 聚焦深度、beam-depth 椭圆聚焦区等均为所引论文的定理级结论；Table IV/V 给出训练开销阶与挑战-方案对照表。无自做仿真（tutorial 性质）。
- **局限**：红利前提是用户真落在近场内且 LoS 主导，场景门槛（XL 阵 + 高频 + 近距）很少被量化讨论；训练开销虽降阶，但 U×S 绝对量在高频 XL 阵下仍可观，**训练税与数据面净增益从无系统级权衡**；多小区干扰、混合场波束分裂被推给未来方向（§II.D 两方向：hybrid-field communications 与 DL 端到端——后者点名"多 BS 协同波束成形需要 AI for robust networking control"，恰是把问题甩给了 RAN 控制面却不再展开）。

### 2. §III.A 新形之一：RIS（近无源/有源/STAR 三形态）

- **机制**：近无源 RIS = 数字可控超表面（PIN 二极管/varactor/机械/液晶调相，无 RF 链），级联信道 h^H = g^H·diag(ν)·Q + d^H；有源 RIS 用 op-amp 级联或隧道二极管负微分电阻（negative differential resistance，负阻负载反射式放大）实现反射同时放大，代价是引入不可忽略的放大噪声 z_m；STAR-RIS 透射+反射双工，ES/MS/TS 三种协议模式。性能辩论集中在 SNR scaling：近无源 O(M²)（M→∞ 时违反能量守恒，须近场建模修正为功率饱和）；有源固定总放大功率下 O(M)（放大噪声线性涨）但中等 M 或大放大功率时速率反超 [160]；双有源每元恒功率时恢复 O(M²)。
- **证据**：scaling 结论是所引文献的解析定理；原型存在性证据充分——3.5 GHz 64 元有源原型 [167]、sub-6G 到 THz 多频段实测汇总 [115]，这在本综述里是硬件落地证据最厚的一节。
- **局限**：作者自认 CSI 获取"requires significant modifications to existing CSI estimation/training protocols"且依赖 BS-RIS 协同——即 RIS 的收益以改控制面协议为前提，但改法无人给出；互运营商干扰（RIS 元件宽带反射殃及邻道、引发导频污染）只有单篇理论分析；幅度-相位耦合、离散相位等硬件约束是"事后补丁"式处理；RIS 由谁部署运维、控制面归属谁的商业模式问题完全缺席。

### 3. §III.B 新形之二：柔性天线 FA（本库 6DMA 笔记的直接对接点）

- **机制**：两条硬件路线——fluid antenna（流体天线：可塑辐射流体 + 泵 + 容器 + VNA 四件套，改流体量调谐振频率或挪流体位置换方向图）与 movable antenna（滑轨/旋转轴 + 步进电机 + 柔性电缆，在数个到数十个波长的小区域内换 port）。系统模型极简：y = S·h·x + z，开关矩阵 S 从 N 个候选位置选 M 个（每天线一行 one-hot、每列至多一个 1）。增益两路：分集（端口选择避开深衰落，outage 概率显著降 [200]，甚至优于 FPA+MRC）与复用（挪天线改变信道矩阵奇异值分布——低 SNR 聚焦最大奇异值、高 SNR 按水注平衡奇异值谱 [209]）。设计挑战：信道估计（全端口扫描不可行 → 空间相关序贯 MMSE、场响应模型（只需路径数而非区域大小的开销）、OMP、逐次贝叶斯（实测 50% 训练开销缩减 [214]））；位置优化/端口选择（SCA/梯度/贪心并行/无 CSI 时 DL+RL）。
- **证据**：5G mmWave 频段 FA 多址原型实测（outage 降低 + 复用增益验证）[206]；electrowetting 无泵流体辐射元速度 10 mm/s [221]——硬件侧有实测锚点，非纯仿真叙事。
- **局限**：作者点名的空白清单：天线运动/端口切换时间开销被绝大多数工作忽略、大 port 数的 CSI 反馈信令未计、定位不精确等硬件损伤未建模、FA×RIS 联动刚起步。且本节模型是"小区域内单天线/单元级移动追**瞬时**信道"——整面板 3D 平移+旋转、按**统计** CSI 慢时间尺度调整的 6DMA 路线（本库 6d-movable-antenna-jsac25.md）不在本节视野（全文 "6D"/"six degrees" 零命中），恰构成综述 FA 节的前向延伸。

### 4. §IV 新度量：语义感知收发机（对网络系统最 relevant 的一节）

- **机制**：架构 = 语义编码器 + 信道编码器（可 JSCC 联合训练）+ 公共/私有知识库；三类范式——source recovery（DeepJSCC/NTSCC：自编码器直映射 + 熵模型变率）、task execution（只传任务相关语义，信息瓶颈 IB 原则定率）、multitask/multimodal（单模型按任务激活发射机）。兼容性七线把 SC 拉回现实协议：速率适配、多天线（DeepSC-MIMO/ViT-MIMO 把 CSI 喂进注意力）、RIS 辅助、OFDM（PAPR 写进损失函数）、数字调制（软量化/Gumbel-softmax/VQ-VAE/NECST 解决离散化不可导）、HARQ（SCHARQ 按 ACK 增量调码长）、资源分配（提出 **S-Rate/S-SE 语义谱效**新度量 + SemRelay 语义中继帮算力弱的终端解码语义）。安全两特性：语义信息安全（知识库泄漏、窃听者可从语义信号直接恢复样本）与模型安全（语义噪声对抗攻击、投毒、后门）。
- **证据**：本综述少有的量化表格——Table VII（vs BPG+LDPC 基线）：NTSCC 在 CIFAR10/Kodak/CLIC2021 全线带宽省 17.96%–28.91% 且质量 +0.81~+2.64 dB；**DeepJSCC 在 Kodak/CLIC 反而费带宽 +36.94%/+45.91%**（只有 CIFAR10 省带宽）——"SC 必胜分离编码"并不成立，胜负取决于变率熵建模。Table IX：图像检索任务 128 符号 vs 传统 499,920（约 1/3900）。USRP 硬件实现已有 [352][353]。
- **局限**：主体实验叙事仍是 AWGN/SISO 温室（兼容性小节自己承认）；语义信息理论缺位是作者自认的 infancy（§IV.E.4）；KPI（语义准确率/范围/适应性）全是提议而非定义；"大模型赋能"（SAM/DALL-E/ChatGPT）在 v3 快照里停留在口号级；协议落地被表述为"需要建立应用层与底层的 新连接"这一方向性句子，无方案。

## 与本库物理层笔记的对接

| 本库锚点 | 在综述坐标系的落点 | 判定 |
|---|---|---|
| afdm-im-jsac25.md | **AFDM/OTFS 全文零命中**；引言宣称 waveforms 在 NGAT 范围内，正文无波形节 | **空白（分类法外）**：综述三轴是"信道模型×天线硬件×优化目标"，AFDM 的时-频-多普勒域波形轴与其正交且被遗漏；对综述而言 AFDM 是其自认范围内的未交付项，对本库而言 AFDM 恰补其缺的第四轴 |
| 6d-movable-antenna-jsac25.md | §III.B FA 节主干引用 [21]（Zhu/Ma/Zhang MA）、[200]（Wong FA）；"6D"零命中 | **半覆盖**：综述 FA = 小区域单元级移动追瞬时信道；6DMA = 整面板 3D 平移+旋转、统计 CSI 慢时间尺度——恰好是综述点名"运动时间开销未计"空白的另一种解法（移动慢而稀），是综述 FA 节的显式前向延伸 |
| semantic-comm-theory-tmc24.md | §IV SC 全节；Gündüz 团队工程线被引（[322][325][331]），TMC'24 理论文本身不在 389 条参考内（v3 快照 2024-07，时间窗可解释〔V〕） | **互补**：综述 §IV.E.4 自认语义信息理论 infancy，本库 TMC'24 的 language design/exploitation 二分与语义 distortion-cost region 正是该空白的一个已有答案——综述工程谱系 + 本库理论刻画可拼成 SC 完整单元 |
| scalo-ran-infocom24.md | 无对应坐标系（全综述无 RAN/O-RAN/控制器/编排条目） | **空白**：近场波束训练开销降阶（O(US)→O(logU+logS)）、多 BS 协同波束成形（§II.D 点名需 "AI for robust networking control"）天然是 RIC 控制回环负载问题——综述开出的药方正是 ScalO-RAN 一系在做的事，两边互不相认 |
| ran-slicing-assurance-nsdi24.md（Zipper） | 无对应 | **空白**：切片/应用级保障假设信道 H 给定、容量底座固定；LDMA（距离维多址）与 FA/6DMA 把空间自由度变成随天线构型变化的资产——admission control 的"资源可用性预测"将来需要天线构型/近场状态作为新输入 |
| books/01-tanenbaum（第 2 章物理层） | 傅里叶/奈奎斯特/香农/调制复用的 6G 延伸 | 文字关联：综述是把 Tanenbaum "给定信道" 前提拆掉的当代文献——近场改波前、FA/HMIMO 改信道矩阵本身、SC 改度量；按 afdm/6d 惯例回落 books/01 关联，**TOPICS.md 无物理层 T 域，不虚构挂点** |

**结论**：本库物理层三点已覆盖综述的"形之单元移动"（6DMA）、"度量之理论"（TMC24）与综述缺失的"波形轴"（AFDM）；按综述地图尚缺——**近场 XL-MIMO**（本地语料 0419 近场信道估计 PDF 已在库未读）、**RIS 工程线**（本地 0703 透射 RIS PDF 未读）、**HMIMO**、**SC 工程侧**（DeepJSCC/NTSCCC 原文）。

## 批判性评估（Reviewer#2 视角）

1. **自引圈与学派集中**：389 条参考中七位作者姓名合计出现约 127 处（C. You 43、Y. Liu 36、Yener 16、Di Renzo 15、Cai 10、Swindlehurst 6、Duman 1，合计 127；粗口径含个别同名误差）≈ 三分之一；近场节高度集中于 Dai（清华）系极域系列与 Liu（QMUL）系——谱系地图权威，但"谱系外的同题工作"覆盖度存疑。
2. **"transceiver"名实不符**：引言把 modulation/channel coding/waveforms 列入 NGAT 范围，正文三轴却无一节交付（AFDM/OTFS 零命中、waveform 仅 7 次）——按标题期待收发机全谱的读者会拿到一张"信道模型+天线+语义"的地图；全双工、信道编码、检测器结构同样缺席。
3. **证据等级分层明显**：Table VII/IX 是全文仅有的横向量化对照，其余为 "significantly enhance" 式定性转述；且 Table VII 里 DeepJSCC 在 Kodak/CLIC 上费带宽的负数据被表格如实呈现但正文绝口不提——叙事选择性偏乐观。
4. **网络/控制面视角系统性缺席**：RIS 要改导频协议、近场训练要吞控制面预算、FA 移动要时间开销——三处"控制税"都被推给未来方向；无一处讨论 RAN 架构、调度或协议栈成本（SC 跨层除外且仅一段）；KPI 表本身还有 "100-100 times" 口误（应为 10-100）。

## snowball 待读清单（7 条）

1. **[46] Cui & Dai, "Channel estimation for extremely large-scale MIMO: Far-field or near-field?", TCOM 2022**——极域稀疏与 P-SOMP 源头，近场信道估计子线的枢纽文献；读懂综述 §II.C.3 的前提。
2. **[65] Wu & Dai, "Location division multiple access for near-field communications", arXiv:2301.09082**——LDMA 原始文献：beamfocusing → 距离维多址的核心概念，与 §V.A 近场 NOMA（far-to-near SIC）同源。
3. **[39] Cui, Dai, Schober, Hanzo, "Near-field wideband beamforming for extremely large antenna arrays"**——beam-split 效应与有效 Rayleigh 距离的出处；宽频近场是综述与 AFDM 波形视角唯一的交汇域（时延-多普勒×近场双弥散），值得双向精读。
4. **[21] Zhu, Ma, Zhang, "Movable antennas for wireless communication: Opportunities and challenges", arXiv:2306.02331**——综述 FA 节主干（与 6d-movable 笔记 snowball 第 3 条重合确认）；MA 谱系总览，可一次补齐 FA/MA 术语体系。
5. **[289] NTSCC（nonlinear transform source-channel coding）**——Table VII 唯一三数据集双赢的 SC 方案，熵模型变率编码的代表；SC 工程侧精读下一站（可与本库 semantic-comm-theory 笔记的理论侧对读）。
6. **[115] Wu, Zheng, You 等, "Intelligent surfaces empowered wireless network: Recent advances and the road to 6G"（arXiv:2312.16918）**——综述推荐的 RIS 原型/实测汇总入口，补 RIS 工程线。
7. **本地 `data/venues/pdf/jsac/2025/0419-*.pdf`（近场 XL-MIMO 信道估计，6d 笔记已核文件名存在）**——同语料零成本续读，直接补本库近场空白，并检验综述极域稀疏主张在一篇具体算法文里的落地形态。

## 实验扩展设计（labs/ 无物理层条目，承 afdm/6d 惯例回落 books/01 关联）

- **E1｜近场训练税的净频谱效率账本（综述未算的账）**
  - 假设 H1：综述 Table IV 只比训练开销的**阶**（O(US)/O(U+S)/O(logU+logS)），从未把训练符号从数据预算中扣除算净吞吐——存在交叉点：低移动/低 SNR 下穷举法的聚焦增益可能反超其训练开销，分层法未必全胜。
  - 方法：纯 stdlib Python 手写近场阵列响应矢量 b(r,θ)（复数指数 + 距离几何）、极域码本采样与三层搜索策略的符号计数；扫 (U,S,N,SNR,相干时间) 网格，输出净频谱效率曲面。
  - 判据/证伪：若分层法在全部参数区净赢 ⇒ 支持 Table IV 的隐含主张；若存在穷举净赢区 ⇒ 综述"开销阶越小越好"的叙事漏了摊销效应（负结果登记）。规模：CPU 数值实验，仪器级。
- **E2｜语义流与比特流共存的准入挤占模拟（S-Rate 提议的最小检验）**
  - 假设 H2：综述 S-Rate/S-SE 只定义度量不做权衡——把 Table VII/IX 的带宽缩减折算成共享信道上语义流的资源占用后，语义流对同信道比特流 SLA 的挤占是次线性的（语义压缩的带宽红利大部分返还系统）还是超线性（语义流调度贪婪）。
  - 方法：stdlib 离散事件模拟：一条共享信道 + 比特流（固定 SLA）+ 语义流（按 1/3900~1/4 压缩比抽取需求），准入策略从随机到最差适配（worst-fit）四种；观测比特流违约率随语义流到达率的变化，并与 Zipper 笔记的 admission control 视角对齐。
  - 判据/证伪：违约率对语义流到达率的弹性 <1 ⇒ SC 的系统级红利主张获得本库自己的支持证据；≥1 ⇒ 单链路带宽节省在系统级被调度复杂性吃掉。规模：CPU 随机模拟，仪器级，不构成系统级结论。

---

*依据：arXiv:2403.16458v3 全文 44 页（pypdf 抽取 271,321 字符；摘要/引言/§II 全节/§III.A/§III.B/§IV 四小节/§V/§VI 精读，§III.C HMIMO 与 §IV.C 安全小节结构扫描）；venue 元数据 data/venues/metadata/jsac-2025.jsonl 与 .s2.jsonl（DOI/引用数/arXiv ID）；锚点笔记 afdm-im-jsac25、6d-movable-antenna-jsac25、scalo-ran-infocom24、ran-slicing-assurance-nsdi24、semantic-comm-theory-tmc24 及 books/01。AFDM/OTFS/waveform/6D 命中数为 grep 实测；自引计数为参考文献区作者名正则统计（粗口径）。未读部分：JSAC 终稿与 v3 差异〔V〕、HMIMO Green's 函数推导细节、389 条参考原文。*
