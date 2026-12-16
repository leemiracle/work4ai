# 04 · LLM 推理判定：provider_config 872 行 + inference 客户端

> 对象：provider_config.py（872 行）+ inference/ 6 文件。锚 2026-11 快照核实。

## 角色定位

这一层是全仓**统一模型访问面**：Tier 2 簇裁决、Tier 1 LLM 复核、Tier 3 判官全部经同一套 provider 解析与客户端。provider_config 钉版"支持哪些 provider、默认什么模型、凭据从哪来"——把易变的外部世界收敛成可测常量；inference/ 提供 LLMClient（直调与模板方法两种用法）、重试、类型化错误与 finding 复核器。目标：五家 public provider 一套代码路径，凭据永不落日志，结构化输出优雅降级。

## 内部结构（带行号）

**钉版五家** `_SUPPORTED_PROVIDERS = {openai, anthropic, nv_build, bedrock, openai-compatible}`（`src/skillevaluator/provider_config.py:95`），默认模型——CHAT_DEFAULT_OPENAI="gpt-6.1-sol"（src/skillevaluator/provider_config.py:49）、CHAT_DEFAULT_ANTHROPIC="claude-opus-5-5"（:50）、CHAT_DEFAULT_BEDROCK="us.anthropic.claude-opus-5-5"（:51）、CHAT_DEFAULT_NVIDIA="nvidia/nemotron-3-super-120b-a12b"（:52）、网关 long-ctx 变体（:55）；廉价档 CHAT_CHEAP_OPENAI="gpt-5.4-mini"（src/skillevaluator/provider_config.py:57）；分场景映射 CHAT_DEFAULT_MODELS（:59）/SKILLSPECTOR_DEFAULT_MODELS（:70）/GATEWAY_AGENT_DEFAULT_MODELS（:80）；嵌入默认（:88-90）。**能力矩阵**：`is_openai_reasoning_model`（src/skillevaluator/provider_config.py:142）、`is_gpt6_model`（src/skillevaluator/provider_config.py:147）支撑 reasoning effort 与温度策略（`_NO_CUSTOM_TEMPERATURE_MODEL_IDS`（:103）里 claude-mythos-preview 拒绝自定义温度）。**token 上限**：MAX_COMPLETION_TOKENS=16384（src/skillevaluator/provider_config.py:119）、REASONING_MAX_COMPLETION_TOKENS=32768（:120）；Anthropic 回退模型 claude-opus-4-8 + server-side-fallback beta（src/skillevaluator/provider_config.py:123-124）。**凭据**：Google ADC 生命周期常量（src/skillevaluator/provider_config.py:24-30，token 3600s+安全余量算法）与 ADC_DISCOVERY_ENV_VARS（:31）。

**inference/client.py**（759 行）：`LLMClient`（`src/skillevaluator/inference/client.py:343`）——`__init__`（src/skillevaluator/inference/client.py:376）存 provider/model/temperature/reasoning_effort；`_resolved_config`（src/skillevaluator/inference/client.py:449）惰性解析 ProviderConfig；`completions`（src/skillevaluator/inference/client.py:553）统一补全入口，内部按端点分派五家原生 SDK（端点判定 :98/:111）；**结构化输出按目标记忆化降级**——`SchemaTargetKey`（src/skillevaluator/inference/client.py:152）锁定 (provider, base_url, model)，`_call_with_schema_fallback`（src/skillevaluator/inference/client.py:286）在确认的 HTTP 400/422 schema 错误时降级 prompt-only JSON 并把 target 记入 `_SCHEMA_UNSUPPORTED_TARGETS`（后续跳过 schema 尝试）。**类型化错误**（`src/skillevaluator/inference/types.py:11`）：Empty（:15）/Refused（:19）/Truncated（:23，携带已产内容可抢救）；`_checked_content`（src/skillevaluator/inference/client.py:320）按 finish_reason（content_filter/refusal/length）分诊，`_extract_choice_content`（src/skillevaluator/inference/client.py:331）抽 OpenAI 形响应。**模板方法**：`process`（src/skillevaluator/inference/client.py:719）编排调用→`get_system_prompt`/`create_user_prompt`/`parse_response`/`get_fallback_response` 四钩子（docstring :350-360），子类如 FindingVerifier（`src/skillevaluator/inference/finding_verifier.py:30`，:186 verify 入口）只填钩子。

**retry.py**：`RetryConfig`（`src/skillevaluator/inference/retry.py:31`）、`parse_retry_after`（:44 尊重 Retry-After）、`calculate_full_jitter_delay`（:63 全抖动）、`resolve_retry_config`（:98 环境覆盖）、`retry_call_with_backoff`（:142）。**diagnostics.py** 的 `llm_failure_diagnostic`/`safe_llm_labels` 是 Tier 2/3 错误报告的统一脱敏口。

## 外部连接

- **上游**：Tier 2 的 llm_analyzer 与 finding_verifier、Tier 3 的 `eval_core/llm_judge.py`（判官三件套）。
- **model_catalog.py**：零依赖的认证模型目录发现，供 `models` 命令（`src/skillevaluator/cli.py:3144`）列出可用模型。
- **环境契约**：SKILL_EVAL_LLM_PROVIDER 与各 provider key；ADC 发现环境变量集（:31）。
- **OpenAI 兼容端点**：`_effective_openai_base_url`（`src/skillevaluator/inference/client.py:63`）允许自托管/网关端点，但 `_is_canonical_openai_base_url`（:69）判定决定走哪条请求构造路径。

## 数据流

以 Tier 2 簇裁决为例：IntraSkillValidator 构造 LLMClient→`_resolved_config`（src/skillevaluator/inference/client.py:449）读环境变量定 provider/key/base_url→`completions`（src/skillevaluator/inference/client.py:553）构造请求：token 上限（`_token_limit_kwargs`:117）、温度策略（:146）、schema（judge_response）→经 `_call_with_schema_fallback`（src/skillevaluator/inference/client.py:286）发出→SDK 抛错则 retry.py 判可重试性（429/5xx/超时重试，4xx schema 错降级记忆化）→响应经 `_checked_content`（src/skillevaluator/inference/client.py:320）类型化分诊→`extract_json_from_response`（src/skillevaluator/inference/client.py:678）健壮抽 JSON→模板方法 parse_response 交回业务 verdict。失败路径全走 diagnostics 脱敏，凭据与响应体不外泄。

## 设计决策

1. **钉版默认而非在线发现**：五家默认模型写死在常量（:49-57）——评测的可比性要求模型身份稳定，升级是显式变更（可 diff 可审）。
2. **schema 降级记忆化**：同 target 的第二次调用直接 prompt-only，省一次必败请求；降级只认 400/422 的 schema 特征（:241 `_is_schema_unsupported_error`），网络错误不背锅。
3. **截断错误携带内容**：LLMClientTruncatedError（types.py:23）带回已产出内容，判官可抢救半截 JSON。
4. **全抖动退避**：`calculate_full_jitter_delay`（:63）防多 worker 同步重试打崩 provider。
5. **Anthropic 细节本地化**：`_anthropic_max_tokens`（:132）处理各代 max_tokens 边界、拒答回退（:123）——各家怪癖集中一处，业务层无感。

## 新人提示

- 换 provider：设 SKILL_EVAL_LLM_PROVIDER 与 key；不确定模型名先跑 `skillevaluator models`；默认表在 :49-57。
- 调 LLMClient 优先用模板方法（继承+四钩子），别手写 completions 循环——重试/降级/脱敏都在 process（:719）里免费拿。
- 看到"Structured output schema unsupported…downgrading"警告不用慌：这是记忆化降级在工作，结果仍可信（prompt-only JSON + 健壮抽取）。
- 测试看 tests/inference/ 三件金样：降级/重试/判官契约。
- 禁止把异常对象直接 str 进日志——SDK 异常体可能含请求体与 key，一律走 safe_llm_labels/llm_failure_diagnostic。
