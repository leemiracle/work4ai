# explain-11 · 遥测与追踪：OTel 双轨、Hub 遥测与 SQLite 账本

覆盖：`guardrails/telemetry/`×9、`guardrails/hub_telemetry/`×2（`hub_tracing.py`、0 字节 `__init__.py`）、`guardrails/call_tracing/`×5。对应图谱层 12（遥测追踪与历史落库）。

## 1. 角色定位

框架里并存三套观测系统，职责不同：**OTel 标准轨**（telemetry/）给自托管用户——guard/runner/validator/LLM 调用四级 span 树，语义遵循 OpenInference 规范；**Hub 遥测轨**（hub_telemetry/）是 Guardrails 公司自己的数据回收——HubTelemetry 单例向官方端点发 span，rc 文件可关；**SQLite 账本**（call_tracing/）是本地持久历史——`guardrails_calls.db` 落盘每次调用的前后文本与计时，`guardrails watch` 的数据源。三套互相独立：关掉 Hub 遥测不影响 OTel，两者都不影响 SQLite。

`call_tracing/__init__.py` 的模块 docstring（`guardrails/call_tracing/__init__.py:1-7`）是自己架构的最好概述：实现大半在 sqlite_trace_handler；trace_handler 提供跨线程单例；tracer_mixin 定义接口且可作 noop；trace_entry 只是 dataclass。

## 2. 内部结构

**telemetry/common.py（220 行，OTel 公共件）**：上下文三件 `get_current_context`（`guardrails/telemetry/common.py:12`）、`get_span`（`:21`）、`wrap_with_otel_context`（`:68`）；序列化三件 `serialize`（`:35`）、`to_dict`（`:52`）；`add_user_attributes`（`:101-118`）从 OTel baggage 拉六个用户维度（client.ip/user_agent/referrer/user.id/organization/app，`:103-108`）写进 span，整体 try/except 吞错（`:116-118`）；`redact`（`:121-133`）只留末四位字符其余打星；`recursive_key_operation`（`:177`）递归处理字典键。

**四级 span 树**：guard 级——`add_guard_attributes`（`guardrails/telemetry/guard_tracing.py:40`）、`trace_stream_guard`（`:137`，流式 next 驱动）、`trace_guard_execution`（`:168-175`，装饰 Guard._execute 的执行函数）；runner 级——runner_tracing.py（337 行）全套 `add_step_attributes`（`guardrails/telemetry/runner_tracing.py:45`）＋六入口 `trace_step`（`:78`）/`trace_stream_step_generator`（`:109`）/`trace_stream_step`（`:143`）/`trace_async_step`（`:156`）/`trace_async_stream_step`（`:224`）/`trace_call`（`:279`）/`trace_async_call`（`:309`）＋`add_call_attributes`（`:250`）；validator 级——`add_validator_attributes`（`guardrails/telemetry/validator_tracing.py:28`）、`trace_validator`（`:89`）、`trace_async_validator`（`:154`）；LLM 级——OpenInference 语义的 `trace_operation`（`guardrails/telemetry/open_inference.py:18`）与 `trace_llm_call`（`:49`）。

**入口装配**：`telemetry/__init__.py`（38 行）再导出 14 名（`guardrails/telemetry/__init__.py:1-21` 的 import 段＋`:23-38` 的 `__all__`）；Runner 与 llm_providers 从这里消费（`guardrails/run/runner.py:37` 的 trace_call/trace_step、`guardrails/llm_providers.py:31` 的 trace_llm_call/trace_operation）。

**双默认 tracer**：`default_otlp_tracer_mod.py`（69 行）用 **HTTP exporter**（`guardrails/telemetry/default_otlp_tracer_mod.py:8`，类 `:22`，函数 `:57`）——OTLP over HTTP，容器友好；`default_otel_collector_tracer_mod.py`（43 行）用 **gRPC exporter**（`guardrails/telemetry/default_otel_collector_tracer_mod.py:5`，类 `:15`，函数 `:40`）——本地 collector 场景。utils 的 shim 再导出它们（`guardrails/utils/telemetry_utils.py:1` 注释自述为 docs 保持可导入）。

**legacy_validator_tracing.py（92 行）**：`get_result_type`（`guardrails/telemetry/legacy_validator_tracing.py:13`）、`trace_validator_result`（`:29`）、`trace_validation_result`（`:84`）——旧版校验器打点，名字都不再出现在 telemetry/__init__ 的导出表里。

**hub_telemetry/hub_tracing.py（256 行）**：属性构造三件 `get_guard_call_attributes`（`guardrails/hub_telemetry/hub_tracing.py:19`）、`get_validator_inference_attributes`（`:56`）、`get_validator_usage_attributes`（`:76`）；装饰器家族 `add_attributes`（`:94`）、`trace`（`:121-126`，签名 name/origin/attrs——`:130-140` 的 wrapper 里取 HubTelemetry 单例、enabled 才开 span、注入当前上下文）、`async_trace`（`:155`）、生成器版 `_run_gen`（`:185`）/`trace_stream`（`:191`）/`async_trace_stream`（`:228`）。消费者遍布执行链（如 `guardrails/run/runner.py:23` 的 trace、`guardrails/run/stream_runner.py:31` 的 trace_stream）。配套单例在 `guardrails/utils/hub_telemetry_utils.py:21`。**`hub_telemetry/__init__.py` 是 0 字节空文件**——所有 import 都写全路径 `guardrails.hub_telemetry.hub_tracing`。

**call_tracing 五件**：`TracerMixin`（`guardrails/call_tracing/tracer_mixin.py:14`）——noop 基类：`log`（`:27`）、`log_entry`（`:30`）、`log_validator`（`:33`）、`clear_logs`（`:36`）、`tail_logs`（`:39-42`，空 yield）；`GuardTraceEntry`（`guardrails/call_tracing/trace_entry.py:14-21`）七字段（id/guard_name/start_time/end_time/prevalidate_text/postvalidate_text/exception_message）＋`timedelta` property（`:23-25`）；`TraceHandler`（`guardrails/call_tracing/trace_handler.py:42`）——docstring（`:43-48`）自述「faux-multi-write multi-read」，双检锁单例（`:50-61`），`_create` 返回 `SQLiteTraceHandler(LOGFILE_PATH, read_mode=False)`（`:63-65`），`get_reader`（`:69-71`）独立只读连接；日志路径 `LOGFILE_PATH`（`:36-39`）取环境变量 `GUARDRAILS_LOG_FILE_PATH` 缺省临时目录下的 `guardrails_calls.db`（`:35`），头顶 TODO 说该改读 guardrailsrc（`:34`）；`SQLiteTraceHandler`（`guardrails/call_tracing/sqlite_trace_handler.py:62`）——建表 `CREATE_COMMAND`（`:63`）、写校验日志 `log_validator`（`:168-190`，其中 start_time None 与 end_time 0.0 的不对称容错在 `:183-184`）、`clear_logs`（`:192`）、`tail_logs`（`:195`）。

## 3. 外部连接

- **OTel 轨的挂点**：Guard._execute 挂 trace_guard_execution（`guardrails/telemetry/guard_tracing.py:168`）；Runner 五步挂 trace_step/trace_call（`guardrails/run/runner.py:37` 导入、`:403-404` 双装饰器实例）；LLM 调用挂 trace_llm_call（`guardrails/llm_providers.py:31`）；校验服务经 validator_tracing 打点。
- **Hub 轨的开关**：`RC` 的 metrics 键（`guardrails/classes/rc.py:10` 起）→ Runner 构造期 `self._hub_telemetry._enabled = not self._disable_tracer`（`guardrails/run/runner.py:138-140`）——`guardrails configure --disable-metrics`（`guardrails/cli/configure.py:59-64`）一键全关。
- **SQLite 账本的读写方**：写方是 TraceHandler 单例（Runner 校验循环里 log_validator 落每条 ValidatorLogs）；读方 `guardrails watch`（`guardrails/cli/watch.py:17` 的 watch_command 经 get_reader tail）。
- **settings 总开关**：`disable_tracing` 开关在 Settings（`guardrails/settings.py:7`）；env `GUARDRAILS_RUN_SYNC`（`guardrails/validator_service/__init__.py:29`）影响 async 路径该用哪套 trace 入口。
- **上游依赖**：opentelemetry 三件（`pyproject.toml:41-43`）；`ml_flow_instrumentor`（`guardrails/integrations/databricks/ml_flow_instrumentor.py:48`）把这套 span 转投 MLflow——见 explain-12。

## 4. 数据流

一次同步调用的三账并记：`guard(...)` 进入 → OTel：trace_guard_execution 开 guard span → hub 轨：`@trace` 装饰的 `Runner.__call__`（`guardrails/run/runner.py:142`）开 "/reasks" span（enabled 才生效）→ 每轮 step：trace_step 开 step span、trace_call 开 llm span（`guardrails/run/runner.py:403-404`）→ 校验器执行：trace_validator 开 validator span、同时 ValidatorLogs 对象交给 SQLite 账本（`log_validator`，`guardrails/call_tracing/sqlite_trace_handler.py:168`）→ 结束时 `add_user_attributes`（`guardrails/telemetry/common.py:101`）若 baggage 有用户信息则补六属性、敏感值过 `redact`（`:121`）。

SQLite 侧一次写入：ValidatorLogs 进 `log_validator`（`:168-190`）→ INSERT 进 guard_logs/validator_logs 表（建表 `:63`）→ `guardrails watch` 的 get_reader（`guardrails/call_tracing/trace_handler.py:69`）tail_logs（`sqlite_trace_handler.py:195`）增量读出 → GuardTraceEntry（`trace_entry.py:14`）送终端渲染（`guardrails/cli/watch.py:66` 的 _print_fancy）。

OTel 导出：span 从内存进 exporter——HTTP 走 default_otlp_tracer（`default_otlp_tracer_mod.py:57`），gRPC 走 collector 版（`default_otel_collector_tracer_mod.py:40`）。

## 5. 设计决策

- **三套观测并存而非统一**：OTel 是行业标准（用户自选后端）、Hub 遥测是商业回收、SQLite 是零依赖本地账本——受众不同无法合并；代价是三处打点叠加的热路径开销与三份配置心智。
- **noop 基类而非条件判断**（`guardrails/call_tracing/tracer_mixin.py:14`）：TraceHandler 换成基类实现即全关（`trace_handler.py:66-67` 的注释示例）——策略对象模式的干净落点。
- **SQLite 单写多读的 faux 并发**（`trace_handler.py:46-47`）：写走单例＋锁、读走独立连接——避开 SQLite 多写锁地狱；WAL 注释说明作者清楚自己在绕什么。
- **hub 遥测的 enabled 检查在每次 span 开启时**（`hub_tracing.py:131`）而非装饰器装配期——运行期改 rc 即生效，代价是每次多一次属性读。
- **redact 只留末四位**（`common.py:131-133`）：与信用卡显示惯例一致的最小披露；对短字符串（≤4 位）会产生零星号全显——边界上接受。
- **baggage 吞错**（`:116-118`）：用户信息是增强不是必需——OTel 环境缺 baggage 不应打断主流程。
- **LOGFILE_PATH 走环境变量不走 rc**（`trace_handler.py:34-39`）：TODO 自述该迁移——现状是两套配置入口并存（env 管日志路径、rc 管遥测开关）。
- **legacy 文件整体保留**（legacy_validator_tracing.py 92 行）：老校验器包还在 import 这些符号——生态兼容优先于内部整洁。

## 6. 新人提示

- 看一次调用的 span 树：起手 `guardrails/telemetry/__init__.py:23-38` 的导出表，四级（guard→call→step→validator）各找入口函数；装饰点速查 `guardrails/run/runner.py:142`、`:403-404`、`:443`。
- 找不到日志文件：缺省在临时目录 `guardrails_calls.db`（`guardrails/call_tracing/trace_handler.py:35-39`），设 `GUARDRAILS_LOG_FILE_PATH` 改道；`TraceHandler().log_path` 直接问。
- 想完全静默：`guardrails configure --disable-metrics` 关 Hub 轨；OTel 不配 exporter 就没有导出；SQLite 想关得改代码（`trace_handler.py:66-67` 注释里那行）。
- watch 没输出：先确认 db upgrade 建过表（`guardrails/cli/db/upgrade.py:9`）再确认有调用写过（空库 tail 空）。
- validator span 里看不到值：检查是否被 `redact`（`guardrails/telemetry/common.py:121`）打了星——敏感形态默认脱敏。
- `hub_telemetry/__init__.py` 是空的：`from guardrails.hub_telemetry import trace` 会 ImportError，必须写 `from guardrails.hub_telemetry.hub_tracing import trace`。
- 起 OTLP 后端：HTTP 与 gRPC 二选一（两个 default_* 文件），别同时配两个 provider——OTel 全局只能有一个。
- `log_validator` 里 start 为 NULL、end 为 0.0（`sqlite_trace_handler.py:183-184`）不是 bug 是容错：校验器没起完就失败时两者都写不正常值，读账时按 NULL 判断跳过计时统计。
