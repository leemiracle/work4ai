# explain-08 · 消息类型与工具：签名字段的类型 vocabulary（图谱层 7 types 子包，11 文件）

## 1. 角色定位

这一包回答「签名字段的注解可以写什么、每种类型如何进出提示词」：`dspy/adapters/types/base_type.py`（217 行）定义 Type 基类——自定义类型的格式化、原生特性适配、流式解析三个钩子都在这；`dspy/adapters/types/tool.py`（559 行）是最大的一件，Tool／ToolCalls／ToolCallResults 三层把函数调用做成签名的一等公民；Image／Audio／File／Document／Code 五个媒体与代码类型各一文件；`dspy/adapters/types/reasoning.py`（170 行）让推理内容与普通字符串同构；`dspy/adapters/types/history.py`（68 行）最特殊——它直接继承 pydantic.BaseModel 而非 Type（`dspy/adapters/types/history.py:6`）。包门面 `dspy/adapters/types/__init__.py:10` 的 `__all__` 十项不含 Citations 与 Document，这两个标了 `@experimental(version="3.0.4")` 的类型走 `dspy/experimental/__init__.py:1-6` 单独导出（装饰器定义在 `dspy/utils/annotation.py:16`，`:10` 是它的 overload 桩）。

## 2. 内部结构

**Type 基类（dspy/adapters/types/base_type.py）**：六个可覆写钩子——format 抛 NotImplementedError（`dspy/adapters/types/base_type.py:36-37`）、description 默认空串、adapt_to_native_lm_feature 默认原样返回签名（`dspy/adapters/types/base_type.py:79-102`）、is_streamable 默认 False、parse_stream_chunk／parse_lm_response 默认 None。序列化约定在 `serialize_model`：format 出列表就裹上 `<<CUSTOM-TYPE-START-IDENTIFIER>>` 标记再 json.dumps（`dspy/adapters/types/base_type.py:70-77`，标记常量在 `dspy/adapters/types/base_type.py:15-16`）。`extract_custom_type_from_annotation` 递归展开 `list[dict[str, Tool]]` 这类嵌套注解，并为 python 3.10 的行为差异包了 try/except（`dspy/adapters/types/base_type.py:44-68`）。文件级的 `split_message_content_for_custom_types` 在 user 消息里按标记切 content block、三档解析链 json.loads→双重引号解法→json_repair（`dspy/adapters/types/base_type.py:135-209`）——**仓内零调用方**（grep 实证），切分职责已由 `_legacy_type_markers.py` 接手，这是遗留件。

**Tool（dspy/adapters/types/tool.py）**：七字段（`dspy/adapters/types/tool.py:28-34`），构造时 `_parse_function` 自动推断——非函数对象取 `__call__`、名字取 `__name__` 否则类名、描述取 docstring、缺类型注解的参数按 Any、默认值写进 JSON schema、arg_desc 覆盖 description（`dspy/adapters/types/tool.py:76-118`）。调用侧 `__call__` 与 `acall` 都挂 `@with_callbacks`；参数先过 `_validate_and_parse_args`：未知参数在无 `**kwargs` 时 ValueError、值用 jsonschema validate、嵌套 pydantic 类型靠现场造 Wrapper 模型解析（`dspy/adapters/types/tool.py:120-147`）。异步工具用同步 `__call__` 调会 ValueError，除非开 `settings.allow_tool_async_sync_conversion`（默认 False，`dspy/dsp/utils/settings.py:34`），错误文案直接教两种开法（`dspy/adapters/types/tool.py:185-189`）。两个类方法桥外部生态：from_mcp_tool 转 `dspy/utils/mcp.py`、from_langchain 转 `dspy/utils/langchain_tool.py`，仓内都无人调用（对外 API）。

**ToolCalls 三层**：嵌套 ToolCall 有 id／name／args，其 `__get_pydantic_json_schema__` 从 properties 与 required 双删 id——模型不需要回传 id（`dspy/adapters/types/tool.py:270-279`）；`execute` 方法支持三种函数来源：显式 dict、Tool 列表、None 时用 inspect 栈帧回溯调用方的 locals／globals 自动找函数（`dspy/adapters/types/tool.py:302-310`），找不到 ValueError、执行异常包成 RuntimeError（`dspy/adapters/types/tool.py:320-327`）。外层 ToolCalls 的 model_validator 认四种输入形态：裸列表、带 tool_calls 键的 dict、单个 tool-call dict、其余 ValueError（`dspy/adapters/types/tool.py:390-418`）；`_normalize_tool_call_dict` 同时认 DSPy 形（name+args）与 provider 形（function.name+function.arguments，arguments 字符串走 json_repair，id 与 call_id 兼容，`dspy/adapters/types/tool.py:477-501`）。ToolCallResults 记执行结果四元组 call_id／name／value／is_error，`from_tool_calls_and_values` 做双长度校验（`dspy/adapters/types/tool.py:421-453`）。

**媒体五件**：Image 的 `__init__` 收位置参 url 加 download／verify 两个关键字，任何输入形态（URL／路径／bytes／PIL／旧 dict 形）都先过 `encode_image` 归一成 data URI 或原样 URL（`dspy/adapters/types/image.py:33-71`）；format 挂了 `@lru_cache(maxsize=32)`（`dspy/adapters/types/image.py:73`），三个旧类方法 from_url／from_file／from_PIL 全部 DeprecationWarning（`dspy/adapters/types/image.py:81-106`）。Audio 的 encode_audio 七分支分发（data URI／文件／URL／numpy 数组走 soundfile PCM_16／bytes…，`dspy/adapters/types/audio.py:125-159`），x- 前缀的 MIME 统一剥掉（`dspy/adapters/types/audio.py:20-22`）。File 三字段全可选但 dict 输入至少给一个否则 ValueError（`dspy/adapters/types/file.py:52-55`），from_path 猜不出 MIME 回退 application/octet-stream（`dspy/adapters/types/file.py:114`）。Document 的 format 直接产出 `citations: {"enabled": True}` 的 document block（`dspy/adapters/types/document.py:67-75`）。Code 用 `__class_getitem__` 补丁支持 `dspy.Code["java"]` 参数化语法——现场 create_model 造子类改 language ClassVar（`dspy/adapters/types/code.py:124-131`），入模时 `_filter_code` 剥 markdown 围栏（`dspy/adapters/types/code.py:105-121`）。

**Reasoning 与 History**：Reasoning 是「str 仿真」的极致——`__eq__` 兼容裸字符串、`__add__`／`__radd__` 双向、`__getattr__` 把未命中属性转发给 content 字符串，链式调用 `.strip()` 等照常工作；转发不到时 AttributeError 文案专门解释「ChainOfThought 的 reasoning 字段现在是 Reasoning 对象」（`dspy/adapters/types/reasoning.py:113-170`）。它的 adapt_to_native_lm_feature 是全包最复杂：reasoning_effort 按 lm_kwargs→lm.kwargs→默认 "low" 三级取值，显式 None 或 LM 不支持就放弃，GPT-5 家族走 chat API 时因 litellm#14748 拿不到 reasoning_content 也放弃，最后写 lm_kwargs 并从签名删字段（`dspy/adapters/types/reasoning.py:45-77`）。History 是唯一不继承 Type 的类型，只有一个 messages 列表字段加 frozen 配置（`dspy/adapters/types/history.py:61-68`）。Citations 同样自带原生适配：anthropic 前缀的模型直接删字段交给 API 原生引用（`dspy/adapters/types/citation.py:170-174`）——但该方法的返回注解写的是 `-> bool`，实际返回 signature，注解与实现不符。

## 3. 外部连接

- Type 三钩子的消费方各就各位：extract_custom_type_from_annotation 在 `dspy/adapters/utils.py:232`（字段格式化前收集自定义类型）；adapt_to_native_lm_feature 在 `dspy/adapters/base.py:133` 的预处理循环里；parse_lm_response 在 `dspy/adapters/base.py:197` 的后处理；is_streamable／parse_stream_chunk 在 `dspy/streaming/streaming_listener.py:146-148`。适配器基类默认扫描的 `native_response_types` 恰是 `[Citations, Reasoning]`（`dspy/adapters/base.py:30`）。
- Tool 的 schema 出口 `format_as_litellm_function_call` 由 `dspy/adapters/base.py:114` 消费转 litellm 函数定义；`ToolCalls.from_dict_list` 两个调用方：`dspy/adapters/base.py:185` 与 `dspy/adapters/two_step_adapter.py:170`；`ToolCallResults.from_tool_calls_and_values` 唯一仓内调用方是 `dspy/predict/react_v2.py:149` 的工具执行器。
- `convert_input_schema_to_tool_args`（`dspy/adapters/types/tool.py:530-559`）把任意 JSON schema 翻成 Tool 三件套，消费方恰两处：`dspy/utils/mcp.py:40` 与 `dspy/utils/langchain_tool.py:32`——MCP／LangChain 两个桥都靠它落地。
- History 的消费者集中在 react_v2：签名注入（`dspy/predict/react_v2.py:68`）、`_coerce_history` 三态归一（`dspy/predict/react_v2.py:221-226`）、事件追加（`dspy/predict/react_v2.py:244`）；适配器侧按注解探测 History 字段（`dspy/adapters/base.py:603-607`，见 explain-07）。
- `dspy/adapters/__init__.py:5` 把本包十名全量再导出，`dspy/__init__.py:9` 接力到门面；Code 的类型分支消费在 `dspy/adapters/utils.py:111`（避免 schema 大块重复）。
- 仓内零调用方（grep 实证）：`split_message_content_for_custom_types`、`ToolCall.execute`、`from_langchain`、`from_mcp_tool`、参数化的 `Code[...]`——都是面向用户的公开面。

## 4. 数据流

以 ReAct-v2 一次工具轮为例：模型输出 tool_calls JSON → ToolCalls 的 model_validator 认形（provider 形先摊平、arguments 字符串过 json_repair）→ 适配器后处理 `from_dict_list` 造 ToolCalls 塞进输出字段 → react_v2 的 `_execute_tool_calls` 拿 Tool 清单逐个 `tool(**args)`：先 jsonschema 校验参数、嵌套 pydantic 参数被 Wrapper 模型铸型、asyncio 函数按开关决定 ValueError 或折返同步 → 结果与 is_error 标记经 `from_tool_calls_and_values` 打包成 ToolCallResults → 回传消息用 `_TOOL_CALL_RESULTS_SIGNATURE`（`dspy/adapters/base.py:31`，:705 处格式化）造 role="tool" 消息进下一轮。输入侧对称：函数裹成 Tool 时 `_parse_function` 推断 schema，原生函数调用开启后由 `format_as_litellm_function_call` 变成 litellm 定义、字段从签名删除（explain-07 §2）；关闭时工具清单进提示词、模型按 ToolCalls.description 的 JSON 形状回话（`dspy/adapters/types/tool.py:367-373`）。

## 5. 设计决策

- **Type 钩子是「能力协商」接口**：格式化（进提示词）、原生适配（能删字段就删）、流式与响应解析（出提示词）四件事各一个钩子，子类按需覆写——Reasoning 与 Citations 各自的 adapt 分支就是两份协商实例，基类默认全部安全退化。
- **provider 形状在门口归一**：ToolCalls 认 DSPy 形也认 OpenAI 形（function.name／function.arguments／call_id），归一逻辑集中一个模块函数——上层 react／adapter 不必感知方言差异。
- **str 仿真是兼容性投资**：Reasoning 十一个 dunder（含 `__getattr__` 转发）把升级（reasoning 字段从 str 变对象）对用户代码的破坏压到最低，连报错文案都在教迁移。
- **软依赖不硬绑**：Pillow（image）与 soundfile（audio）缺包时按需 ImportError 并在消息里说明用途（`dspy/adapters/types/image.py:168-169`、`dspy/adapters/types/audio.py:104-105`）。
- **已知毛边**：Citations.adapt_to_native_lm_feature 注解 `-> bool` 实返 signature（`dspy/adapters/types/citation.py:171`）；Image.format 的 lru_cache 挂在实例方法上，按 (self,url) 记忆——frozen 模型下安全但属微妙写法；split_message_content_for_custom_types 成死代码；execute 的栈帧回溯查找依赖调用位置，函数不在 caller 作用域就失败。

## 6. 新人提示

- 写自定义类型只需继承 dspy.Type 实现一个 format；要进原生特性就再覆写 adapt_to_native_lm_feature，要看它的触发时机读 `dspy/adapters/base.py:127-133`。
- 「Arg x is invalid」来自 jsonschema 校验（`dspy/adapters/types/tool.py:132-134`）——先核对 Tool 构造时推断出的 args schema（print(tool.args)），多数是函数没写类型注解被当成 Any 又被模型给了错形状。
- 异步工具误用同步调用是常见坑，报错信息已给出两条路（acall 或开 allow_tool_async_sync_conversion）；注意该开关默认关（`dspy/dsp/utils/settings.py:34`）。
- Image 传 URL 默认不下载（download=False 时原样传给 provider，`dspy/adapters/types/image.py:153-159`）——要按内容推断 MIME 或自签证书场景才需要 download／verify 参数。
- Citations／Document 要从 `dspy.experimental` 导入，不在常规门面里；用前确认模型支持（Anthropic 前缀才走原生删字段路径）。
- dspy.Code["java"] 每次下标都 create_model 新子类——放模块级常量别放循环里；入参带 ```围栏 会被自动剥掉，不用自己清洗。
