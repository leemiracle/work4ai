<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 3 Routing Engine · fetched 2026-11-19 -->

# Routing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/01-rest-api.md](docs/api/01-rest-api.md)
- [server/src/__tests__/lib/task-type.test.ts](server/src/__tests__/lib/task-type.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/__tests__/routes/settings-task-weight-share.test.ts](server/src/__tests__/routes/settings-task-weight-share.test.ts)
- [server/src/__tests__/services/model-listing-execution-status.test.ts](server/src/__tests__/services/model-listing-execution-status.test.ts)
- [server/src/__tests__/services/router-bandit.test.ts](server/src/__tests__/services/router-bandit.test.ts)
- [server/src/__tests__/services/router-task-type.test.ts](server/src/__tests__/services/router-task-type.test.ts)
- [server/src/__tests__/services/scoring.test.ts](server/src/__tests__/services/scoring.test.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/lib/task-type.ts](server/src/lib/task-type.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/routes/settings.ts](server/src/routes/settings.ts)
- [server/src/services/model-listing.ts](server/src/services/model-listing.ts)
- [server/src/services/router.ts](server/src/services/router.ts)
- [server/src/services/scoring.ts](server/src/services/scoring.ts)

</details>



The Routing Engine is the core decision-making layer of FreeLLMAPI. It selects the optimal provider and model for every incoming request based on availability, performance history, and user-defined strategies. Instead of a static configuration, the engine dynamically adjusts to provider outages, rate limits, and token budgets in real-time.

As a parent page, this section provides a high-level overview of how requests are routed across providers, while detailed implementations for specific routing concerns are covered in the child pages.

Sources: [server/src/services/router.ts:1-160]()

## System Overview

The engine evaluates a **Fallback Chain**—a prioritized list of models derived from the global catalog, configured API keys, and active profiles [server/src/services/router.ts:151-170](). When a request arrives, the engine filters this chain against request requirements (such as vision support, tool-calling, or context window limits) and applies scoring strategies to select the best candidate.

### Request Routing Flow

The following diagram illustrates the transition from an API request to the specific code entities that resolve it, bridging natural language input to concrete service modules.

**Routing Logic to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language / API Space"
        APIRequest["POST /v1/chat/completions"]
        APIRequest --> routeRequestCall["routeRequest()"]
    end

    subgraph "Routing Engine (Code Space)"
        routeRequestCall -- "server/src/services/router.ts" --> ScoringStrategy["Scoring Strategy (Bandit/Manual)"]
        ScoringStrategy -- "server/src/services/scoring.ts" --> CanMakeRequest["canMakeRequest()"]
        CanMakeRequest -- "server/src/services/ratelimit.ts" --> GetProvider["getProvider()"]
        GetProvider -- "server/src/providers/index.ts" --> BaseProviderInstance["BaseProvider Instance"]
    end

    subgraph "Execution Space"
        BaseProviderInstance --> RunFallbackLoop["runFallbackLoop()"]
        RunFallbackLoop -- "server/src/lib/fallback-loop.ts" --> UpstreamAPICall["Upstream API Call"]
    end
```
Sources: [server/src/services/router.ts:1-50](), [server/src/providers/index.ts:1-10](), [server/src/services/ratelimit.ts:6-17](), [server/src/services/scoring.ts:25-54]()

## Core Routing Concerns

The routing architecture is divided into four modular subsystems, each detailed in its respective child page:

1.  **Fallback Chain, Routing Strategies & Profiles** (#3.1) — Covers how the fallback chain is built, routing strategies, Multi-Armed Bandit scoring via Thompson sampling, task-type weighting, and named profiles. For details, see [Fallback Chain, Routing Strategies & Profiles](#3.1).
2.  **Rate Limiting & Cooldown Ledger** (#3.2) — Sliding-window rate-limit tracking (RPM/RPD/TPM/TPD), cooldown ladder execution, dynamic limit discovery, and provider-wide daily caps. For details, see [Rate Limiting & Cooldown Ledger](#3.2).
3.  **Fallback Loop & Error Classification** (#3.3) — The `runFallbackLoop` control-flow engine handling serial retries, error taxonomy, wall-clock budgets, and auth key rotation. For details, see [Fallback Loop & Error Classification](#3.3).
4.  **Sticky Sessions & Context Handoff** (#3.4) — Multi-turn conversation pinning via `X-Session-Id`, reasoning memory preservation, and automated system message injection on model switches. For details, see [Sticky Sessions & Context Handoff](#3.4).

Sources: [server/src/services/router.ts:19-28](), [server/src/services/scoring.ts:25-54]()

## The Routing Decision Matrix

The core `routeRequest` function performs validation steps across candidates before dispatch [server/src/services/router.ts:1-50]():

| Step | Entity / Function | Responsibility |
| :--- | :--- | :--- |
| **Filter** | `context_window` | Skips models where estimated prompt tokens exceed the window limit |
| **Validate** | `supports_vision` | Ensures the model supports multimodal image inputs if present |
| **Check** | `isOnCooldown` | Excludes models currently cooling down from recent 429 responses [server/src/services/ratelimit.ts:8]() |
| **Guardrail** | `canUseTokens` | Rejects models if projected consumption violates RPD/TPD limits [server/src/services/ratelimit.ts:11]() |
| **Score** | `combineScore` | Computes final weights across Intelligence, Speed, and Reliability [server/src/services/scoring.ts:23]() |

### Database-Driven Routing Resolution

The routing engine queries SQLite persistence tables to assemble candidate chains and calculate runtime scores.

**Database-Driven Routing Resolution**
```mermaid
graph LR
    subgraph "Database (SQLite Storage)"
        ModelsTable["models (table)"]
        FallbackConfigTable["fallback_config (table)"]
        ApiKeysTable["api_keys (table)"]
        ProfileModelsTable["profile_models (table)"]
    end

    subgraph "Execution & Logic (server/src/services/router.ts)"
        DatabaseQueries["Database Queries"]
        ScoringCalculation["Scoring & Bandit Calculation"]
        RouteResultDispatchTarget["RouteResult Dispatch Target"]
        SummarizeExhaustion["summarizeExhaustion()"]
    end

    ModelsTable --> DatabaseQueries
    FallbackConfigTable --> DatabaseQueries
    ApiKeysTable --> DatabaseQueries
    ProfileModelsTable --> DatabaseQueries

    DatabaseQueries --> ScoringCalculation
    ScoringCalculation --> RouteResultDispatchTarget
    RouteResultDispatchTarget -- "Empty Pool" --> SummarizeExhaustion
```
Sources: [server/src/services/router.ts:1-150]()

## Diagnostics and Exhaustion

When no models are available to serve a request, the engine throws a `RouteError` containing per-model disposition diagnostics [server/src/services/router.ts:47-60](). The `summarizeExhaustion` utility groups rejections into actionable buckets (such as rate limits, missing keys, or context overflow) and appends a human-readable reset ETA via `formatResetEta` [server/src/services/router.ts:62-129]().

Sources: [server/src/services/router.ts:47-129]()

---

