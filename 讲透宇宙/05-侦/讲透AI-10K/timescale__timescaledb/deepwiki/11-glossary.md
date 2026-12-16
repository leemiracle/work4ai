<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [sql/CMakeLists.txt](sql/CMakeLists.txt)
- [sql/chunk_constraint.sql](sql/chunk_constraint.sql)
- [sql/ddl_api.sql](sql/ddl_api.sql)
- [sql/pre_install/tables.sql](sql/pre_install/tables.sql)
- [sql/updates/latest-dev.sql](sql/updates/latest-dev.sql)
- [sql/updates/reverse-dev.sql](sql/updates/reverse-dev.sql)
- [sql/util_internal_table_ddl.sql](sql/util_internal_table_ddl.sql)
- [sql/util_time.sql](sql/util_time.sql)
- [src/bgw/job.c](src/bgw/job.c)
- [src/bgw/job.h](src/bgw/job.h)
- [src/bgw/job_stat.c](src/bgw/job_stat.c)
- [src/bgw/job_stat.h](src/bgw/job_stat.h)
- [src/bgw/scheduler.c](src/bgw/scheduler.c)
- [src/chunk.c](src/chunk.c)
- [src/chunk.h](src/chunk.h)
- [src/chunk_constraint.c](src/chunk_constraint.c)
- [src/chunk_constraint.h](src/chunk_constraint.h)
- [src/cross_module_fn.c](src/cross_module_fn.c)
- [src/cross_module_fn.h](src/cross_module_fn.h)
- [src/dimension.c](src/dimension.c)
- [src/dimension.h](src/dimension.h)
- [src/dimension_slice.c](src/dimension_slice.c)
- [src/dimension_slice.h](src/dimension_slice.h)
- [src/guc.c](src/guc.c)
- [src/guc.h](src/guc.h)
- [src/hypercube.c](src/hypercube.c)
- [src/hypercube.h](src/hypercube.h)
- [src/hypertable.c](src/hypertable.c)
- [src/hypertable.h](src/hypertable.h)
- [src/hypertable_restrict_info.c](src/hypertable_restrict_info.c)
- [src/hypertable_restrict_info.h](src/hypertable_restrict_info.h)
- [src/planner/CMakeLists.txt](src/planner/CMakeLists.txt)
- [src/planner/expand_hypertable.c](src/planner/expand_hypertable.c)
- [src/planner/planner.c](src/planner/planner.c)
- [src/planner/planner.h](src/planner/planner.h)
- [src/ts_catalog/continuous_agg.c](src/ts_catalog/continuous_agg.c)
- [src/ts_catalog/continuous_agg.h](src/ts_catalog/continuous_agg.h)
- [src/ts_catalog/continuous_aggs_watermark.c](src/ts_catalog/continuous_aggs_watermark.c)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [test/expected/constraint.out](test/expected/constraint.out)
- [test/expected/partitioning.out](test/expected/partitioning.out)
- [test/expected/qual_filtering.out](test/expected/qual_filtering.out)
- [test/sql/constraint.sql](test/sql/constraint.sql)
- [test/sql/partitioning.sql](test/sql/partitioning.sql)
- [test/sql/qual_filtering.sql](test/sql/qual_filtering.sql)
- [test/src/bgw/scheduler_mock.c](test/src/bgw/scheduler_mock.c)
- [tsl/src/compression/api.c](tsl/src/compression/api.c)
- [tsl/src/compression/api.h](tsl/src/compression/api.h)
- [tsl/src/compression/compression.c](tsl/src/compression/compression.c)
- [tsl/src/compression/compression.h](tsl/src/compression/compression.h)
- [tsl/src/compression/recompress.c](tsl/src/compression/recompress.c)
- [tsl/src/continuous_aggs/CMakeLists.txt](tsl/src/continuous_aggs/CMakeLists.txt)
- [tsl/src/continuous_aggs/create.c](tsl/src/continuous_aggs/create.c)
- [tsl/src/continuous_aggs/invalidation.c](tsl/src/continuous_aggs/invalidation.c)
- [tsl/src/continuous_aggs/invalidation.h](tsl/src/continuous_aggs/invalidation.h)
- [tsl/src/continuous_aggs/invalidation_threshold.c](tsl/src/continuous_aggs/invalidation_threshold.c)
- [tsl/src/continuous_aggs/invalidation_threshold.h](tsl/src/continuous_aggs/invalidation_threshold.h)
- [tsl/src/continuous_aggs/materialize.c](tsl/src/continuous_aggs/materialize.c)
- [tsl/src/continuous_aggs/materialize.h](tsl/src/continuous_aggs/materialize.h)
- [tsl/src/continuous_aggs/options.c](tsl/src/continuous_aggs/options.c)
- [tsl/src/continuous_aggs/refresh.c](tsl/src/continuous_aggs/refresh.c)
- [tsl/src/continuous_aggs/refresh.h](tsl/src/continuous_aggs/refresh.h)
- [tsl/src/init.c](tsl/src/init.c)
- [tsl/src/nodes/CMakeLists.txt](tsl/src/nodes/CMakeLists.txt)
- [tsl/src/planner.c](tsl/src/planner.c)
- [tsl/test/expected/bgw_db_scheduler.out](tsl/test/expected/bgw_db_scheduler.out)
- [tsl/test/expected/bgw_db_scheduler_fixed.out](tsl/test/expected/bgw_db_scheduler_fixed.out)
- [tsl/test/isolation/specs/CMakeLists.txt](tsl/test/isolation/specs/CMakeLists.txt)
- [tsl/test/shared/expected/extension.out](tsl/test/shared/expected/extension.out)
- [tsl/test/sql/CMakeLists.txt](tsl/test/sql/CMakeLists.txt)
- [tsl/test/sql/bgw_db_scheduler.sql](tsl/test/sql/bgw_db_scheduler.sql)
- [tsl/test/sql/bgw_db_scheduler_fixed.sql](tsl/test/sql/bgw_db_scheduler_fixed.sql)
- [version.config](version.config)

</details>



This page provides definitions for key terms, jargon, abbreviations, and domain concepts specific to the TimescaleDB codebase. It aims to equip onboarding engineers with the necessary understanding to navigate the project's architecture and implementation details. Each entry includes a description, its significance within TimescaleDB, and pointers to relevant code files and functions.

## Hypertables

A **hypertable** is TimescaleDB's core abstraction for time-series data. It functions as a virtual table that automatically partitions data into smaller, more manageable PostgreSQL tables called "chunks" based on time and optionally other dimensions. Users interact with hypertables as if they were regular PostgreSQL tables, while TimescaleDB handles the underlying partitioning and data management.

Hypertables are defined by their schema, partitioning dimensions, and various configuration settings. They are stored in the TimescaleDB catalog.

*   **Code Pointers:**
    *   Definition and structure: [src/hypertable.h]()
    *   Implementation details: [src/hypertable.c]()
    *   Catalog table definition: [sql/pre_install/tables.sql]() (look for `_timescaledb_catalog.hypertable`)
    *   Permissions checks: `ts_hypertable_permissions_check` [src/hypertable.c:117-129]()

## Chunks

**Chunks** are the physical PostgreSQL tables that store data for a hypertable. When data is inserted into a hypertable, TimescaleDB automatically routes it to the appropriate chunk based on the partitioning key (typically time). This partitioning strategy improves query performance by allowing TimescaleDB to prune irrelevant chunks and only scan the necessary data. Chunks also facilitate efficient data lifecycle management, such as compression and retention policies.

*   **Code Pointers:**
    *   Definition and structure: [src/chunk.h]()
    *   Implementation details: [src/chunk.c]()
    *   Catalog table definition: [sql/pre_install/tables.sql]() (look for `_timescaledb_catalog.chunk`)
    *   Chunk creation: `ts_chunk_create` [src/chunk.c:98]()
    *   Chunk status management: `ts_chunk_add_status` [src/chunk.c:101]()

## Dimensions

**Dimensions** define the partitioning strategy for a hypertable. TimescaleDB supports two types of dimensions:

1.  **Time Dimensions:** The primary partitioning key, typically a timestamp column. Data is partitioned into chunks based on time intervals.
2.  **Space Dimensions:** Optional additional partitioning keys, which can be any data type. These further subdivide chunks created by time dimensions, allowing for more granular partitioning.

*   **Code Pointers:**
    *   Definition and structure: [src/dimension.h]()
    *   Implementation details: [src/dimension.c]()
    *   Catalog table definition: [sql/pre_install/tables.sql]() (look for `_timescaledb_catalog.dimension`)
    *   Dimension slice management: [src/dimension_slice.c](), [src/dimension_slice.h]()

## Continuous Aggregates (CAGGs)

**Continuous Aggregates** are TimescaleDB's implementation of materialized views that are incrementally updated. They allow users to pre-compute aggregate data (e.g., averages, sums) over time-series data, significantly speeding up analytical queries. CAGGs are automatically refreshed in the background as new data arrives in the underlying hypertable.

*   **Code Pointers:**
    *   Creation logic: [tsl/src/continuous_aggs/create.c]()
    *   Refresh mechanism: [tsl/src/continuous_aggs/refresh.c]()
    *   Catalog table definition: [src/ts_catalog/continuous_agg.h](), [src/ts_catalog/continuous_agg.c]() (look for `_timescaledb_catalog.continuous_agg`)
    *   Watermark management: [sql/updates/latest-dev.sql:5-66]()

### Continuous Aggregate Refresh Process

The refresh process for continuous aggregates involves several steps to ensure data consistency and efficiency.

```mermaid
graph TD
    A[Start Refresh Policy/Manual Refresh] --> B{Check Invalidation Log};
    B -- No Invalidations --> C[Emit Up-to-Date Notice];
    B -- Invalidations Exist --> D[Compute Inscribed Bucketed Refresh Window];
    D --> E[Execute Refresh Query];
    E --> F[Update Watermark];
    F --> G[End Refresh];

    subgraph Invalidation System
        H[Raw Hypertable Data Change] --> I[Log Invalidation Range];
        I --> B;
    end

    subgraph Refresh Execution
        E -- SPI Context Setup --> E1[Set GUCs for Decompression];
        E1 --> E2[Execute SQL INSERT/MERGE INTO];
        E2 --> E3[Reset GUCs];
    end
```

Sources: [tsl/src/continuous_aggs/refresh.c](), [sql/updates/latest-dev.sql:5-66]()

## Compression

TimescaleDB offers columnar **compression** for hypertables, which can drastically reduce storage space and improve query performance for analytical workloads. When a chunk is compressed, its data is transformed from a row-oriented format to a columnar format, and various compression algorithms are applied to individual columns.

*   **Code Pointers:**
    *   Core compression logic: [tsl/src/compression/compression.c]()
    *   Compression algorithms: [tsl/src/compression/compression.c:66-74]() (e.g., `ARRAY`, `DICTIONARY`, `GORILLA`, `DELTADELTA`, `BOOL`, `NULL`, `UUID`)
    *   Compression settings: [sql/pre_install/tables.sql]() (look for `_timescaledb_catalog.compression_settings`)
    *   Truncate behavior: `ts_guc_compress_truncate_behaviour` [src/guc.c:127]()
    *   Sparse index bloom filters: [sql/updates/latest-dev.sql:88-155]()

### Compression Algorithms

TimescaleDB employs various compression algorithms, each suited for different data types and patterns.

```mermaid
graph TD
    A[Data Type] --> B{Compression Algorithm};

    subgraph Algorithms
        B -- Numeric/Timestamp --> C[DeltaDelta];
        B -- Numeric/Timestamp --> D[Gorilla];
        B -- Text/Categorical --> E[Dictionary];
        B -- Arrays --> F[Array];
        B -- Booleans --> G[Bool];
        B -- UUIDs --> H[UUID];
        B -- Nullable Columns --> I[Null];
    end

    C[DeltaDelta] --> J[Efficient for sequential, incremental data];
    D[Gorilla] --> K[Optimized for floating-point values];
    E[Dictionary] --> L[Maps repeating values to integers];
    F[Array] --> M[Compresses arrays of values];
    G[Bool] --> N[Bit-packed storage for boolean values];
    H[UUID] --> O[Specialized compression for UUIDs];
    I[Null] --> P[Optimized for columns with many NULLs];
```

Sources: [tsl/src/compression/compression.c:66-74]()

## Background Workers (BGWs)

TimescaleDB utilizes PostgreSQL's **Background Worker** (BGW) infrastructure to perform asynchronous tasks, such as continuous aggregate refreshes, data retention policies, and compression policies. These workers run independently of client sessions, ensuring that maintenance operations do not block user queries.

*   **Code Pointers:**
    *   Job management: [src/bgw/job.c](), [src/bgw/job.h]()
    *   Scheduler: [src/bgw/scheduler.c]()
    *   Job statistics: [src/bgw/job_stat.c]()
    *   Policy definitions: [src/bgw_policy/policy.h]()

## Query Planner Enhancements

TimescaleDB extends PostgreSQL's query planner to optimize queries against hypertables. Key enhancements include:

*   **Hypertable Expansion:** The planner transforms queries against hypertables into queries against their underlying chunks.
*   **Chunk Pruning/Exclusion:** Based on query predicates (especially time-based filters), the planner identifies and excludes chunks that do not contain relevant data, significantly reducing the amount of data to scan.
*   **Custom Plan Nodes:** TimescaleDB introduces specialized plan nodes like `ChunkAppend`, `ConstraintAwareAppend`, `ColumnarScan`, and `ColumnarIndexScan` to handle hypertable-specific operations and leverage columnar storage.
*   **Skip Scan:** An optimization that allows the planner to skip over large portions of an index or table when searching for specific values, particularly useful for `DISTINCT` aggregates and `GROUP BY` clauses.

*   **Code Pointers:**
    *   Planner entry point: [src/planner/planner.c]()
    *   Hypertable expansion: [src/planner/expand_hypertable.c]()
    *   Chunk exclusion: `ts_guc_enable_runtime_exclusion` [src/guc.c:87](), `ts_guc_enable_constraint_exclusion` [src/guc.c:88]()
    *   ColumnarScan: `ts_guc_enable_columnarscan` [src/guc.c:137]()
    *   Skip Scan: `ts_guc_enable_skip_scan` [src/guc.c:141](), `ts_guc_enable_skip_scan_for_distinct_aggregates` [src/guc.c:143]()

## GUCs (Grand Unified Configuration)

**GUCs** are PostgreSQL's configuration parameters that can be set at various levels (server, database, user, session). TimescaleDB introduces its own set of GUCs to control its behavior, enable/disable features, and fine-tune performance.

*   **Code Pointers:**
    *   GUC definitions and registration: [src/guc.c](), [src/guc.h]()
    *   Examples: `ts_guc_enable_direct_compress_copy` [src/guc.c:68](), `ts_guc_enable_optimizations` [src/guc.c:81]()

## Catalog

The **TimescaleDB Catalog** is a set of internal PostgreSQL tables that store metadata about hypertables, chunks, dimensions, continuous aggregates, compression settings, and background jobs. This metadata is crucial for TimescaleDB to manage its objects and optimize queries.

*   **Code Pointers:**
    *   Catalog table definitions: [sql/pre_install/tables.sql]()
    *   Catalog access functions: [src/ts_catalog/catalog.h]()
    *   Continuous aggregate catalog: [src/ts_catalog/continuous_agg.c]()

## Cross-Module Functions (CMF)

**Cross-Module Functions (CMF)** provide a mechanism for the Apache-licensed core of TimescaleDB to call functions implemented in the Timescale License (TSL) licensed parts of the extension. This system allows for architectural separation and enables the core to remain open-source while offering advanced features under a commercial license.

*   **Code Pointers:**
    *   CMF registration and dispatch: [src/cross_module_fn.c](), [src/cross_module_fn.h]()
    *   Example usage: `ts_chunk_attach_osm_table_chunk` [src/chunk.c:94]()

## Update Scripts

**Update Scripts** are SQL files generated during the build process that facilitate upgrading TimescaleDB between different versions. These scripts contain DDL (Data Definition Language) and DML (Data Manipulation Language) statements necessary to migrate the TimescaleDB catalog and other internal structures to the new version.

*   **Code Pointers:**
    *   CMake logic for generating update scripts: [sql/CMakeLists.txt:11-67]()
    *   Latest development update script: [sql/updates/latest-dev.sql]()
    *   Reverse (downgrade) script: [sql/updates/reverse-dev.sql]()
    *   Version configuration: [version.config]()

### Update Script Generation Process

The build system uses CMake to generate a series of SQL update scripts. These scripts are crucial for ensuring a smooth upgrade path for TimescaleDB installations.

```mermaid
graph TD
    A[version.config] --> B{Read Current and Previous Versions};
    B --> C[sql/CMakeLists.txt];
    C --> D[Identify MOD_FILES];
    D --> E[Generate Versioned Files];
    E --> F[Concatenate Files for Install Script];
    E --> G[Concatenate Files for Update Scripts];
    G --> H[Create Update Scripts for Each Version Path];
    C --> I[Generate Downgrade Script (if enabled)];

    subgraph Generated Files
        F --> J[timescaledb--<version>.sql];
        H --> K[updates/<old_version>--<new_version>.sql];
        I --> L[reverse-dev.sql];
    end
```

Sources: [version.config](), [sql/CMakeLists.txt](), [sql/updates/latest-dev.sql](), [sql/updates/reverse-dev.sql]()