# vec2vec ONBOARDING（rjha18/vec2vec @ 5efb3c0）

> 知识基座：`.understand-anything/knowledge-graph.json`（181 节点/403 边/14 层/14 步 tour）。本文一切行号锚均以 `nl -ba` 源码核实。

## 1. 这是什么项目

vec2vec 是论文《Harnessing the Universal Geometry of Embeddings》（Jha, Zhang, Shmatikov, Morris 2025，arXiv 2505.12540，ID 抄自 `README.md:53`，未独立核实）的官方代码：**训练 GAN 在不同嵌入模型的潜空间之间做翻译，并保持向量之间的语义关系**（`README.md:5`）。典型场景是把无监督模型（如 GTE）的嵌入翻译成有监督模型（如 GTR）的嵌入（`README.md:9`），从而"无监督地"获得有监督嵌入的检索/分类效用；同框架还能做 fMRI 被试间翻译（`fmri/data.py:15`）。

- 成熟度：**典型科研代码**。无 tests 目录、无 setup.py/pyproject（不可 `pip install -e .`）、无 CI；`environment.yml` 是作者整机 conda 导出（见 §6）。
- 作者自述 GAN 训练很不稳定、跨 backbone 更甚，可能要换多个种子才能收敛（`README.md:28`）。
- 论文权重发布在 GitHub release v1.0.0，用 `translator.load_state_dict()` 载入，用法示例见 `eval.py`（`README.md:50`）；另有从 HF hub 恢复的通道 `utils/utils.py:120-140`。
- 入口命令：`python train.py [EXPERIMENT_NAME] --num_points … --epochs …`（`README.md:19-23`），配置在 `configs/[EXPERIMENT_NAME].toml`（`README.md:25`）。

## 2. 五分钟架构

一条数据流贯穿全仓：**语料加载 → 双编码器前向 → N 向翻译器 → 四个判别器（GAN 对抗）→ 多路损失 → 评测**。

```mermaid
flowchart LR
    A["datasets 语料<br/>utils/streaming_utils.py:37-85"] --> B["双编码器<br/>utils/model_utils.py:10-63<br/>sup + unsup 各一"]
    B --> C["每批动态 tokenization<br/>utils/collate.py:82-109"]
    C --> D["N 向翻译器 translator<br/>in_adapter → transform → out_adapter<br/>translators/TransformTranslator.py:59-67"]
    D --> E1["disc（无监督空间）<br/>train.py:516"]
    D --> E2["sup_disc（有监督空间）<br/>train.py:527"]
    D --> E3["latent_disc（transform 后潜空间）<br/>train.py:538"]
    D --> E4["similarity_disc（gram 相似阵）<br/>train.py:550"]
    E1 & E2 & E3 & E4 --> F["GAN 引擎 step()<br/>utils/gan.py:91-108"]
    D --> G["重构/反向重构/VSP/cc 损失<br/>utils/train_utils.py:7-18 / 93-117<br/>train.py:223-234"]
    F --> G
    G --> H["生成器优化器（Adam/AdamW/MuonW）<br/>train.py:46-96"]
    H --> I["评测 eval_loop_<br/>utils/eval_utils.py:336-405"]
```

要点：训练期 sup 批与 unsup 批是**不相交文本切片**（`train.py:433-437`，且 `train.py:135` 有断言），同一文本从不同时过两个编码器——"无监督"体现在这里；翻译器必须在两个方向都重构/翻译（`translators/TransformTranslator.py:92-97`）。实际训练损失是重构 + 反向重构 + VSP + cc 系列 + 四路 GAN 生成损失（`train.py:223-234`）；`utils/train_utils.py:66` 的对比损失是**零消费者死代码**（见 §7）。

## 3. 目录地图

图谱 14 层归并成 8 组：

| 组 | 层 | 一句话 | 代表锚 |
|---|---|---|---|
| 配置 | 第2层 | 六份 TOML 驱动一切：主实验/线性/小容量对照/OT 极简/fMRI 两种口径 | `configs/unsupervised.toml:1`、`configs/ot.toml:1` |
| 翻译器家族 | 第4-7层 | 抽象基类 + 三实现 + 可插拔 transform + 装配枢纽 | `translators/AbsNTranslator.py:7`、`utils/utils.py:21-73` |
| GAN 引擎 | 第8层 | 三族 GAN 步进 + 四类损失 + MuonW 优化器 | `utils/gan.py:91-108`、`utils/muon.py:35` |
| 数据与编码器 | 第3/9层 | 流式语料、动态 tokenization、18 个 HF 编码器短名、分布式微件 | `utils/streaming_utils.py:37-85`、`utils/model_utils.py:10-29` |
| 入口脚本 | 第13层 | train/eval/eval_attribute_extraction/ot_baseline 四入口 | `train.py:301`、`eval.py:23` |
| 评测 | 第12层 | 嵌入级/文本级/检索热图/多标签分类四类指标 + wandb 门面 | `utils/eval_utils.py:96-125`、`utils/wandb_logger.py:46-69` |
| fMRI 支线 | 第10层 | 被试间翻译：预计算 checkpoint + 成对/单视图数据集 | `fmri/data.py:227-330` |
| 数据集构建与外围 | 第11/14层 | Enron/MIMIC 带标签语料构建、TSNE 可视化、反演备样、GIF 合成 | `create_mimic.py:111-115`、`universal.py:107-121` |

## 4. 核心子系统深读

**翻译器家族与 8 种 style**。`AbsNTranslator`（`translators/AbsNTranslator.py:7`）持有 per-encoder 的 `in_adapters/out_adapters` 两个 ModuleDict 与一个 `transform` 槽（`translators/AbsNTranslator.py:21-23`）。`utils/utils.py:21-73` 的 `load_n_translator` 按 `cfg.style` 分派 8 种样式：identity（`utils/utils.py:22`）/ linear（`utils/utils.py:24-30`）两个基线类，加 n_simple / n_double / res_mlp / n_ae / unet / unet1d 六种 TransformTranslator 变体（`utils/utils.py:32-60`）。核心实现 `TransformTranslator` 每编码器配一对 `MLPWithResidual` 适配器（`translators/TransformTranslator.py:52-57`），翻译路径 = in_adapter → transform → out_adapter + 重归一化（`translators/TransformTranslator.py:59-67`）；forward 输出 recons（同空间重构）+ translations（`目标][源` 两层字典，`translators/TransformTranslator.py:92-97`）+ 可选 reps（transform 后潜表示，`translators/TransformTranslator.py:90-91`，latent 判别器吃它）。**注意：8 种 style 里只有 identity/linear/res_mlp 三种能装配成功**，其余 5 种会 AttributeError（§7 坑 1）。

**GAN 引擎**。`utils/gan.py` 三族：VanillaGAN（`utils/gan.py:10`，BCE+R1/R2 梯度惩罚+标签平滑）、LeastSquaresGAN（`utils/gan.py:112`，最小二乘）、RelativisticGAN（`utils/gan.py:152`，real/fake logits 差）。共享 `step()` 编排（`utils/gan.py:91-108`）：先 generator.eval()+判别器训练步（`utils/gan.py:96-99` 按**四元组**解包），再判别器冻结、生成器损失返回给训练循环；判别器步有 `loss_coefficient_disc > 0` 门控，关闭时返回三元组零值（`utils/gan.py:79-83`）。所有随仓配置都用 `gan_style = "least_squares"`（`configs/unsupervised.toml:29`、`configs/linear.toml:29`、`configs/fmri_avg.toml:39`）。MuonW（`utils/muon.py:35`）是 Muon+AdamW 混合优化器：矩阵参数走 Newton-Schulz 正交化动量更新（`utils/muon.py:100-105`），向量/标量走 AdamW（`utils/muon.py:106-115`）；`train.py:62` 优先用 `torch.optim.Muon`（torch 2.0.1 没有它，实际落到 MuonW）。

**训练主循环**。`train.py:301` main：读 TOML 并把七段拍平成单层 namespace（`train.py:303-305`）；先建 sup 编码器与翻译器，再 `add_encoders` 补 unsup 侧（`train.py:376-399`）；四个判别器在 `train.py:516/527/538/550`（无监督 / sup / latent / similarity），其中 latent 判别器输入维度直接用 `cfg.d_adapter`（`train.py:539`）、similarity 判别器用 `cfg.bs`（`train.py:551`）；latent 与 similarity 两个判别器先建 RMSprop 再被同变量名的 Adam 覆盖（`train.py:544` 被 `train.py:548` 覆盖、`train.py:556` 被 `train.py:560` 覆盖——RMSprop 是死代码）。四个 GAN 实例共享同一个 translator 作生成器（`train.py:610/618/626/634`）。`training_loop_`（`train.py:99`）里 `train.py:156/161/167` 三个无条件 `step(`；similarity GAN 的 `step(` 在 `train.py:182`，由 `loss_coefficient_similarity_gen > 0` 门控（`train.py:173`，随仓配置全为 0）。总损失线性组合见 `train.py:223-234`；四个判别器梯度范数监控在 `train.py:241-244`；验证早停 `train.py:648`（`EarlyStopper` 定义在 `utils/eval_utils.py:408-430`），最优模型经 `save_everything` 落盘（`train.py:691`、`utils/utils.py:149-156`）。训练结束把拍平后的配置整体 dump 到输出目录 `config.toml`（`train.py:295-296`、`train.py:719-720`）——**这是 eval 脚本的配置来源，与 configs/ 下带分段的原始文件不同构**（eval 端 `eval.py:25-27` 按拍平格式读）。

**数据与编码器**。`utils/streaming_utils.py:37-85` 按 20 个数据集短名（nq / fineweb 三档 / BeIR 七族 corpus+queries / retrieval 聚合）分发 `load_dataset`；注意 `streaming` 形参默认 False 且 `train.py:422` 不传——"流式"名不副实，实际整库加载后切分。每批文本由 `MultiencoderTokenizedDataset` 动态 tokenization（`utils/collate.py:82-109`），max_length 取 tokenizer 上限与配置的 min（`utils/collate.py:86-89`）。编码器经 `HF_FLAGS` 18 个短名映射到 HF 仓（`utils/model_utils.py:10-29`），未知名直接透传当 repo id（`utils/model_utils.py:33`）。fMRI 模式跳过文本编码器，直接加载预计算的被试嵌入（`train.py:344-374`、`fmri/data.py:227-330`）。

**评测链路**。`eval.py` 复建双编码器+翻译器，跑 `eval_loop_`（`utils/eval_utils.py:336-405`）：嵌入级六指标 mse/cos/std/vsp/cos_var/vsp_var（`utils/eval_utils.py:96-125`）、检索热图与 top-k/rank（`utils/eval_utils.py:213-254`）、经 vec2text inverter 的文本级 BLEU/F1（`utils/eval_utils.py:128-158`，当前入口里 inverters 被置 None 停用，`eval.py:149-150`）、多标签分类（`utils/eval_utils.py:300-333`，由 `eval_attribute_extraction.py:158-167` 接线）。OT 基线 `ot_baseline.py` 完全绕开训练，用 POT 求熵正则 Gromov-Wasserstein（`ot_baseline.py:168-174`）加 emd/sinkhorn（`ot_baseline.py:185-186`）做免训练对照。

**fMRI 支线**。`fmri/data.py` 是全仓风格最新的一段（dataclass + 完整类型注解）：从 `avg_ws_mlp_v1_128_768_sub-XX.pt` / `trial_ws_mlp_v1_128_768_sub-XX.pt` 模板加载两个被试的嵌入（`fmri/data.py:243-245`），avg 口径按随机置换切 overlap 集（`fmri/data.py:262-287`）、trial 口径按刺激标签三元组切（`fmri/data.py:288-326`）；checkpoint 格式（Z_train 9000×128 / Z_test 1000×128 等）由 `fmri/test_load_embeddings.ipynb` 记录并验证标签对齐。训练侧 sup_emb/unsup_emb 直接是被试名（`configs/fmri_avg.toml:10-11`）。

## 5. 新人第一周路线（tour 14 步排 5 天）

- **Day 1 全局**（tour 步 1-2）：读 `README.md`；对比 `configs/unsupervised.toml` 与 `configs/linear.toml`、`configs/small.toml`、`configs/ot.toml`、`configs/fmri_avg.toml` 的段落差异（`configs/unsupervised.toml:1-76` 七段：general/translator/discriminator/train/gan/eval/logging）。动手：改一份 toml 的 `--num_points/--epochs`（命令行 flag 可覆盖任意键，`utils/utils.py:86-101`），跑 `python train.py unsupervised --num_points 2000 --epochs 1`。跑通的前提是补齐 pip 依赖（§6）且能联网拉 HF 数据集与编码器。
- **Day 2 翻译器**（tour 步 3-5）：`translators/AbsNTranslator.py` → `MLPWithResidual.py` → `Discriminator.py` → 三实现 → `translators/transforms/` → `utils/utils.py:21-73` 的 `load_n_translator`。动手：纸上画出 `TransformTranslator.forward` 里 recons/translations/reps 三个输出的形状与键结构（`translators/TransformTranslator.py:69-102`）。
- **Day 3 数据与 fMRI**（tour 步 6-7）：`utils/streaming_utils.py` → `utils/collate.py` → `utils/model_utils.py` → `fmri/data.py` + notebook。动手：单卡脚本里 `load_streaming_embeddings("nq")` 看一眼样本；确认 `process_batch` 的 `{emb}_input_ids` 键约定（`utils/streaming_utils.py:135-145`）。
- **Day 4 引擎与主循环**（tour 步 9-10）：`utils/gan.py` → `utils/muon.py` → `utils/train_utils.py` → `train.py` 通读。动手：对照 `train.py:223-234` 把配置里的 loss_coefficient 逐个乘回损失表达式，理解哪些项实际为 0。
- **Day 5 评测与外围**（tour 步 8/11-14）：`eval.py` → `eval_attribute_extraction.py` → `ot_baseline.py` → `create_enron.py`/`create_mimic.py` → `universal.py`/`process_for_inversion.py`/`make_gif.py` → `utils/dist.py`/`utils/tokenization.py`/`utils/wandb_logger.py`。动手：跑 `python eval.py <run目录> --flip`（读训练另存的 config.toml）；注意 enron 属性评测缺本地文件跑不起来（§7 坑 13）。

## 6. 构建与测试

- **环境**：`environment.yml` 是作者整机 conda 导出：`_anaconda_depends=2023.07`（`environment.yml:6`）、508 行硬编码 `prefix: /home/rishi/anaconda3`（作者机器路径，`environment.yml:508`）。直接 `conda env create` 大概率失败且没意义——**代码真正依赖的 wandb / POT(ot) / mvlearn / cde / accelerate / diffusers / sentence-transformers / beir / vec2text / evaluate 在该文件里全部 0 命中**，且 torch 是 CPU 构建（`environment.yml:380`）。实践做法：自建 python 3.11 + torch≥2.0，再 pip 装 accelerate、sentence-transformers、datasets、diffusers、beir、vec2text、wandb、POT、nltk、evaluate、scikit-learn、seaborn、toml。
- **无 setup**：仓里没有 `setup.py`/`pyproject.toml`，不存在 `pip install -e .`；脚本是仓根相对路径运行（`train.py:303` 写死 `configs/…`）。
- **无 tests**：没有任何测试目录；唯一"验证"是 `fmri/test_load_embeddings.ipynb` 的断言单元。
- **入口命令**以 `README.md:19-23` 为准；fMRI 的 `configs/fmri_trial.toml` 当前**解析不了**（§7 坑 3），`python train.py fmri_trial` 会在 `train.py:303` 的 `toml.load` 处报错；fmri_avg 正常。fMRI 还需要先拿到预计算的 `.pt` checkpoint（仓内无、需向作者要或自行生成），`fmri/data.py:77-81` 找不到文件会显式报 FileNotFoundError。

## 7. 设计哲学与坑

**设计取舍**（标「推断」者为从代码与 README 推断，论文未在代码内自证）：
- **N 向而不是两两翻译器**：所有空间先经 in_adapter 汇入共享 d_adapter 维潜空间、共享 transform、再由 out_adapter 投回各自空间（`translators/TransformTranslator.py:59-67`）——加一个编码器只加一对适配器（`translators/TransformTranslator.py:43-50`），组合复杂度从 O(N²) 降到 O(N)。「推断：这也是"通用几何"论点的架构化身——潜空间只有一个，翻译=绕经公共枢纽」。
- **GAN 而不是 Procrustes/OT**：Procrustes/OT 是单次求解的线性/传输对齐，表达能力受限于刚体/传输方案；本仓把它们降级为对照组（`translators/LinearTranslator.py:28` 单层线性、`ot_baseline.py:168-186` OT 三法），主方法用非线性翻译器+对抗训练在**无配对样本**约束下拟合分布。OT 基线代码本身就是论文的对照实验（`ot_baseline.py:130/133` 的方法列表随维度是否相等切换）。
- **VSP 损失的动机**：`vsp_loss_fn` 同时惩罚"输出空间内两两内积"与"输出对输入的交叉内积"相对输入 gram 阵的偏离（`utils/train_utils.py:99-107`）——直接把"保持语义关系"写成可优化的软约束。「推断：VSP = vector space preservation，对应论文里保持几何结构的正则」。
- **无监督性**：sup/unsup 用不相交切片，训练中任一文本只被一个编码器编码过（`train.py:433-437` + `train.py:135` 断言），翻译器从无配对信号中学跨空间映射。

**坑清单**（编号沿用，前 6 条任务书已核实、此处复核一致，后若干条为本轮新发现）：
1. **5 种 style 装配必炸（新发现，重大）**：`TransformTranslator._make_adapters` 读 `self.transform.in_dim/out_dim`（`translators/TransformTranslator.py:55-56`），但全仓只有 `MLPWithResidual` 定义这两个属性（`translators/MLPWithResidual.py:27-29`）；n_simple（`utils/utils.py:32-33`）/n_double/n_ae（`utils/utils.py:34-41/51-56`）的 nn.Linear/nn.Sequential 与 unet/unet1d（`utils/utils.py:57-60`、`translators/transforms/UNetTransform.py:35-38`、`translators/transforms/UNet1dTransform.py:34-35`）都没有 → 构造即 AttributeError。8 选 3：随仓 6 份配置恰好只用 identity/linear/res_mlp。
2. `translators/AbsNTranslator.py:15-16`：`if d_adapter is None: d_adapter = d_model`——`d_model` 未定义，真传 None 会 NameError（IdentityBaseline 传 0、LinearTranslator 传 -1 绕过）。
3. **`configs/fmri_trial.toml` 不是合法 TOML（已实测）**：`configs/fmri_trial.toml:101-102` 两行未注释的裸 `python train.py fmri_avg …` 命令，标准库 tomllib 在 line 101 直接报 `TOMLDecodeError: Expected '=' after a key`（`configs/fmri_trial.toml:97-98` 的注释命令没问题）。
4. `translators/LinearTranslator.py:22-25`：回退分支 `src_dim, tgt_dim = dims[0]` 对 int 解包必 TypeError。
5. `make_gif.py:44-53`：`download_files` 返回从未填充的空 `keys` 集合（且 `make_gif.py:87` 硬编码 `softmax=True`，第三个命令行参数被忽略）。
6. 判别器优化器死代码：`train.py:544`/`train.py:556` 的 RMSprop 分别被 `train.py:548`/`train.py:560` 的 Adam 覆盖。
7. **RelativisticGAN 必炸 + 漏 scheduler（新发现）**：`_step_discriminator` 返回三元组（`utils/gan.py:171`），`step()` 按四元组解包（`utils/gan.py:96`）必然 ValueError；且它不像 Vanilla 那样调 `discriminator_scheduler.step()`（对比 `utils/gan.py:67`）。随仓配置全用 least_squares，不触发。
8. **similarity GAN 维度不匹配（新发现）**：输入是两个 (bs,bs) gram 阵沿 dim=1 拼成的 (bs,2bs)（`train.py:183-184`），而 similarity 判别器 `latent_dim=cfg.bs`（`train.py:551`，首层 Linear 在 `translators/Discriminator.py:14`）——真开 `loss_coefficient_similarity_gen>0` 会形状崩溃；当前被所有配置的 0 系数（`configs/unsupervised.toml:60` 等）+ `train.py:173` 门控掩盖。
9. **对比损失死代码（新发现）**：`contrastive_loss_fn`（`utils/train_utils.py:66-91`）与 `uni_loss_fn`（`utils/train_utils.py:42-46`）全仓零消费者；`train.py:25` 只导入 rec/trans/vsp/get_grad_norm。
10. **死模块/死常量（新发现）**：`utils/cluster.py` 整文件零导入者（cde 懒加载白准备）；`utils/model_utils.py:7` `MODEL_PATH` 零引用；`utils/utils.py:7` 的 `TensorDataset` 导出无人用（但 `DataLoader` 正是经这行 star-import 进 `train.py` 的——train.py 自己没 import DataLoader）。
11. **LSGAN 标签约定与 Vanilla 相反（新发现）**：LeastSquaresGAN 把 real 推向 0、fake 推向 1（`utils/gan.py:122-123`），与父类 real=1/fake=0（`utils/gan.py:43-44`）相反；各自内部自洽，跨类比较判别器 logits 时要小心。另 Vanilla 的 `disc_acc_real/acc_fake` 统计的其实是**分错**比例（`utils/gan.py:48-49`）；LSGAN 那两个才是真准确率（`utils/gan.py:125-126`）。`utils/gan.py:120-121` 在 LSGAN 里定义的 labels 变量从未使用。
12. **environment.yml 三重失真（新发现）**：作者机器 prefix（`environment.yml:508`）+ CPU 版 torch（`environment.yml:380`）+ 代码真依赖全缺失（wandb/ot/mvlearn/cde/accelerate/diffusers/sentence-transformers/beir/vec2text/evaluate 均 0 命中）。
13. **enron 属性评测缺本地文件（新发现）**：`eval_attribute_extraction.py:78` 读 `email_to_index.json`（仓根）、`eval_attribute_extraction.py:80` 读 `email_structure.txt`——两者都不在仓里；`create_enron.py:76` 写出的是 `data/email_to_index.json`，路径也对不上。
14. **eval 是直推式切片（新发现）**：eval 的 unsupset 取 `[num_points, num_points+val_size)`（`eval.py:117`），与训练 unsup 切片 `[num_points, 2·num_points)`（`train.py:434`）重叠——评测文本训练期见过（单编码器侧）；由于训练期无配对，不构成监督泄漏，但报告数字时须知道这不是全新文本。
15. **外围小雷（新发现）**：`universal.py:78` 对 int 取 `len(cfg.val_size)`（unsup_points 分支必 TypeError）；`process_for_inversion.py:192` 首批处理完即 `exit()` 只产出一批；`train.py:295`/`train.py:719` 用字符串拼接 `save_dir + 'config.toml'`，依赖配置里 save_dir 以 `/` 结尾（`configs/unsupervised.toml:75` 等恰好都满足）；fMRI 的 `load_fmri_paired_splits`/`make_single_view_datasets`（`fmri/data.py:137/208`）项目内零消费者（notebook 有等价手写逻辑）。

## 8. 深入索引

- `../explain/explain-01-translator-family.md` —— 翻译器家族全谱：抽象基类、三实现、8 种 style 装配与"只有 3 种能用"的真相。
- `../explain/explain-02-gan-engine.md` —— GAN 引擎：三族损失与标签约定、step 编排、门控零值、MuonW。
- `../explain/explain-03-training-loop.md` —— 训练主循环：数据装配、四判别器四 GAN、损失合成、早停与产物落盘。
- `../explain/explain-04-data-and-encoders.md` —— 数据与编码器：20 短名语料、动态 tokenization、18 编码器映射、分布式微件。
- `../explain/explain-05-eval-and-ot-baseline.md` —— 评测链路与 OT 基线：四类指标、直推切片、带标签语料构建。
- `../explain/explain-06-fmri-and-periphery.md` —— fMRI 支线与外围：被试间翻译、TSNE 通用几何图、反演备样、wandb 日志与配置全表。
- 图谱：仓内 `.understand-anything/knowledge-graph.json`（181 节点/403 边/14 层/14 步 tour，commit 5efb3c0）。
- DeepWiki 页：`../deepwiki/`（同仓知识库目录，含 overview/configuration/gan-framework 等章节页）。
