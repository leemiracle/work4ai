<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/mp_coordinator/README.md](docs/design/v1/mp_coordinator/README.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [docs/source/mp/coordinator.rst](docs/source/mp/coordinator.rst)
- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_controller.py](lmcache/v1/mp_coordinator/controllers/eviction_controller.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_http_api.py](lmcache/v1/mp_coordinator/controllers/eviction_http_api.py)
- [lmcache/v1/mp_coordinator/controllers/prefetch_manager.py](lmcache/v1/mp_coordinator/controllers/prefetch_manager.py)
- [lmcache/v1/mp_coordinator/schemas.py](lmcache/v1/mp_coordinator/schemas.py)
- [lmcache/v1/mp_coordinator/utils/http.py](lmcache/v1/mp_coordinator/utils/http.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/mp_coordinator/test_api.py](tests/v1/mp_coordinator/test_api.py)
- [tests/v1/mp_coordinator/test_prefetch_manager.py](tests/v1/mp_coordinator/test_prefetch_manager.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the LMCache project. It serves as a reference for onboarding engineers to understand the mapping between high-level concepts and their implementation in the codebase.

---

## Purpose and Scope

The scope of this glossary covers the architectural components, distributed storage layers, serving engine connectors, serialization pipelines, and hardware abstraction interfaces present across the LMCache codebase (`https://github.com/LMCache/LMCache`).

Sources: [README.md:1-10]()

---

## Core Domain Concepts

### KV Cache
The Key-Value (KV) cache stores intermediate states of an LLM's attention mechanism to avoid redundant computations during generation. LMCache extends this by allowing KV caches to be stored and retrieved across different serving instances [README.md:52-57]().

### APC (Adaptive / Accelerated Prefix Caching)
A caching strategy that optimizes token lookup and reuse by aligning engine-side prefix cache states with LMCache's lookup pipeline, ensuring efficient cache hit detection and minimizing redundant prefill.
*   **Code Pointer**: `tests/v1/multiprocess/test_apc_covered_lookup.py:1-1` [tests/v1/multiprocess/test_apc_covered_lookup.py:1-1]()

### DCP (Distributed / Device Cache Parallelism)
A mechanism that partitions or distributes KV cache blocks across multiple tensor-parallel or pipeline-parallel workers or nodes.
*   **Code Pointer**: `tests/v1/test_vllm_dcp_support.py:1-1` [tests/v1/test_vllm_dcp_support.py:1-1]()

### L1 and L2 Storage Tiers
LMCache's multiprocess storage architecture implements a multi-tier hierarchy:
*   **L1 Tier**: High-performance, low-latency memory tier (e.g., CPU RAM or Device-DAX) managed by `L1Manager` [lmcache/v1/distributed/l1_manager.py:41-41]().
*   **L2 Tier**: Persistent or larger capacity storage backends (e.g., local disk, S3, Mooncake, Aerospike) managed through `StorageManager` [lmcache/v1/distributed/storage_manager.py:102-106]().

### Multiprocess (MP) Mode
A deployment architecture where LMCache runs as a standalone server daemon (`lmcache server`) separate from the inference engine (e.g., vLLM or SGLang), preventing fate-sharing and enabling multi-instance cache sharing [README.md:68-68]().
*   **Code Pointer**: `docs/source/mp/configuration.rst:58-62` [docs/source/mp/configuration.rst:58-62]()

### Lazy Offload
An asynchronous offloading mechanism managed by `LazyOffloadManager` that delays KV cache storage operations using FIFO and eviction-aware policies to prevent blocking the engine's critical generation path.
*   **Code Pointer**: `lmcache/integration/vllm/lazy_offload_manager.py:1-30` [lmcache/integration/vllm/lazy_offload_manager.py:1-30]()

### NIXL
A high-performance data transfer and storage backend layer using advanced transports (such as UCX, POSIX, and GDS) for peer-to-peer (P2P) and disaggregated prefill-decode architectures.
*   **Code Pointer**: `lmcache/v1/config.py:60-64` [lmcache/v1/config.py:60-64]()

### CacheBlend
A non-prefix KV cache reuse feature that allows merging cached KV blocks from arbitrary positions in prompts, using selective recomputation to recover generation quality.
*   **Code Pointer**: `docs/source/mp/configuration.rst:125-128` [docs/source/mp/configuration.rst:125-128]()

### CacheGen
A specialized serialization and compression format for KV cache objects designed to reduce network and storage footprint during remote transfers.
*   **Code Pointer**: `lmcache/v1/storage_backend/naive_serde.py:1-23` [lmcache/v1/storage_backend/naive_serde.py:1-23]()

### GDS (GPU Direct Storage)
A mechanism enabling direct data transfers between storage backends (such as NVMe SSDs) and GPU memory without CPU staging buffers, managed via `GdsBackend`.
*   **Code Pointer**: `lmcache/v1/storage_backend/gds_backend.py:1-1` [lmcache/v1/storage_backend/gds_backend.py:1-1]()

### DAX (Device-DAX)
A direct-access filesystem or character device mapping mechanism used by LMCache's L1 memory tier to achieve zero-copy memory management and persistent shared memory mapping, managed via geometry checks and allocators.
*   **Code Pointer**: `lmcache/utils.py:83-134` [lmcache/utils.py:83-134]()

### Raw Block Engine
A Rust-based engine implementation and L2 adapter providing raw block-level management and low-overhead storage access.
*   **Code Pointer**: `docs/source/mp/configuration.rst:120-140` [docs/source/mp/configuration.rst:120-140]()

### cache_salt
An isolation parameter or salt value incorporated into cache keys to separate cached KV entries across different tenants, models, or user configurations.
*   **Code Pointer**: `lmcache/utils.py:30-31` [lmcache/utils.py:30-31]()

### Transfer Modes
Configuration options determining how KV data moves between engine workers and the cache server: `lmcache_driven` (server-side pulls via GPU IPC/SHM), `engine_driven` (worker-side gather/scatter copies), or `auto` [docs/source/mp/configuration.rst:137-146]().
*   **Code Pointer**: `lmcache/integration/vllm/vllm_multi_process_adapter.py:135-144` [lmcache/integration/vllm/vllm_multi_process_adapter.py:135-144]()

### IPC Wrapper
Abstractions handling inter-process communication and zero-copy tensor sharing (e.g., `CudaIPCWrapper`, `RawCudaIPCWrapper`, `VmmCudaIPCWrapper`) for CUDA and VMM memory allocations.
*   **Code Pointer**: `docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:1-10` [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:1-10]()

### Chunk Mask
A bitmask or array passed alongside store requests (`store_with_chunk_mask`) to indicate which specific token chunks within a block or request are valid for caching.
*   **Code Pointer**: `lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:64-66` [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:64-66]()

### Coordinator
A centralized service component responsible for instance registry, global key directories, global eviction control, and cluster-wide synchronization across multiple MP server instances.
*   **Code Pointer**: `lmcache/v1/mp_coordinator/registrar.py:28-28` [lmcache/v1/mp_coordinator/registrar.py:28-28]()

Sources: [README.md:52-68](), [tests/v1/multiprocess/test_apc_covered_lookup.py:1-1](), [tests/v1/test_vllm_dcp_support.py:1-1](), [lmcache/v1/distributed/l1_manager.py:41-41](), [lmcache/v1/distributed/storage_manager.py:102-106](), [docs/source/mp/configuration.rst:58-146](), [lmcache/integration/vllm/lazy_offload_manager.py:1-30](), [lmcache/v1/config.py:60-64](), [lmcache/v1/storage_backend/naive_serde.py:1-23](), [lmcache/v1/storage_backend/gds_backend.py:1-1](), [lmcache/utils.py:30-134](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:135-144](), [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:1-10](), [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:64-66](), [lmcache/v1/mp_coordinator/registrar.py:28-28]()

---

## Code Entity Mapping

The following diagrams bridge high-level system concepts to the specific classes and files that implement them.

### System Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["StorageManagement"]
        B["MemoryAllocation"]
        C["TokenHashing"]
        D["ServingIntegration"]
    end

    subgraph CodeEntitySpace
        A1["StorageManager"]
        A2["LocalCPUBackend"]
        A3["LocalDiskBackend"]
        A4["RemoteBackend"]
        B1["MemoryAllocatorInterface"]
        B2["MemoryObj"]
        B3["MemoryFormat"]
        C1["TokenDatabase"]
        C2["CacheEngineKey"]
        D1["KVConnectorBase_V1"]
        D2["LMCacheEngine"]
        D3["RequestTracker"]
    end

    A --- A1
    A1 --- A2
    A1 --- A3
    A1 --- A4
    B --- B1
    B1 --- B2
    B1 --- B3
    C --- C1
    C1 --- C2
    D --- D1
    D1 --- D2
    D2 --- D3
```
Sources: [lmcache/v1/distributed/storage_manager.py:101-106](), [lmcache/v1/storage_backend/local_cpu_backend.py:48-56](), [lmcache/v1/storage_backend/local_disk_backend.py:119-132](), [lmcache/v1/storage_backend/remote_backend.py:27-37](), [lmcache/v1/memory_management.py:49-58](), [lmcache/v1/memory_management.py:77-112](), [lmcache/v1/cache_engine.py:64-68](), [lmcache/utils.py:30-31](), [lmcache/integration/vllm/vllm_v1_adapter.py:14-18](), [lmcache/v1/cache_engine.py:100-106](), [lmcache/integration/vllm/vllm_v1_adapter.py:103-139]()

### LMCacheEngine Data Flow
```mermaid
sequenceDiagram
    participant V as "vLLM"
    participant E as "LMCacheEngine"
    participant SM as "StorageManager"
    participant B as "StorageBackend"

    V->>E: "retrieve(token_ids)"
    E->>E: "token_database.process_tokens()"
    E->>SM: "get(CacheEngineKey)"
    SM->>B: "contains(key)?"
    B-->>SM: "True"
    SM->>B: "get_blocking(key)"
    B-->>SM: "MemoryObj"
    SM-->>E: "MemoryObj"
    E->>E: "gpu_connector.to_gpu(MemoryObj)"
    E-->>V: "GPU Tensors"
```
Sources: [lmcache/v1/cache_engine.py:83-98](), [lmcache/v1/distributed/storage_manager.py:101-106](), [lmcache/v1/storage_backend/local_cpu_backend.py:127-136]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MLA** | Multi-Head Latent Attention. A specialized attention mechanism supported by LMCache. | `MemoryFormat.KV_MLA_FMT` [lmcache/v1/memory_management.py:97-99]() |
| **TTFT** | Time To First Token. The primary latency metric LMCache aims to reduce. | [README.md:54-54]() |
| **Hot Cache** | The in-memory (CPU) storage layer for immediate KV cache access. | `LocalCPUBackend.hot_cache` [lmcache/v1/storage_backend/local_cpu_backend.py:63-63]() |
| **MemoryObj** | An abstraction representing a chunk of KV cache data in memory with metadata. | `MemoryObj` [lmcache/v1/memory_management.py:55-55]() |
| **Slot Mapping** | A mapping of logical token positions to physical memory slots in the serving engine. | `compress_slot_mapping` [lmcache/utils.py:127-142]() |
| **NIXL** | High-performance transfer backend using UCX/GDS for P2P and disaggregated scenarios. | `pd_peer_host` [lmcache/v1/config.py:60-64]() |
| **GDS** | GPU Direct Storage. Direct data transfer between storage and GPU memory. | `CuFileMemoryAllocator` [lmcache/v1/cache_engine.py:47-47]() |
| **EC** | Encoder Cache. Specialized caching for multimodal model encoder outputs (vision/audio). | `MemoryFormat.EC_TD` [lmcache/v1/memory_management.py:101-104]() |
| **HS** | Hidden-State Store. Caching for internal model hidden states. | `MemoryFormat.HS_TD` [lmcache/v1/memory_management.py:106-112]() |
| **IPC** | Inter-Process Communication. Used in MP mode for zero-copy tensor sharing. | `set_isolated_ipc` [lmcache/integration/vllm/vllm_multi_process_adapter.py:149-154]() |
| **LoadSpec** | Dataclass defining the number of tokens cached in vLLM and LMCache, and if loading is allowed. | `LoadSpec` [lmcache/integration/vllm/vllm_v1_adapter.py:65-73]() |
| **SaveSpec** | Dataclass defining the number of leading tokens to skip and if saving is allowed. | `SaveSpec` [lmcache/integration/vllm/vllm_v1_adapter.py:76-80]() |
| **RequestTracker** | Manages the state of a request within LMCache, including prompt length, token IDs, and allocated block IDs. | `RequestTracker` [lmcache/integration/vllm/vllm_v1_adapter.py:103-139]() |
| **WeightedSemaphore** | An asynchronous semaphore that manages a budget of chunks for concurrent operations, preventing resource exhaustion. | `WeightedSemaphore` [lmcache/v1/storage_backend/storage_manager.py:123-131]() |
| **AsyncMultiSerializer** | Prevents race conditions by serializing batched memory allocation requests using a `WeightedSemaphore`. | `AsyncMultiSerializer` [lmcache/v1/storage_backend/storage_manager.py:168-184]() |
| **O_DIRECT** | A flag used for direct I/O to bypass the operating system's page cache, often used with `LocalDiskBackend`. | `LocalDiskBackend.use_odirect` [lmcache/v1/storage_backend/local_disk_backend.py:169-172]() |

Sources: [lmcache/v1/memory_management.py:55-112](), [lmcache/v1/storage_backend/local_cpu_backend.py:63-63](), [lmcache/utils.py:127-142](), [lmcache/v1/config.py:60-64](), [lmcache/v1/cache_engine.py:47-47](), [lmcache/integration/vllm/vllm_v1_adapter.py:65-80](), [lmcache/integration/vllm/vllm_v1_adapter.py:103-139](), [lmcache/v1/storage_backend/storage_manager.py:123-184](), [lmcache/v1/storage_backend/local_disk_backend.py:169-172](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:149-154](), [README.md:54-54]()

---

## Glossary Details

### Memory Formats
LMCache supports multiple tensor layouts for KV caches, optimized for different hardware and attention backends defined in `MemoryFormat` [lmcache/v1/memory_management.py:75-112]():
*   `KV_2LTD`: Layout `[num_tokens, 2, hidden_dim]` [lmcache/v1/memory_management.py:82-85]().
*   `KV_T2D`: Layout `[2, num_tokens, hidden_dim]` [lmcache/v1/memory_management.py:86-89]().
*   `KV_MLA_FMT`: Specialized format for MLA models `[1, num_layers, num_tokens, aligned_head_size]` [lmcache/v1/memory_management.py:97-99]().
*   `EC_TD`: Format for Encoder Cache outputs `[num_tokens, hidden_dim]` [lmcache/v1/memory_management.py:101-104]().
*   `HS_TD`: Format for Hidden-State store `[num_tokens, hidden_dim]` [lmcache/v1/memory_management.py:106-112]().

Sources: [lmcache/v1/memory_management.py:75-112]()

### Configuration System
Configurations are managed via `LMCacheEngineConfig`, which supports loading from YAML, environment variables, or CLI overrides [docs/source/mp/configuration.rst:4-10]().
*   **Extra Configs**: Centralized default values and typed parameters for multiprocess integrations [lmcache/integration/vllm/vllm_multi_process_adapter.py:106-160]().

Sources: [docs/source/mp/configuration.rst:4-10](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:106-160]()

### Request Tracking
In vLLM V1 integration, requests are tracked using specialized classes to manage lifecycle states.
*   **RequestTracker**: Stores prompt length, token IDs, and allocated block IDs for active requests [lmcache/integration/vllm/vllm_v1_adapter.py:104-139]().
*   **LoadSpec/SaveSpec**: Dataclasses defining whether a request can be loaded from or saved to LMCache [lmcache/integration/vllm/vllm_v1_adapter.py:65-80]().

Sources: [lmcache/integration/vllm/vllm_v1_adapter.py:65-139]()

### Storage Synchronization
*   **WeightedSemaphore**: Manages chunk budgets for concurrent storage requests to prevent deadlocks and memory exhaustion [lmcache/v1/storage_backend/storage_manager.py:123-131]().
*   **AsyncMultiSerializer**: Uses the `WeightedSemaphore` to serialize operations based on available memory budget [lmcache/v1/storage_backend/storage_manager.py:168-184]().

Sources: [lmcache/v1/storage_backend/storage_manager.py:123-184]()