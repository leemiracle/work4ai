# ONBOARDING · Trusted-AI/adversarial-robustness-toolbox（ART v1.20.1）

> 知识图谱锚定于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`（2,500 节点／4,130 边／16 层／16 步导览）。本文所有行号锚均对准该版本，口径为 `nl -ba` 行号。

## 1. 这是什么项目

Adversarial Robustness Toolbox（ART）是 Linux Foundation AI & Data 托管的机器学习安全 Python 库（`README.md:30-36`）：针对 **Evasion（逃逸）、Poisoning（投毒）、Extraction（抽取）、Inference（推理）** 四类对抗威胁，提供攻击、防御与评估工具，红队蓝队两用（`README.md:53`），支持 TensorFlow、Keras、PyTorch、scikit-learn、XGBoost、LightGBM、CatBoost、GPy 等框架与分类、目标检测、语音识别、生成、认证等任务。

工程事实速览：

- 包在仓根 `art/`，入口 `art/__init__.py:8` 一行聚合六大子包（attacks、defences、estimators、evaluations、metrics、preprocessing）；`art/__init__.py:11` 定义 `__version__ = "1.20.1"`，是全仓版本单一来源（`setup.py:48` 用 `get_version("art/__init__.py")` 读它）。
- 日志在导入期即配置：`art/__init__.py:13-37` 的 `LOGGING` 字典（art 包走 `NullHandler`、tests 走 `StreamHandler`），`art/__init__.py:37` 落地 `dictConfig`。
- 全局数值精度与数据目录在 `art/config.py`：`art/config.py:32` `ART_NUMPY_DTYPE = np.float32`（多数攻击/估计器共用），`art/config.py:33` 声明 `ART_DATA_PATH`，由 `art/config.py:43` 的 `set_data_path` 依 `~/.art/config.json`（`art/config.py:60`）落定，默认 `~/.art/data`（`art/config.py:86`）。
- 安装极轻：`setup.py:9-16` 的 `install_requires` 只有 numpy/scipy/scikit-learn/six/setuptools/tqdm 六项，各框架走 `setup.py:59` 的 14 个 extras 桶（pytorch、tensorflow、keras、xgboost……）按需安装；`setup.py:130` `find_packages(exclude=["tests", "tests.*"])`。
- 治理面：`CONTRIBUTING.md:5-6` 鼓励把新攻防成果入库以便社区公平评测，`CONTRIBUTING.md:11` 要求新功能单测覆盖 ≥80% 语句、`CONTRIBUTING.md:9` 要求 PEP 8、`CONTRIBUTING.md:14-17` 要求 DCO 签署；`README.md:84-86` 有 DARPA 资助致谢。

## 2. 五分钟架构

ART 的核心抽象只有两个：**攻击（Attack）** 与 **估计器（Estimator）**，二者通过「能力声明」解耦成插件式架构。

- **估计器侧**：`art/estimators/estimator.py:39` 的 `BaseEstimator` 是全仓最高模型抽象，定义五项参数白名单 `estimator_params`（`art/estimators/estimator.py:45-51`：model/clip_values/preprocessing_defences/postprocessing_defences/preprocessing）与抽象 `predict`（`art/estimators/estimator.py:243`）/`fit`（`art/estimators/estimator.py:255`）。三个 Mixin 按能力扩展：`LossGradientsMixin`（`art/estimators/estimator.py:372`，声明 `loss_gradient` 抽象——白盒攻击的入场券）、`NeuralNetworkMixin`（`art/estimators/estimator.py:418`，`fit_generator` 通用批循环在 `art/estimators/estimator.py:461`）、`DecisionTreeMixin`（`art/estimators/estimator.py:532`，`get_trees`）。分类任务再叠一层 `art/estimators/classification/classifier.py`：`ClassifierMixin`（`:94`，nb_classes 协议）、`ClassGradientsMixin`（`:125`），以及 `Classifier`（`:150`）／`ClassifierLossGradients`（`:158`）／`ClassifierNeuralNetwork`（`:174`）／`ClassifierDecisionTree`（`:204`）四个组合类——它们只做 `estimator_params` 拼接，本质是「类型即能力集」。
- **攻击侧**：`art/attacks/attack.py:93` 的 `Attack` 根基类在构造时校验估计器资格（`art/attacks/attack.py:122-126`，不合格抛 `EstimatorError`）；`art/attacks/attack.py:103` 的 `_estimator_requirements` 元组声明本攻击族需要什么 mixin，`art/attacks/attack.py:173` 的 `is_estimator_valid` 按运行时 MRO 逐项检查（`:186-190`，顶层每一项都必须在 MRO 里；只有嵌套元组项——如 `art/attacks/inference/attribute_inference/black_box.py:84` 的 `(BaseEstimator, (ClassifierMixin, RegressorMixin))`——才是「任一满足即可」）。其下派生九族骨架：`EvasionAttack`（`:205`）、`PoisoningAttack`（`:239`）及 Poisoning 变体（Generator `:263`／Transformer `:307`／ObjectDetector `:337`／BlackBox `:370`／WhiteBox `:394`）、`ExtractionAttack`（`:413`）、`InferenceAttack`（`:432`）、`AttributeInferenceAttack`（`:457`）、`MembershipInferenceAttack`（`:498`）、`ReconstructionAttack`（`:527`）——全部核心方法 `raise NotImplementedError`。
- **接口卫生**：两侧都有 `InputFilter` 元类把 `generate`/`extract`（攻击侧 `art/attacks/attack.py:40`，replacement 列表在 `:86-90`）与 `predict`/`fit`（分类器侧 `art/estimators/classification/classifier.py:37`）动态包成「强制 np.ndarray 输入」的包装函数。
- **数据面**：`art/data_generators.py:44` 的 `DataGenerator` 抽象统一四框架迭代器（Numpy `:101`／Keras `:176`／PyTorch `:220`／TF2 `:262`），供训练器 `fit_generator` 逐批消费。
- **前后处理管线**：估计器的 `_apply_preprocessing`（`art/estimators/estimator.py:295`，按 apply_fit/apply_predict 开关逐个调用 `preprocessing_operations`）与 `_apply_postprocessing`（`:319`）；梯度回传走 `_apply_preprocessing_gradient`（`:393`，**逆序**遍历各预处理器调 `estimate_gradient`，`:406-413`）——防御与梯度近似（BPDA）就挂在这条链上。
- 工具层 `art/utils.py`（1900 行，图谱 PageRank 第一）提供标签操作（`to_categorical` `art/utils.py:727`、`check_and_transform_label_format` `:792`）、攻击成功率 `compute_success`（`:1028`）等；`art/exceptions.py:25` `EstimatorError`、`art/summary_writer.py:30` TensorBoard 摘要、`art/optimizers.py:25` 自带 Adam。

一句话：**攻击声明「我要什么能力的模型」，估计器用 Mixin 组合自证能力，ART 在两者之间做运行时撮合**——170+ 攻击类 × 70+ 估计器类无需互相认识即可组合。

## 3. 目录地图

图谱 16 层（411 个入图文件），按阅读逻辑归并成六组：

**A. 工程与公共设施（图谱层 1＋2，19＋8 文件）**——仓根 README/贡献指南/setup 三件套/Makefile/Dockerfile（`README.md:68` 学习入口表）；`art/__init__.py`、`art/config.py`、`art/utils.py`、`art/data_generators.py`、`art/exceptions.py`、`art/optimizers.py`、`art/summary_writer.py`、`art/visualization.py`。

**B. 攻击体系（图谱层 3–7，6＋38＋36＋25＋18 文件）**——层 3 攻击基类与抽取攻击（`art/attacks/attack.py` ＋ copycat_cnn/knockoff_nets/functionally_equivalent_extraction）；层 4 梯度与优化类逃逸（FGSM／PGD 家族／C&W／DeepFool／AutoAttack 系／boundary／hop_skip_jump／square／zoo／simba／ASR／决策树／PE 恶意软件）；层 5 补丁·纹理·物理与语义类（adversarial_patch／texture／DPatch／graphite／laser／over_the_air／overload／steal_now／feature_adversaries／universal_perturbation）；层 6 投毒（backdoor／clean_label／feature_collision／gradient_matching／bullseye／sleeper_agent／bad_det／dgm／hidden_trigger）；层 7 推理（membership／attribute／mi_face／white_box）。

**C. 估计器体系（图谱层 8–10，27＋34＋34 文件）**——层 8 估计器基类与分类器（keras/pytorch/tensorflow/scikitlearn/catboost/lightgbm/xgboost/gpy/hugging_face/ensemble/blackbox）；层 9 认证估计器（randomized_smoothing／interval／deep_z／derandomized_smoothing／object_seeker）；层 10 回归／检测／语音／生成估计器与 poison_mitigation。

**D. 防御体系（图谱层 11–13，29＋15＋34 文件）**——层 11 预处理器防御（jpeg/mp3/video 压缩、spatial_smoothing、feature_squeezing、pixel_defend、thermometer、variance_minimization、cutout/cutmix/mixup）；层 12 后处理与转换器（class_labels、gaussian_noise、reverse_sigmoid、rounded、high_confidence ＋ defensive_distillation／neural_cleanse／strip）；层 13 毒检测与对抗训练器（activation_defence、spectral_signature、clustering_analyzer、roni、provenance、subsetscanning ＋ adversarial_trainer 族）。

**E. 预处理与评测（图谱层 14＋15，44＋13 文件）**——层 14 与防御无关的通用预处理库（standardisation_mean_std／image_resize／audio l_filter／expectation_over_transformation，按 numpy/pytorch/tensorflow 三栈）；层 15 评测与指标（security_curve 安全曲线、great_score 评分、gradient_check、隐私泄漏指标）。

**F. 示例与 MLOps（图谱层 16，31 文件）**——examples 入门脚本（get_started_* 六框架）、对抗训练示例（自带 ResNet 定义）、`utils/mlops/kubeflow/robustness_evaluation_fgsm_pytorch/src/robustness_evaluation_fgsm_pytorch.py` Kubeflow 组件、`utils/resources/create_model_weights.py` 测试权重生成。

## 4. 核心子系统深读

**① 攻击基类契约（`art/attacks/attack.py`，558 行）**。见第 2 节；补充：`attack_params` ClassVar（`:98`）是 `set_params`（`:154`）的白名单，set 不在表内的键直接 `ValueError`；`__repr__`（`:192`）兼容门面类——参数取不到就退到 `self._attack` 上取（`:200-201`，为 PGD 门面这类委托类设计）；`EvasionAttack.__init__`（`:211`）先把 `_targeted=False` 再 super()，`targeted` 有 property＋setter（`:227-236`）。

**② 估计器 mixin 体系**。`BaseEstimator.set_params`（`art/estimators/estimator.py:151`）按「key 是否为 property／是否有 `_key` 私有属性」分三种路径 setattr，末尾统一重跑 `_update_preprocessing_operations`＋`_check_params`（`:177-178`）——改 preprocessing 参数后管线即时重建。`ClassifierMixin.nb_classes` setter（`art/estimators/classification/classifier.py:114-122`）拒绝 None 或 <2。框架基类在 `art/estimators/pytorch.py:41`（PyTorchEstimator，含 device 管理与 dropout/batchnorm 开关）、`art/estimators/tensorflow.py:42`、`art/estimators/keras.py:41`、`art/estimators/scikitlearn.py:31`。

**③ 分类器三框架＋树模型族**。`PyTorchClassifier`（`art/estimators/classification/pytorch.py:54`，1213 行）按 loss 类型定标签口径（`:152-167`：CrossEntropyLoss 三真／NLL·MultiMargin 概率假／BCE 整数假），`:170-194` 可选 apex AMP；`class_gradient` `:568` 用 autograd 反传。`TensorFlowV2Classifier`（`art/estimators/classification/tensorflow.py:50`，749 行）以可调用 model 为核，`fit_generator` `:273`、`get_activations` `:661`。`KerasClassifier`（`art/estimators/classification/keras.py:55`，643 行）`:124-127` 会强制 build 未构建的模型。`SklearnClassifier`（`art/estimators/classification/scikitlearn.py:57`，1417 行）是**工厂函数**：`:78-84` 按模型类名动态分发到 `Scikitlearn{名字}` 专类。`HuggingFaceClassifierPyTorch`（`art/estimators/classification/hugging_face.py:46`）`:154` 给 `model.forward` 打猴子补丁剥 logits、`:156` `_make_model_wrapper` 用 forward hook 推断层序。树模型族 catboost `:45`／lightgbm `:47`／xgboost `:49`、ensemble `:45`、blackbox `:42`、query_efficient_bb `:43` 各自成文件。

**④ 逃逸攻击两大族**。梯度与优化类 38 文件（图谱层 4）：门面模式代表 `ProjectedGradientDescent`（`art/attacks/evasion/projected_gradient_descent/projected_gradient_descent.py:55`）按估计器类型＋`all_framework_preprocessing` 分派 PyTorch（`:139`）/TF2（`:155`）/Numpy（`:171`）三实现，`generate` 纯委托（`:203`）；`FastGradientMethod` 的需求声明 `(BaseEstimator, LossGradientsMixin)` 在 `art/attacks/evasion/fast_gradient.py:70`。补丁·纹理·物理类 36 文件（图谱层 5）：`AdversarialPatch` 三实现（numpy `art/attacks/evasion/adversarial_patch/adversarial_patch_numpy.py:48`／pytorch `:50`／tensorflow `:50`）各写各的随机贴图；`CompositeAdversarialAttackPyTorch`（`art/attacks/evasion/composite_adversarial_attack.py:49`）`:598-626` 的 scheduled 模式用 sinkhorn＋hungarian 把可导「顺序矩阵」变排列（详见第 7 节）。

**⑤ 投毒与推理攻击**。投毒（层 6，25 文件）：`PoisoningAttackBackdoor`（`art/attacks/poisoning/backdoor_attack.py:34`，数据侧触发器叠加）、`GradientMatchingAttack`（`art/attacks/poisoning/gradient_matching_attack.py:43`）、`FeatureCollisionAttack`（`art/attacks/poisoning/feature_collision_attack.py:42`）、`BullseyePolytopeAttackPyTorch`（`art/attacks/poisoning/bullseye_polytope_attack.py:45`）、`SleeperAgentAttack`（`art/attacks/poisoning/sleeper_agent_attack.py:46`）、目标检测后门 bad_det（`art/attacks/poisoning/bad_det/bad_det_gma.py:37`／`bad_det_oda.py:37`）、生成模型后门 dgm（`art/attacks/poisoning/backdoor_attack_dgm/backdoor_attack_dgm_red.py:36`）。推理（层 7，18 文件）：`MembershipInferenceBlackBox`（`art/attacks/inference/membership_inference/black_box.py:48`）、规则版 `black_box_rule_based.py:40`、label-only `label_only_boundary_distance.py:43`；属性推理 `AttributeInferenceBlackBox`（`art/attacks/inference/attribute_inference/black_box.py:66`）与 baseline `:58`；模型反转 `MIFace`（`art/attacks/inference/model_inversion/mi_face.py:47`）、重建 `DatabaseReconstruction`（`art/attacks/inference/reconstruction/white_box.py:38`）。

**⑥ 防御四族＋训练器**。preprocessor（层 11，29 文件）：根基类三件套见第 7 节②，代表 `FeatureSqueezing`（`art/defences/preprocessor/feature_squeezing.py:41`）、`JpegCompression`（`:46`）、`SpatialSmoothing`（`:42`）、`GaussianAugmentation`（`:38`）、`Mp3Compression`（`:41`）。postprocessor（层 12）：根基类 `art/defences/postprocessor/postprocessor.py:30`，`ClassLabels`（`art/defences/postprocessor/class_labels.py:33`）、`ReverseSigmoid`（`art/defences/postprocessor/reverse_sigmoid.py:36`）等五件。transformer：`DefensiveDistillation`（`art/defences/transformer/evasion/defensive_distillation.py:40`）、`NeuralCleanse`（`art/defences/transformer/poisoning/neural_cleanse.py:41`）、`STRIP`（`art/defences/transformer/poisoning/strip.py:40`）。detector：`ActivationDefence`（`art/defences/detector/poison/activation_defence.py:51`）、`SpectralSignatureDefense`（`art/defences/detector/poison/spectral_signature_defense.py:41`）、`ClusteringAnalyzer`（`art/defences/detector/poison/clustering_analyzer.py:32`）、`RONIDefense`（`art/defences/detector/poison/roni.py:44`）、`ProvenanceDefense`（`art/defences/detector/poison/provenance_defense.py:43`）、逃逸侧 `BinaryInputDetector`（`art/defences/detector/evasion/binary_input_detector.py:38`）与 `SubsetScanningDetector`（`art/defences/detector/evasion/subsetscanning/detector.py:44`）。trainer：基类 `Trainer`（`art/defences/trainer/trainer.py:33`），主力 `AdversarialTrainer`（`art/defences/trainer/adversarial_trainer.py:53`，多攻击轮换＋ratio 替换 `:72-77`），变体 TRADES `:43`／MadryPGD `:48`／AWP `:42`／FBF `:41`／OAAT `:44`／Certified `:84`。

**⑦ 认证估计器（层 9，34 文件）**。随机平滑主线：`RandomizedSmoothingMixin`（`art/estimators/certification/randomized_smoothing/randomized_smoothing.py:38`）＋ `PyTorchRandomizedSmoothing`（`art/estimators/certification/randomized_smoothing/pytorch.py:51`）／TF2 版（`tensorflow.py:51`），子族 smooth_adv/smooth_mix/macer；区间界：`PyTorchIntervalBounds`（`art/estimators/certification/interval/interval.py:418`，certify `:431`）＋ `PyTorchIBPClassifier`（`interval/pytorch.py:204`）；Zonotope 传播：`ZonoDenseLayer`/`ZonoBounds`/`ZonoConv`/`ZonoReLU`（`art/estimators/certification/deep_z/deep_z.py:30`/`:88`/`:207`/`:280`）＋ `PytorchDeepZ`（`deep_z/pytorch.py:189`）；去随机平滑 `PyTorchDeRandomizedSmoothing`（`art/estimators/certification/derandomized_smoothing/pytorch.py:67`）配 ablator 族；`ObjectSeekerMixin`（`art/estimators/certification/object_seeker/object_seeker.py:60`）与 `AbstainPredictorMixin`（`art/estimators/certification/abstain.py:34`）。

**⑧ 预处理与评测**。通用预处理（层 14，44 文件）：`art/preprocessing/preprocessing.py:23` 是 API 垫片——基类其实定义在防御侧再导出（防御与预处理共享同一套 Preprocessor 基类）；`StandardisationMeanStd`（`art/preprocessing/standardisation_mean_std/numpy.py:36`）三栈齐备，`EoTPyTorch`（`art/preprocessing/expectation_over_transformation/pytorch.py:36`）支撑 EOT 期望变换。评测（层 15，13 文件）：`SecurityCurve`（`art/evaluations/security_curve/security_curve.py:39`，逐 eps 扫对抗准确率）、`GreatScorePyTorch`（`art/evaluations/great_score/great_score.py:23`，综合评分）、`Evaluation` 基类（`art/evaluations/evaluation.py:26`）；metrics 梯度检验与隐私泄漏（`art/metrics/privacy/membership_leakage.py:37` 起）。

## 5. 新人第一周路线

图谱 16 步导览排成 5 天。README 本身**没有任何可执行命令**（只有 wiki 链接表，`README.md:68`），动手项以读代码为主，命令一律注明来源文件。

- **Day 1 定位与契约**：读 `README.md:30-53` ＋ `art/__init__.py` ＋ 第 2 节两基类三文件（`art/attacks/attack.py`、`art/estimators/estimator.py`、`art/estimators/classification/classifier.py`）。动手项：读 `examples/get_started_pytorch.py`（全流程：`Net` 定义 `:19`、PyTorchClassifier 装配 `:60-65`、`fit :69`、FGSM `:78`）。
- **Day 2 逃逸攻击主线**：FGSM → PGD 门面三实现 → `DeepFool`（`art/attacks/evasion/deepfool.py:44`）→ `AutoAttack`（`art/attacks/evasion/auto_attack.py:49`）＋ `AutoProjectedGradientDescent`（`art/attacks/evasion/auto_projected_gradient_descent.py:52`）→ 黑盒三件 `BoundaryAttack`（`art/attacks/evasion/boundary.py:50`）/`HopSkipJump`（`art/attacks/evasion/hop_skip_jump.py:50`）/`SquareAttack`（`art/attacks/evasion/square_attack.py:48`）。动手项：对照 `art/utils.py:1028` `compute_success` 看 `generate` 产物怎么被评估。
- **Day 3 估计器横读**：`PyTorchClassifier`／`TensorFlowV2Classifier`／`KerasClassifier`／`SklearnClassifier` 横向比对 predict/fit/loss_gradient 差异；再看 `art/experimental/estimators/classification/jax.py:46`（JaxClassifier，实验预览）。动手项：`examples/README.md` 清单里挑其余入门脚本读。
- **Day 4 防御全线**：preprocessor 三基类（`art/defences/preprocessor/preprocessor.py`）→ 代表防御各读一个 → postprocessor 五件 → transformer 三件 → `AdversarialTrainer`。动手项：读 `examples/mnist_poison_detection.py`（`examples/README.md` 有说明）理解毒检测闭环。
- **Day 5 认证与评测**：randomized_smoothing → interval → deep_z 三条认证路线各读基类；`SecurityCurve` 与 great_score。动手项（可选，命令出自 Makefile）：`make build`（`Makefile:3`，需 Docker）或 `make run-jupyter`（`Makefile:24`）；本地测试 `bash run_tests.sh pytorch`（`run_tests.sh:12` 框架列表第一参）。

## 6. 构建与测试

- **安装打包**：`setup.py:38-43` `get_version` 逐行扫 `art/__init__.py` 取版本，找不到抛 RuntimeError；长描述读 README（`setup.py:6`）。`pyproject.toml:2` black line-length 120、`:13-19` 四个自定义 pytest marker、`:21` mypy ignore_missing_imports；`setup.cfg:5-10` flake8 行宽 120 并豁免 `__init__.py`/`preprocessing.py` 的 F401。`MANIFEST.in:1` sdist 清单有两处失效残留：第 2 行 `CODE_OF_CONDUCT`（实际文件是 `.md` 后缀，靠第 1 行 `*.md` 兜住）、第 4 行 `models/`（仓根无此目录，权重实际在 utils/resources/models/）。
- **Docker／Makefile**：`Dockerfile:1` 基于 nvidia/cuda:11.3.1-cudnn8-runtime-ubuntu20.04，`:7-12` 锁版装 tensorflow 2.9.1/torch 1.12.0 全家（与 `requirements_test.txt:6`/`:28` 代差明显——`Dockerfile:24-25` 注释要求同步，实际没同步）；`:19` `pip3 install .` 装本仓。Makefile 六目标全是 Docker 便捷入口：`build :3`（TF2 镜像）/`build1 :7`（TF1）/`run-bash :15`/`run-test :18`/`run-pep :21`/`run-jupyter :24`——没有本地 lint/test 目标。
- **测试**：本地走 `run_tests.sh`（187 行）：`:6` 压 TF 日志、`:12` 框架列表（tensorflow/keras/pytorch/scikitlearn/kerastf）、`:22` 起逐目录 `pytest --cov=art`，任一失败置 exit_code=1；legacy 模式跑旧框架耦合用例。覆盖率 `.coveragerc:3` source=art、`:13-18` omit 排除 docs/examples/notebooks/tests/utils。**tests/ 目录 251 个文件未入图谱**（.understandignore 裁掉），本文锚不含 tests/；仓根 `conftest.py:65-72` 定义六框架清单、`:79` 模块加载即 `master_seed(1234)` 固定全局种子。

## 7. 设计哲学与坑

**① 契约先行、能力撮合**。攻击不 import 任何具体估计器，只用 `_estimator_requirements` 声明需求（如 `art/attacks/evasion/fast_gradient.py:70`）；估计器用 Mixin 组合自证。代价：类型系统不挡错配，全靠 `art/attacks/attack.py:125` 运行时 `is_estimator_valid` 兜底。

**② 预处理防御的可微化是「近似」不是「解析」**。`Preprocessor.estimate_gradient` 默认恒等返回（`art/defences/preprocessor/preprocessor.py:103`，即 BPDA 恒等近似）；torch 版 `PreprocessorPyTorch`（`:138`）用 `estimate_forward`（`:166`）＋`__call__` 的 numpy↔torch 桥（`:186`）＋`estimate_gradient` 三分支（`:213-243`：object 数组逐元素／同形整体一次／loss 梯度逐类循环）。更底层的桥如 `art/defences/preprocessor/mp3_compression_pytorch.py:87-106`：内嵌 `torch.autograd.Function`，forward 落 numpy 压缩、backward 调 numpy 版 `estimate_gradient`——**梯度是估计值**，攻击方读代码时别当解析梯度用。

**③ 同一攻击多框架各写各的，行为有漂移**。PGD 三实现由门面 `projected_gradient_descent.py:139-185` 分派，选型条件是 `estimator.all_framework_preprocessing`——预处理是否全在框架内做决定走哪条路；adversarial_patch 三实现的随机贴图算法各不相同（numpy 用 scipy 三步、TF2 用两次 `ImageProjectiveTransformV3`）。读跨框架结论时务必确认实现文件。

**④ 已知上游 bug／疑点（读代码实证，未运行验证）**：(a) `art/defences/postprocessor/class_labels.py:57` `class_labels[:, index_labels] = 1` 是**整列索引**——批量多分类下两个样本 argmax 到不同列时输出两列全 1，不是 one-hot（正确写法应为 `class_labels[np.arange(n), index_labels] = 1`）；(b) `art/estimators/poison_mitigation/neural_cleanse/keras.py:415`/`:437` 的 `loss_gradient`/`class_gradient` 直接 `return self.loss_gradient(...)`/`self.class_gradient(...)`（定义在 `:405`/`:417`）——**自调用无限递归**，一旦被调即栈溢出；(c) 回归线 `KerasRegressor` 只支持图模式：`art/estimators/regression/keras.py:134-135` 在 `tf.executing_eagerly()` 为真时直接 raise（TF1 时代实现）；`art/estimators/regression/pytorch.py:422` `fit_generator` 原生路径对回归标签做 `torch.argmax`——沿用分类管线的语义错位；(d) `art/estimators/classification/hugging_face.py:225-228` docstring 自认 `get_layers` 层序不保证正确（forward hook 推断）；(e) `art/estimators/certification/derandomized_smoothing/pytorch.py:318` 起 `get_models` 硬编码 44 个 `vit_*` 模型名；(f) `art/estimators/certification/randomized_smoothing/pytorch.py:103-107`：带 `preprocessing_defences` 时发 warning——高斯噪声加在**防御之后**，顺序与直觉相反。

**⑤ 搬入代码与示例的「副本漂移」**。三份搬入文件带双 MIT 头（识别上游代码的直接线索）：`art/attacks/evasion/auto_conjugate_gradient.py:1-21`（Yamamura 2022）＋`:23` 起（ART 2020）、`art/attacks/evasion/graphite/graphite_blackbox.py`（UMich/UW-Madison ＋ ART）、`art/estimators/certification/randomized_smoothing/smooth_mix/pytorch.py`（Jongheon Jeong ＋ ART）。示例也各抄各的：`examples/adversarial_training_FBF.py:47` 的 PreActBlock shortcut 吃原始 `x`，`examples/adversarial_training_awp.py:47` 吃预激活后的 `out`——对抗训练示例的 ResNet 定义互不一致，复现前先 diff。

**⑥ 巧妙但易被误读的设计**。`CompositeAdversarialAttackPyTorch`（`art/attacks/evasion/composite_adversarial_attack.py:49`）的 scheduled 顺序调度（`:598-626`）：初始化用 `sinkhorn_normalization`＋`hungarian` 把随机矩阵变成排列（`:600-601`），调度期临时把内层迭代降到 3（`:604-605`），对交叉熵代价求「顺序矩阵」梯度（`:619`），序列不变就叠加 `(randn+1)*2` 噪声逃局部最优（`:622-626`）。另两处口径：85 个 `__init__.py` 在图谱中节点名统一改成目录名（引用时用路径）；不足建点门槛的小函数不建节点（`conftest.py` 的 `get_default_framework` 是回补例外）。

## 8. 深入索引

- **explain 12 篇**（`explain/` 目录）：01 工程配置与包入口｜02 攻击基类与估计器契约｜03 逃逸·梯度与优化类｜04 逃逸·补丁纹理物理类｜05 投毒与推理攻击｜06 分类器三框架与树模型族｜07 认证估计器｜08 回归检测语音生成与毒缓解｜09 预处理器防御｜10 通用预处理库｜11 后处理转换器毒检测与训练器｜12 评测指标示例与 MLOps。
- **知识图谱**：仓内 `.understand-anything/knowledge-graph.json`（2,500 节点/4,130 边/16 层/16 步导览，validator 0 issues）；精简输入 `onboard-input.json` 同目录。
- **上游文档快照**：同目录 `repo-docs/`（README/CONTRIBUTING 等，只作背景）。
- **未入图提醒**：tests/（251 py）、notebooks/（94）、docs/（65）、.github/、utils/resources/models/、utils/data/*、LICENSE、AUTHORS、MAINTAINERS.md——本文锚不覆盖这些目录。
