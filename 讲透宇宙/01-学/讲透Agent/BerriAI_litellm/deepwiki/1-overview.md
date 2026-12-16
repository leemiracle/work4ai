<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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



LiteLLM is an open-source AI Gateway designed to provide a unified, OpenAI-compatible interface to over 100 Large Language Model (LLM) providers such as OpenAI, Anthropic, Google Gemini, AWS Bedrock, Azure, and more [pyproject.toml:1-43](). It is built to streamline LLM integration by abstracting provider-specific SDKs, authentication methods, and request formats into a consistent API.

The LiteLLM codebase supports two primary operating modes, both sharing a coherent core infrastructure to facilitate flexibility in deployment and usage [litellm/__init__.py:85-88]():
- **Python SDK Mode:** Direct use as a Python library via entrypoints like `litellm.completion()` [litellm/main.py:1-176]() and `litellm.router.Router` [litellm/router.py:1-54](), enabling embedded LLM calls within applications.
- **Proxy Server Mode:** A standalone FastAPI-based HTTP AI gateway (`litellm.proxy.proxy_server:app`) that centralizes multi-tenant LLM access with authentication (`UserAPIKeyAuth`) [litellm/proxy/_types.py:128-172](), budgeting, API routing, and admin management [pyproject.toml:58-71]().

This overview introduces LiteLLM’s dual-mode architecture, core value proposition of a unified LLM interface, and high-level system components. For detailed guidance on getting started, architecture internals, examples, and deployment, refer to the linked child pages.

Sources: [pyproject.toml:1-71](), [litellm/__init__.py:85-88](), [litellm/main.py:1-176](), [litellm/router.py:1-54](), [litellm/proxy/_types.py:128-172]()

---

## Dual-Mode Architecture: SDK and Proxy

LiteLLM maximizes code reuse and operational flexibility by sharing a unified core that powers both the Python SDK and the HTTP Proxy server [pyproject.toml:1-43]().

Title: Dual-Mode Architecture: Natural Language to Code Entity Space
```mermaid
graph TB
    subgraph SDK_Mode ["Python SDK Mode"]
        App[""Application Code""] --> SDK_Completion[""litellm.main.completion() & acompletion()""]
        SDK_Completion --> Router_Class[""litellm.router.Router""]
        Router_Class --> ProviderCalls[""Provider-Specific Handler""]
    end

    subgraph Proxy_Mode ["Proxy Server Mode (FastAPI)"]
        HTTPClient[""HTTP Client / OpenAI SDK""] --> FastAPI_App[""litellm.proxy.proxy_server:app""]
        FastAPI_App --> Auth[""UserAPIKeyAuth""]
        FastAPI_App --> Proxy_Router[""Global llm_router Instance""]
        Proxy_Router --> ProviderCalls
    end

    subgraph Shared_Core ["Shared Core Components"]
        ProviderCalls --> LLM_Provider_Detection[""litellm.utils.get_llm_provider()""]
        ProviderCalls --> Cost_Calc[""Cost Calculation & model_prices_and_context_window.json""]
        ProviderCalls --> Logging[""litellm.litellm_core_utils.litellm_logging.Logging""]
        Caching[""litellm.caching.caching.DualCache""] --> ProviderCalls
    end
```

- The **SDK Mode** allows direct programmatic interaction using Python APIs, leveraging `litellm.router.Router` for load-balancing and fallback logic [litellm/router.py:1-54]().
- The **Proxy Server Mode** exposes HTTP endpoints compatible with OpenAI’s API, adds multi-tenant authentication, spend tracking, rate limiting, and administration, while internally relying on the same SDK logic [litellm/proxy/proxy_server.py:1-218]().

| Aspect                   | Python SDK Mode                          | Proxy Server Mode (AI Gateway)                         |
|--------------------------|----------------------------------------|--------------------------------------------------------|
| **Primary Entry Point**   | `litellm.completion()` [litellm/main.py:1-176]()                | `POST /v1/chat/completions` [litellm/proxy/proxy_server.py:1-218]()      |
| **Authentication**       | Via environment variables or call parameters | Virtual keys, JWTs, and user keys via `UserAPIKeyAuth` [litellm/proxy/_types.py:128-172]() |
| **Load Balancing**       | `litellm.Router` instance configured programmatically [litellm/router.py:1-54]() | Global `llm_router` from YAML config [litellm/proxy/proxy_server.py:1-218]() |
| **Spend Tracking**       | Optional via callbacks                   | Mandatory with PostgreSQL-backed spend logs [litellm/proxy/_types.py:150-180]() |
| **Multi-Tenancy Support** | Programmatic only                       | Full multi-tenant support with teams, users, orgs [litellm/proxy/_types.py:150-180]() |
| **State Persistence**    | Stateless (in-memory use)                | Database (PostgreSQL via Prisma) + Redis caching [pyproject.toml:58-132]() |

Sources: [litellm/main.py:1-176](), [litellm/router.py:1-54](), [litellm/proxy/proxy_server.py:1-218](), [litellm/proxy/_types.py:128-180](), [pyproject.toml:58-132]()

---

## Request Execution Path and Component Flow

Title: Request Execution Path and Component Flow
```mermaid
sequenceDiagram
    actor Developer
    participant CompletionAPI as "litellm.main.completion()"
    participant Logger as "litellm.litellm_core_utils.litellm_logging.Logging"
    participant ProviderDetect as "litellm.utils.get_llm_provider()"
    participant ProviderHandler as "Provider-Specific Handler"
    
    Developer->>CompletionAPI: completion(model="openai/gpt-4o", messages=[...])
    CompletionAPI->>Logger: Start call logging & validation
    CompletionAPI->>ProviderDetect: Parse model string & detect provider
    ProviderDetect-->>CompletionAPI: provider info, model config
    CompletionAPI->>ProviderHandler: Execute provider API call
    ProviderHandler-->>CompletionAPI: Return normalized ModelResponse
    CompletionAPI->>Logger: Log success & token usage metadata
    CompletionAPI-->>Developer: Return ModelResponse
```

For details on getting started, environment setup, and navigating the monorepo structure (`litellm/`, `ui/`, `enterprise/`, `deploy/`), see [Getting Started and Repo Orientation (#1.1)](). For a deeper breakdown of the request lifecycle, componentized deployment split (gateway vs backend vs UI), and the emerging Rust bridge (`litellm-rust/`), see [System Architecture at a Glance (#1.2)]().

Sources: [litellm/main.py:1-176](), [litellm/litellm_core_utils/litellm_logging.py:1-180](), [litellm/utils.py:1-183]()

---

## Core Value Proposition: A Unified LLM Interface

Managing multiple LLM providers presents challenges due to diverse SDKs, APIs, authentication schemes, and pricing models [pyproject.toml:1-43](). LiteLLM solves this by providing:

- A **single Python SDK** API for all LLM providers, compatible with the OpenAI format [pyproject.toml:1-43]().
- A **standalone HTTP gateway** that exposes a unified API supporting all providers transparently [pyproject.toml:58-71]().
- **Provider detection and transformation logic** that automatically adapts inputs and outputs to each provider’s requirements [litellm/utils.py:1-183]().
- **Consistent response format (`ModelResponse`)** enriching calls with token usage, cost metadata, and streaming support [litellm/types/utils.py:1-205]().
- **Plug-n-play provider extensibility** enabling over 100 LLM models from various vendors with no code changes [pyproject.toml:1-43]().
- **Enterprise-grade features** like multi-tenancy, spend control, rate limiting, and compliance policies baked into the proxy server [pyproject.toml:58-71]().

Sources: [pyproject.toml:1-71](), [litellm/utils.py:1-183](), [litellm/types/utils.py:1-205]()

---

## High-Level System Components

| Component               | Purpose                                                      | Code Reference                                      |
|------------------------|--------------------------------------------------------------|----------------------------------------------------|
| **`litellm.completion()`**  | Sync/async SDK entry point for LLM calls                    | [litellm/main.py:1-176]()                           |
| **`litellm.Router`**      | Load balances calls among multiple deployments & manages fallbacks | [litellm/router.py:1-54]()                          |
| **Provider Detection**  | Parses model names to determine the correct provider logic  | [litellm/utils.py:1-183]()                        |
| **`ModelResponse`**      | Standardized, typed response wrapper with usage & streaming | [litellm/types/utils.py:1-205]()                  |
| **Dual Cache System**   | Hybrid in-memory + distributed cache for token/state data   | [litellm/proxy/utils.py:1-197]()                    |
| **FastAPI Proxy Server**| HTTP AI Gateway with auth, routing, budgeting, management  | [litellm/proxy/proxy_server.py:1-218]()          |
| **Prisma DB Models**    | Database schema for multi-tenant user/key/team/org management| [litellm/proxy/_types.py:128-196]()                 |
| **React Admin UI**      | Frontend dashboard for proxy management and monitoring      | [pyproject.toml:58-102]()                           |

Sources: [litellm/main.py:1-176](), [litellm/router.py:1-54](), [litellm/utils.py:1-183](), [litellm/types/utils.py:1-205](), [litellm/proxy/utils.py:1-197](), [litellm/proxy/proxy_server.py:1-218](), [litellm/proxy/_types.py:128-196](), [pyproject.toml:58-102]()

---

## Navigation to Child Pages

- [Getting Started and Repo Orientation (#1.1)]() — Explain how to run LiteLLM as a Python SDK vs as a Proxy, where main entrypoints live, how to run tests/local examples, and how to navigate the monorepo (`litellm/`, `ui/`, `enterprise/`, `deploy/helm/terraform/`, `cookbook/`, `tests/`).
- [System Architecture at a Glance (#1.2)]() — Provide a high-level architecture map: SDK call path, Proxy request lifecycle, and the newer componentized deployment split (gateway vs backend vs UI). Include key concepts (Router, providers, Responses API, spend tracking, guardrails, callbacks) and the Rust performance layer (`litellm-rust/`).
- [Cookbook, Examples, and Local Testing (#1.3)]() — Point engineers to practical examples (`cookbook/`) and local testing harnesses (`tests/local_testing/`, `scripts/`) and explain when to use each for validating provider integrations end-to-end.

Sources: [pyproject.toml:1-102](), [litellm/proxy/proxy_server.py:1-218]()

---

