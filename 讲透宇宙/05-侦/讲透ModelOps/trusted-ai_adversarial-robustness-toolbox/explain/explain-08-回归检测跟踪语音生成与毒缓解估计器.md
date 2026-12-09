# explain-08 · 回归／检测／跟踪／语音／生成估计器与投毒缓解（图谱层 10，34 文件）

> 覆盖 `art/estimators/` 下五类**非分类**估计器（regression 5／speech_recognition 3／object_detection 9／object_tracking 2／gan+generation 3）与 `art/estimators/poison_mitigation/` 3 件。分类器主线见 explain-06。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`；论文标题按 docstring Paper link 经 arXiv API 现查（2026-12-07）。

## 1. 角色定位

层 10 把 ART 的攻击面从分类扩展到五种任务形态。**回归线**（`art/estimators/regression/regressor.py:35` 的 `Regressor` 基类）让 PGD／黑盒攻击能打连续输出模型；**检测线**（`art/estimators/object_detection/object_detector.py:44` 的 `ObjectDetector`）与**跟踪线**（`art/estimators/object_tracking/object_tracker.py:44` 的 `ObjectTracker`）把「标签」换成 `list[dict]`（boxes/labels/scores），攻击目标变成定位框；**语音线**（`art/estimators/speech_recognition/speech_recognizer.py:34` 的 `SpeechRecognizerMixin`）处理 CTC 解码与音频专用的损失；**生成线**（`art/estimators/gan/tensorflow.py:36` 的 GAN 与 `art/estimators/generation/tensorflow.py:43` 的 Generator）服务逃逸与逆向类攻击的生成器目标。最后 `poison_mitigation/` 三件是「防御写成估计器」的又一族——Neural Cleanse（`art/estimators/poison_mitigation/neural_cleanse/neural_cleanse.py:36`）与 STRIP（`art/estimators/poison_mitigation/strip/strip.py:38`）都混入 `AbstainPredictorMixin`（explain-07），predict 语义被改写为「可疑输入弃权」。

## 2. 内部结构

**回归族**：契约只有 `RegressorMixin`（`art/estimators/regression/regressor.py:29`，predict 返回数值数组而非概率）。`PyTorchRegressor`（`regression/pytorch.py:49`）方法面与分类版对称——`compute_losses :581`、`custom_loss_gradient :706`、`_make_model_wrapper :950`；`KerasRegressor`（`regression/keras.py:56`）带中间层接线（`input_layer :240`／`output_layer :250`）与模块级 `generator_fit :683`；`ScikitlearnRegressor :48` 下挂 `ScikitlearnDecisionTreeRegressor :192`（`get_decision_path :256`／`_get_leaf_nodes :291`，树解剖同 explain-06）。最有特色的是 `BlackBoxRegressor`（`regression/blackbox.py:43`）：`get_classifier(thresholds) :115-140` 用 `np.digitize` 把回归输出分箱成 `len(thresholds)+1` 类再包成 `BlackBoxClassifier`（`:127` 的 `np.eye` one-hot）——**回归转分类的桥**，让分类器专属攻击（如 HopSkipJump）可作用于回归器；`FuzzyMapping :218` 与 `_make_lookup_predict_fn :251` 支持浮点模糊匹配的预测查表。

**语音族**：`PytorchSpeechRecognizerMixin`（`speech_recognition/speech_recognizer.py:40`）定义 `compute_loss_and_decoded_output :47`（损失与解码输出一起返回——CTC 训练的典型形态）、`to_training_mode :62`、`sample_rate :70`。两个实现：`PyTorchDeepSpeech`（`speech_recognition/pytorch_deep_speech.py:51`，Deep Speech 2，arXiv 1512.02595）的 `predict :347` 返回 `(input_lengths, decoded)` 元组或数组双形态；`PyTorchEspresso`（`speech_recognition/pytorch_espresso.py:56`，arXiv 1909.08723）的 model 属性直接给 `SpeechTransformerModel`（`:592`）。

**检测族**：`PyTorchObjectDetector`（`object_detection/pytorch_object_detector.py:45`）是骨架——`_translate_labels :258`／`_translate_predictions :269` 负责内部格式与 `list[dict]` 互转、`_get_losses :291`、`loss_gradient :332`、`fit :433`；`attack_losses` 属性（`:173`）允许攻击只取部分损失项。三个子类：`PyTorchFasterRCNN :45`（arXiv 1506.01497）、`PyTorchYolo :46`（YOLOv3，arXiv 1804.02767，`_translate_labels :122` 把 boxes 拼成 YOLO 张量）、`PyTorchDetectionTransformer :46`（DETR，arXiv 2005.12872）。DETR 的损失件独立在 `object_detection/detr.py`——`NestedTensor :34`（tensors+mask）、`HungarianMatcher :67`（`cost_class/cost_bbox/cost_giou :73` 三代价的匈牙利匹配）、`SetCriterion :142`（`dice_loss :169`／`sigmoid_focal_loss :182`（alpha=0.25、gamma=2）／`loss_labels :199`／`loss_boxes :231`／`loss_masks :250`），文件尾的 `grad_enabled_forward :465` 注释自述 Adapted from facebookresearch/detr。`PyTorchYoloLossWrapper`（`object_detection/pytorch_yolo_loss_wrapper.py:25`）是个薄 `torch.nn.Module` 适配器（文件 70 行）：`forward :44` 转调第三方 YOLO 的 loss——把不可见的损失函数暴露给梯度攻击。TF 侧 `TensorFlowV2FasterRCNN`（`object_detection/tensorflow_v2_faster_rcnn.py:48`）`fit :389` 直接 `raise NotImplementedError`（`:390`，预训练模型只攻不训），`_load_model :169` 拉起 TF 对象检测 API 检查点；`object_detection/utils.py` 的 `convert_tf_to_pt :33`／`convert_pt_to_tf :66` 负责**框格式双轨**：TF 用 `[y1,x1,y2,x2]` 归一化、PyTorch 用 `[x1,y1,x2,y2]` 像素坐标。

**跟踪族**：`PyTorchGoturn`（`object_tracking/pytorch_goturn.py:89`，docstring 只有一句话——按代码写）实现 GOTURN 式三段 API：`init(image, box) :744`（首帧定框）→ `update(image) :759`（逐帧回归）→ `track(img_files, box, visualize) :786`（整段视频）；核心回归在 `_track_step :377`（前帧＋现帧＋旧框进网络出残差）。文件头是**双 MIT**（ART 2021＋`Copyright (c) 2019 Nrupatunga`，`:21`）——社区 GOTURN 实现的移植；类 docstring 只有一句话（`:90-92`），语义按代码写。

**生成族**：`TensorFlowV2GAN`（`gan/tensorflow.py:36`）的 `predict :68-76` 就是 `generator.predict(x)`——x 是**种子**，predict 语义＝生成样本；`fit :87` 交替训练 G/D（`generator_loss :147`／`discriminator_loss :161`）；`loss_gradient :174-175` 直接 `NotImplementedError`。`TensorFlowV2Generator`（`generation/tensorflow.py:43`）走编码-解码语义（`encoding_length :96`），`loss_gradient :132` 可用。

**毒缓解族**：`NeuralCleanseMixin`（`poison_mitigation/neural_cleanse/neural_cleanse.py:36`，S&P 2019 论文挂 PDF 链接非 arXiv）的 `mitigate :145` 三模式——`unlearning`（`:174`，对逆向出的后门样本以 batch_size=1、nb_epochs=1 微调**遗忘**）、`pruning`（`:187-192`，按 `ranked_indices :167`（干净激活减后门激活之差排序）逐神经元剪枝，上限 0.3×total_neurons）、`filtering`（推理期把可疑神经元激活超阈值的样本行替换为弃权向量，`predict :141`）；`generate_backdoor :265` 逆向优化出触发器、`outlier_detection :275` 用类别间 L1 离群找可疑标签。`KerasNeuralCleanse`（`neural_cleanse/keras.py:47`）继承 `KerasClassifier`，但 `loss_gradient :405` 的实现是 `return self.loss_gradient(...)`（`:415`）——**自调用无限递归**，`class_gradient :417` 同病（任务书 §3 已核）。`STRIPMixin`（`strip/strip.py:38`，arXiv 1902.06531）构造参数 `num_samples=20 :48`／`false_acceptance_rate=0.01 :49`，`combine_images :128`（alpha=0.5 线性混合）。

## 3. 外部连接

- **对攻击层**：五族估计器各自把攻击的 `_estimator_requirements` 扩到分类之外——`loss_gradient` 是共同钥匙（`pytorch_object_detector.py:332`、`tensorflow_v2_faster_rcnn.py:216`、`pytorch_deep_speech.py:442`、`pytorch_goturn.py:280`）；投毒攻击（explain-05）与毒缓解在同一批估计器上对弈。
- **对 AbstainPredictorMixin**（explain-07）：`NeuralCleanseMixin :36` 与 `STRIPMixin :38` 都继承它——弃权输出全零向量是两个毒缓解共同的输出协议。
- **对 explain-11 的毒检测防御**：`art/defences/detector/poison/activation_defence.py` 与 `spectral_signature_defense.py` 同样消费 penultimate 激活做聚类/谱分析——Neural Cleanse 的 `_get_penultimate_layer_activations :108`（mixin 版）是同一条特征通道的估计器侧实现。
- **对分类估计器**：`get_classifier :115`（回归→分类桥）、`PyTorchYoloLossWrapper`（第三方 loss→梯度桥）、`DetectorClassifier`（explain-06，检测→分类桥）是三条「跨形态适配」路线，模式一致：包一个 predict/loss 门面而不是改攻击。
- **对 TensorFlow／PyTorch wrapper**：检测/回归/语音全走 `PyTorchEstimator`／`TensorFlowV2Estimator`（`pytorch_object_detector.py:45` 等）——与分类实现共享预处理、AMP、device 管理。

## 4. 数据流

**回归 fit 流的坑**：`PyTorchRegressor.fit_generator :379` 对每批标签先做 `torch.argmax(o_batch, dim=1)`（`regression/pytorch.py:422-424`）——把回归标签当「每类一个值」取 argmax 成索引。对标准多输出回归这是把连续目标压成类别索引，语义随数据形态而异（任务书 §3 已核），迁移使用前必须核对。Keras 版则更硬：`_initialize_params` 里 `tf.executing_eagerly()` 为真即 `raise ValueError`（`regression/keras.py:134-135`）——**只支持图模式**，与 `TensorFlowV2Classifier` 的 eager 世界相反。

**检测梯度流**：`loss_gradient` 把 `list[dict]` 标签翻译进框架（`_translate_labels :258`）→ 模型损失（DETR 走 `SetCriterion.forward :313`，多损失项可由 `attack_losses :173` 筛选）→ 反传。框格式在边界处双向转换：`convert_tf_to_pt :33` 把 TF 的 `[y1,x1,y2,x2]` 归一化框转成 PT 的 `[x1,y1,x2,y2]` 像素框；`TensorFlowV2FasterRCNN.loss_gradient` 另设 `standardise_output` 参数切换两套口径（`tensorflow_v2_faster_rcnn.py:226-228`）。GOTURN 的 `loss_gradient :280` 消费 `_get_losses :192`（跟踪回归损失）。

**STRIP 防御流**：`mitigate(x_val) :103` 先在验证集上估计「良性熵分布」——每张图随机配 `num_samples` 张验证图做 `combine_images :115` 混合、predict 后算归一化熵 `Σ entropy(base=2)/num_samples :117`，`norm.fit :120` 拟合正态、`norm.ppf(FAR) :123` 定阈值。推理 `predict :66` 对每张输入重复混合-熵计算（`:87-93`），熵 ≤ 阈值即弃权（`self.abstain() :97`）。直觉：良性样本混入随机图后预测被扰乱→**高熵**；带触发器的后门样本混入随机图仍被触发器锁定→**低熵**。阈值取良性熵分布的下分位点（`false_acceptance_rate=0.01` 即第 1 百分位，`:123` 的 `norm.ppf`），低于它即判可疑。

**Neural Cleanse 流**：`mitigate :145` 先 `backdoor_examples :229`（内部用 `generate_backdoor :265` 对每个候选标签逆向优化触发器、`outlier_detection :275` 找离群）拿到伪造后门集 → 三模式处置（第 2 节）。推理期 filtering：`predict :125` 对输入取 penultimate 激活（`:139`），可疑神经元（`top_indices`）激活超过 `activation_threshold` 的样本行整体替换为弃权向量（`:141`）。

**GAN 流**：`fit :87` 内部 G/D 交替（`generator :133`／`discriminator :140` 属性暴露两半）；攻击侧对 GAN 的「预测」就是生成（`predict :76`），逃逸攻击把种子当输入扰动。

## 5. 设计决策

- **非分类任务靠「标签翻译层」复用攻击**：检测族的 `_translate_labels/_translate_predictions` 对（`pytorch_object_detector.py:258/:269`）把 `list[dict]` 折进框架张量——PGD 等攻击零改动即可用，代价是每个检测后端各写一份翻译。
- **适配器小件解决「损失不可见」**：`PyTorchYoloLossWrapper :25` 只做 loss 转调，`get_classifier :115` 只做 digitize 分箱——跨形态/跨库的边界都收在几十行小件里，不侵入主类。
- **毒缓解选择「改 predict」而非独立过滤器**：Neural Cleanse／STRIP 都以估计器身份混入推理路径（`predict :141`／`:97`），下游用户**无感**——与 `DetectorClassifier`（explain-06）的「多一列」方案相对，这里是「整行弃权」方案。
- **GOTURN 直接搬社区实现**：文件头 Nrupatunga 许可＋docstring 一句话——与 smooth_mix 双 MIT（explain-07）同型的移植痕迹，这类文件读语义要以后验代码为准。
- **TF 检测器只攻不训**：`fit :389-390` 显式 NotImplementedError 是诚实边界——预训练检查点定位为攻击靶标，训练请回 PyTorch 侧。

## 6. 新人提示

- **`KerasNeuralCleanse.loss_gradient/class_gradient 会无限递归**（`neural_cleanse/keras.py:405/:415/:417`）——对它跑任何梯度攻击直接栈溢出，需绕道或修复后再用。
- 回归标签的 argmax（`regression/pytorch.py:422-424`）只在「标签是每类一个评分类数值」的评测型回归里合理——真连续目标请改 `fit` 而非 `fit_generator`，或自己写生成器。
- `KerasRegressor` 强制图模式（`regression/keras.py:134-135`）：TF2 eager 环境下构造即报错，别与 `TensorFlowV2*` 系估计器混搭。
- 框格式三套并存：PT `[x1,y1,x2,y2]` 像素、TF `[y1,x1,y2,x2]` 归一、DETR 内部 `cxcywh`（`detr.py:351`）——写攻击后处理前先过 `convert_tf_to_pt :33` 确认口径，`standardise_output` 参数（`tensorflow_v2_faster_rcnn.py:217`）也要显式传。
- `attack_losses :173` 决定梯度用哪些损失项：检测攻击报 NaN 或梯度为零时，先查是否把不支持的 loss 名塞进去了。
- `PyTorchDeepSpeech.predict :347` 返回形态双态（tuple 或数组）——下游按 `isinstance` 分支处理，别假设恒为元组。
- STRIP 阈值来自验证集拟合（`art/estimators/poison_mitigation/strip/strip.py:120-123`）：验证集被投毒时阈值整体偏移，防御形同虚设——`mitigate` 的数据来源比算法本身更关键。
- `BlackBoxRegressor.get_classifier :115` 的分箱数 = `len(thresholds)+1`，thresholds 边界值本身的归属由 `np.digitize` 右开区间决定——对齐你的业务分档。
