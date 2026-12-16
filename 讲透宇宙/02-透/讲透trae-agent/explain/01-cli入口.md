# 01 CLI 入口：trae_agent/cli.py

## 角色定位

`trae_agent/cli.py`（731 行，全仓最大单文件）是 Trae Agent 的总前门：`pyproject.toml:44-45` 声明 `trae-cli = "trae_agent.cli:main"`，`main()` 在 `trae_agent/cli.py:725` 直接调 `cli()`。它用 click 组装出四个子命令——`run`（单任务）、`interactive`（交互会话）、`show-config`（查配置）、`tools`（列工具）——并独自扛下参数校验、Docker 环境预检、配置解析、控制台选型与异常兜底这一整套"进门仪式"。它不含任何 agent 智能逻辑，只负责把干净的 `Config` + `Agent` 交给运行时。

## 内部结构

文件骨架按职能切五块：

- **工具函数**：`resolve_config_file`（`trae_agent/cli.py:31`）实现 YAML→JSON 向后兼容——找 `.yaml` 不成自动换同名 `.json`，都没有就 `sys.exit(1)`；`check_docker`（:53）两级探活：先 `shutil.which("docker")` 查 CLI 存在，再 `docker version --format {{.Server.Version}}` 真发请求验 daemon，3 秒超时；`build_with_pyinstaller`（:89）是 Docker 模式"双胞胎工具"的构建现场——分别把 `edit_tool_cli.py` 与 `json_edit_tool_cli.py`（后者带 `--hidden-import=jsonpath_ng`）打成两个 PyInstaller 二进制，再手工搬运到 `trae_agent/dist`（:112-115 的三行 `cp` 连 `_internal` 目录都要整树拷入，因为 json_edit_tool 是 onedir 产物）。
- **`run` 命令**（:192）：全文件最重的一块，20 余个选项，其中 Docker 四选项 `--docker-image/--docker-container-id/--dockerfile-path/--docker-image-file`（:145-168）在 :226-240 用 `sum(bool(...)) > 1` 强制互斥，违反即红字报错退出。
- **`interactive` 命令**（:440）：按 `--console-type` 分流到 `_run_simple_interactive_loop`（:516）或 `_run_rich_interactive_loop`（:598）。
- **`show-config`**（:626）与 **`tools`**（:707）：两个纯展示命令。

## 外部连接

上游：click（命令组 `@click.group()` 在 :119-123）、rich（Panel/Table/Text 全套渲染）、`dotenv.load_dotenv`（:26，模块导入即执行）。下游：`trae_agent/utils/config.py` 的 `Config.create(...).resolve_config_values(...)`（:294-302）吃进 CLI 覆盖参数（provider/model/base_url/api_key/max_steps 优先级高于配置文件）；`trae_agent/utils/cli` 的 `ConsoleFactory`（:317-319）产出 simple/rich 两态控制台；最终在 :352-359 组装 `Agent(agent_type, config, trajectory_file, cli_console, docker_config, docker_keep)`。`tools` 命令延迟导入 `tools_registry`（:709），注册表实含 bash/ckg/TextEditor/json_edit/SequentialThinking/TaskDone 六件。Docker 路径上首次运行会触发 :272-274 的懒构建（判 `trae_agent/dist/_internal` 存在性），随后交给 base_agent 侧的 `DockerManager`。

## 数据流

`run` 的主链路：任务文本（位置参数或 `--file` 读入，:277-292 二者互斥）→ Docker 配置四选一折叠成 dict（:242-259）→ Config 解析 → ConsoleFactory → working_dir 规整（:331-350 强制绝对路径，注意 :334 的 `os.chdir` 被注释掉，真正的 chdir 推迟到 :361-363 且仅非 Docker 模式执行）→ `Agent` 构造 → `task_args` 组包（:369-375：`project_path/issue/must_patch/patch_path`，其中 `must_patch` 是字符串 `"true"/"false"` 而非布尔，是为了直塞 `extra_args: dict[str,str]`）→ `asyncio.run(agent.run(task, task_args))`（:382）。异常兜底三层：KeyboardInterrupt 保留部分轨迹（:386-389）；`DockerException` 单独给出人话提示（:392-399）；其余打印 traceback 后仍然报告轨迹已存（:410）。交互模式则由 :524 的 `while True` 驱动，`get_task_input`（:526）吃任务，help/status/clear 三个保留字走 :531-564，每轮任务用 `asyncio.create_task` 把 console 与执行并跑（:579-580）。

## 设计决策

- **Docker 互斥用求和判**：:226-236 用 `sum([bool(x) for x in ...]) > 1` 而非嵌套 if，新增 Docker 选项时只需往列表加一项。
- **配置文件向后兼容前置化**：YAML 是新默认（`--config-file` 默认值 `trae_config.yaml`，:137-141 支持 `TRAE_CONFIG_FILE` 环境变量），但 `resolve_config_file` 让旧 JSON 用户零迁移成本。
- **simple/rich 双控制台**：rich 模式（textual TUI）由控制台自己接管交互（:598-611 只 `set_agent_context` 后 `await cli_console.start()`），simple 模式保留传统 REPL——同一 agent 两种皮。
- **`show-config` 的 API key 脱敏**：:691 只显示 `Set (前4...后4)`，而 temperature/top_p/top_k 全裸打，且 top_k 仅 anthropic 才有该行（:700-701）。
- `tools` 命令对加载失败的工具不炸整体，红字标错继续列（:715-720）。

## 新人提示

1. 改 Docker 选项时先过 :226 的互斥清单，忘了同步会出现"两选项悄悄互相覆盖"的静默 bug。
2. `build_with_pyinstaller` 用 `os.system` 拼 shell（:90/:112-116），路径含空格会碎；调试构建失败先看 `trae_agent/dist` 是否残留半成品。
3. `run` 里 :334 注释掉的 chord 与 :363 真 chdir 是两代人写的——别急着"修复"注释，Docker 模式下宿主机 chdir 会破坏 `DockerToolExecutor` 的 `host_workspace_dir` 映射。
4. 版本号 `0.1.0` 硬编码在 :120 的 `version_option`，与 pyproject 各维护一份，发版要改两处。
5. 交互模式 `status` 命令读的是 `agent.agent_config.model.model_provider.provider`（:551），依赖 Agent 内部结构，重构 BaseAgent 时这里会先断。
