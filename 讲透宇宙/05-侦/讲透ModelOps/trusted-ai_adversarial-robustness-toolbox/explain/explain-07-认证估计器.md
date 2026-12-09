# explain-07 · 认证估计器（图谱层 9，34 文件）

> 覆盖 `art/estimators/certification/` 全部 34 个入图文件。攻击回答「这个扰动能不能骗过模型」，认证回答「在这半径内**任何**扰动都骗不过——可证」。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`；论文语义按 docstring Paper link 经 arXiv API 现查（2026-12-07）。

## 1. 角色定位

层 9 是仓里唯一的**可证明鲁棒性**层，五条技术路线并排：①随机平滑（在输入加高斯噪声、用噪声下预测的统计计数给证书，`art/estimators/certification/randomized_smoothing/randomized_smoothing.py:38`）；②去随机平滑（把图像切成列/块逐个消融再聚合，对**补丁攻击**给证书，`art/estimators/certification/derandomized_smoothing/derandomized.py:33`）；③区间界传播（区间算术逐层推上下界，`art/estimators/certification/interval/interval.py:418`）；④DeepZ zonotope 传播（中心＋误差矩阵的仿射形式，`art/estimators/certification/deep_z/deep_z.py:88`）；⑤ObjectSeeker（检测器专用的掩码型补丁隐藏防御，`art/estimators/certification/object_seeker/object_seeker.py:60`）。随机平滑一族最厚——mixin＋三框架实现＋三个训练变体（MACER／SmoothAdv／SmoothMix）共 14 文件；它们都在「普通分类器」外包一层，predict 语义被改写成「噪声预测投票」，因此同时还是**训练方法**（fit 即鲁棒训练）。`abstain.py` 是全层最小的成员：只给分类器一个「弃权」能力（`art/estimators/certification/abstain.py:34`），供证书不足时输出全零（`abstain :39-44`）。

## 2. 内部结构

**随机平滑主干**：`RandomizedSmoothingMixin(ABC)`（`art/estimators/certification/randomized_smoothing/randomized_smoothing.py:38`，论文《Certified Adversarial Robustness via Randomized Smoothing》，arXiv 1902.02918，`:21`）定义四个原语——`_noisy_samples :182`（对 x 加高斯噪声抽 n 份）、`_prediction_counts :201`（噪声样本的类别计数）、`_lower_confidence_bound :224-234`（statsmodels `proportion_confint` 的 Clopper-Pearson beta 法下界，`:232-234`）、`certify :149-180`。三框架实现挂到对应 wrapper 上：`PyTorchRandomizedSmoothing`（`art/estimators/certification/randomized_smoothing/pytorch.py:51`）、TF 版（`art/estimators/certification/randomized_smoothing/tensorflow.py:51`）、numpy 版（`art/estimators/certification/randomized_smoothing/numpy.py:50`）。三个训练变体都**继承 PyTorch 版**再覆写 fit：`PyTorchMACER`（`art/estimators/certification/randomized_smoothing/macer/pytorch.py:48`，MACER，arXiv 2001.02378，参数 `beta/gamma/lmbda/gauss_num :55-60`）、`PyTorchSmoothAdv`（`art/estimators/certification/randomized_smoothing/smooth_adv/pytorch.py:52`，arXiv 1906.04584）、`PyTorchSmoothMix`（`art/estimators/certification/randomized_smoothing/smooth_mix/pytorch.py:70`，arXiv 2111.09277，**文件头双 MIT**——第 19-39 行是原作 Jongheon Jeong 2021 的 MIT 头、第 1-17 行是 ART 的）。

**去随机平滑族**：`DeRandomizedSmoothingMixin(ABC)`（`art/estimators/certification/derandomized_smoothing/derandomized.py:33`，模块 docstring 挂双论文：2110.07719《Certified Patch Robustness via Smoothed Vision Transformers》与 2002.10733《(De)Randomized Smoothing for Certifiable Defense against Patch Attacks》，`:21` 与 `:23`）；消融器独立在 `ablators/`——`BaseAblator(ABC)`（`art/estimators/certification/derandomized_smoothing/ablators/ablate.py:35`，合同是 `__call__ :41`／`certify :55`／`ablate :69`／`forward :81`），TF 版 `ColumnAblator :40`（逐列消融）与 `BlockAblator :178`（块消融）、PyTorch 版 `ColumnAblatorPyTorch`（`ablators/pytorch.py:65`）配 `UpSamplerPyTorch :39`；其 certify 是**计票余量**判据：各消融版预测累计成每类票数，最高票类与次高票类的计数差 `> 2 × (补丁尺寸 + 消融块尺寸 − 1)` 即认证（`ablators/tensorflow.py:96`），差值恰等于该阈值时按类序号小者胜出（`:98-101` 的平局规则）。框架侧 `PyTorchDeRandomizedSmoothing`（`art/estimators/certification/derandomized_smoothing/pytorch.py:67`）带 `create_vision_transformer :416` 与 `eval_and_certify :611`。

**逐层界传播两兄弟**：区间界的层算子族 `PyTorchIntervalDense :30`／`PyTorchIntervalConv2D :74`／`PyTorchIntervalFlatten :358`／`PyTorchIntervalReLU :387`（`art/estimators/certification/interval/interval.py`），估计器 `PyTorchIBPClassifier`（`art/estimators/certification/interval/pytorch.py:204`，配 `ConvertedModel :50` 换算现有网络）；DeepZ 的 zonotope 层算子 `ZonoDenseLayer :30`／`ZonoConv :207`／`ZonoReLU :280` 与混入 `ZonoBounds :88`（`art/estimators/certification/deep_z/deep_z.py`），估计器 `PytorchDeepZ`（`art/estimators/certification/deep_z/pytorch.py:189`，配 `ConvertedModel :52`；docstring 写明用 zonotope 表示穿过网络验证类别不可变，`:191-192`）。ObjectSeeker 是检测器线：`ObjectSeekerMixin(abc.ABC)`（`art/estimators/certification/object_seeker/object_seeker.py:60`，论文 2202.01811），参数面 `num_lines :71`／`confidence_threshold :72`／`iou_threshold :73`／`prune_threshold :74`／DBSCAN 合并距离 `epsilon :75`。

## 3. 外部连接

- **对分类器实现**：所有认证估计器都**多重继承**普通分类器——`PyTorchRandomizedSmoothing` 混 `PyTorchClassifier`（`art/estimators/certification/randomized_smoothing/pytorch.py:51`）、`PytorchDeepZ(PyTorchClassifier, ZonoBounds)`（`deep_z/pytorch.py:189`）、`PyTorchIBPClassifier(PyTorchIntervalBounds, PyTorchClassifier)`（`interval/pytorch.py:204`）——认证是「加料的分类器」，原攻击/训练接口全保留。
- **对逃逸攻击**：平滑后的估计器仍满足 `ClassifierMixin` 合同，白盒攻击可照常打（噪声使梯度更难利用，这正是防御语义）；`PyTorchSmoothAdv.fit` 内部干脆自带一个 `ProjectedGradientDescent` 实例当训练对手（`smooth_adv/pytorch.py:150`）——攻击类被防御训练直接复用。
- **对训练器（层 13）**：`art/defences/trainer/certified_adversarial_trainer_pytorch.py` 与 `ibp_certified_trainer_pytorch.py`（explain-11）消费本层估计器做认证训练——估计器与训练器两个子系统在「鲁棒训练」上会师。
- **对预处理防御的次序敏感**：`PyTorchRandomizedSmoothing` 构造时若给了 `preprocessing_defences` 会显式 warning「高斯噪声加在防御**之后**」（`art/estimators/certification/randomized_smoothing/pytorch.py:103-107`）——平滑噪声与预处理链的先后影响证书有效性，这是跨层（层 9×层 11）最重要的一个坑。
- **弃权协议**：`AbstainPredictorMixin` 混入 `ClassifierMixin`（`art/estimators/certification/abstain.py:34`），弃权输出全零向量（`:44`）——下游评测须把「全零」当独立类别处理。

## 4. 数据流

**随机平滑认证流**：`certify(x, n)`（`art/estimators/certification/randomized_smoothing/randomized_smoothing.py:149-180`）两阶段抽样——先用 `sample_size` 份噪声样本投票选出类（`:164-165`），再用 `n` 份样本统计该类计数（`:168-169`）、算 Clopper-Pearson 下界 `prob_class`（`:171`）；`prob_class < 0.5` 直接弃权（预测 -1、半径 0，`:173-175`），否则证书半径 `= scale * norm.ppf(prob_class)`（`:178`）——半径来自正态分位数换算，`scale` 就是平滑噪声的 sigma。`fit :135` 则在每批输入先加噪再训（`_fit_classifier :121`）。

**平滑训练三变体流**：SmoothAdv 的 fit 每轮用内部 PGD 造对抗样本再与干净样本一起训（`smooth_adv/pytorch.py:222` 附近），并按 docstring 意在 warmup 期渐升攻击强度（`:114`）——但 `:206` 写的是 `self.attack.norm = min(self.epsilon, (epoch + 1) * self.epsilon / self.warmup)`：`ProjectedGradientDescent` 是门面，`__init__` 把 `norm`／`eps` 各复制一份传给内层实现（`art/attacks/evasion/projected_gradient_descent/projected_gradient_descent.py:125-185`），`generate` 直接转调内层（`:203`），门面上没有 `norm`／`eps` 的 property——**这行赋值只改了门面的属性，内层攻击完全不受影响**（既不是强度也不是范数阶）。也就是说 SmoothAdv 的 warmup 在 ART 里没有生效，内层 PGD 从第 0 个 epoch 起就是 `eps=epsilon`、`norm=inf`（入单元 README 勘误）；SmoothMix 的 fit 先 `_smooth_mix_pgd_attack`（`smooth_mix/pytorch.py:240`）再造混合 `_mix_data`（`:253`）——干净侧与对抗侧按 `mix_step`（`:107`）调配；MACER 无对抗生成（论文标题自述 attack-free），靠 `beta/gamma/lmbda`（`macer/pytorch.py:78-80`）直接最大化可认证半径的损失项。

**区间/zonotope 传播流**：把输入写成 (下界, 上界) 或 (中心, 生成元) 的符号形式，经 `PyTorchIntervalDense`／`ZonoConv` 等区间算子逐层传播到 logits；`PyTorchIntervalBounds.certify`（`interval.py:431-451`）的判定是**min-max 检验**：默认取各类 logits 上界，再把真类的上界换成其下界（`:448-450`），argmax 若仍是真类则认证通过——「最坏情况下仍分对」。

**去随机平滑流**：`ColumnAblator` 把图像按列遮蔽、对每个消融版前向（`ablators/ablate.py:69` 的 `ablate`），聚合各版预测成每类票数（`ablators/tensorflow.py:91-101`：最高票与次高票的计数差超过补丁尺寸的两倍即认证）——证书针对的是**被遮住若干列/块**的补丁威胁模型。ObjectSeeker 对检测图做网格掩码枚举（`num_lines :71` 纵横分格）、按 `confidence_threshold` 收框、`iou_threshold`／`prune_threshold` 去重、DBSCAN（`epsilon :75`）合并——对抗「补丁隐藏真实目标」的认证检测。

## 5. 设计决策

- **「认证」以估计器而非独立模块实现**：每条路线都是 mixin＋框架 wrapper 的组合（如 `RandomizedSmoothingMixin, PyTorchClassifier`，`art/estimators/certification/randomized_smoothing/pytorch.py:51`）——认证方法可像普通分类器一样被攻击、被训练、被评测，无需新 API。
- **认证与鲁棒训练同体**：mixin 的 `fit` 就是被平滑改造过的训练（`randomized_smoothing.py:135`），三个变体只覆写训练损失——「防御即估计器即训练器」的三合一设计，与 DPE（explain-06）同一哲学。
- **统计证书用 Clopper-Pearson 而非正态近似**（`randomized_smoothing.py:232-234`）：有限样本下的严格置信下界，代价是 `n` 要大（常 10 万级）——`certify` 的 `n` 参数与 `sample_size` 分离（选类用小样本、认证用大样本，`:164` vs `:168`）即为此设计。
- **min-max 检验的便宜实现**（`interval.py:448-450`）：区间认证只需一次 argmax——把「所有可能取值都分对」化成「上界矩阵里真类换成下界仍最大」，避免逐点枚举。
- **消融器合同抽象**（`ablators/ablate.py:35-91`）：列消融/块消融只差 `ablate` 实现，certify 聚合逻辑复用——新消融模式（如行消融）加子类即可。
- **搬入代码带原作版权头**：smooth_mix 的双 MIT（`smooth_mix/pytorch.py:19-39`）与 explain-03 的 auto_conjugate_gradient、explain-04 的 graphite_blackbox 同型——ART 社区贡献的直接移植痕迹。

## 6. 新人提示

- `certify` 的返回是 `(prediction, radius)`，prediction=-1 表示弃权（`art/estimators/certification/randomized_smoothing/randomized_smoothing.py:173-175`）——算「认证准确率」时要把弃权计为错，别当正确类。
- 噪声-预处理次序坑：给 `PyTorchRandomizedSmoothing` 传 `preprocessing_defences` 会触发警告（`pytorch.py:103-107`），证书大小是在「噪声后置」假设下算的——若你的防御语义相反，证书不可信。
- `get_models` 硬编码 44 个 `vit_*` 模型名（`derandomized_smoothing/pytorch.py:318` 起）——想用自己的 ViT 要走 `create_vision_transformer`（`:416`）而非改列表。
- DeepZ／IBP 的 `ConvertedModel`（`deep_z/pytorch.py:52`、`interval/pytorch.py:50`）把你给的 PyTorch 模型逐层替换成区间算子——**模型架构必须是可枚举层序列**，含自定义层会转换失败。
- MACER 参数名 `lmbda`（`macer/pytorch.py:80`）是 lambda 的拼写规避，别写成 `lambda`。
- SmoothAdv 的 warmup（`smooth_adv/pytorch.py:206`）在 ART 里是**空操作**：它改的是 PGD 门面对象的 `norm` 属性，内层攻击不读这个属性——训练从第一个 epoch 起就是全强度 PGD；论文里的「warmup 渐升」不能照搬着解释曲线。
- ObjectSeeker 的 `epsilon` 是 DBSCAN 合并框时的最大距离、不是扰动半径（`art/estimators/certification/object_seeker/object_seeker.py:86` 的参数说明；`:193` 传给 `DBSCAN(eps=…)`）——与逃逸攻击的 eps 同名不同义。
