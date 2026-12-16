<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 9 Secret and Gateway Management · fetched 2026-11-13 -->

# Secret and Gateway Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/update_model_catalog.py](dev/update_model_catalog.py)
- [docs/api_reference/source/rest-api.rst](docs/api_reference/source/rest-api.rst)
- [docs/docs/genai/governance/ai-gateway/endpoints/model-providers.mdx](docs/docs/genai/governance/ai-gateway/endpoints/model-providers.mdx)
- [mlflow/gateway/budget.py](mlflow/gateway/budget.py)
- [mlflow/gateway/budget_tracker/__init__.py](mlflow/gateway/budget_tracker/__init__.py)
- [mlflow/gateway/budget_tracker/in_memory.py](mlflow/gateway/budget_tracker/in_memory.py)
- [mlflow/gateway/budget_tracker/redis.py](mlflow/gateway/budget_tracker/redis.py)
- [mlflow/gateway/config.py](mlflow/gateway/config.py)
- [mlflow/gateway/provider_registry.py](mlflow/gateway/provider_registry.py)
- [mlflow/gateway/tracing_utils.py](mlflow/gateway/tracing_utils.py)
- [mlflow/genai/discovery/job.py](mlflow/genai/discovery/job.py)
- [mlflow/java/client/src/main/java/org/mlflow/api/proto/Service.java](mlflow/java/client/src/main/java/org/mlflow/api/proto/Service.java)
- [mlflow/protos/service.proto](mlflow/protos/service.proto)
- [mlflow/protos/service_pb2.py](mlflow/protos/service_pb2.py)
- [mlflow/protos/service_pb2.pyi](mlflow/protos/service_pb2.pyi)
- [mlflow/server/gateway_api.py](mlflow/server/gateway_api.py)
- [mlflow/server/handlers.py](mlflow/server/handlers.py)
- [mlflow/store/tracking/__init__.py](mlflow/store/tracking/__init__.py)
- [mlflow/store/tracking/abstract_store.py](mlflow/store/tracking/abstract_store.py)
- [mlflow/store/tracking/gateway/abstract_mixin.py](mlflow/store/tracking/gateway/abstract_mixin.py)
- [mlflow/store/tracking/gateway/config_resolver.py](mlflow/store/tracking/gateway/config_resolver.py)
- [mlflow/store/tracking/gateway/entities.py](mlflow/store/tracking/gateway/entities.py)
- [mlflow/store/tracking/gateway/rest_mixin.py](mlflow/store/tracking/gateway/rest_mixin.py)
- [mlflow/store/tracking/gateway/sqlalchemy_mixin.py](mlflow/store/tracking/gateway/sqlalchemy_mixin.py)
- [mlflow/store/tracking/rest_store.py](mlflow/store/tracking/rest_store.py)
- [mlflow/store/tracking/sqlalchemy_store.py](mlflow/store/tracking/sqlalchemy_store.py)
- [mlflow/utils/providers.py](mlflow/utils/providers.py)
- [mlflow/utils/search_logged_model_utils.py](mlflow/utils/search_logged_model_utils.py)
- [tests/dev/test_update_model_catalog.py](tests/dev/test_update_model_catalog.py)
- [tests/gateway/test_budget_tracker.py](tests/gateway/test_budget_tracker.py)
- [tests/gateway/test_gateway_budget.py](tests/gateway/test_gateway_budget.py)
- [tests/gateway/test_redis_budget_tracker.py](tests/gateway/test_redis_budget_tracker.py)
- [tests/gateway/test_tracing_utils.py](tests/gateway/test_tracing_utils.py)
- [tests/genai/discovery/test_job.py](tests/genai/discovery/test_job.py)
- [tests/server/test_gateway_api.py](tests/server/test_gateway_api.py)
- [tests/server/test_handlers.py](tests/server/test_handlers.py)
- [tests/store/tracking/sqlalchemy_store/test_sqlalchemy_store_runs.py](tests/store/tracking/sqlalchemy_store/test_sqlalchemy_store_runs.py)
- [tests/store/tracking/test_gateway_sql_store.py](tests/store/tracking/test_gateway_sql_store.py)
- [tests/store/tracking/test_rest_store.py](tests/store/tracking/test_rest_store.py)
- [tests/tracking/test_rest_tracking.py](tests/tracking/test_rest_tracking.py)
- [tests/utils/test_providers.py](tests/utils/test_providers.py)

</details>



This document describes MLflow's secret management system for securely storing API keys and credentials, and the AI Gateway system for managing LLM provider configurations. These systems work together to enable secure, centralized access to external AI services through a unified interface.

As a parent page, this document provides a high-level overview of gateway routing, secret resolution, budget tracking, guardrails, and tracing. For deep technical details on encryption algorithms and gateway SQL store mixins, see [Secret Storage and Retrieval](#9.1). For details on provider implementations and request/response schemas, see [Gateway Providers and Schemas](#9.2). For details on UI components and budget tracking pages, see [Gateway Configuration UI](#9.3).

Sources: [mlflow/server/gateway_api.py:1-7](), [mlflow/gateway/config.py:42-69]()

---

## System Overview

The Secret and Gateway Management system provides two core capabilities:

1.  **Secret Management**: Encrypted storage and retrieval of API keys and credentials using Key Encryption Key (KEK) based envelope encryption [mlflow/gateway/config.py:14-17](), [tests/server/test_gateway_api.py:87-90]().
2.  **Gateway Endpoints**: Configuration and management of AI provider endpoints, model definitions, and routing strategies, enabling a unified interface for LLM providers like OpenAI, Anthropic, Gemini, and Bedrock [mlflow/server/gateway_api.py:4-7](), [mlflow/gateway/config.py:42-69]().

Sources: [mlflow/server/gateway_api.py:1-7](), [mlflow/gateway/config.py:42-69](), [tests/server/test_gateway_api.py:87-90]()

---

## Architecture and Entity Mapping

The following diagrams bridge natural language concepts of the Gateway and Secret management systems to the specific code entities and routes defined in the implementation.

### Gateway Request Flow: Code Entity Mapping

```mermaid
graph TB
    subgraph "Public API (REST/Python)"
        MlflowClient["MlflowClient"] -->|"/gateway/chat/completions"| gateway_router["gateway_router"]
    end

    subgraph "FastAPI Gateway Router (mlflow/server/gateway_api.py)"
        gateway_router["mlflow.server.gateway_api.gateway_router"] --> chat_completions["mlflow.server.gateway_api.chat_completions"]
        chat_completions --> _get_request_body["mlflow.server.gateway_api._get_request_body"]
        chat_completions --> provider_call_duration_ms["mlflow.gateway.providers.utils.provider_call_duration_ms"]
        chat_completions --> maybe_traced_gateway_call["mlflow.gateway.tracing_utils.maybe_traced_gateway_call"]
    end

    subgraph "Core Logic & Providers"
        get_provider["mlflow.gateway.providers.get_provider"] --> BaseProvider["mlflow.gateway.providers.base.BaseProvider"]
        BaseProvider --> OpenAIProvider["mlflow.gateway.providers.openai.OpenAIProvider"]
        BaseProvider --> AnthropicProvider["mlflow.gateway.providers.anthropic.AnthropicProvider"]
        BaseProvider --> GeminiProvider["mlflow.gateway.providers.gemini.GeminiProvider"]
        BaseProvider --> LiteLLMProvider["mlflow.gateway.providers.litellm.LiteLLMProvider"]
    end

    subgraph "Data & Configuration"
        AbstractStore["mlflow.store.tracking.abstract_store.AbstractStore"] --> GatewayEndpointConfig["mlflow.store.tracking.gateway.entities.GatewayEndpointConfig"]
        get_endpoint_config["mlflow.store.tracking.gateway.config_resolver.get_endpoint_config"] --> AbstractStore
        chat_completions --> get_endpoint_config
    end

    OpenAIProvider -->|External Call| ExternalAI["External LLM Provider API"]
    LiteLLMProvider -->|External Call| LiteLLM["LiteLLM Library"]
```

Sources: [mlflow/server/gateway_api.py:55-80](), [mlflow/gateway/providers/base.py:66-72](), [mlflow/gateway/providers/openai.py:159-170](), [mlflow/store/tracking/gateway/config_resolver.py:86-86]()

### Secret Storage and Provider Code Mapping

```mermaid
graph TB
    subgraph "Configuration & Resolution (mlflow/gateway/config.py)"
        _resolve_api_key_from_input["mlflow.gateway.config._resolve_api_key_from_input"] --> OpenAIConfig["mlflow.gateway.config.OpenAIConfig"]
        _resolve_api_key_from_input --> TogetherAIConfig["mlflow.gateway.config.TogetherAIConfig"]
        _resolve_api_key_from_input --> CohereConfig["mlflow.gateway.config.CohereConfig"]
        _resolve_api_key_from_input --> AI21LabsConfig["mlflow.gateway.config.AI21LabsConfig"]
    end

    subgraph "Database Store (mlflow/store/tracking/sqlalchemy_store.py)"
        SqlAlchemyStore["mlflow.store.tracking.sqlalchemy_store.SqlAlchemyStore"] --> create_gateway_secret["mlflow.store.tracking.sqlalchemy_store.create_gateway_secret"]
    end

    subgraph "API Handlers (mlflow/server/gateway_api.py)"
        _create_provider_from_endpoint_name["mlflow.server.gateway_api._create_provider_from_endpoint_name"] --> SqlAlchemyStore
        _create_provider_from_endpoint_name --> OpenAIProvider["mlflow.gateway.providers.openai.OpenAIProvider"]
    end
```

Sources: [mlflow/gateway/config.py:78-83](), [mlflow/gateway/config.py:116-121](), [mlflow/gateway/config.py:124-129](), [mlflow/store/tracking/sqlalchemy_store.py:92-92](), [tests/server/test_gateway_api.py:59-60]()

---

## Secret Management

MLflow utilizes a database-backed secret store to manage API keys for AI providers. API keys are resolved from environment variables, files, or direct input, and are stored in encrypted form [mlflow/gateway/config.py:14-18](), [tests/server/test_gateway_api.py:87-90]().

### Resolution and Validation
The system uses Pydantic validators to resolve secrets during configuration loading. For example, `TogetherAIConfig`, `CohereConfig`, and `AI21LabsConfig` use `_resolve_api_key_from_input` to handle keys provided via environment variables or file references [mlflow/gateway/config.py:78-83](), [mlflow/gateway/config.py:116-121](), [mlflow/gateway/config.py:124-129]().

For technical details on encryption algorithms and storage mixins, see [Secret Storage and Retrieval](#9.1).

Sources: [mlflow/gateway/config.py:14-18](), [mlflow/gateway/config.py:78-83](), [mlflow/gateway/config.py:116-121](), [mlflow/gateway/config.py:124-129](), [tests/server/test_gateway_api.py:87-90]()

---

## Budget Tracking and Cost Management

The Gateway includes a budget tracking system to monitor and limit spend across different providers and endpoints, preventing runaway costs by enforcing limits at the gateway level [mlflow/gateway/budget.py:1-25](), [mlflow/server/gateway_api.py:28-28](). The `BudgetTracker` interface [mlflow/gateway/budget_tracker/__init__.py:64-161]() defines the core functionality, with an in-memory implementation `InMemoryBudgetTracker` [mlflow/gateway/budget_tracker/in_memory.py:20-172]() and a Redis-backed `RedisBudgetTracker` [mlflow/gateway/budget_tracker/redis.py:156-388]() for distributed deployments.

### Budget Enforcement Flow

```mermaid
sequenceDiagram
    participant API as "Gateway API Handler"
    participant Budget as "mlflow/gateway/budget.py"
    participant Tracker as "BudgetTracker"
    participant Provider as "BaseProvider"

    API->>Budget: "check_budget_limit()"
    Budget->>Tracker: "get_budget_tracker()"
    alt Budget Exceeded
        Tracker-->>API: "Raise HTTPException(429)"
    else Budget OK
        API->>Provider: "Call LLM Provider"
        Provider-->>API: "Return Result (with usage)"
        API->>Budget: "make_budget_on_complete()"
        Budget->>Tracker: "Record Usage/Cost"
    end
```

### Key Components
- `check_budget_limit`: Validates if the current request is within the allowed budget before execution [mlflow/gateway/budget.py:28-28]().
- `make_budget_on_complete`: A callback factory that updates the budget tracker once actual token usage and cost are known from the provider response [mlflow/gateway/budget.py:28-28]().
- `get_budget_tracker`: Factory function to retrieve the active budget tracker instance, which can be `InMemoryBudgetTracker` or `RedisBudgetTracker` based on `MLFLOW_GATEWAY_BUDGET_REDIS_URL` [mlflow/gateway/budget_tracker/__init__.py:36-50]().

Sources: [mlflow/server/gateway_api.py:28-28](), [mlflow/gateway/budget.py:1-25](), [mlflow/gateway/budget_tracker/__init__.py:36-50](), [mlflow/gateway/budget_tracker/__init__.py:64-161](), [mlflow/gateway/budget_tracker/in_memory.py:20-172](), [mlflow/gateway/budget_tracker/redis.py:156-388]()

---

## Guardrails and Sanitization

MLflow Gateway supports pre-LLM and post-LLM guardrails to validate or sanitize content. These are configured per endpoint and trigger internal validation calls [mlflow/gateway/guardrail_utils.py:53-59](), [mlflow/gateway/guardrails.py:61-65]().

- `JudgeGuardrail`: A guardrail backed by an MLflow judge or scorer that blocks or modifies content [mlflow/gateway/guardrails.py:63-65]().
- `run_pre_llm_guardrails`: Executes validation logic on the request payload before it reaches the provider [mlflow/gateway/guardrail_utils.py:58-58]().
- `_SANITIZE_BYPASS_HEADER`: Prevents recursive loops when a guardrail calls the gateway itself for sanitization [mlflow/gateway/guardrails.py:61-61]().

Sources: [mlflow/gateway/guardrail_utils.py:53-59](), [mlflow/gateway/guardrails.py:61-65]()

---

## Tracing and Observability

Every call through the Gateway can be automatically traced using the `maybe_traced_gateway_call` utility [mlflow/gateway/tracing_utils.py:18-19](), [mlflow/server/gateway_api.py:76-82](). This function wraps the provider call and ensures that a span is created, capturing inputs, outputs, and relevant metadata.

-   **Telemetry**: The system records `GatewayInvocationEvent` capturing duration, success status, and request type [mlflow/server/gateway_api.py:93-94]().
-   **Provider Timing**: Latency is tracked using `provider_call_duration_ms` [mlflow/gateway/providers/utils.py:73-73]().
-   **Usage Aggregation**: For streaming responses, utilities like `aggregate_chat_stream_chunks` [mlflow/gateway/tracing_utils.py:16-16]() and `aggregate_anthropic_messages_stream_chunks` [mlflow/gateway/tracing_utils.py:15-15]() calculate final token usage for the trace.
-   **Distributed Tracing**: When a `traceparent` header is present in the request, `_maybe_create_distributed_span` [mlflow/gateway/tracing_utils.py:138-182]() creates lightweight mirror spans in the caller's trace, linking back to the full gateway trace. This provides a summary of gateway activity without duplicating large request/response bodies.

Sources: [mlflow/server/gateway_api.py:76-94](), [mlflow/gateway/providers/utils.py:73-73](), [mlflow/gateway/tracing_utils.py:15-16](), [mlflow/gateway/tracing_utils.py:18-19](), [mlflow/gateway/tracing_utils.py:138-182]()

---

## Child Pages

-   [Secret Storage and Retrieval](#9.1) — Explain how API keys/secrets are encrypted and stored, gateway SQL store mixins, budget tracker, guardrails config, config resolver.
-   [Gateway Providers and Schemas](#9.2) — Document gateway provider implementations, request/response schemas, and the model catalog JSON files.
-   [Gateway Configuration UI](#9.3) — Document UI components for endpoints/API keys, provider utilities, budget tracking usage pages, and gateway charts.

---

