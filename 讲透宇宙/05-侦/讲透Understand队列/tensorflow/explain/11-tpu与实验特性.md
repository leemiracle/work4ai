# 11 · TPU 专属与实验特性：embedding 三代命名错位、import 副作用与 171 行 docstring 模块

## 角色定位

`tensorflow/python/tpu/`（54 个 py 文件，现场 `ls *.py | wc -l`）是 TPU 硬件在 Python 层的全部门面：策略工具、设备分配、embedding、异步 checkpoint。它的头号明星是 **tpu_embedding 家族**——8 个文件（v1/v2/v2_utils/v3/v3_utils/base/for_serving/v3_checkpoint_adapter，api.py:26-30 全量引入），但文件名与类名**错一代**：叫 `TPUEmbeddingV2` 的类住在 `tpu_embedding_v3.py`，住在 `tpu_embedding_v2.py` 的类反而叫没有版本号的 `TPUEmbedding`。本篇把这条命名迷宫、两个"以副作用为签名"的实验特性（TPU_ML_PLATFORM 环境变量、tf.experimental.numpy 的纯 docstring 模块）和已被官方判死却仍在仓里的 TensorRT 遗产一起讲透。

## 内部结构

**embedding 三代命名错位**（行号全现场核实）：基类 `TPUEmbeddingBase(autotrackable.AutoTrackable)` 在 tpu_embedding_base.py:27（仅 145 行）；`TPUEmbeddingV0(tpu_embedding_base.TPUEmbeddingBase)` 在 **tpu_embedding_v1.py:39**（445 行）；**TPUEmbedding**（无版本号，docstring 自述"The TPUEmbedding mid level API"，TensorCore HBM 上的经典实现）在 **tpu_embedding_v2.py:76**（1762 行，另配 TPUEmbeddingVariable :63 与 1763 行的 tpu_embedding_v2_utils.py 配置类）；而 **TPUEmbeddingV2** 在 **tpu_embedding_v3.py:498**（2321 行），docstring 是"The TPUEmbedding mid level API running on TPU with sparse core accelerator"——即在 SparseCore（v3 硬件新单元）上**复刻 V2 API 表面**的换代实现，连构造器参数都直接引用 v2_utils 的 `FeatureConfig`（tpu_embedding_v3.py:506，`__init__` 在 :504）。检索纪律：按类名搜文件必错位一代，必须 `grep -rn 'class TPUEmbeddingV2'` 反查。

**v3 的 SparseCore 机制群**：`SparseCoreEmbeddingConfig`（tpu_embedding_v3.py:83，表静态缓冲等配置）、`EmbeddingPipeliningContext(control_flow_ops.ControlFlowContext)`（:95，把 embedding 计算包进流水上下文与 TensorCore 重叠）、**TableStacking**（:195）——多张小表叠进一张物理表省 HBM：`stacked_table_to_tables`/`quantization_configs`（:198-199）、`table_to_stacked_table_offset` 记录行偏移与 shard 轮转（:210）；`TPUEmbeddingShardedSaveable`（:141）与 `TPUEmbeddingShardedVariable(TPUVariableMixin, values.DistributedVariable)`（:218，`shard_dim` 恒 0 只许首维切分 :228-229）。另有 `tpu_embedding_for_serving.py` 专门服务推理导出。

**TPU_ML_PLATFORM import 副作用**：`python/tpu/__init__.py` 全文仅 22 行，但 :21-22 两行是模块级赋值——`os.environ['TPU_ML_PLATFORM'] = 'Tensorflow'` 与 `TPU_ML_PLATFORM_VERSION = versions.__version__`。**import tpu 即写进程环境变量**，仓内零消费者：这是写给外部 TPU 运行时/云监控看的身份指纹。副作用即签名——不读源码根本不知道 import 改了环境。

**tf.experimental.numpy 的 171 行 docstring**：真身在 `python/ops/numpy_ops/`，`__init__.py` 共 171 行**全部是模块 docstring**（起于 :15 的 `"""# tf.experimental.numpy: NumPy API on TensorFlow.`，收于 :170 的 `"""`），:171 只剩一行 `TODO(wangpeng): Append tf_exported symbols...`；正文 **零条真实 import**（grep `^import|^from` 仅命中文档叙述里的"imported as tnp"假阳性 :31）。API 符号全靠 7 个 np_* 兄弟模块的 tf_export 装饰器挂进命名空间：np_array_ops.py（2671 行）、np_math_ops.py（2173 行）、np_arrays/np_dtypes/np_random/np_config/np_utils。文档即模块——tf.experimental.numpy 的 API doc 直接渲染这个 docstring（含"Graph and Eager Modes""Mutation and Variables"等大节，"NumPy C API is not supported"在 :166）。

**TensorRT 遗产**：`python/compiler/tensorrt/` 存活但 README 第一句就是判决书——"Note: Starting from v.2.18.0, TensorFlow doesn't support TensorRT."（README.md:3）。尸体仍完整：trt_convert.py 1855 行（`TRTEngineOp` 封装、INT8/FP8 校准逻辑）+ model_tests/。官方不支持≠代码删除，引用前先看这句。

## 外部连接

- tpu/api.py:26-30 汇入全部 embedding 模块供 `tf.tpu` 命名空间消费；`tpu/experimental/__init__.py` 是只有一条 import 的空壳（`from tensorflow.python.tpu import tpu_strategy_util`，experimental/__init__.py:26）。
- dtensor 侧 `tpu_util.py`（dtensor/python/）与本文 TPU 栈在 TPU 系统初始化上汇流（`initialize_tpu_system`，v2.py:79-81 docstring 强调每个初始化周期只能建一个实例，重建须重初始化 TPU）。
- numpy_ops 与第 6 篇 eager 执行直接咬合：`ndarray` 包裹不可变 `tf.Tensor`（__init__.py:39 docstring），graph 模式下 shape 属性会退化成 ndarray（:128 起的差异清单）。
- async_checkpoint.py（tpu/ 根）把第 9 篇的 checkpoint 体系改成 TPU 高速异步写。

## 数据流

TPUEmbeddingV2（SparseCore 版）一次训练步：特征 id 进静态缓冲（SparseCoreEmbeddingConfig 定容）→ EmbeddingPipeliningContext 建流水域，embedding 查表与 TensorCore 前向反向重叠一步（构造参数 `pipeline_execution_with_tensor_core=True`，v3.py:508）→ 查表经 TableStacking 映射到物理表行（表名+行偏移+shard 轮转三元组 :210）→ 梯度回写激活 table stacking 的量化配置 → checkpoint 时 TPUEmbeddingShardedSaveable 把分片表按 shard_dim=0 落盘（经第 9 篇的 trackable 协议）。传统 TPUEmbedding（v2 文件）路径则全在 TensorCore HBM 内做 HBM 侧查表，容量受限于片上内存——这正是 v3 引 SparseCore 的动机。

## 设计决策

- **V2 API 名字挪给 v3 实现**是兼容性工程：用户代码 `TPUEmbeddingV2(...)` 不动，底下从 TensorCore HBM 换到 SparseCore DRAM。代价是文件/类名错位一代+无版本号类名被 v2 占死，可读性税永续。
- **环境变量当广播**（TPU_ML_PLATFORM）：TPU 运行时无法从 Python 对象里探测宿主框架，环境变量是跨语言边界最低成本的侧信道；选择 import 时写而不是运行时查，保证了"只要用了 TPU 库就一定被标记"。
- **纯 docstring 模块**（numpy_ops/__init__.py）是 API 文档化的极端形态：符号注册走装饰器分散在 7 个实现文件，`__init__` 只做文档锚点。好处是文档永不与实现文件脱钩；坏处是 `help()` 之外任何静态分析都要跨 8 个文件拼全貌。
- **TensorRT 不删代码只改 README**：TF 2.18 起官方不再构建/测试 TF-TRT，但保留源码供社区自取——声明式弃用（deprecation by declaration）在超大型仓里比物理删除便宜得多。

## 新人提示

读 embedding 代码先背下映射表：文件 v1→类 V0、文件 v2→类 TPUEmbedding、文件 v3→类 TPUEmbeddingV2；FeatureConfig/TableConfig 都在 v2_utils（v3 也从这拿，v3_utils 只放 SparseCore 布局 proto 相关）。排查"TPU 环境变量哪来的"别搜业务代码——`python/tpu/__init__.py:21` 就是源头。想用 tf.experimental.numpy 先读 `__init__.py` 的 Differences 清单（NumPy C API/Cython/Swig 全不支持，:166-168）；它在 graph 模式的行为差异（shape 返回 ndarray）列在 :128 起，迁移 numpy 代码进 tf.function 前必读。TensorRT 相关需求直接换 `tf.function(jit_compile=True)` 路线，TF-TRT 是已判死的路径。
