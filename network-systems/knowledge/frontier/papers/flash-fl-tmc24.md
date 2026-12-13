# Flash: Heterogeneity-aware Federated Learning at Scale（IEEE TMC'24）— 精读笔记

## 元信息

- **论文**：Flash: Heterogeneity-Aware Federated Learning at Scale
- **作者**：Chengxu Yang（北大 CS，一作）、Mengwei Xu（北邮）、Qipeng Wang、Zhenpeng Chen（UCL）、Kang Huang（Linggui Tech）、Yun Ma（北大 AI 研究院）、Kaigui Bian、Gang Huang、Yunxin Liu（清华 AIR）、Xin Jin、Xuanzhe Liu（北大）——北大 EECS 系统团队主导
- **venue**：IEEE TMC 2024（本库语料 tmc/2024）；本地 PDF 为 accepted-manuscript 版式（页眉 VOL. XX, NO. X, AUGUST 2022），终版卷期页码未读〔V〕。会议母本为 WWW 2021（pp.935–946，本文 [26]）；期刊版自述三块增量：数据集/平台扩展、client-selection 系统研究（§5.3）、FL configurations（§6）
- **本地 PDF**：`data/venues/pdf/tmc/2024/0694-flash-heterogeneity-aware-federated-learning-at-scale.pdf`（18 页）
- **开源**：github.com/PKU-Chengxu/FLASH（平台、脚本、数据；真实语料 M-Type 因隐私不入库）
- **读法**：pypdf 全文抽取（约 105.6k 字符），Abstract/§1–§10 通读；Table 3–6 数字直读，图 5–15 以正文叙述口径为准；资助为国家重点研发计划 2020YFB2104100 + NSFC 两项

## 一句话与向外行解释

- **一句话**：用一款商用输入法 App（IMA）一周内 **136k 台真实手机**的状态轨迹与硬件档案，造出首个"异构感知"（heterogeneity-aware）FL 评测平台 FLASH，对 FedAvg、三类 SOTA 优化（聚合/梯度压缩/客户端选择）与关键系统配置做 heterogeneity-aware vs -unaware 的成对对照测量——量化"忽略异构"的代价（精度最高掉 9.2%、训练时间最慢 2.32×、Oort 的提分收益缩水 73.9%），并把影响归因到两大机制：**设备失败**（最优 deadline 下均值 11.6%/轮）与**参与偏差**（top 30% 活跃设备贡献 81% 计算、>30% 设备收敛时从未参与）。
- **外行版**：联邦学习的论文几乎都在"理想国"里做实验——所有手机永远在线、性能一模一样、不限交作业时间。本研究借一部输入法 App 拿到 13.6 万台真手机一周的"作息表"（何时充电、何时锁屏、连 WiFi 还是 4G）和性能档案，把实验搬回现实：结果是被忽略的现实让模型最多少考 9.2 分、训练最慢拖 2.3 倍，一批获奖算法的"提速提分"大打折扣——因为它们想选的"好学生"经常不在教室，而坐在教室的永远是那三成活跃分子。

## 问题（论文要回答的四个研究问题）

1. **FL 研究的"理想国"假设从未被定价**：多数 FL 算法靠模拟评估，隐含假设设备始终可用、硬件同构、deadline 无限宽松、reporting fraction=1.0；大厂（Google/Apple）有真实系统但数据不公开——异构的真实代价既没被测量、也没有可用的数据集与平台（RQ1/RQ3 的动因）。
2. **异构是双源的，而现有工作只看一半**：hardware heterogeneity（CPU/RAM/电池规格差异→训练速度分层）+ state heterogeneity（CPU 忙闲、网络稳定与否、锁屏/充电等动态状态→可用性波动）；连自称处理异构的 FedProx 也只建模前者、且设备能力还是随机设定的（RQ2/RQ4 的动因）。
3. **影响可能是系统性的**：异构不只打击基础算法精度，还可能同时瓦解三类 SOTA 优化的前提——聚合算法假设更新能到齐、压缩算法假设通信是瓶颈、选择算法假设想选的客户端在线——需要一张覆盖"算法×配置"的影响全景图。
4. **归因缺口**：知道"有影响"不够，还要拆开是哪类异构、经何种机制（设备失败 vs 参与不均）起作用，才能开出对策（proactive alerting、选择纠偏）。

## 设计（四件套：数据集、能力建模、平台、对照法）

1. **IMA 真值数据集**（§3.2.1）：136k 台设备、2020-01-31 起一周、**1.8 亿条状态条目、111GB**；每条含屏亮灭/锁屏、网络制式（2G–5G/WiFi）、充电状态与电量、时间戳。按 Google 生产系统的用户体验准则（**空闲 + 充电 + WiFi**）从轨迹推出每台设备的"可训练区间"，设备可在区间内中途 dropout——这是 state heterogeneity 的完整刻度。
2. **硬件/通信能力建模**（§3.2.1 下半）：1000+ 机型不可能逐一实测——选 20 台覆盖低–高端的代表机用 MNN 做真机 on-device training 得 ground truth，训练**回归模型**，输入 AI-Benchmark（当时 296 台机器的 CPU/内存/INT8/FP16 分数）预测任意机型训练速度；未入榜机型随机映射一台已测机型，另提供 kernel 级预测路线（nn-Meter，[51]）。通信侧：30 名志愿者每 2 小时测上下行带宽，**拟合正态分布**后随机分配给设备。
3. **FLASH 平台**（§3.3，在标准 FL 协议上插入"上报资格审查"）：每轮 Selection（设备 check-in，服务器随机选默认 **100** 台）→ Configuration（下发模型与配置）→ Reporting（设备先查 **reporting qualification**——训练期间状态是否仍满足准则、训练+传输是否赶得上 deadline；服务器据此校验并聚合）。这一步正是 heterogeneity-aware 平台与现有平台（Leaf 等）的分水岭；平台支持五项真实部署配置：reporting deadline、reporting fraction、goal client count、selection time window、maximum sample count（语义对标 Google 生产系统报告 [1][9]）。对照组（unaware）给每台设备配"理想轨迹"（永远可用）+ 统一中端机容量（Redmi Note 8）。
4. **成对对照实验法**（§3.1/§3.4）：同一数据划分、同算法同超参，只翻"异构开关"；四个任务——Femnist/Celeba（图像分类，CNN）+ Reddit/M-Type（下一词预测，LSTM），全部 LEAF 实现、non-IID、80/20 划分，M-Type 为 IMA 真实输入语料；本地 epoch E∈{1,5,20}；**>7,000 GPU 小时**（10 worker × 2×Tesla P100，RHEL 7.3）。

## 评估要点（只写读到的数字）

- **RQ1 FedAvg**（§4）：异构使精度平均掉 **2.3%（Femnist）/0.5%（Celeba）/4%（Reddit）/9.2%（M-Type）**；训练时间增加 1.15×（Reddit E=1）至 **2.32×**（Celeba E=20），平均 1.74×；训练轮数增加 1.02×–**2.64×**（平均 1.42×）；E=20 时 Femnist/Celeba 训练时间各多约 12 小时。
- **RQ2.1 聚合**（§5.1，Table 3）：q-FedAvg 的精度方差削减从 26.3%→21.7%（Femnist）、10.5%→**3.7%**（M-Type）——公平性收益大幅缩水（Abstract 的"17.5%"即 Femnist 的相对差）；FedProx 在异构下精度掉 7.5%（M-Type）/1.2%（Femnist），且模型达标时**仅 51.3% 设备真正参与过训练**（48.7% 从未贡献）。
- **RQ2.2 压缩**（§5.2，Table 4）：压缩比 0.1%–39.4%，但异构引入的精度损失与基础算法同量级（平均 3.1% vs 3.2%）；**收敛时间几乎不省反慢**——M-Type heter-aware 下所有压缩算法拉长 1.3×–2.5×，SignSGD 在 Femnist 下 7.62h→20.5h（相对基线 1.4×→3.4×）；归因：~50M 模型通信 <30s vs 训练 1–5min（5 epoch，WiFi），瓶颈在训练不在带宽，且压缩+异构拖慢精度爬升需要更多轮。
- **RQ2.3 选择**（§5.3，Table 5）：Oort 在 M-Type 的提分从 +6.9% 缩到 **+1.8%（缩水 73.9%）**、省时从 40.5% 缩到 19.6%；FedCS 在 heter-aware 下**全面差于随机基线**（Femnist −1.2% 精度/+5.4% 时间；M-Type −2.7%/+13.8%）；理论归因：SGD 收敛速度中 Tr(V[Gₜ]) 一项靠"选高价值客户端"压梯度方差，而高价值客户端并非时刻在线，方差压不下去且高端设备进而垄断模型。
- **RQ3 配置漂移**（§6）：deadline——unaware 下宽松即可（Femnist ≥250s 即稳定），aware 下存在甜点（**Femnist 310s / M-Type 85s**；deadline 从 210s→290s，Femnist 精度 0.74→0.84），且可用"**监测每轮失败率≈10% 处取最优**"的启发式快速定位，比端到端扫 deadline 省 2–3 个数量级实验量；reporting fraction——unaware 最优 1.0，aware 最优 **0.8–0.9**（设 1.0 则多数轮 commit 失败；fraction 从 0.9 降到 0.1，M-Type 精度损失从 11.7% 恶化到 26.4%）。
- **RQ4 归因**（§7）：**state 异构对精度打击远大于 hardware**（M-Type 9.5% vs 0.4%；Femnist 1.1% vs 0.1%），训练时间两者相当（M-Type 1.72× vs 1.26×；Femnist 反转 2.34× vs 2.62×）；**设备失败**——最优 deadline 下均值 11.6%，成因：训练过久 55% / 传输过久 25% / 用户打断 20%（打断再分：用户交互 46.06%、断充 36.96%、网络切换 17.78%），hardware 异构是失败主因（M-Type 14% vs state 仅 2.5%）；**参与偏差**——计算负载方差升 2.4×（Reddit）至 10.7×（Femnist），中位负载降 28%–75%，top 30% 设备贡献从 54%（unaware）升至 **81%**（§7.3 正文口径；Abstract 作 86%），**>30% 设备在模型收敛时从未参与**（unaware 组 12h 覆盖全群，aware 组 48h 仍未覆盖），主要由 state 异构驱动。

## 批判性评估（Reviewer#2 视角）

- **"测量"本身是三层近似的叠加**：训练时间不是实测而是预测运行时（20 台真机回归 + AI-Benchmark 映射 + 未知机型随机指派），通信带宽只来自 **30 名志愿者**的正态拟合——带宽分布重尾且时段相关，正态假设可疑，30 人对 136k 设备的外推单薄；论文自认与真实部署仍有 gap（软件故障等），一致性论证仅对标 Google 报告的 availability/失败比例两个模式。
- **解耦假设的循环验证**：状态轨迹与设备数据**随机配对**（把异构与 non-IID 分布解耦以便套用第三方数据集），但"耦合 vs 解耦差异微小"的验证只用同源人群的 M-Type 一个数据集（Fig.15）；对 Femnist/Reddit，机型–人群–数据分布的真实相关性被抹掉——而现实中高端机用户与数据分布恰恰相关。
- **异构谱只取两端 + 启发式无理论**：主实验是"全开 vs 全关"，缺乏中间严重度扫描（论文明说数据集可支持但未做）；"失败率≈10% 处 deadline 最优"仅由 4 个数据集归纳；数据是 2020 年初东南亚/拉美输入法用户——**地域、时代、App 三重偏差**论文自认（Redmi Note 8 当"中端"已是 2020 年坐标）。
- **对被审判算法的公平性与时代性**：Oort 用默认超参（footnote 自认 14 个超参无法调优）就被判"收益缩水 73.9%"，headline 有"审判不利"之嫌；任务停留在 CNN/LSTM 小模型时代（M-Type 下一词预测精度个位数），对现代大模型/prompt 联邦（如本库 PromptFL）外推存疑；"压缩无用"结论被论文自己限定在 WiFi 不计费网络，蜂窝场景未测。

## 与知识库关联

- **联邦四部曲之"规模化异构"切面**：与 [promptfl-tmc24.md](promptfl-tmc24.md)（参数切面）——Flash 实证"通信只占小头、瓶颈在训练轮数"，PromptFL 类"少传参数"路线的收益需在异构下重估，且 Flash 的参与偏差发现正是 prompt 聚合中"谁的声音被放大"的量化前奏；与 [fedcache-tmc24.md](fedcache-tmc24.md)（知识切面）——FedCache 归纳的四条边缘限制中"设备异构、通信效率"两条恰是 Flash 用 136k 真值量化的对象，其 logits 蒸馏路线天然绕开参数同步的 straggler 问题；与 [fedsn-tmc25.md](fedsn-tmc25.md)（星间链路切面）——FedSN 的"算力/内存/上行三合一预算 + staleness 补偿"与 Flash 的 heter-aware/unaware 成对消融方法论同源，但 FedSN 面对确定性过顶窗口、Flash 面对随机状态异构；FedSN 的子模型切分正是 Flash"低带宽端设备被系统性排除"这一发现的解法方向。
- **[quicksand-nsdi25.md](quicksand-nsdi25.md)（同母题异域）**：同一母题"被搁浅的资源"的两个域——数据中心里 CPU/内存错配搁浅算力（Quicksand 细粒度拆分收割），FL 里状态/硬件异构搁浅设备（Flash 实测 >30% 设备从未参与、top 30% 贡献 81%）；两者的第一性解法一致：让分配粒度/时机与资源形状对齐。
- **TOPICS T7（P2P 与新型网络协议）**：FL 的 check-in/availability/参与偏差是 P2P 时代 churn 与 availability 测量传统（DHT/覆盖网络的设备在轨测量）在移动联邦上的重生——136k 设备 availability trace 承接该测量谱系，participant bias 即 P2P availability skew/搭便车问题的服务器中心化版本；客户端选择的"想选的节点不在线"与 DHT 路由表维护面对 churn 的困境同构。
- **学习提示**：本文是"测量驱动"论文的范文——先造别人没有的真值（数据集），再造把协议隐性假设显式化为开关的平台，最后成对消融；也是"负面结果入库"的样本：对 q-FedAvg/FedProx/Oort/FedCS 四个 SOTA 的审判全部给出可复现数字而非泛泛断言。

## snowball 待读清单

1. **Bonawitz et al., Towards Federated Learning at Scale: System Design**（SysML'19，本文 [1]）——FLASH 的协议与五项配置语义全部对标这套 Google 生产系统；读它才能分清哪些结论是 Google 已知工程常识、哪些是 Flash 的新测量。
2. **Lai et al., Oort: Efficient Federated Learning via Guided Participant Selection**（OSDI'21，本文 [21]）——被判"收益缩水 73.9%"的当事人；核对其 utility×速度双目标在 availability 约束下的原始设计边界，掂量"默认超参"批评的分量。
3. **Yang et al., Characterizing Impacts of Heterogeneity in Federated Learning upon Large-scale Smartphone Data**（WWW'21，本文 [26]）——本 TMC 版的会议母本；对照期刊版三块增量（数据/平台扩展、client-selection、configurations）看"会议→期刊"的加法怎么做。
4. **Li et al., q-FedAvg**（ICLR'20，[13]）+ **Sahu et al., FedProx**（MLSys'20，[17]）——两位被审判的聚合 SOTA；读原文验证 Flash 的批评（公平性缩水 / 48.7% 从未参与）是否触及算法本质还是评估口径问题。
5. **Zhang et al., nn-Meter**（[51]）——"回归法预测训练速度"的内核级基础，也是下方 E 级实验的工具候选。

## 实验扩展设计（挂 labs，E 级草案）

> 挂 **T7**（`labs/T7-p2p-labs.md`：大规模分布式参与的 churn/availability 观察纪律；FL 无专属 labs，按 T7 的"行为观察级"纪律执行）。共同前提：FLASH 与 IMA trace 已开源（github.com/PKU-Chengxu/FLASH），三个草案均为本机 CPU 的 trace 驱动模拟/tiny smoke，不依赖远程算力。

- **E1｜"失败率≈10%"启发式的跨分布稳健性（挂 T7，纯本机 trace 模拟）**：
  - 假设 H1：最优 deadline 位于失败率≈10% 不是普适律，而是该 IMA 人群可用性分布的指纹；破坏 trace 的时段相关结构（保留边际分布）或换重尾合成分布后，最优失败率点漂移 >3 个百分点。
  - 方法：纯 Python 事件模拟器（不训模型，训练时长用合成分布/回归值代理，收敛用轮数代理），扫 deadline × {原始 trace、时段打散 trace、重尾合成 trace} 三组，取各组"最短收敛时间"的失败率坐标。
  - 判据与证伪点：三组最优失败率都落在 10%±3pp 内则 H1 证伪（启发式稳健，反而加固 Flash 的实践价值）；漂移超阈值则 H1 立。若结论对"轮数-精度"映射敏感（两种映射给出相反排序），本实验降级为 availability 结构敏感性观察并如实标注。
- **E2｜参与偏差的纠偏代价（挂 T7，本机小模型 tiny smoke）**：
  - 假设 H2：Flash 提议的 participation time window 纠偏（窗口内已参与设备不再选）能把 top-30% 贡献占比从 81% 压到 ≤60%，但训练时间劣化 >30%——纠偏与效率存在可量化交换率（论文只说"may remarkably increase"，未给数）。
  - 方法：本机 CPU 跑 LEAF 小 CNN（如 Femnist），几十至上百虚拟设备（trace 驱动 availability + 两档硬件速度），对比随机选择 vs 时间窗口 vs 更新重加权三策略的（贡献集中度、参与覆盖率、收敛时间）三元组。
  - 判据与证伪点：窗口纠偏同时满足贡献 ≤60% 且时间劣化 ≤30% 则 H2 证伪（便宜的好事，Flash 的担忧在其自身分布上不成立——这本身就是对论文 implication 的否定性证据）；否则记录 Pareto 前沿，交换率成立。
- **E3｜压缩收益的带宽 crossover（挂 T7，解析建模 + 本机模拟验证）**：
  - 假设 H3："压缩几乎不省时"存在带宽边界——把通信从 WiFi 档降到蜂窝档（约 1–20Mbps）后通信占比反超训练占比，存在可解析预测的等时带宽 B*，低于 B* 时 SignSGD/GDrop 的时间收益符号翻转。
  - 方法：由论文读到的量（~50M 模型、通信 <30s vs 训练 1–5min、压缩比 0.1%–39.4%）建"每轮时间 = 训练 + 上下行(压缩后大小/BW)"解析式，扫 BW×E 找各压缩算法相对 No-compression 的 B*；再用本机模拟两三个点验证解析式。
  - 判据与证伪点：B* 落在现实蜂窝带宽区间则 H3 立——Flash 结论应改写为"WiFi 域内不省时"；B* <1Mbps（现实不可达）则 H3 证伪、结论在蜂窝下也成立。证伪点：解析式假设压缩不改轮数，而 Table 4 显示压缩会增轮（GDrop 在 M-Type 轮时 10×）——若计入轮数增长后任何带宽下都不省时，得到比论文更强的负结果，方向反转并如实记录。
