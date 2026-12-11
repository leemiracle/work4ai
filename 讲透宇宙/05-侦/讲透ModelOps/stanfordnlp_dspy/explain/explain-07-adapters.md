# explain-07 · 适配器：提示词格式化与输出解析（图谱层 7 直属件，9 文件）

## 1. 角色定位

适配器是 DSPy「Programming—not prompting」的实现侧：模块把签名与输入交给适配器，适配器负责「把结构化请求翻成提示词、模型输出解析回字段字典」。`dspy/adapters/base.py`（773 行）定义 Adapter 基类与完整的调用管线；`dspy/adapters/chat_adapter.py`（297 行）是默认实现，用 `[[ ## 字段名 ## ]]` 标记分段；`dspy/adapters/json_adapter.py`（309 行）在其上加结构化输出模式；`dspy/adapters/xml_adapter.py`（119 行）与 `dspy/adapters/baml_adapter.py`（270 行）是另两种格式；`dspy/adapters/two_step_adapter.py`（244 行）用第二个小模型抽取结构；`dspy/adapters/utils.py`（298 行）是格式化／解析的公共工具箱；`dspy/adapters/_legacy_type_markers.py`（145 行）私下兼容旧的 dspy.Type 标记序列化。`dspy/adapters/__init__.py` 的 `__all__` 15 项导出五个适配器名（Adapter／Chat／JSON／XML／TwoStep）与十个类型名（`dspy/adapters/__init__.py:9-24`）；BAMLAdapter 是唯一不进任何导出的适配器。

## 2. 内部结构

**Adapter 基类（dspy/adapters/base.py）**：`__init__` 四参（`dspy/adapters/base.py:51-57`），`native_response_types` 默认 `[Citations, Reasoning]` 两项（`dspy/adapters/base.py:30`）。`__init_subclass__` 自动给每个子类的 format／parse 挂 `with_callbacks`（`dspy/adapters/base.py:76-81`），所以 adapter_format／adapter_parse 两对钩子对所有适配器免费生效。调用管线 `__call__`（`dspy/adapters/base.py:314-347`）五步：`_call_preprocess` → format 造消息 → `_render_request` 组 LMRequest（`dspy/adapters/base.py:220-224`）→ `_call_lm`（内部用 `to_openai_chat_request` 转回旧 kwargs 再 `lm(messages=...)`，`dspy/adapters/base.py:254`、`dspy/adapters/base.py:236`）→ `_call_postprocess`。中间有个坦诚的往返：LM 输出先 `lm_response_from_legacy_outputs` 规范化（`dspy/adapters/base.py:312`），随即又 `legacy_outputs_from_lm_response` 转回旧形态喂 postprocess（`dspy/adapters/base.py:346`）——代码注释自认是过渡期保持行为不变的桥。

**预处理与后处理**：`_call_preprocess`（`dspy/adapters/base.py:83-135`）管原生功能调用——关闭时直接 pop 掉 tools／tool_choice／parallel_tool_calls 三键（`dspy/adapters/base.py:96-98`）；开启时输出字段要 ToolCalls 但输入没给工具则 ValueError（`dspy/adapters/base.py:103-108`）；`lm.supports_function_calling` 为真才把工具转成 litellm 函数定义并把两个字段从签名删掉（`dspy/adapters/base.py:110-121`）。`_call_postprocess`（`dspy/adapters/base.py:137-206`）：纯文本走 parse；tool_calls 场景 parse 失败容忍成空字典（`dspy/adapters/base.py:167-170`）；空响应抛 AdapterParseError（`dspy/adapters/base.py:172-177`）；被预处理删掉的字段 setdefault None 补齐（`dspy/adapters/base.py:180-181`），native 类型再走各自的 parse_lm_response（`dspy/adapters/base.py:191-199`）。

**format 家族与历史**：format 组装 system（字段描述＋结构＋任务三段拼接，`dspy/adapters/base.py:450-454`）→ demos → 对话历史 → 当前输入；`format_demos` 把示例分流成完整／不完整两组，不完整的必须同时含输入与输出字段才保留并加说明前缀（`dspy/adapters/base.py:557-573`）。签名字段探测三件：History 注解找历史字段（`dspy/adapters/base.py:603-607`）、Tool 或 list[Tool] 找工具输入（`dspy/adapters/base.py:609-617`）、ToolCalls 找工具输出（`dspy/adapters/base.py:619-623`）。`format_conversation_history` 在原生调用路径下把历史里的工具调用还原成 assistant tool_calls 消息加 role="tool" 回传消息（`dspy/adapters/base.py:680-692`），工具 id 与结果 id 对不上就丢弃结果（`dspy/adapters/base.py:673-677`）。兼容桥 `_chat_dict_to_lm_message` 遇到未知 content block 时塞进空 text part 的 metadata 原样保真（放行六种 block：text／image_url／input_audio／file／document／video，`dspy/adapters/base.py:294-299`）。

**ChatAdapter（dspy/adapters/chat_adapter.py）**：分段正则 `[[ ## (\w+) ## ]]`（`dspy/adapters/chat_adapter.py:21`）；结构说明带 `[[ ## completed ## ]]` 终止符（`dspy/adapters/chat_adapter.py:141`），assistant 示例与用户消息里的轻量格式提醒（`dspy/adapters/chat_adapter.py:172-201`）都围绕同一套标记。parse 按标记切段、重复标记首次胜出（`dspy/adapters/chat_adapter.py:235`），字段值铸型失败或键集合不齐都抛 AdapterParseError（`dspy/adapters/chat_adapter.py:239-251`）。招牌是**失败回退**：`__call__` 捕获一切异常后改用 JSONAdapter 重跑，除非异常是 LMError、自己已是 JSONAdapter、或显式关了开关（`dspy/adapters/chat_adapter.py:84-94`）。`format_finetune_data` 产出 OpenAI chat 微调格式（`dspy/adapters/chat_adapter.py:275-297`）。

**JSONAdapter（dspy/adapters/json_adapter.py）**：继承 ChatAdapter 但默认开启原生函数调用（`dspy/adapters/json_adapter.py:44-47`）。三级降级：`response_format` 不在 LM 支持参数表就直接走普通 chat 路径（`dspy/adapters/json_adapter.py:56-57`）；输出字段含开放式 dict、或没开原生调用却有 ToolCalls、或不支持 response schema，则退到 json_object 模式（`dspy/adapters/json_adapter.py:61-65`）；否则先试 pydantic 结构化输出，schema 构建抛非 LMError 异常再退 json_object（`dspy/adapters/json_adapter.py:79-92`）。`_get_structured_outputs_response_format` 递归强制 required 全列＋additionalProperties=False（`dspy/adapters/json_adapter.py:275-304`），并覆写 model_json_schema 返回预定稿 schema（`dspy/adapters/json_adapter.py:307`）。parse 用 json_repair，解析不出 dict 时用递归正则从文本里抠平衡花括号段（`dspy/adapters/json_adapter.py:171-175`）。注意它的 `format_finetune_data` 是 NotImplementedError（`dspy/adapters/json_adapter.py:224-228`）——微调数据格式只有 ChatAdapter 实现了。

**其余三个适配器**：XMLAdapter（`dspy/adapters/xml_adapter.py:11`）只换标记语法——字段包 `<name>` 标签（`dspy/adapters/xml_adapter.py:14-19`），parse 同样首次胜出＋键不齐抛错（`dspy/adapters/xml_adapter.py:90-103`）。BAMLAdapter 继承 JSONAdapter，把嵌套 pydantic 模型渲染成带 # 注释的简化 schema（`dspy/adapters/baml_adapter.py:89-160`），递归模型直接 ValueError 拒绝（`dspy/adapters/baml_adapter.py:103-104`）；它**不在任何 `__init__` 导出里**，须从 `dspy.adapters.baml_adapter` 模块直取。TwoStepAdapter 反着来：主模型用无结构标记的自然提示（`dspy/adapters/two_step_adapter.py:49-76`），parse 时现场造「text → 输出字段」的抽取签名、拿 extraction_model 配 ChatAdapter 抽结构（`dspy/adapters/two_step_adapter.py:95-101`、`dspy/adapters/two_step_adapter.py:235-238`）；构造时校验 extraction_model 必须 BaseLM（`dspy/adapters/two_step_adapter.py:45-47`），文件头 NOTE 直说第二步无法被优化器学习（`dspy/adapters/two_step_adapter.py:14-19`）。

**utils 与 legacy 兼容（dspy/adapters/utils.py）**：`translate_field_type` 按注解生成约束文案——bool／int／float／enum／Literal 各有专属句式，其余贴 JSON schema（`dspy/adapters/utils.py:93-118`）；`parse_value` 对字符串值先 json_repair 再 ast.literal_eval 双兜底（`dspy/adapters/utils.py:182-187`），Literal 容错剥引号与 `Literal[...]` 包装（`dspy/adapters/utils.py:163-171`），dspy.Type 校验失败时还会拿原始字符串再试一次（`dspy/adapters/utils.py:192-197`）；列表值格式化用 `«»` 书名号包裹、多行进 `«««` 块（`dspy/adapters/utils.py:262-276`）。`_legacy_type_markers.py` 把旧 `<<CUSTOM-TYPE-START-IDENTIFIER>>` 标记（定义在 `dspy/adapters/types/base_type.py:15-16`）展开成五种 content block（text／image_url／input_audio／file／document，`dspy/adapters/_legacy_type_markers.py:97-134`），双重编码有专门解法（`dspy/adapters/_legacy_type_markers.py:91-94`）。

## 3. 外部连接

- 默认适配器在 `dspy/predict/predict.py:253` 与 `dspy/predict/predict.py:267` 落地：`settings.adapter or ChatAdapter()`；settings 的 adapter 默认 None（`dspy/dsp/utils/settings.py:17`）。
- ChatAdapter 的文件级消费者（grep 实证）：predict.py、react.py、refine.py、dummies.py、gepa_utils.py、bootstrap_finetune.py、utils_finetune.py、streaming_listener.py、grpo.py（微调数据格式推断 isinstance，`dspy/clients/utils_finetune.py:59`）。
- `format_finetune_data` 的调用方恰两处：`dspy/teleprompt/grpo.py:490` 与 `dspy/teleprompt/bootstrap_finetune.py:207`。
- `dspy/adapters/utils.py` 的仓外导入者四个：simba_utils.py、rlm.py、refine.py、repl_types.py——RLM 的变量预览与 refine 的反馈格式都复用这里的字段格式化。
- 流式侧有适配器白名单：`dspy/streaming/streaming_listener.py:23` 的 `ADAPTER_SUPPORT_STREAMING = [ChatAdapter, XMLAdapter, JSONAdapter]`——TwoStepAdapter 与 BAMLAdapter 不支持流式。
- BAMLAdapter 仓内零消费者、双重 `__init__` 均不导出（grep 实证）；TwoStepAdapter 除 `dspy/adapters/__init__.py:4` 的导入与 `__all__` 之外，仓内只在 `dspy/__init__.py:9` 被门面再导出，没有别的使用方。
- 上下游：format 产出经 `dspy/adapters/base.py:254` 的 to_openai_chat_request 进 LM（见 explain-06）；`with_callbacks` 钩子体系来自 `dspy/utils/callback.py`（explain-03）；AdapterParseError 定义在 `dspy/utils/exceptions.py:224`。

## 4. 数据流

一次 Predict 调用的适配器全程（ChatAdapter 默认路径）：Predict 取 settings.adapter → `__call__(lm, lm_kwargs, signature, demos, inputs)` → 预处理扫签名：History 字段挪去 format_conversation_history、Tool 字段视 LM 能力转原生函数定义并删字段、Citations／Reasoning 字段挂原生特性 → format 拼 system 三段＋示例对＋历史＋当前输入，每段值都过 translate_field_type／format_field_value → 消息转 LMRequest → 旧 kwargs 调 LM（缓存与错误映射在 explain-06 层）→ 输出规范化又转回旧形态 → 后处理逐条 parse：按 `[[ ## ]]` 分段、parse_value 铸型、键集合校验，失败抛 AdapterParseError；ChatAdapter 捕获后自动换 JSONAdapter 重跑同一请求——解析失败多表现为「变慢一次」，LMError 则直抛。tool_calls 分支则在 postprocess 里由 `_provider_tool_call_to_tool_call_dict` 用 json_repair 还原参数（`dspy/adapters/base.py:734-748`）。

## 5. 设计决策

- **适配器分层是「可替换的提示词策略」**：基类管管线与原生特性谈判，子类只覆写格式三件套＋parse——XML／JSON／BAML／TwoStep 全是这套挂点的实例，加新格式不碰调用链。
- **失败降级链成对出现**：ChatAdapter 解析失败降 JSONAdapter；JSONAdapter 内部 schema 失败降 json_object——两层独立可关（use_json_adapter_fallback）。
- **规范化过渡期的诚实注释**：LMRequest／LMResponse 新类型已经进管线，但两头都靠 legacy 转换函数进出（`dspy/adapters/base.py:254`、`dspy/adapters/base.py:312`、`dspy/adapters/base.py:346`），TODO 注释明说等 BaseLM 收 LMRequest 后拆桥。
- **demos 完整性分层**：不完整示例不丢弃而是标注保留（`dspy/adapters/base.py:567-573`）——优化器中途的半成品示例也能提供格式示范。
- **已知毛边**：JSONAdapter 的 format_finetune_data 未实现（`dspy/adapters/json_adapter.py:228`）；TwoStepAdapter 的 acall 是自带管线、与基类 `__call__` 逻辑分叉（`dspy/adapters/two_step_adapter.py:114-176`），两处 tool_calls 处理代码有漂移风险；BAMLAdapter 无导出，文档可见度低。

## 6. 新人提示

- 换适配器用 `dspy.configure(adapter=dspy.JSONAdapter())`；想临时换用 `dspy.context(adapter=...)`——Predict 每次调用都读 settings，立即生效。
- 「输出总不合法」先看异常来自哪层：AdapterParseError 带 parsed_result（解析到一半的字段），是格式问题，ChatAdapter 会自动降级重试；LMError 是传输／配额问题，降级不会发生。
- 模型不支持 response_format 时 JSONAdapter 静默退回普通 chat 格式（`dspy/adapters/json_adapter.py:56-57`）——别以为配了 JSONAdapter 就一定走结构化输出，可用 `lm.supported_params` 先探。
- 用 Tool 字段记得 LM 要 `supports_function_calling` 为真，否则工具描述留在提示词里但不会变成原生函数调用（`dspy/adapters/base.py:110`）。
- 想看适配器实际发出的提示词：挂一个 BaseCallback 覆写 on_adapter_format_end（钩子由 `dspy/adapters/base.py:76-81` 自动生效），或直接 `dspy.inspect_history()`。
- 嵌套 pydantic 输出模型可试 BAMLAdapter（记得从模块路径导入），但递归模型会直接 ValueError；微调场景只有 ChatAdapter 能产训练数据，配错适配器直接 NotImplementedError。
