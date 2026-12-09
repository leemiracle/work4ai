# explain-08 · 历史记录、结果对象与泛型工具类

覆盖：`guardrails/classes/` 的 execution×2（`execution/guard_execution_options.py`、`execution/__init__.py`）、generic×6、history×6、llm×2、templating×2、validation×3、`classes/validation_outcome.py`。对应图谱层 3（基础类型与轻量助手）的容器半边。（`classes/__init__.py`、input_type、output_type、rc、schema/processed_schema 五件见 explain-02。）

## 1. 角色定位

这一组回答两个问题：「一次 Guard 调用留下什么证据」与「结果以什么形状交给用户」。history 五件（Inputs/CallInputs/Outputs/Iteration/Call）是调用全历史的四层账本——从输入参数到每轮 LLM 原文、解析文、校验响应，全部可序列化（to_dict/from_dict 对仗）供服务器模式与 `guardrails history` CLI 消费。结果侧三件（PassResult/FailResult/ValidationOutcome）是出口：校验器的最小判定与面向用户的最终封装。中间夹着 llm×2（LLMResponse 统一各 SDK 的返回、PromptCallableBase 统一调用面）。generic 六件与 templating 两件是全仓公用的地基：Stack 定长栈、Serializeable 序列化协议、ArbitraryModel 宽松 pydantic 基类、NamespaceTemplate 安全模板。

## 2. 内部结构

**history 的四层账本**。最外层 `Call`（`guardrails/classes/history/call.py:33`，继承 ArbitraryModel）：`id`（`:65`）、`iterations` 是 Stack[Iteration]，序列化对仗 `serialize_iterations`（`:76`）与 `deserialize_iterations`（`:85`）；输入侧属性群——`prompt_params`（`:114`）、`messages`（`:120`）、`compiled_messages`（`:126`）、`initial_messages`（`:158`）、`reask_messages`（`:151`）；产出侧属性群——`logs`（`:186`）、token 三计（`tokens_consumed` `:194`、prompt `:205`、completion `:218`）、`raw_outputs`（`:231`）、`parsed_outputs`（`:243`）、`validation_response`（`:249`）、`fixed_output`（`:294`）、`guarded_output`（`:303`）；诊断侧——`reasks`（`:336`）、`validator_logs`（`:347`）、`error`（`:356`）。

`Iteration`（`guardrails/classes/history/iteration.py:22`）是单轮快照：与 Call 同名的镜像属性（raw_output `:91`、parsed_output `:100`、validation_response `:106`、guarded_output `:118`、reasks `:128`、validator_logs `:137`、error `:150`、exception `:156`），外加 `failed_validations`（`:161`）、`error_spans_in_output`（`:167`）、`status`（`:175`）与终端渲染 `rich_group`（`:183`，内嵌 create_messages_table `:184`）。`Outputs`（`guardrails/classes/history/outputs.py:16`）是 Iteration 的序列化伴体：反序列化三件（validation_response `:60`、reasks `:74`、exception `:87`）、`_all_empty`（`:94`）、`status`（`:152`）。

输入两层：`Inputs`（`guardrails/classes/history/inputs.py:14`）存 llm_api/messages/prompt_params 等原始入参（serialize_llm_api `:56`、serialize_messages `:72`、to_interface `:91`、from_dict `:105`）；`CallInputs`（`guardrails/classes/history/call_inputs.py:12`）是服务端形态的加固版——`serialize_kwargs`（`:105`）就是敏感参数打码器，`from_interface`（`:122`）从 guardrails-api 的 DTO 回建。`history/__init__.py` 七行再导出全家族（含 `guardrails/classes/history/__init__.py:1` 起）。

**结果三件**：`ValidationResult`（`guardrails/classes/validation/validation_result.py:23`）基类＋双子 `PassResult`（`:35`）/`FailResult`（`:45`）——校验器 validate 方法的返回物；`to_validation_result`（`:13`）把裸值容错包装；`StreamValidationResult`（`:61`）是流式片段判定。`ValidationSummary`（`guardrails/classes/validation/validation_summary.py:10`）从 ValidatorLogs 生成人读摘要，两个工厂 `from_validator_logs`（`:36`）与 `from_validator_logs_only_fails`（`:47`）。`ValidatorLogs`（`guardrails/classes/validation/validator_logs.py:9`）记录单次校验器执行（时间戳序列化 `:35`/`:42`、结果序列化 `:51`/`:60`）。最终出口 `ValidationOutcome`（`guardrails/classes/validation_outcome.py:17`，泛型 `Generic[OT]`）：`from_guard_history`（`:32-54`）从 Call 末轮组装八字段（rawLlmOutput 取 `call.raw_outputs.last` `:48`）；`__iter__`（`:56`）与 `__getitem__`（`:73`）让 validatedOutput 是 list/dict 时可直接下标访问。

**llm×2**：`LLMResponse`（`guardrails/classes/llm/llm_response.py:37`）统一各 SDK 返回；流式适配四件 serialize/deserialize（`:71`/`:83`/`:94`/`:112`）；模块级工具 `async_to_sync`（`:21`）与 `serialize_aiter`（`:26`），后者头上挂着 `# TODO: We might be able to delete this`（`:36`）。`PromptCallableBase`（`guardrails/classes/llm/prompt_callable.py:14`）：`__init__`（`:23`）、抽象 `_invoke_llm`（`:27`）、`__call__`（`:30`）统一异常包装；`CALLABLE_FAILURE_SUFFIX`（`:4`）是失败提示文案常量，`PromptCallableException`（`:10`）配套异常。

**generic 六件**：`Stack(List[T])`（`guardrails/classes/generic/stack.py:6`）——`max_length` 截断构造（`:9-14`）、`empty`/`peek`/`pop`/`push`（`:16`/`:20`/`:25`/`:34`）、检索 `search`（`:45`）/`at`（`:62`）、视图 `copy`/`first`/`last`/`bottom`（`:74`/`:80`/`:88`/`:96`）。`Serializeable`（`guardrails/classes/generic/serializeable.py:32`）：`from_dict`（`:36`）、`__dict__` property（`:48`）、`to_json`（`:51`）；配套 `get_annotations`（`:11`）与 `SerializeableJSONEncoder`（`:18`）。`ArbitraryModel(BaseModel)`（`guardrails/classes/generic/arbitrary_model.py:4`）放宽 pydantic 校验的基类——history 家族与 ValidatorLogs 都靠它容忍任意字段。`SerializeableAsyncIterable`（`guardrails/classes/generic/async_iterable.py:9`，serialize_model `:14`、`__aiter__` `:24`）让异步流可序列化；`DefaultJSONEncoder`（`guardrails/classes/generic/default_json_encoder.py:7-8`）兜底编码。

**templating×2 与 execution×2**：`ConstantsContainer`（`guardrails/classes/templating/constants_container.py:5`）把 `guardrails/constants.xml` 装载成 dict 型容器——`fill_constants`（`:10`）解析 XML（实体解析关闭，`:20-21`），完整实现 `__getitem__` 到 `values()` 十余个 dict 协议方法（`:33` 起）；`NamespaceTemplate`（`guardrails/classes/templating/namespace_template.py:4`）继承 string.Template。`GuardExecutionOptions`（`guardrails/classes/execution/guard_execution_options.py:5-9`）仅 9 行 dataclass、三字段（messages/reask_messages/num_reasks）——Runner 构造期 deepcopy 的就是它（`guardrails/run/runner.py:102`）。

## 3. 外部连接

- **上游写入者**：Runner 五步循环逐步填 Iteration（`guardrails/run/runner.py:205` 的 step 收 call_log）；`Guard._execute` 建 Call（`guardrails/guard.py:569`）。
- **下游读者**：`ValidationOutcome.from_guard_history`（`guardrails/classes/validation_outcome.py:32`）是出口组装器（Guard._exec 的收尾，`guardrails/async_guard.py:362` 异步版）；SQLite 追踪逐字段落库（`guardrails/call_tracing/sqlite_trace_handler.py:168` 的 log_validator）；`guardrails watch` CLI 渲染 Iteration 的 rich_group（`guardrails/classes/history/iteration.py:183`）。
- **服务器往返**：Call 的 to_dict/from_dict 全家是 api 通信的序列化层——客户端 `get_history`（`guardrails/api_client.py:295`）拉回的 JSON 靠 `CallInputs.from_interface`（`guardrails/classes/history/call_inputs.py:122`）等重建对象。
- **校验器侧**：PassResult/FailResult 由校验服务消费（`guardrails/validator_service/validator_service_base.py:47` 的 execute_validator 产出、`:73` 的 perform_correction 分派）；ValidatorLogs 由 `ValidationSummary.from_validator_logs_only_fails`（`guardrails/classes/validation/validation_summary.py:47`）转成 ValidationOutcome 的 summaries 字段（组装点 `guardrails/classes/validation_outcome.py:40`）。
- **Stack 的消费者**：Call/Iteration 的全部 Stack 属性（reasks/raw_outputs 等）——`.last`（`guardrails/classes/generic/stack.py:88`）正是 from_guard_history 取末轮值的机制（`:34`、`:48`）。

## 4. 数据流

一次调用的历史沉积：`Call(inputs=call_inputs)`（`guardrails/guard.py:569`）落账 → 第 N 轮 `Iteration` push 进 `call.iterations`：call 填 LLMResponse（`guardrails/run/runner.py:405` 的 call 返回）、Outputs 记 raw/parsed/validation_response → 校验器执行各产生一条 ValidatorLogs（含 start/end 时间与 Pass/FailResult）→ 轮末 Iteration.status（`guardrails/classes/history/iteration.py:175`）依 reasks 空否定为 pass/fail → 全部轮次跑完，`from_guard_history`（`guardrails/classes/validation_outcome.py:32`）读末轮（`iterations.last`，无轮时兜底空 Iteration `:34`）：guarded_output 作 validatedOutput、末轮 reask[0] 作 reask、call.status 判 validationPassed、ValidatorLogs 只取失败生成 summaries（`:40-42`）。

用户侧访问：`outcome.validated_output` 直接是 str/list/dict；list/dict 场景可 `outcome[0]`/`outcome["field"]`（`__getitem__` `:73`）；`for x in outcome` 迭代（`__iter__` `:56`）。排障侧沿 Call 属性群下钻：先 `error`（`:356`）再 `validator_logs`（`:347`）再 `raw_outputs`/`parsed_outputs`（`:231`/`:243`）对照看变形链。

服务器模式：同一账本经 to_dict 序列化上行（`guardrails/api_client.py:170` 的 validate 携带），历史拉取经 from_interface 重建——序列化对仗设计让本地/服务器两种模式共用全部容器。

## 5. 设计决策

- **Call/Iteration 两层而非单层扁平记录**：多轮 reask 天然有「轮」的边界，每轮独立快照使 diff 式排障（第 2 轮为何又失败）成为可能；代价是同义属性双份维护（guarded_output 在两层各一份）。
- **Stack 而非裸 List**：`max_length` 构造截断（`guardrails/classes/generic/stack.py:9-14`）给历史记忆上保险；`first/last/bottom` 语义化访问让「末轮输出」这类高频操作不言自明。
- **序列化协议三轨并行**（Serializeable mixin `:32`、ArbitraryModel pydantic 轨、to_interface/from_interface 服务端轨）：推断——历史包袱与新 API 并存期的过渡设计，`Serializeable` 供旧 JSON 落库、pydantic 供运行时校验、interface 供 guardrails-api DTO 对齐。
- **属性惰性计算而非存储**（Call 的 compiled_messages/reasks 等全是 property）：账本只存 Outputs 原料，视图按需派生——序列化体积与派生逻辑解耦。
- **`from_guard_history` 的防御性兜底**（`validation_outcome.py:34` 空轮给 Iteration(callId, index=0)）：流式中断/异常路径下末轮可能不存在，出口对象保证总能构造——调用方无需判空。
- **ValidatorLogs 时间戳序列化带 None 容错**（`validator_logs.py:35-49`）：SQLite 侧 start None/end 0.0 的不对称（`guardrails/call_tracing/sqlite_trace_handler.py:183-184`）就是这些容错分支服务的对象。
- **GuardExecutionOptions 极小化**（9 行 3 字段）：执行可选项刻意收窄——推断：把可变面限制在消息与预算，其余选项留在 Guard/Runner 属性上，避免配置爆炸。

## 6. 新人提示

- 看一次调用的完整证据链从 `Call.compiled_messages`（`guardrails/classes/history/call.py:126`）开始——那是真正发给 LLM 的消息（含 schema 渲染后的样子）。
- `outcome.validated_output` 拿到 ReAsk 对象时别慌：说明末轮仍失败——读 `outcome.reask`（`validation_outcome.py:43`）与 `validation_summaries` 定位是哪个校验器拦的。
- 想知道 token 花销：`Call.tokens_consumed`（`:194`）是合计，逐轮看 `Iteration.tokens_consumed`（`guardrails/classes/history/iteration.py:66`）；数据源是 LLMResponse 的 usage 字段，SDK 不回传时为 None。
- 序列化坑：`CallInputs.serialize_kwargs`（`guardrails/classes/history/call_inputs.py:105`）会打码 key/token 形态参数——本地对象里是真值，落库/上传的是码值，对照排障时注意口径。
- `Stack.pop`（`guardrails/classes/generic/stack.py:25`）空栈返回 None 而非抛 IndexError——写循环 `while stack:` 判空即可，别 try/except。
- pydantic 严格模式报错时换 `ArbitraryModel`（`guardrails/classes/generic/arbitrary_model.py:4`）能绕过字段校验——但先确认你要的不是修复 schema。
- `serialize_aiter` 上的 TODO（`guardrails/classes/llm/llm_response.py:36`）意味着异步流序列化可能整个被删——新代码别依赖它。
- iteration 的 `rich_group`（`guardrails/classes/history/iteration.py:183`）只在终端好看，日志系统里用 `to_dict`（`:223`）。
