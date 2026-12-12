# Optuna 源码 Onboarding（optuna/optuna @ 0f1cc4c57，v5.1.0.dev）

> 基于知识图谱（16 层／16 步导览／235 文件／1,276 节点／2,359 边，fingerprints `@0f1cc4c5`）与 13 批逐文件源码分析撰写；全部锚已回源现读核实。`tests/`、`docs/`、`tutorial/`、`.github/` 未入图，引用处会标注「（未入图）」。

## 1. 这是什么项目

Optuna 是一个 define-by-run（先跑代码、参数在运行中逐个声明）范式的黑箱超参数优化框架：目标函数里调 `trial.suggest_*`，框架负责采样、剪枝与历史管理。本提交版本为 v5.1.0.dev 开发版（`optuna/version.py:1`），README 宣告 Optuna v5.0.0 与姊妹项目 Rustuna v0.1.0 已于 2026-09-07 发布（`README.md:28-30`）。

工程取向上有四个鲜明标签：**依赖极轻**——运行依赖仅 7 项（`pyproject.toml:33-41`：alembic、colorlog、numpy、packaging、sqlalchemy、tqdm、PyYAML，其中 PyYAML 仅服务于 CLI，见 `pyproject.toml:40` 注释）；**TPE 零 SciPy 运行时依赖**——误差函数与截断正态是内嵌移植（`optuna/samplers/_tpe/_erf.py:1` 起 FreeBSD fdlibm 版、`optuna/samplers/_tpe/_truncnorm.py:1` 起 SciPy 版，对应 `LICENSE_THIRD_PARTY` 仅有的两条第三方许可）；**GP 用自研 PyTorch+SciPy 栈**——`optuna/_gp/` 不依赖 BoTorch，从核函数到采集函数全部手写；**三代存储后端**——InMemory、Journal（仅追加日志）、RDB（SQLAlchemy），外加可独立部署的 gRPC 存储代理（`optuna/storages/_grpc/server.py:42-43` 默认地址 localhost、端口 13000）。

公共 API 组装点在 `optuna/__init__.py:16-24`（`__all__` 共 25 项，含 `create_study`、`Study`、`Trial` 等），命令行入口 `optuna = "optuna.cli:main"`（`pyproject.toml:131-132`）。

## 2. 五分钟架构

主线一：**同步/并行优化旅程**。`create_study`（经 `optuna/__init__.py:17` re-export）创建 `Study`（真身在 `optuna/study/study.py:67`，注意不是 `_study.py`）；`Study.optimize` 进入主循环 `optuna/study/_optimize.py`（`optuna/study/_optimize.py:50-56` 校验 `catch` 必须是元组、`optuna/study/_optimize.py:82` 把 `n_jobs=-1` 映射为 `os.cpu_count() or 1`、`optuna/study/_optimize.py:117` 并行子任务传 `reseed_sampler_rng=True` 防共享随机态）。循环内每个 trial 由 `optuna/trial/_trial.py` 驱动：`suggest_float`／`suggest_int` 等入口在 `optuna/trial/_trial.py:85` 起，内部经 `_suggest`（`optuna/trial/_trial.py:602`）五路分派到采样器的 relative／independent 双轨（协议见 `optuna/samplers/_base.py:70`／`optuna/samplers/_base.py:98`／`optuna/samplers/_base.py:130` 三段方法），中间值经 `report`（`optuna/trial/_trial.py:412`）写存储、`should_prune`（`optuna/trial/_trial.py:513`）询问剪枝器；一切读写最终落到 `BaseStorage` 的某个实现（InMemory／Journal／RDB／gRPC client）。外部分布到内部连续空间的换算由 `optuna/_transform.py:18` 的 `_SearchSpaceTransform` 完成。

主线二：**Ask-and-Tell 与事后分析**。`Study.ask`／`tell` 拆开「取参数」与「报结果」两步（`optuna/study/_tell.py:80` 的 `_tell_with_warning` 是 tell 的核心）；CLI 侧同构命令 `_Ask`（`optuna/cli.py:655`）自 v4.0.0 起不再隐式建 study（`optuna/cli.py:736-740` 抛 KeyError 提示先 `create-study`）。优化收敛后用 `get_param_importances` 做超参重要性归因（默认评估器已是 PED-ANOVA，`optuna/importance/__init__.py:127-128`），再用 Plotly／Matplotlib 双后端出图，或用 artifacts 子系统把模型检查点等大文件挂到 trial（`optuna/artifacts/_upload.py:58` 的 `upload_artifact`）。

多目标与约束贯穿两条主线：非支配排序在 `optuna/study/_multi_objective.py:85-111`（带 penalty 的约束版先排可行集），约束值读取兼容新旧两格式（`optuna/study/_constrained_optimization.py:38-55`）。

## 3. 目录地图（16 层归并 7 组，共 235 文件）

- **组一：仓根治理与横切层（层 1＋层 2，10＋16＝26 文件）**——pyproject/pre-commit/README/CONTRIBUTING 等治理文件，加上包门面、分布词汇表（`optuna/distributions.py`，765 行）、空间变换（`optuna/_transform.py`）、弃用与实验性标注机制（`optuna/_deprecated.py`、`optuna/_experimental.py`）和 CLI（`optuna/cli.py`，1,005 行）。
- **组二：搜索空间内核与 Study/Trial 编排（层 3＋层 4，7＋16＝23 文件）**——`optuna/search_space/`（Intersection 在 `optuna/search_space/intersection.py:58`）从已完成 trial 推断空间；`optuna/_hypervolume/` 提供多目标指标；`optuna/study/`＋`optuna/trial/` 是用户侧主对象。
- **组三：三代存储＋gRPC 代理（层 5＋层 6＋层 7，11＋16＋8＝35 文件）**——存储工厂与内存后端（`optuna/storages/__init__.py`、`optuna/storages/_in_memory.py`）、Journal 日志族（`optuna/storages/journal/`）、RDB＋Alembic（`optuna/storages/_rdb/`）、gRPC 代理（`optuna/storages/_grpc/`）。
- **组四：采样器全谱（层 8＋9＋10＋11，11＋6＋12＋22＝51 文件）**——协议与经典族（Random/Grid/QMC/CMA-ES/GA 基类）、TPE（默认采样器）、GP（自研贝叶斯栈）、NSGA-II/III（进化多目标）。
- **组五：剪枝与自动终止（层 12，18 文件）**——`optuna/pruners/` 九个剪枝器＋已弃用的 `optuna/terminator/`。
- **组六：重要性＋工件＋集成（层 13＋层 14，10＋30＝40 文件）**——`optuna/importance/` 三评估器、`optuna/artifacts/` 工件子系统、`optuna/integration/` 19 个外部框架垫片。
- **组七：可视化与测试基建（层 15＋层 16，30＋12＝42 文件）**——Plotly 信息层＋Matplotlib 渲染层共享组装逻辑；`optuna/testing/` 是全仓契约反推入口（`optuna/testing/pytest_storages.py:37` 的 `StorageTestCase` 含 46 个用例）。

## 4. 核心子系统深读

**①门面、分布与 CLI**。`optuna/distributions.py` 是全仓词汇表，`suggest_*` 每类参数在此定义；五个旧分布类（Uniform/LogUniform/DiscreteUniform/IntUniform/IntLogUniform）自 3.0.0 弃用、6.0.0 移除（`optuna/distributions.py:200-201` 起逐个挂 `deprecated_class`）。异常体系里 `UpdateFinishedTrialError(OptunaError, RuntimeError)` 是全仓唯一多继承异常（`optuna/exceptions.py:84`）。`optuna/_experimental.py:109-124` 用 `setattr` 替换 `__init__`，把实验性告警推迟到实例化才触发。CLI 的 `_Ask` 自 v4.0.0 起要求 study 预先存在（`optuna/cli.py:736-740`），而 `optuna/cli.py:829-843` 的存储类名解析接受弃用类名却在报错提示里刻意隐藏它们。

**②Study/Trial 编排、多目标与约束**。`Study`（`optuna/study/study.py:67`）持有 sampler＋storage；心跳存储不在 optimize 循环里用 `ask` 会告警（`optuna/study/study.py:579-580`）；`enqueue_trial` 的 params 非 dict 抛 TypeError（`optuna/study/study.py:894`）；`skip_if_exists` 判重用 `np.isclose(..., atol=0.0, equal_nan=True)`（`optuna/study/study.py:1114`）。Trial 侧两个高频语义：同一 step 的 `report` 仅首次生效（`optuna/trial/_trial.py:503-507`），越界固定值只告警仍采用（`optuna/trial/_trial.py:641-646`）。状态机五态（RUNNING/COMPLETE/PRUNED/FAIL/WAITING，`optuna/trial/_state.py:21-27`）显式 `__str__ = enum.Enum.__str__` 输出名称（`optuna/trial/_state.py:27`）。约束版非支配排序见 `optuna/study/_multi_objective.py:85-111`。

**③三代存储后端**。工厂入口对 `redis://` 直接抛 ValueError（`optuna/storages/__init__.py:47-50`，RedisStorage 已在 v3.1.0 移除）；InMemory 只允许 WAITING→RUNNING 状态迁移（`optuna/storages/_in_memory.py:276-277`）；Journal 把写操作记为仅追加日志再重放，`SNAPSHOT_INTERVAL = 100`（`optuna/storages/journal/_storage.py:38`）在 study/trial 编号为 100 倍数且后端支持时存 pickle 快照（`optuna/storages/journal/_storage.py:173-178`）；文件后端用符号链接锁从 0.001s 指数退避、超宽限期强制释放（`optuna/storages/journal/_file.py:152-153`／`:179-188`）；RDB 建试次对死锁最多重试 5 次、退避为非指数随机（`optuna/storages/_rdb/storage.py:499-500`），心跳宽限期缺省为间隔两倍（`optuna/storages/_rdb/storage.py:1056-1057`）。RDB 共 12 张 ORM 表（`optuna/storages/_rdb/models.py`，如 studies 表在 `optuna/storages/_rdb/models.py:57`），Alembic 10 步迁移链从 `optuna/storages/_rdb/alembic/versions/v0.9.0.a.py:19` 起；降级链有已知雷：`optuna/storages/_rdb/alembic/versions/v3.0.0.c.py:191` 误引不存在的 `IntermediateValueModel.FloatTypeEnum`，执行降级必 AttributeError（对照 `optuna/storages/_rdb/alembic/versions/v3.0.0.d.py:193` 正确写法），MySQL 上 `DROP INDEX` 因外键不可降级（`optuna/storages/_rdb/alembic/versions/v3.2.0.a_.py:24-28`），`optuna/storages/_rdb/alembic/versions/v2.4.0.a.py:185-187` 的 downgrade 是空 `pass`。gRPC 代理 19 个 RPC 全为 unary_unary（`optuna/storages/_grpc/auto_generated/api_pb2_grpc.py:18-25` 在 grpcio<1.68.1 时导入即 raise），且不支持 JournalStorage（`optuna/storages/_grpc/server.py:75-78`，issue 6084）。

**④采样器全谱**。TPE 是默认采样器，现版默认已反转早期教程认知：`constant_liar=True`（`optuna/samplers/_tpe/sampler.py:345`）、单目标默认 multivariate、多目标默认 independent（`optuna/samplers/_tpe/sampler.py:414-429`），七个超参走弃用线统一 v6.0.0 移除（`optuna/samplers/_tpe/sampler.py:348-366`）。GP 栈的 `Matern52Kernel` 用自定义 autograd.Function 手推导数防 `d²=0` 零除（`optuna/_gp/gp.py:96-123`），`limit_threads_in_optimization` 治理 Linux OpenBLAS×OpenMP 争核（`optuna/_gp/thread_limiting.py:23-65`，注释实测 6-12× 加速），采集函数 `LogPI` 走精确 `log_ndtr` 而 `qLogPI` 走 `logsigmoid`（`optuna/_gp/acqf.py:254-299`）。NSGA 家族：`constraints_func` 自 v5.0.0 弃用（`optuna/samplers/nsgaii/_sampler.py:196-200`），交叉算子 `perform_crossover` 是无上限 `while True` 重试（`optuna/samplers/nsgaii/_crossover.py:105-120`），SBX 的 η 缺省随目标数自适应（`optuna/samplers/nsgaii/_crossovers/_sbx.py:96-97`）。超体积内核对 3 维走专用 O(N²) 算法、4 维起才 WFG（`optuna/_hypervolume/wfg.py:169-175`）。

**⑤剪枝与自动终止**。Hyperband 用 `crc32(f"{study_name}_{trial.number}")` 确定性分配 bracket（`optuna/pruners/_hyperband.py:255-262`），并以 `_BracketStudy`＋`__getattribute__` 白名单锁死对宿主 study 的访问（`optuna/pruners/_hyperband.py:273-324`）；SuccessiveHalving 在 bootstrap 期直接返回 True 剪枝防过早晋升（`optuna/pruners/_successive_halving.py:205-206`）；Wilcoxon 剪枝器带均值安全阀（`optuna/pruners/_wilcoxon.py:220-227`）；`MedianPruner` 只是 `PercentilePruner(50.0)` 的薄壳（`optuna/pruners/_median.py:85-87`）。`optuna/terminator/` 整模块 v4.9.0 起弃用（`optuna/terminator/terminator.py:18`），还留有常量拼写笔误 `MARGIN_FOR_NUMARICAL_STABILITY`（`optuna/terminator/improvement/emmr.py:39`）。

**⑥重要性评估**。缺省评估器已切到 PED-ANOVA（`optuna/importance/__init__.py:127-128`），按 regime 分区原生支持离散条件搜索空间（`optuna/importance/_ped_anova/evaluator.py:340-360`），多目标给自定义 `target` 时强制 `is_lower_better=True`（`optuna/importance/_ped_anova/evaluator.py:193-210`）；fANOVA/MDI 默认 64 树深 64 且拒绝动态搜索空间（`optuna/importance/_fanova/_evaluator.py:64-71`）；归一化遇零和返回均匀 1/n（`optuna/importance/__init__.py:134-140`）。

**⑦工件、集成与可视化**。artifacts 经 system_attrs 记元数据（`optuna/artifacts/_upload.py:110-118` 先写内容再写 JSON）；重试日志文案有笔误「Failed to open」（`optuna/artifacts/_backoff.py:94`）；Boto3 缺省全量拷 BytesIO（`optuna/artifacts/_boto3.py:84-90`）、GCS 读写均非流式（`optuna/artifacts/_gcs.py:78-84`）；FileSystem 双重防路径逃逸（`optuna/artifacts/_filesystem.py:54-63`）；`ArtifactNotFound` 不在 `__all__`（`optuna/artifacts/exceptions.py:4`）。`optuna/integration/` 19 个垫片全是迁往 optuna-integration 的过渡层。可视化双后端共享信息组装，Matplotlib 端等高线用稀疏拉普拉斯 `spsolve` 插值（`optuna/visualization/matplotlib/_contour.py:365`）；RUNNING 试次的时间线用 `max_datetime+1s` 伪造完成时刻（`optuna/visualization/_timeline.py:109-113`）；单目标画超体积史直接 raise（`optuna/visualization/_hypervolume_history.py:55-59`）。

## 5. 新人第一周路线（16 步导览排 5 天）

- **D1（导览步 1-3）**：读 `pyproject.toml` 依赖面与 `README.md:28-30` 的 v5 版图；过 `optuna/__init__.py` 的 25 项 `__all__`；再进 `optuna/study/study.py:67` 的 `Study` 与 `optuna/study/_optimize.py` 主循环。
- **D2（步 4-7）**：Trial 生命周期（`optuna/trial/_trial.py`）与五态机；存储抽象→InMemory→Journal→RDB 一路读下来，Alembic 迁移只看 `optuna/storages/_rdb/alembic/versions/` 目录结构与 v3.0.0.c/d 对比。
- **D3（步 8-11）**：gRPC 代理一圈；采样器协议（`optuna/samplers/_base.py:70` 起）→ TPE 默认值反转区（`optuna/samplers/_tpe/sampler.py:345` 起）→ GP 自研栈（`optuna/_gp/gp.py`）。
- **D4（步 12-14）**：NSGA-II/III＋超体积；剪枝器全家（Hyperband 的 CRC32 分配是理解入口）；重要性评估三族。
- **D5（步 15-16）**：artifacts 与 integration 垫片形态；可视化双后端；最后通读 `optuna/testing/pytest_storages.py:37` 的 `StorageTestCase`（46 用例）反推存储契约。
- 动手命令以 `CONTRIBUTING.md` 为准：`uv sync` 建环境、pre-commit 跑检查、pytest 跑测试。注意 `tests/`、`docs/`、`tutorial/` 未入图，本图谱不含其节点，但它们是跑通贡献流程的必经之地（未入图）。

## 6. 构建与测试

- **依赖**：7 项运行依赖（`pyproject.toml:33-41`）；optional-dependencies 按模块标注用途（如 scipy/torch/greenlet→`optuna/_gp/`，grpcio/protobuf→`optuna/storages/_grpc/`，boto3→artifacts，见 `pyproject.toml:44-103`）。
- **uv 治理**：`exclude-newer = "5 days"` 时间盒（`pyproject.toml:107`），并排除误传到 PyTorch CPU 索引的 `torchvision!=0.27.1+df56172` 歪轮（`pyproject.toml:105-114`，pytorch/vision#9519——`+df56172` 在 PEP 440 排序高于 `+cpu` 导致装错平台轮）。
- **打包**：alembic 迁移脚本与 `py.typed` 必须进 package-data（`pyproject.toml:140-146`）；版本号动态取 `optuna.version.__version__`（`pyproject.toml:137-138`）。
- **静态检查**：`.pre-commit-config.yaml:15-34` 的 mypy 钩子挂 13 个附加类型依赖，排除 `docs|tutorial|alembic|auto_generated`。
- **文档线**：tutorial 目录的 `.py` 由 Sphinx-Gallery 构建期执行生成 rst/ipynb，单篇 timeout ≤180 秒（`CONTRIBUTING.md:126-142`，RTD 限制）；PR 规范明文「首发贡献者主要由 LLM 生成的 PR 默认不收」（`CONTRIBUTING.md:45`）。
- **测试基建**：`optuna/testing/` 的参数化夹具（如 `optuna/testing/storages.py:34` 的 `STORAGE_MODES`）让同一套断言跑遍全部存储后端。

## 7. 设计哲学与坑

1. **define-by-run 的代价与收益**：搜索空间是「跑出来」的，因此才有 IntersectionSearchSpace 这类从历史 trial 反推空间的组件（`optuna/search_space/intersection.py:58`），也才有 fANOVA 对动态空间直接拒绝的取舍（`optuna/importance/_base.py:99-106`）。
2. **存储是一等公民**：同一 `BaseStorage` 契约有四代实现，46 用例的统一合规闸门（`optuna/testing/pytest_storages.py:37`）是契约的唯一真相源；三代后端各有独门雷（Journal 的死锁宽限期、RDB 的非指数退避、gRPC 不支持 Journal 嵌套）。
3. **数值内核自足优先**：为让 TPE 摆脱 SciPy，宁可内嵌 FreeBSD erf 与 SciPy truncnorm 两个文件（`LICENSE_THIRD_PARTY` 只有两条第三方许可，正对应它们）；GP 栈同样自研而非引 BoTorch。
4. **弃用治理激进且留痕**：五分布类、七 TPE 超参、terminator 整模块、NSGA constraints_func 都在 6.0.0/7.0.0 移除线上；读代码时 docstring 与实现打架要先信实现（本仓已知多处，如 `optuna/_hypervolume/wfg.py:116` 写「3 维起用 WFG」而 `optuna/_hypervolume/wfg.py:169-175` 实际 3 维走专用路径）。
5. **默认值反转是本版最大认知坑**：`constant_liar=True` 与单目标 multivariate 默认开（`optuna/samplers/_tpe/sampler.py:345`／`optuna/samplers/_tpe/sampler.py:414-429`），旧教程结论直接作废。
6. **随机态治理**：`LazyRandomState` 把 RNG 推迟到首次访问，防采样器被 deepcopy 后共享同一随机态（`optuna/samplers/_lazy_random_state.py:10-17`）；`GridSampler` 的 `seed=None` 等价固定种子 0 且构造期即 shuffle（`optuna/samplers/_grid.py:130-131`）——分布式复现实验时要心里有数。

## 8. 深入索引

- **explain 12 篇**（同目录 `../explain/`）：01 仓根/分布/CLI；02 Study/Trial/多目标；03 存储抽象与 Journal；04 RDB 与 Alembic；05 gRPC 代理；06 采样器协议与通用族；07 TPE；08 GP；09 NSGA-II/III；10 剪枝与 terminator；11 重要性/工件/集成；12 可视化/测试基建——与图谱层 1-16 一一对应，合计覆盖全部 235 个入图文件。
- **知识图谱**：`/usr-data/data2/repos/pytorch-landscape/repos/optuna/.understand-anything/knowledge-graph.json`（1,276 节点／2,359 边／16 层／16 步导览，validator 0 issues，fingerprints 235 文件 `@0f1cc4c5`）；`onboard-input.json` 为其精简版。
- **既有 DeepWiki 单元**：`讲透宇宙/05-侦/讲透AI-10K/optuna__optuna/`（24 内容页，仅作背景参考，勿直接引用其断言）。
