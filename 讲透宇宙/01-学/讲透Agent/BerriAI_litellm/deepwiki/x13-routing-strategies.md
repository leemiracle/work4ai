<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Routing Strategies · fetched 2026-11-13 -->

# Routing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/caching/affinity_cache.py](litellm/caching/affinity_cache.py)
- [litellm/litellm_core_utils/attempt_settlement.py](litellm/litellm_core_utils/attempt_settlement.py)
- [litellm/litellm_core_utils/deployment_pricing.py](litellm/litellm_core_utils/deployment_pricing.py)
- [litellm/litellm_core_utils/get_litellm_params.py](litellm/litellm_core_utils/get_litellm_params.py)
- [litellm/litellm_core_utils/internal_call_metadata.py](litellm/litellm_core_utils/internal_call_metadata.py)
- [litellm/llms/cohere/embed/v1_transformation.py](litellm/llms/cohere/embed/v1_transformation.py)
- [litellm/proxy/hooks/model_max_budget_limiter.py](litellm/proxy/hooks/model_max_budget_limiter.py)
- [litellm/router_strategy/budget_limiter.py](litellm/router_strategy/budget_limiter.py)
- [litellm/router_strategy/complexity_router/README.md](litellm/router_strategy/complexity_router/README.md)
- [litellm/router_strategy/complexity_router/complexity_router.py](litellm/router_strategy/complexity_router/complexity_router.py)
- [litellm/router_strategy/complexity_router/config.py](litellm/router_strategy/complexity_router/config.py)
- [litellm/router_strategy/least_busy.py](litellm/router_strategy/least_busy.py)
- [litellm/router_strategy/lowest_cost.py](litellm/router_strategy/lowest_cost.py)
- [litellm/router_strategy/lowest_latency.py](litellm/router_strategy/lowest_latency.py)
- [litellm/router_strategy/lowest_tpm_rpm.py](litellm/router_strategy/lowest_tpm_rpm.py)
- [litellm/router_strategy/lowest_tpm_rpm_v2.py](litellm/router_strategy/lowest_tpm_rpm_v2.py)
- [litellm/router_strategy/tag_based_routing.py](litellm/router_strategy/tag_based_routing.py)
- [litellm/router_utils/pre_call_checks/io_token_rate_limit_check.py](litellm/router_utils/pre_call_checks/io_token_rate_limit_check.py)
- [litellm/router_utils/pre_call_checks/model_rate_limit_check.py](litellm/router_utils/pre_call_checks/model_rate_limit_check.py)
- [litellm/types/litellm_params.py](litellm/types/litellm_params.py)
- [tests/integration/sdk/test_caching_redis_sdk.py](tests/integration/sdk/test_caching_redis_sdk.py)
- [tests/integration/sdk/test_callback_logging_cache.py](tests/integration/sdk/test_callback_logging_cache.py)
- [tests/integration/sdk/test_dual_cache_redis.py](tests/integration/sdk/test_dual_cache_redis.py)
- [tests/integration/sdk/test_langfuse_redaction_sdk.py](tests/integration/sdk/test_langfuse_redaction_sdk.py)
- [tests/integration/sdk/test_redis_cluster_iam_auth.py](tests/integration/sdk/test_redis_cluster_iam_auth.py)
- [tests/integration/sdk/test_router_behavior_wire.py](tests/integration/sdk/test_router_behavior_wire.py)
- [tests/integration/sdk/test_router_budget_limiter_wire.py](tests/integration/sdk/test_router_budget_limiter_wire.py)
- [tests/integration/sdk/test_router_cooldown_fallback_sdk.py](tests/integration/sdk/test_router_cooldown_fallback_sdk.py)
- [tests/integration/sdk/test_router_lowest_latency_wire.py](tests/integration/sdk/test_router_lowest_latency_wire.py)
- [tests/unit/batch_completion/test_main.py](tests/unit/batch_completion/test_main.py)
- [tests/unit/proxy/hooks/test_model_max_budget_limiter.py](tests/unit/proxy/hooks/test_model_max_budget_limiter.py)
- [tests/unit/proxy/hooks/test_unit_test_max_model_budget_limiter.py](tests/unit/proxy/hooks/test_unit_test_max_model_budget_limiter.py)
- [tests/unit/router_strategy/test_budget_limiter.py](tests/unit/router_strategy/test_budget_limiter.py)
- [tests/unit/router_strategy/test_complexity_router.py](tests/unit/router_strategy/test_complexity_router.py)
- [tests/unit/router_strategy/test_least_busy.py](tests/unit/router_strategy/test_least_busy.py)
- [tests/unit/router_strategy/test_litellm_encoder.py](tests/unit/router_strategy/test_litellm_encoder.py)
- [tests/unit/router_strategy/test_lowest_latency.py](tests/unit/router_strategy/test_lowest_latency.py)
- [tests/unit/router_strategy/test_router_tag_regex_routing.py](tests/unit/router_strategy/test_router_tag_regex_routing.py)
- [tests/unit/router_strategy/test_router_tag_routing.py](tests/unit/router_strategy/test_router_tag_routing.py)
- [tests/unit/router_utils/pre_call_checks/test_session_id_affinity.py](tests/unit/router_utils/pre_call_checks/test_session_id_affinity.py)
- [tests/unit/test_router/core/test_endpoints.py](tests/unit/test_router/core/test_endpoints.py)
- [tests/unit/test_router/test_enforce_model_rate_limits.py](tests/unit/test_router/test_enforce_model_rate_limits.py)
- [tests/unit/test_router/test_io_token_rate_limits.py](tests/unit/test_router/test_io_token_rate_limits.py)
- [tests/unit/types/test_litellm_params.py](tests/unit/types/test_litellm_params.py)

</details>



## Purpose and Scope
This document details LiteLLM's routing strategies, which enable load balancing, performance optimization, and cost reduction across multiple LLM deployments. It covers configuration options, implementation details, underlying classes, and data flows for strategies including `simple-shuffle`, `least-busy`, `latency-based-routing`, `usage-based-routing-v2`, `complexity_router`, `cost-based-routing`, `tag-routing`, and provider budget filtering.

Sources: [litellm/router_strategy/least_busy.py:38-51](), [litellm/router_strategy/lowest_latency.py:34-40]()

---

## Core Routing Architecture & Request Flow

The routing layer acts as an abstraction bridge between high-level model requests (e.g., `model="gpt-4"`) and specific physical deployments registered in `Router(model_list=...)`.

### Request Flow to Code Entity Mapping

The following diagram maps high-level routing requests to the underlying code entities and strategy handlers in LiteLLM:

**Diagram: Routing Strategy Dispatch Flow**
```mermaid
graph TD
    User[""UserRequest""] --> Router_acompletion[""Router.acompletion()""]
    Router_acompletion --> Get_Deployments[""Router.get_available_deployments()""]
    
    subgraph "Routing Strategy Handlers"
        Get_Deployments --> SimpleShuffle[""simple-shuffle""]
        Get_Deployments --> LeastBusy[""LeastBusy.get_available_deployments()""]
        Get_Deployments --> LowestLatency[""LowestLatencyLoggingHandler""]
        Get_Deployments --> UsageBased[""LowestTPMLoggingHandler_v2""]
        Get_Deployments --> LowestCost[""LowestCostLoggingHandler""]
        Get_Deployments --> TagBased[""get_deployments_for_tag()""]
        Get_Deployments --> ComplexityRouter[""ComplexityRouter.async_pre_routing_hook()""]
    end

    SimpleShuffle --> Selected[""SelectedDeploymentID""]
    LeastBusy --> Selected
    LowestLatency --> Selected
    UsageBased --> Selected
    LowestCost --> Selected
    TagBased --> Selected
    ComplexityRouter --> Selected

    Selected --> Execute[""litellm.acompletion()""]
```
Sources: [litellm/router_strategy/least_busy.py:38-40](), [litellm/router_strategy/lowest_latency.py:29-30](), [litellm/router_strategy/lowest_tpm_rpm_v2.py:88-115](), [litellm/router_strategy/lowest_cost.py:47-51](), [litellm/router_strategy/complexity_router/complexity_router.py:126-127](), [litellm/router_strategy/tag_based_routing.py:147-152]()

---

## 1. Simple Shuffle (`simple-shuffle`)
The `simple-shuffle` strategy is the default and recommended approach for production environments due to its minimal latency overhead.

- **Behavior**: If `rpm` or `tpm` parameters are present in `litellm_params`, it performs a weighted random selection. Otherwise, it shuffles healthy deployments uniformly.
- **Validation**: Initialized via `router.routing_strategy_init()`. Passing an invalid strategy string raises an explicit `ValueError` pointing to `config.yaml` and SDK settings.

Sources: [litellm/router_strategy/least_busy.py:38-51]()

---

## 2. Least Busy (`least-busy`)
Routes requests to the specific deployment instance currently handling the lowest number of active parallel requests.

- **Implementation**: Utilizes a `DualCache` instance (typically Redis-backed) to record and track concurrent execution counters per deployment identifier.
- **Data Flow**: When a request begins execution, the counter is atomically incremented; upon completion or failure, it is decremented.
- **Key Function**: `LeastBusy.get_available_deployments()`.

Sources: [litellm/router_strategy/least_busy.py:38-110]()

---

## 3. Latency-Based Routing (`latency-based-routing`)
Prioritizes deployments exhibiting the fastest response times.

- **Data Flow**: Managed by `LowestLatencyLoggingHandler` [litellm/router_strategy/lowest_latency.py:69-77](), which records Time to First Token (TTFT) for streaming responses and total elapsed duration for non-streaming calls.
- **Moving Average**: Maintains a rolling window of latencies bounded by `max_latency_list_size` inside `router_cache` [litellm/router_strategy/lowest_latency.py:34-40]().
- **Calculations**: Uses helper utilities to normalize completion latency against token counts and drop invalid samples [litellm/router_strategy/lowest_latency.py:41-67]().

Sources: [litellm/router_strategy/lowest_latency.py:34-77]()

---

## 4. Usage-Based Routing (`usage-based-routing-v2`)
Selects deployments based on real-time consumption of rate limits (RPM and TPM).

- **Implementation**: Handled by `LowestTPMLoggingHandler_v2` [litellm/router_strategy/lowest_tpm_rpm_v2.py:88-115](), leveraging Redis atomic increment operations (`increment_cache`) across proxy worker instances.
- **Enforcement**: Methods `pre_call_check()` inspect current minute usage against limits, raising a `litellm.RateLimitError` (HTTP 429) if limits are breached [litellm/router_strategy/lowest_tpm_rpm_v2.py:116-176]().

Sources: [litellm/router_strategy/lowest_tpm_rpm_v2.py:88-176]()

---

## 5. Complexity Router & Auto-Router (`complexity_router`)
A rule-based or LLM-backed routing strategy that analyzes incoming prompt complexity across multiple scoring dimensions and dispatches requests to appropriate tier models.

### Architecture & Classification Flow

The Complexity Router classifies incoming requests by complexity and routes them to appropriate models. It can operate in several modes:

- **Heuristic**: Uses weighted scoring based on regex/keyword matching [litellm/router_strategy/complexity_router/README.md:16-27](). Local, fast (<1ms latency), and requires no external API calls [litellm/router_strategy/complexity_router/complexity_router.py:4-6]().
- **LLM Classifier**: Selects a tier using a configured LLM model [litellm/router_strategy/complexity_router/complexity_router.py:7-8]().
- **Capability Classifier**: Forecasts efficient-model success and applies a Switchyard-compatible threshold policy [litellm/router_strategy/complexity_router/complexity_router.py:8-10]().
- **Keyword Tier Rules**: Lexical or embedding-based rules evaluated before classification that force a tier outright when matched [litellm/router_strategy/complexity_router/complexity_router.py:10-12]().

**Diagram: Complexity Router Classification Logic**
```mermaid
graph TD
    Prompt[""UserPrompt""] --> Classifier[""ComplexityRouter.classify()""]
    Classifier --> KeywordRules[""KeywordTierRuleMatching""]
    KeywordRules -- Match --> ForcedTier[""ForcedTier""]
    KeywordRules -- No Match --> ClassificationMethod[""SelectClassificationMethod""]

    ClassificationMethod --> Heuristic[""HeuristicClassifier""]
    ClassificationMethod --> LLMClassifier[""LLMClassifier""]
    ClassificationMethod --> CapabilityClassifier[""CapabilityClassifier""]

    Heuristic --> Scoring[""DimensionScoring""]
    Scoring --> TokenCount[""TokenCountScore""]
    Scoring --> CodeMatch[""CodeKeywordsScore""]
    Scoring --> ReasoningMatch[""ReasoningMarkersScore""]

    TokenCount --> Aggregate[""AggregateWeightedScore""]
    CodeMatch --> Aggregate
    ReasoningMatch --> Aggregate
    
    Aggregate --> TierBoundaries[""CheckTierBoundaries""]
    TierBoundaries --> Tier[""DeterminedTier""]

    ForcedTier --> ModelMapping[""ComplexityRouterConfig.tiers""]
    Tier --> ModelMapping
    LLMClassifier --> ModelMapping
    CapabilityClassifier --> ModelMapping

    ModelMapping --> SelectedDeployment[""SelectedDeployment""]
```
Sources: [litellm/router_strategy/complexity_router/complexity_router.py:4-15](), [litellm/router_strategy/complexity_router/README.md:16-36](), [litellm/router_strategy/complexity_router/config.py:114-148]()

Sources: [litellm/router_strategy/complexity_router/complexity_router.py:4-15](), [litellm/router_strategy/complexity_router/README.md:16-36](), [litellm/router_strategy/complexity_router/config.py:114-148]()

---

## 6. Cost-Based Routing (`cost-based-routing`)
Routes incoming requests to the least expensive available deployment in the model group based on declared token prices.

- **Implementation**: The `LowestCostLoggingHandler` tracks token usage and expenditure [litellm/router_strategy/lowest_cost.py:47-56]().
- **Key Function**: `log_success_event()` tracks pricing metadata and updates cost distribution keys in the router cache [litellm/router_strategy/lowest_cost.py:55-125]().

Sources: [litellm/router_strategy/lowest_cost.py:24-125]()

---

## 7. Tag-Based Routing (`tag-routing`)
Filters available deployments based on request metadata tags and deployment tags.

- **Behavior**: When tag filtering is enabled, deployments are filtered to match the request's tag list [litellm/router_strategy/tag_based_routing.py:119-145]().
- **Syntax**: Supports `!tag` for exclusion and `&tag` for requirement.
- **Regex Headers**: Supports `tag_regex` matching against incoming request headers via `_is_valid_deployment_tag_regex` [litellm/router_strategy/tag_based_routing.py:96-117]().

Sources: [litellm/router_strategy/tag_based_routing.py:96-176]()

---

## 8. Provider and Deployment Budget Limiting (`budget-limiter`)
Acts as a filter over healthy deployments to exclude those exceeding defined financial budgets over specific time windows.

- **Implementation**: `RouterBudgetLimiting` tracks token and cost spend against per-deployment or per-provider configurations [litellm/router_strategy/budget_limiter.py:149-172]().
- **Data Flow**: Hooks into logging callbacks to accumulate spend asynchronously with Redis backing and automatic window resets [litellm/router_strategy/budget_limiter.py:149-183]().

Sources: [litellm/router_strategy/budget_limiter.py:72-183]()

---

## Strategy Summary Table

| Strategy | Code Identifier | Handler Class / Function | Primary Metric |
| :--- | :--- | :--- | :--- |
| **Simple Shuffle** | `simple-shuffle` | Internal Shuffle Logic | Weighted Random |
| **Least Busy** | `least-busy` | `LeastBusy` | Active Parallel Requests |
| **Latency Based** | `latency-based-routing` | `LowestLatencyLoggingHandler` [litellm/router_strategy/lowest_latency.py:69-77]() | TTFT / Response Time |
| **Usage Based** | `usage-based-routing-v2` | `LowestTPMLoggingHandler_v2` [litellm/router_strategy/lowest_tpm_rpm_v2.py:88-115]() | TPM / RPM Consumption |
| **Complexity Router**| `complexity_router` | `ComplexityRouter` [litellm/router_strategy/complexity_router/complexity_router.py:126-127]() | Prompt Heuristics / Tier |
| **Cost Based** | `cost-based-routing` | `LowestCostLoggingHandler` [litellm/router_strategy/lowest_cost.py:47-51]() | $/Token Pricing |
| **Tag Based** | `tag-routing` | `_match_deployment` [litellm/router_strategy/tag_based_routing.py:147-152]() | Metadata Tags |
| **Budget Limiter** | `budget-limiter` | `RouterBudgetLimiting` [litellm/router_strategy/budget_limiter.py:149-172]() | Max Budget Limits |

Sources: [litellm/router_strategy/lowest_latency.py:69-77](), [litellm/router_strategy/lowest_tpm_rpm_v2.py:88-115](), [litellm/router_strategy/complexity_router/complexity_router.py:126-127](), [litellm/router_strategy/lowest_cost.py:47-51](), [litellm/router_strategy/tag_based_routing.py:147-152](), [litellm/router_strategy/budget_limiter.py:149-172]()

---

### Strategy Name to Code Entity Mapping

**Diagram: Strategy Name to Code Class Association**
```mermaid
graph LR
    StrategyName[""RoutingStrategyConfig""] --> StrategyClass[""Strategy Implementation Class""]

    StrategyClass --> LS[""LowestLatencyLoggingHandler (lowest_latency.py)""]
    StrategyClass --> TP[""LowestTPMLoggingHandler_v2 (lowest_tpm_rpm_v2.py)""]
    StrategyClass --> CR[""ComplexityRouter (complexity_router.py)""]
    StrategyClass --> CS[""LowestCostLoggingHandler (lowest_cost.py)""]
    StrategyClass --> BL[""RouterBudgetLimiting (budget_limiter.py)""]
```
Sources: [litellm/router_strategy/lowest_latency.py:69-77](), [litellm/router_strategy/lowest_tpm_rpm_v2.py:88-115](), [litellm/router_strategy/complexity_router/complexity_router.py:126-127](), [litellm/router_strategy/lowest_cost.py:47-51](), [litellm/router_strategy/budget_limiter.py:149-172]()

---

