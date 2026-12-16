# 04 · tf.data 管线：42 处 lazy_loader 炸环修复、DatasetV2 与 UnaryDataset 族

## 角色定位

`tensorflow/python/data/` 是输入管线子系统：从内存/文件/生成器造出数据集，再经链式变换（map/batch/shuffle/prefetch…）喂给训练循环。基座是 `data/ops/dataset_ops.py`——**5315 行**（`wc -l` 现场计数），承载 `DatasetV2`/`DatasetV1` 两代基类、约 40 个链式变换方法（类体内小写 `def` 共 49 个，现场计数，含属性方法）与 tf.data 最著名的工程奇观：**42 处** "Loaded lazily due to a circular dependency" 注释（`grep -c` 现场计数）。它同时是"变换算子文件反过来 import 基类"的循环依赖震中，全文件用 `lazy_loader.LazyLoader`（tensorflow/python/util/lazy_loader.py，224 行）把 import 推迟到首次属性访问。

## 内部结构

**两代基类**：

- `class DatasetV2(collections_abc.Iterable, tracking_base.Trackable, composite_tensor.CompositeTensor, data_types.DatasetV2, metaclass=abc.ABCMeta)`（dataset_ops.py:137-142）——同时是可迭代对象、可 checkpoint 对象、可嵌套复合张量（能当 `tf.function` 输入签名用）。
- `class DatasetV1(DatasetV2, data_types.DatasetV1)`（dataset_ops.py:3739）+ 适配器 `DatasetV1Adapter`（dataset_ops.py:4298）——v1 面孔薄包装。

**变换方法层**（行号 `grep -n` 核实）：`zip` :1027、`concatenate` :1098、`prefetch` :1250、`repeat` :1362、`shuffle` :1429、`cache` :1538、`take` :1596、`skip` :1621、`shard` :1646、`batch` :1879、`padded_batch` :1944、`map` :2188、`flat_map` :2377、`interleave` :2445、`filter` :2563、`window` :2620、`reduce` :2773。V1 侧逐个镜像包装（如 `take` :4091、`skip` :4095、`prefetch` :4062）。

**变换算子文件族**：`data/ops/` 下 50 个条目，几乎每个变换一个 `*_op.py`（batch_op/shuffle_op/prefetch_op/take_op/skip_op/map_op…）。基类方法体本身也遵守 lazy 模式——`take` 的实现是**函数体内延迟 import**：`from tensorflow.python.data.ops import take_op` 后 `return take_op._take(self, count, name=name)`（dataset_ops.py:1614-1618，注释同样声明环向 dataset_ops → take_op → dataset_ops）。

**UnaryDataset 族**：`class UnaryDataset(DatasetV2)`（dataset_ops.py:4544）是"单输入变换"的基型（map/take/skip/shuffle 全是它的子类），`UnaryUnchangedStructureDataset(UnaryDataset)`（dataset_ops.py:4555）再特化"输出结构与输入同形"的变换（如 cache）。读取器在 `data/ops/readers.py`（726 行）：`_TextLineDataset`（:132）、`TextLineDatasetV2(DatasetSource)`（:176）、`TextLineDatasetV1(DatasetV1Adapter)`（:261）、`_TFRecordDataset`（:285）、`ParallelInterleaveDataset(UnaryDataset)`（:325）、`TFRecordDatasetV2`（:391）——文本/TFRecord/并行 interleave 三族读取器同样走 V2/V1 成对模式。

**模块头部炸环现场**（dataset_ops.py:86-96）：`TODO(b/240947712): Clean up the circular dependencies.`（:86）之下一连串声明式 lazy 绑定，如 `prefetch_op = lazy_loader.LazyLoader("prefetch_op", globals(), "tensorflow.python.data.ops.prefetch_op")`（:89-91，注释标明环 dataset_ops → prefetch_op → dataset_ops）、`shuffle_op` 同款（:94-96）。文件里 42 处该注释覆盖所有反向被引模块；另有常量面：`ops.NotDifferentiable("ReduceDataset")`（:99，梯度注册副作用，见第 6 篇语义）、`AUTOTUNE = -1`（:102）。

## 外部连接

- **对 framework**：每个变换最终生成 `gen_dataset_ops.*` 算子节点挂上 `Graph`/FuncGraph（第 2 篇三大对象）；`DatasetSpec` 参与签名特化。
- **对 keras**：`Model.fit` 的 `data_adapter.get_data_handler`（training.py:1140）内部把 numpy/张量/dataset 统一成迭代协议——`tf.data.Dataset` 是其中一等公民输入。
- **对 distribute**：`strategy.experimental_distribute_dataset`（distribute_lib.py:1349）把 Dataset 复制成每副本迭代器；tf.data 的服务化（`data/experimental/ops/`，含 distributed 数据服务）供 PS 训练取数。
- **对 AutoGraph**：`dataset.map(f)` 里的 Python f 会经 tf_function 包装；`from_generator` 走 py_func 蹦床（第 6 篇的 script_ops 通道）。
- **坑：docstring 张冠李戴两例**（模块头即误导）：`take_op.py:15` 写的是 `"""The implementation of `tf.data.Dataset.skip`."""`——take_op 实现的是 take；`directed_interleave_op.py:15` 写 `tf.data.Dataset.shuffle`，而该文件实现的是 directed interleave（连公共 API 都不是）；对照 `skip_op.py:15` 才是唯一写对的模块头。按 docstring 找实现会走错门。

## 数据流

一次 `ds = tf.data.Dataset.range(10).shuffle(8).map(f).batch(3).prefetch(1)` 的装配流：`range` 造 SourceDataset → 每个 `.method` 调用触发对应 `*_op.py` 模块的函数级 lazy import → 返回新的 `UnaryDataset` 子类实例，把 `self`（上游数据集）存为 input_dataset，同时在当前图里生成一个 `gen_dataset_ops` 算子节点（节点间以 variant tensor 相连）→ 装配期只是建图，**不取数**。迭代期 `for batch in ds` 经 `AsDatasetIterator` 走 C++ `Iterator::GetNext`，C++ 侧按算子图驱动多线程预取（prefetch 的 buffer 深度即 `buffer_size`，AUTOTUNE=-1 交由运行时自调）。checkpoint 路径上 DatasetV2 作为 Trackable（:139）把迭代器状态一并入存档。`take`/`skip` 的语义分界就是两个薄算子：`take_op._take`（dataset_ops.py:1618 引用）与 skip_op 对应物，各挂 count 参数。

## 设计决策

- **为什么容忍 42 处 lazy_loader 而不重构**：环的根源是"基类方法需要构造子类实例、子类模块又需要基类类型注解"的双向需求。Python 无前向声明，LazyLoader 把 import 推迟到首次属性访问是标准解；TODO(b/240947712)（:86）挂了多年说明拆环收益不抵风险——每次新增变换照抄模式（模块级 LazyLoader + 方法体内 import）即可安全入环。
- **为什么每个变换一个文件**：`*_op.py` 粒度让 BUILD 依赖成为 DAG（变换文件 import 基类、基类 lazy 引用变换文件），编译增量小；代价是"一个变换的实现分散在 dataset_ops.py 方法签名 + *_op.py 实体 + gen_* 生成代码"三处。
- **为什么 V1/V2 成对**：TF1 面孔（make_one_shot_iterator 等）不能删，`DatasetV1(DatasetV2, data_types.DatasetV1)`（:3739）以多重继承+Adapter（:4298）保旧 API；与方法层成对镜像（:4062/:4091/:4095）一致。
- **为什么 DatasetV2 同时是 CompositeTensor**（:140）：让"数据集"能出现在 `tf.function(input_signature=[tf.data.DatasetSpec(...)])` 里，迭代器作为图输入传递——一个类型设计同时满足了 checkpoint 与签名两个上层需求。
- **UnaryDataset（:4544）分型**：按输入元数给变换分基型（Unary/Binary/…），输出结构是否变（:4555）再分一层，让结构传播（element_spec 推断）有统一的类层着陆点。

## 新人提示

1. 新增链式变换的 checklist：建 `*_op.py` → 基类方法内**函数级** import（照抄 take :1614-1618）→ 如被别处反向引用再加模块级 LazyLoader（照抄 :89-96）——三选一漏掉就炸环。
2. 找变换实现别信模块 docstring（take_op 写 skip、directed_interleave 写 shuffle）；以 `grep -n "def xxx" data/ops/*.py` 的真身为准。
3. `AUTOTUNE = -1`（:102）是哨兵值不是魔法常量，C++ 侧按负数触发自动调优。
4. 看迭代器行为去 `iterator_ops.py`/`optional_ops.py`；读 C++ 算子实现回 `tensorflow/core/`（本图谱已裁）。
5. 调"shuffle 后每次结果不同"类问题时记住装配期/迭代期分离：所有 `.method` 都不立即执行，随机性只发生在迭代期。
