<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 8 Configuration System (GUCs) · fetched 2026-11-19 -->

# Configuration System (GUCs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [sql/CMakeLists.txt](sql/CMakeLists.txt)
- [sql/pre_install/tables.sql](sql/pre_install/tables.sql)
- [sql/updates/latest-dev.sql](sql/updates/latest-dev.sql)
- [sql/updates/reverse-dev.sql](sql/updates/reverse-dev.sql)
- [src/cross_module_fn.c](src/cross_module_fn.c)
- [src/cross_module_fn.h](src/cross_module_fn.h)
- [src/guc.c](src/guc.c)
- [src/guc.h](src/guc.h)
- [src/hypertable_restrict_info.c](src/hypertable_restrict_info.c)
- [src/hypertable_restrict_info.h](src/hypertable_restrict_info.h)
- [src/planner/CMakeLists.txt](src/planner/CMakeLists.txt)
- [src/planner/expand_hypertable.c](src/planner/expand_hypertable.c)
- [src/planner/planner.c](src/planner/planner.c)
- [src/planner/planner.h](src/planner/planner.h)
- [test/expected/qual_filtering.out](test/expected/qual_filtering.out)
- [test/sql/qual_filtering.sql](test/sql/qual_filtering.sql)
- [tsl/src/compression/api.c](tsl/src/compression/api.c)
- [tsl/src/compression/api.h](tsl/src/compression/api.h)
- [tsl/src/compression/compression.c](tsl/src/compression/compression.c)
- [tsl/src/compression/compression.h](tsl/src/compression/compression.h)
- [tsl/src/compression/recompress.c](tsl/src/compression/recompress.c)
- [tsl/src/init.c](tsl/src/init.c)
- [tsl/src/nodes/CMakeLists.txt](tsl/src/nodes/CMakeLists.txt)
- [tsl/src/planner.c](tsl/src/planner.c)
- [tsl/test/shared/expected/extension.out](tsl/test/shared/expected/extension.out)
- [tsl/test/sql/CMakeLists.txt](tsl/test/sql/CMakeLists.txt)
- [version.config](version.config)

</details>



This document describes TimescaleDB's configuration system based on PostgreSQL's Grand Unified Configuration (GUC) mechanism. It covers how custom configuration parameters are defined, initialized, validated, and used throughout the codebase to control various features and optimizations.

For information about the license model and how it affects feature availability, see [Extension Architecture and License Model](#1.1). For details on background worker configuration, see [Job Scheduling and Execution](#5.2).

## Overview and Purpose

TimescaleDB extends PostgreSQL's configuration system with over 100 custom GUCs prefixed with `timescaledb.`. These parameters control:
- Query optimization strategies
- Compression behavior
- Continuous aggregate operations
- Background worker processes
- Debug and development features
- Feature availability flags

GUCs can be set at different scopes (server-wide via `postgresql.conf`, session-level via `SET`, or function-level) and have associated validation and assignment hooks that enforce constraints and trigger side effects.

**Sources:** [src/guc.c:1-1457](), [src/guc.h:1-166]()

## GUC Initialization Architecture

```mermaid
graph TB
    subgraph "Extension Loading"
        PG_INIT["_PG_init()<br/>src/init.c"]
        GUC_INIT["_guc_init()<br/>src/guc.c:480"]
    end
    
    subgraph "Apache Module GUCs"
        CORE_GUCS["Core Configuration Variables<br/>Define 80+ GUCs"]
        FEATURE_FLAGS["Feature Flags<br/>ts_feature_flag_add()"]
        VALIDATE["Validation Hooks<br/>check_* functions"]
        ASSIGN["Assignment Hooks<br/>assign_* functions"]
    end
    
    subgraph "TSL Module GUCs"
        TSL_INIT["ts_module_init()<br/>tsl/src/init.c:211"]
        TSL_GUCS["TSL-Specific GUCs<br/>bloom1_column_prefix"]
    end
    
    subgraph "PostgreSQL GUC System"
        DEFINE_BOOL["DefineCustomBoolVariable"]
        DEFINE_INT["DefineCustomIntVariable"]
        DEFINE_ENUM["DefineCustomEnumVariable"]
        DEFINE_STRING["DefineCustomStringVariable"]
    end
    
    PG_INIT --> GUC_INIT
    GUC_INIT --> CORE_GUCS
    GUC_INIT --> FEATURE_FLAGS
    
    CORE_GUCS --> DEFINE_BOOL
    CORE_GUCS --> DEFINE_INT
    CORE_GUCS --> DEFINE_ENUM
    CORE_GUCS --> DEFINE_STRING
    
    DEFINE_BOOL --> VALIDATE
    DEFINE_INT --> VALIDATE
    DEFINE_STRING --> VALIDATE
    
    VALIDATE --> ASSIGN
    
    TSL_INIT --> TSL_GUCS
    TSL_GUCS --> DEFINE_STRING
    
    FEATURE_FLAGS --> DEFINE_BOOL
```

**Sources:** [src/guc.c:480-1284](), [tsl/src/init.c:206-259](), [src/init.c]()

## GUC Categories

### Query Optimization GUCs

These GUCs control query planning and execution optimizations.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_optimizations` | bool | true | Master switch for all TimescaleDB optimizations | USERSET |
| `enable_constraint_aware_append` | bool | true | Enable constraint exclusion at execution time | USERSET |
| `enable_ordered_append` | bool | true | Optimize queries ordered by time dimension | USERSET |
| `enable_chunk_append` | bool | true | Use ChunkAppend custom scan node | USERSET |
| `enable_parallel_chunk_append` | bool | true | Enable parallel-aware ChunkAppend | USERSET |
| `enable_runtime_exclusion` | bool | true | Runtime chunk exclusion in ChunkAppend | USERSET |
| `enable_constraint_exclusion` | bool | true | Planner constraint exclusion | USERSET |
| `enable_qual_propagation` | bool | true | Propagate qualifiers in JOINs | USERSET |
| `enable_qual_filtering` | bool | true | Filter qualifiers on fully included chunks | USERSET |
| `enable_now_constify` | bool | true | Constify `now()` function calls | USERSET |
| `enable_foreign_key_propagation` | bool | true | Adjust FK lookups to target whole hypertable | USERSET |

**Sources:** [src/guc.c:78-91](), [src/guc.c:603-726]()

### Compression GUCs

Control compression behavior, algorithms, and performance.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_columnarscan` | bool | true | Enable columnar scans for compressed chunks | USERSET |
| `enable_columnarindexscan` | bool | true | Enable columnar index scans | USERSET |
| `enable_bulk_decompression` | bool | true | Bulk decompress compressed data | USERSET |
| `auto_sparse_indexes` | bool | true | Automatically create sparse indexes | USERSET |
| `enable_sparse_index_bloom` | bool | true | Enable bloom filter sparse indexes | USERSET |
| `read_legacy_bloom1_v1` | bool | false | Read legacy bloom1 v1 sparse indexes | USERSET |
| `enable_bool_compression` | bool | true | Enable boolean column compression | USERSET |
| `enable_uuid_compression` | bool | true | Enable UUID compression (v7 optimized) | USERSET |
| `compression_batch_size_limit` | int | 1000 | Maximum rows per compressed batch | USERSET |
| `compression_enable_compressor_batch_limit` | bool | false | Enforce batch size limit during compression | USERSET |
| `compress_truncate_behaviour` | enum | truncate_only | TRUNCATE behavior on compressed tables | USERSET |

**Sources:** [src/guc.c:108-121](), [src/guc.c:1185-1302]()

### Direct Compression GUCs

Experimental features for direct compression during data ingestion.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_direct_compress_copy` | bool | false | Direct compression during COPY | USERSET |
| `enable_direct_compress_copy_sort_batches` | bool | true | Sort batches during direct compress COPY | USERSET |
| `enable_direct_compress_copy_client_sorted` | bool | false | Assume client-sorted data in COPY | USERSET |
| `direct_compress_copy_tuple_sort_limit` | int | 100000 | Max tuples to sort at once in COPY | USERSET |
| `enable_direct_compress_insert` | bool | false | Direct compression during INSERT | USERSET |
| `enable_direct_compress_insert_sort_batches` | bool | true | Sort batches during direct compress INSERT | USERSET |
| `enable_direct_compress_insert_client_sorted` | bool | false | Assume client-sorted data in INSERT | USERSET |
| `direct_compress_insert_tuple_sort_limit` | int | 30000 | Max tuples to sort at once in INSERT | USERSET |
| `enable_direct_compress_on_cagg_refresh` | bool | false | Direct compress during CAGG refresh | USERSET |
| `enable_direct_compress_auto_segmentby` | bool | true | Automatically determine segmentby columns for direct compress | USERSET |
| `direct_compress_segmentby_min_rows` | int | 5000 | Minimum rows to consider auto-segmentby | USERSET |
| `direct_compress_segmentby_batch_size_limit` | int | 500 | Batch size limit for auto-segmentby analysis | USERSET |

**Sources:** [src/guc.c:68-80](), [src/guc.c:493-601]()

### Continuous Aggregate GUCs

Configure continuous aggregate behavior and optimizations.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_cagg_reorder_groupby` | bool | true | Reorder GROUP BY for continuous aggregates | USERSET |
| `enable_cagg_window_functions` | bool | false | Enable window functions in CAGGs | USERSET |
| `enable_cagg_sort_pushdown` | bool | true | Push down sorts into CAGG plans (PG16+) | USERSET |
| `enable_cagg_watermark_constify` | bool | true | Constify watermark in CAGG queries | USERSET |
| `cagg_max_individual_materializations` | int | 10 | Max individual materializations per refresh | USERSET |
| `enable_merge_on_cagg_refresh` | bool | false | Use MERGE during CAGG refresh | USERSET |
| `enable_cagg_rewrites` | bool | false | Enable CAGG query rewrites (PG16+) | USERSET |
| `cagg_rewrites_debug_info` | bool | false | Show debug info for CAGG rewrites (PG16+) | USERSET |

**Sources:** [src/guc.c:88-100](), [src/guc.c:157-159](), [src/guc.h:29-38]()

### DML and Decompression GUCs

Control data modification and decompression behavior on compressed chunks.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_dml_decompression` | bool | true | Enable DML decompression | USERSET |
| `enable_dml_decompression_tuple_filtering` | bool | true | Recheck tuples during DML decompression | USERSET |
| `max_tuples_decompressed_per_dml` | int | 100000 | Max tuples to decompress per DML operation | USERSET |
| `enable_compressed_direct_batch_delete` | bool | true | Direct batch deletion in compressed chunks | USERSET |
| `enable_compressed_merge` | bool | false | Enable merging of compressed chunks | USERSET |
| `enable_decompression_sorted_merge` | bool | true | Sorted merge during decompression | USERSET |
| `enable_delete_after_compression` | bool | false | Delete source data after compression | USERSET |

**Sources:** [src/guc.c:98-102](), [src/guc.c:109](), [src/guc.c:152](), [src/guc.c:728-777]()

### SkipScan GUCs

Configure SkipScan optimization for DISTINCT queries.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_skip_scan` | bool | true | Enable SkipScan for DISTINCT queries | USERSET |
| `enable_skip_scan_for_distinct_aggregates` | bool | true | SkipScan for DISTINCT aggregates (PG16+) | USERSET |
| `enable_compressed_skip_scan` | bool | true | SkipScan over compressed chunks | USERSET |
| `enable_multikey_skip_scan` | bool | true | SkipScan for multiple distinct keys | USERSET |
| `skip_scan_run_cost_multiplier` | double | 1.0 | Cost multiplier for SkipScan planning | USERSET |
| `debug_skip_scan_info` | bool | false | Show SkipScan debug information | USERSET |

**Sources:** [src/guc.c:135-141](), [src/guc.h:54-80]()

### Cache Management GUCs

Control chunk and hypertable caching behavior.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `max_open_chunks_per_insert` | int | 10 (boot) | Max chunks kept open during insert | USERSET |
| `max_cached_chunks_per_hypertable` | int | 100 (boot) | Max chunks cached per hypertable | USERSET |

These GUCs have special validation to prevent cache thrashing when `max_open_chunks_per_insert` exceeds `max_cached_chunks_per_hypertable`.

**Sources:** [src/guc.c:154-156](), [src/guc.c:278-312](), [src/guc.c:1304-1350]()

### Background Worker GUCs

Configure background worker behavior and logging.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `bgw_log_level` | enum | WARNING | Log level for background workers | USERSET |
| `enable_job_execution_logging` | bool | false | Log job execution details | USERSET |

**Sources:** [src/guc.c:134](), [src/guc.c:144]()

### Recompression GUCs

Control recompression strategies.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_segmentwise_recompression` | bool | true | Recompress chunk segment by segment | USERSET |
| `enable_in_memory_recompression` | bool | true | In-memory recompression | USERSET |
| `enable_exclusive_locking_recompression` | bool | false | Use exclusive locks during recompression | USERSET |

**Sources:** [src/guc.c:114-116](), [src/guc.h:65-67]()

### Vectorized Aggregation GUCs

Control vectorized query execution.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_chunkwise_aggregation` | bool | true | Chunkwise aggregation optimization | USERSET |
| `enable_vectorized_aggregation` | bool | true | Vectorized aggregation execution | USERSET |

**Sources:** [src/guc.c:104-105](), [src/guc.h:55-56]()

### Debug and Development GUCs

Available only in debug builds or for internal testing.

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `enable_null_compression` | bool | true | Enable NULL value compression | USERSET |
| `enable_compression_ratio_warnings` | bool | true | Warn about poor compression ratios | USERSET |
| `enable_rowlevel_compression_locking` | bool | false | Row-level locking during compression | USERSET |
| `debug_compression_path_info` | bool | false | Show compression path information | USERSET |
| `debug_require_batch_sorted_merge` | enum | Allow | Control batch sorted merge usage | USERSET |
| `debug_require_vector_qual` | enum | Allow | Control vectorized qual usage (TS_DEBUG) | USERSET |
| `debug_require_vector_agg` | enum | Allow | Control vectorized agg usage (TS_DEBUG) | USERSET |
| `debug_toast_tuple_target` | int | 128 | TOAST tuple target for testing | USERSET |

**Sources:** [src/guc.c:127-128](), [src/guc.c:199-203](), [src/guc.c:1373-1421]()

### Telemetry GUCs

Control telemetry reporting (if compiled with `USE_TELEMETRY`).

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `telemetry_level` | enum | no_functions | Telemetry reporting level | USERSET |
| `telemetry.cloud` | string | NULL | Cloud provider identifier | USERSET |

**Sources:** [src/guc.c:166-167](), [src/guc.c:1423-1444]()

### Miscellaneous GUCs

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `restoring` | bool | false | Enable restoring mode (disables hooks) | SUSET |
| `enable_deprecation_warnings` | bool | true | Show deprecation warnings | USERSET |
| `license` | string | "timescale" | License type (timescale/apache) | SUSET |
| `enable_osm_reads` | bool | true | Enable Object Storage Manager reads | USERSET |
| `enable_chunk_skipping` | bool | false | Enable chunk skipping optimization | USERSET |
| `enable_compression_wal_markers` | bool | false | Compression WAL markers | USERSET |
| `enable_compression_indexscan` | bool | false | Index scans on compressed chunks | USERSET |
| `enable_event_triggers` | bool | false | Enable event triggers | USERSET |
| `enable_chunk_auto_publication` | bool | false | Auto-publish chunks | USERSET |
| `enable_partitioned_hypertables` | bool | false | Enable partitioned hypertable support | USERSET |
| `enable_tss_callbacks` | bool | true | Enable TSS callbacks | USERSET |
| `default_segmentby_fn` | string | "" | Default segmentby function | USERSET |
| `default_orderby_fn` | string | "" | Default orderby function | USERSET |
| `default_chunk_time_interval` | string | NULL | Default chunk time interval | USERSET |

**Sources:** [src/guc.c:79](), [src/guc.c:161-162](), [src/guc.c:142-149](), [src/guc.c:204-209]()

## Feature Flags System

Feature flags are a special category of GUCs that gate entire feature sets. They are typically controlled at the service level to enforce licensing tiers.

```mermaid
graph TB
    subgraph "Feature Flag Definition"
        FF_ARRAY["ts_feature_flags[]<br/>src/guc.c:217"]
        FF_HYPERTABLE["FEATURE_HYPERTABLE<br/>enable_hypertable_create"]
        FF_COMPRESSION["FEATURE_HYPERTABLE_COMPRESSION<br/>enable_hypertable_compression"]
        FF_CAGG["FEATURE_CAGG<br/>enable_cagg_create"]
        FF_POLICY["FEATURE_POLICY<br/>enable_policy_create"]
    end
    
    subgraph "Feature Flag Registration"
        FF_INIT["_guc_init()<br/>Register feature flags"]
        FF_ADD["ts_feature_flag_add()<br/>src/guc.c:236"]
        PG_DEFINE["DefineCustomBoolVariable"]
    end
    
    subgraph "Feature Flag Checking"
        API_CALL["User API Call<br/>create_hypertable()"]
        CHECK["ts_feature_flag_check()<br/>src/guc.c:256"]
        ERROR["ereport(ERROR)<br/>Feature not supported"]
        PROCEED["Continue Execution"]
    end
    
    FF_ARRAY --> FF_HYPERTABLE
    FF_ARRAY --> FF_COMPRESSION
    FF_ARRAY --> FF_CAGG
    FF_ARRAY --> FF_POLICY
    
    FF_INIT --> FF_ADD
    FF_ADD --> PG_DEFINE
    
    API_CALL --> CHECK
    CHECK -->|Flag disabled| ERROR
    CHECK -->|Flag enabled| PROCEED
```

### Feature Flag Implementation

```c
// Feature flag type enum
typedef enum {
    FEATURE_HYPERTABLE,
    FEATURE_HYPERTABLE_COMPRESSION,
    FEATURE_CAGG,
    FEATURE_POLICY
} FeatureFlagType;

// Feature flag structure
typedef struct {
    const char *name;
    const char *description;
    bool *enable;
} FeatureFlag;
```

**Feature Flag Checking Flow:**
1. API functions call `ts_feature_flag_check(FEATURE_TYPE)`
2. If flag is disabled, raises `ERRCODE_FEATURE_NOT_SUPPORTED`
3. Error message directs users to upgrade their service tier
4. If enabled, execution proceeds normally

**Sources:** [src/guc.c:210-266](), [src/guc.h:155-163]()

## Validation and Assignment Hooks

Many GUCs have associated hooks that validate new values or trigger side effects when values change.

### Validation Hook Pattern

```mermaid
graph LR
    USER["User sets GUC<br/>SET timescaledb.x = y"]
    CHECK["check_*()<br/>Validation hook"]
    VALID{Valid?}
    ACCEPT["Accept new value"]
    REJECT["Reject with error"]
    ASSIGN["assign_*()<br/>Assignment hook"]
    
    USER --> CHECK
    CHECK --> VALID
    VALID -->|Yes| ACCEPT
    VALID -->|No| REJECT
    ACCEPT --> ASSIGN
```

### Key Validation Hooks

| Hook Function | Purpose | GUC |
|---------------|---------|-----|
| `check_segmentby_func` | Validates segmentby function exists | `default_segmentby_fn` |
| `check_orderby_func` | Validates orderby function exists | `default_orderby_fn` |
| `check_default_chunk_time_interval` | Validates interval is valid | `default_chunk_time_interval` |

**Sources:** [src/guc.c:333-396](), [src/guc.c:431-477]()

### Key Assignment Hooks

| Hook Function | Purpose | GUC |
|---------------|---------|-----|
| `assign_max_cached_chunks_per_hypertable_hook` | Invalidates hypertable cache, validates sizes | `max_cached_chunks_per_hypertable` |
| `assign_max_open_chunks_per_insert_hook` | Validates against cached chunks size | `max_open_chunks_per_insert` |
| `chunk_skipping_assign_hook` | Clears hypertable cache when enabled | `enable_chunk_skipping` |
| `assign_default_chunk_time_interval` | Stores parsed Interval in global | `default_chunk_time_interval` |

**Sources:** [src/guc.c:299-312](), [src/guc.c:405-410](), [src/guc.c:473-477]()

### Cache Validation Example

The chunk cache GUCs have special validation to prevent configuration problems:

```mermaid
graph TB
    SET_INSERT["SET max_open_chunks_per_insert = X"]
    SET_CACHED["SET max_cached_chunks_per_hypertable = Y"]
    
    CHECK{X > Y?}
    WARNING["ereport(WARNING)<br/>Cache configuration problem"]
    OK["Configuration OK"]
    
    SET_INSERT --> CHECK
    SET_CACHED --> CHECK
    CHECK -->|Yes| WARNING
    CHECK -->|No| OK
```

If `max_open_chunks_per_insert` is set higher than `max_cached_chunks_per_hypertable`, a warning is issued suggesting the user increase the cached chunks limit to prevent cache thrashing.

**Sources:** [src/guc.c:278-312]()

## TSL-Specific GUCs

Some GUCs are only registered when the TSL (Time-Series License) module is loaded. These are defined during TSL initialization rather than in the core Apache-licensed module.

### TSL GUC Registration

```mermaid
graph TB
    subgraph "TSL Module Loading"
        TSL_INIT["ts_module_init()<br/>tsl/src/init.c:211"]
        REGISTER["DefineCustomStringVariable"]
        BLOOM_PREFIX["bloom1_column_prefix"]
    end
    
    subgraph "GUC Value"
        DEFAULT["default_bloom1_column_prefix<br/>Determined at build time"]
        RUNTIME["bloom1_column_prefix<br/>Read-only (PGC_INTERNAL)"]
    end
    
    TSL_INIT --> REGISTER
    DEFAULT --> REGISTER
    REGISTER --> RUNTIME
```

**TSL-Registered GUCs:**

| GUC Name | Type | Default | Purpose | Context |
|----------|------|---------|---------|---------|
| `bloom1_column_prefix` | string | build-dependent | Prefix for bloom filter metadata columns | INTERNAL (DEBUG: USERSET) |

The `bloom1_column_prefix` GUC is special because:
- Its default value depends on build-time hashing configuration
- It's read-only in production builds (`PGC_INTERNAL`)
- In debug builds, it can be changed for testing (`PGC_USERSET`)
- It determines which metadata columns are used for bloom filter sparse indexes

**Sources:** [tsl/src/init.c:233-256]()

## GUC Initialization Sequence

```mermaid
sequenceDiagram
    participant PG as PostgreSQL
    participant INIT as _PG_init
    participant GUC as _guc_init
    participant FEAT as Feature Flags
    participant TSL as TSL Module
    
    PG->>INIT: Load extension
    INIT->>GUC: Initialize GUCs
    
    Note over GUC: Define 80+ core GUCs
    GUC->>GUC: DefineCustomBoolVariable
    GUC->>GUC: DefineCustomIntVariable
    GUC->>GUC: DefineCustomEnumVariable
    GUC->>GUC: DefineCustomStringVariable
    
    GUC->>FEAT: Register feature flags
    FEAT->>FEAT: ts_feature_flag_add(FEATURE_HYPERTABLE)
    FEAT->>FEAT: ts_feature_flag_add(FEATURE_HYPERTABLE_COMPRESSION)
    FEAT->>FEAT: ts_feature_flag_add(FEATURE_CAGG)
    FEAT->>FEAT: ts_feature_flag_add(FEATURE_POLICY)
    
    Note over GUC: Set gucs_are_initialized = true
    
    alt TSL Module Available
        INIT->>TSL: Load TSL
        TSL->>TSL: ts_module_init()
        TSL->>TSL: Define bloom1_column_prefix
    end
```

**Initialization Steps:**

1. **PostgreSQL loads extension** via `_PG_init()` in Apache module
2. **Core GUC initialization** via `_guc_init()`:
   - Defines boolean GUCs (enable/disable flags)
   - Defines integer GUCs (limits and thresholds)
   - Defines enum GUCs (multi-value options)
   - Defines string GUCs (function names, intervals)
3. **Feature flag registration** via `ts_feature_flag_add()`
4. **Set initialization complete** flag to enable validation
5. **TSL module loaded** (if available) and defines TSL-specific GUCs

**Sources:** [src/guc.c:480-1457](), [tsl/src/init.c:206-259]()

## Common GUC Patterns and Interactions

### Master Switch Pattern

The `enable_optimizations` GUC acts as a master switch:
- When `false`, it disables most query optimizations
- Individual optimization GUCs are still checked
- Useful for debugging or comparing query plans

### Experimental Feature Pattern

Many new features use a GUC-gated rollout:
1. Feature added with GUC defaulting to `false`
2. Marked as "experimental" in documentation
3. After stabilization, default changes to `true`
4. Eventually, GUC may be removed (feature always on)

**Example:** `enable_direct_compress_insert`
- Added in 2.23.0 as experimental (default: `false`)
- Enables direct compression during INSERT operations
- Will be enabled by default once stabilized

### Compression Ratio Warning

When `enable_compression_ratio_warnings` is enabled and compression achieves poor ratios, warnings are logged to help users optimize their compression settings.

**Sources:** [src/guc.c:127-128]()

### Chunk Cache Interaction

The chunk cache GUCs interact to prevent thrashing:
- `max_cached_chunks_per_hypertable`: Total cache size
- `max_open_chunks_per_insert`: Active chunks during insert

If the insert limit exceeds the cache size, warnings are issued since it will cause cache eviction on every insert.

**Sources:** [src/guc.c:278-312]()

## Setting and Querying GUCs

### Setting GUCs

```sql
-- Server-wide (requires superuser, restart may be required)
ALTER SYSTEM SET timescaledb.enable_optimizations = true;

-- Session-level
SET timescaledb.enable_optimizations = true;

-- Transaction-level
BEGIN;
SET LOCAL timescaledb.enable_optimizations = false;
-- ... queries ...
COMMIT;

-- Function-level
CREATE FUNCTION my_function() RETURNS void AS $$
BEGIN
  -- function body
END;
$$ LANGUAGE plpgsql SET timescaledb.enable_optimizations = true;
```

### Querying GUCs

```sql
-- Show current value
SHOW timescaledb.enable_optimizations;

-- Show all TimescaleDB GUCs
SELECT name, setting, unit, context 
FROM pg_settings 
WHERE name LIKE 'timescaledb.%'
ORDER BY name;

-- Check feature flags
SHOW timescaledb.enable_hypertable_create;
SHOW timescaledb.enable_cagg_create;
```

### GUC Contexts

| Context | Description | Can be set by |
|---------|-------------|---------------|
| `PGC_SUSET` | Superuser only | Superuser via ALTER SYSTEM or postgresql.conf |
| `PGC_USERSET` | Any user | Any user via SET command |
| `PGC_SIGHUP` | Server reload | Requires server restart or reload |
| `PGC_INTERNAL` | Read-only | Cannot be changed |

**Sources:** [src/guc.c:480-1457]()

## Notable Recent GUC Changes

From the changelog, recent notable GUC additions and changes:

### Version 2.26.0
- **Added:** `enable_direct_compress_auto_segmentby` - Automatically determine segmentby columns for direct compress (default: true)
- **Added:** `direct_compress_segmentby_min_rows` - Minimum rows to consider auto-segmentby (default: 5000)
- **Added:** `direct_compress_segmentby_batch_size_limit` - Batch size limit for auto-segmentby analysis (default: 500)
- **Added:** `enable_compressed_merge` - Enable merging of compressed chunks (default: false)
- **Added:** `enable_cagg_sort_pushdown` - Push down sorts into CAGG plans (PG16+) (default: true)
- **Added:** `enable_cagg_rewrites` - Enable CAGG query rewrites (PG16+) (default: false)
- **Added:** `cagg_rewrites_debug_info` - Show debug info for CAGG rewrites (PG16+) (default: false)

### Version 2.25.0
- **Added:** `enable_direct_compress_on_cagg_refresh` - Direct compress during CAGG refresh (default: false)
- **Added:** `enable_columnarindexscan` - Return results directly from compression metadata (default: false, experimental)
- **Added:** `enable_qual_filtering` - Filter qualifiers on fully included chunks (default: true)

### Version 2.24.0
- **Added:** `direct_compress_copy_tuple_sort_limit` - Number of tuples to sort at once in COPY (default: 100000)
- **Added:** `direct_compress_insert_tuple_sort_limit` - Number of tuples to sort at once in INSERT (default: 30000)
- **Added:** `read_legacy_bloom1_v1` - Enable reading legacy bloom1 v1 sparse indexes (default: false)
- **Added:** `enable_in_memory_recompression` - Enable in-memory recompression (default: true)

### Version 2.23.0
- **Added:** `enable_direct_compress_insert` - Enable direct compression during INSERT (default: false)
- **Added:** `enable_direct_compress_insert_client_sorted` - Enable direct compress INSERT with presorted data (default: false)
- **Added:** `enable_direct_compress_insert_sort_batches` - Enable batch sorting during direct compress INSERT (default: true)

### Version 2.22.0
- **Added:** `enable_multikey_skip_scan` - Enable SkipScan for multiple distinct keys (default: true)
- **Added:** `enable_uuid_compression` - Enable UUID compression (default: false, changed to true in 2.23.0)

### Removed GUCs
- **2.25.0:** Removed timescaledb-tune specific GUCs that were no longer registered

**Sources:** [CHANGELOG.md:1-500]()

---

This configuration system provides fine-grained control over TimescaleDB's behavior, allowing users to tune performance, enable experimental features, and adapt the system to their specific workload requirements.

---

