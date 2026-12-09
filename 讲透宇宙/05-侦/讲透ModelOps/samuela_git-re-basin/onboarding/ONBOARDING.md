# git-re-basin ONBOARDING（Git Re-Basin 官方代码 · commit ef40098）

> 知识图谱：`.understand-anything/knowledge-graph.json`（291 节点 / 520 边 / 13 层 / 16 步 tour）。本文所有行号锚均已回源码核实（`nl -ba` 口径）。

## 1. 这是什么项目

一句话：**Git Re-Basin 论文的官方实验代码——把独立训练的两个模型按神经网络的置换对称性对齐到同一损失盆地，从而让它们之间可以无损线性插值**（`README.md:1`）。论文即 arXiv 2209.04836《Git Re-Basin: Merging Models modulo Permutation Symmetries》，链接只在 `README.md:5` 出现（ID 以此为准）。

摘要（`README.md:9`）的两条主张与三个算法：主张①神经网络损失景观在计入隐单元全部置换对称性后近似只有**一个盆地**；主张②提出三个置换对齐算法（weight matching / activation matching / straight-through estimator），把一个模型的单元对齐到参考模型，得到功能等价且落在参考模型近似凸盆地内的权重；实验上首次演示 CIFAR-10/100 上独立训练 ResNet 间的零屏障线性模式连通，并给出线性模式连通假设的反例。`README.md:3` 的演示动图 `mnist_video.gif`（1.7MB）即置换匹配把两个模型拉进同一盆地的可视化。

成熟度定位：**科研实验仓**——`src/` 下 56 个平铺 Python 脚本，无包结构（没有 `__init__.py`）、没有 `setup.py`/`pyproject.toml`/requirements 文件、没有 tests 目录；部分脚本因悬空导入或被注释的入口**当前不可直接运行**（详见 §7 坑清单）。

## 2. 五分钟架构

核心数据流一条线：

```mermaid
flowchart LR
  A["datasets.py<br/>CIFAR-10/100 + ImageNet 加载"] --> B["*_train.py / *_run.py<br/>定义模型 + make_stuff 流水线"]
  B -->|"wandb Artifact<br/>checkpoint 每 epoch 序列化"| C["*_weight_matching.py<br/>PermutationSpec → weight_matching → apply_permutation"]
  C -->|"对齐后的 model_b_clever"| D["lerp 沿 λ 25 点插值<br/>测 loss barrier"]
  D -->|"wandb.log + Artifact pkl"| E["*_plot.py 离线出图<br/>matplotlib_style + plot_utils"]
```

- 数据入口 `src/datasets.py`：tfds 版 `load_cifar10`（`src/datasets.py:6`）/`load_cifar100`（`src/datasets.py:16`）与按标签阈值的有偏二切分 `_split_cifar`（`src/datasets.py:25`）；`src/datasets.py:61` 起是 torchvision 版 ImageNet 迭代器（`data_root="/tmp"`，`src/datasets.py:65`）。
- 训练入口脚本（如 `src/mnist_mlp_train.py`）定义 Flax 模型并用 `make_stuff` 把 `batch_eval`/`step`/`dataset_loss_and_accuracy` 打包成字典（`src/mnist_mlp_train.py:43`），训练中每 epoch 把参数序列化进 wandb Artifact（`src/mnist_mlp_train.py:204`）。
- 匹配算法库 `src/weight_matching.py`：`PermutationSpec`（`src/weight_matching.py:10`）声明参数轴↔置换的映射，`weight_matching`（`src/weight_matching.py:191`）以随机顺序逐置换解线性分配问题迭代至收敛，`apply_permutation`（`src/weight_matching.py:187`）应用结果。
- 评估：`utils.lerp`（`src/utils.py:99`）沿 `jnp.linspace(0, 1, 25)` 插值（如 `src/mnist_mlp_weight_matching.py:152`），对比 naive（直接插值）与 clever（先置换再插值）两条曲线的 barrier。
- 记录与出图：全程 wandb（project `git-re-basin`、entity `skainswo`，`src/mnist_mlp_train.py:104`）；`*_plot.py` 脚本从 wandb 离线取数出图，`plot_all_the_things.sh` 串联其中 8 个。

## 3. 目录地图

图谱 13 层可归并成 10 组（根 4 文件 + src 56 文件）：

- **文档与环境**（图谱层 01）：`README.md`（9 行论文摘要）+ `shell.nix:18`（Nix 固定 JAX/Flax/tensorflow-datasets/wandb 全栈）+ `plot_all_the_things.sh`（8 条 python 的图表生产线索引）+ `.style.yapf:2`（2 空格缩进）。
- **公共库：置换与统计**（图谱层 02）：`weight_matching.py`（算法心脏）+ `utils.py`（`flatten_params` `src/utils.py:61`、`lerp` `src/utils.py:99`、`kmatch` 通配符匹配 `src/utils.py:72`）+ `online_stats.py`（`OnlineMean` `src/online_stats.py:7`、`OnlineCovariance` `src/online_stats.py:21`、`OnlineInnerProduct` `src/online_stats.py:80`）。
- **公共库：数据与模型**（图谱层 03）：`datasets.py` + `resnet20.py`（`Block` `src/resnet20.py:9`/`BlockGroup` `src/resnet20.py:54`/`ResNet` `src/resnet20.py:68`/`BLOCKS_PER_GROUP` `src/resnet20.py:98`）+ `resnet.py`（ImageNet 级 ResNet/ResNeSt，`src/resnet.py:179`）。
- **公共库：绘图**（图谱层 04）：`matplotlib_style.py`（import 即设 serif + seaborn talk，`src/matplotlib_style.py:4`）+ `plot_utils.py`（`loss_barrier_is_nonnegative` 警示带，`src/plot_utils.py:1`）。
- **MNIST 线**（图谱层 05-07，18 文件）：训练入口三件（`mnist_mlp_train.py`/`mnist_vgg16_run.py`/`mnist_convnet_run.py`）→ 匹配与 STE 实验十一件（`mnist_mlp_weight_matching.py` 等）→ 可视化四件（`mnist_mlp_interp_plot.py`、`mnist_video.py` 等）。
- **CIFAR-10 线**（图谱层 08-10，19 文件）：训练入口四件（`cifar10_vgg_run.py:37` 的 `make_vgg` + `cifar10_mlp_train.py:15` 反向复用它的 `make_stuff`）→ 匹配/STE 十件 → 出图五件（含两个宽度消融 `cifar10_vgg_width_ablation_plot.py`）。
- **CIFAR-100 线**（图谱层 11，7 文件）：`cifar100_resnet20_train.py`（`NUM_CLASSES=100` `src/cifar100_resnet20_train.py:27`，在偏置二切分子集上训练）+ 匹配/集成/插值 logits/校准出图。
- **ImageNet 线**（图谱层 12，2 文件）：`imagenet_resnet50_weight_matching.py`（半成品）+ `imagenet_resnet50_interp_plot.py`（703 行硬编码结果）。
- **可视化与视频**（跨图谱层 07/10/15）：`mnist_video.py`/`parallel_mnist_videos.py` 逐帧渲染 README 动图；全部 `*_plot.py` 只消费 wandb 离线数据。
- **机制分析**（图谱层 13，2 文件）：`sgd_is_special.py`（手构反例）+ `should_be_deterministic.py`（JAX 确定性回归复现，docstring 指向 jax discussion 10674，`src/should_be_deterministic.py:1`）。

## 4. 核心子系统深读

**置换匹配算法库**（`src/weight_matching.py`，249 行）。`PermutationSpec` 是双向映射 NamedTuple：`axes_to_perm` 给每个参数张量的每根轴标注它属于哪个置换（None=不参与），`permutation_spec_from_axes_to_perm`（`src/weight_matching.py:32`）反推 `perm_to_axes`。内置四种规格：`mlp_permutation_spec`（`src/weight_matching.py:40`）、`vgg16_permutation_spec`（`src/weight_matching.py:53`，含 13 个 Conv + LayerNorm 的轴约定）、`resnet20_permutation_spec`（`src/weight_matching.py:72`，用 `easyblock`/`shortcutblock` 两个 lambda 组装三种 blockgroup）、`resnet50_permutation_spec`（`src/weight_matching.py:114`，对应 jax-resnet 的 ConvBlock/BatchNorm 命名）。`weight_matching` 主循环（`src/weight_matching.py:204-228`）每轮按随机顺序（`src/weight_matching.py:206`）取一个置换 p，把它涉及的所有参数在**其余轴置换已固定**的前提下堆成代价矩阵 `A += w_a @ w_b.T`（`src/weight_matching.py:215`），用 scipy `linear_sum_assignment` 最大化（`src/weight_matching.py:217`），直到一轮内无改进（`src/weight_matching.py:223` 的 `progress` 判据）。

**训练入口与 `make_stuff` 范式**。每个 `*_train.py`/`*_run.py` 定义模型类 + `make_stuff(model)` 返回闭包字典：`batch_eval`（jit 的单批 loss/acc）、`step`（jit 的训练步）、`dataset_loss_and_accuracy`（显存友好地逐批评估，`src/mnist_mlp_train.py:60`）。下游实验脚本 `from mnist_mlp_train import MLPModel, load_datasets, make_stuff`（如 `src/mnist_mlp_weight_matching.py:12`）即可复用整条评估流水线，模型从 wandb Artifact 拉回（`src/mnist_mlp_weight_matching.py:127`）。MLP 是 784→512×3→10（`src/mnist_mlp_train.py:33-39`）；VGG 用块描述列表生成（int=Conv+norm+relu、`"m"`=max_pool，`src/mnist_vgg16_run.py:31-37`）。

**激活/余弦匹配两基线**。activation matching 用中间层激活的相关系数代替权重做线性分配（`src/mnist_mlp_activation_matching.py:1-2`），但作者自注 `TODO: everything here is broken!!!!`（`src/mnist_mlp_activation_matching.py:5`），引用需谨慎；cosine similarity matching 逐层做 LAP（`src/mnist_mlp_cosine_similarity_matching.py:23` 的 `cosine_similarity` 与 `:29` 的 `match_filters`）。两架构（MLP/VGG16）的激活匹配都以 `online_stats.py` 的流式统计量为基础。

**STE/STEv2 可微置换**。`mnist_mlp_ste.py` 把置换松弛为双随机矩阵，用 Sinkhorn-Knopp 投影（`src/mnist_mlp_ste.py:117`）+ straight-through 估计器端到端学习；`mnist_mlp_ste2.py` 改为参数直接表示 B 端点、投影用内积匹配（docstring `src/mnist_mlp_ste2.py:1-2`）。CIFAR-10 VGG 版 `cifar10_vgg_ste.py` 里 `permute_params_apply` 注释直接链到 JAX 官方 STE 教程（`src/cifar10_vgg_ste.py:191`）；`cifar10_vgg_ste2.py` 有 `--params-represent`（midpoint/b_endpoint，`src/cifar10_vgg_ste2.py:114-116`）与 `--projection-type`（inner_product/l2，`src/cifar10_vgg_ste2.py:117`）两个开关，inner_product 分支在 `src/cifar10_vgg_ste2.py:261-267`、l2 分支在 `:268-278`。

**MergeMany**（`src/mnist_mlp_wm_many.py`，364 行）。`num_models = 32`（`src/mnist_mlp_wm_many.py:123`）个各看一半 MNIST 数据的模型，用 `match_many`（`src/mnist_mlp_wm_many.py:211`）做「重置-平均」不动点迭代求置换重心（barycenter），再与 naive 平均/ensemble 对比——把「两模型对齐」推广到「多模型合并」。

**绘图生产线与 wandb 离线消费**。训练/实验脚本只往 wandb 写（log 曲线 + Artifact pkl）；`*_plot.py` 全部离线读 wandb run 出图，开头两行必是 `import matplotlib_style` + `plot_utils`（如 `src/imagenet_resnet50_interp_plot.py:4`）。`plot_all_the_things.sh` 是图表生产线的入口索引。

**机制分析两脚本**。`sgd_is_special.py` 手构 Dense(2)-PReLU-Dense(2)-PReLU-Dense(1) 网络（`src/sgd_is_special.py:12-21`），用 `swap_layer`（`src/sgd_is_special.py:48`）交换隐单元造出 paramsB2/B3/B4（`src/sgd_is_special.py:60-62`）等五组参数，论证线性模式连通假设并不总成立（论文 limitations 素材）；`should_be_deterministic.py` 用合成随机数据复现 JAX 确定性回归。

## 5. 新人第一周路线（全部无需 GPU/wandb/数据集）

- **Day 1（tour t01-t02）**：读 `README.md` 全文 9 行；精读 `src/weight_matching.py` 全文；手推 `mlp_permutation_spec`（`src/weight_matching.py:40`）里 Dense_0/kernel 的轴 `(None, "P_0")` 为什么意味着输入轴不动、输出轴挂 P_0。
- **Day 2（tour t03-t04）**：读 `src/utils.py`（重点 `flatten_params`/`unflatten_params`/`lerp`/`kmatch` 及其 import 时自检断言 `src/utils.py:89-97`）、`src/online_stats.py`、`src/datasets.py`、`src/resnet20.py`、`src/matplotlib_style.py`、`src/plot_utils.py`。
- **Day 3（tour t05-t06）**：走通 MNIST 主实验链：`mnist_mlp_train.py` 的 `make_stuff` → `mnist_mlp_weight_matching.py` 的 naive/clever 双插值（`src/mnist_mlp_weight_matching.py:157-180`）→ `mnist_barrier_vs_epoch_matching.py` 的逐 epoch 复测。纸笔模拟 `weight_matching` 单轮：给 2×2 的 A 矩阵手解 `linear_sum_assignment`，验证 `src/weight_matching.py:220-221` 的 oldL/newL 判据。
- **Day 4（tour t07-t08）**：读 STE 两版 + steepest_descent + wm_many + loss_contour；对照 `mnist_vgg16_run.py:25` 的 `make_vgg` 与 `weight_matching.py:53` 的 `vgg16_permutation_spec`，确认块描述列表与置换命名一一对应。
- **Day 5（tour t09-t16）**：快速过 CIFAR-10/100、ImageNet、机制分析线；跑不了的部分看 §7 坑清单就知道卡在哪（如 `resnet.py:12` 的 `from common import` 悬空、ImageNet 入口被注释）。**不要尝试运行任何训练脚本**——它们依赖 wandb 登录、tfds 数据集与 GPU。

## 6. 构建与测试

- 环境由 `shell.nix` 固定（55 行）：nixpkgs pin 到 `556ce9a40abd` tarball（`shell.nix:10`，注释「Last updated: 2022-05-16」`shell.nix:9`），`buildInputs` 覆盖 jax/flax/tensorflow-datasets/wandb/augmax/einops/matplotlib/seaborn/plotly/ffmpeg/texlive/yapf（`shell.nix:18-50`）；jaxlib 用 cuda 版 bin 包（`shell.nix:28`）而 tensorflow-bin 明确关 cuda（`shell.nix:36-38`）；`WANDB_DIR=/tmp` 防 EFS 被塞爆（`shell.nix:53-54`）。**仓内没有** `setup.py`/`pyproject.toml`/requirements——安装即 `nix-shell`。
- **没有测试目录**。只有 9 个散落在源文件里的 `test_*` 自测函数：`src/weight_matching.py:232`、`src/mnist_vgg_weight_matching.py:119`、`src/mnist_mlp_cosine_similarity_matching.py:69`/`:77`、`src/mnist_convnet_plot.py:81`/`:89`、`src/cifar10_vgg_cosine_similarity_matching.py:105`/`:113`；另有 `src/utils.py:89-97` 一串 import 时即执行的 `kmatch` 断言。
- 运行方式＝`cd src && python <脚本>.py`：脚本之间是**平级裸 import**（无包前缀），`plot_all_the_things.sh:1-12` 的 8 条 `python …` 就是这种用法的活例（在 src 下执行）。

## 7. 设计哲学与坑

坑清单（全部源码实证）：

1. **坑** `plot_all_the_things.sh:1` 调用的 `cifar10_mlp_plot.py` 在仓内不存在——图表生产线第一条就会 FileNotFoundError。
2. **坑** `src/resnet.py:12` `from common import ConvBlock, ModuleDef` 指向不存在的 `src/common.py`，而 `src/resnet.py:1-4` docstring 自述「copied (almost) verbatim from jax-resnet, only used for resnet50 experiments」——该文件及其下游 ImageNet 脚本（`src/imagenet_resnet50_weight_matching.py:15`）当前不可直接运行。
3. **坑** 四处悬空导入 `from mnist_mlp_run import …`（`mnist_mlp_run.py` 不存在，现名 `mnist_mlp_train.py`）：`src/mnist_vgg16_run.py:17`、`src/mnist_mlp_cosine_similarity_matching.py:16`、`src/mnist_mlp_steepest_descent.py:16`、`src/mnist_mlp_ste.py:18`——四个文件 import 即 ImportError。
4. **坑** `src/mnist_mlp_activation_matching.py:5` 作者自注「everything here is broken!!!!」。
5. **坑** `src/cifar10_vgg_cosine_similarity_matching.py:252` 用旧签名 `make_stuff(model, train_ds, train_batch_size=128)` 调用，与现 `src/cifar10_vgg_run.py:116` 的单参 `make_stuff(model)` 不兼容。
6. **坑** `src/parallel_cifar10_run.py:137-139`：`# TODO implement permutify for convnets!` 后 clever 分支实为 `params2_permuted = params2`——没做置换。
7. **坑** ImageNet 半成品：`src/imagenet_resnet50_weight_matching.py:142-144` argparse 被注释、`:155-156` 读仓外 `../a_variables.pkl`、`:186-187` 25 点插值被注释只跑 `lam = 0.5`、`:224-225` 的 `main` 入口也被注释。
8. **坑** CIFAR-100 产物目录错位：`src/cifar100_resnet20_interp_logits.py:88` 写到当前目录 `cifar100_interp_logits.pkl`，而 `src/cifar100_calibration_plot.py:16` 与 `src/cifar100_resnet20_split_data_plot.py:18` 读 `../cifar100_interp_logits.pkl`（差一层）。
9. `src/mnist_convnet_plot.py:1` docstring 自述「No longer relevant...」——convnet 线已被 MLP/VGG 线取代（别把这个自述安到 `mnist_convnet_run.py` 头上，后者的 docstring 是正常的训练说明 `src/mnist_convnet_run.py:1-2`）。
10. `shell.nix:1` 注释里的运行示例 `cifar10_convnet_run.py` 同样已不存在（过时注释）。
11. `src/cifar10_resnet20_train.py:21` 从 CIFAR-100 版导入 `NUM_CLASSES` 又在 `:31` 重定义为 10——反向依赖是真实的坑状结构（CIFAR-10 线依赖 CIFAR-100 线的文件）。

设计取舍（标「推断」者是从代码形态推断的）：

- **为什么用 `PermutationSpec` 声明式描述**：残差网络的通道置换会同时出现在 conv kernel 的输入轴、输出轴、norm 的通道轴和 shortcut 卷积的两个轴，手写 apply 极易漏——声明式双向字典让「一个置换牵连哪些参数轴」一次说清（`src/weight_matching.py:73-93` 的 easyblock/shortcutblock 组装器是最好的例子）。
- **为什么用线性分配迭代而不是整体二次规划**（推断）：整体最优是 NP难的 QAP；逐置换解 LAP 是贪心坐标上升，每步有 scipy 现成精确解（`src/weight_matching.py:217`），且随机化迭代顺序（`src/weight_matching.py:206`）提供简单去局部最优手段。
- **为什么每个实验是独立脚本而不是配置驱动**（推断）：科研仓以「一个脚本=一张论文图」为组织单位，`plot_all_the_things.sh` 就是这个粒度的目录；代价是机制代码被复制（`src/cifar10_vgg_ste.py:236-285` 本地复制了整套 `PermutationSpec`/`weight_matching`，`src/mnist_vgg_weight_matching.py:119` 自带 `test_weight_matching`）而非抽象复用。
- **wandb 作为唯一中间存储**：训练→Artifact checkpoint→分析脚本→`*_plot.py` 离线消费，让「出图」与「训练」完全解耦（`src/mnist_mlp_weight_matching.py:141-150` 存置换 Artifact 即此模式）。

## 8. 深入索引

- `explain/explain-01-core-libraries.md` —— 核心六件公共库（utils/weight_matching/online_stats/datasets/resnet20/resnet）逐文件深读。
- `explain/explain-02-mnist-training-and-matching.md` —— MNIST 训练入口与权重匹配主实验链。
- `explain/explain-03-mnist-baselines-and-ste.md` —— MNIST 基线（activation/cosine）、STE v1/v2、最速下降与 MergeMany。
- `explain/explain-04-cifar10-line.md` —— CIFAR-10 全线：三架构入口、匹配、STE、宽度消融。
- `explain/explain-05-cifar100-imagenet.md` —— CIFAR-100 偏置子集族与 ImageNet 半成品线。
- `explain/explain-06-plots-mechanism-and-env.md` —— 绘图生产线、机制分析两脚本与环境文件。
- 图谱：仓内 `.understand-anything/knowledge-graph.json`；批产物在同目录 `intermediate/batch-*.json`。
- 仓文档快照：`$OUT/repo-docs/`（本输出目录内，与 onboarding/explain 平级）。
