# explain-01 · 翻译器家族（translators/ + load_n_translator）

## 1 角色定位

翻译器家族是 vec2vec 的**生成器本体**：它接收「嵌入名 → 批张量」字典，输出同空间重构（recons）与跨空间翻译（translations），四个 GAN 实例全部拿同一个 translator 当生成器（`train.py:610`）。家族由一个抽象基类、三个实现、三个可插拔 transform 组成，装配入口是 `utils/utils.py:21-73` 的 `load_n_translator`——按 `cfg.style` 字符串分派 8 种样式：identity / linear 两个基线类（`utils/utils.py:22-30`），加 n_simple / n_double / res_mlp / n_ae / unet / unet1d 六种 TransformTranslator 变体（`utils/utils.py:32-60`），未知 style 直接 `raise ValueError`（`utils/utils.py:62`）。随仓 6 份配置只用 identity / linear / res_mlp 三种（如 `configs/unsupervised.toml:18` 的 `style = 'res_mlp'`、`configs/linear.toml:18` 的 linear）——这不是偶然，见 §5 的装配炸弹。

## 2 内部结构

**AbsNTranslator**（`translators/AbsNTranslator.py:7`，继承 nn.Module + ABC + PyTorchModelHubMixin——最后者带来 `save_pretrained`/`from_pretrained` 能力）只存三样东西：per-encoder 的 `in_adapters` / `out_adapters` 两个 ModuleDict 与一个 `transform = None` 槽（`translators/AbsNTranslator.py:21-23`）；两个抽象方法 `_make_adapters` 与 `forward`（`translators/AbsNTranslator.py:25-31`）留给子类。构造函数里 `if d_adapter is None: d_adapter = d_model`（`translators/AbsNTranslator.py:15-16`）——`d_model` 是未定义名字，真传 None 必 NameError（现存子类都传具体值绕过：IdentityBaseline 传 0/0，`translators/IdentityBaseline.py:12`；LinearTranslator 传 -1/-1，`translators/LinearTranslator.py:26`）。

**TransformTranslator** 是主力实现。构造时对每个编码器调 `_make_adapters(dims)` 生成一对适配器挂进两个 ModuleDict（`translators/TransformTranslator.py:30-33`）。`_make_adapters`（`translators/TransformTranslator.py:52-57`）返回一对 `MLPWithResidual`：入适配器 `dims → transform.in_dim`，出适配器 `transform.out_dim → dims`——注意维度直接读自 transform 对象的属性。核心三步走：`_get_latents` = in_adapter + transform（`translators/TransformTranslator.py:59-61`），`_out_project` = out_adapter + 可选重归一化（`translators/TransformTranslator.py:63-67`），`translate_embeddings` 把两步串起来供评测直调（`translators/TransformTranslator.py:36-41`）。

**MLPWithResidual**（`translators/MLPWithResidual.py:14`）是适配器与 res_mlp transform 共用的残差 MLP。`add_residual`（`translators/MLPWithResidual.py:5-11`）在维度不齐时零填充或截断输入再加——即残差连接不要求等宽。三段式层堆叠：首层 Linear+SiLU 且 norm 被注释掉（`translators/MLPWithResidual.py:42-50`，注释在 :48），中间层 Linear+SiLU+norm+Dropout(0.1)（`translators/MLPWithResidual.py:51-59`），末层双层 Linear 夹 Dropout（`translators/MLPWithResidual.py:60-68`）。forward 在**每一层之后**都加残差（`translators/MLPWithResidual.py:95-99`），最后过可选 output_norm（`translators/MLPWithResidual.py:101-102`）。权重初始化支持 kaiming/xavier/orthogonal 三选（`translators/MLPWithResidual.py:75-93`），且每初始化一个 Linear 都会 print（`translators/MLPWithResidual.py:78`）。它是全家族**唯一**定义 `self.in_dim` / `self.out_dim` 的模块（`translators/MLPWithResidual.py:27-29`）——这一点是家族里最重要的隐藏契约。

**两个基线实现**。IdentityBaseline 的 `translate_embeddings` 原样返回输入（`translators/IdentityBaseline.py:14-17`），`_make_adapters`/`add_encoders` 都是 pass 桩（`translators/IdentityBaseline.py:19-23`），forward 构造 `[target][source]` 两层字典把输入直接塞进去（`translators/IdentityBaseline.py:35-41`）——它就是"翻译器=什么都不做"的下界对照。LinearTranslator 持单个 `nn.Linear(src_dim, tgt_dim)`（`translators/LinearTranslator.py:28`），forward 对每个嵌入加 10 的随机幂次噪声（`translators/LinearTranslator.py:47-49`，`noise_level = 10 ** noise_pow` 在 :49）再翻译，输出可选重归一化（`translators/LinearTranslator.py:62-67`）。

**Discriminator** 虽在 translators/ 目录下但属于 GAN 引擎侧：首层 Linear 从 latent_dim 到 discriminator_dim（`translators/Discriminator.py:14`），中间 SiLU+Linear+LayerNorm+Dropout 堆叠（`translators/Discriminator.py:16-20`），末层 SiLU+Linear 映到 1 维 logits（`translators/Discriminator.py:21-22`），depth==1 时退化成单 Linear（`translators/Discriminator.py:25`）。首层维度 latent_dim 由调用方决定——四个判别器各不相同（见 explain-02/03）。

## 3 外部连接

- **上游**：`load_n_translator(cfg, encoder_dims)` 从 TOML 配置拿全部超参（style/d_adapter/d_transform/transform_depth/norm_style/weight_init/depth，`utils/utils.py:43-49`）；train.py 在 sup 侧先建翻译器（`train.py:376-382`），再对 unsup 侧调 `add_encoders(unsup_dim, overwrite_embs=[cfg.unsup_emb])`（`train.py:399`）——`add_encoders` 对已存在且不在 overwrite 名单里的编码器跳过（`translators/TransformTranslator.py:43-50`）。
- **下游**：训练循环 `translator(ins, noise_level=..., include_reps=True)`（`train.py:151-153`）；评测 `translate_embeddings` 被热图与 top-k 指标直调（`utils/eval_utils.py:217`）。
- **HF hub**：`load_translator_from_hf` 从本地目录或 hub 下载 model.safetensors + config.json，用存下的 cfg 重建 translator 再 `load_state_dict(state_dict, strict=False)`（`utils/utils.py:120-140`，strict=False 在 :139）——论文 release 权重（`README.md:50`）走这条路。
- **transform 插件**：AbsTransform 是空壳抽象（`translators/transforms/AbsTransform.py:5`），UNetTransform 把嵌入 reshape 成 (src//32, 32) 的"图像"喂 diffusers UNet2DModel（`translators/transforms/UNetTransform.py:12-13`，六段通道 :17，第 5 块带注意力 :23），出口接 Linear 投影回目标维（`translators/transforms/UNetTransform.py:38`）；UNet1dTransform 同构但按 1D 序列处理（`translators/transforms/UNet1dTransform.py:11-13`，投影 :35，view 断言 :40）。

## 4 数据流

一次 forward（`translators/TransformTranslator.py:69-102`）：

1. 训练态且 noise_level>0 时给输入加噪并重归一化（`translators/TransformTranslator.py:86-88`）；
2. 每个输入嵌入过 in_adapter+transform 得潜表示 `noisy_rep`（`translators/TransformTranslator.py:89`），`include_reps=True` 时收集进 reps（`translators/TransformTranslator.py:90-91`）——latent 判别器吃的正是它；
3. 对每个目标空间：目标==源 → recons（`translators/TransformTranslator.py:93-94`）；目标≠源 → translations[target][source]（`translators/TransformTranslator.py:95-97`）——注意**同一个潜表示**只过对应目标的 out_adapter，重构与翻译共享编码路径；
4. 返回二元或三元组（`translators/TransformTranslator.py:99-102`），训练循环按 `process_batch` 的 `{emb}_` 键约定拆包（`utils/streaming_utils.py:135-145`）。

## 5 设计决策

- **N 向枢纽架构（推断）**：所有空间先汇入 d_adapter 维公共潜空间再投出（`translators/TransformTranslator.py:59-67`），加编码器只加一对适配器（`translators/TransformTranslator.py:43-50`）——两两翻译器要 O(N²) 个模型，枢纽只要 O(N) 对适配器；这也是论文"通用几何"论点的架构化身。
- **装配炸弹（重大坑）**：`_make_adapters` 读 `self.transform.in_dim` / `out_dim`（`translators/TransformTranslator.py:55-56`），但全家族只有 MLPWithResidual 定义这两个属性（`translators/MLPWithResidual.py:27-29`）。n_simple 的裸 nn.Linear（`utils/utils.py:33`）、n_double/n_ae 的 nn.Sequential（`utils/utils.py:35/52`）、unet/unet1d 的 AbsTransform 子类（`utils/utils.py:58-60`；`translators/transforms/UNetTransform.py:35-38` 只定义 internal_dim/reshape_factor/project）全都没有 → 构造即 AttributeError。**8 种 style 实际只有 3 种可用**，恰好是全部随仓配置用的那三种——推测 unet 系是未走通的探索分支。
- **重构与翻译共享路径（推断）**：recons 也是绕潜空间一圈的产物（`translators/TransformTranslator.py:93-94`），不是 skip 连接——重构损失因此同时约束 in/out 适配器与 transform 三者，充当自监督锚。
- **每层残差 + 无需等宽**（`translators/MLPWithResidual.py:5-11`、`translators/MLPWithResidual.py:95-99`）：适配器要跨 768/1024 等不同嵌入维，add_residual 的零填/截断让同一结构通吃。首层 norm 被注释（`translators/MLPWithResidual.py:48`）——推断为了避免 BatchNorm/LayerNorm 在浅层抹掉嵌入的尺度信息。
- **LinearTranslator 的回退分支是坏的**：`src_dim, tgt_dim = dims[0]` 对 int 解包必 TypeError（`translators/LinearTranslator.py:22-25`）；成对分支还断言两维相等（`translators/LinearTranslator.py:19`），所以线性基线只在等维空间对之间可用。
- **噪声注入哲学**：LinearTranslator 的 10^uniform 幂次噪声（`translators/LinearTranslator.py:47-49`）与 TransformTranslator 的 noise_level+重归一化（`translators/TransformTranslator.py:86-88`）目的相同——推断为防判别器轻易区分"真嵌入/翻译嵌入"的尺度痕迹。

## 6 新人提示

- 读代码顺序：`translators/AbsNTranslator.py` → `translators/TransformTranslator.py` → `translators/MLPWithResidual.py`，最后 `utils/utils.py:21-73` 的分派表；三个 transforms/ 文件了解即可（装不起来）。
- 想复现实验只碰 `configs/*.toml` 的 `[translator]` 段；换 style 前先确认是不是那 3 个可用值之一。
- 调试形状问题时记住两个维度事实：适配器宽度由 transform 的 in_dim/out_dim 决定（`translators/TransformTranslator.py:55-56`），而 UNetTransform 断言输入维被 32 整除（`translators/transforms/UNetTransform.py:37`）。
- `load_state_dict(strict=False)`（`utils/utils.py:139`）意味着权重缺胳膊少腿不报错——载入 release 权重后打印一下 translator 参数树核对。
- IdentityBaseline 的 forward 不返回 reps（`translators/IdentityBaseline.py:31` 类型注解就是二元组），凡 `include_reps=True` 的调用路径（如 `train.py:151-153`）不能配 identity style。
