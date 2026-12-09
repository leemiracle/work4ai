# explain-01 · 核心公共库六件（utils / weight_matching / online_stats / datasets / resnet20 / resnet）

## 1 角色定位

这六个文件是全仓 56 个脚本的公共地基：`src/weight_matching.py` 是论文标题算法的唯一权威实现（Git Re-Basin = git reset --hard 到同一盆地的置换版）；`src/utils.py` 提供参数树扁平化与插值原语（被导入 37 次，全仓最高）；`src/online_stats.py` 是激活匹配基线的流式统计引擎；`src/datasets.py` 是全部实验的数据入口；`src/resnet20.py` 与 `src/resnet.py` 分别定义 CIFAR 级与 ImageNet 级模型。后面所有「数据集_模型_实验」命名的脚本（如 `cifar10_vgg_ste.py`）都是这几个零件的组合。

## 2 内部结构

**weight_matching.py（249 行）**。`PermutationSpec` 是一个 NamedTuple（`src/weight_matching.py:10`），两个互为反演的字典：`axes_to_perm` 把每个参数键映射到「每根轴挂哪个置换」的元组（None=该轴不参与），`permutation_spec_from_axes_to_perm`（`src/weight_matching.py:32`）从前者反推 `perm_to_axes`。文件内置四种规格：`mlp_permutation_spec`（`src/weight_matching.py:40`，`Dense_i/kernel` 挂 `(P_{i-1}, P_i)` 双轴、bias 只挂输出轴）；`vgg16_permutation_spec`（`src/weight_matching.py:53`，13 个 Conv + LayerNorm 的 scale/bias 共享 `P_Conv_i`，`src/weight_matching.py:60-63`）；`resnet20_permutation_spec`（`src/weight_matching.py:72`）用三个组装 lambda：`conv/norm/dense`（`src/weight_matching.py:73-75`）、`easyblock`（不改通道数的残差块，`src/weight_matching.py:78-83`）、`shortcutblock`（经 Conv shortcut 改通道，`src/weight_matching.py:86-93`）；`resnet50_permutation_spec`（`src/weight_matching.py:114`）对应 jax-resnet 的 `ConvBlock_i/Conv_0`+`BatchNorm_0` 命名（`src/weight_matching.py:121-128`）。应用侧：`get_permuted_param`（`src/weight_matching.py:173`）逐轴 `jnp.take`（`src/weight_matching.py:183`），`apply_permutation`（`src/weight_matching.py:187`）对整棵参数 dict 推 map。

**utils.py（118 行）**。`rngmix`（`src/utils.py:12`）= `random.fold_in(rng, hash(x))`，是全仓可复现随机性的习惯用法；`RngPooper`（`src/utils.py:23`）把无状态 PRNGKey 包成有状态发生器；`flatten_params`/`unflatten_params`（`src/utils.py:61`/`src/utils.py:64`）在 Flax 嵌套 dict 与 `Dense_0/kernel` 扁平键之间互转——置换匹配全部在扁平键空间做；`kmatch`（`src/utils.py:72`）把 `*`/`**` 通配符编译成正则（`src/utils.py:77-81`），模块尾部 9 条 import 时即执行的断言（`src/utils.py:89-97`）是它的事实测试；`lerp`（`src/utils.py:99`）、`tree_norm`（`src/utils.py:102`）、`slerp`（`src/utils.py:108`）服务插值实验。

**online_stats.py（165 行）**。三个 NamedTuple：`OnlineMean`（`src/online_stats.py:7`）累积 sum/count；`OnlineCovariance`（`src/online_stats.py:21`）在**固定均值**下累积残差外积 `a_res.T @ b_res`（`src/online_stats.py:44-48`），提供 `pearson_correlation`（`src/online_stats.py:71`）——死单元零方差产生 NaN 用 `nan_to_num` 清零（`src/online_stats.py:75-77`），`src/online_stats.py:73` 还留着 `TODO: clip?`；`OnlineInnerProduct`（`src/online_stats.py:80`）只累积 `a_batch.T @ b_batch`。文件后半 `src/online_stats.py:91-165` 是被注释掉的老版 dict-state 实现。

**datasets.py（109 行）**。`load_cifar10`/`load_cifar100`（`src/datasets.py:6`/`src/datasets.py:16`）走 tfds `batch_size=-1` 一次性取全量 uint8；`_split_cifar`（`src/datasets.py:25`）先断言 50000 样本（`src/datasets.py:27-28`）、用 seed 123 的固定 permutation 打乱（`src/datasets.py:32`），再按 `label < label_split` 切两半并交换尾部 5000 张构造两个**有偏但互补**的子集 s1/s2（`src/datasets.py:41-48`）；`load_cifar10_split` 阈值 5、`load_cifar100_split` 阈值 50（`src/datasets.py:51-59`）；`class ImageNet`（`src/datasets.py:61`）是 torchvision 版：`data_root="/tmp"`（`src/datasets.py:65`）、RandomResizedCrop(224)（`src/datasets.py:82`）、batch_size=1000 的 train/val DataLoader（`src/datasets.py:90-108`）。

**resnet20.py（104 行）**。`reverse_compose`（`src/resnet20.py:4`）= 函数列表折叠；`Block`（`src/resnet20.py:9`）是 conv-norm-relu-conv-norm + shortcut 的标准块，关键在 stride≠1 时的 shortcut：原始「A 方式 padding」被注释掉（`src/resnet20.py:27-32`），理由写明「not easily compatible with our weight matching stuff since it plays games with the channel structure」——改用 Conv+LayerNorm 的 Sequential shortcut（`src/resnet20.py:35-41`）；`BlockGroup`（`src/resnet20.py:54`）首块带 stride 其余 stride=1（`src/resnet20.py:61-63`）；`ResNet`（`src/resnet20.py:68`）三组通道 16/32/64×width_multiplier（`src/resnet20.py:79`）、strides (1,2,2)，尾部 einops `reduce "n h w c -> n c"` 全局均值池化（`src/resnet20.py:93`）；`BLOCKS_PER_GROUP`（`src/resnet20.py:98`）给 resnet20 到 resnet110 五档深度。

**resnet.py（263 行）**。docstring 自述「copied (almost) verbatim from jax-resnet, only used for resnet50 experiments on ImageNet」（`src/resnet.py:1-4`）；`STAGE_SIZES` 覆盖 18-269（`src/resnet.py:15-23`）；组件从 `ResNetStem`（7×7 s2，`src/resnet.py:26`）到 `ResNeStBottleneckBlock`（radix-2 Split-Attention，`src/resnet.py:143`）；工厂函数 `ResNet`（`src/resnet.py:179`）用 partial 拼层，norm 默认 `nn.Batchnorm`（`src/resnet.py:186`）、全局均值池化在 `src/resnet.py:205`；`ResNet50` 是 `partial(ResNet, stage_sizes=[3,4,6,3], block_cls=ResNetBottleneckBlock)`（`src/resnet.py:215-216`）。

## 3 外部连接

消费关系：`weight_matching.py` 被 14+ 个 `*_weight_matching.py`/`*_ste*.py` 导入（如 `src/mnist_mlp_weight_matching.py:14`）；`utils.py` 被全仓训练/实验脚本导入；`online_stats.py` 只被两个 activation_matching 脚本用；`datasets.py` 被 CIFAR/ImageNet 各入口导入（如 `src/cifar10_resnet20_train.py:22`）；`resnet20.py` 被 `cifar10_resnet20_train.py` 与 `cifar100_resnet20_train.py` 导入；`resnet.py` 只被 `imagenet_resnet50_weight_matching.py:15` 导入——而它 `from common import ConvBlock, ModuleDef`（`src/resnet.py:12`）指向不存在的 `common.py`，所以这条链当前是断的。外部依赖：scipy 的 `linear_sum_assignment`（`src/weight_matching.py:6`）、tfds + torchvision 双栈（`src/datasets.py:2-3`）、flax/einops。

## 4 数据流

以 MNIST 主实验为例：`mnist_mlp_train.py` 训练后参数经 `flax.serialization.to_bytes` 进 wandb Artifact → `mnist_mlp_weight_matching.py` 拉回、`from_bytes` 还原、`flatten_params` 压平 → `mlp_permutation_spec(3)` 声明轴映射 → `weight_matching` 迭代：每次处理置换 p 时，对 `perm_to_axes[p]` 里每个参数对 `(w_a, w_b)`，把 `w_b` 经 `get_permuted_param` 按当前其余置换排好（`src/weight_matching.py:212`），两边的 p 轴 moveaxis 到 0 后展平成 `(n, -1)`（`src/weight_matching.py:213-214`），代价矩阵累加 `A += w_a @ w_b.T`（`src/weight_matching.py:215`）→ `linear_sum_assignment(A, maximize=True)` 求最优行指派（`src/weight_matching.py:217`），断言行序即恒等（`src/weight_matching.py:218`）→ 用 `vdot(A, onehot)` 比较新旧目标值判定 progress（`src/weight_matching.py:220-223`），无改进即 break（`src/weight_matching.py:227-228`）→ `apply_permutation` 得到 `model_b_clever`，与 `model_a` 做 `lerp` 插值对比 naive。数据侧 CIFAR 由 `_split_cifar` 先按标签阈值分组再交叉拼接，保证两个子集各 25000 张且类别分布互补偏置。

## 5 设计决策

- **双向字典而非单向列表**：置换会横跨多个参数张量的不同轴（如 `P_Conv_12` 同时是第 13 个 conv 的输出轴和 Dense_0/kernel 的输入轴，`src/weight_matching.py:64`），双向 map 让「查一个置换牵连哪些轴」与「查一个轴属于哪个置换」都是 O(1)。
- **坐标上升 + LAP 而非整体 QAP**（推断）：`weight_matching` 的迭代本质是对每个置换固定其余、精确最大化 `vdot(A, P)`（`src/weight_matching.py:220-221`），这是把 NP难的图匹配拆成一串多项式的线性分配；随机化处理顺序（`src/weight_matching.py:206`，`rngmix(rng, iteration)` 每轮换牌）降低顺序偏差。
- **`except_axis` 机制**：求 p 的最优置换时必须把 p 自己在其它参数上的旧值排除（`src/weight_matching.py:178-179`），否则代价矩阵会自我强化。
- **resnet20 放弃 padding-shortcut**：`src/resnet20.py:27-28` 明说是为了兼容 weight matching——padding 型 shortcut 的通道是零填充出来的，置换语义会被破坏；这也解释了 `shortcutblock` 里 shortcut conv 双轴各挂 p_in/p_out（`src/weight_matching.py:91`）。
- **resnet.py 复制而非依赖**：直接把 jax-resnet 源码搬进来（`src/resnet.py:1-4`）以锁定 Flax API 时代，代价是 `common.py` 没跟着搬造成断链（`src/resnet.py:12`）。
- **OnlineCovariance 固定均值**：`update` 不更新均值（`src/online_stats.py:46-47` 直接沿用 self.a_mean），是一次性初始化+单遍累积的简化——配合「先跑一遍 OnlineMean 再算协方差」的两遍用法。

## 6 新人提示

- 先跑脑内单隐层案例：`test_weight_matching`（`src/weight_matching.py:232`）给了 2→10→3 的最小设置，docstring 指出单隐层应一步收敛（`src/weight_matching.py:233`）。
- 扁平键是全仓通用语：看懂 `Dense_0/kernel`、`Conv_3/bias`、`blockgroups_1/blocks_0/conv1/kernel` 这三种命名，就能在任何脚本里对上 `PermutationSpec` 的键。
- `vgg16_permutation_spec` 假设 Conv 编号 0-12 连续且 LayerNorm 与 Conv 同名配对（`src/weight_matching.py:56-63`）——换 backbone 时这两个约定都要跟着改。
- `_split_cifar` 的偏置构造（`src/datasets.py:36-48`）是 CIFAR-100「独立训练模型仍零屏障」实验的前提，别当成普通 train/val 切分。
- `resnet.py` 当前 import 即炸（`src/resnet.py:12`），读它时把 `ConvBlock` 理解为「Conv+Norm+可选激活」的组合块即可（见 jax-resnet 上游），不用试图运行。
- `src/online_stats.py:91` 以下全是注释掉的旧实现，读的时候直接跳过。
