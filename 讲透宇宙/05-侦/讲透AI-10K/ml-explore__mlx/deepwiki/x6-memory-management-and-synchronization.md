<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · extra page Memory Management and Synchronization · fetched 2026-11-19 -->

# Memory Management and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cuda/allocator.cpp](mlx/backend/cuda/allocator.cpp)
- [mlx/backend/cuda/allocator.h](mlx/backend/cuda/allocator.h)
- [mlx/backend/cuda/cuda_utils.h](mlx/backend/cuda/cuda_utils.h)
- [mlx/backend/cuda/device.cpp](mlx/backend/cuda/device.cpp)
- [mlx/backend/cuda/device.h](mlx/backend/cuda/device.h)
- [mlx/backend/cuda/eval.cpp](mlx/backend/cuda/eval.cpp)
- [mlx/backend/cuda/event.cu](mlx/backend/cuda/event.cu)
- [mlx/backend/cuda/event.h](mlx/backend/cuda/event.h)
- [mlx/backend/cuda/fence.cpp](mlx/backend/cuda/fence.cpp)
- [mlx/backend/cuda/wddm.cpp](mlx/backend/cuda/wddm.cpp)
- [mlx/backend/cuda/wddm.h](mlx/backend/cuda/wddm.h)
- [mlx/backend/cuda/worker.cpp](mlx/backend/cuda/worker.cpp)
- [mlx/backend/cuda/worker.h](mlx/backend/cuda/worker.h)
- [mlx/memory.h](mlx/memory.h)
- [python/src/memory.cpp](python/src/memory.cpp)
- [python/tests/test_memory.py](python/tests/test_memory.py)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/cuda_tests.cpp](tests/cuda_tests.cpp)

</details>



This document describes the CUDA backend's memory management and synchronization systems. It covers the `CudaAllocator` with its pooling and caching strategies, unified memory support, the synchronization primitives (`CudaEvent` and `AtomicEvent`), and the `Worker` class for asynchronous task execution.

For CUDA device management and graph capture, see [Device and CUDA Graph System](#4.3.1). For the Metal backend's approach to memory and synchronization, see [Device Management and Command Encoding](#4.2.1).

---

## Memory Allocator Architecture

The CUDA backend uses `CudaAllocator` to manage GPU and unified memory allocations. It implements a multi-tier allocation strategy with caching, pooling, and automatic fallback to unified memory when needed.

### Memory Allocation Strategy

```mermaid
graph TB
    subgraph "AllocationRequest"
        REQ["malloc_async(size,device,stream)"]
    end
    
    subgraph "SizeClassification"
        TINY["size<=8bytes"]
        SMALL["8<size<16384bytes"]
        LARGE["size>=16384bytes"]
    end
    
    subgraph "MemoryTiers"
        SCALAR["SmallSizePool"]
        CACHE["BufferCache<CudaBuffer>"]
        UNIFIED["UnifiedMemory"]
        DEVICE["DeviceMemory"]
    end
    
    subgraph "MemoryTypes"
        MANAGED["ManagedMemory"]
        PINNED["PinnedHostMemory"]
        GPU["DeviceOnlyMemory"]
    end
    
    REQ --> TINY
    REQ --> SMALL
    REQ --> LARGE
    
    TINY --> SCALAR
    TINY -.->|"cache miss"| UNIFIED
    
    SMALL --> CACHE
    CACHE -.->|"cache miss,device=-1"| UNIFIED
    CACHE -.->|"cache miss,device>=0"| DEVICE
    
    LARGE --> CACHE
    
    SCALAR --> MANAGED
    SCALAR --> PINNED
    
    UNIFIED --> MANAGED
    UNIFIED -.->|"fallback"| PINNED
    
    DEVICE --> GPU
```

**Allocation Flow**

The allocator implements a three-tier strategy based on allocation size:
1. **Tiny allocations ($\le 8$ bytes)**: Use `SmallSizePool` for fast allocation without individual `cudaMalloc` calls [mlx/backend/cuda/allocator.cpp:176-182]().
2. **Small allocations ($8 < \text{size} < 16384$)**: Round to the next power of 2, use cache [mlx/backend/cuda/allocator.cpp:178-179]().
3. **Large allocations ($\ge 16384$)**: Round to page multiples (16,384 bytes), use cache [mlx/backend/cuda/allocator.cpp:180-182]().

Sources: [mlx/backend/cuda/allocator.cpp:147-225](), [mlx/backend/cuda/allocator.h:50-88]()

---

### CudaBuffer and Buffer Structure

```mermaid
classDiagram
    class CudaBuffer {
        +void* data
        +size_t size
        +int device
    }
    
    class Buffer {
        +void* ptr()
        +void* raw_ptr()
    }
    
    class SmallSizePool {
        -Block* buffer_
        -void* data_
        -Block* next_free_
        +CudaBuffer* malloc()
        +void free(CudaBuffer* buf)
        +bool in_pool(CudaBuffer* buf)
    }
    
    class CudaAllocator {
        -BufferCache~CudaBuffer~ buffer_cache_
        -SmallSizePool scalar_pool_
        -vector~CudaStream~ free_streams_
        -vector~cudaMemPool_t~ mem_pools_
        +Buffer malloc_async(size, device, stream)
        +void free(Buffer)
        +void move_to_unified_memory(CudaBuffer&)
    }
    
    Buffer --> CudaBuffer : "wraps"
    CudaAllocator --> SmallSizePool : "owns"
    CudaAllocator --> CudaBuffer : "manages"
    SmallSizePool --> CudaBuffer : "allocates"
```

**CudaBuffer Structure**

The `CudaBuffer` structure tracks memory allocations:
- `data`: Pointer to allocated memory [mlx/backend/cuda/allocator.h:22]()
- `size`: Size in bytes [mlx/backend/cuda/allocator.h:23]()
- `device`: Device index (-1 indicates unified memory: managed or pinned host memory) [mlx/backend/cuda/allocator.h:24]()

Sources: [mlx/backend/cuda/allocator.h:21-25](), [mlx/backend/cuda/allocator.h:50-88]()

---

### SmallSizePool Implementation

The `SmallSizePool` optimizes allocations of 8 bytes or smaller by pre-allocating a unified memory pool [mlx/backend/cuda/allocator.cpp:30-34]().

| Property | Value |
|----------|-------|
| Block size | 8 bytes (`small_block_size`) [mlx/backend/cuda/allocator.cpp:30]() |
| Pool size | 65,536 bytes (`small_pool_size`) [mlx/backend/cuda/allocator.cpp:34]() |
| Number of blocks | 4,096 [mlx/backend/cuda/allocator.cpp:92]() |
| Memory type | Unified (managed or pinned) [mlx/backend/cuda/allocator.cpp:96]() |
| Data structure | Free list (singly-linked) [mlx/backend/cuda/allocator.cpp:108-113]() |

**Pool Initialization**

```mermaid
sequenceDiagram
    participant SP as SmallSizePool
    participant UM as UnifiedMemory
    participant GPU as Device
    
    SP->>UM: unified_malloc(65536)
    alt Managed memory supported
        loop For each device
            SP->>GPU: cudaMemAdvise(setAccessedBy)
        end
    end
    SP->>SP: Initialize free list chain
```

Sources: [mlx/backend/cuda/allocator.cpp:91-139](), [mlx/backend/cuda/allocator.h:27-48]()

---

### Unified Memory Support

The allocator supports unified memory configurations based on device capabilities:

```mermaid
graph TD
    CHECK["supports_managed_memory()"] --> CAP{"All devices support concurrentManagedAccess?"}
    CAP -->|Yes| WIN{"Windows/WSL/Tegra?"}
    WIN -->|Yes| LIM["Limited unified memory mode"]
    WIN -->|No| MGR["cudaMallocManaged"]
    CAP -->|No| PNN["cudaMallocHost (Pinned)"]
```

**Detection Logic**

The `supports_managed_memory()` function checks whether all devices report `concurrentManagedAccess` capability [mlx/backend/cuda/allocator.cpp:36-57](). If unsupported (e.g., on certain Windows/WSL configurations or Tegra boards), it falls back to pinned host memory (`cudaMallocHost`) [mlx/backend/cuda/allocator.cpp:64-66]().

Sources: [mlx/backend/cuda/allocator.cpp:36-76](), [mlx/backend/cuda/allocator.h:59]()

---

### Buffer Cache and Memory Pressure

`CudaAllocator` maintains an `LRUCache`-backed `BufferCache<CudaBuffer>` to reuse allocations [mlx/backend/cuda/allocator.cpp:147-151](). Under memory pressure, when active memory plus cache plus requested allocation exceeds the memory limit, cached buffers are released [mlx/backend/cuda/allocator.cpp:192-197]().

Sources: [mlx/backend/cuda/allocator.cpp:147-168](), [mlx/backend/cuda/allocator.cpp:188-198]()

---

## Synchronization Primitives

The CUDA backend provides multiple synchronization primitives tailored for GPU-GPU and CPU-GPU workflows.

### Event Types Overview

```mermaid
graph TB
    subgraph "EventAPI"
        EVT["Event"]
        FNC["Fence"]
    end
    
    subgraph "Primitives"
        CE["CudaEvent<br/>Native cudaEvent_t"]
        AE["AtomicEvent<br/>Atomic unified memory ref"]
    end
    
    EVT --> CE
    EVT --> AE
    FNC --> AE
```

Sources: [mlx/backend/cuda/event.h:28-76](), [mlx/backend/cuda/fence.cpp:10-25]()

---

### CudaEvent: Native CUDA Events

`CudaEvent` wraps `cudaEvent_t` using a per-device `CudaEventPool` to cache and reuse event handles without thread contention overhead [mlx/backend/cuda/event.cu:26-88]().

| Operation | Method | Description |
|-----------|--------|-------------|
| Record | `record(cudaStream_t)` | Records event in stream [mlx/backend/cuda/event.cu:101-104]() |
| Wait (CPU) | `wait()` | Blocks CPU until event completes [mlx/backend/cuda/event.cu:90-94]() |
| Wait (GPU) | `wait(cudaStream_t)` | Makes stream wait for event [mlx/backend/cuda/event.cu:96-99]() |
| Query | `completed()` | Non-blocking status check [mlx/backend/cuda/event.cu:106-109]() |

Sources: [mlx/backend/cuda/event.cu:26-114](), [mlx/backend/cuda/event.h:28-52]()

---

### AtomicEvent: CPU-GPU Synchronization

`AtomicEvent` provides synchronization across CPU and GPU contexts using `cuda::atomic_ref` on unified or pinned host memory [mlx/backend/cuda/event.cu:210-240](). It handles hardware configurations where native hardware coherency is absent [mlx/backend/cuda/event.cu:210-235]().

Sources: [mlx/backend/cuda/event.cu:166-326](), [mlx/backend/cuda/event.h:56-76]()

---

### Fence Class

`Fence` manages cross-device and CPU-GPU ordering by tracking updates and utilizing `AtomicEvent` or native CUDA events [mlx/backend/cuda/fence.cpp:10-66]().

Sources: [mlx/backend/cuda/fence.cpp:10-66]()

---

## Worker Thread System

The `Worker` class runs an dedicated background thread per encoder to execute completion tasks asynchronously [mlx/backend/cuda/worker.cpp:8-89]().

```mermaid
sequenceDiagram
    participant App as Main/Evaluation Thread
    participant W as Worker
    participant S as CudaStream
    
    App->>W: add_task(task)
    App->>W: commit(stream)
    Note over W: Records signal event on stream
    S->>W: cudaLaunchHostFunc callback triggers signal
    W->>W: Wake up thread & execute pending tasks
```

Sources: [mlx/backend/cuda/worker.cpp:8-89](), [mlx/backend/cuda/worker.h]()

---

## Integration with Command Encoder

The `CommandEncoder` orchestrates execution state:
- `add_temporary(arr)`: Preserves array buffer references until stream synchronization [mlx/backend/cuda/device.h:108-110]()
- `add_completed_handler(task)`: Queues completion callbacks on the `Worker` [mlx/backend/cuda/device.cpp:220-222]()
- `commit()`: Flushes graph execution and schedules completion notifications [mlx/backend/cuda/eval.cpp:73-78]()

Sources: [mlx/backend/cuda/device.cpp:220-222](), [mlx/backend/cuda/device.h:108-110](), [mlx/backend/cuda/eval.cpp:43-79]()

---

## Memory Statistics and Control

`CudaAllocator` exposes metrics and cache controls:
- `get_active_memory()`: Returns currently allocated bytes [mlx/backend/cuda/allocator.h:61]()
- `get_peak_memory()`: Returns peak usage [mlx/backend/cuda/allocator.h:62]()
- `set_memory_limit(limit)`: Sets memory ceiling [mlx/backend/cuda/allocator.h:65]()
- `clear_cache()`: Reclaims cached buffers [mlx/backend/cuda/allocator.h:68]()

Sources: [mlx/backend/cuda/allocator.cpp:345-390](), [mlx/backend/cuda/allocator.h:61-68]()

---

