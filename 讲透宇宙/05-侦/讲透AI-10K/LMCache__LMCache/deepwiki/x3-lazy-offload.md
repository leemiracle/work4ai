<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · extra page Lazy Offload · fetched 2026-11-19 -->

# Lazy Offload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_mp_connector.py](tests/v1/lazy_offload/test_mp_connector.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_mp_connector_unfull_chunk.py](tests/v1/test_mp_connector_unfull_chunk.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



## Purpose and Scope

This page documents the lazy offload subsystem in LMCache’s vLLM V1 multiprocess integration layer (`lmcache/integration/vllm/lazy_offload_manager.py`, `lmcache/integration/vllm/lazy_offload_state.py`, and `lmcache/integration/vllm/lazy_offload_policy/`) [tests/v1/lazy_offload/test_mp_connector.py:24-27](). Lazy offload decouples the creation of KV cache store operations from their actual execution, buffering candidate stores and deferring them based on scheduling pressure, memory availability, or eviction urgency.

Specifically, this page covers:
- **Lazy Offload Manager**: `LazyOffloadManager` and `LazyOffloadActions` governing lifecycle event translation and block pin ownership [tests/v1/lazy_offload/test_mp_connector.py:24-27]().
- **Request Registry**: `LazyOffloadRequestRegistry` managing request states, preemption resets, and orphaned batches [tests/v1/lazy_offload/test_request_registry.py:15]() [tests/v1/lazy_offload/test_request_registry.py:46-56]().
- **Offload Policies**: `FIFOOffloadPolicy` and `EvictionAwareStoreQueue` algorithms determining when to drain buffered stores [tests/v1/lazy_offload/test_policy_selection.py:21-25]() [tests/v1/lazy_offload/test_fifo_policy.py:19]().
- **Block Pool Interaction**: GPU block reference counting, hash snapshotting, and worker-adapter store-completion receipts [tests/v1/lazy_offload/block_pool_fake.py:28-150]() [tests/v1/lazy_offload/test_worker_adapter.py:2-9]().

Sources: [tests/v1/lazy_offload/test_mp_connector.py:24-27](), [tests/v1/lazy_offload/test_request_registry.py:15](), [tests/v1/lazy_offload/test_policy_selection.py:21-25](), [tests/v1/lazy_offload/test_fifo_policy.py:19](), [tests/v1/lazy_offload/block_pool_fake.py:28-150](), [tests/v1/lazy_offload/test_worker_adapter.py:2-9]()

---

## Lazy Offload Manager Architecture

The `LazyOffloadManager` acts as the primary coordinator between `LMCacheMPConnector` and the underlying offload policies [tests/v1/lazy_offload/test_mp_connector.py:4-8]() [tests/v1/lazy_offload/test_offload_manager.py:23-26](). It receives scheduler steps, tracks store candidates, and returns `LazyOffloadActions` specifying which stores to submit and which sessions can be torn down [tests/v1/lazy_offload/test_mp_connector.py:56-60]() [tests/v1/lazy_offload/test_offload_manager.py:168-195]().

### Diagram: Manager and Connector Code Mapping

```mermaid
graph TB
    subgraph "ConnectorSpace"
    LMCacheMPConnector["LMCacheMPConnector"]
    LMCacheMPWorkerAdapter["LMCacheMPWorkerAdapter"]
    end
    
    subgraph "ManagerSpace"
    LazyOffloadManager["LazyOffloadManager"]
    LazyOffloadRequestRegistry["LazyOffloadRequestRegistry"]
    end
    
    subgraph "PolicySpace"
    EvictionAwareStoreQueue["EvictionAwareStoreQueue"]
    FIFOOffloadPolicy["FIFOOffloadPolicy"]
    end
    
    LMCacheMPConnector -->|"invokes lifecycle hooks"| LazyOffloadManager
    LazyOffloadManager -->|"queries/updates"| LazyOffloadRequestRegistry
    LazyOffloadManager -->|"delegates to policy"| EvictionAwareStoreQueue
    LazyOffloadManager -->|"or delegates to"| FIFOOffloadPolicy
    LMCacheMPWorkerAdapter -->|"reports store completion receipts"| LMCacheMPConnector
```

*Figure: Architectural mapping between `LMCacheMPConnector`, `LazyOffloadManager`, `LazyOffloadRequestRegistry`, and policy implementations (`EvictionAwareStoreQueue`, `FIFOOffloadPolicy`).*

Sources: [tests/v1/lazy_offload/test_mp_connector.py:24-31](), [tests/v1/lazy_offload/test_offload_manager.py:23-26](), [tests/v1/lazy_offload/test_policy_selection.py:21-25](), [tests/v1/lazy_offload/test_fifo_policy.py:19]()

---

## Request Registry and Lifecycle State Machine

`LazyOffloadRequestRegistry` handles the tracking of request states, ensuring that active batches, preemptions, and ID reuses do not leak GPU block pins or orphan outstanding store work [tests/v1/lazy_offload/test_request_registry.py:4-9]().

### Request Registry States & Handlers
- **Arrival (`arrive`)**: Opens an active slot for a request ID with no in-flight stores [tests/v1/lazy_offload/test_request_registry.py:18-24]().
- **Batch Registration (`register_batch`)**: Associates a set of block IDs with an in-flight store operation [tests/v1/lazy_offload/test_request_registry.py:36-44]().
- **Reset (`reset`)**: Triggered on preemption. Detaches the current in-flight batch from the active generation without dropping block pins (`in_flight_is_orphaned`) [tests/v1/lazy_offload/test_request_registry.py:46-56]().
- **Completion (`complete_batch`)**: Finalizes an in-flight batch and returns its block identifiers and orphan status [tests/v1/lazy_offload/test_request_registry.py:68-70]().

Sources: [tests/v1/lazy_offload/test_request_registry.py:4-9](), [tests/v1/lazy_offload/test_request_registry.py:18-70]()

---

## Offload Policies: FIFO and Eviction-Aware

Two primary offload policies are supported via `create_offload_policy`: `FIFOOffloadPolicy` and `EvictionAwareStoreQueue` [tests/v1/lazy_offload/test_policy_selection.py:31-39]().

### FIFO Offload Policy
`FIFOOffloadPolicy` buffers store operations by request and releases whole requests in admission order once a configurable threshold (`lmcache.mp.lazy_offload_threshold`) of eligible requests accumulates [tests/v1/lazy_offload/test_fifo_policy.py:2-7] [tests/v1/lazy_offload/test_fifo_policy.py:51-60](). It inspects no GPU block pool states [tests/v1/lazy_offload/test_fifo_policy.py:2-7]().

### Eviction-Aware Offload Policy
`EvictionAwareStoreQueue` inspects vLLM's GPU block pool free queue (modeled by `FakeBlockPool` in tests) [tests/v1/lazy_offload/block_pool_fake.py:46-62] [tests/v1/lazy_offload/test_eviction_aware_policy.py:2-8](). It tracks the eviction rank of cached blocks and prioritizes offloading stores whose underlying blocks are nearing eviction, preventing cache loss while minimizing redundant memory copies [tests/v1/lazy_offload/test_eviction_aware_policy.py:21-32]().

Sources: [tests/v1/lazy_offload/test_policy_selection.py:31-39](), [tests/v1/lazy_offload/test_fifo_policy.py:2-60](), [tests/v1/lazy_offload/block_pool_fake.py:46-62](), [tests/v1/lazy_offload/test_eviction_aware_policy.py:2-32]()

---

## Interaction with vLLM Block Pool and Worker Adapters

Lazy offload maintains tight integration with vLLM's `BlockPool` to manage GPU memory pinning and ensure correct synchronization across tensor-parallel (TP) workers [tests/v1/lazy_offload/test_worker_adapter.py:2-9]().

### Store-Receipt Contract
The scheduler unpins a drained batch's GPU blocks only after receiving one store-completion receipt per worker rank [tests/v1/lazy_offload/test_worker_adapter.py:2-9](). Non-writer ranks (e.g., in MLA with TP > 1) and unhealthy workers immediately generate synthetic receipts to prevent permanent block leaks and hanging scheduling loops [tests/v1/lazy_offload/test_worker_adapter.py:86-116]().

Sources: [tests/v1/lazy_offload/test_worker_adapter.py:2-116]()

# End of 3.1.3 Lazy Offload

---

