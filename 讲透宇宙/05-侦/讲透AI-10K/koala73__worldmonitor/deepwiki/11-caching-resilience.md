<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 11 Caching & Resilience · fetched 2026-11-19 -->

# Caching & Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [e2e/circuit-breaker-persistence.spec.ts](e2e/circuit-breaker-persistence.spec.ts)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/components/EconomicPanel.ts](src/components/EconomicPanel.ts)
- [src/components/MarketPanel.ts](src/components/MarketPanel.ts)
- [src/components/TechReadinessPanel.ts](src/components/TechReadinessPanel.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/economic/index.ts](src/services/economic/index.ts)
- [src/services/market/index.ts](src/services/market/index.ts)
- [src/services/persistent-cache.ts](src/services/persistent-cache.ts)
- [src/services/storage.ts](src/services/storage.ts)
- [src/utils/circuit-breaker.ts](src/utils/circuit-breaker.ts)
- [src/utils/storage-quota.ts](src/utils/storage-quota.ts)
- [src/workers/vector-db.ts](src/workers/vector-db.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/circuit-breaker-persistent-stale-ceiling.test.mts](tests/circuit-breaker-persistent-stale-ceiling.test.mts)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/market-quote-cache-keying.test.mjs](tests/market-quote-cache-keying.test.mjs)
- [tests/market-service-symbol-casing.test.mjs](tests/market-service-symbol-casing.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/tech-readiness-circuit-breakers.test.mjs](tests/tech-readiness-circuit-breakers.test.mjs)

</details>



This page provides an overview of the multi-tier caching strategy, circuit breaker patterns, and resilience mechanisms that keep the system operational under degraded conditions. The system continuously polls 50+ external data sources and employs layered defenses to handle failures gracefully without visible degradation.

---

## Overview

Four complementary resilience mechanisms work together to ensure data availability:

| Mechanism | Primary Implementation | Purpose |
|---|---|---|
| Multi-tier caching | Upstash Redis + IndexedDB + in-memory | Serve stale data during upstream outages |
| Circuit breakers | `createCircuitBreaker` [src/utils/circuit-breaker.ts:13]() | Stop retrying broken endpoints; auto-recover after cooldown |
| Railway relay fallback | [scripts/ais-relay.cjs:1-120]() | Route around blocked IPs; provide alternative data paths |
| Data freshness monitoring | [api/health.js:15-144]() | Detect and surface when data is too stale to trust |

---

## Multi-Tier Caching Strategy

The system employs five caching tiers with distinct scopes and eviction policies.

**Resilience Architecture — Request Path with Fallback Layers**

```mermaid
flowchart TD
    Client["DataLoaderManager\nsrc/app/data-loader.ts"]
    
    subgraph "Circuit Breaker Layer"
        CB["CircuitBreaker Instance\nstate: closed | open | half-open\nfailures counter\ncooldownUntil timestamp"]
    end
    
    subgraph "Cache Tiers (fastest → slowest)"
        MEM["In-Memory Cache\nhydrationCache Map\nsrc/services/bootstrap.ts"]
        IDB["IndexedDB / PersistentCache\nsrc/services/persistent-cache.ts\n24h stale ceiling"]
        REDIS["Upstash Redis (Edge)\napi/bootstrap.js\nFAST/SLOW tiers"]
        RAIL["Railway Relay\nscripts/ais-relay.cjs\nOREF/Telegram/AIS\nbackup for blocked IPs"]
    end
    
    subgraph "External Sources"
        EDGE["Vercel Edge Functions\napi/bootstrap.js\nRPC handlers"]
        RSS["RSS Feeds\nscripts/ais-relay.cjs\nRSS_ALLOWED_DOMAINS"]
        AIS["AISStream WebSocket\nUPSTREAM_QUEUE_HARD_CAP"]
    end
    
    subgraph "Monitoring"
        HEALTH["Health API\napi/health.js\nBOOTSTRAP_KEYS monitoring"]
        SH["Seed Health\napi/seed-health.js\nSEED_DOMAINS interval tracking"]
    end
    
    Client -->|"execute()"| CB
    CB -->|"state=open"| MEM
    MEM -->|"miss"| IDB
    CB -->|"state=closed"| EDGE
    EDGE -->|"timeout/error"| CB
    CB -->|"failures >= max"| IDB
    IDB -->|"cache miss"| EDGE
    EDGE -->|"success"| REDIS
    RAIL --> RSS
    RAIL --> AIS
    REDIS --> HEALTH
    RAIL --> HEALTH
```

**Key Caching Mechanisms:**
- **Bootstrap Hydration** [api/bootstrap.js:37-42](): On startup, the client fetches data categorized into `FAST_KEYS` and `SLOW_KEYS` from the Edge.
- **On-Demand Hydration** [src/services/bootstrap.ts:91-116](): Keys not in tiers are fetched individually via `?keys=<name>&public=1` to leverage CDN caching without loading the full tier.
- **Persistent Cache** [src/services/bootstrap.ts:158-167](): A unified interface that hydrates the in-memory cache from persistent storage (`IndexedDB` on web or native filesystem on desktop).
- **Edge Cache Tiers** [api/bootstrap.js:47-54](): Vercel Edge Functions use `TIER_CACHE` for browsers and `TIER_CDN_CACHE` for Vercel's CDN, with tiers ranging from `fast` (600s s-maxage) to `slow` (7200s s-maxage).

For details, see [Multi-Tier Caching Strategy](#11.1).

Sources: [api/bootstrap.js:37-54](), [src/services/bootstrap.ts:91-116](), [src/services/bootstrap.ts:158-167]()

---

## Circuit Breaker Pattern

The `createCircuitBreaker` utility is used extensively in data services like Economic [src/services/economic/index.ts:33-82]() and Market [src/services/market/index.ts:31-38]() to prevent the system from repeatedly hammering broken endpoints.

**Circuit Breaker State Machine**

```mermaid
stateDiagram-v2
    [*] --> closed
    
    closed --> open : "failures >= maxFailures\n(Default: 2)"
    
    open --> half_open : "now >= cooldownUntil\n(Default: 5 min)"
    
    half_open --> closed : "Request succeeds\nreset failures=0"
    half_open --> open : "Request fails\nincrement failures\nreset cooldown"
    
    closed --> closed : "Success: reset failures\nFailure: increment failures"
    
    note right of open
        Bypass upstream call.
        Return:
        1. In-memory LRU cache
        2. Hydrate from IndexedDB
        3. Empty Fallback
    end note
```

**Implementation Details:**
- **Persistence:** Breakers like `fredBatchBreaker` opt-in to `persistCache: true` [src/services/economic/index.ts:60](), which saves successful results to `PersistentCache`.
- **Custom TTLs:** Different breakers define specific `cacheTtlMs`, such as 15 minutes for FRED [src/services/economic/index.ts:60]() versus 4 hours for EU Gas Storage [src/services/economic/index.ts:66]().
- **Stale-on-Error Fallback:** When a request fails, the system returns the last good cached value while the circuit remains open.

For details, see [Circuit Breakers & Error Handling](#11.2).

Sources: [src/services/economic/index.ts:33-82](), [src/utils/circuit-breaker.ts:13]()

---

## Resilience Patterns

Beyond circuit breakers and caching, the system employs several specialized resilience patterns:

### Backpressure Control (AIS Relay)
The Railway AIS relay manages upstream data flow with three thresholds [scripts/ais-relay.cjs:65-76]():
- `UPSTREAM_QUEUE_HIGH_WATER` (4000): Signal to pause upstream.
- `UPSTREAM_QUEUE_LOW_WATER` (1000): Signal to resume.
- `UPSTREAM_QUEUE_HARD_CAP` (8000): Absolute limit before dropping messages.

### Request Coalescing
The `ensureHydrated` function [src/services/bootstrap.ts:75-116]() uses an `onDemandInflight` Map to coalesce multiple concurrent requests for the same key into a single upstream fetch, preventing redundant network calls.

### Desktop Sidecar Fallback
In Tauri desktop mode, the system can route cache requests to a local sidecar [src/services/runtime.ts:106](), providing a bridge between the web runtime and native storage.

Sources: [scripts/ais-relay.cjs:65-76](), [src/services/bootstrap.ts:75-116]()

---

## Data Freshness Monitoring

The system monitors data freshness via the `health.js` and `seed-health.js` endpoints, tracking the last successful update of critical keys.

**Reliability Stack — Code Entity Map**

```mermaid
flowchart TD
    EXT["External APIs\nAIS / OpenSky / Market / Conflict\n...50+ sources"]

    subgraph "Resilience Logic"
        CB["CircuitBreaker\nsrc/utils/circuit-breaker.ts\nexecute() / persistCache"]
        REDIS["Redis Helpers\napi/_upstash-json.js\nredisPipeline()"]
    end

    subgraph "Cache Layers"
        MEM["In-Memory Map\nsrc/services/bootstrap.ts\nhydrationCache"]
        IDB["PersistentCache\nsrc/services/persistent-cache.ts"]
        R_DATA["Upstash Redis\napi/bootstrap.js\nBOOTSTRAP_KEYS"]
    end

    subgraph "Observability"
        HEALTH["Health API\napi/health.js\nBOOTSTRAP_KEYS / compact=1"]
        SH["Seed Health\napi/seed-health.js\nSEED_DOMAINS / intervalMin"]
    end

    EXT -->|"wrapped calls"| CB
    CB -->|"fetch"| REDIS
    CB -->|"persist"| IDB
    REDIS -->|"GET/SET"| R_DATA
    R_DATA -->|"monitoring"| HEALTH
    R_DATA -->|"interval tracking"| SH
```

**Freshness Monitoring:**
- **Health Registry:** `api/health.js` maintains a registry of `BOOTSTRAP_KEYS` [api/health.js:71-144]() to track the global state of the data pipeline.
- **Seeding Health:** `api/seed-health.js` tracks the health of cron-based seeders using `SEED_DOMAINS` and `intervalMin` [api/seed-health.js:19-86]().
- **Compact Snapshots:** To reduce egress, `health.js` provides a `compact=1` parameter that returns only problem entries and summary status [api/health.js:28-43]().

For details, see [Data Freshness Monitoring](#11.3).

Sources: [api/health.js:71-144](), [api/seed-health.js:19-86]()

---

## State Persistence & Recovery

Persistence ensures that the dashboard remains functional across page reloads and browser restarts.

| Data Type | Storage Implementation | Managed by |
|---|---|---|
| Large Data Blobs | `IndexedDB` / `PersistentCache` | [src/services/persistent-cache.ts]() |
| Circuit Breaker State | In-Memory / `PersistentCache` | [src/services/economic/index.ts:33-82]() |
| Story Tracking | Redis Hashes/Sets | [server/_shared/cache-keys.ts:13-32]() |
| Simulation Artifacts | Redis Pointers | [server/_shared/cache-keys.ts:65-67]() |

**Persistence Keys:**
- **Story Tracking:** Uses `STORY_TRACK_KEY_PREFIX` [server/_shared/cache-keys.ts:13]() with a 7-day TTL [server/_shared/cache-keys.ts:57]().
- **Risk Scores:** Cached with `CII_RISK_SCORE_CACHE_KEYS` [server/_shared/cache-keys.ts:73-77]() to ensure cross-session stability of country instability scores.

For details, see [State Persistence & Recovery](#11.4).

Sources: [server/_shared/cache-keys.ts:13-77](), [src/services/persistent-cache.ts]()

---

