# 06 采样器协议与通用采样器（图谱层 8，11 文件）

## 1. 角色定位

`optuna/samplers/` 的基座层：`BaseSampler`（`optuna/samplers/_base.py`）定义所有采样器必须遵守的三段协议，`optuna/samplers/__init__.py` 汇出全家族（`__all__` 13 项：BaseSampler、BaseGASampler、BruteForce、CmaEs、Grid、NSGAII/III、PartialFixed、QMC、Random、TPE、GP 加 nsgaii 子包）。本层的通用族覆盖「不需要建模目标函数」的经典策略——随机、网格、穷举、拟蒙特卡洛、CMA-ES，外加 GA 家族的公共基类与两个横切件（懒 RNG、部分固定参数包装器）。TPE/GP/NSGA 三个高阶族在层 9-11 专篇。

## 2. 内部结构

- **协议**（`optuna/samplers/_base.py`）：三段式——`infer_relative_search_space`（`optuna/samplers/_base.py:70`，声明本采样器想接管哪些参数的联合建模）、`sample_relative`（`optuna/samplers/_base.py:98`，对相对空间整块采样）、`sample_independent`（`optuna/samplers/_base.py:130`，对游离参数单独采样）；另有生命周期钩子 `before_trial`（`optuna/samplers/_base.py:167`）与 `after_trial`（`optuna/samplers/_base.py:189`）。
- **Random**（`optuna/samplers/_random.py:19`）：最简参照实现——相对空间恒空，全部参数走 `sample_independent`（`optuna/samplers/_random.py:61`），是理解协议的最短路径。
- **Grid**（`optuna/samplers/_grid.py`）：构造期笛卡尔积展开全部网格（`optuna/samplers/_grid.py:127`），`LazyRandomState(seed or 0)` 并立即 shuffle（`optuna/samplers/_grid.py:130-131`）。
- **BruteForce**（`optuna/samplers/_brute_force.py:224`）：树结构 `_TreeNode`（`optuna/samplers/_brute_force.py:52`）记录每维已展开的取值，穷举保证不重不漏。
- **QMC**（`optuna/samplers/_qmc.py`）：`qmc_type` 缺省 sobol、`scramble` 缺省 False——注释明言「为分布式环境的简单性」（`optuna/samplers/_qmc.py:158-159`）；Sobol 引擎构造持线程锁（注释引 optunahub-registry#168 review：Sobol 内部状态跨线程共享会抛 ValueError），Halton 分支不持锁（`optuna/samplers/_qmc.py:309-316`）。
- **CMA-ES**（`optuna/samplers/_cmaes.py:50`）：进化策略协方差自适应；优化器状态经 `pickle.dumps(optimizer).hex()` 十六进制化后按 `_SYSTEM_ATTR_MAX_LENGTH` 分片写 trial system attrs（`optuna/samplers/_cmaes.py:442-445`）；`restart_strategy`／`inc_popsize` 自 v4.4.0 弃用、自动回退 `None` 并指引 OptunaHub（`optuna/samplers/_cmaes.py:289-296`）。
- **GA 基类**（`optuna/samplers/_ga/_base.py`）：`BaseGASampler` 用 `__init_subclass__` 把代际键 `_GENERATION_KEY` 与父缓存前缀按 `cls.__name__` 隔离（`optuna/samplers/_ga/_base.py:38-44`）——`NSGAIISampler` 与 `NSGAIIISampler` 同 study 共存不互踩；`optuna/samplers/_ga/__init__.py:4` 只导出 `BaseGASampler`。
- **横切件**：`LazyRandomState`（`optuna/samplers/_lazy_random_state.py:14-17`）把 `np.random.RandomState` 推迟到首次访问 `.rng`——docstring 明说是防「采样器实例被 deepcopy 后复制出相同随机态」；`PartialFixedSampler`（`optuna/samplers/_partial_fixed.py:21`）装饰器式包装：固定参数集内直取固定值、其余委托内层采样器。

## 3. 外部连接

协议的调用方是 `Trial._suggest`（`optuna/trial/_trial.py:602`）：先问 relative 空间（由 `optuna/search_space/intersection.py:58` 的 IntersectionSearchSpace 从历史 trial 推断后交采样器裁剪），命中走 `sample_relative`，未命中走 `sample_independent`。`optuna/study/_optimize.py:117` 的 `reseed_sampler_rng=True` 在并行路径调各采样器的 `reseed_rng`（如 `optuna/samplers/_random.py:48`）。`PartialFixedSampler` 则示范了协议的组合性：它本身不采样，只把固定参数集拦下、其余转发给被包装的任意采样器（`optuna/samplers/_partial_fixed.py:87`）。CMA-ES 与 QMC 的相对采样依赖 `_SearchSpaceTransform`（`optuna/_transform.py:18`）把外部分布拉直成连续箱。GA 基类被层 11 的 NSGA-II/III 继承；`optuna/testing/pytest_samplers.py` 对全家族跑统一合规用例。

## 4. 数据流

以 CMA-ES 一轮为例：trial 开始 → `infer_relative_search_space` 返回上轮记录的连续化空间 → `sample_relative`（`optuna/samplers/_cmaes.py:390`）从 system attrs 读回上一代的分片优化器（hex 串拼回 pickle.loads）→ 攒满一代后在 `sample_relative` 内直接 `optimizer.tell(solutions)`（`optuna/samplers/_cmaes.py:439`）并把新状态分片写回（`optuna/samplers/_cmaes.py:442-445`）→ 重播种 `seed = rng.randint(1, 2**16) + trial.number`（`optuna/samplers/_cmaes.py:447-449`）再 `optimizer.ask()` 给出内部空间候选并反变换回用户参数；`after_trial`（`optuna/samplers/_cmaes.py:662`）仅在带约束时发 UserWarning 并转发 `independent_sampler.after_trial`。Grid 的流则完全静态：构造期定格 shuffled 网格表（`optuna/samplers/_grid.py:127-131`），采样期按 study 内已试格点挑下一个未用组合。

## 5. 设计决策

1. **协议三段而非一段**：把「建模范围声明」（infer）与「两种采样时机」（relative/independent）拆开，让 TPE/GP/CMA 这类联合建模器与 Random 这类逐参独立采样器共用一个接口——动态搜索空间（每 trial 参数集不同）因此天然可跑。
2. **随机态治理是一等公民**：`LazyRandomState`（`optuna/samplers/_lazy_random_state.py:14-17`）＋`reseed_rng` 钩子＋Grid 的 `seed or 0`（`optuna/samplers/_grid.py:130`）三件套保证多进程/深拷贝下随机流不塌缩——代价是 `GridSampler(seed=None)` 并非「随机」而是固定种子 0，且 shuffle 发生在构造期。
3. **优化器状态走 system attrs 分片**：CMA-ES 状态可能超单条 attr 的存储上限，hex 分片（`optuna/samplers/_cmaes.py:442-445`）让任何 `BaseStorage` 后端（含 RDB 行宽限制）都能承载——代价是每轮 trial 读写多次 attrs。
4. **Sobol 持锁、Halton 不持**（`optuna/samplers/_qmc.py:309-316`）：注释直引上游 review 线索，属「已知上游 bug 的本地防御」——若 scipy 未来修好内部状态隔离，这把锁就成了多余串行点。
5. **弃用外移 OptunaHub**：CMA-ES 重启策略弃用文案（`optuna/samplers/_cmaes.py:294-295`）代表本仓路线——核心包只留稳定特性，实验性算法去 hub。

## 6. 新人提示

- 写自定义采样器先抄 `RandomSampler`（`optuna/samplers/_random.py:19`）：三段协议全部委托独立采样即可跑通，行为立刻正确；再按需接管 relative。
- 多进程复现实验：`optimize(n_jobs)` 下各 worker 经 `reseed_sampler_rng` 重播种（`optuna/study/_optimize.py:117`），单靠构造期 seed 无法复现跨 worker 序列，要每 worker 固定种子需在目标函数侧动手。
- `GridSampler` 的 `n_jobs>1` 与 shuffle（`optuna/samplers/_grid.py:131`）组合下格点顺序不固定；需要确定顺序就显式传 seed。
- QMC 的 `scramble=False` 缺省（`optuna/samplers/_qmc.py:159`）意味着同 seed 多 study 会拿到相同序列——分布式各自建 study 时注意。
- `_ga/_base.py` 属 `_base.py ×9` 同名组（storages/journal/samplers/_ga/_crossovers/_mutations/pruners/importance/trial 各有一个），grep 必须带全路径。
