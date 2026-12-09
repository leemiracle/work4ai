# explain-11 · 后处理、转换器、毒检测与对抗训练器（图谱层 12+13，49 文件）

> 覆盖 `art/defences/` 的后处理 7 件（层 12）、转换器 7 件（层 12）、逃逸/投毒检测器 19 件（层 13）、训练器 15 件（层 13）。预处理防御见 explain-09、毒缓解估计器见 explain-08。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`；论文标题按 docstring Paper link 经 arXiv API 现查或链接自述（2026-12-07）。

## 1. 角色定位

防御侧四大件在两层的分工：**后处理**（`Postprocessor`，`art/defences/postprocessor/postprocessor.py:30`）改模型**输出**——加噪、截断、反 sigmoid；**转换器**（`Transformer`，`art/defences/transformer/transformer.py:33`）把分类器**变成另一个分类器**——蒸馏换标签、Neural Cleanse／STRIP 换 predict（这两件是 explain-08 同名 mixin 的 Transformer 门面）；**检测器**（`detect_poison`／`detect` 两族）不给模型动手术，只**报警**——激活聚类、谱签名、RONI、子集扫描；**训练器**（`Trainer`，`art/defences/trainer/trainer.py:33`）是鲁棒训练的编排器——九个对抗训练变体从 Madry PGD 到两个认证训练器。检测器与训练器是攻防对弈的正反面：检测器消费攻击产物，训练器把攻击嵌进训练循环。

## 2. 内部结构

**后处理五件**：`ClassLabels`（`class_labels.py:33`，`__call__ :47-59` 把概率压成 one-hot）、`GaussianNoise`（`gaussian_noise.py:35`，`scale=0.2 :42`，给预测加噪）、`HighConfidence`（`high_confidence.py:34`，`cutoff=0.25 :41`，低置信清零）、`Rounded`（`rounded.py:34`，`decimals=3 :41`）、`ReverseSigmoid`（`reverse_sigmoid.py:36`，论文《Defending Against Machine Learning Model Stealing Attacks Using Deceptive Perturbations》arXiv 1806.00054）——`__call__ :63-80` 先 `np.clip(preds, 1e-9, 1-1e-9) :76`，多类分支按 `beta*(sigmoid(−gamma*log((1−p)/p))−0.5) :79` 从预测里扣掉一个反 sigmoid 扰动——输出概率被系统性扭曲，用于挫败模型窃取攻击的查询。

**转换器三方向**：`DefensiveDistillation`（`transformer/evasion/defensive_distillation.py:40`，arXiv 1511.04508《Distillation as a Defense...》）的 `__call__ :63` 用教师模型软标签重训学生（`fit :94` 显式 NotImplementedError——蒸馏逻辑全在 call 里）；`NeuralCleanse`（`transformer/poisoning/neural_cleanse.py:41`）的 `__call__ :73-84` 暴露触发器逆向的全部超参（`steps=1000`／`init_cost=1e-3`／`norm=2`／`learning_rate=0.1`／`attack_success_threshold=0.99`／`patience=5`＋early_stop 族；返回类型是 `KerasNeuralCleanse`，`:87`——Transformer 版只支持 Keras）；`STRIP`（`transformer/poisoning/strip.py:40`，arXiv 1902.06531）`__call__ :61-72` 收 `num_samples=20`／`false_acceptance_rate=0.01`，用 `self.classifier.__class__ :72` 重建一个带 STRIP predict 的同型分类器。

**逃逸检测四件＋子集扫描四件**：`BinaryInputDetector`（`detector/evasion/binary_input_detector.py:38`）在输入上训二分类器（干净 vs 对抗）；`BinaryActivationDetector :38`（`binary_activation_detector.py`）在**中间层激活**上训二分类器（`_get_activations :79`）；`BeyondDetectorPyTorch`（`beyond_detector.py:41`，openreview S4LqI6CcJ3）对每张图做 `_multi_transform :100` 变换组、比 `_get_metrics :105` 的分数漂移；`SubsetScanningDetector`（`subsetscanning/detector.py:44`）是唯一的统计扫描线——`_calculate_pvalue_ranges :125` 把激活折成 p 值区间、`scan :156` 找**异常子集**，背后三件纯算法件：`Scanner`（`scanner.py:34`，`fgss_individ_for_nets :42`／`fgss_for_nets :93`——快速广义扫描统计）、`ScanningOps`（`scanningops.py:29`，`optimize_in_single_dimension :35`＋`single_restart :140` 坐标上升）、`ScoringFunctions`（`scoring_functions.py:27`，Berk-Jones `:33`／higher-criticism `:69`／Kolmogorov-Smirnov `:89` 三种非参数计分）。

**投毒检测七件**：契约 `PoisonFilteringDefence`（`detector/poison/poison_filtering_defence.py:37`，`detect_poison :57`＋`evaluate_defence :67`）。`ActivationDefence`（`activation_defence.py:51`，arXiv 1811.03728《Detecting Backdoor Attacks... by Activation Clustering》）最厚——`cluster_activations :242`→`analyze_clusters :306`→`exclusionary_reclassification :358`，外加 ground-truth／cross-validation 双路重标（`:439`／`:504`）与可视化（`:573`／`:618`）；判据独立在 `ClusteringAnalyzer`（`clustering_analyzer.py:32`）——簇大小 `:52`／簇距 `:104`／相对大小 `:193`／轮廓系数 `:257` 四判据。`SpectralSignatureDefense`（`spectral_signature_defense.py:41`，NeurIPS 2018 论文挂 PDF）用协方差 top 奇异向量投影截尾（`detect_poison :102`，打分在 `spectral_signature_scores :171`）；`RONIDefense`（`roni.py:44`，挂 Berkeley Tygar PDF）按删样本性能位移判可疑（`is_suspicious :172`、校准 `get_calibration_info :186`）；`ProvenanceDefense`（`provenance_defense.py:43`，IEEE 8473440）按数据来源信任级分三路（`detect_poison :124`→partially_trusted `:152`／untrusted `:191`）；`GroundTruthEvaluator`（`ground_truth_evaluator.py:32`）不检测，只算混淆矩阵对账（`analyze_correctness :42`／`get_confusion_matrix :103`）。

**训练器九变体**：契约 `Trainer`（`trainer.py:33`，`fit :45`＋`get_classifier :64`）。基础 `AdversarialTrainer`（`adversarial_trainer.py:53`，arXiv 1705.07204《Ensemble Adversarial Training》）吃 attacks 列表（`:72`），`fit :197`／`fit_generator :104` 双入口；`AdversarialTrainerMadryPGD`（`art/defences/trainer/adversarial_trainer_madry_pgd.py:48`，arXiv 1706.06083）。四个「损失变体」都是抽象基类＋PyTorch 实现的双件套：TRADES（`trainer/adversarial_trainer_trades.py:43`，PMLR v97；docstring 自述 TRADES loss＝干净 CE＋干净/对抗 KL，故必须框架特定实现——PyTorch 版 `adversarial_trainer_trades_pytorch.py:46` 收 `beta :53`）、AWP（`trainer/adversarial_trainer_awp.py:42`，NeurIPS 2020；docstring 自述 double perturbation＝输入扰动＋**参数扰动**）、FBF（`trainer/adversarial_trainer_fbf.py:41`，openreview；docstring 警告对数据增强/梯度裁剪/lr 调度敏感——PyTorch 版 `trainer/adversarial_trainer_fbf_pytorch.py:44` 的 `eps=8 :56`）、OAAT（`trainer/adversarial_trainer_oaat.py:44`，Springer 章节，同 double perturbation）。两个认证训练器各带 `DefaultLinearScheduler`（`certified_adversarial_trainer_pytorch.py:61` 的 `step :76` 线性升温界）：`AdversarialTrainerCertifiedPytorch :84`（双论文链接 PMLR v80 mirman18b＋arXiv 1810.12715）有 `predict_zonotopes :384`、`ibp_certified_trainer_pytorch.py:95` 的 `AdversarialTrainerCertifiedIBPPyTorch` 有 `predict_intervals :434`——分别接 explain-07 的 DeepZ 与 IBP 估计器。`DPInstaHideTrainer`（`dp_instahide_trainer.py:47`，arXiv 2103.02079 DP-InstaHide）是唯一对抗**投毒**的训练器（`_generate_noise :88` 差分隐私增强）。

## 3. 外部连接

- **对 explain-08 的同名件**：`art/defences/transformer/poisoning/neural_cleanse.py:41` 与 `art/defences/transformer/poisoning/strip.py:40` 是 mixin 版（估计器侧）的 Transformer 门面——`STRIP.__call__ :72` 用 `classifier.__class__` 反射重建，两侧共享实现但入口合同不同（Transformer 收 classifier、mixin 直接混入）。
- **对认证估计器（层 9）**：两个 certified trainer 的 `set_forward_mode`（`certified_adversarial_trainer_pytorch.py:400`／`ibp_certified_trainer_pytorch.py:465`）切换普通/zonotope/interval 前向——训练时用自然梯度、认证时换区间传播，DeepZ 与 IBP 的层算子（explain-07）由此被复用。
- **对攻击层**：`AdversarialTrainer` 构造收 `EvasionAttack` 列表（`adversarial_trainer.py:72`）——PGD 等攻击类直接成为训练循环的对抗源；`BinaryInputDetector.fit :55` 需要攻击先造对抗样本当负类——攻击是检测器的数据工厂。
- **对估计器契约**：`Trainer.__init__` 收 `CLASSIFIER_LOSS_GRADIENTS_TYPE`（`trainer.py:38`）——训练器只吃有梯度的分类器，与 explain-02 的 mixin 分层咬合。
- **对后处理链**：`Postprocessor.__call__` 只吃 `preds`（`art/defences/postprocessor/postprocessor.py:77`）——挂载点在 `BaseEstimator._apply_postprocessing`（`art/estimators/estimator.py:319`），与预处理链对称。
- **评测口径**：ActivationDefence 与 SpectralSignature 头部都引 arXiv 1905.13409（Bypassing Backdoor Detection）——文档明示「这些防御有已知绕过」，与 explain-05 的 Bullseye 攻击呼应。

## 4. 数据流

**后处理流**：模型概率 → `__call__(preds)`（如 `reverse_sigmoid.py:76-80`：clip→反 sigmoid 扣减）→ 用户。反传时后处理被视为常数（无 `estimate_gradient`），攻击梯度落在后处理**前**——这正是 ReverseSigmoid 的防御机理：窃取攻击从扭曲输出反推的梯度是错的。

**毒检测两段流**：`ActivationDefence.detect_poison :164` 先 `cluster_activations :242`（对 penultimate 激活聚簇）再 `analyze_clusters :306`（判哪簇是毒）；`evaluate_defence :116` 用 `GroundTruthEvaluator.analyze_correctness :42` 对账真值。Spectral 线一段流：`detect_poison :102` 激活矩阵→`spectral_signature_scores :171`（奇异向量投影）→ 分位数截断出可疑名单。RONI 流是**训练模拟**：对每个可疑子集训练/评估算性能位移（`is_suspicious :172`）——最重但最直观。

**对抗训练流**（以 PyTorch TRADES 为例）：`fit :66` 逐批 `_batch_process :220`——干净样本过 CE、攻击样本（构造时传入的 `attack` 生成）与干净输出算 KL，两项按 `beta` 配比；FBF 的 `_batch_process :198` 单步同时最大化损失造对抗与最小化损失更新参数（`eps=8 :56` 固定半径）。认证训练流：两个 `fit`（`art/defences/trainer/certified_adversarial_trainer_pytorch.py:162` 与 `art/defences/trainer/ibp_certified_trainer_pytorch.py:220`）每 epoch 用 scheduler 线性放大扰动界（`DefaultLinearScheduler.step :76`），前向模式在自然/区间间切换（`set_forward_mode :400`）——训练稳定性与认证严格性的折中。

**子集扫描流**：激活→p 值区间（`art/defences/detector/evasion/subsetscanning/detector.py:125`）→`Scanner.fgss_for_nets :93` 在「记录×属性」矩阵上找让计分函数（BJ/HC/KS，`scoring_functions.py:33-89`）最大的属性子集（`ScanningOps.optimize_in_single_dimension :35` 坐标搜索）→异常子集即对抗证据。

## 5. 设计决策

- **Postprocessor 故意不进梯度链**（`postprocessor.py:77` 只有 `__call__`）：输出侧防御的语义就是「让攻击看到的输出失真」——梯度穿不过后处理是特性不是缺陷（ReverseSigmoid 的全部价值在此）。
- **Transformer 门面与 mixin 双轨**：Neural Cleanse／STRIP 既可当估计器 mixin（explain-08）又可当 Transformer——前者侵入模型类、后者工厂式重建（`art/defences/transformer/poisoning/strip.py:72`），两种集成口味留给用户。
- **检测器统一「返回报告＋索引」合同**（`detect_poison :57`／`detect :56` 返回 `(dict, list)`）：报告可序列化、索引可掩码——下游 `evaluate_defence` 用同一合同对账，评测与防御解耦。
- **损失变体训练器一律抽象基类＋框架实现**（TRADES/AWP/FBF/OAAT 四对）：docstring 自述原因是损失需要框架内建算子（KL、二阶扰动）——跨框架语义无法在 numpy 层表达，宁缺毋滥。
- **ClassLabels 的 `[:, index_labels]` 整列索引（`class_labels.py:57`）疑似上游 bug**——numpy 该写法会把每个样本的 argmax 索引集合广播到所有行（正确应逐行 `np.arange` 索引）；二分类分支 `:59` 不受影响。复用该后处理前先验证多类输出。
- **防御文档随论文披露已知绕过**：`ActivationDefence` 与 `SpectralSignatureDefense` 的 docstring 都链 arXiv 1905.13409（《Bypassing Backdoor Detection Algorithms in Deep Learning》——正是 explain-05 里 `PoisoningAttackAdversarialEmbedding` 的论文）；预处理防御 13 个文件（feature squeezing／spatial smoothing／cutout／mixup／cutmix）则链 arXiv 1803.09868（《Bypassing Feature Squeezing by Increasing Adversary Strength》）。ART 的立场是「防御无银弹」，代码即论文复现、局限随论文走。

## 6. 新人提示

- **`ClassLabels` 多类分支疑似 bug**（`class_labels.py:55-57`）：argmax 后整列赋 1——用于评估前先手验一行小样本，别默认它是正确的 one-hot。
- `ReverseSigmoid` 的 `beta/gamma`（`reverse_sigmoid.py:43`）调大固然更骗窃取者，但正常用户的置信度也被扭曲——部署前量化精度损失。
- `NeuralCleanse`（Transformer 版）`__call__` 的触发器逆向是**优化循环**（`steps=1000 :76`），对每类都要跑一遍——大数据集上离线跑，别挂推理热路径。
- 子集扫描三计分函数（`scoring_functions.py:33-89`）对 p 值分布形状敏感程度不同——BJ 对尾部异常最灵，KS 对整体漂移最稳，换函数要重校阈值。
- 四个损失变体训练器只有 PyTorch 实现（TRADES `:46` 等）——TF 用户目前只能用基础 `AdversarialTrainer`＋Madry 变体。
- 认证训练器的 `predict_zonotopes :384`／`predict_intervals :434` 返回的是**界**不是点估计——评估脚本按 (预测, 半径/区间) 消费，与 explain-07 的 certify 返回同构。
- `RONIDefense` 的成本是「每批候选样本一次重训」（`roni.py:125`）——线上不可用，只在数据准入阶段跑。
- `DPInstaHideTrainer` 防**投毒**不防逃逸（`dp_instahide_trainer.py:47`）——与同目录其它九个防逃逸的训练器威胁模型不同，选型先分清攻击面。
