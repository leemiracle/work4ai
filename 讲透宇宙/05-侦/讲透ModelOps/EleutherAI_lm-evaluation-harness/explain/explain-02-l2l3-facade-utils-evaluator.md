# explain-02 · 包门面、公共工具与评测主循环（图谱层 2＋层 3，7 文件）

## 角色定位

这两层是 `lm_eval` 包的「脸面与心脏」：层 2 三文件（`lm_eval/__init__.py` 29 行、`lm_eval/__main__.py` 14 行、`lm_eval/utils.py` 927 行）定义包如何被导入、命令行如何启动、全仓共用哪些工具；层 3 四文件（`lm_eval/evaluator.py` 714 行、`lm_eval/evaluator_utils.py` 540 行、`lm_eval/result_schema.py` 217 行、`lm_eval/defaults.py` 51 行）是评测编排的心脏——`simple_evaluate`/`evaluate` 两个函数串起「模型实例化→任务装载→请求执行→过滤打分→组树聚合→结果落盘」全程。上层模块（API 契约、全部模型后端、CLI）都回落到层 2 的工具函数；层 3 则向下消费 API 契约与任务目录，产物流向结果记录层。

## 内部结构

- **`lm_eval/__init__.py`（29 行）**：导入即设两个 HF 传输环境变量——`HF_XET_HIGH_PERFORMANCE=1`（`lm_eval/__init__.py:11`）与 `find_spec("hf_transfer")` 探测到时设 `HF_HUB_ENABLE_HF_TRANSFER=1`（`lm_eval/__init__.py:12`）；核心是 `lm_eval/__init__.py:17` 的 `__getattr__` 惰性导出——只有 `evaluate` 与 `simple_evaluate` 两个名字会触发 `from lm_eval.evaluator import ...`，其余属性访问抛 `AttributeError`（`lm_eval/__init__.py:26`），`__all__` 收在 `lm_eval/__init__.py:29`。
- **`lm_eval/__main__.py`（14 行）**：`python -m lm_eval` 入口，`cli_evaluate`（`lm_eval/__main__.py:5`）依次 `setup_logging`→构造 `HarnessCLI`→`parse_args`→`execute`（`lm_eval/__main__.py:7`）。
- **`lm_eval/utils.py`（927 行）**：五族工具——日志（`_LMEvalFormatter` `lm_eval/utils.py:35`、`setup_logging` `lm_eval/utils.py:68`）；k=v 参数解析族（`escaped_split` `lm_eval/utils.py:133`、`handle_arg_string` `lm_eval/utils.py:156`、`simple_parse_args_string` `lm_eval/utils.py:224`——`--model_args` 直通后端构造器的底座）；滚动窗口族（`get_rolling_token_windows` `lm_eval/utils.py:335`、`make_disjoint_window` `lm_eval/utils.py:378`，九个引擎后端共用的 PPL 窗口切分）；结果表（`EnhancedJSONEncoder` `lm_eval/utils.py:386`、`Reorderer` `lm_eval/utils.py:398`、`make_table` `lm_eval/utils.py:479`）；杂项（`hash_string` `lm_eval/utils.py:129`、`positional_deprecated` `lm_eval/utils.py:566`、YAML `!function` 的 `import_function` `lm_eval/utils.py:589`、分布式迭代器 `create_iterator` `lm_eval/utils.py:627`）。
- **`lm_eval/evaluator.py`（714 行）**：`simple_evaluate`（`lm_eval/evaluator.py:55`-`lm_eval/evaluator.py:425`）管杂务——模型实例化（`get_model`＋`create_from_arg_string`，调用点 `lm_eval/evaluator.py:257`）、rank 缓存包裹 `CachingLM`（`lm_eval/evaluator.py:281`）、`TaskManager` 装载（`lm_eval/evaluator.py:302`）、`predict_only` 时 `override_metric("bypass")`（`lm_eval/evaluator.py:324`）、种子四路设置（`lm_eval/evaluator.py:341` 起的 random/numpy/torch/fewshot）；然后委托 `evaluate`（`lm_eval/evaluator.py:429`）。`evaluate` 的执行核心一句话：按请求类型 `getattr(lm, reqtype)(cloned_reqs)`（`lm_eval/evaluator.py:600`），响应写回 `req.resps`（`lm_eval/evaluator.py:604`）；随后 `apply_filters`（调用点 `lm_eval/evaluator.py:615`）→`process_results`（调用点 `lm_eval/evaluator.py:639`）；多 rank 时 padding＋`gather_object` 归集（`lm_eval/evaluator.py:671`-`lm_eval/evaluator.py:701`），rank 0 组装 `EvalResults`。多模态白名单校验也在这一层（只认 `hf-multimodal`/`vllm-vlm`，报错文案 `lm_eval/evaluator.py:531`）。
- **`lm_eval/evaluator_utils.py`（540 行）**：聚合管线——单任务累加器 `ResultAcc`（`lm_eval/evaluator_utils.py:29`）与全局收集器 `EvalAcc`（`lm_eval/evaluator_utils.py:99`，`collect` 在 `lm_eval/evaluator_utils.py:120`）；`_compute_task_aggregations`（`lm_eval/evaluator_utils.py:173`）逐任务算 mean/std/stderr；`aggregate_groups`（`lm_eval/evaluator_utils.py:301`）配合 `_collect_groups_bottom_up`（`lm_eval/evaluator_utils.py:345`）沿组树自底向上聚合；总入口 `_process_results`（`lm_eval/evaluator_utils.py:375`）。
- **`lm_eval/result_schema.py`（217 行）**：输出模式以 TypedDict 定义——顶层 `EvalResults`（`lm_eval/result_schema.py:19`）、`_TaskMetrics`（`lm_eval/result_schema.py:110`）、`_SampleCount`（`lm_eval/result_schema.py:131`）、`_EvalConfig`（`lm_eval/result_schema.py:141`）、`SampleResult`（`lm_eval/result_schema.py:163`）。
- **`lm_eval/defaults.py`（51 行）**：`DEFAULT_MAX_LENGTH=2048`（`lm_eval/defaults.py:5`）、`DEFAULT_MAX_GEN_TOKS=256`（`lm_eval/defaults.py:6`）、`DEFAULT_RANDOM_SEED=0`/`DEFAULT_OTHER_SEED=1234`（`lm_eval/defaults.py:7`、`lm_eval/defaults.py:8`）；环境开关助手 `_strtobool`（`lm_eval/defaults.py:13`）与 `_envbool`（`lm_eval/defaults.py:25`）。

## 外部连接

- 入口链：`pyproject.toml:45` 双控制台脚本 → `lm_eval/__main__.py:5` → 层 12 的 `lm_eval/_cli/run.py:361` 的 `_execute` → 延迟导入本层 `simple_evaluate`（`lm_eval/_cli/run.py:382`）。
- 下游消费：`simple_evaluate` 调层 4 的 `get_model`（`lm_eval/api/registry.py:613`）与 `TaskManager`（`lm_eval/tasks/manager.py:37`）；`evaluate` 对 `Instance` 四种请求类型分发（`lm_eval/api/instance.py:5`），后端按 `LM` 契约响应（`lm_eval/api/model.py:40`）。
- 工具反哺：`get_rolling_token_windows`（`lm_eval/utils.py:335`）被 HF 系与引擎系后端的 `loglikelihood_rolling` 共用；`import_function`（`lm_eval/utils.py:589`）是任务 YAML `!function` 标签的解析器（层 13 的 `lm_eval/tasks/_yaml_loader.py:27` 也有一套带模块缓存的实现）。
- 结果出口：`EvalResults`（`lm_eval/result_schema.py:19`）交给层 10 的 `EvaluationTracker`（`lm_eval/loggers/evaluation_tracker.py:123`）落盘。

## 数据流

一次评测的单向流：CLI 旗标 →（`lm_eval/_cli/run.py:370` 收进 `EvaluatorConfig`）→ `simple_evaluate`（`lm_eval/evaluator.py:55`）实例化模型与任务 → `evaluate`（`lm_eval/evaluator.py:429`）对每个任务 `build_all_requests`（`lm_eval/api/task.py:268`）产出 Instance 桶 → 逐桶调后端（`lm_eval/evaluator.py:600`）→ 过滤（`lm_eval/evaluator.py:615`）→ 打分（`lm_eval/evaluator.py:639`）→ `EvalAcc.collect`（`lm_eval/evaluator_utils.py:120`）逐任务收 `ResultAcc` → 组树自底向上聚合（`lm_eval/evaluator_utils.py:345`）→ `EvalResults` → 落盘。种子流独立成支：四路种子从 `DEFAULT_SEED=[0,1234,1234,1234]`（`lm_eval/config/evaluate_config.py:31`）出发，在 `simple_evaluate` 内依次设 random/numpy/torch 与 fewshot 种子。

## 设计决策

- **包门面零依赖**：`__getattr__`（`lm_eval/__init__.py:17`）让 `import lm_eval` 不触发 evaluator/torch 导入——`lm-eval --help` 秒开是全仓「惰性导入」哲学的起点（与 `lm_eval/_cli/run.py:382` 的函数内导入呼应）。
- **执行分桶而非逐请求**：`evaluate` 按请求类型批量分发（`lm_eval/evaluator.py:600`），让后端可以整批前向——这是 vLLM/SGLang 连续批处理收益的前提。
- **两级结果容器**：`ResultAcc`（`lm_eval/evaluator_utils.py:29`）管单任务样本流，`EvalAcc`（`lm_eval/evaluator_utils.py:99`）管任务字典与组树——样本级与聚合级关注点分离。
- **TypedDict 而非 dataclass**（`lm_eval/result_schema.py:19`）：输出 schema 要直接 `json.dumps`，TypedDict 零转换成本且类型检查器友好。
- **常量收口**（`lm_eval/defaults.py:5`）：避免魔法数散落各后端；但注意后端各自有 `max_length` 参数可覆写，默认值只是兜底。
- **`positional_deprecated`**（`lm_eval/utils.py:566`）：把 `simple_evaluate`/`evaluate`（`lm_eval/evaluator.py:55`/`lm_eval/evaluator.py:429` 的装饰器）从位置参数迁移到关键字参数的软过渡手段。

## 新人提示

读主循环别从 `simple_evaluate` 头部顺读——它前 180 行全是参数预处理；直接跳 `lm_eval/evaluator.py:429` 的 `evaluate`，先看 `lm_eval/evaluator.py:600` 那一行分发与 `lm_eval/evaluator.py:639` 的打分循环，再回头看 `simple_evaluate` 的杂务。调试「为什么我的任务是 0 分」时依次查：fewshot 上下文（`lm_eval/api/task.py:933`）、过滤管道（`lm_eval/api/task.py:1160`）、`process_results`（`lm_eval/api/task.py:1455`）。改聚合逻辑务必读 `lm_eval/evaluator_utils.py:345` 的自底向上遍历——组树的 `aggregate_metric_list` 顺序决定父组分数。`lm_eval/utils.py` 是「写新代码前先查有没有现成的」目录：哈希、k=v 解析、窗口切分、JSON 编码全在这里。
