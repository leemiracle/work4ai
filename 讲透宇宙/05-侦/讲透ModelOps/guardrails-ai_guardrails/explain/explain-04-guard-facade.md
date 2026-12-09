# explain-04 · Guard 门面与服务器客户端

覆盖：`guardrails/guard.py`、`guardrails/async_guard.py`、`guardrails/api_client.py`、`guardrails/datatypes.py`、`guardrails/remote_inference/`×2、`guardrails/stores/context.py`。对应图谱层 8（Guard 门面与客户端）。

## 1. 角色定位

Guard 是用户面对的唯一门面：构造（四种来源）、挂校验器、调用执行、取结果，全部从这一个类进出。`Guard`（`guardrails/guard.py:86`）承担同步主链与服务器客户端两条路；`AsyncGuard`（`guardrails/async_guard.py:41`）继承它（`class AsyncGuard(Guard, Generic[OT])`）覆盖异步路径；`GuardrailsApiClient`（`guardrails/api_client.py:16`）是与 guardrails-api 服务器（另一个包）对话的 HTTP 客户端；`stores/context.py` 用 contextvars 在调用链里隐形传递守卫名与调用参数；`remote_inference/` 与 `datatypes.py` 是两件小配件（托管推理开关与类型注册表）。

README 的两条主叙事都落在这：结构化输出例子（`README.md:129` 起）走 `for_pydantic` + `__call__`；服务器叙事（`README.md:173` 起）走 `settings.use_server` 开关（`README.md:186`）。

## 2. 内部结构

**构造四工厂**（`guardrails/guard.py:328-483`）：`for_rail`（`guardrails/guard.py:328`，读 .rail 文件）与 `for_rail_string`（`guardrails/guard.py:356`）都经 `_for_rail_schema`（`guardrails/guard.py:299`）内部归一；RAIL 文件解析的 import 在 `guardrails/guard.py:53`；`for_pydantic`（`guardrails/guard.py:384`）从 pydantic 模型抽取 schema 与校验器；`for_string`（`guardrails/guard.py:441`）最简。默认 `__init__`（`guardrails/guard.py:112-182`）无 schema 时落到 `{"type": "string"}`（`guardrails/guard.py:136`）。`configure`（`guardrails/guard.py:198`）事后换 LLM API。

**执行三段**：`__call__`（`guardrails/guard.py:680-729`）签名收 llm_api 与 prompt 参数 → `_execute`（`guardrails/guard.py:485-606`）是真正主体：解析 prompt 对象、建历史（`guardrails/guard.py:569` `call_log = Call(inputs=call_inputs)`）、处理 base_url 等 LLM 参数 → `_exec`（`guardrails/guard.py:608-677`）选 Runner 并收尾返回 `ValidationOutcome`。离线校验入口 `parse`（`guardrails/guard.py:732-784`）不调 LLM 只跑校验；`validate`（`guardrails/guard.py:872`）是它的薄包装。

**校验器管理**：`use`（`guardrails/guard.py:834-856`）接收实例/类/元组形态并挂到字段路径；`get_validators`（`guardrails/guard.py:858`）按字段名反查；`error_spans_in_output`（`guardrails/guard.py:786`）输出错误定位区间。

**服务器模式三件**：`_single_server_call`（`guardrails/guard.py:884-951`，其中 `guardrails/guard.py:899` 检查 `GUARD_HISTORY_ENABLED` 环境变量决定是否拉取历史）、`_stream_server_call`（`guardrails/guard.py:953-998`）、`_call_server`（`guardrails/guard.py:1000-1039`）——服务器在 `guardrails-api` 包里（`guardrails/cli/start.py:53` 把 `guardrails start` 委派给 `guardrails_api.cli.start`），README 自称 Flask（`README.md:175`）本仓无从证实。

**持久化与工具化**：`save` / `load`（`guardrails/guard.py:1041`、`guardrails/guard.py:1140`）＋ `from_dict`（`guardrails/guard.py:1103`）与 `delete`（`guardrails/guard.py:1176`）管理远端 Guard 注册；`to_runnable`（`guardrails/guard.py:1070-1074`）转 LangChain Runnable；`json_function_calling_tool`（`guardrails/guard.py:1084-1099`）把 schema 变 OpenAI function calling 工具描述（内部工具函数调用点在 `guardrails/guard.py:1090`，装饰器 `@experimental` 见 `guardrails/guard.py:1080`）。

**AsyncGuard**（`guardrails/async_guard.py:41-550`）：`_execute`（`guardrails/async_guard.py:142-268`）与 `_exec`（`:270-362`）覆盖父类——`guardrails/async_guard.py:359` `await runner.async_run(` 是异步执行链的交接点、`guardrails/async_guard.py:362` 返回 `ValidationOutcome[OT].from_guard_history(call)`；`__call__`（`:365-424`）、`parse`（`:427-480`）、`_stream_server_call`（`:482-526`）、`validate`（`:529-532`）、`load`（`guardrails/async_guard.py:535`）全套异步化。

**api_client.py（299 行）**：`GuardrailsApiClient`（`guardrails/api_client.py:16`）——base_url 取参数或环境变量，缺省本机 8000 端口（`guardrails/api_client.py:27`）；超时 300 秒（`guardrails/api_client.py:34`）；鉴权头 `x-guardrailsai-api-key`（`guardrails/api_client.py:36`）；`upsert_guard`（`:66-85`）注册 Guard、`fetch_guard`（`:102-115`）拉取、`validate`（`:170-205`）一次校验、`stream_validate`（`:251-293`）流式校验、`get_history`（`:295-299`）取调用历史。

**配件两件**：`stores/context.py`（48 行）定义三个保留键（`guardrails/stores/context.py:5-7`）＋ setter/getter——`set_guard_name`（`:10-11`）、`set_call_kwargs`（`:18-19`）、底层 `set_context_var`（`:41-43`，用 `copy_context` 按 key 名找回 ContextVar，`:31-38`）；`remote_inference/remote_inference.py` 的 `get_use_remote_inference`（`guardrails/remote_inference/remote_inference.py:6`）从 rc 读托管推理开关、TODO 自述该与遥测开关合并（`:5`）；`datatypes.py` 的 `types_registry`（`guardrails/datatypes.py:7-10`）把 SimpleTypes 与 RailTypes 的值拼成一张类型表。

## 3. 外部连接

- **下游执行**：`_exec` 分派给 `Runner` / `StreamRunner` / `AsyncRunner` / `AsyncStreamRunner`（`guardrails/run/`）；`AsyncGuard._exec` 的交接点在 `guardrails/async_guard.py:359`。
- **schema 双入口**：四工厂的产物统一为 `ProcessedSchema`（`guardrails/classes/schema/processed_schema.py:9`）；RAIL 侧解析来自 `guardrails/schema/rail_schema.py`（import 见 `guardrails/guard.py:53`）。
- **历史与结果**：`_execute` 建的 `Call`（`guardrails/classes/history/call.py:33`）一路传给 Runner；返回值由 `ValidationOutcome.from_guard_history`（`guardrails/classes/validation_outcome.py:32`）组装。
- **LLM 层**：llm_api 参数经 `get_llm_ask`（`guardrails/llm_providers.py:505`）识别分派；`configure`（`guardrails/guard.py:198`）能事后整体替换。
- **全局状态**：`settings`（`guardrails/settings.py:50`）提供 `use_server` 开关；`stores/context.py` 的 contextvars 供遥测层（`guardrails/telemetry/common.py:101` 的 add_user_attributes）与校验器 metadata 读取。
- **服务器生态**：api_client 只依赖标准 HTTP 语义；README 的 OpenAI SDK 对接例子在 `README.md:190` 起段。
- **集成出口**：`to_runnable`（`guardrails/guard.py:1070`）喂给 `guardrails/integrations/langchain/`；`json_function_calling_tool`（`:1084`）喂给 openai 函数调用流。

## 4. 数据流

本地同步一次：`guard(llm_api, prompt_params=...)`（`guardrails/guard.py:680`）→ `_execute`（`:485`）把 Prompt/Instructions/Messages 编译成消息序列、装 CallInputs（打码敏感 kwargs 的逻辑在 `guardrails/classes/history/call_inputs.py:104`）→ `Call` 落历史（`:569`）→ `_exec`（`:608`）选 Runner → Runner 循环返回 Call → `ValidationOutcome` 出门。

服务器模式一次：`settings.use_server = True`（`README.md:186`）后同样调 `guard(...)` → `__call__` 内改走 `_call_server`（`guardrails/guard.py:1000`）→ 首次 `upsert_guard`（`guardrails/api_client.py:66`）把 Guard 序列化注册到服务器 → `validate`（`:170`）POST 输入 → 服务器跑同构校验 → 客户端重组 `ValidationOutcome`（历史按 `GUARD_HISTORY_ENABLED`（`guardrails/guard.py:899`）另行拉取）。

异步一次：`async_guard(...)`（`guardrails/async_guard.py:365`）→ `_execute`（`:142`）异步编译 → `_exec`（`:270`）→ `await runner.async_run(`（`:359`）→ `from_guard_history`（`:362`）。context 层在每次调用起点由 `set_call_kwargs`（`guardrails/stores/context.py:18`）写入本次参数、校验器在执行期随时读回。

## 5. 设计决策

- **四工厂而非一个万能构造器**：RAIL/RAIL 字符串/Pydantic/string 四种输入形态收敛到同一 `_for_rail_schema` / `ProcessedSchema` 内部表示——新增来源（如 JSON Schema 直传）只需加一个工厂。
- **`__call__` 薄、`_execute` 厚**：入口只做参数转发（`guardrails/guard.py:680-729` vs `:485-606`）——推断：把可变性集中在主体，异步子类只需覆盖同构层。
- **AsyncGuard 用继承而非组合**（`guardrails/async_guard.py:41`）：两类共享工厂/校验器管理，只覆盖执行三段——代价是 `Guard` 上的任何新方法都要审视是否需要异步版。
- **历史开关放环境变量**（`guardrails/guard.py:899`）：服务器往返中历史是可选重负载（大 JSON），默认开、可环境变量关——运维粒度而非代码粒度。
- **contextvars 而非参数透传**（`guardrails/stores/context.py:41`）：校验器可能深埋 schema 递归里，显式传参要穿透十几层签名；代价是跨任务/线程的上下文纪律（`_get_contextvar` 的按名查找 `:31-38` 是为了绕开 ContextVar 定义处不可得的限制——推断）。
- **api_client 的 300 秒超时**（`guardrails/api_client.py:34`）：远端跑 LLM+多轮 reask 的最坏情形预算——本地模式无此概念。

## 6. 新人提示

- 想知道一次调用「到底发了什么提示」：看 `Call.compiled_messages`（`guardrails/classes/history/call.py:125`），别在 `_execute` 里打日志。
- `guard.parse(...)`（`guardrails/guard.py:732`）不花 LLM 钱——离线校验/写测试用它。
- 服务器模式报 401/404：先查 `guardrails configure` 存的 token（`guardrails/cli/configure.py:22` 写 `~/.guardrailsrc`）与 `upsert_guard` 是否成功（`guardrails/api_client.py:66`）。
- `use`（`guardrails/guard.py:834`）接受实例、类、`(类, on, kwargs)` 元组三种形态（类型定义见 `guardrails/types/validator.py:7-13`）；给类不给 on_fail 时用校验器默认动作。
- 敏感信息别放 prompt_params：`CallInputs` 序列化时会打码 key/token 形态的 kwargs（`guardrails/classes/history/call_inputs.py:104`），但 prompt 正文原样进历史。
- `GUARD_HISTORY_ENABLED` 默认 true（`guardrails/guard.py:899` 的缺省逻辑）——关掉它服务器模式更省，但 `guardrails watch` 与排障都依赖历史。
