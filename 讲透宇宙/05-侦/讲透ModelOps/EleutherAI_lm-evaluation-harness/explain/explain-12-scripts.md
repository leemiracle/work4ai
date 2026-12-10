# explain-12 · 运维脚本层（图谱层 13 之 scripts/，11 文件）

## 角色定位

`scripts/` 是评测主链之外的工具箱：结果后处理（表格生成）、双模型显著性对比、跨分支回归、请求预缓存、提示词导出巡检、Zeno 可视化、promptsource 基准构建、gpt2 测试用例生成。共同形态是「argparse 入口＋一次性流水」，直接消费 `simple_evaluate`（`lm_eval/evaluator.py:55`）或 tracker 落盘的 results JSON（`lm_eval/loggers/evaluation_tracker.py:123`），不进包内代码路径。其中两个脚本引用已删除的 `TASK_REGISTRY`，属于历史遗留（见设计决策）。`scripts/__init__.py` 为 0 行占位——脚本不被包内 import。

## 内部结构

- **`scripts/make_table_results.py`（74 行）**：`make_table`（`scripts/make_table_results.py:16`）把已落盘的 results JSON 转成 markdown 表——评测后再出表的离线版（CLI 内联出表走 `lm_eval/utils.py:479` 的同名函数，两处实现并存）。
- **`scripts/model_comparator.py`（141 行）**：双结果对比。`memory_stats`（`scripts/model_comparator.py:17`）抓显存峰值；`calculate_z_value`（`scripts/model_comparator.py:25`）对两 run 的指标做 z 检验（分数差异是否显著）；`print_results`（`scripts/model_comparator.py:36`）排版；入口 `parse_args`（`scripts/model_comparator.py:66`）。
- **`scripts/regression.py`（199 行）**：跨分支回归线。`parse_args`（`scripts/regression.py:29`）收分支名列表；`eval_models`（`scripts/regression.py:47`）在各分支上跑同一组任务；`extract_value`（`scripts/regression.py:108`）/`format_value`（`scripts/regression.py:126`）/`format_diff`（`scripts/regression.py:132`）三步抽值排版差值；`main`（`scripts/regression.py:139`）总装——本地改动跑分回退的门禁工具。
- **`scripts/requests_caching.py`（103 行）**：请求预缓存。`run_model_for_task_caching`（`scripts/requests_caching.py:35`）跑一遍评测把每条请求的模型响应写进 SQLite（`CachingLM`，`lm_eval/api/model.py:275`）；`request_caching_arg_to_dict`（`scripts/requests_caching.py:71`）把 `true/false/refresh` 三态旗标转成缓存策略 dict。
- **`scripts/write_out.py`（103 行）**：`parse_args`（`scripts/write_out.py:19`）＋`main`（`scripts/write_out.py:42`）把任务的完整提示词（含 few-shot 展开）写盘——不跑模型、纯导出，审题面/防泄漏检查的第一工具。
- **`scripts/zeno_visualize.py`（279 行，最大）**：Zeno 平台导出器。`parse_args`（`scripts/zeno_visualize.py:21`）；`sanitize_string`（`scripts/zeno_visualize.py:38`）清洗列名/文本；`main`（`scripts/zeno_visualize.py:54`）编排骨架；`tasks_for_model`（`scripts/zeno_visualize.py:163`）对齐模型×任务矩阵；`generate_dataset`（`scripts/zeno_visualize.py:183`）产样本级 dataframe；`generate_system_df`（`scripts/zeno_visualize.py:232`）产系统级聚合。
- **`scripts/build_benchmark.py`（63 行）**：`parse_args`（`scripts/build_benchmark.py:17`）起手，经 promptsource 的 `DatasetTemplates`（`scripts/build_benchmark.py:6`）把 promptsource 模板批量转成本仓 YAML 任务——两大提示词生态的历史桥。
- **小件三枚**：`scripts/get_prompts.py`（25 行）导出全部任务提示模板（`scripts/get_prompts.py:11` 引用的 `TASK_REGISTRY` 已不存在）；`scripts/make_table_tasks.py`（54 行）产任务清单 markdown 表（`scripts/make_table_tasks.py:33` 同样死引用）；`scripts/make_gpt2_test_cases.py`（48 行）以 `random.seed(42)`（`scripts/make_gpt2_test_cases.py:8`）＋固定维基 MLP 段落生成 gpt2 loglikelihood 测试夹具数据。

## 外部连接

- **上游**：全部脚本 import `lm_eval` 包——`regression` 与 `requests_caching` 调 `simple_evaluate` 全链；`get_prompts`/`make_table_tasks` 只读任务面（经 `TaskManager`，`lm_eval/tasks/manager.py:37`）。
- **下游**：`zeno_visualize` 产 Zeno 项目数据；`make_table_results`/`model_comparator` 消费 tracker 的 results JSON（`lm_eval/loggers/evaluation_tracker.py:123`）；`requests_caching` 产的 SQLite 库被后续评测经 `--cache_requests true` 复用（CLI 参数面 `lm_eval/_cli/run.py:49`）。
- **文档**：去污染脚本群另有 `scripts/clean_training_data/`（层 11，`scripts/clean_training_data/generate_13_grams.py:121` 起）——本层只覆盖 11 个根级脚本。

## 数据流

典型三条：①出表流——评测落盘的 `results_*.json` → `make_table`（`scripts/make_table_results.py:16`）→ markdown 表进报告；②对比流——两个输出目录 → `calculate_z_value`（`scripts/model_comparator.py:25`）→ 带显著性标记的差值表（`print_results`，`scripts/model_comparator.py:36`）；③缓存流——`run_model_for_task_caching`（`scripts/requests_caching.py:35`）用便宜/慢配置先跑一遍全任务 → SQLite 响应库 → 之后换贵模型评测时 `CachingLM`（`lm_eval/api/model.py:275`）命中即跳过前向，只剩打分与聚合——调试任务/指标改动零推理成本。审题流独立：`write_out`（`scripts/write_out.py:42`）不经模型直接落提示词文本。

## 设计决策

- **脚本与库分离**：`scripts/` 不被 `lm_eval/` import（`scripts/__init__.py` 0 行），依赖方向单向——库重构不必迁就脚本，脚本坏了不影响评测。
- **z 检验进脚本而非库**：显著性对比（`scripts/model_comparator.py:25`）被定位为「报告期」需求而非「评测期」，与主循环解耦——和层 4 指标注册表（`lm_eval/api/registry.py:707`）划清边界。
- **缓存三态语义**（`scripts/requests_caching.py:71`）：`true`（用且写）/`false`（不用）/`refresh`（重写）折成 dict 传给主循环——把易错的字符串旗标解析收拢在脚本侧。
- **死引用不清理是权衡**：`get_prompts.py:11`/`make_table_tasks.py:33` 引用的 `TASK_REGISTRY` 注册表已被目录行走（`lm_eval/tasks/manager.py:37`）取代，脚本跑即 `AttributeError`——保留尸体是为了历史考古与社区 PR 对照，新人别照抄这两条的 import。
- **promptsource 桥半退役**：`build_benchmark.py:6` 的依赖已不在核心 requirements（核心依赖表 `pyproject.toml:20`-`pyproject.toml:35` 里没有它），用前先装齐。

## 新人提示

改了打分/过滤逻辑想快速验证，先用 `requests_caching`（`scripts/requests_caching.py:35`）攒一遍响应库再反复评测——省的是 GPU 时不是 wall-clock。对比两个模型谁强，别看小数点后三位：`model_comparator` 的 z 值（`scripts/model_comparator.py:25`）告诉你差异是不是噪声。写论文表格直接用 `make_table`（`scripts/make_table_results.py:16`）的输出再手调，别手抄数字。提交新任务前跑 `write_out`（`scripts/write_out.py:42`）人肉过一遍提示词——few-shot 拼接错位、target 泄漏这类问题在文本里一眼可见，在分数里永远看不见。`get_prompts.py`/`make_table_tasks.py`（`scripts/get_prompts.py:11`）跑不通是已知死代码，等价能力在 `ls` 子命令（`lm_eval/_cli/ls.py:13`，用法串写作 `lm-eval list`）。`zeno_visualize.py`（`scripts/zeno_visualize.py:54`）依赖 Zeno 账号与数据集上传，内网/离线环境直接跳过。最后记住这一层的铁律：脚本是「对已落盘产物的再加工」，任何想改评测语义的需求都该进 `lm_eval/` 而不是往 `scripts/` 堆新文件——这里只长一次性流水，不长业务逻辑。
