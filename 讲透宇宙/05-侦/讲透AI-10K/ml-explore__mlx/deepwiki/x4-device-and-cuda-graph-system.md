<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · extra page Device and CUDA Graph System · fetched 2026-11-19 -->

# Device and CUDA Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cuda/allocator.cpp](mlx/backend/cuda/allocator.cpp)
- [mlx/backend/cuda/allocator.h](mlx/backend/cuda/allocator.h)
- [mlx/backend/cuda/conv.cpp](mlx/backend/cuda/conv.cpp)
- [mlx/backend/cuda/cuda_utils.h](mlx/backend/cuda/cuda_utils.h)
- [mlx/backend/cuda/cudnn_utils.cpp](mlx/backend/cuda/cudnn_utils.cpp)
- [mlx/backend/cuda/cudnn_utils.h](mlx/backend/cuda/cudnn_utils.h)
- [mlx/backend/cuda/device.cpp](mlx/backend/cuda/device.cpp)
- [mlx/backend/cuda/device.h](mlx/backend/cuda/device.h)
- [mlx/backend/cuda/eval.cpp](mlx/backend/cuda/eval.cpp)
- [mlx/backend/cuda/event.cu](mlx/backend/cuda/event.cu)
- [mlx/backend/cuda/event.h](mlx/backend/cuda/event.h)
- [mlx/backend/cuda/fence.cpp](mlx/backend/cuda/fence.cpp)
- [mlx/backend/cuda/lru_cache.h](mlx/backend/cuda/lru_cache.h)
- [mlx/backend/cuda/scaled_dot_product_attention.cpp](mlx/backend/cuda/scaled_dot_product_attention.cpp)
- [mlx/backend/cuda/utils.cpp](mlx/backend/cuda/utils.cpp)
- [mlx/backend/cuda/utils.h](mlx/backend/cuda/utils.h)
- [mlx/backend/cuda/worker.cpp](mlx/backend/cuda/worker.cpp)
- [mlx/backend/cuda/worker.h](mlx/backend/cuda/worker.h)

</details>



This document describes the CUDA device management infrastructure and the CUDA graph system used to batch and optimize GPU operations in the MLX CUDA backend. It covers the `Device` and `CommandEncoder` classes, CUDA graph capture and replay, graph caching and updates, and integration with external libraries like cuDNN and cuBLAS.

For information about memory allocation and synchronization primitives, see [4.3.2](). For build configuration and dynamic library loading, see [4.3.3]().

## Overview

The CUDA backend uses a two-level architecture for device management and command execution:
- **`Device`**: Singleton per physical CUDA device, managing device properties, capabilities, and active context binding [mlx/backend/cuda/device.cpp:40-70]().
- **`CommandEncoder`**: Per-stream command builder that constructs, captures, and executes CUDA graphs or raw kernel nodes [mlx/backend/cuda/device.h:21-166]().

CUDA graphs allow sequences of GPU operations to be captured once and replayed multiple times with minimal driver overhead.

Sources: [mlx/backend/cuda/device.h:13-218](), [mlx/backend/cuda/device.cpp:40-70]()

---

## Device Management

### The `Device` Class

The `Device` class (`mlx::core::cu::Device`) represents a single physical CUDA device. It queries and stores hardware attributes during construction [mlx/backend/cuda/device.cpp:40-55]():

```mermaid
graph TB
    subgraph "Code Entity Space: mlx::core::cu"
        D["Device(int device)<br/>mlx/backend/cuda/device.h"]
        CC["compute_capability_major_<br/>compute_capability_minor_"]
        CM["concurrent_managed_access_"]
        HM["managed_memory_"]
        MP["memory_pools_"]
        MC["make_current()<br/>Thread-local cache"]
    end
    
    D --> CC
    D --> CM
    D --> HM
    D --> MP
    D --> MC
```

**Diagram: Device Class Entity Structure**

Sources: [mlx/backend/cuda/device.h:168-210](), [mlx/backend/cuda/device.cpp:40-69]()

### Device Capabilities and Context Switching

During construction, `Device` queries CUDA attributes via `cudaDeviceGetAttribute` [mlx/backend/cuda/device.cpp:41-54]():

| Capability Attribute | CUDA Attribute Flag | Purpose |
|----------------------|---------------------|---------|
| `compute_capability_major_` | `cudaDevAttrComputeCapabilityMajor` | Determines graph limits and architecture features [mlx/backend/cuda/device.cpp:41-42]() |
| `compute_capability_minor_` | `cudaDevAttrComputeCapabilityMinor` | Fine-grained capability checks [mlx/backend/cuda/device.cpp:43-44]() |
| `concurrent_managed_access_` | `cudaDevAttrConcurrentManagedAccess` | Determines unified memory concurrency support [mlx/backend/cuda/device.cpp:45-48]() |
| `host_native_atomic_` | `cudaDevAttrHostNativeAtomicSupported` | Indicates native host atomic support [mlx/backend/cuda/device.cpp:49-50]() |
| `managed_memory_` | `cudaDevAttrManagedMemory` | Indicates managed memory availability [mlx/backend/cuda/device.cpp:51-52]() |
| `memory_pools_` | `cudaDevAttrMemoryPoolsSupported` | Indicates stream-ordered memory pool support [mlx/backend/cuda/device.cpp:53-54]() |

The `make_current()` method caches the active device using a `thread_local` variable (`current`) to avoid redundant `cudaSetDevice` calls across threads [mlx/backend/cuda/device.cpp:59-69]().

Sources: [mlx/backend/cuda/device.cpp:40-69](), [mlx/backend/cuda/device.h:168-210]()

---

## CommandEncoder Architecture

### Core Design and State

The `CommandEncoder` (`mlx::core::cu::CommandEncoder`) manages graph construction, stream execution, and task scheduling for a specific CUDA stream [mlx/backend/cuda/device.h:21-166]().

```mermaid
graph TB
    subgraph "Code Entity Space: mlx::core::cu::CommandEncoder"
        CE["CommandEncoder(Device& d)"]
        GR["graph_<br/>CudaGraph"]
        ST["stream_<br/>CudaStream"]
        WK["worker_<br/>std::shared_ptr<Worker>"]
        GC["graph_cache_<br/>LRUCache<string, CudaGraphExec>"]
        NM["node_map_<br/>std::unordered_map<uintptr_t, GraphNode>"]
    end
    
    CE --> GR
    CE --> ST
    CE --> WK
    CE --> GC
    CE --> NM
```

**Diagram: CommandEncoder Internal State Layout**

Sources: [mlx/backend/cuda/device.h:21-166](), [mlx/backend/cuda/device.cpp:205-213]()

### Dependency Tracking and Edge Construction

The encoder builds dependency edges between nodes by tracking active inputs and outputs:
1. `set_input_array(const array& arr)` registers buffer usage and sizes [mlx/backend/cuda/device.cpp:224-231]().
2. `insert_graph_dependencies` resolves previous buffer locations using `node_map_` and adds dependency edges (`from_nodes_`, `to_nodes_`) to maintain a deterministic topology [mlx/backend/cuda/device.cpp:129-178]().
3. `CaptureContext` and `ConcurrentContext` handle scoping for external library captures and independent graph branches [mlx/backend/cuda/device.cpp:71-127]().

Sources: [mlx/backend/cuda/device.cpp:71-178](), [mlx/backend/cuda/device.cpp:224-241]()

### Graph Commit Limits

The encoder decides when to commit and execute a graph based on compute-capability-specific limits retrieved via `get_graph_limits()` [mlx/backend/cuda/device.cpp:181-203]():

| Architecture / Compute Capability | Default Operations (`ops`) | Default Memory (`mb`) |
|-----------------------------------|---------------------------|-----------------------|
| A100 (800) | 20 | 400 |
| H100 (900) / B200 (1000) / Blackwell (1200) | 100 | 1000 |
| DGX Spark (1210) | 20 | 25 |

These limits can be overridden via environment variables `MLX_MAX_OPS_PER_BUFFER` and `MLX_MAX_MB_PER_BUFFER` [mlx/backend/cuda/device.cpp:180-202]().

Sources: [mlx/backend/cuda/device.cpp:180-203]()

---

## CUDA Graph Capture, Caching, and Updates

### Capture Contexts

The `CaptureContext` RAII helper initiates CUDA stream capture using `cudaStreamBeginCapture` if `MLX_USE_CUDA_GRAPHS` is enabled [mlx/backend/cuda/device.cpp:17-20], [mlx/backend/cuda/device.cpp:71-78](). Upon destruction, it finalizes the capture via `CudaGraph::end_capture` and inserts the captured child graph into the encoder [mlx/backend/cuda/device.cpp:80-91]().

```mermaid
sequenceDiagram
    participant Caller
    participant CC as "CaptureContext"
    participant Stream as "cudaStream_t"
    participant Graph as "CudaGraph"
    participant Enc as "CommandEncoder"

    Caller->>CC: create CaptureContext(enc)
    CC->>Stream: cudaStreamBeginCapture(stream, ...)
    Note over Caller,Stream: External library calls (e.g., cuDNN, cuBLAS)
    Caller->>CC: destroy CaptureContext
    CC->>Graph: end_capture(stream)
    CC->>Enc: add_graph_node(graph)
```

**Diagram: CaptureContext Flow**

Sources: [mlx/backend/cuda/device.cpp:71-91](), [mlx/backend/cuda/cuda_utils.h:72-77]()

### Graph Caching and LRU Eviction

Compiled graph executions (`CudaGraphExec`) are stored in an `LRUCache` (`graph_cache_`) keyed by a signature string generated from node types (`graph_nodes_key_`) and dependency edges (`graph_deps_key_`) [mlx/backend/cuda/device.h:154-158](). When a graph is committed:
1. The encoder looks up the cache using the generated key.
2. If found, it attempts an in-place update (`cudaGraphExecUpdate`).
3. If not found or update fails, it instantiates a new `CudaGraphExec` using `cudaGraphInstantiate` [mlx/backend/cuda/utils.cpp:72-75]().

Sources: [mlx/backend/cuda/device.h:152-158](), [mlx/backend/cuda/utils.cpp:72-75]()

---

## Integration with External Libraries

### cuDNN and cuBLAS Integration

External library calls (such as cuDNN convolutions, Scaled Dot-Product Attention, and cuBLAS matrix multiplications) are integrated into the command encoding and graph system:
- **Workspaces**: Temporary workspace allocations required by cuDNN/cuBLAS are allocated via `allocate_workspace`, which registers a temporary MLX array with the encoder to guarantee correct buffer lifetimes [mlx/backend/cuda/utils.cpp:82-99]().
- **Caching**: Specialized LRU caches (`sdpa_cache`, `conv_cache`) store compiled `DnnGraph` structures to avoid expensive graph generation overhead during forward and backward passes [mlx/backend/cuda/scaled_dot_product_attention.cpp:178-188](), [mlx/backend/cuda/conv.cpp:41-47]().

Sources: [mlx/backend/cuda/utils.cpp:82-99](), [mlx/backend/cuda/scaled_dot_product_attention.cpp:178-188](), [mlx/backend/cuda/conv.cpp:41-47]()

---

## Summary of Key Classes and Functions

| Entity Name | File Path | Role |
|-------------|-----------|------|
| `mlx::core::cu::Device` | `[mlx/backend/cuda/device.h:168-210]()` | Singleton managing CUDA device capabilities and context. |
| `mlx::core::cu::CommandEncoder` | `[mlx/backend/cuda/device.h:21-166]()` | Encapsulates stream execution, graph capture, and dependency tracking. |
| `mlx::core::CudaGraph` | `[mlx/backend/cuda/cuda_utils.h:72-77]()` | RAII wrapper for `cudaGraph_t`. |
| `mlx::core::CudaGraphExec` | `[mlx/backend/cuda/cuda_utils.h:79-82]()` | RAII wrapper for executable graph instances (`cudaGraphExec_t`). |
| `allocate_workspace` | `[mlx/backend/cuda/utils.cpp:82-99]()` | Helper for allocating temporary aligned workspaces for library routines. |

Sources: [mlx/backend/cuda/device.h:13-218](), [mlx/backend/cuda/cuda_utils.h:71-90](), [mlx/backend/cuda/utils.cpp:82-99]()

---

