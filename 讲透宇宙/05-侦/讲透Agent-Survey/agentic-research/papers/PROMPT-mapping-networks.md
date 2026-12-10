你是论文精读写手。任务：精读论文《Mapping Networks》（arXiv:2602.19134v1），并对照本机一个第三方复现仓（cxg987/mapping-networks），产出一份「论文精读 + 复现仓对照」文档（中文）。读者是做 agent 方法论研究、关心「小模型 / 端侧模型怎么低成本适配」的工程师——他们要带证据的判断：这篇论文的方法到底是什么、定理保证了什么、那个复现仓能不能信。

## 输入（路径均已核实存在；子路径请先 ls 再用）

**论文全文（带页锚的文本层）**：`/usr-data/data2/aiplus/agentic-books/text/mapping-networks-2602.19134.md`（10 页，1,148 行，37,679 字符）。页锚行号：p.1@2 · p.2@113 · p.3@213 · p.4@335 · p.5@442 · p.6@553 · p.7@656 · p.8@849 · p.9@1041 · p.10@1051。文本层是 PDF 抽取件，公式符号可能错位、上下标可能拍平——**公式一律以 PDF 页为准**（见下）。

**原 PDF**：`/usr-data/data2/aiplus/agentic-books/papers/mapping-networks-2602.19134.pdf`。用 Read 工具按页读（`pages` 参数，每次 ≤5 页）来看公式、图、表的真实样子；看不清的表以文本层交叉核对。

**论文身份（主会话 2026-11-26 经 arXiv abs 页核实，可直接引用，锚写「arXiv abs（主会话核实）」）**：标题 *Mapping Networks*；作者 Lord Sen、Shyamapada Mukherjee（National Institute of Technology Rourkela, Odisha, India——以 PDF 首页为准再核一次）；v1 提交日 2026/02/22；arXiv:2602.19134。摘要自述：训练一个紧凑的隐向量 z（维度 d ≪ 目标网络参数量 P），经一个固定网络映射出目标网络的全部权重，目标网络冻结；用专门的 Mapping Loss 来「强制」Mapping Theorem；宣称在图像分类、Deepfake 检测等任务上「与目标网络相当或更好」，可训练参数减少 99.5%（约 500×）。**注意甄别同名 / 近名的其他论文，一切以 arXiv:2602.19134 为准。**

**PDF 书签目录（页码 = PDF 物理页）**：Introduction p.1 · Methodology p.2 · 2.1 Mapping Theorem and Practical Corollary p.3 · 2.2 Mapping Network p.4（2.2.1 Trainable Latent Vector p.4；2.2.2 Mapping Network with weight modulation p.4；2.2.3 Mapping to Network's Parameters p.5；2.2.4 Target Network for feedforward and Inference p.5；2.2.5 Architecture Add-Ons p.5；2.2.6 Extension to Fine Tuning p.5）· 2.3 Mapping Loss p.5 · 2.4 Training p.6（2.4.1 Single Latent Vector Training p.6；2.4.2 Layer wise Training p.6）· Results p.6（3.1 Mapped CNN Results p.6：Image Classification p.6 / Deepfake Detection p.7 / Image Segmentation p.7；Mapped LSTM Results p.7；Fine-Tuning a Model p.7；Ablation of Mapping Networks p.8；Ablation of Mapping Loss p.8；Impact of Add-Ons p.8）· Conclusion p.8。**节号以正文为准，引用前先取页区间核一次。**

**文本层里已定位的锚（供你起步，引用前仍需看页区间确认）**：Figure 1 @86（p.1）· Figure 2 @200（p.2）· 2.1 节标题 @244（p.3）· Theorem 2 @353（p.4）· Figure 3 @398（p.4）· Figure 4 @458（p.5）· Figure 5 @630（p.6）· Table 1 @664（p.7）· Table 2 @718（p.7）· Table 3 @775（p.7）· Table 4 @803（p.7）· Table 5 @816（p.7）· Table 6 @850（p.8）· Table 7 @905（p.8）· Table 8 @950（p.8）。带编号的公式行：(13) @333 · (15)-(17) @368-374 · (18) @380 · (19) @388 · (20) @440 · (21) @463 · (22) @478 · (23) @485 · (24) @494 · (25) @536 · (26) @549（Lmap 四项之和）· (27) @564 · (28) @580 · (29) @593 · (30) @605。**文本层行 994 起的正文写「Table 7 presents an ablation study…」，而 @905 的表题是「Table 7. Robustness Study」——正文引用与表题疑似对不上，请核实并如实记录。**

**复现仓（只读，禁止任何写操作 / 安装 / 构建 / 测试）**：`/usr-data/data2/repos/agent-repos/cxg987/mapping-networks`（HEAD `995f5ae`，2026-07-05 22:59 +0800，提交说明「Claude Code Initial commit: Mapping Networks PyTorch implementation with web demo」；共 2 个提交，首个 `161ce72`「有熊 Initial commit」）。24 个受管文件：`.claude/launch.json`、`.claude/settings.local.json`、`.gitignore`、`LICENSE`、`Mapping Networks.pdf`（随仓带的论文，6,519,950 B，与上面的 papers/ 副本应是同一文件，可用 `cmp` 核一次）、`README.md`（152 行）、`requirements.txt`、`mapnet/{__init__.py 20, checkpoint.py 191, data.py 94, losses.py 95, mapping.py 169, targets.py 78, train.py 67}`、`scripts/{infer_mnist.py 109, run_mnist.py 94, serve.py 377}`、`tests/{test_checkpoint.py 96, test_data.py 55, test_losses.py 99, test_mapping.py 138, test_serve.py 77, test_targets.py 56, test_train.py 50}`（17 个 py，共 2,017 行）。`.claude/` 两个文件是 AI 辅助开发留下的配置，可以读，用于客观陈述开发方式（如「记录了哪些允许的命令」），不作褒贬。

**复现仓的 GitHub 元数据（主会话 2026-11-26 经 GitHub API 核实，可直接引用，锚写「GitHub API（主会话核实）」）**：cxg987/mapping-networks：2 stars / 0 forks；许可 MIT；created_at `2026-07-05T14:45:53Z`，pushed_at `2026-07-05T15:02:41Z`（建仓当天推完、此后未再更新）；Python；非 fork；size 2,432 KB；简介「复现Mapping Netwokers论文实现」。DeepWiki 未收录该仓（本机无 DeepWiki 产物）。

**主会话的静态计数（未运行任何测试）**：`tests/` 下 `def test_` 函数共 36 个（test_checkpoint 5 / test_data 4 / test_losses 8 / test_mapping 9 / test_serve 3 / test_targets 4 / test_train 3），未见 parametrize。README 的目录说明写「tests/ # 36 tests (TDD)」，而运行说明的命令注释写「pytest tests/ # 33 tests」——仓内自相矛盾，请核实并记录。

**复现仓 README 的自述要点（待核实，不是事实来源）**：
- 结果表：目标网络 CNN2 的参数量 P=105,866，映射网络可训练参数 2,067，「51× reduction」；MNIST 测试集准确率 97.2%（完整 MNIST，5 epochs，GPU）。
- 逐 epoch 轨迹（完整 60k 训练集，latent-dim 2048，lr=1e-2，NVIDIA MX250）：90.9% → 94.7% → 96.1% → 97.2%。
- 「How it maps to the paper」对照表：z（2.2.1）→ `MappingNetwork.latent`；固定正交映射权重（2.2.2）→ `MappingNetwork.W` buffer、`_orthogonal_` 初始化；仿射权重调制 ω(z)=ω₀+M(z)（Thm 2, Eq. 20）→ 逐层可训练的 gain / bias；切片 + reshape（2.2.3, Eq. 22/23）→ `MappingNetwork._split`；用生成参数前向（2.2.4, Eq. 24）→ `targets.functional_forward`（`torch.func.functional_call`）；Mapping Loss（2.3, Eq. 26-30）→ `MappingLoss`（task + stability + smoothness + alignment 四项，λ 可训练）；SLVT（2.4.1）→ `SLVTTrainer`；Low-rank / pruning add-ons（2.2.5）与 LWT（2.4.2）**未实现**。
- 「两处忠实但做了修正的设计决策」：(1) 「按论文公式字面实现，模型训不动」——称 Eq. 20 字面读法（对所有输出 j 做 `w_ij ← w_ij + α·z_i`）等价于一个共享的直流偏置，会淹没 `Wz`；又称 Theorem 2 把调制定义为 `M(z) = Bz`；最终实现为「在零均值正交投影之上做逐层仿射 gain/bias，并乘 He 缩放」。(2) 正则项必须与 P 无关地保持 O(1)——原文的原始 Jacobian Frobenius 范数（Eq. 29）与稳定性项会淹没任务损失；复现改为按元素均值，smoothness 的 Jacobian 用 Hutchinson JVP 探针估计。
- 「学习率是决定性超参数」：lr=2e-3 时停在随机水平（loss ≈ ln10 ≈ 2.30）；lr=1e-2 时到 97%；正则项的代价约 2 个百分点；`run_mnist.py` 默认 lr=1e-2。
- checkpoint：`*_full.pt`（约 827 MB，含固定的 `W` buffer）与 `*_compact.pt`（几十 KB，由 seed 重建 W）；`MappingInference.from_checkpoint(...)` 提供 `predict_proba / predict / evaluate`。
- web demo：标准库 `http.server`（`GET /`、`GET /health`、`POST /predict`，请求体 `{"pixels": [784 个浮点]}`）；命令行选项 `--target {cnn1,cnn2}`、`--dataset {mnist,fmnist}`、`--latent-dim`、`--epochs`、`--lr`、`--alpha`、`--limit-train`、`--device`、`--save-dir`、`--no-save`。

**审计框架速查表**：`/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14，每维一句定义；只用于 C3 节判断本文涉及哪些维度）。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/papers/mapping-networks-2602.19134-DEEPREAD.md`。**先写文档头部与 A/B/C 三部分各节占位标题并落盘，再开始精读**；之后每写完一节立即追加写盘（防中断丢稿）。

### A. 论文精读（逐节）

A0 **头部**：论文身份；一句话定位（它要解决的根本问题）；论文自述的脉络（相关工作只取论文 Introduction / Figure 1 自己提到的范围）；证据强度速评（发表形态、实验规模、是否有显著性 / 多次重复——以你读到的为准）。

A1-A9 逐节详解（Introduction；2.1 定理与推论；2.2 映射网络各小节；2.3 Mapping Loss；2.4 训练策略；3 结果各小节；结论），每节包含：
- 节主旨（1-2 句）
- 核心内容：**关键公式用 LaTeX 重写并逐个符号解释（含维度）**、机制怎么运转、关键数字照录
- 批判性评估：假设是否现实、条件是否成立、适用边界、论文回避了什么
- 关键论断 1-2 条，格式「概述」(p.N)

**图表精读**（以 PDF 页为准）：Figure 1-5 各一句话说清它画了什么；Table 1-8 每表记：任务 / 数据集 / 目标网络 / 可训练参数量与压缩比 / 对比的基线 / 关键数字。

**必须回答的批判性问题**（放在结果节之后，逐条给结论 + 页锚）：
1. 「99.5%、约 500×」是哪个实验、怎么算出来的（分母是什么）？其他实验的压缩比是多少？
2. 参数量口径是否公平：那个**固定的映射矩阵 W** 本身要不要存储？它的规模是多少（P×d？）？「可训练参数少」与「模型体积小」是不是一回事？
3. Mapping Theorem 的陈述、条件与证明思路：它到底保证了什么（存在性？可达性？损失有界？）；推论把存在性结论转成可训练性结论时有没有缺口。
4. 实验规模：数据集多大、重复几次、有没有方差 / 显著性；「comparable to better」是否处处成立。
5. 论文有没有与 LoRA 等现成参数高效方法比较；没有的话，它给自己的定位是什么。
6. 论文自身瑕疵（表号引用对不上、图表与正文的数字出入、术语前后不一致等），逐条列出。

### B. 复现仓对照（源码级）

B1 **仓画像**：体量、提交史、开发方式痕迹（`.claude/` 配置里记录了什么）、许可、测试静态计数（36 vs 33 的矛盾以你核到的为准）。
B2 **「How it maps to the paper」逐行核**：README 对照表的每一行 → 代码锚 `mapping-networks/mapnet/xxx.py:行` + 论文页锚 (p.N) + 判定（一致 / 近似 / README 说法与论文原文不符）。
B3 **两处「忠实但修正」的设计决策**（本节是重点）：
   - 回论文原文（Eq. 20 所在页）看它到底怎么写、Theorem 2 怎么陈述；判断 README 的解读（字面实现 = 共享直流偏置、会淹没 Wz）**是否成立**；README 说 Theorem 2 把调制定义成 `M(z) = Bz`，核对论文原文是否如此。
   - 复现实际做的修正（零均值正交投影之上的逐层仿射 gain/bias + He 缩放）在数学上是什么，与论文的 M(z) 形式是否等价、不等价在哪里；这是「修了论文的笔误」还是「换了一个方法」——给出你的判断和理由，两种可能都写。
   - 正则项尺度：论文 Eq. 26-30 原文各项怎么定义；复现改成按元素均值后，优化目标变了多少；Hutchinson JVP 的实现是否正确使用了 `torch.func` 的接口（看代码写法即可，不运行）。
B4 **实现清单与关键代码段**：已实现 vs 未实现（LWT、low-rank、pruning add-ons）；`mapping.py` / `losses.py` / `targets.py` / `train.py` / `checkpoint.py` 逐个讲清：latent 初始化、W 的生成与固定方式、切片 reshape 的尺寸核对、`functional_call` 的用法、compact checkpoint 的 seed 重建是否可靠（同一个 seed 在不同设备 / 版本上是否保证同一个 W——看代码怎么写，不要臆测运行结果）。
B5 **README 自述结果的证据形态**：仓内有没有训练日志、权重文件、CI 记录、结果图？没有就明确写「仅 README 自述，仓内无可复核证据」。数字之间是否自洽（例如 P=105,866、可训练 2,067 与「51×」的算术关系；latent-dim 2048 时可训练参数应该是多少）。
B6 **服务与推理入口**：`serve.py` / `infer_mnist.py` 简评（接口、输入校验、对缺失权重 / 错误输入的处理）。
B7 **测试静态评价**（不运行）：各测试文件覆盖了什么、没覆盖什么；有没有恒真断言、有没有只测形状不测数值的情况。
B8 **复现质量总评**：能训（以仓内证据判断）、可信度、与论文的差距、适合谁用、一句话结论。

### C. 定位与启示

C1 方法谱系与相邻方法：论文自己怎么定位；与 LoRA、超网络（hypernetwork / 生成权重）的异同——可训练参数放在哪、推理时结构是否改变、存储怎么算。你有把握的通用知识可以用，但标明「一般性知识，未联网核实」。
C2 与 PEFT 的对照表（一张表：方法 / 可训练参数位置 / 推理时是否多出模块 / 额外存储 / 是否需要冻结目标网络）。
C3 对 Agent 方法论的意义：按 D1-D14 判断它触及哪些维度（如 D2 模型推理、D13 部署运维、D12 框架选择），**如实评价证据强度**（单篇论文 + 一个 2★ 的个人复现，且复现自述对论文公式做了修正）。
C4 与本战役其他线的连接：端侧小模型、MiniMind 的手写 LoRA、Liquid4All 微调生态——只写有根据的连接，没有就写「暂无直接连接」。
C5 未覆盖清单：没读到的页 / 文件、无法核实的外部事实。

## 纪律（硬性）

- **页锚必须核实**：用 `sed -n '/<!-- p.N -->/,/<!-- p.N+1 -->/p' <全文>` 取页区间验内容再引用（锚指页不指段落；不要用 `grep -A几行` 只看页头）。
- **公式与数字以 PDF 页为准**：文本层公式可能错位；每个你要重写的公式、每张你要照录数字的表，都用 Read 工具读对应 PDF 页确认。
- **代码锚必须打开文件核实**（`mapping-networks/路径:行号`），禁止凭 README 或凭记忆猜行号。README 的说法（`mapping-networks/README.md:行`）是「待核实的对象」，不能当证据。
- **不运行任何代码**：不安装、不构建、不跑测试、不跑训练；结论里凡是「没有实际运行、只是读代码得出」的判断，都要写明「静态判断」。
- **不联网**：不用 urllib / requests / curl 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone、不 pip / uv 安装；不调用任何外部大模型 API；不派子代理。论文之外的外部事实（其他论文、其他方法的最新进展）一律标「未联网核实」或干脆不写。回执如实写明是否发生过任何网络调用。
- 不修改复现仓与任何既有文件。
- 中文写作，术语与标识符保留英文。**篇幅口径（去锚正文：不计空格、去代码块、去行号锚）**：A 部分 6,000-9,000；B 部分 4,000-6,000；C 部分 1,500-3,000。以证据密度为准，不注水；B3 与「批判性问题」是重点。
- 读不到、看不清的就如实标注「未核实 / 看不清」，分析空白不等于可以编造。
- 遇限流报错（429 / 1302 / 1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

完成后报告：A / B / C 各部分字数（不计空格）/ 页锚引用数与抽验方式 / 代码锚总数与抽验方式 / 「How it maps to the paper」逐行核的判定分布 / 对两处「忠实但修正」的结论（各一句）/ 批判性问题 6 条的结论（各一句）/ README 自述结果在仓内有无证据 / 最有价值的 3 个发现（各一句）/ 未覆盖项清单 / 是否发生过网络调用。
