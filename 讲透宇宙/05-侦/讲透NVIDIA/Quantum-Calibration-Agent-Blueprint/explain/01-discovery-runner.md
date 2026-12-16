# 01 · discovery + runner：实验发现与执行校验核心

## 角色定位

core/discovery.py（666 行）与 core/runner.py（484 行）是 QCAB 引擎的"编译器+运行器"：discovery 把 `scripts/` 目录里的普通 Python 函数**静态编译**成实验 schema（不执行任何代码），runner 把校验后的参数在**隔离子进程**里跑起来。两者加上 models.py 的三个 dataclass（ParameterSpec/ExperimentSchema/ExperimentResult，models.py:22/52/88）构成"实验即函数"约定的全部执行语义——agent 的 lab 工具、CLI 的 experiments 命令、server 的 /experiment 端点（server.py:1098）全都架在这对组合上。

## 内部结构

**discovery 发现规则**（discovery.py:27 `discover_experiments`）逐文件扫描 `scripts/*.py`：下划线开头的文件直接跳过（discovery.py:46-47）；AST 顶层找**首个**非下划线函数（discovery.py:90-94，多公共函数只取第一个并在 validate 时警告 discovery.py:509-512）；返回注解必须是 `dict`（discovery.py:100-106，无注解也拒）；至少一个带注解参数（discovery.py:117-118）。参数解析 `_parse_function_parameters`（discovery.py:128）对齐 positional 与 kwonly 两类（discovery.py:140-147 默认值从尾部对齐），`_parse_annotation`（discovery.py:201）识别 `Annotated[T, (min, max)]`（discovery.py:236），范围元组里非有限值记 None 表示开口（discovery.py:284-288）。默认值必须过 `_eval_default`（discovery.py:311）的 JSON 往返关：`json.loads(json.dumps(value, allow_nan=False))` 后类型与值都一致才采信（discovery.py:323-325），NaN/Infinity、tuple、int 键 dict 全被拒。

**runner 校验与执行**（runner.py:127 `run_experiment`）：先查 schema（runner.py:154），再 `resolve_params`（runner.py:160）合并默认值，`validate_params`（runner.py:162/95）报缺失必填（runner.py:112）与未知参数（runner.py:118-119）。单值规则集中在 `_check_value`（runner.py:51）：可选参数 None 直通（runner.py:59-65）；类型检查 `_check_type` 严格不转换——bool 先于 int 判（runner.py:478-479，bool 是 int 子类），float 接受 int（runner.py:481-482，JSON 不分二者）。子进程命令由 f-string 拼出（runner.py:175-182）：`sys.path.insert` scripts 父目录让 `from scripts.xxx import` 相对导入成立（runner.py:173-178），参数走 stdin、结果走 stdout。日志模式 `_run_with_logging`（runner.py:215）用 Popen+`PYTHONUNBUFFERED=1`（runner.py:236）+select 非阻塞读 stderr 逐行落日志（runner.py:271-276），超时 kill（runner.py:260-262），失败时附日志尾 500 字符（runner.py:293）。

**结果规范化**：`_parse_and_validate_result`（runner.py:304）强制 status ∈ {success, failed} 且 failed 必带 error（runner.py:317-323）；`_normalise_result_containers`（runner.py:331）把 results/data 两容器合一、`results` 撞名优先；`_collect_arrays`（runner.py:360）按顶层 arrays → results 标签 → data 标签三源收集；`_is_persistable_name`（runner.py:399）拒空名/`..`/含斜杠/坏 UTF-8，`_is_persistable_array`（runner.py:422）要求 np.asarray 成功+数值 dtype+`array.tolist()==value` 往返等值（runner.py:450，防大整数被 float64 静默舍入）。

## 外部连接

上游消费者四路：tools/lab_tool.py:220 的 run 动作先调 resolve_params 再进 runner；server.py:1072/1098 的 capabilities/schema 端点直接读 discovery；cli.py:777/971 的 experiments list/run 子命令同源；tests/unit/test_runner.py（1064 行）以数组语义为重心全覆盖。下游连 storage.py——runner 产出的 dict 正是 storage.save_experiment 的输入形状。

## 数据流

`scripts/*.py` --AST--> ExperimentSchema --resolve/validate--> params JSON --stdin--> 子进程 --stdout--> result dict --normalise--> 三容器（results/arrays/plots）--storage--> HDF5+SQLite。关键约束：schema 是**静态快照**，动态默认（如 `dict()` 调用）在 discovery 侧 default_resolved=False（discovery.py:163），运行时由子进程 Python 应用真值。

## 设计决策

1. **NaN 取反比较的归因**（任务书所称"bug 归因"实为防御式设计）：直觉写法 `value < min or value > max` 对 NaN 恒 false——NaN 一切比较都是 false，于是**静默通过**校准范围。取反写法 `not (value >= min_val)`（runner.py:84-85）让 NaN 两侧都判 below/above 为真而**必失败**。注释 runner.py:81-83 直述动机。这是数值校验代码的经典陷阱，值得背下来。
2. **resolve_params 只注入可校验默认**（runner.py:40-46）：discovery 认不出的注解（如 `Dict[str,int]`→类型名 "Dict"）在 `_check_type` 必失败（runner.py:472-473 未知类型名返回 False），注入这个默认等于主动制造校验错误、中断原本能跑的实验；宁可留空让子进程用 Python 真默认（runner.py:32-38 注释）。
3. **AST 而非 import**：import 会执行模块顶层代码（可能有副作用/慢初始化），AST 纯静态让 discovery 可以安全扫任意脚本目录。
4. **子进程而非线程**：实验脚本是第三方代码，超时控制（runner.py:209-210）、解释器隔离、stderr 流式监控都依赖进程边界。

## 新人提示

加新实验只要写一个 `-> dict`、参数全带注解、可选参数给 JSON 兼容默认的公共函数，无需注册任何东西。先用 `qca experiments validate <script>`（cli.py:817）跑十项检查（discovery.py:384 `validate_script`）看哪里不合格。读代码从 runner.py:51 `_check_value` 入手——它是所有参数语义的唯一裁判；改它之前跑 test_runner.py，那 1064 行测试就是这套语义的规格书。
