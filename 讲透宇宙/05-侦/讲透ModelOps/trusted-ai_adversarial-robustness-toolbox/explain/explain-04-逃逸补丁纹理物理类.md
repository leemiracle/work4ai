# explain-04 · 逃逸攻击：补丁、纹理、物理与语义类（图谱层 5，36 文件）

> 覆盖 `art/attacks/evasion/` 下以结构化扰动为引擎的攻击族（梯度与优化类见 explain-03）。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`。

## 1. 角色定位

层 5 与层 4 的分野在**扰动形态**：层 4 求的是 eps 球内的加性噪声，层 5 求的是一个「对象」——图像补丁、视频纹理、检测器补丁、激光束参数、闪烁信号、语义扰动；此外还有两类跨形态成员：通用扰动（一个扰动打全体输入）与元攻击（把别的攻击当组件调度）。这决定了三件事：攻击输出不再以 Lp 距离衡量好坏，而以**物理可实现性／隐蔽性**衡量；多数攻击要靠 EoT（期望 over 变换）把物理世界的旋转、平移、光照内建进优化目标；不少攻击的目标是目标检测器、跟踪器与语音模型而非分类器。36 个文件里最重的几族是对抗补丁族（6 文件）、物理世界攻击族（GRAPHITE／激光／OTA／Overload／SNAL）、语义族（feature adversaries／composite）与通用扰动族（2 文件）。

## 2. 内部结构

**对抗补丁族（图像）**。门面 `AdversarialPatch`（`art/attacks/evasion/adversarial_patch/adversarial_patch.py:52`）**按估计器类型把调用委托给三实现之一**（`:108-140`，组合而非继承；PyTorch 分支要求 `patch_shape` 非 None，否则 `:139` 报错）：numpy 版 `AdversarialPatchNumpy`（`art/attacks/evasion/adversarial_patch/adversarial_patch_numpy.py:48`）、PyTorch 版 `AdversarialPatchPyTorch`（`art/attacks/evasion/adversarial_patch/adversarial_patch_pytorch.py:50`）、TensorFlow 版 `AdversarialPatchTensorFlowV2`（`art/attacks/evasion/adversarial_patch/adversarial_patch_tensorflow.py:50`，注意类名带 V2 后缀）——三者都直接继承 `EvasionAttack`。共享工具 `art/attacks/evasion/adversarial_patch/utils.py:25` `insert_transformed_patch`（按给定坐标把补丁贴回图像；门面 `adversarial_patch.py:203-214` 转调各实现的同名静态方法）。三实现的随机贴图算法各不相同：numpy 版 `_random_transformation`（`adversarial_patch_numpy.py:479`）依次做 scipy.ndimage 的旋转（`:487-491`）、缩放、平移（`:534-542`）；PyTorch 版用 `torchvision.transforms.functional.affine`（`adversarial_patch_pytorch.py:443`）加 `resize`；TF 版用 `tf.raw_ops.ImageProjectiveTransformV3`（`adversarial_patch_tensorflow.py:381`，掩码与补丁各调一次）。

**视频纹理**。`AdversarialTexturePyTorch`（`art/attacks/evasion/adversarial_texture/adversarial_texture_pytorch.py:44`）针对的是**目标跟踪器**（类 docstring 写「attack on object trackers」，估计器要求 `ObjectTrackerMixin`，`:62`）：优化一张纹理图，由 `_apply_texture`（`:267`）铺到视频背景上、再把前景（被跟踪目标）叠回去（`:275`）；目录里只有这一个 PyTorch 实现，没有 EoT 变换链。

**检测器补丁族**。`DPatch`（`art/attacks/evasion/dpatch.py:45`，经典检测补丁）与 `RobustDPatch`（`art/attacks/evasion/dpatch_robust.py:50`，带物理变换鲁棒版）。

**物理世界攻击族**。GRAPHITE 两版：`GRAPHITEBlackbox`（`art/attacks/evasion/graphite/graphite_blackbox.py:76`，物理隐蔽补丁黑盒优化）与 `GRAPHITEWhiteboxPyTorch`（`art/attacks/evasion/graphite/graphite_whitebox_pytorch.py:79`），目录内 `art/attacks/evasion/graphite/utils.py` 是共享工具。激光攻击是层 5 里**唯一带完整几何子系统**的族：`art/attacks/evasion/laser_attack/laser_attack.py` 的 `LaserBeam`（`:196`）／`LaserBeamGenerator`（`:278`）／`LaserBeamAttack`（`:363`）配 `art/attacks/evasion/laser_attack/utils.py` 的几何原语 `Line :37`／`Range :73`／`AdversarialObject :97`／`AdvObjectGenerator :114`／`ImageGenerator :137`／`DebugInfo :271`，算法变体在 `art/attacks/evasion/laser_attack/algorithms.py`。OTA 闪烁 `OverTheAirFlickeringPyTorch`（`art/attacks/evasion/over_the_air_flickering/over_the_air_flickering_pytorch.py:49`）对视频的一段帧（`start_frame_index`／`num_frames`，`:101-102`）加闪烁扰动，损失带厚度与粗糙度正则（`:289-290`）。Overload `OverloadPyTorch`（`art/attacks/evasion/overload/overload.py:43`）**是延迟攻击，不是误导分类**：类 docstring 只写了「The overload attack」，论文是《Overload: Latency Attacks on Object Detection for Edge Devices》（arXiv 2304.05370）——损失 `-(1-conf)^2`（`:171-172`）把更多锚框的「置信度×类概率」推过阈值，拖慢检测器后处理；所谓空间注意力是给**检测到目标最少的网格**加倍像素步长权重（`:177-205`）。它直接读 `self.estimator.model.model(x)`，按 YOLO 输出布局取框、置信度、类概率（`:161-192`）。`art/attacks/evasion/overload/box_iou.py:26` `box_iou` 是检测框重叠度量（torch 张量版），在这里用来数每个网格里的目标数（`:195-197`）。

**SNAL（偷了以后再攻击）**。`art/attacks/evasion/steal_now_attack_later/steal_now_attack_later.py` 是自足子系统：`_generate_tile_kernel :47`／`generate_tile :152` 生成瓷贴，`TileObj :195`／`TileArray :246` 管理对象，主类 `SNAL`（`:291`）；`art/attacks/evasion/steal_now_attack_later/drop_block2d.py:38` `drop_block2d` 给出块状掩码用于混合候选瓷贴（`steal_now_attack_later.py:474`），`art/attacks/evasion/steal_now_attack_later/bbox_ioa.py` 的 `bbox_ioa` 用来判断检测框与瓷贴的重叠（`steal_now_attack_later.py:434`）。

**语义族**。Feature Adversaries 三栈：`FeatureAdversariesNumpy`（`art/attacks/evasion/feature_adversaries/feature_adversaries_numpy.py:40`）／PyTorch 版（`art/attacks/evasion/feature_adversaries/feature_adversaries_pytorch.py:45`）／`FeatureAdversariesTensorFlowV2`（`art/attacks/evasion/feature_adversaries/feature_adversaries_tensorflow.py:45`）——优化中间层特征距离而非输出。复合攻击 `CompositeAdversarialAttackPyTorch`（`art/attacks/evasion/composite_adversarial_attack.py:49`）：`:598-626` 的 scheduled 模式用 `sinkhorn_normalization`＋`hungarian` 把可导「顺序矩阵」变成硬排列来调度多个基本攻击。

**通用扰动族**。`UniversalPerturbation`（`art/attacks/evasion/universal_perturbation.py:46`，Moosavi-Dezfooli 2016）与 `TargetedUniversalPerturbation`（`art/attacks/evasion/targeted_universal_perturbation.py:44`，Hirano ＆ Takemoto 2019）：都不是自己造扰动，而是聚合内层攻击的产出成一个「对全体输入通吃的噪声」。

**元攻击族**。帧显著性 `FrameSaliencyAttack`（`art/attacks/evasion/frame_saliency.py:49`，Inkawhich 2018）按每帧显著度挑帧，把带 mask 的内层攻击（PGD／BIM／FGSM）只往最显著的帧上打；几何决策攻击 `GeoDA`（`art/attacks/evasion/geometric_decision_based_attack.py:46`）是黑盒决策攻击，只要类别预测、用低维子空间二分搜索逼近决策边界方向。

**语音**。`ImperceptibleASR`（`art/attacks/evasion/imperceptible_asr/imperceptible_asr.py:54`，`PsychoacousticMasker` 在 `:638`）与 PyTorch 实现 `ImperceptibleASRPyTorch`（`art/attacks/evasion/imperceptible_asr/imperceptible_asr_pytorch.py:48`）——按心理声学掩蔽曲线给扰动频谱加惩罚项（软惩罚，机制见第 4 节）。

## 3. 外部连接

- **对估计器（以 `_estimator_requirements` 为准）**：DPatch 与 RobustDPatch 强制 `ObjectDetectorMixin`＋`LossGradientsMixin`（`art/attacks/evasion/dpatch.py:60`、`art/attacks/evasion/dpatch_robust.py:76`，实现在 `art/estimators/object_detection/`，explain-08）；补丁族 numpy／TF 版要 `ClassifierMixin`（`art/attacks/evasion/adversarial_patch/adversarial_patch_numpy.py:65`），PyTorch 版只要 `NeuralNetworkMixin`（`adversarial_patch_pytorch.py:72`）；纹理要 `ObjectTrackerMixin`（`adversarial_texture_pytorch.py:62`）；ASR 族要 `SpeechRecognizerMixin`（`art/attacks/evasion/imperceptible_asr/imperceptible_asr.py:79`）；Overload（`overload.py:57`）、SNAL（`steal_now_attack_later.py:305`）、激光攻击（`laser_attack.py:60`）的 `_estimator_requirements` 是**空元组**——契约检查不拦，喂错估计器要到 `generate` 里才出错。GeoDA 只要 `ClassifierMixin`（`art/attacks/evasion/geometric_decision_based_attack.py:65`），帧显著性要 `NeuralNetworkMixin`＋`ClassGradientsMixin`（`art/attacks/evasion/frame_saliency.py:65`）。
- **对层 4 攻击的组合依赖**：通用扰动用 `attacks_dict`（`art/attacks/evasion/universal_perturbation.py:54-66`）按名字懒加载 11 种内层攻击（carlini／carlini_inf／deepfool／ead／fgsm／bim／pgd／newtonfool／jsma／vat／simba；默认 `deepfool`，`art/attacks/evasion/universal_perturbation.py:82`）；targeted 版只留 fgsm／simba 两种（`art/attacks/evasion/targeted_universal_perturbation.py:52-55`）；帧显著性的 `attacker` 参数直接收一个 `EvasionAttack` 实例（`art/attacks/evasion/frame_saliency.py:78-79` docstring 写明仅支持带 mask 的 PGD／BIM／FGSM）。
- **对预处理层：没有依赖**。层 5 没有任何文件 import `art/preprocessing/expectation_over_transformation/` 或 `art/preprocessing/video/`（全仓 `art/attacks/` 下也没有；图谱里层 5 到 `art/preprocessing/` 的 imports 边为 0）——变换都在各攻击类里内联实现，与预处理库的 EoT 家族（explain-10）是两套代码。
- **对契约层**：全部继承 `EvasionAttack`（`art/attacks/attack.py:205`）；GRAPHITE 两版都只要 `ClassifierMixin`（黑盒版 `art/attacks/evasion/graphite/graphite_blackbox.py:109`、白盒 PyTorch 版 `art/attacks/evasion/graphite/graphite_whitebox_pytorch.py:108`），但 OTA 闪烁与纹理仍要 `LossGradientsMixin`（`art/attacks/evasion/over_the_air_flickering/over_the_air_flickering_pytorch.py:72`、`art/attacks/evasion/adversarial_texture/adversarial_texture_pytorch.py:62`）。
- **对工具层**：贴图几何自持（`art/attacks/evasion/adversarial_patch/utils.py:25`）；但通用扰动族例外——它复用 `art/utils.py` 的 `projection` 把累计噪声投回 eps 球（`art/attacks/evasion/universal_perturbation.py:205`），是层 5 里少数还活在 Lp 球范式里的成员；检测类攻击的成功判定用 IoU 而非标签翻转（`art/attacks/evasion/overload/box_iou.py:26`）。
- **搬入痕迹**：`art/attacks/evasion/graphite/graphite_blackbox.py` 的文件头带双 MIT（原作＋ART），与 explain-03 的 `art/attacks/evasion/auto_conjugate_gradient.py:1-21` 同型；SNAL 目录只有 ART 版权头，但 `art/attacks/evasion/steal_now_attack_later/drop_block2d.py:40-43` 注明改自 torchvision（BSD-3）。另有一处上游笔误：`art/attacks/evasion/steal_now_attack_later/steal_now_attack_later.py:22` 的 Paper link 写成 `2304.05370`（那是 Overload 的 arXiv 号），类 docstring `:295` 才是对的 2404.15881。

## 4. 数据流

**补丁训练环（以 PyTorch 版为例）**：初始化随机补丁 → 每轮：采样一组物理变换（旋转／缩放／位置）→ `_random_overlay`（`art/attacks/evasion/adversarial_patch/adversarial_patch_pytorch.py:293`；numpy 版是 `_augment_images_with_random_patch`，`adversarial_patch_numpy.py:345`）把补丁贴到训练图的随机位置 → 前向算目标 loss → `_train_step`（`adversarial_patch_pytorch.py:186`）对补丁像素更新（`pgd` 走符号梯度步 `:198-207`，其余走 `optimizer.step()` `:209`，都再按 `clip_values` 截断）→ 循环。`insert_transformed_patch`（`art/attacks/evasion/adversarial_patch/utils.py:25`）不参与训练，只在按给定坐标贴补丁时用。产物是一个可打印的补丁位图，`generate` 时按 `scale`/`rotation` 参数撒到新图上。

**检测补丁环（DPatch/RobustDPatch）**：DPatch 每轮把贴好补丁的图送进 `estimator.loss_gradient`（`art/attacks/evasion/dpatch.py:221`，目标是「补丁处出现指定类别的框」），把梯度裁到补丁所在区域累加（`:227-239`），再按**符号梯度**更新补丁（`:241-244`，targeted 减、untargeted 加）并截断到 `clip_values`；具体 loss 是估计器的检测 loss，随估计器而异，不是 DPatch 自己写的。训练期补丁位置固定（`:253-256` 的 `random_location=False`）。RobustDPatch（`art/attacks/evasion/dpatch_robust.py:50`）沿用 Lee & Kolter 的「符号梯度＋变换期望」，变换是裁剪、90° 整数倍旋转、亮度调整三种（`:54-55`）。

**通用扰动聚合环**：`art/attacks/evasion/universal_perturbation.py:184-205`——`noise` 从全零起步；`while fooling_rate < 1.0 - self.delta and nb_iter < self.max_iter`（`:184`）双停机条件（骗过率达标或迭代耗尽）；每轮随机洗牌全数据集，对仍被正确分类的样本调内层攻击（`:197`），标签翻转就把 `noise = adv_xi - x_i` 全量替换（`:202`），再 `projection` 回 eps 球（`:205`）。注意 noise 是**替换不是累加**——内层攻击从 `x_i + noise` 起步，攻击完的差值整体成为新 noise。

**帧显著性流**：`generate`（`art/attacks/evasion/frame_saliency.py:97`）先验帧维（`:105-109` 两个 ValueError 守卫），按 `method` 三选一（`:57` 的 `iterative_saliency`／`iterative_saliency_refresh`／`one_shot`）：前两者逐帧按显著度加扰动直到攻击成功，refresh 每轮重算显著度，one_shot 一次全加退化为原攻击。

**SNAL 瓷贴流**：构造时须给 `candidates`（事先收集的一批补丁）与 `collector` 回调（`art/attacks/evasion/steal_now_attack_later/steal_now_attack_later.py:310-321`）；估计器文档写明是 YOLOv8 或同输出格式的模型（`:319`），但攻击类自己不调模型，只经 `collector(self.estimator, x)` 拿补丁与位置（`:424`、`:495`）。每轮迭代把 `collector` 新给的补丁并进候选池（`:426-427`），对每个网格用 `generate_tile`（`:152`）从候选里拼瓷贴、以 `drop_block2d`（`art/attacks/evasion/steal_now_attack_later/drop_block2d.py:38`）的块状掩码混合（`:472-475`），按扰动 loss 选最小的一个贴上（`:478-480`）；最后 `_assemble`（`:493`）并只保留 `collector` 报告位置处的改动（`:495-501`）。

**复合攻击调度流（CAA）**：`art/attacks/evasion/composite_adversarial_attack.py:598-626`——初始化用 sinkhorn＋hungarian 从随机矩阵得初始排列（`:600-601`），每轮对交叉熵代价求「顺序矩阵」梯度（`:619`），序列不变则叠 `(randn+1)*2` 噪声逃局部最优（`:622-626`），调度期临时把内层迭代降到 3（`:604-605`）。

**语音掩蔽流**：`ImperceptibleASR` 分两阶段——先只按识别 loss 找到能改写转录的扰动（`_create_adversarial`，`art/attacks/evasion/imperceptible_asr/imperceptible_asr.py:219`），再在 `_create_imperceptible`（`:276`）里**边保攻击成功边压低可闻度**：`_stabilized_threshold_and_psd_maximum`（`:364`）用 `PsychoacousticMasker`（`:638`）算掩蔽阈值，更新方向是 `gradients_net + alpha * gradients_theta`（`:323`）。也就是说「听不见」是**带自适应权重的软惩罚项**，不是硬约束：每 20／50 轮按攻击成败增减 `alpha`（`:325-340`，下限 `alpha_min=0.0005`，`:291`），`loss_theta` 低于 `loss_theta_min` 时提前停（`:343-352`）。

## 5. 设计决策

- **同一补丁三框架实现，行为漂移**：`art/attacks/evasion/adversarial_patch/adversarial_patch_numpy.py:48`／`art/attacks/evasion/adversarial_patch/adversarial_patch_pytorch.py:50`／`art/attacks/evasion/adversarial_patch/adversarial_patch_tensorflow.py:50` 的随机贴图路径互不相同（scipy 三步 vs torch 仿射 vs TF 变换算子）——跨框架复现实验时务必钉死实现文件，这是 ART 里最典型的「同名不同值」陷阱。
- **EoT 内建而非外挂**：物理攻击把变换期望写进自己的训练环（变换在各类里内联实现，不依赖预处理层的 EoT 家族），而不是让用户自己数据增强——物理鲁棒性是攻击定义的一部分。
- **几何子系统自持（激光族）**：`art/attacks/evasion/laser_attack/utils.py:37-137` 的 Line/Range/AdversarialObject 一整套几何抽象只为一个攻击服务——因为激光束的物理参数（波长、半径、发散角）要映射成图像平面上的二维投影，没有通用库可借。
- **黑盒物理攻击用零阶优化**：`GRAPHITEBlackbox`（`art/attacks/evasion/graphite/graphite_blackbox.py:76`）的估计器只要求 `ClassifierMixin`（`:109`），不走模型的 `loss_gradient`；`_boost`（`:734`）用随机方向有限差分估计梯度（`:795-813`，`num_q_samples` 个方向、扰动幅度 `beta`），再按 `eta` 走一步（`:816`）。
- **SNAL 的「先偷后打」落在接口上**：`art/attacks/evasion/steal_now_attack_later/steal_now_attack_later.py:291` 的构造器把「已收集的补丁 `candidates`」和「现场取补丁的 `collector` 回调」分成两个参数（`:310-311`），攻击类自己不调模型——黑盒语义由调用方传入的回调保证，而不是类里的检查。
- **CAA 用可导松弛解决组合调度**：攻击顺序是离散组合问题，`art/attacks/evasion/composite_adversarial_attack.py:598-626` 用 sinkhorn 归一化＋hungarian 消歧的双层结构把离散松弛成可导——工程上「先松弛再取整」的标准打法。
- **元攻击的组合契约靠 docstring 而非类型**：通用扰动的 `attacks_dict` 用字符串点名内层攻击（`art/attacks/evasion/universal_perturbation.py:54-66`），帧显著性收实例但「必须支持 mask」只写在 docstring（`art/attacks/evasion/frame_saliency.py:78-79`）——传错组件要到运行期才炸，静态检查抓不住。

## 6. 新人提示

- 跑检测类攻击先看估计器：`DPatch`/`RobustDPatch` 由契约强制目标检测估计器（构造时就报错）；`OverloadPyTorch`/`SNAL` 的契约是空元组，构造不拦，但代码按 YOLO 式检测输出取值（Overload 直接读 `estimator.model.model`、SNAL 要求回调自带模型语义），喂分类器要到 `generate` 里才崩——报错位置离根因很远。
- 三框架补丁实现别混用：同一实验里换框架实现，patch 像素与攻击成功率都不可比（见第 5 节第一条）。
- EoT 参数（最大旋转角／缩放范围）在攻击构造器里，不在预处理链里——调物理鲁棒性别去翻 `art/preprocessing/`，先看攻击类的 `rotation_max`/`scale_min` 等参数。
- 激光攻击的几何原语（`art/attacks/evasion/laser_attack/utils.py:37` 起）与算法（`art/attacks/evasion/laser_attack/algorithms.py`）分离，调算法不动几何。
- `SNAL` 的 `drop_block2d`（`art/attacks/evasion/steal_now_attack_later/drop_block2d.py:38`）是仓内自带实现（注明改自 torchvision，`:40-43`），返回的是**掩码**而不是置零后的张量（`:69`）；另外 SNAL 要求输入像素已归一化到 [0, 1]（`steal_now_attack_later.py:370-372`）。
- ASR 两件（`art/attacks/evasion/imperceptible_asr/imperceptible_asr.py:54` 与 `art/attacks/evasion/imperceptible_asr/imperceptible_asr_pytorch.py:48`）是同一方法的两份独立实现（前者走 TF1 图模式，`:163` 的 `tf1.placeholder`；后者走 PyTorch），都直接继承 `EvasionAttack`——按估计器框架**二选一**，不是组合使用。
- `UniversalPerturbation` 的停机由 `delta`（目标骗过率）与 `max_iter` 双条件控制（`art/attacks/evasion/universal_perturbation.py:184`），且明确不支持二分类单输出（`:165-168` 直接 raise）——拿到 `_noise`/`_fooling_rate` 属性先看收敛没有。
- 帧显著性的 `one_shot` 模式等价于直接跑内层攻击（`art/attacks/evasion/frame_saliency.py:82-83`），只在做对比实验时才有意义。
