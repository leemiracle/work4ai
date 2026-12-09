# explain-06 · 绘图层、视频/并行化石、机制小实验与环境文件

## 1 角色定位

这一组是论文的「最后一公里」：十来个 `*_plot.py` 从 wandb run summary 或本地 pkl 取数出论文图；`src/mnist_video.py`/`src/parallel_mnist_videos.py` 把逐 epoch 插值结果做成 mp4/gif 动画；`src/parallel_cifar10_run.py` 是最早一代「单进程双模型同训」实验（现已被 artifact 流水线取代）；`src/sgd_is_special.py` 与 `src/should_be_deterministic.py` 是两个机制小实验（手工构造的玩具网络）；`src/matplotlib_style.py`/`src/plot_utils.py` 是绘图公共件；根目录 `plot_all_the_things.sh`/`shell.nix`/`.style.yapf` 是环境与批量绘图入口。

## 2 内部结构

**绘图公共件**。`matplotlib_style.py` 五行：serif 字体 + `sns.set_context("talk")`（`src/matplotlib_style.py:4-5`），被所有 plot 以 `import matplotlib_style as _` 方式引入（副作用导入）。`plot_utils.py` 七行只有一个 `loss_barrier_is_nonnegative(ax)`（`src/plot_utils.py:1`）：灰色阴影+hatch 把「barrier 不该为负」的区域画出来（`src/plot_utils.py:5-6`）——这是论文 barrier 图的统一视觉语言。

**对比图三件**。`mnist_mlp_interp_plot.py` 拉三个硬编码 run（activation `15tzxwm2`、weight `1i7s3fop`、ste `3tycauxs`，`src/mnist_mlp_interp_plot.py:9-11`），naive 灰 + activation 蓝* + weight 绿^ + ste 红 p 四线对比（`src/mnist_mlp_interp_plot.py:19-70`），存 `figs/`（`src/mnist_mlp_interp_plot.py:80-81`）。`cifar10_mlp_interp_plot.py` 是它的 CIFAR 换皮（run id `3kcqs9ns`/`2al62vvv`/`371j84rs`，`src/cifar10_mlp_interp_plot.py:9-11`；标题 "CIFAR-10, MLP" `src/cifar10_mlp_interp_plot.py:146`）。`cifar10_resnet20_interp_plot.py` 只用单个 wm run `223t7txl`（`src/cifar10_resnet20_interp_plot.py:8`），activation/STE 线全被注释（`src/cifar10_resnet20_interp_plot.py:39`/`:148`），标题 "CIFAR-10, ResNet20 (32× width)"（`src/cifar10_resnet20_interp_plot.py:164`）。

**barrier-vs-epoch 两件**。结构相同：拉 `*_permutation_eval_vs_epoch` Artifact 的 pkl（MNIST 版 v0 `src/mnist_barrier_vs_epoch_plot.py:16`，CIFAR 版 v0 `src/cifar10_mlp_barrier_vs_epoch_plot.py:17`），barrier 定义 = `max(loss_interp) - 端点均值`（`src/mnist_barrier_vs_epoch_plot.py:22-23`），两个 inset 放大首/末 epoch 的插值曲线（`src/mnist_barrier_vs_epoch_plot.py:34-47`），尾巴统一 `loss_barrier_is_nonnegative`（`src/mnist_barrier_vs_epoch_plot.py:65`），只画前 25 个 epoch（`max_epoch=25`，`src/mnist_barrier_vs_epoch_plot.py:11`）。

**宽度消融两件**。`cifar10_vgg_width_ablation_plot.py` 拉六个宽度的 wm run（`src/cifar10_vgg_width_ablation_plot.py:12-18`），clever 曲线减端点均值归一后按 YlOrRd 色带画（`src/cifar10_vgg_width_ablation_plot.py:26-27`）；第二张图把每条曲线的 barrier 对宽度画折线（`src/cifar10_vgg_width_ablation_plot.py:95-115`）。`cifar10_resnet20_width_ablation_plot.py` 同构（run 列表 `src/cifar10_resnet20_width_ablation_plot.py:10-15`），λ 曲线图整段被注释只留折线图（`src/cifar10_resnet20_width_ablation_plot.py:19-42`）。两图的宽度刻度都用分数字形 `["⅛","¼","½","1","2","4"]`（`src/cifar10_vgg_width_ablation_plot.py:23`）。

**视频与并行化石**。`mnist_video.py` 拉 `mnist_permutation_eval_vs_epoch:v1`（`src/mnist_video.py:15-16`），逐 epoch 渲染 naive 黑 vs clever 橙双面板帧到 `tmp/`（`src/mnist_video.py:129`），ffmpeg 合成 mp4+gif（`src/mnist_video.py:132-141`）；仓根真的提交了一个 `mnist_video.gif` 成品。`parallel_mnist_videos.py`（50 行）从 wandb history 逐 step 出帧（`src/parallel_mnist_videos.py:15-20`），但它的绘图函数来自 `parallel_mnist_plots` 模块——**该文件全仓不存在**（`src/parallel_mnist_videos.py:13`）。`parallel_cifar10_run.py` 是远古一代：单进程里 `params1`/`params2` 两个模型同 epoch 交替训练（`src/parallel_cifar10_run.py:126-129`），每 epoch 现做 10 点插值（`src/parallel_cifar10_run.py:135`）；它有**两个悬空导入**：`parallel_mnist_plots`（`src/parallel_cifar10_run.py:12`）与 `permutations.permutify`（`src/parallel_cifar10_run.py:13`），clever 线因此退化成与 naive 相同（`params2_permuted = params2`，`src/parallel_cifar10_run.py:139`，上方 TODO 自认 permutify 未实现 `src/parallel_cifar10_run.py:137-138`）；smoke test 用 batch 7 与 `take(13)`/`take(17)`（`src/parallel_cifar10_run.py:24`/`:97-98`）。

**convnet 化石**。`mnist_convnet_plot.py` docstring 自述「No longer relevant...」（`src/mnist_convnet_plot.py:1`）：内含**全仓第一个置换匹配实现** `permutify`——conv_conv/dense_dense 两个闭包 + cosine 相似度 LAP 贪心链（`src/mnist_convnet_plot.py:39-77`），这正是后来 `permutations.py`（已删）与 cosine matching 系列的祖先；`test_permutify` 断言置换后模型输出位级不变（`src/mnist_convnet_plot.py:102`）；checkpoint 从本地 `./wandb/run-*/files/checkpoint_{epoch}` glob（`src/mnist_convnet_plot.py:196`，与 `src/cifar10_vgg_activation_matching.py:181` 同一化石格式）；反序列化用的 `(0, init_train_state(PRNGKey(0), 0.0, model))` 正是三参签名（`src/mnist_convnet_plot.py:200`）。

**机制两件**。`sgd_is_special.py`：手工构造 2-2-1 PReLU 玩具，paramsA 与 paramsB1 是两套都完美的解（`src/sgd_is_special.py:27-46`），`swap_layer` 生成全部 4 个置换变体（`src/sgd_is_special.py:48-55`，B2/B3/B4 在 `src/sgd_is_special.py:60-62`），交换可交换性有断言（`src/sgd_is_special.py:65-69`），数据是 1024 个均匀采样的象限异或点（`src/sgd_is_special.py:72-73`）；四张图：全 λ 插值（`src/sgd_is_special.py:88-117`）、λ≤1e-6 放大（`src/sgd_is_special.py:150`）、数据散点（`src/sgd_is_special.py:155-178`）、4×9 决策边界网格（`src/sgd_is_special.py:185-233`）。`should_be_deterministic.py`：对应 JAX discussion#10674（`src/should_be_deterministic.py:1`），完全自包含——合成随机数据（`src/should_be_deterministic.py:67-80`）、无 normalize 的 `/256` 前处理（`src/should_be_deterministic.py:31`）、三参 `init_train_state(rng, learning_rate, model)`（`src/should_be_deterministic.py:82`——全仓现存的唯二三参签名之一，另一个在 `src/mnist_convnet_run.py:118`）。

**环境三件**。`plot_all_the_things.sh` 12 行连跑 8 个绘图脚本，第 1 条就调不存在的 `cifar10_mlp_plot.py`（`plot_all_the_things.sh:1`）——整个脚本是「愿望清单」而非可执行入口。`shell.nix` 钉死 2022-05 的 nixpkgs（`shell.nix:9-10`），jaxlib-bin 带 cuda 而 tensorflow-bin 不带（`shell.nix:28`/`:36-38`），`WANDB_DIR=/tmp`（`shell.nix:53-54`）；其注释引用的 `cifar10_convnet_run.py` 同样不存在（`shell.nix:1`）。`.style.yapf` 定 2 空格缩进/100 列（`.style.yapf:2`/`:4`）——`imagenet_resnet50_weight_matching.py` 的 4 空格是协作者未跑格式化的痕迹。

## 3 外部连接

绘图层的数据源三类：wandb run summary（`api.run("skainswo/git-re-basin/<id>")`）、wandb Artifact pkl（barrier 系）、本地 pkl（CIFAR-100 系，见 explain-05）。化石层的断链清单：`parallel_mnist_plots`（两处引用 `src/parallel_cifar10_run.py:12`、`src/parallel_mnist_videos.py:13`）、`permutations`（`src/parallel_cifar10_run.py:13`）、旧版本地 wandb 目录 checkpoint 格式（`mnist_convnet_plot`/`cifar10_vgg_activation_matching`）。`mnist_video.py` 还有一个 schema 漂移：它读 `naive_train_loss_interp` 键（`src/mnist_video.py:34`），而现行生产者 `mnist_barrier_vs_epoch_matching.py` 的 `eval_one` 只写 `train_loss_interp` 键（`src/mnist_barrier_vs_epoch_matching.py:90-95`）——v1 artifact 来自某个未提交/已删除的旧版本生产者；barrier plot（v0）的键反而与现行代码一致。

## 4 数据流

标准绘图流：分析脚本把 25 点插值曲线写进 wandb（`train_loss_interp_clever` 等 8 个数组）→ plot 脚本按硬编码 run id 拉回 summary → matplotlib 出图到 `figs/`。barrier 流：matching 脚本逐 epoch 匹配+评估 → pkl 进 Artifact → plot 拉 pkl 算 barrier 出图。视频流：barrier 的 pkl（或 wandb history）→ 逐 epoch 帧 → ffmpeg。宽度消融流：六个宽度的 wm run summary → 归一化曲线族 + barrier 折线。

## 5 设计决策

- **run id 硬编码**（所有 `*_plot.py`）：实验与绘图分离后，绘图脚本变成「论文图的可复现清单」——改图不需要重跑实验，但换 run 要改源码（推断：作者接受这种交换，因为最终论文图的迭代次数远多于实验重跑）。
- **barrier 归一化用端点均值**（`src/cifar10_vgg_width_ablation_plot.py:27`）：两个端点 loss 本来就不同，`ys - 0.5*(ys[0]+ys[-1])` 让不同宽度的曲线可比。
- **玩具实验选 PReLU**（`src/sgd_is_special.py:17`）：ReLU 的 kink 让手工构造更难，PReLU 的解析连续性让四条插值曲线的差异干净可读；标题 "All possible permutations"（`src/sgd_is_special.py:108`）点明 2 宽度只有 4 个置换——穷举而非搜索。
- **副作用导入当配置**（`import matplotlib_style as _`）：全仓绘图风格单点维护，代价是 import 顺序敏感（必须在 pyplot 使用前）。
- **化石不删**（convnet_plot 的 "No longer relevant"、parallel 系的断链）：研究仓的典型卫生状况——死代码是演化史的现场证据（permutify → permutations.py → weight_matching.py 的三步演化全可考证）。

## 6 新人提示

- **坑：`parallel_cifar10_run.py` 与 `parallel_mnist_videos.py` import 即炸**（`parallel_mnist_plots`/`permutations` 已删，`src/parallel_cifar10_run.py:12-13`）；且前者的 clever 曲线等于 naive（`src/parallel_cifar10_run.py:139`）——即使修好导入，它的数据也没有参考价值。
- **坑：`mnist_video.py` 需要 `tmp/` 目录先存在**（`src/mnist_video.py:129`），且与现行 matching 脚本的 pkl 键不匹配（见 §3）；`figs/` 目录对全部 plot 脚本是硬前提。
- `plot_all_the_things.sh` 不能直接跑（首行即悬空，`plot_all_the_things.sh:1`），把它当绘图脚本的**索引清单**用即可。
- 想理解 weight matching 的「直觉版」，读 `src/sgd_is_special.py`——4 个置换、2 维输入、9 格 λ 网格，十分钟可以人肉验证每条曲线。
- `should_be_deterministic.py` 是排查 JAX 非确定性时的独立复现模板：不依赖任何仓内文件（除 flax/jax），可以单独拷出去用。
- wandb run id 与 artifact 版本号散落在各 plot 里，重跑实验后需要全文搜索替换——做扩展实验前先把本节的 run-id 清单抄下来。
