<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 3 LiteLLM Proxy Server · fetched 2026-11-13 -->

# LiteLLM Proxy Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/__init__.py](litellm/__init__.py)
- [litellm/constants.py](litellm/constants.py)
- [litellm/cost_calculator.py](litellm/cost_calculator.py)
- [litellm/integrations/custom_guardrail.py](litellm/integrations/custom_guardrail.py)
- [litellm/litellm_core_utils/get_llm_provider_logic.py](litellm/litellm_core_utils/get_llm_provider_logic.py)
- [litellm/litellm_core_utils/get_supported_openai_params.py](litellm/litellm_core_utils/get_supported_openai_params.py)
- [litellm/litellm_core_utils/litellm_logging.py](litellm/litellm_core_utils/litellm_logging.py)
- [litellm/litellm_core_utils/llm_cost_calc/utils.py](litellm/litellm_core_utils/llm_cost_calc/utils.py)
- [litellm/llms/openai_like/providers.json](litellm/llms/openai_like/providers.json)
- [litellm/main.py](litellm/main.py)
- [litellm/model_prices_and_context_window_backup.json](litellm/model_prices_and_context_window_backup.json)
- [litellm/provider_endpoints_support_backup.json](litellm/provider_endpoints_support_backup.json)
- [litellm/proxy/_lazy_features.py](litellm/proxy/_lazy_features.py)
- [litellm/proxy/_lazy_openapi_snapshot.json](litellm/proxy/_lazy_openapi_snapshot.json)
- [litellm/proxy/_lazy_openapi_snapshot.py](litellm/proxy/_lazy_openapi_snapshot.py)
- [litellm/proxy/_new_secret_config.yaml](litellm/proxy/_new_secret_config.yaml)
- [litellm/proxy/_types.py](litellm/proxy/_types.py)
- [litellm/proxy/common_request_processing.py](litellm/proxy/common_request_processing.py)
- [litellm/proxy/common_utils/callback_utils.py](litellm/proxy/common_utils/callback_utils.py)
- [litellm/proxy/guardrails/guardrail_endpoints.py](litellm/proxy/guardrails/guardrail_endpoints.py)
- [litellm/proxy/guardrails/guardrail_helpers.py](litellm/proxy/guardrails/guardrail_helpers.py)
- [litellm/proxy/guardrails/guardrail_hooks/bedrock_guardrails.py](litellm/proxy/guardrails/guardrail_hooks/bedrock_guardrails.py)
- [litellm/proxy/guardrails/guardrail_hooks/presidio.py](litellm/proxy/guardrails/guardrail_hooks/presidio.py)
- [litellm/proxy/guardrails/guardrail_initializers.py](litellm/proxy/guardrails/guardrail_initializers.py)
- [litellm/proxy/guardrails/guardrail_registry.py](litellm/proxy/guardrails/guardrail_registry.py)
- [litellm/proxy/guardrails/init_guardrails.py](litellm/proxy/guardrails/init_guardrails.py)
- [litellm/proxy/litellm_pre_call_utils.py](litellm/proxy/litellm_pre_call_utils.py)
- [litellm/proxy/proxy_server.py](litellm/proxy/proxy_server.py)
- [litellm/proxy/public_endpoints/provider_create_fields.json](litellm/proxy/public_endpoints/provider_create_fields.json)
- [litellm/proxy/schema.prisma](litellm/proxy/schema.prisma)
- [litellm/proxy/utils.py](litellm/proxy/utils.py)
- [litellm/repositories/table_repositories.py](litellm/repositories/table_repositories.py)
- [litellm/router.py](litellm/router.py)
- [litellm/types/guardrails.py](litellm/types/guardrails.py)
- [litellm/types/router.py](litellm/types/router.py)
- [litellm/types/utils.py](litellm/types/utils.py)
- [litellm/utils.py](litellm/utils.py)
- [model_prices_and_context_window.json](model_prices_and_context_window.json)
- [provider_endpoints_support.json](provider_endpoints_support.json)
- [pyproject.toml](pyproject.toml)
- [tests/code_coverage_tests/check_licenses.py](tests/code_coverage_tests/check_licenses.py)
- [tests/code_coverage_tests/liccheck.ini](tests/code_coverage_tests/liccheck.ini)
- [tests/code_coverage_tests/license_cache.json](tests/code_coverage_tests/license_cache.json)
- [tests/integration/configuration/test_lazy_routes_flag.py](tests/integration/configuration/test_lazy_routes_flag.py)
- [tests/unit/enterprise/proxy/management_endpoints/test_project_endpoints_prisma.py](tests/unit/enterprise/proxy/management_endpoints/test_project_endpoints_prisma.py)
- [tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py](tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py)
- [tests/unit/litellm_core_utils/test_litellm_logging.py](tests/unit/litellm_core_utils/test_litellm_logging.py)
- [tests/unit/proxy/auth/test_route_checks.py](tests/unit/proxy/auth/test_route_checks.py)
- [tests/unit/proxy/guardrails/test_guardrail_endpoints.py](tests/unit/proxy/guardrails/test_guardrail_endpoints.py)
- [tests/unit/proxy/guardrails/test_guardrail_helpers.py](tests/unit/proxy/guardrails/test_guardrail_helpers.py)
- [tests/unit/proxy/test__lazy_features.py](tests/unit/proxy/test__lazy_features.py)
- [tests/unit/proxy/test_common_request_processing.py](tests/unit/proxy/test_common_request_processing.py)
- [tests/unit/proxy/test_litellm_pre_call_utils.py](tests/unit/proxy/test_litellm_pre_call_utils.py)
- [tests/unit/test_cost_calculator.py](tests/unit/test_cost_calculator.py)
- [tests/unit/test_utils.py](tests/unit/test_utils.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

The LiteLLM Proxy Server is a FastAPI-based centralized AI gateway that provides authentication, multi-tenancy, rate limiting, budget management, guardrails, and observability for LLM API calls [litellm/proxy/proxy_server.py:1-222](). This page serves as a high-level parent guide to the proxy server's architecture and core subsystems. For detailed technical specifications, configuration options, and implementation specifics, refer to the child pages linked throughout this document.

For information about the Python SDK for direct library integration, see [Core SDK](#2). For deployment guides and infrastructure setups, see [Configuration and Deployment](#4).

Sources: [litellm/proxy/proxy_server.py:1-222]()

---

## Proxy Server vs Python SDK

LiteLLM operates in two distinct modes sharing the same core provider abstraction layer but serving different operational requirements:

| Aspect | LiteLLM Proxy Server | Python SDK |
|--------|---------------------|------------|
| **Architecture** | Centralized FastAPI server [litellm/proxy/proxy_server.py:1-222]() | Direct library integration |
| **Use Case** | Production AI gateway for teams and enterprises | Application-level LLM integration |
| **Authentication** | Virtual keys, JWT, OAuth2 [litellm/proxy/auth/user_api_key_auth.py:1-188]() | API keys in code or environment variables |
| **Multi-tenancy** | Organizations → Teams → Projects → Keys [litellm/proxy/schema.prisma:1-170]() | Single application scope |
| **State Persistence** | PostgreSQL (via Prisma) for keys, users, spend logs [litellm/proxy/schema.prisma:1-170]() | Stateless (optional Redis cache) |
| **Deployment** | Docker, Kubernetes, cloud platforms | `pip install litellm` |
| **Budget Tracking** | Hierarchical spend tracking and enforcement [litellm/proxy/schema.prisma:13-36]() | Application-level cost calculation only |
| **Admin UI** | React/Next.js admin dashboard at `/ui` | None (CLI and programmatic interfaces only) |

Both modes utilize the unified `Router` class [litellm/router.py:49]() for load balancing and the provider integration layer for translating requests into provider-specific schemas.

Sources: [litellm/proxy/proxy_server.py:1-222](), [litellm/proxy/auth/user_api_key_auth.py:1-188](), [litellm/proxy/schema.prisma:1-170](), [litellm/router.py:49]()

---

## Core Architecture and Subsystems

The LiteLLM Proxy Server is structured around a modular FastAPI backend that intercepts incoming AI requests, applies security and policy checks, routes them across model deployments, and logs usage asynchronously.

Title: Proxy Gateway Architecture and Code Mapping
```mermaid
graph TB
    subgraph "ClientSpace"
        ClientApp["ClientApplication"]
        AdminUI["AdminUI"]
    end

    subgraph "FastAPIProxyGateway"
        AuthLayer["UserAPIKeyAuth<br/>litellm/proxy/auth/user_api_key_auth.py"]
        RateLimit["MaxParallelRequestsHandler<br/>litellm/proxy/utils.py"]
        PolicyEngine["CustomGuardrail<br/>litellm/integrations/custom_guardrail.py"]
        RouterInstance["Router<br/>litellm/router.py"]
    end

    subgraph "BackendStorage"
        PrismaORM["PrismaClient<br/>litellm/proxy/schema.prisma"]
        CacheStore["DualCache<br/>litellm/caching/caching.py"]
        SpendWriter["DBSpendUpdateWriter<br/>litellm/proxy/db/db_spend_update_writer.py"]
    end

    ClientApp --> AuthLayer
    AdminUI --> AuthLayer
    AuthLayer --> RateLimit
    RateLimit --> PolicyEngine
    PolicyEngine --> RouterInstance
    
    AuthLayer --> PrismaORM
    AuthLayer --> CacheStore
    RouterInstance --> SpendWriter
    SpendWriter --> PrismaORM
```
Sources: [litellm/proxy/proxy_server.py:1-222](), [litellm/proxy/auth/user_api_key_auth.py:1-188](), [litellm/proxy/utils.py:128-130](), [litellm/proxy/schema.prisma:1-170](), [litellm/integrations/custom_guardrail.py:1-100](), [litellm/router.py:49](), [litellm/caching/caching.py:1-100](), [litellm/proxy/db/db_spend_update_writer.py:1-100]()

Title: Proxy Request Lifecycle and Entity Flow
```mermaid
sequenceDiagram
    participant Client as "ClientApplication"
    participant Server as "ProxyServer<br/>proxy_server.py"
    participant Auth as "AuthChecks<br/>auth_checks.py"
    participant Router as "Router<br/>router.py"
    participant Writer as "DBSpendUpdateWriter<br/>db_spend_update_writer.py"

    Client->>Server: "POST /v1/chat/completions"
    Server->>Auth: "get_user_object_by_key()"
    Auth-->>Server: "UserAPIKeyAuth"
    Server->>Router: "router.acompletion()"
    Router-->>Server: "ModelResponse"
    Server->>Writer: "trigger_spend_update()"
    Server-->>Client: "HTTP 200 OK"
```
Sources: [litellm/proxy/proxy_server.py:1-222](), [litellm/proxy/auth/auth_checks.py:1-100](), [litellm/router.py:1-100](), [litellm/proxy/db/db_spend_update_writer.py:1-100]()

The proxy is organized into specialized subsystems, each responsible for a distinct pillar of enterprise LLM operations:

### 1. Architecture and Request Flow
The proxy handles incoming HTTP and WebSocket connections through a sequence of middleware layers, authentication checks, policy evaluations, and routing selections.
* For details, see [Architecture and Request Flow](#3.1).

### 2. Authentication and Authorization
Enforces secure access via virtual API keys, JWT validation, and OAuth2/SSO integrations. It maps requests to specific entities using the `UserAPIKeyAuth` structure [litellm/proxy/_types.py:128]().
* For details, see [Authentication and Authorization](#3.2).

### 3. Budget and Spend Tracking
Manages financial governance across organizations, teams, projects, and individual virtual keys, utilizing asynchronous batch writers (`DBSpendUpdateWriter`) [litellm/proxy/db/db_spend_update_writer.py:1-100]() to record spend metrics.
* For details, see [Budget and Spend Tracking](#3.3).

### 4. Rate Limiting and Throttling
Controls concurrency and request/token velocity using distributed rate limiters and parallel request handlers (`_PROXY_MaxParallelRequestsHandler`) [litellm/proxy/utils.py:128-130]().
* For details, see [Rate Limiting and Throttling](#3.4).

### 5. Management Endpoints and Multi-Tenancy
Provides comprehensive CRUD APIs for managing keys, teams, users, organizations, and database models backed by the Prisma schema definitions [litellm/proxy/schema.prisma:1-170]().
* For details, see [Management Endpoints and Multi-Tenancy](#3.5).

### 6. Health Checks and Model Monitoring
Tracks backend provider availability, model health, and operational uptime through dedicated health check applications and background monitors.
* For details, see [Health Checks and Model Monitoring](#3.6).

### 7. Admin Dashboard
Offers a React/Next.js-based web interface for administrators and internal users to inspect spend logs, manage virtual keys, and configure routing rules.
* For details, see [Admin Dashboard](#3.7).

### 8. Pass-through Endpoints
Forwards non-standard or provider-specific requests directly to upstream provider APIs while preserving authentication, cost calculation, and logging.
* For details, see [Pass-through Endpoints](#3.8).

### 9. Proxy Client SDK and CLI
Includes Python client libraries and command-line interfaces (`litellm-proxy` CLI) to programmatically manage proxy configurations and credentials.
* For details, see [Proxy Client SDK and CLI](#3.9).

### 10. Policy Engine and Compliance
Applies scoped guardrails, policy inheritance, and compliance checks (such as GDPR and EU AI Act regulations) alongside durable workflow run tracking.
* For details, see [Policy Engine and Compliance](#3.10).

Sources: [litellm/proxy/proxy_server.py:1-222](), [litellm/proxy/_types.py:128](), [litellm/proxy/db/db_spend_update_writer.py:1-100](), [litellm/proxy/utils.py:128-130](), [litellm/proxy/schema.prisma:1-170]()

---

## Summary

The LiteLLM Proxy Server bridges the gap between client applications and disparate LLM providers. By combining a high-performance FastAPI core with robust database-backed multi-tenancy, budgeting, and observability, it provides a unified control plane for enterprise AI deployments.

Sources: [litellm/proxy/proxy_server.py:1-222]()

---

