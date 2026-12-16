# 09 · training 三代与 checkpoint 体系：从 name-based Saver 到 trackable 对象图

## 角色定位

TF 仓里"训练"这个词压着**三代地层**：①`tensorflow/python/training/`——TF1 一代栈（Optimizer V1 命名空间 + `Saver` + monitored_session，saver.py 1856 行）；②`keras/engine/training.py`——三代主线，`class Model(base_layer.Layer, version_utils.ModelVersionSelector)`（training.py:134，3001 行），全仓以 `from tensorflow.python.keras.engine import training as training_lib` 引用它（training_v1.py:45、functional.py:33——**training_lib 不是一个文件而是 import 别名**，按文件名搜会扑空）；③`keras/engine/training_v1.py`——graph 模式兼容层，`class Model(training_lib.Model)`（training_v1.py:76，3214 行）配套四个 `_v1` 助手模块（training_arrays_v1/training_distributed_v1/training_eager_v1/training_generator_v1，training_v1.py:46-49 引入）。checkpoint 同样三代：v1 `Saver`（name-based）→ v2 文件格式（save_v2，saver.py:145）→ TF2 对象式 `Checkpoint`。本篇把两套三代史串成一条读图路线。

## 内部结构

**训练三代**：一代的 `training/` 里 `__init__.py` 是 **0 字节**（现场 `ls -la`），公开面全靠 `tf.compat.v1.train` 生成式 API 包装注入；优化器（adagrad.py/adam.py/ftrl.py 等）全族双注册 v1/v2 入口。三代 `Model` 的分派基因在 `version_utils.ModelVersionSelector`（version_utils.py:48）——training_v1.Model 继承同一个 Model 但把 `fit` 重定向进 graph 分支；注意 `training.py` 里 `_use_v2_behavior` 出现 **0 次**（现场 `grep -c`），v1/v2 行为开关逻辑整体沉在 training_v1.py 一侧，主线已干净。`train_step` 在 training.py:768、`fit` 在 :883——自定义 train_step 覆写点至今是迁移学习第一入口。

**checkpoint 三代**：一代 `Saver`（saver.py:642）docstring 顶部就是 TF2 迁移警告——"tf.compat.v1.train.Saver is not supported ... switch to tf.train.Checkpoint"（saver.py:646-651）；builder 层 `BaseSaverBuilder`（saver.py:94）/`BulkSaverBuilder`（:595），底层经 `io_ops.save_v2`（saver.py:145）写 V2 格式分片。二/三代真身搬到了 `tensorflow/python/checkpoint/`（**28 个 py 文件**，现场 `ls *.py | wc -l`）：`Checkpoint(autotrackable.AutoTrackable)`（checkpoint/checkpoint.py:2061，文件 2753 行）、`CheckpointManager`（checkpoint_management.py:519，`latest_checkpoint` :329）、`MultiDeviceSaver`（functional_saver.py:228）按设备分片落盘、`ObjectGraphView(trackable_view.TrackableView)`（graph_view.py:51）遍历对象依赖图。**trackable 体系**是其地基：`Trackable`（trackable/base.py:278，文件 1093 行）定义 `_trackable_children` 骨架；`AutoTrackable(base.Trackable)`（autotrackable.py:30）给属性赋值挂 `__setattr__` 自动依赖追踪；`data_structures.py` 造容器族——`List`（:327）、`Mapping`（:712）、`_DictWrapper`（:781，**继承 wrapt.ObjectProxy 的透明代理**）、`NoDependency` 包装器（:32）豁免追踪。

**测试基座**：`data/kernel_tests/checkpoint_test_base.py` 的 `CheckpointTestBase`（:138，675 行）是 tf.data 断点续训兼容性的族长，五把验证尺子 `verify_unused_iterator`（:145）/`verify_fully_used_iterator`（:172）/`verify_exhausted_iterator`（:201）/`verify_multiple_breaks`（:231）/`verify_reset_restored_iterator`（:262）+ `verify_error_on_save`（:323）/`verify_run_with_breaks`（:365）；全仓 **61 个文件**消费它（现场 `grep -rln | wc -l`），每个 dataset op 都要过这套"任意位置存取不变式"。

**saved_model 一代二代生成器**：一代 `builder.py` 只有 **25 行**（现场 `wc -l`）——与 pywrap 壳同构的纯转发层，`from tensorflow.python.saved_model.builder_impl import _SavedModelBuilder/SavedModelBuilder`（builder.py:21-23）；真身 builder_impl.py（861 行）里 `_SavedModelBuilder`（:48）是逻辑主体，公开的 `SavedModelBuilder(_SavedModelBuilder)`（:475）只做 docstring 替换加 `_add_collections` 资产/trian_op 支持（:483-490）。二代在 save.py（1682 行）：`tf.saved_model.save`（save.py:1244）走 `_AugmentedGraphView`（:100）+ `_SaveableView`（:254）的对象图序列化路线，与 builder_impl 零共享代码。读取侧对称：loader.py 65 行壳 → loader_impl.py 的 `SavedModelLoader`（:348）。

## 外部连接

- 旧路径 `training/checkpoint_management.py` 是 **26 行弃用垫片**：`TODO(kathywu): Delete this file after all imports have been moved`（checkpoint_management.py:20-21），经 `deprecation.deprecate_moved_module` 转发到 `python/checkpoint/`（:22-26）——目录大迁移活化石。
- `save_util_v1.py` 与 `save_util.py` 并存于 checkpoint/ 目录，分别是 name-based 与 object-based 的存取编排层。
- 与第 3 篇（keras 主线）接缝：`Model.save_weights` 最终调 `Checkpoint`；与第 4 篇（dataset）接缝：iterator state 续训检查点即 CheckpointTestBase 的验证对象。
- dtensor 侧的 `d_checkpoint.py`（dtensor/python/）为分布式 checkpoint 复用 trackable 协议。

## 数据流

TF2 一次 `ckpt.save(path)`：`Checkpoint`（checkpoint.py:2061）经 `ObjectGraphView` 从根对象出发做 BFS，`AutoTrackable.__setattr__` 留下的依赖边把 Variables/Optimizer/Layer 全部编入 object graph，每个节点领 `OBJECT_ID`/`SLOT` 编号→ `MultiDeviceSaver`（functional_saver.py:228）按变量所在设备分组产生 per-device `SaveV2` op → 落盘 `index` 文件 + 数据分片 + `checkpoint` 指针文件（CheckpointManager 负责轮转与 `latest_checkpoint` 解析，checkpoint_management.py:329）。restore 是同构逆行：读 protobuf 对象图、按节点 ID 对位、`restore_now` 惰性填充 deferred 变量。v1 桥接：`Saver` 存的 name-based checkpoint 可被 `Checkpoint.restore` 读（saver.py:655-657 docstring 明示），反向不通——单向门设计逼用户迁移。

## 设计决策

- **name-based → object-based 的动机**：v1 按 variable name 对位，改名/复用模型即断；对象图按结构位置（属性名链）对位，改名无损。代价是协议复杂度暴涨（trackable/ + checkpoint/ 两目录合计 47 个 py 文件，现场计数），换来的是"图重构自由"。
- **wrapt.ObjectProxy 代理 dict**（data_structures.py:781）：要让 `model.my_dict['k']` 赋值触发依赖追踪，又不能让用户察觉 dict 被换型——只有 C 离代理能骗过 `isinstance`。这是 Python 元编程的教科书现场。
- **CheckpointTestBase 五尺子**把"任意断点可恢复"从口号变成 61 个测试文件的机械契约；新 dataset op 不过这关合不进主线。
- v1/v2 双世代的收尾策略是**壳+转发**：builder.py 25 行、loader.py 65 行、training/checkpoint_management.py 26 行——三个垫片三种写法（纯 re-export / docstring 转发 / deprecate_moved_module），但共同点是零逻辑，删掉只动 import。

## 新人提示

读训练代码先分清代际：看到 `contrib`/`tf.compat.v1`/monitored_session 即一代；`training.py` 的 `fit`/`train_step` 是三代；`training_v1.py` 只在追溯 legacy graph 行为时才读。搜"training_lib"零命中文件名——它是 import 别名（training_v1.py:45），用 `grep 'as training_lib'` 反查。checkpoint 排错第一现场在 `python/checkpoint/restore.py` 的位置解析与 `save_util.py` 的图对照报告，别去翻 saver.py——那是另一代。`_DictWrapper` 陷阱：`type(model.d)` 显示 dict 但实际是代理，调试用 `repr` 看 `__wrapped__`。
