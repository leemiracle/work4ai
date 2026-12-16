<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · page 5 Memory Management · fetched 2026-11-17 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-metrics.h](include/v8-metrics.h)
- [src/builtins/builtins-intl-gen.cc](src/builtins/builtins-intl-gen.cc)
- [src/execution/isolate-inl.h](src/execution/isolate-inl.h)
- [src/flags/flag-definitions.h](src/flags/flag-definitions.h)
- [src/heap/gc-tracer.cc](src/heap/gc-tracer.cc)
- [src/heap/gc-tracer.h](src/heap/gc-tracer.h)
- [src/heap/heap-controller.cc](src/heap/heap-controller.cc)
- [src/heap/heap-controller.h](src/heap/heap-controller.h)
- [src/heap/heap-inl.h](src/heap/heap-inl.h)
- [src/heap/heap-verifier.cc](src/heap/heap-verifier.cc)
- [src/heap/heap.cc](src/heap/heap.cc)
- [src/heap/heap.h](src/heap/heap.h)
- [src/heap/large-spaces.cc](src/heap/large-spaces.cc)
- [src/heap/mark-compact-inl.h](src/heap/mark-compact-inl.h)
- [src/heap/mark-compact.cc](src/heap/mark-compact.cc)
- [src/heap/mark-compact.h](src/heap/mark-compact.h)
- [src/heap/memory-allocator.cc](src/heap/memory-allocator.cc)
- [src/heap/memory-allocator.h](src/heap/memory-allocator.h)
- [src/heap/memory-chunk-inl.h](src/heap/memory-chunk-inl.h)
- [src/heap/memory-chunk.cc](src/heap/memory-chunk.cc)
- [src/heap/memory-chunk.h](src/heap/memory-chunk.h)
- [src/heap/memory-pool.cc](src/heap/memory-pool.cc)
- [src/heap/memory-pool.h](src/heap/memory-pool.h)
- [src/heap/minor-mark-sweep.cc](src/heap/minor-mark-sweep.cc)
- [src/heap/read-only-heap.cc](src/heap/read-only-heap.cc)
- [src/heap/read-only-heap.h](src/heap/read-only-heap.h)
- [src/heap/read-only-spaces.cc](src/heap/read-only-spaces.cc)
- [src/heap/read-only-spaces.h](src/heap/read-only-spaces.h)
- [src/heap/scavenger.cc](src/heap/scavenger.cc)
- [src/heap/scavenger.h](src/heap/scavenger.h)
- [src/heap/weak-object-worklists.cc](src/heap/weak-object-worklists.cc)
- [src/heap/weak-object-worklists.h](src/heap/weak-object-worklists.h)
- [src/init/heap-symbols.h](src/init/heap-symbols.h)
- [src/init/isolate-group.cc](src/init/isolate-group.cc)
- [src/init/isolate-group.h](src/init/isolate-group.h)
- [src/init/v8.cc](src/init/v8.cc)
- [src/roots/static-roots.h](src/roots/static-roots.h)
- [test/cctest/heap/test-heap.cc](test/cctest/heap/test-heap.cc)
- [test/cctest/test-shared-strings.cc](test/cctest/test-shared-strings.cc)
- [test/unittests/api/resource-constraints-unittest.cc](test/unittests/api/resource-constraints-unittest.cc)
- [test/unittests/heap/heap-controller-unittest.cc](test/unittests/heap/heap-controller-unittest.cc)
- [test/unittests/heap/heap-unittest.cc](test/unittests/heap/heap-unittest.cc)
- [test/unittests/heap/pool-unittest.cc](test/unittests/heap/pool-unittest.cc)

</details>



**Purpose and Scope**

This document provides a high-level overview of V8's memory management system, including heap organization, memory allocation strategies, garbage collection infrastructure, and the underlying isolation mechanisms. For detailed technical specifications of specific subsystems, refer to the child pages linked in each section.

## Overview

V8's memory management is built around a **generational garbage collection model** based on the weak generational hypothesis: most objects die young. The system coordinates low-level OS memory primitives with high-level JavaScript object allocation.

**Core Classes:**

| Class | Location | Role |
|-------|----------|------|
| `Heap` | [src/heap/heap.h:267]() | Main heap manager; owns all spaces and coordinates GC cycles. |
| `MemoryAllocator` | [src/heap/memory-allocator.h:32]() | Low-level page allocator; interacts with the OS `v8::PageAllocator`. |
| `HeapAllocator` | [src/heap/heap-allocator.h:28]() | High-level object allocator; manages Linear Allocation Areas (LABs). |
| `IsolateGroup` | [src/init/isolate-group.h:155]() | Manages shared resources (pointer cages, sandboxes) for a group of Isolates. |
| `MemoryPool` | [src/heap/memory-pool.h:26]() | Epoch-based page recycling to reduce expensive OS allocations. |

Sources: [src/heap/heap.h:267-316](), [src/heap/memory-allocator.h:32-48](), [src/init/isolate-group.h:155-190]()

## Heap Organization

V8 organizes the heap into several distinct spaces, each serving a specific purpose based on object size, lifetime, and executability.

**Diagram: V8 Heap Space Hierarchy**

```mermaid
graph TB
    Heap["Heap (src/heap/heap.h)"]

    subgraph "Young Generation"
        NewSpace["new_space_<br/>(SemiSpaceNewSpace or PagedNewSpace)"]
        NewLargeObjectSpace["new_lo_space_<br/>(NewLargeObjectSpace)"]
    end

    subgraph "Old Generation"
        OldSpace["old_space_<br/>(OldSpace)"]
        CodeSpace["code_space_<br/>(CodeSpace)"]
        TrustedSpace["trusted_space_<br/>(TrustedSpace)"]
        LoSpace["lo_space_<br/>(OldLargeObjectSpace)"]
        CodeLoSpace["code_lo_space_<br/>(CodeLargeObjectSpace)"]
        TrustedLoSpace["trusted_lo_space_<br/>(TrustedLargeObjectSpace)"]
    end

    subgraph "Shared/Read-Only"
        SharedSpace["shared_space_"]
        ReadOnlySpace["read_only_space_<br/>(ReadOnlySpace)"]
    end

    Heap --> NewSpace
    Heap --> NewLargeObjectSpace
    Heap --> OldSpace
    Heap --> CodeSpace
    Heap --> TrustedSpace
    Heap --> LoSpace
    Heap --> CodeLoSpace
    Heap --> ReadOnlySpace
```

Sources: [src/heap/heap.h:752-850](), [src/heap/heap.cc:1-320]()

### Garbage Collection Strategies
V8 employs multiple collectors to balance throughput and latency:
- **Scavenger**: A fast, copying collector for the young generation, implemented by the `Scavenger` class [src/heap/scavenger.h:20]().
- **Minor Mark-Sweep (MinorMS)**: An alternative young-gen collector that performs in-place marking/sweeping, implemented by `MinorMarkSweepCollector` [src/heap/minor-mark-sweep.cc:100]().
- **Mark-Compact (Major GC)**: A full collector that marks, sweeps, and optionally compacts the entire heap, implemented by the `MarkCompactCollector` class [src/heap/mark-compact.h:100]().

For details, see [Heap Organization and Garbage Collection](#5.1).

## Memory Allocation Infrastructure

### Page and Chunk Management
The `MemoryAllocator` [src/heap/memory-allocator.h:32]() is responsible for reserving and committing virtual memory from the OS. It manages `MemoryChunk` objects [src/heap/memory-chunk.h:100](), which are the base unit of heap memory (typically 256KB for `NormalPage`).

**Diagram: Allocation Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        MA["MemoryAllocator (src/heap/memory-allocator.h)"]
        MP["MemoryPool (src/heap/memory-pool.h)"]
        PA["v8::PageAllocator"]
        MC["MemoryChunk (src/heap/memory-chunk.h)"]
    end

    subgraph "Natural Language Concept"
        OS_Alloc["OS Memory Request"]
        Recycle["Page Recycling"]
        Layout["Memory Layout"]
    end

    MA -- "calls" --> PA
    MA -- "manages" --> MC
    MA -- "queries" --> MP
    OS_Alloc -- "implemented by" --> PA
    Recycle -- "implemented by" --> MP
    Layout -- "defined in" --> MC
```

Sources: [src/heap/memory-allocator.cc:109-159](), [src/heap/memory-pool.h:26-50]()

### Memory Pooling
To avoid the overhead of frequent `mmap`/`munmap` calls, V8 uses a `MemoryPool` [src/heap/memory-pool.h:26](). Freed pages are kept in the pool and aged using an epoch-based system before being returned to the OS.

For details, see [IsolateGroup and Memory Pooling](#5.3).

## IsolateGroup and Sandboxing

### Shared Pointer Cages
`IsolateGroup` [src/init/isolate-group.h:155]() allows multiple Isolates to share a single **Pointer Compression Cage**. This enables 32-bit compressed pointers across isolates within the same group, significantly reducing memory overhead.

### The V8 Sandbox
The Sandbox is a security boundary that isolates V8's heap from the rest of the process. It utilizes:
- **TrustedRange**: A dedicated region for sensitive objects like `InstructionStream` [src/heap/trusted-range.h:30]().
- **Pointer Tables**: Indirect tables (e.g., `ExternalPointerTable` [src/sandbox/external-pointer-table.h:30](), `JSDispatchTable` [src/sandbox/js-dispatch-table.h:25]()) that prevent attackers from corrupting pointers to sensitive memory.

**Diagram: IsolateGroup Resource Ownership**

```mermaid
graph TD
    IG["IsolateGroup (src/init/isolate-group.h)"]
    
    subgraph "Shared Resources"
        Cage["Pointer Compression Cage<br/>(VirtualMemory)"]
        Pool["MemoryPool (src/heap/memory-pool.h)"]
        JSDT["JSDispatchTable (src/sandbox/js-dispatch-table.h)"]
        TR["TrustedRange (src/heap/trusted-range.h)"]
    end

    subgraph "Isolates"
        I1["Isolate A"]
        I2["Isolate B"]
    end

    IG --> Cage
    IG --> Pool
    IG --> JSDT
    IG --> TR
    I1 -- "belongs to" --> IG
    I2 -- "belongs to" --> IG
```

Sources: [src/init/isolate-group.cc:158-210](), [src/init/isolate-group.h:155-250]()

For details, see [IsolateGroup and Memory Pooling](#5.3) and [Pointer Compression and Sandboxing](#5.4).

## Metrics and Performance Tracing

V8 tracks garbage collection performance via the `GCTracer` [src/heap/gc-tracer.h:284](). It records:
- **Allocation Rates**: Throughput of the mutator.
- **GC Durations**: Time spent in different phases (marking, sweeping, compacting).
- **Survival Rates**: Percentage of objects promoted to the old generation.

Metrics are exposed to embedders via the `v8::metrics::Recorder` interface [include/v8-metrics.h:100]().

For details, see [GC Tracing and Metrics](#5.2).

## Memory Limits and Sizing

The `Heap` dynamically adjusts its limits based on physical memory and mutator behavior.
- `Heap::GenerationSizesFromHeapSize()` [src/heap/heap.cc:330]() calculates young and old generation limits.
- `HeapController` [src/heap/heap-controller.h:30]() manages the growth of the heap to avoid excessive GC frequency while staying within physical memory constraints.

Sources: [src/heap/heap.cc:330-400](), [test/unittests/heap/heap-unittest.cc:57-101]()

---

