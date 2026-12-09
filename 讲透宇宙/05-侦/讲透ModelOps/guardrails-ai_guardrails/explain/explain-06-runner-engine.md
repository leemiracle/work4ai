# explain-06 · Runner 执行引擎：四变体与五步循环

覆盖：`guardrails/run/`×6（`runner.py`、`async_runner.py`、`stream_runner.py`、`async_stream_runner.py`、`utils.py`、`__init__.py`）。对应图谱层 7（运行引擎与流式变体）。

## 1. 角色定位

Guard 是门面，Runner 是发动机。`Guard._exec`（`guardrails/guard.py:608-677`）按同步/异步/流式三轴选出四个变体之一，把消息、schema、校验器表、reask 预算全数移交——此后「调 LLM、验输出、决定是否重问、把每轮写进历史」都由 Runner 完成。`Runner`（`guardrails/run/runner.py:40`）是同步基类；`AsyncRunner(Runner)`（`guardrails/run/async_runner.py:29`）覆盖执行链为 async；`StreamRunner(Runner)`（`guardrails/run/stream_runner.py:23`）把 LLM 调用换成 chunk 迭代器；`AsyncStreamRunner(AsyncRunner, StreamRunner)`（`guardrails/run/async_stream_runner.py:36`）菱形继承补全第四象限。

类 docstring 自述使命：反复调 LLM 直到 reask 预算耗尽或输出合规（`guardrails/run/runner.py:44-45`）。但文件同时挂着作者自己的死刑判决——`QUESTION: Are any of these init args actually necessary?`（`:77-79`）与 `TODO: In versions >=0.6.x, remove this class`（`:80`）：作者认为 Runner 状态太重，未来应改为函数式执行。当前版本 0.11.0，这个 TODO 已超龄四轮 minor。

## 2. 内部结构

**构造期就把 schema 塞进消息**（`guardrails/run/runner.py:81-141`）：`__init__` 收四位置参（output_type/output_schema/num_reasks/validation_map，`:82-86`）；exec_options 先 deepcopy 防共享可变状态（`:102`）；随后把 schema 双重渲染——字符串版 `prompt_content_for_schema`（`:106-108`）与 RAIL XML 版 `json_schema_to_rail_output`（`:109-111`），并把 messages 逐条 deepcopy、content 包成 `Prompt` 对象带上两份 schema（`:113-124`）——从此消息里的占位符可以直接渲染出完整约束。末尾取 `HubTelemetry` 单例并按 disable_tracer 反置开关（`:138-140`）。`__call__` 上再挂一层 `@trace(name="/reasks")`（`:142`）。

**五步循环（同步）**。`__call__`（`guardrails/run/runner.py:143`）外层 `for index in range(self.num_reasks + 1)`（`:168`）——预算 0 也跑一轮（首次生成本身就占一轮）。每轮 `step`（`:205-215`）串五步：`prepare`（`:378-401`）预处理消息（api 缺失直接抛 UserFacingException，`:393-394`）→ `call`（`:405`）问 LLM → `parse`（`:436-441`）文本转结构 → `validate`（`:444-480`）跑校验 → `introspect`（`:482-491`）收集 ReAsk。循环继续与否由 `do_loop`（`:493-497`）裁决：有 reask 且未超预算才再来一轮；`prepare_to_loop`（`:499`）为下一轮裁重问子树。

**call 的三条岔路**（`guardrails/run/runner.py:418-432`）：有现成 output 直接包 `LLMResponse`（`:425-426`，Guard.parse 离线路径）；无 api 无 output 抛 `ValueError("API or output must be provided.")`（`:427-428`）；正常路径 `api_fn(messages=messages_source(messages))`（`:430`）。api 支持 base_model 时用 `partial` 预注（`supports_base_model` 探测 `:421`、partial `:423`）。装饰器栈 `@trace(name="/llm_call")`＋`@trace_call`（`:403-404`）——hub 遥测与 OTel 双轨打点。

**parse 与 validate 的流水**：`parse`（`:436`）先 `parse_llm_output`，成功则 `prune_extra_keys`＋`coerce_types`（`:439-440`，剪掉 schema 外的键、把字符串数字掰回数字）。`validate`（`:444`）三段：空输出早退（`:455-456`）→ `schema_validation` 先做骨架合规（`:458`，来自 `guardrails/schema/validator.py:92`）→ `validator_service.validate` 跑全部业务校验器（`:465-474`，path 从 `"$"` 起）→ `post_process_validation` 收尾整形（`:476`）。

**introspect**（`:482-491`）：把 validated_output 一分为二——reasks 列表与干净输出，内部委托 `guardrails/actions/reask.py` 的同名函数（import 在 `guardrails/run/runner.py:36`）。

**AsyncRunner**（`guardrails/run/async_runner.py:29-340+`）：`async_run`（`:65`）、`async_step`（`:130`）、`async_call`（`:214`）、`async_validate`（`:246`）、`async_prepare`（`:286`）五件全 async 化；`prepare_messages`（`:318`）与 `validate_messages`（`:340`）是消息侧的覆盖。

**StreamRunner**（`guardrails/run/stream_runner.py:23-313+`）：`__call__` 挂 `@trace_stream(name="/reasks")`（`:31`）返回 `Iterator[ValidationOutcome]`（`:32-34`）；`step`（`:67`）内定义 `prepare_chunk_generator`（`:130`）把原始 chunk 流整形为 `(片段, 是否末块)` 对；`is_last_chunk`（`:241`）与 `get_chunk_text`（`:254`）是各 LLM SDK 的 chunk 形态适配层；`parse`（`:313`）在流结束后整体解析。

**AsyncStreamRunner**（`guardrails/run/async_stream_runner.py:36-67`）：继承序 `class AsyncStreamRunner(AsyncRunner, StreamRunner)`（`:36`）——MRO 让 async 执行链与流式 chunk 逻辑各取所需；文件首行方法上还留着被注释掉的 `@async_trace_stream` 装饰器（`:37`）。它以模块函数形式调 `multi_merge`（`:233`、`:269`）。

**utils.py（90 行）**：`messages_source`（`guardrails/run/utils.py:16`）把 MessageHistory 规整为纯 dict 列表；`preprocess_prompt_for_string_output`（`:31`）与 `preprocess_prompt_for_json_output`（`:51`）按输出类型拼提示（JSON 侧要挂 suffix 常量）；总入口 `preprocess_prompt`（`:77`）。`run/__init__.py` 再导出四 Runner＋`messages_source` 五名（`guardrails/run/__init__.py:1-13`）。

## 3. 外部连接

- **上游**：`Guard._exec`（`guardrails/guard.py:608`）实例化并调用；`AsyncGuard._exec` 的交接点是 `await runner.async_run(`（`guardrails/async_guard.py:359`）。
- **校验服务**：`validator_service.validate`（`guardrails/run/runner.py:465` 的调用）落到 `guardrails/validator_service/__init__.py:61` 分派；流式路径走 `validate_stream`（`guardrails/run/stream_runner.py` 消费）。
- **reask 回路**：`get_reask_setup`（import `guardrails/run/runner.py:7`，定义 `guardrails/actions/reask.py:293`）供 `prepare_to_loop` 组下一轮提示；`json_schema_to_rail_output`（import `:21`，定义 `guardrails/schema/rail_schema.py:903`）把子树渲染回 RAIL 片段。
- **LLM 层**：`api` 参数是 `PromptCallableBase`（`guardrails/llm_providers.py`），`get_llm_ask` 识别分派（`guardrails/llm_providers.py:505`）。
- **历史**：每轮 Iteration 写进 `call_log`（`guardrails/classes/history/call.py`），最终由 `ValidationOutcome.from_guard_history`（`guardrails/classes/validation_outcome.py:32`）组装返回。
- **遥测双轨**：hub 遥测 `trace`（import `guardrails/run/runner.py:23`）＋ OTel `trace_call`/`trace_step`（`:37`，实现 `guardrails/telemetry/runner_tracing.py`）。

## 4. 数据流

同步一轮完整走：`runner(call_log, prompt_params)`（`guardrails/run/runner.py:143`）→ `prepare`（`:378`）把 Prompt 占位符填实、 Instructions/Messages 编译 → `call`（`:405`）拿 `LLMResponse` → `parse`（`:436`）转结构 → `validate`（`:444`）：骨架检查（`:458`）→ 校验器表 DFS（`:465`）→ 失败处按 OnFailAction 变形 → `introspect`（`:482`）拆出 reasks → `do_loop`（`:493`）判 true 则 `prepare_to_loop`（`:499`）裁子树、组重问提示进入下一轮；判 false 则末轮的干净输出与历史一起出引擎。

流式一轮：`__call__`（`guardrails/run/stream_runner.py:32`）逐步 yield——`step`（`:67`）里 chunk 先过 `get_chunk_text`（`:254`）取文本，可流式修正的校验器在片段级跑（校验服务侧 `run_validators_stream_fix`，`guardrails/validator_service/sequential_validator_service.py:110`），回到 Runner 侧，`is_last_chunk`（`guardrails/run/stream_runner.py:241`）命中后不可片段化的校验器整体补跑，最终 `parse`（`:313`）。

异步流式：`async_run`（`guardrails/run/async_stream_runner.py:38`）异步生成器逐块 yield ValidationOutcome，`async_step`（`:67`）串起与同步版同构的五步（async 版）。片段校验的合并点在 `:233`——`validator_service.multi_merge(fragment, merge_chunks)` 把同一片段上多条校验进度（merge_chunks 由 validation_progress 逐 piece 收集，`:229-231`）叠成单一 validatedOutput，`:269` 是流末整体校验的对称调用。

## 5. 设计决策

- **「预算 0 也跑一轮」**（`guardrails/run/runner.py:168` 的 `range(num_reasks + 1)`）：reask 预算语义是「重问次数」不是「总轮数」——首次生成本身不算 reask，接口语义与用户直觉对齐。
- **四变体用继承网而非参数开关**（`AsyncStreamRunner` 的 MRO `:36`）：同步/异步、整体/流式两个正交轴，组合出四类——代价是菱形继承下方法解析要靠 MRO 排序兜底，新增第五轴（如批量）会指数复杂化；`:77-80` 的 QUESTION/TODO 注释正是作者对这套状态设计的自我批判。
- **骨架校验先于业务校验**（`validate` 内 `:458` 先 schema_validation 再 `:465` validator_service）：结构不合法时业务校验器根本不用跑——省时且避免校验器在畸形结构上抛异常。
- **chunk 形态适配放 Runner 而非 llm_providers**（`is_last_chunk`/`get_chunk_text`，`stream_runner.py:241/:254`）：推断——流式校验的时序逻辑与 chunk 语义强耦合，放一处便于按 api 类型整体维护。
- **prepare 的 api 缺失抛 UserFacingException**（`:393-394`）而非裸 ValueError：经 runner 解包成用户可读错误（`guardrails/utils/exception_utils.py`）——面向用户的错误通道统一。
- **`prune_extra_keys`＋`coerce_types` 兜底**（`:439-440`）：LLM 输出的多余键与字符串化数字是最常见的两类脏数据，在校验前就地清洗——宽容解析、严格校验。

## 6. 新人提示

- 追「一轮到底发生了什么」：看 `Call.iterations`（`guardrails/classes/history/call.py`）比打断点快——每轮的 inputs/outputs/guard_result 全在。
- `step`（`guardrails/run/runner.py:205`）是阅读主入口：五个子方法按调用序读一遍，执行模型就齐了；别从 `__init__`（`:81`）开始读——那 60 行是状态装配，`:77-79` 的作者自问说明这些参数大半可以不看。
- `ValueError("API or output must be provided.")`（`:428`）是「忘了传 llm_api」的标配报错；离线校验请走 `Guard.parse`（`guardrails/guard.py:732`）而不是给 Runner 塞 output。
- 改流式适配新 SDK：只动 `is_last_chunk`（`stream_runner.py:241`）与 `get_chunk_text`（`:254`）两个方法，其余循环逻辑不用碰。
- `AsyncStreamRunner` 上被注释掉的装饰器（`async_stream_runner.py:37`）说明 async 流的 OTel span 尚未接全——排障时这一段没有 trace 可看。
- `do_loop`（`:493`）只看 reasks 非空——FIX/FILTER 成功的失败不会触发重问；「明明失败了却不重问」先查 on_fail 是不是 NOOP/FILTER。
- `messages_source`（`guardrails/run/utils.py:16`）会把 Messages 对象压平——想在历史里看原始 Messages 形态，得看 Call 的 inputs 而不是这里之后的消息。
