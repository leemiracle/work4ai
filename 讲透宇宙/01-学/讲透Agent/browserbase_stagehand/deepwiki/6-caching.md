<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 6 Caching · fetched 2026-11-13 -->

# Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

Stagehand v4 features a caching architecture designed to provide deterministic replay and cost reduction. By storing LLM inference results and action sequences, Stagehand enables instant execution on subsequent identical requests, significantly reducing token consumption and improving execution performance.

The caching system operates across three primary layers:
1. **Browserbase Server-Side Cache:** Managed server-side caching for `act()`, `observe()`, and `extract()` [packages/extension/services/cacheService.ts:22-31]().
2. **Observe+Act Deterministic Pattern:** Passing `observe()` Action objects directly into `act()` to skip re-inference [packages/extension/services/observeService.ts:36-84]().
3. **Self-Healing and Cache Invalidation:** Automated recovery when cached actions fail, along with cache invalidation strategies [packages/extension/services/actService.ts:41]().

For details on individual systems, see:
- [Browserbase Server-Side Cache](#6.1) — Managed server-side caching for act/observe/extract: enabling, cache key construction, hit behavior.
- [Observe+Act Deterministic Pattern](#6.2) — Passing observe() Action objects into act() to skip re-inference and when to use it.
- [Self-Healing and Cache Invalidation](#6.3) — selfHeal behavior when cached actions fail, cache invalidation, resilient automation best practices.

---

## Caching Architecture Overview

Stagehand's caching strategy bridges the gap between natural language instructions and deterministic browser execution via configuration options and runtime data structures defined in `cacheService.ts` [packages/extension/services/cacheService.ts:1-196]().

### Caching System Components

| Component | Role | Reference |
| :--- | :--- | :--- |
| `CacheContext` | Holds session ID, cache client, and default caching preferences [packages/extension/services/cacheService.ts:44-54](). | [packages/extension/services/cacheService.ts:44-54]() |
| `buildCacheContext()` | Initializes the cache context from session initialization parameters [packages/extension/services/cacheService.ts:62-73](). | [packages/extension/services/cacheService.ts:62-73]() |
| `buildActCacheData()` | Constructs cache payload data for `act()` requests [packages/extension/services/cacheService.ts:84-94](). | [packages/extension/services/cacheService.ts:84-94]() |
| `buildObserveCacheData()` | Constructs cache payload data for `observe()` requests [packages/extension/services/cacheService.ts:96-106]() | [packages/extension/services/cacheService.ts:96-106]() |
| `buildExtractCacheData()` | Constructs cache payload data for `extract()` requests [packages/extension/services/cacheService.ts:108-119]() | [packages/extension/services/cacheService.ts:108-119]() |
| `normalizeCachedActions()` | Rebuilds well-formed `Action` arrays from Redis round-tripped data [packages/extension/services/cacheService.ts:136-153](). | [packages/extension/services/cacheService.ts:136-153]() |

**Sources:**
* [packages/extension/services/cacheService.ts:44-119, 136-153]()

### Natural Language to Code Entity Mapping

This diagram illustrates how user-provided natural language instructions are processed through the caching subsystem and mapped to code entities.

Title: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Instruction["Natural Language Instruction (e.g. 'click submit')"]
        NL_Variables["Variables ({ accountEmail })"]
    end

    subgraph "Code_Entity_Space"
        SDK_Act["actService.act()"]
        SDK_Observe["observeService.observe()"]
        SDK_Extract["extractService.extract()"]
        CacheSvc["cacheService.withCache()"]
        BuildData["buildActCacheData / buildObserveCacheData / buildExtractCacheData"]
        CacheClient["CacheClient (clients/cacheClient.ts)"]
    end

    subgraph "Storage_And_Execution"
        RedisCache["Redis Server-Side Cache"]
        LLMInf["inference.act / observe / extract"]
    end

    NL_Instruction --> SDK_Act
    NL_Instruction --> SDK_Observe
    NL_Instruction --> SDK_Extract
    NL_Variables --> SDK_Act

    SDK_Act --> CacheSvc
    SDK_Observe --> CacheSvc
    SDK_Extract --> CacheSvc

    CacheSvc --> BuildData
    BuildData --> CacheClient
    CacheClient --> RedisCache

    RedisCache -- "Cache HIT" --> CacheSvc
    RedisCache -- "Cache MISS" --> LLMInf
    LLMInf --> CacheSvc
```
Sources:
* [packages/extension/services/actService.ts:123-150]()
* [packages/extension/services/cacheService.ts:22-31, 84-119]()
* [packages/extension/services/extractService.ts:81-95]()
* [packages/extension/services/observeService.ts:63-83]()

### Observe and Act Deterministic Pipeline

This second diagram details how observe actions bypass LLM inference during execution.

Title: Observe and Act Deterministic Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Observe["Observe Instruction"]
        NL_Act["Act Instruction / Action Object"]
    end

    subgraph "Code_Entity_Space"
        ObserveSvc["observeService.observe()"]
        Normalize["cacheService.normalizeCachedActions()"]
        ActSvc["actService.act()"]
        DeterministicAct["takeDeterministicAction()"]
    end

    NL_Observe --> ObserveSvc
    ObserveSvc --> Normalize
    Normalize --> NL_Act
    NL_Act --> ActSvc
    ActSvc --> DeterministicAct
```
Sources:
* [packages/extension/services/observeService.ts:36-84]()
* [packages/extension/services/cacheService.ts:136-153]()
* [packages/extension/services/actService.ts:104-113]()

---

## Detailed Subsystems

### 6.1 Browserbase Server-Side Cache
Managed server-side caching for `act()`, `observe()`, and `extract()`. The runtime owns the CDP connection and ships raw accessibility trees alongside request parameters to the Stagehand API server, which computes cache keys and manages Redis storage [packages/extension/services/cacheService.ts:22-31]().

For details, see [Browserbase Server-Side Cache](#6.1).

Sources:
* [packages/extension/services/cacheService.ts:22-31]()

### 6.2 Observe+Act Deterministic Pattern
Passing `observe()` Action objects directly into `act()` to skip re-inference. This pattern allows developers to inspect or hardcode action sequences (selectors, methods, arguments) so that execution bypasses LLM inference entirely [packages/extension/services/observeService.ts:36-84]().

For details, see [Observe+Act Deterministic Pattern](#6.2).

Sources:
* [packages/extension/services/observeService.ts:36-84]()

### 6.3 Self-Healing and Cache Invalidation
The `selfHeal` mechanism handles situations where cached actions fail during execution by re-running inference on the updated DOM state [packages/extension/services/actService.ts:41](). Cache invalidation ensures stale entries do not break automated workflows.

For details, see [Self-Healing and Cache Invalidation](#6.3).

Sources:
* [packages/extension/services/actService.ts:41]()

---

# Summary

Stagehand’s caching architecture combines server-side managed caching, observe+act deterministic replay patterns, and automated self-healing to achieve cost reduction and high reliability.

---

# See Also

- [Browserbase Server-Side Cache](#6.1)
- [Observe+Act Deterministic Pattern](#6.2)
- [Self-Healing and Cache Invalidation](#6.3)

---

