<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Memory Management · fetched 2026-11-25 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-alloc/README.md](crates/monty-alloc/README.md)
- [crates/monty-alloc/src/lib.rs](crates/monty-alloc/src/lib.rs)
- [crates/monty-alloc/tests/not_installed.rs](crates/monty-alloc/tests/not_installed.rs)
- [crates/monty-runtime/src/subprocess.rs](crates/monty-runtime/src/subprocess.rs)
- [crates/monty/src/heap/mod.rs](crates/monty/src/heap/mod.rs)
- [crates/monty/src/heap/stable_heap.rs](crates/monty/src/heap/stable_heap.rs)
- [crates/monty/src/modules/dataclasses/mod.rs](crates/monty/src/modules/dataclasses/mod.rs)
- [crates/monty/src/types/class.rs](crates/monty/src/types/class.rs)
- [crates/monty/src/types/instance.rs](crates/monty/src/types/instance.rs)
- [docs/limitations/classes.md](docs/limitations/classes.md)
- [docs/limitations/dataclasses.md](docs/limitations/dataclasses.md)

</details>



## Purpose and Scope

This page details Monty's **memory management** system focusing on how heap allocation, reference counting, garbage collection, global allocator enforcement, and optimization strategies are implemented. It explains the internal heap design, lifecycle of heap entries, cycle detection and collection, resource tracking, and global memory limits to maintain safe and efficient memory usage within the sandboxed Python interpreter environment.

For related topics, refer to:
- Value representation and tagging in [Value System (3.3.2)](3.3.2)  
- Execution environment and call stack in [Virtual Machine (3.3.1)](3.3.1)

Sources: [crates/monty/src/heap.rs:1-35](), [crates/monty-alloc/src/lib.rs:1-15]()

---

## Memory Management Strategy

Monty uses a **hybrid approach** to balance memory safety, performance, and bounded resource usage.

| Strategy           | Applies To                     | Purpose                                     |
|--------------------|--------------------------------|---------------------------------------------|
| Immediate values    | `Int`, `Bool`, `None`, `Float`, Interned Strings/Bytes | Avoid heap allocation for common immutable types. [crates/monty/src/value.rs:52-88]() |
| Reference counting  | All heap-allocated values      | Deterministic cleanup of acyclic objects. [crates/monty/src/heap.rs:1145-1175]() |
| Trial-Deletion GC  | Container types (List, Dict, Set, Tuple), Closures, Coroutines, Modules, Dataclasses | Reclaim reference cycles using the Bacon–Rajan algorithm. [crates/monty/src/heap.rs:54-87]() |
| Free list          | Freed heap slots               | Memory reuse for efficient allocation without unbounded growth. [crates/monty/src/heap/stable_heap.rs:49-59]() |
| Global Allocator   | Process-wide allocations       | Hard ceiling tracking live memory bytes via `monty-alloc`. [crates/monty-alloc/src/lib.rs:16-45]() |

Sources: [crates/monty/src/heap.rs:54-87](), [crates/monty/src/heap/stable_heap.rs:49-59](), [crates/monty-alloc/src/lib.rs:16-45]()

---

## Heap Architecture

Monty's heap is a **stable arena allocator** offering address-stable slots referenced by a compact `HeapId`.

Title: "Heap Arena and Stable Heap Architecture"
```mermaid
graph TB
    subgraph "Heap"
        ENTRIES["StableHeap<HeapValue>"]
        TRACKER["ResourceTracker"]
        CC_CANDIDATES["cc_candidates: Vec<HeapId>"]
    end
    
    subgraph "HeapValue"
        REFCOUNT["refcount: Cell<usize>"]
        COLOR["color: CcColor"]
        DATA["data: UnsafeCell<HeapData>"]
        HASH["hash_state: Cell<HashState>"]
    end
    
    subgraph "HeapData Variants"
        CONTAINERS["Containers: List, Dict, Set, Tuple"]
        STRINGS["Strings: Str, Bytes"]
        FUNCS["Functions: Closure, FunctionDefaults"]
        CELLS["Closures: CellValue"]
        OTHER["Others: Range, Slice, Exception, Coroutine"]
    end
    
    ENTRIES --> HEAPVALUE["HeapValue"]
    HEAPVALUE --> REFCOUNT
    HEAPVALUE --> COLOR
    HEAPVALUE --> DATA
    HEAPVALUE --> HASH
    
    DATA --> CONTAINERS
    DATA --> STRINGS
    DATA --> FUNCS
    DATA --> CELLS
    DATA --> OTHER
```

### Core Data Structures

| Name         | Description                                                        |
|--------------|-------------------------------------------------------------------|
| `HeapId`     | Compact index identifying a slot in the heap arena. [crates/monty/src/heap.rs:45-46]() |
| `StableHeap` | Paged storage (`PAGE_SIZE = 256`) that guarantees address stability for entries and supports `&self` allocation via interior mutability. [crates/monty/src/heap/stable_heap.rs:9-59]() |
| `HeapValue`  | Stored at each arena slot, contains `refcount`, `CcColor`, and `HeapData`. [crates/monty/src/heap.rs:1051-1065]() |
| `CcColor`    | Color tag used by the trial-deletion cycle collector (`Black`, `Gray`, `White`, `Purple`). [crates/monty/src/heap.rs:78-102]() |

Sources: [crates/monty/src/heap.rs:40-102](), [crates/monty/src/heap/stable_heap.rs:9-59]()

---

## HeapData Variants

`HeapData` covers all values requiring heap allocation. Each variant implements the `HeapItem` trait for lifecycle management.

Title: "HeapData Variant Hierarchy"
```mermaid
graph LR
    HEAPDATA["HeapData"]
    
    HEAPDATA --> STR["Str(Str)"]
    HEAPDATA --> BYTES["Bytes(Bytes)"]
    HEAPDATA --> LIST["List(List)"]
    HEAPDATA --> DICT["Dict(Dict)"]
    HEAPDATA --> TUPLE["Tuple(Tuple)"]
    HEAPDATA --> SET["Set(Set)"]
    HEAPDATA --> CLOSURE["Closure(Closure)"]
    HEAPDATA --> CELL["Cell(CellValue)"]
    HEAPDATA --> EXCEPTION["Exception(SimpleException)"]
    HEAPDATA --> COROUTINE["Coroutine(Coroutine)"]
    HEAPDATA --> MODULE["Module(Module)"]
```

Each variant provides:
- **`py_estimate_size()`**: Returns approximate byte footprint for resource tracking. [crates/monty/src/heap_traits.rs:37-38]()
- **`py_dec_ref_ids()`**: Traverses contained `HeapId`s for recursive refcount decrement. [crates/monty/src/heap_traits.rs:42-43]()

Sources: [crates/monty/src/heap.rs:15-35](), [crates/monty/src/heap_traits.rs:32-53]()

---

## Reference Counting Lifecycle

Monty uses **manual reference counting** for all heap values via the `Value` enum and `Heap` methods.

### Allocation and Cleanup

- **Allocation**: `Heap::allocate` initializes objects with a refcount of 1. It checks resource limits via `ResourceTracker::on_allocate`. [crates/monty/src/heap.rs:1145-1175]()
- **Increment (`inc_ref`)**: Increments the refcount when a reference is cloned. [crates/monty/src/heap.rs:1181-1184]()
- **Decrement (`dec_ref`)**: Decrements the refcount. If it reaches 0, the object is immediately freed. If it drops to a non-zero value, it is marked `Purple` as a cycle candidate. [crates/monty/src/heap.rs:1200-1233]()

### RAII Safety

To prevent leaks in Rust code, Monty uses RAII guards:
- **`DropGuard`**: Ensures `drop_with` is called on a value, decrementing its refcount when the guard goes out of scope. [crates/monty/src/heap_traits.rs:175-230]()
- **`defer_drop!`**: A macro to simplify wrapping values in a `DropGuard`. [crates/monty/src/heap.rs:15-34]()

Sources: [crates/monty/src/heap.rs:15-34](), [crates/monty/src/heap.rs:1145-1233](), [crates/monty/src/heap_traits.rs:175-230]()

---

## Garbage Collection (Cycle Detection)

Monty employs a **trial-deletion, mark-sweep collector** (Bacon–Rajan, ECOOP 2001) via `Heap::collect_cycles` to reclaim reference cycles.

Title: "Bacon-Rajan Trial-Deletion Garbage Collection Flow"
```mermaid
flowchart TD
    START["Heap::collect_cycles"] --> MARK_GRAY["MarkGray: Provisionally decrement internal refcounts"]
    MARK_GRAY --> SCAN["Scan: Condemn unreachable White or resurrect Black"]
    SCAN --> COLLECT["CollectWhite: Free condemned entries"]
    COLLECT --> END["End Cycle Collection"]
```

- **`CcColor` States**: `Black` (live/acyclic), `Gray` (tentatively scanned), `White` (confirmed unreachable cycle), `Purple` (candidate cycle root). [crates/monty/src/heap.rs:78-102]()
- **MarkGray**: Traverses the graph from `Purple` candidates, decrementing internal reference counts. [crates/monty/src/heap.rs:1515-1535]()
- **Scan**: Identifies entries whose refcount is zero and marks them `White`. [crates/monty/src/heap.rs:1537-1558]()
- **CollectWhite**: Frees all `White` entries recursively. [crates/monty/src/heap.rs:1560-1579]()

Sources: [crates/monty/src/heap.rs:78-102](), [crates/monty/src/heap.rs:1494-1580]()

---

## HeapReader Capability Guards and Performance Optimizations

To optimize interpretation speed and avoid repeated bounds checking, Monty uses `HeapReader` to provide stable, branded pointers into the heap.

- **`HeapReader`**: Scoped view of the heap providing `read` and `read_ptr` capabilities via closure-based lifetime branding (`&'a mut HeapReader<'a>`). [crates/monty/src/heap.rs:110-168]()
- **Address Stability**: `StableHeap` uses fixed-size paged slices (`PAGE_SIZE = 256`) with `UnsafeCell` interior mutability so that `&T` references remain stable and valid across allocations. [crates/monty/src/heap/stable_heap.rs:9-59]()
- **Immediate Values**: `Value` variants like `Int(i64)` and `Bool(bool)` are stored inline without hitting the heap. [crates/monty/src/value.rs:52-88]()

Sources: [crates/monty/src/heap.rs:110-168](), [crates/monty/src/heap/stable_heap.rs:9-59](), [crates/monty/src/value.rs:52-88]()

---

## Global Allocation and Resource Limits (`monty-alloc`)

Process-wide memory usage is metered by `monty-alloc` through `LimitedAllocator`, ensuring sandbox memory limits are rigidly enforced across untrusted scripts.

- **`LimitedAllocator`**: Wraps the system allocator to intercept `alloc`, `dealloc`, `realloc`, and `alloc_zeroed`, maintaining a live byte count (`LIVE_MEMORY`). [crates/monty-alloc/src/lib.rs:44-100]()
- **Hard Ceiling**: Enforces `HARD_LIMIT`. If an allocation causes `live > HARD_LIMIT`, the allocator triggers an out-of-memory routine (`out_of_memory`) and exits or aborts without running panics that allocate. [crates/monty-alloc/src/lib.rs:102-141]()
- **Budgeting**: `set_hard_limit` applies worker budgets relative to interpreter baselines. [crates/monty-alloc/src/lib.rs:29-40]()

Sources: [crates/monty-alloc/src/lib.rs:1-141](), [crates/monty-alloc/README.md:1-56]()

---

## Summary Diagram: Concept to Code Entities

Title: "Mapping Memory Concepts to Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        REF_MGMT["Reference Management"]
        ARENA["Arena Storage & Paging"]
        CYCLE_GC["Cycle Collection"]
        GLOBAL_ALLOC["Global Allocation & Hard Limit"]
    end

    subgraph "Code Entity Space"
        VALUE["Value (enum)"]
        HEAP["Heap (struct)"]
        STABLE_HEAP["StableHeap (struct)"]
        CC_COLOR["CcColor (enum)"]
        DROP_GUARD["DropGuard (struct)"]
        LIMITED_ALLOC["LimitedAllocator (struct)"]
    end

    VALUE -- "uses" --> HEAP
    HEAP -- "contains" --> STABLE_HEAP
    STABLE_HEAP -- "manages" --> ARENA
    HEAP -- "implements" --> CYCLE_GC
    CC_COLOR -- "tracks state for" --> CYCLE_GC
    DROP_GUARD -- "automates" --> REF_MGMT
    LIMITED_ALLOC -- "enforces memory limits in" --> GLOBAL_ALLOC
```

Sources: [crates/monty/src/heap.rs:35-102](), [crates/monty/src/value.rs:41-98](), [crates/monty/src/heap/stable_heap.rs:49-59](), [crates/monty/src/heap_traits.rs:175-185](), [crates/monty-alloc/src/lib.rs:44-100]()

---

