# explain-12 · 评测、指标、示例与 MLOps（图谱层 15+16，44 文件）

> 覆盖 `art/evaluations/`（6）＋`art/metrics/`（7）＝层 15，`examples/`（22＝21 个脚本＋README.md）＋`utils/mlops/`（8）＋`utils/resources/`（1）＝层 16。这是知识图谱的最外环：前 15 层的攻击、估计器、防御都在这里被**量化成数字**、被**示例化成教材**、被**打包成流水线组件**。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`；论文标题按 docstring/arXiv API 现查（2026-12-07）。注意：examples 与 utils 均在入图 411 文件清单内，锚合法；本文仅读不跑。

## 1. 角色定位

层 15 回答「模型到底多鲁棒／多泄密」。两条评估合同：`Evaluation(ABC)`（`art/evaluations/evaluation.py:26`，抽象 `evaluate :32`）之下只有两件——`GreatScorePyTorch`（`great_score/great_score.py:23`，top-2 概率差口径的逐样本 margin 分，详见第 2 节）与 `SecurityCurve`（`security_curve/security_curve.py:39`，扫一串 eps 画鲁棒性曲线，Madry 2017 图 6 即此物，`:21`）；更厚的是 `art/metrics/metrics.py` 函数库——对抗准确率、经验鲁棒性、损失敏感度、CLEVER 族（`:96`／`:152`／`:232`／`:249-346`）。隐私指标独立成 `metrics/privacy/`：PDTP 与 SHAPr（`membership_leakage.py:46/:152`）＋最坏情形成员推理分（`worst_case_mia_score.py`）。树模型专用的**可验证**鲁棒性在 `verification_decisions_trees.py:165`。层 16 则是外围资产：21 个示例脚本（加 `README.md` 共 22 个入图文件；每个攻击/防御族至少一个 runnable）、Kubeflow 流水线组件（`utils/mlops/kubeflow/robustness_evaluation_fgsm_pytorch/`）、以及为测试造模型权重的资源脚本（`utils/resources/create_model_weights.py:130`）。

## 2. 内部结构

**metrics.py 函数族**：`get_crafter :72` 按攻击名字符串实例化 EvasionAttack（评估脚本的便捷工厂）；`adversarial_accuracy :96`＝模型在对抗样本上的准确率；`empirical_robustness :152` 的 docstring 挂 DeepFool 论文（arXiv 1511.04599）——以最小扰动半径度量鲁棒性；`loss_sensitivity :232` 挂 arXiv 1706.05394《A Closer Look at Memorization in Deep Networks》——按损失大小排样本记忆度；CLEVER 三兄弟 `clever :249`／`clever_u :305`／`clever_t :346`（无目标／目标／top-k 变体）给与攻击无关的鲁棒性极值估计；`wasserstein_distance :446` 收尾。`gradient_check.py` 的 `loss_gradient_check :31` 是**数值梯度 vs 解析梯度**的对账器——框架移植或自定义层的第一道质检。

**GREAT score 的算法体**（`great_score/great_score.py:34-57`）：`evaluate` 先 `predict` 取 argmax 算准确率（`:45-46`），再取预测概率的 top-2（`k = 2`＋`np.argpartition`，`:49-51`），对**分类正确**的样本计 `top1−top2` 概率差、错分样本记 0（`np.where(correct_predictions, ...)`，`:55`），最后取均值（`:56-57`）。语义：正确且「赢得干脆」的样本贡献大、险胜/错分贡献近零——一个把准确率与置信 margin 压进单数字的紧凑指标。注意其类型注解写 `tuple[list[float], float]`（`:34`），但实现返回的是 `(average_great_score, accuracy)` 两个标量（`:58`，第二个是准确率）——注解与实现不一致，消费时按两个标量处理。

**SecurityCurve**：构造收 `eps` 标量或列表（`security_curve.py:46`），`evaluate :58` 对每个 eps 跑攻击取准确率；`_check_gradient :121`＋`detected_obfuscating_gradients :115` 是亮点——**梯度掩蔽检测**（模型表面鲁棒实为梯度不可用，曲线假高）。

**隐私指标三件**：`PDTP :46`（论文 arXiv 1712.09136《Towards Measuring Membership Privacy》）与 `SHAPr :152`（arXiv 2112.02230《SHAPr: An Efficient and Versatile Membership Privacy Risk Metric》）在 `membership_leakage.py`，配 `ComparisonType(Enum) :37`；`worst_case_mia_score.py` 的 `get_roc_for_fpr :55`／`get_roc_for_multi_fprs :98`（底层 `_calculate_roc_for_fpr :36`）按 arXiv 2112.03570《Membership Inference Attacks From First Principles》实现**最坏情形**攻击者口径的 ROC——与 explain-05 的成员推理攻击（平均情形）互补。

**树验证器**：`verification_decisions_trees.py` 自建轻量几何代数——`Interval :38`／`Box :54`（`intersect_with_box :70`／`get_intersection :89`）／`LeafNode :116`／`Tree :149`，核心 `RobustnessVerificationTreeModelsCliqueMethod :165` 的 `verify :184` 把「样本在扰动球内是否改变预测」化成叶节点盒的 k 部团搜索（`_get_k_partite_clique :295`，论文 arXiv 1906.03849《Robustness Verification of Tree-based Models》）——与 explain-03 决策树攻击共用树解剖（`get_trees`），一个找反例一个给证明。

**MLOps 组件**：`component.yaml:19-21` 定义 Kubeflow 管道件「Adversarial Robustness Evaluation」——描述里明言**不建议只用 FGSM 评估鲁棒性**并链 1902.06705 指南（`:23-25`）；inputs 收 `model_id`／`epsilon :26-27`／`model_class_file :28`／`model_class_name :29`。实现三件：`robustness.py` 的 `robustness_evaluation :36`（主流程）、`robustness_evaluation_fgsm_pytorch.py` 的 `get_secret :25`（K8s secret 挂载读取）、`robustness_util.py` 的指标对。两个指标的分母语义值得读：`get_perturbation_metric :68` 只对**预测翻转**的样本（argmax 变化掩码，`:69`）计 `‖x_adv−x‖₂ / ‖x‖₂` 的均值（`:74-77`）——相对 L2 扰动，与绝对半径口径不同；`get_confidence_metric :81` 只对**类别未变**的样本（`:88` 掩码）算攻击前后 top 置信度的相对变化（`:96` 的差比公式）——翻转看扰动、未翻转看动摇，两个掩码互补成完整的攻击效果面。汇总在 `get_metrics :27`：干净/对抗双准确率＋上述两指标一次返回（`:34-39` 的四键 dict，键名里就写着 correctly/misclassified 的掩码语义）。`Dockerfile`＋`model_files/__init__.py` 补齐容器面。

## 3. 外部连接

- **对攻击层（层 3-7）**：`get_crafter :72` 是攻击名的反射工厂；SecurityCurve 的 evaluate 内部直接用 PGD（`security_curve.py` 的 import）；示例脚本逐件把攻击-估计器配对固化（见第 4 节）。
- **对估计器（层 8）**：所有指标函数第一参是 `CLASSIFIER_TYPE`／`CLASSIFIER_LOSS_GRADIENTS_TYPE`（`metrics.py:96/:232`）——`loss_sensitivity` 只吃有梯度的估计器，与 `_estimator_requirements` 同一契约观。
- **对决策树线（层 8×explain-03）**：`RobustnessVerificationTreeModelsCliqueMethod` 构造收 `ClassifierDecisionTree`（`verification_decisions_trees.py:173`）——XGBoost/LightGBM/CatBoost 包装器的 `get_trees` 输出直接喂验证器。
- **对隐私攻击（explain-05）**：worst-case MIA 分数就是把 explain-05 成员推理攻击做成**评估指标**——攻击与指标在隐私维度合流。
- **对防御层（层 11-13）**：`mnist_poison_detection.py:17` 示例消费 `ActivationDefence`；对抗训练六示例消费层 13 全部训练器变体——示例是防御层的验收台。
- **对 CI/工程生态**：`create_model_weights.py` 的三个入口（`:34/:84/:130`）生成 scikit 权重供仓内测试；Kubeflow 组件把 ART 嵌进 K8s 训练流水线——层 16 是仓与外部 MLOps 世界的接缝。

## 4. 数据流

**指标计算流**（以 SecurityCurve 为例）：eps 列表（`:46`）→ 对每档跑攻击 → `_get_accuracy :188` 记准确率 → 曲线数据；每步再过 `_check_gradient :121`，梯度范数异常即置位 `detected_obfuscating_gradients :115`——曲线与「曲线可信吗」双输出。**树验证流**：样本 → 盒（`Box :54`，按特征扰动界构 interval）→ 沿树下行收集可达叶（`LeafNode :116`）→ `_get_k_partite_clique :295` 在每棵树的叶集合间找团 → 团存在即**所有树一致**，认证成立。

**示例矩阵**（import 行实证）：`get_started_keras.py:14`／`get_started_pytorch.py:12`／`get_started_tensorflow_v2.py:10`／`get_started_scikit_learn.py:11` 四件同构——load_mnist→classifier→FastGradientMethod；树模型走黑盒 `ZooAttack`（`get_started_lightgbm.py:11`／`get_started_xgboost.py:11`）；检测/跟踪三件——`get_started_fasterrcnn.py:30-31`（RobustDPatch）、`get_started_yolo.py:26-27`（PGD）、`get_started_pytorch_goturn.py:26`（PyTorchGoturn，`:224` 再补 PGD）。训练六件全是「PGD＋训练器＋cifar10」模板（`adversarial_training_trades.py:14-18` 等四件 PyTorch 变体；`adversarial_training_cifar10.py:12-14` 老式 DeepFool+Keras；`adversarial_training_data_augmentation.py:12-16` PGD+KerasDataGenerator+AdversarialTrainer+load_cifar10，是该族唯一的 Keras 线）。最早两件演示稿——`mnist_cnn_fgsm.py:11-12`（KerasClassifier+FastGradientMethod）与 `mnist_cnn_features_level_fgsm.py:13-14`（同攻击打到**中间特征层**，演示攻击可作用于任意可微层）；检测线 `mnist_poison_detection.py:13-19`（image_perturbations 造毒→`KerasClassifier`→`ActivationDefence`→`evaluate_defence` 全链）；`application_object_detection.py:5-6`（PGD×PyTorchFasterRCNN，最小 OD 攻击样板）。投毒两件走生成模型后门（`backdoor_attack_dgm_red.py:13-16`（ReD×TensorFlowV2Generator）与 `backdoor_attack_dgm_trail.py:11-16`（TRAIL 版，多收 TensorFlowV2Classifier:14 与 TensorFlowV2GAN:15 两估计器））——同一目录里这对「red／trail」就是 explain-05 讲过的两代 DGM 后门攻击的现成驱动。

**MLOps 流水线流**：Kubeflow 管道传 `model_class_file` 等输入（`component.yaml:26-29`）→ 容器内 `robustness_evaluation :36` 装载模型（secret 经 `get_secret :25`）→ FGSM 造对抗 → `get_metrics :27` 算扰动与置信度两指标 → 结果回管道。这是「评估即组件」的最小可行样板。

## 5. 设计决策

- **评估分合同（Evaluation ABC）与函数库（metrics.py）两形态**：SecurityCurve/GREAT 是有状态对象（可 plot、可增量），指标函数是一次性计算——小 API 面各取所需。
- **梯度掩蔽检测内置于曲线评估**（`security_curve.py:115/:121`）：ART 的立场是「准确率数字必须附梯度可信度」——对抗评估的假阳性主要来自梯度掩蔽，检测它比修它更可行。
- **隐私指标按攻击者强度分档**：PDTP/SHAPr 是平均风险、worst-case ROC 是上限风险——两档并存防止「低风险报告」误导。
- **示例即契约测试**：21 个示例覆盖每个攻击族的最低可用组合——它们长期随 CI 手动维护，是 API 破坏性变更的第一现场（get_started 系列的 import 行几乎每个大版本都改）。
- **Kubeflow 组件自我警告**（`component.yaml:23-25` 明言别只用 FGSM）：外围工具也不放弃科学口径——评估指南（1902.06705）贯穿到最后一层。
- **测试资源脚本独立于测试**（`create_model_weights.py:130`）：权重生成与消费分离，仓内二进制资源可追溯可再生。

## 6. 新人提示

- 看 SecurityCurve 结果先查 `detected_obfuscating_gradients :115`——True 时曲线无意义（梯度掩蔽假鲁棒），这是使用 ART 评估最常见的坑。
- `empirical_robustness :152` 的语义依赖其内部攻击（DeepFool 口径）——引用数字时写清「DeepFool 攻击半径」，别与 PGD 口径混报。
- CLEVER 三变体（`:249/:305/:346`）是**估计**不是证书——与 explain-07 的 certified 半径（严格界）勿混；两者数字不可比。
- `robustness_evaluation_fgsm_pytorch` 的指标只有扰动距离＋置信度偏移两件（`robustness_util.py:68/:81`）——它是**演示组件**，认真评估回 `art/metrics`＋多攻击组合（组件描述自己也这么说，`component.yaml:23-25`）。
- 示例脚本不是文档副本：多数示例默认下载 MNIST/CIFAR10 与预训练权重——复现前读 import 与 `load_*` 行确认数据源，别在离线环境直接跑。
- `get_crafter :72` 只认白名单攻击名——自定义攻击类直接传对象，不走字符串工厂。
- 树验证器只吃 `ClassifierDecisionTree` 系（`:173`）——深度模型的可验证鲁棒性走 explain-07 的 DeepZ/IBP 线，两条认证线不互通。
- `loss_gradient_check :31` 在自研估计器上应作为**冒烟测试第一步**——数值/解析梯度不符时，后面所有梯度攻击的结果都是噪声。
