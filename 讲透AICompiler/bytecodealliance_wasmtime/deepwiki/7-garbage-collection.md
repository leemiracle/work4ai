<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 7 Garbage Collection · fetched 2026-11-17 -->

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/environ/src/compile/module_types.rs](crates/environ/src/compile/module_types.rs)
- [crates/environ/src/gc.rs](crates/environ/src/gc.rs)
- [crates/environ/src/gc/copying.rs](crates/environ/src/gc/copying.rs)
- [crates/environ/src/gc/drc.rs](crates/environ/src/gc/drc.rs)
- [crates/environ/src/gc/null.rs](crates/environ/src/gc/null.rs)
- [crates/environ/src/module_types.rs](crates/environ/src/module_types.rs)
- [crates/environ/src/types.rs](crates/environ/src/types.rs)
- [crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt](crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt)
- [crates/wasmtime/src/runtime/gc/disabled/anyref.rs](crates/wasmtime/src/runtime/gc/disabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/disabled/externref.rs](crates/wasmtime/src/runtime/gc/disabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/anyref.rs](crates/wasmtime/src/runtime/gc/enabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs](crates/wasmtime/src/runtime/gc/enabled/arrayref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/exnref.rs](crates/wasmtime/src/runtime/gc/enabled/exnref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/externref.rs](crates/wasmtime/src/runtime/gc/enabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/rooting.rs](crates/wasmtime/src/runtime/gc/enabled/rooting.rs)
- [crates/wasmtime/src/runtime/gc/enabled/structref.rs](crates/wasmtime/src/runtime/gc/enabled/structref.rs)
- [crates/wasmtime/src/runtime/store/gc.rs](crates/wasmtime/src/runtime/store/gc.rs)
- [crates/wasmtime/src/runtime/type_registry.rs](crates/wasmtime/src/runtime/type_registry.rs)
- [crates/wasmtime/src/runtime/types.rs](crates/wasmtime/src/runtime/types.rs)
- [crates/wasmtime/src/runtime/types/matching.rs](crates/wasmtime/src/runtime/types/matching.rs)
- [crates/wasmtime/src/runtime/vm/gc.rs](crates/wasmtime/src/runtime/vm/gc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs](crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs](crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs](crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs](crates/wasmtime/src/runtime/vm/gc/enabled/null.rs)
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs](crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs)
- [tests/all/i31ref.rs](tests/all/i31ref.rs)
- [tests/all/types.rs](tests/all/types.rs)
- [tests/misc_testsuite/gc/alloc-v128-struct.wast](tests/misc_testsuite/gc/alloc-v128-struct.wast)
- [tests/misc_testsuite/gc/issue-13247.wast](tests/misc_testsuite/gc/issue-13247.wast)
- [tests/misc_testsuite/gc/issue-13417.wast](tests/misc_testsuite/gc/issue-13417.wast)

</details>



The Garbage Collection (GC) system in Wasmtime implements the WebAssembly GC proposal, enabling the runtime to manage high-level types like structs, arrays, and references to host data (`externref`). Unlike linear memory, which is a flat byte array, the GC heap contains structured objects that the runtime must track to reclaim memory safely when they are no longer reachable.

## System Overview

The GC implementation is centered around the `GcRuntime` trait, which abstracts different collection strategies [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-43](). Each `wasmtime::Store` contains a `GcStore` that manages a single `GcHeap` [crates/wasmtime/src/runtime/vm/gc.rs:38-67](). Wasmtime uses a "mini-sandbox" approach where GC references (`VMGcRef`) are 32-bit indices into a contiguous heap, ensuring that heap corruption cannot escape to the native host [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:56-85]().

### Core Components

| Component | Responsibility |
|:---|:---|
| `GcRuntime` | Global trait for creating heaps and defining type layouts [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-43](). |
| `GcHeap` | Manages the actual allocation, collection, and memory mapping for a store [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:86-111](). |
| `GcStore` | Holds the heap, host data tables for `externref`, and tracking for GC zeal [crates/wasmtime/src/runtime/vm/gc.rs:38-67](). |
| `VMGcRef` | A 32-bit opaque handle representing a GC object or an unboxed `i31` [crates/wasmtime/src/runtime/vm/gc/gc_ref.rs:132-139](). |

### Code Entity Mapping: GC Runtime Architecture

The following diagram shows how high-level GC concepts map to specific structs and traits in the Wasmtime codebase.

```mermaid
graph TD
    subgraph "Host / Store Space"
        Store["wasmtime::Store"] -- "owns" --> GS["GcStore"]
        GS -- "manages" --> HDT["ExternRefHostDataTable"]
        GS -- "contains" --> GH["Box&lt;dyn GcHeap&gt;"]
    end

    subgraph "GC Implementation Space"
        GH -- "implemented by" --> DRC["DrcHeap"]
        GH -- "implemented by" --> NH["NullHeap"]
        GH -- "implemented by" --> CpyH["CopyingHeap"]
        DRC -- "uses" --> FL["FreeList"]
        DRC -- "traces" --> TI["TraceInfo"]
        CpyH -- "traces" --> TI["TraceInfo"]
    end

    subgraph "Wasm Memory Space"
        GH -- "owns" --> Mem["crate::vm::Memory"]
        Mem -- "defines" --> VMD["VMMemoryDefinition"]
    end

    style GS stroke-width:2px
    style GH stroke-width:2px
```
Sources: [crates/wasmtime/src/runtime/vm/gc.rs:38-67](), [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:172-195](), [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:86-111](), [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:43-55](), [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:36-38]()

## GC Runtime and Collectors

Wasmtime supports multiple collector implementations through the `GcRuntime` trait. The primary production collector is the **Deferred Reference Counting (DRC)** collector.

*   **DRC Collector**: Uses reference counting for host-to-GC interactions but "defers" mutations for Wasm-internal operations to improve performance. It uses stack maps to identify roots during collection [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:1-45]().
*   **Copying Collector**: Implements a Cheney-style semi-space copying collector. It divides the heap into two halves, copying live objects from the "idle" space to the "active" space during collection. This collector does not require read or write barriers [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:1-11]().
*   **Null Collector**: A simple bump-allocator that never reclaims memory. It is useful for short-lived instances or baseline testing where collection overhead is unwanted [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:1-5]().
*   **Free List**: A cache-friendly manager for holes in the heap, used by non-moving collectors like DRC to find space for new allocations [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-43]().

For details on heap management and specific collector logic, see [GC Runtime and Collectors](#7.1).

## GC Types and Rooting

The GC proposal introduces several reference types that must be "rooted" to prevent the collector from reclaiming them while they are in use by the host.

### Reference Types
*   **anyref / eqref**: The base types for all GC references, including unboxed `i31` integers [crates/wasmtime/src/runtime/gc/enabled/anyref.rs:15-28]().
*   **structref / arrayref**: References to structured data types defined in the Wasm module [crates/wasmtime/src/runtime/gc/enabled/structref.rs:97-112](), [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs:97-112]().
*   **externref**: References to opaque host-owned data [crates/wasmtime/src/runtime/gc/enabled/externref.rs:18-34]().
*   **exnref**: References to WebAssembly exception objects [crates/wasmtime/src/runtime/gc/enabled/exnref.rs:18-34]().

### Rooting Mechanisms
Wasmtime provides a safe API to manage these references:
*   **RootScope**: Uses LIFO allocation to quickly root multiple objects for the duration of a Rust scope [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:95-111]().
*   **Rooted<T>**: A smart pointer that ensures a GC object stays alive as long as the scope is active [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:139-140]().
*   **OwnedRooted<T>**: An RAII handle that roots an object across scopes, tied to the Rust value's lifetime [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:113-130]().

### Code Entity Mapping: Rooting API

This diagram illustrates the relationship between the Host API types and the internal rooting infrastructure.

```mermaid
graph LR
    subgraph "Public API"
        RS["RootScope&lt;'a&gt;"]
        R["Rooted&lt;T&gt;"]
        OR["OwnedRooted&lt;T&gt;"]
    end

    subgraph "Internal Infrastructure"
        GRI["GcRootIndex"]
        RSet["RootSet"]
        S["StoreOpaque"]
    end

    R -- "contains" --> GRI
    OR -- "contains" --> GRI
    RS -- "manages" --> RSet
    S -- "owns" --> RSet
    GRI -- "indexes" --> RSet
```
Sources: [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:89-140](), [crates/wasmtime/src/runtime/gc/enabled/anyref.rs:93-97]()

For details on the rooting API and type-specific behaviors, see [GC Types and Rooting](#7.2).

## Barriers and Safety

Safety is maintained through the use of GC barriers. Every time a `VMGcRef` is cloned or written to a location that might outlive a Wasm activation (like a global or table), a barrier is invoked [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:16-25]().

*   **Read Barriers**: Triggered during `clone_gc_ref` to increment reference counts or update tracking lists [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:141-146]().
*   **Write Barriers**: Triggered during `write_gc_ref` to handle the replacement of one reference with another, ensuring the old object's count is eventually decremented [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:169-179]().

Sources:
- [crates/wasmtime/src/runtime/vm/gc.rs:38-67]()
- [crates/wasmtime/src/runtime/vm/gc/gc_ref.rs:132-139]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-43]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:56-85]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:141-146]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:169-179]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:1-45]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:1-5]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:1-11]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-43]()
- [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:7-138]()
- [crates/wasmtime/src/runtime/gc/enabled/anyref.rs:15-28]()
- [crates/wasmtime/src/runtime/gc/enabled/structref.rs:97-112]()
- [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs:97-112]()
- [crates/wasmtime/src/runtime/gc/enabled/externref.rs:18-34]()
- [crates/wasmtime/src/runtime/gc/enabled/exnref.rs:18-34]()

---

