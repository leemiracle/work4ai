# explain-10 · 命令行层（图谱层 12，7 文件）

## 角色定位

这一层是用户进仓的第一入口：`lm-eval` 命令（pyproject 的 `[project.scripts]` 指向 `cli_evaluate`，`lm_eval/__main__.py:5`）经 `HarnessCLI` 分发到 `run`/`ls`/`validate` 三个子命令，分别对应「跑评测」「列任务」「校验任务名」。它不实现任何评测逻辑——职责是参数收集与校验、拼 `EvaluatorConfig`、调 `simple_evaluate`（`lm_eval/evaluator.py:55`）、把结果交 tracker/表格输出。老式 `python -m lm_eval` 也走同一门（`lm_eval/__main__.py:7` 先 `setup_logging`）。CLI 是配置层（层 9）与主循环（层 3）之间的薄胶水。

## 内部结构

- **`lm_eval/_cli/harness.py`（60 行）**：`HarnessCLI` 在 `lm_eval/_cli/harness.py:42` 用 `Run.create(self._subparsers)` 挂子命令；`lm_eval/_cli/harness.py:48`-`lm_eval/_cli/harness.py:51` 是兼容垫片——旧脚本不带子命令直接给参数时自动插入 `run`（`python lm_eval --model hf` 不报错的关键）。
- **`lm_eval/_cli/run.py`（518 行，CLI 主件）**：`_add_args`（`lm_eval/_cli/run.py:49`）声明全部旗标；`_execute`（`lm_eval/_cli/run.py:361`）是执行体——`EvaluatorConfig` 从 `lm_eval/_cli/run.py:365` 导入、在 `lm_eval/_cli/run.py:370` 处 `from_cli(args)` 把 argparse Namespace 折成配置（`lm_eval/config/evaluate_config.py:35`）；外部插件在 `lm_eval/_cli/run.py:378` 导入 `import_plugins` 并在 `lm_eval/_cli/run.py:380` 调用（仅当给了 `--plugins`）；随后 `simple_evaluate`（`lm_eval/_cli/run.py:382`）、loggers（`lm_eval/_cli/run.py:383`）、`handle_non_serializable`/`make_table`（`lm_eval/_cli/run.py:384`，`make_table` 定义在 `lm_eval/utils.py:479`）依次导入。默认 seed 串 `"0,1234,1234,1234"` 在 `lm_eval/_cli/run.py:321`（python/numpy/torch/fewshot 四域种子，`--seed` 旗标的默认值）。
- **`lm_eval/_cli/ls.py`（81 行）**：子命令注册名是 `ls`（`lm_eval/_cli/ls.py:14`，add_parser 调用从 `lm_eval/_cli/ls.py:13` 起），用法串写作 `lm-eval list ...`（`lm_eval/_cli/ls.py:17`）——支持 `tasks|groups|subtasks|tags` 四种列举口径加 `--include_path`，背后是 `TaskManager.match_tasks`（`lm_eval/tasks/manager.py:309`）。
- **`lm_eval/_cli/validate.py`（112 行）**：校验任务名存在性（`lm_eval/_cli/validate.py:103` 的注释明说「目前只校验任务存在」），失败 `sys.exit(1)`（`lm_eval/_cli/validate.py:110`）——写 CI 防拼写错任务名的便宜防线。
- **`lm_eval/_cli/__init__.py`（8 行）** 与 `lm_eval/__main__.py`：包门面与 `python -m` 入口。

## 外部连接

- **向下**：`EvaluatorConfig.from_cli`（调用点 `lm_eval/_cli/run.py:370`）桥接 argparse 与层 9 配置类；`simple_evaluate`（导入点 `lm_eval/_cli/run.py:382`）进层 3 主循环。
- **任务发现**：`--tasks` 与 `--include_path` 最终到 `TaskManager`（`lm_eval/tasks/manager.py:37`）的目录行走（层 13）。
- **插件**：`--plugins` 指定的显式插件模块经 `import_plugins`（`lm_eval/_cli/run.py:380` 调用）在任务发现前完成注册；已安装包的 entry-point 插件由注册表 getter 惰性发现（entry-point 组名 `lm_eval.models`，`lm_eval/models/__init__.py:77`）——外部包不改本仓就能注册新后端。
- **输出**：结果 JSON/样本落盘由层 10 `EvaluationTracker`（`lm_eval/loggers/evaluation_tracker.py:123`）接管；终端表格由 `make_table`（`lm_eval/utils.py:479`）渲染。
- **文档**：`README.md:20` 是 Announcement 节，安装矩阵在 `README.md:59`，Basic Usage 在 `README.md:99`。

## 数据流

`lm-eval --model hf --model_args pretrained=gpt2 --tasks hellaswag --batch_size 8`：兼容垫片补全子命令（`lm_eval/_cli/harness.py:48`）→ argparse 解析（参数表 `lm_eval/_cli/run.py:49`）→ `_execute`（`lm_eval/_cli/run.py:361`）先设环境变量再折配置：四域种子默认 `0,1234,1234,1234`（`lm_eval/_cli/run.py:321`，可复现性的第一颗钉子）→ `from_cli`（`lm_eval/_cli/run.py:370`）→ 插件注册（`lm_eval/_cli/run.py:380`）→ `simple_evaluate`（`lm_eval/_cli/run.py:382`）做任务装载、请求执行、打分聚合 → tracker 落盘 + `make_table`（`lm_eval/utils.py:479`）打表。`lm-eval ls`（子命令名见 `lm_eval/_cli/ls.py:14`）与 `lm-eval validate`（`lm_eval/_cli/validate.py:103`）是只读旁路，不触碰模型：前者经 `TaskManager` 枚举（`lm_eval/tasks/manager.py:37`）打印数千行任务清单（配 `--include_path` 时含私有任务），后者对每个给定的任务名查索引、缺一个就以退出码 1 结束（`lm_eval/_cli/validate.py:110`）。三个子命令共用同一套任务发现与注册基建，但只有 `run` 会触发重依赖加载——`ls`/`validate` 在无 GPU 机器上秒级完成。

## 设计决策

- **argparse 手写参数组而非 click/typer**：`_add_args`（`lm_eval/_cli/run.py:49`）一个方法长参数表，零额外依赖、`--help` 即文档——与「内核少依赖」的取向一致，代价是没有类型校验 DSL。
- **兼容垫片显式化**：`lm_eval/_cli/harness.py:48`-`lm_eval/_cli/harness.py:51` 用 `sys.argv` 手术而不是 argparse 的 subparser 默认值——保住 0.3.x 时代「不带子命令就是跑」的肌肉记忆，迁移期用户零感知。
- **seed 默认非零且四域齐备**（`lm_eval/_cli/run.py:321`）：评测可复现性从 CLI 层就开始钉，不留给用户想起来再设。
- **validate 刻意做小**（`lm_eval/_cli/validate.py:103`）：只查任务存在不做深度校验——深度校验要载 YAML 全图，贵且慢；这是「便宜检查前置、贵检查留给真跑」的分层。
- **`_execute` 里的 import 局部化**（`lm_eval/_cli/run.py:365`-`lm_eval/_cli/run.py:384`）：`EvaluatorConfig`、`import_plugins`、`simple_evaluate`、loggers、utils 全在函数体内导入——`lm-eval ls` 不应为不跑模型而 import torch 全家。

## 新人提示

排查「旗标不生效」先看参数归并顺序：CLI、任务 YAML、模型默认值三层都可设同一旋钮（如 batch_size/gen_kwargs），最终值在主循环合并——打印最终 `EvaluatorConfig`（`lm_eval/config/evaluate_config.py:35` 的 dataclass 可直接 repr）比读文档快。写自动化脚本用 `lm-eval validate`（`lm_eval/_cli/validate.py:110` 的非零退出码）当护栏，比跑到一半才发现任务名拼错省一小时。列任务用 `lm-eval ls groups`（用法口径见 `lm_eval/_cli/ls.py:17`）比 `tasks` 口径更能看清组结构。要复现论文式数字，保持 `lm_eval/_cli/run.py:321` 的默认 seed 串不动并记录完整 `--model_args`——输出目录里 tracker 存的配置（层 10）才是复现的权威依据。调试 CLI 本身时记住 `python -m lm_eval` 与 `lm-eval` 等价（`lm_eval/__main__.py:5`），断点打在 `lm_eval/_cli/run.py:361` 的 `_execute` 即可拦住全部执行路径。两类高频误报值得先记：一是「`--tasks mmlu` 跑了一整天」——组名展开成数十个子任务，`--limit 100` 先配上再全量；二是「`--include_path` 没生效」——私有任务目录里缺 `_default_template_yaml` 或 `task:` 键拼错时静默跳过，用 `lm-eval ls tasks --include_path`（`lm_eval/_cli/ls.py:17`）确认目录真的被枚举到。改 CLI 参数时同步改 `_add_args`（`lm_eval/_cli/run.py:49`）与 `EvaluatorConfig.from_cli`（调用点 `lm_eval/_cli/run.py:370`）两侧，只加 argparse 不加配置类会出现「旗标收了但没人读」的哑参数——这类错 `--help` 看不出来，跑一次打印 config 才暴露。
