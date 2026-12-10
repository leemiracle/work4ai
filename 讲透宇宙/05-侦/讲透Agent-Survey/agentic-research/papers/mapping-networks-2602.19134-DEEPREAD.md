# Mapping Networks（arXiv:2602.19134v1）论文精读 + 复现仓对照

> 精读对象：《Mapping Networks》，Lord Sen & Shyamapada Mukherjee（NIT Rourkela），arXiv:2602.19134v1，2026-02-22。
> 对照仓：cxg987/mapping-networks（HEAD 995f5ae，2026-07-05，MIT）。
> 读者定位：agent 方法论研究、关心小模型/端侧模型低成本适配的工程师。
> 写作纪律：页锚以 PDF 页为准核实；代码锚逐文件打开核实；全程静态阅读，未运行任何代码，未发生任何网络调用。

## A. 论文精读

### A0 头部：论文身份、定位与证据强度速评

**身份**：《Mapping Networks》，Lord Sen、Shyamapada Mukherjee（National Institute of Technology Rourkela, Odisha, India，PDF 首页署名与主会话 arXiv abs 核实一致），arXiv:2602.19134v1 [cs.CV]，2026-02-22 提交（arXiv abs（主会话核实））。v1 共 10 页止于参考文献；无会议/期刊页眉，单版预印本。

**一句话定位**：目标网络的权重一个都不训，只训练 $d\ll P$ 维隐向量 $z$，经**固定**（正交初始化、不可训练）的映射网络展开成目标网络全部 $P$ 个参数——把训练从 $P$ 维权重空间搬进 $d$ 维 latent 空间。

**自述脉络**（仅取 Introduction 自提范围）：UAT 起兴 → 大模型训练贵（从头训+参数空间难优化）→ 省参数路线 → manifold hypothesis（[7][19]，数据侧）搬到**参数侧**：Fig 2 的 PCA/t-SNE 显示逐层参数聚成分明低维区域 → Weight–Manifold Hypothesis → 定理（2.1）→ 架构（2.2）→ 损失（2.3）→ SLVT/LWT（2.4）→ 实验（3）。相关工作三线：低维证据（[16] intrinsic dimension、[18] PNAS 2024、[1][11][5][10][2]）、推理期压缩（[20][9][14][6]）、hypernetwork（[13] Ha et al.、[12]）；差异化主张「hypernetwork 目标网络与超网络联合训练躲不开，我们不训练目标网络」(p.2)。

**证据强度速评**：①v1 预印本无评审痕迹；②实验全为自建小网络（CNN1/2/3「inspired from AlexNet, Le-Net, U-Net」）+公开数据集与一个未具名的时序数据集；③全部单次运行：无 seed、无方差、无显著性；④Thm 2 证明、CNN 架构、完整结果、LSTM 数据集、L 变化曲线**五处指向 Appendix/supplementary 而 v1 无附录**；⑤表题与正文措辞不一致+跨表数字漂移（A7-6）。综合：叙述自洽、理论证明与实验可核验性两头欠账，「想法有价值、证据不闭合」。

### A1 Introduction：从 manifold hypothesis 到 meta-parametrization

**主旨**：论证训练好的参数位于低维流形上，故存在低维→权重空间的可微映射，训练可只在低维进行。

**核心内容**：训练即优化经验损失 $\frac{1}{N}\sum_{i=1}^{N}\mathcal{L}(f_{\vec\theta}(x_i),y_i)$ (1)（p.1）。作者把数据侧 manifold hypothesis（$x\in\mathcal{X}\subset\mathbb{R}^D$，存在 $d=\dim\mathcal{M}\ll D$ 流形，网络学 $f_\theta:\mathcal{M}\to\mathcal{Y}$ (2)）平移到参数侧，得 **Weight–Manifold Hypothesis**（正式陈述在 p.3）：对 $\theta\in\mathbb{R}^P$ 存在可微嵌入流形 $\mathcal{M}_\theta\subset\mathbb{R}^P$，$\dim=d\ll P$，训练所得 $\theta^*$ 落其上（附近），即 $P$ 个参数不相互独立。方法论主张「meta-parametrization：学非线性可微映射 $g:\mathbb{R}^d\to\mathbb{R}^P$」(p.2)。

**批判性评估**：①Fig 2 的 PCA/t-SNE「分簇」证据弱——各层参数尺度本不同、投影后必然分簇，「分簇」≠「位于低维流形」；②对 hypernetwork 的切割话术有瑕疵：本方法的固定 $W$ 同样是系统的一部分，区别只是冻结随机初始化 vs 联合训练，实为「可训练参数放哪」而非「训不训」；③自称 $g$ 非线性 (p.2)，但 2.2 节的映射只有一层 $\sigma(W\cdot z+b)$，非线性全靠激活（复现仓默认 identity 时近似线性），前后张力未讨论。

**关键论断**：「我们分析参数空间以寻找训练参数聚集其周围的流形」(p.1)；「学一个非线性可微映射 $g:\mathbb{R}^d\to\mathbb{R}^P$ 从紧凑隐向量生成权重」(p.2)。

### A2 2.1 Mapping Theorem 与 Theorem 2：存在性与可解性各保证了什么

**主旨**：先把「低维参数化存在」写成定理（Mapping Theorem），再断言「正交固定权重+加性调制」就是这样一种映射（Theorem 2）。

**核心内容**。假设（p.3）：A1 参数 Lipschitz $\|f_{\theta_1}(x)-f_{\theta_2}(x)\|\le L_\theta\|\theta_1-\theta_2\|_2$ (4)；A2 损失 Lipschitz $|\mathcal{L}(\theta_1)-\mathcal{L}(\theta_2)|\le L_\ell L_\theta\|\theta_1-\theta_2\|_2$ (5)；A3 $\mathcal{M}_\theta$ 为 $C^2$ 且曲率有界。

**Mapping Theorem**（p.3）：设 $\theta^*$ 落在 $C^2$ 嵌入流形 $\mathcal{M}_\theta$（内蕴维 $d^*\ll P$）上、损失在 $B(\theta^*,r)$ 内满足局部 Lipschitz。则对每个 $\epsilon\le L_\ell L_\theta r$，存在 $\delta=\epsilon/(L_\ell L_\theta)$ (7)、整数 $d\ge d^*$、$C^2$ 映射 $g:\mathbb{R}^d\to\mathbb{R}^P$ 与 $z^*$，使 $\|g(z^*)-\theta^*\|\le\delta$ 且 $|\mathcal{L}(g(z^*))-\mathcal{L}(\theta^*)|\le\epsilon$ (6)。证明思路（p.3）：$\theta^*\in C^2$ 流形 ⇒ 按定义有图表 $\varphi:U\to V,\ \varphi(0)=\theta^*$；用 bump function $\psi$ 粘接成全局 $C^2$ 的 $g(u)=\psi(u)\varphi(u)+(1-\psi(u))\theta^*$ (10)；取 $z^*\in B(0,\eta)\cap U$ (11)(12)，Lipschitz 传递出损失界 (13)(14)。

**Theorem 2（Solvability under additive modulation，p.4）**：设 $\theta^*\in\mathbb{R}^P$、$\omega_0\in\mathbb{R}^W$（正交初始化映射权重）、$z_0\in\mathbb{R}^d$，$M:\mathbb{R}^d\to\mathbb{R}^W$ 为 $C^2$ 调制（「$M(z)=Bz$ for our case 2.2.2」），按 $\omega(z)=\omega_0+M(z)$ 调制固定映射权重，则 $g_\omega$ 满足 Mapping Theorem。分两部分：(2.1) 局部可解——残差 $r_\theta:=\theta^*-g_{\omega_0}(z_0)$ (15)，若 $\|r_\theta\|\le\epsilon$ 则 $\exists\Delta z$、常数 $C>0$：$\|\Delta z\|=O(\|r_\theta\|)$、$\|g_\omega(z_0+\Delta z)-\theta^*\|\le C\|r_\theta\|^2$ (16)，损失差 $\le L_\ell L_\theta C\|r_\theta\|^2$ (17)；(2.2) 全局延拓——「在标准局部收敛条件下」梯度法可得的 $z^*$ 满足 $\|g_\omega(z^*)-\theta^*\|\le\delta=\epsilon/(L_\ell L_\theta)$、损失差 $\le\epsilon$ (18)，$\|\Delta z^*\|\le\sqrt{\delta/C_2}$ (19)。

**批判性评估**（全文理论价值要害）：
1. **Mapping Theorem 本质是重言式**：「$\theta^*$ 在 $C^2$ 流形上⇒局部有图表」就是嵌入流形的定义；构造的 $g$ 显式用到 $\theta^*$ 与 $\varphi$——把答案编码进映射；证明自己承认 $z^*=0$ 时 $g(z^*)=\theta^*$ **精确成立** (p.3)。存在性结论对「映射权重固定为随机正交阵」的现实设定无任何约束力；$\epsilon$-界只是 Lipschitz 传递，$L_\ell L_\theta$ 未知，无定量价值。
2. **存在性→可训练性的缺口未补**：定理允许 $g$ 任意依赖 $\theta^*$，实际方法用与 $\theta^*$ 无关的随机 $W$。桥接正是 Thm 2 的任务，但其证明「given in the Appendix」(p.4)——**v1 无附录**，Thm 2 在文内是零证明断言。
3. Thm 2 自身：记号自指（$g_\omega(z):=g_{\omega(z)}(z)$）；(2.1) 的二次收敛是 Newton 型结论，需 $\partial g/\partial z$ 满秩类条件，文中未列；$d\ll P$ 时 $g_\omega$ 的像被困在 $d$ 维子空间，$\theta^*$ 恰落其中是小概率事件，「局部可解」前提 $\|r_\theta\|\le\epsilon$ 把流形假设又假设一遍（循环）；(2.2) 用「standard local convergence conditions」把 SGD 收敛性整个假设掉。
4. $\omega_0\in\mathbb{R}^W$ 中 $W$ 既当维度又当矩阵符号，其规模（应为 $P\times d$ 级）从未明说——直接关联 A7-2 的存储口径。

**关键论断**：「取 $z^*=0$ 甚至可精确得到 $g(z^*)=\theta^*$」(p.3)；「Thm 2 详细证明见附录」（附录缺席）(p.4)。

### A3 2.2 Mapping Network 架构（2.2.1-2.2.6 逐小节）

**主旨**：给出可运行的最小架构——一个可训练 latent、一组固定正交映射权重、一种加性调制，输出整型参数向量再切片回各层。

逐小节：

**2.2.1 Trainable Latent Vector（p.4）**：$z$ 可训练，长度 $d$ 相对目标参数量设定、当作超参调。无更多细节（初始化、尺度都未写）。

**2.2.2 Mapping Network with weight modulation（p.4-5）**：$z$ 经过「固定、不可训练、正交初始化」的网络，被 $z$ 调制；调制是对映射权重的「simple affine transformation」。设 $z$ 的元素为 $z_0,\dots,z_{d-1}$，$w_{ij}$ 是连接 $z_i$ 的第 $j$ 个不可训练权重（$j=1,\dots,P$），则
$$w_{ij}\leftarrow w_{ij}+\alpha z_i,\quad \forall j=1,\dots,P \tag{20}$$
（p.4），$\alpha$ 是小的调制尺度。生成的参数为
$$\hat\theta=\sigma(W\cdot z+b), \tag{21}$$
（p.5），$\hat\theta\in\mathbb{R}^P$。
**关键甄别（对照 B3 展开）**：按式 (21) 的单层形式读，$W\in\mathbb{R}^{P\times d}$。对固定 $i$、所有 $j$ 同加 $\alpha z_i$ 等价于给 $W$ 的第 $i$ 列整体加常数，于是
$$W'z = Wz + \alpha\Big(\textstyle\sum_i z_i^2\Big)\mathbf{1} = Wz + \alpha\|z\|^2\mathbf{1},$$
调制效应坍缩为**与输出维 $j$ 无关的共享标量偏置** $\alpha\|z\|^2$——不是逐权重调制。而 Theorem 2 又把调制定义为 $M(z)=Bz$（每个映射权重有自己的线性响应）。**同一论文给出两种互相矛盾的调制定义，且从未调和**。$\sigma$ 取什么激活、$b$ 是否可训练、$W$ 的精确形状，论文全部未写。

**2.2.3 Mapping to Network's Parameters（p.5）**：把 $\hat\theta$ 按层切片重塑：$W_t^{(l)}=\mathrm{reshape}(\hat\theta[p_l:p_l+|W^{(l)}|],\mathrm{shape}(W^{(l)}))$ (22)，$b_t^{(l)}$ 同理 (23)，$p_l,q_l$ 是累积索引。确定性操作，无自由度。

**2.2.4 Target Network for feedforward and Inference（p.5）**：$\hat y=\sigma(W_t^{\top}x+b_t)$ (24)，梯度只经映射网络回传。

**2.2.5 Architecture Add-Ons（p.5）**：LRD——$W\approx UV^\top$（$U\in\mathbb{R}^{m\times r},V\in\mathbb{R}^{n\times r},r\ll\min(m,n)$），参数从 $mn$ 降到 $r(m+n)$，映射网络改生成小矩阵；pruning/quantization 与本方法正交可叠加。

**2.2.6 Extension to Fine Tuning（p.5）**：微调时生成「调制向量 $o$」而非参数本身：把 $W_f$ 展平成 $w_{ij}$（$i=1,\dots,P/L$，$j=1,\dots,L$），每个 $o_i$ 管 $L$ 个权重：
$$w_{ij}\leftarrow w_{ij}+\alpha\cdot o_i,\quad \forall j=1,\dots,L \tag{25}$$
微调 $P=|W_f|$ 个参数只需 $P/L$ 个调制元。注意式 (25) 的 $o_i$ 本身是生成量、不同块由不同 $o_i$ 管，故不存在式 (20) 那种坍缩问题——两处「modulation」语义不同，论文未加区分，读者容易混淆。

**批判性评估**：本节是全文实现信息的核心，却恰好是细节最稀薄的地方——$W$ 规模、激活函数、$b$ 的可训练性、调制到底按式 (20) 还是按 Thm 2 全部悬空；复现仓的两处「修正」（B3）全部源于这里。

**关键论断**：「固定权重经 $z$ 调制以提供上下文、防止投影是随机的」(p.4)；「逐层累积索引切片 + reshape 即可从紧凑表示生成全套参数」(p.5)。

### A4 2.3 Mapping Loss：四项损失的构造

**主旨**：任务损失之外再加三项正则，声称把 Mapping Theorem 的假设「实现」进损失里。

$$\mathcal{L}_{map}=\mathcal{L}_{task}+\lambda_{st}\mathcal{L}_{stab}+\lambda_{sm}\mathcal{L}_{smooth}+\lambda_{al}\mathcal{L}_{align} \tag{26}$$
（p.5），三个 $\lambda$ 均可训练。四项：
- task：交叉熵 $\mathcal{L}_{task}=-\sum_i y_i\log\hat y_i$ (27)（p.6）；
- stability：$\mathcal{L}_{stability}=\mathbb{E}[\|f_{\theta'}(z+\epsilon)-f_{\theta'}(z)\|_2^2]$，$\epsilon\sim\mathcal{N}(0,\sigma^2 I)$ (28)，$f_{\theta'}$ 是经 $M_\phi(z)$ 调制的目标网络。论文称它「实现定理的第一条假设」（即 A1）——但 A1 是**输出对参数**的 Lipschitz，式 (28) 约束的是**输出对 latent 扰动**的稳定性，方向不同，最多是推论性的弱关联；
- smoothness：$\mathcal{L}_{smooth}=\|\nabla_z M_\phi(z)\|_F^2$ (29)，罚**调制部分**的 Jacobian。注意在 Thm 2 的 $M(z)=Bz$ 下 $\nabla_z M=B$ 是常数——该项退化为与 $z$ 无关的常数惩罚，没有训练信号（复现仓罚的是整个映射的 Jacobian，见 B3）；
- alignment：$\mathcal{L}_{alignment}=1-\cos(z, W^m)$ (30)，$W^m$ 是「调制投影层权重的行均值」。批判：$W$ 正交随机初始化时行均值是近似零的噪声向量，与「目标网络的主导权重方向」无关（那是 $W$，不是目标网络的权重）——论文对该项的解释缺乏依据；$\sigma$ 的取值未给。

**批判性评估**：$\lambda$ 可训练但无任何约束（非负、上下界都没有），论文也未报告训练后 $\lambda$ 的值——三项正则是否真的在工作、还是 $\lambda\to 0$ 自我关闭，从论文无法判断（Table 6 消融显示 Full 比纯 task 好 2-4 个点，算是间接证据，但无 λ 轨迹佐证）。

**关键论断**：「可训练系数使映射网络自适应平衡任务性能与正则」(p.5-6)；「stability 项强制 latent 空间的局部 Lipschitz 连续」(p.6)。

### A5 2.4 训练策略：SLVT 与 LWT

**主旨**：两种训练组织——整体单 latent vs 逐层多 latent。

**核心内容**：SLVT（2.4.1, p.6）用一个 latent 生成全部参数；代价是固定映射权重随目标网络增大而涨，「增加系统 RAM 需求」。LWT（2.4.2, p.6）对每层用独立的小 latent（呼应 Fig 2 逐层流形的观察），解决内存问题。硬件自述：Kaggle P100 与 NVIDIA T1000（移动工作站级显卡，侧面印证实验规模小）；MNIST/FMNIST 取自 PyTorch datasets。

**批判性评估**：SLVT 的内存账论文没有算细——$W$ 是 $P\times d$ 矩阵，比目标网络本身大 $d$ 倍量级，「稍微有点内存贵」（结论章原话 slightly memory expensive）是显著低估的表述（结论说 LWT「减内存约 10 倍」也无推导）。

**关键论断**：「目标网络越大，不可训练映射权重越多，RAM 需求越高」(p.6)；「逐层独立 latent 可将内存需求降低约 10 倍」(p.9)。

### A6 3 结果逐小节 + 图表精读

**主旨**：在分类/deepfake/分割/时序/微调五类任务上与自建 baseline 对比，另做三组消融。

**数字照录与逐表档案**（均以 PDF p.7-8 为准；记号：p.6 定义 Ours* = 单 latent 向量训练 SLVT、Ours† = 逐层训练 LWT，Table 7 的 Ours*–WM = 去掉调制的变体）：

- **Table 1（p.7）图像分类 MNIST/FMNIST**：CNN1（537,994 参数）99.32%/92.89%；Ours* 1024→98.78%/93.02%（FMNIST 反超，正文称 525×）、Ours* 2072→99.56%/93.91%（双超，正文称 260×）、Ours† 4078→99.67%/94.83%；CNN2（108,618）98.69%/90.40%；Ours* 1024→97.88%/89.49%、Ours* 2048→98.66%/91.88%、Ours† 1872→98.98%/92.84%、Ours† 2688→99.18%/93.35%。FMNIST 上 CNN1 训练 99.10%→测试 92.89%（跌 6.2 个点），映射网络 2072 参数只跌 1.8%——论文以此主张抗过拟合。
- **Table 2（p.7）Deepfake（Celeb-DF / FF++）**：CNN1 83.13%/82.44% → Ours* 2048 88.88%/85.23%（+5.75/+2.79）；CNN2 79.03%/79.85% → Ours* 2048 85.90%/84.09%（+6.87/+4.24）；Ours† 最高 89.98%/88.05%。
- **Table 3（p.7）Cityscapes 分割**：CNN3（1,734,803）pixel acc 93.21%/loss 0.1506/mIoU 0.4957；Ours* 8192→97.92%/0.1233/**0.4623**；Ours† 9126→97.56%/0.1002/0.4823。正文称 211× 且「maintaining almost same performance」。
- **Table 4（p.7）LSTM 空气污染时序**（数据集「见补充材料」）：LSTM 12,961 参数 MSE 0.0035；Ours* 64→0.0019；Ours* 2048→0.00061。
- **Table 5（p.7）ResNet50 微调（Celeb-DF/FF++）**：25M 全层 95.23%/91.78% vs Ours* 2048 95.10%/91.02%（−0.13/−0.76）；17M（L-4, FC）91.11%/88.03% vs Ours* 1024 92.10%/89.23%（+0.99/+1.20）。
- **Table 6（p.8）Mapping Loss 消融（FMNIST）**：task-only → Full：Ours* 1024 87.79→89.49（+1.7）；Ours* 2048 87.88→91.88（**+4.0**）；Ours† 1872 89.11→92.84（+3.7）；Ours† 2688 91.11→94.08（+2.97）。
- **Table 7（p.8，表题 Robustness Study）**：CNN2 108,618→98.69%/90.40%；Full DNN 6,753,104→97.12%/90.11%（latent 不可训练、映射权重可训练）；Ours*–WM（无调制）1024/2048→95.62%/96.55% 与 86.51%/87.66%；Ours* 1024/2048→97.88%/98.66% 与 89.49%/91.88%；LV+WMAP 2048/4096→97.90%/98.48% 与 89.30%/91.93%；LV+FullDNN 543,095（=5×108,618+5）/1,629,285（=15×108,618+15）→96.16%/97.60% 与 90.11%/90.67%。
- **Table 8（p.8，表题 Imapct——拼写误）**：90% 非结构化剪枝 + rank-16 LRD 的叠加实验：CNN2+LRD 35,914→98.12%/89.67%；CNN2+Prune 10,862（=0.1×108,618）→95.87%/87.91%；Ours* 2048→98.66%/91.88%，+LRD 1456→97.80%/90.67%，+Prune 2048→95.93%/88.70%；Ours† 2688→**99.28%/94.08**，+LRD 2688→98.81%/93.55%，+Prune 2688→97.15%/91.79%。

**图表精读**（以 PDF 页为准。Fig 1-5 的图形本体由主会话验收时目验 PDF p.1/2/4/5/6 页图确认，与下列转述一致；子代理会话的 Read 只回传 CDN 链接，下列转述由图注+文本层交叉核对而来，见 C5）：：
- **Figure 1（p.1）**：一张领域分类学示意图——横轴 Internal/External Reduction、纵轴 Inference/Training Focused，把 Pruning/Quantization/Lottery Ticket/QAT/LRD/HyperNetworks/HyperNEAT 与「Ours」「Ours+LRD+Pruning」摆进坐标系，并标注「直接或间接处理参数空间流形存在性」的两条图例。它是定位声明，不含实验数据。目验补充（p.1 页图）：图例两类——椭圆「Directly or Indirectly deals with existence of Manifolds in Parameter Space」、色带「Utilizes the Manifolds to improve training or Inference」；色带自上而下为 Post / During / No Training of Target Network，左侧另标 Not Trained / Target Network is Trained；「Ours」在图中出现两次——During Training（从头训练的 SLVT/LWT）与 No Training（微调模式，与 Ours+LRD、Ours+LRD+Pruning 同区）各一；最右侧独立椭圆「Only Manifolds Existence」收 MeIDOL [16] 与 TinyLM [10]。
- **Figure 2（p.2）**：MNIST 小 CNN 逐层参数快照的 (a) PCA 与 (b) t-SNE 投影；正文描述各层占据「分明的平滑低维区域」、轨迹近线性（PCA）/非线性（t-SNE），作为 Weight–Manifold Hypothesis 的实证。
- **Figure 3（p.4）**：总体架构框图——Trainable Latent Vector → Mapping → Large Network → $\hat y$，标注「可训练参数仅 latent」（图下注释「x is trainable parameter to optimize $\mathcal L$ and output $\hat y$」把 $z$ 写成了 $x$——目验页图）。
- **Figure 4（p.5）**：epoch $p\to p+1$ 的流程示意：latent 更新后重新 map 到主网络权重、计算损失、只更新 $z$；权重矩阵的中间行以「⋯」省略号占位（目验页图）。
- **Figure 5（p.6）**：(a) SLVT 单 latent 全网络；(b) LWT 逐层独立 latent。

**逐小节批判**：①分割任务「almost same performance」名不副实——mIoU 0.4623 vs 0.4957 是明确下降（相对 −6.7%），pixel accuracy 对类不平衡不敏感、单独引用它做「97.92% > 93.21%」的对比是择优口径；②deepfake 上 2048 参数反超 537,994 参数直接训练基线 5.7-6.9 个点，反常——更可能的解释是基线欠训练/过拟合，但论文未给基线训练协议（帧级/视频级、划分、epoch）无从排查；③LSTM 表 64 参数 MSE 好于 12,961 参数基线 5.7 倍，数据集不明（未具名、称见补充材料），无法评估任务是否退化到接近常数预测即可赢；④（验收更正）「using L = 250. Variation of results with varying L is shown in appendix.」是 §3.3 末句的跨页尾巴：p.7 末「Moreover, layer wise training surpasses both … while achieving competitive accuracy 95.10% and 91.02%」一句延续到 p.8 左栏正文首行，其下一行即 §3.4 标题，Table 6-8 浮动在页顶。初稿据文本层抽取顺序判为「悬空/排版错位」，主会话目验 PDF p.8 页图后撤回。

**关键论断**：「2072 参数即超越 CNN1，260× 缩减；FMNIST 上 1024 参数超越 CNN1，525× 缩减」(p.6-7)；「FMNIST 上基线训练精度 99.10%、测试跌到 92.89%，而映射网络的这一跌幅只有 1.8%」(p.7；「6.2 个点」是本卡由 99.10−92.89 相减所得，论文未直接写出)。

### A7 批判性问题六条

**1.「99.5%、约 500×」是哪个实验、怎么算的？其他实验压缩比是多少？**
摘要的「99.5%, i.e., around 500×」两口径不自洽：参数减少 99.5% 对应 200×，500× 对应减少 99.8%（p.1）。正文可考的最佳组合是 FMNIST：CNN1 537,994 参数 vs Ours* 1024 参数 = **99.81%、525×**（p.6-7 原话「525× reduction」）——摘要把 99.5% 与 500× 两个四舍五入拼在了一起。其余实验的压缩比：MNIST/CNN1 2072 → 260×（p.6）；CNN2 2048 → 53×；分割 8192/1,734,803 → 211×（p.7）；LSTM 64/12,961 → 202×；微调 2048 vs 25M → 12,207×（论文未宣传）。结论章口径「200× to 500×」(p.8) 与上述范围一致。分母一律是**目标网络总参数 P**（baseline 的参数量），不是含映射网络的总参数。

**2. 参数量口径是否公平：固定映射矩阵 W 要不要存、多大规模？「可训练少」与「模型体积小」是不是一回事？**
论文从未把 $W$ 计入任何参数口径，也从未给出 $W$ 的规模。按式 (21) 单层读，$W\in\mathbb{R}^{P\times d}$：CNN1（$P$=537,994）配 $d$=2072 时 $W$ 有约 **11.1 亿个元素（float32 约 4.5 GB，即 4.15 GiB）**；即使 CNN2（$P$=108,618）配 $d$=2048 也有 2.22 亿元素（约 890 MB，即 849 MiB）——复现仓 README 自述的 full checkpoint「~827 MB」与算术吻合（B4；复现的 CNN2 是 105,866 参数，论文那个配置的 checkpoint 无人实测过），旁证这个量级。所以：**训练期**内存/显存是「目标网络 × d 倍」级别，比直接训练目标网络更贵（SLVT 一节自己也承认 RAM 问题）；**推理期**若把 $\hat\theta$ 一次性物化，$W$ 可弃，模型体积回到 $P$，与直接训练的网络相同。结论：「500× reduction in trainable parameters」字面为真，但既不意味着训练省内存（相反，更贵），也不意味着推理模型更小（相同）；它唯一实打实的收益是**优化变量的自由度**与随之的抗过拟合现象。「可训练参数少」≠「模型体积小」，论文在这点上有意无意地模糊。复现仓证明了 $W$ 可由 seed 确定性重建（compact checkpoint 几十 KB），把存储压回 O(1)——但这是复现仓的工程贡献，论文并未主张。

**3. Mapping Theorem 到底保证了什么？推论转可训练性有没有缺口？**
见 A2 的四点展开。一句话总结：**Mapping Theorem 保证的是「存在某个把 θ\* 编码进去的 g 与某个 z\*」（平凡为真、无构造价值）；它不保证固定的随机正交 W 是这样一个 g，更不保证 SGD 找得到 z\***。Theorem 2 本该补这两个缺口，但其详细证明指向一个 v1 中不存在的附录，且其 (2.2) 部分用「标准局部收敛条件」把 SGD 收敛性直接假设掉、(2.1) 部分的可解性前提 $\|r_\theta\|\le\epsilon$ 在 $d\ll P$ 时近乎重述流形假设——存在性到可训练性的转移在本文内**没有完成**。真正支撑「能训」的是实验，不是定理。

**4. 实验规模：数据集多大、重复几次、方差/显著性？「comparable to better」处处成立吗？**
数据集：MNIST/FMNIST（60k/10k，标准）；Celeb-DF、FF++（规模未报、划分未报、帧级/视频级口径未报）；Cityscapes（划分未报）；空气污染时序（未具名，论文称见补充材料）。**所有实验单次运行，全文无 seed、无方差、无置信区间、无显著性检验**。同配置跨表数字漂移本身就是证据：Ours† 2688 的 MNIST/FMNIST 在 Table 1 是 99.18%/93.35%，Table 8 变成 99.28%/94.08%（p.7-8）——同一名义配置相差 0.1-0.7 个点且无解释，说明结果里至少混有运行间噪声。「comparable to better」并非处处成立：分割的 mIoU 更差（0.4623 vs 0.4957，p.7）、25M 全层微调略差（95.10 vs 95.23，p.7）、CNN2 块的 Ours* 1024 在 MNIST 上也差 0.8 个点（97.88 vs 98.69，p.7）。

**5. 有没有和 LoRA 等现成 PEFT 方法比较？没有的话，论文给自己的定位是什么？**
没有。论文引用的低秩文献（[14] Idelbayev & Carreira-Perpinán、[6] Eckart–Young）都是**推理期/训练期压缩**语境，不是 PEFT 微调语境；Fig 1 的分类学里根本没有 LoRA/adapters 的位置；微调实验（Table 5）只与全量微调（25M）和部分层微调（17M）比。而「2048 个可训练参数逼近 25M 全量微调」这个主张，恰恰落在 LoRA/adapter/bitfit 的主场——同量级可训练参数的对比才是公平对比，论文回避了。论文的自我定位是「training-focused 的 meta-parametrization + external reduction」（Fig 1），即与 hypernetwork、intrinsic-dimension 方法（未引 UrSE/LOMO 类工作）同赛道，而非 PEFT 赛道。

**6. 论文自身瑕疵清单（逐条，页锚）**：
- **表题与正文措辞不一致**（验收更正：初稿写「表号引用错位」，不成立）：§3.4 正文「Table 7 presents an ablation study of our Mapping CNN on FashionMNIST dataset」(p.8)——该段逐项讨论的 Full DNN / Ours*–WM / LV+WMAP / LV+FullDNN 正是 Table 7 的行，**表号无误**；对不上的是两处措辞：表题写「Robustness Study of Mapping CNN」而正文称它 ablation study，正文说「on FashionMNIST」而该表同时报 MNIST 与 FMNIST 两列。loss 消融确在 Table 6（表题 Ablation of Mapping Loss on FashionMNIST dataset），§3.5 对它的引用正确。
- **摘要数字不自洽**：99.5% 与 500× 对不上（应分别约 200× 与 99.8%），实际最佳组合是 99.81%/525×（p.1, p.6-7）。
- **CNN2 参数量两处不一致**：表格与 §3.4 用 108,618，§3.1.2 正文写「108612」（Table 1 与 §3.1.2 同在 p.7，§3.4 在 p.8）。
- **同配置跨表漂移**：Ours† 2688 = 99.18%/93.35%（Table 1）vs 99.28%/94.08%（Table 8, p.7-8），无方差说明。
- **正文-表格幅度不符**：§3.5 称「task loss 到 mapping loss 总体提升 2-3%」(p.8)，Table 6 实算 Ours* 2048 行是 +4.0、Ours† 1872 行是 +3.7。
- **附录依赖落空**：Thm 2 证明、CNN1/2/3 架构、完整结果、LSTM 数据集、L 变化曲线五处指向 Appendix/supplementary，v1 无附录 (p.4-8)。
- **（已撤回）§3.6 排版错位**：初稿称「using L = 250…」一句孤立悬在 Table 8 与 §3.4 之间 (p.8)——主会话目验 PDF p.8：它是 §3.3 末句的跨页续行，位于左栏正文首行、下一行即 §3.4 标题；「悬空」只是文本层把页顶浮动表排在正文之前造成的假象，论文排版无误。
- **小疵**：Table 8 表题「Imapct」(p.8)、Fig 1 标签「Lottery Tickit」(p.1)、p.4「neural ntworks's」、Fig 4 权重矩阵用「⋯」省略号占位、画法粗糙 (p.5)。初稿另列「Eq. 26 下标 st/sm/al 与正文不统一」——目验 PDF p.5 页图，式 (26) 的下标就是 stab / smooth / Align，「st/sm/al」是文本层截断造成的假象，已删。

### A8 Conclusion 与总体批判性评估

**主旨**：收束主张——200×-500× 可训练参数缩减、表达力提升、过拟合与训练时间减少；SLVT 内存贵由 LWT 解决；展望扩展到 LLM/LVM。

**批判性评估**：①「reducing training time」全文无一处训练时间数字支撑——每步前向要过 $P\times d$ 的矩阵乘（比直接训练目标网络贵），直觉上单步更慢、收敛步数可能更少，但论文两边都没测；②「increasing expressivity」无实验设计支持（表达力如何度量？）；③扩展到 LLM 的可行性存疑：$W$ 是 $P\times d$，LLM 的 $P\sim10^{9+}$ 时 $W$ 本身不可存储，2.2.6 的「每调制元管 L 个权重」只解决微调场景，从头生成场景的内存墙论文没有答案。总体判断：这是一篇「流形假设 → 固定随机投影 + latent 训练」的有趣工程观察，理论包装（两个定理）在 v1 内不成立或不完整，实验证据单薄且有多处数字漂移；其核心现象（一个 2k 维向量经固定随机投影生成 10 万参数 CNN 能到 97-98%）由复现仓在 MNIST 上独立佐证为真（B 部分），这可能是本文最结实的一条腿。

## B. 复现仓对照（源码级）

> 全部结论为静态阅读所得（未运行任何代码）。代码锚均逐文件打开核实。仓路径 `/usr-data/data2/repos/agent-repos/cxg987/mapping-networks/`，下述锚省略仓根前缀。

### B1 仓画像

- **体量**：24 个受管文件；17 个 .py 按 wc -l 实测共 **1,865 行**（mapnet 714 + scripts 580 + tests 571；任务书所给逐文件字节数与此吻合，但其「共 2,017 行」总数与自身逐文件清单不符，以实测 1,865 为准）。另含 `Mapping Networks.pdf`（6,519,950 B，与精读用 papers/ 副本 `cmp` 逐字节相同）。
- **提交史**：2 个提交——`161ce72`「有熊 Initial commit」与 `995f5ae`「Claude Code Initial commit: Mapping Networks PyTorch implementation with web demo」；时间戳倒挂（父 22:45:53 晚于子 22:34:51，+0800），GitHub API（主会话核实）created_at `2026-07-05T14:45:53Z` / pushed_at `15:02:41Z`——**建仓当天 17 分钟内推完、此后零更新**，结合提交信息可判定为 Claude Code 单会话 AI 辅助开发的产物。2 stars / 0 forks，MIT，非 fork（GitHub API（主会话核实））。
- **开发方式痕迹（客观陈述）**：`.claude/settings.local.json` 的 permissions.allow 白名单记录了开发期实际跑过的命令：`pdfinfo "Mapping Networks.pdf"`、`curl -sL https://arxiv.org/html/2602.19134v1`（抓论文 HTML 版）、torch/pytest/torchvision 版本检查、`pip install *`、`pytest tests/test_targets.py`、`nohup python3 scripts/run_mnist.py --target cnn2 --latent-dim 2048 --epochs 3 --lr 5e-3 --limit-train 10000`（注意是 **lr=5e-3**，与 README 最终结论 lr=1e-2 不同，是早期尝试的痕迹）、`git rev-parse`。`.claude/launch.json` 配了一个 `mapnet-serve` 的启动项（host 127.0.0.1、autoPort）。**无 .github/、无 CI 配置、无任何 yml**——测试从未在 CI 上跑过的记录。
- **测试静态计数**：`grep -c '^def test_'` 逐文件 = checkpoint 5 / data 4 / losses 8 / mapping 9 / serve 3 / targets 4 / train 3，**合计 36**，无 parametrize。README 自相矛盾确认：`README.md:85` 写「36 tests (TDD)」、`README.md:92` 运行注释写「pytest tests/ # 33 tests」——36 为实数，33 是未同步的旧注释。

### B2 「How it maps to the paper」逐行核

README:28-38 对照表逐行判定（「一致」= 论文语义在代码中可指认；「近似」= 实现的是同类机制但有实质偏差；「不符」= README 的说法与论文原文对不上）：

| README 行 | 代码锚 | 论文锚 | 判定 |
|---|---|---|---|
| z（2.2.1）→ `MappingNetwork.latent` | `mapnet/mapping.py:60`（`nn.Parameter`，L58-59 初始化 `randn*0.1`） | p.4 | **一致**（初始化尺度 0.1 是复现自加，论文未写） |
| 固定正交映射权重（2.2.2）→ `W` buffer、`_orthogonal_` | `mapnet/mapping.py:63-65`（`register_buffer`）+ L149-163（QR+符号修正的正交初始化） | p.4「fixed non-trainable orthogonally initialized weights」 | **一致** |
| 仿射调制 ω(z)=ω₀+M(z)（Thm 2, Eq. 20）→ 逐层可训练 gain/bias | `mapnet/mapping.py:82-83`（gain/bias 各 L 维）+ L100（施加处） | Thm 2 p.4；Eq. 20 p.4 | **不符（关键行）**——gain/bias 与 z 无关，既非 Eq. 20 字面形式亦非 Thm 2 的 M(z)=Bz；且 Thm 2 与 Eq. 20 在论文里本是两个互相矛盾的定义，README 把二者并列为依据。详见 B3 |
| 切片+reshape（2.2.3, Eq. 22/23）→ `_split` | `mapnet/mapping.py:107-109` | p.5 | **一致**（偏移表 L70-78） |
| 生成参数前向（2.2.4, Eq. 24）→ `functional_forward` | `mapnet/targets.py:33-34`（`torch.func.functional_call(self, theta, (x,))`） | p.5 | **一致** |
| Mapping Loss（2.3, Eq. 26-30）→ `MappingLoss` 四项+可训练 λ | `mapnet/losses.py:81-95`（组合）、L26-28（softplus 正参数化 λ）、L38-39/L41-51/L53-71/L73-78（四项） | p.5-6 | **近似**——四项齐、λ 可训练 ✓；但各项尺度口径被改（均值化）、smoothness 罚的对象从 $M_\phi$ 换成整个映射（B3）；softplus 正参数化是复现自加 |
| SLVT（2.4.1）→ `SLVTTrainer` | `mapnet/train.py:13-67` | p.6 | **一致** |
| LRD/pruning（2.2.5）未实现 | grep 全仓零命中（仅 README 自述） | p.5 | **一致**（如实声明未实现） |
| LWT（2.4.2）未实现 | 同上零命中 | p.6 | **一致**（如实声明） |

判定分布（对照表共 9 行）：一致 7 / 近似 1 / 不符 1（最重的调制行）。

### B3 两处「忠实但修正」的设计决策（重点）

**修正一：调制必须是向量映射，不能是标量广播。**

*回论文原文*。Eq. 20（p.4，layout 层核对无歧义）：$w_{ij}\leftarrow w_{ij}+\alpha z_i,\ \forall j=1,\dots,P$；Eq. 21（p.5）：$\hat\theta=\sigma(W\cdot z+b)$。Theorem 2（p.4）：$M:\mathbb{R}^d\to\mathbb{R}^W$ 是 $C^2$ 调制，「$M(z)=Bz$ for our case 2.2.2」，$\omega(z)=\omega_0+M(z)$。

*README 解读是否成立*：**成立，且我可以补全证明**。按 Eq. 21 单层读，$W\in\mathbb{R}^{P\times d}$，$w_{ij}$ 是第 $j$ 个输出对第 $i$ 个 latent 元的权重。Eq. 20 对固定 $i$ 的**所有** $j$ 同加 $\alpha z_i$，即 $W$ 的第 $i$ 列整体加常数。于是
$$W'z=Wz+\alpha\Big(\sum_{i=1}^{d}z_i^2\Big)\mathbf{1}=Wz+\alpha\|z\|^2\mathbf{1}$$
——调制项 $\alpha\|z\|^2$ 与输出维 $j$ 完全无关，是**全体 $P$ 个输出共享的直流偏置**。README 说它「drowns the real per-output signal $Wz$」的机制也说得通：该偏置经逐元素激活 $\sigma$（sigmoid/tanh 类）后是全局平移；训练中 $\|z\|^2$ 增大时平移把所有 $\hat\theta$ 推向饱和区、激活导数趋零，梯度枯竭，「训不动」与该机制一致。复现仓还把这个坍缩固化成了回归测试 `tests/test_mapping.py:92-104`（零均值 guard，注释点名「a degenerate DC-offset modulation」）。唯一需要补的边界：若映射网络是**多层**的，Eq. 20 施加在第 1 层的偏置经非线性传播不再坍缩为全局 DC——但论文 Eq. 21 只给出单层形式、且通篇只描述单一正交 $W$，按「论文公式的字面实现」就只有单层可做，故该解读对论文给出的全部信息成立。README 说「Theorem 2 defines modulation as $M(z)=Bz$」也**属实**（p.4 原文如此）。这暴露的是论文自身的裂缝：**Eq. 20（字面退化为共享偏置）与 Thm 2（$M(z)=Bz$ 逐权重线性响应）是两种不同的调制，论文从未调和**；复现选择向 Thm 2 的方向靠。

*复现实际做的修正*：`mapnet/mapping.py:87-102`——逐层取正交投影块 $(Wz)_l$，除以块内 std 归一（L99），再乘 `target_std[k] * gain[k]` 加 `bias[k]`（L100，He 式 fan-in 目标 std 在 L139-146 预计算）。数学形式：
$$\hat\theta_l=g_l\,s_l\cdot\frac{(Wz)_l}{\mathrm{std}\big((Wz)_l\big)}+b_l,\qquad g_l,b_l\in\mathbb{R}\ \text{（逐层标量，可训练，与 }z\text{ 无关）}$$
与 Thm 2 的 $\hat\theta=\sigma((\omega_0+Bz)\,z+b)$ 对比：Thm 2 的调制作用于**映射权重**、经 $z$ 二次项 $Bz\cdot z$ 进入输出；复现的调制作用于**输出的逐层一阶统计量**（scale/shift），$z$ 依赖仅剩固定线性投影 $Wz$ 与 std 归一（$z$ 的二次型）——**两者不等价**，复现版比 Thm 2 版更受限（无 $z\otimes z$ 项，调制自由度只有每层 2 个标量）。另注意：论文 Eq. 21 的激活在复现中默认是 identity（`mapnet/mapping.py:43` `activation="identity"`、L166-169 激活表），即复现的 $g$ 除 std 归一外近似**线性**——与论文 Introduction「non-linear map $g$」的主张（p.2）也不一致。还有一处呼应：论文 Eq. 20 的 $\alpha$ 在复现里只存不用（`mapnet/mapping.py:42,84` 存储、`project_from` 无引用；`scripts/run_mnist.py:35,59` 仅透传），CLI 留着 `--alpha` 纯为 API 兼容。

*判定：修笔误还是换方法？* **两种成分都有，且 README 的标注有粉饰**。就「论文公式字面不可训」而言，复现的批判成立、修正在工程上必要且被回归测试固化；但它实现的既不是 Eq. 20 也不是 Thm 2 的 $M(z)=Bz$，而是一个**更简单的第三种机制**（固定投影 + z 无关的逐层仿射标定 + 单位 std 归一）。说「忠实但修正」公允的前提是把第三种机制如实命名；README 对照表里「(Thm 2, Eq. 20)」的并列写法把论文内两个互相矛盾的定义当成同一机制的依据，掩盖了「这其实是复现自己发明的形式」这一事实。我的判断：**核心框架（固定正交投影 + latent + 逐层切片）忠实；调制机制实质被替换**——若论文作者实际实现按 Thm 2 走，复现与其不等价；若按 Eq. 20 走，则论文自己宣称的 2-4% 调制增益（Table 7 的 Ours* vs Ours*–WM，p.8）不可能来自一个共享标量偏置，说明论文的实际实现另有未写出的细节。

**修正二：正则项必须对 P 无关地保持 O(1)。**

*论文原文*：Eq. 29（p.6）$\mathcal{L}_{smooth}=\|\nabla_z M_\phi(z)\|_F^2$——Frobenius 范数**平方**（对 $P\times d$ 级 Jacobian 求和），量级 $O(P)$；Eq. 28 stability 是期望下的 $\ell_2$ 范数平方（未写明对 batch/输出的归约口径）；Eq. 26 的 $\lambda$ 未给初值。论文未讨论任何尺度问题。

*复现的改法与代价*：`mapnet/losses.py:70` `jv.pow(2).mean()`——把 $\|\cdot\|_F^2$ 换成**逐元素均值**，即原式的 $1/P$ 缩放（$P\approx1.06\times10^5$）；stability 同样 `.pow(2).mean()`（L51）。优化目标从 $\lambda\cdot O(P)$ 变为 $\lambda\cdot O(1)$：等价于把有效 $\lambda$ 缩小 $P$ 倍。这不是中性重参数化——由于 $\lambda$ 初值定为 0.01（L21-25，softplus 正参数化），复现的有效正则强度比「论文字面 + 同 λ」弱五个数量级。但因为论文没给 λ 初值，**无法判定复现偏离了作者的实际设置**；只能确定复现保证了正则与 task loss 同量级（并由 `tests/test_losses.py:68-84` 的防塌陷 guard 固化：初始化时各加权正则 ≤ 5×task）。附带发现：复现的 smoothness 罚的是整个映射 $\partial\hat\theta/\partial z$ 的 Jacobian（L53-71），而 Eq. 29 罚的是**仅调制** $M_\phi$ 的 Jacobian——在 Thm 2 的 $M(z)=Bz$ 下后者是常数 $B$（零训练信号）；复现版在 identity 激活下 Jacobian 主体是固定的 $W$ 的逐层重标定，同样近似常数（$\propto d/P$）。**两边这个正则实际都接近摆设**——README 自己的消融（正则总共只值 ~2 个点）与此一致。

*Hutchinson JVP 的写法核验（静态）*：`mapnet/losses.py:64-71`。恒等式 $\|J\|_F^2=\mathbb{E}_{v\sim\mathcal{N}(0,I)}\|Jv\|^2$ 数学上成立；实现用 `torch.func.jvp(mn.project_from, (z,), (v,))`（L66）——primals/tangents 双元组的 forward-mode JVP 是 `torch.func.jvp` 的正确接口用法，不物化 $P\times d$ Jacobian、$O(P)$ 内存、可微；`n_probes=1` 默认单探针，无偏但方差大（复现未暴露调大的入口，`MappingLoss.__init__` 无此参数，`smoothness_loss` 有 `n_probes` 形参但调用方 `forward` L85 未传）。**静态判断：写法正确**。

### B4 实现清单与关键代码段

**已实现**：SLVT 全链（latent→固定正交投影→逐层仿射→切片 reshape→functional_call 前向→四项损失→Adam 只更新 mapping+λ）；CNN1/CNN2 两个目标网络（`mapnet/targets.py:42-78`）；双格式 checkpoint 与在线推理；web demo；torchvision-free IDX 数据加载。
**未实现**：LWT（逐层 latent）、LRD、pruning/quantization、微调模式（Eq. 25）、CNN3/U-Net、LSTM 目标、FMNIST 之外的所有论文实验（Celeb-DF/FF++/Cityscapes/空气污染/ResNet50）。

逐文件：
- **mapping.py**：latent 初始化 `randn*0.1`（L58-59）；$W$ 生成 = `torch.empty(P,d)` → `_orthogonal_`（QR + `diag(r).sign()` 符号修正保证确定性，L149-163）→ `register_buffer`（L65）——固定、不进 optimizer；切片偏移表 + He 目标 std 预计算（L69-78）；`project_from` 见 B3；`modulated_weight_rowmean`（L119-125）= `W.mean(dim=0)*gain.mean()` 供 alignment 用（见 B3 修正二之外的第三处偏差：对正交 $W$，列均值是 $O(1/\sqrt P)$ 的近零噪声向量，乘正标量不改方向，此项实际是「与一个随机固定方向对齐」）。
- **losses.py**：见 B3；另 stability 用单样本 MC（L48 一个 $\epsilon$）、每次前向重算一遍 $\theta$（L44，轻微浪费）；σ 默认 0.1（L21）而 `run_mnist.py:60` 传 `sigma=0.05`——两处不一致但均为复现自定，论文未给 σ。
- **targets.py**：目标网络声明为普通 `nn.Module` + `freeze()`（L36-39 全部 `requires_grad_(False)`），前向经 `functional_call` 注入外部参数（L33-34）；`param_spec` 给出 (name, shape) 有序表（L20-22）。CNN2 手算参数量：conv1 160 + conv2 4,640 + fc1 100,416 + fc2 650 = **105,866**，与 README 一致（论文的 CNN2 是 108,618——**复现的 CNN2 不是论文的 CNN2**，论文架构细节在缺席的附录里，无法对齐，复现自建了同量级 LeNet 变体）。`targets.py:43` docstring 称 CNN1「~0.5M params」，实算 421,642（≈0.42M），注释偏大。
- **train.py**：`SLVTTrainer` 收集 mapping 参数 + loss 的 λ 一起喂 Adam（L20-22），目标网络参数绝不入 optimizer；L5 docstring 写「latent + alpha」——alpha 并非可训练参数，文档漂移。
- **checkpoint.py**：full = 整个 state_dict 含 `W` buffer（L89-90）；compact 仅 learned 参数 + meta（L92-98），`seed=None` 时拒绝保存 compact（L92-97，并有测试 `tests/test_checkpoint.py:74-82` 固化）；加载时 `_rebuild_mapping` 用 seed 重建 $W$ 再拷回 learned（L104-139）。**compact 的 seed 重建可靠性（静态判断）**：$W$ 在 CPU 上由 `torch.Generator().manual_seed(seed)` 驱动 `randn`+QR 生成（mapping.py:55,63-64），同版本同 seed 跨机器可复现；但 **PyTorch 不保证 RNG 流跨版本一致**，requirements 只钉 `torch>=2.2`（requirements.txt）无上界，跨大版本加载 compact checkpoint 可能得到不同 $W$——「numerically identical」承诺（README:111；`mapnet/checkpoint.py:18` 的原话是 bit-for-bit）只在同版本内成立。full 格式无此问题。`load_checkpoint` 用 `weights_only=False`（L125）：加载不可信 .pt 文件可执行任意代码（pickle 反序列化），demo 语境可接受，生产不可。
- **827 MB 的口径核对**：$P\times d\times4=105{,}866\times2{,}048\times4=867{,}254{,}272$ B $=827.1$ MiB——README:108 的「~827 MB」实为 MiB 口径，数字自洽 ✓（初稿乘积抄错为 867,230,720，主会话复算更正）。

### B5 README 自述结果的证据形态

**仓内无任何可复核证据**：`find` 全仓无 .pt/.log/.png/结果文件（checkpoints/ 被 .gitignore 排除、从未提交）；无 CI（无 .github）；GitHub 侧无 release 信息。README 的 97.2%、epoch 轨迹 90.9→94.7→96.1→97.2、lr 消融、单批过拟合 100% 全部**仅 README 自述**。间接旁证三条（均静态）：①`.claude/settings.local.json` 记录过 nohup 训练命令（但参数 lr=5e-3/10k 子集，与 README 宣称的 lr=1e-2/全量轨迹不完全同参，只能证明训过、不能证明那个轨迹）；②`tests/test_mapping.py:119-138` 的 400 步单批过拟合测试（acc>0.9）是写入测试套件的数值性证据（若测试通过则「映射有容量拟合计」成立）；③README 自述与 .claude 痕迹的叙事互相咬合（lr 试错过程有 allow 列表痕迹）。**数字自洽性核验**：P=105,866（手算 ✓）；可训练 2,067 = latent 2048 + gain 8 + bias 8 + λ 3（`train.py:24-27` 的计数口径含 λ，✓）；105,866/2,067=51.2≈51× ✓；latent-dim 2048 时可训练参数即上述 2,067 ✓。自洽。与论文对照：论文 CNN2/2048 是 98.66%（MNIST），复现 97.2% 且自称「仍在爬升」——复现**低于**论文约 1.5 个点，未宣称追平，态度诚实。

### B6 服务与推理入口

- **serve.py**（377 行）：纯 stdlib `ThreadingHTTPServer` + 内嵌单页前端（画板/上传，浏览器端做 resize/灰度/反色，L213-229）；`POST /predict` 校验 pixels 必须是长度 784 的 list（L314-317），**不校验数值范围/NaN**（超出 [0,1] 或 NaN 会静默进入推理）；推理经 `_LOCK` 串行化（L40,335-336）；缺 checkpoint 时干净退出并给出训练命令提示（L355-358）；默认绑定 127.0.0.1（L348）。作为 demo 合格；无鉴权、无速率限制，不该暴露公网。
- **infer_mnist.py**：checkpoint 双格式自动识别；`--compare` 做全张量最大差 + 全测试集预测一致性校验（L69-86，验证 full≡compact 的正确姿势）；`--demo` 给逐图延迟。接口干净。

### B7 测试静态评价（不运行）

**覆盖面**（36 个测试）：目标网络契约 4（spec 有序、计数、注入参数驱动前向且确实改变输出 `tests/test_targets.py:46-56`——这条防了「functional_call 没接对」的致命错）；映射核心 9（生成结果的键-形状契约、W 是 buffer 非参数、可训练量 ≤4d+10、改 latent 必改输出、梯度只到 latent、生成参数非叶子节点、零均值 guard、尺度 guard、400 步单批过拟合）；损失 8（CE 等价、λ 可训练且为正、σ=0 时 stability 恒 0、σ>0 时为正、smoothness 非负且有限、alignment 落在单位区间、init 时正则不主导 task 的防塌陷 guard、总损失可微）；checkpoint 5（full/compact 往返、两格式逐张量 allclose、无 seed 拒绝 compact、推理路径=训练路径）；数据 4（IDX 双向、gzip、归一化范围）；serve 3（无 socket 的契约测试：预处理与训练管线逐位一致 `tests/test_serve.py:55-66`、非 784 长度抛错）；训练 3（目标参数逐位不变、单批 40 步损失下降、可训练计数 <P/10）。
**数值性测试真实存在**（allclose、范围断言、400/40 步训练断言），不是只测形状；未发现恒真断言。
**弱点**：①`tests/test_losses.py:52-57` 名为 `test_smoothness_loss_is_jacobian_frobenius_norm`，实际只断言 ≥0 且有限——**Hutchinson 估计从未与显式 Jacobian 对账**，名字宣称的保证未验证（latent_dim=8 时显式算 Jacobian 完全可行，是明显的漏测）；②stability 只有符号性测试，无数值正确性测试；③alignment 无任何语义验证；④`tests/test_serve.py:33-38` 依赖 MNIST 下载（网络进测试，离线跑不了）；⑤全部单 seed、无 parametrize；⑥无任何端到端训练精度测试（97.2% 不可测——对 36 个单测的仓合理，但要明说）。

### B8 复现质量总评

**能训吗（静态判断）**：证据链 = README 轨迹自述 + .claude allow 列表的实际训练命令痕迹 + 400 步单批过拟合测试 + 防塌陷回归测试，四者咬合且无矛盾——「能训到 ~97%」可信度高，但**本审计未运行、无法独立确认数字**。
**可信度分层**：工程质量可信（结构清晰、契约测试密度高、双格式 checkpoint 设计聪明、坍缩根因有数学论证+回归固化）；「复现论文」的宣称要打折——目标网络不是论文的 CNN2（架构无从对齐）、调制机制实质被替换成正交投影+逐层仿射（B3）、只覆盖 5 个任务里的 1 个（MNIST 分类）、精度低于论文 1.5 个点。
**与论文的差距清单**：无 LWT/LRD/pruning/微调/LSTM/分割/deepfake；Eq. 20 的 α 无计算角色；激活默认 identity（论文自称 non-linear）。
**适合谁**：想理解「latent→固定投影→生成权重」这条概念、想在 MNIST 上 30 分钟摸一遍全链路（含 web demo）的工程师；**不适合**当作论文数字的独立验证，也不适合直接当生产库（正则近摆设、跨版本 compact 兼容无保证、加载 .pt 无安全防线）。
**一句话结论**：一个诚实、自洽、工程上干净的「论文精神复现」——它证明的核心命题是「固定随机投影 + 2k 维 latent 能生成 10 万参数 CNN 并训到 97%」，这比论文的定理更接近该方法真正值得知道的事实；但它没有、也无法验证论文的宣称本身。

## C. 定位与启示

### C1 方法谱系与相邻方法

论文自我定位（Fig 1, p.1）：External Reduction × Training Focused 象限——与 HyperNetworks（[13] Ha et al. 2017，论文自引）同侧但「不联合训练目标网络」；与 pruning/lottery/LRD（Internal Reduction × Inference Focused）对立。这个定位有一半是对的：它确实把可训练参数从目标网络内部挪到了外部。

放进更大的谱系（以下为一般性知识，未联网核实）：
- **Hypernetwork / 生成权重**：Ha et al. 2017 起一系，用一个小网络生成目标网络权重，典型用于条件化/任务嵌入；Mapping Networks 是其「生成器冻结为随机正交阵、只留 latent」的极简退化版。
- **随机子空间/内蕴维数训练**：Li et al. 2018《Measuring the intrinsic dimension of objective landscapes》（即本文引文 [16]，但被当作流形证据引而非方法先例）——「$\theta=\theta_0+Wz$、$W$ 固定随机、只优化 $z$」正是其坐标系优化。**复现仓的实现（identity 激活 + 逐层仿射）本质上就是随机子空间训练 + 逐层重参数化**——复现工作无意间揭示了：剥掉论文的调制叙事后，方法内核落在已有方法谱系里。这也解释了它为什么能 work：MNIST 级任务的内蕴维数本来就在几百到几千量级。
- **与 LoRA 的本质差异**：LoRA 把可训练参数放进目标网络内部（低秩增量 $\Delta W=BA$ 逐层注入），推理时可合并、结构不变；Mapping Networks 把可训练参数全部移到外部生成器。两者都冻结目标网络，但自由度的「地址」不同——LoRA 的自由度是逐层分布的低秩子空间，Mapping 的是全局共享的一个 d 维随机子空间。

### C2 与 PEFT 的对照表

| 方法 | 可训练参数位置 | 推理时是否多出模块 | 额外存储（相对全量微调） | 需要冻结目标网络 |
|---|---|---|---|---|
| Full fine-tuning | 目标网络全部 | 无 | 基准 | 否 |
| LoRA | 目标网络内部（逐层低秩 $BA$） | 否（可合并进 $W$） | 每层 $r(m{+}n)$，小 | 是 |
| Adapter | 目标网络内部（层间插入小模块） | 是（插入模块常驻） | 小，但增加推理延迟 | 是 |
| BitFit | 目标网络内部（仅 bias） | 否 | 极小 | 是 |
| Hypernetwork | 外部生成器（联合训练） | 视设计（可一次性生成后弃） | 生成器本身大小 | 通常否（联合训练） |
| **Mapping Networks（本文）** | **外部 latent（d 维）+ 逐层标量** | **否（$\hat\theta$ 物化后即普通网络）** | **推理期 0 额外；训练期 $W$ 反而 +$P{\cdot}d$（或以 seed 重建压到 O(1)，复现仓贡献）** | **是** |

一行结论：在「推理零开销、可合并」这维上它与 LoRA 打平；在「训练期内存」这维上它**倒挂**（比直接训练贵 $d$ 倍）；它换到的是全局一个 latent 的极致自由度压缩与（论文宣称的）抗过拟合。

### C3 对 Agent 方法论的意义（D1-D14 触及维度）

按 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md` 的 D1-D14 过滤，本文+复现仓真正触及的维度：

- **D2 模型推理（弱触及）**：动机（更少可训练参数、端侧友好）与 D2 的「模型档位/推理预算」同向，但它是模型训练技术而非 agent 推理技术；对 agent 方法论的直接可移植项=0，间接项是「小模型低成本适配」的工具箱又多一件（证据弱，见下）。
- **D13 部署运维（弱-中触及，来自复现仓而非论文）**：compact checkpoint（几十 KB + seed 重建 827 MB 权重）是「部署物件尺寸 vs 重建计算」权衡的干净示例；但训练期内存墙与跨版本 RNG 兼容问题（B4）说明这类技巧的运维边界——正贴合 D13「重试/熔断/可观测」的审计意识：demo 级 serve.py 恰好什么都没有。
- **D12 框架选择（弱触及）**：复现仓的零依赖选择（torch-only + stdlib http.server，requirements 仅 2 行）是「自研最小 harness vs 框架」的一个微型样本：换来零依赖审计面，付出零重试/零指标/零并发安全——与书籍证据「框架对比」维度的取舍逻辑一致。
- **D10 开发流程（中触及，正面样本）**：复现仓是「单会话 AI 辅助开发 + TDD + 根因回归固化」的小型实例——两个 bug（DC 偏置塌缩、正则淹没 task）各自留下了带注释的回归测试（`tests/test_mapping.py:92-104`、`tests/test_losses.py:68-84`），`.claude/` 白名单留下可审计的命令痕迹。这与 D10 审计问题「验证工程？测试纪律？」的推荐方向（验证前置）吻合，可作为「AI 单会话开发也能留下验证资产」的案例引用。
- **证据强度总评（如实）**：单篇未评审预印本（v1 附录缺席、定理未证毕、数字漂移）+ 一个 2★ 个人仓（当天完成、零 CI、结果仅 README 自述、对论文公式做了实质修正）——结论只能到「**值得关注的概念与一个干净的 MNIST 概念验证**」，到不了「可采用的方法」。对任何想把它搬进生产 agent 栈的提议，应回答：训练期内存墙（$P\times d$）在大模型上是否可承受——论文自己的 LWT 方案也未解决从头生成场景。

### C4 与本战役其他线的连接

- **端侧小模型 / MiniMind 手写 LoRA**（战役内既有线，基于任务书语境的一般性对照，未联网核实）：Mapping Networks 的微调模式（Eq. 25，每个 $o_i$ 管 $L$ 个权重）与 LoRA 同属「少量自由度调制大量权重」，但机制不同——LoRA 是逐层低秩双因子（乘性、可合并），Eq. 25 是块共享加性标量（不可合并、易坍缩到常数调制）。复现仓未实现微调模式，两条线无可比实现；C2 表是当前最诚实的对照。若后续要做「端侧小模型低成本适配」实验，复现仓的 MNIST 全链（~2k 参数训到 97%）可作 LoRA 之外的对照臂，成本低（MX250 可跑）。
- **speech-asr 端侧语音栈选型线**：仅一处弱连接——compact checkpoint 的「KB 级分发 + 端上重建」分发思路对端侧模型下发热更新有参考价值；但 827 MB 重建的 RAM 峰值与训练期内存墙使其不适合端侧训练/适配场景。除此之外**暂无直接连接**。

### C5 未覆盖清单

1. **PDF 图形本体未目验**：本会话的 Read 工具对 PDF/图片只回传 CDN 链接、图像内容未进入上下文（未调用任何识图 API，遵守「不调用外部大模型 API」纪律）；公式与表格数字已用文本层 + `pdftotext -layout` 双通道独立抽取交叉核对（两通道全量一致后才引用），但 Fig 1 的连线布局、Fig 2 的散点形态只能依据图注与正文描述转述，标注为二手。**验收补记**：主会话的 Read 可直接回传页图，已目验 PDF p.1 / 2 / 4 / 5 / 6 / 8 六页——Fig 1-5 与正文转述一致，本条关闭；目验同时发现并更正了三处文本层假象（§3.3 跨页句「悬空」、Eq. 26 下标「截断」、Fig 4 占位符形态）。
2. **论文 Appendix / supplementary 全部不可核实**（v1 不存在）：Theorem 2 证明、CNN1/2/3 架构、完整结果、LSTM 数据集、L 变化曲线、训练超参。
3. **复现仓未运行**：97.2% 等结果、36 个测试的通过情况、full≡compact 的实测等价性均未经本审计独立验证，全部标注「静态判断」。
4. 复现作者（cxg987）背景、2 stars 构成、GitHub issues——未查（不联网）。
5. git 时间戳倒挂（父提交晚于子提交）的确切成因（amend/时钟）未深究，仅记录现象。
6. 外部事实：LoRA 2026 现状、hypernetwork 最新进展、Li et al. 2018 与本方法关系的先行文献判定——均标注「一般性知识，未联网核实」。
7. 网络调用披露：本审计过程中**未发起任何网络请求**（Read 工具对 PDF/PNG 的 CDN 上传是 harness 侧行为，未被本审计消费；未用任何 URL）；本地仅运行 pdftotext/pdftoppm/cmp/grep/sed 等只读文本工具与 git log 查询。

---

## 验收记录（主会话 glm-5.4，2026-11-26 22:46）

**结论：验收通过，带 12 项更正（其中 3 项是撤回/降级对论文的「瑕疵」判定）。** 写手子代理（glm-5.3，别名 `fable`）20:33 开工、21:03 撞 1308 五小时墙，死在压缩阶段：文件本体已完整（A0-A8 / B1-B8 / C1-C5 无缺节、无半截句），回执随进程丢失，篇幅度量与终验由主会话代做。

**篇幅**（去锚正文：不计空格、去围栏代码块；更正前实测）：A 14,118 / B 10,399 / C 3,396，合计约 27.9k；任务书口径 A 6,000-9,000 / B 4,000-6,000 / C 1,500-3,000，A、B 分别超约 57%、73%。逐节读查未发现注水或重复段：超长来自任务书自身要求（Table 1-8 逐表建档、六条批判问题逐条带数字、两处修正的完整推导）。压缩须再派一轮并会削掉已核实的数字——**按现状收**，下游按节引用。

**核验范围**（全部回原文/源码对账，非抽验）：
- 页锚：全文 80 余处页码引用逐条对文本层 `<!-- p.N -->` 分页（涉及 p.1-9），发现 1 处页码偏差（已改）；Table 1-8 逐格数字、表题/图注引文无误；参考文献 [1][5][6][7][9][10]-[14][16][18][19] 的作者/年份与卡片所述一致。
- 代码锚：70 余处源码行号锚（mapping.py / losses.py / targets.py / train.py / checkpoint.py / scripts / tests）逐条打开核对，全部命中；测试计数 36（checkpoint 5 / data 4 / losses 8 / mapping 9 / serve 3 / targets 4 / train 3，无 parametrize）与 README:85「36」/ :92「33」的矛盾属实；git 两提交时间倒挂属实（author date 互证）。
- 算术：复算 $W$ 的元素数与字节数、各压缩比（525.4 / 259.6 / 53.0 / 211.8 / 202.5 / 12,207）与 99.81%，发现 3 处笔误（见下）。
- 图形本体：主会话目验 PDF p.1 / 2 / 4 / 5 / 6 / 8 六页页图（子代理的 Read 只回传 CDN 链接），Fig 1-5 与卡片转述一致。
- 纪律：扫描子代理 transcript（179 行：Read 23 / Bash 11 / Write 1 / Edit 6）——写入只落在本文；Bash 全为 pdftoppm / pdftotext / cmp / grep / sed / wc 等本地只读工具与 git log；**零网络调用**；原仓 `git status` 干净。PASS。

**更正清单**（均已就地改入正文）：
1. **撤回「§3.6 排版错位」**（A6-④、A7-6）：「using L = 250…」是 §3.3 末句在 p.8 左栏首行的跨页续行，PDF 排版无误。
2. **「表号引用错位」降级为「表题与正文措辞不一致」**（A7-6、A0-⑤）：§3.4 逐项讨论的正是 Table 7 的行，表号无误。
3. **删除「Eq. 26 下标 st/sm/al 不统一」**：式 (26) 的下标就是 stab / smooth / Align。
   ——以上三条归因 **③ 测量工具不准**：文本层按「页顶浮动表先于正文」的顺序抽文本、并截断了公式下标，写手把抽取假象读成了论文瑕疵。教训：**判「论文排版/公式有误」必须看页图；文本层只能证「有」，不能证「无」。**
4. 算术三处：$W$ 的字节数 867,230,720 → **867,254,272 B（827.1 MiB）**；「4.3 GB」→ **4.5 GB（4.15 GiB）**；「868 MB」→ **890 MB（849 MiB）**。
5. 「复现仓 full checkpoint 实测口径」→ 没有人实测过，改为「README 自述 + 算术自洽」。
6. B2 判定分布 6/1/1 → **7/1/1**（对照表共 9 行）。
7. 「bit-for-bit」锚：README:111 的原话是 numerically identical，bit-for-bit 在 `mapnet/checkpoint.py:18`。
8. 「108612」的页码：Table 1 与 §3.1.2 同在 p.7，§3.4 在 p.8。
9. 关键论断「跌幅 1.8% 对比基线 6.2%」：6.2 是本卡相减所得，论文未直接写，已注明。
10. 「私有」数据集 → 「未具名」（论文只说见补充材料），两处。
11. Fig 4 的占位符是「⋯」省略号而非「}」（目验）。
12. 补入：Ours* / Ours† 的定义（p.6）、B7 漏列的 3 个测试名、Fig 1/3 的目验补充。

**任务书勘误**：任务书写「17 个 py 共 2,017 行」，实为 1,865（2,017 把 README 152 行算了进去）——写手已自行实测并在 B1 注明。
