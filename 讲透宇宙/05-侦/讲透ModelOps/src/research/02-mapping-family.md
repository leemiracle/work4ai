# 02 · Mapping 族：参数与表征空间的映射、缝合与对齐（深研卡）

> 核实日期 2026-11-28 · 素材：catalog.tsv 视图派生 `research/_views/02.tsv`（34 行，全景表与元数据唯一来源）· 本地仓 25 个（另有 9 行无 slug；审收更正原写 24/10）· DeepWiki TRUE_100 5 单元 + 既有 EXISTS 3 单元 + repo-docs 17 单元（审收更正原写 16） · 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断
> 外抓纪律：arXiv abs 页 33 个 + arXiv API 检索 10 次，原始响应全部落 `_raw/c/02/`；GitHub core REST 0 次（仅 `git ls-remote` 1 次，免费）。
> **审收记录（主会话 glm-5.4，2026-11-28 06:0x）：通过（内容级修正 9 处 + 计数/记法修正 8 处；全景表由文末移回 §1 末）。** 独立复核：全景表 34 行与视图逐格一致（25 个有 slug 行的 ★/许可/推送日 0 差异）；32 条 arXiv 引用 + 1 条证据行与 `_raw/c/02/` 的 33 份原始响应逐条相符（标题/首作者/提交日期），状态栏的 venue 均见于 abs 页 Comments；另 14 页现场重抓全符（`_raw/review/02/`：含 OT Fusion=1910.05653、SN-Net "CVPR 2023 Highlight"、LLaVA "NeurIPS 2023 Oral"、TransFusion "Accepted at ICML 2025"、被误记的 1910.04160=引力论文）。锚读到含关键词的那一行 50 余处（工人建议的 5 个 + 备用 1 个全中），补锚 16 处。**内容级修正 9 处**：①组索引 README `README.md:3` 的三错描述在本卡写作期间已被主会话改正（§0/§1.2/§8-E1/§11 同步标注）；②§0 称 hyper 支工具仓也「全部停在 2016-2024」不对——Ludwig 2026-11、HYMA 2025-08 仍有推送；③「README.md:219 列入 219 个 combiner 选项」——219 是行号；④SN-Net 是四套变体目录（漏了 stitching_levit），非三套；⑤CKA 公式记号写错（应为 HSIC(X,Y)/√(HSIC(X,X)·HSIC(Y,Y))）；⑥LAVIS Q-Former 的装配点在基类 `blip2.py:46-61` 的 `init_Qformer`，不在 `blip2_qformer.py`；⑦LLaVA `mm_projector_type` 默认 `linear`，两层 MLP 是 `mlp2x_gelu`；⑧ReStyle 没有 `training/coach.py`（是 `coach_restyle_{psp,e4e}.py`）；⑨stylegan2 有 LICENSE.txt（Nvidia Source Code License-NC），非「无 license 文件」。**计数/记法修正 8 夌处**：本地仓 25 个/无 slug 9 行/repo-docs 17 单元（原写 24/10/16）；「无官方仓 12 条」实为 12 行拆成 14 项；hnet 的 sukjunh 邮箱是作者而非提交者；hypernetwork_modules.py 是 34 行非「百余行」；Retrofitting「层间配对」改为摘要原意的神经元分组；e4e/StyleCLIP/PTI/HyperNetworks 的 venue 补上仓 README 自述锚（abs 页无 venue）；mini-vec2vec「数个量级」出自摘要而非标题；NNI「v3 重构并入」收紧为可复现事实。25 个克隆仓 `git status --porcelain` 全净，工人零污染。

## 0. 结论速览（5 条以内，决策者 30 秒读完）

1. **消歧钉死**：本机 `讲透mapping-networks`（2602.19134）与 latent 支的 z→w mapping network 不是一族——但组索引 README 原有的「Apple／图→度量嵌入／官方实现」**三处描述全错**（实为 NIT Rourkela 的 Sen & Mukherjee z→θ 权重生成论文+第三方复现仓，§1.2/§8-E1；该行已于 2026-11-28 05:3x 由 model-ops 主会话改正并加勘误块）；它反而与 hyper 支同概念域。
2. **本族活跃前沿在 rebasin 与 align 两端**：2025 年五连发（TransFusion 2505.22697 任务向量 re-basin → Retrofitting 2507.00037 层配对融合 → HYMA 2507.10015 超网络缝合 → vec2vec 2505.12540 → mini-vec2vec 2510.02348 免配对嵌入互译）；morphism/latent 两支的工具仓全部停在 2016-2024，hyper 支只剩 Ludwig（2026-11）与 HYMA（2025-08）仍有推送（视图 pushed_at；审收更正原写「三支全部停在 2016-2024」）。
3. **无官方仓 12 行（合并行拆开为 14 项）逐一有结论**：论文实存无仓 5（Network Morphism 1603.01670 / MorphNet 1711.06798 / HyperNAS 2509.18151 / Firefly 2102.08574 / Grafting 2001.05868）、在别的大仓里 3（Q-Former→LAVIS、LLaVA Projector→LLaVA、Retiarii→NNI）、方法论无独立仓 2（Model Stitching、CKA）、捏造疑似 2（H-embedding Hypernet、Polyhistor）、未能核实 2（Chunked Hypernetworks、NetMorph）。
4. **两个归类判定**：goombalab/hnet **不属** hyper 支（同名异物：Hwang/Gu 2025 动态分块序列模型，全仓 0 处 hypernetwork；视图 manual_adj 三处全错）；ludwig 的 HyperNetworkCombiner **属** hyper 支（Ha 范式的生产级落地，源码锚 combiners.py:1360）。
5. **承接主线一句话**：对齐的层级从结构（CKA/stitch）→ 参数（OT 1910.05653 → 置换 2209.04836 → 任务向量 2505.22697）→ 表征（2505.12540 → 2510.02348）逐级上移，与 01b 合并栈的接口是「rebasin 做坐标系前置、merge 做线性混合本体」。

## 1. 问题地图（含「mapping network」消歧与 34 行全景表）

### 1.1 这一族要解决什么问题

深度模型的本质是「一个参数化的映射」，而这一族的共同母题是：**当映射的对象不是数据而是模型自身时，映射该怎么设计？** 由此分出六条支线，各自回答一个具体问题：

- **hyper（超网络）**：参数本身能不能由更低维的输入条件化生成？——权重生成映射 z→θ。
- **morphism（网络态射）**：改变网络结构时能不能保持函数不变？——结构空间到函数空间的保功能映射。
- **stitch（模型缝合）**：两个预训练模型的中层表征能不能对接？——层间断面的表征映射（典型是线性映射 + 相似度判据）。
- **rebasin（重基准）**：独立训练的两套权重是不是同一函数的不同坐标系表示？——神经元排列的置换/传输对齐映射。
- **latent（潜空间映射）**：真实图像怎么进生成器的潜空间、进去之后怎么编辑？——z→w mapping network 及其逆映射（encoder 反演）。
- **align（跨模型表征对齐）**：两个互不兼容的嵌入空间怎么互译？——表征空间的学得映射（线性/非线性/查询式）。

六支的公分母：**都承认「一个模型 = 一个坐标系」，映射的目标是让两个坐标系（或结构、或参数、或表征）可互相翻译。** 差别只在翻译的对象层级——hyper 在参数生成层、morphism 在结构层、stitch/rebasin 在参数与表征夹层、latent 在数据↔潜变量层、align 在输出表征层。

### 1.2 必答①「mapping network」消歧（全部一手核实）

「mapping network」一词在文献里至少有四个互不相同的所指，本卡必须先钉死：

**义 A（本卡 latent 支的原始出处）**：StyleGAN 系的 z→w 映射网络。`NVlabs/stylegan2/training/networks_stylegan2.py:251` 定义 `def G_mapping(...)`，把噪声向量 z（512 维）经 8 层 MLP 映射到风格空间 w——这是「mapping network」作为**专有名词**（首字母大写的模块名）的唯一出处。✅ 已核实源码。

**义 B（hyper 支概念域）**：用一个小网络映射生成另一个网络权重的 z→θ 映射。Ha et al. 2016 的 HyperNetworks（✅ 1609.09106，标题 HyperNetworks，首作者 Ha, David，2016-09-27）是源头。**2026 年出现同名新论文**：arXiv:2602.19134《Mapping Networks》（✅ 现场核实：标题 Mapping Networks，首作者 Sen, Lord，2026-02-22）——训练 d≪P 维隐向量 z，经**固定**正交初始化映射网络展开成目标网络全部 P 个参数，冻结目标网络只训 z。

**义 C（本机既有单元 `讲透mapping-networks`）——同名异物且描述本身有错**：该单元组索引 README 的第 3 行（工人 2026-11-28 写作时的 `~/ai/work4ai/讲透mapping-networks/README.md:3`）声称这是「Apple mapping-networks 论文（arXiv:2602.19134）官方 PyTorch 实现——从任意无向网络学习双曲/球面等度量嵌入的几何映射」。**审收补注：该行已在本线 05:3x 被主会话改正，现第 3 行是正确描述，旧写法只保留在第 5 行的勘误块里。**经本卡现场核实：① 该 ID 的 abs 页作者是 **Sen, Lord & Mukherjee, Shyamapada**（NIT Rourkela，据本机 P11 精读卡 PDF 署名核实），**与 Apple 无关**；② 论文内容是**义 B 的权重生成**（z→θ），**不是图→度量嵌入**；③ 仓 `cxg987/mapping-networks` README 自述 "A from-scratch PyTorch implementation"（从头复现），**不是官方实现**。三处描述全错，详见 §8 勘误 E1。消歧结论不变：该单元与本卡 latent 支的 z→w mapping network **不是一族**，但它其实是 hyper 支概念域的 2026 远亲（其论文自述与 Ha hypernetwork 的差异是「不联合训练目标网络」），而**不是**组索引所说的图嵌入几何方法。

**义 D（rebasin 支的习惯用法）**：「weight matching / neuron mapping」指神经元间的置换对应关系，与上述皆不同。

本卡六支对应义 A（latent 支原义）+ 义 B/D 的概念域；义 C 相对义 A 判为同名异物，本身属义 B 概念域（组索引对它的描述三处全错）。

### 1.3 子家族关系图

```mermaid
graph TD
    M["Mapping 族：模型自身的映射与对齐"]
    M --> H["hyper 超网络<br/>z→θ 权重生成"]
    M --> MO["morphism 网络态射<br/>保函数结构变形"]
    M --> S["stitch 模型缝合<br/>层间断面对接"]
    M --> R["rebasin 重基准<br/>置换/OT 坐标系对齐"]
    M --> L["latent 潜空间映射<br/>z→w + 反演 + 编辑"]
    M --> A["align 表征对齐<br/>嵌入空间互译"]
    H -.->|"HYMA：超网络生成缝合 connector"| S
    MO -.->|"Net2Net 宽度变形 = 谱系前身"| R
    S -->|"兼容度判据 CKA"| A
    R -->|"对齐后可线性插值 → A-merge（01b 卡）"| ME["模型合并栈<br/>Soup/TIES/DARE（01b）"]
    L -->|"反演=encoder 对齐"| A
    A -->|"Q-Former/Projector=训练式对齐"| MM["多模态缝合（跨向 stitch/align 边界）"]
```

### 1.4 与别的族的接口

- **与 A-merge（01b 卡）**：rebasin 支是合并的**前置步骤**——01b 的 Soup/Task Arithmetic/TIES/DARE 假设权重在同一坐标系可直接线性混合，本卡 rebasin 支回答「为什么不能直接混、怎么先对齐」。边界钉死：merge 算法本体归 01b，坐标系对齐归本卡（详见 §5.4）。
- **与 B-表征理解（03 卡）**：CKA 相似度在本卡只作为 **stitch 兼容度判据与 align 的数学基础**（工具用法）；CKA 作为模型相似性分析/可解释性度量归 03 卡。两卡共享引用 1905.00414，不重复展开。
- **与 05 卡（自动化）**：HyperNAS/Retiarii 的 NAS 面向自动化管理族，本卡只收其「超网络/态射」方法侧。

### 全景表（34 行 = 视图 34 行）

| # | 名称 | slug | ★ | 许可 | 最近推送 | 本地 | 知识源 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | HyperNetworks | g1910/HyperNetworks | 283 | GPL-3.0 | 2021-03-20 | clone | REPO_DOCS | Ha et al. ICLR 2017 的第三方 PyTorch 复现（1609.09106 ✅） |
| 2 | HNet | goombalab/hnet | 945 | MIT | 2025-11-20 | clone | TRUE_100 | ⚠️ 同名异物：Hwang/Wang/Gu 动态分块序列模型（2507.07955 ✅），非 von Oswald 超网络，本卡判不属 hyper 支 |
| 3 | Chunked Hypernetworks | —（无 slug） | none | none | none | none | NONE | 论文级未能核实；候选均教程仓（A1 cand 记录在案） |
| 4 | HYMA；(Almost) Free Modality Stitching | jaisidhsingh/hyma | 3 | MIT | 2025-08-20 | clone | REPO_DOCS | 超网络生成多模态 connector，2507.10015 ✅；原清单两行同仓（dup_of=HYMA，ERRATA-FORMAL 已核） |
| 5 | H-embedding Hypernet | —（无 slug） | none | none | none | none | NONE | 捏造疑似：arXiv 全字段 0 命中 |
| 6 | HyperNAS | —（无 slug；原命中 Sumanth-06/Hypernas ★0） | 0 | none | 2025-04-02 | none | NONE | 论文实存 2509.18151 ✅（Lv et al. 2025-09）；无官方仓；「川大/CVPR 2026」未能核实 |
| 7 | Net2Net | soumith/net2net.torch | 160 | none | 2016-11-22 | clone | REPO_DOCS | Chen et al. 2015 无官方仓，此为 Soumith Chintala 参考实现（1511.05641 ✅） |
| 8 | Network Morphism | —（无 slug） | none | none | none | none | NONE | 论文实存 1603.01670 ✅（Wei et al.）；无官方仓（候选均 awesome 清单，A1 已核） |
| 9 | MorphNet | —（无 slug） | 7 | MIT | 2018-10-18 | none | NONE | Google 论文 1711.06798 ✅；官方仓 404（A1 已核）；erayyildiz/MorphNet 为同名异物 |
| 10 | SN-Net | ziplab/SN-Net | 247 | Apache-2.0 | 2023-03-28 | clone | REPO_DOCS | Stitchable Neural Networks，CVPR 2023 Highlight（2302.06586 ✅，abs comments 注明） |
| 11 | Git Re-Basin | samuela/git-re-basin | 520 | MIT | 2023-03-07 | clone | REPO_DOCS | 置换对称性对齐（2209.04836 ✅），Ainsworth 官方仓 |
| 12 | OT Fusion | sidak/otfusion | 155 | none | 2022-11-16 | clone | REPO_DOCS | Model Fusion via Optimal Transport，NeurIPS 2020（1910.05653 ✅，abs comments 注明） |
| 13 | TransFusion | aimagelab/TransFusion | 24 | none | 2025-07-30 | clone | REPO_DOCS | 任务向量 re-basin，ICML 2025（2505.22697 ✅，abs comments 注明）；标题不含 TransFusion |
| 14 | StyleGAN Mapping Network | NVlabs/stylegan2 | 11186 | none | 2024-05-18 | clone | REPO_DOCS | z→w mapping network 原始设计（1912.04958 ✅） |
| 15 | StyleMapGAN | naver-ai/StyleMapGAN | 461 | NOASSERTION | 2021-10-15 | clone | REPO_DOCS | 空间化 latent（2104.14754 ✅，实题不含 "StyleMapGAN" 字样） |
| 16 | pSp | eladrich/pixel2style2pixel | 3353 | MIT | 2022-10-01 | clone | TRUE_100 | W+ 编码器（2008.00951 ✅） |
| 17 | e4e | omertov/encoder4editing | 999 | MIT | 2023-07-15 | clone | REPO_DOCS | SIGGRAPH 2021 编码器（2102.02766 ✅） |
| 18 | ReStyle | yuval-alaluf/restyle-encoder | 1048 | MIT | 2022-10-01 | clone | TRUE_100 | 残差迭代编码（2104.02699 ✅） |
| 19 | vec2vec | rjha18/vec2vec | 296 | none | 2026-07-07 | clone | TRUE_100 | 对抗训练嵌入互译（2505.12540 ✅，实题 "Harnessing the Universal Geometry of Embeddings"） |
| 20 | mini-vec2vec | guy-dar/mini-vec2vec | 19 | none | 2025-10-11 | clone | REPO_DOCS | 线性映射对齐（2510.02348 ✅），单 notebook 教学仓 |
| 21 | Q-Former | salesforce/LAVIS | 11255 | BSD-3-Clause | 2026-09-18 | clone | EXISTS | BLIP-2 的可学习查询模块，在 LAVIS 大仓内（2301.12597 ✅） |
| 22 | LLaVA Projector | haotian-liu/LLaVA | 25092 | Apache-2.0 | 2024-08-12 | clone | REPO_DOCS | 视觉→语言投影层，在 LLaVA 大仓内（2304.08485 ✅） |
| 23 | Merge-SD-without-distortion | ogkalu2/Merge-Stable-Diffusion-models-without-distortion | 147 | MIT | 2024-04-30 | clone | REPO_DOCS | Git Re-Basin 的 Stable Diffusion 适配 |
| 24 | Model Fusion via Retrofitting | AndrewSpano/model-fusion-via-retrofitting | 2 | MIT | 2026-05-29 | clone | REPO_DOCS | 神经元中心融合（2507.00037 ✅）；ICML 2026 为 README 自述（abs 无 venue） |
| 25 | Model Stitching | —（generic skip） | none | none | none | none | NONE | 论文方法无独立仓：概念源自 Lenc & Vedaldi 表征等价性分析（1411.5908 ✅） |
| 26 | StitchNet | steerapi/stitchnet | 2 | none | 2023-07-15 | clone | REPO_DOCS | CKA 兼容度选片缝合（2301.01947 ✅，abs 页原文证实 CKA 用法） |
| 27 | Polyhistor / Grafting | —（generic skip） | none | none | none | none | NONE | 拆开判：Grafting=Filter Grafting 实存（2001.05868 ✅，CVPR2020）；Polyhistor 0 命中捏造疑似 |
| 28 | Firefly / NetMorph | —（generic skip） | none | none | none | none | NONE | 拆开判：Firefly 实存（2102.08574 ✅，生长式 NAS）；NetMorph 0 命中未能核实 |
| 29 | Retiarii | microsoft/nni | 14369 | MIT | 2024-07-03 | clone | EXISTS | SEARCH_ALT/review：NNI 的态射式 NAS 探索层，NNI 已归档（ERRATA-FORMAL），归类存疑保留 |
| 30 | CKA | —（generic skip） | none | none | none | none | NONE | 度量而非系统，无独立官方仓（1905.00414 ✅）；实现散见 SN-Net/stitchnet 等仓 |
| 31 | StyleCLIP | orpatashnik/StyleCLIP | 4116 | MIT | 2023-05-30 | clone | REPO_DOCS | 文本驱动编辑（2103.17249 ✅） |
| 32 | PTI | danielroich/PTI | 927 | MIT | 2024-08-01 | clone | REPO_DOCS | 枢轴调优（2106.05744 ✅） |
| 33 | GANSpace | harskish/ganspace | 1796 | Apache-2.0 | 2023-01-20 | clone | TRUE_100 | PCA 发现可控方向（2004.02546 ✅） |
| 34 | Ludwig Hypernetwork Combiner | ludwig-ai/ludwig | 11792 | Apache-2.0 | 2026-11-23 | clone | EXISTS | 表格特征融合超网络 combiner，在 Ludwig 大仓内（归类成立，见 §2） |

## 2. hyper 支：超网络——用一个网络生成另一个网络的参数

### 2.1 方法谱系

源头是 Ha et al.《HyperNetworks》（✅ 1609.09106，首作者 Ha, David，2016-09-27；ICLR 2017 系复现仓自述 `g1910/HyperNetworks/README.md:2`，abs 页无 venue 注记）：用一个可训练的小网络 h(z) 按 batch（chunk）输出大网络每一层的权重张量，z 是任务/条件嵌入。机制上 Ha 的关键设计有三：**分块生成**（每层一个 chunk 嵌入，超网络逐块产出该层卷积核，避免一次性输出全部参数）、**超网络内部的 batchnorm**（稳定双层优化的梯度尺度）、以及**输出重缩放**（生成权重的初始化方差须与被替代层对齐，否则下游层激活被破坏）。这一「权重生成」范式随后两条演化线与本案相关：其一，von Oswald et al.《Continual learning with hypernetworks》（✅ 1906.00695，首作者 von Oswald, Johannes，2019-06-03；abs comments 注明 "Published at ICLR 2020"）用任务条件化超网络输出整个任务头权重来做持续学习——任务嵌入加输出扰动正则，让「相似任务→相似权重」从而旧任务少遗忘——**这正是原清单「HNet / 2019」所指的工作**；其二，工程化落地：Ludwig 把超网络做成表格数据的 combiner（一个特征生成其余特征的变换权重），HYMA 把超网络用作多模态 connector 生成器。2025-2026 出现两篇新论文续写该线：HyperNAS（✅ 2509.18151，Lv, Jindi，2025-09-16）用超网络增强 NAS 预测器的架构表征（标题自述 via Hypernetwork）；(Almost) Free Modality Stitching（✅ 2507.10015，Singh, Jaisidh，2025-07-14）即 HYMA 论文本体——超网络一次前向产出 N×M 个单模态组合各自的 connector，把「逐对训练」摊薄成「批量生成」，README 自述搜索成本降 10× 且保持 grid search 的排序（`jaisidhsingh/hyma/README.md:14`）。远亲：2602.19134《Mapping Networks》（§1.2 义 B）把映射网络冻结（正交初始化、不可训练）、只训隐向量 z，自称与 Ha 的差异在「不联合训练目标网络」——思想同域但机制相反（Ha 训超网络冻任务，它训 z 冻映射）；本机 P11 精读卡对其批判到位：其「固定随机正交映射」的存在性定理实为重言式（把答案 θ* 编码进构造）、v1 无附录、Thm 2 零证明——引用该论文须带此保留意见。

### 2.2 工具横评

| 仓 | 机制 | 成熟度/成本 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| g1910/HyperNetworks（283★） | 复现 Ha 论文的 ResNet 块级权重生成 | 教学级参考实现；2018 后停更（pushed 2021-03） | GPL-3.0 | 停更 | clone ✅ |
| ludwig-ai/ludwig（11792★） | HyperNetworkCombiner：条件特征生成其余特征的变换权重，低代码框架内置 | 生产级（Apache-2.0，2026-11 仍活跃） | Apache-2.0 | 活跃 | clone ✅ |
| jaisidhsingh/hyma（3★） | 超网络对 N×M 单模态模型组合批量生成 connector（数据/checkpoint 发布仓） | 论文附件级；MIT | MIT | 2025-08 后静默 | clone ✅ |
| goombalab/hnet（945★） | **与本支无关**（见 2.3 判定） | — | MIT | 活跃 | clone ✅ |

精读三仓（README+源码）。g1910 仓的 `hypernetwork_modules.py:6` 定义 `class HyperNetwork(nn.Module)`，`hypernetwork_modules.py:8` 构造签名 `def __init__(self, f_size=3, z_dim=64, out_size=16, in_size=16)`——z_dim 条件向量经内层 MLP 展开为单层卷积核（f_size×in_size×out_size），即 Ha 论文 chunk 生成的最小复现 ✅。Ludwig 的 `ludwig/combiners/combiners.py:1360` 定义 `class HyperNetworkCombiner(Combiner)`，配置 schema 在 `ludwig/schema/combiners/hypernetwork.py:10`（`class HyperNetworkCombinerConfig(BaseCombinerConfig)`）；Ludwig `README.md:62` 一句话定位「Conditioning-based feature fusion — one feature generates weights for others」，`README.md:219` 把 HyperNetwork 列入支持的 combiner 清单（审收更正：219 是行号，不是选项数）——**归类成立**：这是 Ha 范式在表格 ML 的真实生产落地。HYMA 仓 `utils.py:66` 定义 `def init_modality_connector(input_dim, hidden_dims, output_dim, activation="relu")`、`utils.py:94` 组装 `self.connector = init_modality_connector(*connector_args)`，README 自述「utilizes the parameter prediction capability of a hypernetwork to obtain jointly trained connector modules for N×M combinations」——注意该仓**只放数据和 checkpoint**，超网络本体代码不在仓内，复现要自行拼装。

### 2.3 批判

**goombalab/hnet 不算本族（必答，正面判定）**：该仓 README 首行自述 H-Net「Dynamic Chunking for End-to-End Hierarchical Sequence Modeling」（✅ 2507.07955，首作者 Hwang, Sukjun，2025-07-10；本地 git log 作者邮箱 sukjunh@andrew.cmu.edu，提交者是 GitHub noreply；审收更正）；`grep -ri hypernetwork` 全仓 **0 命中**；核心文件 `hnet/models/hnet.py:43` 的 `class HNet` 是「(B,L,D)→(B,L,D)」的分层序列模型，动态分块模块在 `hnet/modules/dc.py`（`dc.py:36` 定义 `class DeChunkState`）。它与 Ha 式权重生成没有任何机制关系——**判：不属于 hyper 支，属同名异物**。视图 manual_adj 所写「NVIDIA 官方 PyTorch Hypernetworks(NeurIPS 2018)」三处全错（作者非 NVIDIA、论文非 NeurIPS 2018、机制非超网络），见 §8 勘误 E2。原清单「HNet von Oswald 2019」的正主 1906.00695 的官方代码仓不在视图内（`goombalab/hypernetworks` 经 ls-remote 验证 404 不存在）。

超网络本身的失败模式：① Ha 原论文在 CIFAR-10 尚可、mini-ImageNet 即明显落后直接训练——权重生成的容量瓶颈从第一天就存在 ⚡；② 双层优化的梯度噪声：被生成权重 ∂L/∂h 的链式路径长且经生成器放大，Ha 靠 chunk 分块与内部 batchnorm 压方差，训练配方脆弱（学习率/初始化敏感），复现成本高——这解释了为何生态里只剩两种活法：要么冻结一侧（2602.19134 冻映射、LoRA 类冻主干），要么把它圈进小模块（combiner/connector）。③ HYMA 的「10× 搜索降本」对照的是 grid search，且实验规模限于 CLIP 级双塔组合（README 自述 suite of diverse multi-modal benchmarks），无 LLM 级验证；④ HyperNAS 论文虽实存（2509.18151），但 abs 页无代码链接、无单位注记，「川大 CVPR 2026」两条均未能核实——引用时只能引 arXiv 版；⑤ 结构性局限：超网络作为**通用训练范式**已边缘化（被「固定主干+低维条件嵌入」的 PEFT 路线取代，见 01a 卡），作为**局部 combiner/connector 生成器**（Ludwig/HYMA 用法）仍活跃 ⚡——选型时应按后者预期其价值。

### 2.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 表格多特征融合、要低代码 | Ludwig HyperNetworkCombiner | 生产框架内置、2026 仍维护、Apache-2.0 |
| 多模态模型组合搜索（N×M 配对） | HYMA（论文 2507.10015） | 超网络批量出 connector，省 grid search；但需自写训练代码 |
| 学 Ha 范式/复现论文 | g1910/HyperNetworks | 最小可读实现（hypernetwork_modules.py 仅 34 行，审收 wc 实测），接受停更 |
| NAS 预测器增强 | HyperNAS（论文 2509.18151） | 论文新；无官方仓，需自行实现 |
| 分层序列建模（易混项） | goombalab/hnet——**不在本支** | 动态分块语言模型，属推理架构线 |

## 3. morphism 支：网络态射——保持功能的结构变形

### 3.1 方法谱系

数学骨架是**函数保持的结构变换** f′ = f（新网络在变形瞬间与旧网络输出逐点相等，之后继续训练）。Net2Net（✅ 1511.05641，Chen, Tianqi，2015-11-18）给出 teacher→student 的两种算子：net2netwider（加宽层：复制既有列并加小噪声，同时按 1/复制数 重缩放输出侧权重，使前向输出数值不变）与 net2netdeeper（在两层之间插入逼近恒等的「伪恒等层」，常用 ReLU 激活的仿射近似）。Network Morphism（✅ 1603.01670，Wei, Tao，2016-03-05，abs comments 注 "Under review for ICML 2016"）把 Net2Net 推广成一般理论框架：给出宽度/深度/卷积核等各类算子的形态学条件，并证明有效形态学算子可闭包复合——结构变形不再依赖特定技巧。MorphNet（✅ 1711.06798，Gordon, Ariel，2017-11-18）换目标：不做「一次性变形」而做**收缩-扩展循环**——用稀疏正则（L1 按 FLOPs/延迟加权）反复收缩、再按宽度乘子均匀扩展，几轮循环后资源自动流向重要层，实现「结构搜索即训练循环」。Firefly Neural Architecture Descent（✅ 2102.08574，Wu, Lemeng，2021-02-17）以可微优化做网络生长（新增神经元/层以可微方式渐入），是 2021 年该线的延续。Retiarii（微软）把「态射式结构探索」做成 NAS 的 DSL/执行层（跨表达式的模型变更+探索式训练）。谱系定位：**morphism 是「结构空间上的连续性假设」**——它先于并启发了 rebasin 的「参数空间连续性假设」（§5），两者一个动结构、一个动排列；而 MorphNet 的「训练即结构搜索」思想后来被 once-for-all/弹性训练一类工作继承 ⚡。

### 3.2 工具横评

| 仓 | 机制 | 状态 | 许可 | 本地 |
|---|---|---|---|---|
| soumith/net2net.torch（160★） | Torch(Lua) 参考实现 n2n.wider/n2n.deeper | 2016 冻结（pushed 2016-11） | 无（未见 license 文件） | clone ✅ |
| microsoft/nni（14369★） | Retiarii：NNI 的态射式 NAS 探索层（nni.retiarii） | **已归档**（archived=1，pushed 2024-07，官方 DEPRECATED，见 ERRATA-FORMAL） | MIT | clone ✅ |

精读：`soumith/net2net.torch/init.lua:10` 定义 `n2n.wider = function(net, pos1, pos2, newWidth)`、`init.lua:167` 定义 `n2n.deeper = function(net, pos, nonlin, bnormFlag)`——**这是 Net2Net 的参考实现，不是 Network Morphism**（原清单把两行分开列是对的，A1 勘误的「soumith 仓=Net2Net 非 Network Morphism」经源码证实 ✅；注意 `test.lua:21` 起全是 n2n.wider 的测试）。NNI 侧：本地克隆 HEAD（767ed7f，2023-10）的 `examples/nas/legacy/mnasnet/search.py:6` 仍是 `import nni.retiarii.evaluator.pytorch.lightning as pl`——但路径含 retiarii 的被跟踪文件仅 1 个：主分支已无 `nni/retiarii/` 包目录（新 API 在 `nni/nas/`，文档称旧接口为 legacy Retiarii，`docs/source/nas/evaluator.rst:30`；审收复核 `git grep -il retiarii` 仍命中约 60 个文件，多为 examples/docs），retiarii 只剩 legacy 示例与文档引用（`README.md:218` 的 Retiarii webinar 链接）。**判定（必答）**：Retiarii 确实是「把态射作为搜索空间」的合法承接，但其载体 NNI 已归档停维护，且它面向 NAS 自动化（05 卡领地）——**归类存疑，保留在卡内但降级为历史遗产**，与视图 method=SEARCH_ALT/confidence=review 的保守标注一致。

### 3.3 批判

① Net2Net 的函数保持只在「变形瞬间」成立，论文自己证明的是加速收敛的渐近性（wider 在数据无限时等价），有限数据下加宽引入的噪声缩放仍会短暂伤精度——引用时要区分「保持输出」与「保持训练轨迹」两件事；实验脚本（test.lua 全部 n2n.wider 用例）只验证函数保持，不覆盖训练动力学。② 形态学盲区：整套理论建立在「层=矩阵、宽度=列」上，对 Transformer 的多头注意力、残差流和归一化层没有干净的态射算子——头维度拆分/合并会破坏注意力模式，LayerNorm 的仿射参数没有自然的复制规则，这正是 2018 后该线沉寂的结构原因 ⚡；其现代回声（层复制/深度上投影，如 sheared/depth-upcasting 类工作）已划归 01b 合并线，不再叫 morphism。③ MorphNet 同名异物陷阱：论文真实（1711.06798，Google），但 GitHub 上检索 morphnet 命中的活跃仓是形态学序列模型（erayyildiz/MorphNet，A1 已核），且 Google 官方仓独立 repo 与 monorepo 目录双 404（A1 已核）——**引用论文可以，找代码没有**；其「收缩-扩展」思想遗产活在 once-for-all/弹性推理线，不在本仓群。④ Retiarii 归类存疑的正面理由：它是「把结构变更当一等公民」的探索训练框架，承接 morphism 思想无争议，但它服务于 NAS 自动化（05 卡）且 NNI 已归档——作为本支「工具」只剩考古价值。⑤ NetMorph：arXiv 标题检索 0 命中，「Firefly / NetMorph」合并行里 NetMorph 一侧**未能核实**，疑为记忆拼接产物；Firefly 一侧真实（2102.08574）但官方仓未核。

### 3.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 理解 warm-start 结构生长原理 | 论文 1511.05641 + 1603.01670 | 理论起点；soumith 仓是 Lua 时代遗物，仅考古价值 |
| 资源约束下重分配宽度 | 论文 1711.06798（无官方码） | 收缩-扩展循环思想可借鉴；落地需自实现 |
| 态射式 NAS 探索 | NNI Retiarii（已归档） | 仅历史参考；新项目勿选归档栈 |
| Transformer 结构扩展 | 转 01b 卡（层堆叠/深度上投影） | morphism 算子在 Transformer 上无干净定义 |

## 4. stitch 支：模型缝合——把预训练模型的层拼起来

### 4.1 方法谱系

概念源头是 Lenc & Vedaldi 的表征等价性工作（✅ 1411.5908《Understanding image representations by measuring their equivariance and equivalence》，Lenc, Karel，2014-11-21）：度量两个网络层是否「计算同一函数」，其"synthesizing differences"（综合差异=缝合出两网衔接层）思想是 Model Stitching 的前身——**Model Stitching 本身是方法论概念，无独立官方仓**（视图 generic skip 处置正确）。判据的数学核心是 CKA（§7.1）：linear CKA = HSIC(X,Y) / √(HSIC(X,X)·HSIC(Y,Y))，即用各自自协方差归一化的核互协方差（审收更正原记号），对正交变换与均匀缩放不变，因此能跨网络比较「表征几何」而不依赖神经元对齐——这恰是缝合选片需要的性质（比逐神经元相关系数更稳）。工程化三步：StitchNet（✅ 2301.01947，Teerapittayanon, Surat，2023-01-05）把预训练碎片当积木，**用 CKA 兼容度选片**再缝合微调（abs 页原文 "...CKA) as a compatibility measure to efficiently guide the select..."，本卡原始响应核实 ✅；判据落进代码 `stitchonnx/CKA.py:26 kernel_HSIC`/`:30 linear_HSIC`/`:36 linear_CKA`）；SN-Net《Stitchable Neural Networks》（✅ 2302.06586，Pan, Zizheng，2023-02-13；abs comments 注 "CVPR 2023 Highlight"）升级为锚点模型 many-to-many：README 自述把 anchors 按 blocks/layers 拆分、以简单 stitch 层把激活从一锚映射到另一锚，few epochs 训练即在锚点性能间插值，运行时切换缝合位置即换挡算力（`ziplab/SN-Net/README.md:28-30`）；HYMA（✅ 2507.10015）从缝合视角看是「connector 由超网络批量生成」（与 hyper 支交叉，见 mermaid 边）。承接链：Lenc&Vedaldi（等价性度量）→ StitchNet（CKA 判据+碎片组合）→ SN-Net（many-to-many 锚点家族+least-squares 初始化）→ HYMA（缝合成本的系统化消解）。

### 4.2 工具横评

| 仓 | 机制 | 成本 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| ziplab/SN-Net（247★） | 锚点家族按块/层拆分两两缝合（README 自述 "numerous networks"）+ least-squares 求解器初始化 stitch 层 | 需锚点预训练谱系；推理零成本切换 | Apache-2.0 | 2023-03 后停更 | clone ✅ |
| steerapi/stitchnet（2★） | ONNX 片段级缝合 + CKA 选片 + 集成 | 轻量实验仓；★2 低信号 | 无 license | 2023-07 后静默 | clone ✅ |
| jaisidhsingh/hyma（3★） | 超网络生成 connector（数据/checkpoint 发布仓） | 见 §2.2 | MIT | 静默 | clone ✅ |

精读：SN-Net `stitching_swin/models/snnet.py:127` 定义 `class SNNet(nn.Module)`，`snnet.py:132` 起构造函数收 `anchors` 列表（`snnet.py:135` `self.anchors = nn.ModuleList(anchors)`），`snnet.py:86` 是「Least-squares solver given feature maps from two anchors」——SN-Net 论文的解析初始化（用两锚点特征最小二乘解出 stitch 层初值）有源码实锚 ✅；仓内四套变体目录（stitching_deit/levit/resnet_swin/swin，各有独立 snnet.py；审收实测 `git ls-files | grep -c 'snnet.py$'` = 4，原写「三套」）说明缝合实现与锚点骨干强耦合，换骨干族要移植四处。StitchNet `stitchonnx/CKA.py:36` 定义 `def linear_CKA(X, Y)`（同文件 :26 kernel_HSIC、:30 linear_HSIC 齐备）——「CKA 选片」从论文声明落到代码 ✅；该仓走 ONNX 资产路线（ensemble 目录做片段集成），与 SN-Net 的 PyTorch 训练路线互补。

### 4.3 批判

① **线性接缝假设**：least-squares 初始化隐含「两锚点特征空间近似线性相关」，跨差异大的模型族（不同预训练目标/模态）时残差大，SN-Net 只在同族 Swin 谱系内验证——泛化边界未经检验 ⚡；README 自己给出的调参建议（`ziplab/SN-Net/README.md:73`：锚点用小学习率、stitch 层用相对大学习率）也侧面说明缝合层与锚点的优化存在张力。② CKA 判据是**局部贪心**：逐断面的最大兼容 ≠ 全链路最优组合（组合搜索仍指数），StitchNet 论文的选片就是贪心序贯；且 CKA 对「各向同性缩放不变」是把双刃剑——它测几何相似而不测信息保真，两个几何相似但信息量悬殊的表征照样高分 ⚡。③ SN-Net 的 many-to-many 前提是「锚点家族联合可用」：要 3 个谱系完整的预训练 backbone，实际把成本前移到谱系选择；「stitchable」红利依赖同源训练配方（同数据同配方的 Swin 家族），跨谱系（Swin↔ViT）拼接质量无保证。④ HYMA 的 10× 是搜索成本口径（match grid search 的排序），不是最终模型精度提升——原清单「(Almost) Free」容易被读成「免费涨点」，实为「免费**搜索**」。⑤ 负结果视角：缝合层本质在学两空间的**跨 dictionaries 对齐**，当两边特征语义粒度差太远（如 MAE 特征↔CLIP 特征），线性缝合层容量不足，需要深层 connector——此时问题退化成 align 支（§7），这也是 HYMA 用超网络（而非单层）生成 connector 的动机所在；反向也成立：Q-Former/Projector 这类「训练出来的对齐」在数据充足时把缝合问题直接消解成多模态预训练问题。

### 4.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 同族 backbone 家族按预算切换（边缘→服务器） | SN-Net | many-to-many 已验证、Apache-2.0；需接受 2023 停更 |
| 片段复用/ONNX 资产重组 | steerapi/stitchnet | 片段级+CKA 选片，代码量小易改造；无 license 注意合规 |
| 大规模单模态组合选型 | HYMA 论文 2507.10015 | 超网络批量出 connector；代码需自建 |
| 跨模态对接（视觉→语言） | 转 align 支（Q-Former/Projector） | 那边有训练好的大仓支撑 |

## 5. rebasin 支：权重对齐与重基准——先对齐坐标系，再合并

### 5.1 方法谱系（含必答④四个已核实 ID 的承接关系）

公共数学骨架：**置换对称性 + 神经元匹配**。全连接/卷积网络对隐藏单元的任意排列 P 不变（W↦P^T·W·P 同步置换前后层，函数不变；卷积层是输出通道维的排列），故独立训练的两套权重 θ₁、θ₂ 即使学同一函数也不在同一「坐标系」，直接平均是错的——这正是 01b 卡里「同配置模型平均常常不如单模型」的病根。OT Fusion《Model Fusion via Optimal Transport》（✅ **1910.05653**，Singh, Sidak Pal，2019-10-12；abs comments 注 "NeurIPS 2020 conference proceedings"）**先出现**：把神经元匹配写成激活分布间的最优传输问题——以两模型神经元激活分布的地面距离（ground metric）为代价矩阵，求软对应（Sinkhorn 类）或二分图精确匹配，对齐后均值融合（代码骨架 `ground_metric.py`+`wasserstein_ensemble.py`）。Git Re-Basin《Git Re-Basin: Merging Models modulo Permutation Symmetries》（✅ 2209.04836，Ainsworth, Samuel K.，2022-09-11）给出离散置换视角的三算法：weight matching（不取激活、直接按权重贪心迭代对齐）、activation matching（用代理数据的激活对齐）、straight-through estimator（STE 前向置换/反向恒等的可微松弛，可进训练循环），并主张「重基准后两模型间存在低损失线性插值路径」。**承接顺序钉死：OT Fusion(2019-10) → Git Re-Basin(2022-09)**——后者把前者的「软传输」换成「置换规范形式」（permutation spec 显式声明哪些轴共享同一排列），两者是同一对齐问题的松弛谱系两端（整数约束的传输计划就是置换矩阵，weight matching 可视为 one-to-one OT 的迭代近似 ⚡）。

2025 年两篇续作（A2 已核实 ID，本卡补承接语义）：TransFusion《Update Your Transformer to the Latest Release: Re-Basin of Task Vectors》（✅ 2505.22697，Rinaldi, Filippo，2025-05-28；ICML 2025，abs comments 注明）把 re-basin 对象从「同架构两次独立训练」推广到**任务向量**（新旧版本权重的差 Δθ）——先对齐再插值，让旧模型「升级」到新 release，官方仓 aimagelab/TransFusion；Model Fusion via Retrofitting（✅ 2507.00037，Luenam, Phoomraphee，2025-06-18）走「神经元中心 + 显著性加权」的融合（按层把各父模型的中间神经元分组成重要性加权的目标表征，匈牙利匹配或 k-means，`AndrewSpano/model-fusion-via-retrofitting/README.md:11`；审收补锚），官方仓 AndrewSpano/model-fusion-via-retrofitting。**四个已核实 ID 的总承接图（必答④）**：2301.01947 StitchNet 在 stitch 支（CKA 结构级判据）；2505.22697、2507.00037 在本支（参数级对齐的 2025 延伸——从「能不能平均」到「任务向量能不能迁移」「神经元怎么分组」）；2510.02348 mini-vec2vec 在 align 支（表征级线性映射）。四篇分居三支，恰好覆盖本族公理「先对齐后融合」的三个层级实例：**结构级（CKA）、参数级（置换/OT）、表征级（线性映射）**。与 01b 的衔接：merge 栈（Soup/TIES/DARE）假设坐标系已同——rebasin 正是那个被假设掉的前置步（ogkalu2 仓即把 re-basin 落到 SD 合并的实证）。

### 5.2 工具横评

| 仓 | 机制 | 成本 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| samuela/git-re-basin（520★） | weight/activation matching + STE；ResNet20/VGG/ResNet50 实验 | 需两模型同架构；匹配计算 O(L·n²) 级 | MIT | 2023-03 后停更 | clone ✅ |
| sidak/otfusion（155★） | OT/Wasserstein 神经元对齐 + 融合（modularized 层处理） | 需激活统计；ground_metric 可换 | 无 license 文件 | 2022-11 后静默 | clone ✅ |
| aimagelab/TransFusion（24★） | 任务向量 re-basin（Transformer 版 permutation spec + WeightMatcher） | 需新旧两版模型 + 校准集 | 无 license（视图已注） | 2025-07 活跃 | clone ✅ |
| ogkalu2/Merge-SD-…（147★） | Git Re-Basin 的 Stable Diffusion UNet 适配（PermutationSpec） | SD 模型对即可跑 | MIT | 2024-04 后静默 | clone ✅ |
| AndrewSpano/model-fusion-via-retrofitting（2★） | 神经元分组匹配 + 显著性加权融合 | 论文配套（ICML 2026 为 README 自述 `README.md:4`，abs 页无 venue ⚠️） | MIT | 2026-05 | clone ✅ |

精读四仓源码锚：git-re-basin `src/weight_matching.py:191` 定义 `def weight_matching(rng, ...)`（同目录 40+ 个 cifar/mnist/imagenet 实验脚本按 *_weight_matching / *_activation_matching / *_ste 成对组织）✅；otfusion `wasserstein_ensemble.py:45` 定义 `def get_wassersteinized_layers_modularized(args, networks, activations=None, eps=1e-7, ...)`——逐层做 OT 对齐再取均值的核心入口，ground_metric.py 提供传输代价 ✅；TransFusion `permutations/weights_matcher.py:83` 定义 `class WeightMatcher`、`:135` `_initialize_perm_indices`——Git Re-Basin 思想的 Transformer/任务向量重写 ✅；ogkalu2 `merge_PermSpec_SD1UNet.py:5` 定义 `def sdunet_permutation_spec()`（`:39` `permutation_spec_from_axes_to_perm(...)`）——把置换规范铺到 SD UNet 全层 ✅。

### 5.3 批判

① **「线性模式连通」的强假设未被普遍证实**：Git Re-Basin 论文自己报告 STE 只在部分设置占优、weight matching 在 ResNet50/ImageNet 仍有明显 barrier；置换对称只消除**离散**失配，连续失配（神经元旋转、冗余子空间）仍在——把 re-basin 当「合并万能前置」是过强引用 ⚡。② LLM 规模障碍：permutation spec 要覆盖注意力头/FFN 维度，匹配的二次成本与激活收集的显存成本在大模型上急剧上升，2025 年 TransFusion 也只在 CLIP/ViT-B 级验证——LLM 级 re-basin 仍是开放问题（见 §9）。③ OT Fusion 的软对齐在层宽不同时要先做宽度扩展（partition.py 处理分裂/合并），引入额外自由度。④ ogkalu2 仓是社区适配而非 NVIDIA/官方方法链，SD 的 GroupNorm/注意力层对置换不全部对称——其 PermutationSpec 是工程近似，合并质量依赖人工审 spec ⚡。⑤ Retrofitting 显著性加权依赖校准数据的分布代表性（`utils/fusion_utils.py:101` `normalize_activations` 直接归一化激活），分布漂移场景的稳健性未验证。

### 5.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 同架构两模型对齐后平均/插值 | git-re-basin（weight matching 起手） | 事实基准仓、算法三选可对比 |
| 层宽不同/要软对齐 | otfusion | OT 框架天然支持宽度不齐（partition 机制） |
| 模型版本升级（旧→新 release，注入增量能力） | TransFusion | 任务向量 re-basin 专为此设计（ICML 2025） |
| Stable Diffusion 权重合并失真 | ogkalu2 仓 | 现成 SD PermutationSpec，改 spec 即用 |
| 纯线性合并（无需对齐假设） | 转 01b 卡 merge 栈 | 本支不负责「混什么、怎么混」 |

## 6. latent 支：潜空间映射与反演——z→w mapping network 的直接家族

### 6.1 方法谱系

数学骨架：**潜空间映射 + 反演（inversion）+ 编辑方向发现**。StyleGAN（✅ 1812.04948，Karras, Tero，2018-12-12）引入 mapping network 把采样噪声 z 映射到风格空间 w（解耦风格控制）；StyleGAN2（✅ 1912.04958，Karras, Tero，2019-12-03）改良权重调制（modulation/demodulation 替代 instance norm）与路径长度正则——`G_mapping` 是本支同名源头（§1.2 义 A），代码默认 8 层映射 MLP、512 维 z/w（`NVlabs/stylegan2/training/networks_stylegan2.py:258` `mapping_layers = 8`；`:254` `latent_size = 512`）✅。映射的价值在**解耦**：z 空间受训练分布束缚（w 的线性可编辑性更好），所以后续编辑全部发生在 W/W+ 空间。随后「真实图像进潜空间」三连：pSp《Encoding in Style》（✅ 2008.00951，Richardson, Elad，2020-08-03）特征金字塔一次前向直接编码到 **W+**（每层独立 w 的扩展空间，分辨率任务上等效 18×512）；e4e《Designing an Encoder for StyleGAN Image Manipulation》（✅ 2102.02766，Tov, Omer，2021-02-04；SIGGRAPH 2021 系仓自述 `omertov/encoder4editing/README.md:1`，abs 页无 venue 注记）指出**反演-可编辑性权衡**：逐层距离之和的正则会把编码推向 W（每层同一 w）而牺牲编辑自由度，改用**平均距离**正则更编辑友好——这是本支最重要的负结果视角；ReStyle（✅ 2104.02699，Alaluf, Yuval，2021-04-06，ICCV 2021）改成残差式迭代精修（每步只预测对上一步 w 的残差修正，多步小步长收敛）。编辑侧三线：GANSpace（✅ 2004.02546，Härkönen, Erik，2020-04-06，NeurIPS 2020）在 w/StyleSpace 上做 **PCA** 发现可解释方向（少量样本即可估计方向）；StyleCLIP（✅ 2103.17249，Patashnik, Or，2021-03-31；ICCV 2021 Oral 系仓自述 `orpatashnik/StyleCLIP/README.md:1`，abs 页无 venue 注记）用 CLIP 文本驱动三种编辑模式（latent 优化/全局方向/文本映射）；PTI（✅ 2106.05744，Roich, Daniel，2021-06-10；ACM TOG 2022 系仓自述 `danielroich/PTI/README.md:1`，abs 页无 venue 注记）**枢轴调优**=反演+局部微调混合：先反演出 w_pivot，再只对生成器做围绕该枢轴的小步微调，换取「重建保真与编辑能力的双高」——单靠反演（快但失真）与单靠微调生成器（过拟合单图）都不行。空间化变体：StyleMapGAN（✅ 2104.14754，Kim, Hyunsu，2021-04-30，CVPR 2021；**abs 实题《Exploiting Spatial Dimensions of Latent in GAN for Real-time Image Editing》不含 "StyleMapGAN" 字样**）把 w 展开成空间特征图以支持局部编辑。

### 6.2 工具横评

| 仓 | 机制 | 地位 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| NVlabs/stylegan2（11186★） | 官方 TF 实现：G_mapping(8层MLP)+G_synthesis | 本支地基 | LICENSE.txt = Nvidia Source Code License-NC（非商业；GitHub 识别为 other，视图 license=none；审收更正原写「无 license 文件」） | 2024-05 后停更 | clone ✅ |
| eladrich/pixel2style2pixel（3353★） | pSp 编码器（W+ 一次成像）+ 迁移任务 | 反演事实标准之一 | MIT | 2022-10 后静默 | clone ✅（TRUE_100） |
| omertov/encoder4editing（999★） | e4e：平均距离正则编码器 | 编辑导向反演标准 | MIT | 2023-07 后静默 | clone ✅ |
| yuval-alaluf/restyle-encoder（1048★） | 残差迭代精修通用编码器框架 | 通用反演（非 StyleGAN 专属） | MIT | 2022-10 后静默 | clone ✅（TRUE_100） |
| orpatashnik/StyleCLIP（4116★） | CLIP 文本驱动三模式（latent 优化/全局方向/映射） | 文本编辑入口 | MIT | 2023-05 后静默 | clone ✅ |
| danielroich/PTI（927★） | 枢轴调优（反演+生成器微调） | 高保真编辑混合法 | MIT | 2024-08 后静默 | clone ✅ |
| harskish/ganspace（1796★） | w/StyleSpace PCA 发现方向 | 无监督方向发现 | Apache-2.0 | 2023-01 后静默 | clone ✅（TRUE_100） |
| naver-ai/StyleMapGAN（461★） | 空间化 latent（w→特征图）局部编辑 | 空间编辑变体 | NOASSERTION | 2021-10 后静默 | clone ✅ |

精读（源码锚）：`NVlabs/stylegan2/training/networks_stylegan2.py:251` 定义 `def G_mapping(...)`（`:166` 注释 `synthesis_func = 'G_synthesis_stylegan2'` 与合成网络配对）——z→w 的 8 层 MLP 及 leverage/标签注入选项在 此函数内 ✅；`haotian-…`（见 §7）。pSp 仓 `training/coach.py` 是训练总控（略读），e4e 同款 coach 结构（`omertov/encoder4editing/training/coach.py`），ReStyle 是两份同构副本 `yuval-alaluf/restyle-encoder/training/coach_restyle_{psp,e4e}.py`（审收更正：ReStyle 没有 coach.py）；GANSpace 的 DeepWiki 单元（16 页）确认 PCA 分析引擎为中心（4.2 PCA Analysis Engine）。

### 6.3 批判

① **反演-可编辑性权衡是本支第一性约束**（e4e 论文主题本身）：W 潜空间近的重建好但编辑僵，W+ 编辑自由但重建差——pSp/e4e/ReStyle 三连本质是在这条权衡曲线上选不同点，没有免费午餐；PTI 用微调绕过权衡，但代价是每图一次生成器微调（推理侧不可摊销），工程上只适合单图精修而非批量管线。② **逐仓细节坑**：pSp/restyle/e4e 三仓同门同构（pSp/e4e 是 `training/coach.py` 总控+configs 驱动，ReStyle 是 `training/coach_restyle_psp.py`/`coach_restyle_e4e.py`），预训练权重要各自到 release 拉取，互相不通用；StyleCLIP 的全局方向模式要先用 prompts 集估计方向，latent 优化模式单图数十秒级——交互谱两端性能差一个量级。③ **生态位已被扩散模型夺走**：本支 8 仓全部停在 2021-2024（pushed_at 证据），GAN 编辑的高分辨率天花板（StyleGAN2 1024²）与扩散模型+DDIM/null-text 反演路线相比已失去社区动能 ⚡——今天做「图像编辑」新项目直接选扩散栈是更优解，本支的价值转为**方法论遗产**（潜空间解耦、方向发现、迭代反演思想全部平移到 diffusion latent space）。④ StyleMapGAN 的「实时编辑」claim 依赖小模型配置；其仓 license 为 NOASSERTION，商用需自行清权。⑤ GANSpace 的 PCA 方向「可解释性」依赖人工命名，方向数与方差门槛的选择缺乏原则性指导（论文用 100 样本量级估计）。

### 6.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 复现/研究 GAN 潜空间机制 | NVlabs/stylegan2（+ada-pytorch/pytorch 实现，视图 also 列） | 官方实现、锚定 G_mapping |
| 真实图像→W+ 一次成像 | pSp | 特征金字塔最直接；MIT |
| 以编辑为目的的反演 | e4e | 权衡论文正主、平均距离正则 |
| 迭代式通用反演 | ReStyle | 残差框架不绑 StyleGAN |
| 无监督找编辑方向 | GANSpace | PCA 引擎成熟、Apache-2.0 |
| 文本驱动编辑 | StyleCLIP | 三模式覆盖交互谱 |
| 新项目图像编辑 | 转 diffusion 生态（本支遗产思想平移） | 生态动能已迁移 ⚡ |

## 7. align 支：跨模型表征对齐——把不同向量空间映射到一起

### 7.1 方法谱系

骨架分两层：**度量层**与**映射层**。度量层是 CKA（centered kernel alignment）《Similarity of Neural Network Representations Revisited》（✅ 1905.00414，Kornblith, Simon，2019-05-01，ICML 2019）：HSIC 基的表征相似度，linear CKA 把两个表征矩阵 X、Y 的跨协方差（HSIC(X,Y)）用各自自协方差（HSIC(X,X)、HSIC(Y,Y)）归一化，对表征的正交旋转与整体缩放不变——因此能跨网络比较「表征几何」而无需神经元对应关系；跨网络可比的性质使其成为 stitch 支的兼容度判据（StitchNet 直接用，`stitchonnx/CKA.py:36` 有活实现）也是本支对齐质量的评估基础；**CKA 是度量不是系统，无独立官方仓**（视图 generic skip 正确），实现散见于各工具仓。映射层两条路：①**训练式对齐（有配对数据）**——多模态缝合模块：BLIP-2 的 Q-Former（✅ 2301.12597，Li, Junnan，2023-01-30）用 32 个可学习查询向量（LAVIS 源码 `blip2_opt.py:50` `num_query_token=32` ✅）经交叉注意力从冻结视觉编码器抽特征、经全连接对齐到冻结 LLM 的词嵌入空间，官方实现在 salesforce/LAVIS（**在别的大仓里**）；LLaVA Projector（✅ 2304.08485，Liu, Haotian，2023-04-17，NeurIPS 2023 Oral）走极简路线：视觉特征经线性层或 2 层 MLP（`mm_projector_type` 默认 `linear`，`builder.py:34`/`llava_arch.py:73`；`mlp2x_gelu` 才是两层 MLP，`builder.py:40-46`；审收更正原写「默认 linear/MLP 二选一」）投影到 LLM 词嵌入——Q-Former 是「压缩式对齐」（查询瓶颈抽信息），Projector 是「直通式对齐」（保全部 token），两者的对照是 MLLM 设计的经典消融位。②**免配对对齐（2025 新线）**——vec2vec《Harnessing the Universal Geometry of Embeddings》（✅ 2505.12540，Jha, Rishi，2025-05-18；实题不含 "vec2vec"，vec2vec 是方法名——与 TransFusion 同一「方法别名当标题」模式）：GAN 式对抗训练学嵌入空间互译（无配对数据，README 实例为无监督 GTE↔有监督 GTR 的语义保持互译，translators 目录提供 Linear/MLP/AbsN 等多档 translator 架构）；mini-vec2vec（✅ 2510.02348，Dar, Guy，2025-09-27《mini-vec2vec: Scaling Universal Geometry Alignment with Linear Transformations》）**直接承接 vec2vec**：把对抗训练的非线性 translator 换成线性映射，效率提升数个量级（摘要自述 "by orders of magnitude in efficiency"；README 引 2505.12540 为前身，`README.md:3`）——承接链 vec2vec(2505.12540) → mini-vec2vec(2510.02348)，与 HYMA 的超网络路线构成「映射该多复杂」的光谱两端。

### 7.2 工具横评

| 仓 | 机制 | 成本 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| salesforce/LAVIS（11255★） | BLIP-2 Q-Former：32 查询×冻结双塔 | 大仓依赖（BSD-3）；2026-09 仍推送但 archived=1（视图已注） | BSD-3-Clause | 归档 | clone ✅（EXISTS，讲透AI-10K） |
| haotian-liu/LLaVA（25092★） | 2 层 MLP Projector（mm_projector） | 需视觉编码器+LLM | Apache-2.0 | 2024-08 后由 LLaVA-NeXT 系接棒 | clone ✅ |
| rjha18/vec2vec（296★） | 对抗 translator（translators/ 目录多态实现） | GAN 训练不稳定需调参 | 无 license | 2026-07 推送 | clone ✅（TRUE_100） |
| guy-dar/mini-vec2vec（19★） | 线性映射（单 notebook 复现） | 数个量级提速（论文自述） | 无 license | 2025-10 | clone ✅ |

精读（源码锚）：LAVIS `lavis/models/blip2_models/Qformer.py:968` 定义 `class BertLMHeadModel(BertPreTrainedModel)`——Q-Former 本体即此 BERT 变体（带查询 token 的交叉注意力）；装配在基类 `blip2.py:46-61` 的 `init_Qformer`（`:51` `add_cross_attention = True`、`:54` `BertLMHeadModel.from_pretrained`、`:57` `query_tokens`），`blip2_qformer.py:71` 调用它取 `self.Qformer, self.query_tokens`（审收补锚）✅；LLaVA `llava/model/multimodal_projector/builder.py:33` 定义 `def build_vision_projector(config, delay_load=False, **kwargs)`，`llava/model/llava_arch.py:36` `self.mm_projector = build_vision_projector(config)`、`:73` `mm_projector_type`（linear/MLP 两类）✅；vec2vec `translators/LinearTranslator.py`、`MLPWithResidual.py`、`AbsNTranslator.py` 等把 translator 架构做成可换模块（README：toml 配置驱动，`train.py` 主入口，另有 `ot_baseline.py` 提供最优传输基线对照——正好与 §5 的 OT Fusion 呼应）✅；mini-vec2vec 全仓就是一个 `linear_vec2vec.ipynb` + `generate_embeddings.py`——教学级最小复现。两个仓共同说明：该支目前只有论文复现物，没有框架级工程资产。

### 7.3 批判

① **免配对对齐的漂移风险**：vec2vec 无配对监督，对抗均衡点不保证语义保真（GAN 模式塌陷的老问题在嵌入空间同样存在），论文用下游任务保真度度量缓解——但「通用几何」假设（所有嵌入空间共享某几何结构）在异质模型（检索型 vs 生成型编码器）间的边界未经系统检验 ⚡。② mini-vec2vec 的线性映射上限由 2505.12540 的 universal geometry 主张背书：若两嵌入空间只差近似线性变换则线性足够——这恰是可证伪点（非线性更强的模型对会击穿），论文标题把该假设写进Scaling 一词，引用时要带上。③ Q-Former/Projector 是**有配对训练的对齐**，与 vec2vec 的免配对不可直接比优劣：前者有图文对照数据（成本在数据），后者零配对（成本在训练技巧与假设强度）——原清单把三者并列进「跨模型表征对齐」没错，但要分清监督信号来源。④ LAVIS 已归档（archived=1，ERRATA-FORMAL）：Q-Former 生态的实际维护在 HuggingFace transformers（blip-2 类），新项目应从 transformers 侧取实现 ⚡。⑤ 视图 note 称 vec2vec 为「Nasty CLIP 团队官方仓(ICLR 2025)」——abs 页无 venue 注记，ICLR 2025 未能核实（团队前作说法未核），引用以 arXiv 2505.12540 为准 ⚠️。

### 7.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 多模态缝合（视觉→LLM） | LLaVA Projector 范式（2 层 MLP） | 最简且被大量复现；或 Q-Former（要查询式压缩） |
| 嵌入模型互译（无配对数据） | vec2vec | 免配对 GAN 路线唯一成熟仓 |
| 嵌入互译快速基线/资源受限 | mini-vec2vec | 线性映射极低成本；先跑它当 baseline |
| 评估两模型表征是否可比 | CKA（1905.00414）+ 现成实现 | 度量标准；分析侧用法归 03 卡 |
| 新项目取 Q-Former 实现 | HuggingFace transformers（非 LAVIS） | LAVIS 已归档 |

## 8. 与原清单的勘误（内容级）

形式层（重复/改名/归档/未解析）引用 ERRATA-FORMAL.md 与 REPORT-A1-resolve.md，不重做。以下为**内容级**，每条：原清单/视图写法 → 核实结论 → 证据。

- **E1（重磅）`讲透mapping-networks` 组索引 README 三处描述全错**。写法：「Apple mapping-networks 论文（arXiv:2602.19134）官方 PyTorch 实现——从任意无向网络学习双曲/球面等度量嵌入的几何映射」（工人写作时 `~/ai/work4ai/讲透mapping-networks/README.md:3`；审收补注：该行已于 2026-11-28 05:3x 被主会话改正，旧写法仅存 `README.md:5` 勘误块）。核实：① abs 页（`_raw/c/02/arxiv-2602.19134.html`）作者 **Sen, Lord & Mukherjee, Shyamapada**（PDF 署名 NIT Rourkela，本机 P11 精读卡同证）——非 Apple；② 论文内容为 z→θ 权重生成（训练 d≪P 维隐向量经固定映射网络展开权重）——非图→度量嵌入；③ 仓 README 自述 "A **from-scratch** PyTorch implementation"——非官方实现。三处全错。该论文与 hyper 支同概念域（§2.1 远亲段）。
- **E2（重磅）视图 `goombalab/hnet` manual_adj「NVIDIA 官方 PyTorch Hypernetworks(NeurIPS 2018)」三处全错**。核实：论文 2507.07955《Dynamic Chunking for End-to-End Hierarchical Sequence Modeling》Hwang, Sukjun（2025-07-10），非 NeurIPS 2018；git log 作者邮箱 sukjunh@andrew.cmu.edu（提交者 GitHub noreply），非 NVIDIA；`grep -ri hypernetwork` 全仓 0 命中，机制非超网络。原清单「HNet von Oswald et al. 2019」的正主是 1906.00695（✅ ICLR 2020），其代码仓不在视图（goombalab/hypernetworks ls-remote 404）。**同名异物，本卡判 goombalab/hnet 不属本族**。
- **E3 原清单「HyperNAS 川大 / CVPR 2026」半证实**：论文**实存**（2509.18151《HyperNAS: Enhancing Architecture Representation for NAS Predictor via Hypernetwork》，Lv, Jindi，2025-09-16——arXiv API 检索补出，A1 时的「未检索到对应仓」仍成立：abs 页无代码链接）；但「川大」（abs 页无单位注记）与「CVPR 2026」（无 venue 注记）均**未能核实**。结论从「未见」升级为「论文实存、无官方仓、单位与 venue 待核」。
- **E4 原清单「H-embedding Hypernet 清华 / 2025」捏造疑似**：arXiv 全字段检索 0 命中；唯一近似命中《H+ Embedding: Harmonizing Global and Token-Level Retrieval…》（2608.00065）是检索系统论文、无超网络内容。判定：清单捏造疑似（或为内部项目名无公开产出）。
- **E5 原清单「Chunked Hypernetworks 开源复现／分块生成权重以压缩模型」未能核实**：arXiv 标题/全字段四种检索式均 0 命中「chunked hypernetwork(s)」独立论文；A1 记录的候选仓均为教程/实验仓（qu-gg ★25 等）。概念可追溯到 Ha 论文的 chunk 式生成，但**无独立可指工作**。
- **E6 原清单「Polyhistor / Grafting 社区／层嫁接与重组」应拆开**：Grafting 有真身——《Filter Grafting for Deep Neural Networks》（✅ 2001.05868，Meng, Fanxu，2020-01-15，abs comments「Accepted by CVPR2020」：给零初始化滤波器嫁接外部滤波器权重）；Polyhistor arXiv 0 命中，**捏造疑似**。合并行一半真一半无据。
- **E7 原清单「Firefly / NetMorph 社区」应拆开**：Firefly 实存——《Firefly Neural Architecture Descent: a General Approach for Growing Neural Networks》（✅ 2102.08574，Wu, Lemeng，2021-02-17，生长式可微 NAS，官方仓未核实）；NetMorph arXiv 标题检索 0 命中，**未能核实**。
- **E8 原清单「StitchNet 用 CKA 选片并缝合」证实**：abs 页原文「…CKA) as a compatibility measure to efficiently guide the select…」（`_raw/c/02/arxiv-2301.01947.html`）+ 代码 `stitchnet/stitchonnx/CKA.py:36 linear_CKA`。原描述成立 ✅。
- **E9 原清单「OT Fusion 开源」表述过弱 + 记忆 ID 陷阱记录**：OT Fusion 有确切论文——《Model Fusion via Optimal Transport》（✅ 1910.05653，Singh, Sidak Pal，2019-10-12，abs comments 注 NeurIPS 2020），sidak/otfusion 即官方仓（视图 desc 已写 NeurIPS 2020）。**注意**：常见记忆 ID 1910.04160 经现场核实是引力物理论文（`_raw/c/02/arxiv-1910.04160.html`），已弃用——再次印证任务书「记忆 ID 必核」纪律。
- **E10 视图 note「vec2vec = Nasty CLIP 团队官方仓(ICLR 2025)」未能核实**：abs 页（2505.12540《Harnessing the Universal Geometry of Embeddings》，Jha, Rishi，2025-05-18）无 venue、无团队注记；README 亦无。引用以 arXiv ID+实题为准，venue 说法弃用 ⚠️。
- **E11 StyleMapGAN「标题」勘误**：方法名 StyleMapGAN 的论文实题为《Exploiting Spatial Dimensions of Latent in GAN for Real-time Image Editing》（✅ 2104.14754，Kim, Hyunsu，2021-04-30，abs comments 注 CVPR 2021）——按标题检索会漏，按方法名+ID 检索才中（与 TransFusion 同模式）。
- **E12 原清单「Network Morphism 开源实现」半错**：论文实存（✅ 1603.01670，Wei, Tao，2016-03-05）但**无官方开源仓**（A1 已核候选全为 awesome 清单；本卡补论文 ID）。写「开源实现」无据，应写「论文方法无仓」。
- **E13 原清单「MorphNet 收缩-扩展循环重分配资源」描述正确，但注意同名异物**：erayyildiz/MorphNet 是形态学序列模型（A1 已核）；本卡补论文 ID 1711.06798（✅ Gordon, Ariel，2017-11-18）。视图 manual_adj 的「ICML 2018」未能由 abs 页证实（comments 无 venue 注记），引用建议写 arXiv 1711.06798 不写 venue。
- **E14 原清单「Model Stitching Lenc & Vedaldi / 2015」时间与性质**：可核实的源头论文是《Understanding image representations by measuring their equivariance and equivalence》（✅ 1411.5908，Lenc, Karel，**2014-11-21**）——等价性度量+差异综合的开山；「缝合」作为独立技术名词成形于后续文献，无独立官方仓。年份写 2015 与 abs 日期（2014-11）不符，建议按 1411.5908 的 2014 引用。

## 9. 开放问题与 2025–2026 趋势

- ✅ **2025 年 rebasin 线「任务向量化」转向（来源：arXiv abs 页，核实 2026-11-28）**：TransFusion（2505.22697，2025-05-28，ICML 2025）把对齐对象从「同架构独立训练」换成「新旧版本任务向量」；Retrofitting（2507.00037，2025-06-18）加层间配对与显著性加权。两者与 01b 的 merge 线正在合流——「版本升级」「能力注入」取代「多次训练平均」成为 re-basin 的主叙事。
- ✅ **2025 年 align 线「免配对嵌入互译」爆发（同上来源）**：vec2vec（2505.12540，2025-05-18）确立免配对对抗互译；mini-vec2vec（2510.02348，2025-09-27）以线性映射换数个量级效率。开放问题：universal geometry 假设在异质编码器（检索型 vs 生成型、双语 vs 单语）上的边界——mini-vec2vec 标题把假设写进 Scaling，是现成的可证伪实验位。
- ✅ **超网络复活但换了生态位（同上来源）**：HYMA（2507.10015，2025-07-14）与 HyperNAS（2509.18151，2025-09-16）都不是「用超网络训练大模型」，而是「用超网络生成**小模块**（connector/NAS 预测器）」——与 Ludwig combiner 的工程化路线一致：超网络作为通用训练范式已边缘化、作为模块生成器仍活跃 ⚡。
- ⚡ **LLM 级 re-basin 仍是空白**：现役证据止于 CLIP/ViT-B 级（TransFusion 仓内 vit-b16 目录）与 SD UNet 级（ogkalu2）；7B+ 模型的置换匹配成本（permutation spec 覆盖多头注意力）与激活收集显存是硬障碍——谁先给出 LLM 级低损耗重基准，谁就补上 01b 合并栈最大的前置缺口。
- ⚡ **latent 支成为方法论遗产**：8 仓全部停更于 2021-2024（视图 pushed_at），图像编辑动能已整体迁往扩散模型+其反演（null-text 类）；但「反演-可编辑性权衡」「方向发现」「迭代残差精修」三个概念全部平移到了 diffusion latent space——读这批仓的价值在思想不在工具。
- ⚠️ **Retiarii/NNI 归档后态射式 NAS 无活跃载体**：NNI 已归档（最后推送 2024-07）+ 主分支已无 `nni/retiarii/` 包目录（本卡 git ls-files 实证路径含 retiarii 的文件仅 1 个）——morphism 支当前**零活跃工具仓**，只有论文资产。

## 10. 引用清单

arXiv ID | 标题 | 首作者 | 年 | 状态 | 核实日期
---|---|---|---|---|---
1511.05641 | Net2Net: Accelerating Learning via Knowledge Transfer | Chen, Tianqi | 2015 | ✅ abs | 2026-11-28
1411.5908 | Understanding image representations by measuring their equivariance and equivalence | Lenc, Karel | 2014 | ✅ abs | 2026-11-28
1603.01670 | Network Morphism | Wei, Tao | 2016 | ✅ abs | 2026-11-28
1609.09106 | HyperNetworks | Ha, David | 2016 | ✅ abs | 2026-11-28
1711.06798 | MorphNet: Fast & Simple Resource-Constrained Structure Learning of Deep Networks | Gordon, Ariel | 2017 | ✅ abs | 2026-11-28
1812.04948 | A Style-Based Generator Architecture for Generative Adversarial Networks | Karras, Tero | 2018 | ✅ abs | 2026-11-28
1905.00414 | Similarity of Neural Network Representations Revisited | Kornblith, Simon | 2019 | ✅ abs | 2026-11-28
1906.00695 | Continual learning with hypernetworks | von Oswald, Johannes | 2019 | ✅ abs（ICLR 2020） | 2026-11-28
1910.05653 | Model Fusion via Optimal Transport | Singh, Sidak Pal | 2019 | ✅ abs（NeurIPS 2020） | 2026-11-28
1912.04958 | Analyzing and Improving the Image Quality of StyleGAN | Karras, Tero | 2019 | ✅ abs | 2026-11-28
2001.05868 | Filter Grafting for Deep Neural Networks | Meng, Fanxu | 2020 | ✅ abs（CVPR2020） | 2026-11-28
2004.02546 | GANSpace: Discovering Interpretable GAN Controls | Härkönen, Erik | 2020 | ✅ abs | 2026-11-28
2008.00951 | Encoding in Style: a StyleGAN Encoder for Image-to-Image Translation | Richardson, Elad | 2020 | ✅ abs | 2026-11-28
2102.02766 | Designing an Encoder for StyleGAN Image Manipulation | Tov, Omer | 2021 | ✅ abs | 2026-11-28
2102.08574 | Firefly Neural Architecture Descent: a General Approach for Growing Neural Networks | Wu, Lemeng | 2021 | ✅ abs | 2026-11-28
2103.17249 | StyleCLIP: Text-Driven Manipulation of StyleGAN Imagery | Patashnik, Or | 2021 | ✅ abs | 2026-11-28
2104.02699 | ReStyle: A Residual-Based StyleGAN Encoder via Iterative Refinement | Alaluf, Yuval | 2021 | ✅ abs | 2026-11-28
2104.14754 | Exploiting Spatial Dimensions of Latent in GAN for Real-time Image Editing（StyleMapGAN） | Kim, Hyunsu | 2021 | ✅ abs（CVPR 2021） | 2026-11-28
2106.05744 | Pivotal Tuning for Latent-based Editing of Real Images | Roich, Daniel | 2021 | ✅ abs | 2026-11-28
2209.04836 | Git Re-Basin: Merging Models modulo Permutation Symmetries | Ainsworth, Samuel K. | 2022 | ✅ abs | 2026-11-28
2301.01947 | StitchNet: Composing Neural Networks from Pre-Trained Fragments | Teerapittayanon, Surat | 2023 | ✅ abs | 2026-11-28
2301.12597 | BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models | Li, Junnan | 2023 | ✅ abs | 2026-11-28
2302.06586 | Stitchable Neural Networks | Pan, Zizheng | 2023 | ✅ abs（CVPR 2023 Highlight） | 2026-11-28
2304.08485 | Visual Instruction Tuning | Liu, Haotian | 2023 | ✅ abs | 2026-11-28
2505.12540 | Harnessing the Universal Geometry of Embeddings（vec2vec） | Jha, Rishi | 2025 | ✅ abs | 2026-11-28
2505.22697 | Update Your Transformer to the Latest Release: Re-Basin of Task Vectors（TransFusion） | Rinaldi, Filippo | 2025 | ✅ abs（ICML 2025） | 2026-11-28
2507.00037 | Model Fusion via Retrofitting | Luenam, Phoomraphee | 2025 | ✅ abs | 2026-11-28
2507.07955 | Dynamic Chunking for End-to-End Hierarchical Sequence Modeling（H-Net） | Hwang, Sukjun | 2025 | ✅ abs | 2026-11-28
2507.10015 | (Almost) Free Modality Stitching of Foundation Models（HYMA） | Singh, Jaisidh | 2025 | ✅ abs | 2026-11-28
2509.18151 | HyperNAS: Enhancing Architecture Representation for NAS Predictor via Hypernetwork | Lv, Jindi | 2025 | ✅ abs | 2026-11-28
2510.02348 | mini-vec2vec: Scaling Universal Geometry Alignment with Linear Transformations | Dar, Guy | 2025 | ✅ abs | 2026-11-28
2602.19134 | Mapping Networks | Sen, Lord | 2026 | ✅ abs | 2026-11-28
— | Phenomenological Reconstruction of f(T) Teleparallel Gravity（1910.04160，弃用候选的证据） | Hanafy, W. El | 2019 | ✅ abs（非 OT Fusion，勘误 E9） | 2026-11-28

**⚠️ 待核/未能核实的说法**（引文中出现但证据不足，已按零容忍原则处理）：vec2vec「ICLR 2025 / Nasty CLIP 团队」（E10）；HyperNAS「川大 / CVPR 2026」（E3）；Retrofitting「ICML 2026」（仅 README 自述）；MorphNet「ICML 2018」（E13）；H-embedding Hypernet / Polyhistor / NetMorph / Chunked Hypernetworks（E4-E7，见未能核实清单）。

## 11. 📌 下一步

**D 阶段 understand 候选仓（本卡视图内 graph 列全空，即全部无图谱）**：

1. `samuela/git-re-basin`（520★，MIT）——rebasin 支正主 + 2025 年 TransFusion/Retrofitting 的共同基线；代码规模适中（src/ 40+ 实验脚本 + 核心算法三文件），图谱可清晰分离「permutation spec / matching 算子 / 实验矩阵」三层，直接服务 01b 合并线的接口引用。
2. `ziplab/SN-Net`（247★，Apache-2.0）——stitch 支唯一工程化仓，least-squares 求解器+锚点谱系+四套 backbone 变体（stitching_deit/levit/resnet_swin/swin）适合图谱对比多变体的结构差异。
3. `rjha18/vec2vec`（296★）——align 支主线仓且已有 TRUE_100 DeepWiki（23 页），补图谱后可支撑「translator/discriminator/评估」三层与 mini-vec2vec 的对照研究。

**待核实清单（下一轮工人或主会话，均已在 §8 留证据）**：HyperNAS 的单位与 venue（需读 PDF 署名页，本卡不抓 PDF）；Firefly 2102.08574 与 Filter Grafting 2001.05868 的官方仓是否存在（需 GitHub search，本卡 core REST 配额未用但按纪律不扩张检索面）；von Oswald 1906.00695 的官方代码仓下落（goombalab/hypernetworks 已证 404，另有他址可能）；`讲透mapping-networks` 组索引 README 的三错描述应回写该组（属 agentic-books 线，非本线文件，仅在此登记）——**审收补注：已由 model-ops 主会话在 2026-11-28 05:3x 回写并加勘误块，此项办结**。

## 12. 〔图谱补核〕D 阶段源码级实证（2026-12-09 追加）
> 追加于 2026-12-09（主会话 glm-5.4）：D 阶段图谱单元的源码级实证回填，本节之前的原文未改。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引）；各条均为**静态读源码核实、未运行**（沿各单元 README 的口径）。展开见总纲 `00-overview.md` §9.2；入口目录均在 `work4ai/讲透宇宙/05-侦/讲透ModelOps/` 下。

- **知识层升级**：vec2vec／git-re-basin／SN-Net 三仓全链收官（图谱＋ONBOARDING 八节＋explain 6／6／7 篇，U:L8-10）；全景表「知识源」列的 `TRUE_100`／`REPO_DOCS` 是 2026-11-28 口径。
- **vec2vec**：8 种 translator style 里只有 identity／linear／res_mlp 三种能装配（`_make_adapters` 读 `transform.in_dim/out_dim`，全家族只有 `MLPWithResidual` 定义这两个属性）；训练循环没有对比损失（`contrastive_loss_fn`／`uni_loss_fn` 全仓零消费者）；similarity GAN 的判别器输入宽度是 2·bs 而 `latent_dim=cfg.bs`（被随仓配置的 0 系数掩盖）；eval 的 unsup 切片与训练重叠（直推式）；`environment.yml` 的 torch 是 CPU 构建（U:L34）。**当论文参考实现读，不当生产件。**
- **git-re-basin**：四处悬空导入 `from mnist_mlp_run import …`（现名 `mnist_mlp_train.py`），import 即 ImportError；`src/resnet.py:12` 的 `from common import …` 指向不存在的 `src/common.py`（ImageNet 线整条断）；CIFAR-10/100 两个 resnet20 weight matching 的 `__main__` 入口整段被注释；`parallel_cifar10_run.py:137-139` 的 clever 分支没做置换；`cifar10_resnet20_train.py:21` 反向依赖 CIFAR-100 版的 `NUM_CLASSES` 又在 `:31` 覆盖为 10（U:L35）。**核心算法可读、脚本层需修**——与总纲 §0 第 3 条「论文→库收编律」同向。
- **SN-Net**：四条线四套实现并存且文件名大量重名（`main.py`×5／`snnet.py`×4／`README.md`×5），读任何锚先归线；DeiT 线是模块级副作用设计（`stitching_deit/params.py:165` import 即 `parse_args()`、`logger.py:15-21` import 即建输出目录）；`stitching_deit/main.py:35-37` 调不存在的 `reset_latency_level`；`run_with_submitit.py:14` 调用全仓不存在的 `classification.get_args_parser()`；`stitching_resnet_swin/train.py:515` 把 `args.in_chans` 拼成 `in_chanes`；`setup.py:15` 让 pip 装的是仓内 timm fork，fork `swin/utils.py:88` 写成 `if C1 != C1`（恒 False）；Swin 线 `optimizer.py:98-123` 的 `set_weight_decay_stitch_v2` 组名与语义对调且零调用（U:L36）。L187 对「stitchable 红利依赖同源训练配方」的判断不受影响。
- 入口：`rjha18_vec2vec/`、`samuela_git-re-basin/`、`ziplab_sn-net/`（各八节＋explain）。
