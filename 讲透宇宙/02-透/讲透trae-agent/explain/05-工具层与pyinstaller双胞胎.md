# 05 · 工具层与 PyInstaller 双胞胎——同一工具的两种存在形态

## 角色定位

`trae_agent/tools/` 是 agent 的手：基座 `base.py:74` 定义 Tool 抽象类，`tools_registry` dict（`__init__.py:27`）映射 6 个注册名到实现类，`base_agent.py:43` 装配期逐名实例化。本篇主角：持久 shell 的 bash_tool、str_replace 编辑器与 JSON 编辑器，以及它们的 **PyInstaller 双胞胎**——`edit_tool_cli.py` 与 `json_edit_tool_cli.py` 两个独立可执行版，专为 Docker 模式拷进容器 `/agent_tools`（`docker_manager.py:16`）后由 `DockerToolExecutor` 以子进程调用。双胞胎不是死代码：`trae_agent/cli.py:274`：首次用 `--docker` 且 `trae_agent/dist` 不存在时现场 `build_with_pyinstaller()`（`cli.py:89`）。

## 内部结构

基座 `base.py`：`ToolError`（`:16`）、`ToolExecResult`（`:25`）、`ToolResult`（`:34`，带 Gemini name 与 OpenAI id 双供应商字段）、`ToolCall`（`:49`）、`ToolParameter`（`:63`）；`get_input_schema` 按 provider 分叉——OpenAI strict mode 要求全部参数进 required 并加 nullable（`:144-153`）。`ToolExecutor`（`:182`）按 `_normalize_name`（小写去下划线，`:195-197`）建路由表并支持并行执行（`:238`）。

三件主工具：`_BashSession`（`bash_tool.py:19`）跨调用维持一个 bash 进程，靠哨兵串 `",,,,bash-command-exit-__ERROR_CODE__-banner,,,,"`（`:28`）回传退出码；`TextEditorTool`（`edit_tool.py:27`，注册名 `str_replace_based_edit_tool`，`:39`）四命令 view/create/str_replace/insert（`:18-23`）；`JSONEditTool`（`json_edit_tool.py:17`）四操作 view/set/add/remove（`:64`）。**纠正一个常见误传：主仓 JSONPath 并非自实现，`json_edit_tool.py:10-12` 明确 `from jsonpath_ng import ...`，`_parse_jsonpath`（`:186-193`）只包一层错误处理**。真正"自实现"的是 edit_tool_cli.py 的基座复刻（见设计决策）。

## 外部连接

上游是 `base_agent.py:43`（registry 取类）与 `DockerToolExecutor`（`docker_tool_executor.py:9`）——Docker 模式下它包装原 executor，把 `docker_tools` 名单内调用改道容器（`:61-62`）。下游连接 Docker：`_copy_tools_to_container`（`docker_manager.py:162`）在容器启动后 `docker cp` 工具目录进 `/agent_tools`（`:174`）。构建链在 `trae_agent/cli.py`：`build_with_pyinstaller`（`:89-116`）两次调 pyinstaller——edit_tool 入口 `edit_tool_cli.py`（`:97`），json_edit_tool 入口 `json_edit_tool_cli.py` 加 `--hidden-import=jsonpath_ng`（`:107`）——产物收进 `trae_agent/dist`（`:112-115`）。

## 数据流

本地模式一条直线：模型产出 ToolCall → `ToolExecutor.execute_tool_call` → 具体工具 `execute`。bash 持久会话细看：命令包成 `( 命令 ); echo 哨兵`（`bash_tool.py:115-119`；Windows 分支走 `cmd.exe /v:on`，`:53`/`:111`），随后**不读流而是直接窥视 StreamReader 的 `_buffer`**（`:129`），轮询到哨兵前缀就 rpartition 出输出与退出码（`:132-141`），清空 buffer 供下轮使用（`:156-157`）。Docker 模式多两跳：`_execute_in_docker` 先把名为 `path` 的参数翻译成容器路径（`:87`；`_translate_path` 用 `os.path.commonpath` 判定，`:40-43`），再拼 CLI：edit_tool 拼成 `/agent_tools/edit_tool str_replace --path '...' --old_str '...'`（`:113`/`:123`），bash command 原样作 shell 命令（`:97-101`），经 `docker_manager.execute` 进容器（`:149`）。`parallel_tool_call` 在 Docker 模式被显式降级为顺序执行（`:70-75`）。

## 设计决策

**双胞胎的本质是"依赖瘦身复制"而非抽象共享**：`edit_tool_cli.py:7-46` 自带 "Dependency Definition Area"——空函数版 `override` 装饰器（`:9-10`）、极简 `Tool` 基类（`:14-16`）、`ToolError`/`ToolExecResult`/`ToolParameter` 原地重写，为的是单文件零内部依赖可打包；json 双胞胎同款（`json_edit_tool_cli.py:12-46`），但**保留** jsonpath_ng 依赖（`:7-9`），代价是打包必须 hidden-import、产物连 `_internal` 目录一起拷（`cli.py:114`）。双胞胎与主仓存在静默漂移：CLI 版 `SNIPPET_LINES = 5`（`edit_tool_cli.py:50`）而主仓是 4（`edit_tool.py:24`）；CLI 版截断上限 20000（`:42`）而主仓 16000（`run.py:18`）；CLI 版 `--new_str` 默认空串（`:430`）而主仓允许 None。主仓 edit_tool 明示裁剪：undo_edit 被移除未实现（`edit_tool.py:276`）——对比 evaluation 子树 edit.py 保留 undo_edit，是"同源异构"的实证。哨兵对比同理：主仓哨兵自带 ERROR_CODE 槽位（`bash_tool.py:28`），evaluation 子树用朴素 `<<exit>>`——前者退出码嵌在哨兵里，后者靠额外解析。

## 新人提示

- 改 edit_tool 逻辑时**必须同步改双胞胎**，否则 Docker 模式行为分叉；三处漂移（SNIPPET_LINES/截断上限/new_str 默认值）说明维护者也没同步做到。
- `DockerToolExecutor` 只翻译参数名恰为 `path` 的值（`:87`），json_edit_tool 的参数叫 `file_path`——Docker 模式 JSON 路径**不**翻译，须用容器内绝对路径。
- 命令拼接靠 f-string 引号包裹（`:123`），参数值含单引号即破碎——已知注入面，排查古怪 bash 报错先查这里。
- 本地复现：`pyinstaller --name edit_tool trae_agent/tools/edit_tool_cli.py`，json 版加 `--hidden-import=jsonpath_ng`。
- `_BashSession` 超时后进入 `_timed_out` 状态拒绝后续命令（`bash_tool.py:96-99`），须靠 restart 参数重开会话（`:214-220`）；提示词"长命令放后台"的叮嘱（`:188`）就是防这个状态。
