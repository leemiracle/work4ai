# 08 GP 采样器与自研 PyTorch 贝叶斯优化栈（图谱层 10，12 文件）

## 1. 角色定位

`GPSampler`（`optuna/samplers/_gp/sampler.py:70`，经 `optuna/samplers/_gp/__init__.py:1-4` 导出）是高斯过程贝叶斯优化采样器：拟合 GP surrogate、按采集函数挑下一试点。它与 BoTorch 系的差别是**全栈自研**——数值内核在 `optuna/_gp/`（10 文件，注意 `optuna/_gp/__init__.py` 是 0 行空文件，纯名字空间），只用 PyTorch＋SciPy 的底层件，不引 BoTorch/gpytorch；采集函数族用 log 域公式（LogEI/LogPI/qLogEHVI）保数值稳定。工程底色是「CPU 上也要快」：线程治理上下文把 GP 拟合加速 6-12 倍（`optuna/_gp/thread_limiting.py:34-36` 注释实测）。

## 2. 内部结构

- **GP 回归核**（`optuna/_gp/gp.py`，528 行）：`warn_and_convert_inf`（`optuna/_gp/gp.py:54`）把 inf 目标换成有限大值；`_solve_cholesky`（`optuna/_gp/gp.py:70`）是线性解算底座；`Matern52Kernel`（`optuna/_gp/gp.py:96`）继承 `torch.autograd.Function` 手写 backward——PyTorch 自动微分在 squared_distance=0 处零除失效，故在 forward 里手动保存导数 `-5/6*(1+sqrt5d)*exp(-sqrt5d)`（`optuna/_gp/gp.py:103-105`），backward 直取（`optuna/_gp/gp.py:116-123`）。回归器三级：`GPRegressor`（`optuna/_gp/gp.py:126`）、约束版 `ConditionalGPRegressor`（`optuna/_gp/gp.py:337`）、约束列表版 `ListConditionalGPRegressor`（`optuna/_gp/gp.py:425`）。核参拟合入口 `fit_kernel_params`（`optuna/_gp/gp.py:473`）带 `gpr_cache` 参数复用上轮 GPRegressor 缓存中间量。
- **采集函数**（`optuna/_gp/acqf.py`，642 行）：基类 `BaseAcquisitionFunc`（`optuna/_gp/acqf.py:161`）；EI 族 `LogEI`（`optuna/_gp/acqf.py:182`）／批量 `qLogEI`（`optuna/_gp/acqf.py:206`）；PI 族 `LogPI`（`optuna/_gp/acqf.py:241`）走精确 `log_ndtr`（`optuna/_gp/acqf.py:261`），而 `qLogPI`（`optuna/_gp/acqf.py:264`）用 sigmoid 软化，温度 `tau=1e-2` 写死（`optuna/_gp/acqf.py:274`）、`logsigmoid` 求值（`optuna/_gp/acqf.py:289-293`）；UCB/LCB（`optuna/_gp/acqf.py:302`／`optuna/_gp/acqf.py:318`）；约束 EI 的 `LogCEI`（`optuna/_gp/acqf.py:334`）／`qLogCEI`（`optuna/_gp/acqf.py:366`）；超体积族 `LogEHVI`（`optuna/_gp/acqf.py:417`）／`qLogEHVI`（`optuna/_gp/acqf.py:466`）／约束版 `LogCEHVI`（`optuna/_gp/acqf.py:499`）／`qLogCEHVI`（`optuna/_gp/acqf.py:548`）。数值稳定的公共件 `standard_logei`（`optuna/_gp/acqf.py:84`）严格按论文（arXiv 编号 2310.20708）Eq.(9) 双分支：主支 erfc 展开（`optuna/_gp/acqf.py:95-98`），z<-25 才切二支（`optuna/_gp/acqf.py:99-105`），论文第三分支因 `[-10**100, 10**100]` 过宽被刻意省略（`optuna/_gp/acqf.py:91`）。EHVI 的参考点与非支配盒由 `logehvi`（`optuna/_gp/acqf.py:42`）、`_get_reference_point`（`optuna/_gp/acqf.py:61`）、`_get_non_dominated_box_bounds`（`optuna/_gp/acqf.py:68`）支撑，Pareto 基线在 `_PerSampleParetoBaseline`（`optuna/_gp/acqf.py:123`）。
- **采集优化**（`optuna/_gp/optim_mixed.py`）：混合空间（连续＋离散）优化入口 `optimize_acqf_mixed`（`optuna/_gp/optim_mixed.py:280`）——先 2048 个预备点撒网（`optuna/_gp/optim_mixed.py:284`），再从最好的 10 个起点做局部搜索（`optuna/_gp/optim_mixed.py:285`），容差 1e-4（`optuna/_gp/optim_mixed.py:286`）；离散维策略二分：类别维或选项数 ≤16 直接穷举（`MAX_INT_EXHAUSTIVE_SEARCH_PARAMS = 16`，`optuna/_gp/optim_mixed.py:199`；分支在 `optuna/_gp/optim_mixed.py:202-205`），否则 `_discrete_line_search`（`optuna/_gp/optim_mixed.py:121`）Brent 法线搜索；连续维批量爬坡 `_gradient_ascent_batched`（`optuna/_gp/optim_mixed.py:29`）；总装在 `local_search_mixed_batched`（`optuna/_gp/optim_mixed.py:232`）与 `_local_search_discrete`（`optuna/_gp/optim_mixed.py:189`）。
- **周边件**：先验 `default_log_prior`（`optuna/_gp/prior.py:19`）＋噪声下限 `DEFAULT_MINIMUM_NOISE_VAR = 1e-6`（`optuna/_gp/prior.py:16`）；Sobol 采样 `sample_from_normal_sobol`（`optuna/_gp/qmc.py:19`）；归一化空间 `SearchSpace`（`optuna/_gp/search_space.py:36`）带刻度枚举 `_ScaleType`（`optuna/_gp/search_space.py:30`）与正反变换对 `_normalize_one_param`（`optuna/_gp/search_space.py:138`）／`_unnormalize_one_param`（`optuna/_gp/search_space.py:123`）＋格点圆整 `_round_one_normalized_param`（`optuna/_gp/search_space.py:154`）。

## 3. 外部连接

协议上游同全家族：`sample_relative`（`optuna/samplers/_gp/sampler.py:370`）接管联合空间、游离参数委托独立采样器；约束处理挂 `after_trial`（`optuna/samplers/_gp/sampler.py:605`）调 `_process_constraints_after_trial`，约束值提取要求各 trial 约束键完全一致（`optuna/samplers/_gp/sampler.py:622-623`）。下游生态两处复用内核：`optuna/_gp/optim_sample.py:12-23` 的 `optimize_acqf_sample`（随机撒点取 argmax 的简易优化器）在仓内唯一调用方是 terminator 的改进度评估 `optuna/terminator/improvement/evaluator.py:75`——即「何时停」也用 GP 判断；qLogEHVI 依赖 `optuna/_hypervolume/box_decomposition.py` 的盒分解，目标数 >4 时会警告计算量大（`optuna/_hypervolume/box_decomposition.py:151-155`）。依赖面：torch 是 optional（`pyproject.toml` optional-dependencies 的 optional 组），没装 torch 时 GPSampler 不可用。

## 4. 数据流

一轮 `sample_relative`：收集完成/运行中 trial → 约束值与可行性矩阵（`optuna/samplers/_gp/sampler.py:617` 的 `_get_constraint_vals_and_feasibility`）→ `SearchSpace` 归一化到 [0,1] 箱（`optuna/_gp/search_space.py:138`）→ `fit_kernel_params`（`optuna/_gp/gp.py:473`）以 log 先验＋Cholesky 拟合核参 → 构造采集函数（按目标数/约束/批量选 LogEI 或 qLogEHVI 族）→ `optimize_acqf_mixed`（`optuna/_gp/optim_mixed.py:280`）混合优化 → 反归一化回用户空间。求值全程钉在 CPU：`with torch.device("cpu")`（`optuna/samplers/_gp/sampler.py:390`）。**分布式广播**是本层特色：主进程把 GP 建议的参数 JSON 化后按 2045 字符分片写 trial system attrs（`_RELATIVE_PARAMS_KEY = "gp:relative_params"` 在 `optuna/samplers/_gp/sampler.py:57`、`_SYSTEM_ATTR_MAX_LENGTH = 2045` 在 `optuna/samplers/_gp/sampler.py:59`，分片写循环在 `optuna/samplers/_gp/sampler.py:397-403`），其他进程的 worker 用 while 循环按片拼回（`optuna/samplers/_gp/sampler.py:638`）——避免各 worker 重复拟合 GP。批量 L-BFGS-B 优化用 greenlet 协程并发多起点，greenlet 缺席时告警降级为顺序（`optuna/_gp/batched_lbfgsb.py:26-29`），批量为 1 时反而绕开 greenlet 省上下文切换（`optuna/_gp/batched_lbfgsb.py:125-126`）。

## 5. 设计决策

1. **自研不引 BoTorch**：`optuna/_gp/` 十文件手写 GP＋acqf＋优化器，动机写在 `standard_logei`（`optuna/_gp/acqf.py:84`）——log 域公式的数值稳定只有自己写才可控；代价是维护一整套微分工具（如 `Matern52Kernel` 的手动 backward，`optuna/_gp/gp.py:96-123`）。
2. **档位写死不留调参面**：2048 预备点／10 局部搜索起点／tol 1e-4／qEI 与 EHVI 各 128 个 QMC 采样全部硬编码在构造器（`optuna/samplers/_gp/sampler.py:266-272`，注释还引 BoTorch 缺省值与 benchmark PR 链接）——与 TPE 七超参弃用同一方向：采样器走「默认即优」。
3. **线程治理是一等优化**：`limit_threads_in_optimization`（`optuna/_gp/thread_limiting.py:23`）上下文里 `torch.set_num_threads(1)` 恒生效（20 核 Linux 实测 6-12×，`optuna/_gp/thread_limiting.py:34-36`），`OPENBLAS_NUM_THREADS=1` 只对 SciPy v1.15+ 开（`optuna/_gp/thread_limiting.py:38-40`）——OpenBLAS 与 libgomp 争核是 GP 这类「海量小调用」负负载的致命伤。
4. **无可行试次时的退化路径**：qLogCEHVI 在没有任何可行 trial 时按塔性质退化为一列边际 LogPI 之和（`optuna/_gp/acqf.py:569-582`），约束优化不因冷启动崩溃。
5. **GP 结果跨进程共享靠 system attrs**：2045 字符分片（`optuna/samplers/_gp/sampler.py:59`）与 CMA-ES 的 hex 分片同构——任何 BaseStorage 后端都能承载 GP 广播，无需额外通道。

## 6. 新人提示

- 想理解整个 GP 栈，按 `gp.py`（`optuna/_gp/gp.py:126`）→ `acqf.py`（`optuna/_gp/acqf.py:161`）→ `optim_mixed.py`（`optuna/_gp/optim_mixed.py:280`）的顺序读，最后读 sampler.py 的组装层；`optuna/_gp/__init__.py` 是空文件，别在里面找导出。
- 别试图给 GPSampler 调 n_preliminary_samples——档位不在公开参数里（`optuna/samplers/_gp/sampler.py:266-272`），要改只能改源码或去 OptunaHub。
- GPU 不会加速：求值被显式钉在 CPU（`optuna/samplers/_gp/sampler.py:390`），小规模核矩阵上 GPU 收益为负。
- `sampler.py ×2` 同名组（`optuna/samplers/_tpe/sampler.py` 与 `optuna/samplers/_gp/sampler.py`），grep 锚必带目录；`__init__.py` 在 `optuna/_gp/` 与 `optuna/samplers/_gp/` 两处语义完全不同（空文件 vs 导出）。
- 排查「GP 慢」先看线程上下文是否生效（`optuna/_gp/thread_limiting.py:23`），再怀疑算法本身；SciPy 版本差异会改变 OpenBLAS 争核行为（`optuna/_gp/thread_limiting.py:38-40`）。
