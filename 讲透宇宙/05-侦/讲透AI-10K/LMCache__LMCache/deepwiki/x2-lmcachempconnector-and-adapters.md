<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · extra page LMCacheMPConnector and Adapters · fetched 2026-11-19 -->

# LMCacheMPConnector and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



## Purpose and Scope

This page provides full technical detail on the multi-process (MP) integration architecture between vLLM v1 and LMCache. Specifically, it covers `LMCacheMPConnector`, `LMCacheMPSchedulerAdapter`, and `LMCacheMPWorkerAdapter`, explaining how they handle KV cache registration, asynchronous load and save hooks, parallel execution strategies (Tensor Parallelism, Pipeline Parallelism, and distributed cache partitioning), and lifecycle sleep/wake-up modes [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [tests/v1/test_vllm_mp_adapter.py:27-28]().

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [tests/v1/test_vllm_mp_adapter.py:27-28]()

---

## Core Components and Architecture

In multi-process mode, vLLM isolates the engine serving logic from storage/caching operations. The integration relies on a triad of classes:
1. `LMCacheMPConnector`: Implements vLLM v1's `KVConnectorBase_V1` interface, bridging scheduler decisions and worker-side data movement [lmcache/integration/vllm/lmcache_mp_connector.py:20-46]().
2. `LMCacheMPSchedulerAdapter`: Manages remote IPC/MQ communication with the multiprocess cache server for cache lookups, token hashing, and matching state updates [lmcache/integration/vllm/vllm_multi_process_adapter.py:27]().
3. `LMCacheMPWorkerAdapter`: Handles GPU tensor memory management, IPC handle exports/imports, and asynchronous offload/prefetch transfers [lmcache/integration/vllm/vllm_multi_process_adapter.py:28]().

Title: "CodeEntityMappingForMPAdapters"

```mermaid
graph TB
    subgraph "vLLM Engine Space"
        Connector["LMCacheMPConnector\n[lmcache/integration/vllm/lmcache_mp_connector.py]"]
    end
    
    subgraph "Adapter Layer"
        SchedAdapter["LMCacheMPSchedulerAdapter\n[lmcache/integration/vllm/vllm_multi_process_adapter.py]"]
        WorkerAdapter["LMCacheMPWorkerAdapter\n[lmcache/integration/vllm/vllm_multi_process_adapter.py]"]
    end
    
    subgraph "Server Space"
        Server["MPCacheServer\n[lmcache/v1/multiprocess/engine_context.py]"]
    end
    
    Connector -->|"delegates scheduler tasks"| SchedAdapter
    Connector -->|"delegates worker tasks"| WorkerAdapter
    SchedAdapter -->|"ZMQ / gRPC RequestClient"| Server
    WorkerAdapter -->|"TransferContext / IPC"| Server
```

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:27-28]()

---

## KV Cache Registration and IPC Strategy

Before handling inference requests, workers register their physical GPU KV cache memory blocks with the LMCache MP server. `LMCacheMPWorkerAdapter` inspects device capabilities, allocation policies (such as `use_vmm_api` or `isolated_ipc`), and sets up IPC channels.

Title: "KVRegisterDataFlow"

```mermaid
sequenceDiagram
    participant Worker as "vLLMWorker\n[vllm.v1.worker.worker]"
    participant WAdapter as "LMCacheMPWorkerAdapter\n[vllm_multi_process_adapter.py]"
    participant TransCtx as "TransferContext\n[lmcache.v1.client.worker_transfer]"
    participant Server as "MPCacheServer\n[lmcache/v1/multiprocess]"

    Worker->>WAdapter: "register_kv_caches(kv_caches)"
    WAdapter->>TransCtx: "create_transfer_context(tensors)"
    Note over WAdapter,TransCtx: "Exports CUDA IPC or VMM fds"
    TransCtx->>Server: "REGISTER_KV_CACHE (IPC Handles)"
    Server-->>TransCtx: "Registration Acknowledged"
    TransCtx-->>WAdapter: "Ready for Store/Retrieve"
```

Depending on whether `use_vmm_api` or `isolated_ipc` is enabled, the adapters use either legacy CUDA IPC, raw CUDA IPC wrappers, or `VmmCudaIPCWrapper` to securely share memory descriptors across process boundaries without violating container isolation constraints [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:89-98]().

Sources: [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:89-98]()

---

## Asynchronous Load and Save Hooks

`LMCacheMPConnector` implements asynchronous load and save hooks that run concurrently with model execution. 

- **Load Hook (`start_load_kv`)**: When the scheduler identifies a prefix cache hit, `LMCacheMPConnector` triggers retrieval tasks. The request tracker records asynchronous futures via `LMCacheMPSchedulerAdapter` and `LMCacheMPWorkerAdapter` [lmcache/integration/vllm/lmcache_mp_metadata.py:36-71]().
- **Save Hook (`save_kv_layer`)**: As attention layers execute during prefill or decode, worker outputs are queued for offloading. `LMCacheMPWorkerAdapter` submits store requests through its active `TransferContext`, pushing blocks to the multiprocess cache server asynchronously [tests/v1/test_vllm_mp_adapter.py:178-186]().

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [tests/v1/test_vllm_mp_adapter.py:178-186]()

---

## Parallel Strategies: TP, PP, and DCP Support

The `ParallelStrategy` dataclass configures how adapter workers coordinate across Tensor Parallelism (`tp_size`), Pipeline Parallelism (`pp_size`), and Distributed Cache Partitioning (`dcp`) [tests/v1/test_vllm_mp_adapter.py:30,76-96]().

| Parallel Parameter | Code Representation | Role in MP Adapters |
|--------------------|---------------------|---------------------|
| Tensor Parallelism | `tp_size` in `ParallelStrategy` | Groups workers sharing local tensor slices for collective chunk hashing and uniform metadata lookup [tests/v1/test_vllm_mp_adapter.py:76-96](). |
| Pipeline Parallelism | `pp_size` in `ParallelStrategy` | Segments model layers across stages; adapters route layer-specific store/retrieve hooks to the appropriate pipeline rank. |
| Distributed Checkpointing | `_DCP_LAYOUT_NAMESPACE` / layout hints | Manages sharded KV geometry layout matching across instances [lmcache/integration/vllm/lmcache_mp_connector.py:134](). |

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:134](), [tests/v1/test_vllm_mp_adapter.py:30,76-96]()

---

## Sleep Mode and KV Cache Memory Release

vLLM supports sleep and memory release states (`/sleep`, `/release_kv_cache_memory`) where physical GPU memory is unmapped and reclaimed without restarting the process. `LMCacheMPConnector` exposes `unregister_kv_caches()` and `restore_kv_caches()` to safely manage these transitions [docs/design/integration/vllm/mp_sleep_mode.md:1-10]().

Title: "SleepModeLifecycleFlow"

```mermaid
sequenceDiagram
    participant Engine as "vLLM Engine\n[vllm.v1.worker.worker]"
    participant Connector as "LMCacheMPConnector\n[lmcache_mp_connector.py]"
    participant WorkerAdapter as "LMCacheMPWorkerAdapter\n[vllm_multi_process_adapter.py]"
    participant Server as "MPCacheServer\n[lmcache/v1/multiprocess]"

    Engine->>Connector: "unregister_kv_caches()"
    Connector->>WorkerAdapter: "unregister()"
    Note over WorkerAdapter: "Wait for in-flight store/retrieve futures"
    WorkerAdapter->>Server: "UNREGISTER_KV_CACHE"
    Server-->>WorkerAdapter: "Imports Closed & Released"
    Note over Engine: "Physical memory freed / unmapped"
    
    Engine->>Connector: "restore_kv_caches()"
    Connector->>WorkerAdapter: "restore()"
    WorkerAdapter->>Server: "REGISTER_KV_CACHE (New Chunks)"
    Server-->>WorkerAdapter: "New Memory Mapped & Imported"
```

During sleep unregistration, the adapter waits for active asynchronous transfer futures to complete up to `mq_timeout`, detaches the transfer context, and informs the server to close its cross-process memory imports [docs/design/integration/vllm/mp_sleep_mode.md:30-48](). Upon waking, new physical chunks are wrapped and re-registered [docs/design/integration/vllm/mp_sleep_mode.md:40-48]().

Sources: [docs/design/integration/vllm/mp_sleep_mode.md:1-48]()

---

