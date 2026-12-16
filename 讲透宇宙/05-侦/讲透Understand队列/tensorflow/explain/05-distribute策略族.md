# 05 · distribute 策略族：两代协议、四型策略与生成代码的集合通信

## 角色定位

`tensorflow/python/distribute/` 是 TF 的分布式执行抽象层：用户写单设备代码，策略族负责"复制到多设备 + 梯度回收"。宪法文件是 `distribute/distribute_lib.py`——**4233 行**（`wc -l` 现场计数），定义两代策略协议与副本上下文；四大策略各立门户：`mirrored_strategy.py`（941 行，同步多卡）、`tpu_strategy.py`（2106 行，TPU 编译执行）、`parameter_server_strategy.py`（693 行，v1 PS）与 `parameter_server_strategy_v2.py`（异步 PS + coordinator）；底层集合通信由 `ops/collective_ops.py`（578 行，手写包装）调**构建期生成**的 `gen_collective_ops` 完成。keras fit 链路（第 3 篇）与自定义训练循环都在这层汇合。

## 内部结构

**两代协议**（distribute_lib.py，行号 `grep -n` 核实）：

- `class StrategyBase(object)`（:1088）——一切策略的根。入口两个：`scope`（:1223，进策略作用域，变量创建被策略接管）与 `run(fn, args=(), kwargs=None, options=None)`（:1557，把 fn 复制到各副本执行）。
- `class Strategy(StrategyBase)`（:2026）——TF2 面貌；`class StrategyV1(StrategyBase)`（:2219）——兼容 TF1。
- 扩展面两代：`StrategyExtendedV2`（:2394，`experimental_distribute_dataset` :1349 / `experimental_run` :1343 挂其上）与 `StrategyExtendedV1(StrategyExtendedV2)`（:3116）。
- 副本侧：`ReplicaContextBase`（:3382）→ `ReplicaContext`（:3670，副本内代码经 `get_replica_context()` 拿到，其 `all_reduce` 是副本内聚合入口）/`ReplicaContextV1`（:3921）。

**四型策略**：

1. **Mirrored（同步数据并行）**：`MirroredStrategy(distribute_lib.Strategy)`（mirrored_strategy.py:200）、`MirroredStrategyV1`（:294）、执行核 `MirroredExtended(distribute_lib.StrategyExtendedV1)`（:310）。梯度回收路径由 `cross_device_ops.py` 的 AllReduce/CopyOne 谱系实现。
2. **TPU**：`TPUStrategyV2(distribute_lib.Strategy)`（tpu_strategy.py:243）、`TPUStrategy`（:668）、`TPUStrategyV1`（:753）、执行核 `TPUExtended`（:855）、副本上下文特化 `_TPUReplicaContext(distribute_lib.ReplicaContext)`（:1953）。TPU 路径向上接 `tpu.py` 的 `replicate`（tpu.py:272）与 `shard`（tpu.py:1294）做编译分片，向下进 dtensor/MLIR 线（图谱 L03-L05）。
3. **ParameterServer v2（异步训练）**：`ParameterServerStrategyV2(distribute_lib.Strategy)`（parameter_server_strategy_v2.py:77）+ `ParameterServerStrategyV2Extended`（:582）；协调器 `ClusterCoordinator`（distribute/coordinator/cluster_coordinator.py:1399）管 worker 生命周期。keras fit 的分叉判据 `_should_use_with_coordinator`（training.py:1117/:1133）即为此设。
4. **ParameterServer v1**：`ParameterServerStrategyV1(distribute_lib.StrategyV1)`（parameter_server_strategy.py:49）+ `Extended`（:160）。

**集合通信生成代码**：`ops/collective_ops.py` 是手写公共包装（`all_reduce` collective_ops.py:19 起），内部逐个转发给 `gen_collective_ops`：`collective_reduce`（:59）、`collective_assign_group_v2`（:88）、`collective_reduce_v2`（:145）、`collective_gather`（:190）/`_v2`（:238）、`collective_bcast_send`（:304）/`_v2`（:339）、`collective_bcast_recv`（:382）。关键事实：**`gen_collective_ops.py` 不在仓里**（`ls` 零命中）——由 BUILD 规则 `tf_gen_op_strict_wrapper_private_py(name = "collective_ops_gen", deps = ["//tensorflow/core:collective_ops_op_lib"])`（ops/BUILD:235-241）从 C++ 算子库构建期生成；手写层 `py_library(name = "collective_ops", deps = [":collective_ops_gen"])`（ops/BUILD:1016-1021）再包语义参数（merge_op/final_op/subdiv_offsets/timeout，collective_ops.py:23-27）。副本侧文档示例在 `distribute/collective_util.py`（:39/:55/:71 展示 `get_replica_context().all_reduce`）。

## 外部连接

- **对 keras**：`Model.fit` 全程在 `distribute_strategy.scope()`（training.py:555）内；PS 分叉建 ClusterCoordinator（training.py:1133-1134）。
- **对 framework**：策略 scope 改写变量创建路径（MirroredVariable 等分布在 `distribute/values.py`），最终仍是 ops.py 三大对象（第 2 篇）承载执行图。
- **对 tf.data**：`experimental_distribute_dataset`（distribute_lib.py:1349）把第 4 篇的 Dataset 复制成分副本迭代器。
- **对编译器栈**：TPU 策略经 tpu.py:272/:1294 进 XLA/dtensor 编译线——策略族是 Python 侧与 L03-L05 C++ 纵深间的合法通道。
- **对 checkpoint**：分布式变量状态经 trackable 体系（第 2 篇）序列化。

## 数据流

一次 `strategy.run(train_step, args=(data,))`：fn 与 data 进入策略 → strategy 把 fn 用 `tf.function` 包裹并按副本数复制（Mirrored：每设备一份；TPU：编译进单一 TPU 程序经 replicate/shard 分片；PS：交给 worker 侧 `ClusterCoordinator.schedule`）→ 各副本在 `ReplicaContext`（distribute_lib.py:3670）内执行，梯度经 `all_reduce`（collective_ops.py:19 → `gen_collective_ops.collective_reduce_v2` :145）或 TPU 专用通道聚合 → 聚合结果回主设备更新 MirroredVariable。keras fit 的形态略异：`train_function(iterator)`（training.py:1190）把整个 step 包进单一 `tf.function`，策略复制发生在 tracing 期——这就是 fit 首步慢（编译+复制）后续快的原因。scope（:1223）语义：进入时设置设备放置器与变量创建策略，离开恢复；keras 的 `with self.distribute_strategy.scope():`（training.py:555）保证权重按策略形态（镜像/分片）创建。

## 设计决策

- **两代协议共存**：`StrategyBase`（:1088）抽出公共面、`Strategy`/`StrategyV1`（:2026/:2219）分别挂 TF2/TF1 语义，Extended 两级（:2394/:3116）把"实验性"与"稳定"扩展面分层——v1 策略变体无法删除，只能以继承树冻结历史。
- **PS 走 coordinator 而非 run 复制**：异步训练没有全局 barrier，`_should_use_with_coordinator`（training.py:1117）分叉后 fit 把执行交给 `ClusterCoordinator.schedule`——策略族里"复制执行"与"调度执行"两条数据流并存是同步/异步范式的直接映射。
- **collective_ops 双层结构**：生成层（gen_collective_ops）保证与 C++ 算子注册表零漂移，手写层（collective_ops.py）提供 merge_op/final_op 等 Python 友好参数并做组管理（`collective_assign_group_v2` :88）——改集合通信语义要动 C++ 注册表+重新生成，Python 层只加糖。
- **TPUStrategy 三代并存**（:243/:668/:753）反映硬件代际与 API 演进叠加，读代码先确认 import 的是哪一代。
- **为什么 4233 行单文件**：协议层（基类+两代策略+两级扩展+三级副本上下文）是强耦合闭包，拆文件收益被循环依赖风险抵消——与 ops.py（第 2 篇）同款取舍。

## 新人提示

1. 读策略族先背四锚：StrategyBase :1088 / Strategy :2026 / run :1557 / ReplicaContext :3670，其余按继承树定位。
2. `strategy.scope()` 须包住模型构建与编译（keras 已代劳，training.py:555），自定义循环漏 scope 会得到普通变量而非镜像变量。
3. grep `gen_collective_ops` 想找实现会 扑空——它是构建期生成物，源在 `tensorflow/core` 的 op 注册（本图谱已裁，回原树）。
4. PS 训练调试入口是 ClusterCoordinator（cluster_coordinator.py:1399）与 training.py:1117 分叉，不是 strategy.run。
5. 选策略快速判据：单机多卡 Mirrored、TPU 用 TPUStrategyV2（:243）、多机异步 PS v2（parameter_server_strategy_v2.py:77）、多机同步看 MultiWorker/collective_all_reduce 系。
6. `combinations.py` 是策略×版本测试矩阵设施，写跨策略测试先读它。
