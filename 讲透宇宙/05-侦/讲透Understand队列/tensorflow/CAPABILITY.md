# TensorFlow 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（7921n/22286e/16 层@commit a3009728）+ ONBOARDING（100 锚）+ explain 01-12（531 锚）。
> **本卡全部锚证 2026-11-22 现场回源码核实**（cat -n/grep -n 编号输出），数字口径现场计数；与任务简报口径不符处以现场为准（见 e5）。

## a) 工程模式

### a1. fast_module_type：手搓 PyTypeObject 给模块对象做尾部手术
- **本质**：对 `tf.*` 巨型命名空间的属性查找做 C 层缓存——自定义模块类型在 CPython 私有 `PyModuleObject` 布局尾部追加 `absl::flat_hash_map` 属性缓存+两个回调指针+一把 Mutex，查找先撞缓存 miss 再回调兜底；free-threaded（`Py_GIL_DISABLED`）与常规构建的基类大小分别硬编码 80/56，构造期 `DCHECK_EQ` 硬校验。
- **锚证**：`tensorflow/python/util/fast_module_type.cc:34-38`（`PY_MODULE_TYPE_TP_BASIC_SIZE = 80 // Under Python 3.13t` 与 `= 56` 双分支）；`:40-43`（`opaque_base_fields` 用 `std::array<char, N>` 占位而非真继承，让 reinterpret_cast 合法）；`:61`（`DCHECK_EQ(PY_MODULE_TYPE_TP_BASIC_SIZE, PyModule_Type.tp_basicsize)`）；`:271`（`FastTpGetattro` 缓存查找路径）；`:348`（`obj.tp_basicsize = sizeof(FastModuleObject)`）；`:352`（tp_flags 含 `BASETYPE | HAVE_GC`）。全文件 447 行。
- **可迁移**：一切"C 扩展要给宿主解释器对象加私有字段"的场景——官方无稳定 API 时用 opaque 占位数组继承私有结构体；free-threaded Python 时代（3.13t 起）每个 C 扩展仓都要付这笔布局核对成本，DCHECK 崩溃即"CPython 小版本改了内部布局"的第一现场信号（先怀疑解释器别怀疑自己代码）。
- **去向**：**skill 候选**（C 扩展 ABI 适配配方，与 multivendor-gpu-comms 的 ABI 陷阱节互证）。

### a2. QUARANTINED 围栏 shim：弃用 API 走隔离不走删除
- **本质**：重构搬走实现后，旧模块留一个只做 re-export 的壳文件，头部挂 `TODO + QUARANTINED` 标记圈禁遗留面——16 个消费者零改动，新代码看到围栏标记就知道别再依赖。
- **锚证**：`tensorflow/python/eager/function.py` 全文仅 37 行：`:15` 自述 "Supports old symbols supplied by this file while the code is refactored"、`:19` `TODO(b/243822285): Reduce this list as much as possible`、`:35` `# QUARANTINED - Function Callback Modification API` + `TODO(b/244360504): Remove in favor of graph transformation API`；消费者现场计数 16 个非测试文件仍 `from tensorflow.python.eager import function`（如 `ops/gradients.py:18`、`trackable/autotrackable.py:22`、`saved_model/function_deserialization.py:27`）。
- **可迁移**：大仓渐进重构的标准动作——"搬实现+留围栏+TODO 编号+消费者原地不动"比 big-bang 删改安全一个量级；配套纪律是围栏只做 re-export 不留逻辑（本例 :26 ConcreteFunction 等 12 个符号全是纯转发）。
- **去向**：**skill 候选**（API 弃用工作流，与 harness-engineering 清洁交接互引）。

### a3. pybind 壳与真身分离：25 行门面+41 个真身单元的命名约定
- **本质**：名为"总入口"的 `pywrap_tensorflow_internal.cc` 只有 25 行（开源侧只为暴露 PyInit 符号），真绑定分散在 `*_wrapper.cc` 命名家族——按后缀搜实现，别按入口名找。
- **锚证**：`tensorflow/python/pywrap_tensorflow_internal.cc` 全文 25 行：`:19-21` 注释 "It is required in opensource only"（内部用 Bazel py_extension 不需要显式 PyInit）、`:22` `PYBIND11_MODULE(_pywrap_tensorflow_internal, m, pybind11::mod_gil_not_used())`、`:23-24` 仅注册 `pywrap_library_dependency_symbol` 一个依赖检查符号；真身家族现场 `find -name "*_wrapper.cc"` 计数 **41 个**，最大 `tensorflow/python/tfe_wrapper.cc`（2035 行）持 `PYBIND11_MODULE(_pywrap_tfe, m)`。
- **可迁移**：读任何多扩展模块仓的第一问——"入口文件是门面还是实现"；命名约定（`*_wrapper.cc`）本身就是导航索引；`mod_gil_not_used()` 第三参是 free-threaded 构建的适配点。
- **去向**：**武器库**（大仓 pybind 导航术）。

### a4. 表驱动注册宏：一条宏把 op→策略映射压进单文件
- **本质**：`REGISTER_SPMD(name, op, prop)` 宏+中央注册文件把 280 个 TF op→SPMD 展开器的映射压成 280 行表，实现体分散在 46 个头文件——加一个 op 的展开支持=宏一行+（可选）新头文件，注册逻辑零分支。
- **锚证**：宏定义 `tensorflow/dtensor/mlir/spmd_expander.h:162`（`REGISTER_SPMD`）/`:173`（`REGISTER_SPMD_BY_OP_NAME` 变体）；基类 `SPMDExpanderBase`（spmd_expander.h:39）三层虚协议 ExpandOp/ComputeLayoutForward/Backward；中央注册表 `spmd_expanders.cc` 现场计数 **280 处** REGISTER_SPMD 调用（去重 279 个 op 名，如 `:75` `REGISTER_SPMD(Abs, TF::AbsOp, ElementwiseSPMDExpander)`——Elementwise 基例复用率极高）；实现头 `expansions/` 下 46 个 `*_spmd_expander.h`（现场 find 计数）。
- **可迁移**：一切"键→处理器"映射（算子分派/协议命令表/ lint 规则注册/事件处理器）——宏表集中可 grep 可 diff，实现体自治可独测；与 KCCL/NCCL 的宏模板实例化（UCCL a4）同族但更极致：映射与实现完全解耦。
- **去向**：**武器库**。

### a5. 运行期改 __bases__：把基类"打进去"的继承反转
- **本质**：不要求用户类写在继承链里，而在首次使用时递归遍历 `cls.__bases__` 把新基类注入层级，再手动触发 `cls.__new__(cls)` 补做类换血——继承关系变成运行期可安装的插件。
- **锚证**：`tensorflow/python/keras/engine/training.py:108-125`：`inject_functional_model_class` 在 `:112-113` 对 Model 本尊直接返回 `functional.Functional`、`:116-117` 以 `object` 为递归终止、`:119-120` `cls.__bases__ = tuple(inject_functional_model_class(base) for base in cls.__bases__)`、`:121-123` 注释明言 "Trigger any `__new__` class swapping that needed to happen" 并补调 `cls.__new__(cls)`；同族版本分派在 `keras/utils/version_utils.py:106-118`（`for base in cls.__bases__` 扫描+`cls.__bases__ = tuple(new_bases)` 重装）与 `keras_parameterized.py:473`（`type(cls).__new__(type(cls), cls.__name__, cls.__bases__, cls.__dict__.copy())` 重建类对象）。
- **可迁移**：框架要给用户子类"补挂能力"的场面（序列化协议注入/mixin 后装配/测试参数化）；代价是 MRO 魔术化、IDE 与静态分析全盲——只在"不能要求用户改继承声明"时用。
- **去向**：**纯认知**（高危工具的正当使用场景识别）。

### a6. lazy_loader 解环+副作用注册：Python import 边界的两面工程
- **本质**：tf.data 变换模块反向 import 基类文件成环，解法是把反向依赖全部 `LazyLoader` 化（延迟到首次属性访问）；另一面，梯度实现文件没有消费者 import 也必须加载——`@RegisterGradient` 装饰器在 import 时刻向全局注册表登记，import 本身就是功能。
- **锚证**：`tensorflow/python/data/ops/dataset_ops.py` 现场计数 **42 处** "circular dependency" 注释（grep -c），模式统一为 `prefetch_op = lazy_loader.LazyLoader(...)`（:89/:94 批量出现）；`util/lazy_loader.py:26` `class LazyLoader(types.ModuleType)`（224 行，含 doctest 防自触发加载的 __module__ 手工设定 :43）；副作用面：`ops/math_grad.py:33` `@ops.RegisterGradient("ArgMax")` 型注册全 ops 目录现场计数 **382 处/35 文件**；配套的 import 顺序钉版见 `keras/__init__.py:24-25`（`# See b/110718070#comment18` + 先 models 后 Input/Sequential/Model 的顺序不许"顺手整理"）。
- **可迁移**：import 即注册的插件架构（ entry_points/callback registry）与 import 成环的 LazyLoader 手术是同一枚硬币两面——设计副作用 import 时必须配套"谁负责触发加载"的清单（TF 用 *_grad.py 主动 import 链）；阅读任何仓先问"这个 import 有没有副作用"。
- **去向**：**武器库**（Python 大仓 import 工程学）。

## b) 领域心智模型

### b1. keras 遗留镜像判定：五重证据链
- **本质**：仓内 `tensorflow/python/keras/` 是只在发版时同步的快照、不是现行开发地——判定不靠传闻靠五重源码证据：外部依赖自认、双继承缝合、优化器别名链、import 顺序钉版、时间胶囊文件。
- **锚证**：①外部自认——`python/layers/normalization.py:21-23` `lazy_loader` 把属性转发到 pip 包 `'tf_keras.legacy_tf_layers.normalization'`、`saved_model/load.py:683` 加载旧模型时 `import tf_keras`；②双继承缝合——`keras/legacy_tf_layers/pooling.py:23` `class AveragePooling1D(keras_layers.AveragePooling1D, base.Layer)`、`convolutional.py:24` `class Conv1D(keras_layers.Conv1D, base.Layer)`、`core.py:27` `class Dense(keras_layers.Dense, base.Layer)`（MRO 上 keras 版在前 legacy 版在后）；③优化器双胞胎——v2 真身 `keras/optimizer_v2/adam.py:31` `class Adam(optimizer_v2.OptimizerV2)` vs v1 另一棵树 `training/adam.py:28` `class AdamOptimizer(optimizer.Optimizer)`；④顺序钉版 `keras/__init__.py:24-25`（b/110718070）；⑤时间胶囊 `keras/backend.py` 6508 行（现场 wc）是 TF1 图模式后端抽象，服务老模型加载而非新代码范本。
- **可迁移**：判定任何仓"这段代码是不是现行源"的证据链思维——单看目录结构会全错；对 vendor/镜像/双实现仓（copybara 系、monorepo 导出系）尤其关键。
- **去向**：**武器库**（镜像仓甄别五问）。

### b2. copybara 双后端：OSS 仓是"已塌缩的单世界快照"
- **本质**：同一份源码在 Google 内部 monorepo 与 OSS 双世界构建，分流不靠分支靠代码内标记——OSS 读者看到的 `if_oss()` 恒走 OSS 分支、行尾 `# copybara:` 指令是给同步工具的死注释；Google 侧形态要脑内反注释补全。
- **锚证**：Python 侧总开关 `tensorflow/python/platform/control_imports.py:17` `USE_OSS = True` + `:22-26` 六个子开关（OSS_APP/OSS_FLAGS/OSS_GFILE/OSS_GOOGLETEST/OSS_LOGGING/OSS_PARAMETERIZED）——该文件现场核实**仓内零 Python 消费者**（grep 无命中）、仅被 `platform/BUILD:300-305` 打包，是留给 Google 侧替换的占位开关；占位桩极致样本 `platform/parameterized.py:17` 全文一行功能代码 `raise ImportError("Not implemented yet.")`；标记面现场 `grep -rl "copybara:" tensorflow/` 计数 **802 个文件**；bzl 侧分流 `tensorflow.bzl` 的 `if_oss`/`if_google`（:152-166 族，行尾 comment_replace 标记）。
- **可迁移**：读 Google 系开源仓（TF/protobuf/abseil 同构）的解码器——判断"这个特性 OSS 有没有"最快是 grep `copybara:uncomment`；见到"定义了开关却无人消费"的文件，先想双世界占位再想死代码。
- **去向**：**skill 候选**（repo-scan/大仓考古的 copybara 心智节）。

### b3. 三代 training 地层：TF1→keras engine→v1 缝合
- **本质**：训练代码在仓里压成三个地质层——`python/training/` 命名空间（tf.train，TF1 原生）、`keras/engine/training.py`（TF2 keras Model）、`keras/engine/training_v1.py`（继承 v2 Model 的 v1 兼容层）；版本选择靠 `ModelVersionSelector` 混入。
- **锚证**：TF2 本尊 `keras/engine/training.py:134` `class Model(base_layer.Layer, version_utils.ModelVersionSelector)`（文件 3001 行、`fit` 在 :883）；v1 缝合层 `training_v1.py:45` `from tensorflow.python.keras.engine import training as training_lib` + `:76` `class Model(training_lib.Model)`；版本分派器 `keras/utils/version_utils.py`（`__new__` 三连：ModelVersionSelector/LayerVersionSelector/TensorBoardVersionSelector，:51-78）。training_lib 本身是别名不是文件（见 e4）。
- **可迁移**：读任何"主版本切换过一次"的框架仓——先画地层图再读代码；v1 兼容层通常以"继承 v2 + 改方法签名"存在，别把两层的同名类当同一物。
- **去向**：**纯认知**（+d2 甄别法互引）。

### b4. dtensor SPMD 编译线：Python API→展开器→MLIR pass→tablegen 四段流水
- **本质**："张量怎么切在 mesh 上"的声明经四段流水落地——Python Mesh/Layout（pybind 互转）→ SPMD 展开器族（op 级布局推导）→ MLIR pass 流水线（集群合并/通信下沉）→ tablegen 声明的 pass 骨架（构造器/依赖由 .td 生成）。
- **锚证**：段一 `dtensor/python/api.py`（pack:192/unpack:343/copy_to_mesh:168/relayout:412）+ `proto/layout.proto`（83 行，ShardingSpec:23/LayoutProto:38/MeshProto:58 跨语言契约）；段二 spmd_expander.h:39 基类三层虚协议+280 处注册（a4）；段三 `dtensor/mlir/dtensor_mlir_passes.cc:188` `pm->addPass(CreateDTensorDecomposeControlflowPass())`、`:195` `CreateDTensorMergeClustersPass()`——pipeline 现场计数 48 处 addPass；段四 `dtensor/mlir/Passes.td` 507 行、现场计数 **43 个 `def DTensor` pass 定义**（如 :274 DTensorMergeClusters/:282 DTensorDecomposeControlflow，constructor 字段回接 .cc）；Python 面接入靠 C++ 自定义设备 `dtensor_device.cc` 的 AllocateDTensorDevice。
- **可迁移**：任何"Python 前端声明+编译器后端执行"的 DSL/编译栈设计——四段各自治（proto 定契约、宏表定映射、pass 管定次序、tablegen 定骨架）；读懂 XLA/MHLO/IREE 同构编译线的路线图。
- **去向**：**纯认知**（编译器栈心智模型）。

### b5. 构建金字塔：五级 workspace 链+双轨依赖声明
- **本质**：依赖声明按"历史层积"分五级文件下挂（新依赖进 workspace3、老古董沉淀 0/1、大头在 workspace2），与 Bzlmod 时代的 MODULE.bazel 双轨并存——同一仓两套依赖语言并行是过渡态不是错误。
- **锚证**：根 `WORKSPACE` 209 行：`:18` `workspace(name = "org_tensorflow")`、`:39-41` 调 `tf_workspace3()`、`:113-115` 调 `tf_workspace2()`；五级现场 wc：workspace0.bzl 59 + workspace1.bzl 87 + **workspace2.bzl 724**（40 处 tf_http_archive/tf_vendored 现场计数，依赖大头）+ workspace3.bzl 121（含 3 个 tf_vendored 直嵌 XLA/TSL）= 五文件合计 **1200 行**；`MODULE.bazel` 493 行并行（bazel_dep+single_version_override+patch，如 rules_python freethreaded 补丁）；规则宪法 `tensorflow.bzl` 3783 行/164 def。
- **可迁移**：大型 Bazel 仓的依赖考古法——"找某依赖版本要扫五处"；判断仓的构建时代（WORKSPACE vs Bzlmod 双轨=正在迁移）；版本号三处分置（语义版本 tf_version.bzl/GraphDef 协议版本 version.h 日期制/checkpoint 版本冻结）反映三种兼容性边界。
- **去向**：**纯认知**。

## c) 工具配方

### c1. pytype 滤网：OSS 侧双层显式丢弃类型检查
- **本质**：BUILD 规则名保留 `pytype_library`、参数保留 `pytype_srcs`，但函数体把这两个参数赋给下划线变量扔掉降级为普通 py_library——"滤网"是刻意的双世界降级，不是坏掉了。
- **锚证**：`tensorflow/pytype.default.bzl:22-25`：`# Placeholder to use until bazel supports pytype_library.` / `def pytype_library(name, pytype_deps = [], pytype_srcs = [], **kwargs):` / `_ = (pytype_deps, pytype_srcs)  # @unused` / `py_library(name = name, **kwargs)`；第二层 `tensorflow/tensorflow.bzl:2736-2739` 同名规则，`:2737` 注释直白 "Types not enforced in OSS"、转 `_plain_py_library`；`:2741` TODO(b/356020232) 标记迁移中。pyi 桩只在 Google 内部强校验。
- **可迁移**：读 OSS 构建（签名疑问以 wrapper.cc 的 def 注册为准、pyi 可能漂移）；自家工具链同样可用"参数保留、实现降级"的兼容姿势做渐进迁移。
- **去向**：**武器库**。

### c2. pyi 桩的三层口径：磁盘 74/图谱 105/桩内容 16 行起步
- **本质**：同一个"pyi 桩资产"在三层面口径全不同——磁盘 python 树 74 个 .pyi（find 计数）、知识图谱 105 个 pyi 节点（101 有边/4 孤立，json 现场统计）、内容从 16 行版权头占位桩（`_pywrap_device_lib.pyi` 等一大批）到 372 行真接口面（`_pywrap_tfe.pyi`）。
- **锚证**：`find tensorflow/python -name "*.pyi" | wc -l` = 74；图谱统计 `python3 -c` 现场（7921 节点中 105 个 .pyi）；`tensorflow/python/BUILD:1279` `"_pywrap_tfe.pyi"` 接线在 pybind 扩展的 pytype_srcs；最小桩 16 行（版权头 15 行+1 行签名，`client/_pywrap_device_lib.pyi` 现场 wc）。
- **可迁移**：任何资产盘点先问"哪一层口径"——磁盘/图谱/构建系统三套账本对不齐是常态（UCCL a16 同族）；c1 告诉你 OSS 不校验，本条告诉你桩本身质量分层（16 行桩≈占位，引用前先看行数）。
- **去向**：**纯认知**（+practice-methodology 数字口径纪律互引）。

### c3. fanIn 现场重算：0 字节文件挂全图最高入度=装配点信号
- **本质**：被 import 最多的文件不是最大的文件而是"空壳装配点"——0 字节的 `framework/__init__.py` fanIn=684 全图第一，因为符号是构建期（generator2）注入的；用入度排名找"架构上的关节"比用行数排名准。
- **锚证**：图谱 json 现场重算 fanIn 榜：`framework/__init__.py` 684（文件 0 字节，现场 wc -c）> `framework/ops.py` 493（6336 行实体心脏）> `util/__init__.py` 456 > `util/tf_export.py` 405（398 行，API 面孔登记引擎）> `framework/dtypes.py` 373 > `platform/__init__.py` 247；python 树 27 个空 `__init__.py` 是构建期符号注入架构的一部分。
- **可迁移**：understand/依赖图分析的标准动作——fanIn 榜要现场重算（图谱版本会漂移），且"空文件高入度"直接翻译成"这里是生成器装配面，grep 符号定义会扑空"。
- **去向**：**武器库**（understand 流水线 analysis 配方）。

## d) 方法论

### d1. docstring 误写甄别法：模块头描述与文件名/函数名交叉验证
- **本质**：模块 docstring 是复制隔壁模板改剩下的——写什么和它实现什么可以完全无关；入口三步=①docstring 说自己是谁 ②对文件名 ③对文件内实际符号，三对不上就是误写。
- **锚证**：`data/ops/take_op.py:15` 写 `"""The implementation of tf.data.Dataset.skip."""`（take 文件写 skip）；隔壁 `skip_op.py:15` 写 skip（唯一正确的一个）；`directed_interleave_op.py:15` 写 `"""The implementation of tf.data.Dataset.shuffle."""`（实现的是 directed interleave，连公共 API 都不是）；按 docstring 找实现会走错门——公共 API `take` 真身在 `dataset_ops.py:1596`（V2）与 `:4091`（V1 包装），take_op.py 内只有私有件 `_take`（:23）与 `_TakeDataset`（:27）。
- **可迁移**：understand/精读流水线每个仓的硬纪律（本仓连续命中三例证明误写率不低）；写文档侧的对称教训——复制模板后第一件事是改第一行。
- **去向**：**skill 候选**（DISPATCH-TEMPLATE docstring 甄别条款）。

### d2. 同名异文件+版本错位三层甄别：类名、文件名、import 路径三者独立
- **本质**：大仓里"类在哪个文件"没有任何可靠直觉——版本号文件可以装着别的版本的类（v1 文件装 V0 类、v3 文件装 V2 类）、同名类至少三处（正牌/legacy/shim）；唯一裁决是 grep import 路径。
- **锚证**：TPU embedding 三层错位（现场 grep class 清单）：`tpu/tpu_embedding_v1.py:39` `class TPUEmbeddingV0`（v1 文件装 **V0** 类）、`tpu_embedding_v2.py:76` `class TPUEmbedding(autotrackable.AutoTrackable)`（v2 文件装**无版本名**类）、`tpu_embedding_v3.py:498` `class TPUEmbeddingV2(tpu_embedding_base.TPUEmbeddingBase)`（**V2 类在 v3 文件**）；同族：`Layer` 三处（正牌 `keras/engine/base_layer.py:97`、legacy `legacy_tf_layers/base.py:151`、转发 shim `python/layers/base.py:22`）、`Adam` 双胞胎（b1 ③）。
- **可迁移**：读任何多版本并存/有 compatibility 层的仓——先全路径定位再读实现；版本化文件名（_v1/_v2/_v3）只表示"写入时的世代"，不表示"装着哪个版本的类"。
- **去向**：**skill 候选**（与大仓导航术合并）。

### d3. 别名链真身追溯：壳文件自述+re-export 行顺藤摸瓜
- **本质**：仓里的"著名模块名"可能只是 28 行兼容壳——真身在 re-export 行指向的新家；追溯法=读壳头部自述注释+顺着 from-import 走到底层定义行号。
- **锚证**：`eager/def_function.py` 全文 28 行：`:15` 自述 "Supports old symbols supplied by this file while the code is refactored"、`:24-25` `from ...polymorphic_function.polymorphic_function import Function/function`；真身 `polymorphic_function/polymorphic_function.py:453` `class Function(core.PolymorphicFunction, trackable.Trackable)`（1763 行），协议抽象在 `types/core.py:191`；同构双壳：`eager/function.py` 37 行壳（a2）与 `keras/optimizers.py` 两跳别名（`tf.keras.optimizers.Adam` → optimizers.py:26 引入 :75 注册 → `optimizer_v2/adam.py:31`）。
- **可迁移**：任何做过大规模文件搬家的仓（重构期命名空间重组）——grep 到的定义行先看它是不是 re-export；"壳自述+import 源+真身行号"三件套是标准追溯链。
- **去向**：**武器库**（与 d2 合并成大仓导航配方）。

## e) 反模式坑

### e1. v1 幽灵 flag：known_only=True 静默吞未定义参数
- **本质**：`tf.compat.v1.app.run` 解析 argv 用 `known_only=True`——拼错的 flag 不报错直接被吞，v1 时代脚本的"参数改了没生效"幽灵事故源。
- **锚证**：`tensorflow/python/platform/app.py:25-27`：`def _parse_flags_tolerate_undef(argv): """Parse args, returning any unknown flags (ABSL defaults to crashing)."""` / `return flags.FLAGS(_sys.argv if argv is None else argv, known_only=True)`；`:30-31` `@tf_export(v1=['app.run'])` 下 `run()` 默认走此解析。
- **可迁移**：容错解析是双刃剑的实证——"不 crash"换来"错字静默通过"；自家 CLI 设计已知 flag 白名单严格解析、未知才走 tolerate 分支并打 warning。
- **去向**：**纯认知**。

### e2. CI lockfile 悬空：工具配置引用已删资产
- **本质**：Python 3.9 锁文件已删、OSV 扫描工作流没跟上——4 处 lockfile 引用里 1 处悬空（3_9），该条目漏洞扫描空转且无任何报错。
- **锚证**：`.github/workflows/osv-scanner-scheduled.yml:34-37` 四行 `--lockfile=requirements.txt:./requirements_lock_3_{9,10,11,12}.txt`；盘上现场 ls 仅有 `requirements_lock_3_10.txt` 至 `3_14` 六个（含 freethreaded）——`:34` 的 3_9 无对应文件。
- **可迁移**：文档/配置可信度审查第一招（引用的目标存在吗）的 CI 版——删资产时 grep 全部工作流与脚本；"扫描器静默成功"比"扫描器报错"更危险（给假安全感）。
- **去向**：**纯认知**（UCCL e4 文档悬空引用同族，跨仓再证）。

### e3. pass 实现位置与文件名错位：一个 .cc 装两个 pass
- **本质**：MLIR pass 的实现文件名与 pass 名可以完全脱钩——`DecomposeControlflow` 的实体在 `merge_clusters.cc` 里（与 MergeClusters 同文件），按 pass 名找文件名会扑空；辅助 pass 收进 utils/ 子目录也不按主题放根。
- **锚证**：`dtensor/mlir/merge_clusters.cc:468` `DecomposeControlflow()` 函数体、`:633` `struct DTensorDecomposeControlflow`（pass 实体）与 `:498` `MergeClusters()`、`:607` `DTensorMergeClusters` 同文件并存；tablegen 声明 `Passes.td:282` `def DTensorDecomposeControlflow`（constructor 回接 .cc）；pipeline 装配在 `dtensor_mlir_passes.cc:188/:195`；对照组：`collective_lowering.cc` 在 `mlir/utils/` 子目录而非 mlir/ 根（现场 find 唯一命中 `tensorflow/dtensor/mlir/utils/collective_lowering.cc`）。
- **可迁移**：找编译器 pass 实现的标准路径是 grep pass 名（struct/def 关键字）不是猜文件名；测试文件（tests/decompose_controlflow.mlir）反而是 pass→文件映射的最好索引。
- **去向**：**纯认知**。

### e4. training_lib 是 import 别名不是文件
- **本质**：`training_lib` 在仓内被当模块名使用（`training_lib.Model`），但盘上没有 training_lib.py——它只是 `import training as training_lib` 的别名；且同一别名在三处以 LazyLoader 形式再包一层。
- **锚证**：现场 `find tensorflow/python -name "*training_lib*"` 零命中；别名定义 `keras/engine/functional.py:33` 与 `training_v1.py:45` 均 `from tensorflow.python.keras.engine import training as training_lib`；LazyLoader 版 `keras/saving/saved_model/save.py:37`、`save_impl.py:62`、`serialized_attributes.py:31` 三处 `training_lib = LazyLoader("training_lib", globals(), ...)`；另有 BUILD 侧 `keras/BUILD:117` 引用的是另一个实体 `//tensorflow/python/training:training_lib`（tf.train 线的真目标）——**同名符号在 Python 别名与 BUILD 目标两个世界各有所指**。
- **可迁移**：grep 不到文件名的"模块"先想别名；跨语言构建系统里同名不同物（py 别名 vs BUILD 目标）要分层核实。
- **去向**：**纯认知**（d3 别名链的坑面补充）。

### e5. 数字口径漂移三例：简报/文档数字必须现场重算
- **本质**：任务简报与既有文档里的行数/计数会过期——本轮现场重算修正三例，全部以 grep/wc/json 统计为准入账。
- **锚证**：①`workspace2.bzl` 简报口径 474 行 → 现场 `wc -l` **724 行**（五级链合计 59+87+724+121+209=**1200**）；②AutoGraph Analyzer 简报口径 4 → 现场 `pyct/static_analysis/` 非测试分析器 **5 个**（`liveness.py:36`/`type_inference.py:512`/`reaching_definitions.py:108`/`reaching_fndefs.py:72` 四个 `class Analyzer` + `activity.py:226` `class ActivityAnalyzer`）；③expander 活跃数简报 273 → 现场 **280 处注册调用/279 唯一 op 名**（pyi 口径漂移见 c2：磁盘 74 vs 图谱 105）。
- **可迁移**：一切引用数字的场合（写文档/写论文/汇报）——先问"这个数是哪次数的"，隔了 commit 就重算；与 UCCL a16/e11、practice-methodology 数字归属纪律三方互证。
- **去向**：**武器库**（跨仓方法论：口径现场化）。

---

## 去向汇总

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（C 扩展 ABI 适配）、a2（QUARANTINED 弃用围栏）、b2（copybara 双世界心智）、d1（docstring 误写甄别）、d2（同名异文件甄别） |
| 武器库 | a3、a4、a6、b1、b5（纯认知→部分武器库）、c1、c3、d3、e5 |
| 纯认知 | a5、b3、b4、c2、e1、e2、e3、e4 |

> 终版 **22 条**（a=6/b=5/c=3/d=3/e=5），锚证全部 2026-11-22 现场回源码核实。
