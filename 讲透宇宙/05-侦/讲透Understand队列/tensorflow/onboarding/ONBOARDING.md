# TensorFlow 主仓入门指南（ONBOARDING）

> 图谱锚点：commit `a30097284c`（2026-11-17），7921 节点 / 22286 边 / 16 层 / 16 步 tour，validator 0 issues，fingerprints 2084 文件基线（`.understand-anything/meta.json`）。本图谱是**裁剪视图**：全仓磁盘 38520 个文件（除 .git 现场计数），`.understandignore` 裁掉 `tensorflow/core/`、`tensorflow/lite/`、`tensorflow/compiler/`、`tensorflow/c/`、`tensorflow/cc/` 及全部语言绑定，保留 **python API 层（非测试 py 文件 1195 个）+ dtensor 全家（223 个源文件）+ 仓根构建面与 CI 治理**。读 C++ kernel/runtime 回磁盘原树，图谱管 Python 面积与 dtensor 核心。

## 1. 一页总览

TensorFlow 是 Google 的端到端机器学习平台：Python 前端 + C++ 执行内核 + XLA/TPU 编译器栈。本仓是其主仓 `tensorflow/tensorflow`（Apache-2.0，见根 README.md）。

**三层心智模型**（对应图谱三大色块）：

1. **构建控制面**（L01-L02）：Bazel 双轨依赖声明——`WORKSPACE`（209 行，`workspace(name = "org_tensorflow")` 在 WORKSPACE:18）+ `MODULE.bazel`（493 行）；`tensorflow/tensorflow.bzl`（3783 行、164 个 `def`）是全仓最大构建扩展库，pybind 包装规则 `tf_py_wrap_cc` 都在这里；`configure.py`（1391 行）探测 CUDA/NCCL/NDK 后写 `.tf_configure.bazelrc`，由 `.bazelrc:778` 的 `try-import` 接入主配置（.bazelrc 共 1065 行）。
2. **Python API 执行面**（L06-L16）：`framework/ops.py`（6336 行）是心脏——`_EagerTensorBase`（ops.py:359）/`Operation`（ops.py:1153）/`Graph`（ops.py:2033）三大对象在此；eager 全局单例与 `tf.function` 真身分别在第 3 节展开。
3. **dtensor 分布式纵深**（L03-L05）：Mesh/Layout 核心（`dtensor/cc/tensor_layout.cc` 1491 行）、自定义设备（`dtensor_device.cc` 2899 行）、MLIR SPMD 展开器家族（46 个 expander 头 + 280 处注册，详见第 4 节）。

**必须先知道的事实**：仓内 `tensorflow/python/keras/` 整树（132 个非测试 py 文件）是**遗留镜像快照**——现行 Keras 开发在 keras-team/keras（pip 包 `tf_keras`），本仓树只随发版同步（详见第 5 节）。读 keras 源码先问"keras-team/keras 是否已有新版"。

**技术栈**：Python（API）+ C++（runtime/kernel，本图谱仅 dtensor 线）+ Starlark/Bazel + MLIR/TableGen + protobuf + pybind11。

## 2. 架构分层（16 层）

图谱把 2084 个文件织成 16 层。从下（构建地基）往上（用户 API）读：

| 层 | 名字 | 文件数 | 职责 |
|---|---|---|---|
| L01 | 工作区构建与主包装配 | 48 | WORKSPACE/MODULE.bazel/tensorflow.bzl/configure.py，全仓编译总控制面 |
| L02 | CI 与社区治理 | 38 | GitHub Actions 可复用构建、issue 模板群、CITATION.cff |
| L03 | dtensor C++ 运行时 | 36 | tensor_layout.h（fanIn=140 全图谱最高）、dstatus.h、constants.h |
| L04 | dtensor MLIR 编译栈 | 253 | MeshAttr/LayoutAttr 方言、编译 pass、集合通信、SPMD 展开器族（最大层） |
| L05 | dtensor Python API | 28 | api.py pack/unpack、layout.py Mesh/Layout、DVariable |
| L06 | framework 图执行内核 | 208 | ops.py/dtypes.py/tensor_shape.py/func_graph.py |
| L07 | ops 算子库 | 286 | math_ops/array_ops/ragged/sparse/signal/TF-NumPy |
| L08 | tf.data 数据管线 | 140 | dataset_ops.py 基类、readers 三族读取器、experimental 服务化 |
| L09 | Keras 高层 API | 189 | Model/Layer/OptimizerV2 + legacy_tf_layers（镜像树，见第 5 节） |
| L10 | distribute 分布式策略 | 107 | 两代策略协议、Mirrored/TPU/PS 策略族 |
| L11 | 训练与保存生态 | 152 | tf.train 命名空间、Trackable checkpoint、SavedModel 导出 |
| L12 | TPU 与编译器集成 | 107 | tpu.py、TRT 转换、XLA 编译接口 |
| L13 | AutoGraph 转换器 | 106 | pyct AST 基础设施 + converters（改编自 Tangent） |
| L14 | eager 与 C++ 绑定 | 129 | context.py 单例、polymorphic_function、pybind 壳 |
| L15 | 观测与调试 | 100 | tfdbg CLI、Profiler、TensorBoard summary |
| L16 | 基础库与工具链 | 191 | tf.nest、tf_export 引擎（fanIn=405）、API 生成器 |

**读层顺序**：新人按 L06→L07→L08→L09（Python 主线四层）走一遍即覆盖日常 API 开发；做分布式再补 L10→L03-L05；L01 构建面在改 BUILD/加新 op 时才需精读。

**hub 提示依赖密度**：`framework/__init__.py` fanIn=684、`util/__init__.py` fanIn=456、`util/tf_export.py` fanIn=405——被 import 最多的三个文件都在"占位/装配"角色上，这是 TF 大量空 `__init__` + 构建期符号注入架构的直接体现（python 树 27 个空 `__init__.py`）。

## 3. 核心链路：一次 `Model.fit` 从 Python 到 C++ 的旅程

以 `model.fit(x, y)` 为例，四段链路（锚均已核实）：

**段一：Python/C++ 边界**。pybind 扩展经 `tf_python_pybind_extension` 规则装配（tensorflow.bzl:3503）。根级 `pywrap_tensorflow_internal.cc` 只有 25 行——`PYBIND11_MODULE` 在 pywrap_tensorflow_internal.cc:22，仅暴露一个依赖检查符号；真正的算子绑定分散在 `lib/core/` 各 pybind 单元。Python 回调进 C++ 的反向通道是 `lib/core/py_func.cc`（436 行）。

**段二：framework 执行核**。Python 值经 `convert_to_tensor*` 家族归一后落到三大对象：eager 张量基类 `_EagerTensorBase`（ops.py:359）持 C++ TFE 句柄；图模式下 `Operation`（ops.py:1153）与 `Graph`（ops.py:2033）构建数据流图。`tf.function` 把 Python 函数 trace 成 FuncGraph（`framework/func_graph.py:134`），tracing 引擎在 `eager/polymorphic_function/polymorphic_function.py`（1763 行）：`class Function`（polymorphic_function.py:453，实现 `types/core.py:191` 的 PolymorphicFunction 协议）按输入签名缓存 tracing，派生 `ConcreteFunction`（concrete_function.py:1019）。**别名链**：`eager/def_function.py` 只有 28 行、自述 "Supports old symbols...while the code is refactored"（def_function.py:15），`Function`/`function` 均 re-export 自 polymorphic_function（def_function.py:24-25）。

**段三：keras 训练编排**。`keras/engine/training.py`（3001 行）：`class Model`（training.py:134，版本分派器在 keras/utils/version_utils.py:48）、`fit`（training.py:883）。fit 以 `with self.distribute_strategy.scope():`（training.py:555）进策略作用域，PS 训练按 `_should_use_with_coordinator` 分叉（training.py:1117）。Layer 的 build/call 生命周期由 `keras/engine/base_layer.py:97` 的 `class Layer`（3271 行）管理。

**段四：distribute 策略执行**。`distribute/distribute_lib.py`（4233 行）两代协议：`StrategyBase`（distribute_lib.py:1088）→ `Strategy`（distribute_lib.py:2026）/`StrategyV1`（distribute_lib.py:2219）；副本内代码在 `ReplicaContext`（distribute_lib.py:3670）。fit 的每步经策略 `run`/`extend` 复制到多设备，梯度经 all-reduce 回收。TPU 路径进 `tpu/tpu.py` 的 `replicate`（tpu.py:272）与 `shard`（tpu.py:1294）做编译分片——接到 dtensor/MLIR 线。

**AutoGraph 旁路**：自定义训练循环里的 Python 控制流经 `autograph/impl/api.py` 转图——`convert`（api.py:652）、`to_graph`（api.py:708）、变参调用改写 `converted_call`（api.py:295）。

## 4. 关键子系统

**4.1 dtensor SPMD 展开器家族（L04）**。dtensor 把"张量如何切在 mesh 上"做成可插拔展开器族：基类 `SPMDExpanderBase`（`dtensor/mlir/spmd_expander.h:39`）定义 `ExpandOp`/`ComputeLayoutForward`/`Backward` 三层虚协议，注册表 `SPMDExpanderRegistry`（spmd_expander.h:131）+ 注册宏 `REGISTER_SPMD`（spmd_expander.h:162）。族谱规模：`expansions/` 下 46 个 `*_spmd_expander.h`（argmax/conv/cumsum/dataparallel/einsum/gather/matmul/reduce/…），中央注册文件 `spmd_expanders.cc`（554 行）内 280 处 `REGISTER_SPMD` 把 TF op 映射到展开器（均现场计数）。三个典型特化：elementwise 是基例（layout 直传）；`conv_spmd_expander.cc`（816 行）处理空间维 halo 交换；`matmul_spmd_expander.cc`（477 行）做归约维推导+relayout。布局读写接口 `mlir/layout_parsing.h`（fanIn=71）；集合通信发射 `mlir/collectives.h`：`EmitAllGather`（collectives.h:39）/`EmitRelayout`（collectives.h:57）/`EmitAllReduce`（collectives.h:68）。Python 面在 `dtensor/python/api.py`：`copy_to_mesh`:168、`pack`:192、`unpack`:343、`relayout`:412；线格式 layout.proto（见 6.1）。设备接入靠 TFE 自定义设备：`AllocateDTensorDevice`（dtensor_device.cc:2738）+ 句柄方法表（dtensor_device.cc:731）。

**4.2 tf.data 循环依赖 workaround（L08）**。`data/ops/dataset_ops.py`（5315 行）承载 `DatasetV2`（dataset_ops.py:137）与 `DatasetV1`（dataset_ops.py:3739）、约 40 个链式变换。因变换模块反向 import 本文件，全文件 **42 处** "Loaded lazily due to a circular dependency" 注释（grep -c 现场计数），模式统一为 `lazy_loader.LazyLoader`（如 dataset_ops.py:86-98 的 prefetch_op/shuffle_op），文件头挂 `TODO(b/240947712)`（dataset_ops.py:86）。新变换必须照抄此模式否则 import 炸环。v1/v2 成对：`take` 在 dataset_ops.py:1596（V2）与 4091（V1 包装）。

**4.3 AutoGraph pyct（L13）**。`autograph/pyct/`（改编自 Tangent）是控制流转图的语法引擎：AST 注解 `pyct/anno.py`、AST 模板替换 `pyct/templates.py`（AG 生成代码的成型手段）、限定名 `pyct/qual_names.py`；转换器公共祖先 `pyct/transformer.py` 的 `Base`（状态栈+错误重写+分析钩子）是全部 converter 的地基。

**4.4 checkpoint/Trackable 体系（L11）**。TF2 保存心脏在 `trackable/`：`Trackable` 基类（`trackable/base.py:278`）定义依赖图与序列化钩子；`AutoTrackable`（`trackable/autotrackable.py:30`）在 `__setattr__` 时自动登记可追踪属性——tf.Module 与 keras Layer 状态管理的底座；遍历视图 `checkpoint/trackable_view.py`。

## 5. keras 遗留镜像

`tensorflow/python/keras/`（132 个非测试 py 文件）是**只在发版时同步的快照**，不是现行开发地。判定证据链：

1. **现行仓库在别处**：仓内代码自己承认依赖外部 `tf_keras`——`python/layers/normalization.py:21-23` 用 `lazy_loader` 把属性转发到 `'tf_keras.legacy_tf_layers.normalization'`，`python/layers/base.py:16` 干脆 `from tensorflow.python.keras.legacy_tf_layers import base` 后 `Layer = base.Layer`（layers/base.py:22）再导出。`saved_model/load.py:683` 在加载旧模型时 `import tf_keras`。而 `ops/init_ops_v2.py:569` 与 `initializers/initializers_v2.py:460` 都有 "Compatibility with keras-team/keras" 注释——两套实现互认对方存在。
2. **双继承缝合**：`keras/legacy_tf_layers/` 把 v1 层类与 keras v2 层缝在一起——`pooling.py:23` 的 `class AveragePooling1D(keras_layers.AveragePooling1D, base.Layer)`、`convolutional.py:24` 的 `class Conv1D(keras_layers.Conv1D, base.Layer)`、`core.py:27` 的 `class Dense(keras_layers.Dense, base.Layer)`：同一名字继承两代基类，MRO 上 keras 版在前、legacy `base.Layer`（legacy_tf_layers/base.py:151，又继承 `keras/engine/base_layer.py:97` 的正牌 Layer）在后。
3. **优化器别名链**：`tf.keras.optimizers.Adam` 的本尊是 `keras/optimizer_v2/adam.py:31` 的 `class Adam(optimizer_v2.OptimizerV2)`；`keras/optimizers.py:26` 以 `adam_v2` 别名引入、`optimizers.py:75` 注册进序列化表 `'adam': adam_v2.Adam`；v1 世界的 `training/adam.py:28` `class AdamOptimizer(optimizer.Optimizer)` 是另一棵树，两套同名不同父。
4. **入口顺序坑**：`keras/__init__.py:24` 注释 `See b/110718070#comment18 for more details about this import`——先 import `models`（keras/__init__.py:25）再导出 `Input`/`Sequential`/`Model`（keras/__init__.py:27-29）是规避循环导入的钉版顺序，别"顺手整理"。
5. **backend.py 时间胶囊**：`keras/backend.py`（6508 行）是 Keras v1 后端抽象，把 graph session、占位符、~200 个符号运算包装成统一 API——它服务于 TF1 图模式，是理解老模型加载路径的钥匙而非新代码的范本。

**实操结论**：给 tf.keras 提 feature 去 keras-team/keras 仓；在本仓修 keras 文件多为 compatibility/发版同步性质；调试老模型时才需要读 legacy_tf_layers 与 backend.py。

## 6. 数据与契约

**6.1 proto 线格式**。dtensor 跨语言契约在 `dtensor/proto/layout.proto`（83 行）：`ShardingSpec`（layout.proto:23）/`LayoutProto`（layout.proto:38）/`MeshProto`（layout.proto:58），是 Python Mesh/Layout 与 C++/MLIR 互转的锚点（`dtensor/python/layout.py` 做 pybind 互转+序列化）。本图谱裁掉了 compiler/core——完整 proto 群回原树 `tensorflow/core/protos/` 查。

**6.2 构建期 configure 契约**。`configure.py`（1391 行）探测环境后写 `.tf_configure.bazelrc` 并生成 `local_config_*` 外部仓库（cuda/nccl/rocm/tensorrt/git，被 `tensorflow/BUILD:110-114` 消费）；平台开关族（`if_oss`/`if_google`/`if_android`…30+ 个）定义在 tensorflow.bzl。

**6.3 pyi stubs 滤网**。pybind 扩展带类型桩：`enable_stub_generation = True` + `pytype_srcs`（如 `tensorflow/python/BUILD:505-507` 的 `_pywrap_tfcompile.pyi`）。但 OSS 树**滤掉类型检查**：`pytype.default.bzl:23-25` 的 `pytype_library` 显式丢弃 `pytype_deps`/`pytype_srcs`（`_ = (pytype_deps, pytype_srcs)  # @unused`）降级为普通 py_library；`tensorflow.bzl:2736-2739` 同样标注 "Types not enforced in OSS"。pyi 桩只在 Google 内部强校验，OSS 侧仅作 IDE 提示。

**6.4 copybara 双后端与 USE_OSS 分流**。本仓与 Google 内部 monorepo 经 copybara 同步，行为差在两处硬开关：Python 侧 `platform/control_imports.py:17` 的 `USE_OSS = True` 及 `OSS_APP`/`OSS_FLAGS`/`OSS_GFILE` 等 7 个子开关（control_imports.py:22-27）——该文件在仓内无 Python 消费者、仅被 `platform/BUILD:301` 打包，是留给 Google 侧替换的占位开关；BUILD 侧是 `copybara:uncomment` 注释对（如 `keras/BUILD` 头部及 `copybara:uncomment_begin(google-only)` 块），同步时按标记切换双后端。

**6.5 API 面孔生成**。用户看到的 `tf.*` 命名空间是构建期生成的：`util/tf_export.py` 的 `api_export` 装饰器（fanIn=405）登记 v1/v2 双轨符号，generator2 在构建期生成 API 模块——大量包 `__init__.py` 是 0 字节占位（27 个空 `__init__.py`），grep 不到导出语句属正常。前向兼容窗口锚在 `compat/compat.py:32`（`datetime.date(2026, 1, 16)`，每日自动 CL 更新）。

## 7. 新人路线（按 16 步 tour 三档）

**第一档 · 地基（tour 01，半天）**：读 WORKSPACE（209 行）与 MODULE.bazel（493 行）理解双轨依赖声明；翻 tensorflow.bzl 的宏名清单；跑一次 `./configure` 观察 `.tf_configure.bazelrc` 生成。产出：能回答"加一个 C++ 依赖要动哪几个文件"。

**第二档 · Python 主线（tour 07-10、15，2-3 天）**：
- tour 07 framework：ops.py 按类定位读（`_EagerTensorBase`:359 → `Operation`:1153 → `Graph`:2033），再读 FuncGraph（func_graph.py:134）；
- tour 15 eager：Context 单例（context.py:519）→ Function（polymorphic_function.py:453，注意 def_function.py 是 28 行壳）→ ConcreteFunction（concrete_function.py:1019）；
- tour 08-09：math_ops/array_ops 挑常用函数看图/eager 双实现；DatasetV2（dataset_ops.py:137）链式变换 + lazy_loader 模式；
- tour 10 keras：Model（training.py:134）+ fit（training.py:883）+ Layer 生命周期（base_layer.py:97）。
产出：能讲清 `tf.function` 从装饰到 ConcreteFunction 的完整路径。

**第三档 · 专项纵深（按方向选，2+ 天）**：
- 分布式：tour 11（distribute 协议）→ tour 02-06（dtensor 全链：tensor_layout → 设备注册 → MLIR pass → 46 expander → Python api.py）；
- 加速器：tour 13（tpu.py:272 replicate / trt_convert.py / xla.py:67 compile 三条编译路径）；
- 工具链：tour 14（AutoGraph pyct）+ tour 16（tfdbg/profiler/nest.py/API 生成器）；
- tour 12（训练保存）：trackable/base.py:278 → autotrackable.py:30 → builder_impl.py。

**避坑**：第一周别改 `python/keras/`（镜像树，第 5 节）；tf.data 新变换照抄 lazy_loader 模式；改公共 API 必须过 `tf_export` 登记否则 `tf.*` 面孔不可见。

## 8. 坑与勘误（源码实证）

1. **docstring 误写两例（模块头张冠李戴）**：`data/ops/take_op.py:15` 模块 docstring 写的是 `"""The implementation of `tf.data.Dataset.skip`."""`——take_op 实现的是 take，skip 的 docstring 在隔壁 `skip_op.py:15` 同样写着 skip（唯一正确的一个）；`data/ops/directed_interleave_op.py:15` 写的是 `"""The implementation of `tf.data.Dataset.shuffle`."""`——该文件实现的是 directed interleave（连公共 API 都不是，shuffle 的真身在 shuffle_op.py）。按模块 docstring 找实现会走错门。
2. **同名异文件类**：`Layer` 至少三处——正牌 `keras/engine/base_layer.py:97`、legacy 同名子类 `keras/legacy_tf_layers/base.py:151`、转发 shim `python/layers/base.py:22`；`Adam` 双胞胎——`keras/optimizer_v2/adam.py:31`（v2，真身）与 `training/adam.py:28` 的 `AdamOptimizer`（v1 另一棵树）。读代码先确认 import 路径指向哪一版。
3. **别名链真身**：`tf.function` 的实现不在 def_function.py（28 行壳，def_function.py:15 自述 legacy 兼容、:24-25 re-export）而在 polymorphic_function/polymorphic_function.py:453，协议抽象在 types/core.py:191；`tf.keras.optimizers.Adam` 经 optimizers.py:26/75 两跳落到 optimizer_v2/adam.py:31。
4. **Layer shim 陷阱**：`python/layers/normalization.py:21-34` 用模块级 `__getattr__` 把 `BatchNormalization` 等逐名转发到 pip 包 `tf_keras.legacy_tf_layers`——仓内 grep 这些符号定义会一无所获，实体在**另一个仓**。
5. **v1 幽灵 pass flag**：`tf.compat.v1.app.run`（`platform/app.py:30-31`）默认用 `_parse_flags_tolerate_undef` 解析 argv——`flags.FLAGS(..., known_only=True)`（app.py:27）**静默放过未定义 flag**，拼错的命令行参数不报错直接吞掉，v1 时代脚本的幽灵 flag 由此而来。
6. **CI lockfile 悬空**：`.github/workflows/osv-scanner-scheduled.yml:34` 仍引用 `./requirements_lock_3_9.txt`，但仓内只有 3_10 到 3_14 六个锁文件（现场 ls）——Python 3.9 锁已删、扫描项没跟上，漏洞扫描对该条目空转。
7. **keras 镜像不是现行源**（详见第 5 节）：给 `python/keras/` 提 PR 前先查 keras-team/keras 是否已有新实现；`legacy_tf_layers` 的双继承（pooling.py:23 等 `keras_layers.X, base.Layer`）是 v1/v2 缝合层，改一边不改另一边会静默行为分裂。
8. **图谱范围误导**：本图谱裁掉了 core/lite/compiler/c 等目录——在图谱里搜不到 C++ kernel、`graph.proto`、lite 转换器源码属预期，别据此断言"仓里没有"；反过来 `expansions/` 的展开器是 46 个头文件、注册 280 处（spmd_expanders.cc），图谱摘要里"约 22 派生家族"是核心派生族的口径，全量以现场计数为准。
9. **空 `__init__` 不是遗漏**：python 树 27 个空 `__init__.py`（如 `framework/__init__.py`、`training/__init__.py`、`platform/__init__.py` fanIn=247）是构建期符号注入架构的一部分，API 由 generator2 生成物装配——"修好它"这类 PR 不会被接受。
