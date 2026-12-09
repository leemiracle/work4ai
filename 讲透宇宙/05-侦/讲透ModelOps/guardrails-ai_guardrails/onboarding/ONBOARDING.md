# Guardrails AI · ONBOARDING

> 对象：`guardrails-ai` v0.11.0（commit 06d0ff2）。图谱 `.understand-anything/knowledge-graph.json`（859 节点 / 1687 边 / 15 层 / 16 步 tour，入图 190 个文件级节点）。所有行号锚均已回源码核实（`nl -ba` 口径）。`tests/`、`.github/`、`docs/`、`server_ci/` 等在磁盘但被 `.understandignore` 裁掉未入图，提到时注明。

## 1. 这是什么项目

Guardrails 是一个 Python 框架，帮 AI 应用「可靠化」，做两件事（`README.md:28`）：① 在应用里运行 Input/Output Guards，检测、量化并缓解特定类型风险（`README.md:29`）；② 从 LLM 生成结构化数据（`README.md:30`）。风险检测器称为 validator，官方合集在 Guardrails Hub（`README.md:38`），多个 validator 组合成拦截 LLM 输入输出的 Guard（`README.md:40`）。

包名与版本：`pyproject.toml:2-3`（`guardrails-ai` 0.11.0），Apache License 2.0（`pyproject.toml:8`），Python `>=3.10,<3.14`（`pyproject.toml:15`），唯一控制台入口 `guardrails = "guardrails.cli:cli"`（`pyproject.toml:102-103`）。成熟度：`tests/` 下 37 个测试文件（unit 14 + integration 23，未入图），CI 在 `.github/workflows/ci.yml`（未入图），覆盖率门槛 80%（`Makefile:24`）。

**必须先知道的大背景：Hub 迁移**。2026-07-06 公告（`README.md:23`、`HUB_UPDATE.md:1`）：校验器改为标准 PyPI 包 `guardrails-ai-<name>` 用 `pip` 直装、停掉托管远程推理、**硬截止 2026-08-25**；截至该文档 50/64 个校验器已上 PyPI（`HUB_UPDATE.md:32`），注册名不变、只有 import 路径从 `guardrails.hub` 换到 `guardrails_ai` namespace（`HUB_UPDATE.md:34`）。今天（2026-11-29）截止日已过，但兼容层都还在：`guardrails.hub` 是动态导入 shim（见 §4-⑧），`guardrails hub` CLI 命令组全线 DeprecationWarning（`guardrails/cli/hub/deprecation.py:27`）。

## 2. 五分钟架构

以 README 的 Pydantic 例子（`README.md:129` 起、`README.md:132`）为线索跑一遍主链：

1. **构造 Guard**：四种工厂 `for_pydantic` / `for_rail` / `for_rail_string` / `for_string`（`guardrails/guard.py:384`、`guardrails/guard.py:328`、`guardrails/guard.py:356`、`guardrails/guard.py:441`）；RAIL 与 Pydantic 两条来源最终都归到 JSON schema（见 §4-⑤）。之后 `Guard.use`（`guardrails/guard.py:834`）挂校验器。
2. **调用**：`Guard.__call__`（`guardrails/guard.py:680`）→ `_execute`（`guardrails/guard.py:485`，在 `guardrails/guard.py:569` 建历史对象 `call_log = Call(inputs=call_inputs)`）→ `_exec`（`guardrails/guard.py:608`）。
3. **Runner 循环**：`Runner.__call__`（`guardrails/run/runner.py:143`）按 `num_reasks + 1` 轮迭代（`guardrails/run/runner.py:168`）；每轮 `step`（`guardrails/run/runner.py:205`）五阶段 `prepare → call → parse → validate → introspect`（`guardrails/run/runner.py:378`、`guardrails/run/runner.py:405`、`guardrails/run/runner.py:436`、`guardrails/run/runner.py:444`——schema 校验先行见 `guardrails/run/runner.py:458`、`guardrails/run/runner.py:482`）。
4. **LLM 调用**：`get_llm_ask`（`guardrails/llm_providers.py:505`）按传入 callable 分派，默认 `LiteLLMCallable`（`guardrails/llm_providers.py:145`）；结构化输出由 `JsonFormatter.wrap_callable`（`guardrails/formatters/json_formatter.py:96`）注入 schema 约束，解析走 `guardrails/schema/parser.py`。
5. **校验与修正**：`validator_service.validate`（`guardrails/validator_service/__init__.py:61`）→ `SequentialValidatorService.validate`（`guardrails/validator_service/sequential_validator_service.py:403`，DFS 遍历 schema）→ `perform_correction`（`guardrails/validator_service/validator_service_base.py:73`）按 `OnFailAction` 八值分派；ReAsk 路径上 `gather_reasks`（`guardrails/actions/reask.py:489`）收集失败字段、`merge_reask_output`（`guardrails/actions/reask.py:584`）在下一轮合并修正。
6. **结果对象**：历史在 `Call`（`guardrails/classes/history/call.py:33`，一次 Guard 调用含若干 Iteration），对外返回 `ValidationOutcome.from_guard_history`（`guardrails/classes/validation_outcome.py:32`）。

```mermaid
flowchart LR
    A[for_pydantic / for_rail / for_string] --> B[Guard.use 挂校验器]
    B --> C[Guard.__call__ → _execute 建 Call 历史]
    C --> D[Runner 五步循环 prepare/call/parse/validate/introspect]
    D --> E[get_llm_ask → LiteLLMCallable + JsonFormatter]
    E --> F[validator_service → SequentialValidatorService]
    F --> G{OnFailAction}
    G -->|reask| D
    G -->|filter/refrain/fix/...| H[merge_reask_output / 过滤 / 抛错]
    H --> I[ValidationOutcome]
```

**三条旁路**：流式（`StreamRunner` `guardrails/run/stream_runner.py:23`、`AsyncStreamRunner` `guardrails/run/async_stream_runner.py:36`）；全异步（`AsyncGuard` `guardrails/async_guard.py:41` → `AsyncRunner` `guardrails/run/async_runner.py:29`（`guardrails/async_guard.py:359` `await runner.async_run(`）；`AsyncValidatorService` `guardrails/validator_service/async_validator_service.py:26` 用 `asyncio.gather` 并发跑校验器）；服务器模式（`guardrails start` → `guardrails/cli/start.py:53` 把启动交给**另一个包** `guardrails_api`；本仓只有客户端 `GuardrailsApiClient` `guardrails/api_client.py:16`，默认连本机 8000 端口）。

## 3. 目录地图

图谱 15 层归并成五组。层名（`onboard-input.json` 的 `layers[].name`，按序）：1.项目总览与构建打包；2.包入口与运行配置；3.基础类型与轻量助手；4.通用工具集；5.通用数据类；6.校验器核心与执行服务；7.Schema 与 RAIL 解析；8.Guard 门面与客户端；9.提示与 LLM 提供方；10.Runner 执行引擎；11.检索与示例应用；12.Hub 包管理；13.CLI 命令行界面；14.遥测与追踪；15.第三方集成。

| 组 | 图谱层 | 一句话 | 代表锚 |
|---|---|---|---|
| 项目与入口 | 1 / 2 层 | README、pyproject、Makefile 与包入口、全局配置 | `README.md:28`、`guardrails/__init__.py:16` |
| 核心协议与执行链 | 3 / 6 / 8 / 10 层 | Validator 协议、on_fail 动作、Guard 门面、Runner 四兄弟 | `guardrails/validator_base.py:92`、`guardrails/run/runner.py:40` |
| 数据·Schema·结构化输出 | 4 / 5 / 7 / 9 层 | types、classes 数据类、RAIL/Pydantic 双入口、提示与提供方 | `guardrails/schema/rail_schema.py:338`、`guardrails/llm_providers.py:505` |
| Hub·CLI·遥测 | 12 / 13 / 14 层 | PyPI 迁移中的 hub shim、typer CLI、OTel+sqlite 两套观测 | `guardrails/hub/__init__.py:88`、`guardrails/telemetry/guard_tracing.py:168` |
| 工具·集成·示例应用 | 11 / 15 层 | 检索原语、text2sql 示例、LangChain/LlamaIndex/Databricks 集成 | `guardrails/document_store.py:48`、`guardrails/integrations/databricks/ml_flow_instrumentor.py:48` |

同名文件多（`__init__.py`、`utils.py`、`base.py`、`install.py`、`token.py`、`validator.py`、`template.py`），引用锚一律带目录前缀。

## 4. 核心子系统深读

**① Validator 协议**（`guardrails/validator_base.py`）：`Validator` 基类 `guardrails/validator_base.py:92`——`__init__` 绑定 on_fail 并 `_set_on_fail_method` 把失败动作变成方法（`guardrails/validator_base.py:102`、`guardrails/validator_base.py:164`）；`validate`（`guardrails/validator_base.py:206`）与 `async_validate`（`guardrails/validator_base.py:216`）是子类要实现的两个入口；`validate_stream`（`guardrails/validator_base.py:266`）处理流式片段；`_inference` / `_hub_inference_request`（`guardrails/validator_base.py:230`、`guardrails/validator_base.py:352`）是已停运的托管远程推理残留；`to_prompt` / `to_xml_attrib`（`guardrails/validator_base.py:389`、`guardrails/validator_base.py:415`）把校验器渲染进提示词。注册体系：`register_validator` 装饰器（`guardrails/validator_base.py:527`）写入 `validators_registry`（`guardrails/validator_base.py:511`），`get_validator_class` 反查（`guardrails/validator_base.py:581`）。失败动作枚举在 `guardrails/types/on_fail.py`（`OnFailAction` 八值：CUSTOM/NOOP/REFRAIN/FILTER/REASK/FIX_REASK/FIX/EXCEPTION）。

**② Guard 门面**（`guardrails/guard.py`，1188 行）：构造四工厂（见 §2）+ `__init__`（`guardrails/guard.py:112`，无 schema 时默认 `{"type": "string"}`，`guardrails/guard.py:136`）；`use`（`guardrails/guard.py:834`）挂校验器；`parse`（`guardrails/guard.py:732`）离线校验已有输出；服务器侧三件 `_single_server_call` / `_stream_server_call` / `_call_server`（`guardrails/guard.py:884`、`guardrails/guard.py:953`、`guardrails/guard.py:1000`，开关 `gr.settings.use_server`，`README.md:186`）；持久化 `save` / `load`（`guardrails/guard.py:1041`、`guardrails/guard.py:1140`）；`json_function_calling_tool`（`guardrails/guard.py:1084`，`@experimental` 见 `guardrails/guard.py:1080`）。

**③ Runner 四兄弟**（`guardrails/run/`）：`Runner`（`guardrails/run/runner.py:40`）同步主循环；`StreamRunner`（`guardrails/run/stream_runner.py:23`）覆盖 `step`（`guardrails/run/stream_runner.py:67`）增量校验流式片段，`get_chunk_text`（`guardrails/run/stream_runner.py:254`）负责片段抽取；`AsyncRunner`（`guardrails/run/async_runner.py:29`）的 `async_run` / `async_step`（`guardrails/run/async_runner.py:65`、`guardrails/run/async_runner.py:130`）；`AsyncStreamRunner`（`guardrails/run/async_stream_runner.py:36`）双继承，`async_step`（`guardrails/run/async_stream_runner.py:67`）。

**④ 校验服务**（`guardrails/validator_service/`）：入口 `validate`（`guardrails/validator_service/__init__.py:61`）按输入形态分派；`should_run_sync`（`guardrails/validator_service/__init__.py:28`）读 `GUARDRAILS_RUN_SYNC` 环境变量；`ValidatorServiceBase`（`guardrails/validator_service/validator_service_base.py:34`）的 `execute_validator`（`guardrails/validator_service/validator_service_base.py:47`）与 `perform_correction`（`guardrails/validator_service/validator_service_base.py:73`，八种 on_fail 分派：FIX `:84`、FIX_REASK `:85`、CUSTOM `:96`、REASK `:100`、EXCEPTION `:105`、FILTER `:110`、REFRAIN `:112`、NOOP `:114`）；`SequentialValidatorService`（`guardrails/validator_service/sequential_validator_service.py:21`）——同步 `validate`（`guardrails/validator_service/sequential_validator_service.py:403`）、流式修正 `run_validators_stream_fix`（`guardrails/validator_service/sequential_validator_service.py:110`）、流式空跑 `run_validators_stream_noop`（`guardrails/validator_service/sequential_validator_service.py:259`）；同步服务里遇到 async 校验器会抛 UserFacingException（`guardrails/validator_service/sequential_validator_service.py:41`）。

**⑤ Schema 两入口**：RAIL（XML）——`rail_string_to_schema`（`guardrails/schema/rail_schema.py:338`）解析 XML 为 JSON schema，`parse_element`（`guardrails/schema/rail_schema.py:105`）递归处理元素，`build_object_element`（`:653`）/ `build_string_element`（`:756`）组装；Pydantic——`pydantic_model_to_schema`（`guardrails/schema/pydantic_schema.py:289`）、`extract_validators`（`:167`）把 pydantic Field 元数据转成校验器配置。两路产物统一进 `output_schema`。多校验器改同一字段时用 `merge`（`guardrails/merge.py:14`，注：该文件在包根而非 `schema/` 目录，文件头 `# SOURCE: three-merge`）。示例数据生成在 `guardrails/schema/generator.py:345`。

**⑥ ReAsk 动作**（`guardrails/actions/`）：三种失败载体——`FieldReAsk`（`guardrails/actions/reask.py:19`，字段级）、`SkeletonReAsk`（`:33`，schema 骨架）、`NonParseableReAsk`（`:43`，完全不可解析）；`get_reask_subschema`（`guardrails/actions/reask.py:69`）裁出待重问子树；`get_reask_setup_for_json`（`:293`）组装下一轮提示；`gather_reasks`（`:489`）+ `merge_reask_output`（`:584`）闭环。`filter.py` / `refrain.py` 是另两种轻动作（过滤字段值 / 整体拒答）。

**⑦ LLM 提供方与结构化输出**：`get_llm_ask`（`guardrails/llm_providers.py:505`）识别多种 callable——`LiteLLMCallable`（`guardrails/llm_providers.py:145`）、`ManifestCallable`（`guardrails/llm_providers.py:88`）、`HuggingFaceModelCallable`（`guardrails/llm_providers.py:259`）、`ArbitraryCallable`（`guardrails/llm_providers.py:434`）及 async 变体（`guardrails/llm_providers.py:633` 起）；异步入口 `get_async_llm_ask`（`guardrails/llm_providers.py:879`）；服务器侧模型白名单 `model_is_supported_server_side`（`guardrails/llm_providers.py:902`）。提示对象三件套 `Prompt` / `Instructions` / `Messages`（`guardrails/prompt/`，基类 `guardrails/prompt/base_prompt.py:14`）。

**⑧ Hub 与 PyPI 迁移**：`guardrails/hub/__init__.py` 是动态导入 shim——docstring 自述 DEPRECATED（`guardrails/hub/__init__.py:6`），`__getattr__`（`guardrails/hub/__init__.py:88`）先查本地注册表、再扫已安装的 `guardrails_ai.*` namespace 包，失败时提示 `pip install guardrails-ai-<validator>`。安装器 `install`（`guardrails/hub/install.py:37`）委派 `ValidatorPackageService`（`guardrails/hub/validator_package_service.py:60`，uv 优先 pip 兜底、PEP 503 canonicalize 包名）。CLI 侧 `guardrails hub` 命令组全部先打弃用警告（`guardrails/cli/hub/deprecation.py:27`）。

**⑨ 遥测三件套**：OTel span——`trace_guard_execution`（`guardrails/telemetry/guard_tracing.py:168`）与 async 版（`:241`）、Runner 步骤 `trace_step`（`guardrails/telemetry/runner_tracing.py:78`）、校验器 `trace_validator`（`guardrails/telemetry/validator_tracing.py:89`），遵循 OpenInference 语义约定（`guardrails/telemetry/open_inference.py:18`）；Hub 遥测——`trace` / `async_trace`（`guardrails/hub_telemetry/hub_tracing.py:121`、`:155`）把调用数据发往 Guardrails 后端（受 `rc.enable_metrics` 开关控制）；本地调用日志——`TraceHandler`（`guardrails/call_tracing/trace_handler.py:42`，sqlite 单例，库文件 `guardrails_calls.db` 见 `guardrails/call_tracing/trace_handler.py:35`）+ `guardrails watch` 命令尾随查看（`guardrails/cli/watch.py:16`）。

## 5. 新人第一周路线

按 tour 16 步排 5 天（tour 标题见 `onboard-input.json`）：

- **第 1 天（t01-t03）**：读 `README.md`（重点 `README.md:23` 迁移公告与 `README.md:129` 结构化输出例子）；过 `pyproject.toml`（依赖 `pyproject.toml:18-45`、extras `:51-98`、入口 `:102-103`）与 `Makefile`；包入口 `guardrails/__init__.py:16-33` 与全局配置 `guardrails/settings.py:50`、`guardrails/classes/rc.py`。
- **第 2 天（t04-t05）**：Validator 协议 `guardrails/validator_base.py:92-507`；on_fail 八值 `guardrails/types/on_fail.py`；ReAsk/Filter/Refrain 三动作 `guardrails/actions/`。
- **第 3 天（t06-t07）**：Guard 四工厂与 `use`（`guardrails/guard.py:328-483`、`guardrails/guard.py:834`）；Schema 双入口（`guardrails/schema/rail_schema.py:338`、`guardrails/schema/pydantic_schema.py:289`）；同步校验服务 `guardrails/validator_service/`。
- **第 4 天（t08-t11）**：AsyncGuard `guardrails/async_guard.py:41`；Runner 四兄弟 `guardrails/run/`；`get_llm_ask` 与提示三件套、`JsonFormatter` 注入与解析。
- **第 5 天（t12-t16）**：Call/ValidationOutcome（`guardrails/classes/history/call.py:33`）；Hub shim 与安装器；遥测三件套；LangChain/LlamaIndex/Databricks 集成与服务器客户端；text2sql 示例（`guardrails/applications/text2sql.py:61`）。

上手命令（README 实有）：`pip install guardrails-ai`（`README.md:50`）、`guardrails configure`（`README.md:63`）、`pip install guardrails-ai-regex-match`（`README.md:68`）。注意：示例要 LLM API key（README 例子用 OpenAI SDK，`README.md:190`）；服务器模式要另装 `guardrails-api`（extra `api`，`pyproject.toml:89`；缺包时 CLI 自动装，`guardrails/cli/start.py:49`）。

## 6. 构建与测试

- Python：`>=3.10,<3.14`（`pyproject.toml:15`）；CI 矩阵 3.10-3.13（`.github/workflows/ci.yml` 未入图）。
- 核心依赖（`pyproject.toml:18-45`）：lxml（RAIL 解析）、openai、pydantic、typer（CLI）、tiktoken、litellm（`pyproject.toml:29`，默认 LLM 通道）、jsonschema（`pyproject.toml:35`）、pyjwt（`pyproject.toml:40`）、opentelemetry 三件（`pyproject.toml:41-43`）、`guardrails-hub-types` / `guardrails-ai-types`（`pyproject.toml:44-45`）；另有一条 `# TODO - drop this!` 的 `pip>=26.1.2`（`pyproject.toml:37-38`）。
- extras 十一个：dev / sql / vectordb / manifest / anthropic / docs-build / huggingface / api / databricks / uv / llama（`pyproject.toml:51` 起，api 在 `:89`）。
- 构建：poetry-core 2.4.1（`pyproject.toml:105`）；`[tool.poetry] package-mode = true`（`pyproject.toml:109`）。
- Lint/格式：ruff，select E4/E7/E9/F/E501、ignore E731/E203/E741（`pyproject.toml:119`）。
- 测试：`testpaths = ["tests"]`（`pyproject.toml:126`）；两张并存的 pytest 配置表（`pyproject.toml:126-133` 与 `:135-137`）；`make test-cov` 带 `--cov-fail-under=80`（`Makefile:24`）。
- 常用 make 目标：`autoformat`（`Makefile:3`）、`type`＝pyright（`Makefile:8`）、`lint`（`Makefile:11`）、`test`（`Makefile:15`）、`test-cov`（`Makefile:23`）、`dev`（`Makefile:32`）、`precommit`（`Makefile:50`）。
- 许可审计：liccheck Paranoid 级（`pyproject.toml:140` 起）。

## 7. 设计哲学与坑

**设计取舍**（推断）：
- 校验器用 `register_validator` 装饰器注册（`guardrails/validator_base.py:527`）+ 独立 `validator_service` 分派，而不是写死在 Guard 里——推断：让 Hub 生态的第三方包能自注册，Guard 门面保持薄。
- RAIL（XML）与 Pydantic 两条构造路径最终都归到 JSON schema（`guardrails/schema/rail_schema.py:338` 与 `guardrails/schema/pydantic_schema.py:289` 的产物同构）——推断：下游 formatter/validator/reask 只需要面对一种 schema 形态。
- 流式修正有 `run_validators_stream_fix`（`guardrails/validator_service/sequential_validator_service.py:110`）与 `run_validators_stream_noop`（`guardrails/validator_service/sequential_validator_service.py:259`）两条路——推断：有些校验器无法在片段上运行，只能攒到流结束再跑或干脆空跑。
- Hub 迁移用 `__getattr__` 动态 shim 过渡（`guardrails/hub/__init__.py:88`）——推断：让海量存量 `from guardrails.hub import X` 代码无痛切到新 namespace，同时打一次性警告。
- 观测分两套：OTel span（`guardrails/telemetry/`）给企业链路追踪，本地 sqlite 调用日志（`guardrails/call_tracing/`）给开发者 `guardrails watch` 免配置自查——推断：受众与部署形态不同。

**勘误与坑清单**（每条一句＋锚；①-㉔ 为任务书预定清单，其中㉒行号已按源码纠正；★ 开头是本次通读新发现）：

1. `guardrails/cli/hub/utils.py:45` f-string 中段缺 `f` 前缀，`{returncode}` 原样输出（上下文 `guardrails/cli/hub/utils.py:44-45`）。
2. `json_format` / `string_format` 定义两遍：带 Literal 的 `guardrails/cli/hub/utils.py:14-15` 与无类型的 `:19-20`。
3. `guardrails/document_store.py:43` 字段名拼写 `cordinates`；方法名双 for `get_pages_for_for_indexes`（`guardrails/document_store.py:164`、`:213`）。
4. `guardrails/document_store.py:118` `RealEphemeralDocumentStore` 整个类嵌在 try 块内，`guardrails/document_store.py:240` `FallbackEphemeralDocumentStore` 是 sqlalchemy ImportError 兜底，分别经 `:235` / `:263` 赋给同名别名。
5. `guardrails/call_tracing/sqlite_trace_handler.py:183-184` `start_time` 缺省 None、`end_time` 缺省 0.0，不对称。
6. `guardrails/hub_token/token.py:18-30` 与 `guardrails/cli/server/hub_client.py:35-47` 四个同名异常类两套并存，`get_jwt_token` 也有两份（`guardrails/hub_token/token.py:40` / `guardrails/cli/server/hub_client.py:91`）。
7. `guardrails/classes/rc.py:72` 仍回填旧键 `no_metrics` 反写 `enable_metrics`，`guardrails/classes/rc.py:71` 注释 `TODO: remove in 0.6.0`——当前已 0.11.0。
8. `guardrails/vectordb/base.py:7` TODO「距离算法未参数化」；`guardrails/vectordb/faiss.py:77`、`:88`、`:102` 三处 FIXME 自问 API 用法。
9. `guardrails/applications/text2sql.py:73` 可变默认参数 `reask_messages=[...]`；`:195-197` 协程 LLM 直接 ValueError。
10. `guardrails/embedding.py:139` 每次 `_get_embedding` 新建 `OpenAIClient`；`:149-163` `output_dim` 按模型名硬编码（`:152` ada-002 分支）；`:215-218` ManifestEmbedding 用一次真实 embedding 探测维度。
11. `guardrails/cli/server/__init__.py:1` 注释拼写 `Everthing`。
12. `pyproject.toml:126-133` 与 `:135-137` 两张 pytest 配置表并存。
13. `pyrightconfig.json` 末行无换行。
14. `guardrails-features-list.md` 放仓根而非 docs/。
15. `guardrails/schema/rail_schema.py:693-707` allOf 分支算了 `factored_schema` 却没用（`:700` 实参仍是原 `json_schema`）——只陈述代码事实，不下 bug 结论。
16. `guardrails/telemetry/legacy_validator_tracing.py:29` `trace_validator_result` 与 `:84` `trace_validation_result` 相近名并存。
17. `guardrails/utils/args.py`、`guardrails/utils/kwargs.py`、`guardrails/utils/on_fail.py` 仓内零调用方（仅 `guardrails/utils/__init__.py:1-5` 再导出）。
18. README 滞后三处：`README.md:59` 步骤标题仍叫「Hub CLI」、`README.md:179` `guardrails create` 仍用 `hub://` URI、`README.md:175`「served by Flask」（服务器在 `guardrails-api` 包，本仓不可证）。
19. `HUB_UPDATE.md:1` 截止日 2026-08-25 已过，`guardrails hub` 命令组仍在并带 DeprecationWarning（`guardrails/cli/hub/deprecation.py:27`）。
20. `guardrails/__init__.py:19` `PromptCallableBase` 导出带 FIXME「Why is this being exported?」。
21. `guardrails/utils/parsing_utils.py:75` 函数名拼写 `extract_json_from_ouput`。
22. `multi_merge` 活跃调用与注释残留并排——在 `guardrails/validator_service/sequential_validator_service.py:198`（调用）与 `:199`（同句注释掉）；`guardrails/run/async_stream_runner.py:233`、`:269` 另有两处模块级调用；定义在 `guardrails/validator_service/validator_service_base.py:171`。
23. `guardrails/classes/history/call.py:158` 把首轮迭代命名为 `initial_messages` 后从 reask 列表剔除（与 docstring「不含初始消息」对照读）。
24. `pyproject.toml:37-38` 依赖表里 `# TODO - drop this!` 的 `pip>=26.1.2`。

★ 新发现：
- `guardrails/merge.py` 在**包根**而非 `schema/` 目录（`guardrails/merge.py:1` 自述 `# SOURCE: three-merge`；`guardrails/validator_service/validator_service_base.py:14` 的 import 可证）。
- `classes/validation/`、`classes/llm/`、`classes/templating/` 三个子包**没有 `__init__.py`**，靠完整模块路径导入。
- `guardrails/cli/create.py:208-211` 生成的 config.py 仍用已弃用的 `from guardrails.hub import ...`。
- `guardrails/utils/validator_utils.py:32-38` FIXME 自述「incredibly insecure!」——RAIL 参数用 `literal_eval` 解析。
- `guardrails/utils/hub_telemetry_utils.py:69-71` 遥测端点硬编码 AWS API Gateway URL；`guardrails/hub_telemetry/__init__.py` 是 0 字节空文件（子模块仍可按完整路径导入）。
- `guardrails/actions/reask.py:350` 拼写 `happend`；`:126-127` FIXME PUNT（reask 子树裁剪缺陷被明确搁置）。
- `guardrails/constants.xml:8` 与 `:256` `xml_suffix_prompt` 顶层双定义，后者覆盖前者；`pyproject.toml:189` 拼写「Modified ELSSTIC」。
- `guardrails/validator_base.py:414` `to_xml_attrib` 上方挂着未解决 TODO。
- `guardrails/llm_providers.py:510-521` 显式 temperature=0 已触发 DeprecationWarning。
- `guardrails/classes/history/call.py:265-274` `validation_response` 有四条件不合并路径（不可解析/结构不匹配等），与直觉的「总是合并」不同。

## 8. 深入索引

12 篇 explain（`explain/` 目录，每篇六节：角色定位/内部结构/外部连接/数据流/设计决策/新人提示）：01 根文件与包入口全局配置；02 Validator 协议与 types/ 基础类型；03 ReAsk 三动作与校验服务；04 Guard 门面与服务器客户端；05 RAIL/Pydantic 双入口与 merge；06 Runner 四兄弟执行引擎；07 LLM 提供方、提示对象、格式化器；08 Call 历史与结果对象、通用数据类；09 utils 工具集全集；10 Hub 包管理与 CLI 全命令；11 遥测三件套；12 第三方集成、检索原语与 text2sql。

图谱：`.understand-anything/knowledge-graph.json`（精简导览 `onboard-input.json`）。`deepwiki/` 40 页是 B 阶段快照，可当背景读但可能滞后于源码（尤其 Hub 迁移），不得作为事实来源。
