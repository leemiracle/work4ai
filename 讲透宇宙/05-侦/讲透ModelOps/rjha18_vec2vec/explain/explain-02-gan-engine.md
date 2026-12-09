# explain-02 · GAN 引擎（utils/gan.py + utils/muon.py + utils/train_utils.py）

## 1 角色定位

GAN 引擎是 vec2vec 的对抗训练核心：训练主循环里四个 GAN 实例（无监督/有监督/潜空间/相似度，`train.py:610/618/626/634`）全部由 `utils/gan.py` 的三个类承担——VanillaGAN（`utils/gan.py:10`）、LeastSquaresGAN（`utils/gan.py:112`）、RelativisticGAN（`utils/gan.py:152`），按 `cfg.gan_style` 二选一地实例化（分派在 `train.py:602-609`）。引擎不生成数据也不翻译——生成器永远是外部的 translator，引擎只负责"判别器步 + 生成器损失"这对组合步。随仓所有配置都用 `gan_style = "least_squares"`（`configs/unsupervised.toml:29`、`configs/linear.toml:29`），另两族实际未启用。配套的 `utils/train_utils.py` 提供非对抗损失（重构/翻译/VSP），`utils/muon.py` 提供生成器的 MuonW 优化器。

## 2 内部结构

**VanillaGAN 是基类骨架**。它是 dataclass，七个字段打包 cfg/generator/discriminator/判别器优化器/判别器调度器/accelerator（`utils/gan.py:9-16`）——不继承 nn.Module，纯逻辑编排对象；四个实例化点在 `train.py:610/618/626/634`，各自绑定不同的判别器。判别器步 `_step_discriminator`（`utils/gan.py:36-68`）流程：real/fake 都 detach 后 `requires_grad_(True)`（`utils/gan.py:37-38`，为梯度惩罚保留输入梯度）；标签平滑的 real/fake 标签（`utils/gan.py:43-44`，1-smooth / smooth）；BCE-with-logits 对称两项取平均（`utils/gan.py:45-47`）；R1/R2 梯度惩罚分别作用于 real/fake（`utils/gan.py:51-52`，惩罚计算在 `utils/gan.py:22-30`——`create_graph=True, retain_graph=True`（`utils/gan.py:26-27`）让惩罚本身可微、支持后续反传，平方梯度和取均值的写法对应经典 R1/R2 公式）；`(disc_loss + r1r2×系数) × loss_coefficient_disc` 经 accelerator.backward（`utils/gan.py:56-61`），梯度裁剪后 opt.step + scheduler.step（`utils/gan.py:62-67`），返回四元组（r1r2, disc_loss, acc_real, acc_fake，`utils/gan.py:68`）。生成器步 `_step_generator` 只算 BCE 把 fake logits 推向 0（=真）（`utils/gan.py:70-77`），不反传、不 step 优化器——损失交回训练循环并进总损失。

**两处门控**：公有 `step_discriminator` 在 `loss_coefficient_disc > 0` 时转发，否则返回三元组零值（`utils/gan.py:79-83`）；`step_generator` 同理由 `loss_coefficient_gen` 门控（`utils/gan.py:85-89`）。总编排 `step()`（`utils/gan.py:91-108`）：先 generator.eval + 判别器可训（`utils/gan.py:93-95`），**按四元组**解包判别器步返回值（`utils/gan.py:96-99`）；再反过来冻结判别器（`utils/gan.py:100-102`），调生成器步，返回六元组（`utils/gan.py:108`）。

**LeastSquaresGAN** 只覆写两个 `_step_*`：判别器损失换成分位数式 `(real² + (fake-1)²)/2`（`utils/gan.py:122-124`）；生成器损失 `fake²` 且返回时乘 0.5（`utils/gan.py:147-149`）。注意两点：它同样计算 R1/R2 惩罚并进判别器损失（`utils/gan.py:128-133`）且照常 step 调度器（`utils/gan.py:140`）——这两点恰是 RelativisticGAN 缺的（见下）；它的"准确率"改用 logits² 阈值（`utils/gan.py:125-126`）。`utils/gan.py:120-121` 的 real_labels/fake_labels 照抄了父类却从未使用——死变量。

**RelativisticGAN** 判别器比较 real 与 fake 的 logits 差过 BCE（`utils/gan.py:158`），返回值只有**三元组**（`utils/gan.py:171`）——而基类 `step()` 按四元组解包（`utils/gan.py:96`），真用它会当场 ValueError；它也不调 `discriminator_scheduler.step()`（对比 Vanilla `utils/gan.py:67` 与 LSGAN `utils/gan.py:140`）。生成器侧对称地推 `real-fake` 向真（`utils/gan.py:178`）。三族里它是唯一没被任何配置启用的（随仓四份 GAN 配置全是 least_squares，如 `configs/fmri_avg.toml:39`）。

**MuonW**（`utils/muon.py:35`）混合优化器：矩阵参数（ndim≥2）走 Muon 式更新——动量、偏差校正、Newton-Schulz 正交化（`utils/muon.py:100-105`，正交化实现 `utils/muon.py:7`），更新方向近似正交化后以 -lr 加到权重；向量/标量走标准 AdamW（`utils/muon.py:106-115`）。state 按 ndim 分配 momentum 或 exp_avg/exp_avg_sq（`utils/muon.py:88-92`）；解耦权重衰减对两分支统一执行（`utils/muon.py:97-98`）。train.py 优先用 torch 自带 Muon、没有才落到 MuonW（`train.py:62-83`），且按 Muon 惯例把 bias/norm/标量参数分流到 AdamW（`train.py:33` 的 `_split_muon_params` 与注释 `train.py:85`）。

**train_utils 损失**：`rec_loss_fn` 重构=1-余弦（`utils/train_utils.py:7-18`）；`trans_loss_fn` 翻译同构、双层字典遍历（`utils/train_utils.py:49-63`）；`vsp_loss_fn` 是几何保持核心——目标空间内 gram 相似阵 `out_sims` 与"翻译对输入"的交叉阵 `out_sims_reflected` 都要贴近输入 gram 阵 `in_sims`（`utils/train_utils.py:99-107`，两阵计算 :101/:104-105）；`get_grad_norm` 求全模型梯度 2-范数（`utils/train_utils.py:120-127`）。所有损失函数都**顺带写日志**：`rmse` 工具 lambda 在 `utils/train_utils.py:5`，每对 (flag,target) 的 `_recons_rmse/_recons_cos`（`utils/train_utils.py:12-13`）、`_trans_rmse/_trans_cos`（`utils/train_utils.py:55-56`）、`_vsp/_vsp_reflected`（`utils/train_utils.py:109-110`）直接 logkv 进 Logger——损失与监控指标同源，wandb 曲线可以和损失项逐一对上，没有第二套统计口径。

## 3 外部连接

- **上游**：train.py 用四个判别器 + translator + 各自优化器组装四个 GAN 实例（`train.py:515-561` 建判别器、`train.py:610-640` 组 GAN）；每步无条件调三个 `step(`（`train.py:156/161/167`），similarity GAN 的调用在系数门后（`train.py:173-182`）。
- **下游**：六元组返回值进 metrics（`train.py:251-288`）；生成器损失进总损失（`train.py:223-234`）；判别器梯度范数监控（`train.py:241-244`）调 `get_grad_norm`（`utils/train_utils.py:120`）。
- **判别器本体**在 `translators/Discriminator.py:5`——首层宽度=latent_dim 由调用方指定（四个判别器四种维度，详见 explain-03 §3）。
- **accelerate**：backward 与梯度裁剪都经 accelerator（`utils/gan.py:56-65`），多卡/混合精度语义由它接管。

## 4 数据流

一个训练步内四路对抗（以无监督路为例）：真嵌入 `ins[unsup]` + 噪声 vs 翻译输出 `translations[unsup][sup]` + 噪声（`train.py:156-159`）→ `gan.step(real, fake)` → 引擎先训判别器（real/fake detach，梯度只进判别器，`utils/gan.py:96-99`），再冻结判别器算生成器 BCE（`utils/gan.py:103-106`）→ 六元组出引擎。潜空间路吃 `reps`（`train.py:167-170`）；相似度路吃两个空间的 gram 阵拼接（`train.py:174-185`）。生成器损失回主循环后与 rec/reverse_rec/vsp/cc 系列加权求和（`train.py:223-234`），一次 backward 同时更新 translator 与四个判别器各自的优化器（`train.py:236-249`）。VSP 损失内部：嵌入先归一化（`utils/train_utils.py:99-100/:103`），`B@B.T` 与 `A@A.T`、`A@B.T` 三个阵做逐元素绝对差再取均值（`utils/train_utils.py:106-107`）。

## 5 设计决策

- **LSGAN 为主（推断）**：BCE+R1 的 Vanilla 对 logits 尺度敏感、嵌入这种连续高维分布上容易崩；LSGAN 的平方损失无饱和区，且配置里 `loss_coefficient_r1_penalty = 0`（`configs/unsupervised.toml:46`）——连梯度惩罚都不需要，说明作者实践下来 LSGAN 最稳。`README.md:28` 自述 GAN 不稳定与此互证。
- **标签约定两族相反（坑）**：VanillaGAN real→1-smooth、fake→smooth（`utils/gan.py:43-44`）；LeastSquaresGAN 的损失却把 real 推向 0、fake 推向 1（`utils/gan.py:122-123`）。各自内部自洽，但跨族比较判别器 logits 或迁移代码时必翻车。更隐蔽的是 Vanilla 的 `disc_acc_real/acc_fake` 统计的其实是**分错率**（`utils/gan.py:48-49`：`< 0.5` 对 real），LSGAN 那对（`utils/gan.py:125-126`）名字叫 acc、口径也是混合的——看 wandb 曲线时别当真准确率用。
- **门控零值的元组宽度不一致（坑）**：`step_discriminator` 关闭时返回三元组（`utils/gan.py:83`），开启时四元组——基类 `step()` 恰好只会在 `loss_coefficient_disc>0` 时走到四元组解包，所以关闭分支的三元组永远不会被 :96 解包，纯属侥幸不炸；RelativisticGAN 则真炸（见 §2）。这两处说明"门控返回占位元组"的模式缺少类型约束——写新的 GAN 子类时，返回元组宽度必须与 `utils/gan.py:96-99` 的解包严格对齐，这是该引擎唯一没被 dataclass 字段显式化的隐式契约。
- **调度器只管判别器的一半**：五组 LambdaLR 里生成器侧是一组列表（MuonW 双优化器各一份，`train.py:576`），判别器侧四个各自独立（`train.py:577-580`）；RelativisticGAN 漏 step 的正是自己那份（§2）——排查"判别器学习率没降"时先看 gan_style 是不是 relativistic。
- **生成器步不反传（设计）**：`_step_generator` 只返回损失（`utils/gan.py:70-77`），让主循环把四路 GAN 生成损失与重构类损失**加在一起**再 backward 一次（`train.py:223-234`）——四路对抗共享一次生成器反传，省三遍后向计算。
- **VSP 双阵（推断）**：`out_sims`（翻译输出自身两两相似）约束翻译后几何，`out_sims_reflected`（翻译输出×原输入交叉相似）约束"这批样本之间的跨空间对应"——两者互补，缺一会退化成只保形不保位。
- **死代码**：`contrastive_loss_fn`（`utils/train_utils.py:66`，TODO 注释 :67）与 `uni_loss_fn`（`utils/train_utils.py:42-46`）全仓零消费者——train.py 只导入 rec/trans/vsp/get_grad_norm（`train.py:25`）。任务书若提"对比损失参与训练"，以源码为准：没有。

## 6 新人提示

- 读 `utils/gan.py` 先看 `step()`（`utils/gan.py:91-108`）再下钻两个 `_step_*`；dataclass 字段（`utils/gan.py:9-16`）解释了为什么组 GAN 要传一堆东西（`train.py:610-640`）。
- 调 `gan_style` 前先确认不是 relativistic——`utils/gan.py:171` 的三元组返回对 `utils/gan.py:96` 的四元组解包必炸；真要修，给 RelativisticGAN 的返回补个 0 惩罚项并加上 scheduler.step 即可。
- 看日志时把 `disc_acc_*` 当"判别器把 real/fake 分错的程度"理解（`utils/gan.py:48-49`），且 LSGAN 与 Vanilla 的 logits 语义不同（§5）。
- MuonW 只该给 translator 用；想换优化器走 `train.py:46-96` 的 `build_generator_optimizers` 三分支（adam/adamw/muon），别在引擎层动。
- `loss_coefficient_disc = 0` 可整体关掉某路判别器（`utils/gan.py:79-83`），做消融时比删代码干净；但生成器侧系数若不同时归零，生成器仍会朝一个不更新的判别器优化——消融要成对关。
- 读 wandb 曲线的钥匙在损失函数内置的日志键（§2 末段）：先看各对空间的 `*_recons_cos` 是否稳定降到高位（余弦接近 1 即损失接近 0），再看 `*_vsp` 与 `*_vsp_reflected` 是否同步下降——只降一个说明翻译在保形与保位之间失衡。
- 想验证 MuonW 是否生效：`train.py:405-408` 会打印参数量，MuonW 分流后生成器有**两个**优化器（矩阵一个、向量一个，`train.py:73-94`），`save_everything` 只存第一个（`utils/utils.py:149-151`）——断点恢复时向量侧 AdamW 状态是丢的，这是复现实验时的隐性偏差源。
- RelativisticGAN 的修法补充：除了补返回值与 scheduler.step，还要注意它的 `_step_generator` 自己切了 discriminator.eval/train（`utils/gan.py:174/:181`）——与基类 `step()` 的编排（`utils/gan.py:100-102`）重复，改造时防止双重切换。
