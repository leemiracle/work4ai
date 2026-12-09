# explain-03 · 逃逸攻击：梯度与优化类（图谱层 4，38 文件）

> 覆盖 `art/attacks/evasion/` 下以梯度或数值优化为引擎的攻击族（补丁/纹理/物理类见 explain-04）。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`。

## 1. 角色定位

层 4 是 ART 逃逸攻击的**主战场**：38 个文件几乎覆盖教科书到顶会的全部经典算法——快速梯度族（FGSM/BIM/MI-FGSM/PGD）、优化族（C&W 三范数、EAD）、几何族（DeepFool/NewtonFool）、AutoAttack 家族、黑盒决策族（Boundary/HSJ/Square/ZOO/SignOPT/GeoDA/Brendel-Bethge）、像素与进化族（PixelAttack/ThresholdAttack/SaliencyMap）、以及非图像域扩展（ASR 语音、PE 恶意软件、决策树）。它们全部继承 explain-02 讲过的 `EvasionAttack` 骨架（`art/attacks/attack.py:205`），靠 `_estimator_requirements` 声明能力需求——白盒类要 `LossGradientsMixin`，决策类只要 `BaseEstimator`。

## 2. 内部结构

**快速梯度族（门面＋委托）**。`FastGradientMethod`（`art/attacks/evasion/fast_gradient.py:51`）的需求声明 `(BaseEstimator, LossGradientsMixin)` 在 `:70`。`ProjectedGradientDescent`（`art/attacks/evasion/projected_gradient_descent/projected_gradient_descent.py:55`）是**门面模式**：构造时按估计器类型＋`all_framework_preprocessing` 分派到 PyTorch（`:139`）/TF2（`:155`）/Numpy（`:171`）三个实现类，`generate` 纯委托（`:203`）；三实现分别在 `projected_gradient_descent_pytorch.py:53`／`projected_gradient_descent_tensorflow_v2.py:53`／`projected_gradient_descent_numpy.py:249`。`BasicIterativeMethod`（`art/attacks/evasion/iterative_method.py:42`）与 `MomentumIterativeMethod`（`art/attacks/evasion/momentum_iterative_method.py:42`）**直接继承 PGD 门面**改默认参数——族谱是折叠的。

**优化族**。C&W 三件：`CarliniL2Method`（`art/attacks/evasion/carlini.py:55`）、`CarliniLInfMethod`（`:515`）、`CarliniL0Method`（`:839`，继承 `CarliniL2Method` 改惩罚项）。`ElasticNet`（`art/attacks/evasion/elastic_net.py:49`，EAD 的 1＋2 范数混合）。

**几何族**：`DeepFool`（`art/attacks/evasion/deepfool.py:44`，逐类线性化迭代）、`NewtonFool`（`art/attacks/evasion/newtonfool.py:44`，牛顿法压 logits）。

**AutoAttack 家族**：`AutoAttack`（`art/attacks/evasion/auto_attack.py:49`，四攻击组合调度）、`AutoProjectedGradientDescent`（`art/attacks/evasion/auto_projected_gradient_descent.py:52`，带步长退火与重启）、`AutoConjugateGradient`（`art/attacks/evasion/auto_conjugate_gradient.py:23` 起 ART 部分；`:1-21` 是 Yamamura 2022 的双 MIT 头——搬入代码的识别线索）、`RescalingAutoConjugateGradient`（`art/attacks/evasion/rescaling_auto_conjugate_gradient.py:72`）。

**黑盒决策族（零梯度，只 query）**：`BoundaryAttack`（`art/attacks/evasion/boundary.py:50`）、`HopSkipJump`（`art/attacks/evasion/hop_skip_jump.py:50`）、`SquareAttack`（`art/attacks/evasion/square_attack.py:48`）、`ZooAttack`（`art/attacks/evasion/zoo.py:51`，用有限差分近似梯度）、`SignOPTAttack`（`art/attacks/evasion/sign_opt.py:73`）、`GeoDA`（`art/attacks/evasion/geometric_decision_based_attack.py:46`）。最重的是 `brendel_bethge.py`：单文件 2671 行装四个范数实现 `L₂Opt`（`art/attacks/evasion/brendel_bethge.py:888`）/`L₁Opt`（`:1079`）/`L∞Opt`（`:1223`）/`L₀Opt`（`:1407`），BFGSB 优化器在 `:76` 起。

**像素与进化族**：`PixelThreshold`（`art/attacks/evasion/pixel_threshold.py:58`，基类）派生 `PixelAttack`（`:346`）与 `ThresholdAttack`（`:429`）；`:478` `CMAEarlyStoppingException` 与 `:831` `DifferentialEvolutionSolver`（标注 pragma no cover 的搬入求解器）说明这族自带 CMA-ES/差分进化内核。`SaliencyMapMethod`（`art/attacks/evasion/saliency_map.py:44`）。

**其它白盒变体**：`SpatialTransformation`（`art/attacks/evasion/spatial_transformation.py:44`，旋转平移扰动）、`ShadowAttack`（`art/attacks/evasion/shadow_attack.py:45`，C&W 的无目标化推广）、`Wasserstein`（`art/attacks/evasion/wasserstein.py:47`，W2 正则）、`HighConfidenceLowUncertainty`（`art/attacks/evasion/hclu.py:40`）、`LowProFool`（`art/attacks/evasion/lowprofool.py:51`，表格数据统计隐蔽）、`VirtualAdversarialMethod`（`art/attacks/evasion/virtual_adversarial.py:43`）、`FrameSaliencyAttack`（`art/attacks/evasion/frame_saliency.py:49`，视频帧选择）。

**通用扰动**：`UniversalPerturbation`（`art/attacks/evasion/universal_perturbation.py:46`，对数据集迭代出单一扰动）与 `TargetedUniversalPerturbation`（`art/attacks/evasion/targeted_universal_perturbation.py:44`）。

**非图像域三件**：`ImperceptibleASR`（`art/attacks/evasion/imperceptible_asr/imperceptible_asr.py:54`，心理声学掩蔽，`PsychoacousticMasker` 在 `:638`）、`CarliniWagnerASR`（`art/attacks/evasion/adversarial_asr.py:39`，继承 ImperceptibleASR）、`MalwareGDTensorFlow`（`art/attacks/evasion/pe_malware_attack.py:49`，PE 恶意软件梯度下降）；决策树专用 `DecisionTreeAttack`（`art/attacks/evasion/decision_tree_attack.py:37`）。

## 3. 外部连接

- **对上**：全部继承 `EvasionAttack`（`art/attacks/attack.py:205`），走 InputFilter 强制 ndarray（explain-02）；白盒类的需求元组几乎都是 `(BaseEstimator, LossGradientsMixin)`（范本 `art/attacks/evasion/fast_gradient.py:70`）。
- **对估计器**：梯度类每步调 `estimator.loss_gradient`（契约在 `art/estimators/estimator.py:380`）；决策类只调 `estimator.predict`。PGD 门面的三条分派路径对应估计器的 `all_framework_preprocessing` 属性（`art/attacks/evasion/projected_gradient_descent/projected_gradient_descent.py:139-171`）。
- **对工具层**：扰动投影统一走 `art/utils.py:507` `projection`（1／2／∞ 范数各分支 `:369`/`:454` 起）；成功率用 `art/utils.py:1028` `compute_success`；黑盒类的批量查询靠 `art/estimators/estimator.py:436` 的分批 `predict` 控内存。
- **跨层**：`ImperceptibleASR` 依赖语音预处理器（`art/preprocessing/audio/` 一族，explain-10）；`MalwareGDTensorFlow` 与 PE 特征提取耦合；`FrameSaliencyAttack` 组合其它攻击做帧内扰动。

## 4. 数据流

**白盒流（以 PGD 为例）**：`generate(x, y)` → InputFilter 转 ndarray → 循环：`estimator.loss_gradient(x_adv, y)` 取梯度 → 符号/幅值步进 → `art/utils.py:507` `projection` 投回 eps 球 → 直到 max_iter。框架内实现（`projected_gradient_descent_pytorch.py:53` 版）会把整条链留在 torch 张量里跑（配合 `all_framework_preprocessing=True` 的估计器），numpy 版（`projected_gradient_descent_numpy.py:249`）每步都在 ndarray 域。

**决策流（以 HopSkipJump 为例）**：随机方向二分逼近决策边界（`art/attacks/evasion/hop_skip_jump.py:50` 的 `_binary_search`）→ 边界法向估计（几何步）→ 投影步长衰减；全程只消费 `predict` 的 argmax。`ZooAttack`（`art/attacks/evasion/zoo.py:51`）额外用坐标有限差分造「伪梯度」，让优化类算法也能跑在纯黑盒上。

**组合流（AutoAttack）**：`art/attacks/evasion/auto_attack.py:49` 按预算轮换 APGD-CE／APGD-T／FAB（Brendel-Bethge 族）／Square，成功即换目标——一个文件调度四个独立攻击类。

**产物评估**：`generate` 返回的 `x_adv` 交给 `art/utils.py:1028` `compute_success` 判翻转（目标攻击与无目标口径都由它统一）。

## 5. 设计决策

- **门面分派而非 if-else 内联**：PGD 把三框架实现拆成独立文件由门面选择（`art/attacks/evasion/projected_gradient_descent/projected_gradient_descent.py:55`），BIM/MI-FGSM 靠继承门面复用整套分派逻辑（`art/attacks/evasion/iterative_method.py:42`）——加第四个框架只需加一个实现文件。
- **能力声明决定黑盒/白盒分野**：同一目录里 `BoundaryAttack` 的 requirements 只有 `BaseEstimator`、FGSM 是 `(BaseEstimator, LossGradientsMixin)`（`art/attacks/evasion/fast_gradient.py:70`）——用户看一行就知道自己的模型能不能跑。
- **搬入求解器的双 MIT 头**：`auto_conjugate_gradient.py:1-21`（Yamamura）、`brendel_bethge.py`（原作）、`pixel_threshold.py:831` 起的差分进化求解器都是社区代码搬入，版权头并存是识别「非 ART 原生实现」的最快线索——出 bug 时先查上游。
- **单文件四范数（Brendel-Bethge）**：`art/attacks/evasion/brendel_bethge.py` 不像 C&W 拆成三个类，而是一个文件装 `L₂Opt`/`L₁Opt`/`L∞Opt`/`L₀Opt` 四类（`:888`/`:1079`/`:1223`/`:1407`）——共享 BFGSB 内核（`:76`），范数只差投影与步进策略。
- **C&W 的三个类是三种威胁模型**：`CarliniL2Method`（`art/attacks/evasion/carlini.py:55`）是标准版、`CarliniLInfMethod`（`:515`）换带符号惩罚、`CarliniL0Method`（`:839`）继承 2 范数版改离散化——同族算法按范数拆类而不是参数化，因为搜索空间结构不同。
- **非图像域不硬塞进图像管线**：ASR 攻击带心理声学掩蔽（`art/attacks/evasion/imperceptible_asr/imperceptible_asr.py:638`）、恶意软件攻击操作 PE 字节——各自的 `generate` 语义已偏离图像 eps 球约定，读代码时别拿图像直觉套。

## 6. 新人提示

- 从 `fast_gradient.py`（FGSM，约 700 行含注释）入门最快：一个类讲清 requirements／参数白名单／generate 全流程。
- 用 PGD 前先确认估计器的 `all_framework_preprocessing`——它决定走哪条实现路径（`art/attacks/evasion/projected_gradient_descent/projected_gradient_descent.py:139-171`），性能差数倍。
- 黑盒三件（Boundary/HSJ/Square）查询量以万计，先在小数据集上试；`ZooAttack` 的有限差分每步要 2×维度次查询，高维输入慎用。
- `PixelAttack`/`ThresholdAttack` 的进化求解器（`art/attacks/evasion/pixel_threshold.py:831`）是搬入代码且 pragma no cover——行为异常先查 scipy 版本兼容性。
- `brendel_bethge.py` 一个文件 2671 行四类（四个 Opt 类与 BFGSB 都标 pragma no cover），改一处先 diff 四个 Opt 类的差异部分，别整文件重写。
- 决策树攻击（`art/attacks/evasion/decision_tree_attack.py:37`）只吃 `DecisionTreeMixin` 估计器（`art/estimators/estimator.py:532`），拿神经网络的分类器喂它会直接 `EstimatorError`。
