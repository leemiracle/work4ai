<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page CUDA Caching Allocator · fetched 2026-11-17 -->

# CUDA Caching Allocator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c10/core/CachingDeviceAllocator.h](c10/core/CachingDeviceAllocator.h)
- [c10/cuda/CUDAAllocatorConfig.cpp](c10/cuda/CUDAAllocatorConfig.cpp)
- [c10/cuda/CUDAAllocatorConfig.h](c10/cuda/CUDAAllocatorConfig.h)
- [c10/cuda/CUDACachingAllocator.cpp](c10/cuda/CUDACachingAllocator.cpp)
- [c10/cuda/CUDACachingAllocator.h](c10/cuda/CUDACachingAllocator.h)
- [c10/cuda/CUDAMallocAsyncAllocator.cpp](c10/cuda/CUDAMallocAsyncAllocator.cpp)
- [test/test_cuda.py](test/test_cuda.py)
- [torch/_C/__init__.pyi.in](torch/_C/__init__.pyi.in)
- [torch/csrc/cuda/CUDAPluggableAllocator.cpp](torch/csrc/cuda/CUDAPluggableAllocator.cpp)
- [torch/csrc/cuda/CUDAPluggableAllocator.h](torch/csrc/cuda/CUDAPluggableAllocator.h)
- [torch/csrc/cuda/Module.cpp](torch/csrc/cuda/Module.cpp)
- [torch/cuda/memory.py](torch/cuda/memory.py)

</details>



## Purpose and Scope

This page provides an end-to-end technical explanation of PyTorch's CUDA caching allocator system (`CUDACachingAllocator`). It details the internal data structures such as memory blocks, segments, and pools, outlines how the allocator manages memory with stream safety via `recordStream()`, explains backend alternatives (`cudaMallocAsync` and `CUDAPluggableAllocator`), expandable segments, configuration knobs, and debugging facilities including memory snapshots.

It focuses on the native `CUDACachingAllocator` implementation used for general CUDA memory management at runtime. For CUDA Graph capture and related private pool handling, see section [3.2.2](). For a broader CUDA backend overview, see [3.2]().

Sources: [c10/cuda/CUDACachingAllocator.cpp:101-133](), [c10/cuda/CUDACachingAllocator.h:127-183]()

---

## Overview

CUDA memory allocation operations (`cudaMalloc`/`cudaFree`) are costly, so PyTorch’s CUDA caching allocator maintains its own pool of device memory to amortize overhead. Freed memory blocks are cached and reused when future allocations request compatible sizes on the same stream.

Key allocator design points [c10/cuda/CUDACachingAllocator.cpp:101-133]():

- **Stream-scoped Allocations**: A cached block freed on one stream can only be re-allocated on the same stream, but not on any other stream without synchronization.
- **Size-based Pools**: Large (>1MB) and small allocations are stored in separate pools. Small requests are packed into 2MB buffers.
- **Fragmentation Reduction**: Requests between 1MB and 10MB will allocate and split a 20MB block if no suitable free block exists.
- **Split Prevention**: Blocks $\ge$ `max_split_size` are not allowed to be split to reduce fragmentation.
- **Synchronization**: The library provides `recordStream()` to ensure blocks used on multiple streams are not reused before work on those streams completes.

The allocator is implemented in the `c10::cuda::CUDACachingAllocator` namespace, with the core native allocator logic inside `Native` [c10/cuda/CUDACachingAllocator.cpp:101-133](). It exposes the `CUDAAllocator` interface [c10/cuda/CUDACachingAllocator.h:127-183]().

Sources: [c10/cuda/CUDACachingAllocator.cpp:101-133](), [c10/cuda/CUDACachingAllocator.h:127-183]()

---

## Core Data Structures

### `Block`

A `Block` represents a contiguous range of GPU memory, often a subdivision of a larger device allocation called a segment. While the full definition is internal to the implementation, its state is reflected in the `BlockInfo` struct used for snapshots [c10/core/CachingDeviceAllocator.h:83-91]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `size` | `size_t` | Total size of the block in bytes [c10/core/CachingDeviceAllocator.h:84](). |
| `requested_size` | `size_t` | Original size requested by the user [c10/core/CachingDeviceAllocator.h:85](). |
| `allocated` | `bool` | True if currently owned by a tensor [c10/core/CachingDeviceAllocator.h:87](). |
| `active` | `bool` | True if allocated or used by a stream [c10/core/CachingDeviceAllocator.h:88](). |
| `context_when_allocated` | `shared_ptr` | Stack trace context for debugging [c10/core/CachingDeviceAllocator.h:89-90](). |

### `SegmentInfo`

A `SegmentInfo` represents a single contiguous device allocation (e.g., from `cudaMalloc`) [c10/core/CachingDeviceAllocator.h:93-109]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `address` | `size_t` | Base GPU virtual address [c10/core/CachingDeviceAllocator.h:98](). |
| `total_size` | `size_t` | Total size of the underlying allocation [c10/core/CachingDeviceAllocator.h:99](). |
| `is_expandable` | `bool` | True if using virtual memory management [c10/core/CachingDeviceAllocator.h:105](). |
| `blocks` | `vector<BlockInfo>` | Sub-blocks within this segment [c10/core/CachingDeviceAllocator.h:107](). |

### `DeviceStats`

Tracks allocation metrics per device, including retries and OOM counts [c10/core/CachingDeviceAllocator.h:13-70]().

### Architectural Code-Entity Mapping Diagram

```mermaid
classDiagram
    class CUDACachingAllocatorNamespace {
      "+c10::cuda::CUDACachingAllocator"
    }

    class CUDAAllocator {
      "+raw_alloc(size_t)"
      "+raw_alloc_with_stream(size_t, cudaStream_t)"
      "+raw_delete(void*)"
      "+recordStream(DataPtr, Stream)"
    }

    class NativeNamespace {
      "+c10::cuda::CUDACachingAllocator::Native"
    }

    class DeviceCachingAllocator {
      "-small_blocks: BlockPool"
      "-large_blocks: BlockPool"
      "+malloc(size_t, cudaStream_t)"
      "+free(void*)"
    }

    class BlockInfo {
      "+size: size_t"
      "+allocated: bool"
      "+active: bool"
    }

    class SegmentInfo {
      "+address: size_t"
      "+total_size: size_t"
      "+blocks: vector~BlockInfo~"
    }

    CUDACachingAllocatorNamespace --> CUDAAllocator : "defines"
    CUDAAllocator <|-- NativeCUDAAllocator : "implements"
    NativeNamespace --> DeviceCachingAllocator : "contains logic for"
    DeviceCachingAllocator --> SegmentInfo : "manages"
    SegmentInfo "1" *-- "many" BlockInfo : "contains"
```
Sources: [c10/cuda/CUDACachingAllocator.h:127-183](), [c10/core/CachingDeviceAllocator.h:13-110](), [c10/cuda/CUDACachingAllocator.cpp:101-133]()

---

## Allocation Lifecycle and Stream Safety

### Allocation Procedure

1. **Size Rounding**: Requests are categorized into small ($\le$ 1MB) or large pools [c10/cuda/CUDACachingAllocator.cpp:115-117]().
2. **Best-fit Search**: The allocator attempts to find the smallest cached block that fits the requested size on the specified stream [c10/cuda/CUDACachingAllocator.cpp:108-110]().
3. **Splitting**: If a block is larger than requested, it may be split into an allocated portion and a free remainder [c10/cuda/CUDACachingAllocator.cpp:109-110]().
4. **Fallback/OOM Recovery**: If no block is found, it calls `cudaMalloc`. If that fails, it attempts to free unused cached blocks or calls registered `FreeMemoryCallback`s [c10/cuda/CUDACachingAllocator.cpp:111-114]().

### Stream Safety via `recordStream`

The allocator provides `recordStream()` to handle cross-stream data dependencies [c10/cuda/CUDACachingAllocator.cpp:129-132]().

- **Mechanism**: When a tensor is used on a stream other than its allocation stream, `recordStream` ensures the block is not reused until all recorded streams complete their work.
- **Implementation**: The allocator inserts CUDA events on the streams using the block. The block is only returned to the free pool once these events have been processed.

### Allocation Decision Flow Diagram

```mermaid
flowchart TD
    A["caching_allocator_alloc(size, stream)"] --> B{"Is size <= 1MB?"}
    B -- "Yes" --> C["Search Small BlockPool"]
    B -- "No" --> D["Search Large BlockPool"]
    C --> E{"Suitable block found?"}
    D --> E
    E -- "Yes" --> F{"Block >> size?"}
    F -- "Yes" --> G["Split Block"]
    F -- "No" --> H["Mark Block Allocated"]
    G --> H
    H --> I["Return Pointer"]
    E -- "No" --> J["Call cudaMalloc"]
    J -- "Success" --> I
    J -- "Failure" --> K["Process pending cuda_events"]
    K --> L["Free unsplit cached segments"]
    L --> M["Invoke FreeMemoryCallbacks"]
    M --> N["Retry cudaMalloc"]
    N -- "Success" --> I
    N -- "Failure" --> O["Raise OutOfMemoryError"]
```
Sources: [c10/cuda/CUDACachingAllocator.cpp:101-133](), [torch/cuda/memory.py:103-137]()

---

## Allocator Backends: `native`, `cudaMallocAsync`, and `CUDAPluggableAllocator`

PyTorch supports multiple backend implementations adhering to the `CUDAAllocator` interface [c10/cuda/CUDACachingAllocator.h:127-183]():

1. **`native`**: The traditional caching allocator described above, managing sub-blocks and memory segments explicitly via `cudaMalloc` and block splitting [c10/cuda/CUDACachingAllocator.cpp:101-133]().
2. **`cudaMallocAsync`**: Delegates memory management to CUDA's stream-ordered memory allocator (`cudaMallocAsync` / `cudaFreeAsync`) implemented in `c10::cuda::CUDACachingAllocator::CudaMallocAsync` [c10/cuda/CUDAMallocAsyncAllocator.cpp:12-26](). It leverages driver-level memory pooling while tracking stream usage and handles CUDA graph interactions.
3. **`CUDAPluggableAllocator`**: Allows registering custom allocation and deallocation function pointers (e.g., from external shared libraries or Python) via `torch.cuda.CUDAPluggableAllocator` [torch/csrc/cuda/CUDAPluggableAllocator.h:12-41]().

Sources: [c10/cuda/CUDACachingAllocator.h:127-183](), [c10/cuda/CUDAMallocAsyncAllocator.cpp:12-26](), [torch/csrc/cuda/CUDAPluggableAllocator.h:12-41]()

---

## Expandable Segments

When `expandable_segments` is enabled via configuration, the allocator utilizes CUDA Virtual Memory Management APIs (`cuMemAddressReserve`, `cuMemCreate`, `cuMemMap`, `cuMemSetAccess`) rather than traditional `cudaMalloc`.

- **Mechanism**: Segments are allocated as large virtual address reservations that can be physically expanded or shrunk via mapping/unmapping memory pages (`cuMemMap` / `cuMemUnmap`). This dramatically reduces external fragmentation and avoids costly full segment reallocations.
- **Tracking**: Process-wide virtual address gauges track expandable segment reserves (`g_expandable_segments_reserved_bytes`) [c10/cuda/CUDACachingAllocator.cpp:84-91]().

Sources: [c10/cuda/CUDACachingAllocator.cpp:84-91](), [c10/cuda/CUDAAllocatorConfig.cpp:16-28]()

---

## Configuration Knobs via `CUDAAllocatorConfig`

The allocator is configured via the `PYTORCH_CUDA_ALLOC_CONF` environment variable, parsed by `CUDAAllocatorConfig` [c10/cuda/CUDAAllocatorConfig.cpp:75-149]().

| Key | Type | Description |
| :--- | :--- | :--- |
| `backend` | `string` | Selects between `native` and `cudaMallocAsync` [c10/cuda/CUDAAllocatorConfig.cpp:81-83](). |
| `expandable_segments` | `bool` | Uses `cuMemMap` to allow segments to grow/shrink without physical `cudaFree` [c10/cuda/CUDAAllocatorConfig.h:74](). |
| `max_split_size_mb` | `int` | Prevents blocks larger than this from being split [c10/cuda/CUDAAllocatorConfig.h:63-65](). |
| `per_process_memory_fraction` | `float` | Limits the fraction of GPU memory PyTorch can use [c10/cuda/CUDAAllocatorConfig.h:93-95](). |
| `throw_on_cudamalloc_oom` | `bool` | Throws OOM early if an allocation is likely to fail [c10/cuda/CUDAAllocatorConfig.h:157-159](). |

Sources: [c10/cuda/CUDAAllocatorConfig.cpp:75-149](), [c10/cuda/CUDAAllocatorConfig.h:59-167]()

---

## Debugging and Snapshot Support

### Snapshot API

The allocator can generate a `SnapshotInfo` struct containing a point-in-time view of all memory [c10/cuda/CUDACachingAllocator.h:79-86]().

- **Segments/Blocks**: A list of all `SegmentInfo` and `BlockInfo` objects [c10/cuda/CUDACachingAllocator.h:80]().
- **Traces**: A history of `TraceEntry` objects representing `ALLOC`, `FREE_REQUESTED`, `SEGMENT_ALLOC`, `SEGMENT_MAP`, `SEGMENT_UNMAP`, etc. [c10/core/CachingDeviceAllocator.h:128-146]().
- **Metadata**: Includes allocator settings and roundup policies [c10/cuda/CUDACachingAllocator.h:83]().

### Python Interface

Users interact with these features via `torch.cuda.memory`:
- `memory_snapshot()`: Captures the current memory state [torch/cuda/memory.py:58]().
- `memory_stats()`: Returns a dictionary of `DeviceStats` [torch/cuda/memory.py:42]().
- `caching_allocator_alloc()`: Manual raw allocation [torch/cuda/memory.py:104-137]().

Sources: [c10/cuda/CUDACachingAllocator.h:79-86](), [c10/core/CachingDeviceAllocator.h:128-146](), [torch/cuda/memory.py:42-58]()

---

## References and Source Citations

- `c10/cuda/CUDACachingAllocator.cpp:101-133` (Native allocator design)
- `c10/cuda/CUDACachingAllocator.h:127-183` (Allocator interface)
- `c10/core/CachingDeviceAllocator.h:13-182` (Stats, BlockInfo, SegmentInfo, TraceEntry)
- `c10/cuda/CUDAAllocatorConfig.cpp:75-149` (Config parsing)
- `c10/cuda/CUDAAllocatorConfig.h:59-167` (Config accessors)
- `torch/cuda/memory.py:34-67` (Python API exports)
- `c10/cuda/CUDAMallocAsyncAllocator.cpp:12-26` (cudaMallocAsync backend)
- `torch/csrc/cuda/CUDAPluggableAllocator.h:12-41` (Pluggable allocator backend)
- `test/test_cuda.py:32-37` (Visualization tools)

---

