<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 4 Continuous Aggregates · fetched 2026-11-19 -->

# Continuous Aggregates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9504](.unreleased/pr_9504)
- [.unreleased/pr_9717](.unreleased/pr_9717)
- [src/ts_catalog/continuous_agg.c](src/ts_catalog/continuous_agg.c)
- [src/ts_catalog/continuous_agg.h](src/ts_catalog/continuous_agg.h)
- [src/ts_catalog/continuous_aggs_watermark.c](src/ts_catalog/continuous_aggs_watermark.c)
- [tsl/src/continuous_aggs/CMakeLists.txt](tsl/src/continuous_aggs/CMakeLists.txt)
- [tsl/src/continuous_aggs/common.c](tsl/src/continuous_aggs/common.c)
- [tsl/src/continuous_aggs/common.h](tsl/src/continuous_aggs/common.h)
- [tsl/src/continuous_aggs/create.c](tsl/src/continuous_aggs/create.c)
- [tsl/src/continuous_aggs/finalize.c](tsl/src/continuous_aggs/finalize.c)
- [tsl/src/continuous_aggs/invalidation.c](tsl/src/continuous_aggs/invalidation.c)
- [tsl/src/continuous_aggs/invalidation.h](tsl/src/continuous_aggs/invalidation.h)
- [tsl/src/continuous_aggs/invalidation_threshold.c](tsl/src/continuous_aggs/invalidation_threshold.c)
- [tsl/src/continuous_aggs/invalidation_threshold.h](tsl/src/continuous_aggs/invalidation_threshold.h)
- [tsl/src/continuous_aggs/materialize.c](tsl/src/continuous_aggs/materialize.c)
- [tsl/src/continuous_aggs/materialize.h](tsl/src/continuous_aggs/materialize.h)
- [tsl/src/continuous_aggs/options.c](tsl/src/continuous_aggs/options.c)
- [tsl/src/continuous_aggs/refresh.c](tsl/src/continuous_aggs/refresh.c)
- [tsl/src/continuous_aggs/refresh.h](tsl/src/continuous_aggs/refresh.h)
- [tsl/test/expected/cagg_ddl-15.out](tsl/test/expected/cagg_ddl-15.out)
- [tsl/test/expected/cagg_ddl-16.out](tsl/test/expected/cagg_ddl-16.out)
- [tsl/test/expected/cagg_ddl-17.out](tsl/test/expected/cagg_ddl-17.out)
- [tsl/test/expected/cagg_ddl-18.out](tsl/test/expected/cagg_ddl-18.out)
- [tsl/test/expected/cagg_errors.out](tsl/test/expected/cagg_errors.out)
- [tsl/test/isolation/specs/CMakeLists.txt](tsl/test/isolation/specs/CMakeLists.txt)
- [tsl/test/sql/cagg_ddl.sql.in](tsl/test/sql/cagg_ddl.sql.in)
- [tsl/test/sql/cagg_errors.sql](tsl/test/sql/cagg_errors.sql)

</details>



Continuous aggregates are incrementally-maintained materialized views that automatically compute and store aggregated time-series data. They provide efficient querying of pre-computed aggregates while supporting real-time updates through an invalidation tracking system.

## Architecture Overview

A continuous aggregate consists of multiple database objects and catalog entries that work together:

**Component Diagram**

```mermaid
graph TB
    subgraph "User Interface"
        USER_VIEW["User View<br/>(e.g., my_cagg)"]
    end
    
    subgraph "Internal Views (_timescaledb_internal)"
        PARTIAL_VIEW["_partial_view_N<br/>Contains partialize() calls"]
        DIRECT_VIEW["_direct_view_N<br/>Stores original query"]
    end
    
    subgraph "Storage"
        MAT_HT["_materialized_hypertable_N<br/>(_timescaledb_internal schema)<br/>Stores pre-computed results"]
        RAW_HT["Source Hypertable<br/>Original time-series data"]
    end
    
    subgraph "Catalog Tables"
        CAGG_CAT["continuous_agg<br/>mat_hypertable_id<br/>raw_hypertable_id<br/>materialized_only"]
        BUCKET_CAT["continuous_aggs_bucket_function<br/>function, bucket_width<br/>bucket_origin, bucket_timezone"]
        WATERMARK["continuous_aggs_watermark<br/>mat_hypertable_id, watermark"]
    end
    
    subgraph "Invalidation System"
        INVAL_HT["continuous_aggs_hypertable_invalidation_log<br/>hypertable_id<br/>lowest_modified_value<br/>greatest_modified_value"]
        INVAL_MAT["continuous_aggs_materialization_invalidation_log<br/>materialization_id<br/>modification_time"]
        INVAL_THRESH["continuous_aggs_invalidation_threshold<br/>hypertable_id, watermark"]
    end
    
    USER_VIEW -->|"Real-time: UNION"| MAT_HT
    USER_VIEW -->|"Real-time: UNION"| RAW_HT
    USER_VIEW -->|"Materialized-only"| MAT_HT
    
    PARTIAL_VIEW -->|"Query source"| RAW_HT
    DIRECT_VIEW -->|"Stores SELECT"| RAW_HT
    
    RAW_HT -->|"DML triggers<br/>continuous_agg_dml_invalidate"| INVAL_HT
    INVAL_HT -->|"Refresh reads<br/>invalidation_process_*"| INVAL_MAT
    INVAL_MAT -->|"UPDATE materialization"| MAT_HT
    
    CAGG_CAT -->|"Metadata"| USER_VIEW
    BUCKET_CAT -->|"Time bucketing config"| PARTIAL_VIEW
    WATERMARK -->|"Refresh progress"| MAT_HT
    INVAL_THRESH -->|"Cutoff time"| MAT_HT
```

**Sources:** [tsl/src/continuous_aggs/create.c:8-17](), [tsl/src/continuous_aggs/invalidation.c:43-88](), [src/ts_catalog/continuous_agg.h:43-117]()

## Core Components

### View Hierarchy

Continuous aggregates use a three-tier view system implemented in `cagg_create()`:

| View Type | Purpose | Schema | Naming Pattern |
|-----------|---------|--------|----------------|
| **User View** | Public query interface | User-specified | User-specified |
| **Partial View** | Aggregation definition | `_timescaledb_internal` | `_partial_view_N` |
| **Direct View** | Query storage | `_timescaledb_internal` | `_direct_view_N` |

**User View**: Created by the user-facing `CREATE MATERIALIZED VIEW` statement. In real-time mode, contains a UNION query that combines materialized data and fresh data. For details, see [Real-time Aggregation Mode](#4.3).

**Partial View**: Defines partial aggregate computation using `partialize()` calls. This view is queried during refresh operations via `continuous_agg_update_materialization()`.

**Direct View**: Stores the original user query unchanged for `pg_get_viewdef()` compatibility.

**Sources:** [tsl/src/continuous_aggs/create.c:121-178](), [tsl/src/continuous_aggs/common.c:160-177](), [tsl/src/continuous_aggs/materialize.c:136-171]()

### Materialization Hypertable

The materialization hypertable stores pre-computed aggregate results. It is a standard hypertable partitioned by the time bucket column.

**Materialization Hypertable Structure**

```mermaid
graph LR
    subgraph "Table: _materialized_hypertable_N"
        MAT_HT["_materialized_hypertable_N<br/>(in _timescaledb_internal)"]
        
        MAT_HT --> TIME_COL["Time Bucket Column<br/>Partitioning dimension<br/>Type: INT8"]
        MAT_HT --> GROUP_COLS["Grouping Columns<br/>From GROUP BY clause"]
        MAT_HT --> PARTIAL_COLS["Partial Aggregate Columns<br/>Type: partialize_agg"]
    end
    
    subgraph "Indexing (mattablecolumninfo_add_mattable_index)"
        TIME_IDX["Primary: (time_bucket DESC)"]
        GROUP_IDX["Secondary: (group_col, time_bucket DESC)"]
    end
    
    TIME_COL --> TIME_IDX
    GROUP_COLS --> GROUP_IDX
```

**Sources:** [tsl/src/continuous_aggs/create.c:95-98](), [tsl/src/continuous_aggs/options.c:85-137]()

### Bucket Functions

Continuous aggregates require a supported bucketing function (e.g., `time_bucket`). The metadata is stored in `_timescaledb_catalog.continuous_aggs_bucket_function`.

| Bucket Type | Description |
|-------------|-------------|
| **Fixed-width** | Intervals or integers with fixed sizes. |
| **Variable-width** | Timezone-aware buckets where width varies (e.g., months). |

**Sources:** [src/ts_catalog/continuous_agg.h:61-102](), [tsl/src/continuous_aggs/common.c:182-225]()

## Creation Process

The continuous aggregate creation process is handled by `tsl_process_continuous_agg_viewstmt()`. For details on parameters and syntax, see [Creating and Configuring Continuous Aggregates](#4.1).

**Creation Sequence**

```mermaid
sequenceDiagram
    participant User
    participant CreateCAGG as "tsl_process_continuous_agg_viewstmt"
    participant Validation as "caggtimebucket_validate"
    participant CaggCreate as "cagg_create"
    participant Catalog as "create_cagg_catalog_entry"
    
    User->>CreateCAGG: CREATE MATERIALIZED VIEW...
    CreateCAGG->>Validation: Validate time bucket and query
    CreateCAGG->>CaggCreate: Initialize materialization storage
    CaggCreate->>Catalog: Register metadata in CONTINUOUS_AGG table
    CaggCreate-->>User: Success
```

**Sources:** [tsl/src/continuous_aggs/create.c:8-17](), [tsl/src/continuous_aggs/common.c:25-30]()

## Invalidation and Refresh System

The invalidation system tracks modified time ranges in the source hypertable. These ranges are then used by the refresh mechanism to update the materialization table. For details, see [Refresh Mechanism and Invalidation System](#4.2).

**Invalidation Flow**

```mermaid
graph TB
    RAW_HT["Source Hypertable"] -->|"DML Trigger"| HT_LOG["hypertable_invalidation_log"]
    HT_LOG -->|"Refresh Process"| MAT_LOG["materialization_invalidation_log"]
    MAT_LOG -->|"Materialize"| MAT_HT["Materialization Table"]
    
    THRESHOLD["invalidation_threshold"] -.->|"Dampener"| HT_LOG
    WATERMARK["cagg_watermark"] -.->|"Query Split Point"| USER_VIEW["User View"]
```

### Invalidation Threshold
The threshold acts as a dampener to prevent excessive write amplification in "hot" regions (recent data). Invalidations are typically written before the threshold but not after it.

**Sources:** [tsl/src/continuous_aggs/invalidation.c:43-88](), [tsl/src/continuous_aggs/invalidation_threshold.c:32-69]()

### Refresh Mechanism
Refreshes can be manual via `continuous_agg_refresh()` or automated via policies. The process calculates a refresh window, aligns it to bucket boundaries, and executes `PLAN_TYPE_MERGE` or `PLAN_TYPE_INSERT` operations.

**Sources:** [tsl/src/continuous_aggs/refresh.c:63-79](), [tsl/src/continuous_aggs/materialize.c:46-54]()

## Real-time Aggregation

By default, continuous aggregates operate in real-time mode (`materialized_only = false`). This mode uses a `UNION ALL` to combine:
1. **Materialized Data**: Pre-computed results from the materialization hypertable.
2. **Fresh Data**: On-the-fly aggregates from the source hypertable for data newer than the `cagg_watermark`.

For details, see [Real-time Aggregation Mode](#4.3).

**Sources:** [tsl/src/continuous_aggs/common.c:160-177](), [tsl/src/continuous_aggs/options.c:170-198]()

## Catalog Reference

| Table | Purpose |
|-------|---------|
| `CONTINUOUS_AGG` | Primary metadata for the aggregate and its views. |
| `CONTINUOUS_AGGS_BUCKET_FUNCTION` | Stores time-bucket width, origin, and timezone. |
| `CONTINUOUS_AGGS_WATERMARK` | Tracks the high-water mark of materialization. |
| `CONTINUOUS_AGGS_INVALIDATION_THRESHOLD` | Tracks the cutoff for invalidation logging. |
| `CONTINUOUS_AGGS_HYPERTABLE_INVALIDATION_LOG` | Global log for hypertable modifications. |
| `CONTINUOUS_AGGS_MATERIALIZATION_INVALIDATION_LOG` | Per-aggregate log for pending refreshes. |

**Sources:** [tsl/src/continuous_aggs/create.c:121-142](), [src/ts_catalog/continuous_agg.c:54-139]()

---

