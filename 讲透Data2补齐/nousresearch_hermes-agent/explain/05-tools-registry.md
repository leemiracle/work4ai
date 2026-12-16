# 05 · tools/registry.py + tools/__init__.py —— 工具注册表：自注册模型与六环境继承网

## 一、角色定位

`tools/registry.py`（589 行）是工具系统的中央账本：每个工具文件在模块顶层调用 `registry.register()` 声明 schema/handler/toolset 归属/可用性检查，`model_tools.py` 只查账本不再自建平行结构。图谱 pagerank #6、49 条入边；tools/ 目录 32 个文件共 72 次 register（多 schema 工具一文件多注册）。

`tools/__init__.py`（25 行）是包门禁，唯一职责是**不做事**——docstring 明言"Importing tools should not eagerly import the full tool stack, because several subsystems load tools while hermes_cli.config is still initializing"（tools/__init__.py:4-6）；唯一出口 `check_file_requirements`（:18）也在函数体内才惰性 import terminal_tool。

本篇一并覆盖注册表两大下游：terminal_tool.py 的**环境工厂**与 environments/ 的**六环境继承网**。

## 二、内部结构

**导入链宪法**（tools/registry.py:7-14 docstring 示意图）：`registry.py（不 import 工具文件）← tools/*.py（模块级 import registry）← model_tools.py（import registry + 全部工具模块）← run_agent.py/cli.py`——循环导入靠"账本零上行依赖"结构性破掉。

四大件：
1. **AST 探测**：`_is_registry_register_call`（tools/registry.py:29）判定 `registry.register(...)` 节点；`_module_registers_tools`（:42）只扫模块顶层语句（防误收函数内注册的辅助模块）；`discover_builtin_tools`（:57）glob 全目录、排除 `__init__.py/registry.py/mcp_tool.py` 三特例后逐个 import 触发自注册，单个失败仅 warning。
2. **ToolEntry**（tools/registry.py:77-106）：`__slots__` 十字段容器。最讲究的 `dynamic_schema_overrides`（:99-106）——零参返回 schema 覆盖的 callable；注释举例 delegate_task 描述须实时反映 delegation.max_concurrent_children/max_spawn_depth，否则模型被告知错误限额。
3. **check_fn TTL 缓存**：`_CHECK_FN_TTL_SECONDS = 30`（tools/registry.py:121）+ `_check_fn_cached`（:126）+ `invalidate_check_fn_cache`（:144）。注释理由：check_terminal_requirements 探 Docker/Modal、浏览器检查探 playwright，外部状态以人类时间尺度变化；30 秒让 `hermes tools enable` 一两回合内生效。
4. **ToolRegistry**（tools/registry.py:151-540）：RLock（:161）+ 单调 `_generation` 计数（:167，供外部按代 memoize）；`register`（:234）的**影子拒绝**——同名不同 toolset 默认拒收，MCP→MCP 覆写放行（服务器刷新合法），`override=True` 是插件替换内置工具的显式 opt-in（INFO 留审计痕）；`deregister`（:307）服务 MCP `tools/list_changed` 的 nuke-and-repave；`get_definitions`（:337）做 check_fn 过滤 + 动态覆盖 + OpenAI function 包装；`dispatch`（:390）自动桥接 async handler（借 model_tools._run_async）并把异常统一成 `{"error": ...}`（经 `_sanitize_tool_error` 防框架 token 泄给模型）。尾部 `tool_error`/`tool_result`（:563、577）两个 JSON 助手消除成百上千处样板；单例 `registry = ToolRegistry()`（:544）。

**环境继承网**（tools/environments/）：ABC `BaseEnvironment`（tools/environments/base.py:288，895 行，含 `ProcessHandle` Protocol tools/environments/base.py:187）；六后端子类——Local（tools/environments/local.py:495）、Docker（docker.py:503）、SSH（ssh.py:36）、Singularity（singularity.py:158）、Modal（modal.py:164）+ ManagedModal（managed_modal.py:36，直连/托管两态）、Daytona（daytona.py:30）。工厂 `_create_environment`（tools/terminal_tool.py:1199）按 env_type 六选一（"local"/"docker"/"singularity"/"modal"/"daytona"/"ssh"），Docker 分支先跑孤儿收割（issue #20561，每进程一次）。

## 三、外部连接

- **上游模型面**：model_tools.py 的 `get_tool_definitions`（model_tools.py:272）是主消费者，memo 以 config.yaml mtime+size 为键——与 dynamic_schema_overrides 注释（tools/registry.py:367-371）形成两级缓存对位。
- **工具文件**：32 个文件模块级 `from tools.registry import registry, tool_error, tool_result` 注册——discover_builtin_tools 只是点燃这条链。
- **MCP 动态工具**：mcp_tool.py 被探测排除，但运行时用 register/deregister 增删 MCP 工具——generation 计数为这种并发突变而设。
- **终端工具族**：terminal_tool.py（2678 行）既是注册者又是工厂宿主：`_get_env_config`（tools/terminal_tool.py:1063）读配置、`_get_modal_backend_state`（:1190）判 Modal 形态、:2018 处会话中途重建环境。
- **网关/CLI**：按平台裁剪工具集（第 1 篇），最终都汇到本注册表查询。

## 四、数据流

启动装配：宿主 → model_tools.py → `discover_builtin_tools()`（tools/registry.py:57）→ 工具文件顶层 `registry.register(...)`（:234）→ 影子检查 → 入账、bump generation。

每回合取定义：agent 请求 → `get_definitions(tool_names)`（tools/registry.py:337）→ 快照 → 逐工具过 check_fn（30s TTL + 调用内去重）→ 动态覆盖合并 → function schema 发给模型。

模型调用：`dispatch(name, args)`（tools/registry.py:390）→ 查 entry → sync 直调 / async 桥接 → 异常统一 `{"error": <sanitized>}`。终端类工具 handler 再进环境工厂：`_create_environment("docker", ...)`（tools/terminal_tool.py:1199）→ 读 container_config（cpu/memory/disk/persistent/volumes）→ 实例化 Environment → `execute()` 在沙箱跑命令。

配置变更流：`hermes tools enable` → `invalidate_check_fn_cache()`（tools/registry.py:144）→ 下次 get_definitions 重新真探。

## 五、设计决策

1. **零上行依赖的账本**：registry.py 不 import 任何工具文件（docstring 铁律），工具文件反向上门注册——dependency inversion，循环导入结构上不可能；AST 预筛（tools/registry.py:42）让"发现"也免先 import。
2. **影子拒绝三档**（tools/registry.py:259-289）：默认拒 / MCP 互覆放行 / override 显式替换——一个方法处理插件生态的敌意与善意。
3. **两层缓存各管一段**：check_fn 30s TTL 管外部状态新鲜度，generation 管注册表结构版本，外部（model_tools 的 config mtime memo）挂第三层——每层都有显式失效口。
4. **__init__.py 的克制**：包门面只有一个惰性函数——与 config.py 初始化期的竞态（第 4 篇）从源头规避；`__all__ = ["check_file_requirements"]`（tools/__init__.py:25）把契约钉死。
5. **环境的 ABC+工厂**：六后端同一 `execute()` 接口，工厂集中读配置——切沙箱后端是配置项而非代码改动；Docker 孤儿收割放工厂（跨会话进程级关注）而非环境类。

## 六、新人提示

- **加新工具**：tools/ 新建文件、模块顶层 register——import 即注册，无需改中心清单；`tool_error/tool_result`（tools/registry.py:563、577）是返回值标配。
- **schema 里不能写死的东西**（依赖当前配置的限额）用 `dynamic_schema_overrides` callable，别在注册时快照——delegate_task 注释（tools/registry.py:100-105）是范本。
- **排查"工具没出现"三连问**：check_fn 真探结果（TTL 可能给旧答案，先 invalidate）、是否被影子拒绝（grep agent.log "registration REJECTED"）、toolset 是否被平台裁剪。
- **环境 bug 分层**：接口问题看 tools/environments/base.py:288 的 ABC；后端问题看对应子类；"选错后端"看 tools/terminal_tool.py:1199 工厂与 `_get_env_config`（:1063）。
- 相关阅读：第 2 篇（dispatch 结果如何进对话）、第 6 篇（同为"注册表+插件"范式的 provider 侧对照）。
