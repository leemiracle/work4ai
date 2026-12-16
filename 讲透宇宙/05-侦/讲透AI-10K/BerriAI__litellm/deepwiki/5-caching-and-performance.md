<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 5 Caching and Performance · fetched 2026-11-19 -->

# Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/caching/Readme.md](litellm/caching/Readme.md)
- [litellm/caching/__init__.py](litellm/caching/__init__.py)
- [litellm/caching/_embedding_router.py](litellm/caching/_embedding_router.py)
- [litellm/caching/caching.py](litellm/caching/caching.py)
- [litellm/caching/caching_handler.py](litellm/caching/caching_handler.py)
- [litellm/caching/qdrant_semantic_cache.py](litellm/caching/qdrant_semantic_cache.py)
- [litellm/caching/redis_semantic_cache.py](litellm/caching/redis_semantic_cache.py)
- [litellm/caching/valkey_semantic_cache.py](litellm/caching/valkey_semantic_cache.py)
- [litellm/integrations/opentelemetry_utils/base_otel_llm_obs_attributes.py](litellm/integrations/opentelemetry_utils/base_otel_llm_obs_attributes.py)
- [litellm/llms/anthropic/messages/native/response_cache.py](litellm/llms/anthropic/messages/native/response_cache.py)
- [litellm/proxy/mcp_server/oauth_issuer_stamp_backfill.py](litellm/proxy/mcp_server/oauth_issuer_stamp_backfill.py)
- [litellm/proxy/plugin_routes.py](litellm/proxy/plugin_routes.py)
- [litellm/types/caching.py](litellm/types/caching.py)
- [tests/unit/caching/test_caching_handler.py](tests/unit/caching/test_caching_handler.py)
- [tests/unit/llms/anthropic/messages/native/test_response_cache.py](tests/unit/llms/anthropic/messages/native/test_response_cache.py)
- [tests/unit/llms/edenai/conftest.py](tests/unit/llms/edenai/conftest.py)
- [tests/unit/llms/sail/conftest.py](tests/unit/llms/sail/conftest.py)
- [tests/unit/proxy/test_plugin_routes.py](tests/unit/proxy/test_plugin_routes.py)
- [tests/unit/router_strategy/test_budget_limiter_hotpath.py](tests/unit/router_strategy/test_budget_limiter_hotpath.py)

</details>



## Purpose and Scope

This page offers a high-level overview of LiteLLM’s caching system, a core capability designed to reduce operational costs and improve response latency by reusing previously computed LLM responses rather than issuing duplicate external API calls [litellm/caching/caching_handler.py:1-15](). When a request can be matched to a cached entry, the system returns the cached response immediately.

As a parent page, it introduces the core architecture, supported cache backends, and dynamic control features. Deeper technical details and implementation specifics are covered in the following child pages:

- [Caching System Architecture](#5.1) — In-depth explanation of cache types (in-memory, disk, Redis, object stores like S3 and GCS), the decision flow for cache use, and the `Cache` class hierarchy.
- [Redis Integration and Semantic Caching](#5.2) — Detailed Redis setup options including cluster and Sentinel modes, Google Cloud IAM authentication, semantic caching using vector similarity, and Redis connection pooling.
- [Dynamic Cache Controls](#5.3) — Documentation of per-request cache control directives (`no-cache`, `no-store`, TTL overrides, namespaces), management APIs for cache settings, and cache invalidation workflows.

For provider-native prompt caching (e.g., Anthropic and Gemini), refer to the [Prompt Caching](#8.2) documentation.

Sources: [litellm/caching/caching_handler.py:1-15](), [litellm/caching/caching.py:101-160]()

---

## Caching System Architecture Overview

All LiteLLM caching operations are funneled through the `LLMCachingHandler` (`litellm/caching/caching_handler.py`), which manages the logic to consult and update multiple caching backends depending on configuration and request context [litellm/caching/caching_handler.py:8-15](). The main user-level interface for configuring caching options is the `Cache` class (`litellm/caching/caching.py`), which orchestrates which underlying cache implementation is active based on cache type and parameters [litellm/caching/caching.py:128-169](). The selectable cache types are enumerated in `LiteLLMCacheType` [litellm/types/caching.py:10-19]().

Backend cache implementations include:
- **In-memory Cache:** `InMemoryCache` (`litellm/caching/in_memory_cache.py`) for ultra low-latency local storage.
- **Redis Caches:** `RedisCache` (`litellm/caching/redis_cache.py`) and `RedisClusterCache` (`litellm/caching/redis_cluster_cache.py`) for distributed state.
- **Semantic Caches:** `RedisSemanticCache` (`litellm/caching/redis_semantic_cache.py`), `ValkeySemanticCache` (`litellm/caching/valkey_semantic_cache.py`), and `QdrantSemanticCache` (`litellm/caching/qdrant_semantic_cache.py`) for approximate vector-indexed prompt matching.
- **Object Storage & Disk:** `S3Cache` (`litellm/caching/s3_cache.py`), `GCSCache` (`litellm/caching/gcs_cache.py`), and `AzureBlobCache` (`litellm/caching/azure_blob_cache.py`).

### Diagram: Cache System Entity Mapping (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace: Request Routing"
        A["RequestFacadeHandler"]
    end

    subgraph "CodeEntitySpace: Handlers and Facades"
        B["LLMCachingHandler<br/>litellm/caching/caching_handler.py"]
        C["CacheManager<br/>litellm/caching/caching.py"]
    end

    subgraph "CodeEntitySpace: Storage Backends"
        D["InMemoryCache<br/>litellm/caching/in_memory_cache.py"]
        E["RedisCache<br/>litellm/caching/redis_cache.py"]
        F["RedisSemanticCache<br/>litellm/caching/redis_semantic_cache.py"]
        G["ValkeySemanticCache<br/>litellm/caching/valkey_semantic_cache.py"]
        H["QdrantSemanticCache<br/>litellm/caching/qdrant_semantic_cache.py"]
        I["S3Cache<br/>litellm/caching/s3_cache.py"]
        J["GCSCache<br/>litellm/caching/gcs_cache.py"]
        K["AzureBlobCache<br/>litellm/caching/azure_blob_cache.py"]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
```

For a thorough deep dive including the class hierarchy and cache decision logic, see [Caching System Architecture](#5.1).

Sources: [litellm/caching/caching_handler.py:8-15](), [litellm/caching/caching.py:128-169](), [litellm/types/caching.py:10-19](), [litellm/caching/__init__.py:1-10]()

---

## DualCache Tiered Caching

LiteLLM supports a tiered cache approach using the `DualCache` class (`litellm/caching/dual_cache.py`, re-exported in `litellm/caching/caching.py`) which writes to and reads from both an in-memory L1 cache (`InMemoryCache`) and a Redis L2 cache (`RedisCache`) [litellm/caching/caching.py:38-39]() — [litellm/caching/dual_cache.py:1-176](). 

- Reads first consult the in-memory cache; a hit returns immediately.
- Misses then query Redis. If Redis yields a hit, the in-memory cache is backfilled with the result for future requests.
- Writes update both caches simultaneously to keep layers consistent.

### Diagram: DualCache Read/Write Flow (Natural Language to Code Entity Space)

```mermaid
sequenceDiagram
    participant Caller as "LLMCompletionAPI<br/>litellm.completion"
    participant DC as "DualCache<br/>litellm/caching/dual_cache.py"
    participant L1 as "InMemoryCache<br/>litellm/caching/in_memory_cache.py"
    participant L2 as "RedisCache<br/>litellm/caching/redis_cache.py"

    Caller->>DC: async_get_cache(key)
    DC->>L1: async_get_cache(key)
    alt L1 Hit
        L1-->>DC: Return Cached Payload
        DC-->>Caller: Return Cached Payload
    else L1 Miss
        DC->>L2: async_get_cache(key)
        alt L2 Hit
            L2-->>DC: Return Cached Payload
            DC->>L1: async_set_cache(backfill)
            DC-->>Caller: Return Cached Payload
        else L2 Miss
            L2-->>DC: None
            DC-->>Caller: None
        end
    end
```

For more details on TTL propagation, batch request coalescing, and error handling in `DualCache`, refer to [Caching System Architecture](#5.1).

Sources: [litellm/caching/caching.py:38-39](), [litellm/caching/dual_cache.py:1-176]()

---

## Redis Integration and Semantic Caching

For environments requiring distributed caching accessible by multiple processes or machines, Redis-based backends are available [litellm/caching/redis_cache.py:1-9](). Classes such as `RedisCache` and `RedisClusterCache` wrap redis-py clients and implement robust failure handling, including circuit breakers [litellm/caching/redis_cache.py:33-45]().

LiteLLM also provides semantic caching layers—`RedisSemanticCache` (`litellm/caching/redis_semantic_cache.py`), `ValkeySemanticCache` (`litellm/caching/valkey_semantic_cache.py`), and `QdrantSemanticCache` (`litellm/caching/qdrant_semantic_cache.py`)—that use embedded vector representations of prompts for approximate matching [litellm/caching/redis_semantic_cache.py:1-56](), [litellm/caching/valkey_semantic_cache.py:1-48](), [litellm/caching/qdrant_semantic_cache.py:1-56](). This approach caches semantically similar prompts instead of requiring exact string equivalence.

For extensive details on Redis cluster topologies, IAM authentication, semantic cache similarity parameters, and connection pooling, see the child page [Redis Integration and Semantic Caching](#5.2).

Sources: [litellm/caching/redis_cache.py:1-9](), [litellm/caching/redis_semantic_cache.py:1-56](), [litellm/caching/valkey_semantic_cache.py:1-48](), [litellm/caching/qdrant_semantic_cache.py:1-56]()

---

## Dynamic Cache Controls

LiteLLM supports dynamic, per-request cache behavior customization through the `DynamicCacheControl` type defined in `litellm/types/caching.py` [litellm/types/caching.py:99-114](). These controls enable fine-grained tuning of caching strategies per invocation:

- **`no-cache`**: Forces a fresh LLM API call, bypassing any cached response on read [litellm/types/caching.py:110]().
- **`no-store`**: Inhibits storing the response in the cache backend while allowing reads [litellm/types/caching.py:112]().
- **`ttl` / `s-maxage`**: Overrides the time-to-live duration for the cached entry [litellm/types/caching.py:103-108]().
- **`namespace`**: Applies logical key grouping and multi-tenant cache isolation [litellm/types/caching.py:105]().

Additionally, the LiteLLM proxy server exposes management endpoints under `/cache/settings` for inspecting and modifying global cache parameters and invalidating entries.

For comprehensive patterns, workflows, and integration instructions, see the dedicated child page [Dynamic Cache Controls](#5.3).

Sources: [litellm/types/caching.py:99-114]()

---

*This page serves as a gateway to detailed information about LiteLLM's caching and performance optimizations, enabling users and developers to select, configure, and operate caches effectively.*

---

