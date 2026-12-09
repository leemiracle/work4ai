# explain-10 · 预处理库与 EoT（图谱层 14，44 文件）

> 覆盖 `art/preprocessing/` 全部 44 个入图文件：standardisation_mean_std 5、image 9、audio 4、expectation_over_transformation 24（EoT 一族含 9 个 `__init__.py` 导出面）、根 2。与层 11（explain-09）的分野：那边是**防御语义**的变换，这边是**无防御语义的预处理原语**——标准化、缩放、滤波，以及给 EoT（Expectation over Transformation）攻击用的随机变换分布。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`；本层多数模块无 paper link，语义按代码事实写。

## 1. 角色定位

层 14 有一个关键架构事实：`art/preprocessing/preprocessing.py` 是 27 行的 re-export 模块——`from art.defences.preprocessor.preprocessor import ...`（`art/preprocessing/preprocessing.py:23`）。也就是说**预处理库与防御库共用同一个 `Preprocessor` 基类**（explain-09 第 2 节的三层基类），两个包是语义分工不是类型分家。四组内容：**标准化**（`StandardisationMeanStd`，`standardisation_mean_std/numpy.py:36`，每个估计器构造参数 `preprocessing` 的默认形态）；**图像几何**（resize 与 square_pad，`image/image_resize/numpy.py:39` 等）；**音频滤波**（`LFilter`，`audio/l_filter/numpy.py:41`）；**EoT 家族**（`EoTPyTorch :36`／`EoTTensorFlowV2 :38` 两个基类＋旋转／中心裁剪／五种自然腐蚀共 7 个变换×双框架 14 个实现）——EoT 是全层最厚的部分，它把「攻击应对变换分布求期望」这一威胁模型做成了预处理件。

## 2. 内部结构

**标准化三件**：numpy 版 `__call__ :65-91` 先做类型闸门——uint 整型输入直接 `TypeError`（`:77-82`，提示换 float32，因为减均值必出负数）；`broadcastable_mean_std` 懒调用（`:84-85`）把用户给的 mean/std 对齐成可与 x 广播的形状（`standardisation_mean_std/utils.py:33`，向量时按通道位 `:47-49` 对齐）；然后 `(x-mean)/std`（`:87-88`）。`estimate_gradient :93` 给解析反传。pytorch/tensorflow 版同构（`standardisation_mean_std/pytorch.py` 等），`art/preprocessing/standardisation_mean_std/utils.py:33` 是三框架共用的形状工具。

**图像几何三框架**：`ImageResize`（`image/image_resize/numpy.py:39`）构造参数 `height/width` 必填（`:58-59`）、`interpolation` 默认 `cv2.INTER_LINEAR`（`:62`）、`label_type` 支持 classification 与 object_detection（`:61`）、默认 `apply_fit=True/apply_predict=False`（`:64-65`）——它是**训练期**几何归一，推理期不动；`__call__ :92` 对 OD 标签还要同步缩放框坐标。`ImageSquarePad`（`image/image_square_pad/numpy.py:38`，`__call__ :83`）把长方形图补成方形——对依赖方形输入的下游（如某些检测器）是形状闸门。

**音频滤波**：`LFilter`（`audio/l_filter/numpy.py:41`）包装 `scipy.signal.lfilter`（`:101-103`，`b=numerator_coef`／`a=denominator_coef`／`zi=initial_cond`），逐样本 tqdm 循环（`:100`）——x 是不等长样本数组；梯度是手写的：`estimate_gradient :110` 配 `_compute_gradient_matrix :161` 显式构造滤波器的梯度矩阵。`LFilterPyTorch`（`audio/l_filter/pytorch.py:43`）走 `PreprocessorPyTorch` 的 `forward :90`／`__call__ :120` 通道。

**EoT 家族**：基类 `EoTPyTorch(PreprocessorPyTorch)`（`expectation_over_transformation/pytorch.py:36`）构造收 `nb_samples`（每输入采样的变换次数）与 `clip_values`（`:41-62`），默认 `apply_fit=False/apply_predict=True`——纯推理期件；子类只需实现抽象 `_transform :63`。TF 基类 `EoTTensorFlowV2 :38`（`_transform :65`／`forward :75`）完全对称。七个变换实现：`EoTImageRotationPyTorch`（`image_rotation/pytorch.py:38`，`angles=45.0` 默认 `:51`、`label_types` ClassVar 双任务 `:45`）、`EoTImageCenterCropPyTorch`（`image_center_crop/pytorch.py:38`，`size=5 :51` 的中心裁剪、`label_type :52` 双任务）。自然腐蚀五族的参数面高度一致（都是 `nb_samples+clip_values+一个分布参数`）：brightness 均匀采样加性 delta（`brightness/pytorch.py:46`，docstring `:39`）；contrast 乘性因子 `contrast_factor :46`（`contrast/pytorch.py:39` docstring「uniformly sampled factor」）；gaussian_noise 均匀采样标准差 `std :46`（`gaussian_noise/pytorch.py:39`）；shot_noise 泊松噪声的率参数 `lam :46`（`shot_noise/pytorch.py:39`）；zoom_blur 径向模糊（`zoom_blur/pytorch.py:37`，`_transform :69`）——每族都有 tensorflow 孪生件，参数名一一对应。

## 3. 外部连接

- **对估计器（层 6/8）**：`preprocessing` 构造参数的标准形态就是 `StandardisationMeanStd`（`art/estimators/estimator.py:295` 的 `_apply_preprocessing` 同链调用）——它与 `preprocessing_defences` 的执行次序在估计器内部固定，先预处理后防御。
- **对梯度链**：`_apply_preprocessing_gradient`（`art/estimators/estimator.py:393`）对标准化走解析反传（`standardisation_mean_std/numpy.py:93`）、对 LFilter 走手写矩阵（`l_filter/numpy.py:161`）——预处理虽无防御语义，仍参与反传，误差同样进入攻击梯度。
- **对 EoT 攻击范式**：攻击者把 EoT 变换作为「模型的一部分」建模——把 `EoTImageRotationPyTorch` 之类挂进攻击或估计器的预处理位，forward 的**批扩充**（第 4 节）实现「对随机变换求期望的梯度」。explain-04 曾纠正过「仓内有 Overload 等 EoT 攻击类」的误写——本仓的 EoT 就是这一层预处理件，攻击侧只提供消费方式。
- **对检测估计器（层 10）**：`ImageResize` 与 EoT 旋转的 `label_type="object_detection"` 分支（`image_rotation/pytorch.py:45`）都要同步变换 `list[dict]` 框标签——与 explain-08 的框格式转换（`convert_tf_to_pt`）同一问题域。
- **对 explain-09**：同一基类、同一 `__call__` 合同——防御与预处理在 mixin 层完全互通，用户可把 `ImageResize` 挂到 `preprocessing_defences`（语义不同但类型允许）。
- **对训练管线（层 13）**：`ImageResize` 的 `apply_fit=True` 默认使其成为对抗训练管线的常客——trainer（explain-11）组装数据时先过 resize 再过防御增强，两层的默认参数就是为这条流水线排好的。

## 4. 数据流

**标准化流**：x → uint 闸门（`standardisation_mean_std/numpy.py:77-82`）→ 懒对齐 mean/std（`:84-85`）→ 减除（`:87-88`）→ 模型。反传：grad ÷ broadcast_std（`:93` 起的 `estimate_gradient`）。

**EoT 扩批流**：`forward :75-109`（`pytorch.py`）双层循环——外层遍历批内每张图（`:91`），内层 `nb_samples` 次（`:92`）随机抽变换参数、调 `_transform :102`（如旋转在 `[−angles, angles]` 抽角度）；变换后样本逐个收集（`x_preprocess_list.append :103`）；标签双轨——分类张量走 `y_preprocess_list_classification :106-107`，检测 `list[dict]` 走 `y_preprocess_list_object_detection :108-109`（框坐标随旋转变换）。最终批大小 = 原批 × nb_samples：**下游的梯度天然是对变换分布的均值**——这正是 EoT 威胁模型要的「期望意义下的对抗方向」。

**音频滤波流**：`__call__ :87-103` 逐样本 `scipy.signal.lfilter`（`:101-103`）IIR/FIR 滤波；梯度估计用 `_compute_gradient_matrix :161` 预先构造的矩阵乘——比 autograd 便宜但只对该滤波形式精确。

**几何流**：`ImageResize.__call__ :92` 按框架通道序缩放像素并同步缩放标签框；`ImageSquarePad.__call__ :83` 补边不补标签（框坐标不变，因为图像内容原位）。两件几何件的分工：resize 面向「模型吃固定尺寸」的准备（训练期默认开），square_pad 面向「下游要求方形」的形状闸门（推理期也常开）——同为几何变换，闸门方向由默认参数表达。

**EoT 参数分布的统一约定**：五族自然腐蚀的分布参数都收「单值或区间」双形态——单值 float 被翻译成对称区间（如 brightness 的 `[-delta, delta]`，`brightness/pytorch.py:55-57` docstring），tuple 则按 `[low, high]` 直取；旋转的 `angles :51` 同样如此。变换后统一按 `clip_values` 截断（基类构造 `:41-62`）——随机变换永远产合法像素。这套约定让「声明威胁模型的扰动分布」退化成「填一个区间参数」，与逃逸攻击的 `eps` 声明风格一致。

## 5. 设计决策

- **re-export 合并类型系统**（`preprocessing.py:23`）：`art/preprocessing` 与 `art/defences/preprocessor` 共享基类——两包共用基类后，防御可以无缝用预处理的全部基础设施（`estimate_forward`、`apply_fit` 闸门），代价是「防御」与「普通变换」的边界只剩语义约定。
- **EoT 做成预处理而非攻击选项**：变换分布作为「模型前端」建模（挂载式），攻击算法零改动——任何梯度攻击配上 EoT 预处理就升级为变换鲁棒攻击。这比在每个攻击里加 `eot=True` 参数可组合性强得多。
- **批扩充而非蒙特卡洛梯度**：EoT 用「复制样本×nb_samples 走正常前向/反向」（`:91-103`）而不是单独写期望梯度公式——实现简单、与 AMP/多 GPU 兼容，代价是显存随 nb_samples 线性涨。
- **训练/推理闸门反向安排**：`ImageResize` 默认 fit-only（`:64-65`），EoT 默认 predict-only（`art/preprocessing/expectation_over_transformation/pytorch.py:45-46`）——由用途决定：几何归一是数据集准备，变换期望是攻击期语义。用户看不到的两个默认值恰恰是理解「这个件属于哪条流水线」的最快线索。
- **手写梯度两处**（`l_filter/numpy.py:161`、标准化 `:93`）：数值简单且形状固定的变换，解析梯度比 autograd 桥更稳——与 explain-09 温度计编码的手写梯度同一设计取向。
- **双框架孪生的量产模式**：EoT 七变换×两框架＝14 个实现文件，参数命名完全对齐（`nb_samples`/`clip_values`/分布参数），只有 `_transform` 内部用各自的框架算子——这是「同一数学、两份实现」的机械重复，维护时改参数语义必须两处同步。图像两件（resize/square_pad）更进一步是三框架（numpy 在场），同一纪律。
- **`__init__` 导出面即版本契约**：层内 16 个 `__init__.py` 决定用户可见的类名集合——层 14 的公开 API 面比文件数小得多，目录深层的新实验件不进 `__init__` 就还是半公开状态，升级/废弃也先发生在导出面而非文件删除。

## 6. 新人提示

- **uint 输入会在标准化处爆 TypeError**（`standardisation_mean_std/numpy.py:77-82`）——图像管线先 `.astype(np.float32)` 再进估计器，报错文案已提示。
- `broadcastable_mean_std`（`art/preprocessing/standardisation_mean_std/utils.py:33`）对一维 mean/std 有隐式通道位推断（`:47-49`）——通道在末位（NHWC）与在次位（NCHW）给同一向量结果不同，传参前对齐 `channels_first`。
- EoT 的显存陷阱：批 × nb_samples 的扩展发生在 `forward` 内（`art/preprocessing/expectation_over_transformation/pytorch.py:91-103`），大 batch＋大 nb_samples 会 OOM——用小 batch 换采样数。
- EoT 旋转的 `angles :51` 单值 float 表示 `[−angles, angles]`，tuple 才是显式区间——写 `angles=30` 与 `angles=(0,30)` 语义完全不同。
- `ImageResize` 默认推理期**不**生效（`:64-65`）——部署时想固定输入尺寸必须显式 `apply_predict=True`，否则只有训练走了缩放。
- OD 任务用 EoT/resize 必须核对框坐标变换分支（`image_rotation/pytorch.py:45` 的 label_type 选择）——错配时框会留在原图坐标系，静默错框。
- `LFilter` 的 `initial_cond`（`l_filter/numpy.py:101-103` 的 zi）影响开头几个样本的滤波状态——短音频对比实验要固定 zi，否则首样本不可比。
- 层内 16 个 `__init__.py` 全是导出面没有逻辑（主会话 12-07 核：无一含 def／class／控制流）——按目录名＋框架后缀拼类名（如 `EoTZoomBlurTensorFlowV2`）即可，无需记忆文件路径。
- 五族自然腐蚀的参数都是「每张图独立重采样」（docstring 明示 per each image，如 `brightness/pytorch.py:57`）——同一输入两次过 EoT 得到不同批，做可复现实验要在外层固定随机种子，EoT 件自身不持种子参数。
- zoom_blur（`zoom_blur/pytorch.py:69`）模拟镜头变焦模糊，是五族里唯一空间非平稳的腐蚀——对小目标检测的破坏远大于 brightness，做腐蚀敏感性排序时别按「看起来温和」直觉排。
