<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page Building IVFFlat Indexes · fetched 2026-11-19 -->

# Building IVFFlat Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This document describes the IVFFlat index build process, covering the four-phase pipeline that transforms table data into an inverted file index structure. This includes sampling, k-means clustering, tuple assignment, and index page creation, as well as parallel build coordination and memory management.

For information about querying IVFFlat indexes, see [Querying IVFFlat Indexes](#5.2.3). For configuration parameters that affect build behavior, see [IVFFlat Configuration Parameters](#5.2.4). For a high-level overview of IVFFlat structure, see [IVFFlat Overview and Structure](#5.2.1).

---

## Build Pipeline Overview

IVFFlat index builds follow a four-phase pipeline that partitions vectors into inverted lists using k-means clustering. The process is designed to handle large datasets efficiently, with support for parallel execution and careful memory management.

```mermaid
graph TB
    Start["Index Build Start"]
    Init["Initialize Build State<br/>InitBuildState"]
    
    Phase1["Phase 1: Sample Rows<br/>SampleRows<br/>Reservoir sampling"]
    Phase2["Phase 2: K-means Clustering<br/>IvfflatKmeans<br/>ElkanKmeans algorithm"]
    Phase3["Phase 3: Assign Tuples<br/>AssignTuples<br/>Sort by list number"]
    Phase4["Phase 4: Load Tuples<br/>InsertTuples<br/>Write to index pages"]
    
    Meta["Create Metapage<br/>CreateMetaPage"]
    Lists["Create List Pages<br/>CreateListPages"]
    Done["Index Build Complete"]
    
    Start --> Init
    Init --> Phase1
    Phase1 --> Phase2
    Phase2 --> Meta
    Meta --> Lists
    Lists --> Phase3
    Phase3 --> Phase4
    Phase4 --> Done
    
    style Phase1 fill:#f9f9f9
    style Phase2 fill:#f9f9f9
    style Phase3 fill:#f9f9f9
    style Phase4 fill:#f9f9f9
```

**Build Phases (PROGRESS_CREATEIDX_SUBPHASE values)**

| Phase | Name | Progress Constant | Description |
|-------|------|-------------------|-------------|
| 1 | Initializing | `PROGRESS_CREATEIDX_SUBPHASE_INITIALIZE` | Create build state structures |
| 2 | Performing k-means | `PROGRESS_IVFFLAT_PHASE_KMEANS` | Compute list centroids via clustering |
| 3 | Assigning tuples | `PROGRESS_IVFFLAT_PHASE_ASSIGN` | Sort tuples by nearest centroid |
| 4 | Loading tuples | `PROGRESS_IVFFLAT_PHASE_LOAD` | Write sorted tuples to index pages |

**Sources:** [src/ivfflat.h:51-55](), [src/ivfbuild.c:318-402](), [README.md:411-418]()

---

## Build State Structure

The `IvfflatBuildState` structure maintains all state required during index construction. This includes table and index references, dimension information, sample and centroid storage, sorting state, and parallel build coordination.

```mermaid
graph LR
    subgraph "IvfflatBuildState"
        Info["Relation Info<br/>heap, index<br/>indexInfo, tupdesc"]
        Settings["Settings<br/>dimensions<br/>lists"]
        Stats["Statistics<br/>indtuples<br/>reltuples"]
        
        Funcs["Support Functions<br/>procinfo<br/>normprocinfo<br/>kmeansnormprocinfo"]
        
        Data["Data Arrays<br/>samples: VectorArray<br/>centers: VectorArray<br/>listInfo: ListInfo[]"]
        
        Sort["Sorting State<br/>sortstate: Tuplesortstate<br/>sortdesc: TupleDesc<br/>slot: TupleTableSlot"]
        
        Parallel["Parallel Build<br/>ivfleader: IvfflatLeader"]
    end
    
    Info --> Settings
    Settings --> Stats
    Stats --> Funcs
    Funcs --> Data
    Data --> Sort
    Sort --> Parallel
```

**Key Fields:**

- **`samples`**: `VectorArray` holding reservoir-sampled vectors (50 per list, minimum 10,000)
- **`centers`**: `VectorArray` holding computed list centroids after k-means
- **`listInfo`**: Array of `ListInfo` structures tracking block number and offset for each list
- **`sortstate`**: Tuplesort instance for sorting tuples by list assignment
- **`ivfleader`**: Non-NULL when parallel build is active, coordinates worker processes

**Sources:** [src/ivfflat.h:175-224](), [src/ivfbuild.c:318-385]()

---

## Phase 1: Sampling Rows

The sampling phase uses reservoir sampling to collect a representative subset of table vectors. This approach ensures uniform sampling probability across the entire table without requiring multiple scans.

### Sampling Algorithm

```mermaid
graph TB
    Start["Start Sampling"]
    
    BlockSample["Initialize BlockSampler<br/>targsamples = lists * 50<br/>minimum 10,000"]
    
    Reservoir["Initialize ReservoirState<br/>reservoir_init_selection_state"]
    
    ScanBlock["Scan Random Block<br/>table_index_build_range_scan"]
    
    Check{{"More blocks?"}}
    
    Process["Process Tuple<br/>SampleCallback"]
    
    AddCheck{{"samples.length < targsamples?"}}
    
    DirectAdd["Add to samples array<br/>VectorArraySet"]
    
    SkipCheck{{"rowstoskip <= 0?"}}
    
    Replace["Replace random sample<br/>k = random(0, targsamples)<br/>VectorArraySet(k)"]
    
    UpdateSkip["Update rowstoskip<br/>reservoir_get_next_S"]
    
    Done["Sampling Complete"]
    
    Start --> BlockSample
    BlockSample --> Reservoir
    Reservoir --> ScanBlock
    ScanBlock --> Check
    Check -->|Yes| Process
    Process --> AddCheck
    AddCheck -->|Yes| DirectAdd
    AddCheck -->|No| SkipCheck
    SkipCheck -->|Yes| Replace
    SkipCheck -->|No| UpdateSkip
    Replace --> UpdateSkip
    DirectAdd --> ScanBlock
    UpdateSkip --> ScanBlock
    Check -->|No| Done
```

**Reservoir Sampling Implementation:**

The implementation follows standard reservoir sampling with Vitter's Algorithm L for efficiency:

1. **Initial Fill**: First `targsamples` vectors are added directly to the sample array
2. **Reservoir Phase**: Subsequent vectors replace existing samples with decreasing probability
3. **Skip Calculation**: `reservoir_get_next_S()` computes how many rows to skip before next replacement
4. **Random Replacement**: When replacement occurs, a random position `k` is selected

**Sources:** [src/ivfbuild.c:46-139]()

### Normalization for Spherical K-means

For distance functions that use spherical k-means (inner product, cosine), vectors are normalized during sampling if `kmeansnormprocinfo` is set. Zero-norm vectors are excluded.

```mermaid
graph LR
    Vector["Input Vector"]
    CheckProc{{"kmeansnormprocinfo<br/>!= NULL?"}}
    CheckNorm{{"norm > 0?"}}
    Normalize["Normalize Vector<br/>IvfflatNormValue"]
    Add["Add to samples"]
    Skip["Skip vector"]
    
    Vector --> CheckProc
    CheckProc -->|Yes| CheckNorm
    CheckProc -->|No| Add
    CheckNorm -->|Yes| Normalize
    CheckNorm -->|No| Skip
    Normalize --> Add
```

**Sources:** [src/ivfbuild.c:52-65]()

### Sample Size Calculation

```c
// Target 50 samples per list, with at least 10000 samples
numSamples = buildstate->lists * 50;
if (numSamples < 10000)
    numSamples = 10000;

// Skip samples for unlogged table
if (buildstate->heap == NULL)
    numSamples = 1;
```

**Low Data Warning**: If the final sample count is less than the number of lists, a NOTICE is issued warning of low recall.

**Sources:** [src/ivfbuild.c:408-437]()

---

## Phase 2: K-means Clustering

The k-means phase computes list centroids by clustering the sampled vectors. pgvector uses Elkan's algorithm for efficient k-means, which requires the distance function to satisfy the triangle inequality.

### Elkan's Algorithm Overview

Elkan's algorithm reduces distance calculations using the triangle inequality to maintain upper and lower bounds on distances, avoiding redundant computations.

```mermaid
graph TB
    Init["Initialize Centers<br/>InitCenters: k-means++"]
    
    Iter["Iteration Loop<br/>max 500 iterations"]
    
    Step1["Step 1: Compute Center-Center Distances<br/>halfcdist[i,j] = 0.5 * d(c[i], c[j])"]
    
    Step2["Step 2: Compute s(c)<br/>s[j] = min distance to other centers"]
    
    Step3["Step 3: Assign Points<br/>Use bounds to skip distance calculations"]
    
    Step4["Step 4: Update Centers<br/>ComputeNewCenters"]
    
    Step5["Step 5: Compute Center Movement<br/>newcdist[j] = d(old_c[j], new_c[j])"]
    
    Step6["Step 6: Update Lower Bounds<br/>lowerBound[x,k] -= newcdist[k]"]
    
    Step7["Step 7: Update Upper Bounds<br/>upperBound[x] += newcdist[c(x)]"]
    
    Converge{{"changes == 0?"}}
    
    Done["K-means Complete"]
    
    Init --> Iter
    Iter --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Converge
    Converge -->|Yes| Done
    Converge -->|No| Iter
```

**Sources:** [src/ivfkmeans.c:254-498]()

### K-means++ Initialization

The algorithm uses k-means++ to select initial centroids, which provides better clustering than random initialization:

1. **First Center**: Choose uniformly at random from samples
2. **Subsequent Centers**: For each remaining center position:
   - Compute distance from each sample to nearest existing center
   - Choose next center with probability proportional to distance squared
   - This spreads centers apart for better initial coverage

**Sources:** [src/ivfkmeans.c:20-93]()

### Data Structures for Elkan's Algorithm

| Array | Size | Purpose |
|-------|------|---------|
| `centers` | `lists × itemsize` | Current centroid positions |
| `newCenters` | `lists × itemsize` | Updated centroid positions |
| `lowerBound` | `samples × lists` | Lower bound on distance from sample[i] to center[j] |
| `upperBound` | `samples` | Upper bound on distance from sample[i] to assigned center |
| `halfcdist` | `lists × lists` | Half the distance between centers (for triangle inequality) |
| `s` | `lists` | Minimum distance from each center to any other center |
| `closestCenters` | `samples` | Assignment of each sample to nearest center |

**Sources:** [src/ivfkmeans.c:264-323]()

### Memory Requirements

The k-means algorithm requires all data structures to fit in `maintenance_work_mem`:

```c
// Calculate total memory needed
Size totalSize = samplesSize + centersSize + newCentersSize + 
                 aggSize + centerCountsSize + closestCentersSize + 
                 lowerBoundSize + upperBoundSize + 
                 sSize + halfcdistSize + newcdistSize;

if (totalSize > (Size) maintenance_work_mem * 1024L)
    ereport(ERROR,
            (errcode(ERRCODE_PROGRAM_LIMIT_EXCEEDED),
             errmsg("memory required is %zu MB, maintenance_work_mem is %d MB",
                    totalSize / (1024 * 1024) + 1, maintenance_work_mem / 1024)));
```

**Sources:** [src/ivfkmeans.c:281-303]()

### Distance Functions for K-means

Different distance metrics use different distance functions during k-means:

- **L2 distance**: Uses L2 distance (not L2 squared)
- **Inner product / Cosine**: Uses angular distance on normalized vectors (spherical k-means)

**Sources:** [src/ivfkmeans.c:254-261]()

---

## Phase 3: Tuple Assignment

After computing centroids, all table tuples are scanned and assigned to their nearest list. Tuples are added to a tuplesort instance sorted by list number, enabling efficient sequential writes in Phase 4.

### Assignment Process

```mermaid
graph TB
    Start["Start Assignment"]
    
    ParallelCheck{{"Parallel workers<br/>available?"}}
    
    ParallelStart["Initialize Parallel Build<br/>IvfflatBeginParallel"]
    
    InitSort["Initialize Tuplesort<br/>InitBuildSortState<br/>Sort by list number"]
    
    Scan["Table Scan<br/>table_index_build_scan<br/>BuildCallback per tuple"]
    
    FindList["Find Closest Center<br/>Loop over all centers<br/>Compute distance"]
    
    Normalize{{"normprocinfo<br/>!= NULL?"}}
    
    NormalizeVec["Normalize Vector<br/>IvfflatNormValue"]
    
    AddSort["Add to Tuplesort<br/>tuplesort_puttupleslot<br/>tuple: (list, tid, vector)"]
    
    PerformSort["Perform Sort<br/>tuplesort_performsort"]
    
    ParallelWait["Wait for Workers<br/>ParallelHeapScan"]
    
    Done["Assignment Complete"]
    
    Start --> ParallelCheck
    ParallelCheck -->|Yes| ParallelStart
    ParallelCheck -->|No| InitSort
    ParallelStart --> InitSort
    InitSort --> Scan
    Scan --> Normalize
    Normalize -->|Yes| NormalizeVec
    Normalize -->|No| FindList
    NormalizeVec --> FindList
    FindList --> AddSort
    AddSort --> Scan
    Scan --> PerformSort
    PerformSort --> ParallelWait
    ParallelWait --> Done
```

**Sources:** [src/ivfbuild.c:929-979]()

### Tuple Sort Schema

Each tuple added to the sort has three attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| list | INT4 | List number (0 to lists-1) for sorting |
| tid | TID | Original heap tuple identifier |
| vector | vector/halfvec/bit | Normalized vector data |

The tuplesort is configured to sort by the `list` attribute in ascending order, ensuring all tuples for list 0 come first, then list 1, etc.

**Sources:** [src/ivfbuild.c:363-369](), [src/ivfbuild.c:571-579]()

### FindClosestCenter Implementation

```c
// Find the list that minimizes the distance
for (int i = 0; i < centers->length; i++)
{
    distance = DatumGetFloat8(FunctionCall2Coll(buildstate->procinfo, 
                                                  buildstate->collation, 
                                                  value, 
                                                  PointerGetDatum(VectorArrayGet(centers, i))));
    
    if (distance < minDistance)
    {
        minDistance = distance;
        closestCenter = i;
    }
}
```

**Sources:** [src/ivfbuild.c:143-202]()

---

## Phase 4: Loading Index Pages

The final phase retrieves sorted tuples from the tuplesort and writes them to index pages. Each list gets its own chain of pages, and the metapage and list pages are created to track the index structure.

### Index Structure Creation

```mermaid
graph TB
    Start["Start Loading"]
    
    CreateMeta["Create Metapage<br/>CreateMetaPage<br/>Block 0"]
    
    CreateLists["Create List Pages<br/>CreateListPages<br/>Starting at Block 1"]
    
    LoopLists["For Each List<br/>0 to lists-1"]
    
    NewBuffer["Allocate Page<br/>IvfflatNewBuffer"]
    
    GetTuples["Get Sorted Tuples<br/>tuplesort_gettupleslot"]
    
    CheckSpace{{"Page has<br/>free space?"}}
    
    AppendPage["Append New Page<br/>IvfflatAppendPage"]
    
    AddItem["Add Item to Page<br/>PageAddItem"]
    
    UpdateList["Update List Info<br/>IvfflatUpdateList<br/>Set startPage, insertPage"]
    
    Done["Loading Complete"]
    
    Start --> CreateMeta
    CreateMeta --> CreateLists
    CreateLists --> LoopLists
    LoopLists --> NewBuffer
    NewBuffer --> GetTuples
    GetTuples --> CheckSpace
    CheckSpace -->|No| AppendPage
    CheckSpace -->|Yes| AddItem
    AppendPage --> AddItem
    AddItem --> GetTuples
    GetTuples --> UpdateList
    UpdateList --> LoopLists
    LoopLists --> Done
```

**Sources:** [src/ivfbuild.c:253-314](), [src/ivfbuild.c:448-521]()

### Metapage Structure

The metapage at block 0 contains index metadata:

```c
typedef struct IvfflatMetaPageData
{
    uint32    magicNumber;    // IVFFLAT_MAGIC_NUMBER (0x14FF1A7)
    uint32    version;        // IVFFLAT_VERSION (1)
    uint16    dimensions;     // Vector dimensions
    uint16    lists;          // Number of lists
} IvfflatMetaPageData;
```

**Sources:** [src/ivfflat.h:226-232](), [src/ivfbuild.c:448-471]()

### List Page Structure

List pages store the centroid and metadata for each list:

```c
typedef struct IvfflatListData
{
    BlockNumber startPage;    // First page of tuples for this list
    BlockNumber insertPage;   // Page for inserts (maintained during inserts)
    Vector      center;       // Centroid vector (variable size)
} IvfflatListData;
```

Each list consumes `MAXALIGN(IVFFLAT_LIST_SIZE(itemsize))` bytes. Multiple lists are packed into pages starting at block 1.

**Sources:** [src/ivfflat.h:245-250](), [src/ivfbuild.c:473-521]()

### Page Chain Management

Each list maintains a chain of pages connected by `nextblkno` pointers in the page opaque data:

```c
typedef struct IvfflatPageOpaqueData
{
    BlockNumber nextblkno;    // Next page in chain (InvalidBlockNumber if last)
    uint16      unused;
    uint16      page_id;      // IVFFLAT_PAGE_ID for identification
} IvfflatPageOpaqueData;
```

When a page fills during loading:
1. Allocate new page with `IvfflatNewBuffer()`
2. Set current page's `nextblkno` to new page number
3. Continue adding items to new page

**Sources:** [src/ivfflat.h:236-241](), [src/ivfbuild.c:254-314]()

---

## Parallel Build Architecture

IVFFlat supports parallel index builds where multiple worker processes collaborate to scan the heap and sort tuples. The leader process handles k-means clustering, then coordinates workers for the scanning and sorting phases.

### Parallel Build Coordination

```mermaid
graph TB
    Leader["Leader Process"]
    
    subgraph "Leader Activities"
        Sample["Phase 1: Sample Rows<br/>SampleRows"]
        Kmeans["Phase 2: K-means<br/>IvfflatKmeans"]
        ShareCenters["Share Centers<br/>Copy to shared memory"]
        LaunchWorkers["Launch Workers<br/>LaunchParallelWorkers"]
        LeaderScan["Participate as Worker<br/>IvfflatLeaderParticipateAsWorker"]
        WaitWorkers["Wait for Workers<br/>ParallelHeapScan"]
        MergeSort["Merge Sorted Results<br/>tuplesort_performsort"]
        Load["Phase 4: Load Tuples<br/>InsertTuples"]
    end
    
    subgraph "Worker Activities"
        WorkerSetup["Initialize Worker<br/>IvfflatParallelBuildMain"]
        WorkerScan["Scan Heap Partition<br/>table_index_build_scan"]
        WorkerSort["Sort Tuples<br/>tuplesort_performsort"]
        WorkerNotify["Notify Leader<br/>ConditionVariableSignal"]
    end
    
    Leader --> Sample
    Sample --> Kmeans
    Kmeans --> ShareCenters
    ShareCenters --> LaunchWorkers
    LaunchWorkers --> WorkerSetup
    LaunchWorkers --> LeaderScan
    
    WorkerSetup --> WorkerScan
    WorkerScan --> WorkerSort
    WorkerSort --> WorkerNotify
    
    LeaderScan --> WaitWorkers
    WorkerNotify --> WaitWorkers
    WaitWorkers --> MergeSort
    MergeSort --> Load
```

**Sources:** [src/ivfbuild.c:789-927](), [src/ivfbuild.c:680-738]()

### Shared State Structure

```c
typedef struct IvfflatShared
{
    // Immutable state
    Oid         heaprelid;
    Oid         indexrelid;
    bool        isconcurrent;
    int         scantuplesortstates;
    
    // Worker synchronization
    ConditionVariable workersdonecv;
    slock_t     mutex;
    
    // Mutable state (protected by mutex)
    int         nparticipantsdone;
    double      reltuples;
    double      indtuples;
} IvfflatShared;
```

**Shared Memory Segments:**

1. **IvfflatShared**: Coordination state and table scan descriptor
2. **Sharedsort**: Tuplesort shared state for merging results
3. **ivfcenters**: Computed centroid vectors (copied from leader)
4. **Query text**: Debug query string for worker reporting

**Sources:** [src/ivfflat.h:129-151](), [src/ivfbuild.c:823-895]()

### Parallel Heap Scan

Workers use parallel table scan to divide heap blocks among participants:

```c
// Each worker gets its own scan descriptor
scan = table_beginscan_parallel(heap, 
                                  ParallelTableScanFromIvfflatShared(ivfshared));

// Scan allocated blocks
reltuples = table_index_build_scan(heap, index, indexInfo,
                                    true, progress, BuildCallback,
                                    (void *) &buildstate, scan);
```

The `table_beginscan_parallel()` API coordinates block allocation so each worker processes a disjoint set of heap blocks.

**Sources:** [src/ivfbuild.c:620-674]()

### Memory Allocation for Parallel Builds

Each worker and the leader allocate `maintenance_work_mem / scantuplesortstates` for their tuplesort:

```c
sortmem = maintenance_work_mem / ivfleader->nparticipanttuplesorts;
```

Where `nparticipanttuplesorts = nworkers + 1` (leader also participates).

**Sources:** [src/ivfbuild.c:781-784](), [src/ivfbuild.c:958]()

---

## Memory Management

IVFFlat index builds are memory-intensive, particularly during k-means clustering. Several memory contexts and allocation strategies are used to manage memory efficiently.

### Memory Context Hierarchy

```mermaid
graph TB
    Current["CurrentMemoryContext"]
    
    Tmp["tmpCtx<br/>Ivfflat build temporary context<br/>Reset after each tuple"]
    
    Kmeans["kmeansCtx<br/>Ivfflat kmeans temporary context<br/>Deleted after k-means"]
    
    Norm["normCtx<br/>Ivfflat norm temporary context<br/>Reset per centroid normalization"]
    
    Current --> Tmp
    Current --> Kmeans
    Kmeans --> Norm
```

**Context Usage:**

- **tmpCtx**: Created in `InitBuildState()`, reset after each tuple callback to avoid accumulation
- **kmeansCtx**: Created for k-means duration, holds working arrays
- **normCtx**: Created during centroid normalization, reset per centroid

**Sources:** [src/ivfbuild.c:374-376](), [src/ivfkmeans.c:569-582](), [src/ivfkmeans.c:101-120]()

### Large Allocations

Several arrays use `palloc_extended()` with `MCXT_ALLOC_HUGE` to bypass the standard 1GB allocation limit:

```c
// Samples and centers
res->items = palloc_extended(maxlen * itemsize, MCXT_ALLOC_ZERO | MCXT_ALLOC_HUGE);

// K-means bounds arrays
lowerBound = palloc_extended(lowerBoundSize, MCXT_ALLOC_HUGE);
halfcdist = palloc_extended(halfcdistSize, MCXT_ALLOC_HUGE);
```

**Sources:** [src/ivfutils.c:15-29](), [src/ivfkmeans.c:319-322]()

### Maintenance Work Memory

The `maintenance_work_mem` setting controls:

1. **K-means memory limit**: Total k-means memory must fit in `maintenance_work_mem`
2. **Tuplesort memory**: Each tuplesort (leader + workers) gets `maintenance_work_mem / participants`

**Memory Check Example:**

```c
if (totalSize > (Size) maintenance_work_mem * 1024L)
    ereport(ERROR,
            (errcode(ERRCODE_PROGRAM_LIMIT_EXCEEDED),
             errmsg("memory required is %zu MB, maintenance_work_mem is %d MB",
                    totalSize / (1024 * 1024) + 1, maintenance_work_mem / 1024)));
```

**Sources:** [src/ivfkmeans.c:297-303]()

---

## Progress Reporting

PostgreSQL's `pg_stat_progress_create_index` view reports IVFFlat build progress through four phases.

### Progress Tracking Functions

```mermaid
graph LR
    Phase1["Phase 1: Sampling<br/>Not reported"]
    Phase2["Phase 2: K-means<br/>PROGRESS_IVFFLAT_PHASE_KMEANS<br/>No tuple count"]
    Phase3["Phase 3: Assignment<br/>PROGRESS_IVFFLAT_PHASE_ASSIGN<br/>No tuple count"]
    Phase4["Phase 4: Loading<br/>PROGRESS_IVFFLAT_PHASE_LOAD<br/>tuples_done updates"]
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
```

**Progress Updates:**

```c
// Phase 2: K-means
pgstat_progress_update_param(PROGRESS_CREATEIDX_SUBPHASE, PROGRESS_IVFFLAT_PHASE_KMEANS);

// Phase 3: Assignment  
pgstat_progress_update_param(PROGRESS_CREATEIDX_SUBPHASE, PROGRESS_IVFFLAT_PHASE_ASSIGN);

// Phase 4: Loading
pgstat_progress_update_param(PROGRESS_CREATEIDX_SUBPHASE, PROGRESS_IVFFLAT_PHASE_LOAD);
pgstat_progress_update_param(PROGRESS_CREATEIDX_TUPLES_TOTAL, buildstate->indtuples);
// ... during loading ...
pgstat_progress_update_param(PROGRESS_CREATEIDX_TUPLES_DONE, ++inserted);
```

**Querying Progress:**

```sql
SELECT phase, 
       round(100.0 * tuples_done / nullif(tuples_total, 0), 1) AS "%"
FROM pg_stat_progress_create_index;
```

**Note:** The percentage is only populated during the loading phase. K-means and assignment phases show phase name but no percentage.

**Sources:** [src/ivfbuild.c:264-266](), [src/ivfbuild.c:412](), [src/ivfbuild.c:938](), [README.md:405-418]()

---

## Build Entry Point

The complete build flow is orchestrated by the `ivfflatbuild()` access method function:

```mermaid
graph TB
    Entry["ivfflatbuild()"]
    
    InitState["InitBuildState<br/>Setup build structures"]
    
    ComputeCenters["ComputeCenters<br/>Phase 1 + 2: Sample and k-means"]
    
    CreateMeta["CreateMetaPage<br/>Write metapage"]
    
    CreateLists["CreateListPages<br/>Write list pages with centroids"]
    
    AssignTuples["AssignTuples<br/>Phase 3: Scan heap, assign, sort"]
    
    InsertTuples["InsertTuples<br/>Phase 4: Write sorted tuples"]
    
    FreeState["FreeBuildState<br/>Clean up"]
    
    Result["Return IndexBuildResult<br/>heap_tuples, index_tuples"]
    
    Entry --> InitState
    InitState --> ComputeCenters
    ComputeCenters --> CreateMeta
    CreateMeta --> CreateLists
    CreateLists --> AssignTuples
    AssignTuples --> InsertTuples
    InsertTuples --> FreeState
    FreeState --> Result
```

**Return Value:**

```c
IndexBuildResult *result = (IndexBuildResult *) palloc(sizeof(IndexBuildResult));
result->heap_tuples = buildstate.reltuples;
result->index_tuples = buildstate.indtuples;
```

The `heap_tuples` counts all scanned rows, while `index_tuples` counts non-null vectors added to the index.

**Sources:** [src/ivfbuild.c:980-1023]()

---

## Build for Empty Tables

For unlogged tables or when building on empty tables, a simplified build occurs:

1. **No sampling**: `numSamples = 1` set to skip sampling
2. **Random centers**: `RandomCenters()` generates random centroid values
3. **No tuple assignment**: No tuples to scan
4. **Structure only**: Only metapage and list pages created

This allows the index structure to exist even without data, enabling inserts to proceed.

**Sources:** [src/ivfbuild.c:420-422](), [src/ivfkmeans.c:123-149]()

---

