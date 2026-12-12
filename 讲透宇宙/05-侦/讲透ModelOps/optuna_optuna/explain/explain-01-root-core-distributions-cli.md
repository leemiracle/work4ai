# 01 仓根配置、门面、工具、分布与 CLI（图谱层 1＋层 2，26 文件）

## 1. 角色定位

这一组是 Optuna 的「地基与门面」：仓根 10 个治理文件（pyproject.toml、.pre-commit-config.yaml、.readthedocs.yml、MANIFEST.in、CITATION.cff、README.md、CONTRIBUTING.md、CODE_OF_CONDUCT.md、SECURITY.md、LICENSE_THIRD_PARTY）决定工程怎么构建、检查与发声；包内 16 个文件（`optuna/__init__.py`、`optuna/cli.py`、`optuna/distributions.py` 等）定义公共 API、参数分布词汇表与横切机制（弃用、实验性、导入延迟、日志、进度条）。下游所有子系统——采样器、存储、剪枝、可视化——都以 `optuna/distributions.py:31` 的 `BaseDistribution` 族为共同语言，以 `optuna/exceptions.py:1` 的 `OptunaError` 族为共同错误通道。

## 2. 内部结构

**分布词汇表**（`optuna/distributions.py`，765 行）：三大现役族——`FloatDistribution`（`optuna/distributions.py:109`）、`IntDistribution`（`optuna/distributions.py:310`）、`CategoricalDistribution`（`optuna/distributions.py:470`），外加 `json_to_distribution` 反序列化入口（`optuna/distributions.py:565`）。五个旧类 `UniformDistribution`（`optuna/distributions.py:201`）、`LogUniformDistribution`（`optuna/distributions.py:228`）、`DiscreteUniformDistribution`（`optuna/distributions.py:255`）、`IntUniformDistribution`（`optuna/distributions.py:396`）、`IntLogUniformDistribution`（`optuna/distributions.py:430`）全是现役类的弃用薄壳，统一挂 `deprecated_class("3.0.0", "6.0.0")`。

**异常族**（`optuna/exceptions.py`）：`OptunaError`（`optuna/exceptions.py:1`，类体只有 `pass`）之下挂 `TrialPruned`（`optuna/exceptions.py:7`，用户目标函数 raise 它来触发剪枝）、`CLIUsageError`（`optuna/exceptions.py:57`）、`StorageInternalError`（`optuna/exceptions.py:66`）、`DuplicatedStudyError`（`optuna/exceptions.py:75`）；`UpdateFinishedTrialError(OptunaError, RuntimeError)`（`optuna/exceptions.py:84`）是全仓唯一多继承异常，双继承让旧代码 `except RuntimeError` 也能接住。

**横切机制四件**：弃用装饰器 `deprecated_func`／`deprecated_class`（`optuna/_deprecated.py:54`／`optuna/_deprecated.py:121`）；实验性装饰器 `experimental_func`／`experimental_class`（`optuna/_experimental.py:50`／`optuna/_experimental.py:90`），后者在 `optuna/_experimental.py:109-124` 用 `setattr(cls, "__init__", wrapped_init)` 把告警推迟到实例化而非 import 时触发；延迟导入 `try_import()` 上下文（`optuna/_imports.py:101`）与 `_LazyImport`（`optuna/_imports.py:111`）让可选依赖缺失不打断 import；统一告警出口 `optuna_warn`（`optuna/_warnings.py:12`）。日志自成体系（`optuna/logging.py:82` 的 `get_logger`），不污染根 logger。

**门面与 CLI**：`optuna/__init__.py` re-export 25 项公共名（`optuna/__init__.py:16-24` 可见 `create_study`／`Study`／`Trial` 等）；`optuna/version.py:1` 钉着 `__version__ = "5.1.0.dev"`。`optuna/cli.py`（1,005 行）以 `_BaseCommand`（`optuna/cli.py:273`）为基类，`_COMMANDS` 表注册 11 条子命令（`optuna/cli.py:814-826`：create-study、delete-study、study set-user-attr、study-names、studies、trials、best-trial、best-trials、storage upgrade、ask、tell），入口 `main`（`optuna/cli.py:977`）由 `pyproject.toml:131-132` 的 `[project.scripts]` 挂到 `optuna` 命令。

## 3. 外部连接

向上，`Study`／`create_study`／`distributions`／`exceptions` 等 25 个名字（`optuna/__init__.py` `__all__`）是用户与上层框架（含 19 个 `optuna/integration/` 垫片）看到的全部公共面。向下，`optuna/distributions.py` 的分布对象被 `optuna/_transform.py:18` 的 `_SearchSpaceTransform` 变换后喂给全部采样器，也经 `json_to_distribution`（`optuna/distributions.py:565`）进出各存储后端；`optuna/_callbacks.py:15` 的 `MaxTrialsCallback` 消费 `Study.optimize` 生命周期；`optuna/progress_bar.py:32` 的 `_ProgressBar`（配 `optuna/progress_bar.py:20` 的 `_TqdmLoggingHandler`）挂在 `optuna/study/_optimize.py` 主循环上。工具件 `optuna/_convert_positional_args.py:39` 的 `convert_positional_args` 在 artifacts 等 API 维护 v4 前位置参数兼容。

## 4. 数据流

一次 CLI ask-and-tell 的样例流：`optuna` 命令 → `main`（`optuna/cli.py:977`）查 `_COMMANDS` 表 → `_Ask`（`optuna/cli.py:655`）按 `--storage` 建存储、load study 并 ask 一个 trial，参数以分布对象（`optuna/distributions.py`）序列化进存储；`_Tell`（`optuna/cli.py:760`）回写目标值与状态。库内路径同理：`suggest_float` 产出 `FloatDistribution` → `_SearchSpaceTransform` 连续化 → 采样器给值 → 反变换回用户空间。导入侧，缺依赖的可选模块经 `try_import()`（`optuna/_imports.py:101`）延迟到首次使用才抛 `ImportError`，进程不因缺 matplotlib/torch 而起不来。

## 5. 设计决策

1. **CLI 不隐式建 study**：`_Ask` 自 v4.0.0 起 load 失败直接 KeyError 并提示先跑 `create-study`（`optuna/cli.py:736-740`）——隐式建库会让脚本在错误存储 URL 下静默生成空 study，显式失败更安全。
2. **弃用类名「接受但隐藏」**：`optuna/cli.py:829-843` 的 `_parse_storage_class_without_suggesting_deprecated_choices` 仍认 `JournalFileStorage`／`JournalRedisStorage`，但报错文案只列三个新名——兼容旧脚本的同时不引导新用户用旧名。
3. **实验性告警延迟触发**（`optuna/_experimental.py:109-124`）：import 期告警会被测试框架一次性过滤掉，实例化期告警才能真实到达用户。
4. **多继承异常的唯一性**：`UpdateFinishedTrialError` 双继承（`optuna/exceptions.py:84`）是历史兼容的特例，其余异常一律单继承 `OptunaError`，异常树保持扁平。
5. **构建治理**：7 项运行依赖极简（`pyproject.toml:33-41`），可选依赖按模块注释（PyYAML 仅 CLI 用，`pyproject.toml:40`）；uv 设 `exclude-newer = "5 days"` 时间盒并排除 `torchvision!=0.27.1+df56172` 歪轮（`pyproject.toml:105-114`）；alembic 迁移脚本与 `py.typed` 必须进 package-data（`pyproject.toml:140-146`）；mypy 钩子挂 13 个类型桩并排除 `docs|tutorial|alembic|auto_generated`（`.pre-commit-config.yaml:15-34`）；RTD 构建（`.readthedocs.yml:8-14`）锁 ubuntu-22.04＋Python 3.12＋optipng/graphviz；sdist 打包规则在 `MANIFEST.in:1`（graft tests）。
6. **社区治理**：`README.md:28-30` 宣告 v5.0.0 与 Rustuna v0.1.0；`CONTRIBUTING.md:45` 明文 LLM 生成首发 PR 默认不收；`CITATION.cff:1-5` 提供 citable 元数据；`LICENSE_THIRD_PARTY` 仅两条（SciPy BSD-3 与 fdlibm SunPro），正对应 TPE 的两个内嵌数值文件。

## 6. 新人提示

- 读代码从 `optuna/__init__.py` 的 25 项 `__all__` 顺藤摸瓜最快；`optuna/_typing.py` 只有 18 行（`optuna/_typing.py:1` 起，`__all__` 单项 `JSONSerializable`），别在这找类型体系。
- 五个旧分布类只是薄壳，任何 `suggest_uniform` 老代码都会走到现役类实现；新代码直接用 `suggest_float(log=True)` 一套。
- `ExperimentalWarning`（`optuna/exceptions.py:93`）默认不是 Python 的 `DeprecationWarning` 血统，不会被 `-W error::DeprecationWarning` 拦住，实验性 API 要自己盯。
- 改 CLI 时先跑 `optuna --help` 心算 `_COMMANDS` 表（`optuna/cli.py:814-826`）；`storage upgrade` 子命令是 RDB 迁移的手动入口。
- `tests/`（未入图）下有 CLI 专项测试；贡献流程以 `CONTRIBUTING.md` 为准（uv sync＋pre-commit＋pytest）。
