# FedCache：知识缓存驱动的个性化联邦学习架构（IEEE TMC'24）

## 元信息

- **论文**：FedCache: A Knowledge Cache-driven Federated Learning Architecture for Personalized Edge Intelligence
- **作者**：Zhiyuan Wu、Sheng Sun、Yuwei Wang（通信作者）、Min Liu、Ke Xu 等（中科院计算所 + 清华 + 北交大 + 中科大）
- **venue**：IEEE Transactions on Mobile Computing 2024（本库语料 tmc/2024；本地 PDF：`data/venues/pdf/tmc/2024/0515-fedcache-a-knowledge-cache-driven-federated-learning-archite.pdf`，15 页）
- **代码/DEMO**：github.com/wuzhiyuan2000/FedCache（论文声明）；arXiv:2308.07816v3（cs.DC，2024-02-01）
- **读法**：pypdf 全文抽取通读（15 页 73k 字符，抽取质量良好，公式与表格可辨）；设计公式（Eq.7-18）、Table 2-10 数字均直接取自抽取文本

## 一句话与向外行解释

**一句话**：把联邦学习的交互对象从模型参数换成样本级 logits，并在服务器上建一个"知识缓存"——用预训练编码器 hash 做 R-近邻检索，为每个私有样本配送 R 条相似样本的最新 logits，端侧集成蒸馏；自称第一个不依赖公共数据集、不传特征的样本级 logits 交互（SLIA）架构，通信省两个数量级。

**外行版**：联邦学习像一群手机跟服务器合作学模型但互不交原始数据。老办法是把各自的"模型笔记"（参数，几十 MB）来回寄；FedCache 改成只寄"每道题的答案倾向"（logits，几十字节）。服务器把答案按题目存成一本可检索的"答案 cache"，谁练某道题，就把相似的几条别人的旧答案平均后寄回去当参考，手机照着参考校准自己的判断。带宽省百倍，个性化场景精度大体不掉。

## 问题

1. **PIA（FedAvg 系）传参数**：大模型参数来回传输对带宽受限设备不可承受，且聚合要求端侧模型同构；§3.2 归纳边缘智能四条实践限制——设备异构、通信效率、数据隐私、异步优化（同步开销阻碍更新）。
2. **CLIA 类级 logits**（如 FD）：每个客户端只能学到 C 条类平均 logits（Eq.2-3），从服务器获得的信息量太少，性能有上限（FashionMNIST 上 FD 76.32%）。
3. **SLIA-FE 传特征**（如 FedICT/FedDKC，Eq.4-5）：高分辨率图像/长序列的特征维度大、传输开销不可忽略，且全体客户端需约定统一特征维度——异构支持不彻底。
4. **SLIA-PD 依赖公共数据集**（Eq.6，如 FedMD）：要求公共数据分布贴近未知的私有数据分布，现实中不可得——FedCache 的动机问题即"如何免公共数据、免特征，只传 logits 还能超过 CLIA"。

## 设计

1. **服务器端知识缓存**（§4.2）：
   - 四张映射表：LI(label→index)、IK(index→knowledge)、IH(index→hash)、IR(index→R 个近邻 index)；
   - 初始化：客户端用预训练编码器（MobileNetV3，ImageNet 预训练，去末层 FC）把每个私有样本编成 hash（Eq.14），连同 index 和 label 单遍上传；服务器在**同类候选集内**（Eq.10 约束双方属于同一 LI(y*)）用 HNSW 做余弦相似度 R-近邻检索（Fig.3 展示 FashionMNIST R=3 匹配效果），关系固化进 IR——之后训练期不再检索；
   - IK 中每条知识初始化为全零（Eq.9），训练中每次收到新上传即覆盖（Eq.13，"最新知识"语义）。
2. **训练回路**（§4.3，Algorithm 1/2）：每轮对每个本地样本——
   - 上传 logits z=f_k(X) 与 index（Eq.15）→ 服务器按 IR 取出 R 条缓存知识（Eq.12/16）做算术平均（Eq.17）→ 下发；
   - 端侧损失 `LCE(τ(f_k(X)),y) + β·KL(τ(f_k(X))‖τ(ẑ))`（Eq.18，τ 温度映射）；默认 β=1.5、R=16、lr=0.01、batch 8；
   - 七步执行流程（Fig.4）：hash 编码上传 → 缓存初始化 → 知识抽取上传 → 知识取数 → 集成分发 → 缓存更新 → 接受并蒸馏。
   - 通信尺寸账：每轮每样本上行 C 维 logits + index、下行 C 维集成 logits——与参数量 W 无关，这是两个数量级节省的直接来源（对照 PIA 每轮传 filter(W_k)）。
3. **无服务器模型 + 异步性**：
   - 与 FedICT/FedDKC 需要 588.2K 参数服务器模型（A_S）不同，FedCache 服务器零模型、零训练；
   - 知识取数只依赖请求方在线、无全局聚合屏障 → 客户端可异步蒸馏（Table 2 中唯一同时满足"免公共数据 + 可异步 + 高通信效率 + 完全异构"的格）；
   - Table 2 对比五架构：PIA（部分异构/低效/免公共数据/不可异步）、CLIA（完全异构/高效/免公共数据/不可异步）、SLIA-FE（需维度约定/中效/可异步）、SLIA-PD（高效/依赖公共数据）、FedCache（全 Yes）。
4. **复杂度**（Table 10）：端侧与 PIA 相同（r·N_k·O(W_k)）；服务器侧 `r·(N log N·O(F) + R·N·O(C))`（检索 + 集成）对比 PIA `rK·O(W_S)`、SLIA-FE `r·N·O(W_S)`；论文称在参数 >50K、每客户端数百样本、r>100 的实验条件下低于 PIA。

## 评估

- **设置**：MNIST/FashionMNIST/CIFAR-10/CINIC-10；K=300 客户端，FedML Dirichlet 分区 α=1.0，本地 1 epoch；端侧 ResNet-small/medium/large（76.2K/171.2K/266.1K 参数），异构实验按 index mod 3 分配；
- **基线与协议**：FMTL、pFedMe（PIA），FedDKC、FedICT（SLIA-FE），FD（CLIA）；SLIA-PD 因不现实被排除；指标 MAUA + 达到 acc@ 门限的通信量（门限：同构 87/77/43/40，异构 83/77/41/41），另有通信上限兜底（CIFAR-10 55G、CINIC-10 19G）；
- **同构（Table 5）**：FedCache MAUA 87.77/77.71/44.42/40.45，通信 0.99/0.08/0.19/0.07 G，加速比 ×13.4/×258.9/×278.9/×78.6；同设置最强基线：MTFL 95.59（MNIST，7.77 G）、83.92（FashionMNIST，12.33 G）、FedDKC 45.87（CIFAR-10，11.46 G）、43.95（CINIC-10，4.12 G）；pFedMe 在 CIFAR-10/CINIC-10 与 FD/FedICT 在 MNIST 等处未达门限（表中记 "-"）；
- **Fig.5/6（文字结论）**：单位通信量的 MAUA 收敛曲线比 FedDKC/FedICT/pFedMe/MTFL 更陡，且上界压过 CLIA 的 FD；
- **观察**：MNIST 开销 0.99 G 是 FashionMNIST 0.08 G 的约 12 倍——acc@ 门限（87 vs 77）越高、到达门限所需轮数越多；通信数字对门限选择敏感，跨论文比较须对齐协议；
- **异构（Table 6）**：FedCache 83.94/77.26/41.59/41.71，通信 0.05–0.10 G，加速比 ×78.6–×158.0；精度均低于 FedDKC（85.38/77.96/44.53/44.80）；
- **消融（FashionMNIST，对照 FD 76.32）**：
  - 数据异构 α=1/3/10 → FedCache 77.71/72.92/71.73（FD 对应 76.32/71.92/70.67），偏斜下保持领先；
  - 本地数据占比 0.33%→1%→5%→20% → 77.71/84.32/90.03/90.47（FD 76.32/83.41/89.37/90.07）；
  - R∈{1,4,16,64,256} → 77.89/77.73/77.71/77.31/77.69，波动 <0.6 pt，对 R 极不敏感。

## 批判性评估（Reviewer#2 视角）

1. **隐私主张无形式化（最大漏洞）**：初始化上传每个样本的 label+hash+index，训练期每轮上传每样本 logits——服务器对私有数据的（标签、语义坐标、模型实时意见）全景可见，结构化泄漏面**严格大于** FedAvg 的聚合参数；论文仅以"hash 低维 + 深度非线性"口头论证 privacy-preserving，无威胁模型、无 DP、无任何攻击实验。
2. **"comparable"的成色**：
   - MNIST 上 87.77 vs MTFL 95.59（-7.8 pt）、FashionMNIST 77.71 vs 83.92（-6.2 pt）——"可比"实为精度小幅至大幅落后换两个数量级通信；
   - 评测协议是"收敛或到达通信上限即停"——各方法停在不同点，MAUA 与通信量并非同一切点；
   - 训练/测试用同分布分区（个性化友好），无跨客户端泛化测试，恰好避开作者自认的"无全局泛化"短板（§7.2 limitation 1）。
3. **R-不敏感反噬核心卖点**：Table 9 中 R=1（77.89）与 R=256（77.69）无差别，而检索本就被 Eq.10 约束在同类内——集成知识高度近似"类平均 logits"，系统行为接近它声称要超越的 CLIA（相对 FD 仅 +1.4 pt）；"样本级知识更丰富"缺直接证据。
4. **异步从未被测量 + 编码器是遮蔽的依赖**：无掉队者/墙钟实验，异步下慢客户端的陈旧 logits 与新 logits 被同一平均集成，无 staleness 分析；批评 SLIA-PD 依赖公共数据，自己的 hash 编码器却预训练于 ImageNet（通用性可辩解，但非零外部依赖，换模态即失效——作者自认 limitation 2/3：仅图像分类、不支持动态流式数据）。

## 与知识库关联

- **[semantic-caching-infocom26.md](semantic-caching-infocom26.md)**："缓存什么"的两种答案——语义缓存存"答案"（query→response，失配代价 γ·d 的在线决策），FedCache 存"知识"（sample→logits，训练期架构）；共享骨架是"检索 + 折损 vs 重算/重传"，但语义缓存核心关注的**失配折损如何度量**在 FedCache 里同样存在（近邻 logits 顶替本样本知识）却完全未被建模。
  - 分工视角：语义缓存是**推理服务侧**省钱（省 token/算力），FedCache 是**训练侧**省带宽（省参数传输）——同一权衡骨架出现在训练/推理两端，可与 Mooncake（推理侧 KV）拼成完整对照。
- **[mooncake-fast25.md](mooncake-fast25.md)**：缓存对象谱系三级——KVCache（Mooncake，模型中间态，块哈希精确寻址）/ 答案（语义缓存，embedding 距离）/ logits（FedCache，deep hash 语义寻址）；"内容的键 = 内容的（学习型）表示"在三者中反复出现，精确键→语义键的过渡正是缓存与检索的合流点。
- **[promptfl-tmc24.md](promptfl-tmc24.md)**（同期 TMC 联邦工作，笔记并行撰写）：联邦交互对象的收缩谱系——参数（PIA）→特征（SLIA-FE）→logits（本文）→prompt，可对照"传什么最省"的极限追问〔V，具体幅度待该笔记〕。
- **TOPICS 文字引用**：
  - T8（硬件-网络交叉）——"两个数量级通信节省"本质是 logits（C 维）对参数（50K+ 维）的尺寸阶梯论证，挂 T8 的数量级坐标系/成本阶梯读法；
  - T7（新型协议）——服务器端 HNSW 近邻图索引是"分散数据上建检索结构"的结构化覆盖网络思想在 FL 服务器侧的单点化身〔延伸〕。

## snowball 待读清单

1. **FedDKC**（Wu et al., ACM TIST 2024，"Exploring the distributed knowledge congruence in proxy-data-free federated distillation"）——作者前作、评估中精度最强基线，"传特征"路线的真实成本样本。
2. **FedICT**（Wu et al., IEEE TPDS 2023）——SLIA-FE 完整形态：服务器模型 + 特征/logits 双向交互的多任务蒸馏。
3. **FD**（Jeong et al., arXiv:1811.11479）——CLIA 原始文献（federated distillation + augmentation），理解"类级 logits 上限"的参照。
4. **HNSW**（Malkov & Yashunin, TPAMI 2018）——检索底座，图索引 ANN 的工程标准，兼作 T7 读法的桥。
5. **作者团队 survey**（arXiv:2301.05849，knowledge distillation in federated edge learning）——该谱系地图；backward 可追 FedMD（arXiv:1910.03581，SLIA-PD 原型）与 PFedKT（Zhang et al., NeurIPS 2021）。

## 实验扩展设计（挂 labs，E 级草案）

**E-FC1 类原型退化检验（证伪核心卖点）**（官方代码，单 GPU/CPU 可跑）
- 假设 H1：FashionMNIST α=1.0 复现设置下，集成知识 ẑ 与对应类平均 logits 的 KL 随训练收敛趋近于 0（检索退化为 CLIA 等价物）；
- 方法：跑官方 FedCache，每轮导出全部 ẑ 与按 label 平均的 logits，算逐样本 KL 分布；
- 判据与证伪点：若 KL 中位数收敛到 <0.05 nats，"样本级知识更丰富"叙事被证伪（增益另有来源，如样本频率加权）；若持续显著 >0，则 R-不敏感（Table 9）需要新解释——两种结果都有信息量。

**E-FC2 类数 C 与模型规模 W 的缩放边界**
- 假设 H2：FedCache 的通信优势比例 ∝ W/(N·C)——类数增大时 logits 尺寸侵蚀节省；
- 方法：CIFAR-100（C=100）+ ResNet-18 复跑 FedCache vs FedDKC/FedAvg 的 acc@comm 曲线，其余设置对齐论文；
- 判据与证伪点：若 C×10 后 FedCache 相对 FedDKC 的通信优势从论文的 ~60×（4.12 G vs 0.07 G）跌破 10×，"两个数量级"主张必须按 C 显式限定适用域。

**E-FC3 缓存侧信道隐私审计（与 E-FC1 同源数据，纯 CPU）**
- 假设 H3：服务器可见的（hash, per-sample logits）足以恢复语义/成员信息；
- 方法：① 用缓存中的 hash 训练探针分类器预测样本 label（论文场景 label 已明文上传，改测"不传 label 变体"的泄漏）；② 对逐样本 logits 做 membership inference（置信度攻击，报 AUC）；
- 判据与证伪点：探针准确率显著高于随机基线、或 AUC>0.6，即证伪"sharing hash values is privacy-preserving"的定性主张，为 Reviewer#2 第 1 条提供实证。
