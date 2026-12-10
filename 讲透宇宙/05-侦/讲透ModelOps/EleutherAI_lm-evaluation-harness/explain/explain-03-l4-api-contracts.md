# explain-03 · API 契约层（图谱层 4，10 文件）

## 角色定位

`lm_eval/api/` 定义评测世界的全部名词：一次请求长什么样（Instance）、一个模型必须会什么（LM/TemplateLM）、一个任务如何产请求与打分（Task/ConfigurableTask）、组件如何注册（六大 Registry）、指标如何算（metrics）、任务组如何聚合（group）、few-shot 如何采样（samplers）。主循环（层 3）与 32 个模型后端（层 5/6/7）全部对着这套契约编程——这是本仓「内核稳定、后端插件化」的支点。十文件共约 4,700 行，其中 `lm_eval/api/task.py`（1,808 行）独占三分之一。

## 内部结构

- **`lm_eval/api/instance.py`（38 行）**：`OutputType` 四值 Literal（`lm_eval/api/instance.py:5`：`loglikelihood`/`loglikelihood_rolling`/`generate_until`/`multiple_choice`）＋`Instance` dataclass（`lm_eval/api/instance.py:11`）。全系统的请求货币。
- **`lm_eval/api/model.py`（571 行）**：`LM(abc.ABC)`（`lm_eval/api/model.py:25`）三大抽象方法 `loglikelihood`（`lm_eval/api/model.py:40`）、`loglikelihood_rolling`（`lm_eval/api/model.py:58`）、`generate_until`（`lm_eval/api/model.py:100`），外加分布式原语与 `create_from_arg_string`（`lm_eval/api/model.py:131`）/`create_from_arg_obj`（`lm_eval/api/model.py:149`）两个工厂；`CacheHook`（`lm_eval/api/model.py:260`）与 `CachingLM`（`lm_eval/api/model.py:275`）用 `SqliteDict(cache_db, autocommit=True)`（`lm_eval/api/model.py:289`）做响应缓存代理；`TemplateLM`（`lm_eval/api/model.py:356`）在 LM 之上补 tokenize 与「上下文＋续写」打分样板，是引擎后端的中间基类。
- **`lm_eval/api/task.py`（1,808 行）**：`Task`（`lm_eval/api/task.py:64`）是抽象骨架——`build_all_requests`（`lm_eval/api/task.py:268`，含缓存键 `lm_eval/api/task.py:288`）对每个文档调 `fewshot_context`（调用点 `lm_eval/api/task.py:337`）与 `construct_requests`（调用点 `lm_eval/api/task.py:350`）；`doc_to_text`/`doc_to_target`/`process_results` 等抽象方法在 `lm_eval/api/task.py:382` 起。`ConfigurableTask`（`lm_eval/api/task.py:618`）是 YAML 驱动实现，覆写 `fewshot_context`（`lm_eval/api/task.py:933`）、`apply_filters`（`lm_eval/api/task.py:1160`）、`doc_to_target`（`lm_eval/api/task.py:1236`）、`construct_requests`（`lm_eval/api/task.py:1362`）、`process_results`（`lm_eval/api/task.py:1455`）。`MultipleChoiceTask`（`lm_eval/api/task.py:1688`）与 `PerplexityTask`（`lm_eval/api/task.py:1735`）是旧式便捷子类。
- **`lm_eval/api/registry.py`（884 行）**：`Registry` 泛型类（`lm_eval/api/registry.py:270`）统一存「名字→类/函数＋元数据」；六个实例（`lm_eval/api/registry.py:540`-`lm_eval/api/registry.py:545`：model/filter/aggregation/metric/metric_agg/higher_is_better）；`DEFAULT_METRIC_REGISTRY`（`lm_eval/api/registry.py:571`）按请求类型给缺省指标；注册器 `register_model`（`lm_eval/api/registry.py:587`）、`register_filter`（`lm_eval/api/registry.py:650`）、`register_metric`（`lm_eval/api/registry.py:707`）、`register_aggregation`（`lm_eval/api/registry.py:780`）；取件 `get_model`（`lm_eval/api/registry.py:613`，空表时自动 `import lm_eval.models`，`lm_eval/api/registry.py:627`）与 `get_filter`（`lm_eval/api/registry.py:675`）。**本版没有 `register_task`**——`scripts/make_table_tasks.py:33` 与 `scripts/get_prompts.py:11` 引用的 `TASK_REGISTRY` 是遗留死引用。
- **`lm_eval/api/metrics.py`（695 行）**：指标/聚合注册中枢。`mean`（`lm_eval/api/metrics.py:34`）、`weighted_perplexity`（`lm_eval/api/metrics.py:52`）、`bits_per_byte`（`lm_eval/api/metrics.py:57`）等是带 `@register_aggregation` 的两行函数——「指标名即注册名」，YAML 里写 `metric: acc` 就是查这张表。
- **`lm_eval/api/group.py`（407 行）**：`Group`（`lm_eval/api/group.py:34`）直接持有子任务/子组引用，`aggregate`（`lm_eval/api/group.py:183`）按 `agg_metric_list` 做跨叶聚合；`ConfigurableGroup`（`lm_eval/api/group.py:346`）是 `@deprecated` 的 YAML 包装层。
- **`lm_eval/api/samplers.py`（144 行）**：`SAMPLER_REGISTRY` 只有 `default`/`first_n` 两键（`lm_eval/api/samplers.py:132`）；`BalancedSampler`/`ManualSampler` 的 `sample` 直接 `raise NotImplementedError`（`lm_eval/api/samplers.py:118`）——是存根。
- **小件**：`lm_eval/api/filter.py` 的 `Filter(ABC)`（`lm_eval/api/filter.py:8`）与 `FilterEnsemble`（`lm_eval/api/filter.py:34`）定义过滤契约；`lm_eval/api/utils.py`（100 行）的 `Message`（`lm_eval/api/utils.py:33`）与 `multiturn_to_singleturn`（`lm_eval/api/utils.py:65`）服务聊天式任务格式化。

## 外部连接

- **被主循环消费**：`evaluate` 对 Instance 四类型分发（`lm_eval/evaluator.py:600`）；`build_all_requests`（`lm_eval/api/task.py:268`）由主循环逐任务调用。
- **被后端消费**：所有后端继承 `LM` 或 `TemplateLM`（如 `lm_eval/models/huggingface.py:62` 的 `HFLM(TemplateLM)`、`lm_eval/models/api_models.py:105` 的 `TemplateAPI`）；`@register_model`（`lm_eval/api/registry.py:587`）是装饰器注册通道。
- **被配置层喂**：`ConfigurableTask` 的行为由层 9 的 `TaskConfig`（`lm_eval/config/task.py:82`）驱动；组配置来自 `GroupConfig`（`lm_eval/config/group.py:47`）。
- **过滤层实现契约**：层 8 的 13 个注册过滤器（含 1 个存根）全部继承 `Filter`（`lm_eval/api/filter.py:8`），由 `ConfigurableTask.apply_filters`（`lm_eval/api/task.py:1160`）经 `FilterEnsemble` 串接。

## 数据流

任务侧的单向流：YAML 文件 →（层 13 `TaskFactory`，`lm_eval/tasks/_factory.py:25`）构造 `TaskConfig` → `ConfigurableTask.__init__`（`lm_eval/api/task.py:623`）解析 doc_to_text/target/metrics/filter_list → 评测时 `build_all_requests`（`lm_eval/api/task.py:268`）逐文档产 `Instance`（`lm_eval/api/instance.py:11`）→ 后端执行 → `apply_filters`（`lm_eval/api/task.py:1160`）→ `process_results`（`lm_eval/api/task.py:1455`）查 metrics 注册表算分 → `Group.aggregate`（`lm_eval/api/group.py:183`）沿组树上卷。模型侧的注册流：装饰器/`MODEL_MAPPING`/插件三通道把类塞进 model Registry（`lm_eval/api/registry.py:540`），主循环按 `--model` 名经 `get_model`（`lm_eval/api/registry.py:613`）取出。

## 设计决策

- **四请求类型是全系统的窄腰**（`lm_eval/api/instance.py:5`）：生成式、打分式、PPL 式、选择题四种覆盖全部基准形态，后端只需实现这四个入口——新后端接入成本被压到最低。
- **Registry 泛型化**（`lm_eval/api/registry.py:270`）：六张表同一套 register/get 逻辑，避免每种组件各写一套注册机制；代价是 884 行里大量薄包装。
- **ConfigurableTask 吞下 Task**：YAML 驱动实现（`lm_eval/api/task.py:618`）让 400+ 任务零代码，但约 1,070 行（L618-1687）的单一类也是全仓最难读的文件——`process_results`（`lm_eval/api/task.py:1455`）里多选题/生成式/PPL 三种分支混居。
- **抽象方法族而非单一接口**（`lm_eval/api/task.py:382`）：`doc_to_text` 等既是抽象方法又被 `!function` YAML 标签覆写（`lm_eval/tasks/_yaml_loader.py:27`），「代码默认＋YAML 覆盖」双层可定制。
- **指标即注册名**：metrics 与 aggregation 分两表注册（`lm_eval/api/registry.py:707`/`lm_eval/api/registry.py:780`），YAML 里 `metric` 与 `aggregation` 各查各的——新手指定 `mean` 当 metric 会扑空，它是聚合不是指标。

## 新人提示

先读 38 行的 `lm_eval/api/instance.py` 与 `lm_eval/api/model.py` 的三个抽象方法（`lm_eval/api/model.py:40`/`lm_eval/api/model.py:58`/`lm_eval/api/model.py:100`），再进 `lm_eval/api/task.py`——建议顺序：`Task.build_all_requests`（`lm_eval/api/task.py:268`）→ `ConfigurableTask.__init__`（`lm_eval/api/task.py:623`）→ `process_results`（`lm_eval/api/task.py:1455`）。写新任务时先确认指标名在 `lm_eval/api/metrics.py` 里真的注册过；采样器别指望 `BalancedSampler`（`lm_eval/api/samplers.py:118` 是存根）。查「某个注册名到底映射到哪个类」直接看六张表（`lm_eval/api/registry.py:540`）与 `get_model` 的惰性导入（`lm_eval/api/registry.py:627`）。旧脚本里的 `TASK_REGISTRY` 引用（`scripts/get_prompts.py:11`）已失效，任务发现走目录行走（`lm_eval/tasks/manager.py:37`）。
