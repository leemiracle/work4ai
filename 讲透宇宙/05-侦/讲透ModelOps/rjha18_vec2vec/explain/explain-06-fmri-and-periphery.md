# explain-06 · fMRI 支线与外围（fmri/ + universal + process_for_inversion + make_gif + wandb_logger + configs）

## 1 角色定位

本篇覆盖主训练线之外的整片外围：**fMRI 支线**（`fmri/data.py`——把 vec2vec 从"嵌入模型间翻译"搬到"被试间 fMRI 嵌入翻译"，sup_emb/unsup_emb 直接是 `sub-01`/`sub-02`，`configs/fmri_avg.toml:10-11`）；**通用几何可视化**（`universal.py` 的 TSNE 配对图）；**反演备样**（`process_for_inversion.py` 给 vec2text 反演实验喂样本）；**训练动画**（`make_gif.py` 把 wandb 里的热图串成 GIF）；**日志门面**（`utils/wandb_logger.py`）；以及六份 TOML 配置全表。fMRI 是论文的第二实验线，其余是论文出图/附属实验的一次性脚本——代码风格与主线差异极大（dataclass+完整类型注解 vs 裸脚本）。

## 2 内部结构

**fmri/data.py（全仓最新风格）**：`@dataclass(frozen=True) class FmriSplitConfig`（`fmri/data.py:15-16`）集中 avg/trial 两种口径的训练/验证/评测尺寸默认值（`fmri/data.py:21-28`）；两个 Dataset 原语——`FmriSingleViewDataset` 每条返回 `{view_name: 向量}`（`fmri/data.py:31-47`）、`FmriPairedDataset` 返回双视图对且形状必须一致（`fmri/data.py:51-67`）；checkpoint 加载器对缺文件显式 FileNotFoundError（`fmri/data.py:75-84`），文件名模板 `avg_ws_mlp_v1_128_768_sub-{subject:02d}.pt` / `trial_...`（`fmri/data.py:243-245`）；重复编号兼容 0-2 与 1-3 两种约定（`fmri/data.py:94-100`）；trial 口径的配对核心 `_trial_triplets` 把测试集组织成 `{刺激标签: (rep1, rep2, rep3) 三个样本下标}`（`fmri/data.py:103-125`），遇到重复 (标签,重复号) 直接 raise（`fmri/data.py:113-115`）、缺某次重复也 raise（`fmri/data.py:122-123`）——把"同一刺激的两被试配对"建立在数据自身的严格校验上，而不是靠切分运气。主入口 `load_fmri_train_and_eval_datasets`（`fmri/data.py:227`）：训练用非重叠 `Z_train`、评测用重叠 `Z_test`（`fmri/data.py:252-255`，docstring 写明该语义 :238-239）；avg 口径在重叠集上按种子置换切 train/val（`fmri/data.py:262-270`）；trial 口径要求两被试的 repetitions_test 完全一致（`fmri/data.py:288-294`）；出口三个 Dataset + 嵌入维（`fmri/data.py:328-330`）。包 `fmri/__init__.py` 只有 docstring（`fmri/__init__.py:1-5`）。

**universal.py**：读训练目录的扁平 config（`universal.py:25-27`）；首批数据上打印输入/潜表示的跨空间余弦（`universal.py:107-121`，translator 三元前向 :117，四组形状/余弦 print :118-121）——"Latents"行显著高于"Inputs"行就是通用几何成立的直接证据；输入空间与潜空间各做一次 TSNE 并画配对连线（`universal.py:134-147` 与 `universal.py:161-167`，连线样式常量 ALPHA/WIDTH/双色 :107-111，seed=42 :134/:164）；结果存 `results_universal/universal_*.png`（`universal.py:199`）。

**process_for_inversion.py**：邮件/推文两套预清洗（`process_for_inversion.py:23-27`、`process_for_inversion.py:64-68`）；三数据集分支各取 128 条（`process_for_inversion.py:135-139` 三处 `.select(range(128))`）；双编码器数据集带 return_texts（`process_for_inversion.py:143-151`）；双向翻译嵌入落 pickle（`process_for_inversion.py:176-179`、`process_for_inversion.py:190-191`），文本预清洗写 sample.txt（`process_for_inversion.py:181-188`），**首批处理完立即 `exit()`**（`process_for_inversion.py:192`）。

**make_gif.py**：wandb run 的 PNG 按文件名里的 step 排序（`make_gif.py:18`）、Colab 内存上限内缩到 1024 宽（`make_gif.py:21`）、RGBA 先垫白底（`make_gif.py:29-31`）；GIF 再转 mp4（`make_gif.py:38-42`）；`download_files` 建了 `keys` 集合却从不填充、返回空集（`make_gif.py:44-53`）；默认 run 是 `jack-morris/unsupervised_disc/10smnre6`（`make_gif.py:80`）。

**wandb_logger.py**：`TensorRunningAverages` 累加器（`utils/wandb_logger.py:7-12`）；Logger 只在 rank0 且非 dummy 时真初始化（`utils/wandb_logger.py:49-51`），否则 `wandb.init(mode="disabled")`（`utils/wandb_logger.py:54`）；log_frequency 固定 250（`utils/wandb_logger.py:55`），每 250 步或 force 才 dump（`utils/wandb_logger.py:63-69`）。

**configs 六份**：主实验 `configs/unsupervised.toml`（七段：general :1 / translator :17 / discriminator :28 / train :34 / gan :53 / eval :62 / logging :70；unsup_emb='stella' :11、sup_emb='gte' :12、style='res_mlp' :18、gan_style="least_squares" :29、similarity_gen=0.0 :60、save_dir='./finetuning_unsupervised/{}/' :75、load_dir 还留着历史 n_double run :74）；`configs/linear.toml`（linear :18、gte→gtr :11-12）；`configs/small.toml`（res_mlp :18）；`configs/ot.toml`（仅 [general] 单段 :1）；fMRI 两份多一段 [fmri]（`configs/fmri_avg.toml:16-17`），`configs/fmri_trial.toml:97-98` 是注释命令、**`:101-102` 两行未注释的裸 `python train.py fmri_avg …` 使该文件不是合法 TOML**（标准库 tomllib 实测 line 101 报 `Expected '=' after a key`）。

## 3 外部连接

- **train/eval 的 fMRI 分岔**：`train.py:30` 导入、`train.py:344-368` 构造 FmriSplitConfig 并加载；`train.py:318` 用 dataset 前缀 "fmri" 判定模式；`eval.py:48-74` 同一套配置类。fMRI 批是纯张量字典、跳过编码器（`train.py:136-144`），`eval_loop_` 走预计算嵌入路径（`utils/eval_utils.py:350-371`）。
- **checkpoint 上游**：`fmri/test_load_embeddings.ipynb` 记录了 checkpoint 的键结构（avg 的 Z_train 9000×128 / Z_test 1000×128；trial 带 repetitions 与 27K/3K 量级）并验证了标签对齐，还含一个 mvlearn MCCA 的监督基线——是理解 `fmri/data.py:252-255` 那组键的最快入口。
- **Logger 的消费者**：训练循环每步 logkv、dumpkvs（`train.py:290-292`）；dummy 开关由 `cfg.use_wandb` 控制（`train.py:334-339`）。
- **make_gif/process_for_inversion 的上游**：都吃训练产物目录（`make_gif.py:80` 的 wandb run、`process_for_inversion.py:167` 的 model.pt）；后者产物 pkls/ 供外部 vec2text 反演实验。

## 4 数据流

fMRI 线：预计算 checkpoint（每被试一个 .pt，模板 `fmri/data.py:243-245`）→ `load_fmri_train_and_eval_datasets` 读出 Z_train（非重叠，训练用）与 Z_test（重叠，评测配对用）（`fmri/data.py:252-255`）→ 两个 FmriSingleViewDataset 分别扮演 supset/unsupset（`fmri/data.py:328-329`）→ train.py 直接当张量字典消费（`train.py:136-144`）→ 验证用 FmriPairedDataset（overlap 集，avg 按置换切 :262-270，trial 按刺激重复对齐 :288-294）。可视化线：universal.py 取首批 ins → reps（`universal.py:116-117`）→ 双 TSNE 配对图（`universal.py:134-147/:161-167`）——一张图直接展示"翻译后两空间是否靠拢"。反演备样线：128 条文本 → 双向翻译嵌入 + 清洗文本 → 单个 pickle 后 exit（`process_for_inversion.py:190-192`）。

## 5 设计决策

- **fMRI 支线的代码代差（推断）**：frozen dataclass、显式异常、双口径清晰分离（`fmri/data.py:15-100`）vs 主线的裸脚本风格——推测 fMRI 线是后期补写（或 AI 辅助重写）的实验分支，质量显著更高。
- **训练/评测用不同重叠集（设计）**：默认 train_on_overlap=False——训练在被试 A 见过但 B 没见过的刺激上、评测在两人共同见过的刺激上（`fmri/data.py:238-239/:252-255`），这才是"被试间翻译"有意义的评测面；重叠训练是可选开关（`configs/fmri_avg.toml:16` 起的 [fmri] 段可配）。
- **fmri_trial.toml 是坏的（坑，已实测）**：`:101-102` 两行裸命令没注释——`python train.py fmri_trial` 会在 `train.py:303` 的 toml.load 处 TOMLDecodeError。修法：给两行加 `#`。这暴露了"配置文件兼作命令备忘录"的陋习。
- **environment.yml 不可复现（坑）**：`environment.yml:6` 是 `_anaconda_depends=2023.07` 整机导出、`environment.yml:508` 硬编码作者机器 prefix、`environment.yml:380` 是 CPU 版 torch；代码实际依赖的 wandb（`utils/wandb_logger.py:51`）、POT（`ot_baseline.py:13`）、mvlearn/cde（notebook 与死模块 `utils/cluster.py:12/23`）、accelerate/diffusers/sentence-transformers/beir/vec2text/evaluate 在该文件里全部 0 命中——复现环境只能自建 pip 清单。
- **universal.py:78 的 `len(cfg.val_size)`（坑）**：val_size 是 int，unsup_points 分支必然 TypeError——该脚本只在 num_points 模式下可用。
- **process_for_inversion 的 exit()（坑）**：`process_for_inversion.py:192` 首批即退出，想攒多样本得自己改循环；这是典型的"跑一次出图就归档"脚本。
- **make_gif 三连坑**：返回空 keys 集合（`make_gif.py:44-53`）、`:87` 硬编码 `softmax=True` 使第三个命令行参数失效、默认 run 指向作者 wandb（`make_gif.py:80`）——fork 后基本要改三处才能用。
- **Logger 的 250 步节流（设计）**：`utils/wandb_logger.py:55/:63-69` 攒批 flush，训练步里 logkv 零成本；force 参数留给 epoch 级强制 dump（`train.py:292`）；多卡只有 rank0 真写（`utils/wandb_logger.py:49`），其余进程走 disabled 实例（:54）不产生网络流量。
- **配置六份的对照关系**：`configs/unsupervised.toml`（主实验，stella→gte）与 `configs/linear.toml`（线性对照，gte→gtr，style='linear' :18）共享同一套键名，diff 两文件即可看全"主方法 vs 线性基线"的全部差异；`configs/small.toml` 是小容量快速验证（style 回 res_mlp :18）；fMRI 两份在 [general] 就换成了 `dataset = "fmri-avg"`（`configs/fmri_avg.toml:9`）与被试名（:10-11），[fmri] 段收目录与尺寸（:16-17）——同一段结构差异本身就是各实验线的"配置差异清单"。
- **fMRI 的 trial 口径为什么更严**：同一刺激重复 3 次（`fmri/data.py:103-125` 的三元组），配对建立在"同刺激同重复"上、且两被试的 repetitions_test 必须逐元素相等（`fmri/data.py:293-294`）——比 avg 口径的随机置换切分（`fmri/data.py:262-270`）多了一层刺激性对齐，评测噪声更低（推断：这也是 trial 默认尺寸按"图片数"而非"样本数"计的原因，`fmri/data.py:26-28`）。

## 6 新人提示

- 想跑 fMRI 先解决 checkpoint：`fmri/data.py:75-84` 会明确报缺哪个文件；模板与目录由 `configs/fmri_avg.toml:16-17` 的 [fmri] 段控制；先用 `fmri/test_load_embeddings.ipynb` 打印 checkpoint 键结构再对照 `fmri/data.py:252-255`。
- 改配置前先跑一遍 TOML 解析（如标准库 tomllib）——fmri_trial 的教训（`configs/fmri_trial.toml:101-102`）说明这个仓的配置文件可能混入裸命令。
- 复现论文主实验从 `configs/unsupervised.toml` 开始，注意 load_dir :74 指向的历史 run 不存在，纯注释性质；save_dir :75 的尾斜杠是字符串拼接正确性的前提（`train.py:295`）。
- 关 wandb 就把 `use_wandb = false`（走 `utils/wandb_logger.py:54` 的 disabled 分支，不碰网络）；`force_dump = true`（`configs/unsupervised.toml:76`）让每步都 dump，调试时方便、长跑时建议关。
- universal.py/process_for_inversion.py/make_gif.py 都是"看懂即弃"的脚本，别在生产路径上 import 它们；universal.py 的 len 坑（`universal.py:78`）意味着换 unsup_points 模式前先修那一行。
