<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page covers advanced technical topics for pgvector including parallel index building with shared memory, VACUUM operations and graph repair, binary quantization for compression, CPU optimization with runtime dispatch, and memory management strategies. For basic index configuration, see [Index Methods](#5). For query optimization techniques, see [Query Optimization](#6).

---

## Parallel Index Building

Parallel index building allows multiple PostgreSQL worker processes to collaborate on constructing HNSW and IVFFlat indexes. This significantly reduces build time for large datasets by distributing heap scanning and graph construction across workers.

### Parallel Build Architecture

```mermaid
graph TB
    subgraph "Leader Process"
        LEADER[Leader Process<br/>hnswbuild / ivfflatbuild]
        LEADER_CTX[HnswLeader struct<br/>coordinates workers]
        WAIT[ParallelHeapScan<br/>wait for workers]
    end
    
    subgraph "Shared Memory Area"
        SHARED[HnswShared struct<br/>hnswshared]
        GRAPH[HnswGraph graphData<br/>lock, head, entryPoint<br/>allocatorLock]
        PARALLEL_SCAN[ParallelTableScanDesc<br/>heap scan coordination]
        AREA[hnswarea<br/>contiguous memory block<br/>relative pointers]
    end
    
    subgraph "Worker Process 1"
        WORKER1[HnswParallelBuildMain]
        WORKER1_STATE[HnswBuildState<br/>private state]
    end
    
    subgraph "Worker Process 2"
        WORKER2[HnswParallelBuildMain]
        WORKER2_STATE[HnswBuildState<br/>private state]
    end
    
    subgraph "Graph Structure"
        ELEMENTS[HnswElement nodes<br/>with LWLock per element]
        NEIGHBORS[HnswNeighborArray<br/>neighbor connections]
        RELPTR[Relative Pointers<br/>offsets from hnswarea]
    end
    
    LEADER --> LEADER_CTX
    LEADER_CTX --> SHARED
    SHARED --> GRAPH
    SHARED --> PARALLEL_SCAN
    GRAPH --> AREA
    
    WORKER1 --> WORKER1_STATE
    WORKER2 --> WORKER2_STATE
    WORKER1_STATE --> SHARED
    WORKER2_STATE --> SHARED
    
    AREA --> ELEMENTS
    ELEMENTS --> NEIGHBORS
    ELEMENTS --> RELPTR
    
    PARALLEL_SCAN --> WORKER1
    PARALLEL_SCAN --> WORKER2
    
    LEADER --> WAIT
    WAIT -.->|workersdonecv| WORKER1
    WAIT -.->|workersdonecv| WORKER2
```

**Sources:** [src/hnswbuild.c:1-836](), [src/hnsw.h:210-240]()

### Shared Memory Layout

The parallel build uses a large contiguous shared memory area to hold the graph during construction. All pointers within the graph are stored as relative pointers (offsets from the base address) to work correctly across different process address spaces.

| Component | Type | Purpose |
|-----------|------|---------|
| `HnswShared` | Fixed struct | Coordination data, heap/index OIDs, worker status |
| `ParallelTableScanDesc` | Scan state | Coordinates heap scanning across workers |
| `hnswarea` | Memory block | Actual graph data with relative pointers |
| `HnswGraph` | Graph metadata | Entry point, memory tracking, locks |

**Key Functions:**
- `_hnswbuild()` [src/hnswbuild.c:836-1033]() - Main build entry point
- `BeginParallelHnswBuild()` [src/hnswbuild.c:1058-1173]() - Setup parallel context
- `HnswParallelBuildMain()` [src/hnswbuild.c:811-873]() - Worker main function
- `InitGraph()` [src/hnswbuild.c:601-618]() - Initialize graph structures

**Sources:** [src/hnswbuild.c:210-240](), [src/hnsw.h:188-245]()

### Relative Pointer System

To support shared memory that maps to different addresses in each worker process, pgvector uses relative pointers stored as offsets:

```mermaid
graph LR
    subgraph "Worker Process 1"
        BASE1["hnswarea base:<br/>0x7f1234000000"]
        PTR1["element->value<br/>offset: 0x1000"]
        ACCESS1["HnswPtrAccess<br/>base + offset"]
    end
    
    subgraph "Worker Process 2"
        BASE2["hnswarea base:<br/>0x7f5678000000"]
        PTR2["element->value<br/>offset: 0x1000"]
        ACCESS2["HnswPtrAccess<br/>base + offset"]
    end
    
    subgraph "Shared Memory"
        DATA["Actual data at<br/>offset 0x1000"]
    end
    
    BASE1 --> ACCESS1
    PTR1 --> ACCESS1
    ACCESS1 --> DATA
    
    BASE2 --> ACCESS2
    PTR2 --> ACCESS2
    ACCESS2 --> DATA
```

**Pointer Macros:**
- `HnswPtrStore(base, hp, value)` - Store pointer as offset [src/hnsw.h:102]()
- `HnswPtrAccess(base, hp)` - Access pointer from offset [src/hnsw.h:101]()
- `HnswPtrIsNull(base, hp)` - Check if pointer is null [src/hnsw.h:103]()

**Sources:** [src/hnsw.h:100-108](), [src/hnswbuild.c:1-36]()

### Element Locking Strategy

Each `HnswElement` in the graph has its own `LWLock` to allow concurrent access during parallel builds. Workers acquire element locks when reading or modifying neighbors or heap TIDs.

**Lock Types:**
- **Element Lock** (`element->lock`) - Protects neighbors and heaptids [src/hnsw.h:153]()
- **Entry Lock** (`graph->entryLock`) - Protects entry point updates [src/hnsw.h:196]()
- **Entry Wait Lock** (`graph->entryWaitLock`) - Serializes entry point updates [src/hnsw.h:197]()
- **Allocator Lock** (`graph->allocatorLock`) - Protects memory allocation [src/hnsw.h:201]()
- **Flush Lock** (`graph->flushLock`) - Coordinates transition to on-disk phase [src/hnsw.h:206]()

**Sources:** [src/hnswbuild.c:429-471](), [src/hnsw.h:138-154]()

### Memory Allocator

The parallel build uses a custom allocator that tracks memory usage and triggers the switch from in-memory to on-disk phase when `maintenance_work_mem` is exceeded.

**Allocator Functions:**
- `HnswMemoryContextAlloc()` [src/hnswbuild.c:633-642]() - Non-parallel builds
- `HnswSharedMemoryAlloc()` [src/hnswbuild.c:647-655]() - Parallel builds

The allocator increments `graph->memoryUsed` and when it reaches `graph->memoryTotal`, the leader process flushes the graph to disk:

```mermaid
graph TB
    INSERT[InsertTuple]
    CHECK{memoryUsed >= memoryTotal?}
    ACQUIRE[Acquire allocatorLock]
    ELEMENT[Allocate HnswElement]
    VALUE[Allocate value data]
    RELEASE[Release allocatorLock]
    FLUSH[FlushPages]
    ONDISK[HnswInsertTupleOnDisk]
    
    INSERT --> ACQUIRE
    ACQUIRE --> CHECK
    CHECK -->|No| ELEMENT
    ELEMENT --> VALUE
    VALUE --> RELEASE
    CHECK -->|Yes| FLUSH
    FLUSH --> ONDISK
```

**Sources:** [src/hnswbuild.c:476-564](), [src/hnswbuild.c:294-307]()

---

## Index Maintenance and VACUUM

pgvector implements custom VACUUM operations for both HNSW and IVFFlat indexes to reclaim space from deleted tuples while maintaining index integrity.

### HNSW Three-Pass Vacuum Algorithm

HNSW uses a sophisticated three-pass algorithm to safely delete elements while repairing the graph structure:

```mermaid
graph TB
    START[hnswbulkdelete]
    
    subgraph "Pass 1: RemoveHeapTids"
        SCAN1[Scan all pages]
        CHECK1{callback returns true?}
        REMOVE1[Remove heap TID]
        MARK1[Mark element for deletion<br/>if no heap TIDs remain]
        HASH1[Add to deleted hash table]
        TRACK1[Track highest non-entry point]
    end
    
    subgraph "Pass 2: RepairGraph"
        WAIT[Wait for in-flight inserts<br/>HNSW_UPDATE_LOCK]
        ENTRY[RepairGraphEntryPoint]
        SCAN2[Scan all pages]
        CHECK2{NeedsUpdated?}
        REPAIR[RepairGraphElement<br/>HnswFindElementNeighbors]
        UPDATE2[HnswUpdateNeighborsOnDisk]
    end
    
    subgraph "Pass 3: MarkDeleted"
        WAIT2[Wait for index scans<br/>HNSW_SCAN_LOCK]
        SCAN3[Scan all pages]
        CHECK3{heaptids empty?}
        OVERWRITE[Overwrite element<br/>etup->deleted = 1]
        CLEAR[Clear neighbor connections]
        VERSION[Increment version]
    end
    
    START --> SCAN1
    SCAN1 --> CHECK1
    CHECK1 -->|Yes| REMOVE1
    REMOVE1 --> MARK1
    MARK1 --> HASH1
    HASH1 --> TRACK1
    CHECK1 -->|No| SCAN1
    
    TRACK1 --> WAIT
    WAIT --> ENTRY
    ENTRY --> SCAN2
    SCAN2 --> CHECK2
    CHECK2 -->|Yes| REPAIR
    REPAIR --> UPDATE2
    UPDATE2 --> SCAN2
    CHECK2 -->|No| SCAN2
    
    SCAN2 --> WAIT2
    WAIT2 --> SCAN3
    SCAN3 --> CHECK3
    CHECK3 -->|Yes| OVERWRITE
    OVERWRITE --> CLEAR
    CLEAR --> VERSION
    VERSION --> SCAN3
    CHECK3 -->|No| SCAN3
```

**Sources:** [src/hnswvacuum.c:621-641]()

### Pass 1: Remove Heap TIDs

The first pass removes deleted heap TIDs from element tuples and builds a hash table of elements that need to be deleted.

**Key Operations:**
- Iterate through all pages starting from `HNSW_HEAD_BLKNO` [src/hnswvacuum.c:51]()
- For each element tuple, call `callback()` on each heap TID [src/hnswvacuum.c:87]()
- Remove heap TIDs where callback returns true [src/hnswvacuum.c:88-91]()
- Add elements with no remaining heap TIDs to `deleted` hash table [src/hnswvacuum.c:116-119]()
- Track the highest level non-entry point element [src/hnswvacuum.c:121-128]()

**Data Structure:**
```c
typedef struct HnswVacuumState {
    Relation index;
    IndexBulkDeleteResult *stats;
    IndexBulkDeleteCallback callback;
    void *callback_state;
    int m;
    int efConstruction;
    HnswSupport support;
    struct tidhash_hash *deleted;  // Hash table of deleted elements
    BufferAccessStrategy bas;
    HnswNeighborTuple ntup;
    HnswElementData highestPoint;  // Highest non-entry point
    MemoryContext tmpCtx;
} HnswVacuumState;
```

**Sources:** [src/hnswvacuum.c:34-140](), [src/hnsw.h:385-408]()

### Pass 2: Repair Graph

The second pass repairs the graph structure by finding new neighbors for elements that have connections to deleted nodes.

**Entry Point Repair:**
1. Acquire `HNSW_UPDATE_LOCK` to prevent concurrent inserts [src/hnswvacuum.c:278]()
2. Check if entry point is deleted [src/hnswvacuum.c:289]()
3. If deleted, replace with highest point [src/hnswvacuum.c:296]()
4. Otherwise, repair entry point with highest point as temporary entry [src/hnswvacuum.c:308-314]()

**Element Repair:**
1. Scan all pages and load elements into memory [src/hnswvacuum.c:360-384]()
2. For each element, check if any neighbors point to deleted elements [src/hnswvacuum.c:145-186]()
3. If repairs needed, call `HnswFindElementNeighbors()` to find new neighbors [src/hnswvacuum.c:215]()
4. Update neighbor tuples on disk [src/hnswvacuum.c:221-236]()
5. Update bidirectional connections with `HnswUpdateNeighborsOnDisk()` [src/hnswvacuum.c:239]()

**Sources:** [src/hnswvacuum.c:189-439]()

### Pass 3: Mark Deleted

The final pass marks elements as deleted after ensuring no in-flight index scans can see them.

**Safety Mechanism:**
- Acquire `HNSW_SCAN_LOCK` in exclusive mode [src/hnswvacuum.c:457]()
- This ensures all index scans started before this point have completed
- Index scans started after this point will not see deleted elements

**Deletion Process:**
1. Use `LockBufferForCleanup()` to ensure no other backends pin the page [src/hnswvacuum.c:478]()
2. Set `etup->deleted = 1` [src/hnswvacuum.c:531]()
3. Zero out element data [src/hnswvacuum.c:532]()
4. Clear all neighbor connections [src/hnswvacuum.c:535-536]()
5. Increment version number to detect stale reads [src/hnswvacuum.c:541-544]()

**Sources:** [src/hnswvacuum.c:444-573]()

### IVFFlat Vacuum

IVFFlat uses a simpler single-pass vacuum since it doesn't maintain a graph structure:

```mermaid
graph TB
    START[ivfflatbulkdelete]
    LISTS[Iterate over list pages]
    ENTRIES[Iterate over entry pages]
    CHECK{callback<br/>returns true?}
    DELETE[Add to deletable array]
    MULTI[PageIndexMultiDelete]
    UPDATE[IvfflatUpdateList<br/>set insertPage]
    
    START --> LISTS
    LISTS --> ENTRIES
    ENTRIES --> CHECK
    CHECK -->|Yes| DELETE
    DELETE --> MULTI
    MULTI --> UPDATE
    CHECK -->|No| ENTRIES
```

**Key Differences:**
- No graph repair needed - entries are independent [src/ivfvacuum.c:88-102]()
- Uses `PageIndexMultiDelete()` to remove tuples [src/ivfvacuum.c:114]()
- Updates list metadata to point to first page with free space [src/ivfvacuum.c:129-133]()

**Sources:** [src/ivfvacuum.c:15-161]()

---

## Binary Quantization

Binary quantization converts floating-point vectors to binary (1-bit) representation, reducing storage by up to 32x while maintaining reasonable recall for some workloads.

### Quantization Process

```mermaid
graph LR
    subgraph "Input"
        VECTOR["vector: [1.5, -2.3, 0.8, -0.5]<br/>4 * 4 bytes = 16 bytes"]
    end
    
    subgraph "binary_quantize Function"
        SIGN["Sign extraction<br/>value >= 0 ? 1 : 0"]
    end
    
    subgraph "Output"
        BIT["bit: 1010<br/>4 bits = 0.5 bytes"]
    end
    
    VECTOR --> SIGN
    SIGN --> BIT
```

The `binary_quantize()` function converts each element to a single bit based on its sign:
- Positive or zero values → 1
- Negative values → 0

**Function Signature:**
```sql
binary_quantize(vector) → bit
binary_quantize(halfvec) → bit
```

**Usage Example from README:**
```sql
-- Create index with binary quantization
CREATE INDEX ON items USING hnsw ((binary_quantize(embedding)::bit(3)) bit_hamming_ops);

-- Query with Hamming distance
SELECT * FROM items 
ORDER BY binary_quantize(embedding)::bit(3) <~> binary_quantize('[1,-2,3]') 
LIMIT 5;
```

**Sources:** [README.md:581-601](), [src/hnsw.h:15-16]()

### Re-ranking Strategy

Binary quantization trades recall for speed. To improve recall, use a two-stage approach:

1. **First Stage:** Query binary index to get candidate set (e.g., LIMIT 20)
2. **Second Stage:** Re-rank candidates using original vectors (LIMIT 5)

```mermaid
graph TB
    QUERY[Query vector<br/>'[1,-2,3]']
    QUANTIZE[binary_quantize]
    BIT_QUERY[Binary query<br/>bit '101']
    
    subgraph "Stage 1: Binary Index Scan"
        INDEX[HNSW binary index]
        HAMMING[Hamming distance<br/><~> operator]
        CANDIDATES[Top 20 candidates]
    end
    
    subgraph "Stage 2: Re-ranking"
        ORIGINAL[Original vectors]
        COSINE[Cosine distance<br/><=> operator]
        FINAL[Top 5 results]
    end
    
    QUERY --> QUANTIZE
    QUANTIZE --> BIT_QUERY
    BIT_QUERY --> INDEX
    INDEX --> HAMMING
    HAMMING --> CANDIDATES
    CANDIDATES --> ORIGINAL
    ORIGINAL --> COSINE
    COSINE --> FINAL
```

**SQL Pattern:**
```sql
SELECT * FROM (
    SELECT * FROM items 
    ORDER BY binary_quantize(embedding)::bit(3) <~> binary_quantize('[1,-2,3]') 
    LIMIT 20
) ORDER BY embedding <=> '[1,-2,3]' LIMIT 5;
```

**Sources:** [README.md:596-601]()

### Storage Comparison

| Type | Dimensions | Storage per Vector | Example |
|------|------------|-------------------|---------|
| `vector(1536)` | 1536 | 6,152 bytes | OpenAI embeddings |
| `halfvec(1536)` | 1536 | 3,080 bytes | 50% reduction |
| `bit(1536)` | 1536 | 200 bytes | 97% reduction |

**Calculation:**
- `vector`: 4 bytes/dimension + 8 bytes overhead = 1536 * 4 + 8 = 6,152 bytes
- `halfvec`: 2 bytes/dimension + 8 bytes overhead = 1536 * 2 + 8 = 3,080 bytes
- `bit`: 1 bit/dimension + 8 bytes overhead = 1536 / 8 + 8 = 200 bytes

**Sources:** [README.md:949-1044]()

---

## CPU Optimization and Dispatching

pgvector uses runtime CPU feature detection and function dispatching to leverage SIMD instructions when available, significantly improving distance calculation performance.

### Runtime Dispatch Architecture

```mermaid
graph TB
    subgraph "Initialization"
        INIT[_PG_init hook]
        DETECT[CheckCpuFeatures]
        CPUID[CPUID instruction<br/>or /proc/cpuinfo]
        FLAGS[Set feature flags<br/>sse2, avx, avx512]
    end
    
    subgraph "Distance Function Selection"
        CALL[l2_distance call]
        DISPATCH{CPU features?}
        AVX512["vector_l2_distance_avx512"]
        AVX["vector_l2_distance_avx"]
        SSE2["vector_l2_distance_sse2"]
        GENERIC["vector_l2_distance_generic"]
    end
    
    subgraph "SIMD Implementation"
        LOAD[Load vectors into<br/>SIMD registers]
        COMPUTE[Parallel computation<br/>4-16 elements at once]
        REDUCE[Horizontal sum]
    end
    
    INIT --> DETECT
    DETECT --> CPUID
    CPUID --> FLAGS
    
    CALL --> DISPATCH
    DISPATCH -->|AVX-512| AVX512
    DISPATCH -->|AVX| AVX
    DISPATCH -->|SSE2| SSE2
    DISPATCH -->|None| GENERIC
    
    AVX512 --> LOAD
    AVX --> LOAD
    SSE2 --> LOAD
    LOAD --> COMPUTE
    COMPUTE --> REDUCE
```

**Feature Detection:**
- On Linux x86-64: CPU feature detection at module load [CHANGELOG.md:54]()
- Features checked: SSE2, AVX, AVX-512
- Falls back to generic implementation if features unavailable

**Sources:** [CHANGELOG.md:54](), [README.md:1112-1119]()

### Compilation Flags

Different optimization strategies for different deployment scenarios:

**Development/Native Build:**
```bash
make
# Uses -march=native for maximum performance
# Compiles code optimized for the build machine's CPU
```

**Portable Build:**
```bash
make OPTFLAGS=""
# Removes CPU-specific optimizations
# Produces portable binary that works on any x86-64 CPU
```

**Docker Build:**
- Uses `OPTFLAGS=""` by default [README.md:1118]()
- Ensures images work across different CPU architectures
- Runtime dispatch provides optimization without build-time CPU detection

**Sources:** [README.md:1111-1119](), [src/hnswbuild.c:1-36]()

### Performance Impact

SIMD optimizations significantly improve distance calculation performance:

| Operation | CPU Features | Relative Performance |
|-----------|--------------|---------------------|
| L2 Distance | Generic | 1.0x baseline |
| L2 Distance | SSE2 | ~2-3x faster |
| L2 Distance | AVX | ~4-5x faster |
| L2 Distance | AVX-512 | ~8-10x faster |

**Impact on Index Operations:**
- **Build Time:** Distance calculations dominate HNSW build time, so SIMD provides significant speedup
- **Query Time:** Each query requires multiple distance calculations during graph traversal
- **Insert Performance:** Similar to queries, inserts benefit from faster distance calculations

**Sources:** [CHANGELOG.md:54]()

---

## Memory Management

pgvector employs several memory management strategies to handle large indexes efficiently while staying within PostgreSQL's memory limits.

### Maintenance Work Memory

The `maintenance_work_mem` parameter controls memory available for index builds:

```mermaid
graph TB
    subgraph "Memory Phases"
        START[Start index build]
        INMEM[In-Memory Phase<br/>Graph in maintenance_work_mem]
        CHECK{Memory<br/>exceeded?}
        NOTICE[Show notice to user]
        FLUSH[FlushPages to disk]
        ONDISK[On-Disk Phase<br/>Insert one-by-one]
    end
    
    subgraph "Memory Tracking"
        GRAPH[HnswGraph]
        TRACK[memoryUsed vs memoryTotal]
        ALLOC[HnswAllocator]
        INCREMENT[Increment on each allocation]
    end
    
    START --> INMEM
    INMEM --> CHECK
    CHECK -->|Yes| NOTICE
    NOTICE --> FLUSH
    FLUSH --> ONDISK
    CHECK -->|No| INMEM
    
    GRAPH --> TRACK
    TRACK --> ALLOC
    ALLOC --> INCREMENT
    INCREMENT --> CHECK
```

**Configuration:**
```sql
-- Set before index build
SET maintenance_work_mem = '8GB';

-- Check current value
SHOW maintenance_work_mem;
```

**Memory Usage Tracking:**
- Non-parallel: `MemoryContextMemAllocated()` [src/hnswbuild.c:639]()
- Parallel: Manual tracking in `graph->memoryUsed` [src/hnswbuild.c:653]()
- Threshold: `graph->memoryTotal` = `maintenance_work_mem * 1024` [src/hnswbuild.c:701]()

**Sources:** [README.md:288-304](), [src/hnswbuild.c:476-537]()

### Memory Context Strategy

pgvector uses multiple memory contexts to organize allocations and enable efficient cleanup:

**Build Phase Contexts:**

| Context | Type | Purpose | Lifespan |
|---------|------|---------|----------|
| `graphCtx` | Generation | Holds entire graph during in-memory phase | Until flush or build end |
| `tmpCtx` | AllocSet | Temporary allocations per tuple | Reset after each tuple |
| `updateCtx` | Generation | Neighbor update operations during insert | Reset after each neighbor update |

**Generation Context:**
- Used for graph and update contexts [src/hnswbuild.c:706-711]()
- Efficient for many small allocations
- Better memory reuse than AllocSet for this workload

**AllocSet Context:**
- Used for temporary context [src/hnswbuild.c:712-714]()
- Frequent resets to prevent memory bloat
- Holds intermediate calculations

**Sources:** [src/hnswbuild.c:706-721](), [src/hnswinsert.c:549-554]()

### TOAST Storage

PostgreSQL's TOAST (The Oversized-Attribute Storage Technique) mechanism handles large vectors:

**Storage Modes:**
- **EXTERNAL** (default): Vectors stored out-of-line, compressed [README.md:73]()
- **PLAIN**: Vectors stored inline, no compression [README.md:918-920]()

**Impact on Query Planning:**
```sql
-- Default behavior (EXTERNAL)
-- Sequential scans may appear slower due to TOAST overhead

-- Force inline storage
ALTER TABLE items ALTER COLUMN embedding SET STORAGE PLAIN;

-- This helps parallel scans by improving cost estimation
SET min_parallel_table_scan_size = 1;
SET parallel_setup_cost = 1;
```

**Planner Consideration:**
- PostgreSQL planner doesn't account for TOAST in cost estimates [README.md:906]()
- This can make serial scans appear cheaper than parallel scans
- Setting storage to PLAIN helps, but uses more space

**Sources:** [README.md:904-920](), [CHANGELOG.md:73]()

### Scan Memory Management

For iterative index scans, memory usage is controlled by configuration parameters:

**HNSW Parameters:**
```sql
-- Maximum tuples to visit (approximate)
SET hnsw.max_scan_tuples = 20000;

-- Memory multiplier for discarded heap
SET hnsw.scan_mem_multiplier = 2;  -- Multiple of work_mem
```

**IVFFlat Parameters:**
```sql
-- Maximum lists to probe
SET ivfflat.max_probes = 100;
```

**Memory Usage:**
- Visited hash table: Stores visited element IDs [src/hnswutils.c:666-674]()
- Discarded heap: Stores candidates not returned in first iteration [src/hnswutils.c:843-844]()
- Size controlled by `work_mem * hnsw.scan_mem_multiplier` [README.md:524-530]()

**Sources:** [README.md:516-540](), [src/hnsw.h:110-114]()

### Buffer Access Strategy

VACUUM operations use a dedicated buffer access strategy to avoid polluting the buffer cache:

```c
BufferAccessStrategy bas = GetAccessStrategy(BAS_BULKREAD);
buf = ReadBufferExtended(index, MAIN_FORKNUM, blkno, RBM_NORMAL, bas);
```

**Purpose:**
- Prevents VACUUM from evicting useful pages from shared buffers
- Uses ring buffer strategy to limit cache impact
- Essential for large indexes where VACUUM would otherwise flush entire buffer cache

**Sources:** [src/hnswvacuum.c:40](), [src/hnswvacuum.c:591](), [src/ivfvacuum.c:21]()

---

