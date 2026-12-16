<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.unreleased/pr_9610](.unreleased/pr_9610)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [bootstrap](bootstrap)
- [docs/StyleGuide.md](docs/StyleGuide.md)
- [scripts/docker-run-tests.sh](scripts/docker-run-tests.sh)
- [scripts/run_sql.sh](scripts/run_sql.sh)
- [scripts/ts_dump.sh](scripts/ts_dump.sh)
- [scripts/ts_restore.sh](scripts/ts_restore.sh)
- [sql/CMakeLists.txt](sql/CMakeLists.txt)
- [sql/pre_install/tables.sql](sql/pre_install/tables.sql)
- [sql/updates/latest-dev.sql](sql/updates/latest-dev.sql)
- [sql/updates/reverse-dev.sql](sql/updates/reverse-dev.sql)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/build-defs.cmake](src/build-defs.cmake)
- [src/cache.c](src/cache.c)
- [src/cache.h](src/cache.h)
- [src/cross_module_fn.c](src/cross_module_fn.c)
- [src/cross_module_fn.h](src/cross_module_fn.h)
- [src/init.c](src/init.c)
- [tsl/src/CMakeLists.txt](tsl/src/CMakeLists.txt)
- [tsl/src/build-defs.cmake](tsl/src/build-defs.cmake)
- [tsl/src/init.c](tsl/src/init.c)
- [tsl/test/shared/expected/extension.out](tsl/test/shared/expected/extension.out)
- [tsl/test/src/CMakeLists.txt](tsl/test/src/CMakeLists.txt)
- [version.config](version.config)

</details>



TimescaleDB is a PostgreSQL extension that transforms PostgreSQL into a high-performance time-series database. It provides automatic partitioning (hypertables and chunks), columnar compression, continuous aggregates, and time-series-specific query optimizations while maintaining full SQL compatibility and leveraging PostgreSQL's reliability and ecosystem.

This page provides a high-level overview of TimescaleDB's architecture and core subsystems. For detailed information about specific components, see:
- [Extension Architecture and License Model](#1.1)
- [Key Concepts and Data Model](#1.2)
- [PostgreSQL Integration Points](#1.3)

## What is TimescaleDB

TimescaleDB extends PostgreSQL by:
- **Automatic partitioning**: Converting tables into hypertables that automatically partition data into chunks.
- **Columnar compression**: Storing data in compressed columnar format with 90%+ space reduction.
- **Continuous aggregates**: Materialized views with incremental refresh for time-series aggregations.
- **Time-series optimizations**: Custom query planner nodes and execution strategies like `ColumnarScan` and `SkipScan` [CHANGELOG.md:80-90]().
- **Background jobs**: Automated policies for compression, retention, and aggregate refresh.

The extension integrates with PostgreSQL through three primary hook points: `ProcessUtility` (DDL interception), planner hooks (query optimization), and executor hooks (runtime enhancements).

**Sources:** [src/process_utility.c:1-100](), [src/init.c:1-147](), [CMakeLists.txt:1-100]()

## Extension Architecture Layers

TimescaleDB is built in two layers with different licensing models:

### Apache-Licensed Core
The core module (`timescaledb.so`) provides fundamental functionality:
- Hypertable and chunk management via `_timescaledb_catalog` tables.
- Multi-dimensional partitioning with hypercubes and dimension slices.
- Basic query planning enhancements (constraint-aware append).

### TSL-Licensed Advanced Features
The TSL module (`timescaledb-tsl.so`) implements advanced features:
- **Compression**: Using algorithms like `DeltaDelta`, `Gorilla`, `Dictionary`, and `Array` [tsl/src/init.c:19-24]().
- **Continuous Aggregates**: With invalidation tracking and incremental refresh [tsl/src/init.c:30-36]().
- **Vectorized Execution**: Evaluation of functions directly on columnar arguments [CHANGELOG.md:86-87]().
- **Cross-Module Dispatch**: The TSL module integrates through the `CrossModuleFunctions` struct [tsl/src/init.c:70-185]().

For details, see [Extension Architecture and License Model](#1.1).

**Sources:** [tsl/src/init.c:50-185](), [src/cross_module_fn.c:1-100](), [src/cross_module_fn.h:41-185]()

## System Initialization and Module Loading

```mermaid
sequenceDiagram
    participant PG as "PostgreSQL"
    participant Init as "_PG_init()<br/>(src/init.c)"
    participant Core as "Core Subsystems"
    participant CrossMod as "ts_cm_functions<br/>(src/cross_module_fn.c)"
    participant TSL as "TSL Module<br/>(tsl/src/init.c)"
    
    PG->>Init: Load extension
    Init->>Core: _cache_init()
    Init->>Core: _planner_init()
    Init->>Core: _process_utility_init()
    Init->>CrossMod: Initialize ts_cm_functions<br/>with default error stubs
    
    alt TSL License Present
        Init->>TSL: Load timescaledb-tsl
        TSL->>CrossMod: Redirect ts_cm_functions<br/>to tsl_cm_functions
    end
    
    Init->>PG: Register callbacks
```

The initialization sequence ensures that core functionality is always available, while TSL features are loaded conditionally. The `CrossModuleFunctions` struct contains function pointers that point to error stubs (Apache-only) or actual implementations (TSL-enabled) [src/cross_module_fn.c:115-125]().

**Sources:** [src/init.c:94-133](), [src/cross_module_fn.c:217-230](), [tsl/src/init.c:70-185]()

## Core Data Structures and Catalog

TimescaleDB maintains its metadata in the `_timescaledb_catalog` schema [sql/pre_install/tables.sql:42-141]():

| Catalog Table | Purpose | Key Fields |
|---------------|---------|------------|
| `hypertable` | Hypertable definitions | `id`, `schema_name`, `table_name`, `compression_state` |
| `dimension` | Partitioning dimensions | `hypertable_id`, `column_name`, `interval_length` |
| `chunk` | Chunk metadata | `id`, `hypertable_id`, `compressed_chunk_id` |
| `dimension_slice` | Partition ranges | `dimension_id`, `range_start`, `range_end` |
| `bgw_job` | Background job definitions | `id`, `proc_schema`, `proc_name` |

**Sources:** [sql/pre_install/tables.sql:42-141](), [src/cross_module_fn.h:33-40]()

## Hypertable and Chunk Architecture

Hypertables are virtual tables that automatically partition data into physical `chunk` tables based on time (open dimensions) or space (closed dimensions) [sql/pre_install/tables.sql:11-37]().

```mermaid
graph TB
    HT["Hypertable<br/>(src/cross_module_fn.h: Hypertable)"]
    HS["Hyperspace<br/>(src/dimension.h: Hyperspace)"]
    DIM["Dimension<br/>(src/dimension.h: Dimension)"]
    
    CHUNK["Chunk<br/>(src/cross_module_fn.h: Chunk)"]
    HC["Hypercube<br/>(src/hypercube.h: Hypercube)"]
    SLICE["DimensionSlice<br/>(src/dimension_slice.h: DimensionSlice)"]
    
    HT --> HS
    HS --> DIM
    HT --> CHUNK
    CHUNK --> HC
    HC --> SLICE
    SLICE -.ref.-> DIM
```

For details, see [Key Concepts and Data Model](#1.2).

**Sources:** [sql/pre_install/tables.sql:11-37](), [src/cross_module_fn.h:33-34](), [src/dimension.h:30-37]()

## Data Lifecycle and Query Processing

1. **Ingestion**: Data enters via the hypertable. The `ChunkInsertState` routes tuples to the correct chunk [src/cross_module_fn.h:35]().
2. **Maintenance**: Background workers (`bgw_job`) execute policies for retention or compression [tsl/src/init.c:77-92]().
3. **Compression**: Chunks are converted to columnar format using TSL algorithms [tsl/src/init.c:138-171]().
4. **Querying**: The planner uses chunk pruning to exclude irrelevant chunks and custom scan nodes like `ColumnarScan` for compressed data [CHANGELOG.md:80-90]().

## PostgreSQL Hook Integration Points

TimescaleDB integrates deeply with PostgreSQL through standard hooks:
- `ProcessUtility_hook`: Intercepts DDL like `CREATE TABLE` or `ALTER TABLE` to handle hypertables [tsl/src/init.c:167-168]().
- `planner_hook`: Enhances query planning for chunk exclusion and custom path generation [tsl/src/init.c:72-78]().
- `ExecutorStart/Run/End_hooks`: Manages custom node execution and telemetry.

For details, see [PostgreSQL Integration Points](#1.3).

**Sources:** [src/process_utility.c:103-134](), [tsl/src/init.c:72-78]()

## Build System and Updates

The build system uses CMake to detect PostgreSQL environments and generate version-specific SQL scripts [CMakeLists.txt:78-86]().

- **Version Management**: Version info is stored in `version.config` [version.config:1-3]().
- **Update Paths**: CMake generates migration scripts using the `MOD_FILES` list to ensure consistent upgrades [sql/CMakeLists.txt:11-67]().
- **License Control**: The `APACHE_ONLY` flag determines whether TSL components are compiled [CMakeLists.txt:11-12]().

**Sources:** [CMakeLists.txt:1-100](), [sql/CMakeLists.txt:11-67](), [version.config:1-3]()

---

