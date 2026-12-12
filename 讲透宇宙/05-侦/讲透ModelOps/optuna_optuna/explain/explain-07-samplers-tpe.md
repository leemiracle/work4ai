# 07 TPE 采样器与零 SciPy 数值内核（图谱层 9，6 文件）

## 1. 角色定位

`TPESampler`（`optuna/samplers/_tpe/sampler.py:87`）是 Optuna 的默认采样器：Tree-structured Parzen Estimator 把「好 trial 与坏 trial」分别建成两个核密度估计 l(x)／g(x)，按 l(x)/g(x) 最大化取下一个候选点。本层最特别的工程决定是**数值内核自足**——截断正态采样与误差函数不依赖 SciPy，而是内嵌两份移植代码（`optuna/samplers/_tpe/_truncnorm.py` 与 `optuna/samplers/_tpe/_erf.py`），让 TPE 只靠 numpy 运行；`LICENSE_THIRD_PARTY` 全仓仅有的两条第三方许可正对应这两个文件。包内 `optuna/samplers/_tpe/__init__.py` 是 0 字节空文件（纯名字空间占位）。

## 2. 内部结构

- **采样器主体**（`optuna/samplers/_tpe/sampler.py`，881 行）：`reseed_rng`（`optuna/samplers/_tpe/sampler.py:410`）、`infer_relative_search_space`（`optuna/samplers/_tpe/sampler.py:431`）、`sample_relative`（`optuna/samplers/_tpe/sampler.py:461`）、`sample_independent`（`optuna/samplers/_tpe/sampler.py:507`）、`after_trial`（`optuna/samplers/_tpe/sampler.py:721`）；`hyperopt_parameters()`（`optuna/samplers/_tpe/sampler.py:676`）提供 hyperopt 兼容参数预设。构造器默认值区是本版的认知雷区：`constant_liar: bool = True`（`optuna/samplers/_tpe/sampler.py:345`）；`_is_multivariate`（`optuna/samplers/_tpe/sampler.py:414`）在未显式指定时按目标数分流——单目标返回 True、多目标返回 False（`optuna/samplers/_tpe/sampler.py:414-429`），`group` 开启时例外恒 True 并告警。
- **弃用线**：七个超参走统一弃用通道 `_warn_if_deprecated_argument`——`consider_prior` 自 v4.3.0、其余六个（prior_weight、consider_magic_clip、consider_endpoints、gamma、weights、warn_independent_sampling）自 v4.9.0，全部 v6.0.0 移除（`optuna/samplers/_tpe/sampler.py:348-366`）。
- **Parzen 估计器**（`optuna/samplers/_tpe/parzen_estimator.py`）：`_ParzenEstimatorParameters`（`optuna/samplers/_tpe/parzen_estimator.py:26`）与 `_ParzenEstimator`（`optuna/samplers/_tpe/parzen_estimator.py:34`），`sample`（`optuna/samplers/_tpe/parzen_estimator.py:76`）与 `log_pdf`（`optuna/samplers/_tpe/parzen_estimator.py:80`）两个入口，数值与类别参数共用一套批量结构。
- **概率分布内核**（`optuna/samplers/_tpe/probability_distributions.py`）：五个 NamedTuple 批量分布（`_BatchedTruncNormDistributions` 在 `optuna/samplers/_tpe/probability_distributions.py:16`、`_BatchedDiscreteTruncNormDistributions` 在 `optuna/samplers/_tpe/probability_distributions.py:62` 等）＋混合分布 `_MixtureOfProductDistribution`（`optuna/samplers/_tpe/probability_distributions.py:139`）。
- **两份移植内核**：`_erf.py` 头注释声明源自 FreeBSD 标准库 `s_erf.c`（SunPro 1993 许可，`optuna/samplers/_tpe/_erf.py:1-15`），向量化入口 `erf`（`optuna/samplers/_tpe/_erf.py:133`）在元素数 <2000 时直接逐元素调 `math.erf`（`optuna/samplers/_tpe/_erf.py:134-135`），更大数组仅对 `|x|<6` 走分段多项式（`optuna/samplers/_tpe/_erf.py:140-141`）；`_truncnorm.py` 头注释声明源自 SciPy（BSD 3-Clause，`optuna/samplers/_tpe/_truncnorm.py:1-3`），`_ndtr_single` 带 `@functools.lru_cache(1000)`（`optuna/samplers/_tpe/_truncnorm.py:59-60`），向量化版 `optuna/samplers/_tpe/_truncnorm.py:74` 留 todo（大 `|a|` 的 erfc 未实现，仍借 `_erf.py`）。

## 3. 外部连接

TPE 是 `create_study()` 缺省采样器（经 `optuna/samplers/__init__.py:12` 导出）；协议上游是 `Trial._suggest`（`optuna/trial/_trial.py:602`）的 relative／independent 双轨；搜索空间推断用 `optuna/search_space/intersection.py:58`（group 模式走 `optuna/search_space/group_decomposed.py:40`）；连续化变换靠 `optuna/_transform.py:18`。多目标场景消费 `optuna/_hypervolume/hssp.py:79-95` 的 HSSP 贪心，且以 `@lru_cache(maxsize=1)`＋纯元组签名缓存（`optuna/samplers/_tpe/sampler.py:870-871`）。`optuna/importance/_ped_anova/scott_parzen_estimator.py:77-98` 的注释特意指出 TPE 带宽对 PED-ANOVA 过宽、另用 Scott 规则——同一 Parzen 思想在两处以不同带宽共存。

## 4. 数据流

一次 `sample_relative`：收集已完成 trial → 按 `_split_trials`（含 constant_liar 对 RUNNING trial 的处理）分好／坏两池 → `_ParzenEstimator` 分别拟合 → `sample`（`optuna/samplers/_tpe/parzen_estimator.py:76`）从 l(x) 抽 24 候选（缺省）→ `log_pdf`（`optuna/samplers/_tpe/parzen_estimator.py:80`）按 l/g 比值挑最优 → 反变换回用户空间。内核细节：`sample` 对全部数值维（含离散）统一走 `_truncnorm.rvs` 再把离散维对齐格点（`optuna/samplers/_tpe/probability_distributions.py:157-184`）；`log_pdf` 的离散维借 `_unique_inverse_2d`（`optuna/samplers/_tpe/probability_distributions.py:111`）去重算对数高斯质量（`optuna/samplers/_tpe/probability_distributions.py:130`），其中 `_log_gauss_mass` 用 `complex128` 缓冲算对数质量再 `np.real` 丢虚部（`optuna/samplers/_tpe/_truncnorm.py:141-149`）。

## 5. 设计决策

1. **默认值反转**（`optuna/samplers/_tpe/sampler.py:345`／`optuna/samplers/_tpe/sampler.py:414-429`）：`constant_liar=True`＋单目标 multivariate 默认开——旧教程「默认 independent TPE 且 constant_liar=False」的结论全部作废；并行场景下 constant_liar 会把 RUNNING trial 当作坏点防扎堆。
2. **零 SciPy 是刻意架构**：两份移植文件（`optuna/samplers/_tpe/_erf.py:1-15`、`optuna/samplers/_tpe/_truncnorm.py:1-3`）换来运行依赖只有 numpy——SciPy 只留在 GP 与 importance 的 optional 组（`pyproject.toml:65-79`）。
3. **小数组走标量库**（`optuna/samplers/_tpe/_erf.py:134-135`）：<2000 元素时 `math.erf` 逐元素比向量化分支更快也更准——尺寸阈值写死。
4. **HSSP 结果可缓存**（`optuna/samplers/_tpe/sampler.py:870-871`）：多目标 TPE 每轮对同 rank 层重复解 HSSP，纯元组签名让 numpy 输入也能命中 lru_cache。
5. **七超参弃用=瘦身成黑盒**：v6.0.0 后 TPE 的带宽／先验／权重不再可调（`optuna/samplers/_tpe/sampler.py:348-366`），方向是让调参走进默认智能（group/constant_liar 自动分流），高级用户转 OptunaHub。

## 6. 新人提示

- 复现旧行为：要 independent TPE 显式传 `multivariate=False`；要关 constant_liar 显式传 False——两者默认值都与 v3 时代相反（`optuna/samplers/_tpe/sampler.py:345`、`optuna/samplers/_tpe/sampler.py:414-429`）。
- `group=True` 在多目标下会强制按 multivariate 处理并告警（`optuna/samplers/_tpe/sampler.py:417-426`；显式传 `multivariate=False` 直接抛 ValueError 见 `optuna/samplers/_tpe/sampler.py:396-400`）。
- 读 `_truncnorm.py` 时注意 `optuna/samplers/_tpe/_truncnorm.py:219-220` 的 `_ndtri_exp` 省略了 `y==0/-inf` 边界赋值——依赖 `ppf` 在 `q==0/1` 的覆写，别单独抠函数。
- `_ParzenEstimator._calculate_categorical_distributions`（`optuna/samplers/_tpe/parzen_estimator.py:128`）构建类别核后与数值维统一经 `sample` 入口（`optuna/samplers/_tpe/parzen_estimator.py:76`）委托 `_MixtureOfProductDistribution.sample`，类别维的先验权重语义与数值维带宽不同，调参勿混。
- 仓内 `sampler.py ×2` 同名组（`optuna/samplers/_tpe/` 与 `optuna/samplers/_gp/` 各一），引用必带目录。
