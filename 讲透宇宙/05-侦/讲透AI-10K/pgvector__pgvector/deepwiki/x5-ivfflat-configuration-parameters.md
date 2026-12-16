<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page IVFFlat Configuration Parameters · fetched 2026-11-19 -->

# IVFFlat Configuration Parameters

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



This page provides a complete reference for all IVFFlat index configuration parameters. These parameters control both index build behavior and query-time performance characteristics.

For information about the IVFFlat algorithm and data structures, see [IVFFlat Overview and Structure](#5.2.1). For details on the build process, see [Building IVFFlat Indexes](#5.2.2). For query execution details, see [Querying IVFFlat Indexes](#5.2.3).

## Parameter Categories

IVFFlat parameters are divided into two categories:

1. **Build-time parameters** - specified during `CREATE INDEX` and cannot be changed after index creation
2. **Runtime parameters** - session-level GUC (Grand Unified Configuration) variables that can be modified at query time

## Build-Time Parameters

Build-time parameters are specified using the `WITH` clause during index creation and determine the index structure permanently.

### lists Parameter

The `lists` parameter specifies the number of inverted lists (centroids) created during k-means clustering. This is the most critical parameter affecting IVFFlat index performance.

**Syntax:**
```sql
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);
```

**Constraints:**

| Constraint | Value |
|------------|-------|
| Minimum | 1 |
| Maximum | 32768 |
| Default | None (must be specified) |

**Selection Guidelines:**

The optimal `lists` value depends on table size:

| Table Size | Recommended Formula | Example |
|------------|-------------------|---------|
| Up to 1M rows | `rows / 1000` | 100,000 rows → 100 lists |
| Over 1M rows | `sqrt(rows)` | 1,000,000 rows → 1,000 lists |
| Minimum data | At least 1 list | Always valid |

**Impact on Performance:**

```mermaid
graph LR
    subgraph "Trade-offs"
        FEWER["Fewer Lists<br/>(e.g., lists=10)"]
        MORE["More Lists<br/>(e.g., lists=1000)"]
    end
    
    subgraph "Consequences"
        RECALL_HIGH["Higher Recall<br/>Larger lists to scan"]
        RECALL_LOW["Lower Recall<br/>Smaller lists to scan"]
        SPEED_SLOW["Slower Queries<br/>More vectors per list"]
        SPEED_FAST["Faster Queries<br/>Fewer vectors per list"]
        BUILD_FAST["Faster Build<br/>Less k-means work"]
        BUILD_SLOW["Slower Build<br/>More k-means work"]
    end
    
    FEWER --> RECALL_HIGH
    FEWER --> SPEED_SLOW
    FEWER --> BUILD_FAST
    
    MORE --> RECALL_LOW
    MORE --> SPEED_FAST
    MORE --> BUILD_SLOW
```

**Validation:**

[test/sql/ivfflat_vector.sql:82-83]() demonstrates parameter validation:

```sql
CREATE INDEX ON t USING ivfflat (val vector_l2_ops) WITH (lists = 0);      -- ERROR
CREATE INDEX ON t USING ivfflat (val vector_l2_ops) WITH (lists = 32769);  -- ERROR
```

Sources: [README.md:330-346](), [test/sql/ivfflat_vector.sql:82-83](), [test/expected/ivfflat_vector.out:140-145]()

## Runtime Parameters

Runtime parameters are PostgreSQL GUC variables that control query behavior. They can be set at various scopes.

### ivfflat.probes

Controls the number of inverted lists to probe during a query. This is the primary query-time tuning parameter.

**Configuration:**

| Property | Value |
|----------|-------|
| Parameter Name | `ivfflat.probes` |
| Type | Integer |
| Scope | Session, Transaction, or Query |
| Minimum | 1 |
| Maximum | 32768 |
| Default | 1 |

**Usage Examples:**

```sql
-- Session-level setting
SET ivfflat.probes = 10;

-- Transaction-level setting
BEGIN;
SET LOCAL ivfflat.probes = 10;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;

-- Check current value
SHOW ivfflat.probes;
```

**Performance Characteristics:**

```mermaid
graph TB
    PROBES["ivfflat.probes Value"]
    
    subgraph "Effects"
        RECALL["Recall Quality"]
        SPEED["Query Speed"]
        SCANNED["Vectors Scanned"]
    end
    
    PROBES -->|"Increase"| RECALL
    PROBES -->|"Increase"| SCANNED
    SCANNED -->|"More vectors"| SPEED
    
    RECALL -.->|"Higher probes = Better recall"| HIGH_RECALL["Approaches Exact Search"]
    SPEED -.->|"More probes = Slower"| SLOW_QUERY["More Lists to Scan"]
```

**Recommended Values:**

| Scenario | Recommended Value | Rationale |
|----------|------------------|-----------|
| Development/Testing | `probes = sqrt(lists)` | Good balance |
| High recall required | `probes = lists / 2` or higher | More comprehensive search |
| Low latency required | `probes = 1` to `10` | Minimal overhead |
| Exact search | `probes = lists` | All lists scanned (planner may choose seq scan) |

**Important Note:** Setting `probes` equal to `lists` effectively performs exact search, at which point PostgreSQL's planner will likely choose a sequential scan instead of using the index.

Sources: [README.md:374-391](), [test/sql/ivfflat_vector.sql:85-88](), [test/expected/ivfflat_vector.out:146-155]()

### ivfflat.iterative_scan

Enables automatic expansion of search space when filtering conditions reduce result counts below the query's `LIMIT`.

**Configuration:**

| Property | Value |
|----------|-------|
| Parameter Name | `ivfflat.iterative_scan` |
| Type | Enum |
| Scope | Session, Transaction, or Query |
| Valid Values | `off`, `relaxed_order` |
| Default | `off` |

**Mode Descriptions:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `off` | No iterative scanning | Default behavior, fixed search scope |
| `relaxed_order` | Expands search by probing additional lists | Queries with WHERE filters |

**Usage Example:**

```sql
-- Enable iterative scanning
SET ivfflat.iterative_scan = relaxed_order;

-- Query with filter that may reduce results
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;

-- Disable for specific query
BEGIN;
SET LOCAL ivfflat.iterative_scan = off;
SELECT ...
COMMIT;
```

**Iterative Scan Behavior:**

```mermaid
graph TB
    START["Query Execution Starts"]
    PROBE["Probe ivfflat.probes Lists"]
    FILTER["Apply WHERE Filters"]
    CHECK{"Results >= LIMIT?"}
    DONE["Return Results"]
    EXPAND["Probe More Lists"]
    LIMIT_CHECK{"Reached max_probes?"}
    
    START --> PROBE
    PROBE --> FILTER
    FILTER --> CHECK
    CHECK -->|"Yes"| DONE
    CHECK -->|"No (iterative_scan=relaxed_order)"| LIMIT_CHECK
    LIMIT_CHECK -->|"No"| EXPAND
    LIMIT_CHECK -->|"Yes"| DONE
    EXPAND --> FILTER
```

**Relaxed Order Caveat:**

With `relaxed_order`, results may be slightly out of order by distance. To restore strict ordering, use a materialized CTE:

```sql
WITH relaxed_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    WHERE category_id = 123 
    ORDER BY distance 
    LIMIT 5
) SELECT * FROM relaxed_results ORDER BY distance + 0;
```

Note: The `+ 0` is required for PostgreSQL 17+ to prevent the optimizer from removing the outer sort.

Sources: [README.md:470-509](), [test/sql/ivfflat_vector.sql:89-60](), [test/expected/ivfflat_vector.out:85-124]()

### ivfflat.max_probes

Limits the maximum number of lists that can be probed during iterative scanning, preventing excessive index scanning.

**Configuration:**

| Property | Value |
|----------|-------|
| Parameter Name | `ivfflat.max_probes` |
| Type | Integer |
| Scope | Session, Transaction, or Query |
| Minimum | 1 |
| Maximum | 32768 |
| Default | 32768 (effectively unlimited) |

**Usage:**

```sql
-- Limit iterative expansion
SET ivfflat.max_probes = 100;

-- With iterative scanning
SET ivfflat.iterative_scan = relaxed_order;
SET ivfflat.probes = 10;
SET ivfflat.max_probes = 50;  -- Will probe at most 50 lists total
```

**Parameter Interaction:**

```mermaid
graph LR
    subgraph "Initial Scan"
        PROBES["ivfflat.probes<br/>(e.g., 10)"]
    end
    
    subgraph "Iterative Expansion"
        ITERATIVE["ivfflat.iterative_scan<br/>=relaxed_order"]
        MAX["ivfflat.max_probes<br/>(e.g., 50)"]
    end
    
    subgraph "Behavior"
        START["Start: Probe 10 lists"]
        EXPAND["Expand if needed"]
        STOP["Stop at 50 lists"]
    end
    
    PROBES --> START
    ITERATIVE --> EXPAND
    MAX --> STOP
    START --> EXPAND
    EXPAND --> STOP
```

**Important Note:** If `max_probes` is set lower than `probes`, the value of `probes` will be used as the effective minimum.

Sources: [README.md:532-540](), [test/sql/ivfflat_vector.sql:94-97](), [test/expected/ivfflat_vector.out:165-174]()

## Parameter Flow in IVFFlat Operations

This diagram maps configuration parameters to their implementation in the codebase:

```mermaid
graph TB
    subgraph "Index Creation (ivfbuild.c)"
        BUILD_START["BuildIndex Routine"]
        LISTS_PARAM["lists Parameter"]
        KMEANS["ComputeCenters<br/>K-means Clustering"]
        METAPAGE["Store in Metapage"]
    end
    
    subgraph "Query Execution (ivfscan.c)"
        QUERY_START["BeginScan Routine"]
        PROBES_GUC["ivfflat.probes GUC"]
        ITERATIVE_GUC["ivfflat.iterative_scan GUC"]
        MAX_PROBES_GUC["ivfflat.max_probes GUC"]
        
        GET_LISTS["GetScanLists<br/>Find closest lists"]
        GET_ITEMS["GetScanItems<br/>Scan vectors in lists"]
        EXPAND["ExpandScan<br/>Probe more lists"]
    end
    
    subgraph "Metapage Structure"
        META_LISTS["lists count<br/>(immutable)"]
        META_DIMS["dimensions<br/>(immutable)"]
    end
    
    BUILD_START --> LISTS_PARAM
    LISTS_PARAM --> KMEANS
    KMEANS --> META_LISTS
    META_LISTS --> METAPAGE
    
    QUERY_START --> PROBES_GUC
    QUERY_START --> ITERATIVE_GUC
    QUERY_START --> MAX_PROBES_GUC
    
    PROBES_GUC --> GET_LISTS
    GET_LISTS --> GET_ITEMS
    
    ITERATIVE_GUC -.->|"if enabled"| EXPAND
    MAX_PROBES_GUC -.->|"limits"| EXPAND
    EXPAND --> GET_LISTS
    
    META_LISTS -.->|"read at scan time"| GET_LISTS
```

Sources: [README.md:330-417](), [README.md:470-540]()

## Parameter Summary Table

| Parameter | Type | Scope | Default | Range | Modifiable After Index Creation |
|-----------|------|-------|---------|-------|-------------------------------|
| `lists` | Build-time | Index | Required | 1 - 32768 | No |
| `ivfflat.probes` | Runtime | Session | 1 | 1 - 32768 | Yes |
| `ivfflat.iterative_scan` | Runtime | Session | `off` | `off`, `relaxed_order` | Yes |
| `ivfflat.max_probes` | Runtime | Session | 32768 | 1 - 32768 | Yes |

## Validation and Error Handling

All IVFFlat parameters include validation with descriptive error messages:

**Build-Time Validation:**

```sql
-- Out of range lists value
CREATE INDEX ON t USING ivfflat (val vector_l2_ops) WITH (lists = 0);
-- ERROR: value 0 out of bounds for option "lists"
-- DETAIL: Valid values are between "1" and "32768".
```

**Runtime Validation:**

```sql
-- Out of range probes value
SET ivfflat.probes = 0;
-- ERROR: 0 is outside the valid range for parameter "ivfflat.probes" (1 .. 32768)

-- Invalid iterative_scan value
SET ivfflat.iterative_scan = on;
-- ERROR: invalid value for parameter "ivfflat.iterative_scan": "on"
-- HINT: Available values: off, relaxed_order.
```

Sources: [test/sql/ivfflat_vector.sql:82-97](), [test/expected/ivfflat_vector.out:140-175]()

## Best Practices

### Index Creation

1. **Always specify lists explicitly** - there is no default value
2. **Create index after loading data** - k-means requires sample data
3. **Use appropriate lists value** - follow the guidelines based on table size
4. **Monitor build progress** - use `pg_stat_progress_create_index` view

### Query Optimization

1. **Start with recommended probes** - `sqrt(lists)` is a good baseline
2. **Enable iterative scanning for filtered queries** - prevents low result counts
3. **Set max_probes conservatively** - prevents runaway iterative expansion
4. **Use transaction-local settings** - avoid affecting other sessions

### Common Pitfall: Insufficient Data

Creating an IVFFlat index with too little data results in a notice:

```
NOTICE: ivfflat index created with little data
DETAIL: This will cause low recall.
HINT: Drop the index until the table has more data.
```

This occurs when the table has fewer rows than can adequately populate the requested number of lists. The index will function but with degraded recall.

Sources: [README.md:330-417](), [test/expected/ivfflat_vector.out:29-31]()

## Performance Tuning Example

Complete example demonstrating parameter tuning for a typical workload:

```sql
-- Create table with 1 million vectors
CREATE TABLE embeddings (id bigserial PRIMARY KEY, embedding vector(384));

-- Load data...

-- Create index with appropriate lists count
-- 1M rows → sqrt(1000000) ≈ 1000 lists
CREATE INDEX ON embeddings USING ivfflat (embedding vector_l2_ops) 
WITH (lists = 1000);

-- Configure runtime parameters for queries
BEGIN;
-- Probe sqrt(1000) ≈ 32 lists initially
SET LOCAL ivfflat.probes = 32;

-- Enable iterative scanning for filtered queries
SET LOCAL ivfflat.iterative_scan = relaxed_order;

-- Limit expansion to 100 lists maximum
SET LOCAL ivfflat.max_probes = 100;

-- Execute query
SELECT * FROM embeddings 
WHERE category = 'products'
ORDER BY embedding <-> '[...]' 
LIMIT 10;

COMMIT;
```

Sources: [README.md:330-417](), [README.md:470-509]()

---

