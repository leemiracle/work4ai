# fastai 源码 ONBOARDING（commit 46231bdc）

> 图谱：1125 节点 / 2501 边 / 15 层 / 16 步 tour（`.understand-anything/knowledge-graph.json`，fingerprints 234 文件基线）
> 本文档所有行号锚均对 46231bdc 源码核实过。

## 1. 项目定位：这不是"教程库"，是一套完整训练框架

fastai 是 fast.ai 课程配套的 PyTorch 上层框架（Apache-2.0），核心理念是**渐进式披露 API**：入门五行代码能跑 SOTA，深入后每一层都能拆开重组。四大支柱：

- **Learner**：把模型+数据+优化器+损失+指标+回调打包成一个训练循环对象（`fastai/learner.py:107`）；
- **DataBlock**：声明式数据装配 DSL（`fastai/data/block.py:79`）；
- **Callback 协议**：十余个训练事件钩子驱动一切扩展（`fastai/callback/core.py:49`）；
- **nbdev**：库源码正本在 `nbs/*.ipynb` 笔记本里，`fastai/` 包是导出产物——**读代码要两头对照**。

## 2. 源码布局：nbdev 双源结构（新人第一坑）

仓库 234 个被分析文件中，`fastai/` 包 77 个 .py，`nbs/` 下 80 个编号笔记本是**正本**：

| 编号段 | 内容 | 对应包内模块 |
|---|---|---|
| 00-06 | torch 互操作/层/损失/数据加载与变换 | torch_core, layers, losses, data.* |
| 07-29 | 视觉全线+优化器+callback 族+learner/metrics | vision.*, optimizer, callback.*, learner |
| 30-46 | 文本/表格/协同过滤 | text.*, tabular.*, collab |
| 50-99 | datablock 教程/医学/集成回调/huggingface/测试 | medical.*, callback.{wandb,tensorboard,...} |

CI 直接跑笔记本：`.github/workflows/main.yml` 的 `test-notebooks` step。`fastai/_modidx.py`（符号索引，最近一次 re-export 用 nbdev 3.3.21，见 git log）与 `fastai/_nbdev.py` 是导出胶水；`fastai/basics.py` 是对外门面——`from fastai.basics import *` 等价于导入 core+data+callback 核心+learner+metrics 全家。

## 3. 核心抽象一：Learner 训练循环

`Learner`（`fastai/learner.py:107`，全文 700 行）是全库心脏。fit 的执行链：

```
fit() L264 → _grab_cbs / create_opt L189 → _with_events('fit') L207
  → _do_epoch L255 → _do_epoch_train L246 / _do_epoch_validate L250
```

`_with_events` 把每段动作包在 `before_X/after_X` 事件里，异常时触发 `after_cancel_X`——回调的全部注入点由此而来。`ordered_cbs`（L180）按 `Callback.order` 排序收集钩子；`_end_cleanup`（L275）在每轮 fit 后清 `dl/xb/yb/pred/loss` 防内存泄漏。`predict`（L328）/`get_preds`（L291）/`validate`（L285）是推理侧三大入口。

优化器侧：`OptimWrapper`（`fastai/optimizer.py:459`）把 torch 原生优化器纳入 step/hypers 协议，`step`（L381 区域）支持超参按层展开（配合 `Learner.set_hyper`），这是 fit_one_cycle 能对不同层给不同学习率的底层机制。

## 4. 核心抽象二：数据管线三件套

- **`TfmdDL`**（`fastai/data/core.py:65`）：fastai 版 DataLoader，`after_item`/`after_batch` 两条变换流水线；多进程细节在 `fastai/data/load.py`；
- **`Datasets`**（`fastai/data/core.py:440`）+ `TfmdLists`（L341）：把 raw items 经管道变换为 (x,y) 数据集；
- **`DataBlock`**（`fastai/data/block.py:79`）：`get_items/splitter/get_y/getters` 声明式装配（L107-115 有 n_inp 校验逻辑），`.dataloaders()` 一步产出 `DataLoaders`（`fastai/data/core.py:197`，用 GetAttribute 委托到 train_dl）。

基础变换（ColReader/IndexSplitter/ToTensor 等）在 `fastai/data/transforms.py`；数据下载（untar_data/URLs）在 `fastai/data/external.py`。

## 5. 核心抽象三：Callback 体系

`Callback`（`fastai/callback/core.py:49`）继承 Stateful+GetAttr，`order/run/run_train/run_valid` 五个类属性控制执行（L51）；L62 的事件分发决定钩子是否被调用，`after_fit` 时重置 `run`（L66）。`TrainEvalCallback`（L81）order=-10 最先执行，负责切换 train/eval 模式。

按职能分三层读（详见图谱 L06/L07 层）：

- **训练控制**：schedule（`ParamScheduler` `callback/schedule.py:90`，`fit_one_cycle` L114，`lr_find` L293）、tracker（EarlyStopping/SaveModel）、progress、training；
- **数值技巧**：fp16 混合精度、mixup、hook（激活可视化）、rnn（语言模型串行状态）、channelslast、preds；
- **外部平台**：wandb/tensorboard/comet/captum/azureml（`callback/` 下同名文件），只依赖 `Callback` 协议，零核心侵入——这是框架扩展性的最佳范例。

指标：`AvgMetric`/`LossMetric`（`fastai/metrics.py:458`）以"值累积+批量加权平均"协议接入，与 progress 回调天然聚合。

## 6. 应用层：同一套抽象的四个化身

- **vision**：`PILImage` 类型系统（`vision/core.py`）；`ImageDataLoaders.from_folder`（`vision/data.py:114`）等工厂；`aug_transforms`（`vision/augment.py:1225`，全文 1255 行是最大单文件）基于 `RandTransform`（L26）做空间/光照随机增强；`vision_learner`（`vision/learner.py:220`，`cnn_learner` L302 是旧名别名）用 `cut` 切 backbone 接自定义 head；模型在 `vision/models/`——`XResNet`（`xresnet.py:28`，xresnet18-152 全家 L70-75）与 `DynamicUnet`（`unet.py:57`）；
- **text**：ULMFiT 路线。`TextBlock`+`LMDataLoader`（`text/data.py`）构造语料，`language_model_learner`（`text/learner.py:235`）/`text_classifier_learner`（L257）做两阶段微调，骨干 `AWDLSTM`（`text/models/awdlstm.py`）；
- **tabular**：`TabularPandas`（`tabular/core.py:199`）+ 预处理器 `Categorify`（L238）/`FillMissing`（L292）；`TabularModel`（`tabular/model.py:38`）= 嵌入拼接+BN+MLP；`tabular_learner`（`tabular/learner.py:32`）；
- **collab**：`EmbeddingDotBias`（`collab.py:41`），y_range sigmoid 技巧保收敛。

医学影像（`medical/imaging.py` 的 DICOM PILDicom）证明该抽象对任意模态可扩展。

## 7. 工程与测试

- **CI**：`.github/workflows/main.yml`（notebook 全量测试，GHA 缓存 pip）、`docs.yml`（quarto 文档站部署）、`rsync-tst.yml`；
- **分布式**：`DistributedDL`（`distributed.py:81`）包装 TfmdDL，`distrib`/`launch` 胶水（L192 `distrib_ctx`）兼容 torch.distributed 与 XLA；示例在 `nbs/examples/distrib.py`、`20b_tutorial.distributed.ipynb`；
- **测试设施**：`test_utils.py` 的 SyntheticDataset 等供笔记本自测（`nbs/97_test_utils.ipynb`）；
- **容器**：docker-compose 四服务（notebook/watcher/jekyll/fastai）支撑 docs 开发环境。

## 8. 新人上手路径与三个坑

**推荐顺序**（对应 tour T01→T16）：quick_start → torch_core（约定层）→ data/core → block → callback/core → learner → 任选一个应用层精读 → 迁移对照收尾。

三个坑：
1. **改 .py 不改 notebook 会被 nbdev 导出覆盖**——源正本在 `nbs/`，`fastai/` 是产物（本仓最后一次导出即 commit 46231bdc 的主题）；
2. **`@patch` 装饰器遍布全库**（fastai 自研的 torch_patch 机制）：看似类外的自由函数实际是给 torch 类型/Learner 注入的方法，图谱里表现为模块函数节点指向类的 related 边，读源码要顺着 `@patch` 装饰器归位；
3. **`encodes/decodes` 是类型分派方法**：`TypeDispatch` 按 Python 类型签名多态，类体外定义的 `encodes` 只在 `__init__` 里可见（tree-sitter 静态提取只见 `__init__`，API 面完整保留）——这是 fastai 独有的"函数式多态"风格，与常规 OOP 直觉相反。

```
一行总览：nbs/*.ipynb(源) --nbdev--> fastai/*.py(产物)
          Learner(心脏) × DataBlock(数据DSL) × Callback(事件协议) × 应用层四化身
```
