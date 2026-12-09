# explain-03 · 训练主循环（train.py，723 行）

## 1 角色定位

`train.py` 是全仓唯一的训练入口：`python train.py [EXPERIMENT_NAME] --num_points … --epochs …`（`README.md:19-23`）。它一条龙做完六件事：TOML 配置装载与拍平（`train.py:303-305`）→ 数据集切分与 DataLoader 组装（`train.py:418-486`）→ 翻译器与四个判别器构建（`train.py:376-399`、`train.py:515-561`）→ 优化器/调度器/accelerate 准备（`train.py:513`、`train.py:563-599`）→ 逐 epoch 的 `training_loop_`（`train.py:99`、调用点 `train.py:699-717`）→ 配置与权重落盘（`train.py:295-297`、`train.py:719-720`）。fMRI 与文本两条数据线在同一入口内按 `cfg.dataset` 前缀分岔（`train.py:318`）。

## 2 内部结构

**配置装配**：`toml.load(f'configs/{argv[1]}.toml')`（`train.py:303`，依赖 `train.py:3` 的 `import toml`）读入的是**分段的** TOML（如 `configs/unsupervised.toml:1` 起的七段）；随后 `{k: v for d in cfg.values() for k, v in d.items()}` 把所有段拍平成单层 dict，再与命令行参数 `read_args` 的结果合并成 SimpleNamespace（`train.py:304-305`）——从此 cfg 无段概念。bf16 不支持时降级 fp16 并把梯度累积归一（`train.py:307-310`）；四处种子（`train.py:313-316`）。

**生成器优化器**：`build_generator_optimizers`（`train.py:46`）三选一——adam（`train.py:49`，betas=(0.5,0.999) 的 GAN 惯例）、adamw（`train.py:50-57`）、muon/muonw（`train.py:58-95`）：先 `_split_muon_params`（`train.py:33`）把矩阵参数与向量/标量分开（`train.py:59`）；矩阵侧优先 `torch.optim.Muon`（`train.py:62`），torch 2.0.1 没有该类，落到自实现 MuonW（`train.py:73-83`）；向量侧按 Muon 惯例走 AdamW 且默认无权重衰减（`train.py:85-93`，注释 :85）；未知名字 raise（`train.py:96`）。

**四个判别器与四个 GAN 实例**：disc（无监督空间，`train.py:516`）与 sup_disc（有监督空间，`train.py:527`）的输入维度取自翻译器入适配器 `translator.in_adapters[emb].in_dim`（`train.py:517`、`train.py:528`），Adam betas=(0.5,0.999)（`train.py:522`、`train.py:532`）；latent_disc 输入维直接用 `cfg.d_adapter`（`train.py:539`）；similarity_disc 用 `cfg.bs` 即批大小（`train.py:551`）——它的输入是 (bs,bs) 相似度阵（见 §4）。**坑**：latent 与 similarity 两个判别器都先建 RMSprop（`train.py:544`、`train.py:556`）再被同变量名的 Adam 覆盖（`train.py:548`、`train.py:560`）——RMSprop 两行是死代码。`gan_style` 分派在 `train.py:602-609`（vanilla/least_squares/relativistic，未知 raise）；四个 GAN 实例 latent_gan/similarity_gan/gan/sup_gan（`train.py:610/618/626/634`）**生成器全是同一个 translator**。五组 LambdaLR 调度器统一 warmup+线性衰减（`train.py:568-580`，warmup 默认 100 步 :566）。finetune_mode 从 load_dir 恢复权重（`train.py:582-586`，translator strict=False :585）。全部模型/优化器/调度器/DataLoader 经 `accelerator.prepare`（`train.py:588-599`）。

**训练步**（`training_loop_`，`train.py:99`）：sup_iter 存在时外层只迭代 unsup_dataloader、sup 批从无限迭代器手动取并自动重启（`train.py:108-127`）；否则 zip 双 loader（`train.py:111`）。`accelerator.accumulate + autocast` 包住整步（`train.py:134`），步内先断言 sup/unsup 键集不相交（`train.py:135`）——无监督性的运行时防线。fMRI 分支收张量字典并按需归一化（`train.py:136-144`）；文本分支 `process_batch` 两路编码（`train.py:146-149`）。translator 一次前向拿三元组（`train.py:151-153`）。

## 3 外部连接

- `from utils.utils import *`（`train.py:23`）——star-import 把 DataLoader/TokenizedCollator/MultiencoderTokenizedDataset/load_n_translator/load_encoder/read_args/Logger/save_everything 等一锅端进来；train.py 自身**没有** import DataLoader，`train.py:467` 的 DataLoader 全靠 `utils/utils.py:7` 的 re-export。
- `from utils.train_utils import rec_loss_fn, trans_loss_fn, vsp_loss_fn, get_grad_norm`（`train.py:25`）——对比损失不在名单里，全死（见 explain-02 §5）。
- fMRI：`from fmri.data import FmriSplitConfig, load_fmri_train_and_eval_datasets`（`train.py:30`），构造与加载在 `train.py:344-368`。
- 数据：`load_streaming_embeddings(cfg.dataset)`（`train.py:422`）、mimic 本地 `load_from_disk('data/mimic')`（`train.py:439-441`）、MultiencoderTokenizedDataset 包装（`train.py:449-465`，unsup 侧 n_embs_per_batch 硬编码 1 在 `train.py:461`）。
- 评测：每 epoch 的验证调 `eval_loop_`（`train.py:661`），早停用 EarlyStopper（`train.py:647-651`，`increase=False` :648），打分=验证集 top_rank 均值（`train.py:684`），最优时 `save_everything`（`train.py:691`，定义 `utils/utils.py:149-156`）。

## 4 数据流

一批数据的完整旅程：

1. sup/unsup 两个 DataLoader（`train.py:467-486`，shuffle=True，drop_last 默认非 fMRI 即 True :475/:485）各出一批原始文本；
2. `process_batch` 编码成 `{emb}_input_ids` 等键（`train.py:146-149` → `utils/streaming_utils.py:135-145`），合并成 `ins` 字典；
3. translator 前向出 recons/translations/reps（`train.py:151-153`）；
4. 四路 GAN：无监督路 real=ins[unsup]+噪声、fake=translations[unsup][sup]+噪声（`train.py:156-159`）；有监督路对称（`train.py:161-164`）；潜空间路直接吃 reps 两两对比（`train.py:167-170`）；相似度路在 `loss_coefficient_similarity_gen > 0` 门内（`train.py:173`），把 sup/unsup 两空间的 gram 阵拼成 (bs,2bs) 喂 similarity_gan（`train.py:174-185`），否则六个零占位（`train.py:186-192`）；
5. 非对抗损失：rec_loss（`train.py:194`）；reverse_rec——把翻译输出当"重构"对调后的 ins 再算一遍（`train.py:195-203`）；vsp 以 recons 伪装成 translations 计算（`train.py:205-208`）；cc 循环一致性分支随机选一条翻译边 detach 后再过一次 translator（`train.py:209-217`，random.choice 在 :212、detach 在 :213）；
6. 十项加权求和成总损失（`train.py:223-234`）——注意 gen_loss 与 sup_gen_loss 共用 `loss_coefficient_gen`（`train.py:230-231`）；exit_on_nan（`train.py:235`）；生成器优化器统一 backward/step（`train.py:236-249`），四个判别器梯度范数监控（`train.py:240-244`）；
7. epoch 末尾按 fraction 裁尾批（`train.py:693-697`：`epochs` 支持小数，最后一代只跑整数化剩下的批数）。

**坑（similarity GAN 维度不匹配）**：相似度判别器 latent_dim=cfg.bs（`train.py:551`），但真实输入是两个 (bs,bs) 阵沿 dim=1 拼出的 (bs,2bs)（`train.py:183-184`）——真开这个损失会形状崩溃；所有随仓配置 `loss_coefficient_similarity_gen = 0.0`（`configs/unsupervised.toml:60` 等）把它关死，纯属被配置掩盖的坏路径。

## 5 设计决策

- **配置拍平协议（关键设计）**：训练时把拍平后的 cfg 整体 `toml.dump` 进输出目录 config.toml（`train.py:295-296` 与收尾 `train.py:719-720`），eval 读的正是这份**扁平**文件（`eval.py:25-27`）——所以 eval 不再需要知道段结构，但手工把 configs/ 下分段文件喂给 eval 会因缺键而挂。写路径用字符串拼接 `save_dir + 'config.toml'`（`train.py:295`），要求 save_dir 以 `/` 结尾（`configs/unsupervised.toml:75` 的 `'./finetuning_unsupervised/{}/'` 恰好满足）。
- **无监督切片（核心设计）**：`num_points` 路径 supset 取 [0,n)、unsupset 取 [n,2n)（`train.py:431-434`）；`unsup_points` 路径 unsupset 取头部、supset 取其后等长段（`train.py:435-437`）。配合 `train.py:135` 的键集断言，保证训练中没有任何文本同时被两个编码器编码——"无监督"的全部含义就在这两行切片里（推断：这也解释了为什么 sup_iter 模式要无限重启 sup_dataloader，`train.py:120-126`——两边数据量不等时以 unsup 侧为节拍器）。
- **四判别器各守一个空间（推断）**：无监督/有监督空间各一个分布判别器、潜空间一个、相似度结构一个——把"输出像真嵌入"拆成逐空间分布匹配+几何结构匹配两层；similarity 路实际停用后，几何约束全靠 VSP 损失（`train.py:226`）。
- **DataLoader 细节**：num_workers=min(进程数,8)（`train.py:417`）再对半分给两个 loader（`train.py:470/:480`）；`dispatch_batches=False`（`train.py:326`）保多进程 worker 语义；验证 loader 在 `train.py:488-511`。
- **finetune_mode 的 strict=False**（`train.py:585`）：允许只载 translator 不载判别器、或跨 style 部分复用——与 `utils/utils.py:139` 的 hub 载入同款宽容。
- **落盘物盘点**：训练循环内部只存 translator——`model_save_dir` 是 save_dir/model.pt（`train.py:116`），训练结束 `torch.save(accelerator.unwrap_model(translator).state_dict(), ...)` 解包后存裸 state_dict（`train.py:297`）；完整快照走 `save_everything`（`train.py:691`）：model.pt + opt.pt + 每个判别器的 gan_{i}.pt/gan_opt_{i}.pt + config.json（`utils/utils.py:149-156`）——注意只传了 `gen_optimizers[0]`（`train.py:691`），MuonW 模式下第二个优化器的动量不落盘。指标侧每步 logkv+dumpkvs（`train.py:290-292`，force 由 `force_dump` 配置控制），tqdm 进度条挂 metrics 后缀（`train.py:293`）。
- **验证与早停的闭环**：`use_val_set` 仅在 fMRI 或配置了 val_size 时为真（`train.py:319`）；eval 节奏由 `eval_every` 控制（`train.py:652`）；早停打分取所有含 'top_rank' 的验证键均值（`train.py:684`），EarlyStopper 以"越小越好"跟踪（`increase=False`，`train.py:648`，实现 `utils/eval_utils.py:408-427`：改善则清零 counter、连续 patience 次不改善返回 True）；counter 归零且创新优时存模型（`train.py:689-691`）。

## 6 新人提示

- 第一遍读 `train.py` 建议 main → `training_loop_` → 回头看 `build_generator_optimizers`；两函数间靠 20 多个具名参数传递（`train.py:699-717`），没有全局态。
- 想做消融：改 toml 系数即可——`configs/unsupervised.toml:40-46` 的 loss_coefficient 区就是 `train.py:223-234` 十项的开关；`loss_coefficient_reverse_rec = 0`（`configs/unsupervised.toml:40`）意味着随仓主配置其实没开反向重构。
- 复现实验先跑小配置：`python train.py small --num_points 2000 --epochs 1`；fmri_trial 配置当前解析不了（`configs/fmri_trial.toml:101-102` 未注释的裸命令行），会在 `train.py:303` 直接 TOMLDecodeError。
- 看到两个 latent_disc_opt/similarity_disc_opt 的赋值（`train.py:544/:548`、`train.py:556/:560`）别困惑——后者生效，前者是历史残留；改判别器优化器只改 Adam 那行。
- `train.py:517` 读 `translator.in_adapters[...].in_dim` 依赖 MLPWithResidual 暴露 in_dim（`translators/MLPWithResidual.py:27`）——换成不含该属性的 transform 时这里也会炸（与 explain-01 §5 的装配炸弹同根）。
- 小数 epochs 是合法的：`max_num_epochs = ceil(cfg.epochs)`（`train.py:563`），最后一代按 `max_num_batches` 只跑小数部分对应的批数（`train.py:693-697`）——想要"半代预览"不用改代码。
- 调度器可整体关：`no_scheduler = true` 时 warmup 后学习率恒 1（`train.py:572-573`）；warmup 默认 100 步（`train.py:566`），主配置覆写为 2000（`configs/unsupervised.toml:47`）。
- 多卡跑法交给了 accelerate 的环境变量约定（`train.py:321` 起 Accelerator 构造），DataLoader 的 `dispatch_batches=False`（`train.py:326`）+ 每 loader 独立 worker（`train.py:470/:480`）是并发语义的两道保险，别随手删。
