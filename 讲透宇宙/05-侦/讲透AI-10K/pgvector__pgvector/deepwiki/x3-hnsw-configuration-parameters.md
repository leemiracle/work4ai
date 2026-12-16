<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page HNSW Configuration Parameters · fetched 2026-11-19 -->

# HNSW Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This document provides a complete reference for all configuration parameters that control the behavior of HNSW (Hierarchical Navigable Small World) indexes in pgvector. It covers both build-time parameters that are fixed when the index is created and runtime parameters that can be adjusted per-session to tune query performance.

For information about the HNSW algorithm and index structure, see [HNSW Overview and Structure](#5.1.1). For details on the build process, see [Building HNSW Indexes](#5.1.2). For query execution details, see [Querying HNSW Indexes](#5.1.3).

## Parameter Categories

HNSW parameters fall into three categories:

1. **Build-time parameters**: Set during `CREATE INDEX` and cannot be changed afterward
2. **Runtime query parameters**: Set per-session using `SET` commands to tune query behavior
3. **Memory parameters**: PostgreSQL settings that affect index build and query performance

```mermaid
graph TB
    subgraph "Build-Time Parameters"
        M["m<br/>(max connections per layer)"]
        EF_CONST["ef_construction<br/>(build quality)"]
    end
    
    subgraph "Runtime Query Parameters"
        EF_SEARCH["hnsw.ef_search<br/>(search quality)"]
        ITER_SCAN["hnsw.iterative_scan<br/>(scan mode)"]
        MAX_TUPLES["hnsw.max_scan_tuples<br/>(scan limit)"]
        MEM_MULT["hnsw.scan_mem_multiplier<br/>(memory limit)"]
    end
    
    subgraph "Memory Parameters"
        MWM["maintenance_work_mem<br/>(build memory)"]
        WM["work_mem<br/>(query memory)"]
    end
    
    M --> BUILD[Index Build Process]
    EF_CONST --> BUILD
    MWM --> BUILD
    
    BUILD --> INDEX[HNSW Index<br/>Multilayer Graph]
    
    INDEX --> QUERY[Query Execution]
    
    EF_SEARCH --> QUERY
    ITER_SCAN --> QUERY
    MAX_TUPLES --> QUERY
    MEM_MULT --> QUERY
    WM --> QUERY
    
    QUERY --> RESULTS[Query Results]
```

**Diagram: HNSW Parameter Flow and Impact**

Sources: [README.md:255-315](), [test/sql/hnsw_vector.sql:90-117]()

## Build-Time Parameters

Build-time parameters are specified using the `WITH` clause during `CREATE INDEX` and determine the structure and quality of the resulting HNSW graph. These parameters cannot be changed after index creation.

### m (Max Connections Per Layer)

**Parameter**: `m`  
**Type**: Build-time integer option  
**Default**: 16  
**Valid Range**: 2 to 100  
**Effect**: Controls the maximum number of bidirectional connections each vector has in each layer of the HNSW graph

#### Usage

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) WITH (m = 16);
```

#### Description

The `m` parameter determines the maximum degree (number of connections) of nodes in the HNSW graph. This is one of the most important parameters affecting both index quality and size.

**Impact on Index Characteristics**:

| Aspect | Lower m (e.g., 8) | Higher m (e.g., 32) |
|--------|-------------------|---------------------|
| Index Size | Smaller | Larger |
| Build Time | Faster | Slower |
| Query Recall | Lower | Higher |
| Query Speed | Faster | Slower |

**Tradeoff Analysis**: A higher `m` creates a more densely connected graph with more paths between nodes, improving recall at the cost of more memory and slower queries. The default of 16 provides a good balance for most use cases.

Sources: [README.md:259-264](), [test/expected/hnsw_vector.out:150-155]()

### ef_construction (Build Quality)

**Parameter**: `ef_construction`  
**Type**: Build-time integer option  
**Default**: 64  
**Valid Range**: 4 to 1000  
**Constraint**: Must be ≥ 2 × m  
**Effect**: Controls the size of the dynamic candidate list during graph construction

#### Usage

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) WITH (ef_construction = 64);
```

#### Description

The `ef_construction` parameter determines how thoroughly the algorithm searches for the best connections when inserting a new vector into the graph during index build. It represents the size of the dynamic candidate list maintained during construction.

**Impact on Index Build**:

| Aspect | Lower ef_construction (e.g., 32) | Higher ef_construction (e.g., 200) |
|--------|-----------------------------------|-------------------------------------|
| Build Time | Faster | Slower |
| Insert Speed | Faster | Slower |
| Graph Quality | Lower | Higher |
| Final Recall | Lower | Higher |

**Validation Rule**: The system enforces `ef_construction >= 2 * m` to ensure sufficient candidates are considered during construction relative to the number of connections being made.

```sql
-- This will fail validation
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 16, ef_construction = 31);
-- ERROR: ef_construction must be greater than or equal to 2 * m
```

Sources: [README.md:259-266](), [test/expected/hnsw_vector.out:156-163]()

### Build Parameter Validation

```mermaid
graph LR
    subgraph "Parameter Validation Flow"
        INPUT_M["User specifies m"]
        INPUT_EF["User specifies ef_construction"]
        
        CHECK_M_RANGE{"m in [2, 100]?"}
        CHECK_EF_RANGE{"ef_construction<br/>in [4, 1000]?"}
        CHECK_RELATION{"ef_construction<br/>>= 2 * m?"}
        
        ERROR_M["Error: m out of bounds"]
        ERROR_EF["Error: ef_construction<br/>out of bounds"]
        ERROR_REL["Error: ef_construction must<br/>be >= 2 * m"]
        SUCCESS["Index creation proceeds"]
    end
    
    INPUT_M --> CHECK_M_RANGE
    CHECK_M_RANGE -->|No| ERROR_M
    CHECK_M_RANGE -->|Yes| INPUT_EF
    
    INPUT_EF --> CHECK_EF_RANGE
    CHECK_EF_RANGE -->|No| ERROR_EF
    CHECK_EF_RANGE -->|Yes| CHECK_RELATION
    
    CHECK_RELATION -->|No| ERROR_REL
    CHECK_RELATION -->|Yes| SUCCESS
```

**Diagram: Build Parameter Validation Rules**

Sources: [test/expected/hnsw_vector.out:150-163]()

## Runtime Query Parameters

Runtime parameters can be set per-session using PostgreSQL's `SET` command. They control query execution behavior and can be adjusted to balance speed versus recall for different queries.

### hnsw.ef_search (Search Quality)

**Parameter**: `hnsw.ef_search`  
**Type**: Session-level GUC (Grand Unified Configuration) parameter  
**Default**: 40  
**Valid Range**: 1 to 1000  
**Effect**: Controls the size of the dynamic candidate list during search

#### Usage

```sql
-- Set for the entire session
SET hnsw.ef_search = 100;

-- Set for a single query using SET LOCAL in a transaction
BEGIN;
SET LOCAL hnsw.ef_search = 100;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;

-- Check current value
SHOW hnsw.ef_search;
```

#### Description

The `hnsw.ef_search` parameter is the primary tuning knob for the speed-recall tradeoff in HNSW queries. It determines how many candidates the search algorithm considers at each layer before selecting the top-k results.

**Performance Characteristics**:

| ef_search | Typical Recall | Relative Speed | Use Case |
|-----------|----------------|----------------|----------|
| 10 | ~85% | Very Fast | Low-precision applications |
| 40 (default) | ~95% | Fast | General purpose |
| 100 | ~98% | Medium | High-precision needs |
| 200+ | ~99%+ | Slow | Near-exact search |

**Important Notes**:
- Results are limited by `ef_search` even without filters
- With filtering, actual results may be fewer than `LIMIT` if `ef_search` is too low
- Use [iterative scanning](#hnsw.iterative_scan) to automatically expand search when needed

Sources: [README.md:268-285](), [test/expected/hnsw_vector.out:164-173]()

### hnsw.iterative_scan (Iterative Scanning Mode)

**Parameter**: `hnsw.iterative_scan`  
**Type**: Session-level GUC (enum) parameter  
**Default**: `off`  
**Valid Values**: `off`, `strict_order`, `relaxed_order`  
**Added**: Version 0.8.0  
**Effect**: Enables automatic search expansion when queries return too few results

#### Usage

```sql
-- Enable strict ordering (exact distance order)
SET hnsw.iterative_scan = strict_order;

-- Enable relaxed ordering (better recall, approximate order)
SET hnsw.iterative_scan = relaxed_order;

-- Disable iterative scanning
SET hnsw.iterative_scan = off;

-- Check current value
SHOW hnsw.iterative_scan;
```

#### Description

Iterative scanning automatically expands the search space when filtering reduces results below the requested `LIMIT`. This is crucial for queries with `WHERE` clauses that filter out many candidates.

**Mode Comparison**:

| Mode | Ordering Guarantee | Recall | Performance | Use Case |
|------|-------------------|--------|-------------|----------|
| `off` | N/A | May return fewer than LIMIT | Fastest | No filtering or filtering matches many rows |
| `strict_order` | Exact distance order | High | Slower | Require exact ordering, filtering present |
| `relaxed_order` | Approximate order | Highest | Medium | Filtering present, can re-rank results |

**Behavior Details**:

- **off**: Single-pass scan. May return fewer results than `LIMIT` if filtering is aggressive
- **strict_order**: Iteratively expands search until `LIMIT` results found or `max_scan_tuples` reached. Maintains exact distance ordering
- **relaxed_order**: Iteratively expands with discarded candidates heap. Better recall but approximate ordering

**Re-ranking Pattern** (for relaxed_order):

```sql
-- Get candidates with relaxed ordering, then re-rank
WITH relaxed_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    WHERE category_id = 123 
    ORDER BY distance 
    LIMIT 5
) 
SELECT * FROM relaxed_results ORDER BY distance + 0;
```

Sources: [README.md:452-508](), [test/expected/hnsw_vector.out:174-182](), [CHANGELOG.md:11-18]()

### hnsw.max_scan_tuples (Scan Tuple Limit)

**Parameter**: `hnsw.max_scan_tuples`  
**Type**: Session-level GUC (integer) parameter  
**Default**: 20000  
**Valid Range**: 1 to 2147483647 (INT_MAX)  
**Effect**: Limits the maximum number of tuples visited during iterative scans

#### Usage

```sql
-- Increase scan limit for better recall
SET hnsw.max_scan_tuples = 50000;

-- Check current value
SHOW hnsw.max_scan_tuples;
```

#### Description

When iterative scanning is enabled, `hnsw.max_scan_tuples` prevents unbounded index scanning by limiting how many tuples the algorithm will visit. This is an approximate limit and does not affect the initial scan.

**Important Notes**:
- Only applies when `hnsw.iterative_scan` is enabled (not `off`)
- The count is approximate due to implementation details
- Does not limit the initial scan performed with `ef_search`
- If recall is still low after increasing this, try increasing `hnsw.scan_mem_multiplier` instead

**Typical Settings**:

| Dataset Size | Recommended max_scan_tuples | Reasoning |
|--------------|---------------------------|-----------|
| < 100K rows | 20000 (default) | Sufficient for most filtering |
| 100K - 1M rows | 50000 | More aggressive filtering |
| > 1M rows | 100000+ | Heavy filtering scenarios |

Sources: [README.md:516-530](), [test/expected/hnsw_vector.out:183-190]()

### hnsw.scan_mem_multiplier (Memory Multiplier)

**Parameter**: `hnsw.scan_mem_multiplier`  
**Type**: Session-level GUC (integer) parameter  
**Default**: 1  
**Valid Range**: 1 to 1000  
**Effect**: Controls memory available for iterative scans as a multiple of `work_mem`

#### Usage

```sql
-- Allow more memory for iterative scans
SET hnsw.scan_mem_multiplier = 2;

-- Check current value
SHOW hnsw.scan_mem_multiplier;
```

#### Description

During iterative scanning, the algorithm maintains a heap of discarded candidates for potential re-examination. The `scan_mem_multiplier` parameter determines the total memory budget for this heap as a multiple of the `work_mem` PostgreSQL setting.

**Memory Calculation**:
```
Total scan memory = work_mem × hnsw.scan_mem_multiplier
```

**When to Increase**:
- Increasing `hnsw.max_scan_tuples` doesn't improve recall
- Working with high-dimensional vectors (more memory needed per tuple)
- Complex filtering that discards many candidates

**Example Configuration**:
```sql
-- If work_mem = 4MB and scan_mem_multiplier = 2
-- Total memory for iterative scan = 8MB
SET work_mem = '4MB';
SET hnsw.scan_mem_multiplier = 2;
```

Sources: [README.md:524-530](), [test/expected/hnsw_vector.out:191-200]()

## Memory Configuration

### maintenance_work_mem (Build Memory)

**Parameter**: `maintenance_work_mem`  
**Type**: PostgreSQL server configuration parameter  
**Scope**: Global, session, or transaction level  
**Default**: Varies by PostgreSQL installation (typically 64MB)  
**Effect**: Controls memory available for index build operations

#### Usage

```sql
-- Set for the session before building index
SET maintenance_work_mem = '8GB';
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- Or set at transaction level
BEGIN;
SET LOCAL maintenance_work_mem = '8GB';
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);
COMMIT;
```

#### Description

HNSW index builds are significantly faster when the entire graph fits into `maintenance_work_mem`. When the graph exceeds this limit, the build switches from in-memory to on-disk construction, which is substantially slower.

**Build Performance Impact**:

```mermaid
graph TB
    START["Start Index Build"]
    PHASE1["Phase 1: In-Memory Build<br/>(maintenance_work_mem)"]
    CHECK{"Graph size <<br/>maintenance_work_mem?"}
    CONTINUE_MEM["Continue in-memory<br/>(Fast)"]
    SWITCH["Switch to Phase 2:<br/>On-Disk Build<br/>(Slow)"]
    NOTICE["NOTICE: hnsw graph no<br/>longer fits into maintenance_work_mem<br/>after N tuples"]
    
    START --> PHASE1
    PHASE1 --> CHECK
    CHECK -->|Yes| CONTINUE_MEM
    CHECK -->|No| SWITCH
    SWITCH --> NOTICE
    CONTINUE_MEM --> CHECK
```

**Diagram: HNSW Build Memory Phases**

**Notice Message**:
```
NOTICE:  hnsw graph no longer fits into maintenance_work_mem after 100000 tuples
DETAIL:  Building will take significantly more time.
HINT:  Increase maintenance_work_mem to speed up builds.
```

**Sizing Guidelines**:

For a rough estimate of memory needed:
```
Graph memory ≈ rows × (dimensions × 4 + 8) × (m/2 + 1)
```

Where:
- `rows`: Number of vectors
- `dimensions`: Vector dimensionality
- `m`: The `m` parameter from index creation
- Factor `(m/2 + 1)`: Average number of connections across layers

**Example Calculations**:

| Rows | Dimensions | m | Estimated Memory | Recommended maintenance_work_mem |
|------|------------|---|------------------|----------------------------------|
| 100K | 384 | 16 | ~1.5 GB | 2 GB |
| 1M | 768 | 16 | ~16 GB | 20 GB |
| 10M | 1536 | 16 | ~320 GB | Not feasible (use on-disk) |

**Important Warnings**:
- Do not set `maintenance_work_mem` so high that it exhausts server memory
- Leave headroom for parallel workers (each uses `maintenance_work_mem`)
- Consider total memory = `maintenance_work_mem × (max_parallel_maintenance_workers + 1)`

Sources: [README.md:287-315]()

## Parameter Validation Rules

```mermaid
graph TB
    subgraph "Build Parameters"
        M_INPUT["m parameter"]
        EF_INPUT["ef_construction parameter"]
    end
    
    subgraph "Validation Rules"
        M_RANGE["2 <= m <= 100"]
        EF_RANGE["4 <= ef_construction <= 1000"]
        RELATION["ef_construction >= 2 * m"]
    end
    
    subgraph "Runtime Parameters"
        EF_SEARCH_INPUT["hnsw.ef_search"]
        ITER_INPUT["hnsw.iterative_scan"]
        TUPLES_INPUT["hnsw.max_scan_tuples"]
        MEM_INPUT["hnsw.scan_mem_multiplier"]
    end
    
    subgraph "Runtime Validation"
        EF_SEARCH_RANGE["1 <= ef_search <= 1000"]
        ITER_ENUM["Must be: off, strict_order,<br/>or relaxed_order"]
        TUPLES_RANGE["1 <= max_scan_tuples <= INT_MAX"]
        MEM_RANGE["1 <= scan_mem_multiplier <= 1000"]
    end
    
    M_INPUT --> M_RANGE
    EF_INPUT --> EF_RANGE
    M_INPUT --> RELATION
    EF_INPUT --> RELATION
    
    EF_SEARCH_INPUT --> EF_SEARCH_RANGE
    ITER_INPUT --> ITER_ENUM
    TUPLES_INPUT --> TUPLES_RANGE
    MEM_INPUT --> MEM_RANGE
```

**Diagram: Complete Parameter Validation Map**

### Validation Error Examples

**Build-Time Errors**:

```sql
-- m too low
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (m = 1);
-- ERROR: value 1 out of bounds for option "m"
-- DETAIL: Valid values are between "2" and "100".

-- m too high
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (m = 101);
-- ERROR: value 101 out of bounds for option "m"

-- ef_construction too low
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (ef_construction = 3);
-- ERROR: value 3 out of bounds for option "ef_construction"
-- DETAIL: Valid values are between "4" and "1000".

-- Violates relation constraint
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (m = 16, ef_construction = 31);
-- ERROR: ef_construction must be greater than or equal to 2 * m
```

**Runtime Errors**:

```sql
-- ef_search out of range
SET hnsw.ef_search = 0;
-- ERROR: 0 is outside the valid range for parameter "hnsw.ef_search" (1 .. 1000)

SET hnsw.ef_search = 1001;
-- ERROR: 1001 is outside the valid range for parameter "hnsw.ef_search" (1 .. 1000)

-- Invalid iterative_scan value
SET hnsw.iterative_scan = on;
-- ERROR: invalid value for parameter "hnsw.iterative_scan": "on"
-- HINT: Available values: off, relaxed_order, strict_order.

-- max_scan_tuples out of range
SET hnsw.max_scan_tuples = 0;
-- ERROR: 0 is outside the valid range for parameter "hnsw.max_scan_tuples" (1 .. 2147483647)

-- scan_mem_multiplier out of range
SET hnsw.scan_mem_multiplier = 0;
-- ERROR: 0 is outside the valid range for parameter "hnsw.scan_mem_multiplier" (1 .. 1000)
```

Sources: [test/expected/hnsw_vector.out:148-201](), [test/sql/hnsw_vector.sql:90-117]()

## Parameter Interaction and Best Practices

### Build vs. Query Parameter Relationship

```mermaid
graph LR
    subgraph "Index Creation"
        M_PARAM["m = 16"]
        EF_CONST["ef_construction = 64"]
    end
    
    subgraph "Index Structure"
        CONNECTIONS["Max connections<br/>per layer: 16"]
        QUALITY["Graph quality:<br/>determined by ef_construction"]
    end
    
    subgraph "Query Time"
        EF_SEARCH["hnsw.ef_search = 40"]
        ITER["hnsw.iterative_scan"]
    end
    
    subgraph "Query Results"
        RECALL["Recall Quality"]
        SPEED["Query Speed"]
    end
    
    M_PARAM --> CONNECTIONS
    EF_CONST --> QUALITY
    
    CONNECTIONS --> EF_SEARCH
    QUALITY --> RECALL
    
    EF_SEARCH --> RECALL
    EF_SEARCH --> SPEED
    ITER --> RECALL
```

**Diagram: Parameter Flow from Build to Query**

### Recommended Parameter Combinations

**Small Dataset (< 100K vectors)**:
```sql
-- Build: Fast build, good quality
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 16, ef_construction = 64);

-- Query: Default settings usually sufficient
SET hnsw.ef_search = 40;
SET hnsw.iterative_scan = strict_order;  -- If filtering is present
```

**Medium Dataset (100K - 1M vectors)**:
```sql
-- Build: Balanced for quality and build time
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 16, ef_construction = 128);

-- Query: Increase for better recall
SET hnsw.ef_search = 100;
SET hnsw.iterative_scan = relaxed_order;  -- If filtering is present
SET hnsw.max_scan_tuples = 50000;
```

**Large Dataset (> 1M vectors)**:
```sql
-- Build: Higher parameters for maintaining quality
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 24, ef_construction = 200);

-- Query: Aggressive settings for recall
SET hnsw.ef_search = 200;
SET hnsw.iterative_scan = relaxed_order;
SET hnsw.max_scan_tuples = 100000;
SET hnsw.scan_mem_multiplier = 2;
```

**High-Dimensional Vectors (> 1000 dimensions)**:
```sql
-- Build: Higher m for more connections
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 32, ef_construction = 256);

-- Query: Higher memory budget
SET hnsw.ef_search = 150;
SET hnsw.scan_mem_multiplier = 4;
```

### Tuning Workflow

```mermaid
graph TB
    START["Query performance issue"]
    CHECK_RECALL{"Low recall?"}
    CHECK_SPEED{"Too slow?"}
    
    INCREASE_EF["Increase hnsw.ef_search"]
    ENABLE_ITER["Enable iterative_scan"]
    INCREASE_TUPLES["Increase max_scan_tuples"]
    INCREASE_MEM["Increase scan_mem_multiplier"]
    
    DECREASE_EF["Decrease hnsw.ef_search"]
    REBUILD{"Can rebuild index?"}
    LOWER_M["Rebuild with lower m"]
    OPTIMIZE_FILTER["Optimize filter with<br/>B-tree index or partitioning"]
    
    START --> CHECK_RECALL
    CHECK_RECALL -->|Yes| INCREASE_EF
    INCREASE_EF --> ENABLE_ITER
    ENABLE_ITER --> INCREASE_TUPLES
    INCREASE_TUPLES --> INCREASE_MEM
    
    CHECK_RECALL -->|No| CHECK_SPEED
    CHECK_SPEED -->|Yes| DECREASE_EF
    DECREASE_EF --> REBUILD
    REBUILD -->|Yes| LOWER_M
    REBUILD -->|No| OPTIMIZE_FILTER
```

**Diagram: Parameter Tuning Decision Tree**

Sources: [README.md:255-315](), [README.md:420-540]()

## Summary Table

### Complete Parameter Reference

| Parameter | Type | Default | Range/Values | Effect | Can Change After Build? |
|-----------|------|---------|--------------|--------|-------------------------|
| `m` | Build option | 16 | 2-100 | Max connections per layer | No |
| `ef_construction` | Build option | 64 | 4-1000 (≥2×m) | Build search quality | No |
| `hnsw.ef_search` | GUC | 40 | 1-1000 | Query search quality | Yes (per session) |
| `hnsw.iterative_scan` | GUC | off | off, strict_order, relaxed_order | Automatic search expansion | Yes (per session) |
| `hnsw.max_scan_tuples` | GUC | 20000 | 1-2147483647 | Iterative scan limit | Yes (per session) |
| `hnsw.scan_mem_multiplier` | GUC | 1 | 1-1000 | Iterative scan memory | Yes (per session) |
| `maintenance_work_mem` | PG config | 64MB | System-dependent | Index build memory | Yes (per session) |

Sources: [README.md:255-315](), [test/expected/hnsw_vector.out:148-201]()

---

