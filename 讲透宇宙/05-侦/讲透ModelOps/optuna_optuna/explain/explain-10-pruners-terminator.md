# 10 剪枝器家族与自动终止器（图谱层 12，18 文件）

## 1. 角色定位

两条「提前止损」线：**pruners** 在 trial 内部按中间值砍掉没前途的试验（early stopping），**terminator** 在 study 层面判断「优化已榨干、该停了」（automatic termination）。剪枝协议极简——`BasePruner`（`optuna/pruners/_base.py:11`，全文件仅 33 行）只有抽象方法 `prune(study, trial) -> bool`（`optuna/pruners/_base.py:14-15`），docstring 明言用户不直调此方法，而是经 `Trial.report`／`Trial.should_prune`（`optuna/pruners/_base.py:18-20`）。9 个剪枝器全部从 `optuna/pruners/__init__.py:19-29` 的 `__all__` 导出。终止器实现 Makarova et al. 的自动终止论文（`optuna/terminator/terminator.py:40-43` 引 PMLR v188）：统计误差（如交叉验证误差）超过剩余优化空间时停。**关键现状**：`optuna.terminator` 整模块自 v4.9.0 弃用、v6.0.0 移除——弃用模板与告警点分别在 `optuna/terminator/terminator.py:18-22` 与 `optuna/terminator/terminator.py:114`、`optuna/terminator/callback.py:77`、`optuna/terminator/erroreval.py:113` 三处实例化期触发。

## 2. 内部结构

- **统计分位族**：`PercentilePruner`（`optuna/pruners/_percentile.py:79`，218 行）按同 step 中间值的分位数剪枝，构造器 `percentile / n_startup_trials=5 / n_warmup_steps=0 / interval_steps=1 / n_min_trials=1`（`optuna/pruners/_percentile.py:146-153`，百分数范围校验 `:155-158`）；`MedianPruner`（`optuna/pruners/_median.py:4`，87 行整）就是它的薄壳——`super().__init__(50.0, ...)`（`optuna/pruners/_median.py:85-86`）。
- **资源晋升族**：`SuccessiveHalvingPruner`（`optuna/pruners/_successive_halving.py:15`，269 行）构造器 `min_resource="auto" / reduction_factor=4 / min_early_stopping_rate=0 / bootstrap_count=0`（`optuna/pruners/_successive_halving.py:117-123`）；bootstrap 期（竞争者数 ≤ bootstrap_count）直接返回 True 剪掉防过早晋升（`optuna/pruners/_successive_halving.py:205-206`）；因 Optuna 不支持暂停/恢复，每个 rung 只晋升最优的 1/η（`optuna/pruners/_successive_halving.py:228-229`）；`min_resource="auto"` 取 `max(last_step)//100` 下限 1（`optuna/pruners/_successive_halving.py:258-264`）。`HyperbandPruner`（`optuna/pruners/_hyperband.py:21`，326 行）造 `min_resource=1 / max_resource="auto" / reduction_factor=3`（`optuna/pruners/_hyperband.py:148-153`），内部持一组 `SuccessiveHalvingPruner` 分 bracket（`optuna/pruners/_hyperband.py:158`），bracket 数 `floor(log_η(max/min)) + 1`；trial 归属用 `crc32(f"{study_name}_{trial.number}")` 确定性分配（`optuna/pruners/_hyperband.py:255-262`）；`_BracketStudy` 子类化 `Study` 并以 `__getattribute__` 锁死 16 个白名单属性（`optuna/pruners/_hyperband.py:293-294` 起，白名单机制在 `optuna/pruners/_hyperband.py:273-324` 区段）。
- **阈值与检验族**：`ThresholdPruner`（`optuna/pruners/_threshold.py:29`，143 行）按上下界剪，步进检查复用 `_is_first_in_interval_step`（定义在 `optuna/pruners/_percentile.py:61`，调用点 `optuna/pruners/_threshold.py:128-131`）；`WilcoxonPruner`（`optuna/pruners/_wilcoxon.py:27`，230 行）做秩和检验——`n_startup_steps` 允许 ≥0 但实际按 `max(2, n_startup_steps)` 兜底（`optuna/pruners/_wilcoxon.py:204`），全零差值用 `zsplit` 模式（`optuna/pruners/_wilcoxon.py:219-220`），还有安全阀：p 值达标但当前均值并非历史最优时返回 False 不剪（`optuna/pruners/_wilcoxon.py:222-227`）。
- **包装器**：`PatientPruner`（`optuna/pruners/_patient.py:17`）给任意被包剪枝器加耐心期——`wrapped_pruner / patience / min_delta=0.0`（`optuna/pruners/_patient.py:82-89`），无 step 报告时恒不剪（`optuna/pruners/_patient.py:96-98`）；`NopPruner`（`optuna/pruners/_nop.py:13`）恒 False。
- **终止器**（`optuna/terminator/`，`__all__` 12 名在 `optuna/terminator/__init__.py:15-27`）：`Terminator`（`optuna/terminator/terminator.py:33`，145 行）双评估器——改进度 `RegretBoundEvaluator`＋统计误差 `CrossValidationErrorEvaluator`，`min_n_trials=20` 才开始考虑终止（`optuna/terminator/terminator.py:46-54`）；接入 optimize 循环靠 `TerminatorCallback`（`optuna/terminator/callback.py:26`）。
- **误差评估器**：`BaseErrorEvaluator`（`optuna/terminator/erroreval.py:29`）、`CrossValidationErrorEvaluator`（`optuna/terminator/erroreval.py:42`，配工具 `report_cross_validation_scores` 在 `optuna/terminator/erroreval.py:99`）、`StaticErrorEvaluator`（`optuna/terminator/erroreval.py:121`）、`MedianErrorEvaluator`（`optuna/terminator/median_erroreval.py:20`）。
- **改进度评估器**（`optuna/terminator/improvement/`，注意 `optuna/terminator/improvement/__init__.py` 是 0 字节空文件）：`BaseImprovementEvaluator`（`optuna/terminator/improvement/evaluator.py:88`）、`RegretBoundEvaluator`（`optuna/terminator/improvement/evaluator.py:97`，238 行文件里 top_trials_ratio=0.5、`_optimize_n_samples=2048` 在 `optuna/terminator/improvement/evaluator.py:129`）、`BestValueStagnationEvaluator`（`optuna/terminator/improvement/evaluator.py:196`，纯启发式停滞检测）；`EMMREvaluator`（`optuna/terminator/improvement/emmr.py:43`，256 行）实现期望最小模型遗憾（引 PMLR v206）。

## 3. 外部连接

剪枝触发链：目标函数里 `Trial.report(value, step)` 写中间值 → `Trial.should_prune()` 调 `study.pruner.prune` → True 则 raise `TrialPruned`（异常在 `optuna/exceptions.py`，属层 1）。`HyperbandPruner` 是 `create_study` 文档推荐的深度学习缺省；`MedianPruner` 常配合 epoch 型训练。终止器线是 GP 栈（层 10）的第二个消费者：`RegretBoundEvaluator` 调 `optuna/_gp/optim_sample.py:12-23` 的 `optimize_acqf_sample`（调用点 `optuna/terminator/improvement/evaluator.py:75`），核参拟合走 `optuna/_gp/gp.py:473` 的 `fit_kernel_params`、先验走 `optuna/_gp/prior.py:19`；`EMMREvaluator` 还直接操作 `GPRegressor` 后验（`optuna/terminator/improvement/emmr.py:240` 的 `_compute_gp_posterior`）。改进度的理论件 `_get_beta`（`optuna/terminator/improvement/evaluator.py:37`）与 `_compute_standardized_regret_bound`（`optuna/terminator/improvement/evaluator.py:50`）是论文公式的直译。

## 4. 数据流

**剪枝流**（以 SuccessiveHalving 为例）：trial 每 step report → `prune` 计算该 trial 当前 rung（由 min_resource 与 reduction_factor 的幂梯决定）→ 取同 rung 已完成 trial 比较 → 逊于同伴返回 True → 上层 raise `TrialPruned` → trial 状态 PRUNED 落库。Hyperband 在其外加一层：创建 trial 时按 crc32 预定 bracket（`optuna/pruners/_hyperband.py:255-262`），每个 bracket 有独立的 min_resource 与预算，`_BracketStudy` 让 bracket 内视角隔离（`optuna/pruners/_hyperband.py:293-294`）。**终止流**：`TerminatorCallback` 挂进 `optimize(callbacks=[...])` → 每个 trial 结束后调 `Terminator.evaluate(study)` → 改进度评估器对 top 50% trial 拟合 GP 求 regret 上界（`optuna/terminator/improvement/evaluator.py:132-140` 的 `_get_top_n` 取头部）、误差评估器算统计噪声 → 前者小于后者即 `StudyStopper` 触发停机。

## 5. 设计决策

1. **协议一个方法**（`optuna/pruners/_base.py:14-15`）：剪枝器无状态到可以纯函数化——所有上下文从 `study/trial` 现查，换来的是任何剪枝器都能任意组合（`PatientPruner` 包装任意 `BasePruner` 即证）。
2. **Median 是 Percentile 的 50.0 特例**（`optuna/pruners/_median.py:85-86`）：两层继承换一个更顺手的名字，行为零新增——读代码从 `PercentilePruner` 的 `_get_percentile_intermediate_result_over_trials`（`optuna/pruners/_percentile.py:33`）才是真相源。
3. **Wilcoxon 的三道护栏**（启动门槛兜底 `optuna/pruners/_wilcoxon.py:204`、zsplit 防全零 `optuna/pruners/_wilcoxon.py:219-220`、均值不优不剪 `optuna/pruners/_wilcoxon.py:222-227`）：统计检验直接当剪枝规则容易误杀，护栏是生产化的必要成本。
4. **终止与剪枝复用同一 GP 栈**：`_optimize_n_samples=2048`（`optuna/terminator/improvement/evaluator.py:129`）与 GPSampler 的预备点数同值同工具——「采下一个点」与「判断还值不值得采」是同一个后验的两种读法。
5. **`improvement/__init__.py` 留空**（0 字节）：子模块只经 `optuna/terminator/__init__.py:22-25` 转手导出，名字空间刻意压平——用户侧永远 `from optuna.terminator import RegretBoundEvaluator`。

## 6. 新人提示

- `interval_steps` 与 `n_warmup_steps` 的组合决定剪枝检查时机（`optuna/pruners/_percentile.py:150-151`）：`interval_steps=10` 时只有 warmup 后每第 10 步检查，检查点无报告则顺延——别假设「每步都查」。
- Hyperband 的 `max_resource="auto"` 与 `bootstrap_count>0` 互斥（`optuna/pruners/_hyperband.py:170-172`）：bootstrap 需要知道资源上界才能算 bracket 预算。
- 接入终止器最小写法是 `TerminatorCallback`（`optuna/terminator/callback.py:26`）直接放 callbacks；自定义「什么时候算榨干」就换 `improvement_evaluator`（`optuna/terminator/terminator.py:46-48`），`BestValueStagnationEvaluator`（`optuna/terminator/improvement/evaluator.py:196`）是无 GP 依赖的轻量选项。
- `improvement/__init__.py` 是空文件别找导出（同 `optuna/_gp/__init__.py`）；`optuna/terminator/erroreval.py` 的 `report_cross_validation_scores`（`optuna/terminator/erroreval.py:99`）是 CV 场景的标准上报口，分数方差直接喂误差评估器。
- 排查「该剪不剪」：先确认 `n_min_trials`（`optuna/pruners/_percentile.py:152-153`）——同 step 报告数不足时永远不剪，这是新版加的保完成护栏。
- terminator 是**弃用线上的遗产**（v4.9.0 弃用／v6.0.0 移除，`optuna/terminator/terminator.py:18-22`）：新项目别再依赖 `TerminatorCallback` 自动停机；其 GP 复用资产仍在 `optuna/_gp/` 长期服役（GPSampler 主路径），读代码时把「模块弃用」与「内核弃用」分开看；顺带留意 `optuna/terminator/improvement/emmr.py:39` 的模块常量名存在上游拼写笔误 `MARGIN_FOR_NUMARICAL_STABILITY`。
