# explain-09 · Utils 工具箱：解析、提示拼装、SQL 与 OpenAI 适配

覆盖：`guardrails/decorators/experimental.py`＋`guardrails/utils/` 其余 20 件＋`guardrails/utils/openai_utils/`×3。（`validator_utils`/`on_fail`/`args`/`kwargs`/`polyfills` 五件见 explain-02。）对应图谱层 3（基础类型与轻量助手）的工具半边。

## 1. 角色定位

utils 是全仓的零依赖工具层——除了 parsing_utils（432 行，LLM 输出解析的真正算法所在地）与 hub_telemetry_utils（Hub 遥测单例），其余每件都在 200 行以内，被 guard/run/schema/classes 各层随手引用。三件有独立故事：`parsing_utils` 承担「LLM 吐的脏文本怎么变成合法结构」这一框架核心难题（代码块剥离、JSON 片段拼装、类型矫正）；`sql_utils` 的双驱动（sqlite/SQLAlchemy）服务 Text2Sql 应用；`openai_utils` 是历史遗留的 OpenAI 客户端薄封装（embedding 与 token 计数）。`decorators/experimental.py` 是唯一的装饰器——用 logger.warn 标记实验特性。

## 2. 内部结构

**parsing_utils.py（432 行，utils 之王）**：`extract_json_from_ouput`（`guardrails/utils/parsing_utils.py:75`——**函数名拼写错误**，ouput 少了 t）与 `has_code_block`（`:15`）、`get_code_block`（`:46`）组成代码块三件——从 ```json 围栏里剥正文；流式场景的片段拼装三件 `is_valid_fragment`（`:116`）、`parse_fragment`（`:141`）、`parse_json_llm_output`（`:177`）；出口 `parse_llm_output`（`:220`）按 OutputTypes 分派到 `parse_string_llm_output`（`:214`）或 JSON 路径；清洗三件 `prune_extra_keys`（`:226`）、`coerce`（`:266`）、`try_json_parse`（`:274`）；类型矫正家族 `coerce_to_type`（`:281`）、`coerce_property`（`:317`）、`coerce_types`（`:426`）——把字符串化的数字/布尔按 schema 掰回正确类型。

**prompt_utils.py（67 行）**：`prompt_uses_xml`（`guardrails/utils/prompt_utils.py:13`）探测提示里的 XML；`prompt_content_for_string_schema`（`:20`）为 string 输出渲染 XML 约束；总入口 `prompt_content_for_schema`（`:44-52`）——string 型走 XML 渲染，其余直接 `json.dumps(output_schema)`（`:52`）；`messages_to_prompt_string`（`:55`）把消息压成单串（非 chat 引擎用）。

**docs_utils.py（178 行）**：`TextSplitter`（`guardrails/utils/docs_utils.py:41`）＋`sentence_split`（`:90`）、`read_pdf`（`:111`）、`get_chunks_from_text`（`:127`）——RAG 场景的文档切块（validator 挂知识库时用）；`messages_to_prompt_string`（`:24`）是 prompt_utils 同名函数的重复定义。

**misc.py（141 行）**：`generate_test_artifacts`（`guardrails/utils/misc.py:13`，docstring 自述仅供人工核对后生成集成测试资产）与 `generate_random_schemas`（`:81`）——测试基建而非运行时路径。

**casting/regex/xml/templating/serialization 五小件**：`casting_utils` 四函数（`guardrails/utils/casting_utils.py:5`/`:13`/`:21`/`:29`，to_int/to_float/to_string/to_bool）；`regex_utils` 的 `split_on`（`guardrails/utils/regex_utils.py:12`）；`xml_utils` 两函数（`cast_xml_to_string` `:5`、`xml_to_string` `:17`——lxml 的 memoryview 归一）；`templating_utils` 的 `get_template_variables`（`guardrails/utils/templating_utils.py:6`）；`serialization_utils` 对仗三件（`to_dict` `:12`、`serialize` `:29`、`deserialize` `:40`）。

**safe_get.py（32 行）**：`safe_get`（`guardrails/utils/safe_get.py:24`）与 `safe_get_with_brackets`（`:5`）——路径取值不抛错返回 None，pydantic_schema 与 validation_outcome 都靠它。

**sql_utils.py（124 行）**：抽象 `SQLDriver`（`guardrails/utils/sql_utils.py:14`）＋`SimpleSqlDriver`（`:27`，sqlite3 直连）＋`SqlAlchemyDriver`（`:45`）＋工厂 `create_sql_driver`（`:119`）——Text2Sql 的执行后端。

**structured_data_utils.py（74 行）**：`schema_to_tool`（`guardrails/utils/structured_data_utils.py:7`）、`json_function_calling_tool`（`:53`，Guard.json_function_calling_tool 的真身实现）、`output_format_json_schema`（`:62`）；`set_additional_properties_false_iteratively`（`:21`）递归把 schema 的 additionalProperties 关死。

**hub_telemetry_utils.py（146 行）**：`HubTelemetry`（`guardrails/utils/hub_telemetry_utils.py:21`）单例（docstring `:22`，类字段组 `:24-33`，`__new__` `:35`）——Guardrails Hub 的 OTel tracer 初始化器，Runner 构造期取用并按 disable_tracer 反置（`guardrails/run/runner.py:138-140`）。

**openai_utils×3**：`OpenAIClientV1`（`guardrails/utils/openai_utils/v1.py:11`）——`__init__`（`:12-26`）从参数或 `OPENAI_API_KEY` 环境变量取 key（`:19-21`）、构造 openai.Client（`:23-26`）；`create_embedding`（`:28`）等方法是 embedding 通道的调用点（embedding.py 每次 new 一个新实例，`guardrails/embedding.py:139`）。`streaming_utils` 的 `num_tokens_from_string`（`guardrails/utils/openai_utils/streaming_utils.py:7`）与 `num_tokens_from_messages`（`:27`）用 tiktoken 数 token。`__init__.py` 六行再导出（`guardrails/utils/openai_utils/__init__.py:1` 起）。

**零散四件**：`api_utils`（`try_to_json` `:5`、`extract_serializeable_metadata` `:15`）；`exception_utils` 九行只有 `UserFacingException`（`guardrails/utils/exception_utils.py:1`）；`constants.py` 的 `substitute_constants`（`guardrails/utils/constants.py:12`，`${gr.xxx}` 替换的实现）；`telemetry_utils` 是纯 shim——头部注释明说「docs 引用了这些名字所以必须保持可导入」（`guardrails/utils/telemetry_utils.py:1`），再导出 default_otel_collector_tracer 与 default_otlp_tracer（`:2-7`）。

**tokenization_utils.py（204 行）**：`split_sentences`（`guardrails/utils/tokenization_utils.py:200`，魔法分隔符 `"abcdsentenceseperatordcba"`——**seperatоr 也是拼写错误**但作为正则哨兵串反而安全）、`postproc_splits`（`:19`）、`replace_til_no_change`（`:10`）——validator_base 的分句工具（`guardrails/validator_base.py:47` 起消费）。

**decorators/experimental.py（15 行）**：`experimental`（`guardrails/decorators/experimental.py:5`）——functools.wraps 包一层，调用时 `logger.warn` 提示实验性质（`:10-12`）；消费者如 `Guard.json_function_calling_tool`（`guardrails/guard.py:1080`）。

## 3. 外部连接

- **parsing_utils 的上下游**：Runner.parse 是唯一大用户（`guardrails/run/runner.py:436-441` 调 parse_llm_output/prune_extra_keys/coerce_types）；StreamRunner 的片段流经 parse_fragment（`:141`）拼装。
- **prompt_utils ↔ Runner**：`prompt_content_for_schema`（`guardrails/utils/prompt_utils.py:44`）在 Runner 构造期被调（`guardrails/run/runner.py:106`）；`messages_to_prompt_string` 被 llm_providers 导入（`guardrails/llm_providers.py:33`）。
- **sql_utils ↔ applications**：`Text2Sql._create_docstore_with_examples`（`guardrails/applications/text2sql.py:157`）经 `create_sql_driver`（`guardrails/utils/sql_utils.py:119`）接数据库。
- **openai_utils ↔ embedding**：`guardrails/embedding.py` 的 `_get_embedding`（`:138-146`）每次新建 OpenAIClientV1（`guardrails/utils/openai_utils/v1.py:11`）——embedding 功能对 openai 的唯一依赖点。
- **docs_utils ↔ Hub 校验器**：知识库类校验器（如 chunked retrieval）依赖 TextSplitter 切块；本仓内主要是预留接口。
- **UserFacingException 消费链**：定义于 `guardrails/utils/exception_utils.py:1`，errors 包再导出（`guardrails/errors/__init__.py:11`），runner 侧解包（import `guardrails/run/runner.py:25`）。
- **tokenization ↔ validator_base**：分句三函数被 validator_base 的 split_sentence_* 系列包装（`guardrails/validator_base.py:39-87`）。

## 4. 数据流

一次 JSON 解析：Runner.parse 拿到 LLM 原文 → `parse_llm_output`（`guardrails/utils/parsing_utils.py:220`）→ JSON 型走 `extract_json_from_ouput`（`:75`）：先 `has_code_block`（`:15`）探测围栏，是则 `get_code_block`（`:46`）剥出正文，否则全文尝试 → `parse_json_llm_output`（`:177`）→ 失败产出 NonParseableReAsk 语义的错误 → 成功则回 Runner 侧 `prune_extra_keys`（`:226`）剪多余键 → `coerce_types`（`:426`）沿 schema 树逐属性 `coerce_property`（`:317`）→ `coerce_to_type`（`:281`）把 "123" 变 123。

流式片段路径：chunk 累积 → `parse_fragment`（`:141`）判断是否已有完整 JSON 前缀（`is_valid_fragment` `:116` 验证括号配平）→ 流末整体仍走完整路径。

提示侧一次：Runner 构造 → `prompt_content_for_schema`（`guardrails/utils/prompt_utils.py:44`）产出字符串版 schema → Prompt 对象持有 → format 时 `substitute_constants`（`guardrails/utils/constants.py:12`）把 `${gr.xxx}` 换成 constants.xml 常量。

## 5. 设计决策

- **解析宽容主义**（parsing_utils 全文件）：围栏剥离、片段拼装、类型矫正层层兜底——LLM 输出的不可靠性被隔离在这一层，上层拿到的是干净结构；代价是 432 行密集分支，改任何一处都要跑全量 parse 测试。
- **拼写错误进了公共 API**（`extract_json_from_ouput` `:75`）：重命名会破坏下游——文档与调用方只能将错就错，回执钉版。
- **哨兵串做分句**（`guardrails/utils/tokenization_utils.py:200` 的 "abcdsentenceseperatordcba"）：不用 NLP 分句库，正则+哨兵零依赖；拼写错误反而降低了正文撞串概率——歪打正着的工程直觉。
- **telemetry_utils 明知死码仍保留**（`:1` 注释）：文档引用了符号名就保持可导入——公开 API 的稳定性承诺压过代码洁癖。
- **OpenAIClientV1 每用新建**（`guardrails/embedding.py:139`）：不做连接池/单例——推断：embedding 属低频路径，简单性优先；高频场景用户应自带客户端。
- **sql_utils 双驱动归一**（`create_sql_driver` `:119`）：sqlite 与 SQLAlchemy 共享 SQLDriver 抽象（`:14`）——Text2Sql 应用不绑定具体数据库栈。
- **experimental 装饰器只 warn 不挡**（`guardrails/decorators/experimental.py:10-13`）：实验特性照常执行——标记语义而非门禁语义，用户自己决定取舍。

## 6. 新人提示

- 调「JSON 解析失败」：入口 `parse_llm_output`（`guardrails/utils/parsing_utils.py:220`），九成问题在 `extract_json_from_ouput`（`:75`）没剥对围栏——先看原始输出有没有嵌套 ``` 或前置废话。
- 改类型矫正行为：读 `coerce_to_type`（`:281`）的分派表再动 `coerce_property`（`:317`）；日期/时间类型的矫正分支最多坑。
- 搜索本函数时记得拼写：`extract_json_from_ouput`（不是 output）——grep "ouput" 能找到它。
- prompt 里想强制 JSON 输出：常量挂法是 `${gr.json_suffix_prompt}`（`guardrails/constants.xml:4`），替换逻辑在 `guardrails/utils/constants.py:12`。
- 用 Text2Sql：数据库连接交给 `create_sql_driver`（`guardrails/utils/sql_utils.py:119`），dialect 参数决定走 Simple 还是 SQLAlchemy 驱动。
- `safe_get`（`guardrails/utils/safe_get.py:24`）链式取值遇 None 短路返回 None——但区分不了「键不存在」与「值就是 None」，需要严格判据时用 try/except KeyError。
- OpenAIClientV1 不读 guardrailsrc 的 token（只认参数或 OPENAI_API_KEY 环境变量，`guardrails/utils/openai_utils/v1.py:19-20`）——服务器 token 与 OpenAI key 是两套凭据体系。
- 标记自家函数实验性：`@experimental`（`guardrails/decorators/experimental.py:5`）每次调用打 warn 日志，别用在热路径。
