# 06 · eager 执行：tf.function 真身、双壳别名链与注册副作用

## 角色定位

`tensorflow/python/eager/` 管 TF2 的两件根本事：即时执行（Context 单例 + execute 通道）与**图化缓存**（`tf.function` 把 Python 函数 trace 成 FuncGraph 按签名缓存）。本子系统的最大导航陷阱是**双壳别名链**：`eager/def_function.py` 只有 **28 行**、`eager/function.py` 只有 **37 行**（`wc -l` 现场计数），docstring 同为一句话 "Supports old symbols supplied by this file while the code is refactored"（def_function.py:15、function.py:15）——历史上 `tf.function` 真身就在这两个名字下，重构后迁入 `eager/polymorphic_function/` 包，旧文件降级为纯 re-export 的隔离壳（function.py:19 挂 `TODO(b/243822285)`）。按文件名找实现会走错门；真身锚点：`polymorphic_function/polymorphic_function.py`（1763 行）。

## 内部结构

**执行底座**：`eager/context.py`（3244 行）的 `class Context`（context.py:519）是进程级单例，持 C++ TFE 执行环境；`eager/execute.py` 的 `quick_execute(op_name, num_outputs, inputs, attrs, ctx, name)`（execute.py:28）是算子直发通道。

**tf.function 真身链**（行号 `grep -n` 核实）：

- 装饰器入口：`def function(func=None, input_signature=None, autograph=True, jit_compile=None, reduce_retracing=False, ...)`（polymorphic_function.py:1330-1342）。
- 类真身：`class Function(core.PolymorphicFunction, trackable.Trackable)`（polymorphic_function.py:453，:452 挂 `@tf_export("__internal__.function.Function")`）；调用分发在 `__call__`（:820）——按输入类型查缓存，miss 则 trace。
- 协议抽象：`class PolymorphicFunction(Callable, metaclass=abc.ABCMeta)`（types/core.py:191，:186-190 导出 `types.experimental.PolymorphicFunction`，GenericFunction 已弃用）。
- 特化产物：`class ConcreteFunction(core.ConcreteFunction, trackable.Trackable)`（concrete_function.py:1019），垃圾回收协程 `ConcreteFunctionGarbageCollector`（:1752）；trace 容器 `FuncGraph(ops.Graph)`（framework/func_graph.py:134）。
- 双壳内容：def_function.py re-export `run_functions_eagerly`/`functions_run_eagerly`（:20-21）、`Function`/`function`（:24-25）、`_tf_function_counter`（:28）；function.py re-export 三个前缀常量（:21-23）、`ConcreteFunction`（:26）、`from_func_graph`/`AtomicFunction`（:27-28）、`TfMethodTarget`（:31），以及**显式标注 QUARANTINED 的回调修改 API**：`FUNC_GRAPH_TRANSFORMS`/`CONCRETE_FUNCTION_CALLBACKS`（function.py:34-37，"TODO(b/244360504): Remove in favor of graph transformation API"）——37 行里有 5 行是隔离区围栏。

**py_function（Python 回调进图）**：`ops/script_ops.py`（1032 行）。公共面孔 `@tf_export("py_function")` 挂在 `def eager_py_func(func=None, inp=None, Tout=None, name=None)`（script_ops.py:469-471）——导出名与函数名不同源。核心设施 `class FuncRegistry`（:174）用 `weakref.WeakValueDictionary` 存注册函数（:186）；注册侧 `_internal_py_func`（:299）发 token（`_py_funcs.insert(func)` :346）并把函数生命周期与图绑定（:349-367，注释援引 GitHub #123269 教训：eager 下若一路挂到进程级单例图，"every py_func ever registered accumulates there and is never freed" :356-358）；`graph._py_funcs_used_in_graph.append(func)`（:371-377）是图侧强引用。装饰器路径 `py_function_decorator`（:449-456）。

## 外部连接

- **对 framework**：trace 每一步都落在 ops.py 三大对象上（第 2 篇）；TensorShape 作为 trace.TraceType（tensor_shape.py:748）是签名缓存键材料。
- **对 pybind 层**：`Context`（context.py:519）经 `pywrap_tfe`（tfe_wrapper.cc:671）进 C++；py_func 蹦床在 script_ops.py:296 `_pywrap_py_func.initialize_py_trampoline(_py_funcs)`——**import 时副作用**。
- **对 keras/distribute**：fit 的 `train_function`（training.py:858-868/:1168）、策略复制都以 `tf.function` 为包装单位；`jit_compile=True`（polymorphic_function.py:1334）把特化交给 XLA。
- **对 AutoGraph/tf.data**：`function` 默认 `autograph=True`（:1333）控制流经 pyct 转图；`from_generator` 与 `map` 的用户函数复用 py_func 蹦床通道。

## 数据流

`@tf.function` 从装饰到执行：装饰期只造 `Function` 实例（polymorphic_function.py:453）存原函数与参数 → 首次调用进 `__call__`（:820）→ 按 TensorSpec 组合查缓存 → miss 则开 FuncGraph（func_graph.py:134）执行原函数（AutoGraph 预处理控制流），张量操作录成图 → 封 `ConcreteFunction`（concrete_function.py:1019）入缓存 → 后续同签名调用直接走图（quick_execute 通道，execute.py:28），异签名再 trace（`reduce_retracing=True` 时放宽 shape 键合并特化，:1335）。py_function 旁路：图里的 PyFunc 算子执行时持 token 找回注册表函数（FuncRegistry :174），在 eager 上下文跑 Python 并回填输出；梯度一次可微（EagerPyFuncGrad 路径，script_ops.py:425-427）。

## 设计决策

- **为什么留 28/37 行壳而不删**：全仓（含下游生态）仍有大量 `from tensorflow.python.eager.function import ConcreteFunction` 式旧 import；壳是重构期的 ABI 缓冲带，`TODO(b/243822285)`（function.py:19）标明收缩意图。QUARANTINED 块（:34-37）更进一步——回调修改 API 被认定危险，单独圈禁等删除。
- **注册副作用模式**：三类。①梯度登记：`class RegisterGradient`（ops.py:1759）装饰器 + `no_gradient`（ops.py:1808，体内 `gradient_registry.register(None, op_type)` :1838，别名 `NoGradient`/`NotDifferentiable` :1842-1843）——各算子模块 import 即注册（array_grad.py 16 处、lookup_grad.py 18 处、io_ops.py 13 处，现场 grep -c）；②蹦床初始化：script_ops.py:296 import 时把 Python 注册表灌进 C++；③不可微标记：dataset_ops.py:99 `ops.NotDifferentiable("ReduceDataset")`。**import 顺序即语义**：注册表是模块级全局，漏 import 一个 grad 模块，对应 op 求梯度时才报 LookupError——延迟爆炸的典型。
- **FuncRegistry 用弱引用 + 图持强引用**（:184-186/:349-367）：函数生死绑定消费它的图，防 lambda 灌注泄漏；#123269 注释（:356-358）是这条设计的水位线。
- **ConcreteFunction 可 GC 协程**（concrete_function.py:1752）：缓存满靠后台协程回收低频特化，而非 LRU 硬驱逐——吞吐与内存的折中。
- **`run_functions_eagerly` 开关**（def_function.py:20）是调试逃生门：一键跳过图化直接 eager 执行，二分定位 trace 引入的 bug。

## 新人提示

1. 找 `tf.function` 实现直接开 `polymorphic_function.py:453`（类）与 `:1330`（装饰器）；def_function.py/function.py 是壳，别在里面加逻辑。
2. "为什么我的函数被 trace 了 N 次"：数签名组合（每档 shape/dtype 一档）；缓解靠 `reduce_retracing=True`（:1335）或 input_signature 钉死。
3. QUARANTINED 的 `FUNC_GRAPH_TRANSFORMS`（function.py:36）别在新代码用——官方已宣布废弃方向。
4. 怀疑 op 不可微先查所在模块的 `NotDifferentiable` 标记（PyFunc 在 script_ops.py:1031、ReduceDataset 在 dataset_ops.py:99），再查 grad 模块是否被 import。
5. py_function 函数体在 eager 跑、外部是图——两侧全局状态不同步是坑；docstring 有一处排版事故（script_ops.py:481 参数名清单粘进了正文）。
6. 调 `Context` 单例行为去 context.py:519；C++ 侧 execute_runtime 本图谱已裁，回原树 `tensorflow/core/common_runtime/`。
