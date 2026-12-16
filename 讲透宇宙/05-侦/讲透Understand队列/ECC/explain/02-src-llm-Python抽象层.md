# 02 · src/llm——仓内唯一的 Python 运行时：五后端 LLM 抽象层

## 一、角色定位

`src/llm` 是 ECC v2 全新增子系统（姊妹仓 v1 没有 `src/` 与 `pyproject.toml`），定位"provider 无关的 LLM 调用底座"：frozen dataclass 类型 + ABC 接口 + 五后端适配器 + ReAct 循环 + 交互 CLI。包名 `llm`（pyproject.toml:48），版本 0.1.0（src/llm/__init__.py:13），独立打包。实际需求见 astraflow 自述 "Astraflow/UModelVerse OpenAI-compatible provider adapters"（astraflow.py:1）——多网关可切换而非摆设抽象。全子项目 1257 行/16 文件，分层 core→providers→prompt→tools→cli。

## 二、内部结构

### 2.1 core 契约层

`LLMProvider(ABC)`（src/llm/core/interface.py:11）只强制 `generate`（:14）/`list_models`（:17）/`validate_config`（:20），可选覆写 `supports_tools` 默认 True（:23）。错误族：`LLMError(Exception)`（interface.py:33）带 provider/code/details，下挂 **5 个空体子类** AuthenticationError（:48）/RateLimitError（:51）/ContextLengthError（:54）/ModelNotFoundError（:57）/ToolExecutionError（:60），纯类型标记。类型层 types.py 全 `@dataclass(frozen=True)`：Role 四值（:10）、**ProviderType 五值** claude/openai/ollama/astraflow/astraflow_cn（:17-22）、Message（:25）、ToolDefinition（:47，`to_openai_tool` :62/`to_anthropic_tool` :73 双格式）、ToolCall（:81）、ToolResult（:88）、LLMInput（:95）、LLMOutput（:120，`has_tool_calls` :129）、ModelInfo（:149）。

### 2.2 providers：六类五链

继承树 6 类：`OpenAIProvider`（openai.py:21）、`ClaudeProvider`（claude.py:19）、`OllamaProvider`（ollama.py:17）、`_AstraflowBaseProvider`（astraflow.py:39）+双子类 `AstraflowProvider`（:133）/`AstraflowCNProvider`（:143）；`_PROVIDER_MAP`（resolver.py:16-22）注册五条实例化链。

- **ClaudeProvider**：Anthropic SDK 直连（claude.py:23）；默认 `claude-sonnet-4-7`（:54）；max_tokens 必填不传兜底 8192（:61）；响应按 content block type 分流 text/tool_use（:69-88）。
- **OpenAI/Astraflow**：复用 OpenAI SDK（openai.py:25、astraflow.py:59），`_enforce_credentials=False` 允许无 key 构造。astraflow 是**模板方法+声明式配置**：基类把 `api_key_env`/`base_url_env`/`model_env` 做类属性（astraflow.py:41-46），双子类只声明变量名与端点——全球 `api.umodelverse.ai`（:20）/中国 `api.modelverse.cn`（:21），CN 带 `fallback_model_env` 回退（:150）。新增 OpenAI 兼容网关=8 行子类。
- **OllamaProvider**：唯一无 SDK 后端，`urllib.request` 裸 HTTP 打本地 11434（ollama.py:25，timeout 60 :73），import 在函数体内（:55-56，延迟导入+scanner 盲区）；三模型全 `supports_tools=False`（:31/:39/:47）；`validate_config` 恒真（:109）。

三家共享**异常翻译**：捕 SDK 异常按文本 `"401"/"429"/"context length"` 升维接口层错误（claude.py:100-108、astraflow.py:113-121、ollama.py:95-103）；ollama 把 "connection" 也译成 AuthenticationError（:97-98）——语义牵强，读码注意。

### 2.3 resolver：工厂与三级回退

`get_provider`（resolver.py:61）是唯一推荐入口。类型解析三级：显式参数 → env `LLM_PROVIDER`（:53）→ `.llm.env` 文件（`LLM_ENV_FILE=".llm.env"` :24，手写 dotenv 解析含引号剥离 :27-31）→ 默认 `"claude"`（:58）。`register_provider`（:77）留运行时扩展缝，仓内暂无调用方。

### 2.4 prompt：builder+模板注册表

`PromptConfig`（src/llm/prompt/builder.py:14）四参；`PromptBuilder`（:22）config 与 kwargs 混用即抛错（:36）；`build`（:49）合并模板/原 system/工具文本（:63-65）。关键映射 `_PROVIDER_TEMPLATE_MAP`（builder.py:97-110）：claude/openai 走**原生工具格式**，只有 ollama 开 `include_tools_in_system: True`——其 ModelInfo 声明不支持原生 tools，工具须以文本注入 system（`_format_tools` :74）。甄别：onboarding 称 builder 是"两套消息格式转换枢纽"**不准确**——双格式序列化在 ToolDefinition 两个 to_*_tool（types.py:62/:73），builder 管的是"弱后端如何文本兜底"。templates 子模块（src/llm/prompt/templates/__init__.py:5）是进程内注册表（:17/:23/:29）带校验（:9-14），暂无业务调用方。

### 2.5 tools：ReAct 循环

`ToolRegistry`（src/llm/tools/executor.py:15）名字→函数/定义双字典。`ToolExecutor.execute`（:41）**软失败**：未注册返回 `is_error=True` 的 ToolResult（:44-48）、异常也转错误结果（:54-59）——错误回流模型自修正。`ReActAgent`（:65）：`async run`（:76）迭代 `max_iterations=10`（:70），生成→有 tool_calls 追加 assistant+ToolResult 消息（:94-111）→再生成；无即返回（:91）；达上限 `stop_reason="max_iterations"`（:113-115）。

### 2.6 cli：llm-select

入口 `llm-select`（pyproject.toml:41；src/llm/__main__.py:4）。`interactive_select`（src/llm/cli/selector.py:91）：banner→选 provider→选 model→`save_config` 写 `.llm.env`（:76-83，与 resolver 闭环）。**甄别**：默认菜单只列三家（:98-103），模型硬编码（:105-123）——astraflow 代码支持但菜单不放，只能走环境变量。菜单=稳定面，代码=全量面。

## 三、外部连接

- pyproject.toml：包定义（:48）、llm-select（:41）、pytest/ruff/mypy（:30-33）、Homepage 指旧仓名（:37-38，见 01 篇）。
- **tests/ 八件 pytest**（test_types/test_resolver/test_builder/test_templates/test_executor/test_claude_provider/test_astraflow_provider/test_provider_tools）——被 `.understandignore:16` 裁掉，**图谱不含这批节点**，查覆盖去文件系统。
- 与 scripts/（JS）、ecc2/（Rust）零代码依赖，并行小岛；anthropic/openai SDK 曾造成 scanner 假边（图谱已剔除，onboarding 勘误#1）。

## 四、数据流

```
llm-select ──写──> .llm.env(LLM_PROVIDER/LLM_MODEL)
get_provider() <──读── (参数 > env > .llm.env > 默认 claude)
  → _PROVIDER_MAP 查类 → generate(LLMInput)
     ├ PromptBuilder.build()  (ollama 注入工具文本)
     ├ SDK/urllib 请求        (异常译 LLMError 五子类)
     └ has_tool_calls? 否→返回；是→ReActAgent 回填 ToolResult 再生成 (≤10 轮)
```

持久化仅 `.llm.env`；各后端另读自家环境变量（ANTHROPIC_API_KEY/OPENAI_API_KEY/ASTRAFLOW_API_KEY/OLLAMA_BASE_URL 等，见构造函数）。

## 五、设计决策

1. **frozen dataclass 全家桶**（六类型不可变）：消息追加不改旧对象，循环并发安全免费。
2. **错误翻译放适配器**：字符串匹配脆弱，换调用方只 catch 类型。
3. **astraflow 模板方法**：子类零逻辑，新网关 8 行接入；同思想在 install-targets 11 适配器回响（04 篇）。
4. **能力声明与 prompt 策略同源**：ollama supports_tools=False（ollama.py:31）与 builder map（builder.py:106-109）联动，杜绝"声明支持但格式错"。
5. **软失败工具执行+菜单收敛**：鲁棒性优先 fail-fast；稳定面与全量面分离。

## 六、新人提示

1. 加后端三步：types.py:17 加枚举值→写类（兼容网关抄 astraflow.py:133 模板）→resolver.py:16 注册；补 tests/ pytest。
2. `.llm.env` 是相对路径（resolver.py:24），selector.py:78 直接 `open(".llm.env","w")` 不解析目录——换 CWD 跑配置会写到别处。
3. ollama `validate_config` 恒真（ollama.py:109），预检服务活性得 `curl localhost:11434`。
4. ClaudeProvider 不传 max_tokens 兜底 8192（claude.py:61），超长输出需显式给。
5. ReActAgent async（executor.py:76）但 generate 同步——进 async 服务要包 `asyncio.to_thread`；图谱缺 tests/ 与 ollama 延迟 import，评估以文件系统为准。
