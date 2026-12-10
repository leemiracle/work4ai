# EleutherAI/lm-evaluation-harness · ONBOARDING

> 钉版：HEAD `d6de8164`；包版本 `0.4.14.dev0`（`pyproject.toml:7`）。全仓 114 文件入 understand 图谱，`lm_eval/tasks/` 各任务子目录未入图。行数口径＝`nl -ba` 末行（与 `wc -l` 一致，均经复核）。

## 1. 这是什么项目

EleutherAI 的 **lm-evaluation-harness**（包名 `lm_eval`）是事实上的开源 LLM 评测标准框架：把「一组学术基准任务」×「任意模型后端」统一到一套请求/过滤/聚合管线，是 Open LLM Leaderboard 的评测后端。README 自述支持 60+ 学术基准与 transformers/Megatron/vLLM/商用 API/PEFT 等后端（`README.md:42` 起 Overview 节）。

对外只有两个入口，最终汇到同一个函数：

- **CLI `lm-eval`**：`pyproject.toml:45`-`pyproject.toml:46` 定义 `lm-eval`/`lm_eval` 双控制台入口，都指向 `lm_eval/__main__.py:5` 的 `cli_evaluate`——`setup_logging` 后构造 `HarnessCLI`、`parse_args`、`execute`（`lm_eval/__main__.py:7`）。
- **Python API `simple_evaluate`**：定义在 `lm_eval/evaluator.py:55`，由包门面 `lm_eval/__init__.py:17` 的 `__getattr__` 惰性导出（只导出 `evaluate`/`simple_evaluate`）。

上手文档在 `README.md:99` 起 Basic Usage：四份指南表在 `README.md:105`-`README.md:108`（CLI Reference／Configuration／Python API／Task Guide，指向 `docs/`——未入图）；各后端快速开始见 `README.md:118` 等节。任务清单用 `lm-eval ls tasks` 列举（`README.md:111`）。

## 2. 五分钟架构（一次评测的旅程）

以 `lm-eval run --model hf --model_args pretrained=gpt2 --tasks hellaswag` 为例：

1. **CLI 分发**：`HarnessCLI` 在 `lm_eval/_cli/harness.py:42`-`lm_eval/_cli/harness.py:44` 注册 `Run`/`List`/`Validate`；缺子命令时静默把 `"run"` 插进 `sys.argv[1]`（`lm_eval/_cli/harness.py:51`）。
2. **参数→配置**：`Run._add_args`（`lm_eval/_cli/run.py:49` 起，九参数组 33 个 `add_argument`）全部旗标收进 slots dataclass `EvaluatorConfig`（`lm_eval/config/evaluate_config.py:35`）。`lm_eval/_cli/run.py:378` 的 `import_plugins` 再拉起 `--plugins` 外部模块，让它们的 `@register_*` 装饰器先跑。
3. **模型实例化**：`simple_evaluate` 调 `get_model`（`lm_eval/api/registry.py:613`）拿后端类再 `create_from_arg_string`（`lm_eval/api/model.py:131`），其间触发 `MODEL_MAPPING` 37 条「注册名→module:Class」惰性路径（`lm_eval/models/__init__.py:26`-`lm_eval/models/__init__.py:62`）的批量注册。
4. **任务装载**：`TaskManager.load`（`lm_eval/tasks/manager.py:179`）返回任务/组字典；每任务 `build_all_requests`（`lm_eval/api/task.py:268`）对每个文档拼 fewshot 上下文、`construct_requests` 产出 `Instance`——`request_type` 仅四种：`loglikelihood`/`loglikelihood_rolling`/`generate_until`/`multiple_choice`（`lm_eval/api/instance.py:5`）。
5. **执行**：`evaluate`（`lm_eval/evaluator.py:429`）按请求类型分桶，`getattr(lm, reqtype)(cloned_reqs)` 一句话分发（`lm_eval/evaluator.py:600`），结果写回 `req.resps`。
6. **过滤**：每任务 `apply_filters()`（调用点 `lm_eval/evaluator.py:615`，实现 `lm_eval/api/task.py:1160`）经 `build_filter_ensemble` 把原始响应变成 `filtered_resps`。
7. **打分聚合落盘**：`process_results`（调用点 `lm_eval/evaluator.py:639`）逐文档算指标；`_process_results`（`lm_eval/evaluator_utils.py:375`）→ `_compute_task_aggregations`（`lm_eval/evaluator_utils.py:173`）→ `aggregate_groups`（`lm_eval/evaluator_utils.py:301`）沿组树自底向上聚出父组分数；`EvaluationTracker`（`lm_eval/loggers/evaluation_tracker.py:123`）落盘。

## 3. 目录地图（图谱 13 层 → 七组）

| 组 | 图谱层（文件数） | 一句话 | 代表锚 |
|---|---|---|---|
| 仓根 | 层 1（9） | README/依赖/工具链 | `README.md:7`、`pyproject.toml:7` |
| 门面＋主循环 | 层 2（3）＋层 3（4） | 包门面、公共工具与评测心脏 | `lm_eval/evaluator.py:55` |
| API 契约 | 层 4（10） | Instance/LM/Task/Registry/metrics/group | `lm_eval/api/task.py:618`、`lm_eval/api/registry.py:270` |
| 模型后端 | 层 5/6/7（14+10+8） | HF 系/推理引擎/远端 API 三族 32 文件 | `lm_eval/models/huggingface.py:62`、`lm_eval/models/api_models.py:105` |
| 过滤与提示 | 层 8（7） | 响应后处理带＋提示模板库 | `lm_eval/filters/extraction.py:15` |
| 配置/缓存/记录 | 层 9（4）＋层 10（7） | schema、请求缓存、结果落盘 | `lm_eval/config/evaluate_config.py:35`、`lm_eval/caching/cache.py:67` |
| 去污染＋CLI＋任务壳 | 层 11（12）＋层 12（7）＋层 13（19） | 13-gram 去污染、命令行、任务发现 | `lm_eval/decontamination/janitor.py:109`、`lm_eval/tasks/manager.py:37` |

层名与文件数取自 `.understand-anything/onboard-input.json` 的 layers。

## 4. 核心子系统深读

### ① 包门面与 CLI 入口

包导入即设两个 HF 传输环境变量：`HF_XET_HIGH_PERFORMANCE=1`（`lm_eval/__init__.py:11`）与检测到 `hf_transfer` 时设 `HF_HUB_ENABLE_HF_TRANSFER=1`（`lm_eval/__init__.py:12`）。`Run._execute` 是「延迟导入」教科书：`EvaluatorConfig`、`import_plugins`、`simple_evaluate` 与 loggers 全在函数体内导入（`lm_eval/_cli/run.py:365` 起）。小坑：`ls` 子命令 usage 串写 `lm-eval list` 与注册名不一致（`lm_eval/_cli/ls.py:17`）；`validate` 子命令实现只查任务存在性（`lm_eval/_cli/validate.py:103` 注释自认）。

### ② API 契约层（层 4）

- **Instance**：`OutputType` 四值 Literal（`lm_eval/api/instance.py:5`）＋`Instance` dataclass（`lm_eval/api/instance.py:11`）。
- **LM**：抽象三方法 `loglikelihood`/`loglikelihood_rolling`/`generate_until`（`lm_eval/api/model.py:40`-`lm_eval/api/model.py:100`）；`TemplateLM`（`lm_eval/api/model.py:356`）补 tokenize＋打分样板，是引擎后端中间基类；`CachingLM`（`lm_eval/api/model.py:275`）用 `SqliteDict(autocommit=True)` 缓存响应。
- **Task**：`Task`（`lm_eval/api/task.py:64`）与 YAML 驱动的 `ConfigurableTask`（`lm_eval/api/task.py:618`，覆写 `fewshot_context` `lm_eval/api/task.py:933`、`construct_requests` `lm_eval/api/task.py:1362`、`process_results` `lm_eval/api/task.py:1455`）；`MultipleChoiceTask`（`lm_eval/api/task.py:1688`）与 `PerplexityTask` 是旧式便捷子类。
- **Registry**：`Registry` 泛型类（`lm_eval/api/registry.py:270`）、六实例（`lm_eval/api/registry.py:540`-`lm_eval/api/registry.py:545`）、按请求类型给默认指标的 `DEFAULT_METRIC_REGISTRY`（`lm_eval/api/registry.py:571`）、四个注册器（首个 `lm_eval/api/registry.py:587`）。**本版没有 `register_task`/`TASK_REGISTRY`**：全仓 `grep 'def register_task'` 零命中；`scripts/make_table_tasks.py:33` 与 `scripts/get_prompts.py:11` 引用的 `tasks.TASK_REGISTRY` 是遗留死引用，任务发现走目录（见 ⑧）。
- **metrics**：`mean`/`weighted_perplexity`/`bits_per_byte` 是带 `@register_aggregation` 的两行函数（`lm_eval/api/metrics.py:34`）——「指标名即注册名」是读 YAML metrics 配置的钥匙。
- **group/samplers**：`Group`（`lm_eval/api/group.py:34`）直接持子节点引用，`aggregate`（`lm_eval/api/group.py:183`）做跨叶任务聚合；`ConfigurableGroup` 是 `@deprecated` 包装。`SAMPLER_REGISTRY` 只有 `default`/`first_n` 两键（`lm_eval/api/samplers.py:132`），`BalancedSampler`/`ManualSampler` 的 `sample` 直接 `raise NotImplementedError`（`lm_eval/api/samplers.py:118`）——存根。

### ③ 评测主循环（层 3）

`simple_evaluate`（`lm_eval/evaluator.py:55`-`lm_eval/evaluator.py:425`，371 行）管模型实例化、`CachingLM` 包裹（`lm_eval/evaluator.py:281`）、TaskManager 装载（`lm_eval/evaluator.py:302`）、`predict_only` 时 `override_metric("bypass")`（`lm_eval/evaluator.py:324`）、`num_fewshot` 覆写，委托 `evaluate`（`lm_eval/evaluator.py:429`）。`evaluate` 三件事：按请求类型执行（`lm_eval/evaluator.py:600`）、多 rank padding＋`gather_object` 归集（`lm_eval/evaluator.py:671`-`lm_eval/evaluator.py:701`）、rank 0 上 `_process_results` 组装 `EvalResults`。结果容器两级：`ResultAcc`（`lm_eval/evaluator_utils.py:29`）与 `EvalAcc`（`lm_eval/evaluator_utils.py:99`）。全局缺省收在 `lm_eval/defaults.py`：`DEFAULT_RANDOM_SEED=0`/`DEFAULT_OTHER_SEED=1234`（`lm_eval/defaults.py:7`、`lm_eval/defaults.py:8`）。

### ④ 模型后端三族（层 5/6/7）与注册机制

注册三条路：`@register_model` 装饰器（`lm_eval/api/registry.py:587`）、`MODEL_MAPPING` 惰性路径（`lm_eval/models/__init__.py:26`-`lm_eval/models/__init__.py:62`）、entry-point 插件（`lm_eval/models/__init__.py:77` 的 `load_plugins`）。

- **HF 系（层 5）**：`HFLM(TemplateLM)`（`lm_eval/models/huggingface.py:62`，装饰器注册名 `hf-auto`/`hf`/`huggingface` 在 `lm_eval/models/huggingface.py:61`）是全仓枢纽，八个直接子类——`lm_eval/models/hf_vlms.py:30`、`lm_eval/models/hf_audiolm.py:22`、`lm_eval/models/hf_steered.py:67`、`lm_eval/models/mamba_lm.py:10`、`lm_eval/models/mistral3.py:33`、`lm_eval/models/optimum_habana.py:18`、`lm_eval/models/optimum_ipex.py:13`、`lm_eval/models/optimum_lm.py:14`；`MegatronLMEval`（`lm_eval/models/megatron_lm.py:134`）与 `NeMoLM`（`lm_eval/models/nemo_lm.py:168`）直接继承 `LM`。共用标准件库 `lm_eval/models/utils.py`（987 行，`Collator` 在 `lm_eval/models/utils.py:238`、`maybe_truncate` 在 `lm_eval/models/utils.py:870`）。
- **推理引擎（层 6）**：`VLLM`（`lm_eval/models/vllm_causallms.py:59`，824 行，`data_parallel_size` 走 Ray actor）、`SGLangLM`（`lm_eval/models/sglang_causallms.py:34`，进程内 `sgl.Engine` `lm_eval/models/sglang_causallms.py:111`）、`TRTLLM`（`lm_eval/models/trtllm_causallms.py:37`）；ONNX 系 lm-eval 侧逻辑全收在 `_ONNXLMBase`（`lm_eval/models/_onnx_base.py:43`），三变体只换执行提供器（`lm_eval/models/onnxruntime_genai.py:43`、`lm_eval/models/onnxruntime_ort.py:71`）；`gguf` 走 llama-server HTTP，用 `logit_bias` 强制目标 token 拿精确打分（`_FORCE_TOKEN_BIAS=100` `lm_eval/models/gguf.py:20`）。
- **远端 API（层 7）**：`TemplateAPI`（`lm_eval/models/api_models.py:105`-`lm_eval/models/api_models.py:880`，776 行，aiohttp 异步并发＋tenacity 重试）是公共基座；`openai_completions.py` 两层继承五注册类（基座 `lm_eval/models/openai_completions.py:16`、`LocalCompletionsAPI` `lm_eval/models/openai_completions.py:144` 等）；另有 `lm_eval/models/anthropic_llms.py:145`、`lm_eval/models/litellm_llms.py:34`、`lm_eval/models/textsynth.py:51`、`lm_eval/models/ibm_watsonx_ai.py:120`、冒烟用 `lm_eval/models/dummy.py:11`。注意 `lm_eval/models/sglang_generate_API.py:9` 的类继承 `LocalCompletionsAPI`——走 SGLang 的 OpenAI 兼容服务接口，归层 6 是按对接引擎归的。
- **坑（本 ONBOARDING 现读发现）**：`MODEL_MAPPING` 三条注册名的类名与模块内 lm-eval 实际包装类不符，后果两档——`hf-audiolm-qwen`（`lm_eval/models/__init__.py:33`）指的 `HFAudioLM` 在 `lm_eval/models/hf_audiolm.py:22`（实际类名 `HFAUDIOLMQWEN`）不存在、`ipex`（`lm_eval/models/__init__.py:38`）指的 `IPEXForCausalLM` 在 `lm_eval/models/optimum_ipex.py:13`（实际 `IPEXLM`）不存在：这两条在 `lm_eval/api/registry.py:95` 的 `_materialise_placeholder` `getattr` 解析时**抛 AttributeError**；`neuronx`（`lm_eval/models/__init__.py:47`）**能解析**——`lm_eval/models/neuron_optimum.py:23` 的 `from optimum.neuron import NeuronModelForCausalLM`（失败时 `lm_eval/models/neuron_optimum.py:27` 设成 `object`）让模块命名空间确有此名，但拿到的是上游 optimum 类而非 `lm_eval/models/neuron_optimum.py:126` 的包装类 `NEURON_HF`。

### ⑤ 请求过滤与提示库（层 8）

`build_filter_ensemble`（`lm_eval/filters/__init__.py:11`）按 YAML `filter_list` 顺序串管道。四组注册实现：extraction 四件（regex `lm_eval/filters/extraction.py:15`、regex_pos `lm_eval/filters/extraction.py:65`、remove_whitespace `lm_eval/filters/extraction.py:109`、multi_choice_regex `lm_eval/filters/extraction.py:122`）、selection 三件（`lm_eval/filters/selection.py:12`-`lm_eval/filters/selection.py:43`）、transformation 四件（`lm_eval/filters/transformation.py:7`-`lm_eval/filters/transformation.py:61`）、custom（`lm_eval/filters/custom.py:5`）。`lm_eval/filters/decontamination.py:5` 注册的 `decontaminate` 过滤器是存根（类属性 `name="track_decontamination"` 与注册名不一致，`apply` 空实现）。提示模板库 `PROMPT_REGISTRY` 是两级索引 dict（`lm_eval/prompts/__init__.py:15`）。

### ⑥ 配置、缓存与结果记录（层 9/10）

三份 schema：`TaskConfig(dict)`（`lm_eval/config/task.py:82`）是任务 YAML 真源；`GroupConfig`（`lm_eval/config/group.py:47`）；`EvaluatorConfig`（`lm_eval/config/evaluate_config.py:35`）扛全部 CLI/`simple_evaluate` 参数，`seed` 默认 `DEFAULT_SEED=[0,1234,1234,1234]`（`lm_eval/config/evaluate_config.py:31`）。请求缓存 `lm_eval/caching/cache.py`：dill 序列化（`save_to_cache` `lm_eval/caching/cache.py:67`）、sha256 键、文件名截 `MAX_CACHE_FILENAME_BYTES=240`（`lm_eval/caching/cache.py:30`）。结果三通道：`EvaluationTracker` 落盘与 HF Hub 发布（`recreate_metadata_card` `lm_eval/loggers/evaluation_tracker.py:424`）、`WandbLogger`（`lm_eval/loggers/wandb_logger.py:24`）、`TrackioLogger`（`lm_eval/loggers/trackio_logger.py:102`，未装时 ImportError 带 pip 提示）。

### ⑦ 去污染与数据清洗（层 11）

GPT-3 论文 13-gram 方法的全栈。运行时侧：`Janitor`（`lm_eval/decontamination/janitor.py:109`，C++ `janitor_util` 加速、导入失败静默转 Python `lm_eval/decontamination/janitor.py:12`）＋n-gram 工具（`form_ngrams` `lm_eval/decontamination/janitor.py:25`）；`get_train_overlap` 四步重叠检测（`lm_eval/decontamination/decontaminate.py:37`，命中即 `del` `lm_eval/decontamination/decontaminate.py:140`）。离线侧 `scripts/clean_training_data/` 八件是 Pile 清洗流水线（统计→分桶→sort→后处理→打包）。两个坑：`save_contamination_ngrams` 落盘的是**文件名**而非 n-gram 表（`pickle.dump(filename, fp)` `lm_eval/decontamination/janitor.py:142`，与读回不对称）；`scripts/clean_training_data/process_sorted_buckets.py:28` 导入不存在的 `scripts.clean_training_data.archiver`，运行即 ImportError。

### ⑧ 任务目录壳（层 13 前半）

任务发现不靠注册表而靠**目录行走**：`TaskManager`（`lm_eval/tasks/manager.py:37`）构造时扫描 `lm_eval/tasks/` 建索引，`load`（`lm_eval/tasks/manager.py:179`）按名/glob/文件路径/内联 dict 实例化；`TaskIndex` 目录行走器（`lm_eval/tasks/_index.py:36`）＋`_yaml_loader` 的 `!function` 标签解析（构造器注册 `lm_eval/tasks/_yaml_loader.py:27`）＋`TaskFactory` 把组字段与任务级覆盖二分。任务家族总目录 `lm_eval/tasks/README.md`（226 行，「Multimodal Tasks」节重复出现，`lm_eval/tasks/README.md:215`）。新任务起点在 `templates/new_yaml_task/`（空 yaml＋指南两文件是图内 config/document 节点）。

## 5. 新人第一周路线（14 步导览 → 5 天）

- **Day 1（步 1-3）**：README（925 行）＋核心依赖（§6）；读 `lm_eval/api/instance.py`（38 行）与 `lm_eval/api/model.py`，进 `lm_eval/api/task.py:64` 与 `lm_eval/api/registry.py:270`。动手：按 `README.md:118` 跑 gpt2×hellaswag。
- **Day 2（步 4-5）**：`lm_eval/api/metrics.py`、`lm_eval/api/group.py:183`、`lm_eval/api/filter.py:8`；精读 `lm_eval/evaluator.py:55`→`lm_eval/evaluator.py:429`。
- **Day 3（步 6-8）**：`lm_eval/filters/extraction.py`；`lm_eval/models/huggingface.py`＋`lm_eval/models/utils.py`；`lm_eval/models/megatron_lm.py:134` 扩展姿势。
- **Day 4（步 9-11）**：`lm_eval/models/vllm_causallms.py` 引擎族；`lm_eval/models/api_models.py:105`；配置与缓存。
- **Day 5（步 12-14）**：`lm_eval/loggers/evaluation_tracker.py`；`lm_eval/decontamination/`；`lm_eval/_cli/run.py` 旗标。动手：拷 `templates/new_yaml_task/` 写新任务 YAML（命名结构 `templates/new_yaml_task/README.md:19`-`templates/new_yaml_task/README.md:32`）。

## 6. 构建与测试

- 依赖：十四核心依赖（`pyproject.toml:20`-`pyproject.toml:35`）；31 组可选依赖（模型后端 `api`/`hf`/`vllm`/`habana` 等＋任务专用 `math`/`ifeval`/`multilingual` 等，聚合组 `tasks`）。
- 安装形态：`pip install -e .` 只装内核；带后端 `pip install -e .[vllm]` 之类（`README.md:59` Install 节）。
- 工具链：`.pre-commit-config.yaml:4` 起四个 hook 仓（pre-commit-hooks/ruff/codespell/pymarkdown），细则在 `pyproject.toml`。
- `tests/` 与 `docs/` 未入图谱（understandignore 裁掉）；`MANIFEST.in:1` 只把 tests 纳入 sdist。

## 7. 设计哲学与坑

**哲学**：①**惰性导入贯穿全仓**——包门面 `__getattr__`（`lm_eval/__init__.py:17`）、CLI 延迟到 `_execute`（`lm_eval/_cli/run.py:361`）、模型按 `MODEL_MAPPING` 惰性注册；②**一切组件走注册表**（六实例），模型三通道并存（装饰器/映射表/entry-point）；③**任务即 YAML**（`TaskConfig` 继承 dict），`!function` 标签让 YAML 挂 Python 函数（`lm_eval/tasks/_yaml_loader.py:27`）；④**后端只对 `LM`/`TemplateLM` 契约编程**，共用 `lm_eval/models/utils.py` 标准件。

**坑（全部源码现核）**：⑴ `MODEL_MAPPING` 三条类名失配，两条（hf-audiolm-qwen/ipex）实例化即 `AttributeError`，`neuronx` 能解析但拿到的是上游 optimum 类而非 `NEURON_HF` 包装（详见 §4④）；⑵ `lm_eval/decontamination/janitor.py:142` 存文件名不存 n-gram；⑶ `scripts/clean_training_data/process_sorted_buckets.py:28` ImportError 死链；⑷ `lm_eval/filters/decontamination.py:5` 存根；⑸ `lm_eval/loggers/wandb_logger.py:40` 先 `assert` 版本 ≥0.13.6、紧接的 `< 0.13.6` 分支不可达；⑹ `lm_eval/_cli/harness.py:48` 静默插 `run`；⑺ `lm_eval/_cli/ls.py:17` usage 串与命令名不一致；⑻ `lm_eval/api/samplers.py:118` 两个采样器存根；⑼ `scripts/get_prompts.py:11` 与 `scripts/make_table_tasks.py:33` 引用已消失的 `TASK_REGISTRY`，失效脚本别照抄；⑽ `lm_eval/tasks/README.md:215`「Multimodal Tasks」重复两份；⑾ 多模态任务只认 `hf-multimodal`/`vllm-vlm` 后端（报错文案 `lm_eval/evaluator.py:531`）。

**图谱口径局限**：`lm_eval/tasks/<task>/` 任务子目录未入图（图里只有 `lm_eval/tasks/` 顶层 6 文件）；不足建点门槛的小函数不建节点。引用未入图内容时本文均注明。

## 8. 深入索引

- **explain 12 篇**（同目录 `explain/explain-01-*.md` … `explain-12-*.md`）：01 仓根配置与文档｜02 门面/工具/主循环｜03 API 契约｜04 HF 系与厂商加速后端｜05 推理引擎后端｜06 远端 API 后端与注册｜07 过滤与提示｜08 配置/缓存/结果记录｜09 去污染与清洗｜10 CLI 入口｜11 任务目录壳与模板｜12 辅助脚本。
- **图谱**：`{REPO}/.understand-anything/knowledge-graph.json`（893 节点/1262 边/13 层/14 步导览）；精简版 `onboard-input.json`；逐节点摘要在 `intermediate/batch-*.json`。
- **既有 DeepWiki 单元（背景参考，勿复制断言）**：`讲透宇宙/05-侦/讲透AI-10K/EleutherAI__lm-evaluation-harness/` 等。
