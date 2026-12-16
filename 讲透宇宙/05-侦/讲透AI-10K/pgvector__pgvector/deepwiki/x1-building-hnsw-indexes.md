<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page Building HNSW Indexes · fetched 2026-11-19 -->

# Building HNSW Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



This page documents the HNSW index build process, including the two-phase build strategy, parallel building mechanism, memory management, and the algorithms used to construct the graph. For information about querying HNSW indexes, see [5.1.3](#5.1.3). For configuration parameters, see [5.1.4](#5.1.4).

## Build Overview

The HNSW index build process operates in two distinct phases to balance memory usage with build performance. The build is coordinated through the `hnswbuild()` function and can be executed serially or in parallel using multiple worker processes.

### Two-Phase Build Strategy

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> InMemoryPhase: "maintenance_work_mem available"
    InMemoryPhase --> InMemoryPhase: "Insert tuples\n(BuildCallback)"
    InMemoryPhase --> MemoryCheck: "After each tuple"
    MemoryCheck --> InMemoryPhase: "memoryUsed < memoryTotal"
    MemoryCheck --> FlushPages: "memoryUsed >= memoryTotal"
    FlushPages --> OnDiskPhase: "CreateMetaPage()\nCreateGraphPages()\nWriteNeighborTuples()"
    InMemoryPhase --> Finalize: "All tuples processed\n(graph fits in memory)"
    OnDiskPhase --> OnDiskPhase: "HnswInsertTupleOnDisk()\nfor remaining tuples"
    OnDiskPhase --> Finalize
    Finalize --> WALLogging: "Write pages to WAL"
    WALLogging --> [*]
```

**Sources:** [src/hnswbuild.c:1-36](), [src/hnswbuild.c:476-564]()

The build process starts with an initialization phase that allocates memory based on `maintenance_work_mem`. During the **in-memory phase**, the complete HNSW graph is held in memory, allowing for fast neighbor updates and insertions. When the graph size exceeds the available memory, the system **flushes** the graph to disk pages and switches to the **on-disk phase**, where tuples are inserted one at a time like regular INSERT operations (but without WAL logging during the build).

| Phase | Memory Location | Speed | When Used |
|-------|----------------|-------|-----------|
| In-Memory | `graphCtx` (serial) or shared memory (parallel) | Fast | Graph fits in `maintenance_work_mem` |
| On-Disk | Disk pages | Slower | After memory limit exceeded |

**Sources:** [src/hnswbuild.c:1-36]()

## Build State Structure

The `HnswBuildState` structure maintains all information needed throughout the build process:

```mermaid
graph TB
    subgraph "HnswBuildState Structure"
        BuildState["HnswBuildState"]
        
        RelationInfo["Relation Info<br/>heap, index, indexInfo<br/>forkNum"]
        TypeInfo["Type Info<br/>typeInfo, dimensions"]
        Parameters["Build Parameters<br/>m, efConstruction<br/>ml, maxLevel"]
        
        Statistics["Statistics<br/>indtuples, reltuples"]
        Support["HnswSupport<br/>procinfo, normprocinfo<br/>collation"]
        
        GraphData["Graph Data<br/>graphData / graph pointer<br/>head, entryPoint"]
        
        Memory["Memory Management<br/>graphCtx, tmpCtx<br/>allocator"]
        
        Parallel["Parallel Info<br/>hnswleader, hnswshared<br/>hnswarea"]
    end
    
    BuildState --> RelationInfo
    BuildState --> TypeInfo
    BuildState --> Parameters
    BuildState --> Statistics
    BuildState --> Support
    BuildState --> GraphData
    BuildState --> Memory
    BuildState --> Parallel
```

**Sources:** [src/hnsw.h:266-302](), [src/hnswbuild.c:660-721]()

Key fields:
- **`graph`**: Pointer to `HnswGraph` structure (either `graphData` for serial or shared memory for parallel)
- **`hnswarea`**: Base address of shared memory area for parallel builds (NULL for serial builds)
- **`allocator`**: Function pointer for memory allocation (uses different strategies for serial vs parallel)
- **`graphCtx`**: Memory context for graph elements in serial builds
- **`tmpCtx`**: Temporary memory context reset after each tuple

**Sources:** [src/hnsw.h:266-302]()

## In-Memory Build Phase

### Memory Allocation Strategies

The build process uses different memory allocation strategies depending on whether the build is serial or parallel:

```mermaid
graph LR
    subgraph "Serial Build"
        SerialAllocator["HnswMemoryContextAlloc"]
        SerialCtx["graphCtx<br/>(Generation Context)"]
        SerialElements["Regular Pointers"]
        
        SerialAllocator --> SerialCtx
        SerialCtx --> SerialElements
    end
    
    subgraph "Parallel Build"
        ParallelAllocator["HnswSharedMemoryAlloc"]
        SharedArea["hnswarea<br/>(Shared Memory DSM)"]
        ParallelElements["Relative Pointers<br/>(relptr)"]
        
        ParallelAllocator --> SharedArea
        SharedArea --> ParallelElements
    end
    
    BuildState["HnswBuildState.allocator"] --> SerialAllocator
    BuildState --> ParallelAllocator
```

**Sources:** [src/hnswbuild.c:622-655](), [src/hnswbuild.c:1-36]()

#### Serial Build Allocator

In a serial build, elements are allocated using `HnswMemoryContextAlloc()` from the `graphCtx` memory context:

```c
// Allocator function
void *HnswMemoryContextAlloc(Size size, void *state)
```

This tracks memory usage by querying `MemoryContextMemAllocated()` after each allocation.

**Sources:** [src/hnswbuild.c:630-642]()

#### Parallel Build Allocator

In a parallel build, elements are allocated from a large contiguous shared memory segment:

```c
// Allocator function
void *HnswSharedMemoryAlloc(Size size, void *state)
```

The allocator maintains `graph->memoryUsed` to track the offset into the shared memory area and returns pointers as `hnswarea + memoryUsed`.

**Sources:** [src/hnswbuild.c:644-655]()

### Graph Structure

The `HnswGraph` structure maintains the state of the in-memory graph:

| Field | Purpose | Protected By |
|-------|---------|--------------|
| `head` | Linked list of all elements | `lock` (spinlock) |
| `entryPoint` | Current entry point | `entryLock` (LWLock) |
| `indtuples` | Number of tuples inserted | `lock` (spinlock) |
| `memoryUsed` | Current memory consumption | `allocatorLock` (LWLock) |
| `memoryTotal` | Maximum allowed memory | Immutable |
| `flushed` | Whether graph has been flushed | `flushLock` (LWLock) |

**Sources:** [src/hnsw.h:188-208](), [src/hnswbuild.c:600-618]()

### Element Initialization

Each vector inserted during the build creates an `HnswElement`:

```mermaid
graph TD
    Insert["InsertTuple()"] --> FormValue["HnswFormIndexValue()<br/>Normalize if needed"]
    FormValue --> CheckMemory["Check memory available<br/>(with allocatorLock)"]
    
    CheckMemory --> Flush{"memoryUsed >=<br/>memoryTotal?"}
    Flush -->|Yes| FlushPages["FlushPages()<br/>Switch to on-disk"]
    Flush -->|No| InitElement["HnswInitElement()"]
    
    InitElement --> RandomLevel["Random level<br/>-log(random()) * ml"]
    RandomLevel --> AllocElement["Allocate HnswElementData"]
    AllocElement --> AllocValue["Allocate value copy"]
    AllocElement --> AllocNeighbors["HnswInitNeighbors()<br/>Allocate neighbor arrays"]
    
    AllocNeighbors --> InitLock["LWLockInitialize()<br/>(parallel only)"]
    InitLock --> InsertInMemory["InsertTupleInMemory()"]
```

**Sources:** [src/hnswbuild.c:476-564](), [src/hnswutils.c:242-266]()

The level of each element is chosen randomly using the formula: `level = -log(random()) * ml`, where `ml = 1/log(m)`. This creates a hierarchical structure where higher levels are progressively sparser.

**Sources:** [src/hnswutils.c:247]()

### Finding Neighbors

The core algorithm for finding neighbors during insertion is `HnswFindElementNeighbors()`:

```mermaid
graph TD
    Start["HnswFindElementNeighbors()"] --> EntryNull{"entryPoint<br/>== NULL?"}
    EntryNull -->|Yes| Return["Return (no neighbors)"]
    EntryNull -->|No| CreateCandidate["HnswEntryCandidate()<br/>Create search candidate"]
    
    CreateCandidate --> TopLayer["lc = entryPoint->level"]
    TopLayer --> SearchDown["Loop lc down to element->level + 1"]
    
    SearchDown --> SearchLayer["HnswSearchLayer()<br/>ef=1, find nearest"]
    SearchLayer --> Descend{"lc > element->level?"}
    Descend -->|Yes| SearchDown
    Descend -->|No| FinalSearch["HnswSearchLayer()<br/>ef=efConstruction"]
    
    FinalSearch --> SelectNeighbors["SelectNeighbors()<br/>Prune to m connections"]
    SelectNeighbors --> UpdateLevel["For each level<br/>from element->level to 0"]
    UpdateLevel --> StoreNeighbors["Store in element->neighbors"]
```

**Sources:** [src/hnswscan.c:588-665]()

The algorithm has two phases:
1. **Descent phase** (layers above element's level): Search with `ef=1` to quickly find the entry point at each layer
2. **Search phase** (layers at and below element's level): Search with `ef=efConstruction` to find the best neighbors

**Sources:** [src/hnswscan.c:588-665]()

### Updating Graph Connections

After finding neighbors for a new element, the graph must be updated:

```mermaid
graph TD
    FindNeighbors["HnswFindElementNeighbors()"] --> CheckDuplicate["FindDuplicateInMemory()"]
    
    CheckDuplicate --> IsDup{"Found duplicate?"}
    IsDup -->|Yes| AddHeapTid["AddDuplicateInMemory()<br/>Add heap TID to existing element"]
    IsDup -->|No| AddElement["AddElementInMemory()<br/>Prepend to graph->head"]
    
    AddElement --> UpdateNeighbors["UpdateNeighborsInMemory()"]
    UpdateNeighbors --> ForEachLevel["For each level lc"]
    ForEachLevel --> ForEachNeighbor["For each neighbor"]
    
    ForEachNeighbor --> LockNeighbor["LWLockAcquire(&neighbor->lock)"]
    LockNeighbor --> UpdateConnection["HnswUpdateConnection()<br/>Add element to neighbor's list"]
    UpdateConnection --> UnlockNeighbor["LWLockRelease(&neighbor->lock)"]
    
    UnlockNeighbor --> NextNeighbor{"More neighbors?"}
    NextNeighbor -->|Yes| ForEachNeighbor
    NextNeighbor -->|No| UpdateEntry["Update entryPoint<br/>if element->level > entryPoint->level"]
```

**Sources:** [src/hnswbuild.c:370-423]()

The `HnswUpdateConnection()` function selectively adds the new element to each neighbor's connection list:

1. If neighbor has room (< m connections), add directly
2. If neighbor is full, run `SelectNeighbors()` to determine if the new element should replace an existing connection
3. Use the `closer` flag to cache distance comparisons for efficiency

**Sources:** [src/hnswscan.c:667-745]()

### Parallel Build Coordination

In a parallel build, multiple worker processes insert tuples concurrently:

```mermaid
graph TB
    subgraph "Leader Process"
        LeaderInit["InitBuildState()<br/>Allocate shared memory"]
        LaunchWorkers["Launch parallel workers<br/>via parallel.c"]
        LeaderScan["Scan heap (leader portion)"]
        WaitWorkers["ParallelHeapScan()<br/>Wait for workers"]
    end
    
    subgraph "Worker Process"
        WorkerInit["HnswParallelBuildMain()<br/>Map shared memory"]
        WorkerScan["table_beginscan_parallel()<br/>Scan heap (worker portion)"]
        WorkerInsert["InsertTuple() for each row"]
        WorkerSignal["Signal completion"]
    end
    
    subgraph "Shared State (HnswShared)"
        Graph["graphData (HnswGraph)"]
        Mutex["mutex (spinlock)"]
        CondVar["workersdonecv"]
        Progress["nparticipantsdone<br/>reltuples"]
    end
    
    LeaderInit --> LaunchWorkers
    LaunchWorkers --> WorkerInit
    LeaderScan --> WaitWorkers
    
    WorkerInit --> WorkerScan
    WorkerScan --> WorkerInsert
    WorkerInsert --> WorkerSignal
    WorkerSignal --> WaitWorkers
    
    LeaderScan --> Graph
    WorkerInsert --> Graph
    WorkerSignal --> CondVar
    WaitWorkers --> CondVar
```

**Sources:** [src/hnswbuild.c:733-806](), [src/hnswbuild.c:808-889]()

#### Shared Memory Layout

The parallel build allocates a contiguous chunk of shared memory via DSM (Dynamic Shared Memory):

```mermaid
graph LR
    subgraph "Shared Memory Segment"
        HnswSharedStruct["HnswShared<br/>(metadata)"]
        ParallelScan["ParallelTableScanDesc<br/>(scan state)"]
        GraphArea["Graph Area<br/>(hnswarea)<br/>All HnswElement structs<br/>All neighbor arrays<br/>All value copies"]
    end
    
    Leader["Leader Process<br/>hnswarea = X"] --> GraphArea
    Worker1["Worker 1<br/>hnswarea = Y"] --> GraphArea
    Worker2["Worker 2<br/>hnswarea = Z"] --> GraphArea
    
    Note["Note: X, Y, Z are different<br/>virtual addresses mapped<br/>to same physical memory"]
```

**Sources:** [src/hnswbuild.c:1-36](), [src/hnswbuild.c:891-1027]()

All pointers within the graph use **relative pointers** (`relptr`) stored as offsets from `hnswarea`, allowing the shared memory to be mapped at different virtual addresses in each process.

**Sources:** [src/hnswbuild.c:11-19]()

#### Locking Strategy

The parallel build uses multiple locks to coordinate access:

| Lock | Type | Protects | Held During |
|------|------|----------|-------------|
| `graph->lock` | spinlock | `head`, `indtuples` | Adding element to list |
| `graph->entryLock` | LWLock | `entryPoint` | Finding neighbors, updating entry |
| `graph->entryWaitLock` | LWLock | Entry point updates | Exclusive entry point updates |
| `graph->allocatorLock` | LWLock | `memoryUsed` | Memory allocation |
| `graph->flushLock` | LWLock | `flushed` flag | Checking/setting flush state |
| `element->lock` | LWLock | `neighbors`, `heaptids` | Reading/modifying element |

**Sources:** [src/hnswbuild.c:428-471](), [src/hnsw.h:188-208]()

The locking protocol for inserting an element:

1. Acquire `entryWaitLock` (shared) to wait for entry point updates
2. Acquire `entryLock` (shared or exclusive) to read/update entry point
3. Find neighbors (may access other elements' locks)
4. Acquire `lock` (spinlock) to add element to `head` list
5. Acquire each neighbor's `element->lock` to update their connections

**Sources:** [src/hnswbuild.c:428-471]()

## Flushing to Disk

When memory is exhausted, `FlushPages()` materializes the in-memory graph to disk:

```mermaid
graph TD
    FlushPages["FlushPages()"] --> CreateMeta["CreateMetaPage()<br/>Write metapage"]
    CreateMeta --> CreateGraph["CreateGraphPages()"]
    
    CreateGraph --> InitBuffer["HnswNewBuffer()<br/>Allocate first page"]
    InitBuffer --> IterateElements["Iterate graph->head list"]
    
    IterateElements --> AllocTuple["Allocate etup, ntup"]
    AllocTuple --> CheckSpace{"Room on page?"}
    
    CheckSpace -->|No| AppendPage["HnswBuildAppendPage()<br/>Add new page"]
    AppendPage --> WriteElement
    CheckSpace -->|Yes| WriteElement["PageAddItem(etup)<br/>PageAddItem(ntup placeholder)"]
    
    WriteElement --> NextElement{"More elements?"}
    NextElement -->|Yes| IterateElements
    NextElement -->|No| WriteNeighbors["WriteNeighborTuples()"]
    
    WriteNeighbors --> UpdateMeta["HnswUpdateMetaPage()<br/>Set entryPoint, insertPage"]
    UpdateMeta --> ResetCtx["MemoryContextReset(graphCtx)<br/>Set graph->flushed = true"]
```

**Sources:** [src/hnswbuild.c:291-307](), [src/hnswbuild.c:79-108](), [src/hnswbuild.c:141-239](), [src/hnswbuild.c:241-289]()

### Page Structure Creation

The flush process creates two types of tuples for each element:

1. **Element tuple** (`HnswElementTuple`): Contains the vector data, heap TIDs, level, and a pointer to the neighbor tuple
2. **Neighbor tuple** (`HnswNeighborTuple`): Contains index TIDs of all neighbors across all layers

```mermaid
graph LR
    subgraph "Page Layout"
        PageHeader["Page Header"]
        Elem1["Element Tuple 1<br/>type=1, level, heaptids<br/>neighbortid, data"]
        Neigh1["Neighbor Tuple 1<br/>type=2, version, count<br/>indextids[]"]
        Elem2["Element Tuple 2"]
        Neigh2["Neighbor Tuple 2"]
        Opaque["Page Opaque<br/>nextblkno"]
    end
    
    Elem1 -->|neighbortid| Neigh1
    Elem2 -->|neighbortid| Neigh2
```

**Sources:** [src/hnswbuild.c:141-239](), [src/hnsw.h:328-350]()

The algorithm tries to keep element and neighbor tuples on the same page when possible. If they don't fit together, the neighbor tuple goes on the next page:

```
if (combinedSize <= maxSize && PageGetFreeSpace(page) < combinedSize)
    append new page
if (combinedSize <= maxSize)
    place both on same page
else
    place element on current page, neighbor on next page
```

**Sources:** [src/hnswbuild.c:196-211]()

### Neighbor Tuple Population

After all element tuples are written, `WriteNeighborTuples()` overwrites the neighbor tuple placeholders with actual neighbor data:

```c
HnswSetNeighborTuple(base, ntup, element, m);
PageIndexTupleOverwrite(page, element->neighborOffno, (Item) ntup, ntupSize);
```

The neighbor tuple contains index TIDs (block number and offset number) for all neighbors at all layers, stored from highest layer to lowest.

**Sources:** [src/hnswbuild.c:241-289](), [src/hnswutils.c:450-483]()

## On-Disk Build Phase

After flushing, the build continues with on-disk insertions via `HnswInsertTupleOnDisk()`:

```mermaid
graph TD
    InsertOnDisk["HnswInsertTupleOnDisk()"] --> AcquireLock["LockPage(HNSW_UPDATE_LOCK, ShareLock)"]
    AcquireLock --> GetEntry["HnswGetMetaPageInfo()<br/>Get m and entryPoint"]
    
    GetEntry --> InitElement["HnswInitElement()<br/>Allocate element"]
    InitElement --> CheckLevel{"element->level ><br/>entryPoint->level?"}
    
    CheckLevel -->|Yes| UpgradeLock["Release share lock<br/>LockPage(ExclusiveLock)"]
    UpgradeLock --> FindNeighbors
    CheckLevel -->|No| FindNeighbors["HnswFindElementNeighbors()"]
    
    FindNeighbors --> FindDup["FindDuplicateOnDisk()"]
    FindDup --> IsDup{"Duplicate found?"}
    
    IsDup -->|Yes| Release["ReleaseLock"]
    IsDup -->|No| AddElement["AddElementOnDisk()"]
    
    AddElement --> FindPages["Find page(s) with space"]
    FindPages --> WriteTuples["Write element and neighbor tuples"]
    WriteTuples --> UpdateNeighbors["HnswUpdateNeighborsOnDisk()"]
    UpdateNeighbors --> UpdateEntry["Update entryPoint if needed"]
    UpdateEntry --> Release
```

**Sources:** [src/hnswinsert.c:690-741](), [src/hnswinsert.c:143-345]()

### Page Selection Algorithm

When adding an element on disk, `AddElementOnDisk()` searches for pages with sufficient space:

1. Start at `insertPage` from metapage
2. Check if deleted elements can be reused (via `HnswFreeOffset()`)
3. If no reusable space and at end of list, append a new page
4. Try to keep element and neighbor tuples on same page when possible

**Sources:** [src/hnswinsert.c:143-345](), [src/hnswinsert.c:42-114]()

### Neighbor Updates on Disk

After inserting the new element, `HnswUpdateNeighborsOnDisk()` updates the neighbor lists of connected elements:

```mermaid
graph TD
    UpdateNeighbors["HnswUpdateNeighborsOnDisk()"] --> CreateCtx["Create GenerationContext<br/>for temporary data"]
    CreateCtx --> ForEachLevel["For each level lc"]
    
    ForEachLevel --> ForEachNeighbor["For each neighbor"]
    ForEachNeighbor --> GetIdx["GetUpdateIndex()<br/>Load neighbors, find insertion point"]
    
    GetIdx --> CheckIdx{"idx == -1?"}
    CheckIdx -->|Yes| NextNeighbor
    CheckIdx -->|No| UpdatePage["UpdateNeighborOnDisk()<br/>Overwrite neighbor tuple"]
    
    UpdatePage --> NextNeighbor{"More neighbors?"}
    NextNeighbor -->|Yes| ForEachNeighbor
    NextNeighbor -->|No| NextLevel{"More levels?"}
    NextLevel -->|Yes| ForEachLevel
    NextLevel -->|No| DeleteCtx["MemoryContextDelete(updateCtx)"]
```

**Sources:** [src/hnswinsert.c:540-578]()

The `GetUpdateIndex()` function:
1. Loads the current neighbors from disk via `HnswLoadNeighbors()`
2. Loads each neighbor element and computes distances
3. Runs `HnswUpdateConnection()` to determine if the new element should be added and which index to update
4. Returns -1 if the new element was not selected (already have better neighbors)
5. Returns -2 if there's room in the neighbor list
6. Returns the index of the connection to replace otherwise

**Sources:** [src/hnswinsert.c:403-446]()

## Build Performance Considerations

### Memory Usage

The in-memory phase can hold the graph as long as:

```
graph->memoryUsed < graph->memoryTotal
where graph->memoryTotal = maintenance_work_mem * 1024
```

Each element requires:
- `sizeof(HnswElementData)` = ~104 bytes (with padding)
- Neighbor arrays: `(level + 1) * HNSW_NEIGHBOR_ARRAY_SIZE(lm)`
  - Layer 0: `2m * sizeof(HnswCandidate)` = `2m * 24` bytes
  - Higher layers: `m * sizeof(HnswCandidate)` = `m * 24` bytes
- Value copy: Vector size (e.g., `4 * dimensions + 8` for `vector` type)

**Sources:** [src/hnswbuild.c:516-537](), [src/hnsw.h:138-156]()

### Build Time Notice

When the graph exceeds `maintenance_work_mem`, a notice is shown:

```
NOTICE: hnsw graph no longer fits into maintenance_work_mem after N tuples
DETAIL: Building will take significantly more time.
HINT: Increase maintenance_work_mem to speed up builds.
```

**Sources:** [src/hnswbuild.c:526-529]()

### Parallel Build Performance

Parallel builds can significantly improve performance by:
1. Distributing heap scanning across workers
2. Allowing concurrent graph insertions (with locking)
3. Sharing the same memory budget across all workers

The number of parallel workers is controlled by:
```sql
SET max_parallel_maintenance_workers = 7; -- plus leader
```

**Sources:** [README.md:307-315]()

### Build Statistics

The build process tracks progress via `pgstat_progress_update_param()`:

- `PROGRESS_CREATEIDX_TUPLES_DONE`: Number of tuples processed
- Phase: `PROGRESS_CREATEIDX_SUBPHASE_INITIALIZE` (1) or `PROGRESS_HNSW_PHASE_LOAD` (2)

**Sources:** [src/hnswbuild.c:587-590](), [src/hnsw.h:56-58]()

## Summary

The HNSW index build process efficiently constructs a hierarchical graph through a two-phase approach:

1. **In-Memory Phase**: Fast graph construction in memory (or shared memory for parallel builds) with bidirectional neighbor updates
2. **Flush**: When memory is exceeded, materialize the graph to disk pages
3. **On-Disk Phase**: Continue building by inserting remaining tuples one at a time

The build leverages parallel workers, sophisticated locking protocols, and relative pointers to enable efficient concurrent construction while maintaining graph consistency. The use of `maintenance_work_mem` allows users to trade memory for build speed, with the system automatically switching to on-disk mode when needed.

**Sources:** [src/hnswbuild.c:1-36](), [src/hnswbuild.c:476-564](), [src/hnswinsert.c:690-741]()

---

