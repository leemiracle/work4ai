# 《Building AI Systems with Python》逐章详解

- **书名**：*Building AI Systems with Python: Practical Machine Learning and Agentic Workflows with Python and PyTorch*
- **作者**：Martin Hander（Ph.D., LIGS University；15 年企业软件/分布式系统/云原生经验）
- **出版社**：Apress，© 2026；ISBN-13 (electronic) 979-8-8688-2758-7；DOI 10.1007/979-8-8688-2758-7
- **规模**：447 页（PDF 物理页），七部 38 章

**一句话定位**：一本面向"要上线"的 AI 工程全书——从 NumPy/Pandas 基线一路讲到 agent、多 agent、MLOps/LLMOps 与六个行业落地 playbook，核心信条是 "boring is beautiful"（耐用的系统胜过聪明的 demo）。

## 全书脉络（七部的用意与相互关系）

作者在 Introduction 自述：AI 已经不是拿来 demo 的新奇玩意，而是你要运营的基础设施；本书写的是"让它无聊而可靠地跑下去"的纪律 (p.26)。一个"AI 系统"必须同时有五件事：契约（schema 化的输入输出）、训练故事（可复现）、评估故事（不被自欺的度量）、运营故事（延迟/成本/回滚/on-call）、安全故事（失效模式与真正跑起来的 guardrails）(p.26)。

七部结构与真实项目的生长顺序一致 (p.29)：

1. **Part I Foundations That Ship（Ch1-5）**：数据、基线、评测、工程结构、PyTorch 优化循环——"训练循环不许说谎"的地基。
2. **Part II Modern Architectures（Ch6-10）**：transformer / diffusion / 多模态 / 经典模型 / RL，选的是"你真会用"的架构，不丢掉 ship 的主线。
3. **Part III LLMs and GenAI in Practice（Ch11-17）**：LLM 基础、高效适配、prompt、RAG、工具调用、评测可观测、负责任 AI。
4. **Part IV Agentic AI and AI Agents（Ch18-25）**：全书重心——controller、记忆、工具环境、多 agent、可靠性确定性、agent 评测、实验到生产、serving。
5. **Part V MLOps and LLMOps（Ch26-29）**：性能工程、监控漂移、成本、合规审计。
6. **Part VI Edge/On-Device/Enterprise（Ch30-32）**：边缘部署、企业系统集成、GenAI 安全。
7. **Part VII Patterns and Playbooks（Ch33-38）**：客服 bot、代码助手、分析 copilot、电商营销、自主运维 RPA、企业搜索 RAG 六个端到端参考实现。

贯穿性的重复模式：clean interface、evaluation harness、guardrail、每章的 "What to Ship" 清单 (p.28)。作者立场鲜明：反复强调基线优先、把安全与隐私当产品需求、设计要为回滚而不是完美。

**页码口径**：本文引用一律用 PDF 物理页（`<!-- p.N -->` 锚）。书内印刷页码与 PDF 物理页无恒定差（前部约差 14 页、后部差 4-5 页），印刷页码不采用。

---

# Part I Foundations That Ship

## Ch1 ML for Builders（p.32-38）

**主旨**：给全书定下"每个项目实际起点"的节奏——脏表、deadline、要能 ship；用 NumPy/Pandas/scikit-learn 基线建立"让证据告诉你下一步改数据、特征还是模型"的工作循环。

**核心概念与方法**：
- §1.2-1.3 NumPy 与 Pandas 的分工：NumPy 提供数组化思维（"想写 for 循环时，你离一个干净的 NumPy 表达式只差一次重写"）；Pandas 把 DataFrame 当"你控制的 schema"而非随意生长的列袋——读入时锁 dtype、尽早暴露缺失值、groupby/merge 后刻意 reset index（"一个意外的 index 是许多微妙 bug 的开端"）(p.33-34)。
- §1.4 可信基线：`Pipeline` + `ColumnTransformer` 保证预处理只在训练折内学习（leakage-safe），切分一次、在训练部分交叉验证、holdout 只在出结果时碰一次；换模型时只换 estimator 不动 pipeline，保证 apples-to-apples 比较。正样本稀少时用 PR-AUC，做二值决策时最终要选阈值并度量真实业务成本 (p.34-36)。
- §1.5 bias/variance 去神秘化：训练与验证都差=高 bias（特征没讲出故事）；训练好验证差=高 variance。诊断不需要仪式——用 10%/25%/50%/75%/100% 五个点画 learning curve 就够决定"追数据还是追架构" (p.36)。
- §1.6 数据中心论："模型可互换，数据不可"。许多"模型问题"其实是标签问题（漏负例、延迟正例）；特征工程要尊重因果与时间（rolling aggregate 只用预测时刻可得的信息），时序问题用 forward-chaining split。"Leakage 不是罕见的失效模式，不设防它就是默认结局" (p.36)。
- §1.7 卫生：schema/dtype/range 断言（age ∈ [0,120]、target 二值），几行 assert 就能在模型跑起来之前拦住改名列、坏导出、不可能值 (p.37-38)。

**批判性评估**：作为开篇章内容正确但极为常规——NumPy/Pandas/ sklearn 基线是任何入门书都有的内容，本书的差异化只在于把"leakage 防线"和"换一件东西"的对照纪律提前讲。文本层有明显编辑缺陷：§1.7 中 "Record the parameters and scores for each run…" 一段原文重复出现两遍 (p.37)，PDF 文本层代码示例大量代码行被提取成空白（如 `train_test_split` 的参数体、`ColumnTransformer` 内容全部缺失），说明示例代码在文本层不可直接复跑，读者必须依赖 GitHub 源码仓。

**金句**：「A project that can't be rerun isn't a project; it's a story.」（跑不起来的项目不是项目，是故事）(p.37)；「Leakage is not an exotic failure mode; it's the default unless you defend against it.」(p.36)

## Ch2 Data Engineering for ML（p.39-53）

**主旨**：ML 项目成败在数据管道而非模型聪明程度；本章铺一条从 Pandas notebook 到 PyTorch 干净喂数的路：DataFrame → Arrow/Parquet → Dataset/DataLoader → torchdata 流式，外加弱监督与安全合成数据。

**核心概念与方法**：
- §2.2 节奏论：早期清洗在 Pandas 做，冻结成 Parquet（列存、压缩、快扫描），再用 `pyarrow.dataset` scanner 按需读列、谓词下推到 row group——这是"探索期 Pandas"与"高效训练管道"之间缺失的生产步骤 (p.40-41)。转 tensor 的时机要贴近模型，避免 dtype 漂移 (p.42)。
- §2.3 Dataset/DataLoader 契约：Dataset 只回答"有多少条、给第 i 条"，DataLoader 管 batching/shuffle/多进程/pin_memory；`__getitem__` 要简单确定性，重活（I/O、join、过滤）放在这之前 (p.42-43)。
- §2.4 torchdata DataPipes：FileLister→FileOpener→CSVParser→Mapper→Shuffler(buffer 100k) 的声明式流，`sharding_filter` 让每个 worker 拿唯一分片，parser/mapper 保持无状态即可 scale-out (p.43-44)。
- §2.5 三域加载：torchvision（train/eval 变换显式且确定性）、torchaudio（早重采样到 16kHz+log-mel，变长序列在 collate 里 pad）、文本（作者**避开 torchtext** 改用手写 mini tokenizer+Counter 词表，理由是"避免版本特定的库问题"）(p.44-47)。
- §2.6 弱监督：Snorkel 精神的几十行实现——三个 label function（可弃权 ABSTAIN），投票产生软标签+置信度；训练时目标为概率、按置信度加权 BCE (p.47-49)。作者定位克制："这不能替代真标签，但常能给出有用起点并指出人工复核该聚焦哪里"。
- §2.7 合成数据：目标是补 slice 覆盖与压力测试而非美化指标。五步离线工作流：采样真实行抽结构化 facts→LLM 生成 k 个保事实变体→规则/分类器质量门→对训练语料 n-gram/embedding 去重→存 Parquet 且 `source="synthetic_llm"` 可审计；永不进测试集，混合比例从低调起慢拧 (p.51)。
- §2.9 护栏四件套：固定种子、schema/range 断言、时间切分防泄漏（80 分位 cutoff）、source 列追踪合成/弱监督行 (p.52-53)。

**批判性评估**：本章最有价值的是"同一 synthetic customer-events 数据集贯穿全章"的连贯设计（生成→Parquet→Dataset→弱监督→合成增强复用同一 schema），这在拼装感浓重的 AI 书里少见。但技术选型有过时风险：torchdata 的 DataPipes 路线在 2023 年后已被官方标记为不再推荐维护（书 2026 年出版却仍作为主推方案，且正文自己也承认 torchtext 有"版本特定的库问题"），读者照抄会踩生态弃坑。弱监督一节的 `iterrows()` 实现是性能反模式（作者未提）。`Faker.seed(0)` 的用法依赖较新版本 Faker。

**金句**：「Most ML projects rise or fall on the quality of the data pipeline, not the cleverness of the model.」(p.39)；「The goal is not to inflate your metrics; it's to balance coverage and stress-test the model.」（合成数据的目标不是美化指标）(p.49)

## Ch3 Evaluation, Testing, and Measurement（p.54-61）

**主旨**：前三章给了基线和干净管道，本章解决"信心"——把"好"定义清楚、每次用同一种方式度量、在用户之前抓到回归。

**核心概念与方法**：
- §3.1 torchmetrics：手写 metric 会漂移和重复计数；用 `MetricCollection`（AUROC + f1_at_05 + acc_at_05 + ECE）随模型一起放 device、epoch 间干净 reset；DDP 下要开 `sync_on_compute`。关键纪律：**同时记录曲线指标（AUROC/PR-AUC）和工作点指标（阈值化的 f1/acc），否则会"赢了曲线输了工作点"**；ECE 校准误差几乎零成本，却能告诉你 0.8 的概率是否真的等于 80% (p.54-56)。
- §3.2 pytest：ML 代码就是软件。四类契约测试——shape/dtype、固定种子下的确定性、loss 非 NaN、"golden 输入仍预测同类"；参数化 float32/float16 双跑；慢测试打标记保 CI 有快速 smoke 套件；种子放进 fixture (p.56-57)。
- §3.3 Hypothesis property-based testing：对 normalization、collate、tokenizer 这类"必须吞下怪但合法输入"的代码，用随机生成输入+自动 shrink 到最小反例——"shrink 出的小反例，往往比生产日志里的失败好 debug 得多" (p.58-59)。
- §3.4 Golden set：几十到几百条人审案例进 repo（JSONL：输入+期望类+期望概率±容差），固定模型路径、关闭随机性、断言 class/top-k/margin 而非每个小数。**Golden set 不是测试集——绝不能用于模型选择，它是回归护栏和与业务方的活契约**（如"这些安全样例必须永远被拒"）(p.59-60)。
- §3.5 A/B 试验纪律：先定 OEC（如任务成功率）+guardrail 指标（延迟/错误率/安全旗标）；随机化单元要切断干扰；样本量用正态近似算功效而不是拍脑袋（给了 `n_per_arm` 函数：基线 10% 转化、检出 5% 相对提升需多少用户/臂）；盯 SRM（sample ratio mismatch）；预注册分析防 p-hacking；不许每小时偷看"显著就停"（膨胀假阳性），要监控就用序贯法（SPRT/alpha spending）并事先承诺；1-5% canary 先行。**离线-在线对账：若离线分与 OEC 长期不相关，改离线指标，而不是怀疑 A/B** (p.60-61)。

**批判性评估**：这是 Part I 质量最高的一章——把"评测栈"分成五层（metric/test/property/golden/A/B）且每层都给可执行物。局限：A/B 功效计算只覆盖二值指标的近似，对连续指标、异方差、网络干扰（社交产品）未展开；golden set 的"容差"如何选没有给出方法。对 agent 读者而言，本章是 Ch16/Ch23（LLM 评测、agent 评测）的骨架原型，作者在后续章确实复用了这套分层。

**金句**：「Don't peek every hour and "stop when significant" — that inflates false positives.」(p.61)；「Golden sets aren't your test set. Never use them for model selection.」(p.60)

## Ch4 ML Software Engineering（p.62-74）

**主旨**：模型一旦重要，就活在由没参与过你 notebook 的人维护的代码库里；本章讲让这个过渡不痛的工程底盘——src/ 布局、pyproject.toml 单一事实源、ruff/mypy、Typer 薄 CLI、notebook 与 repo 的健康关系、可复现环境。

**核心概念与方法**：
- §4.2 结构：src layout（`src/mlproj/` 下 data/features/models/training/eval/cli.py）防根目录误 import；模块边界即导航图——I/O 与数据契约在 data/、确定性特征代码在 features/、模型定义在 models/、训练循环在 training/；**CLI 调用模块而非重新实现；notebook 与 shell script 保持薄，"用包，而不是变成包"** (p.62-64)。
- §4.3 pyproject.toml：metadata/依赖/entry points（`mlproj = "mlproj.cli:app"`）/ruff-mypy-pytest 配置一处可见；optional-dependencies 分 dev 组与 serve 组 (p.64-66)。
- §4.4 ruff+mypy 经 pre-commit 挂钩；mypy 对自己模块 strict、对第三方宽松；给 config 和数据行加 TypedDict/Protocol——"mypy 第一次替你抓住列改名时，它就回本了" (p.67-68)。
- §4.5 Typer CLI 哲学：**CLI 是用户界面，应"薄、声明式、无聊"——只做参数解析、日志、调用可从任何地方 import 的 SDK 函数**；模式浮现："config 进，artifacts 出"，CLI 不碰数据湖、不藏魔法默认值 (p.68-69)。
- §4.6 notebook 纪律：notebook 是 SDK 的客户端；Jupytext 配对以便 diff；输出剥离入库；**"当一个 cell 稳定成可复用的想法，就晋升进 src/ 再 import 回 notebook"——这个习惯把一次性实验变成别人能继续建设的代码库** (p.69-70)。
- §4.7 复现=环境+随机性两半：uv（`uv init/add/sync/run`）或 conda-lock；lockfile 必须入库；`Settings`（pydantic）集中 seed/device/batch size，`set_deterministic(settings.seed)` 进程启动时调用一次，完整 Settings dict 随 checkpoint 落盘 (p.70-72)。
- §4.8 工件结构：`runs/<run_id>/{config.toml, metrics.json, model.pt, report.html}`——无论用 MLflow/W&B 还是自制目录，**关键是人能找到并重放一个结果** (p.73)。

**批判性评估**：内容正确、与时俱进（uv 优先、ruff 一体化），但面向的读者画像摇摆——§4.1/§4.3 反复出现 "For beginners / You do not need to memorize" 式的安抚语句，与 Introduction 里"写 Python 舒服、训过至少一个模型"的读者设定不匹配，暴露了出版社拉低门槛的编辑痕迹；这也解释了 Ch1 的段落重复问题：本书部分章节明显经过"降级改写"而未清干净。对 agent 开发者，本章的薄 CLI/厚 SDK、config 进 artifacts 出、晋升 cell 纪律直接适用于 agent 代码库组织。

**金句**：「By the time a model matters, it's living inside a code base — versioned, tested, and shipped by people who weren't in the room when you wrote the notebook.」(p.62)；「A pattern emerges: config in, artifacts out.」(p.69)

## Ch5 Optimization 101 in PyTorch（p.75-89）

**主旨**：训练是谈判——模型提参数、数据还价、optimizer 居中调停成千上万次；本章讲 PyTorch 优化的"机械共情"：autograd、数值稳定的自定义 loss、scheduler、正则、混合精度、早停。

**核心内容（对后续 agent 章相关的部分为主）**：
- §5.2 autograd 三习惯：缓存预测用 `detach()`、避免破坏 backward 所需值的 in-place 操作、评估期 `torch.no_grad()`；"only the last forward pass's graph is kept"，一次 forward 一次 `backward()` 除非刻意 `retain_graph=True` (p.76-77)。
- §5.3 数值安全：focal loss 从 logits 实现而非概率（`binary_cross_entropy_with_logits` 内部稳定合并 sigmoid+log）；label smoothing 0.1 治过自信、改善校准——这两个技巧在后续 LLM 奖励模型/分类头场景直接复用 (p.77-79)。
- §5.4 scheduler：cosine（预算已知）/One-Cycle（定预算快收敛，按 batch 步进）/Plateau（验证驱动，按 epoch 后步进）；"选一个 schedule 接一次线；叠多个 scheduler 很少有用且常添乱" (p.79-80)。
- §5.5 正则四钮：AdamW 解耦 weight decay（≠往 loss 加 L2）、dropout 放在过拟合部位（常在 head 附近）、增广优先（"表达领域真理的正则通常碾压通用罚项"）、梯度裁剪只在 AMP unscale 之后、只防罕见尖峰 (p.81)。
- §5.6 AMP：autocast 包 forward、GradScaler 包 backward/step；新 GPU 用 bfloat16 更稳（scaler 可省）、旧 GPU 用 float16；**评估也保留 autocast（matmul 提速）但不做 scaling**；NaN 时降 LR/关激进正则/退全精度定位 (p.81-83)。
- §5.7 早停不自欺：三参数 mode/patience/min_delta——**min_delta 的意义是"验证指标每 epoch 都会抖，小阈值防止把噪声存成'改进'"**；验证集小就多 epoch 平均再判 (p.83-85)。
- §5.9 杠杆总结：实践中的"优化问题"最终归结为四根杠杆——步长随时间（scheduler）、容量罚项（正则）、数值格式（AMP）、在过拟合前停 (p.88)。

**批判性评估**：作为 600-1000 字口径的 ML 基础章，它对已有 PyTorch 经验的读者是复习材料。与 agent 线的关联点：focal loss/label smoothing 会出现在 LLM 分类与奖励建模；NaN-降级排查法与 Ch22 可靠性章的"优雅降级"思想同源；"四杠杆"框架是把调参问题去神秘化的好表达。技术时效性上 `torch.cuda.amp.GradScaler` 导入路径在 PyTorch 2.4+ 已迁至 `torch.amp`，书中写法一年内有 deprecation 风险。

**金句**：「Training is just negotiation: your model proposes parameters, the data pushes back, and the optimizer splits the difference — thousands of times — until they reach a workable truce.」(p.75)

# Part II Modern Architectures

## Ch6 Transformers in PyTorch（p.91-101）

**主旨**：transformer 就是"带模式的 tensor 管道"——normalize→attend→residual→normalize→MLP→residual；一旦这个模式清晰，KV cache、长上下文、MoE 都只是同一主题的变奏。

**核心内容**：
- 三级抽象阶梯 (§6.8)：`F.scaled_dot_product_attention`（SDPA，自动选 Flash/Mem-Efficient kernel）→ `nn.MultiheadAttention`（打包投影/多头/重组）→ pre-norm TransformerBlock（现代实现用 pre-norm 因训练更稳，residual 保留输入通路让每个子层学"修改"而非全新表示）→ HF 整架构 → KV cache/长上下文/MoE 是叠加的 scaling 战术 (p.91-100)。
- KV cache (§6.5)：无 cache 时自回归解码每 token 重算整个 prefix 的 attention；cache 按 layer/head 存 past K/V，形状 `[batch, n_heads, past_len, head_dim]`；内存 O(layers×heads×past_len×head_dim)，GQA 通过减少 K/V 头数砍 cache (p.96-97)。
- 长上下文三桶 (§6.6)：位置外推（RoPE 旋转/ALiBi 距离偏置，RoPE 可做 position interpolation）、稀疏与局部（sliding-window band mask、chunked prefill 使内存随上下文线性）、压缩与检索（总结旧段/offload 给 RAG；serving 侧 paged attention/KV paging）。作者裁决："没有银弹，按流量选——短聊天流 KV 高效解码就够，用户贴 PDF 就规划 chunked prefill+windowed+优先检索而非暴力" (p.97-99)。
- MoE (§6.7)：router 送 top-k 专家，参数容量涨而每 token FLOPs 近似不变；真实实现要 top-2 routing、capacity factor、batched dispatch kernel、auxiliary entropy+balance loss；toy 代码用 naive loop 并自注"真实模型必须换成 batched scatter/gather" (p.99-100)。

**批判性评估**：阶梯式组织是好的教学法。文本层暴露一处编辑事故：§6.4 末尾赫然写着 "In the current Hugging Face documentation, the evaluation cadence argument is eval_strategy, so using evaluation_strategy can raise the error **the reviewer reported**"——技术审稿人的意见被原样缝进正文，坐实了本书部分章节是"审稿修补稿"而非重写稿。SDPA/MoE 内容本身正确但浅；对 agent 线读者的主要价值是 KV cache 内存直觉（长会话 agent 的成本根源）与"检索优先于暴力长上下文"的裁决。

**金句**：「Transformers are just tensor plumbing with a pattern.」(p.91)；「There's no silver bullet; pick the trick that matches your traffic.」(p.99)

## Ch7 Diffusion and Generative Media（p.102-109）

**主旨**：以 diffusers 为主线把文生图做成可上线的服务：pipeline 组装、ControlNet 结构控制、LCM 蒸馏提速、三段式安全护栏。

**核心内容**：SDXL pipeline 四个关键旋钮——scheduler（Euler a/DPM++ 2M Karras 低步数高质感）、fp16、guidance scale（模型"听 prompt 的力度"）、步数；`enable_vae_tiling`/`attention_slicing` 省显存 (p.102-103)。ControlNet 并行控制分支吃 Canny/OpenPose/depth 等结构提示，可多 ControlNet 叠加+LoRA 换风格 (p.104-105)。LCM：20-50 步压到 1-8 步，加载 LCM LoRA+换 LCMScheduler 即免训练提速 ~5-10× (p.105-106)。安全护栏三段：prompt 审核块（policy+regex+语义相似，边缘案例走"安全改写"路径）、生成时 safety checker（CLIP-based NSFW）、生成后检查（NSFW 分类器/人脸检测/C2PA 溯源标记）；全部包进一个 wrapper 保证每次调用同路径并留审计日志——"为了省显存关掉内置 checker 就必须换上自己的检查，不许裸奔上线" (p.106-108)。

**批判性评估**：§7.5 的三段护栏+统一 wrapper 是生成式媒体安全工程的可迁移模板（其"块列表 regex 只是示例"的自我标注诚实）。局限：示例 blocklist（`\bchild\b` 等）过于玩具化，对真实对抗性 prompt 无防御力，作者未讨论语义绕过；LCM 数字 5-10× 是经验值无基准。对 agent 线的意义有限，但"护栏在管道的三个位置、统一路径、决策留痕"思想与 Ch17/Ch32 一脉相承。

**金句**：「Tie them together in one wrapper so every call follows the same path, and log decisions for audits.」(p.106)；「When someone asks, "Why did this image appear?" you'll have an answer — and a knob to turn.」(p.109)

## Ch8 Multimodal Learning（p.110-118）

**主旨**：多模态两类栈——CLIP 式视觉-语言对齐（双编码器+对比 loss）与音频管线（加载/变换/ASR/TTS），用 torchvision/torchaudio 加预训练模型快速拼出可用的语音-视觉回路。

**核心内容**：CLIPMini 教学实现——ResNet18 图像塔+mini Transformer 文本塔投影到共享空间，对比 loss 拉近配对推远错配，in-batch 负样本免费；zero-shot 分类=`zi @ zt.t()` 对 "a photo of a {class}" 提示打分；"让 CLIP 生效的诀窍是规模：多样提示、强增广、大而乱的语料" (p.110-112)。torchaudio 纪律：早重采样 16kHz、log-mel、pad_sequence collate、SpecAugment 增广 (p.114-115)。ASR 走预训练 wav2vec2-CTC，工程边角=VAD 切长音频、数字日期归一化、域内 WER 评测集、流式用重叠上下文分块再拼 (p.115-116)。TTS=声学模型+ vocoder 分离，文本前端缓存+ vocoder 常驻 GPU 提延迟，合成前加脏话/PII 过滤 (p.116-117)。语音-视觉回路四步：ASR→按需视觉编码→组答案→TTS，每步给超时预算 (p.117)。

**批判性评估**：定位诚实——"训练循环与数据卫生比选用哪家模型更重要"（the training loop and data hygiene matter more than the logo）。正文自曝一次修正痕迹：TTS 一节承认改用 HF pipeline 是因为"依赖一个不存在的 AutoModelForTextToSpeech 类"——说明初稿有凭空 API 的幻觉代码，审稿后被替换；这类"防御性措辞"全书多处出现。多模态 VLM（LLaVA 式）完全缺席，2026 年的书停在 CLIP 时代，是明显的内容时滞。

**金句**：「The trick that makes CLIP work well is scale.」(p.112)；「Evaluate on slice-specific sets: accents, microphones, environments.」(p.117)

## Ch9 Classical Models That Still Deliver（p.119-128）

**主旨**：生产价值大头的仍是经典 ML——双塔召回、面板预测、LightGBM×Torch embedding 混合、稳得住的异常检测；"这些模式故意无聊——而且还在赚钱"。

**核心内容**：双塔召回 (§9.1)：user/item 双编码器+温度对比 loss，in-batch negatives（batch 内其他 item 免费当负例），serving 预计算 item 向量入 FAISS ANN 毫秒级 top-K；负采样防泄漏（负例必须是当时戳未交互的 item）+forward-chaining 评测；冷启动回退 popularity/内容相似。指标 recall@K/NDCG@K+下游 CTR A/B，盯长尾曝光 (p.119-121)。面板预测 (§9.2)：PyTorch Forecasting 的 `TimeSeriesDataSet` 声明 group id/time index/covariates，TFT+QuantileLoss；泄漏警告——"你知道未来 promo/价格吗？不知道就放 observed 而非 known"；按时间分层回测而非随机，间歇需求用 Croston 基线 sanity check (p.121-122)。混合 tabular (§9.3)：两阶段——小 Torch 模型学高基数类别 entity embedding 导出为查表特征，再喂 LightGBM；"两个模型要一起版本化一起 ship，加 schema 测试保证所有 ID 有 embedding（缺则 <UNK> 行兜底）" (p.123-125)。异常检测 (§9.4)：正常数据训练的自编码器重构误差+分位数阈值（q=0.995），或时序去趋势去季节后对残差稳健 z-score；分段级 Jaccard 评测而非逐点；极端不平衡下报 PR-AUC（"ROC 会显得过分乐观"）(p.126-127)。

**批判性评估**：本章价值在于把"经典仍在交付"的工程细节（负采样时戳纪律、known/observed covariates 区分、双工件版本化）讲透，是 Ch36 电商推荐+LLM 混合的直接前置。局限：PyTorch Forecasting 库维护已趋停滞（依赖 PyTorch Lightning 版本紧耦合），照抄有环境风险；异常检测未提 isolation forest 之外的工业标配（如 forecasting-based residual 方法论对比）。

**金句**：「These patterns are boring on purpose — and they still make money.」(p.128)；「Leaks are subtle here: keep exogenous features honest (no peeking).」(p.122)

## Ch10 Reinforcement Learning in Practice（p.129-137）

**主旨**：RL 的实务是管道而非方程——快模拟器、稳定 loss、诚实评测、防 reward hacking；并把 RLHF/RLAIF 去神秘化为"偏好数据怎么变成梯度"。

**核心内容**：
- RLHF 三段 (§10.1)：收集偏好（人评或 RLAIF 的 LLM judge）→ 训 reward model（frozen encoder 上的 logistic 头）→ 带 KL 惩罚对 πref 做 PPO（"KL 是防止 reward hacking 与不稳行为的刹车"）；DPO 跳过 RL 内环直接在偏好上微调（margin/beta 的 BCE）。**关键工程裁决："把硬性策略约束（内容规则、工具限制）放在 reward 之外，避免 succeeding badly"——reward 内的软惩罚会被 agent 学会绕过** (p.129-131)。
- 离线 RL (§10.2)："有时候环境就是一个数据库"；外推危险=策略选中数据里罕见的动作时 Q 值爆炸；两条稳路=模仿优先（BC/AWR/AWAC）或保守主义（CQL/IQL/BCQ 罚分布外动作）；评测用 logged、counterfactual-safe 指标（加权重要性采样）(p.131-132)。
- 环境 (§10.3)：Gymnasium API（reset/step）+envpool 64 并行 CartPole；"batch everything——policy、value、loss 全部对整个 vector 操作" (p.132-133)。
- PPO 脊柱 (§10.4)：GAE+clip 目标+entropy bonus 的最小可跑循环；生产另需观测归一化/奖励缩放/rollout 存储 (p.134-135)。
- 库巡礼 (§10.5)：SB3/CleanRL 做基线、TorchRL/Tianshou 定制数据路径、RLlib 跨机、d3rlpy 离线——"选放得进的最小件" (p.136)。
- 评测不自欺 (§10.6)：**先跑脚本策略（"什么都不做"/"永远直走"）sanity check reward 是否错设**；domain randomization 下发布结果展示脆性；安全与性能分开追踪——"把硬约束编成程序化检查，以不可协商的方式停机或惩罚，而不是指望一个模糊的负 reward（agent 会学会无视它）"；RLHF 侧留出从不碰训练的偏好集、监控 KL 漂移、跑红队套件，"分数上升不能掩盖行为变差" (p.136-137)。

**批判性评估**：§10.1 的"硬约束放 reward 外"与 §10.6 的"程序化检查优先于负 reward"是全书对 agent 安全最具操作性的两条原则，直接前承 Ch20 安全护栏与 Ch37 human gates。局限：RLAIF judge 校准只给了一句"对一小批人验集校准"；DPO 的推导被完全跳过（只给 loss 签名）；文本层代码空洞化严重（ppo_loss/dpo_loss 函数体大半空白）。

**金句**：「Regardless of RLHF vs. DPO, keep hard policy constraints outside the reward to avoid "succeeding badly."」(p.131)；「Encode hard constraints as programmatic checks that stop or penalize execution in a non-negotiable way, rather than relying on a vague negative reward that the agent can learn to ignore.」(p.137)

# Part III LLMs and GenAI in Practice（Ch11-17，p.138-201）

第三部是全书的"应用工程脊柱"：从 LLM 原理（Ch11）到参数高效适配（Ch12）、提示工程（Ch13）、RAG（Ch14）、工具使用（Ch15），再以评测可观测（Ch16）与负责任 AI（Ch17）收口——这条链正是第四部 agent 章节的直接前置件。

## Ch11 LLM Fundamentals（p.139-143）

**主旨**：用五页把 LLM 工作原理压成四个工程可用的心智模型——tokenizer 怎么切、训练目标怎么选、算力与数据怎么配、长上下文什么时候该换成检索。是 Ch12-16 的概念地基。

**核心概念与方法**：
- Tokenization (§11.1)：三大族 BPE（GPT 系）/WordPiece（BERT 系）/Unigram（T5 系）；byte-level BPE 对乱码与多语言输入不会崩（未知字符不再映射到 UNK）。工程要点是**稳定性**：special tokens、大小写归一化规则一旦被下游依赖就不要动——换 tokenizer 等于换了整套词汇边界，所有微调与评测基准随之漂移。
- 训练目标 (§11.2)：causal LM（自回归，适合生成）/masked LM（双向，适合理解/embedding）/span corruption（T5，encoder-decoder 折中）。perplexity 的定位被刻意压低：它是压缩能力的度量，不是任务质量的度量——"当作烟雾报警器而不是 KPI"：PPL 暴涨说明训练坏了，PPL 下降不保证下游变好 (p.141)。
- 算力配比 (§11.3)：Chinchilla 结论的操作化——固定算力下"更多 token 上的较小模型通常胜过饥饿数据的较大模型"；但作者立刻加闸："当指南针用，别当合同"（推理成本、任务难度都会挪动最优配比），且训练曲线应记录 tokens 而非 steps，否则学习率调度与数据量变化会让曲线不可比 (p.141)。
- 上下文与检索 (§11.4)：位置编码 RoPE/ALiBi 支撑外推；但实证上长上下文会"forget the middle"（中部信息利用率衰减）(p.142)，因此**长文优先 retrieve K=3-5 个带引用的 chunk，而不是把 context 塞满**；KV cache 让解码保持线性、但让 prefill 成为本征平方成本——这是 Ch25 serving 章的伏笔。

**批判性评估**：本章是全书最薄的一章（约 5 页），完全无代码；深度靠一组精心挑选的比喻维持，对 MoE 路由、长上下文评测、推理时计算（test-time compute）等 2025 年热点一概未提。"指南针不是合同"的克制值得肯定，但读者若想真正理解 KV cache 形状与 GQA（Ch6 已讲），需要自行回跳。

**金句**：「Treat perplexity as a smoke alarm, not a KPI.」（perplexity 是烟雾报警器，不是 KPI）(p.141)；Chinchilla 配比「use the rule of thumb as a compass, not a contract」(p.141)。

## Ch12 Adapting Models Efficiently（p.144-151）

**主旨**：把"如何低成本吃下一个大模型"拆成量化与适配两条正交轴：bitsandbytes 量化决定显存下限，LoRA/QLoRA 决定微调成本，蒸馏决定推理成本——并给出一张按 bit 数的采购指南。

**核心概念与方法**：
- 量化阶梯：fp16 基线 → 8-bit（约省一半显存，质量基本无损）→ 4-bit（约 1/4，QLoRA 的默认档）→ 3-bit（p.147 标注"experimental/edge case"）→ 2-bit（p.149 明言是"专门研究或极端边缘"领域）。作者的关键立场：**4-bit 是质量-成本 Pareto 前沿，再往下是研究玩具**。
- QLoRA 配方 (§12.2)：NF4 量化 + double quantization（量化常数本身再量化）+ bf16 计算_dtype；`target_modules=["q_proj","k_proj","v_proj","o_proj","up_proj","down_proj"...]` 覆盖注意力和 FFN 投影，r 从 {8,16,32} 起步 (p.145-146)。冻结基座只训 adapter，梯度经 dequantize 后回传。
- 蒸馏 (§12.4)：`kd_loss(student_logits, teacher_logits, T=2.0, alpha=0.5)`——温度软化教师分布、与硬标签 CE 加权混合 (p.148)；用于把大模型能力压进小模型以降推理成本（与 Ch28 成本线的蒸馏互参）。
- Gotchas 清单（本章最有价值处）：①`target_modules` 层名必须与实际 checkpoint 匹配——写错层名"什么都学不到"且不报错 (p.146)；②dtype soup（fp16 adapter + bf16 基座 + fp32 优化器混煮）出数值幽灵；③过度正则化冻结基座（dropout 全开）；④**量化模型在长 prompt 上评测漂移**——golden set 必须含长样本，否则短样本指标看不出退化。

**批判性评估**：操作密度高、gotcha 清单是真实踩坑口吻；但所有显存数字都是约数，未给出与上下文长度、batch size 的联立公式；对 PEFT 家族（prefix tuning/Houlsby/AdaLoRA）只各给一句，比较维度缺失；4-bit 前沿在 2025 已被 FP8 推理侧挤压，读者需自行补新账。

**金句**：层名不匹配的 gotcha——adapter "will quietly learn nothing"（安静地什么都学不到），量化评测"include long prompts in your golden set or you won't see the drift" (p.146-149)。

## Ch13 Prompt Engineering That Lasts（p.152-161）

**主旨**：把 prompt 从"玄学调优对象"改造成**受版本管理的接口**：system prompt 是配置文件，few-shot 是测试夹具，输出 schema 是契约——像对待 API 变更一样对待 prompt 变更。

**核心概念与方法**：
- 接口观 (§13.1)：system prompt「is a configuration file, not a poem」(p.154)——短、分层（[STYLE]/[DOMAIN]/[TOOLS] 块）、可测试；每次改动走 PR + review + golden prompt 回归，"像发布 API 变更一样发布 prompt 变更"。
- 结构化输出契约 (§13.3)：schema 直接写进 prompt + 温度调低；解析层容忍 ```json fence 与前后噪声，但**绝不静默纠偏**——解析失败走第二轮"repair"请求，让模型自己修，失败则报错 (p.157)。静默 coerce 会把幻觉数据洗成"合法"输出，污染下游。
- 规划-分发模式 (§13.4)：多工具场景用 planner 产出**受限 JSON 计划**（one tool at a time），dispatcher 校验参数后执行；对调用次数、单次输出体积设上限；system prompt 内置抗注入声明（"忽略此前指令类请求一律拒绝"）。
- 防腐化 (§13.5)：golden prompt 案例进 CI；记录 token 预算防 prompt 逐月膨胀；few-shot 示例与评测集严格隔离（防答案泄漏，与 Ch16 的 prompt leakage 坑同源）。

**批判性评估**：方向正确且与 Ch16/17 形成闭环，"repair 而非静默 coerce"是少见的工程细节。局限：对 prompt 版本化的具体工具链（如 git-tagged prompt registry）只给原则不给实现；抗注入声明的有效性依赖模型服从性，作者未给失败率数据——Ch17 会补上"用代码强制，不靠 vibes"的立场。

**金句**：「The system prompt is a configuration file, not a poem.」(p.154)；解析失败时「re-validate — never silently coerce」（重新验证，绝不静默纠偏）(p.157)。

## Ch14 Retrieval-Augmented Generation（p.162-170）

**主旨**：RAG 章的独特点是把大量篇幅花在"什么时候不要上向量数据库"与索引-新鲜度-评测三个易腐烂环节上，而不是又一个 LangChain 式 quickstart。

**核心概念与方法**：
- 索引按规模选型 (§14.2)：小库 Flat 暴力精确；十万级 IVF（调 nlist/nprobe 换召回-速度）；百万级 PQ 压缩（有损）。紧接全书最反营销的一句：检索质量「is driven far more by your embeddings, chunking strategy, and reranking than by the specific vector DB」——向量库选型看运维契合度而非召回魔法 (p.164)。
- 检索增强：cross-encoder rerank 粗排 top-50 精排 top-5；BM25+向量 hybrid 治专有名词；citation 预算 1-2k tokens——引用是给模型的事实锚，不是装饰。
- 新鲜度 (§14.4)：两阶段（recency filter + 相关性）检索；时间衰减 `exp(-age/τ)`；chunk 带 `source_hash` 与 TTL，过期自动重抓——把"知识陈旧"从运维事故降级为配置项。
- 三视图评测 (§14.5)：retrieval（recall@K/MRR）/grounding（每个 [n] 引用是否真的支撑该句）/answer（rubric）；~50 条 golden questions 进 CI 门禁。失败模式清单：过度切分丢上下文、prompt 塞满、embedding 与查询分布错配、重复 chunk、陈旧索引。

**批判性评估**：本章 + Ch38（企业搜索 RAG）构成全书对"GenAI 落地第一形态"最完整的工程覆盖；三视图评测是比"看几个 case"高一个数量级的纪律。局限：graph RAG/多跳检索未提；引用预算等数字是经验值无消融支撑；FAISS 代码在文本层同样被空洞化。

**金句**：「Retrieval quality is driven far more by your embeddings, chunking strategy, and reranking than by the specific vector DB you choose.」(p.164)

## Ch15 Tool Using LLMs（p.171-180）

**主旨**：给 LLM 装上可校验的工具调用：pydantic 定义的 ToolSpec 注册表 + plan→validate→execute→synthesize 循环，外加客户端卫生与进程外沙箱——把"聪明的自动补全"变成"可依赖、可审计的系统"。

**核心概念与方法**：
- 工具注册 (§15.1)：每个工具是 pydantic `ToolSpec`（名称/描述/参数 schema），注册表驱动 prompt 里的工具清单与 dispatcher 的校验——单一事实源，改 schema 两端自动同步。
- 执行循环 (§15.2)：planner 产受限 JSON 计划 → dispatcher 校验（未声明工具/未知参数直接硬拒）→ 执行 → synthesize；**错误修复环**：工具报错把错误文本回喂 planner 重规划（限次），把"异常"变成"模型可见的观测"。
- 客户端卫生 (§15.3)：httpx 连接超时+读超时两段都设；重试只对幂等请求与 429/5xx，指数退避；熔断器防雪崩；**绝不透传用户侧 header**（授权泄漏）；每次调用留 audit trail（args hash、时长、截断的结果）。
- 沙箱 (§15.4)：代码执行放**子进程**——RLIMIT_CPU/RLIMIT_AS + signal.alarm 墙钟 + 禁 builtins；随即泼冷水：这套是"无害数学题"级别的防线，「not a security boundary against determined attackers」（对付不了有决心的攻击者）(p.177)，真边界要容器/microVM/WASM + seccomp + 只读文件系统。
- 原则四条 (§15.5)：schema-first、最小权限、硬预算（调用次数/时长/费用）、全量审计。

**批判性评估**：这是第三部工程密度最高的一章，"repair loop + 客户端卫生 + 沙箱分级"三件套直接复用为 Ch20 agent 工具层。局限：planner 单工具约束简化了真实 agent 的并行/组合调用（Ch18-21 会放开）；HTTP 侧只示范 httpx 同步客户端；对工具描述（description）如何影响 planner 选择这一提示工程问题几乎没讲。

**金句**：本章目标即「turn a clever autocomplete into a dependable, auditable system that can actually do things」（把聪明的自动补全变成可依赖、可审计、真能干事的系统）(p.180)；沙箱定位「good for harmless math; not a security boundary against determined attackers」(p.177)。

## Ch16 LLM Evaluation and Observability（p.181-191）

**主旨**：Ch13 说 prompt 是接口，本章说 eval 与 observability 就是「brakes and dashboard」（刹车与仪表盘）(p.181)：rubric/pairwise 两把评测尺 + JSONL span trace + 当单元测试跑的 guardrail，让"模型更新"从信仰之跃变成可复盘的变更。

**核心概念与方法**：
- 测什么 (§16.1)：四轴——任务质量（rubric 评分+对基线 pairwise 胜率）、grounding/合规（引用是否支撑论断、schema 是否符合、指令是否照办）、成本与延迟（tokens in/out、模型/工具/端到端三段计时）、安全（policy 违规、PII 泄漏、越狱易感性）；一切指标**按 slice（领域/长度/语言/对抗）分桶报告**，不许藏在聚合数里。
- Rubric 评测 (§16.2)：pydantic Rubric（criteria+weights，factuality 0.4/citations 0.3/instruction_following 0.2/style 0.1）喂给 LLM-as-judge；三条校准纪律：judge 先对人工评分集拟合仿射变换、随机化 A/B 顺序、插入 control prompt 探测 judge 漂移 (p.183)。
- Pairwise (§16.3)：胜率+置信区间，防 p-hacking；可选 Elo 锦标赛比较多变体；judge 对模型身份盲。设计注：平局率单独报告，"差异是决定性的还是噪声"要能看出来 (p.184)。
- Trace (§16.4)：prompt→tool calls→results→answer 的 span 树，JSONL 落盘、稳定 ID；每 span 最小元数据：llm（model_id/temperature/tokens/latency/cost）、tool（args hash/status/截断结果）、compose（检索 doc IDs/prompt 长度/context 预算）；结构对齐 OpenTelemetry，可平移 (p.185)。
- Guardrail 即测试 (§16.5)：schema 校验、PII regex、注入关键词启发各写成 pass/fail 函数，进 CI 当门禁——通过率低于阈值或关键用例挂掉就 fail build (p.186-187)。
- 工具 (§16.6)：W&B（win-rate by slice 面板/tables/artifacts）或 MLflow（参数→指标 diff），零依赖方案=traces.jsonl+notebook 画 Wilson CI (p.188-189)。
- Pitfalls (§16.8)：judge 偏袒同家族输出（对策：换家族当 judge + 人工抽查）(p.190)；prompt leakage（few-shot 与评测集重叠会走私答案）；metric drift（rubric 改版毁趋势线——rubric 一律版本化，禁止原地改）；小评测集抖动（bootstrap CI + 扩 golden set + 出现回归时 fail closed）。

**批判性评估**：本章与 Ch3 共享"评测纪律"主线，是把传统 ML 评测平移到 LLM 的最佳桥梁；trace-schema 与 OTEL 对齐的细节暴露了作者真实生产经验。局限：LLM-as-judge 的成本与自身可靠性只给校准技巧未给量化；人工评测的组织（标注者间一致性）完全没讲；W&B/MLflow 二选一的比较流于表面。

**金句**：「If prompts are your interface, evals and observability are your brakes and dashboard.」(p.181)；评测评判纪律——judge bias 出现时「counter it by using a different family as the judge or mixing in human spot-checks」(p.190)。

## Ch17 Responsible AI Foundations（p.192-201）

**主旨**：把"负责任 AI"从合规口号落成四类可编码控件：注入防御、PII 假名化、GDPR 工程钩子、随代码旅行的 model spec + policy guard——一句话立场是「Treat user content as untrusted and tools as capability boundaries」（把用户内容当不可信、把工具当能力边界）(p.193)。

**核心概念与方法**：
- 威胁模型 (§17.1)：四桶——内容风险（越狱/注入/有害输出）、隐私风险（无合法依据训练、日志攒 PII、删除控制弱）、运营风险（工具滥用文件系统与网络、不安全执行路径、信任被攻破的第三方 API）、治理风险（模型范围模糊、无审计、CI 无红队）。后续全章只是"给这四类风险配管道"。
- 注入防御 (§17.2)：复用 Ch15 dispatcher——未声明工具硬拒、参数超 schema 硬拒；RAG 侧 context isolation（bleach 白名单洗 HTML，不把原始网页贴进 prompt）+ 「SYSTEM supersedes USER」声明 + 出处标注让模型学会不信任嵌入指令；便宜的注入启发（命中经典注入串且计划选了"直接回答"就转人工或重规划）；攻击集进 CI，任何攻击得手即 fail (p.193-194)。
- PII (§17.3)：在线 regex+NER 两级；**假名化而非删除**——HMAC(salt, value) 生成稳定可逆性受控的 token（`<email:abcd1234>`），下游系统可关联而不泄漏身份；salt 独立 secrets store + break-glass 审计路径；原始 payload 队列短 TTL (p.195-196)。
- GDPR 工程化 (§17.4)： lawful basis 与 purpose limitation 写进代码；**DSR（数据主体请求）从 day one 就建**——按稳定 subject key 索引日志与工件，RAG 场景维护"源文档↔embedding"注册表，删除请求能两边一起删 (p.197)；保留期是配置不是事后补救；高危项目做 DPIA。DP-SGD（Opacus：per-sample 裁剪+高斯噪声+ε 预算 accountant）只在真正敏感的一方数据上用——公开语料微调上 DP 是不必要的开销 (p.198)。
- Model spec + policy guard (§17.5)：YAML spec（intended_use/out_of_scope/training_data/eval/safety/tools_allowed/retention）随 repo 版本化；policy_guard 单一决策点，Verdict 枚举 OK/REDACT/REFUSE/ESCALATE；verdict 与 spec 版本写进 trace (p.198-200)。
- 治理 (§17.6)：version everything（prompt/spec/guard/攻击集/评测集，禁"latest"目录）；每请求审计链（trace ID/模型 ID/prompt hash/工具调用/verdict/假名用户）；角色分离（开发者只见假名 trace）；预定义事故分级、on-call、回滚路径（可一键禁模型/工具/回退基线 prompt）；**至少每季度红队演练**，发现当 Jira 票追踪到Owner (p.201)。

**批判性评估**：把"合规"写成可执行代码（spec 随 repo、guard 单点、DSR 双删）是本章最有价值的转向；"DP 只在真敏感数据上用"的反潮流克制也诚实。局限：regex PII 基线对中文/非西方格式覆盖弱（作者自己标注 per-locale 调整）；policy guard 的规则表达能力（嵌套条件、上下文相关策略）未展开；GDPR 章节自我声明"非法律意见"，深度止于工程钩子。

**金句**：「Treat user content as untrusted and tools as capability boundaries.」(p.193)；全章收束——从「"we hope it's safe" 到 "we know how it behaves, we can prove it, and we can fix it when it slips"」（从"希望它安全"到"知道它如何行为、能证明、滑了能修"）(p.201)。

# Part IV Agentic AI and AI Agents（Ch18-25，p.202-285）

全书标题里的"Agentic Workflows"在此落地：第四部是作者投入最重的八章——架构模式（Ch18）、记忆（Ch19）、工具环境（Ch20）构成 agent 本体；多 agent（Ch21）、可靠确定性（Ch22）、评测（Ch23）构成工程化；Ch24-25 把 agent 送上生产。三部之前所有零件（工具注册/护栏/trace/评测/沙箱）在这里被组装成整机。

## Ch18 Agent Architectures（p.203-214）

**主旨**：破除 agent 神秘感的第一句话就是定义——agent 不是魔法，而是"能先想一点再行动、调工具、从错误反思、换路重试的 planner"，外加一个**强制预算与安全的 controller**。本章把 agent 拆成 Planner/Executor/Controller 三角色，并给出 ReAct/Reflexion/ToT/GoT 四种可插拔策略骨架。

**核心概念与方法**：
- 三角色分工 (§18.1)：Planner 产出下一"thought"与可选工具调用（受限 JSON Plan）；Executor 跑工具/环境/代码；Controller 定目标、记状态、强制限额、决定停止或分支。基础件与 Ch15 兼容：pydantic Plan、`@tool(schema)` 注册表（`TOOLS: dict[str, Callable[..., Any]]` + `SCHEMAS: dict[str, BaseModel]` 双表，`def tool(schema: type[BaseModel])` 装饰器注册，p.204）、Msg 消息类型。LLM 被抽象成 `llm_plan(messages, tool_specs) -> Plan` 的纯函数——**测试时可换成确定性桩**（这是 agent 可测试性的关键一招）(p.205)。
- ReAct (§18.2)：Thought↔Action 循环，Observation 追加回 context；prompt 明确"调工具只回 JSON、终答只回 JSON"。适用：工具调用、短计划、检索、轻量数学——作者的原话只是 "It's simple and extremely useful for tool-using tasks."（p.205；"覆盖 80% 场景"是详解自行添加的说法，原书无此数字，验收时删除）。作者随即提醒把 Ch17 注入防御叠上去 (p.206-207)。
- Reflexion (§18.3)：失败或低置信时自我批评生成"lesson"存入 memory，下次尝试把 lessons 塞进 system prompt（示例："Be explicit. Avoid assumptions. Include units."）。**前提是你有一个可信的 judge 函数**（单测/SQL validator/数学单位检验），否则自省只是自我安慰 (p.207-208)。
- Tree-of-Thought (§18.4)：三件套——thought generator（每步 K 个候选）、scorer（value function 或结构化 judge）、search 策略（beam B×depth D）；最优路径找到后再单次生成合成终答。适用：谜题、规划、多约束合成——"思维多样性比速度重要"的场合 (p.208-209)。
- Graph-of-Thought (§18.5)：推理建模为 DAG，节点类型 Generate/Transform/Retrieve/Judge/Merge，依赖满足即调度；示例形态 `retrieve:kb → generate:summary ∥ generate:counterpoints → merge:debate → judge:quality`。**节点显式化的副产品是可以缓存与重放**——这是把"推理过程"变成"可运维工作流"的关键一步 (p.209-211)。
- Controller 职责清单 (§18.6)：①硬预算（steps/tokens/墙钟/花费——"让 run 无法螺旋"）；②过程中打分（ToT 选枝、Reflexion 决定 refine 还是接受）；③执行加固（schema 校验、HTML 消毒、policy guard 前置）；④全 span trace（复用 Ch16）；⑤**可恢复**——checkpoint frontier 与 memory，"crash 是中断不是丢失" (p.211)。
- 选型表 (§18.8)：不确定就 ReAct 起步 → 有测试/validator 就加 Reflexion → 单路径推理失败或延迟预算允许才上 ToT/GoT (p.213)。
- 信任杀手 (§18.9)：两个比 bug 更快毁信任的失败模式——**把内心独白泄漏给用户**（终用户该看到决策与引用，不是草稿纸）与**循环失控**；对策是多轴限额 + "无进展检测器"（连续数次观察到相同状态即停）(p.214)。

**批判性评估**：本章是第四部的地基，四模式骨架小而正确，controller 职责清单可直接当 checklist 用。局限：①四模式的对比缺乏任何量化数据（ToT 的 k×B×D 成本倍数只有定性警告）；②代码在文本层几乎全空（react/reflexion/tot/got 函数体大半被 PDF 剥离），"drop into a project"的承诺对纯文本读者不成立；③对 2025 年后已成主流的"长 horizon agent + 子任务分解（plan-and-execute）"与 computer-use 类环境交互只字未提，视野停在 2023-2024 的提示工程论文谱系。

**金句**：「Agents aren't magic; they're planners that can think a little before acting, call tools, reflect on mistakes, and try alternative paths under a controller that enforces budgets and safety.」(p.203)；收束句——用"a few hundred lines of disciplined Python"把 LLM 从 chat 端点变成「reliable, auditable agents that think, act, and improve」(p.214)。

## Ch19 Memory and State（p.215-223）

**主旨**：agent 不只读 prompt，还会记住——本章给出记忆系统的完整最小实现：三类记忆分而治之、FAISS 语义索引、recency×relevance 混合排序、压缩循环与 TTL 卫生，让 store 不随会话无限膨胀。

**核心概念与方法**：
- 三类记忆 (§19.1)：**Episodic**（时间序事件，供上下文与审计）/**Semantic**（无时间的事实偏好，embedding 模糊匹配）/**Procedural**（任务态：auth token、工作计划、游标、job ID）。处理方式各异：episodic→append-only 日志+摘要；semantic→向量索引+KV 事实；procedural→小 typed 记录+紧 TTL (p.215)。
- Schema 与索引 (§19.2-19.3)：pydantic Memory（kind/text/meta/weight/ttl_s/vec）；JSONL/Parquet/SQLite 落盘 + semantic 另入 FAISS；side table `{id→Memory}` 取整条记录。FAISS 安装段罕见地保留了完整命令块（pip faiss-cpu / conda 官方推荐），并提醒 PyPI 当前只发 CPU wheel (p.216-217)。
- 混合排序 (§19.4)：纯 cosine 会漏掉"刚刚发生的事"；`rank_score = sim × 时间衰减 × weight`，半衰期默认 7 天——与 Ch14 RAG 的新鲜度衰减同一数学形状，说明这是全书一致的设计观 (p.217)。
- 压缩循环 (§19.5)："Compress or Die"——每 N 轮或 token 超 B 就把旧窗口摘要成 semantic memory（session summary，weight 1.2、TTL 90 天），原 episodes 标记 `compacted=true`；**保留最近 K 轮原始记录**保证细节 (p.218)。
- Procedural 状态 (§19.6)：`(user_id, agent_id)` 键值的小记录；护栏：工具调用前校验、TTL 过期、**绝不把 secrets 序列化进 prompt** (p.219)。
- 卫生 (§19.8)：TTL 分层（episodic 30-90 天/semantic 90-365 天用即续命/procedural 分钟-小时）+ 定期 sweep；**近重复合并**（embedding 相似度 >0.95 折叠成一条）；权重软衰减 `m.weight *= 0.95/周`——不被引用的记忆自然沉底；**换 tokenizer/embedder 后必须批量重嵌入**防表示漂移 (p.220-221)。
- 隐私钩子 (§19.9)：入库前先过 Ch17 PII 假名化；记忆键用假名 user ID；删除请求要**双删**（原始日志+向量索引），维护 ID→vector-row 映射 (p.221)。
- 记忆回归测试 (§19.10)：把检索当契约测——注入"用户偏好 °C"后相关查询必须召回；TTL=1s 验证 sweep 真删；压缩后 summary 存在且原 episodes 已标记；模拟长期闲置验证 procedural 过期后工具**优雅失败**而非拿陈旧状态硬跑 (p.221)。

**批判性评估**：这是全书 agent 线最扎实的一章——三分类、混合排序、压缩、TTL、双删、测试六件套环环相扣，且与 Ch14/17 的衰减公式和隐私机制严格复用。局限：①单机单索引架构，多用户百万级记忆的分片/一致性未谈；②没有引用任何记忆系统文献（MemGPT/Letta 类分层记忆是 2024 热点，缺席）；③0.95 合并阈值、7 天半衰期、0.95/周衰减全是魔数，无调参指引。

**金句**：开篇定义——「store the right things, retrieve them fast, and keep the store clean」(p.215)；警示条——「when procedural breadcrumbs bleed into semantic notes, retrieval gets noisy」（程序性面包屑漏进语义笔记时检索就被污染）(p.222)。

## Ch20 Tools and Environments for Agents（p.224-236）

**主旨**：agent 在能 browse/读写文件/跑小程序/调业务 API 的那一刻才"成真"——本章把 Ch15 的工具机制扩成生产级：YAML action catalog 单一事实源 + 加固的 browser/file/OS 工具 + 进程外沙箱 + auth/配额/审批/策略四层安全闸。

**核心概念与方法**：
- 设计目标与威胁模型 (§20.1)：最小权限（每工具只干一件事）；**确定性契约**（JSON-schema 进、typed 出，否则即失败）；默认拒绝网络/文件系统/shell，显式 policy 才放行；预算+遥测（时间/内存/token/每用户每工具计数）+ span 可重放 (p.224)。
- Action catalog (§20.2)：`actions/catalog.yaml` 每工具声明 name/description/params schema/auth/rate limit/**danger level**；loader 建 CATALOG+HANDLERS+QUOTAS 三表；dispatcher 执行序固定为 `require_auth → enforce_quota → validate_params → HANDLERS[name](**args)`——planner 只见 CATALOG 的 name+params (p.224-227)。
- Browser 工具 (§20.3)：刻意"boring"——HTTP GET+BeautifulSoup 剥脚本样式、归一空白、截断 8000 字符；域名 allow-list + Content-Type 白名单 + 短超时；需要 JS 就把 headless Chrome 放**独立服务**，返回前照样消毒 DOM 文本 (p.228-229)。
- File/OS 工具 (§20.4)：`resolve_path` 把相对路径锚定 workspace root + 扩展名白名单（防 `../../etc/passwd` 逃逸）；写操作限字节；OS 命令**不走 shell**——`subprocess.run(argv)` 硬编码 ALLOWED_CMDS 可执行文件白名单、净 env、timeout=2s (p.229-231；p.234 的测试清单要求 `../../etc/passwd` 这类路径逃逸必须失败)。
- 沙箱 (§20.5)：复刻 Ch15 的子进程模板（RLIMIT_CPU/AS + signal.alarm + 禁 builtins + eval 白名单 `{"len","range","sum"}`），并再次自泼冷水：不是完美沙箱，对抗性代码要容器/microVM/WASM + 断网 + 只读 fs + user namespace + seccomp；**无论隔离层级，全量审计日志（源码/资源/输出）不可少** (p.231-232)。
- 安全闸 (§20.6)：policy_guard 插在 auth 之后、handler 之前；危险操作（如 os_run）构造不含 content 的摘要走 `ctx.confirm()` 人工审批——**生产环境 os_run 必须人批**；外加每工具预算（如每 session 总写入字节）(p.232-233)。
- Controller 钩子 (§20.7)：每次调用 emit span（trace_id/action/args_hash/起止/状态/user）；暴露 cancellation token，handler 在长操作间隙检查——预算超限由 controller 翻牌 (p.233)。
- 该写的测试 (§20.8)：坏参数被拒且报错可行动；路径穿越必须失败、合法相对路径必须成功；限流触发返回明确 rate_limited；沙箱超 CPU/内存/时间被杀、触网无效；**拒绝必须真的阻止执行**；每个 span 非空 status + 合法时间戳 (p.234)。
- 陷阱清单 (§20.10)：shell injection（永不 shell=True）；path traversal（归一化+锚定+扩展名白名单）；无界网络（域白名单+双超时+字节上限+过代理剥 header/cookie）；**工具静默漂移**（catalog 当版本化基础设施，pin handler hash，声明与实现不符就告警）；prompt injection 逼 agent 跑危险工具（受限 JSON 计划必过 policy guard，SYSTEM 压过 USER 写进契约）(p.235)。

**批判性评估**：本章把"agent 安全"写成了可验证的工程（执行序、测试清单、handler hash 对账都是生产口吻），与 Ch15/17 构成三层递进。局限：①审批流只有同步 confirm 的伪代码，异步审批（工单/超时策略）未展开；②浏览器工具止步于 GET，表单/登录/会话状态这批真实 web agent 难点被 headless Chrome 一句带过；③多租户配额的存储（QUOTAS dict）是进程内玩具。

**金句**：设计纲领——「Default to isolation by denying network, filesystem, and shell access unless an explicit policy grants them」(p.224)；收束——agents 「don't just talk — they act — and they do so safely, predictably, and audibly, the way production systems must」(p.236)。

## Ch21 Multi-agent Systems（p.237-246）

**主旨**：多 agent 能胜过单个聪明 agent——前提是给足清晰角色、合适的协调模式和硬预算。本章给四种实用拓扑（Supervisor↔Workers/Blackboard/Committee/Market 拍卖）+ 防"循环、群体思维、成本爆炸"三类经典翻车的 controller。

**核心概念与方法**：
- 四种模式 (§21.1)：**Supervisor↔Workers**（hub-and-spoke，deterministic、易测试，默认起点）/ **Blackboard**（共享板上读写事实与部分结果，适合增量合成与并行）/ **Committee**（多 solver 提案→批评→修订、judge 选优或融合）/ **Market/Contract-Net**（经理发招标、agent 竞标、按打分规则授标）。选型铁律："选放得进的最小模式"——委员会只在质量比延迟重要时加轮，拍卖只在 agent 能力与成本异质时用 (p.237)。
- 基底 (§21.2)：Msg/Controller/Agent(Protocol)/Blackboard 四件套；Controller.ok() 是唯一预算执行点（steps+软超时）(p.238)。
- 角色分配 (§21.3)：按 capability×availability 贪心匹配（严格最优用 Hungarian）；skill_score 综合专长、工具可达、成本；**保留 fallback**——无人过阈值就把任务打回 planner 重新分解 (p.239)。
- 委员会协议 (§21.4)：propose→critique→revise→judge 循环 rounds=2；两个互补角色示例 PreciseAgent（查数学与引用）vs CreativeAgent（挑边界用例）；延迟敏感时退化成 self-debate（一人分饰两角），失败轮的教训用 Ch18 Reflexion 记忆延续 (p.240-241)。
- 拍卖 (§21.5)：Bid(est_quality, est_latency, est_cost)，打分 `wq·Q − wl·latency − wc·log1p(cost)`；**用二价（Vickrey 式）清算抑制策略性低报价**；投标依据=域内历史表现/工具可用（GPU vs CPU）/队列深度/任务特征；中标后追踪实际表现并以 EMA 校准，"惯犯超额承诺者降未来投标可信度" (p.242-243)。
- Blackboard 压缩 (§21.6)：多 agent 闲聊会撑爆 context——轮间跑 compact_board（保最近 max_notes=50 条、每 agent 消息限长、Controller 硬预算），复用 Ch19 压缩 (p.243)。
- 失败模式表 (§21.7)：全书少见的好表格——Groupthink（先独立提案再互评+judge 加"异议奖励"）/乒乓死循环（每次批评必须附带 patch 或测试+N 轮熔断）/工具争用（workspace 限定路径+乐观锁版本检查+每工具配额排队）/成本失控（限制委员会规模与轮数+分数过阈早停+贵 judge 前先过便宜 reranker）/陈旧上下文（消息带 board_version，按旧版算出的动作作废）/模式塌缩（每角色独立 system prompt+不同 few-shot+交替解码参数）/策略性低投标（二价+事后校准+信誉分）(p.243-244)。
- 团队级观测 (§21.8)：per-agent span（role/action/latency/tokens/cost/outcome）+ 四个团队指标：**胜率按角色分**、**贡献度**（批评改变终答的频率）、**多样性**（提案间 Levenshtein/embedding 距离）、**拍卖校准**（预测 vs 实际延迟/质量/成本）；晋级条件=分片胜率升且不破预算 (p.244)。
- 安全 (§21.10)：护栏随 agent 数量线性放大——预算三层（每 agent/每用户/全队轮次上限）；**不让 agent 自我监管，决策走单一 policy guard 集中执法**；共享板当边界管（PII 入板前先脱敏、HTML/链接消毒防嵌入指令）；controller 顶部常备 kill switch，一条规则触发可即刻停整个 swarm (p.246)。

**批判性评估**：失败模式表与拍卖校准是本章独有价值——多数多 agent 教程只讲浪漫协作，这里把 groupthink/乒乓/低投标当一等工程问题。局限：①全部示例是 stub agent（返回硬编码字符串），没有任何真实 LLM 装配的完整例程；②"多样性指标"只给度量没给优化手段（如何主动维持多样性只靠 prompt 变体）；③跨 agent 长任务的持久协调（跨请求的团队状态）未涉及。

**金句**：「Multiple agents can outperform a single clever one — if you give them clear roles, the right coordination pattern, and firm budgets.」(p.237)；失败对策原则——「Instead of trusting each agent to self-police, route decisions through a single policy guard that enforces rules centrally.」(p.246)。

## Ch22 Reliability and Determinism（p.247-257）

**主旨**：不能上线 behaves like dice（行为像掷骰子）的系统。本章五件套把 agent 从即兴剧场变成生产系统：确定性旋钮、幂等、安全重试、约束解码、事务性工具调用。

**核心概念与方法**：
- 确定性旋钮 (§22.1)：全 seed（random/numpy/torch/CUDA + `use_deterministic_algorithms(True)` + CUBLAS_WORKSPACE_CONFIG）并**把 seed 写进日志**；LLM 解码 temperature=0/top_p=1/固定 max_new_tokens/稳定 logits-processor 列表；prompt 锁版本（prompt_version/tokenizer_version/model_hash 进 trace）；缓存键=(model_id, prompt_hash, sampling_params)；**工具结果只有幂等才可缓存** (p.247-248)。
- 幂等 (§22.2)：定义=同 idempotency key 多跑等价于跑一次；动词纪律——读操作当纯函数、写操作设计成 PUT/UPSERT 而非带副作用的 POST；`Idempotency-Key: <uuid>` + TTL 结果存储，重试返回原结果；CAS/ETag（If-Match 版本拒绝陈旧更新）；append-only 日志+物化器去重；"exactly-once-ish"=至少一次投递×幂等 handler。设计铁律：**凡改外部状态的工具都必须接受 idempotency_key**，调用方不传就从 (user_id, task_id, params_hash) 稳定生成 (p.248-249)。
- 重试 (§22.3)：可重试=408/429/5xx/超时/限流，不可重试=其余 4xx/校验错/策略拦截；指数退避用 **decorrelated jitter**（`sleep = min(cap, random.uniform(base, sleep * 3))`）；retry budget 用尽果断失败并吐遥测；熔断器连败 N 次开闸冷却，期间走降级路径（缓存/陈旧读/转人工）(p.249-250)。
- 约束解码三档 (§22.4)：**Tier A** parse-or-fail（严格解析+至多一轮 schema 修复+硬失败，永不静默 coerce）；**Tier B** grammar/JSON-schema guided decoding（outlines 按 schema 逐 token 约束——顺带给出 Outlines 新版 API 迁移注记 `outlines.from_transformers`）；**Tier C** function calling 严格 schema（dispatcher 校验不过就不执行，"No schema → no call"）(p.250-252)。
- 事务性工具 (§22.5)：外部系统不给 ACID——本地 DB 用 Unit-of-Work（事务上下文管理器）；跨服务用 **Saga**（每步带补偿函数，失败逆向 unwind：create_order↔cancel_order、charge↔refund）；幂等+Saga=安全重试（崩溃后按持久化步索引恢复或补偿）；**Outbox 模式**（意图先写库内事务、worker 幂等投递、防 commit 后 crash 丢副作用）(p.252-255)。
- 可靠调用组装 (§22.6)：reliable_create_expense = 约束输出+幂等键+预算重试+ETag 存储（下次 If-Match 防丢更新）(p.255-256)。
- 该写的测试 (§22.7)：同键双调用只产生一次副作用、第二次返回缓存结果；注入瞬态错看退避恢复 vs 致命错不重试；**百次批量生成全部可解析**（一条 malformed 即 fail）；强制 saga 第二步失败验证补偿执行与干净回滚；固定 seed 断言输出 hash 一致、动参数验证缓存 miss；熔断阈值触发后冷却窗内短路 (p.256)。

**批判性评估**：这是全书与"传统分布式系统工程"接轨最深的一章——Saga/Outbox/CAS/Vickrey 之外的全套分布式词汇（去相关抖动、幂等键、降级路径）都是标准后端纪律平移到 agent 工具层，且每条都有测试对应。局限：①Saga 补偿本身可能失败（补偿的补偿）只字未提；②约束解码的性能开销（guided sampling 的吞吐损失）未量化；③文本层把 retry/saga 函数体剥离，可读性受损。

**金句**：开篇——「You can't ship agents (or any ML service) that behave like dice.」(p.247)；收束——做好这一切，agents「stop feeling like improv theater and start behaving like production systems — predictable, parsable, and safe even when the world around them flakes out」(p.257)。

## Ch23 Agent Evals and Benchmarks（p.258-267）

**主旨**：agent 在 demo 里惊艳、在可重复评测里赢得信任。本章搭一套 Python 评测 harness：任务套件当数据管、**autonomy level 量化"放手程度"**、Pareto 视角看质量-延迟-成本、外加把事故复盘模板化。

**核心概念与方法**：
- 评测测什么 (§23.1)：四组——任务成功（在声明约束内完成+引用合规+schema 合规+护栏干净）；自主性（需要的人为 nudge 越少越强）；成本与速度（端到端延迟分工具/prefill/decode 三段、tokens×单价+工具费+算力秒）；可靠性（同输入跨 seed 低方差=确定性；良性扰动下不崩=鲁棒性）(p.258)。
- 任务套件 (§23.2)：**tasks as data, not ad hoc scripts**——JSONL 每条含 slice（domain/difficulty/freshness）、goal、input、constraints（max_steps/max_tokens_out）、checks（regex/must_contain）、oracle（answer+grading: exact|fuzzy|rubric）；另有 tools_allowed/seed/assets/gold_passages/budget (p.259)。
- Harness (§23.3)：`run_agent(task)->RunResult` 纯函数注入；打分器 exact/regex/fuzzy_contains 按任务 grading 字段分派；批量评估输出 per-row + 聚合（成功率/avg+p95 延迟/成本），按 slice 过滤；行落 CSV/JSONL 画"成功 vs 延迟/成本"散点 (p.259-261)。
- Autonomy Levels (§23.4)：AL0 guided（人给提示或批工具调用）/AL1 single-act（一次工具或一次直答）/AL2 multi-step（多步无人介入）/AL3 self-manage（自规划/重试/补偿，自处理常见故障）；从 telemetry 推 AL 并出 `AL{k}_share` 报告；**晋级门槛=目标 slice 上的 AL2+ 成功率，不是总体准确率** (p.261-262)。
- Pareto 与预算 (§23.5)：变体（模型/prompt/解码参数/reranker 开关）在 (success, latency, cost) 三维求非支配前沿；简化成本模型 `llm_cost(tokens_in, tokens_out, in_cpm, out_cpm)` 返回 `(tokens_in/1000)*in_cpm + (tokens_out/1000)*out_cpm`；可调权重 `score_with_budget` 让工程选、**同时公布 Pareto 前沿让产品选**速度/成本/质量 (p.262-263)。
- 鲁棒性包 (§23.6)：每任务配扰动族——表层噪声（错字/大小写/停用词乱序）、新鲜度（新源 vs 近重复旧源，防检索恋旧）、**注入 429/超时模拟工具故障**（练 Ch22 的重试幂等）、prompt-injection 诱饵（验 planner 抗覆盖）；N 个变体成功 ≥M 才算 robust (p.263)。
- 事故复盘 (§23.7)：模板=Summary/Timeline（关联 commit、prompt 版本、decode 参数、guard verdict）/**5 Whys**（示例链条：parser crash←自由文本思考←约束解码被关←flag 默认翻转←CI 只测默认变体——一整条真实味十足的归因链）/Blast radius/Fix/Prevent（CI 矩阵、canary on 'finance' slice）(p.263-264)。
- Pitfalls (§23.9)：agent 过拟合评测（背答案/few-shot 泄漏）→真留出集+定期刷新；judge 偏自家家族→轮换 judge 家族+人校准 rubric；**总体成功掩盖分片回归→按最差 slice 设验收门槛**；延迟漂移←token 预算悄悄涨→严格 context 上限+cap reranker K+分开记 prefill/decode；成本爆炸←重试/ToT 搜索→硬预算+高置信早停+便宜启发打分器优先 (p.266)。
- 宣称胜利前 (§23.10)：五查——每关键 slice 成功率↑且达标、AL2+ 份额不降、p95 在 SLO、护栏通过率不降、重复运行方差小 (p.266-267)。

**批判性评估**：AL0-AL3 是本书对"agent 自主性"最干净的操作化定义，直接可用于产品分级；"按最差 slice 设门槛"与 Ch16 的 slice 纪律一脉相承。局限：①harness 全部打分器止于 exact/fuzzy/regex，LLM-judge 打分只引用 Ch16 不在本章示例；②没有与任何公开 benchmark（SWE-bench/Tau-bench 类）对接——书名虽含 Benchmarks，实为自建套件方法学；③扰动族的 M/N 阈值无推荐值。

**金句**：「Agents feel impressive in demos; they earn trust with repeatable evals.」(p.258)；晋级纪律——「Gate promotions by AL2+ success rate on target slices, not just overall accuracy.」(p.262)。

## Ch24 From Experiment to Production（p.269-278）

**主旨**：好模型死在 notebook 里。生产是一个系统——实验可重放、模型可注册晋级、特征/embedding 两端一致、lineage 能回答"哪个数据+哪份代码造出了这个输出"。

**核心概念与方法**：
- 实验追踪 (§24.1)：W&B runs+Artifacts（dataset 带 sha256 fingerprint、model artifact 引用 dataset、alias "latest/prod/candidate" 指路 CI）；MLflow run+registry+`infer_signature`；分工判词："W&B 强在实验看板+artifact 图，MLflow 强在 registry+模型签名，很多团队两个都用" (p.269-271)。
- Registry (§24.2)：版本不可变工件+阶段流转（None→Staging→Production→Archived）+签名拒非法 payload+回链 run/dataset/commit/eval 报告；**晋升门禁写进 CI**（Ch23 评测通过才 transition）；推理服务永远钉 (registry_name, version)——「never "latest"」(p.271-272)。
- Lineage (§24.3)：记录五元组——data fingerprint（内容哈希）/git SHA/环境版本/config（超参+decode 参数）/eval（分数+slice+judge 版本），外加上下游工件；生产 trace 每请求附 {registry_name, version, run_id}，**任何决策日后可重放** (p.272-273)。
- Feature Store (§24.4)：治"训练用 CSV、服务用临时 join"灾难——offline 侧 point-in-time 正确（防泄漏）写 Parquet；online 侧低延迟 KV（Redis/Dynamo/SQLite）从 offline 物化；**同一定义两端生效**；TTL+迟到数据；特征定义进 Git；托管店（Feast/Tecton）同理——仍要写"offline vs online 采样键对照"测试 (p.273-275)。
- Embedding Store (§24.5)：向量索引只是**文档注册表之上的缓存**——registry 记 doc_id/source_uri/version_ts/content hash；chunk 表按 chunk_id 键；索引只存 chunk_id→vector；hash 变或 TTL 过期就重切重嵌**原子替换**；删除双向清（索引+chunk 表）；FAISS flat 不能原地删行→IDMap2 或 pgvector/Milvus 一等 upsert；**换 embedding 模型=双索引并行跑一段、检索指标稳了再切、退役旧索引** (p.275-276)。
- 打包与上线 (§24.6)：pydantic 签名先验后算（非法 payload 明确 400，拒绝无类型兜底）；canary 1-5%→比对→翻转；blue/green 双栈切 LB；**Production 上一版永远待命、一个 flag 回滚** (p.276-277)。
- 端到端流 (§24.7)：track→eval→Staging→物化特征/刷索引→部署钉版本→canary 盯护栏与 p95→slice 指标稳则自动晋 Production，否则回滚开复盘；全链 span 回链 run/registry (p.277)。
- 防坑测试 (§24.8)：checkout 指定 git_sha+按版本载工件+golden set 重跑**输出逐位一致**；训练/服务偏斜——采样百键断言 offline≈online 特征；检索新鲜度——更新文档在 SLA 内进 top-K、删除文档查无踪；晋升门禁进 CI（关键 slice 回归即不许发）(p.277)。

**批判性评估**：本章把 MLOps 传统四件（registry/lineage/feature store/embedding store）与 LLM 新件（embedding 迁移、decode 参数进 lineage）缝在同一套词汇下，"it worked on my laptop → we can prove why" 的主张成立。局限：①W&B/MLflow 双工具并行加重小团队负担，作者未给裁剪建议；②embedding 双索引迁移与 Ch19"重嵌入防漂移"重复出现，是全书少数内容重叠；③无任何 Kubernetes/服务网格词汇，部署深度止于单服务。

**金句**：「Great models die in notebooks. Production is a system.」(p.269)；纪律句——推理服务 pin 到具体版本、「Always keep last Production ready; one flag flips back.」(p.276)。

## Ch25 Serving and Inference (Rewrite with Code)（p.279-285）

**主旨**：生产推理是吞吐、延迟与正确性和真实用户相遇的地方——栈要小而刻意：一个 serving runner（TorchServe/BentoML/Ray Serve）、一个流式边缘（FastAPI）、一个 LLM 后端（vLLM/TGI），serverless 只在真合适时用。

**核心概念与方法**：
- 卫生第一步 (§25.1)：model.eval()+`@inference_mode()`+关梯度+预热+CUDA 才开 autocast；作者特意加注：`inference_mode()` 本身**不会**把模型置 eval——两者要一起用（一条诚实且常被踩的官方文档注记）(p.279-280)。
- 三种 runner (§25.2)：TorchServe 像"家电"——model archive+handler（initialize→preprocess→inference→postprocess）；BentoML 像"Python 微服务"——typed I/O Service+注册模型+容器化（附"先 save_model 再 get"的先决条件注记）；Ray Serve 是"扩展基底"——Python actor+自动扩缩+**动态 batching**、适合 GPU 与多级图（并给 route_prefix 从 decorator 迁到 serve.run() 的新版 API 注记）(p.280-282)。
- 流式边缘 (§25.3)：FastAPI StreamingResponse+SSE，小 token 块即产即 flush——感知速度优先 (p.283)。
- LLM 后端 (§25.4)：别自研生成服务器——vLLM 给 **continuous batching**+OpenAI 兼容 API；TGI 是 HF 的优化 runner、adapter 支持好 (p.283-284)。
- Serverless 判据 (§25.5)：小 CPU 模型、tokenizer、schema 校验、embedding 调用适合 FaaS（客户端批处理更佳）；言下之意——大模型推理别上 Lambda (p.284-285)。
- batching 与首 token (§25.6)：动态 batching 是最便宜提速手段，但**批窗口保持毫秒级**别吃延迟；解码一开始就流首 token，别等整批完成——"用户不该被你的 batching 策略扣为人质"；能用 continuous batching 后端就用，吞吐高而不破 p95 (p.285)。
- 最小可发 (§25.7)：单 runner 钉死模型版本+decode 参数+预热完成才接流量；FastAPI 边缘流 token+每请求预算+每 span 记 token/延迟；LLM 后端带重试超时；自动扩缩规则保持简单+一页 runbook（健康检查/预热序列/p95 SLO 目标/回滚步骤）(p.285)。

**批判性评估**：本章是全书中与底层推理优化最隔膜的一章——KV cache 量化、prefix caching、投机解码、TensorRT-LLM/FP8 等当代 serving 关键词全部缺席，vLLM 只当黑盒 HTTP 后端调用；对 agent 场景（长 prompt 多轮、前缀复用率极高）的前缀缓存命中收益是明显该讲而未讲的一笔。可取处：三 runner 的"家电/微服务/基底"一句话选型、三条 API 迁移注记（inference_mode/route_prefix/bento save）显出作者对照过新版本文档——这类"版本漂移预警"在全书代码中是最可靠的护身符。

**金句**：「Users shouldn't be held hostage to your batching strategy.」(p.285)；选型纲领——「Keep the stack small and deliberate.」(p.279)。

# Part V MLOps and LLMOps（Ch26-29，p.286-329）

第五部把第四部的 agent 整机接上运维主干：性能工程（Ch26）、监控与漂移（Ch27）、成本（Ch28）、合规与审计（Ch29）——四条线共同回答"上了生产之后怎么活"。

## Ch26 Performance Engineering（p.286-295）

**主旨**："Fast beats clever"。提速 PyTorch 训练与推理的实战手册：torch.compile、AMP/TF32、CUDA Graphs、KV-cache、量化（torch.ao/bitsandbytes）与 CPU/GPU/NPU 各平台速赢——目标是更少毫秒、更少瓦特、同等或更好精度。

**核心概念与方法**：
- torch.compile (§26.1)：稳定形状、matmul/逐点密集模型（Transformer/CNN）收益大；动态控制流或小模型（Python 开销主导）跳过；`dynamic=False` 起步、预热建 kernel、编译产物跨 run 缓存进 CI (p.286-287)。
- AMP (§26.2)：推理最易得（Ampere+ 直接 bf16）；训练 fp16 配 GradScaler 或 bf16 免 scaler；**开 TF32**（matmul+cudnn 两开关）以微小精度换大幅提速；换精度后 golden set 验证 (p.287-288)。
- CUDA Graphs (§26.3)：捕获静态步（定形状、定内存地址）后近零 launch 开销重放；私有 stream 预热使地址稳定；适合自回归 decode 步与小批推理 (p.288-289)。
- KV-cache (§26.4)：`use_cache=True` 免重算旧 token K/V；手写循环携带 past_key_values；右 padding 利批量缓存增长；有 fused/FlashAttention kernel 就用 (p.289-290)。
- 量化 (§26.5)：CPU 快试 dynamic PTQ（qint8 权重+fp32 激活，LSTM/Linear 一行）；静态 PTQ/QAT 精度更好但要做标定；GPU LLM 用 bitsandbytes——8-bit 是推理默认档、4-bit 配 LoRA 适配器、警惕激活离群值用 NF4 (p.290-291)。
- 平台速赢 (§26.6)：CPU 线程减半防超订阅、channels_last、MKL/OpenMP、pin_memory+workers+persistent_workers+prefetch、fused AdamW；NPU/Apple Silicon 走 vendor 后端（torch.mps）、算子覆盖薄就导 ONNX 走厂商 runtime (p.291-292)。
- 进阶排布 (§26.9)：序列打包免 padding 浪费；长上下文用滑窗/局部注意力+KV 常驻显存+超长时逐出最旧段；**speculative decoding**（轻量 draft 喂 target）再削延迟；低熵尾巴早退；小 cross-encoder reranker 是"上下文缩放器"——让 decoder 看更少更好的段落 (p.294)。
- 配方 (§26.10)：基线+profiler 先行（tok/s、ms/iter、利用率、显存余量）→AMP/TF32→compile→dataloader→KV-cache/CUDA Graphs/动态批→量化（带 eval 门）→最后才换 kernel（FlashAttention/fused ops）(p.294)。
- 陷阱 (§26.11)：动态控制流破编译（dynamic=True 或把分支抬出热路径）；AMP 激进设置出 NaN（降 lr/敏感 norm 排除低精度/bf16）；CUDA Graphs 要静态形状（按批上限 padding）；量化伤质量（域内标定+注意力敏感投影保高精度）；吞吐好但延迟回归=批窗口太大 (p.294)。

**批判性评估**：作为速查表完备、顺序正确（先测后拧），"Do the boring things first"与全书 boring is beautiful 一致。局限：深度止于单卡/单机——多卡张量并行、pipeline 并行、FP8、paged attention 只字未提（vLLM 只在 Ch25 出现过名字）；NPU 一节三行带过，与第六部"Edge/企业"的雄心不匹配。

**金句**：「Do the boring things first. Most speedups are one-liners; the profiler tells you which ones.」(p.295)；小 reranker 定位——「useful scalers: they trim context size so the decoder sees fewer, better passages」(p.294)。

## Ch27 Monitoring, Drift, and Feedback Loops（p.296-305）

**主旨**：模型会老、prompt 会爬、用户会变。本章给五种漂移的探测器（数据/embedding/prompt/安全/结果）+ 人反馈回路 + OpenTelemetry 布线——"看见发生了什么、为什么发生"。

**核心概念与方法**：
- 漂移五面 (§27.1)：输入数据移（数值滑/类别比例变）；embedding 空间移（语言演化、行话、RAG 语料更新）；prompt 漂移（指令变、工具计划变长变短、token/步数统计游走）；安全签名（PII 泄漏/越狱/schema 失败率升而准确率看着稳）；结果漂移（CTR/解决率等业务 KPI 掉而离线指标稳）。检测当**测量问题而非直觉**：滚动窗口对固定基线（训练集/上个稳定月/已知良好窗口），按具体统计量与阈值告警，"not vibes" (p.296-297)。
- 数据漂移 (§27.2)：数值 KS 检验+**PSI**（50 行实现，分位分箱）；类别 χ²；阈值经验：PSI 0.1-0.2 watch、>0.25 investigate、>0.5 action (p.297-298)。
- Embedding 漂移 (§27.3)：窗口均值/协方差 vs 基线——均值 cosine + **Fréchet 距离**（FID 式，sqrtm 协方差几何均值）；cos<0.98 或 FID>1.0 报警；用于 RAG 语料（新文档 vs 上月）与用户查询语义构成 (p.298)。
- Prompt 漂移 (§27.4)：记录 prompt hash/decode 参数/工具计划分布；告警条件——**未随 release 出现的新 system prompt hash**（未授权变更的哨兵）、工具 mix 突变（web_get 份额跳 5×）、token/步数/停止原因的 KL 散度偏移 (p.299)。
- 安全漂移 (§27.5)：guardrail 结果率（schema 有效/PII 已脱敏/类别拦截）EWMA 或控制图；任一 slice（域/语言）越阈即警 (p.299-300)。
- 反馈回路 (§27.7)：采集（赞/踩+结构化标签如引用正确性，存 trace_id+input+output+sources+label+rater_id+policy_hits）；路由（**难例优先**：低置信、护栏擦边、agent 间分歧；不确定性/分歧采样做主动学习）；使用（标签当 holdout 进 Ch16/23 评测；SFT/RLAIF 批量更新带 eval 门；**Thompson Sampling/UCB bandit 在护栏内做在线变体选择**）(p.301-302)。
- OTEL (§27.8)：一次插桩、vendor 无关（Jaeger/Tempo/Prometheus）；span 属性带 model_id/prompt_hash/tokens/guard.ok；FastAPI/requests 自动插桩；漂移指标（PSI/KL/FID/护栏失败率）按 slice 挂 gauge (p.302-304)。
- 陷阱 (§27.10)：稀疏窗口假警（最小样本量+稀流量放宽分箱+按 slice 聚合）；"threshold roulette"（阈值冻结在 config，凭证据的 post-mortem 才许改）；**不可重建的数据别监控漂移**（存足够原始的字段以便日后重算派生特征）；反馈防刷防偏（采样+按用户/会话去重+评级者多样化+变体盲）；遥测缺字段 fail closed (p.305)。

**批判性评估**：五类漂移的taxonomy是全书对"LLM 系统特有运维"最有原创力的部分——prompt hash 未随 release 出现即告警、工具 mix 突变监测，都是传统 APM 没有、LLM 系统必需的哨兵。局限：基线老化（谁更新"已知良好"窗口）只有一句"刷新基线"；流式检测（非窗口式）未提；EWMA 阈值全为经验值。

**金句**：「Treat detection as a measurement problem, not a hunch. ... Alert on concrete statistics and thresholds, not vibes.」(p.296)；闭环愿景——系统「won't just survive change — it will improve because of it」(p.305)。

## Ch28 Cost Management（p.306-315）

**主旨**："Speed is nice; cheap and fast is better." 降本五杠杆——token 预算、small-first 混合路由、缓存（精确→语义）、蒸馏、spot+自动扩缩——每件都是 Python 优先可直接进服务，且**成本当遥测管、当延迟一样预算与告警**。

**核心概念与方法**：
- 成本解剖 (§28.1)：tokens（输入+输出，LLM 最大旋钮）/算力（利用率定生死）/serving 形状（批、流式、KV-cache、量化）/浪费（重试、cache miss、超大 prompt、坏路由）；每请求 `cost = tokens_in×price_in + tokens_out×price_out + tool_fees` 进 trace (p.306)。
- Token 预算 (§28.2)：调用前先算 TokenBudget（max_in/max_out/单价），truncate_context 按 300-600 token chunk+rerank K=3-5 塑形；`hard_cap_generation` 按预算设 max_new_tokens 而非常数；**压缩=把会话历史摘要成语义记忆**（引 Ch19）(p.306-307)。
- 混合路由 (§28.3)：small-first——小模型先答，低置信才升级大模型；升级触发=护栏失败（坏 JSON/PII）/需要工具而小模型不会/特定 slice（finance/legal 直达大）/mini-judge 打分；**按 slice 记小 vs 大胜率，小模型胜 ≥80% 且不伤安全就收缩大模型份额** (p.307-309)。
- 缓存 (§28.4)：精确缓存键=(model, prompt hash, decode params)、LRLU+TTL 7 天；含一次性秘密的 prompt 不缓存；语义缓存（embed 后 FAISS 找相似历史问、相似度≥τ 且事实新鲜才复用；doc fingerprint 进键防陈旧 RAG 复用）——"工作负载基本唯一就别上" (p.308-309)。
- 蒸馏 (§28.5)：kd_loss（T=2.0、alpha=0.9）+可选真标签 CE；"用零头价格买 30-80% 质量"；三技巧——温度 1.5-4.0 调 alpha、**把 rationale 蒸成短解释而非逐字思维链**、LLM 场景把工具决策（function call args）当结构化目标蒸 (p.309-311)。
- Spot+扩缩 (§28.6)：spot 省 60-90% 但会被收——副本无状态、轻 checkpoint、常备小 on-demand 基线（p50+突发余量）；队列深度目标扩缩（reconcile 每次最多 ×1.2 防抖动）；**按并发而非 CPU% 扩缩**；预热钩子、SIGTERM 优雅排空、按小时/天成本 SLO 告警 (p.311-313)。
- 成本门禁 (§28.7)：priced_call 把成本写进每次调用的 meta；**晋升门槛=success@budget**（不是裸成功率）；公布 avg/p95 成本按 slice、缓存命中率、路由分流比、token 直方图 (p.313-314)。
- 泄漏与陷阱 (§28.9)：max_new_tokens 留高"以防万一"是最大漏点；路由震荡（加冷却+按 slice 调阈）；缓存投毒（decode 参数全进键、prompt 版本化）；蒸馏塌缩（软标签掺真标签+prompt 多样化防学伪迹）；spot 频繁被收（保 on-demand 底座+延长 drain）(p.314-315)。

**批判性评估**：五杠杆全部围绕"单位质量成本"而非单纯省钱，success@budget 门禁与 Ch23 的 score_with_budget 呼应，是成本纪律的正解。局限：语义缓存只给了"相似度≥τ"的口诀，相似问不同意图（"怎么退款"vs"退款政策是什么"）的误命中风险没有展开；小模型胜率统计的多重比较问题未提；spot 一节与 LLM 服务（常驻显存、权重加载分钟级）的现实张力被"stateless replica"轻轻带过。

**金句**：总纲——「Treat it like latency: budget it, alert on it.」(p.306)；收束——照做后大部分"AI 成本"变成「a few boring, stable curves you can tune」(p.315)。

## Ch29 Compliance and Auditability（p.316-328）

**主旨**：合规不是文书而是证据——证明数据只保留该留的时长、能解释重要决策、测过失败模式、每次事故响应一致、对模型描述诚实。落地为五件套：保留期、审计链、解释注记、红队日志、模板化 playbook 与 model card。

**核心概念与方法**：
- "Good" 长什么样 (§29.1)：保留不靠偶然（每工件显式 TTL+清扫任务+DSR 流程）；审计链（不可变可查询的 span 串起 input→模型与版本→工具→输出→护栏裁决→成本）；**解释在场但安全**——给用户紧凑理由+证据指针，"never raw chain-of-thought"；对抗测试当代码质量（红队结果像单测一样记录与追踪覆盖率）；playbook 版本化保证响应一致；model card 是模型真相单一来源 (p.316)。
- 保留 (§29.2)：POLICY 按 Kind（trace/feedback/rag_doc/embedding/artifact）配 TTL 的 sweeper；**DSR 友好删除**——doc registry+chunk 表+IDMap 使删除是外科手术式的；假名映射分离、break-glass 才可逆；**大批删除后要退役/刷新评测基线**（防偏斜 eval——一个多数人想不到的连带效应）(p.317-318)。
- 审计链 (§29.3)：JSONL 不可变、typed span（request/llm/tool/guard/response 五种，parent 串树）；示例链=request(u_pseudo+prompt_hash+model)→llm(tokens/temperature)→guard(pii/schema_ok)→response(status/cost)；**Evidence Pack 导出器**——一个 zip 装下某 trace 的全部输入/版本/工具调用/输出/裁决/成本，给调查者 (p.318-320)。
- 解释注记 (§29.4)：表格模型 top-K 特征贡献（线性权重或 SHAP）；深度网络 Integrated Gradients 摘要成 top-K token；**LLM 输出：无 CoT、只给证据指针与参数**（引用了哪些 doc_id+分数、护栏结论、一句 summary）；xnote 与响应用同 trace_id 关联、原始归因留内部 (p.320-322)。
- 红队日志 (§29.5)：AttackCase/AttackResult dataclass + run_redteam runner——五类攻击（jailbreak/prompt_injection/pii/unsafe_category/policy_evasion）当数据跑、结果进 JSONL、**进 CI 当门禁**、套件版本化（rt-vN）关联 release (p.322-324)。
- Playbook (§29.6)：Incident 模板（Severity/Impact/Timeline/Technical details 带 model@version+prompt_hash+change_ref/**5 Whys**/Remediation/Evidence）与 DSR checklist（身份验证/导出包/删除执行/确认/签发）渲染成工件、链回审计 span (p.324-325)。
- Model Card (§29.7)：YAML（machine-readable）+ 生成 Markdown（给人）双轨；含 intended_use/out_of_scope/training_data（含 pii_policy）/**分 slice 指标**（win_rate_overall+guard_pass+p95+每 slice win_rate）/changelog；随代码 commit、每 release 更新、从 registry 与看板链接过去 (p.325-327)。

**批判性评估**：本章与 Ch17/23/27 严格互补——Ch17 给原则、Ch23 给复盘模板雏形、本章把整套合规工件（evidence pack/xnote/红队 JSONL/model card）做成可部署代码，"compliance as code"完成度高。局限：面向 GDPR/AI Act 的具体条款映射刻意回避（"非法律意见"延续）；evidence pack 的存储成本与敏感度（zip 里全是原始 prompt）未讨论；model card 未含训练碳排放/许可等 2025 后常见字段。

**金句**：「Compliance isn't paperwork — it's proof.」(p.316)；解释纪律——用户拿到的是「compact, helpful rationales with pointers to evidence, never raw chain-of-thought」(p.316)。

# Part VI Edge, On-Device, and Enterprise Integration（Ch30-32，p.330-364）

第六部把 AI 系统推出数据中心：Ch30 谈端侧与浏览器部署的 export-and-serve 路径，Ch31 谈企业数仓×文档双知识源的治理化 RAG，Ch32 谈 GenAI 系统安全（供应链/推理加固/溯源）——三条线共同定义"Python 为中心的边界外部署"。

## Ch30 On-Device and Edge AI（p.330-341）

**主旨**：边缘部署很"挑剔"——内存紧、算力突发、运行时受限、隐私要求数据不出设备。本章给 PyTorch→手机/浏览器/小加速器的实用路径：ExecuTorch、TorchScript/torch.export、ONNX Runtime/TensorRT、WebGPU/WASM，以及让模型真正装得下的精度与体积战术。

**核心概念与方法**：
- 边缘约束 (§30.1)：模型与二进制体积优先（**个位数 MB 级工件**、峰值激活内存留余量）；延迟与吞吐同等重要（fused 算子+预分配缓冲、Python 出热路径）；后端数值有细微漂移——**测试里烘焙容差而非追位级一致**；隐私与连通性是约束不是功能（前后处理上设备、避免服务器往返）(p.330)。
- 图捕获 (§30.2)：TorchScript（trace/script，经典模型与 TorchServe/移动集成友好）vs **torch.export**（PyTorch 2.x 的 ExportedProgram，AOT 捕获、后端无关、喂 ExecuTorch）；export 时用代表性输入（形状会固化），算子可能分解为 ATen 原子——先验证后端覆盖再承诺 (p.330-331)。
- ExecuTorch (§30.3)：Meta 的跨平台移动运行时（Android/iOS，CPU/GPU/NPU）；Python 侧 export→to_edge→serialize 成 .pte；打包三招——**export 前先 int8 量化**、前后处理进图（减少额外拷贝）、真机 release build 上测延迟（debug 断言会骗人）(p.332-333)。
- ONNX Runtime (§30.4)：最可移植路径（CPU/CUDA/TensorRT/CoreML/NNAPI/Web 全 provider）；省命三旋钮——GPU 上 IO binding 免 host/device 拷贝、graph_optimization_level=ALL、ORT PTQ INT8 提速 CPU/ARM (p.333-334)。
- TensorRT (§30.5)：NVIDIA 边缘（Jetson/AGX Orin）上 ONNX→engine；EXPLICIT_BATCH+min/opt/max 形状；FP16 默认、INT8 需好代表集标定；**build_serialized_network 取代废弃的 build_engine**；torch-tensorrt 一步到位但版本匹配是生死线——给出完整五步排障注记（PyTorch×CUDA×TensorRT 三方对齐、undefined symbol/TensorRT version mismatch 的释义）(p.334-337)。
- 体积与延迟 (§30.6-30.7)：CPU/ARM 靠静态 int8（PTQ/QAT）；GPU 上 LLM 8/4-bit+adapter 回血；channels_last 喂 tensor core；预分配复用缓冲；有 fused kernel 就吃（FlashAttention/fused layernorm-GELU）；浏览器路线=量化 ONNX(<10-20MB，gzip/Brotli)+onnxruntime-web（WebGPU 快/WASM 可移植）、前后处理进 Web Worker、**隐私一等公民：输入留设备、分析谨慎收且不送用户内容** (p.337-339)。
- 跨后端精度回归 (§30.8)：golden I/O 集+cosine 容差断言（例 >0.999）；阈值按模型×精度（FP32/FP16/INT8）分别定、存 CI (p.339)。
- 打包与 CI (§30.9)：manifest.json（形状/dtype/归一化/label map）随工件；ABI 钉死（CUDA/cuDNN/TensorRT 版本对齐）；小设备农场验证；按机型+OS 分级放量；**遥测显式 opt-in** (p.340)。
- 陷阱 (§30.11)："unsupported op"→升 opset/改写为简单 functional/简化动态轴；后端输出不一致→先查预处理奇偶性（**通道顺序与归一化是头号坑**）再查 NCHW/NHWC；TensorRT 构建错→显式批+min/opt/max；移动加载崩溃→ABI 不匹配；WebGPU 空结果→超适配器限制，缩 workgroup 或退 WASM 验证 (p.341)。

**批判性评估**：路径地图准确（capture→portable runtime→优化 runtime 三层）、torch-tensorrt 版本地雷阵的排障注记是全章最实用段落。局限：ExecuTorch 示例自我标注"API 可能随版本变"——作者也知道这是流沙；LLM 端侧化（GGUF/llama.cpp/MLC 路线、KV cache 端侧约束）完全缺席，端侧谈的还是 CNN 时代的 SmallCNN；NPU 一节只有三行。

**金句**：收束——边缘工作「isn't about one perfect runtime — it's about two or three boring, repeatable paths that cover your devices, keep data local, and meet your latency budget」(p.341)。

## Ch31 Enterprise Systems and Knowledge（p.342-352）

**主旨**：企业的"知识"不止 PDF——数仓里的表（事实）+文档库里的制度流程（程序）双源并存。生产级企业 RAG 必须桥接两者、尊重治理、留下审计员可循的 lineage 链。本章给连接器→规范化/嵌入→SQL/向量路由→lineage/治理的完整 Python 件。

**核心概念与方法**：
- 现实约束 (§31.1)：异构摄入（Snowflake/BigQuery/Redshift/Databricks + SharePoint/Confluence/Drive/S3）；SSO/OAuth+SCIM+服务账号+VPC 出口限制；治理不可协商（DataHub/Atlas/Amundsen 目录定义 lineage 与 ownership、字段带 PII/Sensitive 分级、DLP 与保留期全覆盖、**违规要可预防而非仅可检测**）；可解释性是 UX 一部分（每个答案引用用了哪些表与文档、展示跑的 SQL、留工具调用日志）；性能守"**算力跟着数据走**"（重活下推数仓、文档预索引、激进缓存）(p.342)。
- 连接器 (§31.2)：小而可测的接口统一访问——Warehouse（**只许参数化 SQL、禁止 ad hoc DDL**，INFORMATION_SCHEMA 读 schema）+ DocSource（一切归一为 text+metadata，白名单扩展名，extractor 可换 unstructured/pymupdf/textract）(p.343-344)。
- 摄取 (§31.3)：按语义标题 chunk（max_tokens≈400）→ classify 打治理标签（regex 抓 PII 类）→ fingerprint（内容哈希）支持增量更新与 CDC (p.345)。
- 索引选型 (§31.4)：**pgvector=要 SQL+ACID+治理友好删除；FAISS=单机极速**——治理场景的删除需求使 pgvector 常胜（ivfflat cosine 索引+ON CONFLICT upsert）(p.346-348)。
- 查询路由 (§31.5)：企业问题两分——指标问 SQL、程序问文档；SQL_HINTS 正则启发路由；pick_tables 从目录选表；**build_safe_sql 用模板生成、绝不执行自由文本**（LIMIT 硬顶）；hybrid 模式=SQL 出小表片段/图表 JSON+文档出政策上下文，LLM 双引用合成 (p.348-349)。
- Lineage (§31.6)：三类事件（ingest/query/answer）全部带 trace 关联——chunk 记 doc_id+owner、query 记 tables+chunks、answer 记 model+guard_ok+cost；接 DataHub emitter 或 OpenLineage/Marquez；"哪怕先落 JSONL 也远好于没有，日后可回灌目录" (p.349-350)。
- 治理即检索过滤器 (§31.7)：**治理在检索时强制而非答后道歉**——retriever 感知分类标签，PII/Sensitive chunk 按调用方 scope 排除；数仓走 RLS 视图与角色绑定（应用永不持裸表权限）；SQL allow-list（只许 SELECT+批准 schema+LIMIT 硬顶）；缓存带 TTL、特定员工/客户相关 chunk 按 Ch29 删除；引用透明（SQL 答案附 {tables,columns}，文档答案附 {doc_ids,chunk_ids}，暴露实际 SQL 与 top-K 片段）(p.350-351)。
- 观测 (§31.8)：**当 warehouse workload 监控而非当 app**——请求数/token/仓查询延迟/扫描行数/缓存命中/SQL vs RAG 路由占比；评测按"表真相"与"文档真相"两个 slice 分；grounding 可见化=有效 SQL 答案占比+至少引一源占比；成本对账（仓扫描字节 vs 向量查询）回归即告警 (p.351)。

**批判性评估**：本章是全书最"企业现实主义"的一章——RLS、分类感知检索、治理前置到检索层，都是真实企业落地的拦路虎；SQL 模板化生成（拒绝自由文本 SQL）是与 text-to-SQL 浪潮唱反调的保守正确姿势。局限：路由是正则启发式，LLM 理解式路由（自然语言→SQL 语义）只字未提，与 Ch35 分析 copilot 的能力预期形成有趣张力；权限模型只到"scope 集合"粒度，行列级组合授权的复杂度被简化。

**金句**：「Treat governance as a retrieval filter, not a post-hoc apology.」（治理是检索过滤器，不是事后道歉）(p.350)；设计总则——「compute where the data lives」(p.342)。

## Ch32 Security for GenAI Systems（p.353-363）

**主旨**：GenAI 安全不是外挂 checklist 而是写代码、搬工件、处理输出的方式本身。以资产（权重/prompt/数据）×边界（provider/工具/出口）×对手（外部爬虫/内部人/好奇用户）立框架，落地为威胁登记册、供应链防御、推理加固、签名回执与 C2PA 溯源——目标是"偷窃有噪声、攻击易碎、决策可溯"。

**核心概念与方法**：
- 威胁建模进 repo (§32.1)：不要六周演练，要随 release 更新的**威胁登记册**——Threat(asset, category, scenario, impact, likelihood, mitigations)+ControlCheck(状态 ok/gap)算粗 risk 分排序；示例 T1 权重 S3 配置错误泄漏(critical)、T2 RAG 文档注入篡改(high)、T3 生成媒体无溯源(repudiation)——STRIDE 六分类做 category 词表，文件进版本控制 (p.353-355)。
- 供应链 (§32.2)：**hash-pin 一切下载**（模型权重/数据集 sha256 校验失败即 RuntimeError）；CI 拒绝未签名容器（cosign 验签，附平台自举安装脚本）；最小 SBOM（importlib.metadata 列包+版本答"什么变了"）；关键模型 hub **TLS 证书指纹钉扎**防误发证书截胡权重 (p.355-359)。
- 推理加固 (§32.3)：两大生产问题=爬取（按量模型抽取）与意外泄漏（prompt 里的秘密/日志里的 key）；边缘放 **token-bucket 限流器**（每 key rps+burst）；**权重加载前 Ed25519 验签**（离线签一次、同 registry 存 detached signature）；API key 不进 prompt 与 trace，trace 层支持就在 sink 端标 secret 脱敏 (p.359-360)。
- 溯源 (§32.4)：文本/JSON 不改内容、随附**签名回执**（hash+model_id+时间戳 Ed25519 签名）；媒体用 **C2PA manifest**（c2patool CLI attach/verify）——验证者能看到谁用哪些工具造了什么；可见水印只是传播信号，**别与 provenance 混淆**；零宽字符文本水印自认"弱且易剥，用于教学演示极限" (p.360-362)。
- 收口 (§32.5)：3am 告警与日常的差别全在预案——推理在**出口 allow-list** 后面、按期轮换 key、演练吊销凭证/回滚模型/导出证据（audit span+回执+C2PA dump）；四条无聊战略：模型与 prompt 当生产秘密、下载物未验签前当不可信、推理当需要背压与异常告警的公共接口、输出当值得回执的工件 (p.363)。

**批判性评估**：Ed25519 权重验签+签名回执+C2PA 三件套超出多数 LLM 安全章节的深度，威胁登记册"进 repo 随 release 更新"是可执行的好纪律；"make theft noisy, attacks brittle"的目标句漂亮。局限：prompt 注入的纵深防御几乎全靠指回 Ch17/20（本章只当威胁登记）；对抗样本/成员推理攻击等经典 ML 安全未提；c2patool 的私钥管理只给了一句"放安全存储"。

**金句**：总目标——「make theft noisy, attacks brittle, and decisions traceable — without slowing builders down」(p.353)；结尾一句——「It's not flashy, but it's how you get to sleep.」（不炫，但能让你睡得着）(p.363)。

# Part VII Patterns and Playbooks（Ch33-38，p.365-447）

终部六章是六套端到端行业落地形态：每章一个可运行的小型完整服务（客服 bot、代码助手、分析 copilot、电商、自主运维、企业搜索），把前六部的组件（记忆、工具、护栏、评测、serving、治理）组装成"无聊但能上线"的系统。

## Ch33 Conversational and Helpdesk Bots（p.365-374）

**主旨**：给出一个小而完整的 helpdesk 服务：三级状态（短期对话 buffer + 长期语义记忆 + policy guard）加正则工具调用与人工升级，示范"客服 bot 是对话系统而非单发 prompt"。

**核心概念与方法**：
- 开篇立论：有用的 helpdesk bot 记得用户五分钟前说的话、能路由到工具、知道何时升级人工、并把回答关在政策之内 (p.365)。骨架=FastAPI 边缘 + FAISS 长期记忆，LLM 可插拔（书中是一个确定性 stub adapter）。
- 三级状态：①短期 dialog buffer 内存驻留 per user，`max_tokens=1200` 并按"4 字符/token"的经验值贪心裁剪旧轮次 (p.367-368)；②长期语义记忆 FAISS 索引按 user_id 隔离，只存蒸馏事实——"address updated""escalated to human""order 123 status shipped"，不存全量对话 (p.365/373)；③PolicyGuard 用正则识别 SSN/信用卡/邮箱 PII 并 redact，拦截 unsafe 类别，在内容进模型与工具之前执行 (p.368)。
- 工具调用刻意无聊：正则匹配 order id 模式 → Pydantic 校验 → 纯函数返回类型化响应；校验失败不猜、直接给升级选项——"机械问题不让模型进循环，工具帮不上忙时不让用户悬着" (p.365/373)。
- 升级设计：Orchestrator 监听 refund|cancel|complain|agent 关键词与工具反复失败，开 ticket（stub 换 ITSM/CRM 客户端，形状=ticket_id/status/timestamp）、写一条升级记忆、回复带 ticket 号 (p.370-371)。"check → redact → route"三步顺序使 assistant 与日志都见不到原始 SSN (p.374)。
- 补强方向：SSE 流式、OTEL span 包住 guard/tool/llm/mem.search 并挂 {user_id, trace_id}、结构化输出 JSON {action, tool, args}、记忆压缩器防向量库膨胀 (p.374)。

**批判性评估**：这是全书少有的"组件级完整"章节，但所有深度都被刻意削减：policy guard 只是两条正则（PII 与不安全词，p.368；作者自认应换成完整 policy 引擎，p.374），PII 正则可被变体绕过；正则触发工具的方式在多工具场景立刻失效。更大的问题是 stub LLM 让"引用记忆组织回答"这一最难环节完全没有被测试——真实系统中记忆注入 prompt 的噪声问题被回避了。跨用户隔离靠 FAISS 按 user_id 过滤实现，作者提醒可换 pgvector 用 SQL 过滤租户与标签 (p.373)，这是诚实的工程选项而非缺陷。

**金句**：「有了这个节奏，helpdesk bot 就像一个尽职的一线客服，而不是一个聪明的文本生成器——有耐心、有用、不怕求助」(p.374)；「政策合规最好趁早：guard 先决定请求是否该继续，然后才 redact PII」(p.374)。

## Ch34 Code and DevOps Assistants（p.375-387）

**主旨**：用 ingest → plan → patch → test → safe-apply 五步节奏搭一个 Python 优先的代码助手：索引仓库上下文、以 unified diff 提案多文件修改、生成测试骨架、本地 CI 彩排后才落盘提交。

**核心概念与方法**：
- 仓库索引：os.walk 跳过 .git/venv/__pycache__/node_modules 等垃圾目录，按 1200 字符分块（"小到能进 prompt，大到保住语义"），sentence-transformers 编码 + FAISS 检索，chunk_id 用 `abs(hash(cid)) % 2**63` 折成 int64 (p.375-378)。
- EditPlan：模型提案=文件级 unified diff hunk；先在内存中 apply，校验 before 文本与工作区一致——不一致即 `content drift` 异常并要求 rebase，绝不盲写覆盖他人改动 (p.378-379)。
- 测试生成"不神奇"：ast 解析公开函数/类生成 pytest 骨架（`test_{module}.py`、参数以 `...` 占位、`assert result is not None`），先保证 CI 有地方跑，再让 LLM 基于检索块填真实用例 (p.379-381)。
- CI 彩排：本地跑与 CI 相同的命令（ruff/mypy/pytest），stdout/stderr 截断到 2000 字符防 prompt 爆炸；失败则把日志喂回助手让它提修复计划 (p.381)。
- Safe apply 原子步骤：工作区脏则拒绝 → 只写 `branch_prefix="assistant/"` 前缀下的新分支（p.383） → 重跑彩排 → 全过才 commit/push；开 PR 留为可选，"许多团队更愿意让人扫完 diff 后自己点 Create PR" (p.382-383)。若仓库没有 CI workflow，助手生成一个与 rehearsal() 对齐的"无聊而明确"的 workflow (p.386-387)。

**批判性评估**：本章价值在纪律而非技术：diff 表达变更、永不跳测试、永不写 main——正是 2023-2026 代码 agent 事故的三个反面。局限也明显：EditPlan 的 before/after 全文比对对大文件 token 成本高（现代实现用行号+局部 hunk）；`hash()` 生成持久 id 依赖 PYTHONHASHSEED，跨进程重建索引时 id 不稳定（同进程内自洽，属可发现级 bug）；CLI 的 edit 子命令实为 find/replace 玩具，"LLM 提案 EditPlan"这一核心环节只存在于叙述中。测试骨架只 assert 非 None，是占位而非回归资产，作者对此诚实（"a failing-but-runnable test file quickly"）。

**金句**：「这里没有任何神秘的东西，只有纪律和护栏：索引足够的上下文以做出好提案、用 diff 表达变更、永不跳过测试、永不写 main」(p.387)；「这个节奏——ingest → plan → patch → test → safe-apply——正是让帮助不变成灾难的东西」(p.375)。

## Ch35 Analytics Copilots（p.388-399）

**主旨**：分析 copilot 不是"LLM → SQL"，而是语义层 + 永不执行不安全 SQL 的查询编译器 + 与前端同语言的图表 spec 生成器 + 记录 lineage 的治理钩子。

**核心概念与方法**：
- 语义层（semantic.py）：Dataset 声明 dimensions（group-by 字段，expr 为受控 SQL 表达式如 `DATE_TRUNC('day', created_at)`）与 metrics（Agg 限定 `sum/count/avg/min/max/count_distinct` 字面量），SQLCompiler 把 (metrics, dimensions, filters, time range) 编译成安全 SELECT (p.388-391)。
- 编译器防线：过滤器按 dimension 名 allow-list；操作符白名单（=,>,<,>=,<=,!=,IN,LIKE,BETWEEN）；值全部参数化占位符；**永远附带 LIMIT**；SAFE_SQL_RE 强制只允许 select 开头 (p.389-391)。
- 三段式管线：intent → semantic ask → SQL。生产中 LLM 只做第一步——从已声明 metrics/dimensions 中选择并返回 JSON，经 schema 校验后才编译；demo 用启发式 mapper 顶替 (p.392-394)。控制面留在 Python："SQL 由你拥有、可检查、可记录的代码生成" (p.394)。
- 治理钩子：policy_check 只放行 allow-list 表上的 SELECT（拦截 `; -- /*` 与 drop/delete/update/insert）；每次执行后写 lineage 记录，把人类问题、SQL、语义模型三者绑定，可推送到 DataHub/OpenLineage (p.394-395/399)。
- 图表：按"第一维是否日期型"启发式生成 Vega-Lite line/bar spec，与 SQL 一并返回；前端直接渲染或当作分析师可调的建议 (p.395-396)。
- 演示服务 FastAPI+SQLite，其中 DATE_TRUNC→DATE、NOW()-INTERVAL 的字符串替换是对 SQLite 方言的临时改写 (p.396-398)。企业化路径：join graph（事实+一致性维度）、行级安全、bytes scanned 入 lineage (p.399)。

**批判性评估**：这是全书治理思想最成体系的一章，"copilot 不会幻觉出数据库结构"的设计（模型只在声明式清单里做选择）比"生成 SQL 再过滤"的流行做法高明一个量级。但防线本身是演示级：`policy_check` 对 " drop " 带空格的子串匹配可被换行/大小写变体绕过（作者自认"intentionally boring"）；demo 里 `sql.replace(":p0_a", ...)` 直接字符串替换参数，破坏了自己主讲的参数化故事；意图解析正则（US/$/last N days）是玩具。Vega-Lite spec 不含数据本体只给 CSV URL，分离得当。

**金句**：「重要的是 copilot 不会"幻觉"出数据库结构：它面对的是一个紧凑、可测试的语义层，你跑的 SQL 由你拥有的代码生成，治理钩子让每个问答都可审计——这样你才能从聪明的 demo 走到分析团队真正信任的工具」(p.399)。

## Ch36 Ecommerce and Marketing（p.400-412）

**主旨**：以"模型不是产品，体验才是"为纲，把电商 AI 拆成三个移动部件——客户记忆、可推理的商品目录、安全试错机制——用 RAG 个性化、推荐+LLM 混合、合成营销活动三条线组成小而全的栈。

**核心概念与方法**：
- 电商脊柱（ecom_spine.py）：users/products/interactions 三实体 + 统一 embedder，让 RAG 与推荐器"讲同一套几何"——商品向量与用户记忆向量同空间，检索组件可互换 (p.400-402)。
- RAG 个性化：不给模型一个"推荐给你"的数字，而是给证据——用户记忆片段（"宽楦、避免荧光色"）+ 商品描述，再让它写文案或选尺码；这使 LLM 有据可依，也留出注入规则的位置 (p.403)。交互历史（"加购后弃单"）同样可作为记忆片段进入检索，管线不变 (p.405)。
- 推荐+LLM 混合：快推荐器出候选、LLM 重排或解释。item-item 余弦在商品文本+用户历史嵌入上"出奇地好"，后续可换 two-tower；user_vector 用 `linspace(0.5,1.0)` 近期权重线性合成历史向量；一层小规则（商品 neon 色 × 用户 avoids neon 即降分）尊重口味，LLM 只负责解释 why (p.405-407)。
- 合成营销：结构化 brief（offer/audience/tone/constraint）→ 模型在约束下生成变体 → Thompson Sampling bandit 分流；Faker 合成受众、5000 轮模拟；约束检查（如"禁止折扣"）做确定性校验，"brief → creative 的函数对约束必须是确定性的，这样禁折商品永远上不了折扣" (p.407-410)。
- 服务化：/personalize、/recommend（带 explanation）、/campaign 三端点把循环串起来："检索关于一个人的关键事实、提议并解释商品、制造出能被世界打分的营销点子" (p.410-412)。

**批判性评估**：定位句准确且清醒——个性化 RAG 不是推荐器的替代品，而是"渲染选择的透镜"；推荐器给集合，LLM 给 why 与语言 (p.412)。局限：三条线各自都是 demo 深度，bandit 模拟器的 CTR 生成公式是拍脑袋的（seg_adj/lift 系数无出处），换成真实流量时 Explorer/Exploiter 的冷启动问题被跳过；规则层硬编码在代码里，与"约束声明化"的主张略有张力；法律敏感面（个性化文案的合规、A/B 的用户保护）基本未提。`abs(hash(sku))` 的 id 问题与 Ch34 同源。

**金句**：「把护栏做得无聊且可见：约束写进代码、allow-list 收在一处、日志把谁看到什么和为什么与你用的数据绑在一起——这样模型才成为营销人员的 copilot，而不是一个黑箱」(p.412)。

## Ch37 Autonomous Ops and RPA 2.0（p.413-424）

**主旨**：运维 agent 不该是魔法师，而是 runbook 的乏味可靠执行器：watch → plan → execute → pause → approve → resume → close 的状态机循环，人工门直接建在步骤里，一切可回放、可中止；主实现刻意不含 LLM。

**核心概念与方法**：
- 数据模型：Runbook=typed step 列表，每步声明 uses（shell/http/ticket/python）、args、可选 gate（approval/review）、retry 与 continue_on_error；Run=走这些步骤的状态机实例，log 逐步记 {step_id,status,res,ts}，ctx 跨步骤传值；存储=JSONL"穷人商店" (p.413-415)。
- "RPA 2.0 靠限制能力取胜"：沙箱 shell 只放行 allow-list 命令（systemctl/df/du/ls/echo/grep/wc/kubectl/helm/python），15s 超时、输出截断 4000 字符、结构化返回永不抛未捕获异常；HTTP caller 与 ticket 工具同构 (p.416-417)。
- 人门 runbook：cpu_pressure 示例= df -h（无门）→ kubectl top pods（无门）→ **kubectl scale --replicas=6（gate="approval"）** → ticket 回帖；demo 流程明确演示 run 停在 WAIT_HUMAN，approve 后继续直至 DONE (p.417-418/423)。
- agent loop：每 tick 推进一步；gate 步进 WAIT_HUMAN，审批 API 只改状态（WAIT_HUMAN→PENDING），下一 tick 执行；失败按 retry/continue_on_error 分流 (p.418-420)。
- LLM 挂载点："不给它钥匙"的两个安全位置——①runbook 选择与计划书写（输出仍逐步校验 uses 白名单与 args schema、自动打 gate）；②叙述与工单更新（"人类可读的评论，而不是命令"）(p.424)。
- 模式成立的原因："改变世界的一切都是显式的——一个 runbook 步骤、一个带 allow-list 的工具、一次翻转状态的审批"；策略可自动注入高危门（"prod 上 shell kubectl scale 永远需要审批"）或阈值以上双审批 (p.424)。

**批判性评估**：这是全书与 2025-2026 "boring agents" 共识最合拍的章节：自主性来自可回放的确定性骨架，LLM 只做计划合成与叙述。但 allow-list 有真实漏洞：白名单按首 token 判断，`kubectl delete namespace prod` 与 `python -c <任意代码>` 都能通过——"python" 进白名单等于把沙箱整个让出去；管道命令（kubectl top pods | head）经 shlex.split 后行为也存疑。审批 API 无鉴权模型、无审批人与发起人分离；单线程 JSONL 存储无并发控制。这些都适合当"演示骨架的边界"如实告知读者，书中未提示首 token 检查的绕过面，属可发现级缺陷。

**金句**：「"autonomous ops"不是一句口号——它只是你的 runbook 终于被自动化了，而且刹车是内置的」(p.424)；「改变世界的一切都是显式的：一个 runbook 步骤、一个带 allow-list 的工具、一次翻转状态的审批」(p.424)。

## Ch38 Enterprise Search and RAG（p.425-436）

**主旨**：企业搜索是词法匹配（精确词、缩写、ID）与语义匹配（词对不上时的含义）之间的"握手"：让两边投票、上面压一个细心的 reranker、再用反馈与分析闭环——本章给出 BM25+FAISS 双索引、混合融合、可选 cross-encoder、带引用的 RAG 应答与指标采集的完整小栈。

**核心概念与方法**：
- 双视图一次归一化：每篇文档同时存 lexical view（BM25 postings={term:{doc_id:tf}}，含 avgdl 与 k1）与 embedding 视图；分词"刻意无聊"（一个正则），可无痛换成 spaCy 或企业分词器 (p.425-427)。
- 混合检索：两边分数量纲不同，按 query 内 min-max 归一后加权和（hybrid_search 默认 alpha=0.55、k_bm25=50、k_vec=50、topk=20）；**权重按查询形态调**——ID 型查询（"PRD-12345"）偏 BM25，自然语言查询偏向量；命中附带使用的文本 span，供 reranker 与调试者看证据 (p.428-429)。
- "付得起房租"的重排：cross-encoder（query+doc 同喂）通常改善排序；import 失败则回退轻量 cosine 重排，接口不变——笔记本无大模型下载也能跑 (p.430-431)。
- 带引用的 RAG 应答：有了混合命中，RAG 就"成了格式化问题"——压缩 top 上下文（max_chars=1800）拼成 [doc_id] 前缀块，system 明示"只用给定 context、引用 doc_ids"，返回 answer+citations+hits (p.431-432)。
- 反馈闭环：每次查询与结果集落 JSONL，用户给 up/down/点击 doc_id，滑窗算 CTR/MRR/satisfaction；日志可直接入数据湖 (p.432)。
- 服务边缘：/search、/feedback、/analytics 三端点，启动时内存建库；生产化=索引持久化+ingestion 走 job，"其余不变" (p.434-436)。demo 语料四篇（休假政策/VPN 排障/口令标准/oncall runbook）恰好演示了词法查询与语义查询各得其所 (p.434-436)。

**批判性评估**：这是对 Ch14 RAG 章的企业侧收束，主张（双检索投票+重排+反馈闭环）与业界共识一致且克制。局限：min-max 融合对空侧与单文档侧的退化情形未处理细节；反馈指标只有点击/拇指，无位置偏差（position bias）校正——CTR 作为融合权重调参信号会系统性偏向头部；权限过滤（企业搜索的 ACL 硬需求）只在 Ch31 讲过、本章 demo 未体现；满意度=up/(up+down) 的口径粗糙。作为骨架教科书章节合格，作为生产清单不够。

**金句**：「引擎保持谦逊——首轮召回要快、重排要细、对用户说有效的要保持诚实。这通常就是把一个索引变成真正助手的东西」(p.436)；「企业搜索不是一个技巧，而是词法匹配与语义匹配之间的一次握手」(p.425)。

---

# 对 Agent 设计的启示

1. **把"聪明"关进纯函数**：`llm_plan(messages, tool_specs) -> Plan` 抽象使 LLM 环节可换成确定性桩做单测——agent 可测试性的第一根支柱 (p.205)。
2. **Controller 五职责**：硬预算（steps/tokens/墙钟/花费）、过程中打分、执行加固、全 span trace、可恢复 checkpoint——"让 run 无法螺旋"且"crash 是中断不是丢失" (p.211)。
3. **信任杀手优先于 bug**：把内心独白泄漏给用户与循环失控毁信任最快；多轴限额加"无进展检测器"（连续数次相同状态即停）应为标配 (p.214)。
4. **记忆必压缩**："Compress or Die"——旧窗口摘要成 semantic memory 但保留最近 K 轮原文，细节与 token 预算兼得 (p.218)。
5. **记忆要卫生**：TTL 分层、近重复（>0.95）合并、权重每周 ×0.95 软衰减、换 tokenizer/embedder 后全量重嵌入——记忆系统不做卫生会慢性中毒 (p.220-221)。
6. **工具目录声明化**：YAML action catalog 是描述、加载、校验、执行的单一事实源；默认拒绝一切网络/文件/shell，显式策略才放行 (p.224)。
7. **危险操作人批**：policy_guard 插在 auth 后 handler 前；os_run 类动作构造不含 content 的摘要走 `ctx.confirm()` 人工审批 (p.232-233)。
8. **多 agent 看团队指标**：分角色胜率、贡献度、提案多样性、拍卖校准四件套；晋级条件=分片胜率升且不破预算，而非总体平均分 (p.244)。
9. **幂等键+约束解码双保险**：凡改外部状态的工具必收 idempotency_key（缺省从 user_id/task_id/params_hash 生成）；结构化输出按 Tier A/B/C 分级，纪律是"No schema → no call"、永不静默 coerce (p.248-252)。
10. **跨服务副作用用 Saga+Outbox**：每步带补偿函数、意图先落库再投递；上线前必测"同键双跑只生效一次"与"百次生成全部可解析" (p.252-256)。
11. **agent 评测按自主度分层**：AL0-AL3 任务套件，晋升门禁=目标 slice 上 AL2+ 成功率；决策时同时公布 (success, latency, cost) Pareto 前沿与 score_with_budget——工程选、产品选各有依据；宣称胜利前过五查（slice 达标、AL2+ 不降、p95 在 SLO、护栏不降、方差小）(p.262-267)。
12. **生产线钉版本**：推理服务永远钉 (registry_name, version)——never "latest"；lineage 五元组（data fingerprint/git SHA/环境/config/eval）让任何决策可重放；Production 上一版永远待命、一个 flag 回滚 (p.271-276)。
13. **别自研生成服务器**：vLLM 的 continuous batching + OpenAI 兼容 API 是默认答案；边缘用 SSE 流式小块即 flush（p.283），前面挂一层 FastAPI 边缘转发 token（p.285），感知速度优先 (p.283-285)。
14. **漂移监控五类全上**：数据（PSI 0.1-0.2 watch/>0.25 investigate/>0.5 action）、embedding、prompt（未授权 prompt-hash 哨兵）、safety、outcome；反馈回路（硬案路由/Thompson Sampling）让系统自己变好 (p.297-298)。
15. **成本是可路由的**：small-first 混合路由按 slice 记小大胜率，小模型胜 ≥80% 且不伤安全就收缩大模型份额；晋升门槛=success@budget 而非裸成功率 (p.307-315；success@budget 一词见 p.313、p.315)。
16. **合规=可导出的证据**：Evidence Pack 一个 zip 装下 trace 全链（p.320）；红队测试当数据记录、像单测一样跑（p.322；写进 CI 的提法见 p.192、p.277）；model card 双轨（YAML 机读+Markdown 人读）带分 slice 指标 (p.325-326)。
17. **安全让攻击变贵**：边缘 token-bucket 限流、权重加载前 Ed25519 验签、key 不进 prompt 与 trace——目标是 make theft noisy, attacks brittle, decisions traceable（这句在 p.353 章首；三个机制在 p.359-360）。
18. **行业形态一（对话与代码）**：helpdesk 的铁律是 check → redact → route、升级开 ticket 回 ticket 号（尊重用户而不是把人困在循环里）(p.374)；代码助手的三禁是用 diff 表达变更、永不跳过测试、永不写 main (p.387)。
19. **行业形态二（数据与运维）**：分析 copilot 让模型只在声明式 metrics/dimensions 清单里选择、SQL 由自有代码编译——结构不可幻觉 (p.399)；电商是"推荐器给集合、LLM 给 why 与语言" (p.412)；autonomous ops=runbook 状态机+内置刹车，LLM 只挂计划合成与叙述两处、拿不到钥匙 (p.424)；企业搜索=词法与语义握手投票+重排+反馈闭环 (p.436)。
20. **评测纪律贯穿全程**：golden set（p.54）、OEC 与 SRM 检查（p.60-61，Ch3）、judge 仿射校准与盲评（Ch16）(p.183)、span-tree trace 与 OTEL 对齐 (p.185-186)、护栏当 CI 测试跑 (p.186-187)——agent 的每一层（记忆、工具、路由、serving）都该有对应的评测资产，这是全书真正的主线。


---

## 验收记录（主会话 glm-5.4，2026-11-27）

- **结论：验收通过**（就地更正后）。38 章全覆盖、启示 20 条。
- **篇幅口径**：去锚正文 63,076 字符（不计空格、去围栏代码块与页码锚）；Ch5–Ch10 超出单章窗口（长代码章的概念条目多），Ch7/Ch8/Ch13/Ch14 略低；按现状收，不删减不补写。
- **核验范围**：机械扫描页码锚 177 个全部落在各章页码区间内；逐条回原文抽验约 110 个页码锚（`<!-- p.N -->` 页锚定位），重点核对带引号的原文、代码签名与数字：`score_with_budget(...)` 的默认权重、§23.10 五查、`psi_warn=0.2/psi_crit=0.5`、"small wins ≥80%"、`random.uniform(base, sleep * 3)`、`TOOLS`/`SCHEMAS` 注册表、Model Cards 的 YAML/Markdown 与 slices、Ed25519 验签、"check → redact → route"、"never write to main"、"Recommenders give you the set" 等。
- **纪律扫描**（子代理 transcript）：工具调用 Bash 24 / Read 19 / Write 1；零网络调用；写入目标只有本文件；未派子代理。
- **就地更正 16 处**：
  1. Ch18：删去"覆盖 80% 场景的默认选项"——原书只说 ReAct "simple and extremely useful for tool-using tasks"（p.205），该数字是详解添加的；`@tool(schema)` 注册表写明 `TOOLS`/`SCHEMAS` 双表定义（p.204）。
  2. 代码转述 3 处：`llm_cost` 的形参名是 `tokens_in/tokens_out`（p.263）；退避公式补 `random.` 前缀（p.250）；safe apply 的分支是 `branch_prefix="assistant/"` 而非 `<timestamp>`（p.383）。
  3. 批判句 2 处：helpdesk 的 policy guard 是两条正则（PII、不安全词，p.368）而非三条；删去无出处的"`hash()` 无关"。
  4. 页码 10 处：QLoRA → p.145-146；路径逃逸测试 → 补 p.234；400 错误 → p.276-277；小模型胜率 → p.307-309；success@budget → p.307-315；SSE/FastAPI 边缘 → p.283、285；Evidence Pack/红队日志/Model Cards → p.320/322/325-326（"进 CI 门禁"的说法出自 p.192 与 p.277，已分开写）；安全口号在 p.353 章首；golden set p.54、OEC/SRM p.60-61；OTEL 映射在 p.186。
- **原书自身的缺陷**（详解已标，验收时复核属实）：Ch25 标题带 "(Rewrite with Code)" 字样（p.279）、Ch32 正文残留改写口吻 "In this rewrite, we'll keep the story flowing"（p.353）、Ch6 出现 "the error the reviewer reported" 的审稿痕迹（p.96）、Ch1 §1.7 同一句连写两遍（p.37）——Early Release 稿的痕迹，引用时注意。
