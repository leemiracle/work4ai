<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page Querying HNSW Indexes · fetched 2026-11-19 -->

# Querying HNSW Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.c](src/hnsw.c)
- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This document describes how queries are executed against HNSW indexes in pgvector. It covers the search algorithm, graph traversal mechanics, query execution flow, and the iterative scanning feature. For information about building HNSW indexes, see [Building HNSW Indexes](#5.1.2). For configuration parameters that control query behavior, see [HNSW Configuration Parameters](#5.1.4).

---

## Query Execution Overview

HNSW index queries implement a hierarchical graph traversal algorithm that searches for approximate nearest neighbors. The process begins at the highest layer of the graph and progressively refines results as it descends to layer 0.

### Query Entry Points

The following functions implement PostgreSQL's index scan API for HNSW:

| Function | Purpose | Location |
|----------|---------|----------|
| `hnswbeginscan()` | Initialize scan state and allocate memory | [src/hnswscan.c:128-159]() |
| `hnswrescan()` | Reset scan state for new query parameters | [src/hnswscan.c:164-182]() |
| `hnswgettuple()` | Fetch next tuple matching the query | [src/hnswscan.c:187-329]() |
| `hnswendscan()` | Clean up scan resources | [src/hnswscan.c:334-343]() |

### Scan State Structure

The `HnswScanOpaque` structure maintains all state during a query scan:

```c
typedef struct HnswScanOpaqueData {
    const HnswTypeInfo *typeInfo;
    bool first;                    // First call to gettuple?
    List *w;                       // Candidate results
    visited_hash v;                // Track visited nodes
    pairingheap *discarded;        // Discarded candidates for iterative scan
    HnswQuery q;                   // Query vector
    int m;                         // Index m parameter
    int64 tuples;                  // Tuples visited
    double previousDistance;       // For strict_order mode
    Size maxMemory;                // Memory limit
    MemoryContext tmpCtx;          // Temporary allocations
    HnswSupport support;           // Distance functions
} HnswScanOpaqueData;
```

**Sources:** [src/hnsw.h:371-389]()

---

## Query Execution Flow

```mermaid
graph TB
    Start["SQL Query:<br/>SELECT * FROM t<br/>ORDER BY v &lt;-&gt; '[1,2,3]'<br/>LIMIT 10"]
    
    BeginScan["hnswbeginscan()<br/>Allocate HnswScanOpaque<br/>Initialize memory context"]
    
    Rescan["hnswrescan()<br/>Reset first flag<br/>Clear visited hash"]
    
    GetTuple["hnswgettuple()<br/>Fetch next result"]
    
    FirstCheck{"first == true?"}
    
    GetScanValue["GetScanValue()<br/>Extract query vector<br/>Normalize if needed"]
    
    AcquireLock["LockPage(HNSW_SCAN_LOCK, ShareLock)<br/>Prevent vacuum during scan"]
    
    GetScanItems["GetScanItems()<br/>Execute search algorithm"]
    
    ReleaseLock["UnlockPage(HNSW_SCAN_LOCK)"]
    
    CheckResults{"Results available?"}
    
    IterativeCheck{"Iterative scan<br/>enabled?"}
    
    MemoryCheck{"Tuples &lt; max<br/>AND<br/>Memory &lt; limit?"}
    
    ResumeScan["ResumeScanItems()<br/>Process discarded candidates"]
    
    ReturnDiscarded["Return remaining<br/>discarded tuples"]
    
    PopResult["Pop candidate from w list<br/>Extract heap TID"]
    
    StrictCheck{"strict_order<br/>mode?"}
    
    DistanceCheck{"distance &gt;=<br/>previousDistance?"}
    
    ReturnTuple["Return tuple to executor<br/>xs_heaptid = heaptid"]
    
    EndCheck{"More tuples<br/>requested?"}
    
    EndScan["hnswendscan()<br/>Free memory context"]
    
    Start --> BeginScan
    BeginScan --> Rescan
    Rescan --> GetTuple
    GetTuple --> FirstCheck
    
    FirstCheck -->|Yes| GetScanValue
    GetScanValue --> AcquireLock
    AcquireLock --> GetScanItems
    GetScanItems --> ReleaseLock
    ReleaseLock --> CheckResults
    
    FirstCheck -->|No| CheckResults
    
    CheckResults -->|Yes| PopResult
    CheckResults -->|No| IterativeCheck
    
    IterativeCheck -->|No| EndCheck
    IterativeCheck -->|Yes| MemoryCheck
    
    MemoryCheck -->|Yes| AcquireLock
    MemoryCheck -->|No| ReturnDiscarded
    
    ReturnDiscarded --> CheckResults
    
    PopResult --> StrictCheck
    
    StrictCheck -->|Yes| DistanceCheck
    StrictCheck -->|No| ReturnTuple
    
    DistanceCheck -->|Yes| ReturnTuple
    DistanceCheck -->|No| CheckResults
    
    ReturnTuple --> EndCheck
    
    EndCheck -->|Yes| GetTuple
    EndCheck -->|No| EndScan
```

**Sources:** [src/hnswscan.c:187-329](), [src/hnswscan.c:23-54](), [src/hnswscan.c:164-182]()

---

## Search Algorithm Implementation

### Algorithm 5: Entry Point Descent

The `GetScanItems()` function implements Algorithm 5 from the HNSW paper, which finds the entry point at each layer and descends to layer 0:

```mermaid
graph TB
    Start["GetScanItems(scan, value)"]
    
    GetMeta["HnswGetMetaPageInfo()<br/>Read m and entryPoint<br/>from metapage"]
    
    EntryNull{"entryPoint<br/>== NULL?"}
    
    ReturnEmpty["Return NIL<br/>(empty index)"]
    
    CreateEntry["HnswEntryCandidate()<br/>Create initial candidate<br/>with entry point"]
    
    LoopLayers["For lc = entryLevel<br/>down to 1"]
    
    SearchUpper["HnswSearchLayer(base, q, ep, 1, lc, ...)<br/>Search with ef=1 at layer lc<br/>Find single nearest neighbor"]
    
    UpdateEp["ep = w<br/>Use result as entry<br/>for next layer"]
    
    SearchGround["HnswSearchLayer(base, q, ep,<br/>hnsw_ef_search, 0, ...)<br/>Search layer 0 with ef_search<br/>Return top candidates"]
    
    ReturnResults["Return candidate list w"]
    
    Start --> GetMeta
    GetMeta --> EntryNull
    
    EntryNull -->|Yes| ReturnEmpty
    EntryNull -->|No| CreateEntry
    
    CreateEntry --> LoopLayers
    LoopLayers --> SearchUpper
    SearchUpper --> UpdateEp
    UpdateEp --> LoopLayers
    
    LoopLayers -->|lc = 0| SearchGround
    SearchGround --> ReturnResults
```

**Sources:** [src/hnswscan.c:23-54]()

### Algorithm 2: Layer Search

The `HnswSearchLayer()` function implements the core greedy search algorithm:

```mermaid
graph TB
    Start["HnswSearchLayer(base, q, ep, ef, lc, ...)"]
    
    InitHeaps["Initialize:<br/>C = pairingheap (nearest candidates)<br/>W = pairingheap (furthest candidates)<br/>v = visited hash<br/>wlen = 0"]
    
    AddEntry["Add entry points to:<br/>- visited hash v<br/>- candidate heap C<br/>- result heap W<br/>wlen += CountElement()"]
    
    LoopCheck{"C is empty?"}
    
    ReturnW["Build result list w<br/>from heap W<br/>Return w"]
    
    RemoveC["c = pairingheap_remove_first(C)<br/>Get nearest candidate"]
    
    GetF["f = pairingheap_first(W)<br/>Get furthest result"]
    
    DistCheck{"c.distance ><br/>f.distance?"}
    
    LoadNeighbors["Load neighbors of c:<br/>In-memory: HnswLoadUnvisitedFromMemory()<br/>On-disk: HnswLoadUnvisitedFromDisk()"]
    
    NeighborLoop["For each unvisited<br/>neighbor e"]
    
    CalcDist["Calculate distance:<br/>eDistance = GetElementDistance()<br/>or HnswLoadElementImpl()"]
    
    DistCompare{"eDistance &lt; f.distance<br/>OR wlen &lt; ef?"}
    
    AddToHeaps["Add e to C and W heaps<br/>wlen += CountElement()<br/>If wlen > ef, remove furthest"]
    
    AddDiscarded["If discarded != NULL:<br/>Add e to discarded heap"]
    
    Start --> InitHeaps
    InitHeaps --> AddEntry
    AddEntry --> LoopCheck
    
    LoopCheck -->|Yes| ReturnW
    LoopCheck -->|No| RemoveC
    
    RemoveC --> GetF
    GetF --> DistCheck
    
    DistCheck -->|Yes| LoopCheck
    DistCheck -->|No| LoadNeighbors
    
    LoadNeighbors --> NeighborLoop
    NeighborLoop --> CalcDist
    CalcDist --> DistCompare
    
    DistCompare -->|Yes| AddToHeaps
    DistCompare -->|No| AddDiscarded
    
    AddToHeaps --> NeighborLoop
    AddDiscarded --> NeighborLoop
    
    NeighborLoop -->|Done| LoopCheck
```

**Sources:** [src/hnswutils.c:819-982]()

### Key Search Functions

| Function | Purpose | Key Details |
|----------|---------|-------------|
| `HnswSearchLayer()` | Core greedy search at a layer | Uses two heaps: C (candidates) and W (results) |
| `HnswLoadElement()` | Load element and compute distance | [src/hnswutils.c:573-577]() |
| `HnswLoadNeighborTids()` | Load neighbor TIDs from disk | Validates version to detect concurrent updates |
| `InitVisited()` | Initialize visited hash table | Uses TID hash for disk, pointer/offset for memory |
| `AddToVisited()` | Mark element as visited | Prevents revisiting during search |

**Sources:** [src/hnswutils.c:819-982](), [src/hnswutils.c:756-786](), [src/hnswutils.c:668-677]()

---

## Graph Traversal Process

### Visited Tracking

The algorithm maintains a hash table to track visited nodes and prevent cycles:

```c
typedef union {
    struct pointerhash_hash *pointers;  // In-memory builds
    struct offsethash_hash *offsets;    // In-memory with shared memory
    struct tidhash_hash *tids;          // On-disk queries
} visited_hash;
```

The appropriate hash type is selected based on whether the index is in memory or on disk:

- **On-disk queries:** Uses `tidhash` with `ItemPointerData` keys [src/hnswutils.c:686-691]()
- **In-memory with shared memory:** Uses `offsethash` with offset keys [src/hnswutils.c:693-698]()
- **In-memory with regular pointers:** Uses `pointerhash` with pointer keys [src/hnswutils.c:699-704]()

**Sources:** [src/hnsw.h:358-363](), [src/hnswutils.c:668-705]()

### Neighbor Loading

```mermaid
graph LR
    subgraph "In-Memory Loading"
        MemStart["HnswLoadUnvisitedFromMemory()"]
        GetNeighbors["Get neighborhood array<br/>at layer lc"]
        LockShared["LWLockAcquire(element->lock, LW_SHARED)"]
        CopyLocal["memcpy() to local<br/>neighborhood buffer"]
        UnlockShared["LWLockRelease()"]
        CheckVisited["For each neighbor:<br/>Check if in visited hash"]
        AddUnvisited["Add unvisited to<br/>unvisited array"]
        
        MemStart --> GetNeighbors
        GetNeighbors --> LockShared
        LockShared --> CopyLocal
        CopyLocal --> UnlockShared
        UnlockShared --> CheckVisited
        CheckVisited --> AddUnvisited
    end
    
    subgraph "On-Disk Loading"
        DiskStart["HnswLoadUnvisitedFromDisk()"]
        LoadTids["HnswLoadNeighborTids()<br/>Read neighbor tuple<br/>from disk"]
        ValidateVersion["Check version matches<br/>element->version"]
        CopyTids["memcpy() TIDs to<br/>indextids array"]
        ProcessTids["For each TID:<br/>Check if in visited hash"]
        AddTids["Add unvisited TIDs<br/>to unvisited array"]
        
        DiskStart --> LoadTids
        LoadTids --> ValidateVersion
        ValidateVersion --> CopyTids
        CopyTids --> ProcessTids
        ProcessTids --> AddTids
    end
```

**Sources:** [src/hnswutils.c:728-751](), [src/hnswutils.c:791-814]()

### Distance Calculation

Distance is computed using the distance function specified by the operator class:

```c
static inline double
HnswGetDistance(Datum a, Datum b, HnswSupport *support)
{
    return DatumGetFloat8(FunctionCall2Coll(support->procinfo, 
                                            support->collation, a, b));
}
```

The `HnswSupport` structure holds the distance function and optional normalization function:

```c
typedef struct HnswSupport {
    FmgrInfo *procinfo;        // Distance function
    FmgrInfo *normprocinfo;    // Normalization function (optional)
    Oid collation;             // Collation for function calls
} HnswSupport;
```

**Sources:** [src/hnswutils.c:524-528](), [src/hnsw.h:260-265]()

---

## Iterative Scanning Feature

Iterative scanning, introduced in version 0.8.0, automatically expands the search when filters reduce result counts. This prevents queries with selective filters from returning too few results.

### Iterative Scan Modes

| Mode | Enum Value | Behavior |
|------|------------|----------|
| Off | `HNSW_ITERATIVE_SCAN_OFF` | No iterative scanning (default) |
| Relaxed Order | `HNSW_ITERATIVE_SCAN_RELAXED` | Resume search but don't enforce distance ordering |
| Strict Order | `HNSW_ITERATIVE_SCAN_STRICT` | Resume search and ensure distances are non-decreasing |

**Configuration:**
```sql
SET hnsw.iterative_scan = 'relaxed_order';  -- Enable with relaxed ordering
SET hnsw.iterative_scan = 'strict_order';   -- Enable with strict ordering
SET hnsw.iterative_scan = 'off';            -- Disable (default)
```

**Sources:** [src/hnsw.h:123-128](), [src/hnsw.c:27-32]()

### Iterative Scan Flow

```mermaid
graph TB
    Start["Checking for more results"]
    
    ListEmpty{"w list empty?"}
    
    IterativeOff{"iterative_scan<br/>== OFF?"}
    
    ReturnDone["Return false<br/>(scan complete)"]
    
    DiscardedNull{"discarded<br/>== NULL?"}
    
    LimitCheck{"tuples &gt;= max_scan_tuples<br/>OR<br/>memory &gt; maxMemory?"}
    
    DiscardedEmpty{"discarded heap<br/>empty?"}
    
    ReturnRemaining["Pop tuple from<br/>discarded heap<br/>Add to w list"]
    
    AcquireLock["LockPage(HNSW_SCAN_LOCK, ShareLock)"]
    
    ResumeScan["ResumeScanItems()<br/>Get next batch from discarded<br/>Call HnswSearchLayer()"]
    
    ReleaseLock["UnlockPage(HNSW_SCAN_LOCK)"]
    
    CheckW{"w list has<br/>results?"}
    
    ProcessTuple["Pop result from w list<br/>Check heaptidsLength"]
    
    StrictMode{"strict_order<br/>mode?"}
    
    DistCheck{"distance &gt;=<br/>previousDistance?"}
    
    UpdateDist["previousDistance = distance"]
    
    ReturnTuple["Return tuple"]
    
    Start --> ListEmpty
    
    ListEmpty -->|Yes| IterativeOff
    ListEmpty -->|No| ProcessTuple
    
    IterativeOff -->|Yes| ReturnDone
    IterativeOff -->|No| DiscardedNull
    
    DiscardedNull -->|Yes| ReturnDone
    DiscardedNull -->|No| LimitCheck
    
    LimitCheck -->|Yes| DiscardedEmpty
    LimitCheck -->|No| AcquireLock
    
    DiscardedEmpty -->|Yes| ReturnDone
    DiscardedEmpty -->|No| ReturnRemaining
    
    ReturnRemaining --> ListEmpty
    
    AcquireLock --> ResumeScan
    ResumeScan --> ReleaseLock
    ReleaseLock --> CheckW
    
    CheckW -->|Yes| ListEmpty
    CheckW -->|No| ReturnDone
    
    ProcessTuple --> StrictMode
    
    StrictMode -->|Yes| DistCheck
    StrictMode -->|No| ReturnTuple
    
    DistCheck -->|Yes| UpdateDist
    DistCheck -->|No| ListEmpty
    
    UpdateDist --> ReturnTuple
```

**Sources:** [src/hnswscan.c:240-289](), [src/hnswscan.c:59-85]()

### Memory Management for Iterative Scans

Memory usage is controlled by two parameters:

```c
// Configuration parameters
hnsw_max_scan_tuples = 20000;           // Max tuples to visit
hnsw_scan_mem_multiplier = 1.0;         // Multiplier for work_mem

// Calculated limit
maxMemory = (double) work_mem * hnsw_scan_mem_multiplier * 1024.0 + 256;
```

The scan stops expanding when either limit is reached and returns remaining tuples from the discarded heap.

**Sources:** [src/hnsw.h:36-37](), [src/hnswscan.c:143-154](), [src/hnswscan.c:257-258]()

---

## Query Locking Strategy

HNSW queries use page-level locks to coordinate with vacuum operations:

```mermaid
graph LR
    subgraph "Query Scan"
        Q1["LockPage(HNSW_SCAN_LOCK, ShareLock)"]
        Q2["GetScanItems() / ResumeScanItems()"]
        Q3["UnlockPage(HNSW_SCAN_LOCK)"]
        Q4["Process results"]
        
        Q1 --> Q2
        Q2 --> Q3
        Q3 --> Q4
    end
    
    subgraph "Vacuum Operation"
        V1["Wait for in-flight inserts"]
        V2["RemoveHeapTids()"]
        V3["RepairGraph()"]
        V4["LockPage(HNSW_SCAN_LOCK, ExclusiveLock)"]
        V5["MarkDeleted()"]
        V6["UnlockPage(HNSW_SCAN_LOCK)"]
        
        V1 --> V2
        V2 --> V3
        V3 --> V4
        V4 --> V5
        V5 --> V6
    end
    
    Q2 -.blocks.- V4
    V4 -.blocks.- Q1
```

**Purpose:** The shared lock prevents vacuum from marking tuples as deleted while they're being scanned. This ensures that tuples loaded into memory remain valid throughout the iteration.

**Sources:** [src/hnswscan.c:226-231](), [src/hnswscan.c:276-280](), [src/hnswvacuum.c:463-464]()

---

## Distance Normalization

For operator classes that require normalization (e.g., cosine distance), the query vector is normalized before searching:

```c
static Datum
GetScanValue(IndexScanDesc scan)
{
    HnswScanOpaque so = (HnswScanOpaque) scan->opaque;
    Datum value;

    if (scan->orderByData->sk_flags & SK_ISNULL)
        value = PointerGetDatum(NULL);
    else
    {
        value = scan->orderByData->sk_argument;

        /* Normalize if needed */
        if (so->support.normprocinfo != NULL)
            value = HnswNormValue(so->typeInfo, so->support.collation, value);
    }

    return value;
}
```

**Normalization Functions:**
- `l2_normalize` for cosine distance operator class
- `halfvec_l2_normalize` for halfvec cosine distance
- `sparsevec_l2_normalize` for sparsevec cosine distance

**Sources:** [src/hnswscan.c:90-112](), [src/hnswutils.c:163-167]()

---

## Performance Characteristics

### Configuration Impact

| Parameter | Effect on Query | Default | Range |
|-----------|----------------|---------|-------|
| `hnsw.ef_search` | Higher values increase accuracy but scan more tuples | 40 | 1-1000 |
| `hnsw.iterative_scan` | Enables automatic search expansion | off | off, relaxed_order, strict_order |
| `hnsw.max_scan_tuples` | Limits tuples visited in iterative scan | 20000 | 1-INT_MAX |
| `hnsw.scan_mem_multiplier` | Memory limit for iterative scan | 1.0 | 1.0-1000.0 |

**Sources:** [src/hnsw.c:92-108]()

### Tuple Counting

The algorithm counts tuples visited during the search for monitoring and limiting:

```c
// In HnswSearchLayer
if (tuples != NULL)
    (*tuples) += unvisitedLength;
```

This counter is used to:
1. Enforce `hnsw_max_scan_tuples` limit
2. Monitor query performance
3. Decide when to stop iterative expansion

**Sources:** [src/hnswutils.c:900-901](), [src/hnswscan.c:257]()

---

## Snapshot Requirements

HNSW queries require MVCC-compliant snapshots because the scan cannot maintain buffer pins during result sorting:

```c
/* Requires MVCC-compliant snapshot as not able to maintain a pin */
/* https://www.postgresql.org/docs/current/index-locking.html */
if (!IsMVCCSnapshot(scan->xs_snapshot))
    elog(ERROR, "non-MVCC snapshots are not supported with hnsw");
```

This is enforced during query execution and prevents issues with:
- Dirty reads
- Non-repeatable reads
- Phantom reads during multi-page scans

**Sources:** [src/hnswscan.c:214-217]()

---

## Summary

HNSW query execution follows a hierarchical greedy search algorithm that:

1. **Starts at the entry point** retrieved from the metapage
2. **Descends through layers** using single nearest neighbor search at upper layers
3. **Expands search at layer 0** using ef_search candidates
4. **Tracks visited nodes** to prevent cycles
5. **Optionally iterates** when filters reduce results
6. **Returns tuples** in distance order (with optional strict ordering)

The implementation balances accuracy and performance through configurable parameters and supports both in-memory and on-disk graph structures.

---

