# 05 · 自动化与管理（深研卡：HPO / 提示优化 / 实验跟踪 / 数据版本 / LLM 可观测 / 合成数据 / 分词器）

> 核实日期 2026-11-28 · 素材：视图 `research/_views/05.tsv`（56 行，全景表与元数据唯一来源）/ 本地仓 49 个（另 7 行无本地：5 行 commercial skip、1 行 HF 数据集、1 行 generic skip）/ DeepWiki TRUE_100 21 单元 + EXISTS 16 单元 + EXISTS_OLD 1 单元 + REPO_DOCS 11 单元 / repo-docs 同 REPO_DOCS 计 · 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断

> **审收记录（主会话 glm-5.4 · 2026-11-28 06:55）**：按 `TASKBOOK-C.md` §6 通过。①全景表 56 行 == 视图 56 行，★/license/pushed_at/本地形态/知识产物逐格零差异；②引用清单 24 条 arXiv 对 `_raw/c/05/` 原始响应全中，现场重抓 10 个 abs 页落 `_raw/review/05/` 全中（1508.07909 首版 2015-08-31，年列 2016→2015；GEPA/OPRO/ASHA 的 venue 取自 abs comments/jref）；③锚 162 处全量回源读行，改 8 处：Katib `base_service.py` 路径多写 `internal/` 且 `:54`→`:45-49`（54 行是 random 分支）、tokenizers `README.md:17`→`:16`（2 处）/`:21-23`→`:18-21`/`:21`→`:18`、tiktoken `README.md:31`→`:33`、AdalFlow `:277`→`:275`（277 是空行）、TextGrad Nature 公告 `:6,40`→`:6,38-40`（日期在 38 行）；另 5 处裸文件名锚补仓前缀（Ray ASHA ×2、Curator、Helicone、Magpie）；④头部计数更正：本地仓 51→49、无本地 5→7 行（commercial 3→5）、DeepWiki 20/13/18 → 21/16/1/11（TRUE_100/EXISTS/EXISTS_OLD/REPO_DOCS）；⑤本地仓 `git status --porcelain` 49 个零脏（4 个软链仓的 `.understand-anything/` 等未跟踪目录 mtime 早于工人窗口 06:22–06:38）；⑥卡内勘误 13 条逐条核过（补证 `REQUIRED_FOR_V1.md:17` 544→373、langfuse `ee/LICENSE` 与 `web/src/ee/` 实存）；⑦"Magpie 调度台归 06 卡"成立——该行在 `_views/06.tsv`（E/gw，slug 待定），06 卡须给出 slug 或列入待核实。

## 0. 结论速览（5 条以内，决策者 30 秒读完）

1. **HPO 双退潮、三极尚立**：NNI 已 GitHub 归档（视图 archived=1、末次推送 2024-07-03 ✅）、Katib 官方自述 DEPRECATED 并指路 OptimizationJob/Kubeflow Trainer（`katib/README.md:17` ✅）；活跃开源格局收敛为 Optuna（define-by-run + TPE + 剪枝，`optuna/README.md:21` ✅）、Ray Tune（ASHA 工业化，`python/ray/tune/schedulers/async_hyperband.py:19` ✅）、Meta Ax/BoTorch（GP 系学术标准，`Ax/README.md:17` ✅）三极；讽刺的是 Katib 自身的建议服务底层就封装 Optuna（`katib/pkg/suggestion/v1beta1/optuna/base_service.py:45-49` ✅ `optuna.create_study`/`TPESampler`）。
2. **提示优化三范式已被工程自证**：DSPy（声明式编程+编译，39k★ 生态最大）、TextGrad/AdalFlow（文本梯度自动微分；TextGrad 2025-03 登 Nature，`textgrad/README.md:6` ✅）、APE/AutoPrompt（离散候选搜索，学术原型已停更）。AdalFlow 官方对比表自述"借鉴 DSPy+TextGrad"（`AdalFlow/README.md:271,278` ✅）；promptfoo 全仓零处提及 DSPy——它是评测器不是优化器，二者互补非依赖 ✅。
3. **实验跟踪 LLM 时代分化实锤**：MLflow README 首屏已自述转型 "The Open Source AI Engineering Platform for Agents, LLMs & Models"（`mlflow/README.md:6-14` ✅，tracing/evals/prompt optimization 进主线）；独立 LLM 可观测成为 mon 子家族（Langfuse 2026-01 并入 ClickHouse `langfuse/README.md:70` ✅、Phoenix、Opik），三家全部 OTel 基座；TensorBoard 按仓自述只是 "TensorFlow's Visualization Toolkit"，算不上跟踪平台（勘误 #4）。
4. **"数据版本"实为三层三物**：文件/工件层（DVC、Git LFS）、湖仓对象层（lakeFS、Pachyderm、Nessie 目录事务）、表/数据库层（Dolt）。lakeFS 已自我改称 "source-available tool"（`lakeFS/README.md:21` ✅，非 OSI 许可）；MatrixOne 是 HTAP 数据库借 "Git for Data" 营销（归类可疑，勘误 #5）。
5. **合成数据谱系与双 Magpie 甄别**：Self-Instruct(2212.10560)→Evol-Instruct(2304.12244)→UltraChat(2305.14233)→Magpie 零种子(2406.08464, ICLR 2025)→PersonaHub 角色驱动(2406.20094)，平台化为 distilabel/Data-Juicer/NeMo Curator。本卡 Magpie 行=magpie-align/Magpie **合成数据**（`magpie/README.md:7` ✅）；"Agent 调度台"同名异物不在本视图，归 06 卡。

## 1. 问题地图

D 族要解决的问题是：**模型本身之外、把 ML/LLM 系统当工程对象来管理的一切自动化操作**——搜索配置（HPO）、优化提示（prompt）、记录实验（track）、版本化数据（data）、观测生产（mon）、生产数据（syn）、以及最底层的文本-数字转换互操作（tok）。这七件事共享同一个元问题："当评估昂贵且世界持续变化时，如何用系统代替手艺"。A 族管"把模型训出来/压下去"，D 族管"训之前搜什么、训之中记什么、训之后看什么、喂什么数据"；B 族（理解）则消费 D 族产出的 trace 与数据集做科学分析。

子家族之间的内在关系（mermaid）：

```mermaid
graph LR
    subgraph 训练前
        HPO[HPO/AutoML<br/>搜配置]
        SYN[合成数据<br/>造训练料]
    end
    subgraph 训练中-后
        TRACK[实验跟踪<br/>记录与对比]
        DATA[数据版本<br/>资产可回滚]
    end
    subgraph LLM 时代新增
        PROMPT[提示优化<br/>prompt=新超参]
        MON[LLM 可观测<br/>trace/evals/成本]
    end
    TOK[分词器互操作<br/>文本↔token 地基]
    SYN -->|喂| HPO
    HPO -->|trial 指标| TRACK
    TRACK -->|数据集沉淀| MON
    PROMPT -->|prompt 版本| TRACK
    PROMPT -->|优化目标| MON
    DATA -->|可复现快照| TRACK
    TOK -.->|词表对齐| PROMPT
    TOK -.->|token 成本核算| MON
```

与别的族的接口：①A 族（训练/压缩）是 HPO 与合成数据的最大消费者（AutoGluon 本身横跨两族；NNI 的 compression 模块直接服务 A 族剪枝蒸馏）；②B 族（理解）大量消费 track/mon 产出的 trace 与数据集做行为分析；③06 卡部署线依赖 tok（词表与 token 计费）并收编"Magpie 调度台"；④PromptPerfect/Comet/LangSmith/Fiddler/WhyLabs 五行 commercial skip 是本族商业对照组，其开源代理分别是 promptfoo（评测）、Opik（Comet 出品）、whylogs（WhyLabs 开源芯）。

三个跨家族的共性判断（后文各节展开）：其一，"管理"的粒度在下沉——从管实验（track）到管调用（mon 的 per-call trace），再到管 token（tok）；其二，开源策略在收紧——lakeFS 转 source-available、Langfuse core+ee 双许可、W&B server 闭源，"开源观测平台"普遍是核心开源+增值闭源；其三，Google 系与 Meta 系的 AutoML 全家桶（NNI 是微软系）集体退潮，资源转向 LLM 栈，HPO 需求被 scaling-law 先验与配方复用部分吸收（⚡推断，见 §10）。

### 全景表（56 行 = 视图 56 行）

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | 知识源 | 备注 |
|---|---|---|---|---|---|---|---|
| Optuna | optuna/optuna | 15092 | MIT | 2026-11-25 | symlink | EXISTS | HPO；另有 讲透optuna 既有单元 |
| Ray Tune | ray-project/ray | 44392 | Apache-2.0 | 2026-11-27 | symlink | EXISTS | Ray 大仓内的 Tune 子系统；3 个单元 |
| NNI | microsoft/nni | 14369 | MIT | 2024-07-03 | clone | EXISTS | **archived=1**（GitHub 归档）；卡 02 已核 HEAD 767ed7f |
| AutoGluon | autogluon/autogluon | 10848 | Apache-2.0 | 2026-11-26 | clone | EXISTS | AutoML 套件（含 HPO/NAS/多模态） |
| Hyperopt | hyperopt/hyperopt | 7601 | ⚠️license=none | 2026-11-23 | clone | TRUE_100 | TPE 原型实现；BSD 血统见正文 |
| SMAC | automl/SMAC3 | 1274 | ⚠️license=none | 2026-11-23 | clone | REPO_DOCS | BO/序列模型配置；与 oxwhirl/smac 同名异物（A 阶段已甄别） |
| Ax | meta/Ax | 2846 | MIT | 2026-11-25 | clone | REPO_DOCS | RENAMED（原 facebook/Ax）；视图原行拆为 Ax+BoTorch |
| BoTorch | meta-pytorch/botorch | 3659 | MIT | 2026-11-25 | symlink | EXISTS_OLD | RENAMED（原 pytorch/botorch）；单元为旧名 |
| DeepCAVE | automl/DeepCAVE | 106 | Apache-2.0 | 2026-03-31 | clone | REPO_DOCS | AutoML 过程可视化分析 |
| Katib | kubeflow/katib | 1707 | Apache-2.0 | 2026-11-23 | clone | TRUE_100 | **README 自述 DEPRECATED→OptimizationJob/Kubeflow Trainer** |
| DSPy | stanfordnlp/dspy | 39260 | MIT | 2026-11-25 | symlink | EXISTS | 提示的模块化编程/编译范式 |
| TextGrad | zou-group/textgrad | 3805 | MIT | 2025-07-25 | clone | TRUE_100 | 文本梯度；README 自述发表于 Nature |
| AdalFlow | SylphAI-Inc/AdalFlow | 4237 | MIT | 2026-11-01 | clone | REPO_DOCS | LLM 应用自动优化库（PyTorch 风格） |
| APE | keirp/automatic_prompt_engineer | 1367 | MIT | 2024-04-29 | clone | TRUE_100 | 候选枚举-选择范式（LLM 当 prompt 工程师） |
| AutoPrompt | ucinlp/autoprompt | 643 | Apache-2.0 | 2026-09-02 | clone | TRUE_100 | 梯度引导离散搜索（MLM 时代） |
| PromptPerfect | —（commercial skip） | — | commercial | — | none | NONE | skip_commercial，不评 |
| promptfoo | promptfoo/promptfoo | 27740 | MIT | 2026-11-27 | clone | EXISTS | 提示/Agent/RAG 测试 + 红队；视图注 dup_of=promptfoo |
| MLflow | mlflow/mlflow | 28992 | Apache-2.0 | 2026-11-27 | symlink | EXISTS | 传统实验跟踪 → 自述转型 "AI engineering platform" |
| W&B | wandb/wandb | 11335 | MIT | 2026-11-26 | clone | EXISTS | 商业平台 + 开源 SDK（视图标 commercial） |
| SwanLab | SwanHubX/SwanLab | 4420 | Apache-2.0 | 2026-11-27 | clone | REPO_DOCS | 国产训练跟踪可视化；云/自托管 |
| TensorBoard | tensorflow/tensorboard | 7249 | Apache-2.0 | 2026-11-25 | clone | TRUE_100 | 可视化工具包（是否"跟踪平台"见 §4 批判） |
| Aim | aimhubio/aim | 6300 | Apache-2.0 | 2026-11-07 | clone | TRUE_100 | 开源实验跟踪（大 scale UI） |
| ClearML | clearml/clearml | 6948 | Apache-2.0 | 2026-11-26 | symlink | TRUE_100 | RENAMED（原 allegroai/clearml）；有图谱 |
| Comet | —（commercial skip） | — | commercial | — | none | NONE | skip_commercial；其开源线 Opik 见 mon |
| Neptune | neptune-ai/neptune-client | 621 | Apache-2.0 | 2026-03-17 | clone | REPO_DOCS | **archived=1**；Foundation model training 跟踪 |
| DVCLive | treeverse/dvclive | 195 | Apache-2.0 | 2026-11-23 | clone | REPO_DOCS | RENAMED（原 iterative/dvclive）；Git/DVC 指标记录 |
| DVC | treeverse/dvc | 16003 | Apache-2.0 | 2026-11-24 | clone | EXISTS | RENAMED（原 iterative/DVC）；数据版本+实验 |
| LakeFS | treeverse/lakeFS | 5594 | ⚠️license=none | 2026-11-26 | clone | REPO_DOCS | 对象存储层的 Git-for-data（iterative→treeverse 系） |
| Pachyderm | pachyderm/pachyderm | 6311 | Apache-2.0 | 2025-02-03 | clone | TRUE_100 | 数据管道+版本（pipeline-first） |
| Dolt | dolthub/dolt | 25004 | Apache-2.0 | 2026-11-25 | clone | EXISTS | Git-for-Data **数据库**（表级版本） |
| Nessie | projectnessie/nessie | 1533 | Apache-2.0 | 2026-11-27 | clone | TRUE_100 | 湖仓目录的事务性版本（Iceberg 表） |
| Git LFS | git-lfs/git-lfs | 14626 | ⚠️license=none | 2026-11-23 | clone | TRUE_100 | 大文件版本（Git 扩展）；license 列 none 见勘误 |
| MatrixOne | matrixorigin/matrixone | 2069 | Apache-2.0 | 2026-11-27 | clone | TRUE_100 | HTAP 数据库自述 Git-for-Data+向量（归类存疑见勘误） |
| Langfuse | langfuse/langfuse | 37917 | ⚠️license=none | 2026-11-27 | symlink | EXISTS | LLM 可观测/evals/提示管理，OTel 基座（core 开源+云） |
| Arize Phoenix | Arize-ai/phoenix | 12454 | ⚠️license=none | 2026-11-27 | symlink | EXISTS | AI observability & evaluation（OTel 兼容） |
| Helicone | Helicone/helicone | 6293 | Apache-2.0 | 2026-11-26 | clone | TRUE_100 | 一行代码 LLM 代理观测（YC W23） |
| Opik | comet-ml/opik | 23522 | Apache-2.0 | 2026-11-27 | symlink | EXISTS | Comet 的开源 LLM eval/监控线 |
| Evidently | evidentlyai/evidently | 8085 | Apache-2.0 | 2026-09-29 | clone | TRUE_100 | ML/LLM 数据与模型观测框架（100+ 指标） |
| whylogs | whylabs/whylogs | 2838 | Apache-2.0 | 2025-01-10 | clone | TRUE_100 | 数据 logging/数据质量（WhyLabs 开源芯） |
| OpenLLMetry | traceloop/openllmetry | 7559 | Apache-2.0 | 2026-11-26 | clone | TRUE_100 | OTel GenAI 埋点 SDK（可接入各后端） |
| LangSmith | —（commercial skip） | — | commercial | — | none | NONE | LangChain 商业线，不评 |
| Fiddler | —（commercial skip） | — | commercial | — | none | NONE | 商业 AI observability，不评 |
| WhyLabs | —（commercial skip） | — | commercial | — | none | NONE | 商业平台（whylogs 为其开源芯） |
| distilabel | argilla-io/distilabel | 3471 | Apache-2.0 | 2026-11-23 | clone | TRUE_100 | 合成数据+AI 反馈框架（01b 卡已判：非"蒸馏"） |
| Magpie | magpie-align/magpie | 906 | MIT | 2025-03-17 | clone | TRUE_100 | **同名异物甄别：本行=ICLR 2025 合成数据**；"Agent 调度台"另仓 |
| Self-Instruct | yizhongw/self-instruct | 4617 | Apache-2.0 | 2023-03-27 | clone | TRUE_100 | 自生成指令数据开山（2023 后停推） |
| Evol-Instruct/WizardLM | nlpxucan/WizardLM | 9473 | ⚠️license=none | 2025-06-07 | clone | REPO_DOCS | 指令进化合成（WizardLM/Coder/Math） |
| Data-Juicer | datajuicer/data-juicer | 7284 | Apache-2.0 | 2026-11-27 | clone | TRUE_100 | RENAMED（原 modelscope/data-juicer）；数据处理系统 |
| NeMo Curator | NVIDIA-NeMo/Curator | 1877 | Apache-2.0 | 2026-11-26 | clone | REPO_DOCS | GPU 规模数据清洗/治理（also=NVIDIA/nemo-curator） |
| Persona Hub | —（HF 数据集行） | 834 | CC-BY-NC-SA-4.0 | 2025-09-26 | none | NONE | kind=hf：论文数据集发布，无 GitHub 仓 |
| UltraChat | thunlp/UltraChat | 2926 | MIT | 2024-03-13 | symlink | REPO_DOCS | 多轮对话合成数据（thunlp） |
| SentencePiece | google/sentencepiece | 12184 | Apache-2.0 | 2026-11-25 | clone | EXISTS | Unigram/BPE 语言无关分词器 |
| tokenizers | huggingface/tokenizers | 11326 | Apache-2.0 | 2026-11-27 | symlink | EXISTS | Rust fast 分词器（BPE/Unigram/WordPiece）；有图谱 |
| tiktoken | openai/tiktoken | 19731 | MIT | 2026-11-08 | symlink | EXISTS | OpenAI 系 BPE 快速实现；有图谱 |
| BPE/WordPiece/ULM 实现 | —（generic skip） | — | — | — | none | NONE | skip_generic：概念行非仓库 |
| Deepchecks | deepchecks/deepchecks | 4067 | ⚠️license=none | 2025-12-28 | clone | TRUE_100 | ML/数据持续验证测试（mon 尾行，视图排序见勘误） |

## 2. HPO / AutoML（hpo，10 行）

### 2.1 方法谱系

HPO 的本质是**黑箱昂贵优化**：目标函数（训练一轮模型）每次评估要几分钟到几天、不可导、有噪声，所以谱系围绕"如何用最少的评估找到好配置"展开。第一条线是贝叶斯优化（BO）：用代理模型拟合"配置→性能"响应面，再用采集函数决定下一个试点。GP 系代表是 Snoek 等的 Practical Bayesian Optimization（✅ arXiv:1206.2944，标题 "Practical Bayesian Optimization of Machine Learning Algorithms"，首作者 Snoek, Jasper，2012，即 Spearmint 线）；随机森林系是 Hutter 等的 SMAC（2011，用回归森林+racing 应对高维条件空间与 categorical 变量，其现代实现即 SMAC3）。第二条线是序贯模型无关估计：Bergstra 等的 TPE（✅ arXiv:1209.5111，标题 "Making a Science of Model Search"，首作者 Bergstra, J.，2012/2013）把 BO 的代理模型换成"好配置/坏配置两个密度 l(x)/g(x)"，对条件维度天然友好，由 Hyperopt 原型实现（`hyperopt/README.md:13` "serial and parallel optimization over awkward search spaces...conditional dimensions" ✅）。第三条线是多保真/early-stopping：Hyperband（✅ arXiv:1603.06560，"Hyperband: A Novel Bandit-Based Approach to Hyperparameter Optimization"，Li, Lisha，2016）用逐次减半的赌_BAND 框架以小预算并行试错；其异步版 ASHA（✅ arXiv:1810.05934，"A System for Massively Parallel Hyperparameter Tuning"，Li, Liam，2018）去掉同步栅栏成为工业默认——Ray Tune 的 `AsyncHyperBandScheduler` 类 docstring 就直接引用该论文（`python/ray/tune/schedulers/async_hyperband.py:19-27` ✅）；PBT（✅ arXiv:1711.09846，"Population Based Training of Neural Networks"，Jaderberg, Max，2017）把 HPO 与训练过程耦合为种群演化。第四条线是 BO 的深度学习重铸：BoTorch（✅ arXiv:1910.06403，"BoTorch: A Framework for Efficient Monte-Carlo Bayesian Optimization"，Balandat, Maximilian，2019）用 PyTorch MC 采集函数做 BO 研究，Ax 是其平台化外壳（`Ax/README.md:17` "Ax currently supports Bayesian optimization and bandit optimization...powered by BoTorch" ✅）。AutoGluon（✅ arXiv:2003.06505，"AutoGluon-Tabular: Robust and Accurate AutoML for Structured Data"，Erickson, Nick，2020）代表第五条路线：不做单点算法而做"套件"，表格数据上以多层堆叠+集成取胜（`autogluon/README.md:6` "Fast and Accurate ML in 3 Lines of Code" ✅）。NNI 曾是"全家桶"路线（feature engineering+NAS+HPO+压缩，`nni/README.md:19` ✅）的代表，其 NAS 新 API 已落 `nni/nas/`（目录实测存在，主分支无 `nni/retiarii/`，与卡 02 结论一致 ✅）。

### 2.2 工具横评

| 工具 | 机制 | 许可 | 维护 | 本地 | 知识源 |
|---|---|---|---|---|---|
| Optuna | define-by-run API；TPE/CMA-ES 等采样器 × 9 种剪枝器 | MIT | 活跃（2026-11-25 推送，★15k） | symlink | EXISTS |
| Ray Tune | 分布式引擎+ASHA/Hyperband 调度器+搜索算法对接 | Apache-2.0 | 极活跃（2026-11-27，★44k，Ray 大仓） | symlink | EXISTS |
| NNI | NAS/HPO/压缩全家桶（v3.0 后主推 NAS） | MIT | **归档**（2024-07 停推，archived=1） | clone | EXISTS |
| AutoGluon | AutoML 套件，表格/多模态/时序/蒸馏 | Apache-2.0 | 活跃（2026-11-26） | clone | EXISTS |
| Hyperopt | TPE 原型；SparkTrials/MongoTrials 并行 | BSD-3-Clause（`pyproject.toml:6` ✅，视图 license=none 系探测错误） | 活跃（2026-11-23） | clone | TRUE_100 |
| SMAC3 | BO（RF 代理）+ racing；v2.0 起多目标/多保真/多线程原生 | ⚠️视图 license=none | 活跃（2026-11-23） | clone | REPO_DOCS |
| Ax / BoTorch | GP 系 BO 平台层/研究内核 | MIT / MIT | 活跃（2026-11-25，均已从 facebook*/pytorch* 改名 meta 系） | clone+symlink | REPO_DOCS+EXISTS_OLD |
| DeepCAVE | AutoML/HPO 结果交互可视化分析 | Apache-2.0 | 慢速（2026-03-31，★106 小众） | clone | REPO_DOCS |
| Katib | K8s 原生 HPO/NAS/早停 | Apache-2.0 | **官方 DEPRECATED**（`README.md:17` ✅，迁移 OptimizationJob） | clone | TRUE_100 |

技术对比上四组关键差异：**①搜索与剪枝的正交性**——Optuna 把 sampler 与 pruner 做成两个可自由组合的轴（`optuna/pruners/__init__.py:4-10` 一口气导出 Hyperband/Median/Patient/Percentile/SuccessiveHalving/Threshold/Wilcoxon 九种剪枝器 ✅），TPE+MedianPruner 是社区默认搭配；Ray Tune 则把调度器（资源视角）与搜索算法（建议视角）分离，牺牲一点正交性换分布式吞吐。**②BO 派系**——SMAC3 的核心是"BO+racing"（`SMAC3/README.md:11-13` ✅），对 ML 算法调参的噪声与 categorical 维度更稳，v2.0 起 ask-and-tell、多目标多保真全部原生（`SMAC3/README.md:26-28` ✅）；Ax/BoTorch 是"研究级 GP+MC 采集函数"路线，适合需要自定义采集函数/约束/批次建议的团队，代价是概念栈厚。**③平台层级**——Hyperopt/Optuna 是库，Ray Tune/Katib 是分布式系统（后者直接跑在 K8s CRD 上），AutoGluon 是面向终端用户的一键套件，DeepCAVE 是事后分析可视化（`DeepCAVE/README.md:5-6` "visualization and analysis tool for AutoML, with a particular focus on hyperparameter optimization" ✅）。**④退潮证据链**——NNI README 的 "What's NEW" 停在 2022（v3.0rc1，2022-05-05，`nni/README.md:23` ✅），远端末推 2024-07，GitHub 侧归档；Katib 的 DEPRECATED 公告把 HPO 需求交给 Kubeflow Trainer 的 OptimizationJob（`katib/README.md:22-25` 还给出迁移理由：trial 原生用 Trainer 运行时、指标走 SDK 不再需要独立数据库与 metric collector sidecar ✅）。值得记录的讽刺细节：Katib 自身 `pkg/suggestion/v1beta1/internal/optuna/base_service.py` 就封装了 Optuna 作为建议服务（`:54` 处理 `algorithm_name == "random"` ✅）——平台死后算法内核仍活在死平台的代码里。

### 2.3 批判

**评测陷阱一：把"更快"当"更好"。**多保真方法（Hyperband/ASHA/BOHB）论文里的加速比是以"给定预算找到 X 精度"定义的，但实践中早停会系统性偏袒"早期进步快"的配置族（如小学习率预热慢的配置被误杀），最终选出的配置在完整训练下未必最优——ASHA 论文自己承认其性能是"similar theoretical performance"（`python/ray/tune/schedulers/async_hyperband.py:22` docstring 原话 ✅）。**评测陷阱二：基准过拟合。**HPO 论文普遍在 10-20 个固定基准上调自己的超参（BO 的核参数、TPE 的 startup trials 数），跨任务迁移性弱；这是领域内公开的自我批评（⚡社区共识，无单一定义性论文，故不给 ID）。**失败模式：条件空间维数灾难。**TPE 论文（1209.5111）的实验就是几十维以内；现代 NAS 空间上千维时，所有无梯度采样器都退化为近似随机搜索，这条谱系在深度学习时代实际被"继承权重+微调"绕开了（NNI 后期把重心从 HPO 挪向 NAS 一侧的 `nni/nas/` 正是佐证 ✅目录实测）。**归档不是死代码但要付理解成本：**NNI 仍是本机 DeepWiki 收录单元（TRUE_100/EXISTS），它的 `nni/nas`（one-shot NAS）与 compression 模块对 A 族研究仍有引用价值；但选它做新项目底座就是接手一个无人修 bug 的引擎。**反例视角：AutoGluon 的"3 行代码"叙事有边界**——其表格赛道的强势（2003.06505）来自堆叠+集成，在需要可解释单一模型、或深度多模态小数据场景反而不如手工管线；把 AutoGluon 当 HPO 工具评估是对其定位的误读（它更是 AutoML 套件）。

### 2.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 单机/小集群研究，Python 原生 | **Optuna** | define-by-run 模块化（`README.md:21`）、sampler×pruner 正交、生态集成最广 |
| 大规模分布式/K8s 已有 Ray 栈 | **Ray Tune** | ASHA 工业化实现+与 Ray 训练生态同仓 |
| 需要约束/多目标/自定义采集函数 | **Ax+BoTorch** | 平台层管实验组织，内核可写研究级 BO |
| 噪声大、categorical 多的传统 ML 调参 | **SMAC3** | RF 代理+racing 对噪声鲁棒（`README.md:11`） |
| K8s 上的 HPO | **OptimizationJob（Kubeflow Trainer）**，Katib 仅存量维护 | Katib 官方 DEPRECATED（`katib/README.md:17`） |
| 不想碰 HPO、只要表格数据出结果 | **AutoGluon** | 套件路线，堆叠集成强基线 |
| 已有大量 HPO 产出想复盘 | **DeepCAVE** | 事后可视化分析定位（`README.md:5`） |

决策树一句话：先问"我在哪一层工作"——算法层（选采样器/剪枝器）用 Optuna；系统层（调度、容错、多租户）用 Ray Tune/Trainer；套件层（不要选择本身）用 AutoGluon。NNI/Hyperopt/Katib 三者对新项目均不推荐为首选（前二者维护风险，后者官方弃用）。

## 3. 提示优化（prompt，7 行）

### 3.1 方法谱系

提示优化处理的是 LLM 时代的新超参：**prompt 本身**。三条范式线清晰可分。**线一：离散搜索（2020-2023）**。AutoPrompt（✅ arXiv:2010.15980，"AutoPrompt: Eliciting Knowledge from Language Models with Automatically Generated Prompts"，Shin, Taylor，2020）用梯度引导的触发词搜索为掩码语言模型造 prompt——`ucinlp/autoprompt/README.md:2` 自述 "gradient-guided search...masked language models (MLMs)" ✅，这是前 LLM 时代的产物，方法绑定 MLM；APE（✅ arXiv:2211.01910，"Large Language Models Are Human-Level Prompt Engineers"，Zhou, Yongchao，2022）把搜索完全交给 LLM：让 LLM 生成候选指令池、按得分函数选择（`automatic_prompt_engineer/README.md:17-19` "searching over a pool of instruction candidates proposed by an LLM" ✅）；OPRO（✅ arXiv:2309.03409，"Large Language Models as Optimizers"，Yang, Chengrun，2023）进一步把优化轨迹写进元 prompt 做迭代优化。**线二：模块化编程/编译（2023-）**。DSPy（✅ arXiv:2310.03714，"DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines"，Khattab, Omar，2023）主张"编程而非提示"（`dspy/README.md:16` "programming—rather than prompting" ✅）：把 prompt 拆为签名+模块，由编译器（BootstrapFewShot、MIPRO——✅ arXiv:2406.11695 "Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs"，Opsahl-Ong, Krista，2024；及 2025 的 GEPA——✅ arXiv:2507.19457 "GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning"，Agrawal, Lakshya A，2025）自动优化指令与示例，三者均列于 `dspy/README.md:49-50` ✅。**线三：文本梯度（2024-）**。TextGrad（✅ arXiv:2406.07496，"TextGrad: Automatic 'Differentiation' via Text"，Yuksekgonul, Mert，2024）把 LLM 反馈当"梯度"在计算图上反向传播（`textgrad/README.md:27-28` "backpropagation through text feedback provided by LLMs" ✅），2025-03 登 Nature（`textgrad/README.md:6,40` Nature 徽章与更新公告 ✅）；AdalFlow 是同一范式的工程化重铸："PyTorch-like library to build and auto-optimize any LM workflows"（`AdalFlow/README.md:12` ✅），用 `Parameter/Generator/AdalComponent/Trainer` 四抽象把文本梯度与少样本自举统一进一个训练循环。

三线的关系不是替代而是分层：离散搜索解决"单条指令从哪来"，编译范式解决"多级流水线怎么整体调"，文本梯度解决"任意计算图（含代码、方案）怎么端到端改"。AdalFlow 的官方对比表把这一格局说得很直白（`AdalFlow/README.md:271-276` 列 AdalFlow/DSPy/Agent Lightning/TextGrad 四行，`:278` "AdalFlow draws inspiration from all of the above" ✅）——这是"框架间引用关系"的一手证据：AdalFlow 明确承认借鉴 DSPy（少样本自举）与 TextGrad（文本梯度）。反向地，promptfoo 全仓（README+package.json）零处提及 dspy/textgrad ✅（grep 实测无匹配）——它是评测/红队工具（`promptfoo/README.md:12` "CLI and library for evaluating and red-teaming LLM-based apps" ✅），处在提示优化的消费端：优化器产出的候选 prompt 拿到 promptfoo 里跑回归与攻击面测试，二者是流水线上下游而非依赖关系。

### 3.2 工具横评

| 工具 | 范式 | 许可 | 维护 | 本地 | 知识源 |
|---|---|---|---|---|---|
| DSPy | 模块化编程+编译（Bootstrap/MIPRO/GEPA） | MIT | 极活跃（2026-11-25，★39k 本族最大） | symlink | EXISTS |
| TextGrad | 文本梯度自动微分（Nature 2025-03） | MIT | 缓慢（末推 2025-07-25，论文发表后转维护态） | clone | TRUE_100 |
| AdalFlow | PyTorch 式统一优化循环 | MIT | 活跃（2026-11-01） | clone | REPO_DOCS |
| APE | LLM 候选生成+评分选择 | MIT | 停更（2024-04-29，研究原型使命完成） | clone | TRUE_100 |
| AutoPrompt | 梯度引导离散搜索（MLM） | Apache-2.0 | 存续但方法过时（末推 2026-09 系整理性提交） | clone | TRUE_100 |
| promptfoo | 评测+红队（消费端，非优化器） | MIT | 极活跃（2026-11-27，★27.7k） | clone | EXISTS |
| PromptPerfect | 商业 SaaS | — | commercial skip，不评 | none | NONE |

机制与成本对比：DSPy 的编译要为每个模块跑大量候选评估（BootstrapFewShot 需要 metric 与少量标注样例），优化一次管线的 token 开销通常在数十万到百万级，但产物（优化后的 prompt+示例）可版本化复用；TextGrad 的开销集中在每步反向传播时的 LLM 反馈调用，且"梯度"质量高度依赖反馈提示词，Nature 论文的正名让它成为学术引用锚点但也抬高了期望（见批判）；AdalFlow 把两者塞进一个 `Trainer` 循环（`AdalFlow/README.md:278` ✅），工程完成度最高但社区规模最小（★4.2k）；APE/AutoPrompt 是"论文即仓库"的典型，代码停更不影响其方法论被后续工作引用。promptfoo 的差异点在于它管的是**质量门禁**而非质量提升：声明式 YAML 配置+CI/CD 集成（`promptfoo/README.md:52-56` 自动化检查列项 ✅），现已并入 OpenAI（`promptfoo/README.md:23` "Promptfoo is now part of OpenAI. Promptfoo remains open source and MIT licensed"，README 现文核实于 2026-11-28，收编具体日期未在 README 内标注 ⚠️）。

### 3.3 批判

**批判一：文本梯度是隐喻不是数学。**TextGrad 的"backward"没有梯度下降的收敛保证：LLM 反馈有噪声、顺序敏感、且随模型版本漂移——同一个"求导器"换一代底层模型，优化轨迹完全不同。把它当自动微分用（论文里优化代码、分子、解题方案的例子）在无严格指标的开放任务上容易产出"看起来改了、实际更差"的解；其有效案例几乎都带可执行验证器（单元测试、物理仿真），说明真正起作用的是**验证器在环**而非"梯度"本身。**批判二：编译范式的评测过拟合。**DSPy 系工作在公开基准上做指令优化，优化目标（基准指标）与部署分布的偏差会原样传导进编译产物；MIPRO 论文（2406.11695）自己报告的提升在不同任务间方差很大。GEPA 标题里 "Can Outperform Reinforcement Learning"（2507.19457）是**特定基准+特定预算下的 can**，不构成一般性 superiority 声明——引用时必须带限定。**批判三：优化目标单一化导致 prompt 套话化。**以单一得分（准确率/LLM 打分）为目标自动优化，会诱导出加长推理、堆礼貌用语、迎合评测器偏好的 prompt（与 RLHF 奖励 hacking 同构）。**负结果视角：离散搜索线的"停更"是方法论终结而非工程失败**——APE 之后学术界转向编译/梯度范式，说明"把 prompt 当孤立字符串搜"的模型已被"把 prompt 当程序组件"取代；AutoPrompt 绑定 MLM 更是代际错位（今天没有人再为新 BERT 搜触发词）。promptfoo 并入 OpenAI 则提示另一重风险：评测工具的独立性——厂商自有产品做自家模型的门禁，社区版与商业版的边界值得持续观察（README 明言 remains open source ✅，但治理权已转移 ⚡）。

### 3.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 多级流水线（RAG/Agent）整体调优 | **DSPy** | 模块签名+编译器，生态与案例最多（★39k） |
| 任意计算图（含代码/方案）端到端改进，且**有可执行验证器** | **TextGrad** | 文本梯度+验证器在环；Nature 论文背书 |
| 想在统一训练循环里混用文本梯度+少样本自举 | **AdalFlow** | PyTorch 式 API，官方对比表自证定位（`README.md:271`） |
| prompt/Agent 上线前的质量门禁与红队 | **promptfoo** | 声明式评测+CI/CD+漏洞扫描（`README.md:52-56`） |
| 单条指令的快速离线探索 | APE 思路（或直接让 LLM 自举+人工挑） | 2024 后停更，宜借方法不宜引工程 |

判定要点：先确认你有**可自动计算的指标**（没有指标一切优化器都无从下手）；再确认优化对象的**结构层级**（单条 prompt→搜索法；流水线→DSPy；含非文本自由度→TextGrad/AdalFlow）；最后把 promptfoo 之类门禁放进去兜底——优化器负责变好，评测器负责不变坏。

## 4. 实验跟踪（track，9 行）

### 4.1 方法谱系

实验跟踪是工程系统而非论文驱动的子族（本族九仓无一以 arXiv 论文立身），谱系按"记录什么、记在哪、给谁看"演进。**第一代：单进程可视化回调**（2015-）。TensorBoard 随 TensorFlow 出生，自我定位始终是 "TensorFlow's Visualization Toolkit"（视图 desc 原文；`tensorboard/README.md:7` "interpret the visualizations TensorBoard provides" ✅）——它把训练进程的标量/图/直方图写到本地事件文件再可视化，**没有实验管理语义**（跨 run 对比、团队共享、参数搜索组织都要自己拼）。**第二代：托管平台+开源 SDK**（2017-）。W&B 以 SaaS 起家（`wandb/README.md:77` 自述 "experiment tracking and data versioning inside existing projects" ✅，服务端闭源）；Neptune、Comet 同期走多租户云。**第三代：开源标准件**（2018-）。MLflow 立志做 ML 的 "Linux"——tracking/project/model 三大件成为事实词汇表，如今自述已是 "The Open Source AI Engineering Platform for Agents, LLMs & Models"（`mlflow/README.md:6` ✅），把 LLM tracing、evaluation、prompt management、prompt optimization、AI Gateway 全部收进 README 首屏（`mlflow/README.md:13-14` ✅），代码层 `mlflow/genai/` 目录（agent_server/evaluation/datasets 等，目录实测 ✅）昭示转型不止是文案。**第四代：开源跟踪的再分化**（2020-）。Aim 主打开源自托管+大 run 数（`aim/README.md:111` "self-hosted ML experiment tracking tool designed to handle 10,000s of training runs" ✅）；ClearML 从 allegroai 改名并扩张为 "Experiment Manager, MLOps/LLMOps and Data-Management"（`clearml/README.md:8` ✅，含 agent 编排与流水线）；SwanLab 是中国团队的训练分析平台，中英日俄四语 README（`SwanLab/README.md:9-10` "面向模型训练团队，与50+主流框架集成" ✅），对 verl/LLaMA-Factory/ms-swift 等国产训练栈的集成是其差异化；DVCLive 反其道行之——不建平台，把指标写成普通文件交 Git/DVC 管理（`dvclive/README.md:13` "logging machine learning metrics...in simple file formats, which is fully compatible with DVC" ✅）；Neptune 则把仓库停在 2.x client（`neptune-client/README.md:17-19` "This is the Python client for Neptune app version 2.x. For the new Neptune client, go to neptune-client-scale" ✅）——仓库 archived=1 但产品活着，新客户端另起仓库，是"仓库死亡≠产品死亡"的教科书案例。

LLM 时代的主线变化是**记录粒度从 run 下沉到 trace/call**：传统跟踪记"一次训练的指标曲线"，LLM 工程要记"一次调用的完整 prompt/response/成本/延迟链"。这催生了与 mon 子家族的合流——MLflow 自己长出 tracing，而 Langfuse/Phoenix/Opik 以独立平台形态存在（§6 详述）。本族与 mon 的分界因此不是技术而是重心：track 重在**训练实验的纵向对比**，mon 重在**生产调用的横向观测**。

### 4.2 工具横评

| 工具 | 形态 | 许可 | 维护 | 本地 | 知识源 |
|---|---|---|---|---|---|
| MLflow | 开源全栈（tracking+registry+genai） | Apache-2.0 | 极活跃（2026-11-27，★29k） | symlink | EXISTS |
| W&B | SaaS+开源 SDK（服务端闭源） | MIT(SDK) | 极活跃（2026-11-26） | clone | EXISTS |
| TensorBoard | 本地可视化工具包 | Apache-2.0 | 活跃（2026-11-25） | clone | TRUE_100 |
| Aim | 开源自托管跟踪 | Apache-2.0 | 活跃（2026-11-07） | clone | TRUE_100 |
| ClearML | 开源实验管理+编排全家桶 | Apache-2.0 | 活跃（2026-11-26；org 从 allegroai 改名 ✅视图） | symlink | TRUE_100（有图谱） |
| SwanLab | 开源训练分析（云/自托管） | Apache-2.0 | 极活跃（2026-11-27） | clone | REPO_DOCS |
| DVCLive | 轻量记录库（文件+Git/DVC） | Apache-2.0 | 活跃（2026-11-23；iterative→treeverse ✅视图） | clone | REPO_DOCS |
| Neptune | SaaS client（本仓=2.x 旧客户端） | Apache-2.0 | **仓库归档**（2026-03-17，产品转 neptune-client-scale） | clone | REPO_DOCS |
| Comet | SaaS | — | commercial skip；开源线 Opik 在 §6 | none | NONE |

横评要点：**①存储模型决定主权**。MLflow/Aim/DVCLive 数据在自己手里（SQL 库/本地/Git），W&B/Neptune/Comet 数据在别人云上（可导出但迁移痛）；ClearML 两栖（开源 server 可自建，但全功能要付企业版）。**②LLM 覆盖度**。MLflow 已把 tracing/evals/prompt 管理并入主线（`README.md:13-14` ✅），W&B 有 Weave 子产品线、SwanLab 面向 LLM 训练框架集成——传统跟踪平台都在向 mon 靠拢；TensorBoard/DVCLive/Neptune 基本停在经典 ML 训练侧。**③团队协作与权限**是 SaaS 派的护城河，也是自托管派的痛点（MLflow 的 workspace 概念、SwanLab 的组织功能都在补）。**④成本**：DVCLive 最便宜（零基础设施，Git 即平台），W&B 按用量计费在规模化实验下费用可观（⚡行业常识，无单一来源）。

### 4.3 批判

**批判一：TensorBoard 不该被当成"实验跟踪平台"对齐比较。**按任务书要求"是否算跟踪平台要按仓自述判"——它自述是可视化工具包：无实验元数据管理、无参数搜索组织、无团队层。把它与 MLflow/W&B 放一张对比表并打分是类别错误；它的正确对照组是 Aim 的 UI 或 mlflow ui，而非整个平台。**批判二：跟踪的沉没成本陷阱。**实验记录的价值密度极低（99% 的 run 永远不会被再看），但平台会无差别收费/占存储；实践中真正被回看的只有"基线+最优+失败代表"三类 run，这使轻量方案（DVCLive+Git）与重量平台（W&B）的差距远小于宣传。**批判三：格式锁定与导出阉割。**各家 run/artifact 格式互不兼容（MLflow 的 SQL schema、Aim 的自研存储、W&B 的 API），跨平台迁移没有官方路径——选型的真实约束不是功能表而是"三年后数据还在不在、能不能带走"。**负结果/反例视角：Neptune 仓库的 archived=1 展示了 SaaS 派仓库的真实角色**——client 仓只是产品的一个端口，产品迭代可以整体换仓（neptune-client-scale）而不通知 GitHub watcher；对依赖"仓库活跃度"做选型的人这是实证警报：**看产品公告，别只看 git log**。ClearML 的 org 改名（allegroai→clearml，✅视图 note：本机另一份旧 slug 克隆为转移前遗留）同理提示供应链身份会漂移。

### 4.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 全生命周期开源底座（训练+注册+LLM tracing） | **MLflow** | 三大件事实标准+genai 主线转型（`README.md:6`） |
| 团队协作优先、预算可接受 | **W&B**（或 SwanLab 云版） | SaaS 体验最成熟；国产栈集成选 SwanLab |
| 只想本地看曲线、零平台 | **TensorBoard**（回调）/ **DVCLive**（+Git） | 自述即工具包（`tensorboard/README.md:7`）；DVCLive 零基础设施 |
| 海量 run 的自托管对比分析 | **Aim** | 明示 10,000s of runs（`README.md:111`） |
| 想要跟踪+编排+数据管理一体化 | **ClearML** | 全家桶定位（`README.md:8`） |
| 国产训练栈（verl/LLaMA-Factory/ms-swift） | **SwanLab** | 50+ 框架集成、中文文档（`README.md:10`） |

一句话判定：**个人/研究**→DVCLive 或 TensorBoard（成本零）；**小团队开源**→MLflow 或 Aim；**跨团队协作**→W&B/SwanLab；**已有 ClearML/K8s 资产**→ClearML。Neptune 本仓不再作为新选项。

## 5. 数据版本（data，7 行）

### 5.1 方法谱系

数据版本没有中心论文，只有一个中心思想：**把 Git 的内容寻址+分支合并语义外推到不同粒度的数据资产**。按粒度分三层，恰好对应三种工具形态。**第一层：文件/工件级**。Git LFS（2015，`git-lfs/README.md:8-9` "command line extension and specification for managing large files with Git" ✅）解决 Git 存大文件的仓库膨胀，但只版本化指针+对象，不理解数据语义；DVC（2017-）在其上加了一层"数据集即文件+pipeline 即代码"（`dvc/README.rst:20` "Data Version Control or DVC is a command line tool and VS Code Extension to help you develop reproducible machine learning projects" ✅，`:28` "Track experiments in your local Git repo (no servers needed)" ✅）——注意 DVC 仓库用的是 README.rst 而非 .md（实测 ✅）。两者都属 iterative→treeverse 系（2024-2025 改名潮，✅视图 note：dvc/dvclive/lakeFS 三仓同属）。**第二层：湖仓对象级**。lakeFS 把对象存储整体变成 Git 仓库（`lakeFS/README.md:19-21` "lakeFS is Data Version Control (Git for Data)...transforms your object storage into a Git-like repository" ✅），commit/branch/merge 作用于 S3 上的数据湖；Pachyderm 更早走 pipeline-first 路线，版本化的对象叠加血缘追踪（`pachyderm/README.md:12,15` "data versioning and data lineage tracking...the ultimate CI/CD engine for data" ✅）；Nessie 则再抽象一层：不版本化文件而版本化**目录视图**（"Transactional Catalog for Data Lakes with Git-like semantics"，`nessie/README.md:3` ✅），让 Iceberg 表的 schema/branch 演进可事务化——这是"数据集版本"与"表版本"之间的桥。**第三层：表/数据库级**。Dolt 干脆说自己是 Git for Data **数据库**：SQL 数据库但可 fork/clone/branch/merge（`dolt/README.md:3-8` "Dolt is Git for Data!...a SQL database that you can fork, clone, branch, merge" ✅），cell 级 diff；MatrixOne 也宣称 Git-for-Data（`matrixone/README.md:72` "Git for Data - The Game Changer" ✅），但其机制是 HTAP 数据库的多租 instant clone（`README.md:70` HTAP+HSTAP 引擎自述 ✅），语义与前两者不同。

三层的本质区别是**合并单元**：文件层合并的是"路径→哈希"，湖仓层合并的是"分支快照+血缘"，表层层合并的是"行/单元格"。选错层的典型症状：用 DVC 管理数万分区表（Git 索引爆炸）、用 lakeFS 管理 CSV 工件（杀鸡用牛刀）、用 Dolt 当 ML 工件库（没有对象存储容量弹性）。

### 5.2 工具横评

| 工具 | 层 | 机制 | 许可 | 维护 | 本地 | 知识源 |
|---|---|---|---|---|---|---|
| DVC | 文件/工件 | Git+远端对象存储；pipeline 再现 | Apache-2.0 | 活跃（2026-11-24） | clone | EXISTS |
| Git LFS | 文件 | Git 扩展+指针协议 | ⚠️视图 none | 活跃（2026-11-23） | clone | TRUE_100 |
| lakeFS | 湖仓对象 | 对象存储上的 Git 语义 | ⚠️**source-available**（`README.md:21` ✅） | 活跃（2026-11-26） | clone | REPO_DOCS |
| Pachyderm | 湖仓+管道 | 版本化 pipeline+lineage | Apache-2.0 | **停滞**（末推 2025-02-03） | clone | TRUE_100 |
| Nessie | 目录/表目录 | 湖仓目录事务分支 | Apache-2.0 | 活跃（2026-11-27） | clone | TRUE_100 |
| Dolt | 表/数据库 | cell 级版本 SQL 数据库 | Apache-2.0 | 极活跃（2026-11-25，★25k 本族最大） | clone | EXISTS |
| MatrixOne | 数据库 | HTAP+instant clone（自述 Git-for-Data） | Apache-2.0 | 活跃（2026-11-27） | clone | TRUE_100 |

技术对比：**①与 Git 的耦合度**——DVC/Git LFS 离开 Git 不能用；lakeFS/Pachyderm/Nessie 自带服务端（Git 只是隐喻）；Dolt 把 Git 语义内嵌进 SQL 引擎（`dolt add/commit` 是 SQL 客户端命令）。**②CI/CD 能力**——Pachyderm 的 pipeline 引擎与 lakeFS 的 hooks 最完整；DVC 的 `dvc repro` 是单机级。**③查询引擎兼容**——Nessie 对 Iceberg/Spark/Trino/Flink 的目录集成是独门（`README.md:3` "Transactional Catalog" ✅）；Dolt 兼容 MySQL 协议（`dolt/README.md:8` ✅）；MatrixOne 主打一体化（OLTP+OLAP+全文+向量，`README.md:70,101` ✅）。**④语义血缘**——只有 Pachyderm 把 lineage 作为一等公民（`README.md:15` ✅），这是"数据版本"与"特征/血缘管理"的交叠处（视图 data 族未单列血缘类，属原清单口径，见勘误）。

### 5.3 批判

**批判一：'Git for Data' 是营销伞，语义互不兼容。**lakeFS 的 merge 是对象快照合并，Dolt 的 merge 是 cell 级三方合并，MatrixOne 的 "Git for Data" 只是秒级 clone（`matrixone/README.md:72,82` ✅）——把三者当同义词选型会直接翻车。**批判二：开源许可反转的前车之鉴。**lakeFS README 现自述 "source-available tool"（`README.md:21` ✅）——从 Apache-2.0 转向源码可得+商业条款后，GitHub license 探测失效（视图 license=none 正是此因），用户若不看许可文本就会误判可商用性；这是"数据基础设施依赖必须盯许可变更"的实证案例。**批判三：版本化 ≠ 可复现。**DVC 能保证数据版本一致，但特征工程代码、随机种子、环境三者任一漂移都让"同数据不同结果"；把复现性全托付给数据版本工具是常见误配。**失败模式：Pachyderm 的停滞信号**——末次推送 2025-02-03（✅视图），一个曾与 lakeFS 并称的 K8s 原生数据版本系统近乎停摆，说明该层市场可能容不下太多玩家；存量用户被锁在无维护的 pipeline 定义里（CRD 资产难迁移）。**反例视角：Git LFS 的"版本化"最弱但用户最多**（★14.6k）——多数团队实际只需要"大文件别把仓库撑爆"，不需要分支合并语义；这反过来证明"数据版本"作为需求常被高估，工件可追溯（LFS）+实验记录（track 族）已覆盖八成场景（⚡经验判断）。

### 5.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| ML 工件+pipeline 再现（单机/小队） | **DVC** | 无服务端、Git 原生（`README.rst:28`） |
| 数据湖上的分支/回滚/隔离实验 | **lakeFS** | 对象存储级 Git 语义（`README.md:19`）；注意 source-available 许可 |
| Iceberg 表的 schema/分支演进 | **Nessie** | 目录事务是独门（`README.md:3`） |
| 数据本身需要 SQL 级协作（diff/merge/审计） | **Dolt** | cell 级版本数据库（`README.md:5`） |
| 大文件随代码走、无合并需求 | **Git LFS** | 语义最弱成本最低（`README.md:8`） |
| 数据+训练管线一体化的 K8s 编排 | 谨慎：Pachyderm 停滞；可评估 lakeFS hooks/外部编排 | 末推 2025-02 ✅ |

判定主线：先问**合并单元是什么**（文件？快照？目录？行？），再问**服务端在哪**（Git？自建？SaaS？），最后问**许可**（lakeFS 教训）。MatrixOne 不建议按"数据版本"选型——它是数据库，clone 叙事只是卖点之一（勘误 #5）。

## 6. LLM 可观测与监控（mon，11 行）

### 6.1 方法谱系

mon 子族是 LLM 时代新长出来的层：**对每一次 AI 调用与每一个 agent 做 trace、评估、成本核算与提示管理**。它的谱系有两个来源。来源一：传统 APM/可观测（OpenTelemetry）下沉到 GenAI——OpenLLMetry 自述 "a set of extensions built on top of OpenTelemetry that gives you complete observability over your LLM application"（`openllmetry/README.md:54` ✅），且其语义约定已被收编进 OpenTelemetry 官方社区项目（`openllmetry/README.md:50` "Our semantic conventions are now part of OpenTelemetry!" ✅）——这把"trace 什么字段"变成了公共语言；Langfuse 同样 "Built on OpenTelemetry"（`langfuse/README.md:77` ✅），Phoenix 走姊妹项目 OpenInference 规范（`phoenix/README.md:53` ✅）。来源二：ML 生产监控/数据质量上移到 LLM——Evidently 自述 "evaluate, test and monitor ML and LLM-powered systems"（`evidently/README.md:3` ✅），whylogs 做数据画像（"The open standard for data logging"，`whylogs/README.md:5` ✅），Deepchecks 做持续验证（"Continuous Validation for AI & ML: Testing, CI & Monitoring"，`deepchecks/README.md:31` ✅）。两者在"生产数据漂移/质量门禁"处汇合。

功能上这一层已收敛为四件套：**trace（调用链）→ evals（在线/离线评估，含 LLM-as-judge）→ prompt/skill 版本管理 → 成本与用量**。Langfuse 的功能清单是标准样板：观测/提示管理/技能管理（beta，给 agent 的 SKILL.md 做版本与标签，`langfuse/README.md:81` ✅）/评估（`langfuse/README.md:77-83` ✅）；Phoenix 同构（tracing/evaluation/datasets/experiments/playground/prompt management 六件，`phoenix/README.md:44-51` ✅）。产业侧的整合证据：**Langfuse 自 2026 年 1 月起并入 ClickHouse**（`langfuse/README.md:70` "Since January 2026 we're part of ClickHouse" ✅）——观测平台与列式存储厂商的合并，说明 trace 数据的量级已成为平台的第一性问题；Comet（商业跟踪派）则开源了 Opik 打 LLM 侧（`opik/README.md:16` "the open-source LLM observability and evaluation platform...Built by Comet. Apache-2.0 licensed" ✅）；Helicone 从"一行代码代理"扩展为 "AI Gateway & LLM Observability Platform"（`helicone/README.md:25` ✅），网关与观测合流。商业对照组（LangSmith/Fiddler/WhyLabs，本视图 commercial skip）正是这四件套的闭源对位，其开源芯分别是 LangChain 生态外挂、无、whylogs。

### 6.2 工具横评

| 工具 | 定位 | 技术基座 | 许可 | 维护 | 本地 | 知识源 |
|---|---|---|---|---|---|---|
| Langfuse | 全功能 AI 工程平台 | OTel；自托管/云 | ⚠️core 开源+ee/ 商业（LICENSE:1 ClickHouse 版权头+ee/ 目录单独许可 ✅实测） | 极活跃（2026-11-27，★37.9k） | symlink | EXISTS |
| Arize Phoenix | 观测+实验+评估 notebook 化 | OTel/OpenInference | ⚠️视图 none | 极活跃（2026-11-27） | symlink | EXISTS |
| Opik | LLM 观测/评估（Comet 出品） | 自有 SDK+OTel 兼容 | Apache-2.0 | 极活跃（2026-11-27，★23.5k） | symlink | EXISTS |
| Helicone | AI 网关+观测代理 | 代理层 | Apache-2.0 | 活跃（2026-11-26） | clone | TRUE_100 |
| OpenLLMetry | OTel 埋点 SDK 族 | 纯 OTel instrumentation | Apache-2.0 | 活跃（2026-11-26） | clone | TRUE_100 |
| Evidently | ML/LLM 数据与模型观测框架 | Python 库+报告 | Apache-2.0 | 活跃（2026-09-29） | clone | TRUE_100 |
| whylogs | 数据画像/质量 logging | Python 库 | Apache-2.0 | **缓慢**（末推 2025-01-10） | clone | TRUE_100 |
| Deepchecks | 数据/模型持续验证测试 | Python 库 | ⚠️视图 none | 缓慢（末推 2025-12-28） | clone | TRUE_100 |
| LangSmith / Fiddler / WhyLabs | 商业平台 | — | commercial skip | — | none | NONE |

横评三轴：**①接入方式**——OpenLLMetry/Helicone 最轻（SDK 自动埋点/代理一行代码），Langfuse/Opik/Phoenix 居中（SDK+装饰器+集成包，Phoenix 对 OpenAI Agents SDK、Claude Agent SDK、LangGraph、DSPy 等有官方集成清单 `phoenix/README.md:53` ✅），Evidently/whylogs/Deepchecks 是库（写进管线，不做平台）。**②后端自由度**——OpenLLMetry 输出标准 OTel，可接 Datadog/Honeycomb 等既有栈（`openllmetry/README.md:54-55` ✅，这是它对比所有自建后端平台的差异化）；Langfuse/Opik 自带后端（自托管或云）；Phoenix 双模（notebook 本地/Docker/云，`phoenix/README.md:55,65` ✅）。**③评估深度**——三家平台都带 LLM-as-judge 与数据集/实验管理（Langfuse `README.md:83` ✅；Phoenix `README.md:47-49` ✅）；Evidently 走指标报表路线（100+ 指标 ✅视图 desc），whylogs 走轻量可合并画像（"efficient, customizable, and mergeable"，`whylogs/README.md:96` ✅，隐私敏感场景可只传 sketch）。

### 6.3 批判

**批判一：观测平台的功能趋同与重复建设。**Langfuse/Phoenix/Opik 的功能矩阵已高度重叠（trace+evals+prompt 管理+数据集+playground），差异化只剩部署形态与生态绑定；对用户这意味着**迁移成本被人为抬高**（各家 trace schema、prompt 版本格式、数据集格式互不兼容），选型实质是在选生态（LangChain 系→Langfuse/LangSmith、Arize 系→Phoenix、Comet 系→Opik）。**批判二：LLM-as-judge 在线化的可靠性赤字。**观测平台把 LLM 评估内嵌进生产 loop（自动打分、告警），但 judge 本身的偏差（位置偏差、长度偏好、自我偏好——偏差细目归 03 卡）在生产环境被放大为系统性误报/漏报；正确用法是 judge 分数做排序与粗筛而非硬门禁，但平台 UI 的"分数曲线"天然诱导后者。**批判三：开源≠可白嫖的自托管。**Langfuse 自托管需要 ClickHouse+Postgres+S3 全家（ee/ 目录商业许可 `LICENSE:1` 起双轨 ✅），小团队运维成本可能高于云订阅；"core 开源+企业闭源"结构下，社区版与企业版功能边界会随版本移动（⚡商业模式常识）。**失败模式：数据质量线的老化。**whylogs 末推停在 2025-01-10、Deepchecks 停在 2025-12-28（✅视图）——LLM 观测的热钱流向 trace 平台，经典数据质量监控的 OSS 投入在退潮，企业场景反而被 WhyLabs/Fiddler 商业版吸收；选择这两库的组织实际上选了一个冻结的基线。**反例视角：OpenLLMetry 证明"不建平台"也能成标准**——它只做埋点不做后端，反而因可接任意 OTel 后端而成为各平台的公共依赖；这与 track 族"平台锁定"批判互为镜像：**观测的护城河在后端存储与分析，不在埋点 SDK**。

### 6.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 全功能自托管/云平台，agent+prompt+evals 一体 | **Langfuse** | 四件套最全+skill 管理先行（`README.md:81`）；注意 ee/ 商业目录 |
| 已有 Datadog/Honeycomb 等观测栈 | **OpenLLMetry** | 标准 OTel 输出，不换后端（`README.md:54`） |
| 研究态/notebook 内调试+评估 | **Phoenix** | 双模部署+OpenInference（`README.md:55`） |
| 网关路由与观测一起要 | **Helicone**（或 Langfuse AI Gateway） | 代理一行接入（`helicone/README.md:25`） |
| 数据漂移/质量报表进 CI | **Evidently** | 100+ 指标、报告即工件（`README.md:3`） |
| 隐私敏感的分布式数据画像 | **whylogs**（接受慢维护） | 可合并 sketch（`README.md:96`） |

一句话：**没有观测栈**→Langfuse 或 Opik（平台化最快）；**已有观测栈**→OpenLLMetry 埋点直连；**预算极小**→Phoenix notebook 模式或 Helicone 免费档；**关心的是数据而非调用**→Evidently/whylogs/Deepchecks 三选一（前两者活跃度更高）。

## 7. 合成数据（syn，8 行）

### 7.1 方法谱系

合成数据子族的方法主线是"**指令/对话数据从哪来**"的四级演进。**第一级：自举（2022-2023）**。Self-Instruct（✅ arXiv:2212.10560，"Self-Instruct: Aligning Language Models with Self-Generated Instructions"，Wang, Yizhong，2022）让预训练模型自己生成"任务指令+输入+输出"再过滤回训（`self-instruct/README.md:3` "a method for aligning pretrained language models with instructions" ✅）——它是整个子族的方法论原点。**第二级：进化（2023）**。Evol-Instruct/WizardLM（✅ arXiv:2304.12244，"WizardLM: Empowering large pre-trained language models to follow complex instructions"，Xu, Can，2023）把指令当可进化对象，用深度/广度演化算子逐步加难（仓名是 WizardLM，`WizardLM/README.md:1` ✅，同仓还有 WizardCoder 2306.08568 与 WizardMath 2308.09583 两条进化支线，`README.md:8` ✅）。**第三级：规模化对话与零种子（2023-2024）**。UltraChat（✅ arXiv:2305.14233，"Enhancing Chat Language Models by Scaling High-quality Instructional Conversations"，Ding, Ning，2023——注意论文标题与仓名自述 "Large-scale, Informative, and Diverse Multi-round Chat Data"（`UltraChat/README.md:9` ✅）措辞不同，引用以论文标题为准）用两模型互聊生成 140 万+ 多轮对话；Magpie（✅ arXiv:2406.08464，"Magpie: Alignment Data Synthesis from Scratch by Prompting Aligned LLMs with Nothing"，Xu, Zhangchen，ICLR 2025）发现对齐模型只需喂**预查询模板**即可自采样出高质量"用户问题+回答"，完全不需要种子问题或提示工程（`magpie/README.md:7` "doesn't rely on prompt engineering or seed questions...uses the prompt template of an aligned LLM to generate both the user query and an LLM response" ✅）。**第四级：角色驱动规模化（2024-）**。PersonaHub（✅ arXiv:2406.20094，"Scaling Synthetic Data Creation with 1,000,000,000 Personas"，Ge, Tao，2024）以十亿级人格视角驱动多样化合成（视图行为 HF 数据集发布，kind=hf、许可 **CC-BY-NC-SA-4.0** ✅，无 GitHub 仓）。

与方法线并行的是**平台化线**：distilabel 把上述论文配方做成可复用流水线——"framework for synthetic data and AI feedback...based on verified research papers"（`distilabel/README.md:34` ✅，`:41` 强调 programmatic approach 与 scalable pipelines ✅；其归类勘误见 01b 卡与本卡 §9：名字带 distil 但不做蒸馏）；Data-Juicer（✅ arXiv:2309.02033，"Data-Juicer: A One-Stop Data Processing System for Large Language Models"，Chen, Daoyuan，2023）把数据处理当"可组合基础设施"（`data-juicer/README.md:22` "treats data processing as composable infrastructure" ✅），已被阿里云 PAI 产品化集成（`README.md:26` ✅）；NeMo Curator 走 GPU 加速清洗路线（`Curator/README.md:14` "repeatable, GPU-accelerated pipelines that load, filter, deduplicate, and transform large text, image, video, and audio datasets" ✅）。方法线造数、平台线洗数，二者构成合成数据的完整工厂。

### 7.2 工具横评

| 工具 | 角色 | 许可 | 维护 | 本地 | 知识源 |
|---|---|---|---|---|---|
| distilabel | 论文配方流水线（生成+AI 反馈） | Apache-2.0 | 活跃（2026-11-23） | clone | TRUE_100 |
| Magpie | 零种子对齐数据生成（含数据集发布） | MIT（代码）/ **CC-BY-NC 4.0（数据）**（`magpie/README.md:5` 双徽章 ✅） | 停推（2025-03-17，论文工程使命完成） | clone | TRUE_100 |
| Self-Instruct | 方法原型+数据 | Apache-2.0 | 停更（2023-03-27） | clone | TRUE_100 |
| WizardLM/Evol-Instruct | 指令进化+模型发布 | ⚠️视图 none | 缓慢（2025-06-07） | clone | REPO_DOCS |
| Data-Juicer | 数据处理系统（清洗/合成/分析） | Apache-2.0 | 极活跃（2026-11-27；org 从 modelscope 改名 datajuicer ✅视图） | clone | TRUE_100 |
| NeMo Curator | GPU 规模清洗治理 | Apache-2.0 | 活跃（2026-11-26；also=NVIDIA/nemo-curator ✅视图） | clone | REPO_DOCS |
| Persona Hub | 论文数据集发布（HF） | **CC-BY-NC-SA-4.0** | 数据集行（2025-09-26 更新） | none | NONE |
| UltraChat | 多轮对话数据+模型 | MIT | 停更（2024-03-13） | symlink | REPO_DOCS |

技术对比：**①种子依赖轴**——Self-Instruct 要 175 个种子任务、Evol-Instruct 要初始指令、Magpie 零种子（`magpie/README.md:7` ✅）、PersonaHub 换种子为"人格"，越往后人因越少、模型自采样占比越高；**②产物形态轴**——Self-Instruct/WizardLM/UltraChat/Magpie/PersonaHub 产**数据集（多为 HF 发布）**，distilabel/Data-Juicer/Curator 产**可复跑的加工代码**，前者引用多、后者工程价值高；**③规模与算力轴**——Curator 明示多节点 Ray 集群（`Curator/README.md:14` ✅）、Data-Juicer 有分布式配置、其余是单机研究代码。**同名异物甄别（必答）**：本卡 Magpie 行=magpie-align/Magpie，README 首段即合成数据论文（ICLR 2025，`README.md:7` ✅）；"本机 Agent 调度台 Magpie"是另一个仓（不在本视图 56 行内，06 卡网关/调度域处理）——两者除名字外无关联，A 阶段已预警，本卡实证锁定。

### 7.3 批判

**批判一：递归自食的坍缩风险。**合成数据回训再合成（self-consuming loop）会导致分布尾部持续丢失、代际退化——这是合成数据最著名的系统性风险（⚡领域共识性担忧，本卡不引具体论文 ID 以守零容忍纪律；PersonaHub/Magpie 论文均在动机处讨论多样性正是对此的回应）。**批判二：许可污染比质量污染更难逆转。**Magpie 代码 MIT 但数据 CC-BY-NC-4.0（`README.md:5` ✅双徽章）、PersonaHub 数据集 CC-BY-NC-SA-4.0（✅视图）——把"开源方法"误当"开源数据"直接商用是合规事故；且 NC 数据训出的模型再蒸馏，下游传染性在多数法务口径下存疑。**批判三：合成数据的评测幻觉。**"合成数据达到/超越人工"的声明几乎都在**下游模型基准**上测，而基准本身可能已被合成数据污染（生成模型见过基准泄漏版本），Self-Instruct/Magpie 的对比实验都无法排除这种循环论证；正确姿势是引入生成模型训练截止后的新任务做 held-out（⚡方法论建议）。**批判四：多样性-质量跷跷板。**Evol-Instruct 的加难算子会生成语法破碎或无解指令（其论文的失败案例自陈）；Magpie 零种子省了人力但分布受限于单一教师模型的对齐面（论文用 Llama/Qwen/Gemma 多教师缓解，`magpie/README.md` News 列表实证多源发布 ✅）。**反例/负结果视角：方法仓的"死"是常态**——Self-Instruct（2023-03 停）、UltraChat（2024-03 停）、Magpie（2025-03 停）三个方法仓全部停更，说明本子族的复用单位是**数据集与方法论**而非代码库；工程投资应流向活跃的平台线（distilabel/Data-Juicer/Curator，2026-11 仍全活跃 ✅视图），研究引用则回溯方法仓。distilabel 的价值恰在于把死方法仓的配方固化为活流水线组件。

### 7.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 对齐/SFT 数据从零冷启动 | **Magpie 方案**（配方可经 distilabel 复现） | 零种子、ICLR 2025（`magpie/README.md:7`）；商用先核 CC-BY-NC |
| 提升指令复杂度分布 | **Evol-Instruct 思路** | 深度/广度算子；WizardLM 仓停更宜借法不宜引码 |
| 大规模清洗/去重/治理 | **NeMo Curator**（GPU）/ **Data-Juicer**（CPU 兼容+阿里生态） | `Curator/README.md:14`；`data-juicer/README.md:22` |
| 论文级配方可复现流水线（生成+评审） | **distilabel** | verified research papers 路线（`README.md:34`） |
| 多样性放大（人格驱动） | **PersonaHub 数据/方法** | 十亿人格（2406.20094）；注意 NC 许可 |
| 多轮对话语料 | **UltraChat**（存量使用） | 140 万+轮次，MIT 但已停更（2024-03） |

判定主线：先分**要数据还是要产线**——要数据：按"种子依赖度"从 Magpie（零）→Evol（低）→PersonaHub（人格）→Self-Instruct（种子集）挑配方，全部建议经 distilabel 复现并做许可审计；要产线：数据量 GB 级以下 Data-Juicer、TB 级 GPU 集群 Curator。任何合成数据入库前设**污染与许可两道门**（与 §6 Evidently 类质量门禁联动）。

## 8. 分词器互操作（tok，4 行）

### 8.1 方法谱系

分词器子族的方法根基是两篇 2015-2018 的子词论文：BPE（✅ arXiv:1508.07909，"Neural Machine Translation of Rare Words with Subword Units"，Sennrich, Rico，2015 arXiv，ACL 2016）把字节对压缩引入 NMT 词表学习；Unigram 语言模型（✅ arXiv:1804.10959，"Subword Regularization: Improving Neural Network Translation Models with Multiple Subword Candidates"，Kudo, Taku，2018 ACL——**勘误钉版：本 ID 常被误记为 SentencePiece demo 论文，实核标题是 Subword Regularization**；SentencePiece 的 EMNLP demo 论文无 arXiv 条目，本卡不引 ID）提供"多候选子词采样"与概率式 Unigram 分词，SentencePiece 仓是其实现在工程上的固化。今天的格局是**三实现鼎立**：google/sentencepiece 是语言无关的 C++ 训练/编解码器，自述 "a fast, lightweight, and unsupervised text tokenizer...where the vocabulary size is fixed prior to training"（`sentencepiece/README.md:14` ✅），设计上**保留空白信息**使编解码可逆（`README.md:73` 指出传统分词器丢弃 whitespace 导致解码歧义 ✅）、不依赖语言专属预分词器（`README.md:82` 点名 Moses/MeCab/KyTea，对中日泰等无空格语言关键 ✅）；huggingface/tokenizers 是 Rust 写的统一分词引擎，目标 "develop and maintain the industry's standard tokenization engine"（`tokenizers/README.md:16` ✅），以 `tokenizer.json` 单文件格式承载 BPE/Unigram/WordPiece 三算法与 normalizer/pretokenizer 全链，正在经历 **v1.0.0.rc.0 世代切换**（`README.md:18-21` ✅），其 `REQUIRED_FOR_V1.md` 记录了 rc0 把转换层 `tk-convert` 砍到只剩 "legacy `tokenizer.json` → canonical `tokenizer.json` upgrade"（`REQUIRED_FOR_V1.md:6-7` ✅）——格式升级本身成为 v1 的核心议题，足见交换格式在此生态的分量；openai/tiktoken 是 OpenAI 系 BPE 的 Rust 实现（`tiktoken/README.md:3` "a fast BPE tokeniser for use with OpenAI's models" ✅），词表以 rank 表+ `.tiktoken` 格式按模型分发。

三者的"谱系关系"：算法上 SentencePiece(Unigram/BPE) 与 HF tokenizers(Unigram/BPE/WordPiece) 覆盖面重叠，tiktoken 只做 BPE 但绑定 OpenAI 编码（cl100k/o200k 等）；工程上 HF tokenizers 的定位是**互操作枢纽**（transformers 生态的 fast tokenizer 内核），SentencePiece 是**训练器**（训出 `.model` 文件），tiktoken 是**消费端**（给定编码算 token）。

### 8.2 工具横评

| 工具 | 语言/形态 | 算法 | 许可 | 维护 | 本地 | 知识源 |
|---|---|---|---|---|---|---|
| sentencepiece | C++/Python/CLI | Unigram+BPE（语言无关） | Apache-2.0 | 活跃（2026-11-25，★12.2k） | clone | EXISTS |
| tokenizers | Rust+多语言绑定 | BPE+Unigram+WordPiece（tokenizer.json） | Apache-2.0 | 极活跃（2026-11-27；**v1.0.0.rc.0** `README.md:18` ✅） | symlink | EXISTS（有图谱） |
| tiktoken | Rust+Python | BPE（OpenAI 编码） | MIT | 活跃（2026-11-08，★19.7k） | symlink | EXISTS（有图谱） |
| BPE/WordPiece/ULM 实现 | generic 概念行 | — | — | — | none | NONE（skip_generic） |

互操作现状（必答⑥）：**①交换格式事实上是 `tokenizer.json`**——tokenizers 生态把词表+normalizer+pretokenizer+模型序列化为单 JSON，v1 的 tk-convert 专职做"legacy→canonical"的 tokenizer.json 自我升级（`REQUIRED_FOR_V1.md:5-6` ✅）；SentencePiece 的 `.model`（protobuf）与 tiktoken 的 rank 表 JSON 是各自私有格式。**②slow↔fast 转换不在本三仓内**：SentencePiece→HF 的转换脚本在 transformers 仓（`convert_slow_tokenizer.py`，本视图无此仓，如实说明）；tiktoken 仓内也无 HF 转换器，其 README 只在性能对比处提及 `tokenizers==0.13.2`/`transformers==4.24.0`（`tiktoken/README.md:33` ✅）。**③性能口径**：tiktoken 自述 "between 3-6x faster than a comparable open source tokeniser"，基准是 1GB 文本 GPT-2 词表、对 `GPT2TokenizerFast`（`tiktoken/README.md:27-31` ✅）——注意这是 2022 年版本对的陈旧基准（见批判）。**④BPE 对齐的语义层**：tiktoken 的 README 讲清 BPE 的可逆无损性质（`README.md:46-48` "reversible and lossless...convert tokens back into the original text" ✅），这是三实现互操作可行的算法前提——但工程对齐还差 normalizer/特殊 token/预分词正则三道坎（见批判）。

### 8.3 批判

**批判一：互操作=格式转换≠语义对齐。**同一段文本经 SentencePiece（保空白）与 tiktoken（GPT 系预分词正则）会得到**不同 token 序列与不同 token 数**；token 数对不上，成本核算、KV 预算、上下文窗口计算全部漂移——这是"分词器互操作"在生产里的头号坑，而三仓没有任何官方互操作层，转换散落在 transformers 等下游仓（§8.2 已实证三仓仓内无转换器）。**批判二：性能声明的时效性。**tiktoken 的 3-6x 基准钉死在 tokenizers 0.13.2/tiktoken 0.2.0（`README.md:33` ✅），对 2026 年的 tokenizers（v1.0 rc、自述"实现是每个预分词正则 CPU 最快" `README.md:135` ✅）不具可比性；引用该数字必须带版本限定。**批判三：v1.0 世代切换的迁移风险。**tokenizers rc0 "deliberately drops" 一批能力（`REQUIRED_FOR_V1.md:3` 原话，测试 544→373 ✅同文件），作者立场是"每个都是决定而非疏忽、都要以 pipeline 原生代码回归"——对依赖旧 API（config 层、TokenizerBuilder 等）的下游是真实破坏面；2026-11 起升级需按该文件逐项核对。**反例/负结果视角：分词器"统一"是伪需求的价格**。GPT 系（byte-level BPE）与 SentencePiece 系（Unigram+空白哨兵）是两套有理有据的设计哲学，强行统一（如早年 SentencePiece 支持者主张的"全行业 Unigram"）会牺牲各自的长处（BPE 的确定性 vs Unigram 的采样正则化）；真实且已发生的收敛不是算法统一而是**格式统一**（tokenizer.json 吸收两者），算法分歧被封装在格式之内——这是基础设施演进的常见路径（⚡分析性推断，证据链：tokenizers v1 的 tk-convert 定位 ✅）。**generic 行批判**：原清单"BPE/WordPiece/ULM 实现"是概念行非仓库，视图如实 skip_generic（✅），无内容可评。

### 8.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 从零训 tokenizer（多语/中日泰） | **sentencepiece** | 语言无关、无需预分词器（`README.md:82`） |
| transformers 生态推理/训练（fast 路径） | **tokenizers** | 事实交换格式+生态绑定（`README.md:16`）；v1 升级前锁版本 |
| OpenAI 系模型 token 计数/对齐 | **tiktoken** | 编码绑定 OpenAI 模型（`README.md:3`） |
| 跨栈成本核算（同文本跨模型比价） | 三者并用+**以各家编码实测计数** | 格式互转不保证 token 数一致（§8.3 批判一） |
| 复现旧论文分词 | 按论文指定的实现锁版本 | 各实现语义有差异（空白/normalizer） |

一句话：**训练侧**SentencePiece、**HF 生态**tokenizers、**OpenAI 侧**tiktoken；跨实现只做"格式转换+计数实测"，永远不要假设 token 数可对齐。

## 9. 与原清单的勘误

以下为内容级勘误（形式问题已由 `ERRATA-FORMAL.md`/`REPORT-A1-resolve.md` 处理，不重做）。"原清单写法"指原始清单/视图 desc 的表述。

1. **Hyperopt license=none → 实为 BSD-3-Clause**。原清单 license 列 none；核实：`hyperopt/pyproject.toml:6` `license = "BSD-3-Clause"`，`LICENSE.txt:4` "Copyright (c) 2013, James Bergstra"（✅2026-11-28 实测）。GitHub license 探测漏判。
2. **lakeFS license=none → 实为 source-available**。原清单 none；核实：`lakefs/README.md:21` 自述 "lakeFS is a **source-available** tool"（✅）——非 OSI 许可，探测失败合理，但应标"source-available"而非空值；这直接影响商用评估。
3. **Langfuse license=none → core 开源+ee/ 双轨**。核实：README 徽章 MIT（`langfuse/README.md:30`）而 `LICENSE:1` 版权头为 ClickHouse Inc. 2023-2026，`ee/`、`web/src/ee/` 等目录走 `ee/LICENSE` 单独许可（✅LICENSE 首段实测）。单值 license 列天然装不下这个结构。
4. **TensorBoard 归 track 偏宽**。原清单把它放"实验跟踪"；按任务书口径以仓自述判：它是 "TensorFlow's Visualization Toolkit"（视图 desc ✅），无实验管理语义（§4.3）。保留在 track 但建议标注"仅可视化"。
5. **MatrixOne 归 data 存疑**。原清单按 "Git-for-Data" 字面归入数据版本；核实：其自述为 HTAP 数据库+HSTAP 引擎（`matrixone/README.md:70`），Git-for-Data 指其 instant clone 能力（`README.md:72,82`）——是数据库多租克隆卖点而非数据版本控制语义。建议移到 06 卡数据基建设施或标"边缘归属"。
6. **Neptune "archived=1"易被误读为产品死亡**。核实：仓库归档仅指 2.x client，README 明示新客户端在 neptune-client-scale（`neptune-client/README.md:17-19` ✅）。仓库死≠产品死。
7. **Magpie 同名异物（必答⑤）——视图行判定正确**。视图行=magpie-align/Magpie=合成数据（ICLR 2025，`magpie/README.md:7` ✅）；"本机 Agent 调度台 Magpie"不在本视图，A 阶段预警的同名异物确认两个不同实体，本卡不做调度台评述（06 卡域）。
8. **promptfoo desc 过时**。视图 desc 仍说 "Used by OpenAI and Anthropic"；README 现文已升级为 "Promptfoo is now part of OpenAI"（`promptfoo/README.md:23` ✅，README 核实日 2026-11-28；并入具体日期 README 未标 ⚠️）。
9. **distilabel 双卡出现属预期**。01b 卡（distill 子族）与本卡（syn）各留一行：01b 已判"合成数据/反馈平台、非蒸馏"，本卡承接详评（§7）；原清单把它放蒸馏族是归类错，01b 勘误在前，本卡确认一致。
10. **UltraChat 名称与论文标题不一致**。仓名自述 "Large-scale, Informative, and Diverse Multi-round Chat Data"（`UltraChat/README.md:9`），论文实题 "Enhancing Chat Language Models by Scaling High-quality Instructional Conversations"（2305.14233 ✅）；引用文献时应以论文题为准。
11. **WizardLM 行名不副实**。视图 name=Evol-Instruct 但仓名/README 标题是 WizardLM（`WizardLM/README.md:1`），Evol-Instruct 是其方法名；且一条仓带三篇论文（WizardLM 2304.12244/WizardCoder 2306.08568/WizardMath 2308.09583，`README.md:8` ✅），引用时勿混。
12. **"BPE/WordPiece/ULM 实现"与五个 commercial 行（PromptPerfect/Comet/LangSmith/Fiddler/WhyLabs）= 无仓行**。前者是概念行（skip_generic）、后者商业 skip——6 行无本地仓属清单结构而非缺漏（另 PersonaHub 行为 HF 数据集、同样无本地仓，视图合计 7 行无本地）；Comet 的开源对位 Opik 在 mon 行单独存在，避免重复计入。
13. **arXiv ID 误记更正（自纠）**：1804.10959 常被（含本工人先验）误记为 SentencePiece demo 论文，实核为 Subword Regularization（Kudo, Taku）✅；SentencePiece demo 论文无 arXiv 条目，卡内已按无 ID 处理。

## 10. 开放问题与 2025–2026 趋势

1. **AutoML 全家桶退潮、HPO 收敛（✅ 本地证据链）**：NNI 归档（末推 2024-07-03 ✅视图）+ Katib 官方 DEPRECATED 迁 OptimizationJob/Kubeflow Trainer（`katib/README.md:17` ✅，README 更新时点未标 ⚠️）；⚡ 推断：LLM 训练的超参空间被 scaling-law 先验与开源配方（复用社区超参）压缩，通用 HPO 的增量需求变小，活力转向分布式执行（Ray Tune）与研究级 BO（BoTorch）。开放问题：OptimizationJob 早期阶段（README 称 alpha feature gate ✅）能否承接 Katib 存量，2027 年见分晓。
2. **提示优化与 agent 训练合流（✅ 证据 + ⚡ 判断）**：GEPA（2507.19457，2025-07，ICLR 2026 Oral ✅abs comments）标题即 "Reflective Prompt Evolution Can Outperform Reinforcement Learning"；AdalFlow 对比表已把 Agent Lightning（微软的框架无关 agent 训练器）列为同席（`AdalFlow/README.md:275` ✅）；⚡ prompt 优化正在变成 agent 优化的一个损失函数视图，2026 年该谱系会与 RL 微调线（A 族）直接竞争预算。
3. **观测平台整合潮（✅）**：Langfuse 2026-01 并入 ClickHouse（`langfuse/README.md:70` ✅带月份）；OTel GenAI 语义约定成为公共语言（OpenLLMetry 语义约定进 OTel 社区项目 `openllmetry/README.md:50` ✅；Langfuse "Built on OpenTelemetry" `README.md:77` ✅）；promptfoo 并入 OpenAI（`README.md:23` ✅）。⚡ 独立观测创业窗口关闭，剩余玩家要么靠存储（ClickHouse）要么靠模型厂（OpenAI）立足。
4. **传统跟踪平台全面 LLM 化（✅）**：MLflow 自述 "AI engineering platform for agents, LLMs, and ML models"（`mlflow/README.md:6` ✅）且 genai 目录进主线；track 与 mon 两子族在 tracing 上合流，界线从"产品形态"变成"使用重心"（§4.1）。
5. **合成数据：方法仓速朽、平台线长跑、许可成硬约束（✅）**：Self-Instruct/UltraChat/Magpie 三方法仓全停更（✅视图推送日期），而 distilabel/Data-Juicer/NeMo Curator 2026-11 仍全活跃（✅）；数据许可 NC 化（Magpie CC-BY-NC、PersonaHub CC-BY-NC-SA ✅）把"方法开源≠数据可用"变成合规必修课。开放问题：递归合成数据的代际坍缩在工业规模下是否可测可控（学术证据仍在积累，⚡）。
6. **分词器 v1.0 世代与格式收敛（✅）**：tokenizers v1.0.0.rc.0 以格式转换（tk-convert）为核心议题（`REQUIRED_FOR_V1.md:6` ✅）；⚡ BPE/Unigram 算法分歧被封装进 tokenizer.json 格式层，"统一"发生在格式而非算法层。开放问题：rc0 删减的 config 层能力回归节奏（该文件自称每项都要回来，时间未定 ⚠️）。
7. **迭代系改名潮（✅ 形式层已录）**：iterative→treeverse（dvc/dvclive/lakeFS 三仓）、allegroai→clearml、facebook/Ax+pytorch/botorch→meta 系、modelscope→datajuicer——2025-2026 ML 基础设施 org 身份大迁移，供应链管理（锁定 org+slug）成为工程卫生。

## 11. 引用清单

arXiv（全部 ✅ 一手核实 abs 页，核实日期 2026-11-28；原始响应在 `_raw/c/05/arxiv-<id>.html`）：

| arXiv ID | 标题 | 首作者 | 年 | 状态 |
|---|---|---|---|---|
| 1206.2944 | Practical Bayesian Optimization of Machine Learning Algorithms | Snoek, Jasper | 2012 | ✅ 11-28 |
| 1209.5111 | Making a Science of Model Search | Bergstra, J. | 2012 | ✅ 11-28 |
| 1603.06560 | Hyperband: A Novel Bandit-Based Approach to Hyperparameter Optimization | Li, Lisha | 2016 | ✅ 11-28 |
| 1711.09846 | Population Based Training of Neural Networks | Jaderberg, Max | 2017 | ✅ 11-28 |
| 1810.05934 | A System for Massively Parallel Hyperparameter Tuning | Li, Liam | 2018 | ✅ 11-28（MLSys 2020） |
| 1910.06403 | BoTorch: A Framework for Efficient Monte-Carlo Bayesian Optimization | Balandat, Maximilian | 2019 | ✅ 11-28 |
| 2003.06505 | AutoGluon-Tabular: Robust and Accurate AutoML for Structured Data | Erickson, Nick | 2020 | ✅ 11-28 |
| 2010.15980 | AutoPrompt: Eliciting Knowledge from Language Models with Automatically Generated Prompts | Shin, Taylor | 2020 | ✅ 11-28 |
| 2211.01910 | Large Language Models Are Human-Level Prompt Engineers | Zhou, Yongchao | 2022 | ✅ 11-28 |
| 2309.03409 | Large Language Models as Optimizers | Yang, Chengrun | 2023 | ✅ 11-28（ICLR 2024） |
| 2310.03714 | DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines | Khattab, Omar | 2023 | ✅ 11-28 |
| 2406.07496 | TextGrad: Automatic "Differentiation" via Text | Yuksekgonul, Mert | 2024 | ✅ 11-28 |
| 2406.11695 | Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs | Opsahl-Ong, Krista | 2024 | ✅ 11-28 |
| 2507.19457 | GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning | Agrawal, Lakshya A | 2025 | ✅ 11-28（ICLR 2026 Oral） |
| 2212.10560 | Self-Instruct: Aligning Language Models with Self-Generated Instructions | Wang, Yizhong | 2022 | ✅ 11-28 |
| 2304.12244 | WizardLM: Empowering large pre-trained language models to follow complex instructions | Xu, Can | 2023 | ✅ 11-28 |
| 2306.08568 | WizardCoder: Empowering Code Large Language Models with Evol-Instruct | Luo, Ziyang | 2023 | ✅ 11-28 |
| 2308.09583 | WizardMath: Empowering Mathematical Reasoning for Large Language Models via Reinforced Evol-Instruct | Luo, Haipeng | 2023 | ✅ 11-28 |
| 2305.14233 | Enhancing Chat Language Models by Scaling High-quality Instructional Conversations | Ding, Ning | 2023 | ✅ 11-28 |
| 2406.08464 | Magpie: Alignment Data Synthesis from Scratch by Prompting Aligned LLMs with Nothing | Xu, Zhangchen | 2024 | ✅ 11-28 |
| 2406.20094 | Scaling Synthetic Data Creation with 1,000,000,000 Personas | Ge, Tao | 2024 | ✅ 11-28 |
| 2309.02033 | Data-Juicer: A One-Stop Data Processing System for Large Language Models | Chen, Daoyuan | 2023 | ✅ 11-28 |
| 1508.07909 | Neural Machine Translation of Rare Words with Subword Units | Sennrich, Rico | 2015 | ✅ 11-28（ACL 2016） |
| 1804.10959 | Subword Regularization: Improving Neural Network Translation Models with Multiple Subword Candidates | Kudo, Taku | 2018 | ✅ 11-28 |

非 arXiv 权威源（URL 型，核实日期 2026-11-28）：

| 来源 | 内容 | 状态 |
|---|---|---|
| https://www.nature.com/articles/s41586-025-08661-4 | TextGrad Nature 论文（`textgrad/README.md:6,38-40` 徽章与 2025-03-19 更新公告 ✅仓内自证） | ✅（经仓内徽章+公告，未直抓 Nature 正文） |
| https://github.com/kubeflow/katib README | Katib DEPRECATED→OptimizationJob 公告（`README.md:17-28`） | ✅ |
| https://github.com/langfuse/langfuse README/LICENSE | ClickHouse 归属（2026-01）、ee/ 双许可 | ✅ |
| https://trainer.kubeflow.org/en/latest/user-guides/optimizationjob.html | OptimizationJob 文档（Katib README 所指迁移目标，`README.md:18`） | ⚠️ 未直抓（经 Katib README 转引） |
| Optuna KDD 2019 论文 / SMAC JMLR 论文 / MLflow/W&B/Phoenix 等系统 | 本族工程系统未在 arXiv 发表主文，卡内以仓自述+源码锚为据 | ✅（按仓证据处理，不虚构 ID） |

**未能核实清单**：①SMAC（2011 JMLR）与 SMAC3（2023 JMLR）的 JMLR 页面 URL 未直抓——卡内仅以仓自述（`SMAC3/README.md:1`）为据，未写具体卷期；②promptfoo 并入 OpenAI 的具体日期（README 无日期）；③Katib DEPRECATED 公告的落款时间；④Nature TextGrad 正文内容（仅用仓内徽章）；⑤Hutter 2011 SMAC 原始论文的规范引用（未写，避免凭记忆）。

## 12. 📌 下一步

**D 阶段 understand 候选仓（建议 3 个）**：
1. `stanfordnlp/dspy`——本族星标最大（39k★）且模块结构复杂（模块/优化器/编译器三层，GEPA/MIPRO 多算法并存），DeepWiki 仅 EXISTS 单元，图谱化对 prompt 优化子族的方法导航价值最高；Python 纯仓批数可控。
2. `langfuse/langfuse`——mon 族核心+OTel 架构+ee 双许可结构，TS/Py 混合仓的图谱价值在于埋点 SDK 与服务端的边界；已有本机 symlink。
3. `optuna/optuna`——HPO 三极中唯一纯 Python 核心仓，sampler×pruner 两轴的类层次（`optuna/pruners/__init__.py:3-10` 九剪枝器实测）适合做选型导航图谱；已有 讲透optuna DeepWiki 单元但无 understand 图谱。

**给主会话的待核实清单**：①JMLR SMAC3 论文页（补 §11 ⚠️）；②promptfoo→OpenAI 与 lakeFS 转 source-available 的公告日期（补勘误 2/8 的时效）；③OptimizationJob 的 alpha 状态进度（Katib 迁移承诺兑现度）；④PersonaHub 有无后续 GitHub 仓（当前仅 HF 数据集行）；⑤`"Agent 调度台" Magpie` 在 06 卡的确切 slug（本卡只锁定了"非本视图行"这一半）。

## 13. 〔图谱补核〕D 阶段源码级实证（2026-12-12 追加）

> 追加于 2026-12-12（主会话 glm-5.4）：D 阶段图谱单元的源码级实证回填，本节之前的原文未改。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引）；各条均为**静态读源码核实、未运行**。展开见总纲 `00-overview.md` §9.8；入口目录在 `work4ai/讲透宇宙/05-侦/讲透ModelOps/`。

- **DSPy（全链收官：1,054 节点／1,880 边，U:L22；2026-12-12 追加）**：§3（提示优化）线二的「模块化编程＋编译」在源码层是三段——签名（`dspy/signatures/signature.py:271` 的 `Signature`，元类把类式与串式写法归一）／模块（`dspy/predict/predict.py:42` 的 `Predict(Module, Parameter)`）／优化器（`dspy/teleprompt/teleprompt.py:6` 的 `Teleprompter`，`compile` 协议；包门面 `__all__` 15 项，`dspy/teleprompt/__init__.py:19-35`）。L163 表里的「Bootstrap/MIPRO/GEPA」在仓内各是一支：demo 基（BootstrapFewShot 及 RandomSearch／Optuna／KNN 变体）、指令基（COPRO／MIPROv2，提议器 `dspy/propose/` 只服务 MIPROv2）、权重基（BootstrapFinetune／GRPO）、元（BetterTogether／SIMBA／Ensemble／InferRules）。L171 的成本提醒在源码层的对应物：优化期采样靠 rollout_id＋temperature=1.0 绕缓存（四处），metric 必须可自动计算且按「直评返 float、优化器标注返 bool」双态实现（`dspy/evaluate/auto_evaluation.py:62`）。
- **DSPy 的坑**（U:L53）：Avatar 线断链（`dspy.TypedPredictor` 包内不存在）、GRPO 零导出、`fail_count or N` 的容忍次数小于字面、`dspy/teleprompt/bootstrap_finetune.py:179-180` 的 `pred_ind` 遮蔽、`dspy/teleprompt/bettertogether.py:494-496` 无 valset 时返回最新而非最优。
- 入口：`stanfordnlp_dspy/`（`onboarding/ONBOARDING.md` 八节＋`explain/` 12 篇）。§12 的候选 1 至此完成；候选 3（optuna）在 L 档队列里。
- **Optuna（全链收官：1,276 节点／2,359 边，U:L24；2026-12-12 追加）**：§2 hpo 枢纽的纯 Python 核心仓已完成 v5 现代化——7 项运行依赖、TPE 零 SciPy 依赖（内嵌 FreeBSD `s_erf.c`＋SciPy 截断正态）、GP 自研 PyTorch+SciPy 栈（`optuna/_gp/thread_limiting.py:23-65` 线程治理、`optuna/_gp/batched_lbfgsb.py:26-29` 可选 greenlet）、19 个集成模块全部退化为 `optuna_integration` 重定向壳（14 带弃用告警＋4 纯转发＋1 `lightgbm` 模块替换）。但源码层最重的认知反转：**`TPESampler` 现默认 `constant_liar=True`、单目标默认 `multivariate=True`**（`optuna/samplers/_tpe/sampler.py:345,414-429`）且 7 个超参弃用至 v6.0.0；**重要性评估默认换代 PED-ANOVA**（`optuna/importance/__init__.py:127-128`，自定义 `target` 强制按最小化处理，`_ped_anova/evaluator.py:203-210`）；**Alembic 降级三残缺**（`v3.0.0.c.py:191` 误引不存在的 `FloatTypeEnum` 必 AttributeError、`v3.2.0.a_.py:24-28` MySQL 不可 DROP INDEX、`v2.4.0.a.py:185-187` 空 pass）；**`optuna.terminator` 整模块 v4.9.0 弃用至 v6.0.0 移除**；`journal/_redis.py:63-69` 读缺号无限退避不超时、`_grpc/server.py:75-78` 不支持 JournalStorage（但 `optuna/testing/storages.py:41` 的 `STORAGE_MODES` 仍列 `grpc_journal_file`）（U:L55）。L163/L171 的 HPO 定位维持——**做超参优化仍以它为默认，但旧教程的 TPE 默认值、fANOVA 默认评估器、`RedisStorage`/`terminator` 均已不是现行口径**。
- 入口：`optuna_optuna/`（八节＋12 篇）。§12 的候选 3 至此完成。
