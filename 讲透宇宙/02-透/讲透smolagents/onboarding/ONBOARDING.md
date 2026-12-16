# smolagents 新人导航（ONBOARDING）

> 仓：huggingface/smolagents @227ef5e4 · v1.27.0.dev0 · 图谱 703 节点/1520 边/15 层/16 步 tour（`.understand-anything/knowledge-graph.json`）
> 定位一句话：HuggingFace 官方极简 agent 框架，口号「Agents that think in code!」——agent 用**写 python 代码**的方式表达动作，而不是 JSON 工具调用。

## 1. 这是什么：一千行的 agent 心脏

`pyproject.toml:8` 自述为 "a barebones library for agents. Agents write python code to call tools or orchestrate other agents"。极简是产品主张而非工程妥协：核心逻辑全部集中在 `src/smolagents/agents.py` 一个文件（README 原话「~1,000 lines of code」），全包只有 20 个源文件、依赖仅 3 个（`pyproject.toml:14-18`：huggingface-hub/requests/rich），其余能力（gradio/mcp/litellm/vllm/e2b/docker/modal/blaxel）全部走 optional-dependencies 按需安装。

两个差异化主张：
1. **CodeAgent 优先**：动作是 python 代码块（在沙箱里执行），比 JSON 工具调用更擅长组合逻辑——一次写 for 循环顶十次串行工具调用；
2. **模态与供应商无关**：文本/视觉/音频输入（`agent_types.py:62/74/176` 的 AgentText/AgentImage/AgentAudio），十种模型后端，工具可来自 MCP/LangChain/Hub Space。

安全是 code agent 的生命线：进程内 AST 解释器 + E2B/Docker/Modal/Blaxel 四档云沙箱（README 明示，对应 `remote_executors.py:335/551/726/859` 四个执行器类）。

## 2. 上手地图：从哪进

- **包入口** `src/smolagents/__init__.py`：14 个子模块星号再导出。注意 `:20` 的注释实证了导入顺序的秘密——`agents` 必须先于 `cli` 导入以避免循环依赖（cli 反过来 import agents 的 GradioUI 入口），`cli` 因此排在最后（`:32`）。
- **五分钟能跑通**：`pip install "smolagents[toolkit]"` → `CodeAgent(tools=[...], model=...)` → `agent.run(task)`。官方路径见 `docs/source/en/guided_tour.md`。
- **CLI 交互模式**：`smolagents` 命令 → `cli.py:110` interactive_mode（rich 驱动的 REPL，`:188` load_model 支持从模型 ID 选择后端，`:219` run_smolagent 组装 agent）。
- **Web UI**：`GradioUI(agent).launch()`——`gradio_ui.py:279`。
- **读文档**：`docs/source/en/` 是正源（其余 es/hi/ko/zh 四语言全部从它翻译派生，各语言 `_toctree.yml` 与 en 版 related）。

## 3. 架构总览：五个子系统

```
┌─ agents.py:268 MultiStepAgent（ReAct 主循环：run→step→extract_action）
│    ├─ ToolCallingAgent :1215（JSON 工具调用范式）
│    └─ CodeAgent        :1505（python 代码动作范式）
├─ tools.py:106 Tool ← default_tools.py（11 内置）← mcp_client.py:33 MCPClient
├─ models.py:452 Model ← ApiModel:1138 ← OpenAI/LiteLLM/VLLM/MLX/Transformers/Bedrock...
├─ local_python_executor.py（AST 解释器）← remote_executors.py:53（E2B/Docker/Modal/Blaxel）
└─ memory.py:214 AgentMemory + monitoring.py:81 Monitor + serialization.py（checkpoint）
```

`prompts/` 三 YAML（code_agent 313 行/structured 257/toolcalling 242）是系统提示词模板，由 `agents.py:102` populate_template 做变量插值渲染。

## 4. 核心深读：四个必懂文件

**agents.py（心脏）**：`MultiStepAgent.run`（`:436`）实现「初始化系统提示词→循环调 `step`（`:782` 抽象方法）→FinalAnswerTool 出现即停」的 ReAct 循环。两个具象子类只差 `step` 的实现：ToolCallingAgent 走 `process_tool_calls`（`:1361`）解析模型 JSON；CodeAgent 走 `_step_stream`（`:1638`）截取 ```python 代码块交给执行器。`:639` `_generate_planning_step` 是可插拔规划钩子（PlanningStep 先于执行步落记忆）。`:892` save/`:1011` from_dict/`:1065` from_hub 支撑 agent 作为 artifact 在 Hub 分发。

**tools.py（原子层）**：`Tool` 基类（`:106`，继承 `:98` BaseTool）四元组元数据 name/description/inputs/output_type 决定喂给模型的 JSON schema；`@tool` 装饰器（`:1061`）把普通函数一键变 Tool；`:840` load_tool 从 Hub 拉工具、`:895` ToolCollection 批量挂载（含 from_mcp/from_langchain/from_space）。`tool_validation.py:11` MethodChecker（ast.NodeVisitor）在 save/序列化时拦截危险属性写操作——防 prompt injection 借工具持久化。

**models.py（供应商矩阵）**：`Model` 基类 `:452` 定义 generate/generate_stream 双通道与 TokenUsage 统计；`:1138` ApiModel 收敛 HTTP 类后端；十具象类覆盖本地（TransformersModel `:860`/VLLMModel `:633`/MLXModel `:751`）与托管（OpenAIModel `:1646`——注意 `OpenAIServerModel` 只是 `:1796` 的别名赋值、AzureOpenAIModel `:1799`、AmazonBedrockModel `:1859`、LiteLLMModel `:1205` 及 Router `:1363`、InferenceClientModel `:1456`）。换供应商=换构造函数，agent 零改动。

**local_python_executor.py（安全底座）**：不是 `exec()`！是 AST 逐节点求值解释器（evaluate_call/evaluate_assign 等函数族），`DANGEROUS_MODULES:130`+`DANGEROUS_FUNCTIONS:143` 双黑名单，import 走 `build_import_tree:360` 白名单。`PythonExecutor` 抽象在 `:1677`，与 remote_executors 的四档云沙箱同接口。生产建议：不可信代码务必上 RemotePythonExecutor（`remote_executors.py:53`）。

## 5. 数据流：一次 run 的生命周期

1. `agent.run(task)` → system_prompt 渲染（YAML 模板+工具定义代码，`tools.py:1335` get_tools_definition_code 把工具签名转成 python 函数声明进提示词）；
2. memory.reset → SystemPromptStep+TaskStep 入列（`memory.py:200/187`）；
3. 循环：model.generate（流式 delta 经 `models.py:220` agglomerate_stream_deltas 聚合）→ CodeAgent 抽代码块 → executor 执行 → 产出观察（ActionStep `memory.py:51` 记录 model_output/tool_calls/observations/error 全量）→ 回灌 write_memory_to_messages；
4. FinalAnswerTool 触发 → `_validate_final_answer`（`agents.py:613`）→ RunResult；
5. Monitor（`monitoring.py:81`）全程累计 TokenUsage（`:37`）；GradioUI 用 `gradio_ui.py:248` stream_to_gradio 把 step 流转成界面事件；
6. 可选 checkpoint：serialization.py 把含 numpy/pandas/PIL 的工具状态压成 JSON 存盘。

## 6. 设计决策与取舍

- **代码动作 vs JSON 调用**：双范式并存（ToolCallingAgent 保留）但资源倾斜 CodeAgent——文档/示例/结构化输出变体（structured_code_agent.yaml）全为代码流服务。代价是必须自建安全解释器（~1700 行，占包体最大单文件）。
- **极简依赖**：3 个必装依赖换「pip 装完即用」，重型栈全部 optional——与 LangChain 系的bundle 策略相反。
- **AST 解释器 vs subprocess 沙箱**：默认进程内解释器（快、零基建），高风险场景切换云沙箱只改 executor 参数。`fix_final_answer_code`（`local_python_executor.py:332`）甚至兜底修复模型漏写 final_answer 调用的代码。
- **serialization.py 的 f-string 陷阱**：`:39/:45` 真类 SerializationError/SafeSerializer 与 `:397/:401` 的「重复定义」——后者是字符串内模板（inspect.getsource 取真类源码嵌进 f-string 生成沙箱版序列化器），静态分析会误报重复类，读码时别被骗。
- **测试全局静音**：`tests/conftest.py:10` pytest_plugins 动态加载 fixtures；`:13` 起 autouse fixture 把 MultiStepAgent.__init__ 打补丁强制 verbosity_level=OFF——所有测试天然静音。

## 7. 测试与质量体系

27 个测试文件全镜像 src 结构（test_agents/test_tools/test_models/...），fixtures 提供假模型无网络跑测。CI 三门禁：`.github/workflows/quality.yml`（ruff+质量检查）、`tests.yml`（py3.10-3.13 矩阵）、`trufflehog.yml`（密钥泄漏扫描）。Makefile 承接本地 quality/docs/mirror_sky_doc 检查。学术背书在 `examples/open_deep_research/`：run_gaia.py `:52` 默认 model-id=o1、`:188` `if model_id == "o1":` 特调分支（对 o1 的推理模型特性做提示词绕行），gaia_scorer.py 复现 GAIA 官方计分。

## 8. 新人阅读路径

1. `README.md` → `docs/source/en/guided_tour.md`（跑通第一个 agent）
2. `tools.py:106` Tool 基类 + `:1061` @tool——理解动作原子
3. `agents.py:268` MultiStepAgent → `:436` run → `:1638` CodeAgent._step_stream——理解循环
4. `local_python_executor.py:130-183` 危险清单——理解安全边界
5. `models.py:452` Model——理解供应商无关性
6. `memory.py` + `monitoring.py`——理解状态与可观测
7. 依兴趣分支：MCP 生态（mcp_client.py）/UI（gradio_ui.py）/GAIA（open_deep_research/）
8. 图谱导览 16 步（tour-01~16）按叙事线走一遍，layers.json 的 15 层做检索索引

坑位提示：① 别用 `exec` 思维读 local_python_executor，它是 AST 求值器；② OpenAIServerModel 是别名不是独立类；③ serialization.py 的 397/401 是模板字符串非真类；④ docs 四语言与 en 有滞后，以 en 为准。
