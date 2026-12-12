# 02 Study/Trial 编排、搜索空间与超体积内核（图谱层 3＋层 4，23 文件）

## 1. 角色定位

这是用户侧的核心层：`Study`（`optuna/study/study.py:67`）是一个优化任务的化身，持有 sampler＋storage 并暴露 `optimize`／`ask`／`tell`／`trials_dataframe` 全部用户动词；`Trial`（`optuna/trial/_trial.py`）是单次试验的运行时句柄，`FrozenTrial`（`optuna/trial/_frozen.py:37`）是其不可变快照，贯穿存储与可视化。两个无状态内核库为多目标服务：`optuna/search_space/` 从已完成 trial 反推搜索空间（define-by-run 的空间是跑出来的，不是声明的），`optuna/_hypervolume/` 提供超体积与子集选择指标。

## 2. 内部结构

**Study 侧**（`optuna/study/`，16 文件里占 10）：门面 `optuna/study/__init__.py` 汇出 `create_study`／`load_study` 等；`Study` 的关键方法——`optimize`（`optuna/study/study.py:401`）、`ask`（`optuna/study/study.py:515`）、`tell`（`optuna/study/study.py:601`）、`trials_dataframe`（`optuna/study/study.py:738`，落到 `optuna/study/_dataframe.py:101` 的 `_trials_dataframe`）、`enqueue_trial`（`optuna/study/study.py:843`）、`best_trial`（`optuna/study/study.py:140`）与多目标的 `best_trials`（`optuna/study/study.py:171`）。配套值对象：`StudyDirection`（`optuna/study/_study_direction.py:4`）、`StudySummary`（`optuna/study/_study_summary.py:19`）、`FrozenStudy`（`optuna/study/_frozen.py:18`）。主循环 `optuna/study/_optimize.py`（286 行）与 tell 实现 `optuna/study/_tell.py:80` 的 `_tell_with_warning` 各自独立成文件。

**Trial 侧**（`optuna/trial/`，6 文件）：协议基类 `BaseTrial`（`optuna/trial/_base.py:26` 起 `suggest_float`、`optuna/trial/_base.py:91` `report`、`optuna/trial/_base.py:95` `should_prune`、`optuna/trial/_base.py:127` `constraints` 属性与 `optuna/trial/_base.py:131` `set_constraint`）；运行时 `Trial`（`optuna/trial/_trial.py`，797 行）；不可变 `FrozenTrial` 与工厂 `create_trial`（`optuna/trial/_frozen.py:519`）；回放用的 `FixedTrial`；五态枚举 `TrialState`（`optuna/trial/_state.py:21-27`：RUNNING/COMPLETE/PRUNED/FAIL/WAITING）。

**两内核**：`IntersectionSearchSpace`（`optuna/search_space/intersection.py:58`，函数版 `intersection_search_space` 在 `optuna/search_space/intersection.py:120`）取全部 trial 参数空间的交集；`_GroupDecomposedSearchSpace`（`optuna/search_space/group_decomposed.py:40`）按参数共现分组。`optuna/_hypervolume/` 三件——WFG 精确超体积（`optuna/_hypervolume/wfg.py`）、HSSP 贪心子集选择（`optuna/_hypervolume/hssp.py`，`:151` 自述 1-1/e 近似）、盒分解（`optuna/_hypervolume/box_decomposition.py`）。

## 3. 外部连接

`Study` 是全仓最大枢纽（`optuna/study/study.py:67`）：向内调 `BaseSampler`（图谱层 8-11）与 `BaseStorage`（层 5-7），向外被 `optuna/cli.py` 的 ask/tell、`optuna/importance/`（层 13）、`optuna/visualization/`（层 15）和 19 个 integration 垫片（层 14）消费。`FrozenTrial` 是数据交换货币——存储返回它、重要性评估吃它、可视化读它。超体积内核被 TPE 的 HSSP 缓存（`optuna/samplers/_tpe/sampler.py:870-881`）、NSGA-III 参考点选择与 `optuna/visualization/_hypervolume_history.py` 共用。搜索空间推断被全部 relative 采样器（TPE 多变量、GP、NSGA）在 `infer_relative_search_space` 阶段调用。

## 4. 数据流

`optimize(n_trials=100)` 一次循环：入口 `_optimize` 校验 `catch` 是元组并拦截嵌套调用（`optuna/study/_optimize.py:50-56`）→ 每个 trial 创建 RUNNING 状态 → 目标函数内 `trial.suggest_*` 经 `_suggest`（`optuna/trial/_trial.py:602`）五路分派：固定值直取、relative 空间内走 `sample_relative`、否则 `sample_independent` → `trial.report` 写中间值（同一 step 仅首次生效，`optuna/trial/_trial.py:503-507`）→ `should_prune` 查剪枝器 → 返回值写回存储，失败试次打两条警告（`optuna/study/_optimize.py:278-286`）。并行路径 `n_jobs=-1` 映射 `os.cpu_count() or 1`（`optuna/study/_optimize.py:82`），子任务带 `reseed_sampler_rng=True`（`optuna/study/_optimize.py:117`）防多进程共享随机态。多目标收尾：`_fast_non_domination_rank` 带 penalty 时先排可行集、不可行集从可行最高 rank+1 起按 penalty 排（`optuna/study/_multi_objective.py:85-111`，`n_below` 只保证前若干名次准确）；约束值从 system_attrs 读出时兼容旧整体列表与新 `constraints:` 逐键前缀（`optuna/study/_constrained_optimization.py:38-55`，同名冲突以新盖旧并告警）。

## 5. 设计决策

1. **真身在 `study.py` 而非 `_study.py`**：公共对象文件不带下划线，`_optimize.py` 等实现细节才带——本仓「公共/内部」以文件名显式分层。
2. **ask/tell 与 optimize 双轨**：`optuna/study/_tell.py:80` 的 `_tell_with_warning` 容忍值校验失败并转告警，服务异步场景；心跳存储不在 optimize 循环里用 `ask` 会警告（`optuna/study/study.py:579-580`），因为心跳线程靠 optimize 的循环上下文判活。
3. **FixedTrial 语义极简**：`should_prune` 恒返回 `False`（`optuna/trial/_fixed.py:132-133`）——回放历史参数时无中间值可剪。越界固定参数只告警仍采用（`optuna/trial/_trial.py:641-646`），宽容用户手工 enqueue 的手抖。
4. **3 维超体积走专用路**：`optuna/_hypervolume/wfg.py:169-175` 对 3 维用 O(N²) `_compute_3d`，注释明言通用路 `_compute_nd` 是 Ω(N³)——但 `optuna/_hypervolume/wfg.py:116` 的 docstring 写「3 维起用 WFG」与实现不符，读文档要小心（`optuna/_hypervolume/wfg.py:136-137` 的 `assume_pareto` 说明同样写反）。
5. **超体积目标数警戒线**：`optuna/_hypervolume/box_decomposition.py:151-155` 对目标数 >4 直接告警建议换采样器——盒分解复杂度是硬约束。
6. **状态枚举的显示细节**：`optuna/trial/_state.py:27` 显式 `__str__ = enum.Enum.__str__`，保证日志打印 `COMPLETE` 而非 `1`。

## 6. 新人提示

- `enqueue_trial` 的 `params` 非 dict 抛 TypeError（`optuna/study/study.py:894`）；`skip_if_exists` 判重走 `np.isclose(..., atol=0.0, equal_nan=True)`（`optuna/study/study.py:1114`）——NaN 参数值也会被判等。
- `intersection_search_space` 默认不含 PRUNED trial（`optuna/search_space/intersection.py:120` 的 `include_pruned=False`），动态搜索空间研究要先想清楚口径。
- 改 `optuna/study/_optimize.py` 前先看 `optuna/study/_optimize.py:117` 的 reseed 语义——并行 workers 各自重播种，复现实验要分别固定种子。
- `optuna/trial/_frozen.py` 与 `optuna/study/_frozen.py` 是两个同名文件（前者 FrozenTrial、后者 FrozenStudy），grep 时务必带目录前缀。
- 多目标调试从 `optuna/study/_multi_objective.py:85-111` 的约束版排序读起，再进 `optuna/_hypervolume/hssp.py:79-95` 的贪心子集选择（≤3 维增量、更高维减量容斥）。
