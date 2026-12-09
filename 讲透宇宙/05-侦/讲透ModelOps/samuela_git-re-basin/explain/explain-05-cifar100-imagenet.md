# explain-05 · CIFAR-100 split-data 线与 ImageNet ResNet50 线

## 1 角色定位

这两条线回答论文的两个终极问题。CIFAR-100 线（7 文件）是「**分而治之再合并**」实验：docstring 明说「Train a ResNet20 model on a biased subset of CIFAR-100. Then we'll interpolate between them downstream and hopefully do better」（`src/cifar100_resnet20_train.py:1-3`）——两个模型分别在互补偏置的半个数据集上训练，weight matching 合并后与「合并数据重训」「logit ensembling」对比。ImageNet 线（2 文件）是规模天花板：ResNet50 上验证 weight matching，插值曲线由协作者在 Hyak 集群跑出后硬编码进绘图脚本（`src/imagenet_resnet50_interp_plot.py:6`），并与 OT-Fusion 基线对比。

## 2 内部结构

**cifar100_resnet20_train.py（232 行）**。与 cifar10 版同构但评估升维：`batch_eval` 同时产出 logits、top1、top5（`src/cifar100_resnet20_train.py:53-57`），top5 用 `argsort(...)[:, -5:]`+`isin`（`src/cifar100_resnet20_train.py:50-52`，argpartition 因 JAX issue#2079 被注释 `src/cifar100_resnet20_train.py:46-49`）；`step` 特意把 logits 置 None 防止传递重物（`src/cifar100_resnet20_train.py:64-65`）；`make_stuff` 多一件 `dataset_logits`（`src/cifar100_resnet20_train.py:86-99`）；聚合函数改名复数 `dataset_loss_and_accuracies`（`src/cifar100_resnet20_train.py:67`）。数据按 `--data-split split1/split2/both` 三选（`src/cifar100_resnet20_train.py:132`），250 epochs（`src/cifar100_resnet20_train.py:152`），checkpoint 每 10 epoch 经 `/tmp` 中转（`src/cifar100_resnet20_train.py:222-228`）。

**cifar100_resnet20_weight_matching.py（270 行）**。naive/clever 双插值各带 acc1+acc5 四条曲线（`src/cifar100_resnet20_weight_matching.py:163-199`）；permutation 存 `model_b_permutation` Artifact（`src/cifar100_resnet20_weight_matching.py:149-158`）；图输出到 `figs/`（`src/cifar100_resnet20_weight_matching.py:218`）；**入口同样被注释**（`src/cifar100_resnet20_weight_matching.py:269-270`）——与 cifar10 resnet20 版同一现象。

**cifar100_resnet20_interp_logits.py（101 行）**是中间件：按 `--permutation` 版本拉回置换 Artifact（`src/cifar100_resnet20_interp_logits.py:62-65`），对 A/B/naive 中点/clever 中点四组参数各跑 `dataset_logits`（`src/cifar100_resnet20_interp_logits.py:67-86`），连同两个数据集整体 dump 进本地 `cifar100_interp_logits.pkl`（`src/cifar100_resnet20_interp_logits.py:88-101`）。**cifar100_resnet20_ensembling.py（136 行）**是 logit 空间插值基线：`dataset_logits` 本地实现（`src/cifar100_resnet20_ensembling.py:72-82`），`lerp` 直接作用在 logits 上（`src/cifar100_resnet20_ensembling.py:92`），25 点 loss/acc 曲线（`src/cifar100_resnet20_ensembling.py:89-111`）只进 wandb 不落盘。**cifar100_full_acc5.py（66 行）**无 `__main__` 守卫的模块级脚本（`src/cifar100_full_acc5.py:19`），单模型 top1/top5 评估器，注释钉了参考 run（model v11、width 32、epoch 249，`src/cifar100_full_acc5.py:16-17`）。

**两个 plot**。`cifar100_calibration_plot.py`：可靠性图，15 bins（`src/cifar100_calibration_plot.py:18-19`），五条曲线 A/B/naive/ensemble/weight-matching（`src/cifar100_calibration_plot.py:48-53`），读 `../cifar100_interp_logits.pkl`（**父目录相对路径**，`src/cifar100_calibration_plot.py:16`），存 `figs/`（`src/cifar100_calibration_plot.py:114-115`）。`cifar100_resnet20_split_data_plot.py`：三个硬编码 wandb run id（weight matching `3so345lw` `src/cifar100_resnet20_split_data_plot.py:13`、ensembling `2nwx9yyu` `src/cifar100_resnet20_split_data_plot.py:15`、combined training `f40w12z7` `src/cifar100_resnet20_split_data_plot.py:16`），产 loss（`src/cifar100_resnet20_split_data_plot.py:20-77`）/acc1/acc3 张图，ensembling 的 top5 从 interp_logits.pkl 现算（`src/cifar100_resnet20_split_data_plot.py:174-178`），combined top5 基线直接硬编码 100.0（`src/cifar100_resnet20_split_data_plot.py:191`）。

**imagenet_resnet50_weight_matching.py（225 行）**。全仓唯一 torch 混搭文件：`torch.set_default_tensor_type`（`src/imagenet_resnet50_weight_matching.py:6`）、torchmetrics 算 acc（`src/imagenet_resnet50_weight_matching.py:203-204`）；4 空格缩进（Black 风格）与其余文件的 2 空格 yapf（`.style.yapf:2`）不一致——推断为协作者贡献。模型权重从 `../a_variables.pkl`/`../b_variables.pkl` 读（`src/imagenet_resnet50_weight_matching.py:155-156`），argparse 整段被注释（`src/imagenet_resnet50_weight_matching.py:142-144`），`load_model` 定义了但没用（`src/imagenet_resnet50_weight_matching.py:148-153`）。流程：10 个种子各跑一次 `weight_matching`（`src/imagenet_resnet50_weight_matching.py:171-177`），取 λ=0.5 中点（`src/imagenet_resnet50_weight_matching.py:187`），**先在 100 个 train batch 上重算 BatchNorm 统计**（`model_apply1` 带 `mutable=["batch_stats"]`，`src/imagenet_resnet50_weight_matching.py:162-164`，更新循环 `src/imagenet_resnet50_weight_matching.py:196-199`），再在 val_loader 上以 torchmetrics 记 acc1/acc5（`src/imagenet_resnet50_weight_matching.py:206-212`）。**imagenet_resnet50_interp_plot.py（703 行）**是「数据即代码」：weight_matching/otfusion/naive 三组 λ-loss-acc 字面量（`src/imagenet_resnet50_interp_plot.py:7`/`:160`/`:262`），先 `assert_allclose` 对齐三组 λ 网格（`src/imagenet_resnet50_interp_plot.py:418-419`），出 loss/acc1/acc5 三组图（`src/imagenet_resnet50_interp_plot.py:456`/`:564`/`:628`）加 OT-Fusion 对照版（`src/imagenet_resnet50_interp_plot.py:666`/`:702`），标题统一「ImageNet, ResNet50 (1× width)」（`src/imagenet_resnet50_interp_plot.py:661`）。

## 3 外部连接

CIFAR-100 线依赖链干净：train → weight_matching 产 `model_b_permutation` Artifact → interp_logits 消费置换并产 pkl → calibration_plot 与 split_data_plot 消费 pkl + wandb run summary；ensembling 与 full_acc5 独立读 `cifar100-resnet-weights` Artifact。ImageNet 线依赖 `resnet.py` 的 ResNet50（`src/imagenet_resnet50_weight_matching.py:15`）——而 `src/resnet.py:12` 悬空导入 `common`，所以 ImageNet 线 import 即断；它还顺手从 cifar10 训练脚本借了三个名字（`src/imagenet_resnet50_weight_matching.py:16`，其中 BLOCKS_PER_GROUP/ResNet/make_stuff 实际未用，属死导入）。`datasets.ImageNet`（`src/datasets.py:61`）只被这条线消费。

## 4 数据流

CIFAR-100 split 实验全链：`load_cifar100_split()` 按标签阈值 50 切两个偏置互补子集（`src/datasets.py:56-59`）→ split1/split2 各训一个 ResNet20（250 epochs）→ weight matching 求置换 → clever 中点模型在**全量数据**上评估 → 与 naive 中点、logit ensemble、合并重训（combined run）四方对比；interp_logits 把四方 logits 固化成 pkl，两个 plot 分别出校准图与插值对比图。ImageNet 线数据流是断代的：`a/b_variables.pkl` 的产生脚本不在仓内（推断为 Hyak 集群上的独立运行），本仓只保留「匹配+评估」与「绘图」两段。

## 5 设计决策

- **top5 进入评估内核**（`src/cifar100_resnet20_train.py:50-52`）：CIFAR-100 的 100 类让 top5 成为有意义指标，代价是 `make_stuff` 接口与 cifar10 版分叉（复数函数名、三返回值），下游所有 CIFAR-100 脚本都必须用这一版。
- **pkl 中间件而不是 Artifact**（`src/cifar100_resnet20_interp_logits.py:88`）：CIFAR-100 线把「算 logits」与「画图」分离，中间产物走本地文件——画图脚本可以反复重跑而不重算模型前向；代价是相对路径耦合（两个 plot 都写死 `../`）。
- **BN 统计重算而非直接用**（`src/imagenet_resnet50_weight_matching.py:196-199`）：插值模型的 BN running stats 不能线性插值，作者选择在中点模型上过 100 个 batch 重算——这是所有 BN 网络做权重插值的必要步骤，也是与 CIFAR 线 LayerNorm（无统计量）的关键差异。
- **数据硬编码进绘图脚本**（`src/imagenet_resnet50_interp_plot.py:7-413`）（推断）：Hyak 集群与本地绘图环境不共享 wandb/文件系统，字面量是最低摩擦的搬运方式；OT-Fusion 基线数字同样来自外部。
- **10 种子取分布**（`src/imagenet_resnet50_weight_matching.py:171`）：weight_matching 有随机性（随机处理顺序），ImageNet 上用多种子看 acc 方差而非单点。

## 6 新人提示

- **坑：两个 resnet20 weight matching 脚本（cifar10/cifar100）的入口都被注释掉**（`src/cifar100_resnet20_weight_matching.py:269-270`），且 CIFAR-100 train 的 wandb tags 抄错了——写的是 `["cifar10", "resnet", "training"]`（`src/cifar100_resnet20_train.py:140`），按 tag 过滤 wandb 时会漏。
- **坑：CIFAR-100 两个 plot 必须在 `src/` 的某个子目录里运行**——它们读 `../cifar100_interp_logits.pkl`（`src/cifar100_calibration_plot.py:16`），而 interp_logits 又把 pkl 写在运行时 CWD（`src/cifar100_resnet20_interp_logits.py:88`）；三个脚本间的目录约定是隐式的。
- `figs/` 目录必须先建好：cifar100 线四个输出脚本全部 savefig 到 `figs/`（如 `src/cifar100_resnet20_weight_matching.py:218`）。
- ImageNet 线当前不可运行的三重原因：`src/resnet.py:12` 的 common 断链、`../a_variables.pkl` 不在仓内、`datasets.ImageNet` 需要 `/tmp` 下的 ImageNet 数据（`src/datasets.py:65`）——读代码时把它当「流程文档」而非可执行脚本。
- 复现 split 实验的正确顺序：train split1/split2 → weight_matching（取消注释入口）→ interp_logits → 两个 plot；combined 基线要单独用 `--data-split both` 再训一个（`src/cifar100_resnet20_train.py:164-165`）。
- OT-Fusion 对照只在 acc 图启用，loss+OTFusion 图整段被注释（`src/imagenet_resnet50_interp_plot.py:459-501`）——论文里 ImageNet loss 图没有 OT-Fusion 曲线的原因就在这。
