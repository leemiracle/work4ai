# 02 · framework 内核：ops.py 三大对象与 684 入度的装配枢纽

## 角色定位

`tensorflow/python/framework/` 是 Python API 的"操作系统内核"：图、算子、张量、形状、设备、注册表全部在此定义，其余所有子系统（ops 算子库、keras、tf.data、distribute）都压在它上面。心脏是 `framework/ops.py`——**6336 行**（`wc -l` 现场计数），图谱测得 fanIn=493（被 493 处 import），全仓仅次于三个装配用 `__init__`。而整个 framework 包的门面 `framework/__init__.py` 本身是**空文件**，却挂着全图谱最高入度 **fanIn=684**（图谱节点 `file:tensorflow/python/framework/__init__.py` 现场统计）——这个反差是 TF 架构的签名：`__init__` 是占位符，符号由构建期 API 生成器（generator2）注入，fanIn 高不是因为内容多，而是因为构建规则和人类习惯都以 `from tensorflow.python.framework import X` 的形式进门。同理 `util/__init__.py` fanIn=456、`util/tf_export.py` fanIn=405、`platform/__init__.py` fanIn=247，python 树共 27 个空 `__init__.py` 属同一设计。

## 内部结构

**ops.py 三大对象**（按图谱 tour 07 顺序）：

1. **`_EagerTensorBase`**（ops.py:359）：eager 张量的 Python 基座，持有 C++ TFE 句柄，是 TF2 默认执行模式下 `tf.constant(...)` 返回物的祖先。
2. **`Operation`**（ops.py:1153，`class Operation(pywrap_tf_session.PyOperation)`）：图模式算子节点，直接继承 pybind 壳里的 C 类型——framework 与 pybind 边界层（第 1 篇）在此咬合。
3. **`Graph`**（ops.py:2033，`class Graph(pywrap_tf_session.PyGraph)`）：数据流图容器。配套全家桶：默认图栈 `_DefaultGraphStack`（ops.py:4737）、名字空间常量 `GraphKeys`（ops.py:5351）、两代命名作用域 `name_scope_v1`（ops.py:5749）/`name_scope_v2`（ops.py:5838）、张量符号基类 `SymbolicTensor(pywrap_tf_session.PyTensor, tensor_lib.Tensor)`（ops.py:261）。

**注册表副线**：`RegisterGradient`（ops.py:1759，装饰器登记梯度函数）、`OpStats`（ops.py:1867）/`RegisterStatistics`（ops.py:1919）——"定义新算子"的三个登记入口都长在 ops.py 里，import framework 即激活（第 6 篇展开副作用语义）。

**卫星文件**（行数均现场 `wc -l`）：

- `framework/tensor.py` 1613 行：`Tensor(internal.NativeObject, core_tf_types.Symbol)`（tensor.py:139）与 `TensorSpec(DenseSpec, type_spec.BatchableTypeSpec, ...)`（tensor.py:1069）。
- `framework/tensor_shape.py` 1573 行：`Dimension`（:189）、`TensorShape(trace.TraceType, trace_type.Serializable)`（:748）——注意它同时是 trace 类型系统成员，签名推断（function 场景的输入特化）靠它做 key；便捷构造 `as_shape`（:1545）/`unknown_shape`（:1553）。
- `framework/func_graph.py` 1260 行：`FuncGraph(ops.Graph)`（func_graph.py:134），`tf.function` tracing 的产物类型，见第 6 篇。
- `framework/constant_op.py` 457 行、fanIn=152：用户侧入口 `constant(value, dtype=None, shape=None, name="Const")`（constant_op.py:179），真身 `_constant_impl`（constant_op.py:279），两个编解码器 `_ConstantTensorCodec`（:393）/`_NumpyCodec`（:431）负责 Python 值→Tensor 的序列化。
- `framework/dtypes.py` 967 行、fanIn=373：`DType` 家族与全部类型常量。

**勘误一例（位置陷阱）**：`variables.py` **不在 framework/ 下**而在 `tensorflow/python/ops/variables.py`（2257 行），`Variable(trackable.Trackable, metaclass=VariableMetaclass)`（variables.py:209）按目录隶属算 ops 包——按"framework 管核心对象"的心智去找会 扑空；同样不存在独立的 `framework/graph.py`，`Graph` 就住在 ops.py:2033（`find tensorflow/python -name "graph.py"` 零命中，graph_util.py 等是工具脚本）。

## 外部连接

- **向上**（被依赖）：ops 算子库 286 文件、keras、tf.data、distribute 四大块全量 import framework——fanIn 684/493/373 的三个头部都在本包。`convert_to_tensor`（ops.py:797）/`convert_to_tensor_or_composite`（ops.py:900）是所有 API 的收口归一函数：Python list/numpy/Scalar 进，Tensor 出。
- **向下**（依赖 pybind 层）：三大对象的基类全来自 `pywrap_tf_session`（Operation/Graph/SymbolicTensor 的 C 父类），`Session` 族在 client/ 下另立门户。
- **横向**：与 `trackable/`（checkpoint 体系，第 5 篇后记）通过 `Trackable` 接口缝合——Variable 直接继承它；与 `util/tf_export.py` 的 api_export 装饰器协作把符号送上 `tf.*` 面孔。
- **图谱口径**：L06 层 208 文件即本包全家；tensor_shape fanIn=167、tensor_util fanIn=134，密集被引的都是"值语义"基础设施。

## 数据流

以 `tf.constant([1,2,3])` 为例：Python list 经 `constant()`（constant_op.py:179）进 `_constant_impl`（constant_op.py:279），Numpy/Codec 转成 TensorBuffer 描述，走 pybind 落 C++ 创建 Tensor；eager 模式下返回对象挂在 `_EagerTensorBase`（ops.py:359）谱系并立即由 Context 执行；graph 模式（v1 兼容）下则在当前默认 `Graph`（ops.py:2033，来自 `_DefaultGraphStack` ops.py:4737 栈顶）里建 `Operation`（ops.py:1153）节点、返回 `SymbolicTensor`（ops.py:261）引用。形状信息由 `tensor_shape.py` 的 `TensorShape` 伴随传播（:748），进入 `tf.function` 时被 `FuncGraph`（func_graph.py:134）收编为图节点。数值转换的仲裁者是 `convert_to_tensor`（ops.py:797）——所有 ops 算子包装函数第一行几乎都是它。

## 设计决策

- **三大对象为何同住一文件**：Operation/Graph/张量基类互相引用极密（Graph 生产 Operation、Operation 端点是 Tensor），拆文件会制造比 dataset_ops 更恶性（见第 4 篇）的循环依赖；6336 行是"高内聚换零环"的选择。
- **继承 pybind C 类型而非组合**：`Operation(pywrap_tf_session.PyOperation)`（ops.py:1153）让 Python 侧对象与 C++ 句柄零拷贝同体，代价是这些类的 `__slots__`/GC 行为受 C 层约束。
- **空 `__init__` + 构建期注入**：API 面孔由 tf_export 登记、generator2 生成（fanIn=405 的 tf_export.py 是登记处），`__init__` 留空是给构建系统让路——"补全 `__init__`"式 PR 不会被接受。
- **TensorShape 实现 trace.TraceType**（:748）：把"形状相等"变成可哈希类型键，是 `tf.function` 输入签名缓存（第 6 篇）能按 shape 特化的底层前提——一个 framework 决策向上改变了 eager 层的缓存语义。
- **variables.py 移址**：变量是"算子+状态"混合体，被划入 ops/ 是历史迁移结果，不是分类错误。

## 新人提示

1. 读 ops.py 别顺序翻：按锚点跳——`_EagerTensorBase`:359 → `Operation`:1153 → `Graph`:2033 → `GraphKeys`:5351 → `name_scope_v2`:5838，一个下午能过完主干。
2. 找"变量在哪定义"直接去 `ops/variables.py:209`；找 `Graph` 别搜 `framework/graph.py`（不存在）。
3. 想理解某个 op 的 Python 包装如何变成图节点，从 `convert_to_tensor`（ops.py:797）→ pybind 执行 → `Operation` 构造这条线追，比从 `Graph` 反向追快。
4. 加新公共 API 必须过 `tf_export` 登记，否则 `tf.*` 不可见；但**不要**往 `framework/__init__.py` 里手写导出。
5. fanIn=684 说明改 framework 任何公共符号的爆炸半径是全仓级的——动之前先 grep 消费者。
