# explain-05 · 沙箱与代码解释器（图谱层 5 沙箱件，5 文件）

## 1. 角色定位

RLM「写代码而不是直接回答」需要一处能安全执行模型生成代码的地方，这五件就是那地方：`dspy/primitives/code_interpreter.py`（148 行）定义解释器协议与结果信封；`dspy/primitives/python_interpreter.py`（622 行）用 Deno＋Pyodide 把 Python 跑进 WASM 沙箱，宿主侧只通过 JSON-RPC 管道对话；`dspy/primitives/runner.js`（389 行）是沙箱内长驻的另一端，接收指令、执行代码、把工具调用桥回宿主；`dspy/primitives/repl_types.py`（160 行）与 `dspy/primitives/sandbox_serializable.py`（127 行）面向 RLM 的提示词——前者把「变量长什么样、历史执行了什么」格式化给模型看，后者让任意大对象（如 DataFrame）声明「如何进沙箱」。`dspy/primitives/__init__.py` 的 `__all__` 十项里收编了其中五项（协议、错误类型、信封、解释器、序列化基类，`dspy/primitives/__init__.py:9-20`）；repl_types 三类型不在导出之列，由 RLM 直接按模块路径导入。

## 2. 内部结构

**协议层（dspy/primitives/code_interpreter.py）**：`SIMPLE_TYPES` 七元组圈定能直接进工具签名的类型（`dspy/primitives/code_interpreter.py:13`）。`CodeInterpreterError(RuntimeError)` 一锅端两类失败——用户代码抛的执行错与宿主沙箱间的协议错（`dspy/primitives/code_interpreter.py:19-30`）；SyntaxError 特例单独抛、不包裹（`dspy/primitives/code_interpreter.py:35`）。`FinalOutput`（`dspy/primitives/code_interpreter.py:39`）是 SUBMIT 的返回信封，只带一个 output 属性。`CodeInterpreter` 是 `@runtime_checkable` Protocol（`dspy/primitives/code_interpreter.py:58-59`），四个成员：tools property、start（幂等，池化预热，`dspy/primitives/code_interpreter.py:97-109`）、execute（返回 FinalOutput／str／list／None，状态跨调用保留，`dspy/primitives/code_interpreter.py:111-140`）、shutdown（`dspy/primitives/code_interpreter.py:142-148`）。

**宿主端（dspy/primitives/python_interpreter.py）**：`PythonInterpreter.__init__` 八参（`dspy/primitives/python_interpreter.py:122-132`），权限白名单四路（read／write／env／net）；未给 deno_command 时现场拼 `deno run --allow-read=... --allow-env=... --allow-net=... --allow-write=... runner.js`（`dspy/primitives/python_interpreter.py:164-192`）。两条硬约束：Deno 权限按 realpath 做字符串前缀匹配，所有白名单先 `_canonicalize_path` 解析符号链接（`dspy/primitives/python_interpreter.py:50-57`）；实例不线程安全，跨线程用直接 RuntimeError（`dspy/primitives/python_interpreter.py:200-209`）。变量注入：小变量转成 Python 赋值语句拼在代码前（`dspy/primitives/python_interpreter.py:445-468`），序列化时 tuple／set 都降级成 list、bool 判断放在 int 之前（`dspy/primitives/python_interpreter.py:481-502`）；超过 100MB 的大变量改走虚拟文件系统——宿主发 `inject_var` 请求、runner 把 JSON 写进虚拟目录 `/tmp/dspy_vars/`，注入的赋值行在沙箱内 `json.loads(open(...).read())`（`dspy/primitives/python_interpreter.py:29`、`dspy/primitives/python_interpreter.py:463`）。execute 主循环（`dspy/primitives/python_interpreter.py:510-589`）：发 JSON-RPC execute，随后在一个循环里既等结果也接沙箱反向发起的 tool_call（`dspy/primitives/python_interpreter.py:553-555`）；非 JSON 行（Pyodide 装包输出）最多跳 100 行；BrokenPipeError 时重启进程并完整重放挂载／注册／大变量注入再重试一次（`dspy/primitives/python_interpreter.py:532-540`）；结果带 final 字段就包成 FinalOutput（`dspy/primitives/python_interpreter.py:565-566`）；错误码 -32000 还原成 SyntaxError，其余还原成 CodeInterpreterError 并带上原始异常类型名（`dspy/primitives/python_interpreter.py:581-584`）。工具调用回程：宿主执行 Python 函数，返回值按 list／dict 与否序列化成 json 或 string 两型，协程结果等完再回（`dspy/primitives/python_interpreter.py:316-340`）。

**沙箱端（dspy/primitives/runner.js）**：改编自 Simon Willison 的 Deno+Pyodide 沙箱文章（`dspy/primitives/runner.js:1`），顶层 await 装好 Pyodide 后进入 stdin 逐行主循环（`dspy/primitives/runner.js:141`、`dspy/primitives/runner.js:223-389`），支持 execute／register／mount_file／inject_var／sync_file／shutdown 六个方法。execute 前先跑 PYTHON_SETUP_CODE：stdout／stderr 重定向进 StringIO、定义 `last_exception_args`（用 `sys.last_exc` 取异常参数跨 JS 边界传回）、定义继承 BaseException 的 FinalOutput 类、按需给单输出签名兜底一个 SUBMIT（`dspy/primitives/runner.js:13-31`）。用户代码 `SUBMIT(...)` 抛 FinalOutput，Pyodide 报上来是异常——runner 把 errorType 为 FinalOutput 的异常改判为成功，从 `last_exception_args()` 里掏出载荷作为 final 结果（`dspy/primitives/runner.js:351-357`）。register 给每个工具生成带类型签名的 Python 包装函数，内部 `run_sync(_js_tool_call(...))` 调宿主（`dspy/primitives/runner.js:43-65`）；typed SUBMIT 也由 outputs 定义生成（`dspy/primitives/runner.js:69-89`）。

**REPL 类型（dspy/primitives/repl_types.py）**：三个全 frozen 的 pydantic 模型。`REPLVariable` 记六字段变量元数据，`from_value` 走 `serialize_for_json`，超 preview_chars 时头尾各半截断（`dspy/primitives/repl_types.py:38-64`），desc 只认 json_schema_extra 且跳过 `${name}` 占位符（`dspy/primitives/repl_types.py:69-74`）；`REPLEntry` 是一次 reasoning＋code＋output；`REPLHistory.append` 返回新实例而非原地改（`dspy/primitives/repl_types.py:148-151`），format 把每步渲染成 `=== Step N ===` 块，超长 output 头尾截断但标题保留真实字符数（`dspy/primitives/repl_types.py:111-119`）。

**沙箱序列化（dspy/primitives/sandbox_serializable.py）**：`SandboxSerializable` 四个抽象方法——sandbox_setup（沙箱内一次性 import）、to_sandbox（值序列化成 bytes）、sandbox_assignment（从数据表达式重建值的代码）、rlm_preview（给模型看的简述）（`dspy/primitives/sandbox_serializable.py:79-89`），docstring 用 DataFrame＋parquet＋base64 做完整示例（`dspy/primitives/sandbox_serializable.py:55-71`）。继承的 `__get_pydantic_core_schema__` 是直通校验＋str() 序列化（`dspy/primitives/sandbox_serializable.py:91-97`），这让子类能直接当 Signature 字段注解用；`build_repl_variable` 把 rlm_preview 当 preview、把 setup 里的 import 追加进 desc（「Sandbox imports available:」，`dspy/primitives/sandbox_serializable.py:120-126`），模型因此知道沙箱里已经有哪些名字可用。

## 3. 外部连接

- `PythonInterpreter` 的实例化点共三处：`dspy/predict/program_of_thought.py:63` 与 `dspy/predict/code_act.py:69`（同款 `or` 兜底写法，允许外部注入）、`dspy/predict/rlm.py:453`（未提供则每次 forward 新建并把 tools 与 output_fields 传进去）。
- `CodeInterpreter` 协议与 `CodeInterpreterError`、`FinalOutput`、`SIMPLE_TYPES` 的仓内消费者都集中在 RLM：类型注解（`dspy/predict/rlm.py:136`）、错误捕获（`dspy/predict/rlm.py:586`）、结果判别（`dspy/predict/rlm.py:551`）、工具参数类型筛选（`dspy/predict/rlm.py:351`；`dspy/primitives/python_interpreter.py:281` 也用 `SIMPLE_TYPES` 筛工具参数）；`dspy/predict/program_of_thought.py:149` 也用 isinstance 判 FinalOutput 后取 `.output`。
- REPL 三类型的仓内消费者除 sandbox_serializable.py 内部引用 REPLVariable（`dspy/primitives/sandbox_serializable.py:118`）外只有 `dspy/predict/rlm.py`：REPLHistory 直接当 Signature 字段类型用（`dspy/predict/rlm.py:313`），变量清单与历史在每轮拼进提示词。
- `SandboxSerializable` 走得最远——`dspy/__init__.py:22` 包门面导出；`dspy/predict/rlm.py:361-362` 见实例就转 `build_repl_variable`，`dspy/predict/rlm.py:382-419` 的注入流程先 `repl.start()`（`dspy/predict/rlm.py:388`），bytes 载荷 utf-8 解不开就退 base64（`dspy/predict/rlm.py:402-411`），最后把 setup＋assignment 拼成一次 execute（`dspy/predict/rlm.py:415-417`）。
- runner.js 只被 `dspy/primitives/python_interpreter.py:187` 启动（路径取自同目录，`dspy/primitives/python_interpreter.py:232-235`）；环境变量白名单经命令行参数传入、runner 在 `dspy/primitives/runner.js:208` 从 `Deno.args[0]` 读回。

## 4. 数据流

一次 RLM 迭代的沙箱侧全程：输入值先进 `_build_variables`——SandboxSerializable 走 build_repl_variable、普通值走 REPLVariable.from_value（`dspy/predict/rlm.py:356-366`）；解释器上下文就绪后，大对象注入：to_sandbox 的载荷作为变量传给 execute，沙箱里跑 setup 的 import 与 assignment 的重建代码（`dspy/predict/rlm.py:395-418`）。此后每轮：模型生成代码 → 宿主 `_inject_variables` 把本轮变量拼成赋值前缀（大变量走文件系统）→ JSON-RPC execute → runner.js 在 Pyodide 里 `loadPackagesFromImports` 按代码 import 自动装包（`dspy/primitives/runner.js:332`）→ 执行、捕获 stdout。代码若调工具：包装函数 run_sync 挂起等待 `_js_tool_call`，runner 往 stdout 发 tool_call 请求并阻塞在共享 stdinReader 上（`dspy/primitives/runner.js:151-167`），宿主 `_handle_tool_call` 执行 Python 函数、把结果写回 stdin。代码调 SUBMIT：沙箱内抛 FinalOutput(BaseException)，runner 改判成功、发 `{final: ...}`（`dspy/primitives/runner.js:351-357`），宿主包成 FinalOutput 信封（`dspy/primitives/python_interpreter.py:565-566`），RLM 校验输出字段齐全后才收尾；输出与错误一起进 REPLEntry，append 出新 REPLHistory 供下一轮提示词使用。

## 5. 设计决策

- **隔离靠进程与权限，不靠 Python**：沙箱是独立 Deno 进程里的 WASM，默认无文件系统／网络／环境变量；放行靠命令行白名单 + realpath 规范化。
- **FinalOutput 用异常做控制流**：沙箱内继承 BaseException（绕过用户 `except Exception`），跨边界时被 runner 识别改判为成功结果——沙箱崩溃与用户出错在协议上可区分。
- **大变量双通道**：100MB 以下走代码注入（简单直接），以上走虚拟文件系统绕开 FFI 崩溃点（Pyodide FFI 恰在 128MB 崩，阈值留 28MB 余量，`dspy/primitives/python_interpreter.py:27-29`）。
- **工具桥错误走数据不走协议**：`_js_tool_call` 失败时返回带 `__dspy_tool_bridge_error__` 键的 dict（`dspy/primitives/runner.js:148`），Python 包装层再抛 RuntimeError（`dspy/primitives/runner.js:61-63`）——避免 async 拒绝变成无人处理的顶层崩溃（另有 `unhandledrejection` 兜底打印 id=null 错误，`dspy/primitives/runner.js:136-139`）。
- **stdout 纪律**：Pyodide 装包消息会污染 stdout，宿主侧跳行上限防永久阻塞（`dspy/primitives/python_interpreter.py:369`）；execute 的 finally 段无条件恢复原 stdout／stderr，防止后续执行把 StringIO 当真流（`dspy/primitives/runner.js:372-382`）。
- **已知毛边**：`dspy/primitives/python_interpreter.py:6` 说协议定义在 interpreter.py——该文件不存在（改名后 docstring 未跟）；MockInterpreter 只在两处 docstring 里当例子（`dspy/primitives/code_interpreter.py:7`、`dspy/predict/rlm.py:112`），定义实际在 tests 目录；runner.js 依赖钉死 `deno.land/std@0.186.0`（`dspy/primitives/runner.js:4`）；sync_file 的写回失败被静默吞掉（`dspy/primitives/runner.js:252`）。

## 6. 新人提示

- 跑这层先装 Deno；没装时错误信息带安装命令（`dspy/primitives/python_interpreter.py:357-366`）。
- 同一实例不能跨线程用（`dspy/primitives/python_interpreter.py:205-209`）；要并行就开多实例，或用 start 预热做池（`dspy/primitives/code_interpreter.py:97`）。
- 「代码没输出」最常见的原因是忘了 print——execute 只回捕获的 stdout 或表达式结果（`dspy/primitives/code_interpreter.py:123-128`），RLM 也专门给模型写了提示文案（`dspy/predict/rlm.py:370`）。
- 变量名必须合法且不能叫 json（`dspy/primitives/python_interpreter.py:447-449`）；set／tuple 进沙箱会变成 list，拿回来的类型别指望还原（`dspy/primitives/python_interpreter.py:485-502`）。
- 想让自定义类型进 RLM 沙箱：继承 SandboxSerializable 实现四方法即可，pydantic 直通钩子让它同时能当 Signature 字段注解——比手写序列化拼代码稳。
- 排查沙箱问题先分清两类错：CodeInterpreterError 的消息前缀是沙箱内原始异常类型名（`dspy/primitives/python_interpreter.py:584`），NameError／TypeError 等是用户代码问题，"Deno exited"／"No response" 才是协议层问题（可能要重启实例）。
