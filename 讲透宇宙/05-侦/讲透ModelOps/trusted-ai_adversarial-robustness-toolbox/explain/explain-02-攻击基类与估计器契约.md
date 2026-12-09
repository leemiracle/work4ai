# explain-02 · 攻击基类与估计器契约（图谱层 3＋estimator.py＋classifier.py）

> 覆盖 `art/attacks/attack.py`（558 行）、`art/estimators/estimator.py`、`art/estimators/classification/classifier.py` 三个契约文件与层 3 的三个抽取攻击实现。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`。

## 1. 角色定位

这三个文件是 ART 插件式架构的**宪法层**。`art/attacks/attack.py` 定义所有攻击的根类与九族骨架，以及「攻击×估计器撮合」的运行时校验机制；`art/estimators/estimator.py` 定义全仓最高模型抽象 `BaseEstimator` 与三个能力 Mixin（LossGradients/NeuralNetwork/DecisionTree）；`art/estimators/classification/classifier.py` 在其上叠分类任务协议。二者合起来回答一个问题：**170+ 攻击类和 70+ 估计器类为什么不需要互相认识就能组合**——攻击用 `_estimator_requirements` 元组声明「我要什么能力」，估计器用 Mixin 继承自证「我有什么能力」，撮合在运行时逐项核验。

层 3 的另三个文件是这条契约的第一批消费者：`CopycatCNN`、`KnockoffNets`、`FunctionallyEquivalentExtraction` 三个模型抽取攻击。

## 2. 内部结构

**InputFilter 元类（两侧对称）**。`art/attacks/attack.py:40` 与 `art/estimators/classification/classifier.py:37` 各有一个 `InputFilter(ABCMeta)` 元类：类创建时把 `generate`/`extract`（攻击侧，replacement 列表在 `art/attacks/attack.py:86-90`）与 `predict`/`fit`（分类器侧）动态包成强制 np.ndarray 输入的包装函数。包装逻辑在 `art/attacks/attack.py:59-80` 的 `replacement_function`：`kwargs["x"]` 或 `args[0]` 不是 ndarray 就 `np.array()` 转一道（`:65-70`），`y` 同样处理但放过 None（`:72-76`），再把原 docstring 拷过来、函数名改成 `new_generate`（`:82-83`）。用户传 list/tensor 会在门口被拦下转数组。

**Attack 根类（`art/attacks/attack.py:93`）**。构造函数在 `:122-126` 逐项调 `is_estimator_valid` 校验估计器资格，不合格抛 `art/exceptions.py:25` 的 `EstimatorError`。`_estimator_requirements`（`:103`）是 ClassVar 元组：顶层每一项都必须在估计器 MRO 里（`:186-190` 逐项检查），项可以是一个类、也可以是一个嵌套元组——只有嵌套元组才是「任一满足即可」（如 `art/attacks/inference/attribute_inference/black_box.py:84` 的 `(BaseEstimator, (ClassifierMixin, RegressorMixin))`）。`attack_params`（`:98`）是 `set_params`（`:154`）的白名单——set 不在表内的键直接 `ValueError`。`__repr__`（`:192`）兼容门面类：参数取不到就退到 `self._attack` 上取（`:200-201`，为 PGD 门面这类委托类设计）。

**九族骨架（全部核心方法 `raise NotImplementedError`）**：`EvasionAttack`（`:205`，`__init__` 先置 `_targeted=False` 再 super()，见 `:211`；`targeted` 有 property＋setter `:227-236`）、`PoisoningAttack`（`:239`）及其变体 Generator `:263`／Transformer `:307`／ObjectDetector `:337`／BlackBox `:370`／WhiteBox `:394`、`ExtractionAttack`（`:413`）、`InferenceAttack`（`:432`）、`AttributeInferenceAttack`（`:457`）、`MembershipInferenceAttack`（`:498`）、`ReconstructionAttack`（`:527`）。

**BaseEstimator（`art/estimators/estimator.py:39`）**。五项参数白名单 `estimator_params`（`:45-51`：model/clip_values/preprocessing_defences/postprocessing_defences/preprocessing）；抽象 `predict`（`:244`）与 `fit`（`:256`）。`set_params`（`:151`）按「key 是否为 property／是否有 `_key` 私有属性」分三种路径 setattr，末尾统一重跑 `_update_preprocessing_operations`＋`_check_params`（`:177-178`）——改 preprocessing 参数后管线即时重建。

**三个能力 Mixin**：`LossGradientsMixin`（`art/estimators/estimator.py:372`，抽象 `loss_gradient` `:380`——白盒攻击的入场券）；`NeuralNetworkMixin`（`:418`，带批循环的默认 `predict :436`/`fit :448`/`fit_generator :461`/`get_activations :484`）；`DecisionTreeMixin`（`:532`，`get_trees` 协议）。

**前后处理管线（估计器侧）**：`_apply_preprocessing`（`art/estimators/estimator.py:295`，按 apply_fit/apply_predict 开关逐个调用预处理链）、`_apply_postprocessing`（`:319`）、梯度回传 `_apply_preprocessing_gradient`（`:393`，**逆序**遍历各预处理器调 `estimate_gradient`，`:406-413`——BPDA 近似的挂载点）。

**分类器协议（`art/estimators/classification/classifier.py`）**：`ClassifierMixin`（`:94`，`nb_classes` 协议，setter `:114-122` 拒绝 None 或 <2）、`ClassGradientsMixin`（`:125`），及四个组合类 `Classifier`（`:150`）／`ClassifierLossGradients`（`:158`）／`ClassifierClassLossGradients`（`:166`）／`ClassifierNeuralNetwork`（`:174`）／`ClassifierDecisionTree`（`:204`）——它们只做 `estimator_params` 拼接，本质是「类型即能力集」。

**三个抽取攻击**：`CopycatCNN`（`art/attacks/extraction/copycat_cnn.py:43`，`extract :86` 返回偷出来的新分类器）、`KnockoffNets`（`art/attacks/extraction/knockoff_nets.py:44`，`extract :101`）、`FunctionallyEquivalentExtraction`（`art/attacks/extraction/functionally_equivalent_extraction.py:54`，`extract :86`——参数级等价窃取）。

## 3. 外部连接

- **上游**：三个契约文件只依赖标准库＋numpy＋`art/config.py` 与 `art/exceptions.py`（层 2），是全仓 import 链的顶端。
- **下游扇出**：`Attack` 九族骨架被层 4–7 的全部 117 个攻击实现继承；`BaseEstimator` 三 Mixin 被层 8–10 的全部估计器组合；`ClassifierNeuralNetwork` 是 `PyTorchClassifier`／`TensorFlowV2Classifier`／`KerasClassifier` 的直接基类之一。
- **工具面**：`EvasionAttack` 产物经 `art/utils.py:1028` `compute_success` 评估；标签经 `art/utils.py:727` `to_categorical` 归一——契约层自己不碰这些，由实现层调用。
- **抽取三件的外连**：`CopycatCNN`/`KnockoffNets` 构造时收 victim（被偷模型）与 student 模型再包装成 ART 分类器，依赖层 8 的 `art/estimators/classification/` 各框架类。
- **InputFilter 的对称性**：攻击侧与分类器侧各写一份元类（`art/attacks/attack.py:40` 与 `art/estimators/classification/classifier.py:37`）而不是共享——两处的 replacement 方法名清单不同（generate/extract vs predict/fit）。

## 4. 数据流

**撮合流（构造一个攻击）**：用户 `FastGradientMethod(classifier)` → `Attack.__init__` 遍历该攻击的 `_estimator_requirements` 元组（如 `art/attacks/evasion/fast_gradient.py:70` 声明 `(BaseEstimator, LossGradientsMixin)`）→ `art/attacks/attack.py:173` `is_estimator_valid` 对每个元组项做 `isinstance(estimator, requirement)`（MRO 检查在 `:186-190`）→ 全失败才抛 `EstimatorError`。

**推理流（generate 一次）**：`generate(x)` 经 InputFilter 包装转 ndarray → 攻击实现反复调 `estimator.predict(x_adv)` → 每次预测先过 `art/estimators/estimator.py:295` `_apply_preprocessing`（防御在此生效）→ 得分再过 `:319` `_apply_postprocessing`；白盒路径调 `loss_gradient`，其输入梯度经 `:393` `_apply_preprocessing_gradient` **逆序**回传（`:406-413`），不可微防御在这里被 `estimate_gradient` 近似（BPDA）。

**抽取流**：`CopycatCNN.extract(x)`（`art/attacks/extraction/copycat_cnn.py:86`）→ 用 victim 的 `predict` 打伪标签 → 训练 student（走 `NeuralNetworkMixin.fit`，`art/estimators/estimator.py:448`）→ 返回偷出的分类器。

**通用批训练流**：`NeuralNetworkMixin.fit_generator`（`art/estimators/estimator.py:461`）是「保底实现」：`:471` 先验证传入的是 `DataGenerator`（否则 TypeError），`:474-481` 外层按 nb_epochs、内层按 `generator.size/batch_size` 双层循环，逐批 `get_batch()` 后以 `nb_epochs=1` 调 `self.fit`——每次只训一批。各框架估计器（如 `art/estimators/classification/tensorflow.py:273`）覆写它换原生训练循环提速，但语义契约不变。

## 5. 设计决策

- **契约用运行时校验而非类型系统**：`_estimator_requirements` 是 ClassVar 元组不是 typing 泛型——MRO 检查（`art/attacks/attack.py:186-190`）发生在构造期，静态分析器看不到。代价是错配要到运行时才炸；收益是估计器侧只需多继承 Mixin 就能「声明能力」，不需要改任何攻击代码。
- **顶层「且」、嵌套元组「或」**：`(BaseEstimator, LossGradientsMixin)` 的意思是「既是 BaseEstimator 又带 LossGradientsMixin」——`:186-190` 对顶层每一项都要求出现在 MRO 里；只有写成嵌套元组的项才是「任一满足即可」，全仓只有三处这样写（`art/attacks/inference/attribute_inference/black_box.py:84`、`art/attacks/inference/membership_inference/black_box.py:65`、`art/attacks/inference/attribute_inference/meminf_based.py:49` 的 `(ClassifierMixin, RegressorMixin)`——分类器或回归器都行）。读 requirements 时先分清顶层项与嵌套项；组合基类（如 `ClassifierLossGradients` `art/estimators/classification/classifier.py:158`）则把多个 mixin 和成一个类，效果等价于顶层多项。
- **类型即能力集的组合类**：`ClassifierNeuralNetwork`（`:174`）这类名字长的类不添加任何方法，只是把 `estimator_params` 拼接起来——查一个估计器能跑什么攻击，看它的 MRO 里有哪些组合类比看文档快。
- **逆序梯度管线**：预处理正向是 chain 顺序，梯度回传必须逆序（`art/estimators/estimator.py:406-413`）——链式法则的直接体现；`estimate_gradient` 默认恒等返回（BPDA 近似），所以「带防御的白盒攻击」结果是近似梯度意义下的。
- **set_params 白名单双保险**：攻击侧 `attack_params`（`art/attacks/attack.py:98`）与估计器侧 `estimator_params`（`art/estimators/estimator.py:45-51`）都拒绝未知键——避免用户以为改了参数实际没生效的静默失败。
- **门面兼容的 `__repr__`**（`art/attacks/attack.py:200-201`）：委托类（如 PGD 门面）自己的参数表不完整时退到内层 `_attack` 取——小补丁，但没它日志里门面类会打印残缺参数。

## 6. 新人提示

- 读任何攻击前先看它的 `_estimator_requirements`（如 `art/attacks/evasion/fast_gradient.py:70`）——这一行决定了它能吃什么估计器；`EstimatorError` 报错时回 `art/attacks/attack.py:173` 看校验逻辑。
- 九族骨架全部 `NotImplementedError`（如 `ExtractionAttack` 在 `art/attacks/attack.py:413`）——找不到默认实现是设计如此，不是漏写。
- 想知道某估计器是否支持某攻击：查估计器的类 MRO 里有没有对应 Mixin（`LossGradientsMixin` `art/estimators/estimator.py:372`）比查攻击文档快。
- `generate`/`predict` 的输入必须是 np.ndarray——InputFilter（`art/attacks/attack.py:40`）会拦 list，但 torch.Tensor 的行为要看具体包装分支，别依赖隐式转换。
- 调防御相关攻击结果异常时，先看 `_apply_preprocessing_gradient`（`art/estimators/estimator.py:393`）走的 `estimate_gradient` 是恒等近似还是真桥接（后者如 `art/defences/preprocessor/mp3_compression_pytorch.py:87-106` 的 autograd.Function 桥）。
- 写新攻击三步：继承正确骨架类、声明 `_estimator_requirements` 元组、把可调参数列进 `attack_params`——漏第三步 `set_params` 会拒收。三个契约文件合计约 2000 行，一天可以精读完。
