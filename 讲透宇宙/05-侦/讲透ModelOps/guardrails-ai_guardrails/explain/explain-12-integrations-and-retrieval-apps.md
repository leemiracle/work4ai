# explain-12 · 集成出口与检索应用：LangChain/LlamaIndex/Databricks/MLflow 与 Text2Sql

覆盖：`guardrails/integrations/`×10（databricks×2、langchain×4、llama_index×3、根 `__init__.py`）＋`guardrails/applications/`×3（`text2sql.py`、`text2sql.rail`、`__init__.py`）＋`guardrails/document_store.py`、`guardrails/embedding.py`、`guardrails/vectordb/`×3。对应图谱层 13-14（集成出口、检索基础设施与应用）。

## 1. 角色定位

两条线。**集成线**把 Guard 塞进别人的框架：LangChain 侧用 Runnable 适配器（`Guard.to_runnable` 的产物，`guardrails/guard.py:1070`）；LlamaIndex 侧用 ChatEngine/QueryEngine 包装器把 Guard 变成对话/查询引擎；Databricks 侧的 `MlFlowInstrumentor`（504 行，本组最大）把 OTel span 镜像成 MLflow trace。**检索线**是一套迷你 RAG 基建：`embedding.py`（OpenAI 向量）、`vectordb/`（FAISS 封装）、`document_store.py`（文档分页检索）——它们的主要消费者是 `applications/text2sql.py`（Guardrails 的招牌示例应用：自然语言→SQL→执行→自纠错）。

`integrations/__init__.py` 与 `integrations/langchain/__init__.py` 都是 0 字节空文件——集成模块一律全路径引用。

## 2. 内部结构

**langchain 三件**：`BaseRunnable(Runnable)`（`guardrails/integrations/langchain/base_runnable.py:10`）——`invoke`（`:13-20`）把输入交给 `_call_with_config(self._process_input, ...)`（`:19-20`，run_type 标 "parser"）；子类钩子 `_process_input`（`:23`）与 `_validate`（`:38`）；import 段可见 langchain_core 依赖（`:4-5`）。`GuardRunnable(BaseRunnable)`（`guardrails/integrations/langchain/guard_runnable.py:8`）持 Guard 实例（`__init__` `:11`）、`_validate`（`:15`）跑 `guard.parse`；`ValidatorRunnable`（`guardrails/integrations/langchain/validator_runnable.py:6`）持单个校验器（`:9`）、`_validate`（`:13`）独立跑校验。

**llama_index 两件**：`GuardrailsChatEngine(BaseChatEngine)`（`guardrails/integrations/llama_index/guardrails_chat_engine.py:23`）——属性 `guard`（`:38`）；**`engine_api`（`:41-47`）是桥**：取首条消息作 query、调底层引擎 chat（`:44`）、缓存响应后返回字符串——这个方法名正是 llm_providers 特判的绑定目标（`guardrails/llm_providers.py:536-537` 检测 `__name__ == "engine_api"`）；`chat`（`:49`）走 Guard 全链、`_create_chat_response`（`:77`）把 validated_output 装回 LlamaIndex 响应类型、`stream_chat`（`:109`）、`reset`（`:125`）、`chat_history`（`:130`）。`GuardrailsQueryEngine(BaseQueryEngine)`（`guardrails/integrations/llama_index/guardrails_query_engine.py:27`）同构：`guard`（`:43`）、`engine_api`（`:46`）、`_query`（`:52`）、`_update_response_metadata`（`:106`）。`llama_index/__init__.py` 再导出两名（`guardrails/integrations/llama_index/__init__.py:1-8`）。

**databricks 一件**：`MlFlowInstrumentor`（`guardrails/integrations/databricks/ml_flow_instrumentor.py:48`）——入口 `instrument`（`:56`）后按执行链逐层 monkey-patch：`_instrument_guard`（`:111`）与 `_instrument_async_guard`（`:151`）、runner 四变体（step `:206`、stream_step `:228`、async_step `:266`、async_stream_step `:291`）、call 双版（`:332`、`:354`）、validator 双版（`_instrument_validator_validate` `:379`、`_instrument_validator_async_validate` `:445`）。

**embedding.py（220 行）**：抽象 `EmbeddingBase`（`guardrails/embedding.py:9`）——`embed`（`:31`）、`embed_query`（`:36`）、长文本安全 `_len_safe_get_embedding`（`:40`）配静态工具 `_chunked_tokens`（`:82`）与 `_batched`（`:95`）、`output_dim` 抽象属性（`:108`）。实现 `OpenAIEmbedding(EmbeddingBase)`（`:113`）——`_get_embedding`（`:138-146`）**每次新建 OpenAIClientV1**（`:139`）；`output_dim`（`:149-163`）**按模型名硬编码维度**（`:152` 给 ada-002 返回 1536）；文件末尾 `ManifestEmbedding.output_dim`（`:215-218`）同款硬编码。

**vectordb 三件**：`VectorDBBase(ABC)`（`guardrails/vectordb/base.py:8`）——构造收 embedder（`:11`）；写侧 `add_vectors`（`:22`）/`add_texts`（`:72`）；检索四入口 `similarity_search_vector`（`:33`）、`similarity_search_vector_with_threshold`（`:43`）、`similarity_search`（`:55`，文本进向量出）、`similarity_search_with_threshold`（`:66`）；持久化 `save`（`:83`）/`load`（`:88`）；`last_index` property（`:93`）；文件头 TODO「Parameterize the init with the distance algorithm」（`:7`）。`Faiss`（`guardrails/vectordb/faiss.py:19`）唯一实现：两工厂 `new_flat_l2_index`（`:32`）与 `new_flat_ip_index`（`:42`）；`load`（`:63`）/`save`（`:70`）；`similarity_search_vector`（`:74`）与 `add_vectors`（`:99`）各挂一个 FIXME（`:77`、`:102`，外加 `:88` 共三处——都是「先搜后加/维度漂移」类的未解边角）；`last_index`（`:106`）。`vectordb/__init__.py` 四行再导出（`guardrails/vectordb/__init__.py:1-4`）。

**document_store.py（266 行）**：数据类 `Document`（`:18`）与 `Page`（`:37`）；抽象 `DocumentStoreBase`（`:48`）——`add_document`（`:58`）、`search`（`:70`）、`add_text`/`add_texts`（`:83`/`:95`）、`flush`（`:109`）；真实现 `RealEphemeralDocumentStore` **嵌在 try/except 块里**（`:118` 起——faiss 导入失败时整个类不定义）；`search`（`:161-164`）、`search_with_threshold`（`:166`）、`flush`（`:175`）；行内 `EphemeralDocumentStore = RealEphemeralDocumentStore` 别名（`:235`）＋`FallbackEphemeralDocumentStore`（`:240`，无 faiss 时的空实现）与第二别名（`:263`）。

**applications/text2sql.py（219 行）＋text2sql.rail（37 行）**：`REASK_PROMPT`（`guardrails/applications/text2sql.py:15-38`）是自纠错的提示模板；`example_formatter`（`:46`）；主类 `Text2Sql`（`:61`）——`_init_guard`（`:124`）经 `Guard.for_rail_string`（`:152`）装 rail；`_create_docstore_with_examples`（`:157`）建检索库（`:170` 用 `Faiss.new_flat_l2_index`）；`__call__`（`:183`）主流程，**async 输入直接拒绝**（`:195-197`）。rail 文件（`guardrails/applications/text2sql.rail:1` 的 `<rail>` 根）只声明一个字段挂 bug-free-sql 校验器（`:6-8`）。

## 3. 外部连接

- **LangChain 出入口**：`Guard.to_runnable`（`guardrails/guard.py:1070-1074`）返回 GuardRunnable；`Validator.to_runnable`（`guardrails/validator_base.py:502`）返回 ValidatorRunnable；类型层 `InputType` 依赖 langchain_core 的 BaseMessage（`guardrails/classes/input_type.py:3`）。
- **LlamaIndex 出入口**：engine_api（两个引擎各有，`guardrails/integrations/llama_index/guardrails_chat_engine.py:41`）被 `get_llm_ask` 特判（`guardrails/llm_providers.py:531-539`）包成 ArbitraryCallable——「任意 LlamaIndex 引擎当 llm_api 传」魔法的实现点。
- **MLflow 出入口**：instrumentor 包装的方法就是 explain-11 的四级 span 树同一批函数——OTel 与 MLflow 双轨同源。
- **检索线内部**：Text2Sql 串起 embedding→Faiss→DocumentStore（`text2sql.py:157` 建 store、`:170` 建 index）；SQL 执行走 `create_sql_driver`（`guardrails/utils/sql_utils.py:119`）。
- **OpenAI 依赖**：embedding 是本仓对 openai 客户端的直接消费点（`guardrails/utils/openai_utils/v1.py:11` 的 OpenAIClientV1）。
- **faiss 可选依赖**：document_store 的 try/except 嵌套类（`guardrails/document_store.py:118`）与 Fallback 实现（`:240`）共同保证无 faiss 也能 import。

## 4. 数据流

Text2Sql 一次完整流程：构造 `Text2Sql(db_connection, examples)` → `_create_docstore_with_examples`（`text2sql.py:157`）：示例问题经 OpenAIEmbedding.embed（`guardrails/embedding.py:31`）向量化 → `Faiss.new_flat_l2_index`（`:170`）建欧氏距离索引 → DocumentStore 持有。调用 `text2sql("哪些客户在三月下单")` → `__call__`（`:183`）：docstore.search 取相似示例（`guardrails/document_store.py:161`）→ Guard.for_rail_string（`:152`）装的 rail＋few-shot 示例拼提示 → LLM 出 SQL → rail 的校验器（`text2sql.rail:6-8`）判合法性 → 失败则 REASK_PROMPT（`:15-38`）带着错误信息重问 → 通过后 SQLDriver 执行（`guardrails/utils/sql_utils.py:119`）→ 结果装 Pandas DataFrame 返回。

LangChain 一次：`chain = prompt | guard.to_runnable()` → 上游产出喂 `GuardRunnable.invoke`（`base_runnable.py:13`）→ `_process_input` → `_validate`（`guard_runnable.py:15`）跑 `guard.parse`（离线校验，不调 LLM）→ 结构原样向下传。

LlamaIndex 一次：`GuardrailsChatEngine.from_engine(engine)` → `chat(query)`（`guardrails/integrations/llama_index/guardrails_chat_engine.py:49`）→ Guard 的 llm_api 被设为绑定方法 engine_api（`:41`）→ `get_llm_ask` 特判识别（`guardrails/llm_providers.py:536`）→ 每次调用进 `engine_api` 委派底层引擎（`:44`）→ 输出过 Guard 校验 → `_create_chat_response`（`:77`）装回 AGENT_CHAT_RESPONSE_TYPE。

## 5. 设计决策

- **集成适配层极薄**（langchain 三件合计 86 行）：只做接口翻译不做逻辑——推断：Guard 的复杂度应留在核心，适配层越薄越不容易跟随宿主框架的破坏性变更。
- **engine_api 约定优于显式注册**（`guardrails/integrations/llama_index/guardrails_chat_engine.py:41`）：靠方法名被 get_llm_ask 特判识别——零配置但也是隐式契约：改名即断，且 IDE 无从发现（字符串比对 `__name__`）。
- **monkey-patch 式 MLflow 集成**（ml_flow_instrumentor 逐层包装）：不侵入核心代码即可全链路镜像——代价是 patch 顺序与核心版本强耦合，guardrails 升级后 instrumentor 要跟着改。
- **faiss 三重防御**（try 嵌套类＋Fallback＋双别名，document_store `:118/:235/:240/:263`）：可选依赖的 import 容错做到极端——但嵌套类定义让静态分析与调试都变难，是可读性换健壮性的重注。
- **output_dim 按模型名硬编码**（`embedding.py:152`）：不调 API 就知道维度——省一次探测调用；代价是新增模型必须改代码，硬编码表之外全部走 else 分支。
- **Text2Sql 拒绝 async**（`text2sql.py:195-197`）：示例应用的明确边界——只演示同步路径，不为异步分心。
- **_vectordb/base 的 TODO**（`guardrails/vectordb/base.py:7` 距离算法未参数化）：Faiss 两工厂（欧氏/内积）事实上绕过了抽象——基类接口与实现的演进不同步。

## 6. 新人提示

- LangChain 链里 Guard 只校验不生成（`guard_runnable.py:15` 走 parse）——想让 Guard 主导生成要在链里用 `guard(llm_api=...)` 而非 to_runnable。
- LlamaIndex 引擎不生效：确认用的是 `engine_api` 那条路（`guardrails/integrations/llama_index/guardrails_chat_engine.py:41`）——自己写引擎类时方法名必须一字不差，特判是字符串比对（`guardrails/llm_providers.py:537`）。
- MLflow 看不到 trace：先 `instrument()` 再建 Guard（`ml_flow_instrumentor.py:56`），顺序反了 patch 不上已实例化的对象。
- 换 embedding 模型：除了构造参数还要动 `output_dim`（`guardrails/embedding.py:149`）——硬编码表没你的模型名时会走错维度。
- faiss 的三处 FIXME（`guardrails/vectordb/faiss.py:77/:88/:102`）：先搜后加的语义边界——同轮 add 完立即 search 的结果是否包含新向量，读注释再写依赖此行为的代码。
- `EphemeralDocumentStore` 与 `FallbackEphemeralDocumentStore` 同名导出（`document_store.py:235/:263` 两条别名链）：无 faiss 环境拿到的是 Fallback 空实现——search 永远空列表不是 bug 是降级。
- Text2Sql 的 rail（`text2sql.rail:6-8`）只有 bug-free-sql 一个校验器：换数据库方言时这行要跟着 dialect 改。
- 集成包的两个空 `__init__.py`（`integrations/__init__.py`、`integrations/langchain/__init__.py`）：import 必须写到具体模块名。
- 向量检索慢：`OpenAIEmbedding._get_embedding` 每次新建客户端（`embedding.py:139`）——高频场景自己持一个实例复用 embed_query。
