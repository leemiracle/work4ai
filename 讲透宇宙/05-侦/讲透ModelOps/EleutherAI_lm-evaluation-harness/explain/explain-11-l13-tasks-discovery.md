# explain-11 · 任务发现与装配（图谱层 13 之 tasks 基建＋模板，8 文件）

## 角色定位

这一层回答「几百个任务怎么从磁盘上的 YAML 变成可执行对象」：`lm_eval/tasks/` 目录下数百个任务子目录（未入图）全靠五个根级基建文件驱动——`TaskManager` 负责目录行走与名字匹配，`TaskIndex` 建静态索引，`TaskFactory` 按「任务/组/标签」三种节点装配对象树，`_yaml_loader` 处理 YAML 的 `!function` 动态标签，`__init__.py` 的 `get_task_dict` 是对外总口；任务总目录的说明文档 `lm_eval/tasks/README.md`（226 行）与仓根 `templates/new_yaml_task/` 两文件（空白模板＋命名规范说明）是新任务作者的起点。它与层 4 的关系：这里产出 `ConfigurableTask`（`lm_eval/api/task.py:618`）实例及其配置，是「任务即 YAML」哲学的地基。

## 内部结构

- **`lm_eval/tasks/__init__.py`（177 行）**：对外 API。`get_task_dict`（`lm_eval/tasks/__init__.py:137`）把任务名列表变成「名字→Task 对象」字典（组会展开成嵌套树）；辅助件 `get_task_name_from_config`（`lm_eval/tasks/__init__.py:36`）与 `get_task_name_from_object`（`lm_eval/tasks/__init__.py:50`）统一命名口径；`_check_duplicates`（`lm_eval/tasks/__init__.py:63`）防同名任务静默覆盖；`_log_task_dict`（`lm_eval/tasks/__init__.py:98`）打印装配树。
- **`lm_eval/tasks/manager.py`（367 行）**：`TaskDict`（TypedDict，`lm_eval/tasks/manager.py:23`）；`TaskManager`（`lm_eval/tasks/manager.py:37`）构造器（`lm_eval/tasks/manager.py:53`）扫描 `lm_eval/tasks` 与用户 `--include_path` 目录建索引；一批属性（`lm_eval/tasks/manager.py:109`-`lm_eval/tasks/manager.py:134`）暴露 all_tasks/all_groups/all_tags 视图；`_load_spec`（`lm_eval/tasks/manager.py:138`）解析单条任务描述；`load`（`lm_eval/tasks/manager.py:179`）是新版装载入口（evaluator 调用点 `lm_eval/evaluator.py:302`）；`load_task_or_group`（`lm_eval/tasks/manager.py:242`）是旧接口；`match_tasks`（`lm_eval/tasks/manager.py:309`）做前缀/通配匹配——`lm-eval list`（`lm_eval/_cli/ls.py:13`）背后就是它。
- **`lm_eval/tasks/_index.py`（199 行）**：静态索引。`Kind` 枚举（`lm_eval/tasks/_index.py:19`）分 task/group/tag 三种节点；`Entry`（`lm_eval/tasks/_index.py:28`）记 YAML 路径与 config；`TaskIndex`（`lm_eval/tasks/_index.py:36`）的 `build`（`lm_eval/tasks/_index.py:45`）调用 `_iter_yaml_files`（`lm_eval/tasks/_index.py:82`）递归收 YAML、`process_cfg`（`lm_eval/tasks/_index.py:94`）处理 include/继承展开、`_kind_of`（`lm_eval/tasks/_index.py:154`）按字段判定节点类型、`_register_tags`（`lm_eval/tasks/_index.py:139`）登记标签关系。
- **`lm_eval/tasks/_factory.py`（285 行）**：装配车间。`TaskFactory`（`lm_eval/tasks/_factory.py:25`）的 `build`（`lm_eval/tasks/_factory.py:37`）从索引按依赖序产对象；`_build_task`（`lm_eval/tasks/_factory.py:65`）把 config 喂给 `ConfigurableTask` 构造器；`_build_group`（`lm_eval/tasks/_factory.py:85`）/`_build_group_members`（`lm_eval/tasks/_factory.py:127`）/`_build_tag`（`lm_eval/tasks/_factory.py:234`）分别装配组（含跨任务聚合配置）与标签（纯逻辑分组不聚合）；`_load_full_config`（`lm_eval/tasks/_factory.py:255`）做 YAML include 链的递归合并；`_ctor_accepts_config`（`lm_eval/tasks/_factory.py:283`）探测构造器签名兼容旧式 Task 子类。
- **`lm_eval/tasks/_yaml_loader.py`（208 行）**：YAML 增强。`_make_loader`（`lm_eval/tasks/_yaml_loader.py:27`）注册 `!function` 标签的构造器（`_mk_function_ctor`，`lm_eval/tasks/_yaml_loader.py:17`）——YAML 里写 `process_results: !function utils.process_results` 时，由 `_import_func_in_yml`（`lm_eval/tasks/_yaml_loader.py:93`）导入真实函数；`_load_module_with_cache`（`lm_eval/tasks/_yaml_loader.py:38`）按 mtime 缓存模块避免重复 import；`load_yaml`（`lm_eval/tasks/_yaml_loader.py:164`）是带该 loader 的安全入口（无 `load_yaml` 任意对象反序列化风险）。
- **任务总目录 README（226 行）**：`lm_eval/tasks/README.md` 是全部任务的索引文档——多模态任务清单的「Multimodal Tasks」标题在 `lm_eval/tasks/README.md:215` 与 `lm_eval/tasks/README.md:221` 重复出现各挂一张表（mmmu 等条目排到 `lm_eval/tasks/README.md:226`），是文档多次追加的疤痕。
- **模板两件**：`templates/new_yaml_task/blank_yaml.yaml` 是 0 行空白模板；`templates/new_yaml_task/README.md`（48 行）讲解目录结构——`templates/new_yaml_task/README.md:19` 起的「Groups, Tags, and Tasks」节点讲三种节点的 YAML 差异，`templates/new_yaml_task/README.md:32` 给出 `task_name2` 嵌套示例。

## 外部连接

- **上游**：CLI 的 `--tasks`/`--include_path`（`lm_eval/_cli/run.py:49`）与 evaluator 的装载（`lm_eval/evaluator.py:302`）都汇到 `TaskManager.load`。
- **下游**：装配出的 `ConfigurableTask` 实例进层 4 契约（`build_all_requests`，`lm_eval/api/task.py:268`）；组节点的聚合配置喂给 `GroupConfig`（`lm_eval/config/group.py:47`）与 `Group.aggregate`（`lm_eval/api/group.py:183`）。
- **`!function` 生态**：任务子目录里的 `utils.py` 被动态导入（`lm_eval/tasks/_yaml_loader.py:93`）——数万个 YAML 引用的自定义打分/格式化函数都走这一条 import 通道，模块缓存（`lm_eval/tasks/_yaml_loader.py:38`）让重复装载不重复执行。
- **文档**：新任务指南在 `docs/new_task_guide.md` 与 `templates/new_yaml_task/README.md:1`；任务配置参考在 `lm_eval/config/task.py:82` 的 `TaskConfig` 字段注释。

## 数据流

一次 `--tasks mmlu` 的装配流：`TaskManager` 索引（`lm_eval/tasks/manager.py:53`）→ `match_tasks`（`lm_eval/tasks/manager.py:309`）把 `mmlu` 解析成组名 → `TaskFactory.build`（`lm_eval/tasks/_factory.py:37`）从 `TaskIndex`（`lm_eval/tasks/_index.py:36`）取该组的全部子任务 Entry → `_load_full_config`（`lm_eval/tasks/_factory.py:255`）递归合并 include 链（组 YAML→学科子 YAML→`_default_template_yaml`）→ `load_yaml`（`lm_eval/tasks/_yaml_loader.py:164`）解析时把 `!function` 标签换成真函数 → `_build_task`（`lm_eval/tasks/_factory.py:65`）逐个构造 `ConfigurableTask` → `_build_group`（`lm_eval/tasks/_factory.py:85`）把它们挂到组对象 → `get_task_dict`（`lm_eval/tasks/__init__.py:137`）返回嵌套字典，`_check_duplicates`（`lm_eval/tasks/__init__.py:63`）与 `_log_task_dict`（`lm_eval/tasks/__init__.py:98`）做终检与可视化。改名/聚合权重等 override 沿同一条流从 CLI 透传到 `_build_task` 的第二参。

## 设计决策

- **发现靠目录行走而非中央注册表**（`lm_eval/tasks/manager.py:37`）：新增任务零注册代码——拷目录即生效；代价是没有静态清单，`scripts/get_prompts.py:11` 引用的旧 `TASK_REGISTRY` 已是死引用。
- **三种节点显式分型**（`lm_eval/tasks/_index.py:19`）：task/group/tag 的聚合语义不同（组可聚合、标签只归类），在索引期就定型而不是装配期猜——`aggregate_metric_list` 只可能出现在 group YAML（`lm_eval/config/group.py:10`）。
- **`!function` 标签＋模块缓存**（`lm_eval/tasks/_yaml_loader.py:27` 与 `lm_eval/tasks/_yaml_loader.py:38`）：把「YAML 纯净性」与「自定义 Python」调和成一层——常用路径全 YAML，长尾逻辑下井到任务目录的 `utils.py`，且 mtime 缓存保证 `--include_path` 反复装载不炸。
- **新旧双口**：`load`（`lm_eval/tasks/manager.py:179`）与 `load_task_or_group`（`lm_eval/tasks/manager.py:242`）并存——evaluator 已切到前者，后者保留兼容外部脚本；读代码时以 `load` 为准。
- **模板即文档**（`templates/new_yaml_task/blank_yaml.yaml`）：空文件＋48 行 README 的极简组合，把「新任务最小成本」钉在拷一个空白 YAML。

## 新人提示

写新任务从拷 `templates/new_yaml_task/blank_yaml.yaml` 开始，先跑 `lm-eval ls tasks --include_path <你的目录>`（用法口径 `lm_eval/_cli/ls.py:17`，子命令注册名 `lm_eval/_cli/ls.py:14`）确认被发现，再 `lm-eval validate`（`lm_eval/_cli/validate.py:103`）查名。调试 YAML include 链时打印 `TaskIndex` 里该任务的最终合并 config（`lm_eval/tasks/_index.py:94` 的 `process_cfg` 输出）——「改了子 YAML 没生效」九成是被父级或默认模板覆盖。`!function` 引用失败（`lm_eval/tasks/_yaml_loader.py:93`）报的是 import 错而非 YAML 错，看堆栈里的模块路径是否相对任务目录。任务名冲突由 `lm_eval/tasks/__init__.py:63` 拦截，报错会列两个来源路径——自定义任务别与内置任务重名。索引在 `TaskManager.__init__`（`lm_eval/tasks/manager.py:53`）一次建成，进程内不刷新：改任务 YAML 后重跑进程才可见，长驻 notebook 里调试任务要记住这点。最后，配 `utils.py` 的函数尽量纯（同 doc 进同结果出）——`_load_module_with_cache`（`lm_eval/tasks/_yaml_loader.py:38`）缓存的是模块对象，函数内藏状态会在重复装载间漂移。
