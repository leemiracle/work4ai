<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 6 Query Planning and Optimization · fetched 2026-11-19 -->

# Query Planning and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/filter-columnar](.unreleased/filter-columnar)
- [src/hypertable_restrict_info.c](src/hypertable_restrict_info.c)
- [src/hypertable_restrict_info.h](src/hypertable_restrict_info.h)
- [src/planner/CMakeLists.txt](src/planner/CMakeLists.txt)
- [src/planner/expand_hypertable.c](src/planner/expand_hypertable.c)
- [src/planner/planner.c](src/planner/planner.c)
- [src/planner/planner.h](src/planner/planner.h)
- [test/expected/qual_filtering.out](test/expected/qual_filtering.out)
- [test/sql/qual_filtering.sql](test/sql/qual_filtering.sql)
- [tsl/src/nodes/CMakeLists.txt](tsl/src/nodes/CMakeLists.txt)
- [tsl/src/nodes/columnar_scan/vector_predicates.h](tsl/src/nodes/columnar_scan/vector_predicates.h)
- [tsl/src/nodes/vector_agg/plan.c](tsl/src/nodes/vector_agg/plan.c)
- [tsl/src/nodes/vector_agg/plan.h](tsl/src/nodes/vector_agg/plan.h)
- [tsl/src/planner.c](tsl/src/planner.c)
- [tsl/test/expected/vector_qual_default.out](tsl/test/expected/vector_qual_default.out)
- [tsl/test/sql/vector_qual_default.sql](tsl/test/sql/vector_qual_default.sql)

</details>



## Purpose and Scope

This page documents TimescaleDB's query planning and optimization system, which extends PostgreSQL's native planner to handle hypertables efficiently. The system focuses on reducing planning time and improving query performance through intelligent chunk selection, constraint-based exclusion, and custom plan nodes.

For information about specific plan node implementations (ChunkAppend, ConstraintAwareAppend, ColumnarScan, ColumnarIndexScan), see [Custom Plan Nodes](#6.2). For details on time bucket functions and their optimization, see [Time Bucket and Query Optimizations](#6.3).

The query planning system achieves performance improvements by:
- Expanding only relevant chunks instead of all chunks in a hypertable
- Excluding chunks at planning time based on query constraints
- Constifying time-based expressions like `now()` for better chunk exclusion
- Using custom scan nodes for optimized execution

## Planner Hook Integration

TimescaleDB integrates with PostgreSQL's planner through several hook points defined in the core planner. The main entry point is the `planner_hook`.

### Hook Registration

```mermaid
graph TB
    PG_Init["_PG_init()<br/>(Extension Load)"]
    RegHooks["Register Planner Hooks"]
    PlannerHook["prev_planner_hook = planner_hook<br/>planner_hook = timescaledb_planner"]
    RelInfoHook["prev_get_relation_info_hook<br/>= get_relation_info_hook"]
    PathlistHook["prev_set_rel_pathlist_hook<br/>= set_rel_pathlist_hook"]
    UpperPathHook["prev_create_upper_paths_hook<br/>= create_upper_paths_hook"]
    
    PG_Init --> RegHooks
    RegHooks --> PlannerHook
    RegHooks --> RelInfoHook
    RegHooks --> PathlistHook
    RegHooks --> UpperPathHook
    
    PlannerHook --> TSPlanner["timescaledb_planner()"]
    RelInfoHook --> GetRelInfo["timescaledb_get_relation_info_hook()"]
    PathlistHook --> SetRelPath["timescaledb_set_rel_pathlist()"]
```

**Sources:** [src/planner/planner.c:104-107]()

### Planner Hook Execution Flow

The `timescaledb_planner` function serves as the main entry point, coordinating preprocessing, standard planning, and post-processing:

```mermaid
graph TB
    Entry["timescaledb_planner()"]
    PushCache["planner_hcache_push()"]
    CreateBaserelCache["BaserelInfo_create()"]
    Preprocess["preprocess_query()"]
    StdPlanner["standard_planner() or<br/>prev_planner_hook()"]
    FixupTlist["ts_modify_hypertable_fixup_tlist()"]
    TSLPost["ts_cm_functions->tsl_postprocess_plan()"]
    PopCache["planner_hcache_pop()"]
    DestroyBaserel["BaserelInfo_destroy()"]
    
    Entry --> PushCache
    PushCache --> CreateBaserelCache
    CreateBaserelCache --> Preprocess
    Preprocess --> StdPlanner
    StdPlanner --> FixupTlist
    FixupTlist --> TSLPost
    TSLPost --> DestroyBaserel
    DestroyBaserel --> PopCache
```

**Sources:** [src/planner/planner.c:600-730]()

## Query Preprocessing

Before invoking PostgreSQL's standard planner, TimescaleDB preprocesses the query tree to identify hypertables, mark relations for custom expansion, and optimize constraints.

### Preprocessing Context and Flow

The `preprocess_query` function walks the query tree to perform several optimizations:

```mermaid
graph TB
    Start["preprocess_query()"]
    CheckNode{"Node Type?"}
    
    FromExpr["FromExpr: Process WHERE clause"]
    ConstifyNow["ts_constify_now()"]
    AddSpace["ts_add_space_constraints()"]
    
    Query["Query: Process RTEs"]
    FKChecks["preprocess_fk_checks()"]
    IterRTE["Iterate RTEs"]
    
    RTE_Sub["RTE_SUBQUERY:<br/>cagg_reorder_groupby_clause()"]
    RTE_Rel["RTE_RELATION:<br/>Identify hypertable"]
    CacheGet["ts_hypertable_cache_get_entry()"]
    MarkExpand["rte_mark_for_expansion()"]
    CheckCompr["Check compression"]
    
    Start --> CheckNode
    CheckNode -->|FromExpr| FromExpr
    CheckNode -->|Query| Query
    
    FromExpr --> ConstifyNow
    ConstifyNow --> AddSpace
    
    Query --> FKChecks
    FKChecks --> IterRTE
    IterRTE --> RTE_Sub
    IterRTE --> RTE_Rel
    
    RTE_Rel --> CacheGet
    CacheGet -->|Hypertable?| MarkExpand
    MarkExpand --> CheckCompr
```

**Sources:** [src/planner/planner.c:354-482]()

### Hypertable Identification and Marking

The preprocessing phase identifies hypertables in the query and marks them for custom expansion:

| Function | Purpose |
|----------|---------|
| `ts_hypertable_cache_get_entry()` | Retrieve hypertable from cache or metadata |
| `rte_mark_for_expansion()` | Mark RTE with `TS_CTE_EXPAND` for custom expansion |
| `rte_mark_for_fk_expansion()` | Mark RTE for foreign key lookup queries |
| `ts_rte_is_marked_for_expansion()` | Check if RTE is marked for custom expansion |

When a hypertable is identified, its `RangeTblEntry` is marked by setting `rte->ctename = TS_CTE_EXPAND` and `rte->inh = false` (for non-partitioned tables). This signals to later hooks that TimescaleDB should handle expansion.

**Sources:** [src/planner/planner.c:121-197]()

## Planner Caches

TimescaleDB maintains two key caches during query planning to optimize performance:

### Hypertable Cache Stack

The planner maintains a stack of hypertable caches to handle recursive planner invocations:

```c
// Cache stack management
static List *planner_hcaches = NIL;

Cache *planner_hcache_push(void)
Cache *planner_hcache_get(void)  
void planner_hcache_pop(bool release)
```

Each planner invocation pushes a new cache onto the stack. This handles cases like:
- Evaluating immutable SQL functions during planning
- Nested query planning
- Subquery optimization

**Sources:** [src/planner/planner.c:201-255]()

### Baserel Info Cache

A per-query hash table (`BaserelInfo_hash`) tracks chunks and their parent hypertables:

```c
typedef struct BaserelInfoEntry {
    Oid reloid;              // Chunk or table OID
    Hypertable *ht;          // Parent hypertable (if chunk)
    uint32 status;           // Hash table status
} BaserelInfoEntry;
```

This cache is created at the start of top-level planner invocation and destroyed at the end. It enables fast classification of relations during planning without repeated metadata scans.

**Key Functions:**
- `ts_add_baserel_cache_entry_for_chunk()` - Add chunk info during expansion
- `get_or_add_baserel_from_cache()` - Fetch or create cache entry
- `BaserelInfo_create()` / `BaserelInfo_destroy()` - Lifecycle management

**Sources:** [src/planner/planner.c:69-100](), [src/planner/planner.c:624-644](), [src/planner/planner.c:765-816]()

## Relation Classification

TimescaleDB classifies relations to determine appropriate handling during planning. The `ts_classify_relation()` function returns a `TsRelType` enum value:

| TsRelType | Description | Example |
|-----------|-------------|---------|
| `TS_REL_HYPERTABLE` | Hypertable with no parent | `SELECT * FROM hypertable` |
| `TS_REL_CHUNK_STANDALONE` | Chunk queried directly | `SELECT * FROM _hyper_1_1_chunk` |
| `TS_REL_HYPERTABLE_CHILD` | Self-child from PG expansion | Result of PG inheritance expansion |
| `TS_REL_CHUNK_CHILD` | Chunk from table expansion | Result of hypertable expansion |
| `TS_REL_OTHER` | Non-hypertable relation | Regular tables, foreign tables |

```mermaid
graph TB
    Classify["ts_classify_relation()"]
    CheckOptKind{"reloptkind?"}
    
    NotBase["!BASEREL &&<br/>!OTHER_MEMBER_REL"]
    RetOther1["Return TS_REL_OTHER"]
    
    CheckForeign{"Foreign table or<br/>invalid relid?"}
    RetOther2["Return TS_REL_OTHER"]
    
    IsBase{"RELOPT_BASEREL?"}
    
    GetHT["ts_planner_get_hypertable()"]
    IsHT{"Found hypertable?"}
    RetHT["Return TS_REL_HYPERTABLE"]
    
    CheckCache["get_or_add_baserel_from_cache()"]
    HasHT{"ht != NULL?"}
    RetStandalone["Return TS_REL_CHUNK_STANDALONE"]
    RetOther3["Return TS_REL_OTHER"]
    
    IsMember["RELOPT_OTHER_MEMBER_REL"]
    GetParent["get_parent_rte()"]
    ParentSubq{"Parent is subquery?"}
    
    Classify --> CheckOptKind
    CheckOptKind --> NotBase
    NotBase --> RetOther1
    
    CheckOptKind --> CheckForeign
    CheckForeign -->|Yes| RetOther2
    CheckForeign -->|No| IsBase
    
    IsBase -->|Yes| GetHT
    GetHT --> IsHT
    IsHT -->|Yes| RetHT
    IsHT -->|No| CheckCache
    CheckCache --> HasHT
    HasHT -->|Yes| RetStandalone
    HasHT -->|No| RetOther3
    
    IsBase -->|No| IsMember
    IsMember --> GetParent
    GetParent --> ParentSubq
```

**Sources:** [src/planner/planner.c:824-946]()

## 6.1. Hypertable Expansion and Chunk Pruning

TimescaleDB implements custom hypertable expansion to avoid the performance problems of PostgreSQL's default inheritance expansion, which expands all chunks before applying constraint exclusion.

### Problem Statement

PostgreSQL's `expand_inherited_tables()` expands all children (chunks) of a parent table (hypertable) and then calls `get_relation_info()` on each, which:
1. Opens the file for each chunk to get statistics
2. Becomes expensive with many chunks
3. Gets worse under high concurrency

TimescaleDB solves this by moving chunk exclusion earlier in the planning process.

**Sources:** [src/planner/expand_hypertable.c:7-21]()

### Chunk Exclusion Process

```mermaid
graph TB
    Start["ts_plan_expand_hypertable_chunks()"]
    CollectQuals["collect_quals()"]
    RestrictInfo["Build HypertableRestrictInfo"]
    
    GetChunks["ts_hypertable_restrict_info_get()"]
    ExcludeLoop["For each chunk"]
    CheckExclude{"Chunk excluded by<br/>constraints?"}
    
    CreateAppInfo["build_chunk_appendrelinfo()"]
    AddToList["Add to appinfos list"]
    
    AddAppRels["ts_add_append_rel_infos()"]
    ExpandArrays["expand_planner_arrays()"]
    
    Start --> CollectQuals
    CollectQuals --> RestrictInfo
    RestrictInfo --> GetChunks
    GetChunks --> ExcludeLoop
    
    ExcludeLoop --> CheckExclude
    CheckExclude -->|Not excluded| CreateAppInfo
    CheckExclude -->|Excluded| ExcludeLoop
    CreateAppInfo --> AddToList
    AddToList --> ExcludeLoop
    
    ExcludeLoop -->|Done| AddAppRels
    AddAppRels --> ExpandArrays
```

**Key Components:**

1. **Constraint Collection:** The `collect_quals()` function gathers WHERE clause constraints and join conditions.

2. **HypertableRestrictInfo:** Analyzes constraints to build dimension-specific restrictions that enable fast chunk exclusion. This structure, defined in [src/hypertable_restrict_info.h:33-46](), holds an array of `DimensionRestrictInfo` objects, one for each dimension. These `DimensionRestrictInfo` objects (e.g., `DimensionRestrictInfoOpen` for time dimensions, `DimensionRestrictInfoClosed` for space dimensions) store the lower and upper bounds or specific partition values derived from the query's `WHERE` clause.

3. **Chunk Iteration:** Only chunks that satisfy the query constraints are expanded into `AppendRelInfo` structures. The `ts_hypertable_restrict_info_get_chunks()` function [src/hypertable_restrict_info.h:62-63]() is responsible for retrieving the OIDs of the chunks that match the collected restrictions.

For more details, see [Hypertable Expansion and Chunk Pruning](#6.1).

**Sources:** [src/planner/expand_hypertable.c:1200-1350](), [src/hypertable_restrict_info.h:33-46](), [src/hypertable_restrict_info.h:62-63]()

### Constraint-Based Exclusion

The system handles several types of constraints for chunk exclusion:

| Constraint Type | Example | Exclusion Logic |
|----------------|---------|-----------------|
| Simple comparison | `time >= 100 AND time < 200` | Range intersection with chunk bounds |
| Time bucket comparison | `time_bucket('1 day', time) = '2020-01-01'` | Transformed to time range |
| Now() function | `time > now() - interval '1 day'` | Constified at planning time |
| Space constraints | `device_id = 'dev1'` | Hash-based dimension exclusion |

**Sources:** [src/planner/expand_hypertable.c:600-750]()

## Constraint Optimization

### Now() Constification

The `ts_constify_now()` function replaces `now()` calls with constant timestamps at planning time, enabling better chunk exclusion:

```mermaid
graph LR
    Original["WHERE time > now() - interval '1 day'"]
    Replace["Replace now() with<br/>current timestamp"]
    Constified["WHERE time > '2024-01-15 10:00:00'::timestamptz<br/>- interval '1 day'"]
    Evaluate["Evaluate at planning time"]
    Final["WHERE time > '2024-01-14 10:00:00'::timestamptz"]
    
    Original --> Replace
    Replace --> Constified
    Constified --> Evaluate
    Evaluate --> Final
```

This optimization applies to:
- Direct `now()` calls
- `current_timestamp` and similar functions
- Functions that wrap `now()` (if marked immutable)

**GUC Control:** `timescaledb.enable_now_constify` (default: ON)

**Sources:** [src/planner/constify_now.c]()

### Time Bucket Constification

Expressions involving `timestamptz OP interval` are normally not constified because the operators are marked `STABLE`. However, intervals without month components can be safely constified:

```c
// Before optimization
WHERE time > timestamptz '2020-01-01' + interval '1 day'

// After constify_timestamptz_op_interval()
WHERE time > timestamptz '2020-01-02 00:00:00'
```

The system adds a 4-hour safety buffer for intervals with day components to account for daylight saving time changes.

**Sources:** [src/planner/expand_hypertable.c:228-377]()

### Time Bucket Comparison Transformation

Comparisons against `time_bucket()` are transformed to direct time comparisons:

```c
// Original query
WHERE time_bucket('1 hour', time) = '2020-01-01 10:00:00'

// Transformed to
WHERE time >= '2020-01-01 10:00:00' AND time < '2020-01-01 11:00:00'
```

This transformation enables:
- Better chunk exclusion
- Index usage on the time column
- Elimination of the time_bucket function call during execution

For more details, see [Time Bucket and Query Optimizations](#6.3).

**Sources:** [src/planner/expand_hypertable.c:389-474](), [src/planner/expand_hypertable.c:800-1000]()

## Space Dimension Constraints

For hypertables with space dimensions (hash partitioning), the system adds constraints to improve chunk exclusion:

```mermaid
graph TB
    Query["WHERE device_id = 'dev1'"]
    Calculate["Calculate hash value"]
    HashVal["hash('dev1') = 123456"]
    AddConstraint["Add constraint:<br/>_timescaledb_functions.get_partition_hash(device_id)<br/>= 123456"]
    Exclude["Exclude chunks where<br/>hash range doesn't include 123456"]
    
    Query --> Calculate
    Calculate --> HashVal
    HashVal --> AddConstraint
    AddConstraint --> Exclude
```

Space constraints are added in `ts_add_space_constraints()` during query preprocessing. The constraints use `_timescaledb_functions.get_partition_hash()` to match the hash-based partitioning used during chunk creation.

**Sources:** [src/planner/space_constraint.c]()

## 6.2. Custom Plan Nodes

TimescaleDB introduces several custom plan nodes to optimize query execution, especially for hypertables and compressed chunks. These nodes are registered via `TryRegisterCustomScanMethods()` [tsl/src/nodes/vector_agg/plan.c:38-39]() and are defined in their respective subdirectories under `tsl/src/nodes/`.

```mermaid
graph TD
    CustomScanNodes["Custom Scan Nodes"]
    
    ChunkAppend["ChunkAppend"]
    ConstraintAwareAppend["ConstraintAwareAppend"]
    ColumnarScan["ColumnarScan"]
    ColumnarIndexScan["ColumnarIndexScan"]
    VectorAgg["VectorAgg"]
    GapFill["GapFill"]
    SkipScan["SkipScan"]

    CustomScanNodes --> ChunkAppend
    CustomScanNodes --> ConstraintAwareAppend
    CustomScanNodes --> ColumnarScan
    CustomScanNodes --> ColumnarIndexScan
    CustomScanNodes --> VectorAgg
    CustomScanNodes --> GapFill
    CustomScanNodes --> SkipScan
```

**Sources:** [tsl/src/nodes/CMakeLists.txt:3-7]()

### ChunkAppend

The `ChunkAppend` node is a custom `Append` node that can be used when the order of chunks is known at planning time. This allows for optimizations like ordered appends, which can be beneficial for queries with `ORDER BY` clauses on the time dimension.

### ConstraintAwareAppend

The `ConstraintAwareAppend` node is an extension of `ChunkAppend` that performs runtime chunk exclusion. This is useful in scenarios where not all constraints can be evaluated at planning time (e.g., due to parameterization or complex expressions), allowing for more dynamic pruning of chunks during execution.

### ColumnarScan

The `ColumnarScan` node is designed for efficient scanning of compressed chunks. It leverages the columnar storage format to read only the necessary columns and apply predicates directly on compressed data where possible. This node is enabled when `timescaledb.enable_columnarscan` is true and the chunk is compressed, but not for `SELECT * FROM ONLY <chunk>` queries to maintain PostgreSQL compatibility [tsl/src/planner.c:104-113]().

### ColumnarIndexScan

The `ColumnarIndexScan` node combines the benefits of columnar scanning with index lookups on compressed chunks. It allows for efficient retrieval of specific rows from compressed data by using indexes on the original table.

### VectorAgg

The `VectorAgg` node (defined in [tsl/src/nodes/vector_agg/plan.c]()) is a custom aggregation node that performs vectorized aggregation on columnar data. It can replace standard PostgreSQL `Agg` nodes for certain types of aggregates, leading to significant performance improvements by processing data in batches. It checks if expressions are "vectorizable" using `is_vector_expr()` [tsl/src/nodes/vector_agg/plan.c:167-228]() and `is_vector_function()` [tsl/src/nodes/vector_agg/plan.c:132-160]().

### GapFill

The `GapFill` node is used to fill gaps in time-series data, typically in conjunction with `time_bucket_gapfill()` functions. It ensures that queries requesting data over a continuous time range receive results for all intervals, even if no data exists for some.

### SkipScan

The `SkipScan` node is an optimization for queries involving `MIN()` or `MAX()` aggregates on indexed columns. It "skips" over large portions of the index that cannot contain the minimum or maximum value, reducing the amount of data read.

For more details, see [Custom Plan Nodes](#6.2).

## TimescaleDBPrivate Metadata

Each `RelOptInfo` for a hypertable or chunk gets a `TimescaleDBPrivate` structure attached to `rel->fdw_private`:

```c
typedef struct TimescaleDBPrivate {
    bool appends_ordered;           // Can use ordered append
    int order_attno;                // Time dimension attno if ordered
    List *nested_oids;              // Nested inheritance OIDs
    List *chunk_oids;               // List of chunk OIDs
    Chunk *cached_chunk_struct;     // Cached chunk metadata
    List *compressed_ec_em_pairs;   // EC pairs for compressed chunks
} TimescaleDBPrivate;
```

This structure caches information needed throughout planning:
- Whether chunks are time-ordered for ordered append optimization
- Chunk metadata to avoid repeated catalog lookups
- Equivalence class information for compressed chunk queries

**Sources:** [src/planner/planner.h:30-67]()

## Integration with PostgreSQL Planner

### Planner Hook Call Sequence

```mermaid
sequenceDiagram
    participant User
    participant PG as PostgreSQL
    participant TS as TimescaleDB
    participant Cache as Caches
    
    User->>PG: Execute Query
    PG->>TS: timescaledb_planner()
    TS->>Cache: Push hypertable cache
    TS->>Cache: Create baserel cache
    TS->>TS: preprocess_query()
    
    Note over TS: Mark hypertables for expansion<br/>Constify now(), optimize constraints
    
    TS->>PG: Call standard_planner()
    
    loop For each relation
        PG->>TS: get_relation_info_hook()
        TS->>TS: ts_classify_relation()
        TS->>Cache: Check baserel cache
        TS-->>PG: Return relation info
    end
    
    loop For each hypertable/chunk
        PG->>TS: set_rel_pathlist_hook()
        TS->>TS: ts_plan_expand_hypertable_chunks()
        TS->>TS: Chunk exclusion
        TS->>TS: Create custom paths (e.g., ColumnarScan)
        TS-->>PG: Return paths
    end
    
    PG->>TS: create_upper_paths_hook()
    Note over TS: Add aggregation paths,<br/>ordered append, gapfill, skip scan, vector agg
    
    PG-->>TS: Return PlannedStmt
    TS->>TS: Post-process plan tree
    TS->>Cache: Destroy baserel cache
    TS->>Cache: Pop hypertable cache
    TS-->>User: Return plan
```

**Sources:** [src/planner/planner.c:600-730]()

## 6.3. Time Bucket and Query Optimizations

TimescaleDB provides specific optimizations for queries involving time-based functions and aggregates, particularly `time_bucket()`.

### Time Bucket Comparison Transformation

As mentioned in Constraint Optimization, comparisons against `time_bucket()` are transformed into direct time range comparisons. This allows for more efficient chunk pruning and index usage.

```c
// Original query
WHERE time_bucket('1 hour', time) = '2020-01-01 10:00:00'

// Transformed to
WHERE time >= '2020-01-01 10:00:00' AND time < '2020-01-01 11:00:00'
```

This transformation is handled by `ts_transform_time_bucket_comparison()` [src/planner/planner.h:94]().

**Sources:** [src/planner/expand_hypertable.c:389-474](), [src/planner/expand_hypertable.c:800-1000](), [src/planner/planner.h:94]()

### Skip Scans

Skip scans are an optimization for queries that seek `MIN()` or `MAX()` values on an indexed column. Instead of scanning the entire index, the `SkipScan` custom plan node (defined in `tsl/src/nodes/skip_scan/`) can efficiently jump to the relevant parts of the index. This optimization is added during the `UPPERREL_GROUP_AGG` or `UPPERREL_DISTINCT` stages of path creation by `tsl_skip_scan_paths_add()` [tsl/src/planner.c:75-77](), [tsl/src/planner.c:86]().

### Vectorized Aggregation

TimescaleDB can replace standard PostgreSQL aggregation nodes with a `VectorAgg` custom plan node for certain aggregates, especially on compressed data. This node processes data in a vectorized (batch-oriented) manner, which is highly efficient for columnar storage. The `try_insert_vector_agg_node()` function [tsl/src/nodes/vector_agg/plan.h:24]() attempts to introduce this node into the plan.

### Gapfill

The `GapFill` custom plan node (defined in `tsl/src/nodes/gapfill/`) is used in conjunction with `time_bucket_gapfill()` to ensure that queries over time ranges return a complete set of time buckets, even if no data exists for some intervals. This node is added during the `UPPERREL_GROUP_AGG` stage by `plan_add_gapfill()` [tsl/src/planner.c:62]().

**Sources:** [tsl/src/planner.c:62-87](), [tsl/src/nodes/vector_agg/plan.h:24]()

## Optimization Features Summary

| Feature | Enabled By | Purpose |
|---------|-----------|---------|
| Custom chunk expansion | `timescaledb.enable_constraint_exclusion` | Expand only relevant chunks |
| Now() constification | `timescaledb.enable_now_constify` | Better chunk exclusion with time filters |
| Time bucket transformation | `timescaledb.enable_optimizations` | Transform time_bucket comparisons |
| Space constraints | `timescaledb.enable_optimizations` | Add hash constraints for space dimensions |
| Ordered append | `timescaledb.enable_ordered_append` | Optimize ORDER BY time queries |
| ChunkAppend node | `timescaledb.enable_chunk_append` | Custom scan for chunk queries |
| ConstraintAwareAppend | `timescaledb.enable_constraint_aware_append` | Runtime chunk exclusion |
| ColumnarScan node | `timescaledb.enable_columnarscan` | Efficient scan of compressed chunks |
| ColumnarIndexScan node | `timescaledb.enable_columnarscan` | Indexed scan of compressed chunks |
| VectorAgg node | `timescaledb.enable_vector_agg` | Vectorized aggregation on columnar data |
| SkipScan node | `timescaledb.enable_skip_scan` | Optimize MIN/MAX queries on indexed columns |
| GapFill node | `timescaledb.enable_gapfill` | Fill missing time buckets in results |

**Sources:** [src/guc.c](), [src/planner/planner.c]()

## Key Functions Reference

### Main Entry Points

| Function | File | Purpose |
|----------|------|---------|
| `timescaledb_planner()` | [src/planner/planner.c:600-730]() | Main planner hook entry point |
| `preprocess_query()` | [src/planner/planner.c:354-482]() | Query tree preprocessing |
| `ts_plan_expand_hypertable_chunks()` | [src/planner/expand_hypertable.c:1200-1350]() | Custom chunk expansion |
| `ts_classify_relation()` | [src/planner/planner.c:824-946]() | Relation classification |

### Constraint Optimization

| Function | File | Purpose |
|----------|------|---------|
| `ts_constify_now()` | [src/planner/constify_now.c]() | Replace now() with constants |
| `constify_timestamptz_op_interval()` | [src/planner/expand_hypertable.c:243-377]() | Constify timestamp interval operations |
| `ts_transform_time_bucket_comparison()` | [src/planner/expand_hypertable.c:800-1000]() | Transform time_bucket comparisons |
| `ts_add_space_constraints()` | [src/planner/space_constraint.c]() | Add hash-based space constraints |

### Custom Plan Node Integration

| Function | File | Purpose |
|----------|------|---------|
| `tsl_set_rel_pathlist_query()` | [tsl/src/planner.c:115-144]() | Generates paths for query on hypertable/chunk, including `ColumnarScan` |
| `use_columnar_scan()` | [tsl/src/planner.c:101-113]() | Determines if `ColumnarScan` should be used for a chunk |
| `tsl_create_upper_paths_hook()` | [tsl/src/planner.c:54-90]() | Adds paths for `GapFill`, `SkipScan`, and `VectorAgg` |
| `try_insert_vector_agg_node()` | [tsl/src/nodes/vector_agg/plan.h:24]() | Attempts to replace `Agg` node with `VectorAgg` |

### Cache Management

| Function | File | Purpose |
|----------|------|---------|
| `planner_hcache_push()` | [src/planner/planner.c:212-219]() | Push hypertable cache |
| `planner_hcache_pop()` | [src/planner/planner.c:221-240]() | Pop hypertable cache |
| `ts_add_baserel_cache_entry_for_chunk()` | [src/planner/planner.c:139-158]() | Add chunk to baserel cache |
| `get_or_add_baserel_from_cache()` | [src/planner/planner.c:765-816]() | Get/create baserel cache entry |

**Sources:** [src/planner/planner.c](), [src/planner/expand_hypertable.c](), [tsl/src/planner.c](), [tsl/src/nodes/vector_agg/plan.h]()

---

