<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page HNSW Overview and Structure · fetched 2026-11-19 -->

# HNSW Overview and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)

</details>



## Purpose and Scope

This page explains the Hierarchical Navigable Small World (HNSW) index structure and its core components. It covers the multilayer graph architecture, key data structures, and storage organization. For information about building HNSW indexes, see [Building HNSW Indexes](#5.1.2). For query algorithms, see [Querying HNSW Indexes](#5.1.3). For configuration parameters, see [HNSW Configuration Parameters](#5.1.4).

## HNSW Algorithm Overview

HNSW is an approximate nearest neighbor search algorithm that organizes vectors into a hierarchical graph structure with multiple layers. The algorithm achieves fast search by using upper layers as a "highway system" for quickly navigating to the target region, then performing finer-grained search at lower layers.

Key characteristics:

| Aspect | Description |
|--------|-------------|
| **Structure** | Multilayer directed graph with decreasing density at higher layers |
| **Entry Point** | Single element at the highest level serves as the starting point for all searches |
| **Layer Assignment** | Each element's layer is randomly determined using exponential decay |
| **Connections** | Each element maintains bidirectional connections to nearest neighbors at each layer |
| **Search Strategy** | Greedy beam search that descends through layers |

The probabilistic layer assignment ensures logarithmic search complexity: higher-layer elements are exponentially rarer, creating a natural hierarchy for efficient navigation.

**Sources:** [src/hnsw.h:1-511](), [README.md:204-206]()

## Multilayer Graph Structure

### Layer Architecture

```mermaid
graph TB
    subgraph "Layer 2 (Highest)"
        E["Entry Point<br/>element->level = 2"]
    end
    
    subgraph "Layer 1"
        E --> A1["Element A<br/>level = 1"]
        E --> B1["Element B<br/>level = 1"]
        A1 <--> B1
    end
    
    subgraph "Layer 0 (Base)"
        E --> A0["Element A<br/>All vectors"]
        E --> B0["Element B"]
        A0 <--> B0
        A0 <--> C0["Element C<br/>level = 0"]
        B0 <--> C0
        A0 <--> D0["Element D"]
        C0 <--> D0
        B0 <--> D0
    end
    
    style E fill:#f9f9f9
    style A1 fill:#f9f9f9
    style B1 fill:#f9f9f9
```

**Diagram: HNSW Multilayer Graph with Entry Point and Layer Connectivity**

The graph has the following properties:

- **Layer 0**: Contains all vectors with `2*m` maximum connections
- **Layer 1+**: Contains progressively fewer elements with `m` maximum connections
- **Entry Point**: The element with the highest level; updated when inserting elements with higher levels
- **Bidirectional Links**: All connections are bidirectional for efficient backward navigation

Layer assignment for new elements follows `level = floor(-log(uniform_random(0,1)) * ml)` where `ml = 1/log(m)`.

**Sources:** [src/hnsw.h:82-89](), [src/hnswbuild.c:240-251](), [src/hnswutils.c:817-980]()

### Connection Management

```mermaid
graph LR
    subgraph "Element at Layer 2"
        E["HnswElement<br/>level=2"]
        E --> NL["neighbors ptr"]
        NL --> N2["Layer 2 neighbors<br/>HnswNeighborArray<br/>max length = m"]
        NL --> N1["Layer 1 neighbors<br/>max length = m"]
        NL --> N0["Layer 0 neighbors<br/>max length = 2*m"]
    end
    
    N2 --> C1["HnswCandidate[0]<br/>element ptr + distance"]
    N2 --> C2["HnswCandidate[1]"]
    N2 --> C3["..."]
    
    style E fill:#f9f9f9
    style NL fill:#f9f9f9
```

**Diagram: Element Neighbor Structure with Layer-Specific Connection Arrays**

Each element stores:
- Array of neighbor arrays (one per layer from 0 to element's level)
- Layer 0 has `2*m` connections, higher layers have `m` connections
- Neighbors ordered by distance for efficient pruning

**Sources:** [src/hnsw.h:165-170](), [src/hnsw.h:461-469](), [src/hnswutils.c:202-225]()

## Core Data Structures

### HnswElement Structure

The `HnswElement` is the central data structure representing a vector in the graph:

```mermaid
graph TB
    subgraph "HnswElementData Fields"
        NEXT["next: HnswElementPtr"]
        H["heaptids[HNSW_HEAPTIDS]<br/>heaptidsLength: uint8"]
        STATE["level: uint8<br/>deleted: uint8<br/>version: uint8<br/>hash: uint32"]
        N["neighbors: HnswNeighborsPtr"]
        LOC["blkno: BlockNumber<br/>offno: OffsetNumber<br/>neighborOffno: OffsetNumber<br/>neighborPage: BlockNumber"]
        V["value: DatumPtr"]
        LK["lock: LWLock"]
    end
    
    NEXT --> NP["Next element in build list"]
    H --> HP["Up to 10 heap TIDs per element<br/>for duplicate handling"]
    STATE --> ST["Element state and metadata"]
    N --> NN["Pointer to per-layer neighbor arrays"]
    LOC --> LD["On-disk storage locations"]
    V --> VD["Pointer to vector data"]
    LK --> LC["Parallel build synchronization"]
```

**Diagram: HnswElementData Structure Fields**

Key fields from [src/hnsw.h:144-160]():

| Field | Type | Purpose |
|-------|------|---------|
| `next` | `HnswElementPtr` | Next element in build-time linked list |
| `heaptids` | `ItemPointerData[HNSW_HEAPTIDS]` | Array of heap TIDs (HNSW_HEAPTIDS = 10) |
| `heaptidsLength` | `uint8` | Number of valid heap TIDs |
| `level` | `uint8` | Maximum layer this element appears in |
| `deleted` | `uint8` | Deletion flag for vacuum |
| `version` | `uint8` | Version number (1-15, wraps) to detect stale reads |
| `hash` | `uint32` | Hash value for in-memory lookups |
| `neighbors` | `HnswNeighborsPtr` | Pointer to array of neighbor arrays (one per layer) |
| `blkno`/`offno` | `BlockNumber`/`OffsetNumber` | Disk location of element tuple |
| `neighborPage`/`neighborOffno` | Block/Offset | Disk location of neighbor tuple |
| `value` | `DatumPtr` | Pointer to actual vector data |
| `lock` | `LWLock` | Lock for concurrent access during parallel builds |

**Sources:** [src/hnsw.h:144-160]()

### Neighbor Arrays

```mermaid
graph TB
    subgraph "HnswNeighborArray"
        LEN["length: int"]
        CS["closerSet: bool"]
        ITEMS["items[FLEXIBLE_ARRAY_MEMBER]"]
    end
    
    ITEMS --> C1["HnswCandidate[0]"]
    ITEMS --> C2["HnswCandidate[1]"]
    ITEMS --> C3["HnswCandidate[...]"]
    
    subgraph "HnswCandidate"
        EP["element: HnswElementPtr"]
        D["distance: float"]
        CL["closer: bool"]
    end
    
    C1 --> EP
    C1 --> D
    C1 --> CL
```

**Diagram: HnswNeighborArray and HnswCandidate Structure**

The `HnswNeighborArray` [src/hnsw.h:171-176]() stores neighbors for a specific layer:

- **length**: Current number of neighbors (≤ max for layer)
- **closerSet**: Optimization flag indicating if `closer` fields are valid
- **items**: Flexible array of `HnswCandidate` structures

Each `HnswCandidate` [src/hnsw.h:164-169]() contains:
- **element**: Pointer to neighbor element (relative or absolute)
- **distance**: Distance from parent to this neighbor
- **closer**: Whether this neighbor is closer to query than any other accepted neighbors (used in Algorithm 4 pruning)

**Sources:** [src/hnsw.h:164-176]()

### Pointer Abstractions

HNSW uses a dual-pointer system to support both in-memory and on-disk representations:

```mermaid
graph LR
    subgraph "Pointer Union Types"
        HP["HnswElementPtr"]
        NAP["HnswNeighborArrayPtr"]
        NP["HnswNeighborsPtr"]
        DP["DatumPtr"]
    end
    
    HP --> UNION["Union of:<br/>ptr: HnswElementData*<br/>relptr: HnswElementRelptr"]
    
    UNION --> ABS["Absolute Pointer Mode<br/>base == NULL<br/>Non-parallel builds"]
    UNION --> REL["Relative Pointer Mode<br/>base != NULL<br/>Parallel builds"]
    
    ABS --> APU["Direct memory address<br/>via .ptr field"]
    REL --> RPU["Offset from base address<br/>via .relptr field<br/>Enables shared memory"]
```

**Diagram: Dual Pointer System for In-Memory and Shared Memory Builds**

The macro-based pointer system [src/hnsw.h:106-114]():

| Macro | Purpose |
|-------|---------|
| `HnswPtrAccess(base, hp)` | Dereference pointer (handles both absolute and relative) |
| `HnswPtrStore(base, hp, value)` | Store pointer (handles both types) |
| `HnswPtrIsNull(base, hp)` | Check if pointer is null |
| `HnswPtrEqual(base, hp1, hp2)` | Compare two pointers |
| `HnswPtrPointer(hp)` | Get absolute pointer (for absolute-only code paths) |
| `HnswPtrOffset(hp)` | Get relative offset (for relative-only code paths) |

Pointer type declarations use `HnswPtrDeclare` macro [src/hnsw.h:133-142]() which creates both the relptr type and a union combining absolute and relative pointers.

When `base == NULL`, absolute pointers are used (non-parallel builds). When `base != NULL`, relative pointers are used (parallel builds with shared memory).

**Sources:** [src/hnsw.h:106-114](), [src/hnsw.h:133-142](), [src/hnswbuild.c:1-36]()

## On-Disk Storage Layout

### Page Organization

```mermaid
graph TB
    subgraph "HNSW Index Pages"
        META["Page 0: HNSW_METAPAGE_BLKNO"]
        HEAD["Page 1: HNSW_HEAD_BLKNO"]
        P2["Page 2+: Element/Neighbor Pages"]
    end
    
    META --> METAC["HnswMetaPageData:<br/>magicNumber 0xA953A953<br/>version 1<br/>dimensions uint32<br/>m uint16<br/>efConstruction uint16<br/>entryBlkno/entryOffno/entryLevel<br/>insertPage BlockNumber"]
    
    HEAD --> HC["Standard Page Header"]
    HEAD --> OPAQUE["HnswPageOpaqueData:<br/>nextblkno BlockNumber<br/>page_id 0xFF90"]
    HEAD --> ITEMS["ItemIds pointing to:<br/>HnswElementTuple<br/>HnswNeighborTuple"]
```

**Diagram: HNSW On-Disk Page Structure and Layout**

The index consists of:

1. **Metapage (Page 0)** [src/hnsw.h:310-321]():
   - `magicNumber`: `HNSW_MAGIC_NUMBER` (0xA953A953) for validation
   - `version`: `HNSW_VERSION` (1)
   - `dimensions`: Number of vector dimensions (uint32)
   - `m`, `efConstruction`: Build parameters (uint16)
   - `entryBlkno`, `entryOffno`, `entryLevel`: Location and level of entry point
   - `insertPage`: Hint for next insertion location (BlockNumber)

2. **Element/Neighbor Pages** (Pages 1+):
   - Standard PostgreSQL page format with `HnswPageOpaqueData` [src/hnsw.h:325-330]()
   - Contain both `HnswElementTuple` and `HnswNeighborTuple` structures
   - Linked list via `nextblkno` in opaque data

**Sources:** [src/hnsw.h:310-330](), [src/hnswbuild.c:83-112]()

### Element Tuple Format

```mermaid
graph TB
    subgraph "HnswElementTupleData"
        TYPE["type: uint8<br/>= HNSW_ELEMENT_TUPLE_TYPE (1)"]
        STATE["level: uint8<br/>deleted: uint8<br/>version: uint8"]
        HTIDS["heaptids[HNSW_HEAPTIDS]<br/>ItemPointerData[10]"]
        NTID["neighbortid: ItemPointerData"]
        UNUSED["unused: uint16"]
        DATA["data: Vector"]
    end
    
    TYPE --> T["Tuple type identifier"]
    STATE --> S["Element metadata"]
    HTIDS --> H["Up to 10 heap TIDs"]
    NTID --> N["Points to HnswNeighborTuple"]
    DATA --> D["Variable-length vector data"]
```

**Diagram: HnswElementTuple On-Disk Format**

The `HnswElementTuple` [src/hnsw.h:334-344]() stores:

- **type**: Set to `HNSW_ELEMENT_TUPLE_TYPE` (1)
- **level**: Maximum layer for this element (uint8)
- **deleted**: Deletion flag set during vacuum (uint8)
- **version**: Version counter to detect stale reads (1-15, wraps) (uint8)
- **heaptids[HNSW_HEAPTIDS]**: Array of heap TIDs (HNSW_HEAPTIDS = 10)
- **neighbortid**: Points to corresponding `HnswNeighborTuple` (ItemPointerData)
- **unused**: Padding (uint16)
- **data**: Actual vector data (variable length Vector type)

Tuple size calculation: `HNSW_ELEMENT_TUPLE_SIZE(size)` macro [src/hnsw.h:69]() computes `MAXALIGN(offsetof(HnswElementTupleData, data) + size)`.

Element and neighbor tuples are kept on the same page when possible to improve locality [src/hnswbuild.c:199-229]().

**Sources:** [src/hnsw.h:334-344](), [src/hnsw.h:69](), [src/hnswbuild.c:145-243]()

### Neighbor Tuple Format

```mermaid
graph TB
    subgraph "HnswNeighborTupleData"
        NTYPE["type: uint8<br/>= HNSW_NEIGHBOR_TUPLE_TYPE (2)"]
        NVER["version: uint8"]
        CNT["count: uint16"]
        TIDS["indextids[FLEXIBLE_ARRAY_MEMBER]"]
    end
    
    TIDS --> L2["Layer L: m connections"]
    TIDS --> L1["Layer L-1: m connections"]
    TIDS --> L0["Layer 0: 2*m connections"]
    
    L2 --> N1["ItemPointerData 0"]
    L2 --> N2["ItemPointerData 1"]
    L2 --> N3["..."]
```

**Diagram: HnswNeighborTuple On-Disk Format with Layer Organization**

The `HnswNeighborTuple` [src/hnsw.h:348-354]() stores neighbor connections:

- **type**: Set to `HNSW_NEIGHBOR_TUPLE_TYPE` (2)
- **version**: Must match element's version for validity (uint8)
- **count**: Total number of ItemPointerData slots = `(level + 2) * m` (uint16)
- **indextids**: Flexible array of connections organized by layer from top to bottom

The array layout is: `[Layer L connections] [Layer L-1 connections] ... [Layer 0 connections]` where L is the element's level. Each layer has `m` connections except Layer 0 which has `2*m`.

Size calculation: `HNSW_NEIGHBOR_TUPLE_SIZE(level, m)` [src/hnsw.h:70]() computes `MAXALIGN(offsetof(HnswNeighborTupleData, indextids) + (level + 2) * m * sizeof(ItemPointerData))`.

Neighbors are loaded via `HnswLoadNeighborTids()` [src/hnswutils.c:756-786]() which validates version and count before copying.

**Sources:** [src/hnsw.h:348-354](), [src/hnsw.h:70](), [src/hnswutils.c:756-786]()

## In-Memory Representation

### Build-Time Graph Structure

During index build, the graph is held in memory before being flushed to disk:

```mermaid
graph TB
    subgraph "HnswGraph Structure"
        GS["Graph state:<br/>lock slock_t<br/>head HnswElementPtr<br/>indtuples double"]
        
        ES["Entry state:<br/>entryLock LWLock<br/>entryWaitLock LWLock<br/>entryPoint HnswElementPtr"]
        
        AS["Allocations state:<br/>allocatorLock LWLock<br/>memoryUsed Size<br/>memoryTotal Size"]
        
        FS["Flushed state:<br/>flushLock LWLock<br/>flushed bool"]
    end
    
    GS --> E1["head points to first element"]
    E1 --> E2["element.next points to next"]
    E2 --> E3["..."]
```

**Diagram: HnswGraph In-Memory Structure for Build Phase**

The `HnswGraph` structure [src/hnsw.h:194-214]() manages in-memory graph state:

| Component | Fields | Purpose |
|-----------|--------|---------|
| **Graph State** | `lock` (slock_t), `head` (HnswElementPtr), `indtuples` (double) | Spinlock-protected linked list of elements and count |
| **Entry State** | `entryLock` (LWLock), `entryWaitLock` (LWLock), `entryPoint` (HnswElementPtr) | Coordination for entry point updates |
| **Allocations State** | `allocatorLock` (LWLock), `memoryUsed` (Size), `memoryTotal` (Size) | Memory management and tracking |
| **Flushed State** | `flushLock` (LWLock), `flushed` (bool) | Phase transition from in-memory to on-disk |

When `memoryUsed >= memoryTotal` (determined by `maintenance_work_mem`), the graph is flushed to disk via `FlushPages()` [src/hnswbuild.c:298-311]().

The in-memory graph is initialized by `InitGraph()` [src/hnswbuild.c:605-622]() which sets up locks and initial state.

**Sources:** [src/hnsw.h:194-214](), [src/hnswbuild.c:298-311](), [src/hnswbuild.c:605-622]()

### Parallel Build Shared Memory

For parallel builds, the graph resides in shared memory:

```mermaid
graph TB
    subgraph "HnswShared Structure"
        IMM["Immutable state:<br/>heaprelid Oid<br/>indexrelid Oid<br/>isconcurrent bool"]
        
        CV["workersdonecv<br/>ConditionVariable"]
        
        MTX["mutex slock_t"]
        
        MUT["Mutable state:<br/>nparticipantsdone int<br/>reltuples double"]
        
        GRAPH["graphData HnswGraph"]
    end
    
    subgraph "Memory Layout"
        SH["HnswShared"]
        PTS["ParallelTableScanDesc"]
        AREA["hnswarea:<br/>contiguous shared memory<br/>for element/neighbor allocation"]
    end
    
    SH --> PTS
    PTS --> AREA
```

**Diagram: HnswShared Structure for Parallel Index Builds**

The `HnswShared` structure [src/hnsw.h:216-233]() coordinates parallel workers:

- **Immutable State**: `heaprelid` (Oid), `indexrelid` (Oid), `isconcurrent` (bool) - set once at initialization
- **Worker Progress**: `workersdonecv` (ConditionVariable) - workers signal completion
- **Mutable State**: `mutex` (slock_t), `nparticipantsdone` (int), `reltuples` (double) - spinlock-protected statistics
- **Graph Data**: `graphData` (HnswGraph) - contains the shared graph structure

Memory layout accessed via `ParallelTableScanFromHnswShared` macro [src/hnsw.h:235-236]():
```
[HnswShared] [ParallelTableScanDesc] [hnswarea: dynamic allocations]
```

All elements and their neighbors are allocated from `hnswarea` using relative pointers (via `HnswSharedMemoryAlloc()` [src/hnswbuild.c:651-659]()), allowing each worker process to map the shared memory at different addresses.

Workers coordinate via `HnswParallelBuildMain()` [src/hnswbuild.c:816-874]() which performs the parallel scan and signals completion.

**Sources:** [src/hnsw.h:216-236](), [src/hnswbuild.c:651-659](), [src/hnswbuild.c:816-874]()

### Memory Allocators

Two allocator strategies are used depending on build mode:

```mermaid
graph LR
    subgraph "HnswAllocator"
        ALLOC["alloc: function pointer<br/>void* (*alloc)(Size, void*)"]
        STATE["state: void*"]
    end
    
    ALLOC --> MC["HnswMemoryContextAlloc"]
    ALLOC --> SM["HnswSharedMemoryAlloc"]
    
    MC --> MCTX["Non-parallel builds:<br/>Allocate from graphCtx<br/>Track with MemoryContextMemAllocated<br/>Absolute pointers"]
    
    SM --> SHMEM["Parallel builds:<br/>Allocate from hnswarea<br/>Bump memoryUsed offset<br/>MAXALIGN allocation<br/>Relative pointers"]
```

**Diagram: Memory Allocation Strategies for Different Build Modes**

The `HnswAllocator` [src/hnsw.h:247-251]() abstracts allocation:

1. **Memory Context Allocator** [src/hnswbuild.c:637-646]():
   - Function: `HnswMemoryContextAlloc(Size size, void *state)`
   - Used for non-parallel builds
   - Allocates from `buildstate->graphCtx` memory context via `MemoryContextAlloc()`
   - Updates `buildstate->graphData.memoryUsed` with `MemoryContextMemAllocated()`
   - Returns absolute pointers

2. **Shared Memory Allocator** [src/hnswbuild.c:651-659]():
   - Function: `HnswSharedMemoryAlloc(Size size, void *state)`
   - Used for parallel builds
   - Allocates from `buildstate->hnswarea + buildstate->graph->memoryUsed`
   - Increments `buildstate->graph->memoryUsed` by `MAXALIGN(size)`
   - Returns relative pointers (offsets from `hnswarea`)

Allocators are initialized via `InitAllocator()` [src/hnswbuild.c:627-632]() which sets the function pointer and state.

**Sources:** [src/hnsw.h:247-251](), [src/hnswbuild.c:627-659](), [src/hnswbuild.c:720]()

## Graph Navigation and Search

### Layer Traversal

The search algorithm traverses layers from top to bottom:

```mermaid
graph TB
    START["Start at Entry Point<br/>Highest Layer"]
    
    GREEDY["Greedy Search on Current Layer<br/>HnswSearchLayer function<br/>Find ef closest candidates"]
    
    FOUND{"Found closer<br/>neighbors?"}
    
    DESCEND["Descend to Next Layer<br/>Use closest candidates as entry"]
    
    L0{"At Layer 0?"}
    
    FINAL["Refine at Layer 0<br/>Return top k results"]
    
    START --> GREEDY
    GREEDY --> FOUND
    FOUND -->|Yes| GREEDY
    FOUND -->|No| L0
    L0 -->|No| DESCEND
    DESCEND --> GREEDY
    L0 -->|Yes| FINAL
    
    style START fill:#f9f9f9
    style GREEDY fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

**Diagram: HNSW Layer Traversal Algorithm Flow**

The core search is `HnswSearchLayer()` [src/hnswutils.c:817-980]() which implements Algorithm 2 from the HNSW paper:

1. Initialize visited set, candidate heap C, and working set W with entry points
2. While C is not empty and furthest candidate in W is closer than nearest in C:
   - Pop nearest candidate c from C
   - Load c's neighbors at current layer
   - For each unvisited neighbor e:
     - Calculate distance to query
     - If closer than furthest in W or W not full:
       - Add to C and W
       - Remove furthest from W if over capacity
3. Return W as the result set

Parameters:
- `ef`: Size of dynamic candidate list (controls recall)
- `lc`: Current layer
- `m`: Maximum connections parameter

**Sources:** [src/hnswutils.c:817-980](), [src/hnswscan.c:1-796]()

### Neighbor Selection (Algorithm 4)

When building the graph, neighbors are selected using a heuristic pruning algorithm:

```mermaid
graph TB
    INPUT["Input: Candidate list C<br/>lm: max connections for layer"]
    
    COPY["W = copy of C"]
    
    SORT["Sort W by distance<br/>deterministically"]
    
    LOOP{"W not empty<br/>and |R| < lm?"}
    
    POP["e = pop nearest from W"]
    
    CHECK["CheckElementCloser:<br/>Is e closer to query<br/>than any element in R?"]
    
    CLOSER{"e.closer?"}
    
    ADD["Add e to result R"]
    DISCARD["Add e to discarded list"]
    
    PRUNED["Add pruned candidates<br/>to fill R to lm"]
    
    RETURN["Return R<br/>neighbor list"]
    
    INPUT --> COPY
    COPY --> SORT
    SORT --> LOOP
    LOOP -->|Yes| POP
    POP --> CHECK
    CHECK --> CLOSER
    CLOSER -->|Yes| ADD
    CLOSER -->|No| DISCARD
    ADD --> LOOP
    DISCARD --> LOOP
    LOOP -->|No| PRUNED
    PRUNED --> RETURN
    
    style INPUT fill:#f9f9f9
    style CHECK fill:#f9f9f9
    style RETURN fill:#f9f9f9
```

**Diagram: Algorithm 4 Neighbor Selection with Heuristic Pruning**

The `SelectNeighbors()` function [src/hnswutils.c:1057-1159]() implements heuristic pruning:

1. If candidates ≤ `lm`, return all candidates
2. Sort candidates deterministically by distance (with pointer tie-breaker)
3. For each candidate e (nearest first):
   - Check if e is closer to query than all elements in result set R
   - If closer: add to R
   - If not closer: add to discarded list
4. Fill remaining slots in R with discarded candidates (preserves connectivity)

The `closer` flag is cached when possible [src/hnswutils.c:1065-1142]() to avoid redundant distance calculations.

**Sources:** [src/hnswutils.c:1057-1159](), [src/hnswutils.c:1033-1052]()

### Visited Set Management

To avoid cycles and duplicate work, the search maintains a visited set:

```mermaid
graph LR
    subgraph "visited_hash Union"
        VH["visited_hash"]
    end
    
    VH --> TH["tidhash_hash*<br/>On-disk search"]
    VH --> OH["offsethash_hash*<br/>In-memory with base"]
    VH --> PH["pointerhash_hash*<br/>In-memory without base"]
    
    TH --> THU["Keys: ItemPointerData<br/>Block + Offset"]
    OH --> OHU["Keys: Size offset<br/>Relative pointer offset"]
    PH --> PHU["Keys: uintptr_t<br/>Absolute pointer"]
    
    style VH fill:#f9f9f9
    style TH fill:#f9f9f9
    style OH fill:#f9f9f9
    style PH fill:#f9f9f9
```

**Diagram: Visited Hash Set Implementation for Different Search Contexts**

The `visited_hash` union [src/hnsw.h:352-357]() adapts to the search context:

| Context | Hash Type | Key Type | Use Case |
|---------|-----------|----------|----------|
| On-disk search | `tidhash_hash` | `ItemPointerData` | Index scans reading from disk |
| In-memory with base | `offsethash_hash` | `Size` (offset) | Parallel builds with relative pointers |
| In-memory without base | `pointerhash_hash` | `uintptr_t` | Non-parallel builds with absolute pointers |

The hash table is initialized with capacity `ef * m * 2` [src/hnswutils.c:667-675]() to handle the expected number of visited nodes during search.

**Sources:** [src/hnsw.h:352-357](), [src/hnswutils.c:55-105](), [src/hnswutils.c:667-703]()

---

