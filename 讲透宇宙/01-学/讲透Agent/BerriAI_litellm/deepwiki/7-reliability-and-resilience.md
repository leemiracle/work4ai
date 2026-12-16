<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 7 Reliability and Resilience · fetched 2026-11-13 -->

# Reliability and Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/router_rust/surface/health.py](litellm/router_rust/surface/health.py)
- [litellm/router_utils/cooldown_cache.py](litellm/router_utils/cooldown_cache.py)
- [litellm/router_utils/cooldown_handlers.py](litellm/router_utils/cooldown_handlers.py)
- [litellm/router_utils/fallback_event_handlers.py](litellm/router_utils/fallback_event_handlers.py)
- [litellm/router_utils/handle_error.py](litellm/router_utils/handle_error.py)
- [tests/unit/router_utils/test_cooldown_handlers.py](tests/unit/router_utils/test_cooldown_handlers.py)
- [tests/unit/router_utils/test_fallback_event_handlers.py](tests/unit/router_utils/test_fallback_event_handlers.py)
- [tests/unit/router_utils/test_handle_error.py](tests/unit/router_utils/test_handle_error.py)
- [tests/unit/test_router/core/test_usage_and_failure_counting_parity.py](tests/unit/test_router/core/test_usage_and_failure_counting_parity.py)
- [tests/unit/test_router/test_router_provider_endpoints.py](tests/unit/test_router/test_router_provider_endpoints.py)

</details>



## Purpose and Scope

This document covers LiteLLM's reliability and resilience features that ensure robust LLM API operations even when providers experience failures, rate limits, or other errors. These mechanisms support both direct SDK usage (`litellm.completion()`) and Router-based deployments (`Router`).

LiteLLM manages load balancing across multiple deployments and implements core reliability logic including cooldowns, fallbacks, retries with exponential backoff, and unified exception mapping [litellm/router_utils/fallback_event_handlers.py:57-149](). It abstracts complex provider-specific issues into standard error classes to simplify control flow [litellm/router_utils/cooldown_handlers.py:138-149]().

For related operational concerns such as cost budgets, rate limiting, and caching, refer to the respective sections on [Budget and Spend Tracking](#3.3), [Rate Limiting and Throttling](#3.4), and [Caching and Performance](#5).

Sources: [litellm/router_utils/fallback_event_handlers.py:57-149](), [litellm/router_utils/cooldown_handlers.py:138-149]()

---

## System Architecture for Reliability

The lifecycle of a request emphasizes how failures are detected, handled, and mitigated through fallbacks, retries, and cooldowns, ensuring continuous service availability without overloading unhealthy deployments.

```mermaid
graph TB
    subgraph "Request Entry"
        Client["ClientRequest"]
    end
    
    subgraph "Router Layer"
        Router["Routeracompletion"]
        SelectDeployment["get_available_deployment"]
        HealthyCheck["FilterCooldownDeployments"]
    end
    
    subgraph "Execution with Fallbacks"
        PrimaryCall["litellm.completion"]
        CatchError["exception_type"]
        CheckFallback{"FallbacksAvailable"}
        FallbackCall["run_async_fallback"]
        RetryLogic{"RetryDecision"}
    end
    
    subgraph "Cooldown Management"
        CCache["CooldownCache"]
        AddCooldown["_trigger_cooldown_for_failed_deployment"]
        GetActiveCooldowns["async_get_cooldown_deployments"]
    end
    
    subgraph "State Management"
        DualCache["DualCache"]
        InMemoryCache["InMemoryCache"]
    end
    
    Client --> Router
    Router --> SelectDeployment
    SelectDeployment --> HealthyCheck
    
    HealthyCheck --> PrimaryCall
    
    PrimaryCall --> CatchError
    CatchError --> AddCooldown
    AddCooldown --> CCache
    
    CatchError --> CheckFallback
    CheckFallback -->|"Yes"| FallbackCall
    CheckFallback -->|"No"| RetryLogic
    RetryLogic -->|"Yes"| PrimaryCall
    RetryLogic -->|"No"| RaiseError["RaiseException"]
    
    FallbackCall --> CatchError
    
    CCache -.-> DualCache
    CCache -.-> InMemoryCache
    
    HealthyCheck -.->|"Filter"| GetActiveCooldowns
    GetActiveCooldowns -.-> CCache
```

**Overview:** Requests enter through the `Router` which selects an available deployment excluding those on cooldown [litellm/router_utils/cooldown_cache.py:40-44](). Calls to the LLM provider are wrapped with error catching that triggers fallback attempts or retries via `run_async_fallback` [litellm/router_utils/fallback_event_handlers.py:44-44](). Failures trigger cooldown checks via `_trigger_cooldown_for_failed_deployment` [litellm/router_utils/fallback_event_handlers.py:57-62](). The `CooldownCache` synchronizes state across distributed instances using underlying stores [litellm/router_utils/cooldown_cache.py:17-39]().

Sources: [litellm/router_utils/fallback_event_handlers.py:44-62](), [litellm/router_utils/cooldown_cache.py:17-44]()

---

## Fallbacks and Retries

To achieve resilience, LiteLLM supports multiple fallback mechanisms and sophisticated retry logic, enabling service continuity despite provider outages or transient errors.

### Exception Mapping

LiteLLM normalizes disparate provider error messages into a standard Python exception hierarchy such as `RateLimitError`, `ContextWindowExceededError`, `ContentPolicyViolationError`, and others. This uniform error classification facilitates conditional fallback and retry logic agnostic of the original provider [litellm/router_utils/cooldown_handlers.py:138-149]().

### Fallback Types

LiteLLM defines different fallback categories for specialized error contexts:

- **Generic fallbacks:** Default fallback chains triggered by common failures like rate limits, service unavailability, or server errors. They attempt alternative deployments sequentially [litellm/router_utils/fallback_event_handlers.py:44-44]().
- **Context Window Fallbacks:** Activated when input tokens exceed model limits, allowing routing to models with larger context windows.
- **Content Policy Fallbacks:** Handle routing around deployments rejected by content safety policies.

For details, see [Fallbacks, Retries, and Exception Mapping](#7.1).

Sources: [litellm/router_utils/fallback_event_handlers.py:44-44](), [litellm/router_utils/cooldown_handlers.py:138-149]()

### Retry Logic

Retries augment reliability by automatically reissuing failed requests under certain error conditions:
- **Configurable retry counts:** Controlled via parameters in the `Router`.
- **Exponential backoff:** Retry delays increase exponentially between attempts.
- **Retry policies:** Granular per-exception retry control.

For details, see [Fallbacks, Retries, and Exception Mapping](#7.1).

---

## Cooldown Management

Cooldowns prevent repeated routing to failing deployments by temporarily disabling endpoints that exhibit error behaviors exceeding threshold limits.

### Cooldown Logic

When requests to a deployment fail, the system tracks failure counts via `_trigger_cooldown_for_failed_deployment()` and `CooldownCache.add_deployment_to_cooldown()` [litellm/router_utils/fallback_event_handlers.py:57-62](), [litellm/router_utils/cooldown_cache.py:28-39](). If failures exceed configured thresholds, the deployment enters a cooldown state to avoid repeated immediate retries.

```mermaid
sequenceDiagram
    participant R as "Router"
    participant CH as "_trigger_cooldown_for_failed_deployment"
    participant CC as "CooldownCache"
    participant L as "Deployment"
    
    R->>L: SendRequest
    L-->>R: RateLimitError
    R->>CH: EvaluateFailure
    CH->>CC: add_deployment_to_cooldown
    Note over R: Exclude deployment during TTL
```

### Distributed Cooldown Tracking

In multi-worker or HA deployments, cooldown state synchronizes across instances using `CooldownCache` backed by `RouterCooldowns` [litellm/router_utils/cooldown_cache.py:17-38]().

For details, see [Cooldown Management](#7.2).

Sources: [litellm/router_utils/fallback_event_handlers.py:57-62](), [litellm/router_utils/cooldown_cache.py:17-39]()

---

## High Availability Setup

LiteLLM Proxy is designed to be deployed in HA configurations that support zero downtime and load distribution across multiple worker processes or instances.

### Shared State via Redis and Rust Health Callbacks

Key points for production-grade HA deployment:
- **Global Cooldown Coordination:** Centralized cooldown info via `CooldownCache` and `RouterCooldowns` ensures all proxy instances avoid unhealthy deployments simultaneously [litellm/router_utils/cooldown_cache.py:17-23]().
- **Health Callbacks:** `RustHealthCallbacks` manage deployment success and failure metrics reported to the core bridge [litellm/router_rust/surface/health.py:140-145]().

For details, see [High Availability Setup](#7.3).

Sources: [litellm/router_utils/cooldown_cache.py:17-23](), [litellm/router_rust/surface/health.py:140-145]()

---

# Links to Child Pages

- See [Fallbacks, Retries, and Exception Mapping](#7.1) for an in-depth description of fallback strategies, retry policies, and exception translation.
- See [Cooldown Management](#7.2) for detailed architecture and logic behind the deployment cooldown system, including dual-cache design and error tracking.
- See [High Availability Setup](#7.3) for deployment best practices covering multi-worker configuration, Redis state sharing, health app segregation, and supervisord integration.

---

# Mermaid Diagrams Bridging Concepts to Code

## Reliability Workflow Mapping Between Concepts and Code

```mermaid
graph LR
    A["ClientRequest"]
    B["Routeracompletion"]
    C["get_available_deployment"]
    D["async_get_cooldown_deployments"]
    E["litellm.completion"]
    F["exception_type"]
    G["run_async_fallback"]
    H["_trigger_cooldown_for_failed_deployment"]
    I["CooldownCache"]
    J["RouterCooldowns"]

    A --> B --> C --> D --> E --> F
    F -->|"FallbackAvailable"| G
    F -->|"Failure"| H --> I --> J
    D -.-> I
```

## Fallback and Cooldown Error Handling Flow Seats in Codebase

```mermaid
flowchart TB
    subgraph "FallbackManagement"
        FallbackConfig["RouterSettings"]
        runFallback["run_async_fallback"]
    end

    subgraph "CooldownSystem"
        FailureDetection["_trigger_cooldown_for_failed_deployment"]
        CooldownSet["add_deployment_to_cooldown"]
        CooldownCache["CooldownCache"]
    end

    Router["Router"] --> FallbackConfig
    Router --> FailureDetection

    FailureDetection --> CooldownSet --> CooldownCache
    FallbackConfig --> runFallback --> FailureDetection
```

Sources for diagrams and mappings: [litellm/router_utils/fallback_event_handlers.py:44-62](), [litellm/router_utils/cooldown_handlers.py:138-149](), [litellm/router_utils/cooldown_cache.py:17-39](), [litellm/router_rust/surface/health.py:140-145]()

---

