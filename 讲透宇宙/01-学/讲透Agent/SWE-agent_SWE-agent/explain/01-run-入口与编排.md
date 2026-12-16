# 01 · run 层：CLI 总入口与三层编排

## 一、角色定位

`sweagent/run/` 是整个 SWE-agent 的"指挥塔"。它不做智能决策（那是 agent 层的事），也不直接碰容器（那是 environment 层的事），它负责三件事：把命令行参数变成配置对象、把配置对象变成一次可执行的运行、把一次运行编排成单实例（`run`）或批量（`run-batch`）两种规模。所有用户交互的第一站都在这里——`pyproject.toml:67` 的入口点 `sweagent = "sweagent.run.run:main"` 把 `sweagent` 命令直接绑到 `run.py:70` 的 `main()` 函数上。理解这一层，就理解了 SWE-agent "配置驱动一切" 的哲学：运行器本身没有任何硬编码行为，一切皆 pydantic 配置树的实例化。

## 二、内部结构

**分发器 run.py**。`run.py:37` 的 `get_cli()` 用 argparse 声明了 20 个子命令（`run.py:41-63` 的 choices 列表），包括别名设计——`r`/`run`、`b`/`run-batch`、`i`/`inspect`、`I`/`inspector`。关键手法在 `run.py:88` 注释点破的"Defer imports to avoid unnecessary loading times"：每个分支（如 `run.py:89-96`）都是临 import 临用，`sweagent` 主命令的启动只加载 argparse 本身，子命令各自拖进自己的依赖树。这让 `sweagent --help` 几乎零开销。`__main__.py` 是 `python -m sweagent` 的兼容通道，同样转调 `run.run:main`。

**单实例编排 RunSingle**（`run_single.py:125`）。它的配置类 `RunSingleConfig`（`run_single.py:83`）由四个子配置组成：`env`/`agent`/`problem_statement`/`actions`，外加 `output_dir`。`from_config()`（`run_single.py:164-182`）是标准工厂：加载 .env → 算默认输出目录 → 建目录 → `get_agent_from_config` 造 agent → `SWEEnv.from_config` 造环境 → 按需挂 hook——`run_single.py:178` 无条件挂 `SaveApplyPatchHook`，`run_single.py:179-181` 仅当 `open_pr=True` 时挂 `OpenPRHook`。生命周期方法 `run()`（`run_single.py:188-207`）严格按序：`on_start` → `env.start()` → `on_instance_start` → `agent.run()` → `on_instance_completed` → `on_end` → `save_predictions` → `env.close()`。这是全仓 hook 生命周期的权威时序定义。

**批量编排 RunBatch**（`run_batch.py:137`）。`RunBatchConfig`（`run_batch.py:75`）额外有 `num_workers`（`run_batch.py:87`）、`redo_existing`、`random_delay_multiplier`（`run_batch.py:89-94`）。`main()`（`run_batch.py:240-254`）按 worker 数分流：单 worker 走 `main_single_worker`（顺序循环），多 worker 走 `main_multi_worker`（`run_batch.py:268-289` 的 `ThreadPoolExecutor` + `as_completed`）。收尾必调 `merge_predictions`（`run_batch.py:252`）把每个实例的 `.pred` 合成 `preds.json`。`model_validator`（`run_batch.py:119-130`）拦住了 "evaluate + redo_existing" 的自相矛盾组合；`run_batch.py:163-165` 则禁止 human 模型多 worker 并行——人只有一个。

**检视器双子**。`sweagent i`（`inspector_cli.py:477`）是终端单轨迹查看器；`sweagent I`（`inspector/server.py:344`）起一个零依赖 HTTP 服务（`server.py:320-323` 的 `socketserver.TCPServer`），`server.py:280-288` 的 `check_for_updates` 靠比对 `*.traj` 文件 mtime 实现浏览器端自动刷新。

## 三、外部连接

- **向下依赖 environment 层**：`run_single.py:45` 从 `sweagent.environment.swe_env` 拿 `SWEEnv`/`EnvironmentConfig`，本文只当黑盒，详见第 6 篇。
- **向上依赖 agent 层**：`run_single.py:39` 的 `get_agent_from_config` 是通往 agent 主循环（第 2 篇）的唯一入口。
- **横向连接 hook 体系**：`run_single.py:48-50` 引入 `RunHook`/`CombinedRunHooks`/`SaveApplyPatchHook`/`OpenPRHook`，`run_batch.py:223-233` 还会按需挂 `SweBenchEvaluate`（评测自动化）。
- **配置系统**：`common.py:187` 的 `BasicCLI` 是所有子命令共用的 CLI 引擎，`common.py:194` 默认加载 `CONFIG_DIR/default.yaml`（`CONFIG_DIR` 来自 `__init__.py:40`，可用 `SWE_AGENT_CONFIG_DIR` 环境变量重定位）。
- **swe-rex**：`run_batch.py:48` 直接 import `swerex.deployment.hooks.status`，编排层就已经和执行运行时握手。

## 四、数据流

一次 `sweagent run` 的数据流分四个阶段：

1. **CLI → 配置树**：`BasicCLI.get_config()`（`common.py:227`）四步走——argparse 先抠出 `--config` 文件列表（Step 1，`common.py:230-265`）；再把多个 YAML 逐个 `yaml.safe_load` 后 `merge_nested_dicts` 深合并（Step 3，`common.py:286-314`）；剩余参数交给 pydantic-settings 的 `CliApp.run`（`common.py:323`）实例化 `RunSingleConfig`。校验失败时打印三面板（配置文件来源/CLI 来源/合并结果，`common.py:324-353`），再叠加 `AutoCorrectSuggestion`（`common.py:73`）自动纠错——`run_single.py:104-122` 注册了 `--data_path`/`--repo_path` 这类 0.x 版废弃选项的迁移提示。
2. **配置 → 输出目录命名**：`_get_default_output_dir`（`run_single.py:68-80`）拼出 `trajectories/{user}/{config}__{model}___{problem_id}`；`common.py:366` 把 config 文件列表回写 `config._config_files`，供命名取 `stem`。
3. **运行 → 产物**：`RunSingle.run()` 落三类产物——三层日志文件（`run_single.py:141-147` 为 trace/debug/info 各挂一个 file handler）、`config.yaml` 回放配置（`run_single.py:196-197`）、`.pred` 预测文件（`common.py:370-379` 的 `save_predictions`，SWE-bench 标准格式：`model_name_or_path`/`instance_id`/`model_patch`）。
4. **批量聚合**：`RunBatch._run_instance()`（`run_batch.py:333-374`）内部组装一个 `RunSingleConfig`（`run_batch.py:338-342`）实现"批量的每个实例都是一次单跑"，每实例独立的日志 handler 在 `run_batch.py:411-424` 挂上又在 finally 里拆掉，避免多 worker 日志串线。

## 五、设计决策

**决策一：延迟导入换启动速度**。20 个子命令的依赖差异巨大（inspector 要 HTTP 栈，run-api 要整个 server），`run.py:89` 起的每分支局部 import 是典型的"注册表模式 + 惰性加载"，代价是分支间无法共享已加载模块——对 CLI 工具这是正确取舍。

**决策二：断点续跑以内建为准**。`run_batch.py:376-409` 的 `should_skip` 检查已有 `.traj` 文件：无 exit_status 或 `early_exit` 或空文件直接删除重跑（`run_batch.py:390-405`），有完整状态则跳过。批量任务崩溃后重启命令即可增量续跑，这是长基准评测的工程刚需。

**决策三：随机延迟防惊群**。`run_batch.py:296-297` 在首批任务前 sleep `random() * multiplier * (workers-1)` 秒，注释明言避免容器同时启动打爆 CPU——分布式批处理的朴素但有效防御。

**决策四：异常分层处理**。`run_batch.py:310-331` 的 run_instance 把异常分四类：`KeyboardInterrupt` 抛 `_BreakLoop`（`run_batch.py:133` 内部控制流异常）停止全批；`SystemExit`/`ModelConfigurationError`/`TotalCostLimitExceededError` 视为"环境级致命"也停全批；其余 `Exception` 只记日志跳过该实例继续。多 worker 版（`run_batch.py:281-287`）捕获 Ctrl-C 后 `cancel_futures=True`，让在跑的实例跑完。

**决策五：logger 猴补丁统一品牌**。`__init__.py:20-21` 把 `swerex` 自己的 `get_logger` 替换成 SWE-agent 实现（emoji 🦖），依赖库的日志格式与主程序统一——跨库日志治理的轻手法。

## 六、新人提示

1. 改配置行为先读 `common.py` 而不是子命令：`--config` 合并语义、`--print_config`（`common.py:360-362`）调参利器、`--help_option sweagent.agent.models.LiteLLMModel` 式的定点帮助（`common.py:278-284`）都在 `BasicCLI`。
2. 版本联动的坑：`__init__.py:15` 是 1.1.0，`__init__.py:17` 要求 SWE-ReX ≥ 1.2.0，排查运行时怪象先跑 `sweagent` 的版本打印（`__init__.py:82` 会同时给出两边的 commit hash）。
3. `TRAJECTORY_DIR`（`__init__.py:46`）默认在仓库根的 `trajectories/`，CI 环境务必用环境变量改走，否则批跑产物会污染工作区。
4. 想嵌自己的编排（如 GUI 后端），不要 fork CLI，直接学 `run_batch.py:338-342`：构造 `RunSingleConfig` 后走 `RunSingle`，hook 注入点已备好。
5. `RunSingleConfig` 的 `model_config` 带 `env_prefix="SWE_AGENT_"`（`run_single.py:97`），所有字段都能用环境变量覆盖——但注意 YAML 与环境变量的优先级细节以 pydantic-settings 文档为准，别凭直觉。
