# PromptFL: Let Federated Participants Cooperatively Learn Prompts Instead of Models — 精读笔记

## 元信息

- **论文**：PromptFL: Let Federated Participants Cooperatively Learn Prompts Instead of Models – Federated Learning in Age of Foundation Model
- **venue**：IEEE TMC 2024（vol.23 no.5, pp.5179-5194, 2024-05；DOI 10.1109/TMC.2023.3302410，Crossref 核验 2026-10）｜**本库选取 tmc/2024 rank 10**（引用 250+ 为 GS 口径〔caller 提供〕；Crossref 计数 142）
- **作者**：Tao Guo、Song Guo、Junxiao Wang、Xueyang Tang、Wenchao Xu（港理工 Computing / KAUST CEMSE；期刊版作者比预印本多 Xueyang Tang）
- **本地 PDF**：`data/venues/pdf/tmc/2024/0010-promptfl-let-federated-participants-cooperatively-learn-prom.pdf`
- **语料状态与诚实声明**：本地 PDF 实为 **arXiv:2208.11625v1（2022-08-24，9 页会议格式）**，非 TMC 期刊扩展版——本笔记全部数字出自该版本，期刊版新增内容未读、涉及处标〔V〕
- **抽取质量**：正文/表格/图注清晰可用；仅 Fig.4 逐柱 MB/秒数乱序，未逐项转录（幅度引图注口径）
- **作者自评**："the framework is technically very simple but effective"——定位是 proof-of-concept + 三维可行性论证（system/performance/privacy），而非方法创新

## 一句话与向外行解释

- **一句话**：把联邦学习的训练对象从"整个模型"换成"一段 soft prompt"——客户端在冻结 CLIP 上只学 p 个可学习向量（占参数 0.01%–0.1%），服务器只聚合这几 KB 的提示向量，通信/训练开销骤降且天然抗 non-IID 崩溃。
- **外行版**：联邦学习像一群人合写一本厚书，却每轮都把整本书寄给邮局汇总再寄回，邮费（带宽）贵到破产。PromptFL 改成：厚书（CLIP）一次性发下去永不再动，大家只合写一张便签（几百个数字），每轮只寄便签——邮费省两个数量级，便签上也不直接含任何人的照片。

## 问题

1. **FL 通信瓶颈**：标准 FL（FedSGD/FedAvg）每轮上传/下载全局模型，边缘带宽不足——论文设定 100M 模型、100 rounds 即 40GB 级双向传输，按 2021 全球移动网均值（54 Mbps 下/12 Mbps 上）需约 9 小时。
2. **边缘数据稀缺 + non-IID**：单用户标注数据极少且类分布异构，FedAvg 全模型训练在极端 non-IID 下坍缩（Table 2 实测：Finetuning-FL 从 ~90% 掉到 ~24%）；训练轮数拉长又与带宽问题复合。
3. **FM 时代的新错配**：FM（CLIP/BERT/GPT-3）适配力强但体量大——CLIP 训练耗 592 块 V100 × 30 天、AWS 百万美元级；端侧全参数微调在算力/RAM 上不可行，需要"轻量、可联邦化聚合"的适配物。
4. **隐私**：原始数据不能出域是 FL 底线；且梯度/参数更新本身可被反演（DLG，Zhu et al. 2019），上传物的信息含量必须单独审视。

## 设计（四件套）

**0. 背景机制（FL 三步循环 + CLIP 分类范式）**：

- FL 侧：server 每轮做 client selection（n 选 m，应对设备不稳定在线）→ 本地训练（下载全局 θ 与训练程序，算梯度 G=∂ℓ(X,y,θ)/∂θ；FedSGD 只共享最小梯度，FedAvg 本地多跑若干 epoch 再上传 θ+G——两者实质等价于共享 G）→ global aggregation（聚合 m 个更新、开启下一轮）；亦有 gossip/Braintorrent 类去中心化变体。**PromptFL 只替换"训练物"，聚合算子本身不动**。
- CLIP 侧：数亿 (图, 文) 对对比预训练，双塔按 cos 相似度配对；做分类器时把类名套模板（prompt template engineering，如 "picture of [class]"）再与图像嵌入比相似度——区别于枚举数字类别的传统分类器，CLIP"理解类的含义"。自动模板搜索分两派：**discrete/hard prompts**（真实词串，可读但受词表约束）vs **continuous/soft prompts**（直接在嵌入空间学向量）。

**1. 冻结 FM + Prompt Learner 分工**：

- 每客户端 = prompt learner（唯一可训练部分）+ 开箱即用 CLIP（image/text 双 encoder 全部冻结关梯度）。
- 文本侧输入形态 `[prompt vectors][class]`，prompt vectors 为 **p 个 d=512 维连续可学习向量**（d 与词嵌入同维，p 是超参；设计仿 CoOp/Zhou et al. 2021）。
- 分类 logits 取图像/文本嵌入 cos 相似度经 softmax（式 1）；训练目标 `max_{f_prompt} p_F(f_prompt(y+v_f)|x)`、梯度只回传 v_f（式 2），learnable 参数 0.1%（Rn50）/0.01%（Vit）。

**2. 为何选 continuous 而非 discrete prompts（论文两条理由）**：

- (a) 目的是让 FL 高效完成分类，不需要人类可读可解释，不必把 prompt 限制在自然语言词表；
- (b) 模板自带可调参数、能被用户数据调出来——与 FL 的梯度平均机制天然兼容。这正是"提示向量可聚合"的关键前提。

**3. 联邦化改道**：

- 服务器只聚合 prompt learner 的参数更新并回传（FedAvg 式平均），FL 的目标从"学模型 θ"整体改写为"学单一、静态、任务级的提示 f_prompt"；
- 作者明言当前 learner 只是桥，期待更复杂有效的桥接结构取代（自留的扩展口）。

**4. 隐私与 API 模式**：

- 上传物是 input-agnostic 的静态提示参数——作者强调其"只描述类与文本提示的关联、不直接含任何视觉特征嵌入"，且对训练数据不变（static/input-agnostic），据此论证"不比 FL 更不隐私"；
- **模型 API 模式**：用户拿私有图像查询只返回 logits/置信度的 API，因 backbone 冻结 prompt learner 仍可训练；可叠加 Datamix 类轻量安全推理。

**5. 多任务经济学（compatibility 论点）**：

- 同一冻结 CLIP backbone 可同时服务图像分类之外的目标检测（Gu et al. 2021）、视频理解（VideoCLIP）、VQA（Shen et al. 2021）——backbone 的下载/推理成本被多任务摊薄，prompt learner 才是每任务增量，"经济上占优"（TMC 移动场景的关键卖点）。

## 评估要点（仅录实际读到的数字）

- **主表（Table 2，4 数据集 × ResNet50/ViT-B/16 × IID/极端 non-IID）**：
  - Caltech101：IID 90.18/94.65 vs FT 90.02/93.1；non-IID 88.72/94.12 vs **29.78/29.89**；from-scratch IID 仅 32.41。
  - Flowers102：IID **FT 反超**（92.6 vs 88.14）；non-IID 66.3/74.75 vs 24.4/24.5。
  - OxfordPets：IID 88.5 vs 90.38（微输）；non-IID 87.03/89.51 vs 24.83/25.27。
  - Food101：IID/non-IID 均胜（78.0/78.1 vs 69.28/22.92）——四数据集中唯一 IID 也占优的。
  - from-scratch 的 non-IID 直接省略（作者："IID 已如此差，non-IID 只会更糟"）。
- **non-IID 稳健性（Fig.2）**：类重叠率 0%/10%/20%/50% 四档（p% 的类出现在多于一个客户端），PromptFL 基本持平——Caltech101 88.72→87.7→86.33→89.09、OxfordPets 87.03→88.4→87.22→88.33、Food101 78.1→78.66；50% 重叠在多数数据集/backbone 上略升；对照现有框架遇类分布偏移即"miserable stability"。
- **少样本与规模（Fig.3）**：shots 2/4/8/16 单调升（shots 为全体客户端合计口径，更贴近真实类不均衡）；客户端数 16/32/64 不敏感——Caltech101 16 shots 时各设置均 ~89%。
- **开销（Fig.4 图注口径）**：每轮上传通信 FT 最高为 PromptFL 的 **110×**；FT/scratch 收敛需 **2–3× 轮数**；同定长步数 GPU 训练时间 PromptFL 快约 **3×**；Food101 训练数据用量 FT 为 PromptFL 的 **250×**；GPU 显存亦有明显差距（逐柱数值乱序，幅度见原文）。
- **系统可行性（Table 1 纸面推算，假设 32 batch/1 本地 epoch/100 rounds/196 序列长/全精度）**：
  - 通信：PromptFL（150M CLIP）一次性下载 600MB ≈ 1.4 分钟 vs FL 40GB 上+下 ≈ 9 小时；
  - 训练 FLOPs："almost none" vs 4 TFLOPs（FL 训练 FLOPs=2×3×参数×epoch×batch×seq；推理=2×参数×seq，两法各 60/40 GFLOPs）；
  - 存储：600MB vs 400MB；硬件锚 Apple A15（1.5 TFLOPs、8GB RAM）——RAM 是主要瓶颈，作者寄望 offloading 推理/RAM 增长/tiny CLIP/量化。
- **实验环境**：PyTorch + 单卡 GeForce RTX 3090，SGD lr=0.001；四个数据集均为 CLIP 评测常用集（1 通用物体 Caltech101 + 3 细粒度 Flowers102/OxfordPets/Food101）。

## 批判性评估（Reviewer#2 视角）

1. **版本错位**：TMC 期刊版（16 页级）相对 arXiv v1 的扩展（数据集/设置/变体）不在本地语料，引用本笔记数字前须回查期刊版〔V〕。
2. **基线偏弱且有选择性叙述**：只比 FedAvg-FT 与 from-scratch，无 parameter-efficient 联邦对手（联邦 LoRA/prefix）、无 FedProx/SCAFFOLD 类 non-IID 缓解基线——FT 在极端 non-IID 崩到 24% 更像天真 FedAvg 的已知坍缩而非强对照；Flowers102/OxfordPets IID 落后 FT 被 "competitive" 措辞稀释；全文无多 seed 方差/显著性检验。
3. **隐私是定性论证**："not less private than FL" 依赖 input-agnostic 直觉，引了 DLG 却未做任何梯度反演实验；API 模式的 model extraction 风险仅一笔带过（引 Dziedzic et al.）——恰是后续 FT-PromptFL 等工作继续攻击的面。
4. **可行性未经实测**：Table 1 纯纸面推算（全球均值带宽、假想 rounds/epoch），无真机/无线测试床实验；100M（FL）vs 150M（CLIP）的对照口径不对齐。
5. **任务面窄、机制未解释**：仅 CLIP 图像分类；soft prompt 为何对 non-IID 稳健无理论或消融解释（猜测与"分类器权重空间的任务级重参数化"有关，〔V〕推测）；generative FM/LLM 的联邦 prompt 训练留白。

## 与知识库关联

- **`autodroid-mobicom24.md`（同目录）**：同一"prompt 工程替代重训练"思想的两面——AutoDroid 用 prompt+GPT-4 CoT 蒸馏给端侧 7B 注入能力（prompt→蒸馏，单机），PromptFL 用 soft prompt 让联邦端侧复用冻结 FM（prompt→聚合，多机）；共同点是把"改模型"换成"轻量知识注入"，且都面向移动/边缘算力约束。
- **`netllm-sigcomm24.md`**："只调轻量部分"的模型侧对应——NetLLM 调 input encoder+LoRA 适配网络任务，PromptFL 调 soft prompt 适配下游分类（LoRA 适配 vs prompt 调优互为镜像）；NetLLM 实测 prompt learning 塞非文本输入比结构化编码差 19.7%，提示 prompt 桥并非万能，与本文"桥简单故有效"的乐观叙事互补。
- **`agentic-ai-tutorial-jsac26.md`**：综述 Agentic 挑战"集中式控制扩展性差→分布式分层架构+联邦/群体智能"的落点——PromptFL 即 FM 时代联邦协作的最小可行单元（聚合物从模型缩到提示向量）。
- **TOPICS T7（`knowledge/TOPICS.md`，P2P 与新型网络协议）**：去中心协作谱系上，gossip/overlay 解决"节点间消息如何扩散"，联邦平均解决"节点间知识如何合并"——PromptFL 把合并对象压缩 3–4 个数量级，相当于"聚合平面"的协议级减负，与 T7 的控制/数据平面最小化思路同构。

## snowball 待读清单

1. **CoOp**（Zhou et al. 2021, arXiv:2109.01134）——prompt learner 设计的直接来源，理解 [prompt vectors][class] 形态与 p 的选取。
2. **FT-PromptFL**（INFOCOM 2026, DOI 10.1109/INFOCOM59046.2026.11571515，Crossref 已核）——feature 传输版 prompt FL，沿本文隐私/API 弱点继续的 forward 线。
3. **Deep Leakage from Gradients**（Zhu, Liu, Han, NeurIPS 2019）——补上本文未做的梯度反演实证，直接支撑 E2 实验。
4. **CLIP**（Radford et al. 2021, ICML）——cos 相似度分类范式的源头与 592×V100 训练成本出处。
5. **TMC 期刊版全文**（10.1109/TMC.2023.3302410）——核对期刊版新增实验后再把本笔记升级为终版。

## 实验扩展设计（E 级草案，建议挂 labs/T7 或新建 labs/fm-fed-labs）

- **E1｜通信节省的解析-模拟复核**：
  - 假设 H1 = 每轮通信量比 ≈ 可训练参数比（10^3–10^4 量级），与任务/数据无关。
  - 方法：解析推导 + 单机模拟 FedAvg 聚合（无 GPU，仅统计字节数）。
  - 判据/证伪：若模拟比值 <10×（存在 prompt 外的固定传输项），H1 证伪，"110×"口径需加条件限定。
- **E2｜prompt 更新的梯度反演攻击**：
  - 假设 H2 = soft prompt 梯度因 input-agnostic 而泄漏少于全模型梯度。
  - 方法：对同一 batch 分别在 (a) FT 全模型更新 (b) prompt 更新上复现 DLG，比较重构图像的 PSNR/SSIM。
  - 证伪点：若 (b) 重构质量与 (a) 相当，"not less private than FL" 的辩护被实证削弱。
- **E3｜优势边界测绘**：
  - 假设 H3 = PromptFL 优势区限于 non-IID × 少样本 × 弱带宽交集，IID/数据充足时 FT 反超（Flowers102/OxfordPets IID 已现苗头）。
  - 方法：扫 (shots 2–16) × (类重叠 0–50%) × 带宽三维网格，绘精度-通信成本 Pareto 前沿。
  - 证伪点：若极端 non-IID + 16 shots 下 PromptFL 仍系统性低于 FT，则"少样本+异构稳健"主张不成立。
