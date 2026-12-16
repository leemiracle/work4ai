# trae-agent 新人导览（ONBOARDING）

> 版本锚定：bytedance/trae-agent @e839e55（2026-02-05），trae-agent 0.1.0，Python>=3.12。
> 图谱：270 节点/598 边/14 层/16 步 tour（.understand-anything/knowledge-graph.json，fingerprints 102 文件基线）。

## 1. 这是什么项目

trae-agent 是字节跳动开源的 AI 软件工程 agent 框架——一个跑在终端里的编程 agent：你给它一个任务（修 bug、写功能），它循环调用 LLM、执行工具（bash/文件编辑/JSON 编辑等）、直到任务完成或步数耗尽。与 Claude Code、OpenHands 同赛道，差异化在于：多 LLM 供应商一等公民（七家 provider 开箱即用）、内置 CKG 代码知识图查询工具、Docker 沙箱隔离执行、以及一套完整的三基准评测 harness（SWE-bench / SWE-bench-Live / Multi-SWE-bench）。

安装入口在 `pyproject.toml:44-45`：`trae-cli = "trae_agent.cli:main"`。最小启动：`uv pip install -e .` 后 `trae-cli run --task "..."`，配置文件走新版 YAML（`trae_config.yaml.example`，旧 JSON 路径已废弃见 docs/legacy_config.md）。

代码规模很克制：主包 trae_agent 约 40 个源文件，最大单文件是 `trae_agent/cli.py`（731 行），核心 agent 循环 base_agent.py 只有 200 余行——这是一个"读得完"的 agent 框架。

## 2. 总体架构：一条主链 + 三个支撑面

```
trae-cli (cli.py)
   │  配置装配 (utils/config.py YAML → AgentConfig)
   ▼
Agent 编排 (agent/agent.py 按 AgentType 构造)
   │
   ▼
TraeAgent (agent/trae_agent.py, 注入系统提示词+task)
   │
   ▼
BaseAgent.run() ──► LLMClient (utils/llm_clients/ 七 provider)
   │  while step<=max_steps
   ├─► ToolExecutor（本地）或 DockerToolExecutor（沙箱）
   │      └─ bash / edit / json_edit / sequentialthinking / task_done / ckg
   └─► TrajectoryRecorder (utils/trajectory_recorder.py 落 JSONL)
```

三个支撑面：**观测面**（trajectory_recorder + lake_view 步骤摘要 + 控制台三形态）、**隔离面**（agent/docker_manager.py 容器生命周期 + tools/docker_tool_executor.py 路径翻译）、**协议面**（utils/mcp_client.py 接外部 MCP 服务器，tools/mcp_tool.py 把远端工具包装成本地 Tool）。评测线 evaluation/ 是独立的双轨世界（主编排 + patch_selection 选择器），与主仓共享工具设计但进程协议完全不同。

## 3. 核心链路：agent 循环怎么转

一切发生在 `trae_agent/agent/base_agent.py:147` 起的 execute_task 方法里（注意：CLI 调用的 `run` 是工厂类 Agent 的方法，见 `trae_agent/agent/agent.py:59`，真正主循环在 BaseAgent.execute_task——此处命名易误读）。`base_agent.py:163` 的 `while step_number <= self._max_steps` 是整个项目的心跳：每步把消息历史交给 LLM（`_run_llm_step`），解析出工具调用，执行后把结果回填进消息历史，直到 agent 调用 task_done 工具（state 变 COMPLETED）或步数耗尽（final_result 置 "Task execution exceeded maximum steps..."，见 base_agent.py:179 附近）。

系统提示词是行为契约：`trae_agent/prompt/agent_prompt.py:4` 定义 TRAE_AGENT_SYSTEM_PROMPT——"专家级 AI 软件工程 agent"人设 + 绝对路径规则 + 七步工程方法论，由 `trae_agent.py:174` 注入。TraeAgent（trae_agent.py:103 new_task）相对基类的特化是软件工程语境：注入 project_path/issue，产出 SWE-bench 风格的 git diff 补丁。

工具接线板在 `trae_agent/tools/__init__.py:27` 的 tools_registry——六个名字到类的映射：bash / str_replace_based_edit_tool / json_edit_tool / sequentialthinking / task_done / ckg。注意默认 YAML 配置只开前四件（`trae_config.yaml.example:6-9`），ckg 与 json_edit_tool 需显式加名单；MCP 工具不进注册表，走动态发现（见第 5 节）。

## 4. LLM 七 provider：门面 + 协议复用

`trae_agent/utils/llm_clients/llm_client.py:15` 定义 LLMProvider 枚举，`:27` 的 LLMClient 门面按枚举 match 分发到七家实现：openai / anthropic / azure / google / ollama / doubao / openrouter。

三个值得注意的设计：
- **OpenAI 走 Responses API**：`openai_client.py:48` 用 `client.responses.create` 而非 chat.completions——这是新一代 API 形态，消息结构与工具调用协议都不同，读代码时别按 chat.completions 直觉套。
- **协议复用基座**：`openai_compatible_base.py`（286 行，目录里最大）抽象出 ProviderConfig，doubao（火山方舟）、ollama、openrouter 三家复用 OpenAI 兼容协议，只差 base_url 与认证头。`openrouter_client.py:73` 默认指向 `https://openrouter.ai/api/v1`。
- **重试兜底**：`retry_utils.py` 的 retry_with 装饰器随机退避 3-30 秒重试，所有 provider 调用共用。

另两处易误读点：Anthropic 客户端把 str_replace_based_edit_tool / bash 直映射为官方内置工具 TextEditor20250429 / ToolBash20250124Param（anthropic_client.py:75-86，走服务端原生执行）；Ollama 客户端建了 openai.OpenAI 实例（ollama_client.py:32-38）却从未使用，实际调用走 ollama.chat（:65）——死代码别当协议复用证据。

消息类型 `llm_basics.py` 的 LLMMessage 有四个槽（role/content/tool_call/tool_result）——工具调用结果作为独立消息槽而非拼接文本，这是多 provider 统一抽象的关键。

## 5. 工具与隔离：五件套、CKG、MCP、Docker

**工具基座**：tools/base.py 定义 Tool 抽象类与 ToolError/ToolResult/ToolCall 类型，所有工具（含 MCP 包装与评测子树）都实现同一 execute 接口。bash_tool 维持持久 shell 进程、哨兵串捕获退出码；json_edit_tool 用 jsonpath_ng 库解析 JSONPath（json_edit_tool.py:10-12 import Fields/Index/parse——注意并非自实现；CLI 双胞胎保留该依赖，故打包必须 --hidden-import=jsonpath_ng）。

**CKG 代码知识图**（本仓特色）：`ckg_tool.py:11` 的 CKGToolCommands 只有三命令——search_function / search_class / search_class_method。底层 `ckg/ckg_database.py:51` get_git_status_hash 做快照指纹：干净仓返回 `git-clean-<commit>`（:72），脏仓追加状态 md5 前 8 位成 `git-dirty-<commit>-<hash>`（:76）；按指纹在 `~/.trae-agent`（constants.py:6）分 sqlite 库（ckg_database.py:31），代码变更自动换库、同快照零重复解析。

**MCP**：`utils/mcp_client.py:58` 唯一真实现是 stdio_client（stdio 传输）；`:47-50` 对 http_url / websocket 直接 raise NotImplementedError——配置格式里预留了字段但传输层只有 stdio 能跑，接 MCP 服务器时（如 YAML 样例的 playwright）实际走的是子进程 stdio 协议。

**Docker 隔离**：agent/docker_manager.py 支持四种启动来源（现成镜像/容器 ID/Dockerfile 构建/tar 导入）；tools/docker_tool_executor.py:35 _translate_path 把宿主 workspace 路径翻译成容器内路径，按工具名路由——编辑类工具本地执行、bash 进容器。配套的 `edit_tool_cli.py` / `json_edit_tool_cli.py` 是 PyInstaller 单文件独立版双胞胎：内嵌 Tool 基类与 override 空装饰器剥掉包依赖，构建入口就在 cli.py:89 build_with_pyinstaller，产物拷入容器 /agent_tools 供沙箱内调用。

## 6. 配置与可观测性

配置两代并存：新版 `utils/config.py`（410 行）解析 YAML 为 dataclass 树（model_providers/models/agents 三节，config.py:221 起 yaml.safe_load）；旧版 legacy_config.py 读 trae_config.json（docs/legacy_config.md 标记废弃）。两代默认值有差异：新版 max_steps 200（yaml 样例:5），旧版 20（json 样例:3）——读旧文档时注意口径。

Lakeview 与轨迹是可观测性双件：`utils/trajectory_recorder.py` 把任务元信息、每次 LLM 交互（输入消息/响应/usage 含 cache 与 reasoning token）、agent 步骤三类记录落 JSONL（docs/TRAJECTORY_RECORDING.md 有完整文档）；`utils/lake_view.py` 用独立配置的 LLM（yaml 样例里的 lakeview_model）对每步跑 EXTRACTOR_PROMPT 生成人读摘要，enable_lakeview 开关控制。CLI 查看轨迹用 `trae-cli trajectory`（cli.py:414 附近命令），控制台三形态（SIMPLE 纯文本/RICH Textual TUI）由 utils/cli/console_factory.py 工厂分发。

## 7. 评测线：独立的双轨世界

evaluation/ 是主仓之外的完整评测体系，双轨：

**主编排**：run_evaluation.py（474 行）的 BenchmarkEvaluation 类管 Docker 镜像检查/拉取、容器准备、trae-agent 注入、逐实例跑 agent 生成补丁；utils.py 的 BENCHMARK_CONFIG 注册表装配三基准差异；setup.sh 按 harness 类型 clone 评测仓。

**选择器子系统**（patch_selection/）：不同的任务——从 N 个候选补丁里选出正确的。selector.py 入口 11 个 argparse 参数（add_argument 实数）；selector_evaluation.py 按 group 切分候选并做回归测试预筛，全成/全败组直接跳过 agent（省钱的关键设计）；selector_agent.py 生成"选择者"角色提示。其工具子树 trae_selector/tools/tools/ 与主仓同源异构：bash.py 哨兵是 `<<exit>>`（主仓哨兵串不同）、edit.py 多 undo_edit 命令、execute_bash.py:31 用 sys.argv 传参起独立进程、execute_str_replace_editor.py:18/:43 用 pickle 从 file_history.pkl 恢复/持久化编辑历史——argv+pickle 进程协议完全独立于主仓的进程内调用。

`server/` 目录只有 Readme.md（FastAPI 无状态化规划），未开工——roadmap.md 的 SDK 化/沙箱增强/组件化拆分三方向都还在纸面。

## 8. 上手路线与测试

建议阅读顺序（对应图谱 tour 16 步）：cli.py 入口 → utils/cli 控制台 → config.py 配置树 → base_agent.py 循环 → llm_client.py 门面 → tools/ 五件套 → ckg/ → mcp_client.py → docker 线 → 评测线。

测试在 tests/（11 个 pytest 文件）：tests/agent/test_trae_agent.py 覆盖 git diff 生成/补丁过滤/受保护属性限制；tests/tools/ 覆盖五件套工具命令矩阵；tests/utils/ 覆盖新旧配置与四个 provider 客户端（test_openrouter_client_utils 需真 API key 属集成测）。CI 双工作流：.github/workflows/pre-commit.yml 质量门 + unit-test.yml（Python 3.12），均仅官方仓生效。开发环境用 uv（Makefile 双轨命令集，CONTRIBUTING.md 有完整流程）。

一句话总结：trae-agent 用最小的循环内核（200 行 base_agent）+ 七 provider 门面 + 可插拔工具注册表，搭出了一个工业可用、可评测、可观测的编程 agent 骨架——它的价值不在单点创新，而在每个环节都给出了干净的可扩展接缝。
