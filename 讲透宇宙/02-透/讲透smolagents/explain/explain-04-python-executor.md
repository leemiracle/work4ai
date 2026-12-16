# explain-04 · 代码执行引擎 —— local_python_executor.py + remote_executors.py

## 1. 角色定位

smolagents 是 CodeAct 范式：模型输出 Python 代码 blob 而非 JSON 工具调用，这两份文件是 agent 的"手"，代码在此真正被执行。local_python_executor.py（1768 行）是默认引擎：AST 逐节点求值的受控解释器，与 agent 同进程；remote_executors.py（1076 行）提供四个真沙箱执行器（E2B/Docker/Modal/Blaxel），与 README 沙箱选项一一对应。仓根 e2b.toml 是 E2B 沙箱模板配置（template_id qywp2ctmu2q7jzprcf4j，基于 e2b.Dockerfile）。只有 CodeAgent 依赖这两个文件。

## 2. 内部结构

local_python_executor.py 四层：

**安全基设**：`InterpreterError`（:42）统一拒绝异常；`BASE_PYTHON_TOOLS`（:74）约 50 个白名单函数，getattr 换成防 dunder 的 `nodunder_getattr`（:68）；`DANGEROUS_MODULES`（:130）与 `DANGEROUS_FUNCTIONS`（:143，eval/exec/\_\_import\_\_ 等）两张黑名单；`check_safer_result`（:156）+ `safer_eval`（:185）在求值出口复查返回值。

**资源限额**：输出截断 50000（:57）、操作数 1000 万（:58）、while 迭代 100 万（:59）、30 秒超时（:60），`timeout` 装饰器（:285）用 ThreadPoolExecutor 实现；dunder 白名单仅 \_\_init\_\_/\_\_str\_\_/\_\_repr\_\_（:61）。

**AST 求值器（核心）**：`evaluate_ast`（:1417）分派器，每递归一次先查操作数计数（:1444）防死循环；`evaluate_call`（:825）函数名解析顺序 state → static_tools → custom_tools → ERRORS；`evaluate_attribute`（:383，dunder 属性拒绝）；`build_import_tree`（:360）+ `check_import_authorized`（:372）前缀树判 import 白名单，支持 "*" 通配；控制流用异常模拟：Break/Continue/ReturnException（:266-276）。

**入口层**：`evaluate_python_code`（:1583）主入口——ast.parse 后给 static_tools 里的 final_answer 包壳使其 raise FinalAnswerException，错误信息带 `ast.get_source_segment` 源码定位；`CodeOutput`（:1671）dataclass（output/logs/is_final_answer）。`PythonExecutor` ABC（:1677）定 send_tools/send_variables/\_\_call\_\_ 协议；`LocalPythonExecutor`（:1688）实现之，state 字典跨 step 持久（执行记忆），`send_tools`（:1763）把 agent 工具+BASE_PYTHON_TOOLS+额外函数搅成 static_tools。

remote_executors.py：`RemotePythonExecutor`（:53）基类管三件事——`send_tools`（:94）给 FinalAnswerTool 动手术使其 raise 异常（:143）、按工具 requirements 自动 pip install（:137）、用 get_tools_definition_code 发工具源码进沙箱；`send_variables`（:115）走 SafeSerializer（pickle 默认关）。四个子类只差沙箱对接：`E2BExecutor`（:335，兼容 e2b v1/v2 构造器）、`DockerExecutor`（:551）、`ModalExecutor`（:726）、`BlaxelExecutor`（:859）。

## 3. 外部连接

local 侧仅依赖 `.tools.Tool` + `.utils`。消费方：`agents.py:49` 取 LocalPythonExecutor/PythonExecutor/fix_final_answer_code 等；`default_tools.py:20` 反向取 evaluate_python_code/BASE_PYTHON_TOOLS。remote 侧 import SafeSerializer/FinalAnswerTool/get_tools_definition_code；`agents.py:80` 取四个执行器；`__init__.py` 星号导出。

## 4. 数据流

一次 CodeAgent step：模型输出 code blob → agents.py:1708 `parse_code_blobs` 抠出代码 → :1709 `fix_final_answer_code` 预处理 → `executor(code_action)`。本地路径：LocalPythonExecutor.\_\_call\_\_（:1747）→ evaluate_python_code（:1583）→ 逐语句 evaluate_ast → final_answer() 命中包装壳 raise FinalAnswerException → 捕获后返回 CodeOutput(is_final_answer=True)。远端路径：同一入口进 `run_code_raise_errors`，代码进沙箱跑真实 CPython，final_answer 异常从**错误通道**回来——E2BExecutor 检查 `execution.error.name` 是否等于常量（:68）再反序列化出答案。两路对 agent 透明。

## 5. 设计决策

- **AST 逐节点求值而非 exec()**：每个节点都是检查点——数操作、拦 dunder、审 import、限函数集。但 docstring（:1693）诚实写明"It is not a security sandbox"：防误伤够用，防恶意必须上 remote。超时用线程实现，线程杀不掉，30 秒默认是止损线非硬墙。
- **final_answer 用异常做控制流**：本地是真异常；远端变成"异常名字字符串匹配"（常量 :68），跨进程无法传播异常对象。
- **_patch_final_answer_with_exception（:143）内联全部序列化代码**，注释（:163-164）道明原因：forward 源码会被抽取发往远端，外部引用在沙箱不存在——"代码即数据"约束的漂亮应对。
- **fix_final_answer_code（:332）只兜底不越权**：代码里没有 "final_answer(" 调用时宁可不改（:341-344），免得污染模型记忆。
- **pickle 默认关**（SafeSerializer）：反序列化可执行任意代码（:64 Security Warning）。

## 6. 新人提示

阅读顺序：BASE_PYTHON_TOOLS（:74）→ evaluate_python_code（:1583）→ evaluate_ast（:1417）/evaluate_call（:825）→ LocalPythonExecutor（:1688）→ RemotePythonExecutor（:53）。易错点：①print 不上终端——custom_print（:64）是 no-op，输出攒进 state["_print_outputs"]（:240），随 CodeOutput.logs 回喂模型；②要 import 额外包走 additional_authorized_imports，构造时即检查包是否已装（:1727）；③InterpreterError 信息会回喂模型自我修正，报错质量=纠错效率；④选执行器：可信代码+要快→Local；不可信代码或重依赖→remote 四选一，E2B 免运维/Docker 自托管/Modal+Blaxel 云函数化。
