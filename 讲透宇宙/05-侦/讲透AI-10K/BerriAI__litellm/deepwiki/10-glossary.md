<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/__init__.py](litellm/__init__.py)
- [litellm/constants.py](litellm/constants.py)
- [litellm/cost_calculator.py](litellm/cost_calculator.py)
- [litellm/litellm_core_utils/get_llm_provider_logic.py](litellm/litellm_core_utils/get_llm_provider_logic.py)
- [litellm/litellm_core_utils/get_supported_openai_params.py](litellm/litellm_core_utils/get_supported_openai_params.py)
- [litellm/litellm_core_utils/litellm_logging.py](litellm/litellm_core_utils/litellm_logging.py)
- [litellm/litellm_core_utils/llm_cost_calc/utils.py](litellm/litellm_core_utils/llm_cost_calc/utils.py)
- [litellm/llms/openai_like/providers.json](litellm/llms/openai_like/providers.json)
- [litellm/main.py](litellm/main.py)
- [litellm/model_prices_and_context_window_backup.json](litellm/model_prices_and_context_window_backup.json)
- [litellm/provider_endpoints_support_backup.json](litellm/provider_endpoints_support_backup.json)
- [litellm/proxy/_new_secret_config.yaml](litellm/proxy/_new_secret_config.yaml)
- [litellm/proxy/_types.py](litellm/proxy/_types.py)
- [litellm/proxy/common_request_processing.py](litellm/proxy/common_request_processing.py)
- [litellm/proxy/litellm_pre_call_utils.py](litellm/proxy/litellm_pre_call_utils.py)
- [litellm/proxy/proxy_server.py](litellm/proxy/proxy_server.py)
- [litellm/proxy/public_endpoints/provider_create_fields.json](litellm/proxy/public_endpoints/provider_create_fields.json)
- [litellm/proxy/schema.prisma](litellm/proxy/schema.prisma)
- [litellm/proxy/utils.py](litellm/proxy/utils.py)
- [litellm/router.py](litellm/router.py)
- [litellm/types/router.py](litellm/types/router.py)
- [litellm/types/utils.py](litellm/types/utils.py)
- [litellm/utils.py](litellm/utils.py)
- [model_prices_and_context_window.json](model_prices_and_context_window.json)
- [provider_endpoints_support.json](provider_endpoints_support.json)
- [pyproject.toml](pyproject.toml)
- [tests/code_coverage_tests/check_licenses.py](tests/code_coverage_tests/check_licenses.py)
- [tests/code_coverage_tests/liccheck.ini](tests/code_coverage_tests/liccheck.ini)
- [tests/code_coverage_tests/license_cache.json](tests/code_coverage_tests/license_cache.json)
- [tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py](tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py)
- [tests/unit/litellm_core_utils/test_litellm_logging.py](tests/unit/litellm_core_utils/test_litellm_logging.py)
- [tests/unit/proxy/test_common_request_processing.py](tests/unit/proxy/test_common_request_processing.py)
- [tests/unit/proxy/test_litellm_pre_call_utils.py](tests/unit/proxy/test_litellm_pre_call_utils.py)
- [tests/unit/test_cost_calculator.py](tests/unit/test_cost_calculator.py)
- [tests/unit/test_utils.py](tests/unit/test_utils.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page serves as the high-level parent glossary for the LiteLLM codebase, providing definitions of codebase-specific terms, jargon, abbreviations, and domain concepts. It bridges high-level architecture with code entities and links to detailed child glossaries for specific subsystems:
- For SDK, provider abstractions, and response formats, see [Glossary: SDK, Providers, and Response Formats](#10.1).
- For proxy server operations, management plane entities, and enterprise features, see [Glossary: Proxy, Management Plane, and Enterprise Features](#10.2).

Sources: [litellm/main.py:1-188](), [litellm/proxy/proxy_server.py:1-222]()

---

## Core Concepts

### Unified Interface
LiteLLM centralizes access to over 100 Large Language Model (LLM) providers by abstracting and normalizing diverse provider-specific request and response formats into a uniform, OpenAI-compatible API schema. This allows client applications to use a consistent interface regardless of the underlying provider. Key entrypoints include `litellm.completion()` and `litellm.acompletion()` [litellm/main.py:1-188]().

Sources: [litellm/main.py:1-188](), [litellm/types/utils.py:1-203]()

### SDK vs. Proxy Modes
LiteLLM operates in two primary modes:
- **SDK Mode**: Direct programmatic Python access via `litellm.completion()`, `litellm.embedding()`, and the `Router` class for load balancing and retries [litellm/router.py:1-182]().
- **Proxy Server Mode**: A FastAPI-based AI gateway server handling API key authentication, virtual keys, budget tracking, rate limiting, and guardrails [litellm/proxy/proxy_server.py:1-222]().

For details, see [Glossary: SDK, Providers, and Response Formats](#10.1) and [Glossary: Proxy, Management Plane, and Enterprise Features](#10.2).

Sources: [litellm/main.py:1-188](), [litellm/proxy/proxy_server.py:1-222](), [litellm/router.py:1-182]()

### Model Cost Map
The **Model Cost Map** is a centralized JSON registry (`model_prices_and_context_window.json`) containing model metadata, token limits, pricing rates (`input_cost_per_token`, `output_cost_per_token`), feature support flags, and deprecation dates. It is used across the SDK and proxy for cost calculation and context window validation.

Sources: [model_prices_and_context_window.json:1-41]()

---

## Technical Terminology Summary

| Term | Definition | Code Pointer |
|---|---|---|
| **Completion** | The standard LLM chat or text generation interaction. | [litellm/main.py:1-188]() |
| **Router** | Class handling load balancing, deployment selection, and failovers. | [litellm/router.py:1-182]() |
| **Virtual Key** | Proxy-issued API key bound to specific budgets, models, and teams. | [litellm/proxy/_types.py:1-199]() |
| **Cooldown** | Temporary disabling of an unhealthy deployment to prevent routing loops. | [litellm/constants.py:1-132]() |
| **Callback** | Lifecycle hook functions triggered during request execution for logging and metrics. | [litellm/__init__.py:113-198]() |
| **Spend Logs** | Database tracking records for request costs and token usage in the proxy. | [litellm/litellm_core_utils/litellm_logging.py:1-186]() |

Sources: [litellm/main.py:1-188](), [litellm/router.py:1-182](), [litellm/proxy/_types.py:1-199](), [litellm/constants.py:1-132](), [litellm/__init__.py:113-198](), [litellm/litellm_core_utils/litellm_logging.py:1-186]()

---

## Code Entity Relationships

### Natural Language to Code Mapping: Request Flow
This diagram maps high-level request concepts to concrete Python modules and methods.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["User Chat Request"]
        ProxyAuth["API Key Validation"]
        Routing["Deployment Selection"]
    end

    subgraph "CodeEntitySpace"
        UserRequest --> ProxyServer["litellm/proxy/proxy_server.py"]
        ProxyServer --> RouterCall["litellm/router.py:Router.acompletion()"]
        RouterCall --> SDKCore["litellm/main.py:acompletion()"]
        SDKCore --> Logging["litellm/litellm_core_utils/litellm_logging.py:Logging"]
    end
```
Sources: [litellm/proxy/proxy_server.py:1-222](), [litellm/router.py:1-182](), [litellm/main.py:1-188](), [litellm/litellm_core_utils/litellm_logging.py:1-186]()

### Natural Language to Code Mapping: Database Entities
This diagram associates business domain entities with Prisma database models.

```mermaid
graph LR
    subgraph "BusinessEntities"
        Team["Team Management"]
        User["Internal User"]
        Key["Virtual API Key"]
    end

    subgraph "DatabaseEntities"
        Team --- TeamTable["LiteLLM_TeamTable"]
        User --- UserTable["LiteLLM_UserTable"]
        Key --- KeyTable["LiteLLM_VerificationToken"]
    end
```
Sources: [litellm/proxy/_types.py:1-199]()

---

## System Components Interaction

This sequence illustrates how the `Router` interacts with caching and cooldown mechanisms during request dispatch.

```mermaid
sequenceDiagram
    participant R as "Router [litellm/router.py]"
    participant C as "Cache [litellm/caching/caching.py]"
    participant P as "Provider API"

    R->>C: "Check cache"
    alt Cache Miss
        C-->>R: "Miss"
        R->>P: "Send request via litellm.acompletion()"
        P-->>R: "ModelResponse"
        R->>C: "Store in cache"
    else Cache Hit
        C-->>R: "Return cached response"
    end
```
Sources: [litellm/router.py:1-182](), [litellm/main.py:1-188]()

---

## Child Glossaries

For deeper definitions, implementation details, and code pointers, refer to the child pages:
- [Glossary: SDK, Providers, and Response Formats](#10.1)
- [Glossary: Proxy, Management Plane, and Enterprise Features](#10.2)

Sources: [litellm/main.py:1-188](), [litellm/proxy/proxy_server.py:1-222]()

---

