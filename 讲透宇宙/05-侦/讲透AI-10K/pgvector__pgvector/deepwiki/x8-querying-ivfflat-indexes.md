<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page Querying IVFFlat Indexes · fetched 2026-11-19 -->

# Querying IVFFlat Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.c](src/hnsw.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



This page documents the query execution process for IVFFlat indexes, including the two-phase search algorithm (list selection followed by within-list scanning), result sorting, and iterative scanning for filtered queries. For information about building IVFFlat indexes, see [5.2.2](#5.2.2). For runtime configuration parameters, see [5.2.4](#5.2.4).

## Query Algorithm Overview

The IVFFlat query algorithm performs approximate nearest neighbor search using a two-level approach:

1. **List Selection Phase**: Compare the query vector against all centroid vectors to identify the `ivfflat.probes` closest inverted lists
2. **Scanning Phase**: Perform exhaustive distance calculations within the selected lists
3. **Sorting Phase**: Sort all candidates by distance using PostgreSQL's tuplesort
4. **Result Retrieval**: Return results in distance order, optionally expanding the search with iterative scanning

This approach trades recall for speed by only scanning a subset of the total vectors. The `ivfflat.probes` parameter controls the recall/speed tradeoff.

**Sources**: [src/ivfscan.c:1-411](), [README.md:330-391]()

## Query Execution Flow

```mermaid
graph TB
    BEGIN["ivfflatbeginscan<br/>[ivfscan.c:242]"]
    RESCAN["ivfflatrescan<br/>[ivfscan.c:321]"]
    GETTUPLE["ivfflatgettuple<br/>[ivfscan.c:340]"]
    
    subgraph "First Call"
        GETVAL["GetScanValue<br/>[ivfscan.c:191]"]
        GETLISTS["GetScanLists<br/>[ivfscan.c:37]<br/>Select closest lists"]
        GETITEMS["GetScanItems<br/>[ivfscan.c:113]<br/>Scan lists + sort"]
    end
    
    subgraph "Subsequent Calls"
        TUPLESORT["tuplesort_gettupleslot<br/>Return next result"]
        ITERCHECK{"listIndex <<br/>maxProbes?"}
        ITERGET["GetScanItems again<br/>Probe more lists"]
    end
    
    ENDSCAN["ivfflatendscan<br/>[ivfscan.c:399]"]
    
    BEGIN --> RESCAN
    RESCAN --> GETTUPLE
    GETTUPLE --> GETVAL
    GETVAL --> GETLISTS
    GETLISTS --> GETITEMS
    GETITEMS --> TUPLESORT
    
    TUPLESORT -->|"No results"| ITERCHECK
    TUPLESORT -->|"Has result"| GETTUPLE
    
    ITERCHECK -->|"Yes"| ITERGET
    ITERCHECK -->|"No"| ENDSCAN
    ITERGET --> TUPLESORT
    
    GETTUPLE --> ENDSCAN
    
    style GETLISTS fill:#f9f9f9
    style GETITEMS fill:#f9f9f9
    style ITERGET fill:#f9f9f9
```

**Query Execution Flow Diagram**: Shows the complete lifecycle of an IVFFlat index scan from initialization through result retrieval and cleanup.

**Sources**: [src/ivfscan.c:242-411]()

## Scan Initialization

The scan begins with `ivfflatbeginscan`, which allocates and initializes the scan state:

| Component | Type | Purpose |
|-----------|------|---------|
| `IvfflatScanOpaque` | Scan state | Maintains all scan-related data structures |
| `tupdesc` | Tuple descriptor | Template for (distance, heaptid) tuples |
| `sortstate` | Tuplesortstate | Sorts results by distance |
| `vslot`, `mslot` | TupleTableSlot | Virtual and minimal tuple slots |
| `listQueue` | pairingheap | Min-heap for selecting closest lists |
| `listPages` | BlockNumber[] | Array of list start pages |
| `bas` | BufferAccessStrategy | Bulk read strategy |

The initialization logic at [src/ivfscan.c:242-314]() creates a temporary memory context for sorting and allocates arrays sized to `maxProbes`, which may be larger than `probes` if iterative scanning is enabled.

**Sources**: [src/ivfscan.c:242-314]()

## List Selection Phase

```mermaid
graph LR
    subgraph "GetScanLists Function"
        START["Start: nextblkno = IVFFLAT_HEAD_BLKNO"]
        READPAGE["Read list page"]
        SCAN["For each list on page"]
        CALCDIST["Calculate distance<br/>to centroid<br/>[ivfscan.c:63]"]
        
        HEAPCHECK{"listCount <<br/>maxProbes?"}
        HEAPADD["Add to pairingheap<br/>[ivfscan.c:75]"]
        
        DISTCHECK{"distance <<br/>maxDistance?"}
        HEAPREPLACE["Remove max, add new<br/>[ivfscan.c:86-91]"]
        
        NEXTPAGE{"More pages?"}
        EXTRACT["Extract lists from heap<br/>into listPages array<br/>[ivfscan.c:103-104]"]
    end
    
    START --> READPAGE
    READPAGE --> SCAN
    SCAN --> CALCDIST
    CALCDIST --> HEAPCHECK
    
    HEAPCHECK -->|"Yes"| HEAPADD
    HEAPCHECK -->|"No"| DISTCHECK
    HEAPADD --> NEXTPAGE
    
    DISTCHECK -->|"Yes"| HEAPREPLACE
    DISTCHECK -->|"No"| NEXTPAGE
    HEAPREPLACE --> NEXTPAGE
    
    NEXTPAGE -->|"Yes"| READPAGE
    NEXTPAGE -->|"No"| EXTRACT
    
    style CALCDIST fill:#f9f9f9
    style HEAPADD fill:#f9f9f9
    style HEAPREPLACE fill:#f9f9f9
```

**List Selection Algorithm Diagram**: Shows how `GetScanLists` uses a pairing heap to efficiently identify the closest inverted lists.

The `GetScanLists` function at [src/ivfscan.c:37-107]() implements the list selection phase:

1. **Scan all list pages**: Starting from `IVFFLAT_HEAD_BLKNO`, read each page containing list metadata
2. **Distance calculation**: For each list, compute the distance from the query vector to the list's centroid using the distance function from `procinfo`
3. **Heap maintenance**: Maintain a min-heap (pairing heap) of size `maxProbes` containing the closest lists encountered so far
4. **Result extraction**: After scanning all lists, extract the heap contents into `listPages` array in sorted order

The pairing heap comparison function is defined at [src/ivfscan.c:22-31](). The heap is configured as a min-heap, with the "first" element having the maximum distance, allowing efficient replacement when a closer list is found.

**Sources**: [src/ivfscan.c:37-107](), [src/ivfscan.c:22-31]()

## Within-List Scanning Phase

```mermaid
graph TB
    START["GetScanItems<br/>[ivfscan.c:113]"]
    RESET["tuplesort_reset<br/>Clear previous results"]
    
    subgraph "List Scanning Loop"
        CHECKBATCH{"listIndex <<br/>maxProbes<br/>AND<br/>batchProbes <=<br/>probes?"}
        GETPAGE["Get next list page<br/>from listPages[listIndex++]"]
        
        subgraph "Page Chain Traversal"
            READPAGE["ReadBufferExtended<br/>with BAS_BULKREAD"]
            SCANPAGE["For each tuple on page"]
            GETATTR["index_getattr<br/>Extract vector"]
            CALCDIST["distfunc<br/>Calculate distance"]
            ADDTUPLE["tuplesort_puttupleslot<br/>Add (distance, heaptid)"]
            NEXTPAGE{"More pages<br/>in chain?"}
        end
    end
    
    SORT["tuplesort_performsort<br/>Sort by distance"]
    
    START --> RESET
    RESET --> CHECKBATCH
    CHECKBATCH -->|"Yes"| GETPAGE
    CHECKBATCH -->|"No"| SORT
    
    GETPAGE --> READPAGE
    READPAGE --> SCANPAGE
    SCANPAGE --> GETATTR
    GETATTR --> CALCDIST
    CALCDIST --> ADDTUPLE
    ADDTUPLE --> NEXTPAGE
    
    NEXTPAGE -->|"Yes"| READPAGE
    NEXTPAGE -->|"No"| CHECKBATCH
    
    style CALCDIST fill:#f9f9f9
    style SORT fill:#f9f9f9
```

**Within-List Scanning Diagram**: Shows the exhaustive scanning process within selected inverted lists and result sorting.

The `GetScanItems` function at [src/ivfscan.c:113-176]() performs exhaustive scanning:

1. **Reset sort state**: Call `tuplesort_reset` to clear any previous results
2. **Batch probe control**: Scan up to `probes` lists per invocation (tracked by `batchProbes`)
3. **Page chain traversal**: For each selected list, follow the page chain starting from `listPages[listIndex]`
4. **Distance computation**: For every tuple on every page, compute the distance to the query vector
5. **Tuple accumulation**: Add virtual tuples containing (distance, heap TID) to the tuplesort
6. **Sorting**: After scanning all selected lists, perform the sort using `tuplesort_performsort`

The function uses a `BufferAccessStrategy` (`BAS_BULKREAD`) allocated at scan initialization to efficiently manage buffer pool usage during sequential list scanning.

**Sources**: [src/ivfscan.c:113-176](), [src/ivfscan.c:303]()

## Result Retrieval

The `ivfflatgettuple` function at [src/ivfscan.c:340-393]() orchestrates result retrieval:

| First Call | Subsequent Calls |
|------------|------------------|
| Count index scan for statistics | Return next tuple from tuplesort |
| Validate scan requirements | If tuplesort empty, check iterative scan conditions |
| Get scan value with `GetScanValue` | Probe more lists if enabled and limits not exceeded |
| Execute `GetScanLists` | Return false if no more results |
| Execute `GetScanItems` | |

On the first call, the function performs initialization and executes the two-phase search. On subsequent calls, it retrieves tuples from the sorted results using `tuplesort_gettupleslot` at [src/ivfscan.c:379]().

The scan enforces MVCC snapshot requirements at [src/ivfscan.c:369-370](), as the sorting phase cannot maintain buffer pins.

**Sources**: [src/ivfscan.c:340-393]()

## Iterative Scanning

```mermaid
graph TB
    GETTUPLE["tuplesort_gettupleslot"]
    EMPTY{"Results<br/>empty?"}
    
    subgraph "Iterative Scan Logic [ivfscan.c:379-385]"
        CHECKIDX{"listIndex ==<br/>maxProbes?"}
        MOREPROBES["GetScanItems again<br/>Probe next batch of lists"]
        CONTINUE["Continue to next<br/>tuplesort result"]
    end
    
    RETURN["Return result"]
    DONE["Return false<br/>(no more results)"]
    
    GETTUPLE --> EMPTY
    EMPTY -->|"No"| RETURN
    EMPTY -->|"Yes"| CHECKIDX
    
    CHECKIDX -->|"Yes"| DONE
    CHECKIDX -->|"No"| MOREPROBES
    MOREPROBES --> GETTUPLE
    CONTINUE --> GETTUPLE
    
    style MOREPROBES fill:#f9f9f9
```

**Iterative Scanning Flow Diagram**: Shows the automatic search expansion when filtered queries return insufficient results.

Iterative scanning (enabled in v0.8.0) automatically expands the search when results are exhausted:

### Configuration

The iterative scan mode is controlled by the `ivfflat.iterative_scan` parameter:

- `off`: Disabled (default behavior)
- `relaxed_order`: Enabled with relaxed distance ordering

The maximum probes limit is controlled by `ivfflat.max_probes` (defaults to the number of lists).

Configuration is checked during scan initialization at [src/ivfscan.c:257-266]():

```
if (ivfflat_iterative_scan != IVFFLAT_ITERATIVE_SCAN_OFF)
    maxProbes = Max(ivfflat_max_probes, probes);
else
    maxProbes = probes;
```

### Execution

When `tuplesort_gettupleslot` returns no results at [src/ivfscan.c:379](), the scan checks if additional lists can be probed:

1. If `listIndex < maxProbes`, call `GetScanItems` again to probe the next batch
2. This scans additional lists and adds their results to tuplesort
3. Continue returning results until `listIndex == maxProbes`

This allows queries with WHERE clauses to automatically expand the search until sufficient results are found or the maximum probe limit is reached.

**Sources**: [src/ivfscan.c:379-385](), [src/ivfscan.c:257-266](), [src/ivfflat.c:44-51]()

## Data Structures

### IvfflatScanOpaque

The main scan state structure maintains:

```
typeInfo        - Vector type information
procinfo        - Distance function (IVFFLAT_DISTANCE_PROC)
normprocinfo    - Optional normalization function
collation       - Collation for distance function
distfunc        - Function pointer (FunctionCall2Coll or ZeroDistance)
dimensions      - Vector dimensions
probes          - Number of lists to probe per batch
maxProbes       - Maximum total lists to probe (for iterative scan)
first           - True if first call to gettuple
value           - Query vector (normalized if needed)
```

Additional fields for list management and result sorting:

```
listQueue       - pairingheap for selecting closest lists
listPages       - Array of selected list start pages
listIndex       - Current position in listPages array
lists           - Array of IvfflatScanList structs
tupdesc         - Tuple descriptor for (distance, heaptid)
sortstate       - Tuplesortstate for sorting results
vslot, mslot    - Virtual and minimal tuple slots
bas             - BufferAccessStrategy for bulk reads
tmpCtx          - Temporary memory context
```

**Sources**: [src/ivfflat.h]() (structure definition implied from usage in [src/ivfscan.c:39-409]())

### IvfflatScanList

Each entry in the `lists` array represents a candidate inverted list:

```
startPage       - BlockNumber of first page in list chain
distance        - Distance from query vector to centroid
ph_node         - pairingheap_node for heap membership
```

The structure is used in the pairing heap during list selection at [src/ivfscan.c:67-95]().

**Sources**: [src/ivfscan.c:15-16](), [src/ivfscan.c:67-95]()

## Performance Characteristics

### Time Complexity

| Phase | Complexity | Notes |
|-------|-----------|-------|
| List selection | O(L) | L = total lists; uses heap of size P |
| Within-list scanning | O(P × N/L) | P = probes, N = total vectors |
| Sorting | O(M log M) | M = vectors scanned (P × N/L) |
| Total | O(L + P × N/L × log(P × N/L)) | Dominated by scanning and sorting |

### Memory Usage

- **Scan state**: Fixed overhead for `IvfflatScanOpaque` structure
- **List tracking**: `maxProbes * (sizeof(IvfflatScanList) + sizeof(BlockNumber))`
- **Sort state**: Uses `work_mem` for tuplesort operations
- **Buffer strategy**: Limits buffer pool impact with `BAS_BULKREAD`

The tuplesort is configured to use `work_mem` at [src/ivfscan.c:235](), which may spill to disk if the number of scanned vectors exceeds available memory.

### Recall vs Speed Tradeoff

The recall/speed tradeoff is primarily controlled by the `ivfflat.probes` parameter:

- **Low probes** (e.g., 1): Fastest queries, lowest recall
- **High probes** (e.g., √lists): Better recall, slower queries  
- **probes = lists**: Exact search (no advantage over sequential scan)

The README recommends starting with `probes = sqrt(lists)` for a balanced tradeoff.

**Sources**: [src/ivfscan.c:235](), [README.md:374-382]()

## Scan Value Handling

The `GetScanValue` function at [src/ivfscan.c:191-222]() prepares the query vector:

### NULL Handling

If the scan key has `SK_ISNULL` flag set, the function returns `NULL` and assigns `ZeroDistance` as the distance function. This ensures NULL query vectors don't cause crashes but return zero distance for all vectors.

### Normalization

For cosine distance, the query vector is normalized if a normalization procedure is configured:

```
if (so->normprocinfo != NULL)
    value = IvfflatNormValue(so->typeInfo, so->collation, value);
```

Normalization is performed in the temporary memory context to avoid leaks during rescans.

### Assertions

The function includes assertions at [src/ivfscan.c:207-208]() to verify the query vector is not compressed or extended (TOAST), as the distance functions expect direct access to vector data.

**Sources**: [src/ivfscan.c:191-222](), [src/ivfscan.c:181-185]()

## Cost Estimation

The cost estimation function `ivfflatcostestimate` at [src/ivfflat.c:81-146]() helps the PostgreSQL planner decide whether to use the index:

### Cost Model

1. **Base cost**: Uses `genericcostestimate` to calculate baseline index scan cost
2. **Ratio calculation**: `ratio = ivfflat_probes / lists` (proportion of index to scan)
3. **Sequential adjustment**: Reduces page cost from random to sequential for a portion of pages
4. **Startup cost**: `indexStartupCost = indexTotalCost * ratio`
5. **TOAST adjustment**: Accounts for out-of-line storage if startup pages exceed table size

The cost model assumes that scanning probes lists requires scanning approximately `ratio` of the total index pages.

### Infinite Cost for Non-Distance Queries

If the query lacks an `ORDER BY` distance operator (`path->indexorderbys == NIL`), the cost is set to infinity at [src/ivfflat.c:95-106](), preventing the planner from using the index.

**Sources**: [src/ivfflat.c:81-146]()

---

