# 12 可视化双前端与测试夹具基建（图谱层 15+16，42 文件）

## 1. 角色定位

图谱最顶层的「眼睛」与「质检线」。**visualization** 是同构双前端：Plotly 端（`optuna/visualization/`，交互式 HTML 图）＋Matplotlib 端（`optuna/visualization/matplotlib/`，静态出版图），两端各 12 个同名 `plot_*` 函数、文件名双端 13 组全撞（`_contour.py`／`_slice.py`……grep 必带 `matplotlib/` 前缀）。**testing** 不是 tests/（tests 未入图），而是随包发布的**可复用夹具库** `optuna.testing`——三个 `pytest_*` 基类套件让任何新存储/采样器/重要性评估器都能跑同一套合规断言，是本仓「协议即契约」的执行机关。

## 2. 内部结构

### 2.1 Plotly 端（17 文件）

- **导出**（`optuna/visualization/__init__.py:17-32`）：`__all__` 14 名——`is_available`＋12 个 `plot_*`＋`matplotlib` 子包。全部从各 `_*.py` 直连（如 `plot_contour` 在 `optuna/visualization/__init__.py:2`）。
- **依赖闸**（`optuna/visualization/_plotly_imports.py`）：`try_import()` 上下文里 import plotly（`optuna/visualization/_plotly_imports.py:6-12`），版本低于 4.0.0 直接 raise `ImportError`（`optuna/visualization/_plotly_imports.py:14-21`）；`_utils.py` 的 `is_available`（`optuna/visualization/_utils.py:26`）只转发 `_imports.is_successful()`（`optuna/visualization/_utils.py:40`），色标 `COLOR_SCALE` 仅在可用时绑定（`optuna/visualization/_utils.py:43-46`）。
- **12 个 plot 入口**（真实行号）：`plot_contour`（`optuna/visualization/_contour.py:70`）、`plot_edf`（`optuna/visualization/_edf.py:42`）、`plot_hypervolume_history`（`optuna/visualization/_hypervolume_history.py:34`）、`plot_intermediate_values`（`optuna/visualization/_intermediate_values.py:59`）、`plot_optimization_history`（`optuna/visualization/_optimization_history.py:174`）、`plot_parallel_coordinate`（`optuna/visualization/_parallel_coordinate.py:67`）、`plot_param_importances`（`optuna/visualization/_param_importances.py:118`）、`plot_pareto_front`（`optuna/visualization/_pareto_front.py:40`）、`plot_rank`（`optuna/visualization/_rank.py:70`）、`plot_slice`（`optuna/visualization/_slice.py:148`）、`plot_terminator_improvement`（`optuna/visualization/_terminator_improvement.py:42`）、`plot_timeline`（`optuna/visualization/_timeline.py:36`）。每个文件先造 NamedTuple 信息载体（如 `_AxisInfo` 在 `optuna/visualization/_contour.py:42`、`_ValuesInfo` 在 `optuna/visualization/_optimization_history.py:37`），`plot_*` 只做「取数→装 info→渲染」。

### 2.2 Matplotlib 端（13 文件）

`optuna/visualization/matplotlib/__init__.py:16-30` 的 `__all__` 与 Plotly 端 12 个 `plot_*` 一一同名；版本闸在 `optuna/visualization/matplotlib/_matplotlib_imports.py:23-30`（<3.0.0 抛 `ImportError`，注释自承精确版本未定），`is_available` 在 `optuna/visualization/matplotlib/_utils.py:20`。**最有料的是 `_interpolate_zmap`**（`optuna/visualization/matplotlib/_contour.py:326`）：Matplotlib 没有 Plotly 的网格插值，这里逐行复刻 plotly.js 的 `interp2d.js`（注释直引其源码 URL，`optuna/visualization/matplotlib/_contour.py:327-330`），用稀疏泊松/拉普拉斯离散方程解插值，`scipy.sparse.linalg.spsolve` 落在 `optuna/visualization/matplotlib/_contour.py:365`——为保两端视觉一致而内置一段数值 PDE 求解器。

### 2.3 testing 夹具库（12 文件，`optuna/testing/__init__.py` 是 0 字节空文件）

- **存储合规套件**：`STORAGE_MODES` 7 种模式（`optuna/testing/storages.py:34-42`：inmemory/sqlite/cached_sqlite/journal/journal_redis/grpc_rdb/grpc_journal_file——三代存储全覆盖），心跳子集 2 种（`optuna/testing/storages.py:45-48`）；`StorageSupplier`（`optuna/testing/storages.py:82`）上下文管理器按模式造后端，端口竞争用 `_lock_to_search_for_free_port`（`optuna/testing/storages.py:54`）＋`_find_free_port`（`optuna/testing/storages.py:199`）；`StorageTestCase`（`optuna/testing/pytest_storages.py:37`）含 **46 个 `test_` 方法**（现数），fixture 入口 `storage`（`optuna/testing/pytest_storages.py:33`），浮点比较工具 `is_equal_floats`（`optuna/testing/pytest_storages.py:973`）。
- **采样器合规套件**：`parametrize_suggest_method`（`optuna/testing/pytest_samplers.py:31`）把 suggest 全家参数化；基类 `_BaseSamplerTestCase`（`optuna/testing/pytest_samplers.py:81`）派生 Basic（`optuna/testing/pytest_samplers.py:87`）／Relative（`optuna/testing/pytest_samplers.py:354`）／MultiObjective（`optuna/testing/pytest_samplers.py:499`）／SingleOnly（`optuna/testing/pytest_samplers.py:548`）四个视角，共 17 个 `test_` 方法；样本夹具 `FixedSampler`（`optuna/testing/pytest_samplers.py:50`）。
- **重要性合规套件**：`_BaseImportanceEvaluatorTestCase`（`optuna/testing/pytest_importance.py:56`）派生 Basic／Conditional（`optuna/testing/pytest_importance.py:221`）／NonConditional（`optuna/testing/pytest_importance.py:262`）／MultiObjective（`optuna/testing/pytest_importance.py:351`），共 13 个 `test_` 方法，study 造数 `_get_study`（`optuna/testing/pytest_importance.py:42`）。
- **小件**：`_create_frozen_trial`（`optuna/testing/trials.py:17`）、`DeterministicSampler`（`optuna/testing/samplers.py:13`）、`DeterministicPruner`（`optuna/testing/pruners.py:6`）、`fail_objective`（`optuna/testing/objectives.py:5-6`）／`pruned_objective`（`optuna/testing/objectives.py:9`）、`NamedTemporaryFilePool`（`optuna/testing/tempfile_pool.py:26`，用后即删的临时文件池）、`_TestableThread`（`optuna/testing/threading.py:12`）、`prepare_study_with_trials`（`optuna/testing/visualization.py:12`，给可视化测试造带可复现种子的 study）。

## 3. 外部连接

可视化取数全部走公开读接口：`plot_param_importances` 调 `optuna/importance/__init__.py:27` 的 `get_param_importances`（调用点 `optuna/visualization/_param_importances.py:59`）；`plot_pareto_front`／`plot_hypervolume_history` 依赖层 3／层 4 的多目标与超体积内核（非支配排序与 `optuna/_hypervolume/`）；`plot_terminator_improvement` 是弃用 terminator 线的可视化余脉（`optuna/visualization/_terminator_improvement.py:42`）。plotly 与 matplotlib 都是 optional 依赖（`pyproject.toml` 的 optional/visualization 组），import 失败不阻断包加载。testing 套件被仓外生态直接消费：第三方存储/采样器实现者继承 `StorageTestCase`／`_BaseSamplerTestCase` 即可宣称「与 Optuna 合规」——`optuna.testing` 随包发布（非 tests/ 目录），下游 pip 装完即得。

## 4. 数据流

一张图的诞生（以 contour 为例）：`plot_contour(study, params)`（`optuna/visualization/_contour.py:70`）→ 取完成 trial 的参数-目标对 → 装进 `_AxisInfo`（`optuna/visualization/_contour.py:42`）等 NamedTuple → Plotly 端走 `go.Contour` 渲染（graph_objects 经 `optuna/visualization/_plotly_imports.py:9-12` 惰性可用）；Matplotlib 端 `plot_contour`（`optuna/visualization/matplotlib/_contour.py:39`）→ `_get_contour_plot`（`optuna/visualization/matplotlib/_contour.py:81`）→ 网格稀疏时 `_interpolate_zmap`（`optuna/visualization/matplotlib/_contour.py:326`）解离散方程补全 z 图 → `Axes` 返回。合规套件的流：测试类继承基类 → fixture 按 `STORAGE_MODES` 参数化逐模式造后端（`optuna/testing/storages.py:34-42`）→ 46 断言逐条跑 → 新后端过全部模式才算实现完整。

## 5. 设计决策

1. **双前端同构、文件级镜像**：两端 `__all__` 逐名对齐（`optuna/visualization/__init__.py:17-32` vs `optuna/visualization/matplotlib/__init__.py:16-30`），代价是 13 组同名文件的 grep 噩梦，收益是文档与用户代码可无缝切换后端。
2. **为视觉对等内置 PDE**：`_interpolate_zmap`（`optuna/visualization/matplotlib/_contour.py:326-365`）花 ~40 行复刻 plotly.js 插值——一致性优先于实现简洁的典型样本。
3. **合规套件即公共契约**：46＋17＋13 个 `test_` 方法（`optuna/testing/pytest_storages.py:37`／`optuna/testing/pytest_samplers.py:81`／`optuna/testing/pytest_importance.py:56`）把「实现正确」定义为可继承的断言集，比文档规格更强——新采样器漏一个钩子立刻红。
4. **依赖闸在 import 期**：两端版本闸（`optuna/visualization/_plotly_imports.py:14-21`、`optuna/visualization/matplotlib/_matplotlib_imports.py:23-30`）都在 `try_import()` 内直接抛错而非静默降级——装了错版本宁可炸也别画出怪图。
5. **`prepare_study_with_trials` 钉种子**（`optuna/testing/visualization.py:12`）：可视化回归测试依赖确定性数据，种子钉死让图像 diff 可行。

## 6. 新人提示

- **同名文件雷区**：引用双端必带 `matplotlib/` 前缀（如 `optuna/visualization/_contour.py:70` vs `optuna/visualization/matplotlib/_contour.py:39`），13 组全撞；`_utils.py` 与 `__init__.py` 也在其中。
- plotly 版本闸是 4.0.0（`optuna/visualization/_plotly_imports.py:14`）、matplotlib 是 3.0.0（`optuna/visualization/matplotlib/_matplotlib_imports.py:23`），且后者注释自承版本未经精确校准——遇到边缘版本怪异行为先查这里。
- 写第三方存储后端：继承 `StorageTestCase`（`optuna/testing/pytest_storages.py:37`）并把你的模式加进 `STORAGE_MODES`（`optuna/testing/storages.py:34`），46 用例全绿即合规；gRPC 模式还占了两个坑位（`grpc_rdb`／`grpc_journal_file`）。
- `optuna/testing/__init__.py` 是 0 字节空文件（同 `optuna/_gp/__init__.py`），子模块逐个 import。
- `plot_terminator_improvement` 属弃用线（terminator v6.0.0 移除），新代码别基于它建监控面板。
- Matplotlib 端 `is_available`（`optuna/visualization/matplotlib/_utils.py:20`）与 Plotly 端 `is_available`（`optuna/visualization/_utils.py:26`）同名不同库——检查依赖时别只调一个。
