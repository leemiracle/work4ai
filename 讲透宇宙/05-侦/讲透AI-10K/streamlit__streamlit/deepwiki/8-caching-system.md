<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 8 Caching System · fetched 2026-11-19 -->

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [e2e_playwright/st_cache_data.py](e2e_playwright/st_cache_data.py)
- [e2e_playwright/st_cache_data_test.py](e2e_playwright/st_cache_data_test.py)
- [e2e_playwright/st_cache_resource.py](e2e_playwright/st_cache_resource.py)
- [lib/streamlit/file_util.py](lib/streamlit/file_util.py)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/__init__.py](lib/streamlit/runtime/caching/__init__.py)
- [lib/streamlit/runtime/caching/cache_data_api.py](lib/streamlit/runtime/caching/cache_data_api.py)
- [lib/streamlit/runtime/caching/cache_errors.py](lib/streamlit/runtime/caching/cache_errors.py)
- [lib/streamlit/runtime/caching/cache_resource_api.py](lib/streamlit/runtime/caching/cache_resource_api.py)
- [lib/streamlit/runtime/caching/cache_utils.py](lib/streamlit/runtime/caching/cache_utils.py)
- [lib/streamlit/runtime/caching/cached_message_replay.py](lib/streamlit/runtime/caching/cached_message_replay.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/element_mocks.py](lib/tests/streamlit/element_mocks.py)
- [lib/tests/streamlit/file_util_test.py](lib/tests/streamlit/file_util_test.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/async_cache_test.py](lib/tests/streamlit/runtime/caching/async_cache_test.py)
- [lib/tests/streamlit/runtime/caching/cache_data_api_test.py](lib/tests/streamlit/runtime/caching/cache_data_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_errors_test.py](lib/tests/streamlit/runtime/caching/cache_errors_test.py)
- [lib/tests/streamlit/runtime/caching/cache_resource_api_test.py](lib/tests/streamlit/runtime/caching/cache_resource_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_utils_test.py](lib/tests/streamlit/runtime/caching/cache_utils_test.py)
- [lib/tests/streamlit/runtime/caching/common_cache_test.py](lib/tests/streamlit/runtime/caching/common_cache_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [lib/tests/streamlit/typing/cache_types.py](lib/tests/streamlit/typing/cache_types.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)

</details>



Streamlit's caching system provides two primary decorators, `@st.cache_data` and `@st.cache_resource`, designed to optimize function execution, persist computed data, and manage long-lived resources across sessions. This document offers a high-level overview of the caching architecture. For deep technical details on cache APIs, storage backends, and error handling, see [Cache APIs & Storage](#8.1). For details on the hashing engine, custom hash functions, and large data sampling, see [Hashing Engine](#8.2).

## Architecture Overview

The caching subsystem bridges user-defined Python functions with persistent storage or in-memory caches, wrapping functions via `CachedFunc` and coordinating UI element replay through `CachedMessageReplayContext`.

Title: "CachingSystemComponentHierarchy"
```mermaid
graph TB
    subgraph "Public API [lib/streamlit/runtime/caching/__init__.py]"
        CacheDataAPI["CacheDataAPI"]
        CacheResourceAPI["CacheResourceAPI"]
    end
    
    subgraph "Core Infrastructure [lib/streamlit/runtime/caching/cache_utils.py]"
        CachedFunc["CachedFunc"]
        Cache["Cache"]
    end
    
    subgraph "Storage and Hashing [lib/streamlit/runtime/caching/]"
        DataCache["DataCache [cache_data_api.py]"]
        ResourceCache["ResourceCache [cache_resource_api.py]"]
        Hasher["_CacheFuncHasher [hashing.py]"]
    end
    
    CacheDataAPI --> CachedFunc
    CacheResourceAPI --> CachedFunc
    CachedFunc --> Cache
    Cache --> DataCache
    Cache --> ResourceCache
    CachedFunc --> Hasher
```

**Sources:** [lib/streamlit/runtime/caching/__init__.py:19-35](), [lib/streamlit/runtime/caching/cache_utils.py:112-173](), [lib/streamlit/runtime/caching/cache_data_api.py:93-160](), [lib/streamlit/runtime/caching/cache_resource_api.py:40-48]()

---

## `@st.cache_data` and `@st.cache_resource`

Streamlit splits caching into two distinct strategies depending on the nature of the cached return values:

*   **`@st.cache_data` (`CacheDataAPI`)**: Designed for data transformations, computational outputs, and database queries. It serializes return values using `pickle` so that callers always receive a safe, unmutated copy of the data [lib/streamlit/runtime/caching/cache_data_api.py:15-19](). It supports memory and local disk persistence [lib/streamlit/runtime/caching/cache_data_api.py:86]().
*   **`@st.cache_resource` (`CacheResourceAPI`)**: Designed for global singleton objects that cannot or should not be pickled, such as database connections, machine learning models, or thread pools. Objects cached with `@st.cache_resource` are shared globally across users and sessions, returning references rather than copies [lib/streamlit/runtime/caching/cache_resource_api.py:16-17]().

For detailed coverage of decorator parameters, TTL handling, cleanup callbacks, storage backends, and cached message replay, see [Cache APIs & Storage](#8.1).

**Sources:** [lib/streamlit/runtime/caching/cache_data_api.py:15-19](), [lib/streamlit/runtime/caching/cache_resource_api.py:16-17]()

---

## Hashing Engine

To determine whether a cached function call can be served from the cache, Streamlit computes unique keys for both the function itself and its input arguments using `_CacheFuncHasher` and `update_hash()` [lib/streamlit/runtime/caching/hashing.py:154-170]().

*   **Function Key**: Generated from the module name, function name, and source code [lib/streamlit/runtime/caching/cache_utils.py:483-522]().
*   **Value Key**: Generated by hashing arguments, automatically excluding arguments prefixed with a leading underscore [lib/streamlit/runtime/caching/cache_utils.py:416-481]().
*   **Specialized Handling**: Large pandas DataFrames and numpy arrays are automatically sampled to maintain hashing performance [lib/streamlit/runtime/caching/hashing.py:53-59](), and circular references are safely resolved using tracking stacks [lib/streamlit/runtime/caching/hashing.py:63-67]().

For details on custom `hash_funcs`, `_CacheFuncHasher`, sampling configurations, and `runner.cacheHashSeed`, see [Hashing Engine](#8.2).

**Sources:** [lib/streamlit/runtime/caching/hashing.py:53-67](), [lib/streamlit/runtime/caching/cache_utils.py:416-522]()

---

## Thread Safety and Cache Management

To prevent cache stampedes and race conditions when multiple sessions or threads compute values concurrently, the caching infrastructure employs synchronization primitives:

*   **Value-level Locks**: `Cache.compute_value_lock(value_key)` ensures that identical concurrent cache misses result in only a single execution [lib/streamlit/runtime/caching/cache_utils.py:148-156]().
*   **Registry Locks**: `DataCaches` and `ResourceCaches` protect internal function-cache mappings using `_caches_lock` [lib/streamlit/runtime/caching/cache_data_api.py:169](), [lib/streamlit/runtime/caching/cache_resource_api.py:128]().
*   **Clearing and Invalidation**: Caches can be cleared globally (`st.cache_data.clear()`, `st.cache_resource.clear()`) or function-wide via the `.clear()` attribute attached to decorated functions [lib/streamlit/runtime/caching/cache_utils.py:366-414]().

**Sources:** [lib/streamlit/runtime/caching/cache_utils.py:148-156](), [lib/streamlit/runtime/caching/cache_data_api.py:169](), [lib/streamlit/runtime/caching/cache_resource_api.py:128]()

---

