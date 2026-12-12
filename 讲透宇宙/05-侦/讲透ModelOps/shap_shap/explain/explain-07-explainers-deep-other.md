# explain-07 · 深度/梯度解释器与 other 基线族（图谱层 7 余＋层 8，13 文件）

## 1. 角色定位

13 个文件（2999 行）分两族。**微分模型族**（层 7 余 6 文件）：`DeepExplainer`（`shap/explainers/_deep/__init__.py:7`）是 DeepLIFT 增强版——背景样本积分把逐节点归因规则逼成 SHAP 值（`shap/explainers/_deep/__init__.py:10-14`），双后端 `PyTorchDeep`（`shap/explainers/_deep/deep_pytorch.py:10`）走模块钩子、`TFDeep`（`shap/explainers/_deep/deep_tf.py:49`）劫持梯度注册表；`GradientExplainer`（`shap/explainers/_gradient.py:22`）是期望梯度（积分梯度的背景采样扩展，`shap/explainers/_gradient.py:23-30`），双私有类 `_TFGradient`（`shap/explainers/_gradient.py:181`）/`_PyTorchGradient`（`shap/explainers/_gradient.py:465`）。**other 基线族**（层 8 的 7 文件）：`Coefficient`/`TreeGain`/`Random`/`LimeTabular`/`Maple`/`TreeMaple` 六个非 SHAP 归因包装（docstring 自承 "only for benchmark comparisons"，`shap/explainers/other/_coefficient.py:7-10`），外加 vendored UBJSON 解码器——全族唯一有生产消费的文件（`shap/explainers/_tree.py:31`）。

## 2. 内部结构

**DeepExplainer 门面（164 行）**。构造先嗅框架：tuple 取首元素试 `named_parameters()`，失败即 TensorFlow（`shap/explainers/_deep/__init__.py:72-84`）；按框架惰性 import 后端（`shap/explainers/_deep/__init__.py:90-97`）；门面不含算法，`shap_values` 全透传（`shap/explainers/_deep/__init__.py:164`）。

**PyTorchDeep（424 行）**。传 `(model, layer)` 则解释中间层：forward hook 捕获层输入当目标（`shap/explainers/_deep/deep_pytorch.py:29-47`）。求值三步：`add_handles` 递归到叶层挂 forward+backward 钩子（`shap/explainers/_deep/deep_pytorch.py:66-78`）；前向钩子 `add_interim_values` 存 `module.x/y`（仅 maxpool/nonlinear_1d 需要，`shap/explainers/_deep/deep_pytorch.py:286-295`）；反向钩子 `deeplift_grad` 查 `op_handler` 改写梯度（`shap/explainers/_deep/deep_pytorch.py:244-256`）。核心两式：`nonlinear_1d` 把链式法则换成 Δout/Δin（`|Δin|<1e-6` 退回普通梯度，`shap/explainers/_deep/deep_pytorch.py:366-370`）；`maxpool` 用 cross-max 差分再 unpool（`shap/explainers/_deep/deep_pytorch.py:330-332`、`shap/explainers/_deep/deep_pytorch.py:347-349`）。注册表四档（passthrough 6/linear_1d 16/nonlinear_1d 19/maxpool 3，`shap/explainers/_deep/deep_pytorch.py:375-424`）。

**TFDeep（790 行，全族最大）**。构造：猎捕 graph 里含 learning_phase 的 bool 标量（`shap/explainers/_deep/deep_tf.py:129-137`）；期望值取背景均值（>5000 警告，`shap/explainers/_deep/deep_tf.py:144-147`）；`phi_symbolics` 懒建槽——千输出只解释 top5 就只建 5 张图（`shap/explainers/_deep/deep_tf.py:158-161`）。图遍历 `_init_between_tensors` 先剪训练分支（Switch 真路径，`shap/explainers/_deep/deep_tf.py:440-442`），双向 walk 夹出输入输出间算子集（`shap/explainers/_deep/deep_tf.py:184-206`）。梯度劫持 `execute_with_overridden_gradients` 闯 TF 私有注册表 `_gradient_registry._registry`（自嘲无公开 API，`shap/explainers/_deep/deep_tf.py:389-403`）：给 op_handlers 全量注册 `shap_` 前缀副本、原类型指到 `custom_grad`（剥前缀分发，`shap/explainers/_deep/deep_tf.py:383-387`），并把 `_IsBackpropagatable` 临时恒 True 防 embedding 索引被剪（`shap/explainers/_deep/deep_tf.py:405-409`），finally 全还原（`shap/explainers/_deep/deep_tf.py:414-425`）。op_handlers 近 70 项（`shap/explainers/_deep/deep_tf.py:713-783`）：线性直通 23、断依赖 3（`shap/explainers/_deep/deep_tf.py:741-743`）、单输入非线性 11（Δ 保护，`shap/explainers/_deep/deep_tf.py:621-625`）、双输入 3（四点组合 `0.5(out11-out01+out10-out00)`，`shap/explainers/_deep/deep_tf.py:644-647`）、自定义 4——softmax 分解递归（`shap/explainers/_deep/deep_tf.py:481-503`）、gather 仅变索引（`shap/explainers/_deep/deep_tf.py:541-544`）。eager 另有 `custom_record_gradient` 对 ResourceGather 的 int32 索引谎报 float32 防剪枝、用完复位（`shap/explainers/_deep/deep_tf.py:34-44`）。共享工具：`shap/explainers/tf_utils.py`（session 回退链 `shap/explainers/tf_utils.py:29-34`、keras 老类名 str-endswith 判型 `shap/explainers/tf_utils.py:68-73`）；加和断言容差 1e-2（`shap/explainers/_deep/deep_utils.py:4-31`）。

**GradientExplainer（715 行）**。门面同款嗅探（`shap/explainers/_gradient.py:74-87`）。期望梯度内核：每样本抽背景+插值系数 t~U(0,1) 合成采样点与 delta（`shap/explainers/_gradient.py:374-383`），梯度乘 delta 后 `mean(0)` 为 phi、`var/sqrt(n)` 为方差（`shap/explainers/_gradient.py:394-397`）；`local_smoothing` 加噪（`shap/explainers/_gradient.py:378-381`）；每个输出类重放同一 rseed（`shap/explainers/_gradient.py:366`）。整段 Sherman-Morrison 加和修正被注释禁用（`shap/explainers/_gradient.py:404-423`）。PyTorch 侧可解释中间层：捕获层输入当背景（`shap/explainers/_gradient.py:508-526`），delta 经前向钩子取得（`shap/explainers/_gradient.py:663-673`）；结束自删钩子、下次调用再补（`shap/explainers/_gradient.py:619-620`、`shap/explainers/_gradient.py:693-695`）。

**other 基线族（766 行）**。`Coefficient` tile 模型系数（`shap/explainers/other/_coefficient.py:17-18`）；`TreeGain` tile `feature_importances_`（老式 `str(type).endswith` 白名单，`shap/explainers/other/_treegain.py:13-26`）；`Random` 是唯一走新 `explain_row` 协议的——期望值取全零掩码、values 取 N(0,1)×0.001（`shap/explainers/other/_random.py:74-80`）；Lime/Maple/TreeMaple 只留旧 `attributions()`；`_maple.py` 尾部 vendored MAPLE（`shap/explainers/other/_maple.py:136-141`）：叶共邻加权局部 Ridge（`shap/explainers/other/_maple.py:258-265`）+retain 网格搜索（`shap/explainers/other/_maple.py:231-255`）。`_ubjson.py` 是 207 行 UBJSON 子集解码器（自承不支持高精度数与嵌套数组，`shap/explainers/other/_ubjson.py:1-6`），顶层入口 `decode_ubjson_buffer`（`shap/explainers/other/_ubjson.py:199-207`）。

## 3. 外部连接

- **门面出口**：`shap/__init__.py:9`（Deep）与 `shap/__init__.py:12`（Gradient）；旧短名 `Deep`/`Gradient`（`shap/explainers/__init__.py:34-36`）。
- **tf_utils 与 deep_utils 各仅两消费者**：`shap/explainers/_deep/deep_tf.py:18`、`shap/explainers/_gradient.py:11-16`；`shap/explainers/_deep/deep_pytorch.py:7`、`shap/explainers/_deep/deep_tf.py:19`。
- **other/ 的消费是断的**：`shap/benchmark/methods.py:13` 引用六个不存在类名（`CoefficentExplainer`/`RandomExplainer` 在 `shap/benchmark/methods.py:29`、`shap/benchmark/methods.py:37`，其余四个在 `shap/benchmark/methods.py:102-133`），而 `shap/explainers/other/__init__.py:7-14` 导出无后缀六名；`RandomExplainer()` 无参调用也与必参签名不符——这些 benchmark 方法工厂一调即 AttributeError。
- **_ubjson 唯一生产消费**：`shap/explainers/_tree.py:31`；测试 `tests/explainers/other/test_ubjson.py`。
- **tests**：`tests/explainers/test_deep.py`、`tests/explainers/test_gradient.py`、`tests/explainers/other/test_maple.py`、`tests/explainers/other/test_treegain.py`——**lime/random/coefficient 无测试**。

## 4. 数据流

PyTorchDeep 解释一行 x：x 平铺成背景等长 batch 再 concat 成 joint_x（`shap/explainers/_deep/deep_pytorch.py:180-186`）；前向钩子存各叶层 x/y、反向钩子按 op_handler 改梯度；`gradient` 对选定输出列求 autograd（`shap/explainers/_deep/deep_pytorch.py:97-128`）；取拼接 batch 梯度后半段 `[len(data):]` 乘 `(x-bg)` 对背景维 `mean(0)` 得 phi（`shap/explainers/_deep/deep_pytorch.py:199-211`），`_check_additivity` 验加和（`shap/explainers/_deep/deep_pytorch.py:221-226`）。TFDeep 同构：懒建 `phi_symbolic`（非 eager 用 `tf.gradients` 包在劫持上下文，`shap/explainers/_deep/deep_tf.py:220-226`；eager 走 `@tf.function` grad_graph，tf≥2.16 用 `training=False` 替代 set_learning_phase，`shap/explainers/_deep/deep_tf.py:246-258`），`run` 把 learning_phase 喂 False（`shap/explainers/_deep/deep_tf.py:355-359`）。GradientExplainer 不拼 batch：逐样本抽背景+插值成 nsamples 条直接求梯度（`shap/explainers/_gradient.py:372-391`）——所以它没有 op 改写，退化为期望意义下的积分梯度。

## 5. 设计决策

- **两种改梯度策略**：PyTorch 走公开钩子 API，TF 只能劫持私有梯度注册表（`shap/explainers/_deep/deep_tf.py:392`）——前者稳定、后者粒度全但跟着 TF 内部走，大版本升级即碎（`_IsBackpropagatable` 兜底切换，`shap/explainers/_deep/deep_tf.py:21-22`）。
- **Δ 商式处处配 ε 保护**：Δout/Δin 在三处都有 `|Δ|<1e-6/1e-7 → 退回/置零` 分支（`shap/explainers/_deep/deep_pytorch.py:366-370`、`shap/explainers/_deep/deep_tf.py:621-625`、`shap/explainers/_deep/deep_tf.py:650-651`）——DeepLIFT 经典数值坑，阈值硬编码。
- **懒建计算图**：phi_symbolics 与 gradients 槽都是用到才建（`shap/explainers/_deep/deep_tf.py:158-170`、`shap/explainers/_gradient.py:263-266`）——千输出模型只解释 top-k 时省 99% 建图。
- **other 族刻意不进新协议**：六个基线五个保持旧 `attributions()`、不实现 `explain_row`（唯一例外 `shap/explainers/other/_random.py:47`）——它们是 benchmark 对照臂。

## 6. 新人提示

- **LimeTabular 1D 分类输出无限递归**：`pred` 闭包内调 `self.model(X)`（`shap/explainers/other/_lime.py:49-52`），而 `self.model = pred` 在 `shap/explainers/other/_lime.py:54` 生效后 pred 调自己——一维输出+classification 模式即 RecursionError，且无测试覆盖。
- **TreeMaple 的 feature_scores 恒零**：包装层传 `fe_type="gbdt"`（`shap/explainers/other/_maple.py:80-81`），vendored MAPLE 只认 `"rf"/"gbrt"`（`shap/explainers/other/_maple.py:218-227`）——不匹配跳过累计、scores 全零；且 fe 直传绕开 `sys.exit(0)` 兜底（`shap/explainers/other/_maple.py:201-205`），失败静默。
- **Random 的 constant 参数是死的**：存了 `self.constant`（`shap/explainers/other/_random.py:44-45`）但 `explain_row` 从不读，永远现抽（`shap/explainers/other/_random.py:80`）；其 NotImplementedError 文案还写着 "Permutation explainer"——复制粘贴化石（`shap/explainers/other/_random.py:69-71`）。
- **deep_tf 的 record_gradient 恢复不在 finally**：`run` 里覆盖后（`shap/explainers/_deep/deep_tf.py:363`），恢复在 try 内普通位置（`shap/explainers/_deep/deep_tf.py:374-377`）——中途抛异常则覆盖永久泄漏；对比 `execute_with_overridden_gradients` 是规范 try/finally（`shap/explainers/_deep/deep_tf.py:412-425`）。
- **benchmark 的 other 六方法全断**（见第 3 节）——coef/random/lime/maple 标签一调即 AttributeError，不是模型问题。
- **中间层解释两边语义不同**：PyTorchDeep 把层输入同时当背景与 delta 基（`shap/explainers/_deep/deep_pytorch.py:36-45`）；_PyTorchGradient 捕获层输入当背景、delta 另算（`shap/explainers/_gradient.py:515-526`）。
- **GradientExplainer 的 expected_value 被注释禁用**（背景可能巨大，`shap/explainers/_gradient.py:260-261`）；加和修正同样禁用（`shap/explainers/_gradient.py:404`），加和性靠采样收敛。
- `_PyTorchGradient.shap_values` 会**改你模型的钩子状态**：结束自删（`shap/explainers/_gradient.py:693-695`）、下次再补（`shap/explainers/_gradient.py:619-620`）——异常中断后模型可能带残留 hook。
