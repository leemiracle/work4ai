<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 5 Memory Management · fetched 2026-11-17 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/allocator.cc](ruy/allocator.cc)
- [ruy/allocator.h](ruy/allocator.h)
- [ruy/prepacked_cache.cc](ruy/prepacked_cache.cc)
- [ruy/prepacked_cache.h](ruy/prepacked_cache.h)
- [ruy/prepacked_cache_test.cc](ruy/prepacked_cache_test.cc)
- [ruy/system_aligned_alloc.cc](ruy/system_aligned_alloc.cc)
- [ruy/system_aligned_alloc.h](ruy/system_aligned_alloc.h)

</details>



Ruy employs specialized memory management strategies designed to minimize allocation overhead during matrix multiplication and to optimize CPU cache utilization. The system is built around a fast bump-pointer allocator for transient data and an LRU (Least Recently Used) cache for prepacked matrices to avoid redundant packing operations.

### Memory System Architecture

The following diagram illustrates the relationship between the high-level memory components and the underlying system allocation.

**Memory Subsystem Overview**
```mermaid
graph TD
    subgraph "High-Level Management"
        PC["ruy::PrepackedCache"]
        A["ruy::Allocator"]
    end

    subgraph "System Interface"
        SAA["ruy::detail::SystemAlignedAlloc"]
        SAF["ruy::detail::SystemAlignedFree"]
    end

    subgraph "Storage"
        B["Bump-pointer Buffer (ptr_)"]
        FB["Fallback Blocks (fallback_blocks_)"]
        CM["Cache Map (unordered_map)"]
    end

    A -- "Uses for initial/fallback" --> SAA
    PC -- "Allocates PEMat buffers" --> SAA
    A -- "Manages" --> B
    A -- "Stores overflow" --> FB
    PC -- "Tracks entries" --> CM
```
Sources: [ruy/allocator.h:44-58](), [ruy/prepacked_cache.h:133-136](), [ruy/system_aligned_alloc.h:44-47]()

---

## Allocator & System-Aligned Allocation

The `ruy::Allocator` is a specialized bump-pointer allocator designed to converge to a steady state where all allocations are serviced from a single pre-allocated buffer [ruy/allocator.h:26-27](). It is primarily used for transient memory needs during a `ruy::Mul` call, such as temporary buffers for packing.

### Key Characteristics:
*   **Bump-Pointer Mechanism**: Uses `ptr_`, `current_`, and `size_` to perform O(1) allocations [ruy/allocator.h:46-46]().
*   **Fallback Strategy**: If the main buffer is exhausted, it allocates "fallback blocks" from the system [ruy/allocator.cc:38-46]().
*   **Steady-State Convergence**: During `FreeAll()`, if fallback blocks were used, the allocator reallocates its main buffer to the total required size to prevent future fallbacks [ruy/allocator.cc:126-129]().
*   **Cache-Aliasing Avoidance**: Provides `AllocateBytesAvoidingAliasingWith` to prevent L1D cache conflicts between source and packed data [ruy/allocator.cc:60-104]().
*   **Alignment**: All allocations are aligned to `kMinimumBlockAlignment` (64 bytes), which satisfies SIMD requirements and ARM exclusive reservation granules [ruy/system_aligned_alloc.h:42-42]().

For details, see [Allocator & System-Aligned Allocation](#5.1).

**Sources**: [ruy/allocator.h:59-96](), [ruy/allocator.cc:24-58](), [ruy/system_aligned_alloc.h:25-42]()

---

## Prepacked Matrix Cache

The `ruy::PrepackedCache` provides a mechanism to store and reuse matrices that have already been transformed into the back-end's preferred SIMD layout [ruy/prepacked_cache.h:27-28](). This is critical for performance in scenarios like RNNs or inference where the same weight matrix is reused across multiple calls.

### Key Characteristics:
*   **LRU Eviction**: When `max_buffers_bytes_` is exceeded, the cache ejects the least recently used entry based on a simple integer `Timestamp` [ruy/prepacked_cache.h:86-91](), [ruy/prepacked_cache.cc:112-127]().
*   **Cache Key**: Entries are identified by a `Key` consisting of the source data pointer, the `PMatLayout` (which includes kernel-specific tiling info), and the `zero_point` [ruy/prepacked_cache.h:68-75]().
*   **Buffer Management**: It manages `PEMat` (Pre-Emerged Matrix) structures, allocating and freeing both the `data` (reordered elements) and `sums` (row/column sums for quantization) buffers [ruy/prepacked_cache.cc:29-39]().
*   **Ownership**: Each `ruy::Context` typically owns a `PrepackedCache` instance [ruy/prepacked_cache.h:38-38]().

For details, see [Prepacked Matrix Cache](#5.2).

**Sources**: [ruy/prepacked_cache.h:41-137](), [ruy/prepacked_cache.cc:79-110](), [ruy/prepacked_cache_test.cc:54-78]()

---

## Data Structures and Entities

The following diagram maps the logical memory concepts to the specific C++ entities used in the implementation.

**Memory Entity Mapping**
```mermaid
classDiagram
    class Allocator {
        +AllocateBytes(num_bytes)
        +FreeAll()
        -void* ptr_
        -vector~void*~ fallback_blocks_
    }
    class PrepackedCache {
        +Get(src_data, packed_matrix)
        -EjectOne()
        -unordered_map~Key, Entry~ cache_
    }
    class PEMat {
        +void* data
        +void* sums
        +PMatLayout layout
    }
    class SystemAligned {
        +SystemAlignedAlloc(bytes)
        +SystemAlignedFree(ptr)
    }

    Allocator ..> SystemAligned : calls
    PrepackedCache ..> SystemAligned : calls
    PrepackedCache "1" *-- "many" PEMat : manages
    PEMat "1" -- "1" PMatLayout : contains
```
Sources: [ruy/allocator.h:59-96](), [ruy/prepacked_cache.h:41-137](), [ruy/system_aligned_alloc.h:44-47](), [ruy/mat.h:1-100]()

---

## Child Pages

*   [Allocator & System-Aligned Allocation](#5.1): Deep dive into the bump-pointer implementation, memory alignment logic, and cache-aliasing mitigation strategies.
*   [Prepacked Matrix Cache](#5.2): Detailed explanation of the LRU policy, cache key hashing, and the API for explicit prepacking of constant matrices.

---

