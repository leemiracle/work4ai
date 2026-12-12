# 03 · 理解与评测：归因 / 机械可解释 / 可视化 / 调试 / 评测（深研卡）

> 核实日期 2026-11-28 · 素材：catalog.tsv（299 行，A2 在产版 04:54）/ 本地仓 45 个（clone 32 + symlink 13）/ DeepWiki·repo-docs 单元 43（TRUE_100 13 / EXISTS 17 + EXISTS_OLD 1 / REPO_DOCS 12）/ 图谱 2（TransformerLens、pytorch）· 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断
> 视图 `_views/03.tsv` 49 行 = 全景表行数；attrib 10 / mech 12 / vis 7 / debug 3 / eval 17。

> **审收记录（主会话 glm-5.4，2026-11-28 06:2x）**：通过。全景表 49 行 = 视图 49 行（45 slug 行逐格一致，4 无 slug 行与视图一致）；头部计数复核（clone 32 / symlink 13 / none 4；TRUE_100 13 / EXISTS 19 / EXISTS_OLD 1 / REPO_DOCS 12；图谱 2）全对。25 条引用逐条对 `_raw/c/03/` 原始响应（标题+首作者姓氏全中），另现场重抓 10 个 abs 页 + Anthropic methods 页落 `_raw/review/03/`。审收更正：①**2511.14465（nnterp）首作者实为单作者 Clément Dumas**，工人原写 Fiotto-Kaufman/Loftus/Todd，状态由 ⚠️ 升 ✅（官方仓 `ndif-team/nnterp` 本线未克隆）；②**Grad-CAM 1610.02391 年份 2017→2016**（arXiv v1 2016-10-07，ICCV 2017 早期版/IJCV 2019 定稿；引用表与 §2.1 两处）；③Gemma Scope 2408.05147 首版 2024/07→2024/08；④Anthropic attribution-graphs 的 methods 页审收抓取成功（工人抓的 index 页是 190B 跳转壳），§8-2 由 ⚠️ 改 ✅，待核实①②办结；⑤行号锚 9 处（7 个锚）更正：eli5 Travis 徽章 README.rst:8→:9-11（两处）、dictionary_learning 的 SAEBench/Neuronpedia 链接第 6 行→第 5 行、alpaca_eval 0.98 自述第 8 行→第 9 行、FacTool 4 类任务 README:17-23→:15-19、MMBench "Official repository" README:7→:5、TDB 自述 README:1-5→:3-10（两处）、Giskard 标语 README:6→:5；⑥记法更正 3 处：OpenCompass"100+ datasets"、VLMEvalKit"220+ LMM/80+ 基准"是 GitHub 仓描述不是 README 行。抽验锚 70 余处，其余读到含关键词行全中（shap/captum/TL/SAELens/ACDC/EAP/nnsight/pyvene 依赖锚；负结论 grep 四项复跑为零；HF 与 REST 301 JSON 字段逐项对上；TDB 2024-03 发布日经检索旁证）。本地仓 45 个 `git status --porcelain`：42 净，3 个脏项均为别的轮次遗留（TransformerLens/pytorch 的 `.understand-anything/` 09-03/09-06、lighteval 的 `deepwiki/` 11-17），早于工人窗口。

## 0. 结论速览

1. **归因类型学定型**：加性特征归因（SHAP 公理化统一）/梯度（IG·LRP·Grad-CAM）/代理（LIME）/glassbox（EBM）/反事实五类各安其位；但 1810.03292（随机网络也出热图）+2104.07143（top 样本单义幻觉）钉死"**相关性≠因果**"边界——归因只能给相关性线索，因果主张必须走 §3 的干预栈。
2. **mech 工具链是双中心而非星形**：TransformerLens 中心（SAELens/ACDC/EAP/CircuitsVis 四下游，pyproject/requirements 锚实证）+ nnsight 中心（dictionary_learning）；pyvene 与 OpenAI TDB 均零依赖 TL（repo-wide grep 空的负结论）——换底座=换整套下游，选型先定底座。
3. **SAE 唯一性叙事已破**：2502.04878 证明字典切分随种子/超参漂移，特征命名是 plausibility 不是 faithfulness；2501.18823 押注 transcoder 接棒——特征库工程（Neuronpedia/Gemma Scope）仍可用，引用需带"非 canonical"口径。
4. **评测按对象六层归位**（基础/指令对话/RAG 应用/事实性/多模态/统一平台，17 仓全落位）；LLM-as-judge 四偏差（位置 2305.17926/冗长 2404.04475/自我偏好 2404.13076/漂移）已成产品级去偏议题。**BetterBench"阿里等"归属错误**：实为个人作者的推理服务性能基准（README:3），"阿里"的一站式评测是 EvalScope。
5. **四无 slug 行判定**：LRP=泛称（captum 内实现）；Gemma Scope=HF 官方 SAE 集合（GitHub 查无仓，论文 2408.05147）；Transcoder=泛称+新论文 2501.18823；遗忘检测探针=泛称（归 01a/04 卡）。另 wandb 应归 05 卡实验跟踪（README:15 证据，未改视图）。

## 1. 问题地图

B 族"理解"要回答两个互补问题：**"模型为什么给出这个输出"**（attrib / mech / vis / debug 四个子族构成解释工具链）与**"模型到底有多好"**（eval 度量能力）。两者的共同敌人是黑箱：前者做信用分配与机制解剖，后者做能力测量，评测反过来依赖解释工具来诊断失败样本。

- **attrib（归因）**：输入→输出的局部信用分配。回答"这个预测该归功/归罪于哪些特征"。方法学根基是合作博弈（Shapley 值）与梯度传播。
- **mech（机械可解释）**：不问输入问内部——把 Transformer 拆成钩子、激活、稀疏字典（SAE/transcoder）、电路，做因果干预而非相关性打分。
- **vis（可视化）**：解释的呈现层。按对象分：模型结构、训练标量、注意力/激活、嵌入、数据集与预测、LLM 自动生成图表。
- **debug（调试）**：通用底座（PyTorch hooks / torch.fx）与神经元行为查看（Neuroscope）。不是 XAI 专属库，但 mech 栈全部建在它上面。
- **eval（评测）**：按评测对象分层的能力测量（基础基准 / 指令对话 / RAG 应用 / 事实性 / 多模态 / 统一平台），LLM-as-judge 是其方法学核心与主要风险源。

```mermaid
graph TD
    subgraph 底座
        PY[pytorch hooks / torch.fx]
    end
    subgraph 解释工具链
        ATT[attrib 归因<br/>SHAP/LIME/Captum/Grad-CAM]
        MECH[mech 机械可解释<br/>TransformerLens/nnsight/pyvene]
        VIS[vis 可视化<br/>BertViz/CircuitsVis/Netron/…]
    end
    subgraph 度量
        EVAL[eval 评测<br/>lm-eval-harness/OpenCompass/RAGAS/…]
    end
    PY -->|钩子/符号追踪| MECH
    MECH -->|激活/电路| VIS
    ATT -->|局部解释| VIS
    MECH -->|机制发现| A1[A 族 edit/unlearn 定位]
    ATT -->|解释需求| C[C 族 公平/隐私]
    EVAL -->|指标/结果| D[D 族 track/mon 实验管理]
    EVAL -->|能力证据| E[E 族 部署选型]
```

与别的族的接口：mech 的因果干预直接服务 A 族的模型编辑/遗忘（定位要改的权重）；attrib 是 C 族公平性/隐私审计的解释底座；eval 产出的指标进 D 族的实验跟踪系统（wandb 归类观察见 §4/§7）；eval 结论最终喂给 E 族的部署决策（06 卡）。本卡四条主线（归因类型学、mech 工具链分层与依赖图、可视化对象分类、评测分层）分别在 §2–§6 展开。

### 全景表（49 行 = 视图行数）

| # | 名称 | slug | ★ | 许可 | 最近推送 | 本地 | 知识源 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | SHAP | shap/shap | 25900 | MIT | 2026-11-24 | clone | EXISTS | 加性特征归因事实标准 |
| 2 | Shapash | MAIF/shapash | 3302 | Apache-2.0 | 2026-11-27 | clone | REPO_DOCS | SHAP 归因的可视化/报告层 |
| 3 | LIME | marcotcr/lime | 12179 | BSD-2-Clause | 2024-07-25 | clone | EXISTS | 局部代理归因（低维护） |
| 4 | Captum | meta-pytorch/captum | 5727 | BSD-3-Clause | 2026-11-25 | symlink | EXISTS_OLD | 改名自 pytorch/captum（REST 301 核实 ✅） |
| 5 | InterpretML | interpretml/interpret | 6990 | MIT | 2026-11-23 | clone | TRUE_100 | glassbox（EBM）+ blackbox 解释 |
| 6 | ELI5 | TeamHG-Memex/eli5 | 2861 | MIT | 2026-04-08 | clone | REPO_DOCS | 归因调试库（非同名数据集）；实际停更见 §7 |
| 7 | Alibi | SeldonIO/alibi | 2647 | 无 SPDX | 2025-10-17 | clone | REPO_DOCS | anchors/反事实；source-available |
| 8 | Grad-CAM | jacobgil/pytorch-grad-cam | 13021 | MIT | 2026-11-01 | clone | EXISTS | CV 归因（CAM 系集大成） |
| 9 | LRP | （无 slug） | — | — | — | none | NONE | 泛称=方法名，判定见 §7-1 |
| 10 | Deepchecks | deepchecks/deepchecks | 4067 | 无 SPDX | 2025-12-28 | clone | TRUE_100 | 数据/模型持续验证（跨界观察见 §2.2） |
| 11 | TransformerLens | TransformerLensOrg/TransformerLens | 4108 | MIT | 2026-11-25 | symlink | EXISTS+图谱 | 改名自 neelnanda-io（REST 301 核实 ✅） |
| 12 | SAELens | decoderesearch/SAELens | 1592 | MIT | 2026-11-26 | clone | TRUE_100 | 改名自 jbloomAus；依赖 transformer-lens |
| 13 | dictionary_learning | saprmarks/dictionary_learning | 436 | MIT | 2026-11-21 | clone | TRUE_100 | SAE 字典学习；依赖 nnsight 非 TL |
| 14 | nnsight | ndif-team/nnsight | 1163 | MIT | 2026-11-23 | clone | TRUE_100 | NDIF 官方远程干预栈 |
| 15 | pyvene | stanfordnlp/pyvene | 921 | Apache-2.0 | 2026-03-06 | clone | TRUE_100 | 干预库（因果抽象谱系） |
| 16 | Transformer Debugger | openai/transformer-debugger | 4122 | MIT | 2026-04-15 | symlink | EXISTS | 2024-03 发布后基本冻结 |
| 17 | Neuronpedia | hijohnnylin/neuronpedia | 1236 | Apache-2.0 | 2026-11-26 | clone | TRUE_100 | 开源解释平台（SAE 浏览/转向） |
| 18 | CircuitsVis | TransformerLensOrg/CircuitsVis | 377 | MIT | 2026-04-30 | clone | REPO_DOCS | 改名自 alan-cooney；TL 的下游 |
| 19 | ACDC | ArthurConmy/Automatic-Circuit-Discovery | 302 | MIT | 2024-10-01 | clone | REPO_DOCS | 自动电路发现（论文 2304.14997 ✅） |
| 20 | EAP | Aaquib111/edge-attribution-patching | 52 | 无 SPDX | 2024-05-31 | clone | REPO_DOCS | NeurIPS ATTRIB 2024 论文官方仓 |
| 21 | Gemma Scope | （无 slug，kind=hf） | 19（HF likes） | cc-by-4.0 | 2025-01-19 | none | NONE | HF 官方 SAE 集合，判定见 §7-2 |
| 22 | Transcoder | （无 slug） | — | — | — | none | NONE | 泛称=方法概念，判定见 §7-3 |
| 23 | Netron | lutzroeder/netron | 33731 | MIT | 2026-11-27 | clone | EXISTS | 模型结构可视化（多格式） |
| 24 | TensorBoard | tensorflow/tensorboard | 7249 | Apache-2.0 | 2026-11-25 | clone | TRUE_100 | 训练可视化；Embedding Projector 为内置插件 |
| 25 | BertViz | jessevig/bertviz | 8224 | Apache-2.0 | 2026-01-08 | clone | TRUE_100 | 注意力可视化（head/model view） |
| 26 | LIDA | microsoft/lida | 3299 | MIT | 2024-08-08 | symlink | EXISTS | LLM 自动生成图表（非解释本体） |
| 27 | Embedding Atlas | apple/embedding-atlas | 5049 | MIT | 2026-11-21 | clone | TRUE_100 | 大嵌入交互探索（Apple 官方） |
| 28 | W&B | wandb/wandb | 11335 | MIT | 2026-11-26 | clone | EXISTS | 分类观察：实验跟踪→05 卡（§7-5） |
| 29 | FiftyOne | voxel51/fiftyone | 11341 | Apache-2.0 | 2026-11-26 | symlink | EXISTS | 数据集整理+预测可视化（跨界 05-data） |
| 30 | Neuroscope | neelnanda-io/Neuroscope | 15 | MIT | 2023-02-13 | clone | REPO_DOCS | max-activating 展示；被 Neuronpedia 实质取代 |
| 31 | PyTorch hooks / torch.fx | pytorch/pytorch | 105819 | 无 SPDX | 2026-11-27 | symlink | EXISTS+图谱 | 通用底座非 XAI 仓（§5） |
| 32 | 遗忘检测探针 | （无 slug） | — | — | — | none | NONE | 泛称→01a unlearn 评测 / 04 隐私线（§7-4） |
| 33 | lm-evaluation-harness | EleutherAI/lm-evaluation-harness | 14547 | MIT | 2026-11-04 | symlink | EXISTS | 基础能力基准框架（少数 shot 评测） |
| 34 | OpenCompass | open-compass/opencompass | 7650 | Apache-2.0 | 2026-11-24 | symlink | EXISTS | 统一评测平台（论文 2605.19276 ✅） |
| 35 | LightEval | huggingface/lighteval | 2594 | MIT | 2026-11-18 | symlink | EXISTS | HF 系多后端评测 |
| 36 | HELM | stanford-crfm/helm | 2979 | Apache-2.0 | 2026-09-01 | symlink | EXISTS | Stanford 全息评测（2211.09110 ✅） |
| 37 | AlpacaEval | tatsu-lab/alpaca_eval | 2027 | Apache-2.0 | 2025-08-09 | clone | TRUE_100 | 指令遵循 LC win-rate（2404.04475 ✅） |
| 38 | MT-Bench | lm-sys/FastChat | 39555 | Apache-2.0 | 2026-05-01 | clone | EXISTS | 基准内嵌于 FastChat 仓（README:22） |
| 39 | RAGAS | vibrantlabsai/ragas | 16443 | Apache-2.0 | 2026-11-14 | symlink | EXISTS | RAG 评测；改名自 explodinggradients |
| 40 | DeepEval | confident-ai/deepeval | 19705 | Apache-2.0 | 2026-11-27 | symlink | EXISTS | LLM 应用评测框架（pytest 风格） |
| 41 | TruLens | truera/trulens | 3701 | MIT | 2026-11-25 | clone | TRUE_100 | LLM 追踪+反馈评测 |
| 42 | promptfoo | promptfoo/promptfoo | 27740 | MIT | 2026-11-27 | clone | EXISTS | evals+红队测试平台（README:1） |
| 43 | Giskard | Giskard-AI/giskard-oss | 5974 | Apache-2.0 | 2026-11-26 | clone | REPO_DOCS | 改名自 giskard；agentic 系统测试（README:5） |
| 44 | LLM-eval | openai/simple-evals | 4715 | MIT | 2026-04-22 | symlink | EXISTS | 2025-07 官方停更公告（README:3） |
| 45 | Factool | GAIR-NLP/factool | 938 | Apache-2.0 | 2024-08-19 | clone | REPO_DOCS | 事实性检测（2307.13528 ✅） |
| 46 | VLMEvalKit | open-compass/VLMEvalKit | 4509 | Apache-2.0 | 2026-11-27 | clone | REPO_DOCS | 多模态 220+ LMM（2407.11691 ✅） |
| 47 | MMBench | open-compass/MMBench | 312 | Apache-2.0 | 2025-05-22 | clone | REPO_DOCS | 多模态基准数据集（2307.06281 ✅） |
| 48 | EvalScope | modelscope/evalscope | 3743 | Apache-2.0 | 2026-11-27 | clone | TRUE_100 | 阿里 modelscope 系评测+性能基准 |
| 49 | BetterBench | GGZ14/BetterBench | 93 | NOASSERTION | 2026-10-09 | clone | REPO_DOCS | 推理服务性能基准；"阿里等"归属勘误 §7-6 |

## 2. 归因（attrib · 10 行）

### 2.1 方法谱系

谱系主干四步：①**LIME**（Ribeiro et al., 1602.04938 ✅ 2016）用局部可解释代理模型（线性近似）逼近黑箱边界，开创"任意分类器可解释"；②**SHAP**（Lundberg & Lee, 1705.07874 ✅ 2017）把 LIME/DeepLIFT/LIME 变体统一进合作博弈框架——加性特征归因是唯一满足局部精度/缺失性/一致性公理的形态，Shapley 值给出唯一解，KernelExplainer（`shap/explainers/_kernel.py:41` `class KernelExplainer(Explainer)`）是模型无关实现、TreeExplainer（`shap/explainers/_tree.py:141`）是树模型多项式时间精确实现（README:18 自述 "game theoretic approach…using the classic Shapley values"）；③**Integrated Gradients**（Sundararajan et al., 1703.01365 ✅ 2017）补上梯度路线：沿基线到输入的路径积分梯度，满足公理化（实现性/敏感性），不需要扰动采样；④**LRP**（Bach et al. 2015, PLoS ONE, doi:10.1371/journal.pone.0130140——**非 arXiv 论文**，本机锚 `captum/attr/_core/lrp.py:45` Captum 官方 docstring 自引该 doi）按层间守恒规则反向传播相关性。视觉侧 **Grad-CAM**（Selvaraju et al., 1610.02391 ✅ 2016；arXiv v1 2016-10-07，早期版 ICCV 2017、IJCV 2019 定稿——审收更正：原写 2017）用梯度×最后卷积特征图得到粗粒度热图，与 LRP/IG 构成像素级—区域级互补。glassbox 路线独立成支：InterpretML 的 **EBM**（GA2M 谱系，README:39 "uses…gradient boosting, and automatic interaction detection to breathe new life into traditional GAMs"）不解释黑箱而是训练本身可解释的模型。类型学总结（必答①）：**加性特征归因**（SHAP/LIME——输出=基线+各特征贡献和）、**梯度**（IG/Grad-CAM/LRP 的守恒变体）、**代理模型**（LIME 的线性代理、anchors 的规则代理）、**glassbox**（EBM）、**示例法**（反事实/最相似样本，Alibi 的 counterfactual 线）。

### 2.2 工具横评

| 仓 | 机制 | 覆盖模型 | 许可 | 维护（pushed_at） | 本地 |
|---|---|---|---|---|---|
| shap | Shapley：Kernel（任意）/ Tree（精确）/ Deep（NN） | 全域 | MIT | 活跃 2026-11 | clone |
| lime | 局部线性代理+扰动 | sklearn 系为主 | BSD-2 | 停滞 2024-07 | clone |
| captum | IG/LRP/GradCAM/NoiseTunnel 等 30+ 算法聚合 | PyTorch | BSD-3 | 活跃 2026-11 | symlink |
| interpret | glassbox EBM + blackbox(SHAP/LIME) 双轨 | 自训+黑箱 | MIT | 活跃 2026-11 | clone |
| eli5 | TextExplainer/权重检查 | sklearn/xgboost/lightning | MIT | 名义 2026-04 | clone |
| alibi | anchors/反事实/CF proto | sklearn/TF/PyTorch | source-available | 2025-10 | clone |
| pytorch-grad-cam | 20+ CAM 变体（`pytorch_grad_cam/base_cam.py:13` `class BaseCAM`） | CNN/ViT/检测/分割 | MIT | 活跃 2026-11 | clone |
| shapash | SHAP 结果的 Webapp/报告层（README:38） | 包装 shap | Apache-2.0 | 活跃 2026-11 | clone |
| deepchecks | 数据/模型**持续验证**测试套件（README:31/35） | 表格为主 | 无 SPDX | 2025-12 | clone |

技术对比三点：**运行时成本**——KernelExplainer 需 2^M 级扰动采样（特征多时用背景聚类近似），Tree/IG/CAM 均接近一次前向+反向量级；**栈耦合**——captum 是 PyTorch 一等公民（LRP/GradCAM 全集成），eli5 停留在 sklearn/xgboost 时代（README.rst:22-23 自述 "helps to debug machine learning classifiers"，Travis-CI 徽章仍在挂 README.rst:9-11，最后一条 commit 2026-04-08 仅是删 workflow 模板的家务改动，本地 git log 实证）；**deepchecks 是归类边界案例**——它做的是"数据漂移/模型回归的持续测试"，机制上不产生归因，更像 05 卡 mon（监控）与测试工程的对象，原清单放入归因族只能算"解释性验证"泛化口径。

再补两条定位差异：**Shapash 与 SHAP 是上下游而非竞品**——Shapash 不实现任何归因算法，消费 SHAP 值做"业务可读标签+Webapp+审计报告"（README:38-42 三段自述），选它意味着同时引入 shap；同理 Captum 与 pytorch-grad-cam 在 CV 上功能重叠，但前者走统一归因 API、后者专精 CAM 系变体（AblationCAM/EigenCAM 等 20+），热图细节控选后者、多算法横评选前者。**InterpretML 的独特性在"训练即解释"**：EBM 是 GA2M 的工业级强化（bagging+boosting+自动交互检测），训练完直接给出每特征/交互的精确形状函数，不经过"黑箱+事后解释"的失真链路——这也是它在金融风控等强监管场景的卖点。

### 2.3 批判：相关性≠因果与归因失效模式

归因方法的第一性批判来自 **Sanity Checks for Saliency Maps**（Adebayo et al., 1810.03292 ✅ 2018）：梯度类热图对随机初始化/随机标签的模型照样产出漂亮图——解释方法若对"未学习的模型"与"学到的模型"输出无差别，它可视化的是网络结构先验而非学到的知识。第二击是**解释幻觉**：**An Interpretability Illusion for BERT**（Bolukbasi et al., 2104.07143 ✅ 2021）证明单个神经元 top 激活样本看似单语义，实际是分布的多语义混合——"挑最像的例子"这一呈现手法本身制造了单义性假象（该结论同时打中 §5 的 Neuroscope 式 max-activating 展示）。第三，**Attention is not Explanation**（Jain & Wallace, 1902.10186 ✅ 2019）表明注意力权重与梯度归因弱相关、可对抗重排而不变预测——把注意力当解释是 vis 与 attrib 共同的陷阱。落实到具体工具：SHAP 的 Kernel 路线结果依赖背景分布选择（不同 baseline 得到不同归因，公理一致性只保证在给定联盟函数下）；LIME 对扰动采样方差敏感、不稳定；Grad-CAM 只有粗粒度空间定位且对饱和区域失效；eli5/alibi 的模型适配面停留在 2022 年代际。**边界结论**：归因=相关性度量，因果性主张必须来自干预实验（§3 的 mech 栈），这是 attrib 与 mech 两子族的方法学分界线。

### 2.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 表格模型生产解释/审计 | shap(+shapash 呈现) | Tree 精确解+Webapp 给非技术方 |
| PyTorch 研究、需要多种算法对照 | captum | 30+ 算法统一 API、Meta 维护 |
| 计算机视觉热图 | pytorch-grad-cam | CAM 系全家桶、检测/分割支持 |
| 高风险决策要求模型本身可解释 | interpret(EBM) | glassbox 免解释失真 |
| 快速 sanity/教学 | lime | 最小心智负担 |
| 上线后数据/模型回归监控 | deepchecks（并提示 05-mon 职责） | 持续验证套件 |

判定树：先问"要解释黑箱还是换可解释模型"——后者直接 EBM；前者再问模态（CV→CAM 系；NLP/表格→Shapley 系）；再问预算（Kernel SHAP 采样成本 vs Tree 精确解）；最后问受众（内部调试无妨 eli5 式文本呈现，对外报告上 shapash）。

## 3. 机械可解释（mech · 12 行）

### 3.1 方法谱系

谱系三线合流。**钩子线**：TransformerLens（Neel Nanda，2022 起）把 GPT 系模型重封装为可 hook 的 HookedTransformer——核心抽象 `transformer_lens/hook_points.py:142` `class HookPoint(nn.Module)` 与 `transformer_lens/HookedTransformer.py:714` `def run_with_cache`，让"取激活/打干预"变成一行调用；论文级成果是 induction heads 线（Transformer Circuits Thread 2022，博客体、无 arXiv）。**自动化电路发现线**：**ACDC**（Conmy et al., 2304.14997 ✅ 2023《Towards Automated Circuit Discovery for Mechanistic Interpretability》）用 edge-level 替换检验自动搜子网络；**Attribution Patching**（Nanda & Zhang 2022 博客体）把电路发现降到一次前向反传近似，EAP 变体（Aaquib Syed，NeurIPS ATTRIB 2024 论文官方仓，README 自述标题 "Attribution Patching Outperforms Automated Circuit Discovery"）实测声称超越 ACDC。**稀疏字典线**：SAE（Towards Monosemanticity，Transformer Circuits 2023，无 arXiv）把叠加(superposition)激活分解为稀疏特征；**Gemma Scope**（Lieberum et al., 2408.05147 ✅ 2024，准确标题《Gemma Scope: Open Sparse Autoencoders Everywhere All At Once on Gemma 2》）开源了 Gemma 2 全层 SAE 权重；**Transcoders Beat Sparse Autoencoders for Interpretability**（Paulo et al., 2501.18823 ✅ 2025/01）主张跨层 transcoder 在电路可解释上优于 SAE——方法重心开始迁移。**干预线**：**pyvene**（Wu et al., 2403.07809 ✅ 2024）把因果干预做成可配置库，前作 **Interpretability at Scale**（Wu et al., 2305.08809 ✅ 2023）在 Alpaca-7B 上做分布式因果搜索；**NNsight and NDIF**（Fiotto-Kaufman et al., 2407.14561 ✅ 2024）解决"大模型在别人 GPU 上做干预"的远程执行问题。平台层：OpenAI Transformer Debugger（2024-03 官方博客，无论文；README:3-10 自述 Superalignment 团队+SAE+前向干预）与 Neuronpedia（README:9 "Open source interpretability platform"）。

### 3.2 工具横评（含 TransformerLens 生态依赖图——必答②）

工具链分层（激活存取/干预底座 → SAE 训练与加载 → 电路发现 → 可视化 → 平台）与依赖证据逐条如下（全部一手核实，锚=仓根相对路径:行号）：

| 层 | 仓 | 层内定位 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| 激活/干预底座 | TransformerLens | GPT 系本地 hook 重实现 | MIT | 活跃 | symlink+图谱 |
| 激活/干预底座 | nnsight(+NDIF) | 任意 PyTorch 模型+远程执行 | MIT | 活跃 | clone |
| 激活/干预底座 | pyvene | 干预为基本原语（README:12） | Apache-2.0 | 2026-03 | clone |
| SAE 训练/加载 | SAELens | 预训练 SAE 加载+训练 | MIT | 活跃 | clone |
| SAE 训练/加载 | dictionary_learning | 学术参考实现 | MIT | 活跃 | clone |
| 电路发现 | ACDC | 自动子网络搜索 | MIT | 2024-10 后停 | clone |
| 电路发现 | EAP | 快速近似替代 ACDC | 无 SPDX | 2024-05 后停 | clone |
| 可视化 | CircuitsVis | React 注意力/激活组件 | MIT | 2026-04 | clone |
| 平台 | Neuronpedia | SAE 浏览/转向/评测 | Apache-2.0 | 活跃 | clone |
| 平台 | Transformer Debugger | 自动解释+干预 GUI | MIT | 冻结 | symlink |

维护状态分层值得单独点名：活跃维护的是两个底座（TL 2026-11、nnsight 2026-11）、SAE 线（SAELens/dictionary_learning 2026-11）与 Neuronpedia（2026-11）；**电路发现两个仓均已停更**（ACDC 2024-10、EAP 2024-05），TDB 冻结在 2026-04（README 仍是 2024-03 博客口径）；pyvene 2026-03 后放缓。这个分布说明：mech 的工程热情集中在"特征字典"层，"电路发现"层更接近一次性研究代码——复现论文可用，作为长期基础设施选型要慎重。

**依赖图（源码级实证）**：

- SAELens → TransformerLens：`pyproject.toml:26` `"transformer-lens>=3.0.0,<5.0.0"`；README:17 进一步说明 "SAELens inference works with any PyTorch-based model, not just TransformerLens. While we provide deep integration with TransformerLens via `SAETransformerBridge` and `HookedSAETransformer`"——深度耦合但已开始解耦为桥接模式。
- ACDC → TransformerLens：`pyproject.toml:30` `transformer-lens = "1.6.1"`（poetry 精确锁版）；运行时自检 `acdc/__init__.py:1` `def check_transformer_lens_version()`、`acdc/__init__.py:5` 直接 `from transformer_lens.HookedTransformerConfig import HookedTransformerConfig`。
- EAP → TransformerLens：`requirements.txt:176` `transformer-lens==1.6.0`；实验代码 `ACDCPPExperiment.py:11` `from transformer_lens import HookedTransformer`、`utils/prune_utils.py:13` `from transformer_lens import HookedTransformer, ActivationCache`。注意其仓内 `Automatic-Circuit-Discovery/` 子目录为**空目录**（vendored ACDC 未随 clone 检出）。
- TransformerLens → CircuitsVis：`pyproject.toml:49` `"circuitsvis>=1.38.1"`（CircuitsVis 是 TL 的下游呈现件而非反过来）。
- dictionary_learning → nnsight（**不是** TransformerLens）：README 第 3 行 "For accessing, saving, and intervening on NN activations, we use the `nnsight` package"——形成以 nnsight 为底座的**第二生态中心**；README 还把 SAE 评测交给 SAEBench/Neuronpedia（第 5 行链接）。
- **nnsight 负结论**：`pyproject.toml` 依赖仅 `"transformers"`（HF，第 39 行）等，全仓 grep `transformer_lens` 零命中——nnsight 是自研干预栈（Interpreter/Tracer 抽象），与 TL 并行竞争。
- **pyvene 负结论**：`pyproject.toml:19-30` 依赖为 torch/transformers/datasets 等，全仓 grep `transformer_lens` 零命中——干预原语建在 HF 模型上。
- **Transformer Debugger 负结论**：`setup.py:4` `name="neuron_explainer"` 自包含栈（install_requires 仅 torch/tiktoken/sklearn 等，setup.py:8 起），全仓 grep `transformer_lens` 零命中——OpenAI 栈与 TL 生态无代码依赖。

结论：mech 工具链**不是单中心星形**而是**双中心**——TransformerLens 中心（SAELens/ACDC/EAP/CircuitsVis 四个下游）与 nnsight 中心（dictionary_learning），pyvene/TDB 独立。这直接影响选型时的迁移成本：换底座=换整套下游。

### 3.3 批判：SAE 的泛化与忠实度争议

SAE 路线 2023–2025 经历了"信仰高热→方法学清算"：**Sparse Autoencoders Do Not Find Canonical Units of Analysis**（Leask et al., 2502.04878 ✅ 2025/02）证明换种子/换字典大小/换训练超参会得到**不同的特征切分**——SAE 找到的是"某种可用的分解"而非模型内部唯一的"概念原子"，跨 SAE 的特征不可互译。这直接冲击 Neuronpedia 式"给特征起名"的知识库叙事：命名是 plausibility（人看得顺）而非 faithfulness（机制上真属因果）。Gemma Scope 虽是资产级开放（HF tags 自带 `arxiv:2408.05147`，library_name 标 `saelens` 即与 SAELens 联动），但选哪组 SAE 本身就是研究自由度。电路发现侧同样有翻车记录：ACDC 在 Induction Heads 之外的迁移任务上搜索成本高且对阈值敏感（论文自身 ablation 承认），EAP 官方仓标题即以"Outperforms ACDC"立论——两个仓 2024 年后均停止维护（pushed 2024-10/2024-05），方法竞争以"上新替代旧"而非"迭代修复"收场。TDB 冻结（README 仍挂 2024-03 博客口径，2026-04 后无实质更新）说明大厂短期项目风险。反例视角：即便如此，2.x 的归因批判（1810.03292 随机网络也出热图）在 mech 栈不复现——干预实验天然满足因果检验（改激活→看输出），这是 mech 比 attrib 更硬的根本原因，但代价是**只能逐 case 解剖，无法给出分布级保证**。

### 3.4 选型

| 需求 | 推荐 | 注意 |
|---|---|---|
| 教学/入门 mech interp（≤7B 本地） | TransformerLens | 生态最大、教程最多；本机已有精读单元（§1 表） |
| 大模型/远程 GPU 干预 | nnsight(+NDIF) | 2407.14561 的主场景 |
| 因果干预实验设计/交换实验 | pyvene | 与 HF 模型原生集成 |
| 训练/加载预训练 SAE | SAELens | Gemma Scope 等公开资产首选入口 |
| 复现论文级 SAE 训练 | dictionary_learning | 学术参考实现，依赖 nnsight |
| 找电路 | EAP（快）→ ACDC（基线） | 均停更，新项目看 transcoder 线 |
| 无代码浏览特征 | Neuronpedia / TDB | TDB 冻结仅供考古 |

决策树：先问模型规模/算力位置（本地小模型→TL；远程/百亿级→nnsight）；再问目的（要特征→SAELens；要机制→电路线+干预库）；要平台化浏览→Neuronpedia。跨中心迁移成本高（§3.2 双中心结论），底座选择应最先定。

## 4. 可视化（vis · 7 行）

### 4.1 方法谱系

可视化子族的谱系按"对象"演化：**训练标量**（TensorBoard，2015 起，Google；Embedding Projector 原为独立项目、2019 后并入 TensorBoard 内置 projector 插件——本机仓 `tensorboard/plugins/projector/projector_config.proto` 仍在插件目录下）→ **注意力**（BertViz，Vig 2019，无论文；`README.md:98` `model_view(attention, tokens)`、`README.md:166` `head_view`，mech 侧 CircuitsVis 是其 React 化后继）→ **模型结构**（Netron，多格式权重/图文件离线查看，33.7k★ 是本卡 vis 之最）→ **嵌入空间**（Embedding Atlas，Apple 2025 开源，`README.md:9` "provides interactive visualizations for large embeddings…visualize, cross-filter, and search"）→ **LLM 生成图表**（LIDA，`README.md:1` "Automatic Generation of Visualizations and Infographics using Large Language Models"——SUMMARIZER→GOAL→SIGNIFIER 流水线）→ **实验跟踪面板**（wandb、fiftyone：训练曲线与数据集/预测质量）。

### 4.2 工具横评（按对象分类——必答③）

嵌入投影一支的谱系细节：TensorBoard projector 把"高维词向量→3D 可交互"做成了 2016–2019 年的现象级工具，其降维（PCA/t-SNE）与逐点检索交互至今仍是嵌入调试的基本姿势；Embedding Atlas 是这一线 2025 年的企业级重做——Apple 版本把交叉过滤（cross-filter）与元数据搜索放进主交互，处理的是百万级嵌入（README:9），常用于 RAG 语料库的语义空间审计。结构可视化一支几乎被 Netron 垄断（33.7k★）：它把 ONNX/TF/PyTorch/CoreML 等 30+ 格式解析成统一浏览器视图，是部署转换排障（06 卡 conv 域）的日常工具而非研究工具——这也再次提示 vis 子族一半的实用价值其实在"工程排障"而非"模型理解"。

| 对象 | 仓 | 机制 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| 模型结构（权重/图） | netron | 浏览器端解析 30+ 格式（ONNX/TF/PyTorch/…） | MIT | 极活跃 | clone |
| 训练标量/嵌入投影 | tensorboard | TF 生态标配；projector 插件做嵌入降维 | Apache-2.0 | 活跃 | clone |
| 注意力权重 | bertviz | head/model 两视图（README:98/166） | Apache-2.0 | 2026-01 | clone |
| LLM 自动出图 | lida | 数据摘要→目标→图表语法→infographic | MIT | 2024-08 后缓 | symlink |
| 大嵌入交互探索 | embedding-atlas | UMAP+交叉过滤+元数据搜索 | MIT | 活跃 | clone |
| 实验跟踪/曲线 | wandb | SaaS+OSS SDK（README:15 "Track and visualize all the pieces of your machine learning pipeline"） | MIT | 活跃 | clone |
| 数据集+预测标注 | fiftyone | CV 数据集整理/质量/预测可视化 | Apache-2.0 | 活跃 | symlink |

归类观察两条：**wandb 不是可解释性可视化**——README:15 自我定位是 ML pipeline 的 track & visualize，属实验跟踪（05 卡 track/mon 管辖），原清单放"可视化"族只对了一半（它可视化的是训练过程而非模型理解对象）。**LIDA 与 FiftyOne 也在跨界**：LIDA 的研究对象是"数据→图表"的自动化生成（信息可视化问题），不是解释模型；fiftyone 的核心是数据集质量管理（05 卡 data/mon 的邻域），其预测可视化常被用作 CV 错误分析。真正"理解模型内部"的 vis 只有 bertviz/CircuitsVis（注意力/激活）与 embedding-atlas（表征空间）。逐对象看维护热度：面向工程排障的（netron/tensorboard）与面向数据质量的（fiftyone/atlas）都在活跃迭代，而面向"理解"的注意力可视化（bertviz 2026-01、CircuitsVis 2026-04）明显放缓——子族内部的兴衰与 §3 的方法重心迁移（注意力→特征字典）同步。

### 4.3 批判

可视化是解释的**呈现层**，也是失真的高发层。方法学批判：**Attention is not Explanation**（Jain & Wallace, 1902.10186 ✅ 2019）表明注意力图直观可读不等于忠实（可与 §2.3 互证）；**An Interpretability Illusion for BERT**（2104.07143 ✅）进一步显示挑 top 样本展示会制造单语义幻觉。工程批判：注意力可视化对长上下文基本不可读（矩阵随序列平方增长，80 token 已需 model_view 折叠层级）；嵌入投影（projector/atlas）依赖降维算法，局部邻域在 UMAP/t-SNE 下不保距——"挨得近"是降维产物不是语义相似度证据；LIDA 的 LLM 出图把错误从模型转到图表语法层（生成图表可能统计性错误，其 README:227 自承建立在 Data2Vis 旧线上）。资产批判：TensorBoard 生态绑定 TF（PyTorch 用户实际用 wandb，形成"标量看板被实验跟踪平台收编"的格局）；bertviz 维护强度中等（2026-01 最后推送），注意力解释的学术热度已让位于 SAE/电路，CircuitsVis 停在 2026-04。反例/负结果视角：没有任何论文证明"看注意力图能改进模型"的因果链——可视化工具的引用量大都来自教学与论文插图；真要验证呈现层价值，应做 A/B（有图 vs 无图的调试任务成功率），而这类对照在本子族文献中缺席——呈现层是整个 XAI 链条中实证最薄弱的一环。

### 4.4 选型

| 需求 | 推荐 |
|---|---|
| 看模型文件结构/算子图（部署排障） | netron |
| 训练曲线/实验对比 | tensorboard（TF 系）或 wandb（跨框架/团队）——跟踪管理本体见 05 卡 |
| Transformer 注意力直观教学 | bertviz |
| SAE/激活探索的可视组件（二次开发） | CircuitsVis（配 TransformerLens） |
| 嵌入空间探索（RAG 调优/聚类审计） | embedding-atlas（新）或 tensorboard projector（老） |
| 从原始数据自动出报告图 | lida |
| CV 数据集噪声/预测错误分析 | fiftyone |

判定：先问"看什么"（结构/标量/注意力/嵌入/数据/自动出图），再问"给谁看"（工程师可用 CLI/图表；业务方要 shapash 式 Webapp 或 lida 式 infographic）；跟踪类需求转 05 卡决策树。

## 5. 调试（debug · 3 行）

### 5.1 方法谱系

debug 子族 3 行里只有 1 个真仓 + 1 个巨型底座 + 1 个泛称：**PyTorch hooks/torch.fx** 是整个 mech 栈的机制源头——`torch/nn/modules/module.py:1696` `def register_forward_hook(` 是所有"取激活/改激活"的官方原语，torch.fx 提供符号追踪式图变换（同一仓内两条互补路线：运行时 hook vs 静态图）；TransformerLens 的 HookPoint（§3.1）本质是把这套 hook 系统特化到 52 个命名残差位。**Neuroscope**（Neel Nanda，README:2 自述 "Accompanying codebase for neuroscope.io, a website for displaying max activating dataset examples for language model neurons"）是"神经元行为查看"的早期形态（2023-02 后停更，15★）。第三行"遗忘检测探针"无 slug，判定见 §7-4。谱系走向：hooks（通用 API）→ max-activating 展示（Neuroscope）→ 特征字典浏览（Neuronpedia，活跃）——同一"看神经元"诉求三代工具，重心已迁移。方法学承接上，debug 是 attrib 与 mech 的公共祖先：早期 XAI（2015–2018 的 LIME/SHAP 时代）不碰模型内部，靠输入扰动工作；hooks 普及后"打开模型看激活"才成为可能，mech interp 整个子族（§3）严格说是"hook 能力+Transformer 重构"的组合产物。torch.fx（2020 前后）又补了静态路线：不运行模型而符号追踪出图，服务编译/改写（06 卡 conv 域的图优化正是它的下游），运行时 hook 与静态 fx 构成 debug 的一动一静两面。

### 5.2 工具横评

| 仓 | 机制 | 定位 | 维护 | 本地 |
|---|---|---|---|---|
| pytorch | hooks（module.py:1696）/ torch.fx 符号追踪 | 底座库非 XAI 仓 | 极活跃 | symlink+图谱 |
| Neuroscope | 数据集扫描取每神经元 max-activating 样本上站 | 配套网站代码仓 | 2023-02 停 | clone |

横评要点：debug 是本卡最"薄"的子族，因为现代 mech 工具（TL/nnsight）已把 hook 调试内化——单独的"调试工具"生态位被上游吸收。Neuroscope 的功能已被 Neuronpedia 覆盖（后者支持 SAE 特征而不只是神经元，README:68-137 还提供本地推理/转向），15★ vs 1236★ 的差值就是这次迁移的量化。pytorch 行本身是"把底座当条目"的归类口径问题：hooks/torch.fx 不是为可解释性而生，但 mech 子族 12 行里至少 5 个仓（TL/SAELens/ACDC/EAP/nnsight）的激活存取全部最终落在 `register_forward_hook` 语义上；工程上还有第三条路线——torch profiling（性能侧调试）在 05 卡 mon 域另有专仓，本卡只认"语义调试"。维护维度上 pytorch 是全卡唯一 10 万星级条目，它进入视图的价值是索引底座而非选型对象。

### 5.3 批判

hooks 路线的失效模式：**脆弱性**——hook 时机（forward pre/post、with_kwargs）与模块改动强耦合，模型重构即失效；**性能税**——生产路径挂全量 hook 显著拖慢前向（这也是 NDIF/nnsight 远程干预存在的理由之一：把干预成本与业务推理隔离，见 2407.14561 的动机节）；**状态污染**——TL 的 run_with_cache 靠全局 hook 上下文，并发/嵌套调用需小心。torch.fx 的符号追踪则有自己的盲区：对数据依赖控制流（if x>0 走不同分支）需要 concrete_args 固化，追踪产物是特定输入形态的图而非模型全貌——把 fx 图当"模型真实结构"会引入第二层失真。max-activating 展示的方法学缺陷即 §2.3/§4.3 已引的 2104.07143 幻觉效应：top-1 样本的单语义印象是选择性呈现的产物；Neuroscope 一代工具正是靠这种呈现起家，也正因此被"分布级"工具（SAE 特征浏览器）取代。负结论视角：本子族没有"遗忘检测探针"独立工具仓——遗忘检测（探针/MIA）在 01a 卡 unlearn 子族的评测与 04 卡隐私线里，本卡视图 skip 处理是对的；同样，"通用 LLM 调试器"（打印中间激活的 print/ipython 工作流）也从未形成独立开源项目——调试需求被两个方向吸收：向上进 mech 封装层（TL/nnsight 的 run_with_cache/trace），向下进 notebook 生态（无仓可引），子族的稀薄不是清单遗漏而是生态事实。

### 5.4 选型

| 需求 | 推荐 |
|---|---|
| 快速看某层激活/梯度 | pytorch hooks（module.py:1696 原语，零依赖） |
| 程序化图级改写 | torch.fx |
| 神经元/特征行为浏览 | Neuronpedia（§3）而非 Neuroscope |
| 模型可解释性研究级调试 | 直接上 TL/nnsight（hook 已被封装） |

判定：debug 子族本质是"底座索引"——除非做基础设施级开发（自研 mech 库），不应在此层停留，直接选 §3 的封装层。

## 6. 评测（eval · 17 行）

### 6.1 方法谱系（含分层——必答④）

评测工具的学术谱系从"基础能力基准"起步：**HELM**（Liang et al., 2211.09110 ✅ 2022）确立"全息评测"范式（多场景×多指标透明化），lm-evaluation-harness（EleutherAI，README:3 挂 DOI 10.5281/zenodo.10256836）与 OpenAI simple-evals（README:3 **2025-07 官方停更公告**，转为 HealthBench/BrowseComp/SimpleQA 参考实现）是两大工程化代表，OpenCompass（Cao et al., 2605.19276 ✅ 2026/05《OpenCompass: A Universal Evaluation Platform for Large Language Models》）代表统一平台的最新学术化。**指令遵循·对话**线：**MT-Bench + Chatbot Arena**（Zheng et al., 2306.05685 ✅ 2023）确立 LLM-as-judge 与成对比较；**AlpacaEval**（AlpacaFarm, Dubois et al., 2305.14387 ✅ 2023；Length-Controlled 版 2404.04475 ✅ 2024）把 judge 做成便宜可复现的自动化评测器——本地仓 README 第 9 行自述 "AlpacaEval 2.0 with length-controlled win-rates (paper 2404.04475) has a spearman correlation of 0.98 with ChatBot Arena while costing less than $10"。**RAG/应用**线：RAGAS、DeepEval、TruLens、promptfoo、Giskard 把评测下沉到应用栈（检索质量/agent 任务/提示回归）。**事实性**线：**FacTool**（Chern et al., 2307.13528 ✅ 2023，本地仓 README.md:8 链接论文）用工具增强（搜索/代码执行/数学验算）检测生成事实错误，README:15-19 列 4 类任务（知识 QA/代码/数学推理/文献综述），仓内还带 Halu-J 判别模型。**多模态**线：**MMBench**（Liu et al., 2307.06281 ✅ 2023，README:5 "Official repository of…"，CircularEval 协议）与 **VLMEvalKit**（Duan et al., 2407.11691 ✅ 2024，README:3 "A Toolkit for Evaluating Large Vision-Language Models"；GitHub desc 自称支持 220+ LMM/80+ 基准，README 未写数字）构成"基准数据集+评测工具箱"组合。

分层的判据来自每仓 README 的自我定位而非功能猜测：凡"评模型能力"（无论文本/多模态）为 L1/L5，"评对话质量与人类偏好对齐"为 L2，"评应用管线（检索/工具/agent）"为 L3，"评生成内容真伪"为 L4，"聚合多基准多模型成平台/榜单"为 L6。一个仓只归一层按其**主定位**，跨界功能在横评表里注明。

**六层归位表**（每仓一层，README 证据）：

| 层 | 仓 | README/论文证据 |
|---|---|---|
| L1 基础能力基准 | lm-evaluation-harness、simple-evals、HELM、LightEval | harness README 首段 "A framework for few-shot evaluation of language models"；simple-evals README:5 "lightweight library for evaluating language models"；HELM README:1 |
| L2 指令遵循·对话 | AlpacaEval、FastChat(MT-Bench) | alpaca README:1 "Automatic Evaluator for Instruction-following"；FastChat README:22 "We introduced MT-bench" |
| L3 RAG·应用 | RAGAS、DeepEval、TruLens、promptfoo、Giskard | ragas README:5 "LLM Application Evaluations"；promptfoo README:1 "LLM evals & red teaming"；giskard README:6 "Evals, Red Teaming and Test Generation for Agentic Systems" |
| L4 事实性·工具 | Factool | factool README:17 "tool augmented framework for detecting factual errors" |
| L5 多模态 | VLMEvalKit、MMBench | vlmevalkit README:3；mmbench README:7+论文 2307.06281 |
| L6 统一平台 | OpenCompass、EvalScope | opencompass GitHub desc（非 README 行）"LLM evaluation platform…100+ datasets"；evalscope（modelscope 出品=真正的"阿里"一站式） |
| **归不进** | BetterBench | README:3 "percentile-based benchmark for **LLM inference servers**"——是**推理服务性能**基准（TTFT/ITL 分布），属 06 卡 infer 域，详见 §7-6 |

### 6.2 工具横评

| 仓 | 评测对象 | judge 方式 | 后端 | 维护 | 本地 |
|---|---|---|---|---|---|
| lm-eval-harness | L1 学术基准（几百任务） | 规则/精确匹配为主 | hf/vllm/sglang/API+插件（README 新闻 2026/09 plugins） | 活跃 | symlink |
| OpenCompass | L6 全域 | 混合 | 多源（GitHub desc: OpenAI/Anthropic/Gemini/Qwen/GLM/DeepSeek） | 活跃 | symlink |
| LightEval | L1+多后端 | 混合 | HF 系 | 活跃 | symlink |
| HELM | L1 全息 | 场景×指标 | 自有 | 2026-09 | symlink |
| simple-evals | L1 参考 | 规则 | API | **停更 2025-07** | symlink |
| AlpacaEval | L2 | LLM judge（LC 加权） | API | 2025-08 | clone |
| FastChat | L2（含 MT-Bench/Arena 数据） | LLM judge（README:296-300） | 训练+服务一体 | 2026-05 | clone |
| RAGAS | L3 检索质量 | LLM judge+规则 | 可插拔 | 活跃 | symlink |
| DeepEval | L3 单元测试式 | LLM judge | pytest 风格 | 极活跃 | symlink |
| TruLens | L3 追踪+反馈 | LLM judge（feedback functions） | 可插拔 | 活跃 | clone |
| promptfoo | L3+红队（C 族邻域） | 断言+LLM judge | CLI/CI | 极活跃 | clone |
| Giskard | L3 agentic | 生成测试+扫描 | — | 活跃 | clone |
| Factool | L4 | 工具验证（搜索/代码执行） | GPT 系列 | 2024-08 停 | clone |
| VLMEvalKit | L5 | 任务特定 | 多模态推理 | 活跃 | clone |
| MMBench | L5 基准本体 | CircularEval | — | 2025-05 | clone |
| EvalScope | L6+性能 | 混合 | modelscope 生态 | 活跃 | clone |
| BetterBench | （推理性能，非本卡） | 分布测量 | OpenAI 兼容端点 | 活跃 | clone |

横评的技术分野再看三点：**后端抽象层级不同**——lm-eval-harness/LightEval/OpenCompass 是"模型即后端"（本地权重与 API 统一成 LM 接口，2025-12 起 harness 连基础包都拆掉了 torch/transformers 强依赖，按 `lm_eval[hf]`/`lm_eval[vllm]` 分后端安装，README 新闻节 2025/12 条目实证），而 promptfoo/DeepEval 面向"应用即被评对象"（提示+检索+工具链整体）；**judge 依赖深度不同**——RAGAS/TruLens/DeepEval 的核心指标（faithfulness/answer-relevancy）本质是 LLM 调用，断言型工具（promptfoo 部分模式、Giskard 扫描）可以零 judge 运行，成本与不确定性差一个量级；**评测对象粒度**——MMBench 是数据集本体（发布即终点，仓=下载与协议说明），VLMEvalKit 是执行引擎，两者组合才构成完整多模态评测能力，单独引用 MMBench 仓无法跑任何评测（其 README:7-17 主要内容就是数据表与两种下载格式的差异说明）。

### 6.3 批判：LLM-as-judge 的系统偏差（必答④后半）

judge 范式便宜但带四类已实证偏差：**位置偏差**——**Large Language Models are not Fair Evaluators**（Wang et al., 2305.17926 ✅ 2023）证明 GPT-4 评测器系统性偏爱特定位置的答案，交换顺序 win-rate 大幅摆动；**冗长偏差**——judge 偏爱更长回答，MT-Bench 论文（2306.05685 ✅）已报告，**Length-Controlled AlpacaEval**（Dubois et al., 2404.04475 ✅ 2024）用长度作协变量回归去偏后宣称与 Arena 相关性 0.98——本地仓 README:8 即此声明；**自我偏好**——**LLM Evaluators Recognize and Favor Their Own Generations**（Panickssery et al., 2404.13076 ✅ 2024）证明 LLM 能识别并偏爱自家模型输出，judge 与被评模型同源时分数不可信；**分布漂移**——judge 模型代际更替使历史分数不可比（Arena/AlpacaEval 基线需重跑）。评测工具层的其他陷阱：基准污染（训练集泄漏使 L1 分数虚高，是 simple-evals 停更后社区转向 HealthBench 类新基准的动因之一，README:3 官方公告可证停更事实）；RAGAS/DeepEval 类 L3 工具的 judge 依赖使"评测本身也是 LLM 应用"，其自身的可靠性缺少元评测；FastChat 仓 39.5k★ 主要是 Vicuna 历史遗产，评测只是仓内一小部分（README:22/296），拿它当选型主仓是过度引用。**元教训**：每层都要问"谁给分数"——规则（可复现但测不到开放生成质量）、LLM judge（覆盖广但带偏差）、人类（金标但贵且慢），严肃评测应三者三角验证（HELM 范式的核心遗产）。

### 6.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 论文级 LLM 基准复现 | lm-eval-harness | 任务覆盖最广+社区任务包 |
| 国产/多模型横向榜单 | OpenCompass 或 EvalScope | 中文生态与多后端 |
| 指令模型快速迭代评测 | AlpacaEval 2.0（LC） | <$10/次、0.98 Arena 相关（README:8） |
| RAG/agent 应用 CI | DeepEval（pytest 系）或 promptfoo（声明式+红队） | 工程集成形态差异 |
| 事实性抽检 | Factool（注意 2024-08 停更） | 工具验证式而非纯 judge |
| 多模态榜单 | VLMEvalKit | 220+ LMM 生态位 |
| 生产 LLM 可观测 | TruLens/DeepEval + 05 卡 track | 评测与追踪组合 |

判定树：先分层（§6.1 表）→ 再问集成形态（CLI/CI/库/平台）→ 最后问 judge 策略与预算（规则免费、judge 按调用计费、混合最优）。同一个模型发布评估至少跑 L1+L2 各一，应用上线加 L3 一层；涉及多模态必须换 L5 栈（L1 的文本基准不可外推）；做事实敏感场景（医疗/法律问答）加 L4 抽检。同源校验红线：**被评模型与 judge 模型不得同源**（2404.13076 的自我偏好结论），否则分数解释权让渡给厂商。

## 7. 与原清单的勘误

形式问题（重复/改名/归档）已在 `ERRATA-FORMAL.md`/`REPORT-A1-resolve.md` 处理，本节只做内容级。**四个无 slug 行的判定（任务书指派的 §7-1～4）：**

1. **LRP = 泛称（方法名）**，无独立官方仓。证据：本机 Captum 即含规范实现——`captum/attr/_core/lrp.py:37` `class LRP(GradientAttribution)`；原始论文 Bach et al. 2015 发表于 PLoS ONE（doi:10.1371/journal.pone.0130140，**非 arXiv**，Captum 官方 docstring 自引：`captum/attr/_core/lrp.py:45`）。结论：视图 skip_generic 正确，无需克隆；引用走 captum 仓即可。
2. **Gemma Scope = 有官方载体，但载体在 Hugging Face 非 GitHub**。证据：hf-mirror API 实证 `google/gemma-scope-2b-pt-res` 存在，author=google、license cc-by-4.0、likes 19、downloads 0、tags 内嵌 `arxiv:2408.05147`、library_name 标 `saelens`——与视图行（kind=hf、19★、cc-by-4.0、downloads=0）逐项吻合（视图"stars"实为 HF likes）。论文《Gemma Scope: Open Sparse Autoencoders Everywhere All At Once on Gemma 2》（Lieberum et al., 2408.05147 ✅ 2024/08，v1 2024-08-09——审收更正原写 2024/07）。结论：GitHub 查无官方仓，数据资产走 HF（配 SAELens 消费），不克隆。
3. **Transcoder = 泛称（方法概念）+ 有近期官方论文**。证据：arXiv 检出《Transcoders Beat Sparse Autoencoders for Interpretability》（Paulo et al., 2501.18823 ✅ 2025/01）；TransformerLens 仓内 grep `transcoder` 零命中（本地实证），即 TL 生态不含 transcoder 实现。结论：概念条目，无"官方仓"可克隆（方法散布在论文作者代码与各研究仓）；Anthropic 2025-03 attribution-graphs 线的 cross-layer transcoder 属 CLT 概念延伸（⚠️ 官方页现场抓取仅 190B 未核实，见 §8）。
4. **遗忘检测探针 = 泛称，且不属于本卡**。机器遗忘的检测/审计（探针攻击、MIA）是 01a 卡 unlearn 子族的评测问题与 04 卡隐私线的主题，B-attrib/mech 族内无对应工具仓。结论：视图 skip_generic 正确。
5. **wandb/wandb 归类观察**：原清单把 W&B 放"可视化"子族。核实：`wandb/README.md:15` "Use W&B to build better models faster. Track and visualize all the pieces of your machine learning pipeline…"——自我定位是实验跟踪平台（训练曲线/超参/工件管理），不是模型理解的可视化。**建议归属：05 卡 track/mon**。本卡按视图保留行，不改视图。
6. **BetterBench"阿里等 一站式评测"归属错误**：原清单口径（note 列已存疑）。核实：`BetterBench/README.md:3` "A real-world, percentile-based benchmark for LLM inference servers. Point it at any OpenAI-compatible /v1 endpoint (vLLM, llama.cpp server, SGLang, TGI, Ollama…)"——测的是**推理服务性能**（TTFT/ITL/吞吐分布、1% A/B 分辨、HTML 报告），不评模型能力；`pyproject.toml:8` `authors = [{ name = "BetterBench contributors" }]`，README 全文无任何阿里/机构署名（作者署名 X 账号 bkuyper，见 desc）。**真正"阿里的一站式评测"是 EvalScope**（modelscope org，README 中文双语+评测/性能双口径）。结论：BetterBench 应移 06 卡 infer 域（或 05 卡 mon 的性能基准邻域），"阿里等"归属勘误成立。
7. **openai/simple-evals 已是半退役条目**：README:1-3 官方 Deprecation Notice（2025-07 起不再更新新模型/结果，仅保留 HealthBench/BrowseComp/SimpleQA 参考实现）。原清单若按"活跃评测库"引用需更新口径。
8. **TeamHG-Memex/eli5 身份确认 + 活性勘误**：README.rst:22-23 "ELI5 is a Python package which helps to debug machine learning classifiers and explain their predictions"——确为归因解释库（视图 note 的"非同名 ELI5 问答数据集"判定正确）。但维护实质停滞：最近一次 commit 2026-04-08 仅是 "Remove workflows-sync.yml - not in .github templates"（本地 git log 实证）的家务改动，README 仍挂 Travis-CI 徽章（README.rst:9-11）——引用时按"遗产库"处理。
9. **MT-Bench 仓名误导**：视图 name 列"MT-Bench"的实体是 `lm-sys/FastChat`（39.5k★），MT-Bench 只是仓内一套 80 题多轮数据+judge 脚本（`fastchat/llm_judge`，README:22/296-298）。选型时不应把 star 数读作"评测工具热度"。
10. **两个改名仓以 REST 301 核实**（GitHub core REST 2 次，原始响应 `_raw/c/03/gh-*.json`）：`pytorch/captum` → `full_name: meta-pytorch/captum`；`neelnanda-io/TransformerLens` → `full_name: TransformerLensOrg/TransformerLens`。视图 RENAMED 判定 ✅。

## 8. 开放问题与 2025–2026 趋势

1. **SAE→transcoder 的方法重心迁移**（✅ 2501.18823，2025-01-31，Paulo et al.）+ **SAE 非 canonical units 清算**（✅ 2502.04878，2025-02-07，Leask et al.）：两条 2025 年初的线合流指向"字典方法仍在，但唯一性叙事已破"。工程后果：Neuronpedia 类特征库需要跨字典版本管理（其 README:68-137 的本地 SAE 下载/推理服务即为此）。
2. **Anthropic attribution-graphs / cross-layer transcoders**（✅ 2025-03-27 transformer-circuits.pub 官方发布——审收现场重抓 `2025/attribution-graphs/methods.html` 成功，27.7 万字节，题《Circuit Tracing: Revealing Computational Graphs in Language Models》，页内 "Published March 27, 2025"，cross-layer transcoder 提及数十处；工人当时抓的 index 页才是 190B 跳转壳，原始响应落 `_raw/review/03/`；无论文 ID 可引）：工业级"电路追踪"叙事的代表，与本卡 TDB 冻结形成对照——OpenAI 工具停在 2024，Anthropic 走论文+博客。（原"待核：官方页面内容"一项审收已核，见前括注）
3. **评测平台学术化与标准化**（✅ OpenCompass 论文 2605.19276，2026-05-19，Cao et al.）：统一平台从社区工具升格为有论文的对象；同向信号：lm-eval-harness 2026-09 插件机制（README 新闻节）降低 fork 成本。
4. **基础基准退役潮**（✅ simple-evals README:3 官方公告 2025-07）：污染与过拟合使老基准（MMLU 系）失去区分度，官方参考实现转向 HealthBench/BrowseComp/SimpleQA；L1 层工具选型要盯"基准新鲜度"而非任务数量。
5. **mech interp 接口标准化尝试**（✅ nnterp《A Standardized Interface for Mechanistic Interpretability of Transformers》，arXiv 2511.14465，v1 2025-11-18、v2 2025-12-14，**单作者 Clément Dumas**，Comments 注明 NeurIPS 2025 mech interp workshop 收录——审收现场重抓 abs 页更正：工人按 API 检索写成 Fiotto-Kaufman/Loftus/Todd；摘要自述是给 NNsight 包一层的轻量封装，靠自动模块改名+验证测试让一份干预代码跨 16 架构族 50+ 模型；代码仓 `ndif-team/nnterp`（GitHub API：126★、2026-11-18 仍推送、desc "Unified access to Large Language Model modules using NNsight"）本线未克隆）：试图统一 §3.2 双中心（TL/nnsight）的 API 分裂，值得 D 阶段跟踪。
6. **LLM-as-judge 去偏工程化**（✅ 2404.04475 LC-AlpacaEval，2024；✅ 2404.13076 自我偏好，2024）：偏差从"发现"进入"产品内建去偏"阶段，但仍缺 judge 的元评测基准（开放问题：谁评评测器）。
7. **可视化对象的迁移**（⚡ 推断，基于本卡数据）：嵌入探索从 projector（2016）到 embedding-atlas（Apple 2025-11 仍活跃推送），注意力可视化热度让位于 SAE/电路可视化（CircuitsVis 2026-04 后放缓）——vis 子族正在向"表征空间+数据集质量"倾斜。

## 9. 引用清单

| arXiv ID | 标题 | 首作者 | 年 | 核实状态 | 核实日期 |
|---|---|---|---|---|---|
| 1705.07874 | A Unified Approach to Interpreting Model Predictions | Scott Lundberg | 2017 | ✅ abs | 2026-11-28 |
| 1602.04938 | "Why Should I Trust You?": Explaining the Predictions of Any Classifier | Marco Tulio Ribeiro | 2016 | ✅ abs | 2026-11-28 |
| 1703.01365 | Axiomatic Attribution for Deep Networks | Mukund Sundararajan | 2017 | ✅ abs | 2026-11-28 |
| 1610.02391 | Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization | Ramprasaath R. Selvaraju | 2016 | ✅ abs（审收重抓；年份更正） | 2026-11-28 |
| 1810.03292 | Sanity Checks for Saliency Maps | Julius Adebayo | 2018 | ✅ abs | 2026-11-28 |
| 1902.10186 | Attention is not Explanation | Sarthak Jain | 2019 | ✅ abs | 2026-11-28 |
| 2104.07143 | An Interpretability Illusion for BERT | Tolga Bolukbasi | 2021 | ✅ abs | 2026-11-28 |
| 2304.14997 | Towards Automated Circuit Discovery for Mechanistic Interpretability | Arthur Conmy | 2023 | ✅ abs | 2026-11-28 |
| 2408.05147 | Gemma Scope: Open Sparse Autoencoders Everywhere All At Once on Gemma 2 | Tom Lieberum | 2024 | ✅ abs | 2026-11-28 |
| 2501.18823 | Transcoders Beat Sparse Autoencoders for Interpretability | Gonçalo Paulo | 2025 | ✅ abs | 2026-11-28 |
| 2502.04878 | Sparse Autoencoders Do Not Find Canonical Units of Analysis | Patrick Leask | 2025 | ✅ abs | 2026-11-28 |
| 2403.07809 | pyvene: A Library for Understanding and Improving PyTorch Models via Interventions | Zhengxuan Wu | 2024 | ✅ abs | 2026-11-28 |
| 2305.08809 | Interpretability at Scale: Identifying Causal Mechanisms in Alpaca | Zhengxuan Wu | 2023 | ✅ abs | 2026-11-28 |
| 2407.14561 | NNsight and NDIF: Democratizing Access to Open-Weight Foundation Model Internals | Jaden Fiotto-Kaufman | 2024 | ✅ abs | 2026-11-28 |
| 2211.09110 | Holistic Evaluation of Language Models | Percy Liang | 2022 | ✅ abs | 2026-11-28 |
| 2306.05685 | Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena | Lianmin Zheng | 2023 | ✅ abs | 2026-11-28 |
| 2305.17926 | Large Language Models are not Fair Evaluators | Peiyi Wang | 2023 | ✅ abs | 2026-11-28 |
| 2305.14387 | AlpacaFarm: A Simulation Framework for Methods that Learn from Human Feedback | Yann Dubois | 2023 | ✅ abs | 2026-11-28 |
| 2404.04475 | Length-Controlled AlpacaEval: A Simple Way to Debias Automatic Evaluators | Yann Dubois | 2024 | ✅ abs | 2026-11-28 |
| 2404.13076 | LLM Evaluators Recognize and Favor Their Own Generations | Arjun Panickssery | 2024 | ✅ abs | 2026-11-28 |
| 2307.13528 | FacTool: Factuality Detection in Generative AI – A Tool Augmented Framework… | I-Chun Chern | 2023 | ✅ abs | 2026-11-28 |
| 2307.06281 | MMBench: Is Your Multi-modal Model an All-around Player? | Yuan Liu | 2023 | ✅ abs | 2026-11-28 |
| 2407.11691 | VLMEvalKit: An Open-Source Toolkit for Evaluating Large Multi-Modality Models | Haodong Duan | 2024 | ✅ abs | 2026-11-28 |
| 2605.19276 | OpenCompass: A Universal Evaluation Platform for Large Language Models | Maosong Cao | 2026 | ✅ abs | 2026-11-28 |
| 2511.14465 | nnterp: A Standardized Interface for Mechanistic Interpretability of Transformers | Clément Dumas | 2025 | ✅ abs（审收重抓；首作者更正，工人原写 Fiotto-Kaufman） | 2026-11-28 |

非 arXiv 引用：LRP 原始论文 Bach et al. 2015, PLoS ONE, doi:10.1371/journal.pone.0130140（锚 `captum/attr/_core/lrp.py:45`）；Transformer Circuits Thread（Towards Monosemanticity 2023 / induction heads 2022，transformer-circuits.pub 博客体，无 ID）；OpenAI TDB 2024-03 官方发布（仓 README:3-10）；lm-eval-harness DOI 10.5281/zenodo.10256836（README:3）；HF 数据载体 `google/gemma-scope-2b-pt-res`（hf-mirror API 响应，tags 含 arxiv:2408.05147/library_name saelens，原始 JSON 存 `_raw/c/03/hf-gemma-scope-2b.json`）；GitHub 改名 301 响应 `_raw/c/03/gh-pytorch-captum.json`、`gh-neelnanda-transformerlens.json`。**记忆错 ID 三条（已弃用/更正）**：ACDC 非 2304.14951（该 ID 实为凝聚态物理论文，abs 页核实）、BERT illusion 非 2101.05271（实为 2104.07143）、Jacovi & Goldberg faithfulness 论文未能核实（试 2005.00085 实为 IndicNLP 语料论文，API 检索 "Faithfully Interpretable NLP Models" 零命中，**弃引**——faithfulness vs plausibility 概念区分改以 2104.07143+1810.03292 的实证线表述）。

## 10. 📌 下一步

**D 阶段 understand 候选（建议 3 个，均已有 DeepWiki 无图谱）**：
1. `EleutherAI/lm-evaluation-harness`（14547★，eval 子族核心，任务配置 YAML 体系+插件架构值得图谱化，视图 graph 列空）；
2. `openai/transformer-debugger`（4122★，冻结仓=稳定图谱目标，neuron_explainer/neuron_viewer 双包结构可作 mech 平台层解剖样本）；
3. `interpretml/interpret`（6990★，attrib 子族唯一 glassbox 实现，EBM 训练栈对 A 族编辑线有参照价值）。

**待核实清单**：①Anthropic attribution-graphs 官方页内容——审收已重抓 methods 页核实（§8-2 已改 ✅）；②2511.14465 abs 页——审收已重抓，首作者更正为 Clément Dumas（§8-5 已改 ✅）；③Jacovi & Goldberg faithfulness/plausibility 论文是否存在 arXiv 版（§9 已注明弃引）；④BetterBench 作者 bkuyper 的 X 主页归属（仅 desc 提及未核）；⑤EAP 原论文是否有 arXiv 版（仓 README 只给 NeurIPS ATTRIB 2024 口径，未检出 ID）。

## 11. 〔图谱补核〕D 阶段源码级实证（2026-12-09 追加）
> 追加于 2026-12-09（主会话 glm-5.4）：D 阶段图谱单元的源码级实证回填，本节之前的原文未改。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引）；各条均为**静态读源码核实、未运行**（沿各单元 README 的口径）。展开见总纲 `00-overview.md` §9.2；入口目录均在 `work4ai/讲透宇宙/05-侦/讲透ModelOps/` 下。

- **interpret（全链收官：1,276 节点／2,293 边，U:L16）**：Permutation Importance 是死功能（`blackbox/__init__.py:9` 是少下划线的注释行，`blackbox/_permutationimportance.py` 210 行逐行注释）；5 个 Objective 头从未登记（`compute/objectives/objective_registrations.hpp:40-58` 只 11 条，CrossEntropy*／`*Multitask*` 五头即死代码；`metrics/AucMetric.hpp` 5 行占位）；C API 没有 Fast 开关（`libebm.h:239-242` 四标志位，fast 路径是 `CalcInteractionStrength.cpp:287` 内部常量）；差分隐私砍掉 inner bags 并改用非确定性熵源（`DataSetBoosting.cpp:757`／`:761`，「同 seed 同模型」不覆盖 DP）；`develop.py` 不是命令行子命令（两份 setup.py 都无 entry_point）；ext 插件 entrypoint name 必须等于类名、失败只 warn（U:L47）。L108 的 EBM（glassbox）定位维持——**不要承诺 PI 与 fast 模式**。
- **覆盖口径**：83 个文件零符号节点（C++ 纯声明／宏头全空，`libebm.h` 60 条 C API 声明未入图）；`_clean_x.py` 的 `unify_columns_schematized` 里 50 个同名闭包 `internal` 只建首个（U:L16）。入口：`interpretml_interpret/`（八节＋12 篇）。
- **lm-evaluation-harness（全链收官：893 节点／1262 边，U:L20；2026-12-10 追加）**：评测侧的「任务即 YAML」由 `lm_eval/config/task.py:82` 的 `TaskConfig`（继承 dict）与 `lm_eval/tasks/_yaml_loader.py:27` 的 `!function` 标签撑起，任务发现靠 `lm_eval/tasks/manager.py:37` 的目录行走而非中央注册表；但模型惰性注册表 `MODEL_MAPPING`（`lm_eval/models/__init__.py:26`-`lm_eval/models/__init__.py:62`，37 条）有两条类名失配（`hf-audiolm-qwen`、`ipex` 实例化即 AttributeError，`neuronx` 解析到上游 optimum 类而非 lm-eval 包装类）、去污染过滤器（`lm_eval/filters/decontamination.py:5`）与两个采样器（`lm_eval/api/samplers.py:117`-`lm_eval/api/samplers.py:129`）是存根、`lm_eval/decontamination/janitor.py:142` 的存档函数存的是文件名——用它的「可扩展点」之前先确认那处不是占位（U:L51）。
- 入口：`EleutherAI_lm-evaluation-harness/`（八节＋12 篇）。
- **shap（全链收官：728 节点／1,263 边，U:L23；2026-12-12 追加）**：attrib 子族事实标准已完成现代构建换代——`scikit-build-core`＋`nanobind>=2.0` 编译双 CPU 扩展 `_cext`（TreeSHAP，含 `quadrature_tree_shap.h`／`interventional_tree_shap.h` 两实验重写；`CMakeLists.txt:90-92` 实证 `-Os` 下慢 ~40% 故两处加 `NOMINSIZE`）与 `_cutils`（替代旧 numba 内核并保留位级兼容）；`backends/shap-cuda/` 经 `shap.tree_backends` 入口点注册 `GPUTreeExplainer`。但源码级实证揪出多处高影响静默失效：①**CUDA 后端 `transform` 全链路死码**（`backends/shap-cuda/shap_cuda/_gpu_tree.py:95,119`→`_cext_gpu.cu:406`→三个 GPU 入口 `:257`/`:304`/`:354` 函数体内从未调用，非 `raw` 输出静默返回 raw margin 值）；②**`independent + interactions` 静默全零**（`shap/explainers/_tree.py:877` 断言被注释，CPU `shap/cext/tree_shap.h:1239-1245` 与 GPU `_cext_gpu.cu:411-417` 仅打 stderr 警告即 return）；③**`tree_saabas`（`tree_shap.h:276-282`）不查 `threshold_types`**，把 LightGBM 类别位掩码阈值当数值比较；④**通用解释器与掩码器**——`shap/explainers/_explainer.py:117` `(masker is list or masker is tuple)` 恒假致 Composite 自动包装不可达、`Impute`（`shap/maskers/_tabular.py:273-294`）无 `__call__`、`PermutationExplainer.__init__`（`:66`）无条件改全局随机态、`deep_tf.py:363-377` 梯度钩子恢复不在 finally；⑤**`other/` 对照组与 `benchmark/` 整体失修**——`methods.py` 七处引用 6 个不存在的 `other.*Explainer` 旧名、`LimeTabular` 1D 分类无限递归、`TreeMaple` 传 `fe_type="gbdt"` 致 `feature_scores` 静默全零、`framework.py:7` 断链、`_explanation_error.py:191` 只返末行、`KerasWrap.fit` 未缩放 `X`、`remove_retrain`/`keep_retrain` 缺 `axis=0`（U:L54）。§2 的「树模型＋表格归因事实标准」定位维持——**但在生产用 GPU 后端务必限 `model_output="raw"`，勿用 `interventional + interactions`、LightGBM 类别树 Saabas 或仓内 `other/`／`benchmark/` 旧接口**。
- 入口：`shap_shap/`（八节＋12 篇）。
