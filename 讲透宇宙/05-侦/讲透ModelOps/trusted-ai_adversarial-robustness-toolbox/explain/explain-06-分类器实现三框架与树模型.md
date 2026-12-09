# explain-06 · 分类器实现：三框架与树模型族（图谱层 8，27 文件）

> 覆盖 `art/estimators/` 顶层的框架基类与 `art/estimators/classification/` 全部 27 个入图文件。估计器契约（mixin 语义）见 explain-02，本篇写「实现怎么落地」。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`。

## 1. 角色定位

层 8 是攻击与模型之间的**适配层**：攻击只认 mixin 合同（`predict`／`loss_gradient`／`class_gradient`／`get_activations`），本层把 PyTorch／Keras／TF2／scikit-learn／XGBoost／LightGBM／CatBoost／GPy／HuggingFace 九种来源的模型包成同一个接口。全仓 PageRank 前五里有**两个**在本篇的契约层（`art/estimators/estimator.py`、`art/estimators/classification/classifier.py`；另三个是 `art/utils.py`、`art/config.py`、`art/defences/preprocessor/preprocessor.py`，见 ONBOARDING 第 4 节），因为所有攻击的 imports 边都汇到这里。文件按角色分四组：框架基类 wrapper（`art/estimators/keras.py:41`、`art/estimators/pytorch.py:41`、`art/estimators/tensorflow.py:42`、`art/estimators/scikitlearn.py:31`）、深度框架三实现（pytorch 1213 行／keras 643 行／tensorflow 749 行）＋HuggingFace 与 GPy、树模型族（scikitlearn 1417 行＋三个外部库包装）、以及「没有模型也能攻击」的黑盒与组合件（blackbox／query_efficient／ensemble／DPE／detector_classifier）。

## 2. 内部结构

**三大深度实现的方法面**：`PyTorchClassifier`（`art/estimators/classification/pytorch.py:54`）是全仓最厚的类——`reduce_labels :265-298` 处理标签三态（概率标签直通 `:278-279`、`_reduce_labels`＋`_int_labels` 时 argmax 成整型或浮点 `:284-293`）、`fit :367`／`fit_generator :457`、`class_gradient :568`、`custom_loss_gradient :879`（给特征碰撞攻击用的任意损失梯度，见 explain-05）、`get_activations :956`、AMP 混合精度属性族（`use_amp :237`／`opt_level :246`／`loss_scale :256`）、`_make_model_wrapper :1125`。`TensorFlowV2Classifier`（`art/estimators/classification/tensorflow.py:50` 起）以 `train_step` 可注入为特色（`:161` 属性暴露给用户自定义训练步）；`KerasClassifier`（`art/estimators/classification/keras.py:55` 起）带 `use_logits :152` 与 `input_layer :161`／`output_layer :171`——从中间层接线的能力。`HuggingFaceClassifierPyTorch` 直接继承 `PyTorchClassifier`（`art/estimators/classification/hugging_face.py:46`），靠 `_make_model_wrapper :156` 把 transformers 模型包成可 backward 的壳。

**树模型族**：`ScikitlearnClassifier`（`art/estimators/classification/scikitlearn.py:103`）之下挂 10 个子类——决策树 `:265`／ExtraTree `:411`／AdaBoost `:450`／Bagging `:489`／ExtraTrees `:529`／GradientBoosting `:601`／RandomForest `:674`／GaussianNB `:929`，以及两个带梯度的 `ScikitlearnLogisticRegression :746` 与 `ScikitlearnSVC :981`（都显式混入 `ClassGradientsMixin`＋`LossGradientsMixin`，`art/estimators/classification/classifier.py:125` 的合同）。树族的方法面是给决策树攻击（explain-03）准备的解剖刀：`get_decision_path :351`、`get_values_at_node :362`、`_get_leaf_nodes :370`。三个外部库包装同构：`XGBoostClassifier`（`art/estimators/classification/xgboost.py:49`，`get_trees :228`）、`LightGBMClassifier`（`art/estimators/classification/lightgbm.py:47`，`get_trees :155`）、`CatBoostARTClassifier`（`art/estimators/classification/catboost.py:45`，`get_trees :174`）——都继承 `ClassifierDecisionTree`（`art/estimators/classification/classifier.py:204`）。

**黑盒与组合件**：`BlackBoxClassifier` 只混 `ClassifierMixin`＋`BaseEstimator`（`art/estimators/classification/blackbox.py:42`），把用户传入的 `predict_fn`（`:105` 属性）当模型；`BlackBoxClassifierNeuralNetwork`（`:165`）再混 `NeuralNetworkMixin` 以兼容需要 activations 的攻击。`QueryEfficientGradientEstimationClassifier`（`art/estimators/classification/query_efficient_bb.py:43`）是**用查询预算换梯度**的估计器。`EnsembleClassifier`（`art/estimators/classification/ensemble.py:45`）管 N 个分类器的加权聚合；`DeepPartitionEnsemble`（`art/estimators/classification/deep_partition_ensemble.py:46`）继承它实现分桶防御；`DetectorClassifier`（`art/estimators/classification/detector_classifier.py:43`）把「分类器＋检测器」拼成 nb_classes+1 维输出——`predict` 用 `(detector_outputs+1)*max(classifier_outputs)` 造出额外的「对抗类」列（`:108-110`）。GPy 高斯过程在 `art/estimators/classification/gpy.py:45`，独有 `predict_uncertainty :187`。

## 3. 外部连接

- **对契约层**：每个实现类的 mixin 组合就是它支持的攻击面——`ScikitlearnLogisticRegression`／`ScikitlearnSVC` 有 `loss_gradient`（可被 PGD 等白盒攻击 `_estimator_requirements` 接受），纯树族没有（决策树攻击走 `DecisionTreeMixin.get_trees` 另一条路，`art/estimators/estimator.py:539`）。
- **对框架 wrapper**：三实现分别落在 `PyTorchEstimator`（`art/estimators/pytorch.py:41`）、`KerasEstimator`（`art/estimators/keras.py:41`）、`TensorFlowV2Estimator`（`art/estimators/tensorflow.py:42`）上——这三个 wrapper 已把 `NeuralNetworkMixin`＋`LossGradientsMixin`＋`BaseEstimator` 摞好；`ScikitlearnEstimator`（`art/estimators/scikitlearn.py:31`）只有 `BaseEstimator`，所以树族天然没有神经网络合同。实验性 Jax 线在 `art/experimental/estimators/jax.py:35` 的 `JaxEstimator`（experimental 包未并入主 API）。
- **对数据生成器**：三实现的 `fit_generator` 都吃 `art/data_generators.py` 的 `DataGenerator` 家族（`PyTorchDataGenerator :220` 等），Keras 版 `fit_generator :448` 与 TF 版 `:273` 各自映射框架原生的生成器语义。
- **对攻击层的反向点名**：`custom_loss_gradient`（`art/estimators/classification/pytorch.py:879`）与 Keras 版（`art/estimators/classification/keras.py:517`）被 `FeatureCollisionAttack.forward_step` 调用（explain-05 第 4 节）；`clone_for_refitting`（`BaseEstimator` 定义于 `art/estimators/estimator.py:191`，各实现覆写如 `art/estimators/classification/pytorch.py:530`）是 `ShadowModels` 训练影子模型的前提（explain-05 第 3 节）。
- **对预处理/后处理**：所有实现经 `BaseEstimator._apply_preprocessing`／`_apply_postprocessing`（`art/estimators/estimator.py:295`／`:319`）统一走防御链——估计器是防御与攻击共用的挂载点（explain-09／11）。

## 4. 数据流

**预测流（以 PyTorch 为例）**：`predict(x)` → `_apply_preprocessing`（标准化＋preprocessor 防御）→ 分批 `_predict_framework :345`（模型 forward，`training_mode` 参数控制 train/eval 模式，`:300`）→ 后处理 → numpy 概率。**梯度流**：`loss_gradient :779` 在框架内建计算图、对输入求导、`_apply_preprocessing_gradient`（`art/estimators/estimator.py:393`）把梯度反传过预处理链（标准化可解析反传）。**训练流**：`fit :367` 走 `optimizer.step()`，`reduce_labels :265-298` 在 loss 计算前把 one-hot 折成损失函数要的形态——二分类且损失吃 float 时折成 `(N,1)` 浮点列（`:288-293`），这一步配错会得到静默的错误 loss。

**黑盒梯度估计流**：`QueryEfficientGradientEstimationClassifier.loss_gradient`（`art/estimators/classification/query_efficient_bb.py:141-171`）对每个样本抽 `num_basis` 个随机方向（`sigma*np.random.normal`，`:149`），造 ±epsilon 两簇样本（`_generate_samples :106-124`，带 `clip_and_round`），对每簇跑 `predict` 算熵（`:159-160`），按 `2*mean(epsilon*(H_plus-H_minus)/(2*sigma))` 合成梯度（`:161-167`）——这就是零阶有限差分在分类器层的内置化；`class_gradient` 干脆 `NotImplementedError`（`:139`）。

**集成流**：`EnsembleClassifier.predict` 逐分类器加权（`classifier_weights :164`）求和（`ensemble.py:185-192`），`raw=True` 跳过聚合——注释明确警告 logits 跨模型不可比（`:191`）；DPE 的 `fit`（`deep_partition_ensemble.py:161-201`）先按 hash 把训练集分桶（默认 `int(np.sum(x)) % ensemble_size`，`:120-121`），逐桶训练各成员（`:192-199`，`train_dict` 可按桶覆参 `:196-197`）；`predict` 的 `max_aggregate=True` 走 top-1 投票而非概率求和（`:151-156`）。`DetectorClassifier.predict` 的合成列见第 2 节（`detector_classifier.py:108-110`）。

## 5. 设计决策

- **mixin 组合而非继承树分叉**：同一份 `predict/loss_gradient` 合同靠 `ClassifierMixin`／`LossGradientsMixin`／`ClassGradientsMixin` 任意拼装（`art/estimators/classification/classifier.py:94-158`），新增框架只需摞 wrapper（`art/estimators/pytorch.py:41` 三行继承）——这是全仓 attack↔estimator 解耦的根基。
- **DPE 是「防御写成估计器」的样板**：分桶可证明防投毒（论文《Deep Partition Aggregation: Provable Defense against General Poisoning Attacks》，arXiv 2006.14768，`deep_partition_ensemble.py:51`），但它不进 `art/defences/` 而是做成 `EnsembleClassifier` 子类——因为它改变了预测语义本身；`clone_for_refitting` 失败自动回退 `deepcopy`（`:100-103`）是对旧估计器不全实现 clone 的兼容兜底。
- **树模型走「解剖」而非「梯度」**：三外部库包装都实现 `get_trees`（`art/estimators/classification/xgboost.py:228` 等），配合 `LeafNode` 结构把树展开成路径框（`_get_leaf_nodes`，`art/estimators/classification/scikitlearn.py:370`）——决策树攻击的输入空间划分就建立在这些框上。
- **黑盒估计器把「不可导」变成「可估计」**：`BlackBoxClassifier`＋`QueryEfficientGradientEstimationClassifier` 两级方案让只有查询接口的模型也能跑需要 `loss_gradient` 的攻击——用 2×num_basis 次查询换一个梯度（`query_efficient_bb.py:149-167`）。
- **Keras 保留中间层接线**（`input_layer :161`／`output_layer :171`）而 PyTorch 用 `custom_loss_gradient`＋`get_activations` 达成同能力——框架差异被吸收在实现内，攻击侧接口统一。

## 6. 新人提示

- 选估计器先看攻击的 `_estimator_requirements` 再对 mixin：喂 `ScikitlearnClassifier`（无 LossGradientsMixin）给 PGD 会在契约检查就报错；`ScikitlearnLogisticRegression :746` 与 `ScikitlearnSVC :981` 是树族里唯二能跑梯度攻击的。
- `PyTorchClassifier.reduce_labels` 的三态标签（`art/estimators/classification/pytorch.py:265-298`）是隐蔽坑：`_reduce_labels` 默认值与 loss 类型不匹配时 loss 数值错但不抛异常——训练loss 异常先查这里与 `use_amp`（`:237`）。
- `EnsembleClassifier` 聚合只应在概率层做（`ensemble.py:191` 注释）：成员输出 logits 时要 `raw=True` 自行处理，否则求和无意义。
- DPE 的默认 hash（`deep_partition_ensemble.py:120-121`）是 `np.sum` 取模——图像像素和相同的样本会进同桶，做实验前先确认这个 hash 是否符合论文设定。
- `DetectorClassifier` 输出多出的那一列不是概率（`detector_classifier.py:108-110` 的乘法合成），下游若做 argmax 语义是「第 nb_classes+1 类＝检测为对抗样本」。
- HuggingFace 适配的 `get_layers` 层序不保证正确（docstring 自认，`art/estimators/classification/hugging_face.py:225-228`）——依赖层序的攻击（特征层类）要自己验证。
- `art/experimental/` 下的 Jax 线（`art/experimental/estimators/jax.py:35`）不在主 API 聚合里（`art/__init__.py:8` 只聚合六大子包），用前确认其成熟度。
