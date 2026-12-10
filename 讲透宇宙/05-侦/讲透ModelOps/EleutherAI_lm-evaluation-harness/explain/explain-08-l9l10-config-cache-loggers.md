# explain-08 · 运行配置与缓存/结果记录（图谱层 9＋层 10，11 文件）

## 角色定位

层 9 是「评测行为的声明层」：`EvaluatorConfig`（`lm_eval/config/evaluate_config.py:35`，505 行）描述一次评测怎么跑（seed、bootstrap、limit），`TaskConfig`（`lm_eval/config/task.py:82`，218 行）与 `GroupConfig`（`lm_eval/config/group.py:47`，123 行）描述任务与组的 YAML 语义——它们是层 4 `ConfigurableTask`（`lm_eval/api/task.py:618`）的驱动数据。层 10 是「可复现层」：`EvaluationTracker`（`lm_eval/loggers/evaluation_tracker.py:123`）把配置、样本、结果三件套落盘成可追溯目录；`cache.py` 提供进程内 pickle 缓存；wandb/trackio 两个 logger 把数字推到外部面板。两层合起来回答「这次评测是什么配置、能复现吗、产物在哪」。

## 内部结构

- **`lm_eval/config/__init__.py`（6 行）**：三个 re-export（`lm_eval/config/__init__.py:1`）加 `__all__`（`lm_eval/config/__init__.py:6`）——配置层的门面。
- **evaluate_config（505 行）**：`EvaluatorConfig`（`lm_eval/config/evaluate_config.py:35`）是 simple_evaluate 全部行为开关的数据类：random seed、bootstrap 迭代数、`log_samples`/`output_path` 落盘口径等；`metadata` 字段（`lm_eval/config/evaluate_config.py:206`）收自由格式标签随结果存档；`process_tasks`（`lm_eval/config/evaluate_config.py:399`）按配置里的 include/exclude/task_regex 过滤任务清单。
- **config/task（218 行）**：`TaskConfig(dict)`（`lm_eval/config/task.py:82`）直接继承 dict——YAML 加载后既是属性访问又是字典；`fewshot_delimiter` 默认双换行（`lm_eval/config/task.py:113`）、`metric_list`（`lm_eval/config/task.py:118`）声明指标及其聚合口径。
- **config/group（123 行）：`GroupConfig`（`lm_eval/config/group.py:47`）**，其 docstring（`lm_eval/config/group.py:10`-`lm_eval/config/group.py:12`）给出组 YAML 的 `aggregate_metric_list` 样例——跨任务聚合的权重与指标都写在这里。
- **caching（88 行）**：`lm_eval/caching/__init__.py` 是 0 行空文件（命名空间占位）；`lm_eval/caching/cache.py:34` 的 `_cache_file_path` 定位缓存文件，`load_from_cache`（`lm_eval/caching/cache.py:53`）/`save_to_cache`（`lm_eval/caching/cache.py:67`）/`delete_cache`（`lm_eval/caching/cache.py:78`）三件套做 pickle 读写清。
- **loggers（4 文件＋3 行门面）**：`EvaluationTracker`（`lm_eval/loggers/evaluation_tracker.py:123`，586 行模块）聚合 `GeneralConfigTracker`（`lm_eval/loggers/evaluation_tracker.py:38`，init 在 `lm_eval/loggers/evaluation_tracker.py:70`）——后者专门记账 git commit、Python 版本、模型参数量等环境元数据；tracker 自己的 `__init__`（`lm_eval/loggers/evaluation_tracker.py:130`）组装输出目录。`WandbLogger`（`lm_eval/loggers/wandb_logger.py:24`，360 行模块）在 `lm_eval/loggers/wandb_logger.py:58` 调 `wandb.init`（已初始化则直接附加，见 `lm_eval/loggers/wandb_logger.py:25` 的构造器注释）；`TrackioLogger`（`lm_eval/loggers/trackio_logger.py:102`，200 行模块，init 在 `lm_eval/loggers/trackio_logger.py:103`）是本地可视化后端。
- **loggers/utils（落盘辅助）**：`remove_none_pattern`（`lm_eval/loggers/utils.py:15`）清洗 None 字符串；不可序列化对象降级 `_handle_non_serializable`（`lm_eval/loggers/utils.py:37`）；git 提交追踪 `get_commit_from_path`（`lm_eval/loggers/utils.py:60`）与 `get_git_commit_hash`（`lm_eval/loggers/utils.py:87`）；`add_env_info`（`lm_eval/loggers/utils.py:101`）与 `add_tokenizer_info`（`lm_eval/loggers/utils.py:135`）往结果 dict 注环境与 tokenizer 元数据。

## 外部连接

- **喂给契约层**：`ConfigurableTask.__init__`（`lm_eval/api/task.py:623`）消费 `TaskConfig`；组聚合读 `GroupConfig`（`lm_eval/api/group.py:183` 的 aggregate）。
- **主循环消费**：`simple_evaluate`（`lm_eval/evaluator.py:55`）的参数面就是 `EvaluatorConfig` 的镜像；请求缓存开启时模型被 `CachingLM` 包装（`lm_eval/evaluator.py:281`），落 SqliteDict（`lm_eval/api/model.py:275`）。
- **CLI 对接**：`lm-eval` 的 `--output_path`/`--log_samples`/`--wandb_args`/`--wandb_config_args`/`--trackio_args`/`--hf_hub_log_args` 等旗标（`lm_eval/_cli/run.py:49` 起的参数组）最终都汇到 tracker 与 logger 的构造。
- **下游产物**：tracker 落盘的 `results_*.json`/`samples_*.json` 被 `scripts/make_table_results.py:16` 的 `make_table` 与 `scripts/zeno_visualize.py:54` 消费——结果 JSON 是脚生态的输入格式。

## 数据流

一次 `lm-eval --output_path=...` 的记录流：CLI 参数 → `EvaluatorConfig` 字段 → `EvaluationTracker`（`lm_eval/loggers/evaluation_tracker.py:130`）在评测前用 `GeneralConfigTracker`（`lm_eval/loggers/evaluation_tracker.py:70`）抓 git hash（经 `lm_eval/loggers/utils.py:87`）与环境 → 评测中样本级 `log_samples` 攒在内存 → 评测后 tracker 把 results dict 序列化（不可序列化对象走 `lm_eval/loggers/utils.py:37` 降级成字符串/整数）、`add_env_info`（`lm_eval/loggers/utils.py:101`）补系统指纹 → 写入按日期/时间戳分桶的输出目录；开 wandb 则 `WandbLogger`（`lm_eval/loggers/wandb_logger.py:24`）把同一 dict 推到面板。缓存流独立：`load_from_cache`/`save_to_cache`（`lm_eval/caching/cache.py:53`/`lm_eval/caching/cache.py:67`）服务中间产物复用，与 `CachingLM` 的请求级 SQLite 缓存（`lm_eval/api/model.py:289`）分属两层——前者缓存计算结果对象，后者缓存模型响应。

## 设计决策

- **配置即数据类＋dict 双面**：`TaskConfig(dict)`（`lm_eval/config/task.py:82`）让 YAML 树不经转换直接当配置用，代价是 IDE 补全与类型检查失效。
- **三 config 分家**：evaluator/task/group 三类配置各有文件，避免层 4 的 `task.py`（1,808 行）再膨胀——契约（怎么执行）与配置（执行什么参数）分离。
- **GeneralConfigTracker 独立成类**（`lm_eval/loggers/evaluation_tracker.py:38`）：环境元数据的采集与业务 tracker 解耦，任何落盘器都能复用——可复现性（同 commit＋同配置＋同 seed）被当成一等公民。
- **logger 接口化、面板插件化**：wandb 与 trackio 平级（`lm_eval/loggers/wandb_logger.py:24`/`lm_eval/loggers/trackio_logger.py:102`），经字符串参数注入而非继承——加新面板不动主循环。
- **pickle 缓存的克制**：`lm_eval/caching/cache.py` 只做三函数的薄层，不上 TTL/版本管理——它缓存的是低价值中间件，脏读代价被刻意留在使用方。

## 新人提示

复现别人的数字先看输出目录里 tracker 落的 `results_*.json` 头部——`GeneralConfigTracker`（`lm_eval/loggers/evaluation_tracker.py:38`）记的 git hash 与 seed 比论文附录可靠。`log_samples` 必开：出分异常时 `samples_*.json` 里每条 Instance 的 `resps`/`filtered_resps` 是第一现场，不开就只能重跑。wandb 集成注意 `lm_eval/loggers/wandb_logger.py:58` 的 `wandb.init` 只在无活跃 run 时调用——嵌套实验（外层已 init）会直接附加到外层 run，面板混线是常见坑。改任务 YAML 不生效时确认不是缓存：任务缓存无、但请求缓存（`lm_eval/evaluator.py:281` 的 `CachingLM`，SQLite 落盘）会跨运行复用模型响应，`--cache_requests true` 改回 `false` 或删库文件才见新结果。tracker 的日期分桶目录名带时间戳，写脚本批处理结果时用 glob 而不是拼路径。
