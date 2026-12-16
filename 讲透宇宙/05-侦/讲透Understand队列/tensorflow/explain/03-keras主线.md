# 03 · keras 主线：fit 链路、Functional 继承反转与双继承缝合层

## 角色定位

`tensorflow/python/keras/`（132 个非测试 py 文件）是高层训练 API 的**遗留镜像快照**：现行开发在 keras-team/keras（pip 包 `tf_keras`），本树只随发版同步。但镜像不等于死代码——`tf.keras.*` 的运行时行为仍由这棵树参与决定，且它保存着 TF1→TF2 过渡期最精巧的两处类手术：Functional 的**继承反转**与 legacy_tf_layers 的**双继承缝合**。主线三件：`engine/training.py`（3001 行）、`engine/base_layer.py`（3271 行）、`engine/functional.py`（1447 行），行数均现场 `wc -l`。

## 内部结构

**Model 的定义与反转**。直觉上人们以为 `Model = Functional + 训练能力`（Model 继承 Functional），本树恰好相反：

- `class Model(base_layer.Layer, version_utils.ModelVersionSelector)`（training.py:134）——Model 直接继承 Layer，**不经过 Functional**；
- `class Functional(training_lib.Model)`（functional.py:48，其中 `import training as training_lib` 在 functional.py:33）——Functional 反过来是 Model 的**子类**。

反转的粘合剂有两个。其一是 `Model.__new__`（training.py:215-222）：检测到 `(inputs, outputs)` 签名且 `cls == Model` 时，直接 `return functional.Functional(skip_init=True, *args, **kwargs)`（training.py:220）——你写 `tf.keras.Model(i, o)` 拿到的实例其实是 Functional。其二是 `inject_functional_model_class(cls)`（training.py:108-125）：对已经是 Model 子类但中途才显出函数式结构的类，**运行期改写 `cls.__bases__`** 把 Functional 注入继承链（training.py:119-120），并补触发 `cls.__new__(cls)`（training.py:123）。判定函数 `is_functional_model_init_params`（training.py:128-131）只认两参/带 outputs kwargs 的形态。

**Layer 真身**：`class Layer(module.Module, version_utils.LayerVersionSelector)`（base_layer.py:97），管理 build/call 生命周期（docstring 范式见 base_layer.py:187/:198）与权重追踪。注意 `Layer` 这个名字在全仓至少三处（见第 8 条勘误）：正牌在 base_layer.py:97。

**双继承缝合层** `keras/legacy_tf_layers/`（合计 3635 行）：每个 v1 层类同时继承两代基类，MRO 上 keras 版在前、legacy `base.Layer` 在后——`class Dense(keras_layers.Dense, base.Layer)`（core.py:27）、`Dropout`（core.py:184）、`Flatten`（core.py:266）、`class AveragePooling1D(keras_layers.AveragePooling1D, base.Layer)`（pooling.py:23）及同族五类（pooling.py:92/:161/:233/:305/:381）、`class Conv1D(keras_layers.Conv1D, base.Layer)`（convolutional.py:24）及七个变体（convolutional.py:220/:430/:642/:751/:1114/:1301）。legacy 的 `base.Layer` 本身继承正牌 Layer：`class Layer(base_layer.Layer)`（legacy_tf_layers/base.py:151）——缝合锚点。用户侧入口还有转发 shim：`python/layers/base.py:22` 把 `Layer = base.Layer` 再导出。

**入口顺序钉版**：`keras/__init__.py:24` 注释 `See b/110718070#comment18 for more details about this import`——必须先 `from tensorflow.python.keras import models`（keras/__init__.py:25），再导出 `Input`/`Sequential`/`Model`（keras/__init__.py:27-29），顺序是循环导入规避的钉版，不可"顺手整理"。

## 外部连接

- **对 framework**：Layer/Model 的张量操作全部落在 ops.py 三大对象（第 2 篇）；`FuncGraph` 承接 call 的 trace。
- **对 distribute**：fit 以 `with self.distribute_strategy.scope():`（training.py:555）进场；PS 训练分叉判据 `self.distribute_strategy._should_use_with_coordinator`（training.py:1117/:1133），为真则构造 `cluster_coordinator.ClusterCoordinator(...)`（training.py:1133-1134；类定义在 distribute/coordinator/cluster_coordinator.py:1399）。
- **对镜像外的世界**：`saved_model/load.py` 加载旧模型时 `import tf_keras`；`python/layers/normalization.py:21-34` 用模块级 `__getattr__` 把 BatchNormalization 等转发到 pip 包 `tf_keras.legacy_tf_layers`——部分符号实体已**不在本仓**，grep 一无所获是常态。
- **对 optimizer**：`tf.keras.optimizers.Adam` 经 `optimizers.py` 两跳落到 `optimizer_v2/adam.py:31` 的 `class Adam(optimizer_v2.OptimizerV2)`；v1 世界的 `training/adam.py:28` `AdamOptimizer` 是另一棵同名树。

## 数据流

`model.fit(x, y, epochs=3)` 的完整旅程（锚均已核实）：

1. **数据侧**：`data_handler = data_adapter.get_data_handler(...)`（training.py:1140）把 x/y 归一成迭代协议（steps_per_epoch/steps_per_execution 等参数在此收口，training.py:1145-1154）。
2. **执行侧**：`self.train_function = self.make_train_function()`（training.py:1168）。`make_train_function`（training.py:816）内部定义闭包 `train_function(iterator)`（training.py:858/:864），把 `train_step` 包进 `tf.function`。
3. **策略侧**：fit 块外层 `with self.distribute_strategy.scope():`（training.py:555）；循环 `for step in data_handler.steps():`（training.py:1182）内 `tmp_logs = self.train_function(iterator)`（training.py:1190）——每步一次策略复制执行（第 5 篇的 run/extend），梯度经 all-reduce 回收。
4. **层侧**：首次调用触发 Layer.build（建权重）→ Layer.call（前向，base_layer.py:187/:198 范式）；Functional 模型的 call 是整图重放。
5. **验证侧**：`_eval_data_handler`（training.py:1208）与 predict（training.py:1465/:1713）复用同一 data_adapter 机制。

## 设计决策

- **为什么继承反转**：历史顺序是 Model 先存在（继承 Layer），Functional API 后出现。若让 Model 继承 Functional，则 Sequential/子类化 Model 全都被迫背上函数式图结构；反转后 Functional 是 Model 的一个**特化分支**，`__new__` 签名检测（training.py:217）决定实例化哪支。代价是 mental model 反直觉——"Model 是基类、Functional 是子类"与文档叙事（"三种 Model"）方向相反。
- **为什么有运行期改 bases**：子类化模型在 `__init__` 后期才显出 inputs/outputs，`__new__` 已来不及换类，只能 `inject_functional_model_class` 事后手术（training.py:108-125）——动态语言拿灵活性换可预测性。
- **为什么双继承缝合**：TF1 检查点/SavedModel 里的 v1 层要能在 keras v2 世界继续加载运行，`(keras_layers.X, base.Layer)` 让同名类同时满足两代 isinstance 契约；MRO 顺序固定 keras 版在前，行为以 v2 实现为准、v1 基类只补兼容面。
- **为什么镜像是快照**：Google 内部经 copybara 双向同步，本树保留是发版与旧模型兼容需要；`optimizers.py:75` 序列化表 `'adam': adam_v2.Adam` 这类映射维护的是 TF 版 keras 的稳定面孔。

## 新人提示

1. 第一周别给 `python/keras/` 提 feature——先查 keras-team/keras 是否已有新实现；本树改动多为 compatibility 性质。
2. 调试"我的 Model 为什么变成 Functional"：看 `Model.__new__`（training.py:215-222）的签名检测——传了 `(inputs, outputs)` 就会被换成 Functional 实例。
3. 改 legacy_tf_layers 任一边都可能静默行为分裂（keras 版在前吸收方法解析），修 bug 要两侧同查 MRO。
4. 找 `tf.keras.optimizers.Adam` 实现走 `optimizers.py` → `optimizer_v2/adam.py:31`，别被 `training/adam.py` 的 v1 同名类带偏。
5. `keras/__init__.py` 的 import 顺序（:24-29）是已知敏感点，动它先读 b/110718070 评论。
6. keras/backend.py（6508 行）是 TF1 图模式的后端抽象，服务于老模型加载，不是新代码范本。
