<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · extra page KV Cache Manager V2 · fetched 2026-11-19 -->

# KV Cache Manager V2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/CMakeLists.txt](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/CMakeLists.txt)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/blockRadixTree.cpp](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/blockRadixTree.cpp)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/blockRadixTree.h](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/blockRadixTree.h)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/config.h](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/config.h)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/eventManager.cpp](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/eventManager.cpp)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/eventManager.h](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/eventManager.h)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/exceptions.h](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/exceptions.h)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.h](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.h)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.h](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.h)
- [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/storage/config.cpp](cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/storage/config.cpp)
- [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp](cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp)
- [cpp/tests/unit_tests/batch_manager/kvCacheManagerV2StatsTest.cpp](cpp/tests/unit_tests/batch_manager/kvCacheManagerV2StatsTest.cpp)
- [docs/source/features/kvcache.md](docs/source/features/kvcache.md)
- [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py](tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py)
- [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py](tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py)
- [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py](tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py)
- [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.pyi](tensorrt_llm/runtime/kv_cache_manager_v2/__init__.pyi)
- [tensorrt_llm/runtime/kv_cache_manager_v2/_introspection.py](tensorrt_llm/runtime/kv_cache_manager_v2/_introspection.py)
- [tests/unittest/_torch/attention/sparse/glm_kpool/test_glm_kpool.py](tests/unittest/_torch/attention/sparse/glm_kpool/test_glm_kpool.py)
- [tests/unittest/_torch/executor/kv_cache/test_kv_cache_v2_scheduler.py](tests/unittest/_torch/executor/kv_cache/test_kv_cache_v2_scheduler.py)
- [tests/unittest/_torch/executor/kv_cache/test_kvcm2_integration.py](tests/unittest/_torch/executor/kv_cache/test_kvcm2_integration.py)
- [tests/unittest/_torch/executor/kv_cache/test_mamba_cache_manager.py](tests/unittest/_torch/executor/kv_cache/test_mamba_cache_manager.py)
- [tests/unittest/kv_cache_manager_v2_tests/test_kv_cache_event_manager.py](tests/unittest/kv_cache_manager_v2_tests/test_kv_cache_event_manager.py)
- [tests/unittest/kv_cache_manager_v2_tests/test_kv_cache_manager_v2.py](tests/unittest/kv_cache_manager_v2_tests/test_kv_cache_manager_v2.py)
- [tests/unittest/kv_cache_manager_v2_tests/test_nvbug_6625710.py](tests/unittest/kv_cache_manager_v2_tests/test_nvbug_6625710.py)

</details>



## Purpose and Scope

This page describes the V2 KV cache stack used by TensorRT-LLM’s PyTorch executor: its Python integration, runtime API, native C++ components and nanobind surface, scheduler, and cache-tier configuration. The available source excerpts establish the integration boundaries and selected implementation details; they do not include the full radix-tree, storage-manager, or CUDA virtual-memory implementations. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:39-105]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22]()

Sources: [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:39-105](); [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22]()

---

## 1. Python Runtime and Core KV Cache Manager

### Overview

The PyTorch executor’s `kv_cache_manager_v2.py` is the integration layer between request and scheduler state and the V2 runtime manager. It imports the runtime `KVCacheManager` and `KVCacheManagerConfig` under the aliases `KVCacheManagerPy` and `KVCacheManagerConfigPy`, along with cache descriptors, lifecycle and tier types, event/statistics helpers, and cache exceptions. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:65-105]()

The executor module also imports `KvCacheConfig` and `KVEventsConfig`, `KvCacheConnectorManager`, streaming-event support, resource-manager types, `LlmRequest`, and `ScheduledRequests`. This establishes the manager’s integration boundary with configuration, cache connectors, request state, resource management, and cache reporting. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:61-63]()[tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:108-137]()

| Code entity | Role established by the integration layer |
|---|---|
| `KVCacheManagerPy` | Alias for the runtime `KVCacheManager` imported from `tensorrt_llm.runtime.kv_cache_manager_v2`. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:104-105]() |
| `KVCacheManagerConfigPy` | Alias for the runtime `KVCacheManagerConfig`. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:104-105]() |
| `KVCacheDesc`, `BatchDesc`, `Batch` | Runtime cache and batch description types imported by the executor integration. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:75-79]() |
| `CacheTier`, `CacheTierConfig`, `GpuCacheTierConfig`, `HostCacheTierConfig`, `DiskCacheTierConfig` | Tier and tier-configuration types exposed to the executor. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:79-86]() |
| `OutOfPagesError`, `PlannedDropHandle` | Cache-management symbols imported by the executor layer. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:90-92]() |
| `KvCacheConnectorManager` | Connector manager imported for cache-connector integration. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:108-110]() |
| `LlmRequest`, `ScheduledRequests` | Request and scheduled-batch types imported by the executor-facing manager. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:118-137]() |

The runtime package `tensorrt_llm.runtime.kv_cache_manager_v2` is a Python surface over the native implementation. Its module documentation says that the implementation is in C++ and reached through `tensorrt_llm.bindings.internal.batch_manager.kv_cache_manager_v2`; the package re-exports that surface, adds Python aliases/constants, and hosts backend-agnostic introspection helpers. [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22]()

### Integration and Data Flow

The executor imports the runtime manager API and cache descriptions alongside request, resource-manager, connector, event, and statistics types. The diagram maps those code entities to the integration boundary; it does not assert an internal runtime call sequence that is not shown in the supplied excerpts. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:61-137]()

**Diagram: Executor-to-runtime integration, mapped to code entities**

```mermaid
flowchart LR
    LlmRequest["LlmRequest"]
    ScheduledRequests["ScheduledRequests"]
    ExecutorManager["kv_cache_manager_v2.py"]
    RuntimePackage["tensorrt_llm.runtime.kv_cache_manager_v2"]
    RuntimeManager["KVCacheManagerPy"]
    RuntimeConfig["KVCacheManagerConfigPy"]
    CacheTypes["BatchDesc / KVCacheDesc / CacheTier"]
    Resources["BaseResourceManager / ModelConfigCpp / ModelConfigPython"]
    Connectors["KvCacheConnectorManager"]
    Events["StreamingKVCacheEventManager"]
    Stats["KVCacheV2IterationStatsReport"]

    LlmRequest --> ExecutorManager
    ScheduledRequests --> ExecutorManager
    ExecutorManager --> RuntimePackage
    RuntimePackage --> RuntimeManager
    RuntimePackage --> RuntimeConfig
    ExecutorManager --> CacheTypes
    ExecutorManager --> Resources
    ExecutorManager --> Connectors
    ExecutorManager --> Events
    ExecutorManager --> Stats
```

Sources: [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:61-137](); [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22]()

---

## 2. Block Radix Tree

The V2 API includes reuse-related types and helpers such as `TokenIdExt`, `ReuseScope`, `AttentionReusePolicy`, and `gen_multimodal_cache_key_tokens`. These are imported into the executor integration alongside the cache manager and cache descriptors. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:72-103]()

The native manager constructs a `BlockRadixTree` using the configured lifecycle registry and `tokensPerBlock`, then constructs a `StorageManager` from the manager configuration. This establishes that the radix tree and storage manager are separate components owned by the native `KvCacheManager`; the supplied excerpts do not expose radix-tree lookup, insertion, or eviction algorithms. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-128]()

The general KV cache documentation describes the cache conceptually as fixed-token blocks searchable by prefix, with previously computed blocks reusable across requests. That documentation describes the cache system generally; it is not a substitute for the omitted V2 radix-tree implementation details. [docs/source/features/kvcache.md:7-19]()

**Diagram: Cache-reuse concepts and their code symbols**

```mermaid
flowchart TD
    RequestTokens["Request token sequence"]
    KeyExtension["TokenIdExt"]
    MultimodalKeys["gen_multimodal_cache_key_tokens"]
    ReuseNamespace["ReuseScope"]
    ReusePolicy["AttentionReusePolicy"]
    Manager["KvCacheManager"]
    Tree["BlockRadixTree"]
    Storage["StorageManager"]
    CacheDescriptor["KVCacheDesc"]

    RequestTokens --> KeyExtension
    RequestTokens --> MultimodalKeys
    KeyExtension --> Manager
    MultimodalKeys --> Manager
    ReuseNamespace --> Manager
    ReusePolicy --> Manager
    Manager --> Tree
    Manager --> Storage
    Tree --> CacheDescriptor
```

Sources: [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:72-103](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-128](); [docs/source/features/kvcache.md:7-19]()

---

## 3. Page Pool and Storage Manager

### Overview

The executor imports tier-related types (`CacheTier`, `CacheTierConfig`, `GpuCacheTierConfig`, `HostCacheTierConfig`, and `DiskCacheTierConfig`) as well as `CacheLevel`, `BufferConfig`, and `PoolRebalanceConfig`. These types provide the executor-facing vocabulary for tier, level, buffer, and pool-rebalancing configuration. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:67-96]()

The native `KvCacheManager` validates its configuration, creates a `BlockRadixTree`, builds a `StorageConfig` from the manager configuration, and constructs a `StorageManager`. It also initializes target hot and cold ratios and resets iteration peak-block statistics. The excerpt establishes construction and ownership, but does not show the internal allocation or eviction algorithms. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-135]()

| Runtime symbol | What the supplied implementation establishes |
|---|---|
| `GpuCacheTierConfig` | The executor imports a GPU-memory tier configuration type. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:83-86]() |
| `HostCacheTierConfig` | The executor imports a host-memory tier configuration type. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:83-86]() |
| `DiskCacheTierConfig` | The executor imports a disk-tier configuration type. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:81-84]() |
| `BufferConfig` | The executor imports a runtime buffer configuration type. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:77-79]() |
| `PoolRebalanceConfig` | The executor imports a pool-rebalancing configuration type; the native manager initializes hot and cold target-ratio lists from its configuration. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:92-95]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:125-135]() |
| `StorageManager` | The native manager creates and owns storage constructed from `createStorageConfig(mConfig)`. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:123-128]() |

General KV cache documentation describes a pool of fixed-token blocks and notes that pools can be separated by attention-window and head-count characteristics. It also describes reuse and tiered storage at a conceptual level; specific V2 allocation behavior is not inferred from that overview. [docs/source/features/kvcache.md:7-19]()

Sources: [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:67-96](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-135](); [docs/source/features/kvcache.md:7-19]()

---

## 4. CUDA Virtual Memory Integration

The nanobind translation unit includes the native `cudaVirtMem.h` interface as one of the V2 component headers. This confirms that CUDA virtual-memory functionality is part of the native binding unit’s dependency surface; the provided excerpt does not show the virtual-memory implementation or its call sites. [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-37]()

The executor module imports general tensor and memory utilities including `TensorWrapper`, `get_size_in_bytes`, and `is_device_integrated`. The available lines do not show how those utilities interact with `cudaVirtMem`, so address reservation, physical-page mapping, remapping, and fragmentation behavior are not specified here. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:43-54]()

Sources: [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-37](); [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:43-54]()

---

## 5. C++ KV Cache Implementation and nanobind Bindings

### Native manager and cache

The native `KvCacheManager` constructor validates `KVCacheManagerConfig`, creates a `BlockRadixTree`, creates a `StorageManager` from `createStorageConfig(mConfig)`, initializes hot/cold target ratios, resets iteration peak statistics, and records the adjustment time. Its `shutdown()` path takes an exclusive API lock, checks for live cache objects, clears reusable blocks, verifies that no evictable pages remain, and destroys storage. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-135]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:142-177]()

The `KvCache` constructor initializes cache state, including suspended status, allowed commit state, beam width, capacity and history length, page-index buffers, SSM block state, scratch slots, and tokens-per-block. If a reuse match is provided, it sets up reuse candidates; it then collects reuse candidates, refreshes generation-allocation readiness, registers the cache with its manager, and performs a sanity check. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:56-135]()

The cache constructor also validates retention configuration: it rejects unsupported per-request transfer modes, requires a complete prompt length when retention is configured, validates decode priority bounds, and derives per-block prompt retention settings. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:79-98]()

### Python package and nanobind surface

The runtime package loads `tensorrt_llm.bindings.internal.batch_manager.kv_cache_manager_v2` and re-exports its classes and constants. The package documentation identifies the C++ implementation and nanobind module as the implementation path; the module binds `KVCacheManager`, `KVCacheManagerConfig`, cache and batch types, tiers, statistics, event types, and related helpers into the Python surface. [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:32-53]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:55-107]()

The nanobind translation unit includes the native batch, radix tree, CUDA virtual-memory, event, cache, manager, lifecycle, page, statistics, and storage components. It uses nanobind ndarray and STL adapters, and defines `BatchDeviceArray` as a DLPack view that retains a shared pointer to the batch allocation. [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-37]()[cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:39-78]()

| Layer | Key entities |
|---|---|
| Executor integration | `KVCacheManagerV2`, `KVCacheManagerPy`, `KVCacheManagerConfigPy`. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:65-105]() |
| Runtime package | `_load_cpp_module()`, `KVCacheManager`, `KVCacheManagerConfig`, `Batch`, `KVCacheDesc`. [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:32-53]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:94-107]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:143-158]() |
| Native cache object | `KvCache`, including its constructor state setup and retention validation. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:56-135]() |
| Native manager | `KvCacheManager`, including construction, tree/storage creation, and shutdown. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-177]() |
| Binding module | `kvCacheManagerV2.cpp`, which includes the native components and defines nanobind-facing helpers. [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-78]() |

**Diagram: Native and Python-facing V2 entities**

```mermaid
flowchart LR
    Executor["tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py"]
    RuntimePackage["tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py"]
    Loader["_load_cpp_module"]
    Nanobind["kvCacheManagerV2.cpp"]
    NativeManager["KvCacheManager"]
    NativeCache["KvCache"]
    RadixTree["BlockRadixTree"]
    Storage["StorageManager"]
    Vmm["cudaVirtMem.h"]
    PyAPI["KVCacheManager / KVCacheManagerConfig / Batch / KVCacheDesc"]

    Executor --> RuntimePackage
    RuntimePackage --> Loader
    Loader --> Nanobind
    Nanobind --> NativeManager
    Nanobind --> NativeCache
    Nanobind --> RadixTree
    Nanobind --> Storage
    Nanobind --> Vmm
    RuntimePackage --> PyAPI
```

Sources: [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:65-105](); [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:32-53]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:55-107](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:56-135](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-177](); [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-78]()

---

## 6. Scheduler V2

### Overview

`KVCacheV2Scheduler` is the V2-specific request scheduler in `scheduler_v2.py`. Its class documentation describes it as an interleaved scheduler that combines KV-cache capacity checking through `resize()` with token-budget assignment in one scheduling loop. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:151-156]()

`BudgetTracker` centralizes token, request, and PEFT budgets for a scheduling iteration. It stores the token and request limits, tracks consumption, and optionally accounts for PEFT pages using a PEFT cache manager. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:58-85]()

### Scheduling and Budget Behavior

- `requests_full` reports whether the request-count limit has been reached. `can_fit_tokens()` checks whether a proposed token count fits the remaining budget; `remaining_tokens` returns the remaining budget or `None` when the token limit is unlimited. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:87-104]()
- `commit()` records token and request consumption and optionally commits PEFT-page usage. `commit_peft()` records PEFT consumption without changing token or request counts, for cases such as disaggregated generation initialization that does not participate in the forward pass. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:106-122]()
- `peft_pages_needed()` calculates pages needed for a request’s LoRA task, returning `None` if the page budget would be exceeded. `pre_claim_peft()` accounts for pages held by an adapter that remains loaded even though its request is not scheduled in the current iteration. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:123-148]()
- `ScheduleAction` defines per-request outcomes `SCHEDULED`, `SKIP`, and `STOP`. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:42-48]()
- `KVCacheV2Scheduler` accepts batch and token limits, a KV cache manager, scheduling policy, optional PEFT manager, optional draft and cross-attention cache managers, and prefix-aware scheduling and recompute-pause controls. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:151-173]()

The general KV cache documentation distinguishes actual block reuse (`kv_cache_config.enable_block_reuse`) from scheduler-side use of prefix-reuse estimates (`scheduler_config.enable_prefix_aware_scheduling`). Disabling the latter disables scheduler estimates but does not itself disable runtime block reuse. [docs/source/features/kvcache.md:57-75]()

**Diagram: Scheduler V2 concepts mapped to code entities**

```mermaid
flowchart TD
    Requests["LlmRequest"]
    Scheduler["KVCacheV2Scheduler"]
    Budget["BudgetTracker"]
    Actions["ScheduleAction"]
    KvManager["kv_cache_manager"]
    DraftManager["draft_kv_cache_manager"]
    CrossManager["cross_kv_cache_manager"]
    PeftManager["peft_cache_manager"]
    Output["SchedulerOutput"]

    Requests --> Scheduler
    Scheduler --> Budget
    Budget --> Actions
    Scheduler --> KvManager
    Scheduler --> DraftManager
    Scheduler --> CrossManager
    Budget --> PeftManager
    Scheduler --> Output
```

Sources: [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:42-48]()[tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:58-85]()[tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:106-173](); [docs/source/features/kvcache.md:57-75]()

---

## 7. Dual-Pool Configurations and Advanced Features

The executor imports `AttentionLayerConfig`, `SsmLayerConfig`, and `SwaScratchReuseConfig` alongside `PoolRebalanceConfig` and tier configuration types. These symbols establish that layer descriptions, scratch reuse, pool configuration, and tier selection are part of the V2 integration surface; the available excerpt does not define a particular dual-pool layout. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:72-103]()

The native manager constructs a `LifeCycleRegistry` from its configuration, creates `BlockRadixTree`, and creates `StorageManager` using the configuration-derived storage settings. The runtime type stub exposes `PageIndexMode.SHARED` and `PageIndexMode.PER_LAYER`; the native `PageIndexConverter` applies a layer offset in per-layer mode and supports scratch-slot indices when scratch is active. These are concrete layout-related API details, but do not by themselves establish a fixed dual-pool topology. [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-128]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.pyi:83-90]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:49-93]()

`KVCacheV2Scheduler` accepts separate optional manager references for draft KV cache and cross-attention KV cache. These are scheduler-level manager inputs and should not be conflated with storage pools configured within a manager. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:158-173]()

| Configuration area | Relevant code symbols |
|---|---|
| Attention and SSM layer descriptions | `AttentionLayerConfig`, `SsmLayerConfig`. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:72-103]() |
| Scratch reuse | `SwaScratchReuseConfig`; native `KvCache` initializes scratch slots and records whether scratch reuse is enabled. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:92-98]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:108-117]() |
| Page-index layout | `PageIndexMode.SHARED`, `PageIndexMode.PER_LAYER`; `PageIndexConverter` applies the layer offset for per-layer indexing. [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.pyi:83-90]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:49-93]() |
| Pool configuration/rebalancing | `PoolRebalanceConfig`, `BufferConfig`, and native hot/cold target-ratio initialization. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:77-79]()[tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:92-95]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:125-135]() |
| Additional scheduler managers | `draft_kv_cache_manager`, `cross_kv_cache_manager`. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:158-173]() |

Sources: [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:72-103](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:108-117](); [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.pyi:83-90](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:49-93]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-135](); [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:158-173]()

---

## Summary

The V2 stack has a Python executor integration layer, a runtime package that re-exports the native API, and a C++ manager that constructs and owns the radix tree and storage manager. The native `KvCache` initializes per-cache state, reuse handling, page-index buffers, SSM state, and scratch slots; nanobind exposes the native components to Python. [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:61-137]()[tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-135]()[cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:56-135]()[cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-78]()

`KVCacheV2Scheduler` combines cache-capacity admission with token/request budgeting and optional PEFT-page accounting. Tier and pool-related symbols are visible in the executor API, while the detailed internal algorithms for the radix tree, storage manager, and CUDA virtual memory are outside the supplied implementation excerpts. [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:58-173]()[tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:67-103]()[cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-37]()

Sources: [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py:61-137](); [tensorrt_llm/runtime/kv_cache_manager_v2/__init__.py:16-22](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCacheManager.cpp:110-135](); [cpp/tensorrt_llm/batch_manager/kv_cache_manager_v2/kvCache.cpp:56-135](); [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManagerV2.cpp:18-78](); [tensorrt_llm/_torch/pyexecutor/scheduler/scheduler_v2.py:58-173]()

---

