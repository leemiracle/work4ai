# 05 · Provider 抽象三件套：api/src/lib.rs + client.rs + providers/

## 角色定位

api crate（`rust/crates/api/`）是 claw-code 的模型供应商抽象层：把 Anthropic 原生协议与 OpenAI 兼容协议（OpenAI/xAI/DashScope/Ollama/OpenRouter）折叠成统一接口。三个层次——`src/lib.rs`（46 行）是 barrel+别名层；`src/client.rs`（265 行）是**分派门面**：`ProviderClient` 三变体枚举按模型路由构造客户端并转发调用；`src/providers/` 是双协议实现（anthropic.rs / openai_compat.rs / mod.rs 元数据 registry）。

注意 lib.rs:22 的别名魔术：`pub use providers::anthropic::{AnthropicClient, AnthropicClient as ApiClient, AuthSource};`——`api::ApiClient` 与 `api::AnthropicClient` 是**同一个类型**。读代码见到 `ApiClient` 必须先确认 import 来源：conversation.rs 的 ApiClient trait（循环侧）是另一个同名物，crate 名与 trait 名在此撞车。

## 内部结构

**lib.rs（46 行）**：7 个私有 mod（L1-7）+ 六组 re-export。关键组：providers 元数据族（L29-33：`detect_provider_kind`/`resolve_model_alias`/`max_tokens_for_model`）；openai_compat 翻译工具族（L23-28）；telemetry 再导出（L42-46）。lib.rs 文件节点在图谱上有 23 条邻接边——远高于多数文件，CLI 与 tools 都直接消费它。

**client.rs**：`ProviderClient` 枚举（client.rs:10-14）三变体 Anthropic/Xai/OpenAi，后两者同持 `OpenAiCompatClient`（同构不同名，保住 `provider_kind()` 语义，L59-65）。核心工厂 `from_model_with_anthropic_auth`（L21-56）四步：`resolve_model_alias` 展开别名 → `detect_provider_kind` 探测 → Anthropic 臂直接构造（可注入 auth）→ OpenAi 臂两特例：`OLLAMA_HOST` 存在走本地免鉴权（L37-41）；auth_env 是 `DASHSCOPE_API_KEY` 则切 DashScope 配置（L46-51）。`MessageStream`（L119-139）是双协议流枚举包装。文件后半（L154-265）回归测试：L217-246 记录 DashScope 路由 bug 修复史、L173-175 钉死别名表。

**providers/mod.rs**：trait `Provider`（mod.rs:18-30）极简——关联类型 `Stream` + 两个返回 `ProviderFuture`（L15）的方法。`ProviderKind`（L33）、`ProviderMetadata`（L40，auth_env/base_url_env/default_base_url 三元组）、`ProviderCapabilityReport`（L69-85，13 个 feature 维度）——能力矩阵让 CLI 对"该模型不支持流式 usage"给出精准提示。路由函数群：`resolve_model_alias`（L206）、`detect_provider_kind`（L362）、`max_tokens_for_model`（L613）。

**anthropic.rs**：`impl Provider for AnthropicClient`（anthropic.rs:795-811）是薄垫片——Box::pin 转发到固有方法。流引擎是 `MessageStream`（L813-825）：`next_event`（L833-858）经典循环——先吐 pending、流尽后 parser.finish、否则拉 chunk 喂 parser；`observe_event`（L860-879）旁路抓 usage、MessageStop 时写 prompt_cache（缓存闭环）。错误面 `expect_success`（L882-909）：解析 AnthropicErrorEnvelope、标记 retryable、读 Retry-After。

**openai_compat.rs**：`impl Provider for OpenAiCompatClient`（openai_compat.rs:417-433）同款薄垫片。它的 `MessageStream`（L435-443）多一个 `StreamState`：next_event 里 `state.ingest_chunk`（L468）把 chat.completions 增量**翻译**成 Anthropic 语义 StreamEvent——本 crate 核心戏法是"内部统一 Anthropic 事件模型，边缘做协议翻译"。防御细节：`deserialize_null_as_empty_vec`（L380-391，容忍某些供应商发 `"tool_calls": null`）；`jitter_for_base`（L396-415，splitmix64 做重试抖动）。

## 外部连接

- **rusty-claude-cli**：main.rs:12547 `AnthropicRuntimeClient::new` 是构造方——Anthropic 臂绕过统一工厂直连 `AnthropicClient::from_auth().with_base_url().with_prompt_cache()`（main.rs:12580-12582，为 mock 测试注入 ANTHROPIC_BASE_URL），非 Anthropic 臂才走 `from_model_with_anthropic_auth`（main.rs:12596）。
- **tools crate 消费链（任务书钦点）**：`tools/src/lib.rs:5234` 的 `stream_with_provider(client: &ProviderClient, …)` 调 `client.stream_message(message_request)`（client.rs:101-115 门面）→ 变体 match 进两协议的 `MessageStream::next_event`——统一事件循环跨双协议由此贯通。tools 版（L5243-5244）按 block index 索引 pending 工具，比 CLI 版（main.rs:12703 单 Option）更耐乱序块。
- **runtime crate**：providers/mod.rs:406 调 `runtime::ModelFamilyIdentity`（api↔runtime 互依赖的环）。
- **telemetry crate**：`SessionTracer` 等经 lib.rs:42-46 转手导出。
- **conversation.rs（runtime）**：其 `ApiClient` trait 是 agent 循环侧接口，CLI 的 `AnthropicRuntimeClient` 实现它并组合本 crate `ProviderClient`——两层"client"概念经此衔接。

## 数据流

**请求流**：`MessageRequest`（types.rs，经 lib.rs:35-40 导出）从 CLI 组装 → `ProviderClient::stream_message`（client.rs:101-115）→ 变体转发。Anthropic 侧直接发送；OpenAI 侧先 `translate_message` 转历史消息、`build_chat_completion_request` 组包、`check_request_body_size` 体检。

**响应流**：reqwest 字节流 → SSE 帧解析（anthropic 用 SseParser，openai 用 OpenAiSseParser+StreamState 翻译）→ 统一 `StreamEvent` 七变体（lib.rs:36-39）→ 上层聚合 AssistantEvent 序列。

**用量/缓存流**：`observe_event` 截获 usage → MessageStop 时 `prompt_cache.record_usage` → `take_last_prompt_cache_record`（client.rs:84-89）被 CLI 取走发 `PromptCacheEvent`。

**鉴权流**：`resolve_startup_auth_source`（lib.rs:11）探测 env key / saved OAuth token；`oauth_token_is_expired` 驱动静默刷新。

## 设计决策

- **内部统一 Anthropic 事件模型**：与其定义第三种中立事件，不如选一家协议当通用语、在 openai_compat 边缘翻译——省一个抽象层，代价是 Anthropic 独有语义（thinking signature）在 OpenAI 侧只能模拟或丢弃。
- **枚举分派而非 trait 对象**：`ProviderClient` 是 enum 而非 `dyn`——三变体封闭集合，match 穷尽性检查兜底。
- **同构双变体 Xai/OpenAi**：wire 协议相同仍分变体，保住 `provider_kind()` 诊断语义——能力矩阵按厂商而非按协议报告。
- **Provider trait 标 `#[allow(dead_code)]`**（mod.rs:14-17）：trait 当前少有泛型消费者，更多是"两个 impl 对称存在"的契约文档——诚实的技术债标记。
- **别名表单点维护**：`resolve_model_alias` 是唯一别名真相源，测试钉死映射（client.rs:173-175）——`--model opus` 在 CLI、config、status 三处展开一致。

## 新人提示

1. 分不清两层 ApiClient 时看泛型：`ConversationRuntime<A, E>` 的 A 是循环侧 trait；`ApiProviderClient`（main.rs:12536 别名）是本 crate 枚举。
2. 加新 OpenAI 兼容供应商：多数只需在 providers/mod.rs 的 metadata 表加行（auth_env/base_url），无需碰 openai_compat 逻辑；协议怪癖（如 null 数组）优先写防御性 serde helper（参照 L385）。
3. 本地测试不用真 API：设 `ANTHROPIC_BASE_URL` 指向 workspace 自带的 mock-anthropic-service crate（main.rs:12569-12572 注释即此意图）。
4. 调试流式问题先抓 request-id（anthropic.rs:787-793 双 header 兼容）——所有 ApiError 都带它。
5. `with_prompt_cache` 只对 Anthropic 变体生效（client.rs:68-73 静默忽略其他）——OpenAI 侧缓存统计永远是 None，别当 bug 报。
