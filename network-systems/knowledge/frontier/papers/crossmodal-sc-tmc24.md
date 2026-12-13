# Cross-Modal G-SemCom：移动 AIGC 的跨模态生成式语义通信（TMC'24）— 精读笔记

## 元信息

- **论文**：Cross-Modal Generative Semantic Communications for Mobile AIGC: Joint Semantic Encoding and Prompt Engineering
- **作者**：Yinqiu Liu、Hongyang Du、Dusit Niyato（Fellow，NTU）、Jiawen Kang（广工）、Zehui Xiong（SUTD）、Shiwen Mao（Fellow，Auburn）、Ping Zhang（Fellow，北邮）、Xuemin (Sherman) Shen（Fellow，Waterloo）——8 人中 6 人与 WiPe-GAI（genai-wireless-tmc24）重合，标准 Niyato 圈配置
- **venue**：IEEE TMC 2024（本库语料 tmc/2024），DOI 10.1109/tmc.2024.3449645；引用数 crossref 50 / S2 60（metadata 侧车，2026-10-11 读）
- **本地 PDF**：`data/venues/pdf/tmc/2024/0547-cross-modal-generative-semantic-communications-for-mobile-ai.pdf`（16 页；pypdf 抽取 87,020 字符，正文/公式编号/Algorithm 1–2/表格完整可读）。注意页眉水印为 **arXiv:2404.13898v1**（2024-04-22 挂出）——本地版本是 v1 预印本，与 TMC 正式版差异未核〔V〕
- **读法**：Abstract→§I–VII 全文通读；Fig.8–14 的坐标刻度被 pypdf 编码成 /sNN 伪串无法可靠解码，图上数值只引正文文字明确给出者，未从图上估值

## 一句话与向外行解释

**一句话**：边缘算力商（MASP）替手机跑完文生图后不传整图，而是把 Stable Diffusion 推理中现成的"词—像素"cross-attention 图当语义地图，只下发与 prompt 词汇最相关的像素块，手机端用 5 步扩散 inpainting 把没传的背景"脑补"出来；再用一个扩散策略的 DRL（ADD）在多用户间分派"每人发多少像素"。

**外行版**：云端 AI 画完一张图，以前要整张塞给你，网一卡图就废。这篇的观察是：AI 画图时内部本来就有一张"哪个词管哪块画面"的对照表（注意力），而且这份表是白送的。于是只发"车""城市"这些词对应的关键画面碎片，天空马路这些你没点名的背景不发，你手机上的小补图模型自己画。好处有二：流量省一半；更妙的是断网断一半也不怕——收到多少补多少，不像整图下载那样断一点全报废。

## 问题（论文动机）

1. **模态转移的下行压力**：AIGC 推理天生是低维 prompt（几百字节）→高维图像（几百 KB）的模态转移。mobile AIGC 把算力卸载给 MASP 后，瓶颈从计算转到下行带宽——大图可能堵死下行信道，而传坏/传残的图对用户价值为零。
2. **质量—带宽矛盾**：AIGC 输出质量越高尺寸越大、越耗带宽；一旦传输失败，用户只能降质重生成，重生成又烧更多带宽，形成恶性循环。
3. **传统 SemCom 的度量错位**：既有语义通信只优化"恢复结果与信源的语义相似"，但 AIGC 用户要的是"好看的图"——美学质量是与相似度平起平坐的一等公民；且所传语义信息同时充当接收端生成解码器的"提示"（prompt），编码与提示工程必须联合优化（标题第二短语的由来）。
4. **多用户带宽分配的求解难度**：OFDMA 下行每用户一个 RB，语义信息按像素计价（O 单位/像素），要在时延阈值内最大化"JPSQ−带宽成本"；状态是高维注意力图，作者断言 PPO/SAC 类传统 DRL 探索力不足、易陷次优，故引入扩散策略。

## 设计（四件套）

1. **跨模态注意力图 = 免费的语义地图（§IV.B，Eq.5–8）**：Stable Diffusion 的 UNet 中每个 down/up 采样块都挂 spatial transformer 做 text-embedding×latent 的 cross-attention。把所有块、所有 head、所有扩散步的注意力得分经双三次插值上采样到原图尺寸，再对 head/层/步求和（Eq.7——DAAM 的标准聚合法），得到每词一张 A^R+ 图；按词内阈值二值化 A^{0,1}=H(A^R+≥ξ·max)（Eq.8）。注意力图是推理副产品，**零额外算力**。ξ 按 POS 分档：PROPN 0.9 / NN 0.8 / 其他 0.5——专名卡最紧、虚词类最松。
2. **注意力感知语义抽取（§IV.C，Algorithm 1，全在 MASP 侧）**：
   - **文本侧**：spaCy 做 POS 标注（7 类语义重要词保留，X 类过滤）+ 依存解析得布尔依赖矩阵 C（压掉 X 类得 C*）；再用两词二值注意力图的 **mIoU** 当依赖强度填 D*，词重要度 s=softmax(C*⊗D*)（Eq.12）。示例"A blue car driving through the city"：[driving]=0.31、[car]=0.20、[through]=0.17、[blue]=[city]=0.16——动作关系词拿最高权重。
   - **视觉侧**：对每词注意力点跑 **DBSCAN** 聚类，滤噪声点与 <30 点的碎簇（ADV/VERB 类词的注意力常散布含离群噪声，白耗带宽还干扰恢复）。
   - **打包**：按 s 降序做集合差分贪心（Eq.14：s_k=S*_k\∪之前集合），带宽耗尽即停——最重要词对应的像素最先发出。
3. **生成式语义解码器（§IV.D）**：用户侧跑 runwayml/stable-diffusion-inpainting（[37]，HF 开源件），只补全未传的弱语义背景，扩散步压到 5。辩护逻辑：prompt 没提的（路、天）只是背景，不伤语义正确性，对美学影响也小。
4. **JPSQ 度量 + 联合优化 + ADD 求解器（§V）**：
   - **JPSQ**（Eq.17）=T(DreamSim 距离)·ln(ω0·NIMA/Qth)：DreamSim（CLIP+OpenCLIP+DINO 集成、LoRA 对齐）管感知语义相似，NIMA（MobileNet 骨干、1–10 分直方图取 μ）管美学质量，按 Weber-Fechner 律乘性融合；T(t)=(tmax−t)/tmax 把距离反转成相似（tmin=0），tmax 用 1000 张 AIGC 图 vs 纯高斯噪声的平均 DreamSim 标定，Qth=4.9827 用 1000 张纯噪声图的 NIMA 最小值标定。
   - **优化**（Eq.19）：max_b Σ_i[ω1·J_i·H(Q_i≥Qth)−ω2·b_i]，s.t. 0≤b_i≤min{L_i·c_i, O|S_i|}；OFDMA 容量 c_i=W·log2(1+Pφi/(I+WN0))，φi=γi·d_i^−2 瑞利衰落——信道侧就是教科书香农。
   - **ADD**（Algorithm 2）：扩散策略网络从随机噪声经 T 步去噪"生成"带宽分配向量 b（Eq.20–21），每步注入探索噪声；DDQN 双 Q 网络+目标网络稳训练（Eq.22–23）。状态=各用户语义信息（512×512 注意力图压到 16×16 二值），动作=b 向量，agent=MASP。复杂度 O((T+1)Sp+2Sq)，推理期 O(Sp)。训练因 JPSQ 每次要跑两次 AI 推理太贵，预构了每图×每动作的 **action-reward 查找表**。

## 评估（只写读到的数字）

- **设置**：MASP 侧 Stable Diffusion v2、25 步；用户侧 inpainting 5 步；prompt 取 COCO 2017 captions；管线由 diffusers/daam/spacy/sklearn 拼装；测试床 RTX A5000 24GB + Threadripper PRO 3975WX + PyTorch 2.0.1，OFDMA 信道按 [8] 仿真。超参：γ=0.95、L_i=5s、O=1（每像素 1 单位带宽）、Qth=4.9827、η=1e-4、T=5&6、ξ={0.9,0.8,0.5}、ω0=1.25、ω1=500、ω2=0.05。**带宽单位=像素数**（作者明说为绕开 jpg/png 打包标准差异）。
- **案例（Fig.7 四例）**：语义信息 80481/163984/105088/183296 像素 vs 原图 262144（512×512）像素，节省 69.3%/27.4%/60.0%/30.1%。
- **主结果（Fig.8，1000 图）**：平均带宽省 **49.4%**，NIMA 平均只降 **0.0299**（源图 5.2651）；同算力"完全本地 AIGC"（全遮罩喂解码器）NIMA 仅 5.1301，按 [4.9827, 5.2651] 区间折算质量掉 47.8%。
- **服务鲁棒性（Fig.9）**：信道中断只收到 20000 像素时 NIMA 已达 5.1390（>本地 AIGC 5.1301）；传统整图下载在传完前质量恒为 0——渐进降级是真优势。
- **用户侧开销（TABLE IV）**：MASP 2.955s GPU / 3.181s CPU / 7846MB vs 用户 1.078s / 1.170s / 3919MB。扩散步 5–7 即饱和，弱语义背景多花钱不涨质量（Fig.10）。
- **消融（Fig.11）**：二值注意力图省 69.3%（案例 a）；无依存解析→随机选像素 NIMA 4.9102 vs 按 s 打包 5.4160（同为 2 万像素）；DBSCAN 去噪把帽子恢复 6.0445→6.1171，1000 图平均再省 6182 像素、质量 +0.0185。
- **ADD（Fig.12–14）**：T=6 收敛慢于 PPO 但 reward 高约 90%；T=5 与 PPO 收敛时间相当；**T≥7 训练不收敛**（过度去噪→过拟合、丧失探索）。三状态（语义量 144433/180508/196791 像素）下 ADD T=5/T=6 效用比 PPO 高 32.2%/40.9%；State 3 细账：PPO 只给 94156 像素→DreamSim 0.198（80.2% 相似），ADD(T=6) 给 173289 像素→96.7% 相似、NIMA 5.56、效用高 72.5%。用户数扫描中 ADD 全面高于 PPO 与固定分配（Fig.14 无逐点数值）。摘要另称 ADD 总 reward 为基线 **1.74×**——正文各图未见对应口径（Fig.12 约 +90%、Fig.13 +40.9%），待核〔V〕。

## 批判性评估（Reviewer#2 视角）

1. **像素当带宽单位，压缩基线全体缺席——49.4% 的成色存疑（最大洞）**：语义信息按裸像素计价（O=1/像素），对照的"传统移动 AIGC"按 262144 裸像素计。现实中没人不压缩传图：512×512 的 JPEG/WebP 全图通常远小于 80–183K 裸像素的当量字节；且发的是散点像素块，接收端 inpainting 必须知道每块摆哪——掩码/坐标元数据的传输开销完全没进 O。与"等码率 JPEG 全图+端侧增强"的公平对比缺失，49.4% 可能被高估甚至反转（见 E-CS1）。作者自己承认单位选择是为"绕开打包标准"，等于把最关键的基线绕掉了。
2. **"轻量解码器"名不副实 + 数字表述硬伤**：用户侧就是完整 runwayml SD-inpainting（3919MB 显存、1.078s GPU），与"资源受限移动用户"的叙事冲突；引 [5]（Google 端侧 12s→2s 扩散优化）背书"手机扛得住"，但 [5] 靠深度量化与算子优化，本文未做任何端侧化。且 TABLE IV 与正文算术对不上：按表用户消耗是 MASP 的 36.8%（CPU）/36.5%（GPU）/49.9%（显存），正文却写"消耗 63.4%/63.3%/51.1%"——这组数实为"节省"比例且数值还有 0.1–1 个百分点出入；摘要 1.74× 也在正文找不到出处。
3. **RL 形式化与实践脱节**：状态只含注意力图（不含信道增益 φi），信道耦合仅靠约束 min{L_i·c_i, O|S_i|} 进入——同一组图换信道，最优 b 变而策略输入不变，学的其实是"按图选码率"的静态映射；训练干脆用预构 action-reward 查找表（JPSQ 太贵），环境动态性归零。基线只有 PPO（正文点名 SAC 却没比），更没比"按 s 排序贪心装箱"这类零学习启发式——后者与 ADD 的差距才是方法学增量。DDQN 引文 [48] 指向一篇 MEC 调度 DRL 论文而非 van Hasselt 原文，引用错位。
4. **两端都靠未验证的代理：注意力=重要度、JPSQ=人类感知**：整条管线建立在"cross-attention 得分∝语义重要度"上（attention≠explanation 的经典质疑），POS 分档 ξ（0.9/0.8/0.5）是手工先验、无敏感性分析；JPSQ 把两个为自然照片训练的指标（NIMA 尤甚）用 Weber-Fechner 律相乘，无任何受试者实验校验，tmax/Qth 用"vs 纯高斯噪声"标定是权宜之计，ω1=500 vs ω2=0.05 的 10^4 量级差也无权重敏感性讨论。更根本的：未传区域是解码器幻觉补的——用户没见过源图所以"感知无损"，但同一 prompt 两次服务可得到不同背景，一致性/图中文字类语义的正确性未讨论。

## 与知识库关联

- **[semantic-comm-theory-tmc24.md](semantic-comm-theory-tmc24.md)（语义理论→工程落地第三篇）**：Shao/Gündüz 理论把语义通信化归为 rate-distortion+解码分区，本文是工程侧的自由发挥：JPSQ 是自造 distortion、像素子集是自造 coding scheme，通篇无任何率失真界。理论的 D*(L) 三段结构（冗余先益后害）在此有现成实例化——传的像素越多相似度越高但带宽成本线性涨，JPSQ−ω2·b 的最优截断点就是三段论的有限样本版；理论侧"语义失真预算反向指导可靠性分配"在本文被简化成 H(Q≥Qth) 的阶跃闸门。
- **[genai-wireless-tmc24.md](genai-wireless-tmc24.md)（同圈同刊姊妹篇）**：6/8 作者重合、同年 TMC、同一套"扩散当求解器"（WiPe-GAI 条件扩散定价 vs 本文 ADD 扩散策略分带宽，同出 Du et al. 扩散优化教程谱系）。WiPe-GAI 是"感知引导生成"（CSI→ControlNet 条件），本文是"生成感知通信"（SD 内部注意力→语义编码）——合成 Niyato 圈"生成式×无线"矩阵的两条对角线；也共享同一病灶：子系统间耦合点薄、求解器必要性论证不足。
- **[simac-jsac26.md](simac-jsac26.md)（跨模态近亲）**：SimAC 做感知-通信一体（感知数据语义化共用信道），本文做生成-通信一体（生成中间量语义化截断传输）；两者都把"跨模态对齐件"（SimAC 的多模态语义对齐 / 本文的 cross-attention）当语义抽取器，信道侧同样整体回落到香农容量公式。
- **[hat-shaped-infocom26.md](hat-shaped-infocom26.md)（端云协同的语义通信端侧形态）**：HAT 用"端侧小模型草稿+云侧验证"切 LLM 推理，本文用"云端重生成+端侧轻补全"切图像交付——同一"重算在云、轻活在端"分工结构，差别在端云间传什么：HAT 传 hidden state 对齐增量，本文传语义像素子集。并读可提炼"端云间该传什么粒度的中间表示"这一问题系。
- **[books/01-tanenbaum-computer-networks.md]（物理层回落引用）**：c_i=W·log2(1+Pφi/(I+WN0)) 就是 Tanenbaum 第 2 章有噪信道香农容量按 RB 的实例化——语义化全在信源侧（挑哪些像素发），信道侧仍是 1948 年的香农+OFDMA 调度。T 域（T1–T8 已核对：TCP/拥塞/IO/Unix/安全/自动化/P2P/硬件交叉）无物理层或无线条目，本笔记不虚构 T 域挂点。

## snowball 待读清单

1. **Tang et al., "What the DAAM: Interpreting Stable Diffusion Using Cross Attention"（ACL 2023，[32]）**——本文注意力聚合（上采样+求和）与 daam 库的直接来源；读它核对"逐步注意力求和"的语义忠实度证据，即本文最大假设的上游。
2. **Wang et al., "Performance Optimization for Semantic Communications: An Attention-based RL Approach"（JSAC 2022，[8]）**——本文 OFDMA 模型与"注意力×RL"双基因母体，无线语义通信工程化的源头作，也是"仅比 PPO"传统的出处。
3. **Fu et al., "DreamSim"（NeurIPS 2023，[44]）+ Talebi & Milanfar, "NIMA"（[11]）**——JPSQ 两块基石；重点核它们在 AIGC 图上的效度（NIMA 为摄影照片训练，对生成图的 1–10 分是否语义成立）。
4. **Cheng et al., arXiv:2310.17705（[9]）**——被本文点名"未系统化"的最近邻（无线 AIGC 语义通信框架），读它核"first cross-modal G-SemCom for mobile AIGC"声明的边界。
5. **Du et al., "Beyond DRL: A Tutorial on Generative Diffusion Models in Network Optimization"（arXiv:2308.05384，[2]）**——ADD 所属"扩散求解器"谱系总纲（与 genai-wireless 笔记 snowball 交汇），判断该路线 2024–26 是否兑现。

## 实验扩展设计（挂 labs，E 级草案）

**E-CS1「压缩基线对账：像素子集+inpainting vs 等字节 JPEG/WebP 全图」**（挂 [labs/py](../../../labs/py) 通用槽，本机 GPU tiny smoke，符合运行边界；不构成实验结论）
- **假设 H1**：等传输字节约束下，本文方案（语义像素子集+SD-inpainting 补全）相对 JPEG/WebP 压缩全图，在 DreamSim 相似度上无优势、在 NIMA 上或有优势（补全是生成、天然"干净"）——49.4% 是裸像素口径的假象。
- **方法**：COCO 2017 captions 子集（50–100 图）跑通 DAAM→打包→inpainting 管线；对每图计算语义子集实际字节（像素+掩码坐标熵编码），生成同字节 JPEG 与 WebP 全图；三方比 DreamSim(源,恢复)/NIMA。
- **判据**：等字节下 JPEG 的 DreamSim ≥ 本文方案，H1 成立（带宽主张被压缩基线吞掉）；两指标同时占优则语义优势真实。
- **证伪点**：掩码/坐标开销必须计入（约像素数的对数级），漏记会人为利好本文方案；inpainting 步数固定 5 与论文对齐。

**E-CS2「注意力=语义重要度的扰动审计」**（挂 [labs/py](../../../labs/py)，tiny smoke）
- **假设 H2**：按注意力/词重要度 s 丢弃"低重要度"区域对 DreamSim 的伤害显著小于随机丢弃等量区域，且伤害随 POS 档位（PROPN>NN>其他）单调——注意力图确是语义重要度的忠实代理。
- **方法**：同一批源图，三种掩码策略（注意力排序 / s·注意力联合排序 / 随机）同预算丢弃后 inpainting，测 DreamSim 降幅曲线；再对"注意力高但实为背景"的反例（如散布型 VERB）做定向扰动。
- **判据**：同预算下注意力排序的降幅 < 随机的一半，H2 成立。
- **证伪点**：若随机丢弃降幅与注意力排序相当，整条"语义抽取"退化为"任意丢一半像素+生成补全"，主张崩塌；DreamSim 若对背景变化不敏感需换特征级指标复核。

**E-CS3「ADD vs 零学习基线：贪心装箱够不够」**（挂 [labs/py](../../../labs/py)，纯 CPU）
- **假设 H3**：在论文同款 action-reward 表环境下，按 s 排序的前缀贪心+一次拉格朗日松弛再分配，效用可达 ADD(T=6) 的 95% 以上——扩散策略求解器的方法学增量 <5%。
- **方法**：复刻 Eq.19 目标（ω1=500/ω2=0.05/Qth 闸门），以论文三状态语义量（144433/180508/196791）自造 action-JPSQ 单调饱和曲线（论文未给逐点表〔V〕，按 DreamSim/NIMA 随像素数饱和的形状参数化），对比贪心/松弛与论文报告的 ADD 效用。
- **判据**：贪心 ≥0.95×ADD，H3 成立，ADD 必要性存疑；多数参数化下贪心 <0.85×ADD 则说明多用户竞争+闸门确有非贪心结构。
- **证伪点**：action-JPSQ 曲线是自造参数化，结论只对曲线形状敏感——须扫单调/饱和/阶梯三族形状并报告稳健性，否则单族曲线下结论即过度声明。

---

*依据：本地 PDF（arXiv:2404.13898v1，pypdf 抽取 87,020 字符）摘要至参考文献全文精读；venue/DOI/引用数取自 `data/venues/metadata/tmc-2024.jsonl` 与 `.s2.jsonl` 侧车；锚点笔记 semantic-comm-theory/simac/genai-wireless/hat-shaped + books/01。未读：TMC 正式版与 v1 差异〔V〕；Fig.8–14 逐点刻度（伪串不可解码）。*
