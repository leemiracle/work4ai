# explain-09 · 预处理器防御（图谱层 11，29 文件）

> 覆盖 `art/defences/preprocessor/` 全部 29 个入图文件。预处理防御是挂在估计器 predict/fit 入口处的变换（`Preprocessor.__call__`），与 explain-10 的 `art/preprocessing/`（无防御语义的标准化等）相对。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`；论文标题按 docstring Paper link 经 arXiv API 现查（2026-12-07）。

## 1. 角色定位

层 11 是防御侧的**输入端防线**：在数据到达模型前做一次变换，磨掉对抗扰动。基类 `Preprocessor`（`art/defences/preprocessor/preprocessor.py:36`）给出三件事——`__call__ :84`（变换入口，返回 `(x, y)`）、`fit :94`（多数防御 `is_fitted=True` 免拟合）、`estimate_gradient :103-113`（**默认恒等**——不可导防御在反传时被当透明层，docstring 自述"most often replacing the computation performed by the defence with the identity function"）。29 文件分三组：**训练增强类** CutMix／Cutout／Mixup（各 numpy＋PyTorch＋TF 三件套，9 文件，`cutmix/cutmix.py:42` 等）；**输入净化类**（位深压缩、中值滤波、JPEG/MP3/视频重编码、重采样、温度计编码、全变分最小化、PixelDefend，`feature_squeezing.py:41` 等）；**标签侧类**（LabelSmoothing 改标签不动输入，`label_smoothing.py:40`；GaussianAugmentation 训练期加噪翻倍数据，`gaussian_augmentation.py:38`）。另有两个框架基类：`PreprocessorPyTorch :138` 与 `PreprocessorTensorFlowV2 :246`（`preprocessor.py`），为 torch/tf 版防御提供 `estimate_forward` 梯度通道。

## 2. 内部结构

**基类三层**：`Preprocessor(abc.ABC) :36`——抽象 `forward :127-135`（子类实现真正变换），构造参数 `apply_fit/apply_predict :46` 控制该防御在 fit 与 predict 阶段是否生效；`PreprocessorPyTorch :138`——子类写 `forward :156`（torch 张量进出的可导实现）与 `estimate_forward :166`（梯度估计用的近似前向），基类 `__call__ :186` 负责 numpy↔torch 转换；`PreprocessorTensorFlowV2 :246` 对称（`forward :253`／`estimate_forward :263`）。

**三件套家族**：CutMix（论文 arXiv 1905.04899）把一张图的一块矩形区域贴进另一张图、标签按面积比例混合——`__call__ :84` 强制要求标签（`cutmix/cutmix.py:94-95`），输出的 y 是**概率向量**（`:91-92`），且输入统一折到 NFHWC（`:108-115`，支持 NCHW/NHWC/NCFHW/NFHWC 四形态）；`CutMixPyTorch :45`（`cutmix/cutmix_pytorch.py:94` 的 forward）与 `CutMixTensorFlowV2 :45`（`cutmix/cutmix_tensorflow.py:87`）是框架版。Cutout（arXiv 1708.04552）随机遮方形区域：`cutout/cutout.py:77`；TF 版带模块级 `random_cutout`（`cutout/cutout_tensorflow.py:142`）。Mixup（arXiv 1710.09412）线性混合两样本与标签：`mixup/mixup.py:77`、`MixupPyTorch`（`mixup/mixup_pytorch.py:87`）。三个模块头部统一引用 1803.09868（威胁模型综述）与 1902.06705（评测方法）——docstring 自述定位是「按威胁模型评估这些防御」。

**输入净化单件**：`FeatureSqueezing :41`（arXiv 1704.01155）按 `bit_depth=8 :57` 压位深（`feature_squeezing.py:75`）；`SpatialSmoothing :42`（同篇论文）做 `window_size=3 :57` 的中值滤波（`art/defences/preprocessor/spatial_smoothing.py:80`），PyTorch 版 forward 在 `spatial_smoothing_pytorch.py:159`；`JpegCompression :46` 双论文（1705.02900＋1608.00853）、`quality=50 :67`、经 PIL `_compress :92`；`Mp3Compression :41`（arXiv 1801.01944，音频）与 `VideoCompression :42`（`video_format :55` 必填、`constant_rate_factor=28 :56`）是重编码家族；`Resample :39`（arXiv 1809.10875）按 `sr_original/sr_new :51-52` 重采样音频对抗时序依赖；`ThermometerEncoding :45`（`num_space=10 :61`）把像素展开成温度计码（`_perchannel :100`）且**手写解析梯度**（`estimate_gradient :118`——不用基类恒等近似）；`TotalVarMin :46` 是唯一做优化的防御（`variance_minimization.py:95` 的 `__call__` → `_minimize :119-140` 逐通道 `scipy.optimize.minimize`，`:130-137`，损失与解析导数在 `_loss_func :143`／`_deri_loss_func :162`）；`PixelDefend :47`（arXiv 1710.10766）构造带 `pixel_cnn :64`（生成模型）与 `eps=16 :63`，把输入向生成模型学到的流形投影（`pixel_defend.py:87`）。

**标签/数据侧两件**：`LabelSmoothing :40` 只动 y（`label_smoothing.py:72`，`max_value=0.9 :57`，默认 `apply_fit=True/apply_predict=False :58-59`）——把 one-hot 的 1 压到 `max_value`、余量均摊到其它类，是纯标签正则；`GaussianAugmentation :38` 无 paper link——`sigma=1.0 :57` 加噪，`augmentation=True :58` 时按 `ratio :59` 复制带噪样本扩充训练集，且**硬约束 `apply_fit=True` 且 `apply_predict=False`**（`:78-80`，构造期就 raise： augmentation=True 但 apply_fit=False 且 apply_predict=True 直接 ValueError）。这两件与三件套的区别在作用对象：CutMix 系同时改 x 和 y，LabelSmoothing 只改 y，GaussianAugmentation 只在训练集上改 x 的分布。

**导出面**：三个家族目录各有 `__init__.py`（`cutmix/__init__.py` 等），把 numpy/PyTorch/TF 三实现统一从包根导出——用户按框架挑类名后缀（如 `CutMixPyTorch`）即可，目录结构即 API 文档。

## 3. 外部连接

- **对估计器（层 6/8）**：所有 `BaseEstimator` 构造参数 `preprocessing_defences` 收纳本层对象，经 `_apply_preprocessing`（`art/estimators/estimator.py:295`）在每次 predict/loss 前调用——挂载点在估计器，语义在防御。
- **对白盒攻击（层 3/4）**：`estimate_gradient`（`art/defences/preprocessor/preprocessor.py:103-113`）被 `_apply_preprocessing_gradient`（`art/estimators/estimator.py:393`）在反传链上调用——**梯度攻击穿过防御**走的就是这条恒等/近似通道；认证线对此次序敏感（explain-07 第 3 节的 warning）。
- **对毒缓解（层 10）**：`Mp3CompressionPyTorch` 构造内嵌 `CompressionPyTorchNumpy(torch.autograd.Function)`（`mp3_compression_pytorch.py:87`）——forward 转 numpy 调 `compression_numpy :95`、backward 转 `estimate_gradient :102`，把 numpy 版防御桥进 torch autograd；这是「numpy 实现 → torch 可导包装」的复用模式。
- **对 trainer（层 13）**：CutMix/Cutout/Mixup/GaussianAugmentation 的 `apply_fit=True` 语义即为对抗训练服务——`AdversarialTrainer`（explain-11）与数据增强在此合流。
- **对评测（层 15）**：`EvasionAttack` 报告的鲁棒性曲线若不声明预处理防御，数字不可比——模块头统一引用 1902.06705 即为此口径。

## 4. 数据流

**净化流（predict 期）**：输入 x → 估计器 `_apply_preprocessing` → 防御 `__call__`（如 `art/defences/preprocessor/spatial_smoothing.py:80` 中值滤波）→ 模型。**梯度回传流**：攻击算出的梯度 → `estimate_gradient` → 基类默认原样返回（`art/defences/preprocessor/preprocessor.py:113`）→ 攻击在「防御后」的梯度上更新。torch 版走真反传：`estimate_gradient :213-227` 把 x 包成 `requires_grad=True` 张量（`:217`）、过 `estimate_forward :220`、`backward(grad) :221`、形状校验（`:224-225`）——`estimate_forward` 是防御的**可导近似**（如把离散重编码近似成连续函数），防御真实效果与梯度近似之间的差就是黑盒盲区。

**优化型防御流（TotalVarMin）**：`__call__ :95` 生成随机保留 mask → 逐通道解一个小规模优化：`minimize(_loss_func, z0, args=(x, mask, norm, lamb), method=self.solver, jac=_deri_loss_func) :130-137`——输出是与原图接近、总变分最小的干净化图。代价是逐样本逐通道调用求解器，批量推理慢。

**训练增强流（fit 期）**：CutMix 的 `__call__ :84` 在批内配对样本、随机矩形区域交换，标签按区域面积比例凸组合（概率向量输出，`cutmix.py:91-92`）；GaussianAugmentation 在 fit 期把 `(x, y)` 扩成 `(x∪noisy(x), y∪y)`（`gaussian_augmentation.py:91`）。两类的 `apply_predict=False` 默认值保证推理路径不变形。

**MP3 桥接流**：`Mp3CompressionPyTorch.forward :108` 收 torch 张量 → 内嵌 `Function.forward :93-96` 拆成 numpy → 复用 numpy 版 `compression_numpy` → 包回 `input.new(result)`；反传 `Function.backward :99-104` 调 numpy 版 `estimate_gradient`。一套压缩内核同时服务 numpy 与 torch 两个前端。

## 5. 设计决策

- **防御统一为「可调用对象＋梯度估计」二元组**：`__call__ :84`＋`estimate_gradient :103-113` 的合同让任何防御都能透明插进白盒攻击链——不可导防御用恒等梯度是**有意的近似**（docstring 明示），不是缺陷；`ThermometerEncoding` 手写解析梯度（`:118`）说明该合同允许更认真的实现。
- **numpy 主实现＋框架薄包装**：三件套与 mp3/video/spatial 都以 numpy 版为语义权威，torch/tf 版只做 autograd 桥（`mp3_compression_pytorch.py:87-106` 的闭包 Function 是最典型）——单一语义源、双前端复用。
- **apply_fit/apply_predict 双闸门**：构造期声明（`:46`）＋构造期校验（`gaussian_augmentation.py:78-80`）把「训练增强」与「推理净化」两类防御在同一基类下分流——混淆两者会直接 ValueError。
- **文档引用威胁模型而非只引方法论文**：cutmix/cutout/mixup 头部都带 1803.09868＋1902.06705——防御的存在意义依赖威胁模型声明，这是 ART 防御文档的统一立场。
- **TotalVarMin 选 scipy 而非框架优化器**（`:130-137`）：防御在输入空间解小问题，与模型训练图无关，numpy 生态更直接——代价是与 GPU 流水线脱节。

## 6. 新人提示

- **默认 `estimate_gradient` 是恒等**（`art/defences/preprocessor/preprocessor.py:103-113`）：白盒攻击下「加了防御还被打穿」可能只是梯度近似失真——先确认你的防御有没有 honest 的梯度实现（`thermometer_encoding.py:118` 是正面例子）。
- `PreprocessorPyTorch.estimate_forward :166` 与 `forward :156` 不是一回事：前者是给梯度估计用的近似前向，二者差距大时攻击梯度和真实防御效果严重脱节。
- CutMix 必须给 y（`cutmix.py:94-95`）且返回概率标签（`:91-92`）——下游损失要能吃软标签，否则静默错。
- `GaussianAugmentation` 的 augmentation 模式强制 fit-only（`gaussian_augmentation.py:78-80`）——想在推理期加噪必须把 augmentation 设 False。
- `TotalVarMin` 逐通道 scipy 求解（`variance_minimization.py:129-137`）在大图上是性能陷阱；`solver` 参数选错会直接数值发散。
- `VideoCompression` 的 `video_format :55` 是必填关键字参数（签名带 `*`）——不传构造直接报 TypeError。
- 防御挂到 `PyTorchRandomizedSmoothing`（explain-07）会触发噪声次序警告——防御链与认证的兼容性要单独验证。
- mp3/video/jpeg 三件重编码防御对**音频/视频**形态各有专攻（`mp3_compression.py:41`/`video_compression.py:42`/`jpeg_compression.py:46`），互相不通用——用错媒体类型的防御等于没防。
- `FeatureSqueezing` 的 `bit_depth`（`feature_squeezing.py:57`）越小越抗扰但精度损失越大，论文口径（1704.01155）里它同时是**检测器**（squeeze 前后预测不一致即报警）——ART 这里只实现了变换半边，检测半边要自己在应用层拼。
- `PixelDefend` 需要外部训练好的 `pixel_cnn :64` 才有意义，`eps :63` 控制向流形投影的步数预算——没有生成模型时传入 None 只是占位，防御不生效。
- 温度计编码（`thermometer_encoding.py:45`）改变输入维度（每通道乘 `num_space :61`）——挂载后模型的 input_shape 也要相应重建，这是所有防御里唯一动维度的，迁移成本最高。
