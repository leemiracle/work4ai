<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 6 Memory Management · fetched 2026-11-17 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/assembly/memory.ts](std/assembly/memory.ts)
- [std/assembly/rt/index-incremental.ts](std/assembly/rt/index-incremental.ts)
- [std/assembly/rt/index-minimal.ts](std/assembly/rt/index-minimal.ts)
- [std/assembly/rt/index-stub.ts](std/assembly/rt/index-stub.ts)
- [std/assembly/rt/tlsf.ts](std/assembly/rt/tlsf.ts)

</details>



This wiki page describes how memory is organized, allocated, tracked, and reclaimed in AssemblyScript. It covers the core memory management systems that enable safe and efficient memory usage in AssemblyScript programs. For information about specific memory operations like `memcpy` and logical operations, see [Memory Operations](#6.1).

## Overview

AssemblyScript's memory management consists of several integrated components:

1.  **WebAssembly Linear Memory Model**: The fundamental memory architecture.
2.  **Memory Layout**: Organization of data, stack, and heap regions.
3.  **Memory Allocation**: The TLSF algorithm for efficient allocation.
4.  **Garbage Collection**: Strategies like ITCMS and TCMS for automatic memory reclamation.
5.  **Runtime Interface**: The set of built-in functions (`__new`, `__pin`, `__unpin`, `__collect`) that manage the object lifecycle.

Sources: [std/assembly/memory.ts:4-123](), [std/assembly/rt/tlsf.ts:5-10]()

## WebAssembly Memory Model

AssemblyScript uses the WebAssembly linear memory model—a contiguous array of bytes. The memory boundaries are defined by specific symbols provided by the compiler.

### Memory Layout Diagram

```mermaid
graph TD
    subgraph "WebAssembly Linear Memory"
        Data["Data Region"]
        Stack["Stack Region"]
        Heap["Heap Region"]
    end
    
    Data --> DataEnd["__data_end [builtin]\nEnd of static data"]
    Stack --> StackPtr["__stack_pointer [builtin]\nCurrent stack top"]
    Heap --> HeapBase["__heap_base [builtin]\nStart of heap"]
    
    StackPtr -- "Stack grows down" --> HeapBase
    HeapBase -- "Heap grows up" --> MemEnd["memory.size()"]
```

The memory consists of three main regions:
*   **Data Region**: Contains static data such as string literals. Its end is marked by `__data_end`.
*   **Stack Region**: Used for local variables and managed by `__stack_pointer`.
*   **Heap Region**: Used for dynamic allocations, starting at `__heap_base`.

Sources: [std/assembly/memory.ts:81-91]()

## Memory Allocation (TLSF)

AssemblyScript uses the **Two-Level Segregated Fit (TLSF)** memory allocator. It is designed to provide $O(1)$ allocation and deallocation with minimal fragmentation.

### TLSF Code Entity Mapping

```mermaid
graph TD
    subgraph "std/assembly/rt/tlsf.ts"
        RootClass["Root [class]"]
        BlockClass["Block [class]"]
        ROOT_VAR["ROOT [instance]"]
    end

    ROOT_VAR -->|"manages"| RootClass
    RootClass -->|"flMap"| FirstLevel["First Level Bitmap"]
    RootClass -->|"slMap"| SecondLevel["Second Level Bitmaps"]
    
    BlockClass -->|"mmInfo"| SizeTags["Size & Tags (FREE/LEFTFREE)"]
    BlockClass -->|"prev/next"| FreeList["Free List Pointers"]

    ROOT_VAR -->|"contains"| BlockClass
```

The allocator organizes free blocks into size classes. The `Root` structure contains bitmaps (`flMap` and `slMap`) to quickly find the smallest available block that fits a request. Each `Block` contains a header with `mmInfo` (size and status tags) and pointers for the doubly-linked free list.

Sources: [std/assembly/rt/tlsf.ts:19-78](), [std/assembly/rt/tlsf.ts:121-137]()

## Garbage Collection Strategies

AssemblyScript provides multiple runtime modes that determine how memory is reclaimed. For a detailed comparison, see [Runtime and Memory Management](#3.6).

| Runtime Mode | Implementation | Description |
| :--- | :--- | :--- |
| **Incremental** | `itcms.ts` | Incremental Tri-Color Mark and Sweep. Best for low-latency applications. |
| **Minimal** | `tcms.ts` | Non-incremental (Stop-the-world) Mark and Sweep. Smaller binary size. |
| **Stub** | `stub.ts` | A minimal allocator that does not reclaim memory (except for the most recent block). |

### ITCMS Object States
The Incremental GC (ITCMS) uses a tri-color scheme to track reachability during its cycles:
*   **White**: Candidate for collection.
*   **Gray**: Reachable, but its children haven't been scanned.
*   **Black**: Reachable and scanned.

Sources: [std/assembly/rt/index-incremental.ts:1-3](), [std/assembly/rt/index-minimal.ts:1-3](), [std/assembly/rt/index-stub.ts:1-2]()

## Low-Level Memory Interface

The `memory` namespace provides direct access to WebAssembly memory opcodes and utility functions.

*   `memory.size()`: Returns the current number of 64KB pages.
*   `memory.grow(pages)`: Increases memory size.
*   `memory.copy(dst, src, n)`: Copies bytes (equivalent to `memmove`).
*   `memory.fill(dst, c, n)`: Fills memory with a byte value.
*   `memory.data<T>(size)`: Obtains a pointer to a static chunk of memory.

For detailed documentation on these operations, see [Memory Operations](#6.1).

Sources: [std/assembly/memory.ts:5-79]()

## Heap Interface

The `heap` namespace provides a higher-level interface to the allocator, similar to `malloc` and `free` in C.

*   `heap.alloc(size)`: Allocates a block. Calls the internal `__alloc`.
*   `heap.realloc(ptr, size)`: Resizes an existing block.
*   `heap.free(ptr)`: Manually frees a block.
*   `heap.reset()`: Dangerously resets the entire heap (supported by the **stub** runtime).

Sources: [std/assembly/memory.ts:94-123]()

---

