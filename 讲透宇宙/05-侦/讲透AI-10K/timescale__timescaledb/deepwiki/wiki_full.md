# Page: Overview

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

# Page: Extension Architecture and License Model

# Extension Architecture and License Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9604](.unreleased/pr_9604)
- [.unreleased/pr_9610](.unreleased/pr_9610)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [sql/CMakeLists.txt](sql/CMakeLists.txt)
- [sql/comment_apache.sql](sql/comment_apache.sql)
- [sql/comment_tsl.sql](sql/comment_tsl.sql)
- [sql/pre_install/tables.sql](sql/pre_install/tables.sql)
- [sql/updates/latest-dev.sql](sql/updates/latest-dev.sql)
- [sql/updates/reverse-dev.sql](sql/updates/reverse-dev.sql)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/build-defs.cmake](src/build-defs.cmake)
- [src/cache.c](src/cache.c)
- [src/cache.h](src/cache.h)
- [src/cache_invalidate.c](src/cache_invalidate.c)
- [src/cross_module_fn.c](src/cross_module_fn.c)
- [src/cross_module_fn.h](src/cross_module_fn.h)
- [src/extension.c](src/extension.c)
- [src/extension.h](src/extension.h)
- [src/extension_utils.c](src/extension_utils.c)
- [src/init.c](src/init.c)
- [src/loader/bgw_launcher.c](src/loader/bgw_launcher.c)
- [src/loader/bgw_launcher.h](src/loader/bgw_launcher.h)
- [src/loader/loader.c](src/loader/loader.c)
- [test/expected/bgw_launcher.out](test/expected/bgw_launcher.out)
- [test/expected/loader-oss.out](test/expected/loader-oss.out)
- [test/expected/loader-tsl.out](test/expected/loader-tsl.out)
- [test/sql/bgw_launcher.sql](test/sql/bgw_launcher.sql)
- [test/sql/include/bgw_launcher_utils.sql](test/sql/include/bgw_launcher_utils.sql)
- [test/sql/include/bgw_launcher_utils_cleanup.sql](test/sql/include/bgw_launcher_utils_cleanup.sql)
- [test/sql/loader.sql.in](test/sql/loader.sql.in)
- [test/sql/loader/CMakeLists.txt](test/sql/loader/CMakeLists.txt)
- [test/sql/loader/timescaledb_osm--mock-1.sql](test/sql/loader/timescaledb_osm--mock-1.sql)
- [test/sql/loader/timescaledb_osm.control](test/sql/loader/timescaledb_osm.control)
- [test/src/loader/CMakeLists.txt](test/src/loader/CMakeLists.txt)
- [test/src/loader/init.c](test/src/loader/init.c)
- [timescaledb.control.in](timescaledb.control.in)
- [tsl/CMakeLists.txt](tsl/CMakeLists.txt)
- [tsl/src/CMakeLists.txt](tsl/src/CMakeLists.txt)
- [tsl/src/build-defs.cmake](tsl/src/build-defs.cmake)
- [tsl/src/init.c](tsl/src/init.c)
- [tsl/test/expected/bgw_scheduler_restart.out](tsl/test/expected/bgw_scheduler_restart.out)
- [tsl/test/shared/expected/extension.out](tsl/test/shared/expected/extension.out)
- [tsl/test/sql/bgw_scheduler_restart.sql](tsl/test/sql/bgw_scheduler_restart.sql)
- [tsl/test/src/CMakeLists.txt](tsl/test/src/CMakeLists.txt)
- [version.config](version.config)

</details>



## Purpose and Scope

This document explains the architectural separation between Apache-licensed core functionality and TSL (Timescale License) features in TimescaleDB, focusing on the `CrossModuleFunctions` dispatch system that enables this dual-license model. It covers how the extension loads, how function calls are routed based on which modules are available, and how the build system maintains this separation.

For details on specific core features like hypertables and chunks, see [Key Concepts and Data Model](#1.2). For information on how TimescaleDB integrates with PostgreSQL through hooks, see [PostgreSQL Integration Points](#1.3).

## Architectural Overview

TimescaleDB is implemented as a PostgreSQL extension with a multi-module architecture. The core extension loading is handled by a loader that manages versioned shared libraries:

1. **Apache-licensed core** (`src/`) - Always loaded, contains fundamental hypertable and chunk management.
2. **TSL module** (`tsl/`) - Optional, contains advanced features like compression, continuous aggregates, and multi-column bloom filters.

The modules communicate through a function pointer dispatch system called `CrossModuleFunctions`, which allows the Apache core to call TSL features when available, or return errors when they are not.

**Diagram: Extension Module Architecture**

```mermaid
graph TB
    subgraph "PostgreSQL Process"
        PG["PostgreSQL Server"]
        
        subgraph "Apache Core Module [timescaledb.so]"
            INIT["_PG_init()<br/>(src/loader/loader.c)"]
            CM_PTR["ts_cm_functions pointer<br/>(src/cross_module_fn.c)"]
            DEFAULT["ts_cm_functions_default<br/>Default implementations"]
            CORE["Core Features:<br/>- Hypertables<br/>- Chunks<br/>- Dimensions"]
        end
        
        subgraph "TSL Module [timescaledb-tsl.so]"
            TSL_INIT["_PG_init()<br/>(tsl/src/init.c)"]
            TSL_FUNCS["tsl_cm_functions<br/>TSL implementations"]
            TSL_FEATURES["TSL Features:<br/>- Compression<br/>- Continuous Aggregates<br/>- Vectorized Aggregation"]
        end
    end
    
    PG -->|"Load extension"| INIT
    INIT --> CM_PTR
    CM_PTR -->|"Initially points to"| DEFAULT
    INIT -->|"Enables TSL loading"| TSL_INIT
    TSL_INIT -->|"Overrides pointer"| CM_PTR
    CM_PTR -.->|"Now points to"| TSL_FUNCS
    
    CORE -->|"Calls via pointer"| CM_PTR
    DEFAULT -.->|"Returns error"| CORE
    TSL_FUNCS -->|"Implements"| TSL_FEATURES
```

Sources: [src/loader/loader.c:46-80](), [src/cross_module_fn.c:18-23](), [tsl/src/init.c:60-70]()

## License Model

TimescaleDB uses a dual-license approach to provide both open-source and commercially-licensed features. The build system supports an `APACHE_ONLY` option to completely exclude TSL code at compile time.

| License | Module | Features | Source Directory |
|---------|--------|----------|-----------------|
| **Apache 2.0** | Core | Hypertables, chunks, basic partitioning, query planner hooks | `src/` |
| **Timescale License (TSL)** | TSL | Compression, continuous aggregates, background policies, vectorized queries | `tsl/` |

The license is controlled by the GUC variable `timescaledb.license`. If the TSL module is missing or the license is set to Apache, querying compressed chunks will result in an error [CHANGELOG.md:22-22]().

Sources: [CMakeLists.txt:11-11](), [src/cross_module_fn.c:115-125](), [tsl/src/init.c:52-54]()

## CrossModuleFunctions Dispatch System

The `CrossModuleFunctions` struct is the central architectural pattern that enables the dual-license model. It contains function pointers for all TSL features, allowing the Apache core to call TSL functionality without directly linking to it.

**Diagram: CrossModuleFunctions Dispatch Mechanism**

```mermaid
graph LR
    subgraph "Apache Core Code"
        CALL["User calls ts_compress_chunk()"]
        DISPATCH["ts_cm_functions->compress_chunk(fcinfo)"]
    end
    
    subgraph "Function Pointer"
        PTR["ts_cm_functions<br/>(global pointer)"]
    end
    
    subgraph "Apache Mode"
        DEFAULT_IMPL["error_no_default_fn_pg_community()<br/>(src/cross_module_fn.c:160)"]
        ERROR["Throws ERROR:<br/>'functionality not supported'"]
    end
    
    subgraph "TSL Mode"
        TSL_IMPL["tsl_compress_chunk()<br/>(tsl/src/init.c:169)"]
        FEATURE["Executes TSL logic"]
    end
    
    CALL --> DISPATCH
    DISPATCH --> PTR
    PTR -->|"Apache only"| DEFAULT_IMPL
    PTR -->|"TSL loaded"| TSL_IMPL
    DEFAULT_IMPL --> ERROR
    TSL_IMPL --> FEATURE
```

Sources: [src/cross_module_fn.h:41-187](), [src/cross_module_fn.c:18-23](), [tsl/src/init.c:70-198]()

### CrossModuleFunctions Structure

The `CrossModuleFunctions` struct is defined in [src/cross_module_fn.h:41-187]() and includes:

- **Background worker policies**: `policy_compression_add`, `policy_retention_add`, etc. [src/cross_module_fn.h:43-58]()
- **Compression API**: `compress_chunk`, `decompress_chunk`, and specific algorithm appenders [src/cross_module_fn.h:123-161]()
- **Continuous Aggregates**: `continuous_agg_refresh`, `continuous_agg_validate_query` [src/cross_module_fn.h:99-112]()
- **Query Planner**: `tsl_postprocess_plan`, `create_upper_paths_hook` [src/cross_module_fn.h:74-94]()

### Default Implementations (Apache-Only Mode)

When the TSL module is not loaded, `ts_cm_functions` points to `ts_cm_functions_default` [src/cross_module_fn.c:231-398](). These default implementations typically trigger a `FEATURE_NOT_SUPPORTED` error:

- `error_no_default_fn_community()`: Standard error message pointing to documentation [src/cross_module_fn.c:115-125]().
- `error_no_default_fn_pg_community()`: Specifically for SQL-callable functions using `PG_FUNCTION_ARGS` [src/cross_module_fn.c:160-171]().

Special handling exists for I/O functions like `compressed_data_in` and `compressed_data_out`. They attempt to load the TSL module before failing, which is necessary for replication workers [src/cross_module_fn.c:190-216]().

### TSL Implementations

The TSL module defines its own registry `tsl_cm_functions` in [tsl/src/init.c:70-198](). It maps the generic pointers to TSL-specific logic:

- `.compress_chunk = tsl_compress_chunk` [tsl/src/init.c:169]()
- `.continuous_agg_refresh = continuous_agg_refresh` [tsl/src/init.c:125]()
- `.tsl_postprocess_plan = tsl_postprocess_plan` [tsl/src/init.c:121]()

## Module Loading Sequence

The loading process is orchestrated by the `loader.c` module, which is part of the core extension.

**Diagram: Extension Loading Sequence**

```mermaid
sequenceDiagram
    participant PG as PostgreSQL
    participant Loader as loader.c
    participant Apache as Apache Core
    participant TSL as TSL Module
    
    PG->>Loader: _PG_init()
    Loader->>Loader: Register post_parse_analyze_hook
    
    Note over Loader,Apache: On first command...
    Loader->>Loader: extension_check()
    Loader->>Apache: Load versioned core (e.g., timescaledb-2.26.4.so)
    Apache->>Apache: ts_cm_functions = &ts_cm_functions_default
    
    alt TSL License and Module Present
        Loader->>TSL: Load TSL (e.g., timescaledb-tsl-2.26.4.so)
        TSL->>TSL: _PG_init()
        TSL->>Apache: ts_cm_functions = &tsl_cm_functions
    else Apache Only
        Note over Apache: Remains pointing to defaults
    end
```

Sources: [src/loader/loader.c:46-80](), [src/loader/loader.c:138-165](), [tsl/src/init.c:60-70]()

## Build System Architecture

The build system is based on CMake and manages the separation of the two modules.

### Key Build Components

- **Version Configuration**: `version.config` defines the current version (e.g., `2.27.0-dev`) and the `previous_version` for upgrade path generation [version.config:1-3]().
- **SQL Script Generation**: `sql/CMakeLists.txt` handles the creation of the installation script (`timescaledb--<version>.sql`) and update scripts from every historical version listed in `MOD_FILES` [sql/CMakeLists.txt:1-67]().
- **Module Pathnames**: The system generates specific pathnames for the core (`$libdir/timescaledb-<version>`) and TSL (`$libdir/timescaledb-tsl-<version>`) modules [sql/CMakeLists.txt:73-82]().

### Upgrade and Downgrade Support

TimescaleDB maintains a complex web of update scripts. The `MOD_FILES` variable in [sql/CMakeLists.txt:11-67]() lists all supported version transitions. The build system can also generate downgrade scripts using `reverse-dev.sql` to ensure compatibility during development [sql/CMakeLists.txt:84-99]().

Sources: [CMakeLists.txt:88-102](), [sql/CMakeLists.txt:1-82](), [sql/updates/latest-dev.sql:1-67]()

## Summary of Key Entities

| Entity | Role | Location |
|--------|------|----------|
| `CrossModuleFunctions` | Struct defining the interface between modules | [src/cross_module_fn.h:41]() |
| `ts_cm_functions` | Global pointer to the active implementation registry | [src/cross_module_fn.c:22]() |
| `ts_cm_functions_default` | Apache-licensed error-returning implementations | [src/cross_module_fn.c:231]() |
| `tsl_cm_functions` | TSL-licensed feature implementations | [tsl/src/init.c:70]() |
| `loader_present` | Flag indicating if the versioned extension is loaded | [src/loader/loader.c:103]() |

Sources: [src/cross_module_fn.h:41-187](), [src/cross_module_fn.c:18-398](), [tsl/src/init.c:70-198]()

---

# Page: Key Concepts and Data Model

# Key Concepts and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/ddl_api.sql](sql/ddl_api.sql)
- [src/chunk.c](src/chunk.c)
- [src/chunk.h](src/chunk.h)
- [src/chunk_constraint.c](src/chunk_constraint.c)
- [src/chunk_constraint.h](src/chunk_constraint.h)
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
- [src/ts_catalog/continuous_agg.c](src/ts_catalog/continuous_agg.c)
- [src/ts_catalog/continuous_agg.h](src/ts_catalog/continuous_agg.h)
- [src/ts_catalog/continuous_aggs_watermark.c](src/ts_catalog/continuous_aggs_watermark.c)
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
- [tsl/test/isolation/specs/CMakeLists.txt](tsl/test/isolation/specs/CMakeLists.txt)
- [tsl/test/sql/CMakeLists.txt](tsl/test/sql/CMakeLists.txt)

</details>



## Purpose and Scope

This page introduces the fundamental data model concepts that underpin TimescaleDB's time-series database functionality. It covers the core abstractions—hypertables, chunks, dimensions, continuous aggregates, and compression—and explains how they relate to each other and to the underlying PostgreSQL storage layer.

For details on how TimescaleDB integrates with PostgreSQL through hooks and extensions, see [PostgreSQL Integration Points](1.3). For operational details on creating and managing hypertables and chunks, see [Hypertables and Chunks](2).

---

## Core Data Model Overview

TimescaleDB implements a multi-tiered data model where a single logical table (hypertable) is transparently partitioned into multiple physical tables (chunks) based on time and/or space dimensions. This partitioning is tracked through a metadata catalog, with optional features like compression and continuous aggregates built on top.

**Conceptual Architecture**

```mermaid
graph TB
    subgraph "User View"
        HT["Hypertable (Logical Table)"]
    end
    
    subgraph "Metadata Catalog (_timescaledb_catalog)"
        HT_META["hypertable table"]
        DIM_META["dimension table"]
        CHUNK_META["chunk table"]
        SLICE_META["dimension_slice table"]
        CONSTRAINT_META["chunk_constraint table"]
    end
    
    subgraph "Physical Storage"
        C1["Chunk 1 (_hyper_X_Y_chunk)"]
        C2["Chunk 2 (_hyper_X_Y_chunk)"]
        C3["Chunk N (_hyper_X_Y_chunk)"]
    end
    
    subgraph "Optional Features (TSL)"
        COMP["Compressed Chunks"]
        CAGG["Continuous Aggregates"]
    end
    
    HT -->|"described by"| HT_META
    HT_META -->|"has"| DIM_META
    HT -->|"partitioned into"| C1
    HT -->|"partitioned into"| C2
    HT -->|"partitioned into"| C3
    
    C1 -->|"metadata in"| CHUNK_META
    C2 -->|"metadata in"| CHUNK_META
    C3 -->|"metadata in"| CHUNK_META
    
    CHUNK_META -->|"bounded by"| SLICE_META
    SLICE_META -->|"defines"| CONSTRAINT_META
    DIM_META -->|"sliced into"| SLICE_META
    
    C1 -.->|"can be compressed to"| COMP
    HT -.->|"can have"| CAGG
```

**Sources:** [src/hypertable.h:42-50](), [src/chunk.h:62-77](), [src/dimension.h:23-86]()

---

## Hypertables: The Logical Abstraction

A **hypertable** is TimescaleDB's core abstraction: a single logical table that behaves like a normal PostgreSQL table from the user's perspective but is internally partitioned across multiple physical tables (chunks).

**Core Structure: `Hypertable`**

The `Hypertable` struct represents a hypertable in memory:

```c
typedef struct Hypertable
{
    FormData_hypertable fd;        // Catalog form data
    Oid main_table_relid;          // PostgreSQL table OID
    Oid chunk_sizing_func;         // Adaptive chunking function
    Hyperspace *space;             // Dimensional partitioning space
    SubspaceStore *chunk_cache;    // Cached chunk lookup
    ChunkRangeSpace *range_space;  // Range tracking for optimization
} Hypertable;
```

The `FormData_hypertable` contains the persistent catalog metadata, filled via `ts_hypertable_formdata_fill` [src/hypertable.c:191-212]():
- `id`: Unique hypertable identifier
- `schema_name`, `table_name`: Logical table location
- `associated_schema_name`, `associated_table_prefix`: Where chunks are created
- `num_dimensions`: Number of partitioning dimensions
- `compression_state`: Whether compression is enabled
- `compressed_hypertable_id`: Link to internal compression hypertable

**Catalog Representation**

Hypertables are stored in the `_timescaledb_catalog.hypertable` table. The mapping from C-struct to tuple is handled by `hypertable_formdata_make_tuple` [src/hypertable.c:149-189]().

| Column | Type | Description |
|--------|------|-------------|
| `id` | integer | Primary key |
| `schema_name` | name | Schema containing the hypertable |
| `table_name` | name | Hypertable name |
| `associated_schema_name` | name | Schema where chunks are created |
| `associated_table_prefix` | name | Prefix for chunk table names |
| `num_dimensions` | smallint | Number of partitioning dimensions |
| `chunk_sizing_func_schema` | name | Adaptive chunking function schema |
| `chunk_sizing_func_name` | name | Adaptive chunking function name |
| `chunk_target_size` | bigint | Target chunk size for adaptive chunking |
| `compression_state` | smallint | 0=off, 1=enabled, 2=internal compression table |
| `compressed_hypertable_id` | integer | ID of associated compression hypertable |
| `status` | integer | Status flags |

**Sources:** [src/hypertable.h:42-50](), [src/hypertable.c:143-189](), [src/hypertable.c:191-212]()

---

## Chunks: Physical Partitions

A **chunk** is a physical PostgreSQL table that stores a subset of a hypertable's data. Each chunk corresponds to a specific region in the hypertable's dimensional space (a "hypercube").

**Core Structure: `Chunk`**

```c
typedef struct Chunk
{
    FormData_chunk fd;          // Catalog form data
    char relkind;               // PostgreSQL relation kind
    Oid table_id;               // PostgreSQL table OID for the chunk
    Oid hypertable_relid;       // Parent hypertable OID
    Hypercube *cube;            // N-dimensional bounds
    ChunkConstraints *constraints;  // CHECK constraints defining bounds
} Chunk;
```

The `FormData_chunk` contains metadata filled by `ts_chunk_formdata_fill` [src/chunk.c:188-212]():
- `id`: Unique chunk identifier
- `hypertable_id`: Parent hypertable reference
- `schema_name`, `table_name`: Physical table location
- `compressed_chunk_id`: If compressed, reference to compressed chunk
- `status`: Status flags (e.g., `CHUNK_COMPRESS_ORDERED`) [src/chunk.h:31-36]()
- `osm_chunk`: Whether this is a tiered storage chunk
- `creation_time`: When the chunk was created

**Chunk Naming Convention**

Chunks are named following the pattern `_hyper_<hypertable_id>_<chunk_id>_chunk` and are typically created in the `_timescaledb_internal` schema.

**Chunk States**

```mermaid
stateDiagram-v2
    [*] --> Uncompressed: "Chunk Created"
    Uncompressed --> Compressed: "compress_chunk()"
    Compressed --> Uncompressed: "decompress_chunk()"
    Compressed --> Compressed: "recompress_chunk()"
    Uncompressed --> [*]: "drop_chunks()"
    Compressed --> [*]: "drop_chunks()"
```

**Catalog Representation**

The `_timescaledb_catalog.chunk` table stores chunk metadata, formatted by `chunk_formdata_make_tuple` [src/chunk.c:159-186]().

| Column | Type | Description |
|--------|------|-------------|
| `id` | integer | Primary key |
| `hypertable_id` | integer | Foreign key to hypertable |
| `schema_name` | name | Schema containing the chunk table |
| `table_name` | name | Chunk table name |
| `compressed_chunk_id` | integer | Reference to compressed version (if compressed) |
| `status` | integer | Status flags |
| `osm_chunk` | boolean | Whether this is an OSM (tiered storage) chunk |
| `creation_time` | bigint | Chunk creation timestamp |

**Sources:** [src/chunk.h:62-77](), [src/chunk.c:159-212](), [src/chunk.h:31-36]()

---

## Dimensions and Partitioning

**Dimensions** define how data is partitioned across chunks. TimescaleDB supports:
1. **Open (Time) Dimensions**: Unbounded dimensions, typically time.
2. **Closed (Space) Dimensions**: Bounded dimensions with a fixed number of partitions.

**Core Structure: `Dimension`**

```c
typedef struct Dimension
{
    FormData_dimension fd;       // Catalog form data
    DimensionType type;          // DIMENSION_TYPE_OPEN or DIMENSION_TYPE_CLOSED
    Oid main_table_relid;        // Hypertable OID
    PartitioningInfo *partitioning;  // Partitioning function info
    int16 column_attno;          // Column attribute number
} Dimension;
```

**Hyperspace**

A `Hyperspace` is the N-dimensional space defined by all dimensions of a hypertable [src/dimension.h:30-35]():

```c
typedef struct Hyperspace
{
    int32 hypertable_id;
    int16 num_dimensions;
    Dimension dimensions[FLEXIBLE_ARRAY_MEMBER];
} Hyperspace;
```

**Sources:** [src/dimension.h:23-86](), [src/hypertable.c:250-253]()

---

## Hypercubes and Dimension Slices

**Hypercube** and **DimensionSlice** are the geometric primitives that define chunk boundaries.

**Hypercube: N-Dimensional Region**

A `Hypercube` represents the N-dimensional region that a chunk occupies [src/hypercube.h:39-43]():

```c
typedef struct Hypercube
{
    int16 num_slices;
    DimensionSlice *slices[FLEXIBLE_ARRAY_MEMBER];
} Hypercube;
```

**DimensionSlice: 1D Range**

A `DimensionSlice` represents a 1-dimensional range within a dimension [src/dimension_slice.h:31-36]():

```c
typedef struct DimensionSlice
{
    FormData_dimension_slice fd;  // Catalog form data
    void *storage;                // Optional cached storage
} DimensionSlice;
```

**Geometric Interpretation**

```mermaid
graph TB
    subgraph "Conceptual Model"
        HC["Hypercube<br/>(N-dimensional box)"]
        DS1["DimensionSlice 1<br/>[Time Range]"]
        DS2["DimensionSlice 2<br/>[Space Partition]"]
        
        HC -->|"slice in dimension 1"| DS1
        HC -->|"slice in dimension 2"| DS2
    end
    
    subgraph "Catalog Storage"
        CUBE_CHUNK["chunk.id"]
        CONSTRAINT1["chunk_constraint<br/>dimension_slice_id"]
        SLICE1["dimension_slice<br/>range_start/end"]
        
        CUBE_CHUNK --> CONSTRAINT1
        CONSTRAINT1 --> SLICE1
    end
```

**Sources:** [src/hypercube.h:39-43](), [src/dimension_slice.h:31-36](), [src/chunk_constraint.h:1-30]()

---

## Continuous Aggregates

**Continuous Aggregates** (CAggs) are incrementally maintained materialized views. They utilize a `materialization_hypertable` to store aggregated data.

**Core Components**

```mermaid
graph TB
    subgraph "User Interface"
        USER_VIEW["User View (user_view_name)"]
    end
    
    subgraph "Internal Views"
        PARTIAL["Partial View (partial_view_name)"]
        DIRECT["Direct View (direct_view_name)"]
    end
    
    subgraph "Storage"
        MAT_HT["Materialization Hypertable (mat_hypertable_id)"]
    end
    
    USER_VIEW -->|"queries"| MAT_HT
    PARTIAL -->|"materializes to"| MAT_HT
    MAT_HT -->|"tracked by"| WATERMARK["Watermark Catalog"]
```

**Refresh Mechanism**

The refresh process uses `continuous_agg_update_materialization` [tsl/src/continuous_aggs/materialize.c:136-171]() to move data from the partial view into the materialization hypertable. It respects a `refresh_window` [tsl/src/continuous_aggs/refresh.c:43-50]() and tracks progress via watermarks [tsl/src/continuous_aggs/materialize.c:132]().

**Sources:** [tsl/src/continuous_aggs/create.c:121-178](), [tsl/src/continuous_aggs/refresh.c:43-50](), [tsl/src/continuous_aggs/materialize.c:136-171]()

---

## Compression (Columnar Storage)

**Compression** converts row-oriented chunk data into a columnar format using specialized algorithms.

**Compression Algorithms** [tsl/src/compression/compression.c:66-74]():
- `COMPRESSION_ALGORITHM_ARRAY`
- `COMPRESSION_ALGORITHM_DICTIONARY`
- `COMPRESSION_ALGORITHM_GORILLA`
- `COMPRESSION_ALGORITHM_DELTADELTA`
- `COMPRESSION_ALGORITHM_BOOL`
- `COMPRESSION_ALGORITHM_NULL`
- `COMPRESSION_ALGORITHM_UUID`

**Compression Metadata**

The system tracks compression stats and sizes in `COMPRESSION_CHUNK_SIZE` catalog via `compression_chunk_size_catalog_insert` [tsl/src/compression/api.c:81-127]().

**Sources:** [tsl/src/compression/compression.c:66-85](), [tsl/src/compression/api.c:81-127](), [tsl/src/compression/compression.h:1-50]()

---

## Summary: Code Entity Reference

| Concept | C Struct | Catalog Table | Key Files |
|---------|----------|---------------|-----------|
| Hypertable | `Hypertable` | `CONTINUOUS_AGG` (for CAGGs) | [src/hypertable.h](), [src/hypertable.c]() |
| Chunk | `Chunk` | `_timescaledb_catalog.chunk` | [src/chunk.h](), [src/chunk.c]() |
| Dimension | `Dimension` | `_timescaledb_catalog.dimension` | [src/dimension.h]() |
| Continuous Agg | `ContinuousAgg` | `CONTINUOUS_AGG` | [tsl/src/continuous_aggs/refresh.c]() |
| Compression | `CompressionAlgorithm` | `COMPRESSION_CHUNK_SIZE` | [tsl/src/compression/compression.c]() |

**Sources:** [src/hypertable.h:42-50](), [src/chunk.h:62-77](), [tsl/src/continuous_aggs/refresh.c:43-50](), [tsl/src/compression/compression.c:66-85]()

---

# Page: PostgreSQL Integration Points

# PostgreSQL Integration Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compat/compat.h](src/compat/compat.h)
- [src/hypertable_restrict_info.c](src/hypertable_restrict_info.c)
- [src/hypertable_restrict_info.h](src/hypertable_restrict_info.h)
- [src/planner/CMakeLists.txt](src/planner/CMakeLists.txt)
- [src/planner/expand_hypertable.c](src/planner/expand_hypertable.c)
- [src/planner/planner.c](src/planner/planner.c)
- [src/planner/planner.h](src/planner/planner.h)
- [src/process_utility.c](src/process_utility.c)
- [src/sort_transform.c](src/sort_transform.c)
- [test/expected/qual_filtering.out](test/expected/qual_filtering.out)
- [test/expected/sort_optimization.out](test/expected/sort_optimization.out)
- [test/sql/qual_filtering.sql](test/sql/qual_filtering.sql)
- [test/sql/sort_optimization.sql](test/sql/sort_optimization.sql)
- [tsl/src/compression/create.c](tsl/src/compression/create.c)
- [tsl/src/compression/create.h](tsl/src/compression/create.h)
- [tsl/src/nodes/CMakeLists.txt](tsl/src/nodes/CMakeLists.txt)
- [tsl/src/planner.c](tsl/src/planner.c)
- [tsl/src/reorder.c](tsl/src/reorder.c)
- [tsl/test/expected/compression.out](tsl/test/expected/compression.out)
- [tsl/test/expected/compression_ddl.out](tsl/test/expected/compression_ddl.out)
- [tsl/test/expected/compression_errors.out](tsl/test/expected/compression_errors.out)
- [tsl/test/sql/compression.sql](tsl/test/sql/compression.sql)
- [tsl/test/sql/compression_ddl.sql](tsl/test/sql/compression_ddl.sql)
- [tsl/test/sql/compression_errors.sql](tsl/test/sql/compression_errors.sql)
- [tsl/test/sql/include/compression_alter.sql](tsl/test/sql/include/compression_alter.sql)

</details>



TimescaleDB integrates with PostgreSQL through several key mechanisms that allow it to intercept query processing, manage data definition changes, and optimize execution for time-series workloads.

## Summary of Integration Points

TimescaleDB integrates with PostgreSQL through several key mechanisms:

### Hook Points
- **ProcessUtility_hook** - Intercepts DDL commands to propagate operations to chunks.
- **planner_hook** - Customizes query plans for hypertable-specific optimizations like chunk pruning and custom scan nodes.
- **ExecutorStart/Run/Finish/End hooks** - Handles custom execution for chunks, INSERT routing, and decompression.

### Catalog Extensions
- **_timescaledb_catalog schema** - Stores metadata for hypertables, chunks, and dimensions.
- **Catalog relationships** - Foreign keys link hypertables to chunks and dimension slices.
- **Scanner abstraction** - Provides efficient access to catalog tables using index scans.

### Cache Coordination
- **Hypertable cache** - Caches hypertable metadata indexed by relation OID.
- **Chunk cache (SubspaceStore)** - Caches chunk lookup for fast INSERT routing.
- **Cache invalidation callbacks** - Responds to PostgreSQL cache invalidations to maintain metadata consistency.

### Key Functions to Know
- `ts_process_utility_context_reset()` - Resets context at the entrance of the TS ProcessUtility hook [src/process_utility.c:138-138]().
- `ts_planner_chunk_fetch()` - Fetches chunk information during query planning [tsl/src/planner.c:134-134]().
- `ts_add_baserel_cache_entry_for_chunk()` - Caches chunk info at plan time [src/planner/planner.c:140-140]().
- `ts_columnar_scan_generate_paths()` - Generates optimized paths for compressed chunks [tsl/src/planner.c:143-143]().

## PostgreSQL Hook System Overview

PostgreSQL provides a hook system that allows extensions to intercept and modify core functionality. TimescaleDB registers handlers for these hooks during initialization to add custom behavior.

### Hook Registration Architecture

```mermaid
graph TB
    subgraph "PostgreSQL Core"
        PG["PostgreSQL Server"]
        HookPoints["Hook Points:<br/>ProcessUtility_hook<br/>planner_hook<br/>set_rel_pathlist_hook<br/>create_upper_paths_hook"]
    end

    subgraph "TimescaleDB Hook Handlers"
        ProcUtil["prev_ProcessUtility_hook"]
        Planner["prev_planner_hook"]
        RelPath["prev_set_rel_pathlist_hook"]
        UpperPath["prev_create_upper_paths_hook"]
    end
    
    subgraph "TimescaleDB Entities"
        HT["Hypertable"]
        Chunk["Chunk"]
        Cagg["Continuous Aggregate"]
    end
    
    PG --> HookPoints
    HookPoints --> ProcUtil
    HookPoints --> Planner
    HookPoints --> RelPath
    HookPoints --> UpperPath
    
    ProcUtil --> HT
    Planner --> HT
    RelPath --> Chunk
    UpperPath --> Cagg
```

Sources: [src/process_utility.c:104-107](), [src/planner/planner.c:104-107]()

## ProcessUtility Hook: DDL Command Interception

The `ProcessUtility_hook` allows TimescaleDB to intercept DDL (Data Definition Language) commands. This is critical for maintaining the relationship between a hypertable and its chunks.

### DDL Command Flow
When a DDL command like `ALTER TABLE` is issued, TimescaleDB checks if the target is a hypertable, a chunk, or a continuous aggregate materialization table.

- **Hypertable Check**: If the relation is a hypertable, commands are often propagated to all underlying chunks.
- **Chunk Validation**: Direct modifications to chunks are restricted to ensure consistency. `check_chunk_alter_table_operation_allowed` blocks unsupported operations on chunk tables [src/process_utility.c:142-142]().
- **Continuous Aggregates**: Commands on materialization tables are validated via `check_continuous_agg_alter_table_allowed` [src/process_utility.c:244-244]().

### Allowed Chunk Operations
Certain operations are permitted on chunks, such as:
- `AT_SetOptions` / `AT_ResetOptions` [src/process_utility.c:165-166]()
- `AT_SetStatistics` [src/process_utility.c:170-170]()
- `AT_SetTableSpace` [src/process_utility.c:176-176]()
- `AT_SetCompression` [src/process_utility.c:178-178]()

Sources: [src/process_utility.c:142-239](), [src/process_utility.c:241-245]()

## Planner Hook: Query Optimization

The `planner_hook` is where TimescaleDB injects logic to handle hypertable expansion and chunk pruning.

### Planner Integration Entities

```mermaid
graph TD
    subgraph "PostgreSQL Planner Space"
        RTE["RangeTblEntry (RTE)"]
        RelOpt["RelOptInfo"]
        Path["Path"]
    end

    subgraph "TimescaleDB Code Space"
        Expand["ts_planner_chunk_fetch()"]
        Mark["rte_mark_for_expansion()"]
        ColScan["tsl_set_rel_pathlist_query()"]
    end

    RTE --> Mark
    Mark --> Expand
    RelOpt --> ColScan
    ColScan --> Path
```

### Hypertable Expansion
TimescaleDB uses a marker `TS_CTE_EXPAND` ("ts_expand") on `RangeTblEntry` (RTE) to control table expansion [src/planner/planner.c:122-122]().
- `rte_mark_for_expansion()`: Marks an RTE for custom expansion and sets `inh = false` for non-partitioned tables [src/planner/planner.c:160-174]().
- `ts_rte_is_marked_for_expansion()`: Checks if an RTE is marked for TimescaleDB-specific expansion [src/planner/planner.c:189-203]().

### Columnar Scan Generation
For compressed hypertables, the planner can replace standard heap scans with `ColumnarScan` paths.
- `use_columnar_scan()`: Determines if a chunk should be decompressed via a columnar plan [tsl/src/planner.c:101-113]().
- `tsl_set_rel_pathlist_query()`: If a chunk is compressed and columnar scan is enabled, it calls `ts_columnar_scan_generate_paths()` [tsl/src/planner.c:116-145]().

Sources: [src/planner/planner.c:122-203](), [tsl/src/planner.c:101-145](), [src/planner/expand_hypertable.c:7-21]()

## Compression System Integration

Compression is integrated into the PostgreSQL DDL flow via `ALTER TABLE` commands that set `timescaledb.compress`.

### Metadata and Indexing
When compression is enabled, TimescaleDB creates internal metadata columns and an implicit index on the compressed chunk.
- **Index Key Limits**: Combined `segmentby` and `orderby` keys cannot exceed `INDEX_MAX_KEYS` [tsl/src/compression/create.c:130-145]().
- **Metadata Naming**: Metadata columns are named using patterns like `_ts_meta_v2_` followed by the metadata type (e.g., "min", "max") and a hash of the column names [tsl/src/compression/create.c:166-216]().

### DML on Compressed Chunks
DML operations on compressed chunks require special handling:
- **MERGE**: The `MERGE` command with UPDATE/DELETE actions is explicitly blocked on compressed hypertables unless `ts_guc_enable_compressed_merge` is set [tsl/src/planner.c:153-159]().
- **BitmapHeapScan**: On PG versions earlier than 17, `BitmapHeapScan` paths are removed for DML on partial chunks to avoid stale snapshot issues during decompression [tsl/src/planner.c:161-190]().

Sources: [tsl/src/compression/create.c:130-216](), [tsl/src/planner.c:150-200]()

## Cache Coordination

TimescaleDB maintains a planner-global hypertable cache (`planner_hcaches`) to ensure metadata consistency throughout the planning of a single query.

- **Stacking Caches**: Since the planner can be called recursively, TimescaleDB uses `planner_hcache_push()` and `planner_hcache_pop()` to manage a stack of cache objects [src/planner/planner.c:215-243]().
- **Baserel Info**: A `simplehash` table (`ts_baserel_info`) records chunks and their corresponding hypertables during the scope of `timescaledb_planner()` [src/planner/planner.c:133-133]().

Sources: [src/planner/planner.c:133-133](), [src/planner/planner.c:215-243]()

---

# Page: Hypertables and Chunks

# Hypertables and Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/ddl_api.sql](sql/ddl_api.sql)
- [src/chunk.c](src/chunk.c)
- [src/chunk.h](src/chunk.h)
- [src/chunk_constraint.c](src/chunk_constraint.c)
- [src/chunk_constraint.h](src/chunk_constraint.h)
- [src/dimension.c](src/dimension.c)
- [src/dimension.h](src/dimension.h)
- [src/dimension_slice.c](src/dimension_slice.c)
- [src/dimension_slice.h](src/dimension_slice.h)
- [src/hypercube.c](src/hypercube.c)
- [src/hypercube.h](src/hypercube.h)
- [src/hypertable.c](src/hypertable.c)
- [src/hypertable.h](src/hypertable.h)
- [src/hypertable_cache.c](src/hypertable_cache.c)
- [src/hypertable_cache.h](src/hypertable_cache.h)
- [src/partitioning.c](src/partitioning.c)
- [src/partitioning.h](src/partitioning.h)
- [src/scan_iterator.c](src/scan_iterator.c)
- [src/scan_iterator.h](src/scan_iterator.h)
- [src/scanner.c](src/scanner.c)
- [src/scanner.h](src/scanner.h)

</details>



This document describes the core data model of TimescaleDB: hypertables and chunks. A hypertable is a logical abstraction over a partitioned table, while chunks are the physical PostgreSQL tables that store the actual data. This page covers hypertable creation, chunk management, dimensional partitioning, and the catalog metadata structures that tie everything together.

For details on specific operations, see the child pages:
- [Creating and Configuring Hypertables](#2.1) — Functionality of `create_hypertable`, dimensions, and adaptive chunking.
- [Chunk Lifecycle Management](#2.2) — Chunk creation, modification (split/merge), and the `SubspaceStore` cache.
- [Catalog Schema and Metadata](#2.3) — Internal tables (`hypertable`, `chunk`, `dimension`) and their relationships.
- [DDL Operations on Hypertables](#2.4) — Interception and propagation of `ALTER`, `DROP`, and `VACUUM`.

## Hypertable Overview

A **hypertable** is TimescaleDB's abstraction for a time-series table. From the user's perspective, it appears as a single PostgreSQL table, but internally it is partitioned into multiple **chunks**. Each chunk is a regular PostgreSQL table that stores a subset of the hypertable's data based on dimensional constraints.

The key components:
- **Hypertable**: Logical table defined in `_timescaledb_catalog.hypertable`.
- **Hyperspace**: N-dimensional space defined by partitioning dimensions.
- **Chunk**: Physical table storing data for specific dimensional ranges.
- **Dimension**: Partitioning axis (time or space).
- **Dimension Slice**: A range within a dimension.

```mermaid
graph TB
    subgraph "User View"
        HT["Hypertable<br/>(Logical Table)"]
    end
    
    subgraph "Catalog Metadata"
        HT_META["_timescaledb_catalog.hypertable<br/>FormData_hypertable"]
        DIM_META["_timescaledb_catalog.dimension<br/>FormData_dimension"]
        CHUNK_META["_timescaledb_catalog.chunk<br/>FormData_chunk"]
        SLICE_META["_timescaledb_catalog.dimension_slice<br/>FormData_dimension_slice"]
        CONSTRAINT_META["_timescaledb_catalog.chunk_constraint"]
    end
    
    subgraph "In-Memory Structures"
        HT_STRUCT["Hypertable struct<br/>src/hypertable.h"]
        HYPERSPACE["Hyperspace struct<br/>Dimension dimensions[]"]
        CHUNK_STRUCT["Chunk struct<br/>src/chunk.h"]
        HYPERCUBE["Hypercube struct<br/>DimensionSlice* slices[]"]
    end
    
    subgraph "Physical Storage"
        C1["_hyper_1_1_chunk<br/>(PostgreSQL table)"]
        C2["_hyper_1_2_chunk<br/>(PostgreSQL table)"]
        C3["_hyper_1_3_chunk<br/>(PostgreSQL table)"]
    end
    
    HT -->|"ts_hypertable_create"| HT_META
    HT_META --> HT_STRUCT
    HT_STRUCT --> HYPERSPACE
    
    HT_META --> DIM_META
    DIM_META --> HYPERSPACE
    
    HT -->|"ts_chunk_create_for_point"| CHUNK_STRUCT
    CHUNK_META --> CHUNK_STRUCT
    CHUNK_STRUCT --> HYPERCUBE
    
    SLICE_META --> HYPERCUBE
    CONSTRAINT_META -->|"links"| SLICE_META
    CONSTRAINT_META -->|"links"| CHUNK_META
    
    CHUNK_STRUCT --> C1
    CHUNK_STRUCT --> C2
    CHUNK_STRUCT --> C3
```
**Diagram: Hypertable and Chunk Architecture**
Sources: [src/hypertable.h:42-50](), [src/chunk.h:62-77](), [src/dimension.h:89-97](), [src/hypercube.h:1-20]()

## Hypertable Structure and Metadata

### FormData_hypertable
The catalog table `_timescaledb_catalog.hypertable` stores core metadata. The corresponding C structure is `FormData_hypertable` [src/hypertable.h:44]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | int32 | Unique hypertable identifier |
| `schema_name` | Name | Schema containing the hypertable |
| `table_name` | Name | Name of the hypertable |
| `associated_schema_name` | Name | Schema for chunk tables (default: `_timescaledb_internal`) |
| `associated_table_prefix` | Name | Prefix for chunk table names |
| `num_dimensions` | int16 | Number of partitioning dimensions |
| `chunk_target_size` | int64 | Target chunk size in bytes (for adaptive chunking) |
| `compression_state` | int16 | Compression configuration state |
| `status` | int32 | Status flags |

### Hypertable In-Memory Structure
The `Hypertable` struct [src/hypertable.h:42-50]() combines catalog data with runtime information, including the `Hyperspace` [src/dimension.h:89-97]() which defines the N-dimensional partitioning scheme.

Sources: [src/hypertable.h:42-50](), [src/hypertable.c:192-213](), [src/dimension.h:89-97]()

## Dimensions and Partitioning

### Dimension Types
TimescaleDB supports two types of dimensions [src/dimension.h:63-69]():
- **DIMENSION_TYPE_OPEN**: Unbounded dimension (typically time) using fixed interval ranges.
- **DIMENSION_TYPE_CLOSED**: Bounded dimension (space partitioning) using hash or custom functions.

### Dimension Structure
The `Dimension` struct [src/dimension.h:71-78]() tracks the column and its partitioning properties.

```mermaid
graph LR
    subgraph "Open Dimension (Time)"
        OPEN["Dimension<br/>type=DIMENSION_TYPE_OPEN"]
        OPEN_INTERVAL["interval_length=86400000000"]
        OPEN_SLICES["ts_dimension_calculate_default_slice"]
    end
    
    subgraph "Closed Dimension (Space)"
        CLOSED["Dimension<br/>type=DIMENSION_TYPE_CLOSED"]
        CLOSED_NUM["num_slices=4"]
        CLOSED_FUNC["ts_partitioning_func_is_valid"]
    end
    
    subgraph "Dimension Slices"
        SLICE1["DimensionSlice<br/>FormData_dimension_slice"]
        SLICE2["DimensionSlice<br/>FormData_dimension_slice"]
    end
    
    OPEN --> OPEN_SLICES
    CLOSED --> CLOSED_NUM
    OPEN_SLICES --> SLICE1
    CLOSED_NUM --> SLICE2
```
**Diagram: Dimension Types and Slicing Logic**
Sources: [src/dimension.h:63-78](), [src/dimension.c:185-256](), [src/partitioning.c:182-205]()

## Chunks: Physical Storage Units

### Chunk Structure
A **chunk** is a physical PostgreSQL table. Each chunk corresponds to a `Hypercube` [src/chunk.h:74]() defined by a collection of `DimensionSlice` objects.

The `Chunk` struct [src/chunk.h:62-77]() contains:
- `FormData_chunk fd`: Catalog metadata.
- `Oid table_id`: The actual PostgreSQL relation OID.
- `Hypercube *cube`: The dimensional boundaries.
- `ChunkConstraints *constraints`: CHECK constraints on the chunk table.

Sources: [src/chunk.h:62-77](), [src/chunk.c:189-205](), [src/dimension_slice.h:39-44]()

### Chunk Creation and Lifecycle
Chunks are created lazily via `ts_chunk_create_for_point` [src/chunk.c:160-161](). When a row is inserted, the system calculates the `Point` in hyperspace [src/dimension.h:105-111]() and determines if a chunk already exists or needs to be created.

For details, see [Chunk Lifecycle Management](#2.2).

Sources: [src/chunk.c:1150-1200](), [src/hypertable.c:121-127]()

## Catalog Schema

The relationship between hypertables, chunks, and dimensions is managed through internal catalog tables.

```mermaid
erDiagram
    "FormData_hypertable" ||--o{ "FormData_dimension" : "has"
    "FormData_hypertable" ||--o{ "FormData_chunk" : "contains"
    "FormData_dimension" ||--o{ "FormData_dimension_slice" : "defines"
    "FormData_chunk" ||--o{ "FormData_chunk_constraint" : "has"
    "FormData_dimension_slice" ||--o{ "FormData_chunk_constraint" : "bounds"
    
    "FormData_hypertable" {
        int32 id
        name table_name
        int16 num_dimensions
    }
    "FormData_chunk" {
        int32 id
        int32 hypertable_id
        name table_name
    }
    "FormData_dimension" {
        int32 id
        name column_name
        int64 interval_length
    }
    "FormData_dimension_slice" {
        int32 id
        int32 dimension_id
        int64 range_start
        int64 range_end
    }
```
**Diagram: Catalog Metadata Entity Space**
Sources: [src/hypertable.h:44](), [src/chunk.h:64](), [src/dimension.h:73](), [src/dimension_slice.h:32](), [src/chunk_constraint.h:20]()

## Chunk Cache and SubspaceStore

To avoid expensive catalog lookups during every insert or query, TimescaleDB uses a `SubspaceStore` [src/hypertable.h:48](). This cache allows for fast lookup of chunks based on their dimensional coordinates.

The `HypertableCache` [src/hypertable_cache.c]() ensures that hypertable metadata is pinned in memory during execution.

Sources: [src/hypertable_cache.c:57-87](), [src/hypertable_cache.h:1-20](), [src/hypertable.h:48]()

---

# Page: Creating and Configuring Hypertables

# Creating and Configuring Hypertables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/ddl_api.sql](sql/ddl_api.sql)
- [sql/views.sql](sql/views.sql)
- [src/chunk.c](src/chunk.c)
- [src/chunk.h](src/chunk.h)
- [src/chunk_adaptive.c](src/chunk_adaptive.c)
- [src/chunk_adaptive.h](src/chunk_adaptive.h)
- [src/chunk_constraint.c](src/chunk_constraint.c)
- [src/chunk_constraint.h](src/chunk_constraint.h)
- [src/dimension.c](src/dimension.c)
- [src/dimension.h](src/dimension.h)
- [src/dimension_slice.c](src/dimension_slice.c)
- [src/dimension_slice.h](src/dimension_slice.h)
- [src/hypercube.c](src/hypercube.c)
- [src/hypercube.h](src/hypercube.h)
- [src/hypertable.c](src/hypertable.c)
- [src/hypertable.h](src/hypertable.h)
- [src/with_clause/alter_table_with_clause.c](src/with_clause/alter_table_with_clause.c)
- [src/with_clause/alter_table_with_clause.h](src/with_clause/alter_table_with_clause.h)
- [src/with_clause/create_materialized_view_with_clause.c](src/with_clause/create_materialized_view_with_clause.c)
- [src/with_clause/create_materialized_view_with_clause.h](src/with_clause/create_materialized_view_with_clause.h)
- [src/with_clause/create_table_with_clause.c](src/with_clause/create_table_with_clause.c)
- [src/with_clause/create_table_with_clause.h](src/with_clause/create_table_with_clause.h)
- [test/expected/alternate_users.out](test/expected/alternate_users.out)
- [test/expected/chunk_adaptive.out](test/expected/chunk_adaptive.out)
- [test/expected/create_hypertable.out](test/expected/create_hypertable.out)
- [test/expected/create_table_with.out](test/expected/create_table_with.out)
- [test/expected/ddl.out](test/expected/ddl.out)
- [test/expected/drop_rename_hypertable.out](test/expected/drop_rename_hypertable.out)
- [test/expected/insert_single.out](test/expected/insert_single.out)
- [test/expected/pg_dump.out](test/expected/pg_dump.out)
- [test/expected/tablespace.out](test/expected/tablespace.out)
- [test/sql/chunk_adaptive.sql](test/sql/chunk_adaptive.sql)
- [test/sql/create_hypertable.sql](test/sql/create_hypertable.sql)
- [test/sql/create_table_with.sql](test/sql/create_table_with.sql)
- [test/sql/ddl.sql](test/sql/ddl.sql)
- [test/sql/drop_rename_hypertable.sql](test/sql/drop_rename_hypertable.sql)
- [test/sql/insert_single.sql](test/sql/insert_single.sql)
- [test/sql/pg_dump.sql](test/sql/pg_dump.sql)
- [test/sql/tablespace.sql](test/sql/tablespace.sql)
- [tsl/test/expected/create_table_with.out](tsl/test/expected/create_table_with.out)
- [tsl/test/sql/create_table_with.sql](tsl/test/sql/create_table_with.sql)

</details>



## Purpose and Scope

This page details the process of creating hypertables, configuring dimensions for time and space partitioning, and managing hypertable settings. It covers the implementation of the `create_hypertable` function, the distinction between open and closed dimensions, adaptive chunking, and the permission model governing these operations.

---

## Hypertable Overview

A hypertable is TimescaleDB's abstraction for a partitioned time-series table. At the PostgreSQL level, it appears as a regular table, but internally it is partitioned into smaller tables called chunks. The hypertable acts as the parent table in this partitioning hierarchy.

### Core Data Structures

The primary in-memory representation of a hypertable is the `Hypertable` structure defined in `src/hypertable.h`:

| Field | Type | Description |
|-------|------|-------------|
| `fd` | `FormData_hypertable` | Catalog form data with all persistent fields [src/hypertable.h:44]() |
| `main_table_relid` | `Oid` | PostgreSQL OID of the hypertable table [src/hypertable.h:45]() |
| `chunk_sizing_func` | `Oid` | Function OID for adaptive chunking [src/hypertable.h:46]() |
| `space` | `Hyperspace*` | Partitioning dimensions configuration [src/hypertable.h:47]() |
| `chunk_cache` | `SubspaceStore*` | Cache for fast chunk lookups [src/hypertable.h:48]() |
| `range_space` | `ChunkRangeSpace*` | Statistics for chunk exclusion optimization [src/hypertable.h:49]() |

The `FormData_hypertable` contains persistent catalog fields including `id`, `schema_name`, `table_name`, `num_dimensions`, and `compression_state` [src/hypertable.h:44]().

### Hyperspace and Dimensions

A hypertable's partitioning is defined by a `Hyperspace`, which contains one or more `Dimension` objects. Each `Dimension` represents a partitioning axis:

- **Open Dimensions**: Partition by intervals along an unbounded axis (typically time) [src/dimension.h:34]().
- **Closed Dimensions**: Partition into a fixed number of hash-based partitions (space partitioning) [src/dimension.h:35]().

Sources: [src/hypertable.h:42-50](), [src/dimension.h:30-40]()

---

## Dimension Types

TimescaleDB supports two primary dimension strategies:

### Open Dimensions (Time Partitioning)

Open dimensions partition data into contiguous ranges.
- **Interval-based**: Each chunk covers a fixed `interval_length` [src/dimension.h:54]().
- **Supported types**: `TIMESTAMP`, `TIMESTAMPTZ`, `DATE`, integer types, or `UUID` [src/dimension.c:179-184]().
- **Range Calculation**: The system calculates slice boundaries by flooring the dimension value to the nearest multiple of the interval [src/dimension.c:270-301]().

**Default intervals**:
- `TIMESTAMP/TIMESTAMPTZ`: 7 days (604,800,000,000 microseconds) [src/dimension.h:75]().
- `BIGINT`: 1,000,000 [src/dimension.h:82]().

### Closed Dimensions (Space Partitioning)

Closed dimensions partition into a fixed number of partitions, typically for horizontal scaling across multiple disks or nodes.
- **Fixed partitions**: Defined by `num_slices` [src/dimension.h:52]().
- **Hash-based**: Uses a partitioning function (defaulting to `ts_hash_dimension`) to map values to the range `[0, INT32_MAX]` [src/dimension.c:81]().
- **Range Calculation**: The total integer space is divided into `num_slices` equal segments [src/dimension.c:332-361]().

Sources: [src/dimension.c:170-361](), [src/dimension.h:30-85]()

---

## Hypertable Creation Process

### Entry Point: `create_hypertable`

The SQL-level entry point is defined in `sql/ddl_api.sql:23-38` and maps to the C function `ts_hypertable_create` [src/hypertable.c:1068](). This function eventually calls `ts_hypertable_create_from_info` [src/hypertable.c:800]().

**Creation Flags** [src/hypertable.h:76-81]():
- `HYPERTABLE_CREATE_DISABLE_DEFAULT_INDEXES`: Skips automatic index creation on the time column.
- `HYPERTABLE_CREATE_IF_NOT_EXISTS`: Prevents error if the table is already a hypertable.
- `HYPERTABLE_CREATE_MIGRATE_DATA`: Triggers data migration from the main table into new chunks.

**Key Steps**:
1. **Permissions**: Check if the user owns the table using `ts_hypertable_permissions_check` [src/hypertable.c:117-129]().
2. **Validation**: Ensure the table is not already a hypertable and is a regular relation [src/hypertable.c:830-850]().
3. **Catalog Insertion**: Insert a record into `_timescaledb_catalog.hypertable` [src/hypertable.c:880]().
4. **Dimension Creation**: Add the time dimension (and optional space dimension) via `ts_dimension_add_from_info` [src/dimension.c:1000]().
5. **Data Migration**: If `migrate_data` is true, move existing rows to chunks [src/hypertable.c:1010]().

Sources: [src/hypertable.c:800-1065](), [sql/ddl_api.sql:23-38](), [src/hypertable.h:76-81]()

---

## Diagram: Hypertable Creation Flow

This diagram maps the natural language "Create Hypertable" request to the specific code entities and catalog operations involved.

```mermaid
flowchart TD
    SQL["SQL: create_hypertable()"] --> C_Entry["ts_hypertable_create()<br/>(src/hypertable.c)"]
    C_Entry --> PermCheck["ts_hypertable_permissions_check()<br/>(src/hypertable.c:117)"]
    PermCheck --> CreateInfo["ts_hypertable_create_from_info()<br/>(src/hypertable.c:800)"]
    
    subgraph "Catalog Operations"
        CreateInfo --> InsertHT["Insert into _timescaledb_catalog.hypertable<br/>(hypertable_formdata_make_tuple)"]
        InsertHT --> AddDim["ts_dimension_add_from_info()<br/>(src/dimension.c:1000)"]
        AddDim --> InsertDim["Insert into _timescaledb_catalog.dimension"]
    end
    
    subgraph "PostgreSQL Integration"
        CreateInfo --> AddIndex["ts_indexing_create_default_indexes()<br/>(src/indexing.c)"]
        CreateInfo --> AddTrigger["ts_hypertable_create_trigger()<br/>(src/hypertable.c:1125)"]
    end
```

Sources: [src/hypertable.c:800-1125](), [src/dimension.c:1000-1100](), [sql/ddl_api.sql:23-38]()

---

## Diagram: Hypertable Memory Structure

This diagram shows the relationship between the `Hypertable` object and its constituent parts as defined in the source code.

```mermaid
classDiagram
    class Hypertable {
        +FormData_hypertable fd
        +Oid main_table_relid
        +Hyperspace space
        +SubspaceStore chunk_cache
    }
    class Hyperspace {
        +int32 hypertable_id
        +uint16 num_dimensions
        +Dimension dimensions[]
    }
    class Dimension {
        +FormData_dimension fd
        +DimensionType type
        +PartitioningInfo partitioning
    }
    class FormData_hypertable {
        +int32 id
        +NameData table_name
        +int16 num_dimensions
        +int64 chunk_target_size
    }

    Hypertable *-- FormData_hypertable : fd [src/hypertable.h:44]
    Hypertable *-- Hyperspace : space [src/hypertable.h:47]
    Hyperspace *-- Dimension : dimensions [src/dimension.h:60]
    Dimension *-- PartitioningInfo : partitioning [src/dimension.h:58]
```

Sources: [src/hypertable.h:42-50](), [src/dimension.h:48-61]()

---

## Adaptive Chunking

Adaptive chunking automatically adjusts the `chunk_time_interval` based on the target size of chunks.

- **Configuration**: Set via `set_adaptive_chunking` [sql/ddl_api.sql:58-63]().
- **Sizing Function**: Defaults to `_timescaledb_functions.calculate_chunk_interval` [src/hypertable.c:139-147]().
- **Logic**: When a new chunk is needed, the system calls the `chunk_sizing_func` [src/hypertable.h:46](). It uses the `chunk_target_size` (stored in the hypertable catalog) and recent chunk statistics to determine if the interval should be expanded or contracted [src/hypertable.c:168-173]().

Sources: [src/hypertable.c:139-173](), [sql/ddl_api.sql:58-63](), [src/hypertable.h:46]()

---

## Permission and Ownership Model

TimescaleDB strictly enforces PostgreSQL ownership semantics for hypertables:

- **Ownership Check**: Functions like `ts_hypertable_permissions_check` ensure that only the table owner (or a superuser) can convert a table to a hypertable [src/hypertable.c:117-129]().
- **Privilege Checks**: `ts_hypertable_has_privs_of` is used to verify if a user has the necessary roles to perform operations on a specific hypertable OID [src/hypertable.c:104-107]().
- **Chunk Permissions**: When chunks are created, they inherit the ownership and ACLs of the parent hypertable [src/chunk.c:700-703]().

Sources: [src/hypertable.c:104-129](), [src/chunk.c:700-703]()

---

## Dimension Modification

Dimensions can be altered after hypertable creation using the following APIs:

- **`set_number_partitions`**: Changes the `num_slices` for a closed dimension [sql/ddl_api.sql:93-97](). This maps to `ts_dimension_set_num_slices` [src/dimension.c:850]().
- **`set_chunk_time_interval`**: Updates the `interval_length` for an open dimension [sql/ddl_api.sql:73-77](). This maps to `ts_dimension_set_interval` [src/dimension.c:800]().
- **`add_dimension`**: Adds an additional partitioning dimension (e.g., adding a space dimension to an existing time-only hypertable) [sql/ddl_api.sql:130-137]().

Sources: [src/dimension.c:800-860](), [sql/ddl_api.sql:73-137]()

---

# Page: Chunk Lifecycle Management

# Chunk Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9736](.unreleased/pr_9736)
- [sql/chunk.sql](sql/chunk.sql)
- [sql/ddl_api.sql](sql/ddl_api.sql)
- [src/chunk.c](src/chunk.c)
- [src/chunk.h](src/chunk.h)
- [src/chunk_constraint.c](src/chunk_constraint.c)
- [src/chunk_constraint.h](src/chunk_constraint.h)
- [src/dimension.c](src/dimension.c)
- [src/dimension.h](src/dimension.h)
- [src/dimension_slice.c](src/dimension_slice.c)
- [src/dimension_slice.h](src/dimension_slice.h)
- [src/dimension_vector.c](src/dimension_vector.c)
- [src/dimension_vector.h](src/dimension_vector.h)
- [src/hypercube.c](src/hypercube.c)
- [src/hypercube.h](src/hypercube.h)
- [src/hypertable.c](src/hypertable.c)
- [src/hypertable.h](src/hypertable.h)
- [src/subspace_store.c](src/subspace_store.c)
- [src/subspace_store.h](src/subspace_store.h)
- [test/expected/chunk_utils.out](test/expected/chunk_utils.out)
- [test/sql/chunk_utils.sql](test/sql/chunk_utils.sql)
- [test/src/test_compression_settings.c](test/src/test_compression_settings.c)
- [tsl/src/chunk.c](tsl/src/chunk.c)
- [tsl/src/chunk.h](tsl/src/chunk.h)
- [tsl/src/chunk_api.c](tsl/src/chunk_api.c)
- [tsl/src/chunk_api.h](tsl/src/chunk_api.h)
- [tsl/src/chunk_merge.c](tsl/src/chunk_merge.c)
- [tsl/src/chunk_split.c](tsl/src/chunk_split.c)
- [tsl/test/expected/chunk_api.out](tsl/test/expected/chunk_api.out)
- [tsl/test/expected/chunk_utils_internal.out](tsl/test/expected/chunk_utils_internal.out)
- [tsl/test/expected/merge_chunks.out](tsl/test/expected/merge_chunks.out)
- [tsl/test/sql/chunk_api.sql](tsl/test/sql/chunk_api.sql)
- [tsl/test/sql/chunk_utils_internal.sql](tsl/test/sql/chunk_utils_internal.sql)
- [tsl/test/sql/merge_chunks.sql](tsl/test/sql/merge_chunks.sql)

</details>



## Purpose and Scope

This page documents how TimescaleDB manages chunks throughout their lifecycle, from creation through deletion. It covers the automatic chunk creation process during data insertion, chunk finding and caching mechanisms, chunk modification operations (split, merge, attach, detach), and chunk status management. 

For information about creating and configuring the parent hypertable, see [Creating and Configuring Hypertables](). For details on the catalog tables storing chunk metadata, see [Catalog Schema and Metadata](). For DDL operations that propagate to chunks, see [DDL Operations on Hypertables]().

## Chunk Data Structures

### Core Chunk Structure

A chunk is represented by the `Chunk` structure defined in [src/chunk.h:62-77]():

```c
typedef struct Chunk
{
    FormData_chunk fd;           // Catalog metadata
    char relkind;               // RELKIND_RELATION or RELKIND_FOREIGN_TABLE
    Oid table_id;               // OID of chunk table
    Oid hypertable_relid;       // OID of parent hypertable
    Hypercube *cube;            // N-dimensional position
    ChunkConstraints *constraints; // Dimension and inheritable constraints
} Chunk;
```

The `FormData_chunk` contains the persistent catalog fields including chunk ID, schema/table names, compressed chunk ID, status flags, and creation time [src/chunk.c:189-216]().

### Hypercube and Dimensional Boundaries

Each chunk's position in the N-dimensional hyperspace is defined by a `Hypercube` [src/chunk.h:49](), which contains an array of `DimensionSlice` objects—one for each partitioning dimension. A `DimensionSlice` defines a range `[range_start, range_end)` along a single dimension [src/dimension_slice.c:93-104]().

**Sources:** [src/chunk.h:62-77](), [src/chunk.c:189-216](), [src/dimension_slice.c:93-104]()

## Chunk Creation Process

### Automatic Chunk Creation During Insert

```mermaid
graph TD
    INSERT["INSERT INTO hypertable"]
    ROUTING["ts_chunk_dispatch<br/>(tuple routing)"]
    POINT["ts_hyperspace_calculate_point<br/>(calculate point from tuple)"]
    CACHE["ts_subspace_store_get<br/>(check SubspaceStore cache)"]
    FOUND{Chunk<br/>found?}
    FIND["ts_chunk_find_for_point<br/>(scan catalog)"]
    EXISTS{Chunk<br/>exists?}
    CREATE["ts_chunk_create_for_point<br/>(create new chunk)"]
    INSERT_CHUNK["Insert into chunk table"]
    
    INSERT --> ROUTING
    ROUTING --> POINT
    POINT --> CACHE
    CACHE --> FOUND
    FOUND -->|Yes| INSERT_CHUNK
    FOUND -->|No| FIND
    FIND --> EXISTS
    EXISTS -->|Yes| INSERT_CHUNK
    EXISTS -->|No| CREATE
    CREATE --> INSERT_CHUNK
```

**Chunk Creation Flow**

When inserting data into a hypertable, the system follows this process to find or create the appropriate chunk:

1. **Point Calculation**: `ts_hyperspace_calculate_point()` converts tuple values into coordinates in the N-dimensional hyperspace.
2. **Cache Lookup**: `ts_subspace_store_get()` [src/subspace_store.c:144-189]() checks the SubspaceStore cache for an existing chunk.
3. **Catalog Scan**: If cache misses, `ts_chunk_find_for_point()` [src/chunk.c:2179-2232]() scans `_timescaledb_catalog.chunk` and related tables.
4. **Chunk Creation**: If no chunk exists, `ts_chunk_create_for_point()` [src/chunk.c:2263-2352]() creates a new chunk.

**Sources:** [src/chunk.c:2179-2352](), [src/subspace_store.c:144-189](), [src/dimension.c:185-231]()

### Hypercube Calculation and Collision Resolution

```mermaid
graph TD
    START["ts_chunk_create_for_point"]
    CALC["ts_hypercube_calculate_from_point<br/>(calculate tentative hypercube)"]
    ADAPTIVE["calculate_and_set_new_chunk_interval<br/>(adaptive chunking)"]
    COLLISION["chunk_collision_resolve<br/>(align and resolve collisions)"]
    ALIGN["do_dimension_alignment<br/>(cut to align with existing slices)"]
    RESOLVE["do_collision_resolution<br/>(cut to avoid overlaps)"]
    INSERT_SLICES["ts_dimension_slice_insert_multi<br/>(insert new slices)"]
    CREATE_CHUNK["chunk_create_object<br/>(create chunk metadata)"]
    CREATE_TABLE["ts_chunk_create_table<br/>(DefineRelation)"]
    CONSTRAINTS["chunk_add_constraints<br/>(add CHECK constraints)"]
    METADATA["chunk_insert_into_metadata_after_lock<br/>(insert catalog entries)"]
    
    START --> CALC
    CALC --> ADAPTIVE
    ADAPTIVE --> COLLISION
    COLLISION --> ALIGN
    ALIGN --> RESOLVE
    RESOLVE --> INSERT_SLICES
    INSERT_SLICES --> CREATE_CHUNK
    CREATE_CHUNK --> CREATE_TABLE
    CREATE_TABLE --> CONSTRAINTS
    CONSTRAINTS --> METADATA
```

The hypercube calculation process involves:

1. **Tentative Hypercube**: Initial dimension slices are calculated based on the insertion point.
2. **Adaptive Chunking**: If enabled, `ts_calculate_chunk_interval` [sql/chunk.sql:18-22]() may adjust the chunk interval dynamically.
3. **Alignment**: `do_dimension_alignment()` [src/chunk.c:325-368]() cuts the hypercube to align with existing chunk boundaries for aligned dimensions.
4. **Collision Resolution**: `do_collision_resolution()` [src/chunk.c:431-471]() cuts the hypercube to avoid colliding with existing chunks.
5. **Slice Insertion**: New `DimensionSlice` records are inserted into the catalog [src/dimension_slice.c:289-370]().

**Sources:** [src/chunk.c:325-471](), [src/dimension_slice.c:289-370](), [sql/chunk.sql:18-22]()

### Chunk Table and Metadata Creation

The chunk table creation process [src/chunk.c:725-843]():

1. **Chunk ID Assignment**: Obtain next chunk ID from sequence via `get_next_chunk_id()` [src/chunk.c:845-857]().
2. **Table Creation**: `ts_chunk_create_table()` creates the physical table using PostgreSQL's `DefineRelation()` [src/chunk.c:799]().
3. **Toast Table**: Created via `create_toast_table()` [src/chunk.c:682-696]() using the hypertable's storage options.
4. **ACL Copying**: Access control lists are copied from the hypertable via `copy_hypertable_acl_to_relid()` [src/chunk.c:699-702]().
5. **Indexes**: Hypertable indexes are created on the chunk via `ts_chunk_index_create_all()`.
6. **Constraints**: Dimensional CHECK constraints are added via `chunk_add_constraints()` [src/chunk.c:592-606]().
7. **Metadata Insertion**: Catalog entries are finalized in `chunk_insert_into_metadata_after_lock()` [src/chunk.c:913-920]().

**Sources:** [src/chunk.c:592-920](), [src/chunk.c:725-857]()

## SubspaceStore Cache

### Cache Architecture

The SubspaceStore is a tree-structured cache for efficient chunk lookup:

```mermaid
graph TD
    ROOT["SubspaceStore origin<br/>(SubspaceStoreInternalNode)"]
    DIM1_VEC["DimensionVec for time dimension"]
    SLICE1A["DimensionSlice<br/>[2024-01-01, 2024-01-08)"]
    SLICE1B["DimensionSlice<br/>[2024-01-08, 2024-01-15)"]
    DIM2_VEC_A["DimensionVec for device dimension"]
    DIM2_VEC_B["DimensionVec for device dimension"]
    SLICE2A["DimensionSlice<br/>device hash >= 0"]
    SLICE2B["DimensionSlice<br/>device hash < 0"]
    CHUNK1["Chunk *<br/>(leaf)"]
    CHUNK2["Chunk *<br/>(leaf)"]
    
    ROOT --> DIM1_VEC
    DIM1_VEC --> SLICE1A
    DIM1_VEC --> SLICE1B
    SLICE1A --> DIM2_VEC_A
    DIM2_VEC_A --> SLICE2A
    DIM2_VEC_A --> SLICE2B
    SLICE2A --> CHUNK1
    SLICE2B --> CHUNK2
```

The SubspaceStore [src/subspace_store.c:23-38]() is a tree where:
- Nodes contain `DimensionVec` structures [src/dimension_vector.c]().
- Each `DimensionSlice` at level N points to a `DimensionVec` for dimension N+1.
- Leaf `DimensionSlice` objects point to the actual `Chunk` storage.

**Cache Operations**

| Operation | Function | Description |
|-----------|----------|-------------|
| Initialize | `ts_subspace_store_init()` [src/subspace_store.c:72-85]() | Create cache with `max_items` limit. |
| Add chunk | `ts_subspace_store_add()` [src/subspace_store.c:87-179]() | Insert chunk into tree, evicting oldest if at capacity. |
| Find chunk | `ts_subspace_store_get()` [src/subspace_store.c:144-189]() | Navigate tree following point coordinates. |

**Sources:** [src/subspace_store.c:23-189](), [src/subspace_store.h:21-33]()

## Chunk Modification Operations

### Merge Chunks

**Chunk Merging** combines adjacent chunks along a specified dimension. The process is handled in `tsl/src/chunk_merge.c` (and exposed via SQL).

```mermaid
graph TD
    START["ts_chunk_merge_on_dimension"]
    VALIDATE["Validate chunks are adjacent"]
    LOCK["Lock both chunks and slices"]
    UPDATE_SLICE["Update chunk's slice range"]
    MOVE_DATA["INSERT INTO target_chunk<br/>SELECT * FROM merge_chunk"]
    DELETE_MERGE["Delete merge chunk metadata"]
    DROP_TABLE["DROP TABLE merge_chunk"]
    
    START --> VALIDATE
    VALIDATE --> LOCK
    LOCK --> UPDATE_SLICE
    UPDATE_SLICE --> MOVE_DATA
    MOVE_DATA --> DELETE_MERGE
    DELETE_MERGE --> DROP_TABLE
```

The merge process:
1. Validates that the chunks are adjacent in the hyperspace.
2. Updates the target chunk's dimension slice range to encompass both.
3. Moves data and deletes the redundant chunk.

**Sources:** [tsl/src/chunk_merge.c](), [tsl/test/sql/merge_chunks.sql]()

### Attach and Detach Chunks

**Attaching Chunks** adds an existing table as a chunk to a hypertable. This is exposed via `attach_chunk` [sql/chunk.sql:86-89]().

1. **Validation**: Ensures table structure matches the hypertable.
2. **Cube Creation**: `hypercube_from_jsonb` [tsl/src/chunk_api.c:103-235]() parses the provided dimensional ranges.
3. **Collision Check**: Ensures the new chunk doesn't overlap existing ones.
4. **Metadata**: Inserts records into `_timescaledb_catalog.chunk`.

**Detaching Chunks** [sql/chunk.sql:83-84]() removes a chunk from a hypertable while keeping the table data intact.

**Sources:** [tsl/src/chunk_api.c:103-235](), [sql/chunk.sql:83-89]()

## Chunk Status Management

### Status Flags

Chunks have status flags [src/chunk.h:31-36]() stored in the `status` column:

| Flag | Value | Description |
|------|-------|-------------|
| `CHUNK_COMPRESS_NONE` | 0 | Normal uncompressed chunk. |
| `CHUNK_COMPRESS_UNORDERED` | 1 | Compressed, but requires re-ordering. |
| `CHUNK_COMPRESS_ORDERED` | 2 | Compressed and ordered. |
| `CHUNK_FROZEN` | 4 | Read-only chunk (updates/deletes blocked). |

### Frozen Chunks

Chunks can be "frozen" to prevent modifications [sql/chunk.sql:59-65]().
- `freeze_chunk(chunk)`: Sets the frozen bit in the status column.
- `unfreeze_chunk(chunk)`: Clears the frozen bit.
- While frozen, `INSERT`, `UPDATE`, `DELETE`, and `TRUNCATE` operations on the chunk will fail [tsl/test/expected/chunk_utils_internal.out:90-108]().

**Sources:** [src/chunk.h:31-36](), [sql/chunk.sql:59-65](), [tsl/test/expected/chunk_utils_internal.out:90-108]()

## Chunk Constraints

### Dimensional Constraints

Dimensional constraints enforce chunk boundaries. They are created via `ts_chunk_constraints_add()` [src/chunk_constraint.c:120-162]().
- **Naming**: Typically `constraint_<dimension_slice_id>` [src/chunk_constraint.c:95-98]().
- **Metadata**: Stored in `_timescaledb_catalog.chunk_constraint` [src/chunk_constraint.c:203-221]().

**Sources:** [src/chunk_constraint.c:95-221]()

## Chunk Deletion

Chunk deletion can be performed on single chunks or in batches:
- `ts_chunk_drop_chunks` [sql/ddl_api.sql:101-109](): Drops chunks based on time ranges (older_than/newer_than).
- `ts_chunk_drop_single_chunk` [sql/chunk.sql:69-71](): Drops a specific chunk by its OID.

The process removes the physical table, its metadata in `_timescaledb_catalog.chunk`, and associated constraints [src/chunk.c:196-202]().

**Sources:** [sql/ddl_api.sql:101-109](), [sql/chunk.sql:69-71](), [src/chunk.c:196-202]()

---

# Page: Catalog Schema and Metadata

# Catalog Schema and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9711](.unreleased/pr_9711)
- [scripts/dump_meta_data.sql](scripts/dump_meta_data.sql)
- [sql/chunk_constraint.sql](sql/chunk_constraint.sql)
- [sql/ddl_api.sql](sql/ddl_api.sql)
- [sql/size_utils.sql](sql/size_utils.sql)
- [sql/util_internal_table_ddl.sql](sql/util_internal_table_ddl.sql)
- [sql/util_time.sql](sql/util_time.sql)
- [src/chunk.c](src/chunk.c)
- [src/chunk.h](src/chunk.h)
- [src/chunk_constraint.c](src/chunk_constraint.c)
- [src/chunk_constraint.h](src/chunk_constraint.h)
- [src/dimension.c](src/dimension.c)
- [src/dimension.h](src/dimension.h)
- [src/dimension_slice.c](src/dimension_slice.c)
- [src/dimension_slice.h](src/dimension_slice.h)
- [src/hypercube.c](src/hypercube.c)
- [src/hypercube.h](src/hypercube.h)
- [src/hypertable.c](src/hypertable.c)
- [src/hypertable.h](src/hypertable.h)
- [src/ts_catalog/CMakeLists.txt](src/ts_catalog/CMakeLists.txt)
- [src/ts_catalog/catalog.c](src/ts_catalog/catalog.c)
- [src/ts_catalog/catalog.h](src/ts_catalog/catalog.h)
- [src/ts_catalog/continuous_aggs_jobs_refresh_ranges.c](src/ts_catalog/continuous_aggs_jobs_refresh_ranges.c)
- [src/ts_catalog/continuous_aggs_jobs_refresh_ranges.h](src/ts_catalog/continuous_aggs_jobs_refresh_ranges.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [test/expected/constraint.out](test/expected/constraint.out)
- [test/expected/create_chunks.out](test/expected/create_chunks.out)
- [test/expected/dump_meta.out](test/expected/dump_meta.out)
- [test/expected/partitioning.out](test/expected/partitioning.out)
- [test/expected/size_utils.out](test/expected/size_utils.out)
- [test/sql/constraint.sql](test/sql/constraint.sql)
- [test/sql/create_chunks.sql](test/sql/create_chunks.sql)
- [test/sql/dump_meta.sql](test/sql/dump_meta.sql)
- [test/sql/partitioning.sql](test/sql/partitioning.sql)
- [test/sql/size_utils.sql](test/sql/size_utils.sql)
- [tsl/test/expected/cagg_refresh_cleanup.out](tsl/test/expected/cagg_refresh_cleanup.out)
- [tsl/test/isolation/expected/cagg_concurrent_register.out](tsl/test/isolation/expected/cagg_concurrent_register.out)
- [tsl/test/isolation/expected/cagg_refresh_cleanup_register.out](tsl/test/isolation/expected/cagg_refresh_cleanup_register.out)
- [tsl/test/isolation/specs/cagg_concurrent_register.spec](tsl/test/isolation/specs/cagg_concurrent_register.spec)
- [tsl/test/isolation/specs/cagg_refresh_cleanup_register.spec](tsl/test/isolation/specs/cagg_refresh_cleanup_register.spec)
- [tsl/test/sql/cagg_refresh_cleanup.sql](tsl/test/sql/cagg_refresh_cleanup.sql)

</details>



## Purpose and Scope

This page documents the internal catalog tables that store all metadata for TimescaleDB objects including hypertables, chunks, dimensions, dimension slices, constraints, continuous aggregates, and background jobs. These catalog tables form the foundation of TimescaleDB's partitioning and time-series functionality.

For information about how hypertables are created and configured, see [Creating and Configuring Hypertables](#2.1). For information about how chunks are managed and partitioned based on this metadata, see [Chunk Lifecycle Management](#2.2).

---

## Catalog Schema Organization

TimescaleDB uses three separate PostgreSQL schemas to organize its metadata:

| Schema | Purpose | Access Level |
|--------|---------|--------------|
| `_timescaledb_catalog` | Core metadata tables for hypertables, chunks, dimensions, and constraints | Internal, modified only by extension code with elevated privileges |
| `_timescaledb_config` | User-configurable settings like background job definitions | Can be modified by users with appropriate permissions |
| `_timescaledb_internal` | Runtime state and statistics (e.g., job execution history) | Internal, stores transient operational data |

All catalog modifications require elevated privileges via `CatalogSecurityContext`, which temporarily switches to the catalog owner's security context. This is implemented in functions like `ts_catalog_database_info_become_owner()` and `ts_catalog_restore_user()`.

**Sources:**
- [src/ts_catalog/catalog.h:1-20]()
- [src/hypertable.c:116-136]()
- [src/chunk.c:191-204]()

---

## Core Catalog Tables

### Table: `_timescaledb_catalog.hypertable`

Stores the definition and configuration of each hypertable.

**Schema Definition:**

| Column Name | Type | Description |
|-------------|------|-------------|
| `id` | integer | Primary key, unique hypertable identifier |
| `schema_name` | name | Schema containing the hypertable table |
| `table_name` | name | Name of the hypertable table |
| `associated_schema_name` | name | Schema where chunks are created |
| `associated_table_prefix` | name | Prefix for chunk table names |
| `num_dimensions` | smallint | Number of partitioning dimensions |
| `chunk_sizing_func_schema` | name | Schema of adaptive chunking function |
| `chunk_sizing_func_name` | name | Name of adaptive chunking function |
| `chunk_target_size` | bigint | Target chunk size in bytes for adaptive chunking |
| `compression_state` | smallint | Compression state: 0=off, 1=enabled, 2=internal compression table |
| `compressed_hypertable_id` | integer | ID of compressed hypertable if compression enabled |
| `status` | integer | Status flags for the hypertable |

**Key Constants:**
- `INVALID_HYPERTABLE_ID = 0` ([src/hypertable.h:21]())
- `HypertableCompressionOff = 0` ([src/hypertable.h:30]())
- `HypertableCompressionEnabled = 1` ([src/hypertable.h:31]())
- `HypertableInternalCompressionTable = 2` ([src/hypertable.h:32]())

The `FormData_hypertable` structure represents a row from this table in memory. Functions like `ts_hypertable_formdata_fill()` populate this structure from tuple data.

**Sources:**
- [src/hypertable.c:149-189]()
- [src/hypertable.c:191-230]()
- [src/hypertable.h:21-42]()

---

### Table: `_timescaledb_catalog.chunk`

Stores metadata for each chunk (partitioned table) within a hypertable.

**Schema Definition:**

| Column Name | Type | Description |
|-------------|------|-------------|
| `id` | integer | Primary key, unique chunk identifier |
| `hypertable_id` | integer | Foreign key to hypertable table |
| `schema_name` | name | Schema containing the chunk table |
| `table_name` | name | Name of the chunk table |
| `compressed_chunk_id` | integer | ID of compressed version of this chunk (NULL if uncompressed) |
| `status` | integer | Status flags (compressed, frozen, partial, etc.) |
| `osm_chunk` | boolean | Whether this is an OSM (Object Storage Management) chunk |
| `creation_time` | bigint | Timestamp when chunk was created |

**Status Flag Constants:**
- `CHUNK_COMPRESS_NONE = 0` ([src/chunk.h:33]())
- `CHUNK_COMPRESS_UNORDERED = 1` ([src/chunk.h:34]())
- `CHUNK_COMPRESS_ORDERED = 2` ([src/chunk.h:35]())

The `FormData_chunk` structure represents a chunk catalog entry. The `Chunk` structure extends this with runtime information like the table OID and constraint list.

**Sources:**
- [src/chunk.c:159-186]()
- [src/chunk.c:188-220]()
- [src/chunk.h:19-20]()
- [src/chunk.h:62-77]()

---

### Table: `_timescaledb_catalog.dimension`

Stores partitioning dimension definitions for each hypertable.

**Schema Definition:**

| Column Name | Type | Description |
|-------------|------|-------------|
| `id` | integer | Primary key, unique dimension identifier |
| `hypertable_id` | integer | Foreign key to hypertable table |
| `column_name` | name | Name of the partitioning column |
| `column_type` | oid | PostgreSQL type OID of the column |
| `aligned` | boolean | Whether dimension uses alignment for consistent chunk boundaries |
| `num_slices` | smallint | Number of slices for closed dimensions (space partitioning) |
| `partitioning_func_schema` | name | Schema of custom partitioning function |
| `partitioning_func` | name | Name of custom partitioning function |
| `interval_length` | bigint | Interval length for open dimensions (time partitioning) |
| `compress_interval_length` | bigint | Compression interval for this dimension |
| `integer_now_func_schema` | name | Schema of custom "now" function for integer time |
| `integer_now_func` | name | Name of custom "now" function for integer time |

**Dimension Types:**
- **Open Dimension** (`DIMENSION_TYPE_OPEN`): Time-based partitioning with configurable intervals.
- **Closed Dimension** (`DIMENSION_TYPE_CLOSED`): Space-based partitioning with a fixed number of slices.

The type is determined by checking which partitioning fields are NULL in `dimension_type()` ([src/dimension.c:164-182]()).

**Sources:**
- [src/dimension.c:184-260]()
- [src/dimension.h:63-69]()
- [src/dimension.h:71-78]()

---

### Table: `_timescaledb_catalog.dimension_slice`

Stores the range boundaries for each dimension slice. A chunk's position in N-dimensional space is defined by a collection of dimension slices (one per dimension), forming a hypercube.

**Schema Definition:**

| Column Name | Type | Description |
|-------------|------|-------------|
| `id` | integer | Primary key, unique dimension slice identifier |
| `dimension_id` | integer | Foreign key to dimension table |
| `range_start` | bigint | Inclusive start of the slice range |
| `range_end` | bigint | Exclusive end of the slice range |

The `DimensionSlice` structure ([src/dimension_slice.h:39-44]()) represents a slice in memory. Internal time values are converted from various Postgres types using `ts_time_value_to_internal()` ([src/utils.c:157-251]()).

**Sources:**
- [src/dimension_slice.c:64-80]()
- [src/dimension_slice.c:82-109]()
- [src/utils.c:157-251]()

---

### Table: `_timescaledb_catalog.chunk_constraint`

Stores the mapping between chunks and their constraints, including dimension constraints (defining chunk boundaries) and inherited constraints from the hypertable.

**Schema Definition:**

| Column Name | Type | Description |
|-------------|------|-------------|
| `chunk_id` | integer | Foreign key to chunk table |
| `dimension_slice_id` | integer | Foreign key to dimension_slice (NULL for non-dimension constraints) |
| `constraint_name` | name | Name of the PostgreSQL constraint on the chunk table |
| `hypertable_constraint_name` | name | Name of the hypertable constraint this inherits from |

**Sources:**
- [src/chunk_constraint.c:164-186]()
- [src/chunk_constraint.c:226-239]()

---

## Catalog Table Relationships

The following diagram illustrates the structural relationships between core metadata entities.

```mermaid
erDiagram
    "FormData_hypertable" ||--o{ "FormData_dimension" : "has"
    "FormData_hypertable" ||--o{ "FormData_chunk" : "contains"
    "FormData_dimension" ||--o{ "FormData_dimension_slice" : "defines ranges"
    "FormData_chunk" ||--o{ "FormData_chunk_constraint" : "has"
    "FormData_dimension_slice" ||--o{ "FormData_chunk_constraint" : "constrains"
    
    "FormData_hypertable" {
        int32 id PK
        name schema_name
        name table_name
        int16 num_dimensions
        int16 compression_state
    }
    
    "FormData_chunk" {
        int32 id PK
        int32 hypertable_id FK
        name table_name
        int32 compressed_chunk_id
        bigint creation_time
    }
    
    "FormData_dimension" {
        int32 id PK
        int32 hypertable_id FK
        name column_name
        bigint interval_length
        int16 num_slices
    }
    
    "FormData_dimension_slice" {
        int32 id PK
        int32 dimension_id FK
        bigint range_start
        bigint range_end
    }
    
    "FormData_chunk_constraint" {
        int32 chunk_id FK
        int32 dimension_slice_id FK
        name constraint_name
        name hypertable_constraint_name
    }
```

**Sources:**
- [src/hypertable.h:42-50]()
- [src/chunk.h:62-77]()
- [src/dimension.h:71-78]()
- [src/chunk_constraint.h:14-26]()

---

## Hypercube and Chunk Identification

A chunk's position in the N-dimensional hyperspace is represented as a `Hypercube` ([src/hypercube.h:18-24]())—a collection of dimension slices. The following diagram maps the logical flow of locating or creating a chunk for a specific data point.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PointVal["Data Point (e.g. Timestamp)"]
        FindChunk["Find or Create Chunk"]
    end

    subgraph "Code Entity Space"
        ts_hyperspace_calculate_point["ts_hyperspace_calculate_point()"]
        ts_chunk_find_for_point["ts_chunk_find_for_point()"]
        ts_chunk_create_for_point["ts_chunk_create_for_point()"]
        ts_dimension_calculate_default_slice["ts_dimension_calculate_default_slice()"]
        
        PointVal --> ts_hyperspace_calculate_point
        ts_hyperspace_calculate_point --> ts_chunk_find_for_point
        ts_chunk_find_for_point -- "Not Found" --> ts_chunk_create_for_point
        ts_chunk_create_for_point --> ts_dimension_calculate_default_slice
    end

    subgraph "Catalog Interaction"
        DIM_SLICE["_timescaledb_catalog.dimension_slice"]
        CHUNK_CONST["_timescaledb_catalog.chunk_constraint"]
        
        ts_dimension_calculate_default_slice -.-> DIM_SLICE
        ts_chunk_find_for_point -.-> CHUNK_CONST
    end
```

**Sources:**
- [src/dimension.c:167-168]()
- [src/chunk.h:159-161]()
- [src/dimension.h:103-111]()

---

## Catalog Operations and Security

Modifying catalog tables requires bypassing standard RLS and permission checks using the extension's internal security context.

### Tuple-Level Locking and Update Pattern
To update a catalog entry (e.g., updating chunk status), the system follows a strict protocol:

1. **Lock Tuple**: Use `ts_scan_iterator_create()` with `SCANNER_F_KEEPLOCK` and `LockTupleExclusive` ([src/dimension_slice.c:120-126]()).
2. **Elevate Privileges**: Call `ts_catalog_database_info_become_owner()` ([src/dimension_slice.c:198]()).
3. **Perform Update**: Execute `ts_catalog_update_tid()` with the modified heap tuple ([src/dimension_slice.c:199]()).
4. **Restore Context**: Call `ts_catalog_restore_user()` ([src/dimension_slice.c:200]()).

```mermaid
sequenceDiagram
    participant Code as src/dimension_slice.c
    participant Scanner as src/scanner.c
    participant Catalog as src/ts_catalog/catalog.c
    participant PG as PostgreSQL Heap

    Code->>Scanner: ts_scan_iterator_create(DIMENSION_SLICE, RowShareLock)
    Scanner->>PG: table_tuple_lock(LockTupleExclusive)
    Code->>Catalog: ts_catalog_database_info_become_owner()
    Code->>Catalog: ts_catalog_update_tid(rel, tid, new_tuple)
    Catalog->>PG: heap_update()
    Code->>Catalog: ts_catalog_restore_user()
```

**Sources:**
- [src/dimension_slice.c:111-176]()
- [src/dimension_slice.c:187-203]()
- [src/chunk.c:158-186]()

---

## Metadata Utilities

TimescaleDB provides several SQL-level functions and views to inspect metadata and calculate storage metrics.

### Relation Size Calculation
The catalog metadata is joined with standard PostgreSQL statistics to provide detailed hypertable sizes.

| Function | Source | Description |
|----------|--------|-------------|
| `hypertable_detailed_size` | [sql/size_utils.sql:120]() | Returns per-node/per-component bytes for a hypertable |
| `hypertable_size` | [sql/size_utils.sql:161]() | Returns total bytes including all chunks and indexes |
| `relation_size` | [sql/size_utils.sql:11]() | Internal C function for component-level size (heap, index, toast) |

**Sources:**
- [sql/size_utils.sql:11-43]()
- [sql/size_utils.sql:120-158]()

---

# Page: DDL Operations on Hypertables

# DDL Operations on Hypertables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9648](.unreleased/pr_9648)
- [src/chunk_index.c](src/chunk_index.c)
- [src/chunk_index.h](src/chunk_index.h)
- [src/indexing.c](src/indexing.c)
- [src/indexing.h](src/indexing.h)
- [src/process_utility.c](src/process_utility.c)
- [src/trigger.c](src/trigger.c)
- [src/trigger.h](src/trigger.h)
- [test/expected/alter.out](test/expected/alter.out)
- [test/expected/drop_schema.out](test/expected/drop_schema.out)
- [test/expected/index.out](test/expected/index.out)
- [test/expected/triggers.out](test/expected/triggers.out)
- [test/expected/truncate.out](test/expected/truncate.out)
- [test/sql/alter.sql](test/sql/alter.sql)
- [test/sql/index.sql](test/sql/index.sql)
- [test/sql/triggers.sql](test/sql/triggers.sql)
- [test/sql/truncate.sql](test/sql/truncate.sql)
- [tsl/src/compression/create.c](tsl/src/compression/create.c)
- [tsl/src/compression/create.h](tsl/src/compression/create.h)
- [tsl/test/expected/compression.out](tsl/test/expected/compression.out)
- [tsl/test/expected/compression_ddl.out](tsl/test/expected/compression_ddl.out)
- [tsl/test/expected/compression_errors.out](tsl/test/expected/compression_errors.out)
- [tsl/test/sql/compression.sql](tsl/test/sql/compression.sql)
- [tsl/test/sql/compression_ddl.sql](tsl/test/sql/compression_ddl.sql)
- [tsl/test/sql/compression_errors.sql](tsl/test/sql/compression_errors.sql)
- [tsl/test/sql/include/compression_alter.sql](tsl/test/sql/include/compression_alter.sql)

</details>



## Purpose and Scope

This page documents how TimescaleDB intercepts and handles DDL (Data Definition Language) operations on hypertables, including `ALTER TABLE`, `DROP`, `TRUNCATE`, `VACUUM`, and schema modification commands. When a DDL command is executed on a hypertable, TimescaleDB must ensure the operation is valid and propagate it to all underlying chunks while maintaining catalog consistency.

For information about creating hypertables, see [Creating and Configuring Hypertables](#2.1). For chunk lifecycle operations, see [Chunk Lifecycle Management](#2.2). For catalog metadata structure, see [Catalog Schema and Metadata](#2.3).

## PostgreSQL Hook Integration

TimescaleDB intercepts DDL operations by registering a `ProcessUtility` hook, which PostgreSQL calls for all utility commands (non-SELECT/INSERT/UPDATE/DELETE statements).

**Hook Registration Flow:**

```mermaid
graph TB
    PG_INIT["_PG_init()<br/>(Extension Load)"]
    HOOK_INIT["_process_utility_init()"]
    SAVE_PREV["Save prev_ProcessUtility_hook"]
    SET_HOOK["Set ProcessUtility_hook =<br/>timescaledb_ProcessUtility"]
    
    DDL_CMD["User DDL Command<br/>(ALTER TABLE, DROP, etc)"]
    PG_EXEC["PostgreSQL Executor"]
    TS_HOOK["timescaledb_ProcessUtility()"]
    DISPATCH["Command Type Dispatch"]
    HANDLER["Specific Handler Function"]
    PREV_HOOK["prev_ProcessUtility()<br/>(Standard or Other Extension)"]
    
    PG_INIT --> HOOK_INIT
    HOOK_INIT --> SAVE_PREV
    SAVE_PREV --> SET_HOOK
    
    DDL_CMD --> PG_EXEC
    PG_EXEC --> TS_HOOK
    TS_HOOK --> DISPATCH
    DISPATCH --> HANDLER
    HANDLER --> PREV_HOOK
```

Sources: [src/process_utility.c:104-107](), [src/process_utility.c:118-139]()

The main hook function uses a `ProcessUtilityArgs` structure to pass context and determines whether to handle the command directly or pass it through to the standard PostgreSQL logic. The context is tracked via `last_process_utility_context` to manage transaction checks inside procedures like `refresh_cagg`.

Sources: [src/process_utility.c:108-110](), [src/process_utility.c:134-138]()

## ALTER TABLE Operations

### Operation Dispatch and Validation

When an `ALTER TABLE` command targets a hypertable, TimescaleDB validates the operation and propagates it to chunks if necessary. It also performs strict checks to see if the relation is a chunk or a continuous aggregate materialization table.

```mermaid
graph TB
    ALTER["ALTER TABLE Statement"]
    GET_RELID["Get relation OID"]
    IS_HT{"Is Hypertable?"}
    IS_CHUNK{"Is Chunk?"}
    IS_CAGG{"Is CAGG<br/>Materialization?"}
    
    CHECK_CHUNK["check_chunk_alter_table_operation_allowed()"]
    CHECK_CAGG["check_continuous_agg_alter_table_allowed()"]
    CHECK_COMPRESS["check_alter_table_allowed_on_ht_with_compression()"]
    
    ALLOWED{"Operation<br/>Allowed?"}
    ERROR["ereport(ERROR)"]
    
    PROCESS_CMD["Process ALTER Command"]
    PROPAGATE["foreach_chunk()<br/>Apply to all chunks"]
    COMPLETE["Complete Operation"]
    
    ALTER --> GET_RELID
    GET_RELID --> IS_HT
    IS_HT -->|Yes| CHECK_COMPRESS
    IS_HT -->|No| IS_CHUNK
    IS_CHUNK -->|Yes| CHECK_CHUNK
    IS_CHUNK -->|No| IS_CAGG
    IS_CAGG -->|Yes| CHECK_CAGG
    IS_CAGG -->|No| COMPLETE
    
    CHECK_CHUNK --> ALLOWED
    CHECK_CAGG --> ALLOWED
    CHECK_COMPRESS --> ALLOWED
    
    ALLOWED -->|No| ERROR
    ALLOWED -->|Yes| PROCESS_CMD
    
    PROCESS_CMD --> PROPAGATE
    PROPAGATE --> COMPLETE
```

Sources: [src/process_utility.c:141-142](), [src/process_utility.c:243-244]()

### Allowed ALTER TABLE Subtypes

The following subcommands are specifically checked for chunks and compressed hypertables:

| Subcommand | Chunks | Compressed HT | Notes |
|------------|--------|---------------|-------|
| `AT_SetOptions` | ✓ | ✓ | Allowed on chunks [src/process_utility.c:165]() |
| `AT_SetStatistics` | ✓ | ✓ | Allowed on chunks [src/process_utility.c:170]() |
| `AT_SetTableSpace` | ✓ | ✓ | Allowed on chunks [src/process_utility.c:176]() |
| `AT_AddConstraint` | ✗* | ✓ | *Blocked on OSM chunks [src/process_utility.c:187-191]() |
| `AT_DropConstraint`| ✗** | ✓ | **Cannot drop inherited constraints [src/process_utility.c:218-222]() |
| `AT_AlterColumnType`| ✗ | ✗*** | ***Blocked if compressed chunks exist [src/process_utility.c:327-334]() |

### Chunk Constraint Restrictions

Direct `ALTER TABLE` operations on chunks are restricted to prevent metadata inconsistency. Users attempting to drop inherited constraints on chunks receive guidance to perform the action on the parent hypertable.

Sources: [src/process_utility.c:217-222]()

### Index Handling and Attribute Mapping

When an index is added to a hypertable, it must be created on all chunks. Because chunks may have different physical column orders (e.g., due to `DROP COLUMN` on the hypertable followed by new chunk creation), attribute numbers must be mapped.

**Entity Mapping for Index Creation:**

| System Entity | Code Entity | Description |
|---------------|-------------|-------------|
| Index Info | `IndexInfo` | PostgreSQL structure describing index attributes [src/chunk_index.c:144]() |
| Attribute Mapper | `ts_map_attno` | Maps hypertable column index to chunk column index [src/chunk_index.c:114]() |
| Index Builder | `ts_adjust_indexinfo_attnos` | Adjusts `IndexInfo` to match chunk layout [src/chunk_index.c:144-166]() |

Sources: [src/chunk_index.c:112-116](), [src/chunk_index.c:138-140]()

## DROP and TRUNCATE Operations

### DROP Handling

When dropping schemas or procedures, TimescaleDB checks for dependent background jobs. If a job is associated with the object being dropped, TimescaleDB handles the dependency based on the `DropBehavior`.

Sources: [src/process_utility.c:114-115](), [tsl/src/compression/create.c:25-26]()

### TRUNCATE Propagation

`TRUNCATE` on a hypertable is intercepted to ensure that the operation affects the underlying chunks. For compressed hypertables, additional logic ensures that both the uncompressed and compressed representations are cleared.

Sources: [test/sql/truncate.sql:1-5]()

## VACUUM and ANALYZE Operations

### VACUUM Processing Flow

`VACUUM` and `ANALYZE` operations on hypertables are expanded to include all chunks. If a hypertable has compression enabled, the `VACUUM` operation also targets the compressed internal tables.

```mermaid
graph TB
    VACUUM_CMD["VACUUM/ANALYZE hypertable"]
    GET_HT["Get Hypertable"]
    
    subgraph ChunkIteration [Chunk Propagation]
        ADD_CHUNK["Add chunk to vacuum list"]
        CHECK_COMP["Is Chunk Compressed?"]
        ADD_COMP["Add _compressed_hypertable chunk"]
    end
    
    EXEC_VAC["Execute standard VACUUM"]
    
    VACUUM_CMD --> GET_HT
    GET_HT --> ADD_CHUNK
    ADD_CHUNK --> CHECK_COMP
    CHECK_COMP -->|Yes| ADD_COMP
    CHECK_COMP -->|No| EXEC_VAC
    ADD_COMP --> EXEC_VAC
```

Sources: [tsl/test/sql/compression_ddl.sql:29](), [src/process_utility.c:31]()

### Columnstore Rebuild

A `VACUUM FULL` operation on a compressed chunk might trigger a columnstore rebuild if the chunk has "missing attributes" (attributes added via `ALTER TABLE` that haven't been materialized in the compressed format yet).

Sources: [tsl/src/compression/create.c:105-121]()

## Compression-Specific DDL Restrictions

### Schema Modifications on Compressed Hypertables

Hypertables with compression enabled have specific validation rules for schema changes to prevent data corruption in the columnar storage.

| Operation | Restriction | Source |
|-----------|-------------|--------|
| `ADD COLUMN` | Blocked if name uses reserved prefix `_ts_meta_` | [tsl/test/expected/compression_errors.out:97-98]() |
| `ADD COLUMN` | Blocked on tables with Row Level Security (RLS) | [tsl/test/expected/compression_errors.out:58-59]() |
| `ALTER TYPE` | Blocked if compressed chunks exist | [src/process_utility.c:327-334]() |
| `ADD COLUMN` | Allowed with `DEFAULT` and `NOT NULL` if constant | [tsl/test/expected/compression_ddl.out:94]() |

### Compression Settings Validation

When `ALTER TABLE ... SET (timescaledb.compress)` is called, the system validates the `segmentby` and `orderby` columns.

*   **Segmentby/Orderby overlap**: A column cannot be used for both ordering and segmenting. [tsl/test/expected/compression_errors.out:27-32]()
*   **Index Key Limit**: The combined number of segmentby keys and orderby keys (which generate 2 metadata keys each for min/max) cannot exceed PostgreSQL's `INDEX_MAX_KEYS`. [tsl/src/compression/create.c:130-145]()

## Tablespace Management

TimescaleDB manages tablespaces for both uncompressed and compressed chunks. When a hypertable's tablespace is changed, the operation cascades.

*   **Cascading**: `ALTER TABLE hypertable SET TABLESPACE` moves both uncompressed chunks and their corresponding compressed chunks. [tsl/test/sql/compression_ddl.sql:88-92]()
*   **Direct Chunk Move**: Moving an uncompressed chunk directly is supported, but moving a compressed chunk directly is typically blocked to maintain alignment. [tsl/test/sql/compression_ddl.sql:112-113]()

Sources: [tsl/test/sql/compression_ddl.sql:61-68](), [src/chunk_index.c:175-191]()

## Security and Permissions

### ACL Propagation

Access Control Lists (ACLs) and ownership are propagated from the hypertable to the chunks. When the owner of a hypertable is changed via `ALTER TABLE ... OWNER TO`, the background jobs associated with that hypertable (e.g., compression policies) must also have their ownership updated to the new role.

Sources: [src/process_utility.c:114-115]()

---

# Page: Compression System

# Compression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/guc.c](src/guc.c)
- [src/guc.h](src/guc.h)
- [src/process_utility.c](src/process_utility.c)
- [tsl/src/compression/api.c](tsl/src/compression/api.c)
- [tsl/src/compression/api.h](tsl/src/compression/api.h)
- [tsl/src/compression/compression.c](tsl/src/compression/compression.c)
- [tsl/src/compression/compression.h](tsl/src/compression/compression.h)
- [tsl/src/compression/create.c](tsl/src/compression/create.c)
- [tsl/src/compression/create.h](tsl/src/compression/create.h)
- [tsl/src/compression/recompress.c](tsl/src/compression/recompress.c)
- [tsl/test/expected/compression.out](tsl/test/expected/compression.out)
- [tsl/test/expected/compression_ddl.out](tsl/test/expected/compression_ddl.out)
- [tsl/test/expected/compression_errors.out](tsl/test/expected/compression_errors.out)
- [tsl/test/sql/CMakeLists.txt](tsl/test/sql/CMakeLists.txt)
- [tsl/test/sql/compression.sql](tsl/test/sql/compression.sql)
- [tsl/test/sql/compression_ddl.sql](tsl/test/sql/compression_ddl.sql)
- [tsl/test/sql/compression_errors.sql](tsl/test/sql/compression_errors.sql)
- [tsl/test/sql/include/compression_alter.sql](tsl/test/sql/include/compression_alter.sql)

</details>



The Compression System in TimescaleDB provides columnar compression for time-series data, significantly reducing storage requirements while maintaining query performance. This system operates at the chunk level, converting row-oriented chunks into a compressed columnar format optimized for time-series workloads.

For information about compression policies that automate compression, see page [Policy Types and Configuration](#5.1).

## Core Architecture

The compression system transforms regular chunks into compressed chunks using specialized compression algorithms. The core data flow involves the `RowCompressor` for compression and `RowDecompressor` for decompression, with compression settings stored in `_timescaledb_catalog.compression_settings`.

### High-Level Compression Architecture

```mermaid
graph TD
    subgraph "User_Interface"
        ALTER_TABLE["ALTER TABLE SET<br/>(timescaledb.compress)"]
        COMPRESS_CHUNK["compress_chunk()"]
        DECOMPRESS_CHUNK["decompress_chunk()"]
        DML["INSERT/UPDATE/DELETE"]
    end

    subgraph "Compression_Configuration"
        SETTINGS["CompressionSettings<br/>(compression_settings.h)"]
        VALIDATE["validate_hypertable_<br/>for_compression()"]
        BUILD_COLS["build_columndefs()"]
    end

    subgraph "Compression_Execution"
        ROW_COMPRESSOR["RowCompressor<br/>(compression.h:235-282)"]
        COMPRESSOR["Compressor<br/>(compression.h:65-72)"]
        ALGORITHMS["CompressionAlgorithmDefinition[]<br/>(compression.c:66-74)"]
        METADATA_BUILDER["BatchMetadataBuilder<br/>(batch_metadata_builder.h)"]
    end

    subgraph "Decompression_Execution"
        ROW_DECOMPRESSOR["RowDecompressor<br/>(compression.h:134-157)"]
        DECOMPRESSION_ITERATOR["DecompressionIterator<br/>(compression.h:76-83)"]
        VECTOR_QUALS["VectorQuals<br/>(vector_quals.h)"]
    end

    subgraph "Storage_Layer"
        COMPRESSED_HYPERTABLE["Internal Compressed<br/>Hypertable"]
        COMPRESSED_CHUNKS["Compressed Chunks<br/>(compress_hyper_X_Y_chunk)"]
        CHUNK_SIZE_CATALOG["compression_chunk_size<br/>catalog table"]
    end

    subgraph "Query_Execution"
        COLUMNAR_SCAN["ColumnarScan<br/>(columnar_scan.c)"]
        DECOMPRESS_NODE["DecompressChunk Node<br/>(decompress_chunk.c)"]
    end

    ALTER_TABLE --> VALIDATE
    VALIDATE --> SETTINGS
    SETTINGS --> BUILD_COLS
    
    COMPRESS_CHUNK --> ROW_COMPRESSOR
    ROW_COMPRESSOR --> COMPRESSOR
    COMPRESSOR --> ALGORITHMS
    ROW_COMPRESSOR --> METADATA_BUILDER
    ALGORITHMS --> COMPRESSED_CHUNKS
    METADATA_BUILDER --> COMPRESSED_CHUNKS
    COMPRESSED_CHUNKS --> COMPRESSED_HYPERTABLE
    COMPRESSED_CHUNKS --> CHUNK_SIZE_CATALOG
    
    DML --> ROW_DECOMPRESSOR
    ROW_DECOMPRESSOR --> DECOMPRESSION_ITERATOR
    DECOMPRESSION_ITERATOR --> COMPRESSED_CHUNKS
    
    COLUMNAR_SCAN --> VECTOR_QUALS
    VECTOR_QUALS --> COMPRESSED_CHUNKS
    COLUMNAR_SCAN --> DECOMPRESS_NODE
    DECOMPRESS_NODE --> ROW_DECOMPRESSOR
    
    DECOMPRESS_CHUNK --> ROW_DECOMPRESSOR
```

Sources: [tsl/src/compression/compression.h:63-282](), [tsl/src/compression/compression.c:66-74](), [tsl/src/compression/create.c:91-104](), [tsl/src/compression/api.c:63-68]().

## Compression Settings and Configuration

Before compressing chunks, you must configure a hypertable for compression by specifying:

1.  **Segment By Columns**: Columns used to divide data into logical groups, stored uncompressed.
2.  **Order By Columns**: Columns used to order rows within each segment, enabling efficient range queries.

For details, see [Enabling and Configuring Compression](#3.1).

```mermaid
graph LR
    subgraph "Compression Configuration"
        HT["Hypertable"]
        CS["CompressionSettings"]
        SEGMENTBY["segmentby columns"]
        ORDERBY["orderby columns"]
    end

    HT -->|"ALTER TABLE ... SET"| CS
    CS -->|"stores"| SEGMENTBY
    CS -->|"stores"| ORDERBY
    SEGMENTBY -->|"influences"| DATA_PARTITIONING["Data Partitioning"]
    ORDERBY -->|"enables"| METADATA_FILTERING["Metadata-based Filtering"]
```

### Compression Settings Table Structure

The catalog table `_timescaledb_catalog.compression_settings` stores the configuration for each hypertable.

| Column | Type | Description |
| :--- | :--- | :--- |
| `relid` | `regclass` | Hypertable OID |
| `compress_relid` | `regclass` | Compressed hypertable OID |
| `segmentby` | `name[]` | Array of segmentby column names |
| `orderby` | `name[]` | Array of orderby column names |
| `orderby_desc` | `bool[]` | If orderby columns are descending |
| `orderby_nullsfirst` | `bool[]` | Null ordering for orderby cols |

Sources: [tsl/src/compression/create.c:92-145](), [tsl/src/compression/compression.h:22-23]().

## Compression Algorithms

TimescaleDB uses specialized compression algorithms based on data type. Each algorithm is defined in a `CompressionAlgorithmDefinition` struct [tsl/src/compression/compression.c:66-74]() that provides function pointers for compression, decompression, and serialization.

For details, see [Compression Algorithms and Columnar Storage](#3.2).

### Algorithm Selection and Implementation

```mermaid
graph TD
    subgraph "CompressionAlgorithm_Enum"
        ARRAY_ALG["COMPRESSION_ALGORITHM_ARRAY<br/>(1)"]
        DICTIONARY_ALG["COMPRESSION_ALGORITHM_DICTIONARY<br/>(2)"]
        GORILLA_ALG["COMPRESSION_ALGORITHM_GORILLA<br/>(3)"]
        DELTADELTA_ALG["COMPRESSION_ALGORITHM_DELTADELTA<br/>(4)"]
        BOOL_ALG["COMPRESSION_ALGORITHM_BOOL<br/>(5)"]
        NULL_ALG["COMPRESSION_ALGORITHM_NULL<br/>(6)"]
        UUID_ALG["COMPRESSION_ALGORITHM_UUID<br/>(7)"]
    end

    subgraph "Algorithm_Definitions"
        ARRAY_DEF["ARRAY_ALGORITHM_DEFINITION<br/>algorithms/array.h"]
        DICTIONARY_DEF["DICTIONARY_ALGORITHM_DEFINITION<br/>algorithms/dictionary.h"]
        GORILLA_DEF["GORILLA_ALGORITHM_DEFINITION<br/>algorithms/gorilla.h"]
        DELTADELTA_DEF["DELTA_DELTA_ALGORITHM_DEFINITION<br/>algorithms/deltadelta.h"]
        BOOL_DEF["BOOL_COMPRESS_ALGORITHM_DEFINITION<br/>algorithms/bool_compress.h"]
        NULL_DEF["NULL_COMPRESS_ALGORITHM_DEFINITION<br/>algorithms/null.h"]
        UUID_DEF["UUID_COMPRESS_ALGORITHM_DEFINITION<br/>algorithms/uuid_compress.h"]
    end

    subgraph "Type_Selection"
        INTEGER_TYPES["Integer Types<br/>(INT2, INT4, INT8)"]
        FLOAT_TYPES["Float Types<br/>(FLOAT4, FLOAT8)"]
        TEXT_TYPE["Text Type<br/>(TEXT, VARCHAR)"]
        BOOL_TYPE["Boolean Type"]
        UUID_TYPE["UUID Type"]
        NULL_ONLY["All NULL Columns"]
    end

    ARRAY_ALG --> ARRAY_DEF
    DICTIONARY_ALG --> DICTIONARY_DEF
    GORILLA_ALG --> GORILLA_DEF
    DELTADELTA_ALG --> DELTADELTA_DEF
    BOOL_ALG --> BOOL_DEF
    NULL_ALG --> NULL_DEF
    UUID_ALG --> UUID_DEF
    
    INTEGER_TYPES -->|"compressor_for_type()"| DELTADELTA_ALG
    FLOAT_TYPES --> GORILLA_ALG
    TEXT_TYPE --> DICTIONARY_ALG
    BOOL_TYPE --> BOOL_ALG
    UUID_TYPE --> UUID_ALG
    NULL_ONLY --> NULL_ALG
```

Sources: [tsl/src/compression/compression.c:66-85](), [tsl/src/compression/compression.h:212-230](), [tsl/src/compression/compression.c:93-103]().

## Compression Process

The `compress_chunk()` function orchestrates the compression workflow. It uses a `RowCompressor` [tsl/src/compression/compression.h:235-282]() to group rows into batches and apply the appropriate `Compressor` [tsl/src/compression/compression.h:64-70]() to each column.

### Compression Workflow

```mermaid
flowchart TD
    START["compress_chunk()<br/>(compression.c:274)"] --> LOCK["Acquire ExclusiveLock<br/>on uncompressed chunk"]
    LOCK --> FIND_INDEX["ts_guc_enable_compression_indexscan:<br/>find matching BTREE index"]
    FIND_INDEX -->|"Index found"| INDEX_SCAN["Index scan"]
    FIND_INDEX -->|"No index"| TUPLESORT["compress_chunk_sort_relation()"]
    
    INDEX_SCAN --> INIT_COMPRESSOR["row_compressor_init()"]
    TUPLESORT --> INIT_COMPRESSOR
    
    INIT_COMPRESSOR --> PROCESS_ROWS["row_compressor_process_ordered_slot()"]
    
    PROCESS_ROWS --> CHECK_GROUP["row_compressor_new_row_is_in_new_group()"]
    CHECK_GROUP -->|"Same group"| CHECK_FULL["row_compressor_is_full()"]
    CHECK_FULL -->|"Not full"| APPEND["row_compressor_append_row()"]
    CHECK_FULL -->|"Full"| FLUSH["row_compressor_flush()"]
    CHECK_GROUP -->|"New group"| FLUSH
    
    APPEND --> COMPRESSOR_APPEND["Compressor->append_val()"]
    
    FLUSH --> BUILD_TUPLE["Build compressed tuple"]
    BUILD_TUPLE --> METADATA["BatchMetadataBuilder"]
    METADATA --> INSERT["BulkWriter->insert()"]
    
    PROCESS_ROWS -->|"All rows processed"| FINAL_FLUSH["Final row_compressor_flush()"]
    FINAL_FLUSH --> CLEANUP["truncate_relation()"]
    CLEANUP --> UPDATE_CATALOG["compression_chunk_size_catalog_insert()"]
```

### Batch Size Control

The compression system uses `TARGET_COMPRESSED_BATCH_SIZE` (default 1000) at [tsl/src/compression/compression.h:178]() as a heuristic. The GUC `ts_guc_compression_batch_size_limit` [src/guc.c:125]() allows users to tune this behavior.

Sources: [tsl/src/compression/compression.c:274-597](), [tsl/src/compression/compression.h:178](), [src/guc.c:125]().

## Storage Format

Compressed chunks use an internal columnar format with metadata columns for efficient filtering. The schema is built by `build_columndefs()` at [tsl/src/compression/create.c:92]().

### Metadata Column Layout

Compressed batches include metadata columns like `_ts_meta_count` and min/max columns for `orderby` attributes. Version 2 metadata uses a naming scheme [tsl/src/compression/create.c:167-216]() that incorporates MD5 hashes for long column names to ensure they fit within `NAMEDATALEN`.

| Metadata Type | Naming Function | Pattern |
| :--- | :--- | :--- |
| Min (v1) | `column_segment_min_name` | `_ts_meta_min_<attnum>` |
| Max (v1) | `column_segment_max_name` | `_ts_meta_max_<attnum>` |
| Bloom (v2) | `compressed_column_metadata_name_v2` | `_ts_meta_v2_bloom1_<colname>` |

Sources: [tsl/src/compression/create.c:105-121](), [tsl/src/compression/create.c:167-216]().

## Decompression and Query Execution

Decompression can be explicit via `decompress_chunk()` or transparent during query execution. The `ColumnarScan` and `DecompressChunk` nodes handle the retrieval of data from compressed chunks.

For details, see [Decompression and Query Execution](#3.4).

### Transparent Decompression

Transparent decompression allows standard SQL queries to run against compressed chunks. The system utilizes:
- **Vectorized Operations**: Applying predicates to batches before decompression using `ts_guc_enable_vectorized_aggregation` [src/guc.c:111]().
- **Batch Sorted Merge**: Merging batches in order using `ts_guc_enable_decompression_sorted_merge` [src/guc.c:109]().

Sources: [src/guc.c:109-111](), [tsl/src/compression/compression.h:158-182]().

## DML Operations on Compressed Chunks

While compressed chunks are optimized for read-heavy workloads, TimescaleDB supports `INSERT`, `UPDATE`, and `DELETE` on compressed data.

For details, see [DML Operations on Compressed Chunks](#3.3).

- **Inserts**: Can be directed to uncompressed chunks or handled via `ts_guc_enable_direct_compress_insert` [src/guc.c:72]().
- **Deletes**: Optimized batch deletes are enabled via `ts_guc_enable_compressed_direct_batch_delete` [src/guc.c:102]().
- **Updates**: Involve selective decompression of batches, modified rows are typically moved to uncompressed storage.

Sources: [src/guc.c:72-107]().

## Statistics and Monitoring

The `compression_chunk_size` catalog table [tsl/src/compression/api.c:82-127]() tracks the space savings achieved.

| Metric | Source Field |
| :--- | :--- |
| Uncompressed Size | `uncompressed_heap_size`, `uncompressed_index_size` |
| Compressed Size | `compressed_heap_size`, `compressed_index_size` |
| Row Counts | `numrows_pre_compression`, `numrows_post_compression` |

Sources: [tsl/src/compression/api.c:82-127](), [tsl/test/expected/compression.out:127-152]().

---

# Page: Enabling and Configuring Compression

# Enabling and Configuring Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9632](.unreleased/pr_9632)
- [sql/compression_defaults.sql](sql/compression_defaults.sql)
- [src/process_utility.c](src/process_utility.c)
- [src/ts_catalog/compression_settings.c](src/ts_catalog/compression_settings.c)
- [src/ts_catalog/compression_settings.h](src/ts_catalog/compression_settings.h)
- [tsl/src/compression/README.md](tsl/src/compression/README.md)
- [tsl/src/compression/create.c](tsl/src/compression/create.c)
- [tsl/src/compression/create.h](tsl/src/compression/create.h)
- [tsl/test/expected/compress_auto_sparse_index.out](tsl/test/expected/compress_auto_sparse_index.out)
- [tsl/test/expected/compress_sparse_config.out](tsl/test/expected/compress_sparse_config.out)
- [tsl/test/expected/compression.out](tsl/test/expected/compression.out)
- [tsl/test/expected/compression_ddl.out](tsl/test/expected/compression_ddl.out)
- [tsl/test/expected/compression_defaults.out](tsl/test/expected/compression_defaults.out)
- [tsl/test/expected/compression_errors.out](tsl/test/expected/compression_errors.out)
- [tsl/test/expected/direct_compress_analyze_segmentby.out](tsl/test/expected/direct_compress_analyze_segmentby.out)
- [tsl/test/sql/compress_auto_sparse_index.sql](tsl/test/sql/compress_auto_sparse_index.sql)
- [tsl/test/sql/compress_sparse_config.sql](tsl/test/sql/compress_sparse_config.sql)
- [tsl/test/sql/compression.sql](tsl/test/sql/compression.sql)
- [tsl/test/sql/compression_ddl.sql](tsl/test/sql/compression_ddl.sql)
- [tsl/test/sql/compression_defaults.sql](tsl/test/sql/compression_defaults.sql)
- [tsl/test/sql/compression_errors.sql](tsl/test/sql/compression_errors.sql)
- [tsl/test/sql/direct_compress_analyze_segmentby.sql](tsl/test/sql/direct_compress_analyze_segmentby.sql)
- [tsl/test/sql/include/compression_alter.sql](tsl/test/sql/include/compression_alter.sql)

</details>



## Purpose and Scope

This document explains how to enable and configure columnar compression on TimescaleDB hypertables. It covers the `ALTER TABLE` syntax, segmentby and orderby configuration options, validation rules, and common configuration patterns. For details about the compression algorithms and columnar storage format, see page 3.2. For information about compressing individual chunks and managing compressed data, see page 3.3.

## Basic Compression Enablement

### ALTER TABLE Syntax

Compression is enabled on a hypertable using the `ALTER TABLE` command with TimescaleDB-specific table options. The minimal command enables compression with default settings:

```sql
ALTER TABLE hypertable_name SET (timescaledb.compress);
```

This enables compression but does not automatically compress any data. It sets up the internal structures needed for compression and allows chunks to be compressed later using `compress_chunk()` or compression policies.

**Workflow Diagram: Enabling Compression**

```mermaid
graph TB
    ["ALTER TABLE SET (timescaledb.compress, ...)"] --> ["ts_alter_table_with_clause_parse() (src/with_clause/alter_table_with_clause.c)"]
    ["ts_alter_table_with_clause_parse() (src/with_clause/alter_table_with_clause.c)"] --> ["tsl_process_compress_table() (tsl/src/compression/create.c)"]
    
    subgraph "Compression Setup"
    ["tsl_process_compress_table() (tsl/src/compression/create.c)"] --> ["validate_hypertable_for_compression() (tsl/src/compression/create.c)"]
    ["validate_hypertable_for_compression() (tsl/src/compression/create.c)"] --> ["ts_compression_settings_create() (src/ts_catalog/compression_settings.c)"]
    ["ts_compression_settings_create() (src/ts_catalog/compression_settings.c)"] --> ["compression_settings_set_defaults() (tsl/src/compression/create.c)"]
    ["compression_settings_set_defaults() (tsl/src/compression/create.c)"] --> ["create_compression_hypertable() (tsl/src/compression/create.c)"]
    end
    
    ["create_compression_hypertable() (tsl/src/compression/create.c)"] --> ["_timescaledb_catalog.hypertable"]
    ["create_compression_hypertable() (tsl/src/compression/create.c)"] --> ["_timescaledb_catalog.compression_settings"]
```

**Sources:** [tsl/src/compression/create.c:91-119](), [tsl/src/compression/create.c:914-1009](), [tsl/test/sql/compression.sql:28-29]()

## Compression Configuration Options

### Complete ALTER TABLE Syntax

The full syntax for enabling compression with all options is:

```sql
ALTER TABLE hypertable_name SET (
    timescaledb.compress = true,
    timescaledb.compress_segmentby = 'column1, column2',
    timescaledb.compress_orderby = 'column3 DESC, column4 ASC NULLS FIRST',
    timescaledb.compress_index = 'bloom(column5), minmax(column6)'
);
```

Each option is stored in the `_timescaledb_catalog.compression_settings` table as part of the `CompressionSettings` structure.

**CompressionSettings Structure**

```mermaid
classDiagram
    class CompressionSettings {
        +FormData_compression_settings fd
    }
    class FormData_compression_settings {
        +Oid relid
        +Oid compress_relid
        +ArrayType segmentby
        +ArrayType orderby
        +ArrayType orderby_desc
        +ArrayType orderby_nullsfirst
        +Jsonb index
    }
    CompressionSettings *-- FormData_compression_settings
```

**Sources:** [src/ts_catalog/compression_settings.h:14-17](), [src/ts_catalog/compression_settings.c:204-230]()

### Segmentby Configuration

**Purpose:** The `timescaledb.compress_segmentby` option defines columns that partition compressed data into independent segments. Each unique combination of segmentby values creates a separate group of compressed rows.

**Key Characteristics:**
1. **Stored Uncompressed:** Segmentby columns are stored in their original form (not compressed) in the compressed chunk table.
2. **Segment Boundaries:** Each unique combination of segmentby values creates a new segment.
3. **Query Filtering:** Segmentby columns are used for filtering and chunk exclusion during queries.
4. **Index Creation:** An implicit index is created on segmentby columns in the compressed chunk.

**Validation Rules:**
The system enforces several constraints on segmentby columns:

| Rule | Validation Logic | Error Message |
|------|------------------|---------------|
| Cannot be empty | Empty string check | "segmenting column can not be empty" |
| No duplicates | Set check | "duplicate column name" |
| Must exist | Table lookup | "column ... does not exist" |
| No overlap | Check against orderby | "cannot use column ... for both ordering and segmenting" |

**Sources:** [tsl/src/compression/create.c:338-370](), [tsl/test/expected/compression_errors.out:27-32](), [tsl/test/expected/compression_errors.out:117-119]()

### Orderby Configuration

**Purpose:** The `timescaledb.compress_orderby` option defines the sort order for data within each compressed segment. This enables efficient range queries through min/max metadata indexes.

**Metadata Column Generation:**
For each orderby column at position N, two metadata columns are created in the compressed chunk:
- `_ts_meta_min_N`: Minimum value in the compressed batch.
- `_ts_meta_max_N`: Maximum value in the compressed batch.

**Naming Patterns:**
The system uses specific naming patterns for these metadata columns:
- **V1 Pattern:** `_ts_meta_%s_%d` (e.g., `_ts_meta_min_1`).
- **V2 Pattern:** `_ts_meta_v2_%s_%s` (e.g., `_ts_meta_v2_min_column_name`).

**Sources:** [tsl/src/compression/create.h:14-20](), [tsl/src/compression/create.c:105-121](), [tsl/src/compression/create.c:147-157]()

### Automatic Time Column Addition

If the time partitioning column is not included in either segmentby or orderby, it is automatically added to orderby with `DESC NULLS FIRST` ordering. This is handled during settings normalization.

**Sources:** [tsl/src/compression/create.c:633-661](), [tsl/test/expected/compression_errors.out:60-65]()

### Sparse Index Configuration

**Purpose:** The `timescaledb.compress_index` option enables additional indexes on compressed data. These accelerate queries on columns that are neither segmentby nor orderby columns.

**Supported Sparse Index Types:**
- `bloom`: Probabilistic filters for equality checks.
- `minmax`: Stores min/max values per compressed batch.
- `firstlast`: Stores first and last values per batch.

**Metadata Naming for Sparse Indexes (V2):**
V2 metadata names are constructed to be robust against column drops/renames. They use the format:
`_ts_meta_v2_{type}_{hash}_{column_name}`.

**Sources:** [src/ts_catalog/compression_settings.h:19-25](), [tsl/src/compression/create.c:166-216](), [tsl/test/expected/compress_sparse_config.out:33-40]()

## Validation Rules and Constraints

### Constraint Validation

When enabling compression, the system validates that existing constraints are compatible with the compression configuration.

| Constraint Type | Rule | Notes |
|----------------|------|-------|
| `PRIMARY KEY` | All columns must be in segmentby or orderby | Warning issued if only in orderby [tsl/src/compression/create.c:730-745]() |
| `UNIQUE` | All columns must be in segmentby or orderby | Warning issued if only in orderby [tsl/src/compression/create.c:730-745]() |
| `EXCLUSION` | Not supported | Throws error [tsl/src/compression/create.c:686-691]() |
| `FOREIGN KEY` | Supported | No special segmentby/orderby requirements |

**Sources:** [tsl/src/compression/create.c:666-750](), [tsl/src/compression/create.c:760-806]()

### System-Level Key Limit

Compression creates an implicit index on the compressed chunk. The combined number of segmentby columns and orderby metadata keys (2 per orderby column) cannot exceed PostgreSQL's `INDEX_MAX_KEYS`.

**Sources:** [tsl/src/compression/create.c:130-145]()

### DDL Restrictions on Chunks

The `process_utility.c` hook intercepts `ALTER TABLE` operations on individual chunks to prevent operations that would break the columnar format.

| Allowed on Chunks | Disallowed on Chunks |
|-------------------|----------------------|
| `AT_SetStatistics` | `AT_AddColumn` (via standard path) |
| `AT_SetStorage` | `AT_DropColumn` (via standard path) |
| `AT_SetTableSpace` | `AT_AddConstraint` (on OSM chunks) |

**Sources:** [src/process_utility.c:141-239]()

## Modifying Compression Settings

### Altering Settings

You can modify compression settings on an already-compressed hypertable. Updated settings apply to future compressions. Existing compressed chunks are not recompressed automatically.

```sql
ALTER TABLE foo SET (
    timescaledb.compress_segmentby = 'a,b', 
    timescaledb.compress_orderby = 'c DESC'
);
```

**Sources:** [tsl/test/expected/compression.out:53-58](), [tsl/test/expected/compression_errors.out:35-37]()

### Resetting Settings

Individual settings can be reset to their default state:

```sql
ALTER TABLE foo RESET (timescaledb.compress_orderby);
```

Resetting `timescaledb.compress` is not allowed; to disable compression, set it to `false`.

**Sources:** [tsl/test/sql/compression_errors.sql:110-120](), [tsl/test/expected/compression_errors.out:193-231]()

## Disabling Compression

To disable compression, set `timescaledb.compress = false`. This is only permitted if:
1. All chunks have been decompressed.
2. No compression policies exist for the hypertable.

**Sources:** [tsl/src/compression/create.c:831-853](), [tsl/test/sql/compression_ddl.sql:380-400]()

---

# Page: Compression Algorithms and Columnar Storage

# Compression Algorithms and Columnar Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/bloom-int2](.unreleased/bloom-int2)
- [.unreleased/pr_9417](.unreleased/pr_9417)
- [sql/uuidv7.sql](sql/uuidv7.sql)
- [src/uuid.c](src/uuid.c)
- [src/uuid.h](src/uuid.h)
- [test/expected/uuid.out](test/expected/uuid.out)
- [test/sql/updates/setup.sparse_index.sql](test/sql/updates/setup.sparse_index.sql)
- [test/sql/uuid.sql](test/sql/uuid.sql)
- [tsl/src/compression/algorithms/array.c](tsl/src/compression/algorithms/array.c)
- [tsl/src/compression/algorithms/array.h](tsl/src/compression/algorithms/array.h)
- [tsl/src/compression/algorithms/deltadelta.c](tsl/src/compression/algorithms/deltadelta.c)
- [tsl/src/compression/algorithms/deltadelta.h](tsl/src/compression/algorithms/deltadelta.h)
- [tsl/src/compression/algorithms/deltadelta_impl.c](tsl/src/compression/algorithms/deltadelta_impl.c)
- [tsl/src/compression/algorithms/dictionary.c](tsl/src/compression/algorithms/dictionary.c)
- [tsl/src/compression/algorithms/dictionary.h](tsl/src/compression/algorithms/dictionary.h)
- [tsl/src/compression/algorithms/dictionary_hash.h](tsl/src/compression/algorithms/dictionary_hash.h)
- [tsl/src/compression/algorithms/gorilla.c](tsl/src/compression/algorithms/gorilla.c)
- [tsl/src/compression/algorithms/gorilla.h](tsl/src/compression/algorithms/gorilla.h)
- [tsl/src/compression/algorithms/gorilla_impl.c](tsl/src/compression/algorithms/gorilla_impl.c)
- [tsl/src/compression/algorithms/simple8b_rle.h](tsl/src/compression/algorithms/simple8b_rle.h)
- [tsl/src/compression/algorithms/simple8b_rle_bitmap.h](tsl/src/compression/algorithms/simple8b_rle_bitmap.h)
- [tsl/src/compression/batch_metadata_builder_bloom1.c](tsl/src/compression/batch_metadata_builder_bloom1.c)
- [tsl/src/compression/sparse_index_bloom1.h](tsl/src/compression/sparse_index_bloom1.h)
- [tsl/src/nodes/columnar_scan/qual_pushdown.c](tsl/src/nodes/columnar_scan/qual_pushdown.c)
- [tsl/test/expected/cagg_uuid.out](tsl/test/expected/cagg_uuid.out)
- [tsl/test/expected/compress_bloom_int2.out](tsl/test/expected/compress_bloom_int2.out)
- [tsl/test/expected/compress_bloom_legacy_v1.out](tsl/test/expected/compress_bloom_legacy_v1.out)
- [tsl/test/expected/compress_bloom_sparse-15.out](tsl/test/expected/compress_bloom_sparse-15.out)
- [tsl/test/expected/compress_bloom_sparse-16.out](tsl/test/expected/compress_bloom_sparse-16.out)
- [tsl/test/expected/compress_bloom_sparse-17.out](tsl/test/expected/compress_bloom_sparse-17.out)
- [tsl/test/expected/compress_bloom_sparse-18.out](tsl/test/expected/compress_bloom_sparse-18.out)
- [tsl/test/expected/compress_bloom_sparse_debug.out](tsl/test/expected/compress_bloom_sparse_debug.out)
- [tsl/test/expected/compress_compbloom_basics.out](tsl/test/expected/compress_compbloom_basics.out)
- [tsl/test/expected/compress_composite_bloom_debug.out](tsl/test/expected/compress_composite_bloom_debug.out)
- [tsl/test/expected/compress_qualpushdown_complex.out](tsl/test/expected/compress_qualpushdown_complex.out)
- [tsl/test/expected/compress_qualpushdown_saop.out](tsl/test/expected/compress_qualpushdown_saop.out)
- [tsl/test/expected/compression_algos.out](tsl/test/expected/compression_algos.out)
- [tsl/test/expected/compression_uuid.out](tsl/test/expected/compression_uuid.out)
- [tsl/test/expected/decompress_vector_qual.out](tsl/test/expected/decompress_vector_qual.out)
- [tsl/test/expected/vector_agg_uuid.out](tsl/test/expected/vector_agg_uuid.out)
- [tsl/test/sql/cagg_uuid.sql](tsl/test/sql/cagg_uuid.sql)
- [tsl/test/sql/compress_bloom_int2.sql](tsl/test/sql/compress_bloom_int2.sql)
- [tsl/test/sql/compress_bloom_sparse.sql.in](tsl/test/sql/compress_bloom_sparse.sql.in)
- [tsl/test/sql/compress_bloom_sparse_debug.sql](tsl/test/sql/compress_bloom_sparse_debug.sql)
- [tsl/test/sql/compress_qualpushdown_saop.sql](tsl/test/sql/compress_qualpushdown_saop.sql)
- [tsl/test/sql/compression_algos.sql](tsl/test/sql/compression_algos.sql)
- [tsl/test/sql/compression_uuid.sql](tsl/test/sql/compression_uuid.sql)
- [tsl/test/sql/decompress_vector_qual.sql](tsl/test/sql/decompress_vector_qual.sql)
- [tsl/test/sql/include/compression_test.sql](tsl/test/sql/include/compression_test.sql)
- [tsl/test/sql/vector_agg_uuid.sql](tsl/test/sql/vector_agg_uuid.sql)
- [tsl/test/src/compression_unit_test.c](tsl/test/src/compression_unit_test.c)

</details>



## Purpose and Scope

This page documents the compression algorithms and columnar storage format used by compressed chunks in TimescaleDB. It covers:

- The seven compression algorithms: DeltaDelta, Gorilla, Dictionary, Array, Bool, Null, and UUID
- Algorithm selection and characteristics
- The columnar batch-oriented storage format
- Metadata columns, sparse indexes, and the `CompressedData` type

For information about enabling and configuring compression, see page 3.1. For query-time decompression and execution, see page 3.4.

---

## Overview

TimescaleDB compression transforms row-oriented heap storage into a **columnar batch-oriented format** where each compressed chunk row represents a batch of up to 1000 uncompressed rows. Each column is compressed independently using a specialized algorithm selected based on data type characteristics.

The system provides:
- **Algorithm diversity**: Seven algorithms optimized for different data patterns (integers, floats, text, booleans, UUIDs, nulls, general arrays)
- **Columnar layout**: Columns compressed separately with metadata for filtering
- **Sparse indexing**: Min/max and bloom filter metadata enable batch-level filtering
- **Vectorized decompression**: Decompress entire batches for efficient query processing

Sources: [tsl/src/compression/compression.c:36-42](), [tsl/src/compression/compression.c:66-74]()

---

## Compression Algorithms

TimescaleDB provides seven specialized compression algorithms, each optimized for specific data type patterns. The algorithm is selected automatically based on column type but can be overridden.

### Algorithm Architecture

Each algorithm implements the `CompressionAlgorithmDefinition` interface:

```c
typedef struct CompressionAlgorithmDefinition
{
    DecompressionInitializer iterator_init_forward;
    DecompressionInitializer iterator_init_reverse;
    DecompressAllFunction decompress_all;
    void (*compressed_data_send)(CompressedDataHeader *, StringInfo);
    Datum (*compressed_data_recv)(StringInfo);
    Compressor *(*compressor_for_type)(Oid element_type);
    CompressionStorage compressed_data_storage;
} CompressionAlgorithmDefinition;
```

**Algorithm Registry Diagram**

```mermaid
graph TB
    subgraph "Algorithm Registry"
        ARRAY["COMPRESSION_ALGORITHM_ARRAY = 1<br/>ARRAY_ALGORITHM_DEFINITION"]
        DICT["COMPRESSION_ALGORITHM_DICTIONARY = 2<br/>DICTIONARY_ALGORITHM_DEFINITION"]
        GORILLA["COMPRESSION_ALGORITHM_GORILLA = 3<br/>GORILLA_ALGORITHM_DEFINITION"]
        DELTADELTA["COMPRESSION_ALGORITHM_DELTADELTA = 4<br/>DELTA_DELTA_ALGORITHM_DEFINITION"]
        BOOL["COMPRESSION_ALGORITHM_BOOL = 5<br/>BOOL_COMPRESS_ALGORITHM_DEFINITION"]
        NULL["COMPRESSION_ALGORITHM_NULL = 6<br/>NULL_COMPRESS_ALGORITHM_DEFINITION"]
        UUID["COMPRESSION_ALGORITHM_UUID = 7<br/>UUID_COMPRESS_ALGORITHM_DEFINITION"]
    end
    
    subgraph "Algorithm Headers"
        ARRAY --> ARRAY_H["algorithms/array.h"]
        DICT --> DICT_H["algorithms/dictionary.h"]
        GORILLA --> GOR_H["algorithms/gorilla.h"]
        DELTADELTA --> DD_H["algorithms/deltadelta.h"]
        BOOL --> BOOL_H["algorithms/bool_compress.h"]
        NULL --> NULL_H["algorithms/null.h"]
        UUID --> UUID_H["algorithms/uuid_compress.h"]
    end
```

Sources: [tsl/src/compression/compression.c:66-74](), [tsl/src/compression/compression.h:175-185](), [tsl/src/compression/compression.h:187-204]()

### DeltaDelta Algorithm

**Type**: `COMPRESSION_ALGORITHM_DELTADELTA` (4)

**Purpose**: Compresses monotonically increasing or slowly changing integer sequences by storing the delta of deltas.

**Optimal for**:
- Timestamps (nearly monotonic)
- Sequence numbers
- Integer counters
- Any ordered integer data

**How it works**:
1. Store first value as-is
2. Compute delta from previous value
3. Store delta-of-delta (second derivative)
4. Use variable-length encoding for small deltas

**Example**:
```
Original:  1000, 1001, 1002, 1003, 1005, 1008
Deltas:         1,    1,    1,    2,    3
Delta²:              0,    0,    1,    1
```

**Code structure**:
- Definition: `DELTA_DELTA_ALGORITHM_DEFINITION` in [tsl/src/compression/algorithms/deltadelta.h]()
- Default for: `INT2OID`, `INT4OID`, `INT8OID`, `TIMESTAMPOID`, `TIMESTAMPTZOID`, `DATEOID`

Sources: [tsl/src/compression/compression.c:70](), [tsl/src/compression/algorithms/deltadelta.h]()

### Gorilla Algorithm

**Type**: `COMPRESSION_ALGORITHM_GORILLA` (3)

**Purpose**: Compresses floating-point time-series data using XOR-based encoding optimized for values that change slowly.

**Optimal for**:
- Float4/Float8 sensor readings
- Metrics that change gradually
- Temperature, pressure, and other physical measurements

**How it works**:
1. Store first value as-is
2. XOR current value with previous value
3. Count leading and trailing zeros in XOR result
4. Store only the changed bits with variable-length encoding
5. For repeated patterns, store control bits only

**Example**:
```
Value 1:  3.14159 (all bits stored)
Value 2:  3.14160 (XOR differs in few bits → compressed)
Value 3:  3.14161 (similar XOR pattern → highly compressed)
```

**Code structure**:
- Definition: `GORILLA_ALGORITHM_DEFINITION` in [tsl/src/compression/algorithms/gorilla.h]()
- Default for: `FLOAT4OID`, `FLOAT8OID`

Sources: [tsl/src/compression/compression.c:69](), [tsl/src/compression/algorithms/gorilla.h]()

### Dictionary Algorithm

**Type**: `COMPRESSION_ALGORITHM_DICTIONARY` (2)

**Purpose**: Builds a dictionary of unique values and replaces occurrences with small integer indexes.

**Optimal for**:
- Text columns with low cardinality (status codes, categories, names)
- Repeated string values
- Enum-like data stored as text

**How it works**:
1. Build dictionary of unique values (up to 32,767 entries)
2. Replace each value with 16-bit index
3. Store dictionary + array of indexes

**Example**:
```
Original: ["OK", "ERROR", "OK", "WARNING", "OK", "ERROR"]
Dictionary: {0: "OK", 1: "ERROR", 2: "WARNING"}
Indexes: [0, 1, 0, 2, 0, 1]
```

**Limitations**:
- Max dictionary size: 32,767 unique values (signed int16)
- Falls back to ARRAY algorithm if cardinality exceeds limit
- Dictionary overhead increases with unique values

**Code structure**:
- Definition: `DICTIONARY_ALGORITHM_DEFINITION` in [tsl/src/compression/algorithms/dictionary.h]()
- Default for: `TEXTOID`, `VARCHAROID`, `CHAROID`, `NAMEOID`, `CSTRINGOID`

**Constraint check**:
```c
StaticAssertDecl(GLOBAL_MAX_ROWS_PER_COMPRESSION <= INT16_MAX,
                 "dictionary compression uses signed int16 indexes");
```

Sources: [tsl/src/compression/compression.c:68](), [tsl/src/compression/compression.c:61-64](), [tsl/src/compression/algorithms/dictionary.h]()

### Array Algorithm

**Type**: `COMPRESSION_ALGORITHM_ARRAY` (1)

**Purpose**: Generic fallback compression that stores values as a compressed array with null bitmap.

**Optimal for**:
- Data types without specialized algorithms
- High-cardinality text (when dictionary overflows)
- Complex types (arrays, JSON, geometric types)

**How it works**:
1. Store null bitmap (1 bit per value)
2. Store array of non-null values
3. Apply general-purpose compression

**Structure**:
```
[null_bitmap][value_count][values...]
```

**Code structure**:
- Definition: `ARRAY_ALGORITHM_DEFINITION` in [tsl/src/compression/algorithms/array.h]()
- Default for: All types not covered by specialized algorithms

Sources: [tsl/src/compression/compression.c:67](), [tsl/src/compression/algorithms/array.h]()

### Bool Algorithm

**Type**: `COMPRESSION_ALGORITHM_BOOL` (5)

**Purpose**: Highly efficient bitmap encoding for boolean columns.

**Optimal for**:
- Boolean flags
- Status indicators (true/false)

**How it works**:
1. Pack 8 boolean values into 1 byte
2. Separate null bitmap (1 bit per value)
3. Achieve 8x compression over uncompressed booleans (without nulls)

**Example**:
```
1000 booleans → 125 bytes (data) + 125 bytes (null bitmap) = 250 bytes
vs 1000 bytes uncompressed
```

**Code structure**:
- Definition: `BOOL_COMPRESS_ALGORITHM_DEFINITION` in [tsl/src/compression/algorithms/bool_compress.h]()
- Default for: `BOOLOID`
- Controlled by GUC: `ts_guc_enable_bool_compression`

Sources: [tsl/src/compression/compression.c:71](), [tsl/src/compression/algorithms/bool_compress.h]()

### Null Algorithm

**Type**: `COMPRESSION_ALGORITHM_NULL` (6)

**Purpose**: Optimized compression for columns with all NULL values in a batch.

**Optimal for**:
- Sparse columns with many nulls
- Optional fields rarely populated
- NULL-only batches

**How it works**:
1. Detect if all values in batch are NULL
2. Store zero bytes (only metadata)
3. Massive compression ratio for NULL-heavy data

**Code structure**:
- Definition: `NULL_COMPRESS_ALGORITHM_DEFINITION` in [tsl/src/compression/algorithms/null.h]()
- Automatically selected when all batch values are NULL
- Controlled by GUC: `ts_guc_enable_null_compression`

Sources: [tsl/src/compression/compression.c:72](), [tsl/src/compression/algorithms/null.h]()

### UUID Algorithm

**Type**: `COMPRESSION_ALGORITHM_UUID` (7)

**Purpose**: Specialized compression for UUID values exploiting their structure.

**Optimal for**:
- UUID columns (typically 16 bytes → compressed more efficiently)
- Sequential or time-based UUIDs (UUIDv1, UUIDv7)

**How it works**:
1. Exploit common patterns in UUID bytes. For UUIDv7, the first 6 bytes represent a millisecond timestamp, and the next 2 bytes contain sub-millisecond precision and version information [src/uuid.c:84-96]().
2. Delta encoding for sequential UUIDs.
3. Null bitmap for sparse data.

**Code structure**:
- Definition: `UUID_COMPRESS_ALGORITHM_DEFINITION` in [tsl/src/compression/algorithms/uuid_compress.h]()
- Default for: `UUIDOID`
- Controlled by GUC: `ts_guc_enable_uuid_compression`

Sources: [tsl/src/compression/compression.c:73](), [tsl/src/compression/algorithms/uuid_compress.h](), [src/uuid.c:84-96]()

### Algorithm Selection

**Selection Flow Diagram**

```mermaid
graph TD
    START["compression_get_default_algorithm(typeoid)"] --> BOOL_CHECK{"typeoid == BOOLOID?"}
    BOOL_CHECK -->|Yes| BOOL_ENABLED{"ts_guc_enable_bool_compression?"}
    BOOL_ENABLED -->|Yes| BOOL_ALGO["COMPRESSION_ALGORITHM_BOOL"]
    BOOL_ENABLED -->|No| ARRAY_ALGO["COMPRESSION_ALGORITHM_ARRAY"]
    
    BOOL_CHECK -->|No| UUID_CHECK{"typeoid == UUIDOID?"}
    UUID_CHECK -->|Yes| UUID_ENABLED{"ts_guc_enable_uuid_compression?"}
    UUID_ENABLED -->|Yes| UUID_ALGO["COMPRESSION_ALGORITHM_UUID"]
    UUID_ENABLED -->|No| ARRAY_ALGO
    
    UUID_CHECK -->|No| INT_CHECK{"Integer type?<br/>(INT2/4/8)"}
    INT_CHECK -->|Yes| DD_ALGO["COMPRESSION_ALGORITHM_DELTADELTA"]
    
    INT_CHECK -->|No| FLOAT_CHECK{"Float type?<br/>(FLOAT4/8)"}
    FLOAT_CHECK -->|Yes| GOR_ALGO["COMPRESSION_ALGORITHM_GORILLA"]
    
    FLOAT_CHECK -->|No| TIME_CHECK{"Timestamp type?"}
    TIME_CHECK -->|Yes| DD_ALGO
    
    TIME_CHECK -->|No| TEXT_CHECK{"Text type?<br/>(TEXT/VARCHAR)"}
    TEXT_CHECK -->|Yes| DICT_ALGO["COMPRESSION_ALGORITHM_DICTIONARY"]
    
    TEXT_CHECK -->|No| ARRAY_ALGO
```

**Default Mappings Table**

| PostgreSQL Type | Algorithm | Rationale |
|----------------|-----------|-----------|
| `BOOLOID` | BOOL | Bitmap encoding (8:1 ratio) |
| `UUIDOID` | UUID | UUID-specific patterns |
| `INT2OID`, `INT4OID`, `INT8OID` | DELTADELTA | Monotonic sequences |
| `FLOAT4OID`, `FLOAT8OID` | GORILLA | XOR encoding for gradual changes |
| `TIMESTAMPOID`, `TIMESTAMPTZOID`, `DATEOID` | DELTADELTA | Time series are monotonic |
| `TEXTOID`, `VARCHAROID`, `CHAROID`, `NAMEOID` | DICTIONARY | String deduplication |
| All others | ARRAY | Generic fallback |

**Algorithm Selection Code**:
```c
static Compressor *
compressor_for_type(Oid type)
{
    CompressionAlgorithm algorithm = compression_get_default_algorithm(type);
    if (algorithm >= _END_COMPRESSION_ALGORITHMS)
        elog(ERROR, "invalid compression algorithm %d", algorithm);
    
    return definitions[algorithm].compressor_for_type(type);
}
```

Sources: [tsl/src/compression/compression.c:93-101](), [tsl/src/compression/algorithms/array.h](), [tsl/src/compression/algorithms/deltadelta.h](), [tsl/src/compression/algorithms/gorilla.h](), [tsl/src/compression/algorithms/dictionary.h]()

---

## Columnar Storage Format

---

## Compressed Chunk Schema

A compressed chunk has a different schema from its uncompressed counterpart:

```mermaid
graph TB
    subgraph "Uncompressed Chunk"
        U1["Row 1: time, device, temp, humidity"]
        U2["Row 2: time, device, temp, humidity"]
        U3["Row 3: time, device, temp, humidity"]
        U_N["Row N..."]
    end
    
    subgraph "Compressed Chunk"
        C_COUNT["_ts_meta_count: int4"]
        C_SEG["device: original_type<br/>(segmentby)"]
        C_META_MIN["_ts_meta_min_1: timestamp<br/>(orderby min)"]
        C_META_MAX["_ts_meta_max_1: timestamp<br/>(orderby max)"]
        C_BLOOM["_ts_meta_v2_bloom1_device: bloom1<br/>(sparse index, optional)"]
        C_TIME["time: compressed_data"]
        C_TEMP["temp: compressed_data"]
        C_HUM["humidity: compressed_data"]
    end
    
    U1 --> C_COUNT
    U2 --> C_COUNT
    U3 --> C_COUNT
    U_N --> C_COUNT
    
    U1 --> C_SEG
    U1 --> C_TIME
    U1 --> C_TEMP
    U1 --> C_HUM
```

**Schema Structure:**

| Column Order | Column Type | Description |
|--------------|-------------|-------------|
| 1 | `_ts_meta_count` (int4) | Number of rows compressed in this batch |
| 2+ | Segmentby columns | Stored uncompressed with original data types |
| ... | MinMax metadata | `_ts_meta_min_N`, `_ts_meta_max_N` for orderby columns |
| ... | Bloom metadata | `_ts_meta_v2_bloom1_<colname>` for sparse index columns |
| ... | Compressed columns | Stored as `compressed_data` type |

Sources: [tsl/src/compression/create.c:314-470](), [tsl/src/compression/create.h:14-17]()

---

## Column Types in Compressed Chunks

### Metadata Columns

#### Count Column
```c
#define COMPRESSION_COLUMN_METADATA_COUNT_NAME "_ts_meta_count"
```
- **Type**: `int4`
- **Purpose**: Stores the number of uncompressed rows in this batch
- **Always present**: Required for all compressed chunks

#### MinMax Metadata (Orderby Columns)
```c
// Format: _ts_meta_min_<position> and _ts_meta_max_<position>
// Example: _ts_meta_min_1, _ts_meta_max_1 for first orderby column
```
- **Type**: Same as the source column
- **Purpose**: Store minimum and maximum values for each orderby column
- **Usage**: Enable batch-level filtering without decompression
- **Naming**: Version 1 format uses position index (e.g., `_ts_meta_min_1`)

Sources: [tsl/src/compression/create.c:100-128](), [tsl/src/compression/compression.c:993-1001]()

### Segmentby Columns

Segmentby columns are **not compressed** and retain their original data types. All rows with the same segmentby values are grouped together into batches.

```sql
-- Example: If segmentby='device', all rows for device='sensor_1' 
-- are compressed together
ALTER TABLE measurements SET (
    timescaledb.compress_segmentby = 'device'
);
```

Sources: [tsl/src/compression/create.c:339-348](), [tsl/src/compression/compression.c:855-866]()

### Compressed Column Storage

All non-segmentby columns are stored as `compressed_data` type. Each column in a batch is compressed independently using its assigned algorithm.

**Column Compression in PerColumn Structure**:

```c
typedef struct PerColumn
{
    Compressor *compressor;              // NULL for segmentby columns
    BatchMetadataBuilder *metadata_builder;  // MinMax/Bloom for orderby
    SegmentInfo *segment_info;           // For segmentby columns
    int16 segmentby_column_index;
} PerColumn;
```

Each `Compressor` implements algorithm-specific operations:

```c
struct Compressor
{
    void (*append_null)(Compressor *compressor);
    void (*append_val)(Compressor *compressor, Datum val);
    bool (*is_full)(Compressor *compressor, Datum val);
    void *(*finish)(Compressor *compressor);
};
```

**Compressor Lifecycle**:
1. Initialize via `compressor_for_type(column_type)`
2. Append values: `compressor->append_val()` or `append_null()`
3. Check fullness: `compressor->is_full()` (for dictionary/array limits)
4. Finish: `compressor->finish()` returns `CompressedDataHeader*`

Sources: [tsl/src/compression/compression.h:65-72](), [tsl/src/compression/compression.h:213-226]()

---

## Sparse Indexes

Sparse indexes are additional metadata columns that enable efficient filtering at the batch level.

### MinMax Sparse Index

Automatically created for all **orderby columns**:

```c
// Column naming (v2 format)
char *compressed_column_metadata_name_v2(const char *metadata_type, 
                                         const char *column_name)
{
    // Format: _ts_meta_v2_<type>_<colname>
    // Example: _ts_meta_v2_min_temperature
}
```

**Purpose**: Skip entire batches based on range queries without decompression.

Sources: [tsl/src/compression/create.c:137-166](), [tsl/src/compression/create.c:373-385]()

### Bloom Filter Sparse Index

Optionally created for eligible columns to accelerate equality queries:

```c
// Column naming
// Format: _ts_meta_v2_bloom1_<colname>
// Example: _ts_meta_v2_bloom1_device_id
```

**Type**: Custom `bloom1` type (compressed bloom filter)

**Creation Heuristics** ([tsl/src/compression/create.c:192-244]()):
1. Enabled by GUC: `ts_guc_enable_sparse_index_bloom`
2. Type must be hashable. The `bloom1_get_hash_function` function in [tsl/src/compression/batch_metadata_builder_bloom1.c:155-217]() determines the appropriate hash function for a given OID.
3. Not for time types (range queries more common)
4. Not for fractional types (equality unlikely)
5. Type size >= 4 bytes (smaller types compress too well already)

**Configuration**:
```sql
-- Manual bloom filter specification
ALTER TABLE measurements SET (
    timescaledb.compress_index = 'bloom(device_id), bloom(sensor_type)'
);
```

**GUCs**:
- `ts_guc_enable_sparse_index_bloom` (default: true)
- `ts_guc_auto_sparse_indexes` (default: true) - auto-create for eligible columns

Sources: [tsl/src/compression/create.c:192-244](), [tsl/src/compression/create.c:247-304](), [src/guc.c:115-116](), [tsl/src/compression/batch_metadata_builder_bloom1.c:155-217]()

---

## RowCompressor Architecture

The `RowCompressor` manages the transformation from row-oriented to columnar-batched format.

### RowCompressor Structure

```c
typedef struct RowCompressor
{
    MemoryContext per_row_ctx;           // Reset per row
    TupleDesc in_desc;                   // Uncompressed schema
    TupleDesc out_desc;                  // Compressed schema
    int n_input_columns;
    
    struct PerColumn *per_column;        // Per-column compressor
    bool needs_fullness_check;           // Check batch size limits
    
    int16 *uncompressed_col_to_compressed_col;  // Column mapping
    int16 count_metadata_column_offset;
    
    uint32 rows_compressed_into_current_value;  // Current batch size
    
    Datum *compressed_values;            // Output tuple arrays
    bool *compressed_is_null;
    
    int64 rowcnt_pre_compression;        // Statistics
    int64 num_compressed_rows;
    
    bool first_iteration;
    Tuplesortstate *sort_state;          // Optional sorting
} RowCompressor;
```

Sources: [tsl/src/compression/compression.h:235-282]()

### PerColumn Structure

Each column has a `PerColumn` descriptor:

```c
typedef struct PerColumn
{
    Compressor *compressor;              // NULL for segmentby
    BatchMetadataBuilder *metadata_builder;  // MinMax/Bloom builder
    SegmentInfo *segment_info;           // For segmentby columns
    int16 segmentby_column_index;        // Position in segmentby array
} PerColumn;
```

Sources: [tsl/src/compression/compression.h:213-226]()

### Compression Workflow

```mermaid
graph TD
    A["row_compressor_init()"] --> B["Setup per_column<br/>compressors"]
    B --> C["build_column_map()"]
    C --> D["Ready for rows"]
    
    D --> E["row_compressor_process_ordered_slot()"]
    E --> F{"Same segment group?"}
    F -->|Yes| G["row_compressor_append_row()"]
    F -->|No| H["row_compressor_flush()<br/>Write batch"]
    
    G --> I{"Batch full?<br/>(1000 rows or<br/>compressor limit)"}
    I -->|No| E
    I -->|Yes| H
    
    H --> J["Reset compressors"]
    J --> K["Update segment info"]
    K --> E
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
```

**Key Functions**:

1. **`row_compressor_init()`** ([tsl/src/compression/compression.c:989-1033]())
   - Initializes compressor state
   - Builds column mapping
   - Sets up per-column compressors

2. **`row_compressor_process_ordered_slot()`** ([tsl/src/compression/compression.c:131-139]())
   - Processes one sorted input row
   - Checks if segment changed
   - Appends row or flushes batch

3. **`row_compressor_append_row()`** ([tsl/src/compression/compression.c:137]())
   - Appends values to column compressors
   - Updates metadata builders (min/max, bloom)
   - Increments batch count

4. **`row_compressor_flush()`** ([tsl/src/compression/compression.c:138-139]())
   - Finalizes compressed data for each column
   - Builds output tuple with metadata + compressed columns
   - Writes tuple to compressed chunk via BulkWriter

5. **`row_compressor_is_full()`** ([tsl/src/compression/compression.c:1069-1103]())
   - Checks batch size limit (default 1000 rows)
   - Queries individual compressors for fullness
   - Dictionary and array compressors have allocation limits

Sources: [tsl/src/compression/compression.c:989-1103](), [tsl/src/compression/compression.c:131-139]()

---

## Batch Building Process

### Sorting Phase

Before compression, data must be sorted by:
1. All segmentby columns (ascending)
2. All orderby columns (with specified sort order)

This ensures that:
- Rows with same segmentby values are adjacent
- Within each segment, rows follow orderby specification
- Compression can efficiently group similar values

**Implementation**:
```c
// Create tuplesort state
Tuplesortstate *compression_create_tuplesort_state(
    CompressionSettings *settings, 
    Relation rel
);

// Sort uncompressed data
Tuplesortstate *compress_chunk_sort_relation(
    CompressionSettings *settings, 
    Relation in_rel
);
```

Sources: [tsl/src/compression/compression.c:597-677]()

### Batching Rules

A new batch is created when:

1. **Segment boundary**: Segmentby values change
   ```c
   static bool row_compressor_new_row_is_in_new_group(
       RowCompressor *row_compressor,
       TupleTableSlot *row
   )
   ```

2. **Batch size limit**: Reached `ts_guc_compression_batch_size_limit` rows (default 1000)

3. **Compressor full**: Dictionary or array compressor reaches allocation limit
   ```c
   static bool row_compressor_is_full(
       RowCompressor *row_compressor,
       TupleTableSlot *row
   )
   ```

Sources: [tsl/src/compression/compression.c:1069-1103](), [tsl/src/compression/compression.c:134-136]()

### Metadata Calculation

During batch building, metadata builders accumulate:

**MinMax Builder**:
```c
typedef struct BatchMetadataBuilder {
    void (*update)(struct BatchMetadataBuilder *, Datum, bool is_null);
    Datum (*get_min)(struct BatchMetadataBuilder *);
    Datum (*get_max)(struct BatchMetadataBuilder *);
} BatchMetadataBuilder;
```

**Bloom Builder**:
- Maintains a bloom filter
- Adds hash of each non-null value
- Compresses bloom filter at flush time

Sources: [tsl/src/compression/batch_metadata_builder.h]() (referenced), [tsl/src/compression/create.c:818-847]()

---

## CompressedData Type

All compressed columns are stored using the `compressed_data` custom PostgreSQL type. This type wraps algorithm-specific compressed bytes with a header identifying the compression algorithm.

### Type Structure

```c
typedef struct CompressedDataHeader
{
    char vl_len_[4];              // PostgreSQL varlen header
    uint8 compression_algorithm;  // Algorithm ID (1-7)
} CompressedDataHeader;
```

**Header Layout**:
- **vl_len_[4]**: Standard PostgreSQL variable-length header (includes total size)
- **compression_algorithm**: Single byte identifying which algorithm compressed the data

**Compressed bytes follow the header**. Their format is algorithm-specific:
- DeltaDelta: Variable-length encoded deltas
- Gorilla: XOR-compressed floats with control bits
- Dictionary: Dictionary entries + index array
- Array: Null bitmap + value array
- Bool: Bit-packed boolean bitmap
- Null: No data bytes (zero-length)
- UUID: Delta-encoded UUIDs

### Type Operations

```c
// SQL-level functions
Datum tsl_compressed_data_decompress_forward(PG_FUNCTION_ARGS);
Datum tsl_compressed_data_decompress_reverse(PG_FUNCTION_ARGS);
Datum tsl_compressed_data_send(PG_FUNCTION_ARGS);
Datum tsl_compressed_data_recv(PG_FUNCTION_ARGS);
Datum tsl_compressed_data_in(PG_FUNCTION_ARGS);
Datum tsl_compressed_data_out(PG_FUNCTION_ARGS);
```

**Operations**:
- **decompress_forward/reverse**: Iterate through decompressed values
- **send/recv**: Binary serialization for network transmission
- **in/out**: Text representation (for debugging)

### Accessing Compressed Data

**Via Decompression Iterator**:
```c
DecompressionIterator *iterator = 
    tsl_get_decompression_iterator_init(algorithm, reverse)(datum, element_type);

while (true) {
    DecompressResult result = iterator->try_next(iterator);
    if (result.is_done) break;
    // Use result.val, result.is_null
}
```

**Bulk Decompression (Vectorized)**:
```c
DecompressAllFunction decompress_all = 
    tsl_get_decompress_all_function(algorithm, type);

if (decompress_all) {
    ArrowArray *array = decompress_all(compressed_datum, 
                                       element_type, 
                                       dest_mctx);
    // Process entire array at once
}
```

Sources: [tsl/src/compression/compression.h:38-46](), [tsl/src/compression/compression.h:307-316](), [tsl/src/compression/compression.c:103-113](), [tsl/src/compression/compression.c:115-130]()

---

## Storage Characteristics

### Storage Layout Diagram

```mermaid
graph TB
    subgraph "Compressed Chunk Table"
        T_META["Metadata Columns<br/>(_ts_meta_count, min/max, bloom)"]
        T_SEG["Segmentby Columns<br/>(uncompressed)"]
        T_COMP["Compressed Columns<br/>(compressed_data type)"]
    end
    
    subgraph "Row 1 (Batch 1)"
        R1_COUNT["count: 1000"]
        R1_SEG["device: 'sensor_1'"]
        R1_MIN["min_time: 2024-01-01 00:00"]
        R1_MAX["max_time: 2024-01-01 00:59"]
        R1_BLOOM["bloom_device: <filter>"]
        R1_TIME["time: <compressed_data>"]
        R1_TEMP["temp: <compressed_data>"]
    end
    
    subgraph "Row 2 (Batch 2)"
        R2_COUNT["count: 842"]
        R2_SEG["device: 'sensor_1'"]
        R2_MIN["min_time: 2024-01-01 01:00"]
        R2_MAX["max_time: 2024-01-01 01:41"]
        R2_BLOOM["bloom_device: <filter>"]
        R2_TIME["time: <compressed_data>"]
        R2_TEMP["temp: <compressed_data>"]
    end
    
    subgraph "Row 3 (Batch 3)"
        R3_COUNT["count: 1000"]
        R3_SEG["device: 'sensor_2'"]
        R3_MIN["min_time: 2024-01-01 00:00"]
        R3_MAX["max_time: 2024-01-01 00:59"]
        R3_BLOOM["bloom_device: <filter>"]
        R3_TIME["time: <compressed_data>"]
        R3_TEMP["temp: <compressed_data>"]
    end
    
    T_META -.-> R1_COUNT
    T_META -.-> R1_MIN
    T_SEG -.-> R1_SEG
    T_COMP -.-> R1_TIME
```

### TOAST Storage

Compressed columns use TOAST (The Oversized-Attribute Storage Technique):

```c
typedef enum
{
    TOAST_STORAGE_EXTERNAL,  // Out-of-line, no PG toast compression
    TOAST_STORAGE_EXTENDED   // Out-of-line + PG toast compression
} CompressionStorage;
```

**Algorithm-specific storage**:
- Most algorithms: `TOAST_STORAGE_EXTERNAL` (already compressed)
- Bloom filters: `TOAST_STORAGE_EXTERNAL` (custom compressed format)

Sources: [tsl/src/compression/compression.h:165-169](), [tsl/src/compression/create.c:272-277]()

### Index Strategy

Compressed chunks have indexes on:
1. **Segmentby columns** + **MinMax metadata columns**
   - Default index: `(segmentby_cols, _ts_meta_min_1, _ts_meta_max_1, ...)`
   - Enables efficient segment lookup and range filtering

2. **Per-chunk indexes** automatically created via `ts_chunk_index_create_all()`

Sources: [tsl/src/compression/create.c:601-605](), [tsl/src/compression/compression.c:731-768]()

---

## Direct Compress Feature

TimescaleDB 2.21+ supports **direct compression** during INSERT/COPY operations, bypassing the uncompressed chunk stage.

### Workflow

```mermaid
graph LR
    A["INSERT/COPY"] --> B{"Direct compress<br/>enabled?"}
    B -->|No| C["Write to<br/>uncompressed chunk"]
    B -->|Yes| D["Buffer in<br/>RowCompressor"]
    
    D --> E{"Buffer full or<br/>txn commit?"}
    E -->|Continue| D
    E -->|Yes| F["Sort buffer<br/>(if needed)"]
    
    F --> G["Compress batches"]
    G --> H["Write to<br/>compressed chunk"]
    
    C --> I["Later: compress_chunk()"]
    I --> H
```

**GUC Configuration**:

| GUC | Default | Purpose |
|-----|---------|---------|
| `ts_guc_enable_direct_compress_copy` | false | Enable for COPY |
| `ts_guc_enable_direct_compress_insert` | false | Enable for INSERT |
| `ts_guc_enable_direct_compress_copy_sort_batches` | true | Sort each batch |
| `ts_guc_enable_direct_compress_copy_client_sorted` | false | Trust client sorting |
| `ts_guc_direct_compress_copy_tuple_sort_limit` | 100000 | Flush every N tuples |

**API Functions**:
```c
RowCompressor *tsl_compressor_init(Relation in_rel, 
                                   BulkWriter **bulk_writer,
                                   bool sort, 
                                   int sort_limit);

void tsl_compressor_add_slot(RowCompressor *compressor,
                             BulkWriter *bulk_writer,
                             TupleTableSlot *slot);

void tsl_compressor_flush(RowCompressor *compressor, 
                          BulkWriter *bulk_writer);
```

Sources: [tsl/src/compression/compression.c:968-984](), [tsl/src/compression/compression.c:898-914](), [src/guc.c:71-78]()

---

## Metadata Column Versioning

### Version 1 Format (Legacy)

```c
#define COMPRESSION_COLUMN_METADATA_PATTERN_V1 "_ts_meta_%s_%d"
// Example: _ts_meta_min_1, _ts_meta_max_2
```
- Used column position index
- Problem: Broke after DROP/ADD COLUMN operations

### Version 2 Format (Current)

```c
char *compressed_column_metadata_name_v2(
    const char *metadata_type,  // "min", "max", "bloom1"
    const char *column_name
)
{
    // Format: _ts_meta_v2_<type>_<colname>
    // Example: _ts_meta_v2_min_temperature
    
    // Handle long names with MD5 hash
    if (strlen(column_name) > 39) {
        // _ts_meta_v2_<type>_<hash>_<truncated_name>
    }
}
```

**Advantages**:
- Survives DROP COLUMN
- Unambiguous column reference
- Handles long column names

Sources: [tsl/src/compression/create.c:137-166](), [tsl/src/compression/create.h:19]()

---

## Algorithm-Specific GUCs

### Compression Algorithm Controls

| GUC | Type | Default | Description |
|-----|------|---------|-------------|
| `ts_guc_enable_bool_compression` | bool | true | Use BOOL algorithm for boolean columns |
| `ts_guc_enable_uuid_compression` | bool | true | Use UUID algorithm for UUID columns |
| `ts_guc_enable_null_compression` | bool | true | Use NULL algorithm for all-null batches |

**Note**: Disabling these GUCs causes fallback to ARRAY algorithm.

### Batch Size and Limits

| GUC | Type | Default | Description |
|-----|------|---------|-------------|
| `ts_guc_compression_batch_size_limit` | int | 1000 | Max rows per batch (1-1000) |
| `ts_guc_compression_enable_compressor_batch_limit` | bool | false | Check algorithm-specific fullness |

**Batch size enforcement**:
- Hard limit: `ts_guc_compression_batch_size_limit` (default 1000)
- Algorithm limits: Dictionary (32,767 unique values), Array (allocation-based)
- GUC `compression_enable_compressor_batch_limit` enables per-algorithm checks

### Sparse Index Controls

| GUC | Type | Default | Description |
|-----|------|---------|-------------|
| `ts_guc_enable_sparse_index_bloom` | bool | true | Enable bloom filter creation |
| `ts_guc_auto_sparse_indexes` | bool | true | Auto-create sparse indexes |
| `ts_guc_read_legacy_bloom1_v1` | bool | false | Support old bloom format |

Sources: [src/guc.c:113-133](), [src/guc.h:71-76](), [src/guc.h:114-118](), [tsl/src/compression/compression.c:1072-1082]()

---

## Key Files

| File Path | Purpose |
|-----------|---------|
| [tsl/src/compression/compression.c]() | RowCompressor implementation, batch building |
| [tsl/src/compression/compression.h]() | Core compression data structures |
| [tsl/src/compression/create.c]() | Compressed chunk schema creation |
| [tsl/src/compression/create.h]() | Column naming conventions |
| [tsl/src/compression/api.c]() | compress_chunk() / decompress_chunk() APIs |
| [tsl/src/compression/sparse_index_bloom1.h]() | Bloom filter sparse index |
| [tsl/src/compression/batch_metadata_builder.h]() | MinMax metadata builder |

Sources: All file references above

---

# Page: DML Operations on Compressed Chunks

# DML Operations on Compressed Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chunk_insert_state.c](src/chunk_insert_state.c)
- [src/chunk_insert_state.h](src/chunk_insert_state.h)
- [src/chunk_tuple_routing.c](src/chunk_tuple_routing.c)
- [src/chunk_tuple_routing.h](src/chunk_tuple_routing.h)
- [src/copy.c](src/copy.c)
- [src/nodes/modify_hypertable.c](src/nodes/modify_hypertable.c)
- [src/nodes/modify_hypertable.h](src/nodes/modify_hypertable.h)
- [src/nodes/modify_hypertable_exec.c](src/nodes/modify_hypertable_exec.c)
- [test/expected/copy.out](test/expected/copy.out)
- [test/expected/upsert.out](test/expected/upsert.out)
- [test/sql/copy.sql](test/sql/copy.sql)
- [test/sql/data/copy_data.csv](test/sql/data/copy_data.csv)
- [test/sql/upsert.sql](test/sql/upsert.sql)
- [tsl/src/compression/compression_dml.c](tsl/src/compression/compression_dml.c)
- [tsl/src/compression/compression_dml.h](tsl/src/compression/compression_dml.h)
- [tsl/src/compression/compression_scankey.c](tsl/src/compression/compression_scankey.c)
- [tsl/test/expected/compress_bloom_dml.out](tsl/test/expected/compress_bloom_dml.out)
- [tsl/test/expected/compress_compbloom_upsert.out](tsl/test/expected/compress_compbloom_upsert.out)
- [tsl/test/expected/compression_conflicts.out](tsl/test/expected/compression_conflicts.out)
- [tsl/test/expected/compression_merge.out](tsl/test/expected/compression_merge.out)
- [tsl/test/expected/compression_update_delete-15.out](tsl/test/expected/compression_update_delete-15.out)
- [tsl/test/expected/compression_update_delete-16.out](tsl/test/expected/compression_update_delete-16.out)
- [tsl/test/expected/compression_update_delete-17.out](tsl/test/expected/compression_update_delete-17.out)
- [tsl/test/expected/compression_update_delete-18.out](tsl/test/expected/compression_update_delete-18.out)
- [tsl/test/expected/direct_compress_copy.out](tsl/test/expected/direct_compress_copy.out)
- [tsl/test/expected/direct_compress_insert.out](tsl/test/expected/direct_compress_insert.out)
- [tsl/test/shared/expected/compress_unique_index.out](tsl/test/shared/expected/compress_unique_index.out)
- [tsl/test/shared/expected/compression_dml.out](tsl/test/shared/expected/compression_dml.out)
- [tsl/test/shared/expected/decompress_tracking.out](tsl/test/shared/expected/decompress_tracking.out)
- [tsl/test/shared/sql/compression_dml.sql](tsl/test/shared/sql/compression_dml.sql)
- [tsl/test/shared/sql/decompress_tracking.sql](tsl/test/shared/sql/decompress_tracking.sql)
- [tsl/test/sql/compression_conflicts.sql](tsl/test/sql/compression_conflicts.sql)
- [tsl/test/sql/compression_merge.sql](tsl/test/sql/compression_merge.sql)
- [tsl/test/sql/compression_update_delete.sql.in](tsl/test/sql/compression_update_delete.sql.in)
- [tsl/test/sql/direct_compress_copy.sql](tsl/test/sql/direct_compress_copy.sql)
- [tsl/test/sql/direct_compress_insert.sql](tsl/test/sql/direct_compress_insert.sql)

</details>



This document describes how TimescaleDB handles INSERT, UPDATE, and DELETE operations on compressed chunks. These operations require special handling because data in compressed chunks is stored in a columnar format with multiple uncompressed rows batched together. The system implements selective decompression, batch filtering, and conflict resolution to maintain correctness while minimizing performance overhead.

For information about the compression format itself, see [Compression Algorithms and Columnar Storage](3.2). For query execution on compressed data, see [Decompression and Query Execution](3.4).

## Overview

When a DML operation targets a compressed chunk, TimescaleDB must either:
1. **Decompress selectively**: Extract only the batches (compressed rows) that might be affected.
2. **Skip decompression**: Use metadata to filter out unaffected batches entirely.
3. **Delete directly**: For DELETE operations, remove entire batches without decompressing.
4. **Direct Compression**: For INSERT/COPY, compress new data directly into compressed chunks without going through the uncompressed heap.

The system uses multiple layers of filtering to minimize decompression:
- **Segmentby columns**: Exact match filtering using compressed chunk indexes.
- **Orderby metadata**: Range filtering using `_ts_meta_min_*` and `_ts_meta_max_*` columns.
- **Bloom Filters**: Membership tests for UPSERT and DELETE pruning [tsl/src/compression/compression_dml.c:119-128]().
- **In-memory filtering**: Additional predicates applied to decompressed tuples.

```mermaid
graph TD
    DML["DML Operation<br/>(INSERT/UPDATE/DELETE)"]
    TARGET["Identify Target Chunk"]
    COMPRESSED{"Is Chunk<br/>Compressed?"}
    NORMAL["Normal DML Execution"]
    
    BUILD_KEYS["Build Scan Keys<br/>build_*_scankeys()"]
    INDEX_SCAN["Index/Table Scan<br/>decompress_batch_beginscan()"]
    
    BATCH_FILTER["Batch Filter<br/>batch_matches()"]
    FILTER_RESULT{"Batch<br/>Match?"}
    
    DECOMPRESS["Decompress Batch<br/>row_decompressor"]
    APPLY_DML["Apply DML Operation"]
    PARTIAL["Mark Chunk as Partial<br/>ts_chunk_set_partial()"]
    
    DML --> TARGET
    TARGET --> COMPRESSED
    COMPRESSED -->|No| NORMAL
    COMPRESSED -->|Yes| BUILD_KEYS
    
    BUILD_KEYS --> INDEX_SCAN
    INDEX_SCAN --> BATCH_FILTER
    
    BATCH_FILTER --> FILTER_RESULT
    FILTER_RESULT -->|NoRowsPass| INDEX_SCAN
    FILTER_RESULT -->|AllRowsPass| DECOMPRESS
    FILTER_RESULT -->|SomeRowsPass| DECOMPRESS
    
    DECOMPRESS --> APPLY_DML
    APPLY_DML --> PARTIAL
```
**Diagram: Overall DML Flow on Compressed Chunks**

Sources: [tsl/src/compression/compression_dml.c:569-888](), [src/nodes/modify_hypertable_exec.c:163-171]()

## INSERT and Direct Compression

TimescaleDB supports two paths for INSERT operations on hypertables with compression:

### 1. Standard Insert with Conflict Resolution
If a chunk is already compressed, INSERTs with `ON CONFLICT` or unique constraints must check for duplicates in compressed data. This triggers selective decompression. The system caches scan key configuration in `CachedDecompressionState` [tsl/src/compression/compression_dml.c:38-65]().

### 2. Direct Compress (Columnstore Insert)
When `timescaledb.enable_direct_compress_insert` is enabled, TimescaleDB can compress incoming tuples directly into a compressed chunk, bypassing the uncompressed heap [src/nodes/modify_hypertable.c:23-63]().

**Direct Compress Requirements:**
- No triggers on the destination table [src/nodes/modify_hypertable.c:40-45]().
- No primary or unique indexes [src/nodes/modify_hypertable.c:47-53]().
- Minimum batch size (default 10 rows) [src/nodes/modify_hypertable.c:55-60]().

```mermaid
graph TD
    subgraph "src/nodes/modify_hypertable.c"
        SHOULD["should_use_direct_compress()"]
        BEGIN["modify_hypertable_begin()"]
    end
    
    subgraph "src/chunk_tuple_routing.c"
        FIND["ts_chunk_tuple_routing_find_chunk()"]
        CREATE_COMP["compression_chunk_create()"]
    end

    INSERT["INSERT Statement"] --> BEGIN
    BEGIN --> SHOULD
    SHOULD -->|True| SET_DC["Set columnstore_insert = true"]
    SET_DC --> FIND
    FIND -->|Chunk not compressed| LOCK["Lock for creating compressed chunk"]
    LOCK --> CREATE_COMP
```
**Diagram: Direct Compression Initialization**

Sources: [src/nodes/modify_hypertable.c:23-63](), [src/chunk_tuple_routing.c:159-211]()

## UPDATE and DELETE Operations

UPDATE and DELETE operations on compressed chunks are handled by `decompress_batches_scan`. This function scans the compressed chunk and decompresses batches that match the predicates.

### Bloom Filter Optimization
For UPDATE/DELETE, the system can use Bloom filters stored in the compressed chunk metadata to prune batches. The hash of the search value is pre-computed in `process_predicates()` and checked per batch using `bloom1_contains_hash()` [tsl/src/compression/compression_dml.c:119-128]().

### Selective Decompression and Vectorization
If `timescaledb.enable_dml_decompression_tuple_filtering` is active, the system can use vectorized predicates via Arrow arrays to filter rows within a batch before full decompression [tsl/src/compression/compression_dml.c:89-91]().

| Filter Type | Function | Implementation Detail |
| :--- | :--- | :--- |
| **Index Filter** | `find_matching_index` | Uses segmentby column indexes on compressed chunks [tsl/src/compression/compression_dml.c:76-77](). |
| **Bloom Filter** | `BloomFilterCheck` | Uses `bloom1` metadata for membership testing [tsl/src/compression/compression_dml.c:123-128](). |
| **Vector Filter** | `batch_matches_vectorized` | Uses Arrow-based vectorized predicates [tsl/src/compression/compression_dml.c:68-71](). |

Sources: [tsl/src/compression/compression_dml.c:59-95](), [tsl/src/compression/compression_dml.c:119-128]()

## DELETE Optimization: Direct Batch Delete

DELETE operations have a special optimization: **direct batch deletion**. When all predicates can be satisfied by checking segment metadata alone, entire batches can be deleted without decompression.

**Conditions for Direct Delete:**
- No JOINs in the query.
- All predicates are on segmentby columns.
- No continuous aggregates, or the CAgg invalidation context can track the deleted time range [tsl/src/compression/compression_dml.c:46-53]().

```mermaid
graph TD
    subgraph "tsl/src/compression/compression_dml.c"
        CAN_DEL["can_delete_without_decompression()"]
        SCAN["decompress_batches_scan()"]
        INV_CTX["InvalidationContext"]
    end

    DELETE["DELETE Statement"] --> CAN_DEL
    CAN_DEL -->|Eligible| SCAN
    SCAN -->|Match found| DEL_TUP["table_tuple_delete(compressed_tuple)"]
    DEL_TUP -->|Track range| INV_CTX
```
**Diagram: Direct Batch Delete Flow**

Sources: [tsl/src/compression/compression_dml.c:46-53](), [tsl/src/compression/compression_dml.c:86-88](), [tsl/src/compression/compression_dml.c:569-575]()

## Conflict Resolution (UPSERT)

When performing an INSERT into a compressed chunk with a unique constraint, the system must check for existing keys.

1. **Bloom Filter Check**: The system uses `upsert_bloom_attnum` to check if the key *might* exist in a batch [tsl/src/chunk_insert_state.h:60]().
2. **Selective Decompression**: If the bloom filter matches (or isn't available), the batch is decompressed.
3. **Memory Test**: Decompressed rows are checked against the new tuple using `mem_scankeys` [tsl/src/chunk_insert_state.h:49]().

### Key Structures
- `CachedDecompressionState`: Stores pre-computed scan keys and bloom hasher for a chunk [tsl/src/chunk_insert_state.h:38-65]().
- `SharedCounters`: Tracks performance metrics like `batches_pruned_by_bloom` and `batches_decompressed` [tsl/src/chunk_insert_state.h:67-89]().

Sources: [tsl/src/chunk_insert_state.h:38-89](), [tsl/src/compression/compression_dml.c:157-186]()

## Summary of DML Statistics
The system maintains `SharedCounters` to monitor DML efficiency on compressed data:

| Statistic | Description |
| :--- | :--- |
| `batches_scanned` | Total compressed tuples inspected [tsl/src/chunk_insert_state.h:75](). |
| `batches_pruned_by_bloom` | Batches skipped due to Bloom filter mismatch [tsl/src/chunk_insert_state.h:80](). |
| `batches_decompressed` | Batches that required full decompression [tsl/src/chunk_insert_state.h:71](). |
| `tuples_decompressed` | Total individual rows extracted from batches [tsl/src/chunk_insert_state.h:73](). |

Sources: [tsl/src/chunk_insert_state.h:67-89]()

---

# Page: Decompression and Query Execution

# Decompression and Query Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/parallel-compressed](.unreleased/parallel-compressed)
- [.unreleased/pr_9697](.unreleased/pr_9697)
- [.unreleased/pr_9702](.unreleased/pr_9702)
- [src/debug_point.c](src/debug_point.c)
- [src/debug_point.h](src/debug_point.h)
- [src/expression_utils.c](src/expression_utils.c)
- [src/expression_utils.h](src/expression_utils.h)
- [test/expected/cache_invalidate_uaf.out](test/expected/cache_invalidate_uaf.out)
- [test/sql/cache_invalidate_uaf.sql](test/sql/cache_invalidate_uaf.sql)
- [tsl/src/nodes/columnar_index_scan/columnar_index_scan.c](tsl/src/nodes/columnar_index_scan/columnar_index_scan.c)
- [tsl/src/nodes/columnar_index_scan/columnar_index_scan.h](tsl/src/nodes/columnar_index_scan/columnar_index_scan.h)
- [tsl/src/nodes/columnar_index_scan/columnar_index_scan_exec.c](tsl/src/nodes/columnar_index_scan/columnar_index_scan_exec.c)
- [tsl/src/nodes/columnar_scan/columnar_scan.c](tsl/src/nodes/columnar_scan/columnar_scan.c)
- [tsl/src/nodes/columnar_scan/columnar_scan.h](tsl/src/nodes/columnar_scan/columnar_scan.h)
- [tsl/src/nodes/skip_scan/exec.c](tsl/src/nodes/skip_scan/exec.c)
- [tsl/src/nodes/skip_scan/planner.c](tsl/src/nodes/skip_scan/planner.c)
- [tsl/src/nodes/skip_scan/skip_scan.h](tsl/src/nodes/skip_scan/skip_scan.h)
- [tsl/src/planner.h](tsl/src/planner.h)
- [tsl/test/expected/columnar_index_scan-15.out](tsl/test/expected/columnar_index_scan-15.out)
- [tsl/test/expected/columnar_index_scan-16.out](tsl/test/expected/columnar_index_scan-16.out)
- [tsl/test/expected/columnar_index_scan-17.out](tsl/test/expected/columnar_index_scan-17.out)
- [tsl/test/expected/columnar_index_scan-18.out](tsl/test/expected/columnar_index_scan-18.out)
- [tsl/test/expected/compress_unordered_sort.out](tsl/test/expected/compress_unordered_sort.out)
- [tsl/test/expected/compression_insert.out](tsl/test/expected/compression_insert.out)
- [tsl/test/expected/compression_qualpushdown.out](tsl/test/expected/compression_qualpushdown.out)
- [tsl/test/expected/compression_sorted_merge_unordered.out](tsl/test/expected/compression_sorted_merge_unordered.out)
- [tsl/test/expected/plan_skip_scan-15.out](tsl/test/expected/plan_skip_scan-15.out)
- [tsl/test/expected/plan_skip_scan-16.out](tsl/test/expected/plan_skip_scan-16.out)
- [tsl/test/expected/plan_skip_scan-17.out](tsl/test/expected/plan_skip_scan-17.out)
- [tsl/test/expected/plan_skip_scan-18.out](tsl/test/expected/plan_skip_scan-18.out)
- [tsl/test/expected/plan_skip_scan_dagg-15.out](tsl/test/expected/plan_skip_scan_dagg-15.out)
- [tsl/test/expected/plan_skip_scan_dagg.out](tsl/test/expected/plan_skip_scan_dagg.out)
- [tsl/test/expected/plan_skip_scan_notnull.out](tsl/test/expected/plan_skip_scan_notnull.out)
- [tsl/test/expected/recompress_chunk_segmentwise.out](tsl/test/expected/recompress_chunk_segmentwise.out)
- [tsl/test/expected/skip_scan.out](tsl/test/expected/skip_scan.out)
- [tsl/test/expected/skip_scan_dagg.out](tsl/test/expected/skip_scan_dagg.out)
- [tsl/test/expected/transparent_decompression-15.out](tsl/test/expected/transparent_decompression-15.out)
- [tsl/test/expected/transparent_decompression-16.out](tsl/test/expected/transparent_decompression-16.out)
- [tsl/test/expected/transparent_decompression-17.out](tsl/test/expected/transparent_decompression-17.out)
- [tsl/test/expected/transparent_decompression-18.out](tsl/test/expected/transparent_decompression-18.out)
- [tsl/test/expected/transparent_decompression_ordered_index-15.out](tsl/test/expected/transparent_decompression_ordered_index-15.out)
- [tsl/test/expected/transparent_decompression_ordered_index-16.out](tsl/test/expected/transparent_decompression_ordered_index-16.out)
- [tsl/test/expected/transparent_decompression_ordered_index-17.out](tsl/test/expected/transparent_decompression_ordered_index-17.out)
- [tsl/test/expected/vector_agg_default.out](tsl/test/expected/vector_agg_default.out)
- [tsl/test/shared/expected/ordered_append_join-15.out](tsl/test/shared/expected/ordered_append_join-15.out)
- [tsl/test/shared/expected/ordered_append_join-16.out](tsl/test/shared/expected/ordered_append_join-16.out)
- [tsl/test/shared/expected/ordered_append_join-17.out](tsl/test/shared/expected/ordered_append_join-17.out)
- [tsl/test/shared/expected/ordered_append_join-18.out](tsl/test/shared/expected/ordered_append_join-18.out)
- [tsl/test/shared/expected/transparent_decompress_chunk-15.out](tsl/test/shared/expected/transparent_decompress_chunk-15.out)
- [tsl/test/shared/expected/transparent_decompress_chunk-16.out](tsl/test/shared/expected/transparent_decompress_chunk-16.out)
- [tsl/test/shared/expected/transparent_decompress_chunk-17.out](tsl/test/shared/expected/transparent_decompress_chunk-17.out)
- [tsl/test/shared/expected/transparent_decompress_chunk-18.out](tsl/test/shared/expected/transparent_decompress_chunk-18.out)
- [tsl/test/shared/sql/include/ordered_append_join.sql](tsl/test/shared/sql/include/ordered_append_join.sql)
- [tsl/test/shared/sql/transparent_decompress_chunk.sql.in](tsl/test/shared/sql/transparent_decompress_chunk.sql.in)
- [tsl/test/sql/columnar_index_scan.sql.in](tsl/test/sql/columnar_index_scan.sql.in)
- [tsl/test/sql/compress_unordered_sort.sql](tsl/test/sql/compress_unordered_sort.sql)
- [tsl/test/sql/compression_insert.sql](tsl/test/sql/compression_insert.sql)
- [tsl/test/sql/compression_qualpushdown.sql](tsl/test/sql/compression_qualpushdown.sql)
- [tsl/test/sql/compression_sorted_merge_unordered.sql](tsl/test/sql/compression_sorted_merge_unordered.sql)
- [tsl/test/sql/include/columnar_index_scan_query.sql](tsl/test/sql/include/columnar_index_scan_query.sql)
- [tsl/test/sql/include/skip_scan_dagg_load_comp_query.sql](tsl/test/sql/include/skip_scan_dagg_load_comp_query.sql)
- [tsl/test/sql/include/skip_scan_dagg_query_ht.sql](tsl/test/sql/include/skip_scan_dagg_query_ht.sql)
- [tsl/test/sql/include/skip_scan_load.sql](tsl/test/sql/include/skip_scan_load.sql)
- [tsl/test/sql/include/skip_scan_load_comp_query.sql](tsl/test/sql/include/skip_scan_load_comp_query.sql)
- [tsl/test/sql/include/skip_scan_query.sql](tsl/test/sql/include/skip_scan_query.sql)
- [tsl/test/sql/include/transparent_decompression_query.sql](tsl/test/sql/include/transparent_decompression_query.sql)
- [tsl/test/sql/recompress_chunk_segmentwise.sql](tsl/test/sql/recompress_chunk_segmentwise.sql)
- [tsl/test/sql/skip_scan.sql](tsl/test/sql/skip_scan.sql)
- [tsl/test/sql/transparent_decompression.sql.in](tsl/test/sql/transparent_decompression.sql.in)
- [tsl/test/sql/transparent_decompression_ordered_index.sql.in](tsl/test/sql/transparent_decompression_ordered_index.sql.in)
- [tsl/test/sql/vector_agg_default.sql](tsl/test/sql/vector_agg_default.sql)

</details>



This page provides a technical deep dive into the TimescaleDB decompression engine, focusing on the specialized plan nodes (`ColumnarScan`, `SkipScan`) and the vectorized execution framework that enables high-performance queries on compressed columnar data.

## Overview

TimescaleDB provides transparent decompression, allowing SQL queries to operate on compressed chunks as if they were standard heap tables. To overcome the overhead of decompressing data, the system utilizes several custom PostgreSQL plan nodes and a vectorized execution engine that applies filters directly to compressed Arrow-formatted data.

Key architectural components include:
1.  **ColumnarScan**: A custom scan node that replaces standard sequential scans on compressed chunks, supporting pushdown and vectorized filtering.
2.  **SkipScan**: An optimization for `DISTINCT` queries that leverages index structures to "skip" redundant data points.
3.  **Vectorized Qualification**: A system that applies `WHERE` clause filters to compressed batches before decompression.
4.  **BatchSortedMerge**: An optimization for merging multiple compressed batches that maintain a specific sort order.

Sources: [tsl/src/nodes/columnar_scan/columnar_scan.c:48-51](), [tsl/src/nodes/skip_scan/planner.c:108-111]()

## The ColumnarScan Node

The `ColumnarScan` node is the primary mechanism for querying compressed data. During query planning, the TimescaleDB extension intercepts the path creation process via `set_rel_pathlist_hook` and replaces standard paths with `ColumnarScan` paths for compressed chunks.

### Planning and Path Creation
The planner evaluates whether a chunk is compressed and builds a `CompressionInfo` struct [tsl/src/nodes/columnar_scan/columnar_scan.c:71-72](). It then calculates costs for scanning the underlying compressed table (the "compress chunk") and wraps it in a `ColumnarScan` path.

**Diagram: ColumnarScan Path Generation**
```mermaid
flowchart TD
    subgraph "PostgreSQL Planner"
        StandardPaths["Standard Heap Paths"]
    end

    subgraph "TimescaleDB Planner Hook"
        CheckComp["Is Chunk Compressed?"]
        BuildInfo["build_compressioninfo()"]
        QualPush["qual_pushdown.c"]
        CreatePath["columnar_scan_path_create()"]
    end

    StandardPaths --> CheckComp
    CheckComp -- "Yes" --> BuildInfo
    BuildInfo --> QualPush
    QualPush --> CreatePath
    CreatePath -- "CustomPath" --> PlannerOutput["Planner RelOptInfo"]
```
Sources: [tsl/src/nodes/columnar_scan/columnar_scan.c:67-72](), [tsl/src/nodes/columnar_scan/qual_pushdown.c]()

### Vectorized Qualification Pushdown
A critical optimization in `ColumnarScan` is pushing filters down into the scan. The system distinguishes between standard PostgreSQL filters and "Vectorized Filters" [tsl/test/expected/compression_qualpushdown.out:39-40]().
- **Segmentby Pushdown**: Filters on `segmentby` columns are applied directly to the compressed table's heap/index scan [tsl/test/expected/compression_qualpushdown.out:43]().
- **Metadata Pushdown**: Range filters on the `orderby` column (e.g., `time`) are transformed into filters on metadata columns `_ts_meta_min` and `_ts_meta_max` [tsl/test/expected/compression_qualpushdown.out:54]().

## Vectorized Execution Framework

When `ColumnarScan` executes, it processes data in batches rather than row-by-row. This enables the use of the **Vectorized Qualification System**.

### Execution Flow
1.  **Batch Fetch**: The node fetches a compressed row (a batch of ~1000 compressed values) from the underlying storage.
2.  **Vectorized Filter**: The `apply_vector_quals()` function evaluates expressions against the compressed Arrow arrays [tsl/src/nodes/decompress_chunk/vector_quals.c]().
3.  **Selective Decompression**: Only rows that pass the filter are decompressed into the output `TupleTableSlot`.

**Diagram: Execution Logic (Code Entity Space)**
```mermaid
flowchart TD
    Scan["ColumnarScan Exec (columnar_scan.c)"]
    Batch["Fetch Compressed Batch"]
    VectorQual["apply_vector_quals() (vector_quals.c)"]
    Pred["vector_predicates.c"]
    Decomp["Decompress (algorithms/)"]
    Slot["Store in TupleTableSlot"]

    Scan --> Batch
    Batch --> VectorQual
    VectorQual --> Pred
    Pred -- "Result Bitmap" --> Decomp
    Decomp --> Slot
```
Sources: [tsl/src/nodes/columnar_scan/columnar_scan.c](), [tsl/src/nodes/decompress_chunk/vector_quals.c](), [tsl/src/nodes/decompress_chunk/vector_predicates.c]()

### Supported Vectorized Operators
The engine supports a wide array of vectorized operations:
- **Numeric**: `=`, `<>`, `<`, `<=`, `>`, `>=` for integers and floats [tsl/test/expected/compression_qualpushdown.out:34-55]().
- **Text**: `LIKE`, `NOT LIKE`, and equality [tsl/test/sql/decompress_vector_qual.sql:414-512]().
- **Boolean**: `IS TRUE`, `IS FALSE`, `IS NULL` [tsl/test/sql/decompress_vector_qual.sql:658-726]().
- **Arrays**: `ANY` and `ALL` scalar array operators [tsl/test/sql/decompress_vector_qual.sql:209-229]().

## SkipScan Optimization

`SkipScan` is a custom plan node designed to optimize `DISTINCT` queries and "top-N per group" queries. It avoids scanning every row by using an index to jump to the next distinct value.

### SkipScan Mechanism
Instead of a full index scan, `SkipScan` performs a series of index lookups. After finding a value, it uses a "skip qualification" (e.g., `index_col > current_value`) to re-position the index cursor [tsl/src/nodes/skip_scan/planner.c:41-43]().

**Diagram: SkipScan Logic**
```mermaid
sequenceDiagram
    participant S as SkipScan State
    participant I as Index Cursor
    S->>I: Fetch First Value (e.g., 'A')
    I-->>S: Return 'A'
    Note over S,I: Skip logic: WHERE col > 'A'
    S->>I: Seek next distinct value
    I-->>S: Return 'B'
```
Sources: [tsl/src/nodes/skip_scan/planner.c:73-83](), [tsl/src/nodes/skip_scan/exec.c]()

## Batch Sorted Merge

When querying across multiple compressed chunks with an `ORDER BY` clause, TimescaleDB uses `BatchSortedMerge`. This optimization recognizes that if the query's sort order matches the compression `orderby` setting, the batches themselves are pre-sorted.

### Implementation
The node maintains a heap of active batches and pulls the "top" tuple from the batch that contains the next value in the sort sequence [tsl/src/nodes/columnar_scan/columnar_scan.c:59](). This avoids a massive global sort of all decompressed data.

| Feature | ColumnarScan | SkipScan |
| :--- | :--- | :--- |
| **Primary Goal** | Decompress & Filter | Distinct/Top-N Efficiency |
| **Data Format** | Columnar (Arrow) | Index-based |
| **Vectorization** | Yes | No |
| **Sort Aware** | Yes (BatchSortedMerge) | Yes (Index Order) |

Sources: [tsl/src/nodes/columnar_scan/columnar_scan.c:53-64](), [tsl/test/expected/compression_sorted_merge_unordered.out]()

## Transparent Decompression Performance

The system is designed for "Transparent Decompression," meaning the user does not need to know a chunk is compressed. The planner automatically inserts these nodes.

### EXPLAIN Output Analysis
In an `EXPLAIN ANALYZE` plan, these nodes appear as `Custom Scan (ColumnarScan)` [tsl/test/shared/expected/transparent_decompress_chunk-15.out:21]().
- **Chunk Status**: Indicates if the chunk is `COMPRESSED` or `PARTIAL` [tsl/test/shared/expected/transparent_decompress_chunk-15.out:24]().
- **Vectorized Filter**: Shows the expression being evaluated at the columnar level [tsl/test/expected/compression_qualpushdown.out:40]().

Sources: [tsl/test/shared/expected/transparent_decompress_chunk-15.out:14-38](), [tsl/test/expected/compression_qualpushdown.out:34-44]()

---

# Page: Continuous Aggregates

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

# Page: Creating and Configuring Continuous Aggregates

# Creating and Configuring Continuous Aggregates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9504](.unreleased/pr_9504)
- [.unreleased/pr_9717](.unreleased/pr_9717)
- [sql/cagg_utils.sql](sql/cagg_utils.sql)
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
- [tsl/src/continuous_aggs/utils.c](tsl/src/continuous_aggs/utils.c)
- [tsl/src/continuous_aggs/utils.h](tsl/src/continuous_aggs/utils.h)
- [tsl/test/expected/cagg_ddl-15.out](tsl/test/expected/cagg_ddl-15.out)
- [tsl/test/expected/cagg_ddl-16.out](tsl/test/expected/cagg_ddl-16.out)
- [tsl/test/expected/cagg_ddl-17.out](tsl/test/expected/cagg_ddl-17.out)
- [tsl/test/expected/cagg_ddl-18.out](tsl/test/expected/cagg_ddl-18.out)
- [tsl/test/expected/cagg_errors.out](tsl/test/expected/cagg_errors.out)
- [tsl/test/expected/cagg_on_cagg.out](tsl/test/expected/cagg_on_cagg.out)
- [tsl/test/expected/cagg_on_cagg_joins.out](tsl/test/expected/cagg_on_cagg_joins.out)
- [tsl/test/expected/cagg_utils.out](tsl/test/expected/cagg_utils.out)
- [tsl/test/isolation/specs/CMakeLists.txt](tsl/test/isolation/specs/CMakeLists.txt)
- [tsl/test/sql/cagg_ddl.sql.in](tsl/test/sql/cagg_ddl.sql.in)
- [tsl/test/sql/cagg_errors.sql](tsl/test/sql/cagg_errors.sql)
- [tsl/test/sql/cagg_on_cagg.sql](tsl/test/sql/cagg_on_cagg.sql)
- [tsl/test/sql/cagg_on_cagg_joins.sql](tsl/test/sql/cagg_on_cagg_joins.sql)
- [tsl/test/sql/cagg_utils.sql](tsl/test/sql/cagg_utils.sql)
- [tsl/test/sql/include/cagg_on_cagg_common.sql](tsl/test/sql/include/cagg_on_cagg_common.sql)
- [tsl/test/sql/include/cagg_on_cagg_setup.sql](tsl/test/sql/include/cagg_on_cagg_setup.sql)
- [tsl/test/sql/include/cagg_on_cagg_validations.sql](tsl/test/sql/include/cagg_on_cagg_validations.sql)

</details>



This document covers the creation and configuration of continuous aggregates, including the SQL interface, internal view architecture, bucket function configuration, and catalog schema. For information about the refresh mechanism and invalidation tracking, see [Refresh Mechanism and Invalidation System](#4.2).

## Overview

Continuous aggregates are materialized views optimized for time-series data that automatically maintain pre-aggregated results. They are implemented as a combination of internal views and a materialization hypertable that stores the computed aggregations. When queried, continuous aggregates can operate in two modes:

- **Real-time mode**: Combines pre-computed results from the materialization hypertable with fresh data from the source hypertable using a UNION ALL query [tsl/src/continuous_aggs/common.c:146-177]().
- **Materialized-only mode**: Returns only pre-computed results from the materialization hypertable [tsl/src/continuous_aggs/options.c:36-78]().

The creation process involves setting up multiple internal structures, validating the aggregation query, configuring time bucketing, and initializing the refresh infrastructure.

**Sources**: [tsl/src/continuous_aggs/create.c:8-17]()

## Creation Process Flow

### SQL Interface

Continuous aggregates are created using the standard PostgreSQL materialized view syntax with TimescaleDB-specific options:

```sql
CREATE MATERIALIZED VIEW view_name
WITH (timescaledb.continuous)
AS
  SELECT time_bucket('1 hour', time), avg(value)
  FROM hypertable
  GROUP BY 1;
```

The entry point for processing this statement is `tsl_process_continuous_agg_viewstmt()`, which orchestrates the entire creation process.

**Sources**: [tsl/src/continuous_aggs/create.c:13-14](), [tsl/src/continuous_aggs/create.c:910-936]()

### Creation Flow Diagram

The following diagram maps the high-level SQL command to the internal code functions and catalog entities.

```mermaid
flowchart TB
    SQL["CREATE MATERIALIZED VIEW<br/>with timescaledb.continuous"]
    Entry["tsl_process_continuous_agg_viewstmt()"]
    Validate["cagg_validate_query()"]
    Create["cagg_create()"]
    
    MatHT["Create Materialization Hypertable<br/>mattablecolumninfo_create_materialization_table()"]
    Views["Create Internal Views"]
    UserView["User View<br/>(public interface)"]
    PartialView["Partial View<br/>(_partial_view_ID)"]
    DirectView["Direct View<br/>(_direct_view_ID)"]
    
    Catalog["Insert Catalog Entries"]
    CAggEntry["continuous_agg table"]
    BucketEntry["continuous_aggs_bucket_function table"]
    
    Watermark["Initialize Watermark<br/>ts_cagg_watermark_insert()"]
    InvalidThresh["Initialize Invalidation Threshold<br/>invalidation_threshold_initialize()"]
    
    SQL --> Entry
    Entry --> Validate
    Entry --> Create
    Create --> MatHT
    Create --> Views
    Views --> UserView
    Views --> PartialView
    Views --> DirectView
    Create --> Catalog
    Catalog --> CAggEntry
    Catalog --> BucketEntry
    Entry --> Watermark
    Entry --> InvalidThresh
```

**Sources**: [tsl/src/continuous_aggs/create.c:910-1036](), [tsl/src/continuous_aggs/create.c:706-908](), [tsl/src/continuous_aggs/create.c:121-178]()

### Validation and Query Processing

Before creating the continuous aggregate, the query undergoes validation which:
1. Verifies the query is a valid aggregation query with `GROUP BY` [tsl/test/expected/cagg_errors.out:43-48]().
2. Extracts time bucketing information from the `time_bucket` function call [tsl/src/continuous_aggs/common.c:78-105]().
3. Validates that the source is a hypertable [tsl/test/expected/cagg_errors.out:36-42]().
4. Ensures no disallowed constructs are used, such as CTEs, subqueries in FROM, or Window functions [tsl/test/expected/cagg_errors.out:54-106]().

**Sources**: [tsl/src/continuous_aggs/common.c:78-105](), [tsl/test/expected/cagg_errors.out:7-151]()

## Internal View Architecture

Continuous aggregates use a three-view architecture to enable both materialization and real-time aggregation:

```mermaid
graph TB
    subgraph "User-Facing Layer"
        UserView["User View<br/>(ContinuousAggUserView)<br/>Public interface"]
    end
    
    subgraph "Internal Views"
        DirectView["Direct View<br/>(ContinuousAggDirectView)<br/>Stores original query"]
        PartialView["Partial View<br/>(ContinuousAggPartialView)<br/>Aggregates FROM source"]
    end
    
    subgraph "Storage Layer"
        MatHT["Materialization Hypertable<br/>(_materialized_hypertable_ID)"]
        SourceHT["Source Hypertable"]
    end
    
    UserView -->|"Real-time UNION ALL"| MatHT
    UserView -->|"Real-time UNION ALL"| SourceHT
    PartialView -->|"Source for refresh"| SourceHT
    MatHT -.->|"Populated by SPI"| PartialView
```

**Sources**: [src/ts_catalog/continuous_agg.h:43-49](), [tsl/src/continuous_aggs/create.c:121-178](), [tsl/src/continuous_aggs/common.c:160-177]()

### View Details

*   **User View**: The entry point for users. It performs a `UNION ALL` between the materialization hypertable and the raw hypertable when real-time aggregation is enabled [tsl/src/continuous_aggs/common.c:160-177]().
*   **Partial View**: Defines the aggregation logic used during materialization. It computes partial aggregates that are then stored in the materialization hypertable [tsl/src/continuous_aggs/materialize.c:56-66]().
*   **Direct View**: Stores the original query for metadata purposes and `pg_get_viewdef` support [tsl/src/continuous_aggs/create.c:167-170]().

**Sources**: [tsl/src/continuous_aggs/create.c:121-178](), [tsl/src/continuous_aggs/common.c:160-177]()

## Bucket Function Configuration

Bucket functions define how time values are grouped. TimescaleDB stores this configuration in the `continuous_aggs_bucket_function` catalog [tsl/src/continuous_aggs/create.c:184-188]().

### Configuration Struct
The `ContinuousAggBucketFunction` struct [src/ts_catalog/continuous_agg.h:61-102]() tracks:
*   `bucket_function`: OID of the function (e.g., `time_bucket`).
*   `bucket_fixed_interval`: Boolean indicating if the interval is fixed (e.g., true for '1 hour', false for '1 month').
*   `bucket_time_origin`: Reference point for alignment.
*   `bucket_time_timezone`: Timezone for date-aware bucketing.
*   `bucket_integer_width`: Width for integer-based time columns.

**Sources**: [src/ts_catalog/continuous_agg.h:61-102](), [tsl/src/continuous_aggs/common.c:78-105]()

## Configuration Options

Continuous aggregates accept options via the `WITH` clause:

| Option | Type | Description |
| :--- | :--- | :--- |
| `timescaledb.continuous` | Boolean | Marks the view as a continuous aggregate. |
| `timescaledb.materialized_only` | Boolean | If true, disables real-time aggregation [tsl/src/continuous_aggs/options.c:36-78](). |
| `timescaledb.chunk_time_interval` | Interval | Sets the chunk interval for the materialization hypertable [tsl/src/continuous_aggs/options.c:200-212](). |

**Sources**: [tsl/src/continuous_aggs/options.c:170-222](), [tsl/test/expected/cagg_errors.out:22-28]()

## Catalog Schema

Continuous aggregate metadata is stored in several catalog tables:

1.  **`continuous_agg`**: The primary table linking the user view, internal views, and materialization hypertable [tsl/src/continuous_aggs/create.c:121-178]().
2.  **`continuous_aggs_bucket_function`**: Stores the bucketing parameters [tsl/src/continuous_aggs/create.c:184-188]().
3.  **`continuous_aggs_invalidation_threshold`**: Tracks the watermark for invalidations [tsl/src/continuous_aggs/invalidation_threshold.c:33-69]().
4.  **`continuous_aggs_watermark`**: Tracks the latest materialized time [src/ts_catalog/continuous_agg.c:47]().

**Sources**: [tsl/src/continuous_aggs/create.c:121-188](), [tsl/src/continuous_aggs/invalidation_threshold.c:33-69](), [src/ts_catalog/continuous_agg.c:126-140]()

## Materialization Hypertable

The materialization hypertable is an internal hypertable (`_materialized_hypertable_ID`) that stores the results of the `Partial View`. 

*   **Partitioning**: It is partitioned by the same time column as the raw hypertable [tsl/src/continuous_aggs/create.c:95-96]().
*   **DML**: Data is inserted/updated via SPI plans during the refresh process [tsl/src/continuous_aggs/materialize.c:87-117]().
*   **Compression**: Continuous aggregates support compression on the materialization hypertable. Compression parameters (like `compress_orderby`) are automatically derived from the `GROUP BY` columns [tsl/src/continuous_aggs/options.c:85-137]().

**Sources**: [tsl/src/continuous_aggs/materialize.c:87-117](), [tsl/src/continuous_aggs/options.c:85-167](), [tsl/src/continuous_aggs/create.c:95-98]()

---

# Page: Refresh Mechanism and Invalidation System

# Refresh Mechanism and Invalidation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9711](.unreleased/pr_9711)
- [src/ts_catalog/CMakeLists.txt](src/ts_catalog/CMakeLists.txt)
- [src/ts_catalog/catalog.c](src/ts_catalog/catalog.c)
- [src/ts_catalog/catalog.h](src/ts_catalog/catalog.h)
- [src/ts_catalog/continuous_agg.c](src/ts_catalog/continuous_agg.c)
- [src/ts_catalog/continuous_agg.h](src/ts_catalog/continuous_agg.h)
- [src/ts_catalog/continuous_aggs_jobs_refresh_ranges.c](src/ts_catalog/continuous_aggs_jobs_refresh_ranges.c)
- [src/ts_catalog/continuous_aggs_jobs_refresh_ranges.h](src/ts_catalog/continuous_aggs_jobs_refresh_ranges.h)
- [src/ts_catalog/continuous_aggs_watermark.c](src/ts_catalog/continuous_aggs_watermark.c)
- [tsl/src/continuous_aggs/CMakeLists.txt](tsl/src/continuous_aggs/CMakeLists.txt)
- [tsl/src/continuous_aggs/create.c](tsl/src/continuous_aggs/create.c)
- [tsl/src/continuous_aggs/insert.c](tsl/src/continuous_aggs/insert.c)
- [tsl/src/continuous_aggs/insert.h](tsl/src/continuous_aggs/insert.h)
- [tsl/src/continuous_aggs/invalidation.c](tsl/src/continuous_aggs/invalidation.c)
- [tsl/src/continuous_aggs/invalidation.h](tsl/src/continuous_aggs/invalidation.h)
- [tsl/src/continuous_aggs/invalidation_threshold.c](tsl/src/continuous_aggs/invalidation_threshold.c)
- [tsl/src/continuous_aggs/invalidation_threshold.h](tsl/src/continuous_aggs/invalidation_threshold.h)
- [tsl/src/continuous_aggs/materialize.c](tsl/src/continuous_aggs/materialize.c)
- [tsl/src/continuous_aggs/materialize.h](tsl/src/continuous_aggs/materialize.h)
- [tsl/src/continuous_aggs/options.c](tsl/src/continuous_aggs/options.c)
- [tsl/src/continuous_aggs/refresh.c](tsl/src/continuous_aggs/refresh.c)
- [tsl/src/continuous_aggs/refresh.h](tsl/src/continuous_aggs/refresh.h)
- [tsl/test/expected/cagg_invalidation.out](tsl/test/expected/cagg_invalidation.out)
- [tsl/test/expected/cagg_refresh_cleanup.out](tsl/test/expected/cagg_refresh_cleanup.out)
- [tsl/test/expected/cagg_refresh_using_merge.out](tsl/test/expected/cagg_refresh_using_merge.out)
- [tsl/test/expected/cagg_refresh_using_trigger.out](tsl/test/expected/cagg_refresh_using_trigger.out)
- [tsl/test/isolation/expected/cagg_concurrent_refresh.out](tsl/test/isolation/expected/cagg_concurrent_refresh.out)
- [tsl/test/isolation/expected/cagg_concurrent_register.out](tsl/test/isolation/expected/cagg_concurrent_register.out)
- [tsl/test/isolation/expected/cagg_hierarchical_concurrent_refresh.out](tsl/test/isolation/expected/cagg_hierarchical_concurrent_refresh.out)
- [tsl/test/isolation/expected/cagg_insert.out](tsl/test/isolation/expected/cagg_insert.out)
- [tsl/test/isolation/expected/cagg_refresh_cleanup_register.out](tsl/test/isolation/expected/cagg_refresh_cleanup_register.out)
- [tsl/test/isolation/specs/CMakeLists.txt](tsl/test/isolation/specs/CMakeLists.txt)
- [tsl/test/isolation/specs/cagg_concurrent_refresh.spec](tsl/test/isolation/specs/cagg_concurrent_refresh.spec)
- [tsl/test/isolation/specs/cagg_concurrent_register.spec](tsl/test/isolation/specs/cagg_concurrent_register.spec)
- [tsl/test/isolation/specs/cagg_hierarchical_concurrent_refresh.spec](tsl/test/isolation/specs/cagg_hierarchical_concurrent_refresh.spec)
- [tsl/test/isolation/specs/cagg_insert.spec](tsl/test/isolation/specs/cagg_insert.spec)
- [tsl/test/isolation/specs/cagg_refresh_cleanup_register.spec](tsl/test/isolation/specs/cagg_refresh_cleanup_register.spec)
- [tsl/test/sql/cagg_invalidation.sql](tsl/test/sql/cagg_invalidation.sql)
- [tsl/test/sql/cagg_refresh_cleanup.sql](tsl/test/sql/cagg_refresh_cleanup.sql)
- [tsl/test/sql/cagg_refresh_using_merge.sql](tsl/test/sql/cagg_refresh_using_merge.sql)
- [tsl/test/sql/cagg_refresh_using_trigger.sql](tsl/test/sql/cagg_refresh_using_trigger.sql)
- [tsl/test/sql/include/cagg_refresh_common.sql](tsl/test/sql/include/cagg_refresh_common.sql)
- [tsl/test/sql/include/cont_agg_test_equal_query.sql](tsl/test/sql/include/cont_agg_test_equal_query.sql)

</details>



This page documents the continuous aggregate refresh mechanism and invalidation tracking system. When data in a source hypertable changes, TimescaleDB tracks which regions of dependent continuous aggregates are out-of-date and orchestrates the process of bringing them up-to-date through materialization.

## Overview

The refresh mechanism operates in two stages across two transactions to minimize lock contention:

1.  **Invalidation Processing**: Move invalidations from the hypertable log to per-aggregate logs and advance the invalidation threshold.
2.  **Materialization**: Process the invalidations and execute SQL to update the materialized data.

Sources: [tsl/src/continuous_aggs/refresh.c:751-1003](), [tsl/src/continuous_aggs/invalidation.c:42-91]()

## Invalidation System

### Invalidation Logs

TimescaleDB maintains three catalog tables for tracking invalidations and coordinating concurrent refreshes:

| Catalog Table | Purpose | Key Fields |
| :--- | :--- | :--- |
| `continuous_aggs_hypertable_invalidation_log` | Initial log for all mutations on source hypertables | `hypertable_id`, `lowest_modified_value`, `greatest_modified_value` |
| `continuous_aggs_materialization_invalidation_log` | Per-aggregate log for invalidations ready to process | `materialization_id`, `lowest_modified_value`, `greatest_modified_value` |
| `continuous_aggs_watermark` | Tracks the materialization watermark for each aggregate | `mat_hypertable_id`, `watermark` |

**Invalidation Flow:**
1.  **Mutation**: DML on source hypertable triggers entries in `continuous_aggs_hypertable_invalidation_log` via `continuous_agg_dml_invalidate`.
2.  **Copying**: During refresh, `invalidation_process_hypertable_log` moves entries to the materialization-specific log.
3.  **Refining**: `process_cagg_invalidations_and_refresh` cuts invalidations against the refresh window.
4.  **Materialization**: The data is updated, and the watermark is moved forward in `continuous_aggs_watermark`.

Sources: [tsl/src/continuous_aggs/invalidation.c:42-88](), [tsl/src/continuous_aggs/insert.c:208-250](), [tsl/src/continuous_aggs/invalidation.c:690-700](), [src/ts_catalog/continuous_aggs_watermark.c:1-50]()

### Invalidation Structure

The system uses a unified `Invalidation` structure to represent out-of-date regions.

**Invalidation Representation (Code Space)**

```mermaid
classDiagram
    class Invalidation {
        +int32 hyper_id
        +int64 lowest_modified_value
        +int64 greatest_modified_value
        +bool is_modified
        +ItemPointerData tid
    }
    class InvalidationStore {
        +Tuplestorestate* tupstore
        +TupleDesc tupdesc
    }
    class ContinuousAggInvalidationState {
        +ContinuousAgg* cagg
        +Relation cagg_log_rel
        +Snapshot snapshot
    }
    InvalidationStore --* Invalidation : stores
    ContinuousAggInvalidationState --* Invalidation : processes
```

Sources: [tsl/src/continuous_aggs/invalidation.h:19-26](), [tsl/src/continuous_aggs/invalidation.h:31-35](), [tsl/src/continuous_aggs/invalidation.c:94-100]()

## Two-Transaction Refresh Model

The refresh process executes across two transactions to prevent long-held locks on catalog tables.

**Refresh Execution Flow (Natural Language to Code Space)**

```mermaid
sequenceDiagram
    participant U as "User/Policy"
    participant R as "refresh.c: continuous_agg_refresh"
    participant I as "invalidation.c: invalidation_process_hypertable_log"
    participant M as "materialize.c: execute_materializations"
    participant W as "continuous_aggs_watermark"

    U->>R: CALL refresh_continuous_aggregate()
    Note over R: Transaction 1 (Short)
    R->>I: invalidation_threshold_set_or_get()
    I->>I: Move entries from HYPERTABLE_INVALIDATION_LOG to MATERIALIZATION_INVALIDATION_LOG
    R->>R: SPI_commit_and_chain()
    Note over R: Transaction 2 (Long)
    R->>M: continuous_agg_update_materialization()
    M->>M: execute_materialization_plan(PLAN_TYPE_DELETE)
    M->>M: execute_materialization_plan(PLAN_TYPE_INSERT)
    M->>W: update_watermark()
    R->>R: SPI_commit_and_chain()
```

Sources: [tsl/src/continuous_aggs/refresh.c:751-850](), [tsl/src/continuous_aggs/refresh.c:872-900](), [tsl/src/continuous_aggs/materialize.c:924-1003]()

### Invalidation Threshold

The `invalidation_threshold` (or watermark) acts as a dampener. Invalidations are written for modifications before the threshold but are ignored or handled differently for the "hot" head of the table. The threshold is moved forward by refreshes using `invalidation_threshold_set_or_get`.

Sources: [tsl/src/continuous_aggs/invalidation_threshold.c:33-69](), [tsl/src/continuous_aggs/invalidation_threshold.c:170-184]()

## Bucketing and Window Alignment

Continuous aggregates must refresh entire buckets. The system provides two alignment functions:

1.  **Inscribed Bucketing**: Shrinks the window to only include buckets fully contained within the refresh range. Used for manual/policy refreshes to avoid partial bucket updates.
2.  **Circumscribed Bucketing**: Expands the window to include any bucket that partially overlaps the range. Used when processing invalidations to ensure all affected data is updated.

Sources: [tsl/src/continuous_aggs/refresh.c:155-168](), [tsl/src/continuous_aggs/refresh.c:331-345]()

## Materialization Execution

The actual data movement is performed by SPI plans defined in `materialize.c`.

### Materialization Plans

| Plan Type | Function |
| :--- | :--- |
| `PLAN_TYPE_INSERT` | `create_materialization_insert_statement` |
| `PLAN_TYPE_DELETE` | `create_materialization_delete_statement` |
| `PLAN_TYPE_MERGE` | `create_materialization_merge_statement` |
| `PLAN_TYPE_EXISTS` | `create_materialization_exists_statement` |

Sources: [tsl/src/continuous_aggs/materialize.c:87-117]()

### MERGE vs DELETE+INSERT

If `timescaledb.enable_merge_on_cagg_refresh` is enabled and the aggregate is "finalized" (new format), the system uses `PLAN_TYPE_MERGE`. This is more efficient than the traditional `DELETE` followed by `INSERT` because it only updates changed rows.

Sources: [tsl/src/continuous_aggs/materialize.c:955-980](), [tsl/src/continuous_aggs/options.c:140-167]()

### Direct Compression Optimization

When refreshing a continuous aggregate that has compression enabled, the system can perform "direct compression." This builds an `ORDER BY` clause in the materialization query that matches the compression `segmentby` and `orderby` columns, allowing the data to be compressed as it is inserted.

Sources: [tsl/src/continuous_aggs/materialize.c:394-442](), [tsl/src/continuous_aggs/options.c:85-137]()

## Watermark Tracking

The materialization watermark represents the point in time up to which the continuous aggregate is consistent. It is updated at the end of the refresh process via `update_watermark`.

Sources: [tsl/src/continuous_aggs/materialize.c:795-843](), [src/ts_catalog/continuous_aggs_watermark.c:88-105]()

## Summary of Key Entities

| Code Entity | Role |
| :--- | :--- |
| `continuous_agg_refresh` | Main entry point for the refresh process. |
| `invalidation_process_hypertable_log` | Moves raw hypertable invalidations to specific aggregates. |
| `continuous_agg_update_materialization` | Orchestrates the SQL execution for data refresh. |
| `invalidation_threshold_set_or_get` | Manages the moving boundary for invalidation tracking. |
| `ts_cagg_watermark_update` | Updates the catalog with the latest materialized time. |

Sources: [tsl/src/continuous_aggs/refresh.c:570-580](), [tsl/src/continuous_aggs/invalidation.c:690-710](), [tsl/src/continuous_aggs/materialize.c:136-150](), [tsl/src/continuous_aggs/invalidation_threshold.c:170-173](), [src/ts_catalog/continuous_aggs_watermark.c:88-90]()

---

# Page: Real-time Aggregation Mode

# Real-time Aggregation Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ts_catalog/continuous_agg.c](src/ts_catalog/continuous_agg.c)
- [src/ts_catalog/continuous_agg.h](src/ts_catalog/continuous_agg.h)
- [src/ts_catalog/continuous_aggs_watermark.c](src/ts_catalog/continuous_aggs_watermark.c)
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
- [tsl/test/expected/cagg_bgw-15.out](tsl/test/expected/cagg_bgw-15.out)
- [tsl/test/expected/cagg_bgw-16.out](tsl/test/expected/cagg_bgw-16.out)
- [tsl/test/expected/cagg_bgw-17.out](tsl/test/expected/cagg_bgw-17.out)
- [tsl/test/expected/cagg_bgw-18.out](tsl/test/expected/cagg_bgw-18.out)
- [tsl/test/expected/cagg_multi.out](tsl/test/expected/cagg_multi.out)
- [tsl/test/expected/cagg_policy_concurrent.out](tsl/test/expected/cagg_policy_concurrent.out)
- [tsl/test/expected/cagg_policy_incremental.out](tsl/test/expected/cagg_policy_incremental.out)
- [tsl/test/isolation/expected/cagg_concurrent_policy_register.out](tsl/test/isolation/expected/cagg_concurrent_policy_register.out)
- [tsl/test/isolation/expected/cagg_incremental_concurrent.out](tsl/test/isolation/expected/cagg_incremental_concurrent.out)
- [tsl/test/isolation/specs/CMakeLists.txt](tsl/test/isolation/specs/CMakeLists.txt)
- [tsl/test/isolation/specs/cagg_concurrent_policy_register.spec](tsl/test/isolation/specs/cagg_concurrent_policy_register.spec)
- [tsl/test/isolation/specs/cagg_incremental_concurrent.spec](tsl/test/isolation/specs/cagg_incremental_concurrent.spec)
- [tsl/test/sql/cagg_bgw.sql.in](tsl/test/sql/cagg_bgw.sql.in)
- [tsl/test/sql/cagg_multi.sql](tsl/test/sql/cagg_multi.sql)
- [tsl/test/sql/cagg_policy_concurrent.sql](tsl/test/sql/cagg_policy_concurrent.sql)
- [tsl/test/sql/cagg_policy_incremental.sql](tsl/test/sql/cagg_policy_incremental.sql)

</details>



## Purpose and Scope

This document explains the real-time aggregation mode for continuous aggregates, which combines pre-computed materialized data with fresh data from the source hypertable to provide up-to-date query results without waiting for a refresh. This feature allows continuous aggregates to serve queries that include the most recent data, even if that data has not yet been materialized.

For information about creating continuous aggregates, see [Creating and Configuring Continuous Aggregates](#4.1). For details on the refresh mechanism, see [Refresh Mechanism and Invalidation System](#4.2).

## Overview

Continuous aggregates in TimescaleDB can operate in two modes:

| Mode | Description | User View Query |
|------|-------------|-----------------|
| **Materialized-only** | Returns only pre-computed data from the materialization hypertable | `SELECT finalize(agg) FROM materialization_table` |
| **Real-time** (default since 1.7) | Combines materialized data with fresh aggregates from raw hypertable | `SELECT * FROM (materialized UNION ALL fresh) q` |

The mode is controlled by the `materialized_only` flag in the `_timescaledb_catalog.continuous_agg` table [tsl/src/continuous_aggs/create.c:171-172](). When `materialized_only = false`, queries automatically access both materialized and fresh data.

**Sources:** [tsl/src/continuous_aggs/create.c:122-178](), [tsl/src/continuous_aggs/options.c:30-78]()

## Architecture

### View Hierarchy

```mermaid
graph TB
    subgraph "User-Facing Layer"
        UserView["User View<br/>(e.g., my_cagg)"]
    end
    
    subgraph "Internal Views"
        DirectView["Direct View<br/>_direct_view_N<br/>(Original query definition)"]
        PartialView["Partial View<br/>_partial_view_N<br/>(Partialize aggregates)"]
    end
    
    subgraph "Storage Layer"
        MatHT["Materialization Hypertable<br/>_materialized_hypertable_N<br/>(Stores partial aggregates)"]
        RawHT["Raw Hypertable<br/>(Source data)"]
    end
    
    subgraph "Control"
        Watermark["Invalidation Threshold / Watermark<br/>(Boundary timestamp)"]
    end
    
    UserView -->|"materialized_only=false"| UnionQuery["UNION ALL Query"]
    UserView -->|"materialized_only=true"| MatHT
    
    UnionQuery -->|"time < watermark"| MatHT
    UnionQuery -->|"time >= watermark"| RawHT
    
    PartialView --> RawHT
    DirectView -.->|"Stores original<br/>user query"| RawHT
    
    Watermark -.->|"Determines split point"| UnionQuery
```

**Sources:** [tsl/src/continuous_aggs/create.c:86-103](), [tsl/src/continuous_aggs/materialize.c:132-134](), [tsl/src/continuous_aggs/invalidation_threshold.c:33-69]()

### The UNION ALL Query Structure

In real-time mode, the user view is defined as a UNION ALL query that combines two parts:

```mermaid
graph LR
    subgraph "User View Query in Real-time Mode"
        Q1["SELECT finalize(agg_col)<br/>FROM materialization_table<br/>WHERE time_col < watermark<br/>GROUP BY ..."]
        
        Q2["SELECT agg_func(data_col)<br/>FROM raw_hypertable<br/>WHERE time_col >= watermark<br/>GROUP BY ..."]
        
        Union["UNION ALL"]
        
        Q1 --> Union
        Q2 --> Union
    end
```

This structure ensures:
- **No data gaps**: The watermark acts as a clean boundary.
- **No duplicates**: Materialized and fresh ranges are mutually exclusive based on the watermark [tsl/src/continuous_aggs/invalidation_threshold.c:45-48]().
- **Efficiency**: Materialized data is pre-computed; only fresh data requires aggregation.

**Sources:** [tsl/src/continuous_aggs/invalidation_threshold.c:33-69](), [tsl/src/continuous_aggs/create.c:122-178]()

## Implementation Details

### Creating a Continuous Aggregate with Real-time Mode

When creating a continuous aggregate, the `materialized_only` parameter controls the mode. The creation process in `cagg_create()` follows these steps:

1. **Create materialization hypertable**: Stores pre-computed aggregates as partial aggregate states [tsl/src/continuous_aggs/create.c:95-96]().
2. **Create partial view**: Queries raw hypertable with partialize() functions.
3. **Create direct view**: Stores original user query for reference [tsl/src/continuous_aggs/create.c:89-90]().
4. **Create user view**: Either simple (materialized-only) or UNION ALL (real-time).

**Sources:** [tsl/src/continuous_aggs/create.c:86-103](), [tsl/src/continuous_aggs/create.c:122-178]()

### The Invalidation Threshold as Boundary

The invalidation threshold (or watermark) serves as the split point between:
- **Materialized region** (time < watermark): Data that has been refreshed and is up-to-date [tsl/src/continuous_aggs/invalidation_threshold.c:45-48]().
- **Real-time region** (time >= watermark): Fresh data computed on-the-fly.

The threshold advances during refresh operations and is stored in the `CONTINUOUS_AGGS_INVALIDATION_THRESHOLD` catalog table [tsl/src/continuous_aggs/invalidation_threshold.c:187-190]().

**Sources:** [tsl/src/continuous_aggs/invalidation_threshold.c:33-69](), [tsl/src/continuous_aggs/invalidation_threshold.c:170-173]()

### Switching Between Modes

The function `continuous_agg_update_options()` handles toggling between real-time and materialized-only modes [tsl/src/continuous_aggs/options.c:170-198]().

```mermaid
graph TB
    Start["continuous_agg_update_options"]
    
    GetCagg["Load ContinuousAgg metadata"]
    GetMatHT["Pin Materialization Hypertable Cache"]
    
    Decision{"materialized_only changed?"}
    
    FlipView["cagg_flip_realtime_view_definition()<br/>Rebuilds View SQL"]
    UpdateCatalog["cagg_update_materialized_only()<br/>Updates catalog flag"]
    
    Start --> GetCagg
    GetCagg --> GetMatHT
    GetMatHT --> Decision
    Decision -->|"Yes"| FlipView
    FlipView --> UpdateCatalog
```

**Sources:** [tsl/src/continuous_aggs/options.c:177-198](), [tsl/src/continuous_aggs/options.c:35-78]()

### Key Data Structures and Functions

| Entity | Role | Location |
|---------------|---------|-------------|
| `CONTINUOUS_AGG` | Catalog table for CAGG metadata | [src/ts_catalog/continuous_agg.c:57]() |
| `CONTINUOUS_AGGS_INVALIDATION_THRESHOLD` | Catalog table for watermark tracking | [tsl/src/continuous_aggs/invalidation_threshold.c:187]() |
| `invalidation_threshold_set_or_get` | Updates or retrieves the watermark boundary | [tsl/src/continuous_aggs/invalidation_threshold.c:170-173]() |
| `cagg_update_materialized_only` | Updates the `materialized_only` flag in the catalog | [tsl/src/continuous_aggs/options.c:35-36]() |

**Sources:** [src/ts_catalog/continuous_agg.c:55-64](), [tsl/src/continuous_aggs/invalidation_threshold.c:170-198]()

## Query Execution Flow

### Querying a Real-time Continuous Aggregate

The sequence of events when a user queries a real-time CAGG:

1. **Planner Expansion**: The PostgreSQL planner expands the user view.
2. **Watermark Lookup**: The query retrieves the current `watermark` from `_timescaledb_catalog.continuous_aggs_invalidation_threshold` [tsl/src/continuous_aggs/invalidation_threshold.c:103-112]().
3. **Branching**:
    - **Materialized Branch**: Scans the materialization hypertable for records where `time < watermark`.
    - **Fresh Branch**: Scans the raw hypertable for records where `time >= watermark`.
4. **Union**: Results are combined via `UNION ALL`.

**Sources:** [tsl/src/continuous_aggs/invalidation_threshold.c:33-69](), [tsl/src/continuous_aggs/create.c:573-590]()

## Interaction with Refresh Operations

Real-time mode and refresh operations are tightly coupled through the watermark. When a refresh occurs via `continuous_agg_refresh_internal()` [tsl/src/continuous_aggs/refresh.h:16-21]():

1. **Threshold Update**: The system computes a new invalidation threshold based on the refresh window [tsl/src/continuous_aggs/invalidation_threshold.c:117-118]().
2. **Materialization**: Data is moved from the raw hypertable to the materialization table using `continuous_agg_update_materialization()` [tsl/src/continuous_aggs/materialize.c:136-141]().
3. **Watermark Advancement**: The watermark is updated in the catalog [tsl/src/continuous_aggs/invalidation_threshold.c:139]().
4. **Visibility**: Subsequent queries see more data in the materialized branch and less in the real-time branch.

**Sources:** [tsl/src/continuous_aggs/invalidation_threshold.c:49-55](), [tsl/src/continuous_aggs/materialize.c:136-171](), [tsl/src/continuous_aggs/refresh.h:16-21]()

---

# Page: Background Worker and Policy System

# Background Worker and Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/policy_api.sql](sql/policy_api.sql)
- [src/bgw/job.c](src/bgw/job.c)
- [src/bgw/job.h](src/bgw/job.h)
- [src/bgw/job_stat.c](src/bgw/job_stat.c)
- [src/bgw/job_stat.h](src/bgw/job_stat.h)
- [src/bgw/scheduler.c](src/bgw/scheduler.c)
- [test/src/bgw/scheduler_mock.c](test/src/bgw/scheduler_mock.c)
- [tsl/src/bgw_policy/compression_api.c](tsl/src/bgw_policy/compression_api.c)
- [tsl/src/bgw_policy/compression_api.h](tsl/src/bgw_policy/compression_api.h)
- [tsl/src/bgw_policy/continuous_aggregate_api.c](tsl/src/bgw_policy/continuous_aggregate_api.c)
- [tsl/src/bgw_policy/continuous_aggregate_api.h](tsl/src/bgw_policy/continuous_aggregate_api.h)
- [tsl/src/bgw_policy/job.c](tsl/src/bgw_policy/job.c)
- [tsl/src/bgw_policy/job.h](tsl/src/bgw_policy/job.h)
- [tsl/src/bgw_policy/policies_v2.c](tsl/src/bgw_policy/policies_v2.c)
- [tsl/src/bgw_policy/policies_v2.h](tsl/src/bgw_policy/policies_v2.h)
- [tsl/src/bgw_policy/reorder_api.c](tsl/src/bgw_policy/reorder_api.c)
- [tsl/src/bgw_policy/retention_api.c](tsl/src/bgw_policy/retention_api.c)
- [tsl/src/bgw_policy/retention_api.h](tsl/src/bgw_policy/retention_api.h)
- [tsl/test/expected/bgw_db_scheduler.out](tsl/test/expected/bgw_db_scheduler.out)
- [tsl/test/expected/bgw_db_scheduler_fixed.out](tsl/test/expected/bgw_db_scheduler_fixed.out)
- [tsl/test/expected/cagg_policy.out](tsl/test/expected/cagg_policy.out)
- [tsl/test/sql/bgw_db_scheduler.sql](tsl/test/sql/bgw_db_scheduler.sql)
- [tsl/test/sql/bgw_db_scheduler_fixed.sql](tsl/test/sql/bgw_db_scheduler_fixed.sql)
- [tsl/test/sql/cagg_policy.sql](tsl/test/sql/cagg_policy.sql)

</details>



## Purpose and Scope

The Background Worker and Policy System provides automated maintenance and optimization capabilities for TimescaleDB hypertables through scheduled background jobs. This system manages periodic tasks such as compression, data retention, chunk reordering, and continuous aggregate refreshes.

This document covers the job scheduling framework, policy types, execution mechanisms, and catalog schema.

*   For details on policy types, see [Policy Types and Configuration](#5.1).
*   For details on the scheduling engine, see [Job Scheduling and Execution](#5.2).

## System Architecture

The background worker system consists of a job scheduler, policy execution framework, and catalog-based configuration storage. Jobs are registered in the catalog and executed by background worker processes at scheduled intervals.

The core of the system is the scheduler, which runs in a separate process and manages a pool of workers. It monitors the `bgw_job` catalog table to determine when a job is due for execution.

### Code Entity Relationship Diagram

This diagram maps high-level system components to their specific code identifiers and file locations.

```mermaid
graph TB
    subgraph "Scheduler Process [src/bgw/scheduler.c]"
        SCHED_MAIN["ts_bgw_scheduler_main()"]
        SCHED_PROC["ts_bgw_scheduler_process()"]
        START_WORKER["ts_bgw_start_worker()"]
    end
    
    subgraph "Catalog Storage [src/ts_catalog/catalog.h]"
        BGW_JOB["_timescaledb_catalog.bgw_job"]
        BGW_STAT["_timescaledb_internal.bgw_job_stat"]
    end
    
    subgraph "Worker Execution [src/bgw/job.c]"
        ENTRY["ts_bgw_job_entrypoint()"]
        EXEC["ts_bgw_job_execute()"]
        MARK_START["ts_bgw_job_stat_mark_start()"]
    end

    subgraph "Policy Logic [tsl/src/bgw_policy/]"
        RET_PROC["policy_retention_proc()"]
        COMP_PROC["policy_compression_proc()"]
        CAGG_PROC["policy_refresh_cagg_proc()"]
    end

    SCHED_MAIN --> SCHED_PROC
    SCHED_PROC --> START_WORKER
    START_WORKER --> ENTRY
    ENTRY --> EXEC
    EXEC --> MARK_START
    EXEC --> RET_PROC
    EXEC --> COMP_PROC
    EXEC --> CAGG_PROC
    
    SCHED_PROC -. "reads" .-> BGW_JOB
    MARK_START -. "updates" .-> BGW_STAT
```
**Sources:** [src/bgw/scheduler.c:53-54](), [src/bgw/scheduler.c:116-118](), [src/bgw/job.c:56-56](), [src/bgw/job.c:80-92](), [tsl/src/bgw_policy/continuous_aggregate_api.c:244-245]()

## Job Catalog Schema

Jobs are defined in the `_timescaledb_catalog.bgw_job` table with execution statistics tracked in `_timescaledb_internal.bgw_job_stat`.

### Job Definition (`BgwJob`)
The `BgwJob` struct and the corresponding catalog table define how a job should behave.

| Column/Field | Type | Description |
|:---|:---|:---|
| `id` | `int32` | Unique job identifier [src/bgw/job.h:50]() |
| `schedule_interval` | `Interval` | Frequency of execution [src/bgw/job.c:235-239]() |
| `max_runtime` | `Interval` | Max time a job is allowed to run [src/bgw/job.c:241-245]() |
| `proc_name` | `Name` | The stored procedure to execute (e.g., `policy_compression`) |
| `config` | `Jsonb` | Opaque configuration blob passed to the policy [src/bgw/job.c:115-132]() |
| `fixed_schedule` | `bool` | If true, aligns next start to bucket boundaries [src/bgw/job_stat.c:192-192]() |

### Job Statistics (`BgwJobStat`)
Execution history is tracked to handle retries and scheduling.

| Column/Field | Type | Description |
|:---|:---|:---|
| `last_start` | `TimestampTz` | Start of the most recent run [src/bgw/job_stat.c:142-142]() |
| `last_finish` | `TimestampTz` | Completion of the most recent run [src/bgw/job_stat.c:143-143]() |
| `next_start` | `TimestampTz` | When the scheduler will next pick up this job [src/bgw/job_stat.c:144-144]() |
| `total_runs` | `int64` | Cumulative run count [src/bgw/job_stat.c:146-146]() |

**Sources:** [src/bgw/job.h:48-52](), [src/bgw/job.c:227-245](), [src/bgw/job_stat.c:142-146]()

## Policy Types and Configuration

Policies are higher-level abstractions built on top of the Background Worker system. They provide the logic for specific maintenance tasks.

*   **Retention Policy**: Uses `policy_retention_proc` to drop chunks older than a threshold [tsl/src/bgw_policy/job.c:65-77]().
*   **Compression Policy**: Uses `policy_compression_proc` or `policy_recompression_proc` to move data to columnar storage [tsl/src/bgw_policy/compression_api.c:91-105]().
*   **Continuous Aggregate Policy**: Uses `policy_refresh_cagg_proc` to incrementally update materialized views [tsl/src/bgw_policy/continuous_aggregate_api.c:244-257]().
*   **Reorder Policy**: Uses `policy_reorder_proc` to re-sort data on disk based on a specific index [tsl/src/bgw_policy/reorder_api.c:118-132]().

For detailed configuration parameters for each type, see [Policy Types and Configuration](#5.1).

## Job Scheduling and Execution

The scheduler (`ts_bgw_scheduler_main`) operates in a loop, waking up when jobs are due or when it receives a signal.

### Execution Flow
1.  **Selection**: The scheduler scans `bgw_job` and `bgw_job_stat` to find jobs where `next_start` has passed.
2.  **Launching**: It calls `ts_bgw_start_worker`, which uses PostgreSQL's `RegisterDynamicBackgroundWorker` [src/bgw/scheduler.c:136-137]().
3.  **Entrypoint**: The worker starts at `ts_bgw_job_entrypoint`, which prepares the environment and calls `ts_bgw_job_execute` [src/bgw/job.c:56-56]().
4.  **Policy Call**: `ts_bgw_job_execute` looks up the procedure defined in the job and executes it [src/bgw/job.h:91-91]().
5.  **Completion**: Upon finishing, `ts_bgw_job_stat_mark_end` is called to record success/failure and calculate the next execution time [src/bgw/scheduler.c:169-174]().

### Scheduling Logic Diagram

```mermaid
sequenceDiagram
    participant S as Scheduler [scheduler.c]
    participant C as Catalog [bgw_job]
    participant W as Worker Process [job.c]
    participant P as Policy [compression_api.c]

    S->>C: Scan for due jobs (next_start <= now)
    S->>W: ts_bgw_start_worker()
    activate W
    W->>C: ts_bgw_job_stat_mark_start()
    W->>P: Execute policy procedure
    P-->>W: Return Success/Failure
    W->>C: ts_bgw_job_stat_mark_end()
    deactivate W
    S->>C: Calculate next_start based on schedule_interval
```
**Sources:** [src/bgw/scheduler.c:116-144](), [src/bgw/job.c:80-92](), [src/bgw/job_stat.c:129-170](), [src/bgw/job_stat.c:190-230]()

For more details on retry logic and statistics tracking, see [Job Scheduling and Execution](#5.2).

---

# Page: Policy Types and Configuration

# Policy Types and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9561](.unreleased/pr_9561)
- [sql/bgw_scheduler.sql](sql/bgw_scheduler.sql)
- [sql/job_stat_history_log_retention.sql](sql/job_stat_history_log_retention.sql)
- [sql/policy_api.sql](sql/policy_api.sql)
- [sql/policy_internal.sql](sql/policy_internal.sql)
- [src/bgw/job_stat_history.c](src/bgw/job_stat_history.c)
- [tsl/src/bgw_policy/compression_api.c](tsl/src/bgw_policy/compression_api.c)
- [tsl/src/bgw_policy/compression_api.h](tsl/src/bgw_policy/compression_api.h)
- [tsl/src/bgw_policy/continuous_aggregate_api.c](tsl/src/bgw_policy/continuous_aggregate_api.c)
- [tsl/src/bgw_policy/continuous_aggregate_api.h](tsl/src/bgw_policy/continuous_aggregate_api.h)
- [tsl/src/bgw_policy/job.c](tsl/src/bgw_policy/job.c)
- [tsl/src/bgw_policy/job.h](tsl/src/bgw_policy/job.h)
- [tsl/src/bgw_policy/job_api.c](tsl/src/bgw_policy/job_api.c)
- [tsl/src/bgw_policy/policies_v2.c](tsl/src/bgw_policy/policies_v2.c)
- [tsl/src/bgw_policy/policies_v2.h](tsl/src/bgw_policy/policies_v2.h)
- [tsl/src/bgw_policy/reorder_api.c](tsl/src/bgw_policy/reorder_api.c)
- [tsl/src/bgw_policy/retention_api.c](tsl/src/bgw_policy/retention_api.c)
- [tsl/src/bgw_policy/retention_api.h](tsl/src/bgw_policy/retention_api.h)
- [tsl/test/expected/bgw_custom.out](tsl/test/expected/bgw_custom.out)
- [tsl/test/expected/bgw_job_stat_history.out](tsl/test/expected/bgw_job_stat_history.out)
- [tsl/test/expected/bgw_job_stat_history_errors.out](tsl/test/expected/bgw_job_stat_history_errors.out)
- [tsl/test/expected/bgw_job_stat_history_errors_permissions.out](tsl/test/expected/bgw_job_stat_history_errors_permissions.out)
- [tsl/test/expected/bgw_policy.out](tsl/test/expected/bgw_policy.out)
- [tsl/test/expected/bgw_reorder_drop_chunks.out](tsl/test/expected/bgw_reorder_drop_chunks.out)
- [tsl/test/expected/cagg_policy.out](tsl/test/expected/cagg_policy.out)
- [tsl/test/expected/compress_bgw_reorder_drop_chunks.out](tsl/test/expected/compress_bgw_reorder_drop_chunks.out)
- [tsl/test/expected/compression_bgw.out](tsl/test/expected/compression_bgw.out)
- [tsl/test/expected/tsl_tables.out](tsl/test/expected/tsl_tables.out)
- [tsl/test/sql/bgw_custom.sql](tsl/test/sql/bgw_custom.sql)
- [tsl/test/sql/bgw_job_stat_history.sql](tsl/test/sql/bgw_job_stat_history.sql)
- [tsl/test/sql/bgw_job_stat_history_errors.sql](tsl/test/sql/bgw_job_stat_history_errors.sql)
- [tsl/test/sql/bgw_policy.sql](tsl/test/sql/bgw_policy.sql)
- [tsl/test/sql/bgw_reorder_drop_chunks.sql](tsl/test/sql/bgw_reorder_drop_chunks.sql)
- [tsl/test/sql/cagg_policy.sql](tsl/test/sql/cagg_policy.sql)
- [tsl/test/sql/compress_bgw_reorder_drop_chunks.sql](tsl/test/sql/compress_bgw_reorder_drop_chunks.sql)
- [tsl/test/sql/compression_bgw.sql](tsl/test/sql/compression_bgw.sql)
- [tsl/test/sql/tsl_tables.sql](tsl/test/sql/tsl_tables.sql)

</details>



## Purpose and Scope

This page documents the four main types of automated maintenance policies in TimescaleDB: **compression policies**, **retention policies**, **continuous aggregate refresh policies**, and **reorder policies**. These policies are built on top of the background worker job system and provide automated data lifecycle management.

For information about the underlying background job scheduler and execution framework, see [Job Scheduling and Execution](#5.2). For details about continuous aggregate functionality independent of refresh policies, see [Continuous Aggregates](#4).

## Overview of Policy Types

TimescaleDB provides four core policy types that automate common maintenance operations:

| Policy Type | Purpose | TSL Function Prefix |
|------------|---------|---------------------|
| **Compression Policy** | Automatically compress chunks older than a specified age | `policy_compression_*` |
| **Retention Policy** | Automatically drop chunks older than a specified age | `policy_retention_*` |
| **Continuous Aggregate Refresh Policy** | Periodically refresh materialized data in continuous aggregates | `policy_refresh_cagg_*` |
| **Reorder Policy** | Reorder chunk data according to an index for improved query performance | `policy_reorder_*` |

Each policy type follows a consistent pattern with corresponding functions for adding, executing, checking configuration, and removing policies. Additionally, there is a **process hypertable invalidation policy** (`policy_process_hyper_inval_*`) that handles invalidation processing for continuous aggregates.

Sources: [src/cross_module_fn.h:41-62](), [tsl/src/init.c:79-99]()

## Policy Architecture

### Policy Integration with Background Workers

```mermaid
graph TB
    subgraph "User Interface"
        ADD_COMP["add_compression_policy()"]
        ADD_RET["add_retention_policy()"]
        ADD_CAGG["add_continuous_aggregate_policy()"]
        ADD_REORD["add_reorder_policy()"]
    end
    
    subgraph "Cross-Module Functions"
        CM_COMP_ADD["ts_cm_functions->policy_compression_add"]
        CM_RET_ADD["ts_cm_functions->policy_retention_add"]
        CM_CAGG_ADD["ts_cm_functions->policy_refresh_cagg_add"]
        CM_REORD_ADD["ts_cm_functions->policy_reorder_add"]
    end
    
    subgraph "TSL Implementation"
        TSL_COMP["tsl/src/bgw_policy/compression_api.c<br/>policy_compression_add_internal"]
        TSL_RET["tsl/src/bgw_policy/retention_api.c<br/>policy_retention_add_internal"]
        TSL_CAGG["tsl/src/bgw_policy/continuous_aggregate_api.c<br/>policy_refresh_cagg_add"]
        TSL_REORD["tsl/src/bgw_policy/reorder_api.c<br/>policy_reorder_add"]
    end
    
    subgraph "Job Catalog"
        BGW_JOB["_timescaledb_catalog.bgw_job<br/>id, proc_name, config, schedule_interval"]
        JOB_STAT["_timescaledb_internal.bgw_job_stat<br/>job_id, next_start, total_runs"]
    end
    
    subgraph "Background Worker Scheduler"
        SCHED["Background Worker Scheduler"]
        PROC_COMP["policy_compression_proc"]
        PROC_RET["policy_retention_proc"]
        PROC_CAGG["policy_refresh_cagg_proc"]
        PROC_REORD["policy_reorder_proc"]
    end
    
    ADD_COMP --> CM_COMP_ADD
    ADD_RET --> CM_RET_ADD
    ADD_CAGG --> CM_CAGG_ADD
    ADD_REORD --> CM_REORD_ADD
    
    CM_COMP_ADD --> TSL_COMP
    CM_RET_ADD --> TSL_RET
    CM_CAGG_ADD --> TSL_CAGG
    CM_REORD_ADD --> TSL_REORD
    
    TSL_COMP --> BGW_JOB
    TSL_RET --> BGW_JOB
    TSL_CAGG --> BGW_JOB
    TSL_REORD --> BGW_JOB
    
    BGW_JOB --> SCHED
    SCHED --> JOB_STAT
    
    SCHED --> PROC_COMP
    SCHED --> PROC_RET
    SCHED --> PROC_CAGG
    SCHED --> PROC_REORD
```

**Diagram: Policy lifecycle from user API to background execution**

Each policy type is implemented as a background worker job with specific configuration stored in the `config` JSONB column of `_timescaledb_catalog.bgw_job`. The background worker scheduler reads from this catalog and invokes the appropriate policy procedure (`policy_*_proc`) at scheduled intervals.

Sources: [src/cross_module_fn.h:41-62](), [tsl/src/init.c:72-99](), [sql/views.sql:91-113]()

### Policy Function Pattern

```mermaid
graph LR
    subgraph "Policy Lifecycle Functions"
        ADD["policy_X_add<br/>Creates job in catalog"]
        PROC["policy_X_proc<br/>Executes policy logic"]
        CHECK["policy_X_check<br/>Validates config"]
        REMOVE["policy_X_remove<br/>Deletes job from catalog"]
    end
    
    ADD -->|"Stores config"| BGW_JOB["_timescaledb_catalog.bgw_job"]
    BGW_JOB -->|"Scheduler invokes"| PROC
    PROC -->|"Updates stats"| STAT["_timescaledb_internal.bgw_job_stat"]
    BGW_JOB -->|"ALTER TABLE triggers"| CHECK
    REMOVE -->|"Deletes"| BGW_JOB
```

**Diagram: Standard policy function pattern (X = compression, retention, refresh_cagg, reorder)**

All policy types follow this standard pattern:
- **`policy_X_add`**: Creates a new background job entry with policy-specific configuration
- **`policy_X_proc`**: The main execution function called by the background worker scheduler
- **`policy_X_check`**: Validates policy configuration (called during job creation and updates)
- **`policy_X_remove`**: Removes the policy by deleting the corresponding job

Sources: [src/cross_module_fn.h:41-62](), [src/cross_module_fn.c:298-317]()

## Compression Policies

### Purpose and Configuration

Compression policies automatically compress chunks that are older than a specified interval. This reduces storage footprint and can improve query performance on historical data.

**Key Configuration Parameters:**
- `compress_after`: Interval specifying chunk age threshold for compression
- `hypertable_id`: ID of the hypertable to compress
- `if_not_compressed`: Whether to skip already compressed chunks
- `maxchunks_to_compress`: Maximum number of chunks to compress per job run [tsl/src/bgw_policy/compression_api.c:48-54]()

**Example Usage (from tests):**
```sql
-- Add compression policy to compress chunks older than 3 weeks
ALTER TABLE test_schedint SET (timescaledb.compress);
SELECT add_compression_policy('test_schedint', INTERVAL '3 weeks', 
                              schedule_interval => '40 seconds');
```

Sources: [tsl/test/sql/bgw_reorder_drop_chunks.sql:351-352](), [CHANGELOG.md:38]()

### Compression Policy Functions

The compression policy implementation includes:

| Function | Purpose | Location |
|----------|---------|----------|
| `policy_compression_add_internal` | Creates compression policy job [tsl/src/bgw_policy/compression_api.c:151-238]() | TSL module |
| `policy_compression_proc` / `policy_recompression_proc` | Executes compression on eligible chunks [sql/policy_internal.sql:21-23]() | TSL module |
| `policy_compression_check` | Validates configuration parameters [tsl/src/bgw_policy/compression_api.c:134-146]() | TSL module |
| `policy_compression_remove` | Removes compression policy [tsl/src/bgw_policy/compression_api.c:300-303]() | TSL module |

The policy execution function (`policy_compression_proc`) is defined in the `_timescaledb_functions` schema and is referenced by the job's `proc_name` field.

Sources: [src/cross_module_fn.h:43-46](), [tsl/src/init.c:80-83](), [CHANGELOG.md:97-99]()

### Recompression

Recompression policies handle re-compression of chunks that have been decompressed due to DML operations. The `policy_recompression_proc` function [sql/policy_internal.sql:21-23]() performs segmentwise recompression to maintain optimal compression ratios.

Sources: [CHANGELOG.md:28,104](), [src/cross_module_fn.h:45]()

## Retention Policies

### Purpose and Configuration

Retention policies automatically drop (delete) chunks older than a specified interval, implementing data retention management.

**Key Configuration Parameters:**
- `drop_after`: Interval specifying chunk age threshold for dropping
- `hypertable_id`: ID of the hypertable
- `cascade`: Whether to cascade deletion to dependent objects
- `verbose_log`: Enable detailed logging of retention operations
- `use_creation_time`: If `true`, drops chunks based on their creation time rather than the time dimension value [tsl/src/bgw_policy/retention_api.c:172-175]()

**Example Usage (from tests):**
```sql
-- Add retention policy to drop chunks older than 4 months
SELECT add_retention_policy('test_drop_chunks_table', INTERVAL '4 months');

-- Enable verbose logging
SELECT alter_job(id, config := jsonb_set(config, '{verbose_log}', 'true'))
FROM _timescaledb_catalog.bgw_job 
WHERE id = :drop_chunks_job_id;
```

Sources: [tsl/test/sql/bgw_reorder_drop_chunks.sql:220-221,324-328]()

### Retention Policy Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `policy_retention_add_internal` | Creates retention policy job [tsl/src/bgw_policy/retention_api.c:180-290]() | TSL module |
| `policy_retention_proc` | Executes chunk dropping on eligible chunks [sql/policy_internal.sql:5-7]() | TSL module |
| `policy_retention_check` | Validates configuration parameters [tsl/src/bgw_policy/retention_api.c:150-160]() | TSL module |
| `policy_retention_remove` | Removes retention policy [tsl/src/bgw_policy/retention_api.c:300-303]() | TSL module |

The retention policy supports various partition types including timestamp, timestamptz, date, and UUIDv7 columns (as of version 2.24.0).

Sources: [src/cross_module_fn.h:59-62](), [tsl/src/init.c:96-99](), [CHANGELOG.md:77]()

### Chunk Identification

```mermaid
graph TD
    POLICY["policy_retention_proc"]
    HT["Hypertable Metadata"]
    CHUNKS["_timescaledb_catalog.chunk"]
    SLICES["_timescaledb_catalog.dimension_slice"]
    
    POLICY --> HT
    HT -->|"Query chunks by hypertable_id"| CHUNKS
    CHUNKS -->|"Join on dimension_slice_id"| SLICES
    SLICES -->|"Filter: range_end < now() - drop_after<br/>OR creation_time < now() - drop_created_before"| ELIGIBLE["Eligible Chunks"]
    ELIGIBLE -->|"DROP TABLE"| DROP["Execute chunk drop"]
```

**Diagram: Retention policy chunk identification process**

The retention policy queries the catalog to identify chunks where the dimension slice's `range_end` is older than the retention threshold or `creation_time` is older than the `drop_created_before` threshold.

Sources: [sql/views.sql:156-222](), [tsl/test/sql/bgw_reorder_drop_chunks.sql:205-282]()

## Continuous Aggregate Refresh Policies

### Purpose and Configuration

Continuous aggregate refresh policies periodically materialize data from the source hypertable into the continuous aggregate's materialization hypertable. This keeps the aggregated data up-to-date.

**Key Configuration Parameters:**
- `start_offset`: How far back to refresh (e.g., `INTERVAL '1 month'`) [tsl/src/bgw_policy/continuous_aggregate_api.c:124-137]()
- `end_offset`: How recent data to refresh (e.g., `INTERVAL '1 hour'`) [tsl/src/bgw_policy/continuous_aggregate_api.c:140-150]()
- `schedule_interval`: How often to run the refresh
- `buckets_per_batch`: Number of time buckets to process per batch (default: 10 as of 2.25.0) [tsl/src/bgw_policy/continuous_aggregate_api.c:163-174]()
- `max_batches_per_execution`: Maximum number of batches to process per execution (default: 0, no limit) [tsl/src/bgw_policy/continuous_aggregate_api.c:177-188]()
- `refresh_newest_first`: Whether to refresh from newest data to oldest (default: true) [tsl/src/bgw_policy/continuous_aggregate_api.c:191-202]()
- `compress_after_refresh`: Whether to compress chunks after refresh (default: false) [tsl/src/bgw_policy/continuous_aggregate_api.c:205-216]()

**Example Usage:**
```sql
-- Refresh last month of data, excluding last hour
SELECT add_continuous_aggregate_policy('my_cagg',
    start_offset => INTERVAL '1 month',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour');
```

Sources: [CHANGELOG.md:39,248-251](), [tsl/src/continuous_aggs/create.c:1-850]()

### Refresh Policy Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `policy_refresh_cagg_add` | Creates continuous aggregate refresh policy [tsl/src/bgw_policy/continuous_aggregate_api.c:270-380]() | TSL module |
| `policy_refresh_cagg_proc` | Executes refresh on specified time range [sql/policy_internal.sql:29-31]() | TSL module |
| `policy_refresh_cagg_check` | Validates configuration parameters [tsl/src/bgw_policy/continuous_aggregate_api.c:260-266]() | TSL module |
| `policy_refresh_cagg_remove` | Removes refresh policy [tsl/src/bgw_policy/continuous_aggregate_api.c:382-385]() | TSL module |

Sources: [src/cross_module_fn.h:47-50](), [tsl/src/init.c:84-87]()

### Invalidation Processing

```mermaid
graph TB
    INSERT["INSERT/UPDATE/DELETE<br/>on source hypertable"]
    INV_LOG["Hypertable Invalidation Log"]
    REFRESH_POLICY["policy_refresh_cagg_proc"]
    CAGG_INV["CAGG Invalidation Log"]
    REFRESH["Refresh materialization"]
    
    subgraph "Optional: Process Invalidation Policy"
        PROC_INV["policy_process_hyper_inval_proc<br/>Batch process invalidations"]
    end
    
    INSERT -->|"Writes invalidation"| INV_LOG
    INV_LOG -->|"Option 1: Direct"| REFRESH_POLICY
    INV_LOG -->|"Option 2: Batch"| PROC_INV
    PROC_INV --> CAGG_INV
    CAGG_INV --> REFRESH_POLICY
    REFRESH_POLICY --> REFRESH
```

**Diagram: Continuous aggregate invalidation and refresh flow**

Continuous aggregate refresh policies work in conjunction with the invalidation system. When data is modified in the source hypertable, invalidation entries are created. The refresh policy processes these invalidations to update the materialized view.

Sources: [CHANGELOG.md:419-421](), [tsl/src/init.c:88-91]()

### Concurrent Refresh Policies

As of version 2.21.0, multiple refresh policies can run concurrently on the same continuous aggregate if they refresh non-overlapping time ranges. However, hierarchical continuous aggregates do not support concurrent refresh policies due to potential deadlock issues.

Sources: [CHANGELOG.md:239-252,392]()

## Reorder Policies

### Purpose and Configuration

Reorder policies automatically cluster chunks according to a specified index order. This can significantly improve query performance for queries that benefit from data being physically ordered on disk.

**Key Configuration Parameters:**
- `hypertable_id`: ID of the hypertable
- `index_name`: Name of the index to reorder by [tsl/src/bgw_policy/reorder_api.c:56-73]()

**Example Usage (from tests):**
```sql
-- Add reorder policy to cluster by time index
SELECT add_reorder_policy('test_reorder_table', 
                          'test_reorder_table_time_idx');
```

Sources: [tsl/test/sql/bgw_reorder_drop_chunks.sql:86]()

### Reorder Policy Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `policy_reorder_add` | Creates reorder policy job [tsl/src/bgw_policy/reorder_api.c:134-240]() | TSL module |
| `policy_reorder_proc` | Executes CLUSTER operation on chunks [sql/policy_internal.sql:13-15]() | TSL module |
| `policy_reorder_check` | Validates configuration parameters [tsl/src/bgw_policy/reorder_api.c:103-114]() | TSL module |
| `policy_reorder_remove` | Removes reorder policy [tsl/src/bgw_policy/reorder_api.c:242-245]() | TSL module |

Sources: [src/cross_module_fn.h:55-58](), [tsl/src/init.c:92-95]()

### Execution Behavior

```mermaid
graph TD
    POLICY["policy_reorder_proc"]
    GET_CHUNKS["Get unordered chunks<br/>for hypertable"]
    CHECK["Check indisclustered flag"]
    CLUSTER["CLUSTER chunk BY index"]
    NEXT["Move to next chunk"]
    
    POLICY --> GET_CHUNKS
    GET_CHUNKS --> CHECK
    CHECK -->|"Not clustered"| CLUSTER
    CHECK -->|"Already clustered"| NEXT
    CLUSTER --> NEXT
    NEXT -->|"More chunks"| CHECK
    NEXT -->|"All done"| DONE["Policy complete"]
```

**Diagram: Reorder policy execution flow**

The reorder policy processes chunks one at a time, clustering each chunk according to the specified index. It tracks which chunks have been clustered via PostgreSQL's `indisclustered` flag in `pg_index`. The `get_chunk_id_to_reorder` function [tsl/src/bgw_policy/job.c:110-131]() identifies eligible chunks, skipping the most recent ones.

Sources: [tsl/test/sql/bgw_reorder_drop_chunks.sql:95-149](), [tsl/src/bgw_policy/job.c:110-131]()

## Policy Configuration Parameters

### Common Job Configuration

All policies share these common configuration parameters stored in `_timescaledb_catalog.bgw_job`:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `schedule_interval` | interval | How often the job runs | Varies by policy |
| `max_runtime` | interval | Maximum execution time before timeout | 0 (unlimited) [tsl/src/bgw_policy/job_api.c:27]() |
| `max_retries` | integer | Number of retry attempts on failure | -1 (infinite) |
| `retry_period` | interval | Wait time between retries | 5 minutes [tsl/src/bgw_policy/job_api.c:30]() |
| `scheduled` | boolean | Whether job is active | true |
| `fixed_schedule` | boolean | Whether schedule is fixed or relative | false |
| `initial_start` | timestamptz | First execution time | NULL (immediate) |
| `config` | jsonb | Policy-specific configuration | Varies |

**Example: Modifying schedule interval**
```sql
-- Change compression policy to run every 30 seconds
SELECT add_compression_policy('test_schedint', 
                              INTERVAL '3 weeks',
                              schedule_interval => '40 seconds');
```

Sources: [sql/views.sql:91-113](), [tsl/test/sql/bgw_reorder_drop_chunks.sql:223-224,340-359]()

### Policy-Specific Configuration (in `config` JSONB)

**Compression Policy:**
```json
{
  "hypertable_id": 1,
  "compress_after": "21 days",
  "if_not_compressed": true,
  "maxchunks_to_compress": 1
}
```

**Retention Policy:**
```json
{
  "hypertable_id": 1,
  "drop_after": "120 days",
  "cascade": false,
  "verbose_log": false,
  "use_creation_time": false
}
```

**Continuous Aggregate Refresh Policy:**
```json
{
  "mat_hypertable_id": 2,
  "start_offset": "1 month",
  "end_offset": "1 hour",
  "buckets_per_batch": 10,
  "max_batches_per_execution": 0,
  "refresh_newest_first": true,
  "compress_after_refresh": false
}
```

**Reorder Policy:**
```json
{
  "hypertable_id": 1,
  "index_name": "test_table_time_idx"
}
```

Sources: [tsl/test/sql/bgw_reorder_drop_chunks.sql:86-359](), [CHANGELOG.md:39]()

### Work Memory Configuration

As of version 2.25.0, background worker jobs can be configured with custom `work_mem` settings to control memory usage during execution:

```sql
-- Configure work_mem for a specific job
SELECT alter_job(job_id, config := config || '{"work_mem": "256MB"}');
```

Sources: [CHANGELOG.md:46]()

## Policy Management Functions

### Adding Policies

Each policy type has a dedicated `add_*_policy` function:

```sql
-- Compression
add_compression_policy(hypertable REGCLASS, 
                       compress_after "any",
                       if_not_exists BOOLEAN DEFAULT false,
                       schedule_interval INTERVAL DEFAULT NULL,
                       initial_start TIMESTAMPTZ DEFAULT NULL,
                       timezone TEXT DEFAULT NULL,
                       compress_created_before INTERVAL DEFAULT NULL,
                       maxchunks_to_compress INTEGER DEFAULT NULL)

-- Retention  
add_retention_policy(hypertable REGCLASS,
                     drop_after "any",
                     if_not_exists BOOLEAN DEFAULT false,
                     schedule_interval INTERVAL DEFAULT NULL,
                     initial_start TIMESTAMPTZ DEFAULT NULL,
                     timezone TEXT DEFAULT NULL,
                     drop_created_before INTERVAL DEFAULT NULL,
                     cascade BOOLEAN DEFAULT false,
                     verbose_log BOOLEAN DEFAULT false)

-- Continuous Aggregate Refresh
add_continuous_aggregate_policy(continuous_aggregate REGCLASS,
                                start_offset "any",
                                end_offset "any", 
                                schedule_interval INTERVAL,
                                if_not_exists BOOLEAN DEFAULT false,
                                initial_start TIMESTAMPTZ DEFAULT NULL,
                                timezone TEXT DEFAULT NULL,
                                buckets_per_batch INTEGER DEFAULT NULL,
                                max_batches_per_execution INTEGER DEFAULT NULL,
                                refresh_newest_first BOOLEAN DEFAULT NULL,
                                compress_after_refresh BOOLEAN DEFAULT NULL)

-- Reorder
add_reorder_policy(hypertable REGCLASS,
                   index_name NAME,
                   if_not_exists BOOLEAN DEFAULT false,
                   initial_start TIMESTAMPTZ DEFAULT NULL,
                   timezone TEXT DEFAULT NULL)
```

Sources: [tsl/test/shared/expected/extension.out:190-192,260-262]()

### Removing Policies

```sql
-- Remove specific policy by type
SELECT remove_compression_policy('my_table');
SELECT remove_retention_policy('my_table');
SELECT remove_continuous_aggregate_policy('my_cagg');
SELECT remove_reorder_policy('my_table');

-- Or remove by job_id
SELECT delete_job(job_id);
```

Sources: [tsl/test/sql/bgw_reorder_drop_chunks.sql:172]()

### Altering Policies

The `alter_job` function modifies existing policy configuration:

```sql
-- Modify schedule interval
SELECT alter_job(job_id, schedule_interval => INTERVAL '1 hour');

-- Update policy-specific config
SELECT alter_job(job_id, 
                 config := jsonb_set(config, '{verbose_log}', 'true'));

-- Pause/unpause job
SELECT alter_job(job_id, scheduled => false);  -- pause
SELECT alter_job(job_id, scheduled => true);   -- resume
```

Sources: [tsl/test/sql/bgw_reorder_drop_chunks.sql:223-224,324-328](), [src/cross_module_fn.h:71]()

## Job Catalog and Statistics

### Catalog Tables

```mermaid
erDiagram
    bgw_job ||--o{ bgw_job_stat : "tracks"
    bgw_job ||--o| hypertable : "may reference"
    bgw_job ||--o| continuous_agg : "may reference"
    
    bgw_job {
        int id PK
        text application_name
        interval schedule_interval
        interval max_runtime
        int max_retries
        interval retry_period
        name proc_schema
        name proc_name
        regrole owner
        bool scheduled
        bool fixed_schedule
        jsonb config
        timestamptz initial_start
        int hypertable_id FK
        name check_schema
        name check_name
        text timezone
    }
    
    bgw_job_stat {
        int job_id PK_FK
        timestamptz last_start
        timestamptz last_finish
        timestamptz next_start
        bool last_run_success
        bigint total_runs
        bigint total_successes
        bigint total_failures
        bigint total_crashes
    }
    
    hypertable {
        int id PK
        name schema_name
        name table_name
    }
    
    continuous_agg {
        int mat_hypertable_id PK
        int raw_hypertable_id FK
    }
```

**Diagram: Policy job catalog schema**

Policies are stored as jobs in `_timescaledb_catalog.bgw_job` with execution statistics tracked in `_timescaledb_internal.bgw_job_stat`.

Sources: [sql/views.sql:91-113]()

### Job Information Views

TimescaleDB provides informational views for monitoring policies:

**`timescaledb_information.jobs`**: Complete job configuration
```sql
SELECT * FROM timescaledb_information.jobs 
WHERE proc_name LIKE 'policy_%';
```

Columns include: `job_id`, `application_name`, `schedule_interval`, `max_runtime`, `max_retries`, `retry_period`, `proc_schema`, `proc_name`, `owner`, `scheduled`, `config`, `next_start`, `hypertable_schema`, `hypertable_name`, `timezone`.

**`timescaledb_information.job_stats`**: Job execution statistics
```sql
SELECT * FROM timescaledb_information.job_stats
WHERE job_id = :policy_job_id;
```

Columns include: `job_id`, `last_run_started_at`, `last_successful_finish`, `last_run_status`, `job_status`, `last_run_duration`, `next_start`, `total_runs`, `total_successes`, `total_failures`.

Sources: [sql/views.sql:45-88,91-113](), [tsl/test/sql/bgw_reorder_drop_chunks.sql:62,169]()

### Job Status States

| Status | Meaning |
|--------|---------|
| `Running` | Job is currently executing (detected via `pg_stat_activity`) |
| `Scheduled` | Job is enabled and will run at `next_start` |
| `Paused` | Job has `scheduled = false` and will not run |

Sources: [sql/views.sql:66-72]()

---

# Page: Job Scheduling and Execution

# Job Scheduling and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bgw/job.c](src/bgw/job.c)
- [src/bgw/job.h](src/bgw/job.h)
- [src/bgw/job_stat.c](src/bgw/job_stat.c)
- [src/bgw/job_stat.h](src/bgw/job_stat.h)
- [src/bgw/scheduler.c](src/bgw/scheduler.c)
- [src/cache_invalidate.c](src/cache_invalidate.c)
- [src/extension.c](src/extension.c)
- [src/extension.h](src/extension.h)
- [src/extension_utils.c](src/extension_utils.c)
- [src/loader/bgw_launcher.c](src/loader/bgw_launcher.c)
- [src/loader/bgw_launcher.h](src/loader/bgw_launcher.h)
- [src/loader/bgw_message_queue.c](src/loader/bgw_message_queue.c)
- [src/loader/loader.c](src/loader/loader.c)
- [src/net/CMakeLists.txt](src/net/CMakeLists.txt)
- [src/net/conn.c](src/net/conn.c)
- [src/net/conn.h](src/net/conn.h)
- [src/net/conn_plain.c](src/net/conn_plain.c)
- [src/net/conn_ssl.c](src/net/conn_ssl.c)
- [src/net/http.h](src/net/http.h)
- [src/net/http_request.c](src/net/http_request.c)
- [src/net/http_response.c](src/net/http_response.c)
- [test/expected/bgw_launcher.out](test/expected/bgw_launcher.out)
- [test/sql/bgw_launcher.sql](test/sql/bgw_launcher.sql)
- [test/sql/include/bgw_launcher_utils.sql](test/sql/include/bgw_launcher_utils.sql)
- [test/sql/include/bgw_launcher_utils_cleanup.sql](test/sql/include/bgw_launcher_utils_cleanup.sql)
- [test/src/bgw/log.c](test/src/bgw/log.c)
- [test/src/bgw/scheduler_mock.c](test/src/bgw/scheduler_mock.c)
- [test/src/net/CMakeLists.txt](test/src/net/CMakeLists.txt)
- [test/src/net/conn_mock.c](test/src/net/conn_mock.c)
- [test/src/net/test_conn.c](test/src/net/test_conn.c)
- [test/src/net/test_http.c](test/src/net/test_http.c)
- [tsl/CMakeLists.txt](tsl/CMakeLists.txt)
- [tsl/test/expected/bgw_db_scheduler.out](tsl/test/expected/bgw_db_scheduler.out)
- [tsl/test/expected/bgw_db_scheduler_fixed.out](tsl/test/expected/bgw_db_scheduler_fixed.out)
- [tsl/test/expected/bgw_scheduler_restart.out](tsl/test/expected/bgw_scheduler_restart.out)
- [tsl/test/sql/bgw_db_scheduler.sql](tsl/test/sql/bgw_db_scheduler.sql)
- [tsl/test/sql/bgw_db_scheduler_fixed.sql](tsl/test/sql/bgw_db_scheduler_fixed.sql)
- [tsl/test/sql/bgw_scheduler_restart.sql](tsl/test/sql/bgw_scheduler_restart.sql)

</details>



This document provides a detailed overview of the background job scheduling and management system in TimescaleDB. This system enables users to schedule and run periodic maintenance tasks, such as data retention policies, continuous aggregation refreshes, compression policies, and custom user-defined jobs. For information about specific policies built on this system, see [Job Scheduling and Execution](#5.2).

## Overview

TimescaleDB's job scheduling system is built on PostgreSQL's background worker infrastructure. It provides a framework for scheduling, managing, and executing jobs at specified intervals. The system includes:

- A job scheduler that determines when to run jobs
- Job execution workers that run the actual code
- Job statistics tracking to monitor executions
- APIs for creating, modifying, and running jobs

## Job Lifecycle

```mermaid
stateDiagram-v2
    [*] --> SCHEDULED: "add_job()"
    SCHEDULED --> STARTED: "Time to run"
    STARTED --> TERMINATING: "Timeout/Cancel"
    STARTED --> SCHEDULED: "Job completed"
    TERMINATING --> SCHEDULED: "Worker stopped"
    SCHEDULED --> DISABLED: "max_retries exceeded"
    SCHEDULED --> DISABLED: "delete_job()"
    DISABLED --> [*]
```

Sources: [src/bgw/scheduler.c:68-92]()

## Job Configuration and Properties

Jobs in TimescaleDB are defined by the following key properties:

| Property | Description |
|----------|-------------|
| id | Unique identifier for the job |
| application_name | Name displayed in PostgreSQL process list |
| schedule_interval | How frequently the job should run |
| max_runtime | Maximum allowed runtime before force termination |
| max_retries | Maximum number of retry attempts (-1 for unlimited) |
| retry_period | Time to wait between retries |
| proc_schema/proc_name | Schema and name of the function or procedure to execute |
| check_schema/check_name | Schema and name of the config validation function |
| owner | Role that owns the job |
| scheduled | Boolean indicating if the job is actively scheduled |
| fixed_schedule | Whether job maintains fixed time slots regardless of execution time |
| config | JSONB configuration data passed to the job function |
| initial_start | When the job should first run |
| timezone | Timezone for fixed_schedule calculations |
| hypertable_id | Optional ID of associated hypertable (for policies) |

Jobs are stored in the `_timescaledb_catalog.bgw_job` table and their statistics in the `_timescaledb_internal.bgw_job_stat` table. Historical job execution data is stored in `_timescaledb_internal.bgw_job_stat_history`.

Sources: [src/bgw/job.h:49-53](), [src/bgw/job.c:185-383]()

## Scheduler Architecture

The TimescaleDB job scheduler is responsible for determining when jobs should run and managing their execution lifecycle.

```mermaid
flowchart TD
    subgraph "PostgreSQL"
        PG["Background Worker Framework"]
    end
    
    subgraph "TimescaleDB Loader"
        Launcher["ts_bgw_cluster_launcher_main"]
        MsgQueue["BgwMessageQueue"]
    end
    
    subgraph "Scheduler"
        SchedProc["ts_bgw_scheduler_main"]
        JobList["scheduled_jobs List"]
        NextWakeup["earliest_wakeup_to_start_next_job"]
        TimeoutCheck["earliest_job_timeout"]
    end
    
    subgraph "Job Workers"
        Worker1["ts_bgw_job_entrypoint 1"]
        Worker2["ts_bgw_job_entrypoint 2"]
        WorkerN["ts_bgw_job_entrypoint N..."]
    end
    
    subgraph "Storage"
        JobTable["_timescaledb_catalog.bgw_job"]
        StatTable["_timescaledb_internal.bgw_job_stat"]
        StatHistory["_timescaledb_internal.bgw_job_stat_history"]
    end
    
    PG --> Launcher
    Launcher --> SchedProc
    Launcher --> MsgQueue
    MsgQueue --> SchedProc
    
    SchedProc --> JobList
    JobList --> NextWakeup
    JobList --> TimeoutCheck
    NextWakeup --> SchedProc
    TimeoutCheck --> SchedProc
    
    SchedProc -- "Registers Dynamic BGW" --> Worker1
    SchedProc -- "Registers Dynamic BGW" --> Worker2
    SchedProc -- "Registers Dynamic BGW" --> WorkerN
    
    JobTable --> JobList
    StatTable --> NextWakeup
    Worker1 --> StatTable
    Worker2 --> StatTable
    WorkerN --> StatTable
    StatTable --> StatHistory
```

The `ts_bgw_cluster_launcher_main` is the main background worker launcher for the entire PostgreSQL cluster. It is responsible for starting and managing per-database schedulers (`ts_bgw_scheduler_main`). The launcher communicates with the schedulers via a shared memory message queue (`BgwMessageQueue`). Each database that has TimescaleDB installed will have its own `ts_bgw_scheduler_main` process.

The `ts_bgw_scheduler_main` process is responsible for:
1. Loading job definitions from `_timescaledb_catalog.bgw_job`.
2. Determining the next execution time for each job.
3. Launching individual job workers (`ts_bgw_job_entrypoint`) as dynamic background workers.
4. Monitoring the status of running job workers.
5. Handling job timeouts and failures.
6. Updating job statistics in `_timescaledb_internal.bgw_job_stat`.

Sources: [src/bgw/scheduler.c:53-54](), [src/bgw/scheduler.c:597-631](), [src/bgw/job.c:80-91](), [src/loader/bgw_launcher.c:116-117](), [src/loader/bgw_launcher.c:120-126]()

## Job Scheduling Logic

The scheduler uses the following logic to determine when to run jobs:

1. Loads jobs from the database on startup or when jobs are modified. The `jobs_list_needs_update` flag, set by `ts_bgw_job_cache_invalidate_callback` [src/cache_invalidate.c:100](), triggers a reload of the job list.
2. For each job, determines the next start time:
   - For fixed schedules (`job->fd.fixed_schedule == true`), uses time buckets aligned with `job->fd.initial_start`. This is calculated by `ts_get_next_scheduled_execution_slot` [src/bgw/job_stat.c:190-276]().
   - For drifting schedules, adds `job->fd.schedule_interval` to the last finish time.
3. Sorts jobs by next_start time.
4. Wakes up at the earliest next_start time to run jobs.
5. Also wakes up early if a job timeout is approaching.

```mermaid
flowchart TD
    A["ts_bgw_scheduler_main()"] --> B["Load Jobs via ts_update_scheduled_jobs_list()"]
    B --> C["Scheduler Loop (ts_bgw_scheduler_process)"]
    C --> D["Calculate Next Wakeup Time (ts_timer_wait)"]
    D --> E["start_scheduled_jobs()"]
    E --> F["ts_timer_wait() Until Next Wakeup"]
    F --> G["check_for_stopped_and_timed_out_jobs()"]
    G --> H{"jobs_list_needs_update?"}
    H -->|"Yes"| I["Update Jobs List"]
    H -->|"No"| C
    I --> C
    
    subgraph "Start Job Process"
        E1["start_scheduled_jobs()"] --> E2{"Job Ready to Run?"}
        E2 -->|"No"| E4["Skip"]
        E2 -->|"Yes"| E3["scheduled_bgw_job_transition_state_to(JOB_STATE_STARTED)"]
        E3 --> E5["ts_bgw_job_start()"]
        E5 --> E6["WaitForBackgroundWorkerStartup()"]
    end
```

The scheduler maintains a list of all scheduled jobs and their states in `scheduled_jobs` [src/bgw/scheduler.c:62](). When a job is ready to run, the scheduler transitions it to the `JOB_STATE_STARTED` state [src/bgw/scheduler.c:85-86](), launches a background worker to execute it using `ts_bgw_job_start` [src/bgw/job.c:80-91](), and monitors its progress. If a job exceeds its maximum runtime, the scheduler will terminate it by sending a signal to the worker process [src/bgw/scheduler.c:747-754]().

Sources: [src/bgw/scheduler.c:597-631](), [src/bgw/job_stat.c:187-276](), [src/bgw/scheduler.c:783-968](), [src/bgw/scheduler.c:62](), [src/bgw/scheduler.c:85-86](), [src/bgw/job.c:80-91](), [src/bgw/scheduler.c:747-754](), [src/cache_invalidate.c:100]()

## Job Execution Flow

When a job runs, it follows this execution flow:

```mermaid
flowchart TD
    A["ts_bgw_job_entrypoint()"] --> B["Initialize Worker (e.g., connection, signal handlers)"]
    B --> C["ts_bgw_job_execute()"]
    C --> D{"Job Type?"}
    D -->|"Telemetry (ts_is_telemetry_job)"| E["ts_telemetry_main_wrapper()"]
    D -->|"Custom (ts_bgw_job_get_funcid)"| F["Execute Function/Procedure"]
    F --> G{"Function or Procedure (get_func_prokind)?"}
    G -->|"Function (PROKIND_FUNCTION)"| H["job_execute_function(FuncExpr)"]
    G -->|"Procedure (PROKIND_PROCEDURE)"| I["job_execute_procedure(CallStmt)"]
    
    E --> J{"Success?"}
    H --> J
    I --> J
    
    J -->|"Yes"| K["ts_bgw_job_stat_mark_end(JOB_SUCCESS)"]
    J -->|"No"| L["ts_bgw_job_stat_mark_end(JOB_FAILURE_IN_EXECUTION)"]
    
    K --> M["Calculate Next Start Time (ts_get_next_scheduled_execution_slot)"]
    L --> N["Apply Retry Policy (calculate_next_start_on_failure)"]
    
    M --> O["Update Job Statistics (ts_bgw_job_stat_update)"]
    N --> P{"Max Retries Exceeded?"}
    
    P -->|"No"| O
    P -->|"Yes"| Q["Unschedule Job (ts_bgw_job_update_by_id)"]
    
    O --> R["Record in bgw_job_stat_history"]
    Q --> R
```

The `ts_bgw_job_entrypoint` function [src/bgw/job.c:1014-1043]() is the main entry point for a job worker. It initializes the PostgreSQL connection, sets up signal handlers, and then calls `ts_bgw_job_execute` [src/bgw/job.c:1136-1398]() to run the actual job logic.

The `ts_bgw_job_execute` function determines the job type. If it's a telemetry job (checked by `ts_is_telemetry_job` [src/bgw/job.h:104]()), it calls `ts_telemetry_main_wrapper()`. Otherwise, it constructs a `FuncExpr` or `CallStmt` based on the job's `proc_schema` and `proc_name` and executes it using `job_execute_function` [src/bgw/job.c:95-106]() or `job_execute_procedure` [src/bgw/job.c:1100-1138]().

After execution, `ts_bgw_job_stat_mark_end` [src/bgw/job_stat.c:471-533]() records the job's result (success or failure) and updates statistics. The next start time is calculated, potentially applying retry logic if the job failed.

Sources: [src/bgw/job.c:1014-1043](), [src/bgw/job.c:1136-1398](), [src/bgw/job_stat.c:471-533](), [src/bgw/job.h:104](), [src/bgw/job.c:95-106](), [src/bgw/job.c:1100-1138](), [src/bgw/job_stat.c:190-276]()

## Retry and Backoff Strategy

When a job fails, TimescaleDB implements a sophisticated backoff strategy:

1.  **For failures during execution**:
    *   Uses an exponential backoff based on consecutive failures.
    *   Calculates as: `retry_period * min(consecutive_failures, MAX_FAILURES_MULTIPLIER)` [src/bgw/job_stat.c:333-469](). `MAX_FAILURES_MULTIPLIER` is defined as 20 [src/bgw/job_stat.c:25]().
    *   Applies a maximum cap of `schedule_interval * MAX_INTERVALS_BACKOFF` [src/bgw/job_stat.c:333-469](). `MAX_INTERVALS_BACKOFF` is defined as 5 [src/bgw/job_stat.c:24]().
    *   Adds random jitter (±12.5%) to prevent thundering herds.

2.  **For failures to start** (e.g., out of background workers):
    *   Uses exponential backoff with a base of 2 seconds.
    *   The formula is: `2s + random(0, 2^consecutive_failed_launches - 1)` [src/bgw/scheduler.c:377-405]().
    *   Maximum wait is capped at 1 minute.

3.  **For crashes**:
    *   Similar to execution failures, but enforces a minimum wait of 5 minutes (`MIN_WAIT_AFTER_CRASH_MS`) [src/bgw/job_stat.c:26]().
    *   Tracks consecutive crashes to apply progressively longer delays.

```mermaid
flowchart TD
    A["Job Failure"] --> B{"Failure Type?"}
    
    B -->|"Execution Failure"| C["calculate_next_start_on_failure()"]
    B -->|"Launch Failure"| D["on_failure_to_start_job()"]
    B -->|"Crash"| E["calculate_next_start_on_crash()"]
    
    C --> F["retry_period * min(consecutive_failures, 20)"]
    F --> G["Cap at schedule_interval * 5"]
    G --> H["Add random jitter (±12.5%)"]
    
    D --> I["2s + random(0, 2^consecutive_failed_launches - 1)"]
    I --> J["Cap at 1 minute"]
    
    E --> K["calculate_next_start_on_failure()"]
    K --> L["Enforce minimum 5-minute wait (MIN_WAIT_AFTER_CRASH_MS)"]
    
    H --> M["Return next_start time"]
    J --> M
    L --> M
```

For fixed schedules, the system ensures that the calculated next start time doesn't exceed the next scheduled slot based on the initial start time, maintaining the intended schedule cadence even after failures.

Sources: [src/bgw/job_stat.c:333-469](), [src/bgw/job_stat.c:24-26](), [src/bgw/scheduler.c:377-405]()

## Job Configuration Validation

Jobs can specify a configuration validation function that runs whenever a job is created or modified. This ensures that the job's configuration is valid before it's saved:

```mermaid
flowchart TD
    A["add_job() or alter_job()"] --> B{"check_config Specified?"}
    B -->|"No"| D["Skip Validation"]
    B -->|"Yes"| C["job_config_check()"]
    C --> E["ts_bgw_job_run_config_check()"]
    E --> F{"Validation Passed?"}
    F -->|"Yes"| G["Continue Job Creation/Update"]
    F -->|"No"| H["Raise Error"]
    
    subgraph "Validation Function Requirements"
        V1["Must have signature (config jsonb)"]
        V2["Must return void"]
        V3["Must be a function (PROKIND_FUNCTION)"]
        V4["Owner must have EXECUTE permission"]
    end
```

The `job_config_check` function [src/bgw/job.c:155-195]() is called to perform the validation. It looks up the specified function by `check_schema` and `check_name` and then calls `ts_bgw_job_run_config_check` [src/bgw/job.c:114-150]() to execute it. The validation function must have the signature `(config jsonb)` and return `void`. It should raise an error if the configuration is invalid. This allows for custom validation logic specific to each job type.

Sources: [src/bgw/job.c:114-150](), [src/bgw/job.c:155-195]()

## Job Management API

TimescaleDB provides several SQL functions for managing jobs:

| Function | Description |
|----------|-------------|
| `add_job(proc, schedule_interval, ...)` | Create a new job |
| `delete_job(job_id)` | Remove a job |
| `alter_job(job_id, ...)` | Modify job parameters |
| `run_job(job_id)` | Run a job immediately |

### Add Job Example:

```sql
SELECT add_job(
  'custom_function',                -- function name
  '1 hour',                         -- schedule interval
  config => '{"param": "value"}',   -- job-specific configuration
  job_name => 'My Custom Job',      -- optional job name
  initial_start => '2023-01-01',    -- when to first run the job
  check_config => 'validate_config' -- optional config validation function
);
```

### Alter Job Example:

```sql
SELECT alter_job(
  job_id => 42,
  scheduled => false,               -- pause the job
  schedule_interval => '30 minutes', -- change interval
  config => '{"new_param": "new_value"}', -- update configuration
  if_exists => true                 -- don't error if job doesn't exist
);
```

The `add_job` function creates a new job and returns its ID. The `alter_job` function modifies an existing job and returns a record with the updated job properties. The `delete_job` function removes a job and returns void. The `run_job` function runs a job immediately and returns void.

Sources: [tsl/test/expected/bgw_db_scheduler.out:28-33]()

## Job Function Interface

A TimescaleDB job function or procedure must have this signature:

```sql
-- For functions
CREATE FUNCTION my_job(job_id INT, config JSONB) RETURNS VOID ...

-- For procedures
CREATE PROCEDURE my_job(job_id INT, config JSONB) ...
```

The `job_id` is the ID of the job and `config` is the JSONB configuration data associated with the job.

Within procedures, you can use COMMIT and ROLLBACK statements to manage transactions. This allows for more complex operations than are possible with functions.

```mermaid
flowchart TD
    A["Job Execution"] --> B{"Function or Procedure?"}
    
    B -->|"Function (PROKIND_FUNCTION)"| C["Single Transaction"]
    B -->|"Procedure (PROKIND_PROCEDURE)"| D["Multiple Transactions Possible"]
    
    C --> E["Cannot use COMMIT/ROLLBACK"]
    D --> F["Can use COMMIT/ROLLBACK"]
    
    E --> G["Simple operations"]
    F --> H["Complex multi-stage operations"]
    
    subgraph "Function Example"
        F1["CREATE FUNCTION my_job(job_id INT, config JSONB)"]
        F2["RETURNS VOID LANGUAGE SQL AS"]
        F3["$$"]
        F4["  INSERT INTO log VALUES(job_id, config, 'executed');"]
        F5["$$;"]
    end
    
    subgraph "Procedure Example"
        P1["CREATE PROCEDURE my_job(job_id INT, config JSONB)"]
        P2["LANGUAGE PLPGSQL AS"]
        P3["$$"]
        P4["BEGIN"]
        P5["  INSERT INTO log VALUES(job_id, config, 'step 1');"]
        P6["  COMMIT;"]
        P7["  INSERT INTO log VALUES(job_id, config, 'step 2');"]
        P8["  COMMIT;"]
        P9["END"]
        P10["$$;"]
    end
```

The system determines whether to call the job as a function or procedure based on its `prokind` attribute in the PostgreSQL catalog, retrieved by `get_func_prokind` [src/bgw/job.c:138](). For functions, it uses `job_execute_function` [src/bgw/job.c:95-106](), which prepares and executes a `FuncExpr`. For procedures, it uses `job_execute_procedure` [src/bgw/job.c:1100-1138](), which prepares and executes a `CallStmt`.

Sources: [src/bgw/job.c:1095-1134](), [src/bgw/job.c:138](), [src/bgw/job.c:95-106](), [src/bgw/job.c:1100-1138]()

## Job Supervision and Monitoring

The scheduler supervises running jobs and will:
- Terminate jobs that exceed their `max_runtime` [src/bgw/scheduler.c:720-765]()
- Track job success and failure statistics
- Record the last run status and execution duration
- Handle job crashes gracefully by marking them as failed
- Store job execution history for troubleshooting

You can monitor job statistics using these information views:

```sql
-- Current job definitions
SELECT * FROM timescaledb_information.jobs;

-- Current job statistics
SELECT * FROM timescaledb_information.job_stats;

-- Job execution history
SELECT * FROM timescaledb_information.job_history;

-- Failed job executions
SELECT * FROM timescaledb_information.job_errors;
```

The scheduler checks for timed-out jobs in each iteration of its main loop using the `check_for_stopped_and_timed_out_jobs()` function [src/bgw/scheduler.c:720-765](). If a job exceeds its maximum runtime, the scheduler transitions it to the `JOB_STATE_TERMINATING` state [src/bgw/scheduler.c:87-90]() and sends a termination signal to the background worker [src/bgw/scheduler.c:747-754]().

Sources: [src/bgw/scheduler.c:720-765](), [src/bgw/scheduler.c:87-90](), [src/bgw/scheduler.c:747-754]()

## Internals: Memory Management and Communication

The scheduler uses a specific memory context structure for efficient management:

```mermaid
flowchart TD
    A["TopMemoryContext"] --> B["scheduler_mctx"]
    B --> C["scratch_mctx"]
    B --> D["Job Handle Storage"]
    B --> E["scheduled_jobs List"]
    
    F["Transaction Context"] -.-> C

    subgraph "Memory Reset Per Iteration"
        C
        G["MemoryContextReset(scratch_mctx)"]
    end
    
    subgraph "Persistent Until Process Exit"
        B
        D
        E
    end
```

The `scheduler_mctx` [src/bgw/scheduler.c:64]() is a long-lived memory context used for storing persistent data like job handles and the `scheduled_jobs` list. The `scratch_mctx` [src/bgw/scheduler.c:65]() is a short-lived memory context that is reset after each iteration of the scheduler's main loop [src/bgw/scheduler.c:868](), [src/bgw/scheduler.c:908-911](). This prevents memory leaks from temporary allocations during job processing. The memory contexts are set up in `ts_bgw_scheduler_setup_mctx()` [src/bgw/scheduler.c:905-911]().

The job workers also use memory contexts to manage their memory, with a separate context for job execution. This ensures that memory is properly cleaned up even if a job fails or crashes.

Sources: [src/bgw/scheduler.c:64-65](), [src/bgw/scheduler.c:868](), [src/bgw/scheduler.c:908-911](), [src/bgw/scheduler.c:905-911]()

## Best Practices

1.  **Function vs. Procedure**: Use procedures for complex jobs that need transaction control, and functions for simpler jobs.
2.  **Appropriate Intervals**: Choose schedule intervals that balance timeliness with system load.
3.  **Error Handling**: Implement proper error handling in your job functions to avoid unnecessary retries.
4.  **Resource Consumption**: Be mindful of job resource consumption, especially for jobs running during peak hours.
5.  **Job Configuration**: Use the `config` parameter to pass job-specific parameters rather than hardcoding values.
6.  **Monitoring**: Regularly check job statistics to identify problems early.
7.  **Fixed Schedule**: Use `fixed_schedule=true` for jobs that should run at specific times regardless of execution duration.
8.  **Config Validation**: Implement a config validation function to ensure job configurations are valid before saving.
9.  **Job Names**: Use descriptive job names to make them easier to identify in monitoring views.
10. **Timezone Support**: For fixed schedules that need to respect specific timezones, use the `timezone` parameter.

Sources: [tsl/test/expected/bgw_db_scheduler.out:141-144](), [tsl/test/expected/bgw_db_scheduler_fixed.out:157-160]()

## Security Considerations

Jobs run with the permissions of their owner. The owner must:
1.  Have the `LOGIN` attribute.
2.  Have `EXECUTE` permission on the job function.
3.  Have sufficient privileges for any operations performed by the function.

Only the job owner or a superuser can modify or delete a job. The `ts_bgw_job_permission_check` function [src/bgw/job.h:88]() enforces these permissions.

Sources: [src/bgw/job.h:88]()

---

# Page: Query Planning and Optimization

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

# Page: Hypertable Expansion and Chunk Pruning

# Hypertable Expansion and Chunk Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/in-any-chunk-exclusion](.unreleased/in-any-chunk-exclusion)
- [src/hypertable_restrict_info.c](src/hypertable_restrict_info.c)
- [src/hypertable_restrict_info.h](src/hypertable_restrict_info.h)
- [src/planner/CMakeLists.txt](src/planner/CMakeLists.txt)
- [src/planner/constify_now.c](src/planner/constify_now.c)
- [src/planner/expand_hypertable.c](src/planner/expand_hypertable.c)
- [src/planner/planner.c](src/planner/planner.c)
- [src/planner/planner.h](src/planner/planner.h)
- [src/ts_catalog/chunk_column_stats.c](src/ts_catalog/chunk_column_stats.c)
- [test/expected/append-15.out](test/expected/append-15.out)
- [test/expected/append-16.out](test/expected/append-16.out)
- [test/expected/append-17.out](test/expected/append-17.out)
- [test/expected/plan_expand_hypertable-15.out](test/expected/plan_expand_hypertable-15.out)
- [test/expected/plan_expand_hypertable-16.out](test/expected/plan_expand_hypertable-16.out)
- [test/expected/plan_expand_hypertable-17.out](test/expected/plan_expand_hypertable-17.out)
- [test/expected/plan_expand_hypertable-18.out](test/expected/plan_expand_hypertable-18.out)
- [test/expected/qual_filtering.out](test/expected/qual_filtering.out)
- [test/runner_cleanup_output.sh](test/runner_cleanup_output.sh)
- [test/sql/append.sql.in](test/sql/append.sql.in)
- [test/sql/include/append_load.sql](test/sql/include/append_load.sql)
- [test/sql/include/append_query.sql](test/sql/include/append_query.sql)
- [test/sql/include/plan_expand_hypertable_load.sql](test/sql/include/plan_expand_hypertable_load.sql)
- [test/sql/include/plan_expand_hypertable_query.sql](test/sql/include/plan_expand_hypertable_query.sql)
- [test/sql/qual_filtering.sql](test/sql/qual_filtering.sql)
- [tsl/src/nodes/CMakeLists.txt](tsl/src/nodes/CMakeLists.txt)
- [tsl/src/planner.c](tsl/src/planner.c)
- [tsl/test/expected/chunk_column_stats.out](tsl/test/expected/chunk_column_stats.out)
- [tsl/test/shared/expected/constify_now-15.out](tsl/test/shared/expected/constify_now-15.out)
- [tsl/test/shared/expected/constify_now-16.out](tsl/test/shared/expected/constify_now-16.out)
- [tsl/test/shared/expected/constify_now-17.out](tsl/test/shared/expected/constify_now-17.out)
- [tsl/test/shared/expected/constify_now-18.out](tsl/test/shared/expected/constify_now-18.out)
- [tsl/test/shared/sql/constify_now.sql.in](tsl/test/shared/sql/constify_now.sql.in)
- [tsl/test/sql/chunk_column_stats.sql](tsl/test/sql/chunk_column_stats.sql)

</details>



This document describes TimescaleDB's custom query planner optimization that expands hypertables into their constituent chunks and excludes irrelevant chunks during planning. This optimization significantly reduces planning time for hypertables with many chunks by performing chunk exclusion before expanding the inheritance hierarchy, rather than after.

For information about the overall planner architecture and hook integration, see [Query Planning and Optimization](#6). For details on the custom plan nodes created after expansion, see [Custom Plan Nodes](#6.2).

## Overview and Purpose

When a query references a hypertable, PostgreSQL's standard planner would normally expand the inheritance hierarchy to include all child tables (chunks), then apply constraint exclusion afterward. For hypertables with hundreds or thousands of chunks, this approach is inefficient because it requires opening and analyzing statistics for all chunks before determining which are relevant to the query.

TimescaleDB's hypertable expansion optimization inverts this process: it analyzes query constraints first, then expands only the chunks that could potentially contain relevant data. This "early pruning" approach dramatically reduces planning overhead for queries with time-based or space-partitioning constraints.

**Sources:** [src/planner/expand_hypertable.c:7-21]()

## Key Components and Data Structures

### Planner State Management

```mermaid
graph TB
    subgraph "Query Entry"
        Query["Query (parsetree)"]
        RTEs["Range Table Entries"]
    end
    
    subgraph "Planner Cache"
        HCache["planner_hcaches<br/>(List of Cache*)"]
        BaserelCache["ts_baserel_info<br/>(BaserelInfo_hash)"]
    end
    
    subgraph "RTE Marking"
        HTEntry["Hypertable RTE"]
        Mark["ctename = TS_CTE_EXPAND"]
        InhFlag["inh = false"]
    end
    
    subgraph "Expansion Metadata"
        RestrictInfo["HypertableRestrictInfo"]
        DimSlices["Dimension Slices"]
        ChunkList["Filtered Chunk List"]
    end
    
    Query --> RTEs
    RTEs --> HTEntry
    HTEntry --> Mark
    HTEntry --> InhFlag
    
    HCache --> RestrictInfo
    BaserelCache --> RestrictInfo
    RestrictInfo --> DimSlices
    DimSlices --> ChunkList
```

**Sources:** [src/planner/planner.c:209-255](), [src/planner/planner.h:30-43]()

### BaserelInfo Cache

The `ts_baserel_info` hash table caches chunk metadata during planning to avoid repeated metadata lookups:

| Field | Type | Purpose |
|-------|------|---------|
| `reloid` | Oid | Hash key: relation OID |
| `ht` | Hypertable* | Pointer to parent hypertable (NULL for non-chunks) |
| `status` | uint32 | Hash table status field |

**Sources:** [src/planner/planner.c:69-95]()

### RTE Marking for Expansion

During query preprocessing, hypertable RTEs are marked for custom expansion by setting:
- `ctename = "ts_expand"` or `"ts_fk_expand"` (for foreign key queries)
- `inh = false` to prevent PostgreSQL's standard expansion

This marking is checked via `ts_rte_is_marked_for_expansion()`.

**Sources:** [src/planner/planner.c:161-196]()

## Query Preprocessing Phase

### Preprocessing Flow

```mermaid
graph TD
    Entry["timescaledb_planner()"]
    PushCache["planner_hcache_push()"]
    CreateBaserel["Create ts_baserel_info hash"]
    Preprocess["preprocess_query()"]
    
    subgraph "Query Tree Walk"
        WalkRTEs["Walk Range Table Entries"]
        CheckHT["Is Hypertable?"]
        MarkRTE["Mark RTE for expansion<br/>rte_mark_for_expansion()"]
        WarmCache["Warm hypertable cache"]
        CheckCompressed["Check for compressed companion"]
        ProcessFK["preprocess_fk_checks()"]
    end
    
    CallPlanner["standard_planner()"]
    PopCache["planner_hcache_pop()"]
    
    Entry --> PushCache
    PushCache --> CreateBaserel
    CreateBaserel --> Preprocess
    
    Preprocess --> WalkRTEs
    WalkRTEs --> CheckHT
    CheckHT -->|Yes| MarkRTE
    CheckHT -->|Yes| WarmCache
    CheckHT -->|Yes| CheckCompressed
    CheckHT --> ProcessFK
    
    Preprocess --> CallPlanner
    CallPlanner --> PopCache
```

**Sources:** [src/planner/planner.c:600-730](), [src/planner/planner.c:354-482]()

### Foreign Key Detection

Special handling for PostgreSQL's foreign key validation queries which use `ONLY` (preventing expansion):

| Query Type | Pattern | Detection Logic |
|------------|---------|-----------------|
| FK Delete Cascade | `DELETE FROM [ONLY] fktable WHERE $1 = fkatt` | Param presence + single RTE + OpExpr qual |
| FK Update Cascade | `UPDATE [ONLY] fktable SET ... WHERE $n = fkatt` | Param presence + single RTE + OpExpr qual |
| FK Check | `SELECT 1 FROM [ONLY] pktable WHERE ... FOR KEY SHARE` | `rellockmode = RowShareLock` + alias "x" |
| FK Initial Check | `SELECT ... FROM [ONLY] fk LEFT JOIN [ONLY] pk ...` | 3 RTEs + aliases "fk"/"pk" |

These queries are detected and marked with `TS_FK_EXPAND` to enable chunk expansion despite `ONLY`.

**Sources:** [src/planner/planner.c:495-598]()

## Hypertable Expansion Phase

### Expansion Trigger Point

Expansion occurs in the `timescaledb_set_rel_pathlist` hook when:
1. RTE is marked for expansion (`ts_rte_is_marked_for_expansion()`)
2. Relation is a hypertable (`ts_rte_is_hypertable()`)
3. `inh = false` (not already expanded)
4. Not a partitioned table

**Sources:** [src/planner/planner.c:1088-1094](), [src/planner/planner.c:1097-1185]()

### Main Expansion Logic

```mermaid
graph TB
    Entry["ts_plan_expand_hypertable_chunks()"]
    
    subgraph "Constraint Analysis"
        CollectQuals["collect_quals()"]
        ProcessTime["Process time constraints"]
        ProcessSpace["Process space constraints"]
        BuildRestrict["Build HypertableRestrictInfo"]
    end
    
    subgraph "Chunk Filtering"
        GetAllChunks["ts_chunk_get_by_hypertable_id()"]
        FilterLoop["For each chunk..."]
        CheckConstraints["Check dimension constraints"]
        ExcludeChunk["Exclude if outside bounds"]
        IncludeChunk["Include in child list"]
    end
    
    subgraph "Plan Tree Update"
        CreateAppendRel["Create AppendRelInfo"]
        ExpandArrays["expand_planner_arrays()"]
        AddAppendRel["ts_add_append_rel_infos()"]
        UpdateRTE["Set rte->inh = true"]
    end
    
    Entry --> CollectQuals
    CollectQuals --> ProcessTime
    CollectQuals --> ProcessSpace
    ProcessTime --> BuildRestrict
    ProcessSpace --> BuildRestrict
    
    BuildRestrict --> GetAllChunks
    GetAllChunks --> FilterLoop
    FilterLoop --> CheckConstraints
    CheckConstraints --> ExcludeChunk
    CheckConstraints --> IncludeChunk
    
    IncludeChunk --> CreateAppendRel
    CreateAppendRel --> ExpandArrays
    ExpandArrays --> AddAppendRel
    AddAppendRel --> UpdateRTE
```

**Sources:** [src/planner/expand_hypertable.c:1077-1357]()

### Constraint Collection

The `collect_quals()` function walks the query tree to gather constraints that can be used for chunk exclusion:

```mermaid
graph LR
    subgraph "Qual Sources"
        BaseRestrict["baserestrictinfo<br/>(WHERE clauses)"]
        JoinQuals["Join Clauses"]
        PropagatedQuals["Propagated outer join quals"]
    end
    
    subgraph "Processing"
        CollectQuals["collect_quals()"]
        ClassifyQual["Classify constraint type"]
    end
    
    subgraph "Output"
        TimeRestrict["Time dimension restrictions"]
        SpaceRestrict["Space dimension restrictions"]
        GenericRestrict["Generic restrictions"]
    end
    
    BaseRestrict --> CollectQuals
    JoinQuals --> CollectQuals
    PropagatedQuals --> CollectQuals
    
    CollectQuals --> ClassifyQual
    ClassifyQual --> TimeRestrict
    ClassifyQual --> SpaceRestrict
    ClassifyQual --> GenericRestrict
```

**Sources:** [src/planner/expand_hypertable.c:677-783]()

## Chunk Exclusion Strategies

### Time Dimension Exclusion

Time-based exclusion uses dimension slice ranges to determine chunk relevance:

| Operator | Chunk Boundary Check | Exclusion Logic |
|----------|---------------------|-----------------|
| `time < value` | Compare value to `range_start` | Exclude if `value <= range_start` |
| `time <= value` | Compare value to `range_start` | Exclude if `value < range_start` |
| `time > value` | Compare value to `range_end` | Exclude if `value >= range_end` |
| `time >= value` | Compare value to `range_end` | Exclude if `value > range_end` |
| `time = value` | Check value in range | Exclude if `value < range_start` or `value >= range_end` |

**Sources:** [src/hypertable_restrict_info.c:188-219]()

### Space Dimension Exclusion

For hash-partitioned space dimensions:
1. Extract equality constraints: `device_id = 'value'`
2. Compute hash: `ts_hash_value(value)`
3. Check against chunk's hash range
4. Support `IN` lists by computing hash for each value

**Sources:** [src/hypertable_restrict_info.c:223-242](), [src/planner/expand_hypertable.c:897-1075]()

### Chunk Column Stats Exclusion

TimescaleDB can also use min/max statistics stored in `_timescaledb_catalog.chunk_column_stats` for non-partitioning columns to exclude chunks. This is enabled by `enable_chunk_skipping()` and works similarly to time dimension exclusion, but for arbitrary columns.

**Sources:** [src/hypertable_restrict_info.c:88-99](), [tsl/test/expected/chunk_column_stats.out:72-76]()

### Time Bucket Transformation

Time bucket comparisons are transformed for more effective pruning:

```
Original: time_bucket(10, time) < 100
Transformed: time < 100 + 10

Original: time_bucket(10, time) >= 50  
Transformed: time >= 50
```

**Transformation Rules:**

```mermaid
graph TB
    subgraph "Greater Than Comparisons"
        GT1["time_bucket(width, col) > value"]
        GT2["col > value"]
        GT1 -.->|"Transform"| GT2
    end
    
    subgraph "Less Than Comparisons"
        LT1["time_bucket(width, col) < value"]
        LT2["col < value + width"]
        LT1 -.->|"Transform"| LT2
    end
    
    subgraph "Equality"
        EQ1["time_bucket(width, col) = value"]
        EQ2["col >= value AND<br/>col < value + width"]
        EQ1 -.->|"Transform"| EQ2
    end
```

This transformation allows chunk exclusion based on the underlying time column rather than the bucketed value.

**Sources:** [src/planner/expand_hypertable.c:587-673](), [src/planner/expand_hypertable.c:406-474]()

## Expression Constification

### Timestamptz + Interval Constification

PostgreSQL marks `timestamptz ± interval` operators as `STABLE` because they can depend on timezone settings. However, intervals without month components can be safely constified during planning:

```
Query: WHERE time < '2023-01-01'::timestamptz - '7 days'::interval
Constified: WHERE time < '2022-12-25'::timestamptz
```

**Safety Conditions:**
- Interval has no month component (`interval->month == 0`)
- For intervals with day components, add 4-hour safety buffer to account for DST changes

**Sources:** [src/planner/expand_hypertable.c:243-377]()

### `now()` Constification

The `now()` function (and `current_timestamp`) is `STABLE`, preventing its use in standard constraint exclusion. TimescaleDB optimizes this by transforming expressions like `column > now()` into `column > const AND column > now()`. The `const` part is evaluated at plan time, allowing early chunk exclusion, while the `now()` part ensures correctness at execution time.

This optimization applies to:
- `Var > now()`
- `Var >= now()`
- `Var > now() - Interval`
- `Var > now() + Interval`
- `Var >= now() - Interval`
- `Var >= now() + Interval`

The `Interval` must be a `Const`. A safety buffer is added to the constified value for intervals with day or month components to account for daylight saving time changes.

**Sources:** [src/planner/constify_now.c:20-37](), [src/planner/constify_now.c:67-183](), [src/planner/constify_now.c:201-243]()

### Integral Time Value Conversion

Internal time representations are normalized to int64 microseconds:

| SQL Type | Internal Representation | Conversion Function |
|----------|------------------------|---------------------|
| `TIMESTAMPTZ` | Microseconds since 2000-01-01 | Direct cast |
| `TIMESTAMP` | Microseconds since 2000-01-01 | Direct cast |
| `DATE` | Days since 2000-01-01 | Direct cast |
| `INT2/INT4/INT8` | Integer value | Direct cast |
| `INTERVAL` | `day * USECS_PER_DAY + time` | Computed |
| `UUID` (v7) | Extract timestamp component | `ts_create_uuid_v7_from_timestamptz()` |

**Sources:** [src/planner/expand_hypertable.c:136-226]()

## Relation Classification

The `ts_classify_relation()` function categorizes relations during planning:

```mermaid
graph TD
    Entry["ts_classify_relation()"]
    CheckKind["Check reloptkind"]
    
    CheckKind -->|"BASEREL"| CheckHT["Hypertable?"]
    CheckKind -->|"OTHER_MEMBER_REL"| CheckParent["Check parent RTE"]
    CheckKind -->|"Other"| RetOther["TS_REL_OTHER"]
    
    CheckHT -->|"Yes"| RetHT["TS_REL_HYPERTABLE"]
    CheckHT -->|"No"| CheckChunk1["Check BaserelInfo cache"]
    CheckChunk1 -->|"Has hypertable"| RetStandalone["TS_REL_CHUNK_STANDALONE"]
    CheckChunk1 -->|"No hypertable"| RetOther
    
    CheckParent -->|"Subquery"| CheckHT2["Hypertable?"]
    CheckParent -->|"Self child"| RetHTChild["TS_REL_HYPERTABLE_CHILD"]
    CheckParent -->|"Other"| CheckChunk2["Check BaserelInfo cache"]
    
    CheckHT2 -->|"Yes"| RetHT
    CheckHT2 -->|"No"| CheckChunk3["Chunk?"]
    CheckChunk3 -->|"Yes"| RetStandalone
    CheckChunk3 -->|"No"| RetOther
    
    CheckChunk2 -->|"Has hypertable"| RetChild["TS_REL_CHUNK_CHILD"]
    CheckChunk2 -->|"No hypertable"| RetOther
```

**Relation Types:**

| TsRelType | Description | Example |
|-----------|-------------|---------|
| `TS_REL_HYPERTABLE` | Hypertable with no parent | `SELECT * FROM metrics` |
| `TS_REL_CHUNK_STANDALONE` | Direct query on chunk | `SELECT * FROM _hyper_1_2_chunk` |
| `TS_REL_HYPERTABLE_CHILD` | Self-child in PG expansion | PG-expanded root table |
| `TS_REL_CHUNK_CHILD` | Chunk from hypertable expansion | Child of expanded hypertable |
| `TS_REL_OTHER` | Non-TimescaleDB relation | Regular PostgreSQL table |

**Sources:** [src/planner/planner.c:824-945](), [src/planner/planner.h:73-87]()

## Integration with Plan Creation

### Path Generation

After expansion, the planner generates paths for the expanded hypertable:

```mermaid
graph LR
    Expansion["Hypertable Expansion"]
    SetRelSize["ts_set_rel_size()"]
    SetAppendPaths["ts_set_append_rel_pathlist()"]
    
    subgraph "Path Types"
        AppendPath["AppendPath"]
        MergeAppendPath["MergeAppendPath<br/>(ordered)"]
    end
    
    subgraph "TimescaleDB Custom Nodes"
        CheckChunkAppend["should_chunk_append()?"]
        ChunkAppend["ChunkAppend"]
        ConstraintAware["ConstraintAwareAppend"]
    end
    
    Expansion --> SetRelSize
    SetRelSize --> SetAppendPaths
    SetAppendPaths --> AppendPath
    SetAppendPaths --> MergeAppendPath
    
    AppendPath --> CheckChunkAppend
    MergeAppendPath --> CheckChunkAppend
    CheckChunkAppend -->|"Runtime exclusion needed"| ChunkAppend
    CheckChunkAppend -->|"Constraint-aware possible"| ConstraintAware
```

**Sources:** [src/planner/planner.c:947-1073]()

### ChunkAppend Creation Conditions

`ChunkAppend` nodes replace standard `Append` nodes when:

| Condition | Reason |
|-----------|--------|
| Contains mutable functions | Enable runtime exclusion as values change |
| Contains external parameters | Enable startup exclusion based on param values |
| Contains join parameters | Enable join-time exclusion |
| Ordered append possible | Optimize ordered chunk access |
| Multiple chunks present | Benefit from exclusion optimization |

**Sources:** [src/planner/planner.c:947-1073]()

### ColumnarScan for Compressed Chunks

For compressed chunks, TimescaleDB can generate a `ColumnarScan` path. This is determined by `use_columnar_scan()`:

1. `timescaledb.enable_columnarscan` GUC must be `on`.
2. The chunk must be compressed (`ts_chunk_is_compressed()`).
3. It must not be a `SELECT * FROM ONLY <chunk>` query, which is detected by `ts_rte_is_marked_for_expansion()`. This ensures compatibility with PostgreSQL tools like `pg_dump`.

If these conditions are met, `ts_columnar_scan_generate_paths()` is called to add `ColumnarScan` paths.

**Sources:** [tsl/src/planner.c:101-113](), [tsl/src/planner.c:141-144]()

### DML on Compressed Chunks

For DML operations (INSERT, UPDATE, DELETE) on compressed hypertables, TimescaleDB handles specific cases:

- `MERGE` command with `UPDATE`/`DELETE` actions is not supported on compressed hypertables unless `timescaledb.enable_compressed_merge` is enabled.
- For PostgreSQL 16 and earlier, `BitmapHeapScan` paths are removed for DML on *partial* chunks. This is because `BitmapHeapScan` eagerly initializes its heap scan descriptor, which can become stale after `CommandCounterIncrement()` during decompression, leading to rows not being seen. This issue was fixed in PostgreSQL 17. If removing `BitmapHeapScan` paths leaves no other paths, `create_index_paths()` is called as a fallback.

**Sources:** [tsl/src/planner.c:151-220]()

## Performance Characteristics

### Planning Time Reduction

By pruning chunks during expansion rather than after:

1. **Avoid Statistics Loading**: Don't call `get_relation_info()` for excluded chunks
2. **Reduce Memory Usage**: Fewer `RelOptInfo` structures allocated
3. **Faster Path Generation**: Fewer child paths to consider
4. **Better Concurrency**: Less contention on relation file opens

### Example Query Flow

```mermaid
sequenceDiagram
    participant Parser
    participant TSPlanner as timescaledb_planner
    participant Preprocess as preprocess_query
    participant StdPlanner as standard_planner
    participant SetRelPath as set_rel_pathlist hook
    participant Expand as expand_hypertable

    Parser->>TSPlanner: Query tree
    TSPlanner->>Preprocess: Walk query tree
    Preprocess->>Preprocess: Mark hypertable RTEs
    Preprocess->>Preprocess: Warm hypertable cache
    TSPlanner->>StdPlanner: Call standard planner
    StdPlanner->>SetRelPath: Process base relations
    SetRelPath->>Expand: Expand marked hypertables
    Expand->>Expand: Analyze constraints
    Expand->>Expand: Filter chunks
    Expand->>Expand: Create AppendRelInfo
    SetRelPath->>StdPlanner: Return paths
    StdPlanner->>TSPlanner: Return PlannedStmt
```

**Sources:** [src/planner/planner.c:600-730]()

## Configuration Options

### GUCs Affecting Expansion

| GUC | Default | Effect |
|-----|---------|--------|
| `timescaledb.enable_optimizations` | `on` | Master switch for all optimizations including expansion |
| `timescaledb.enable_constraint_exclusion` | `on` | Enable custom chunk exclusion during expansion |
| `timescaledb.enable_chunk_append` | `on` | Allow ChunkAppend nodes for runtime exclusion |
| `timescaledb.enable_tiered_reads` | `on` | Include OSM (tiered) chunks in expansion |
| `timescaledb.enable_columnarscan` | `on` | Enable `ColumnarScan` paths for compressed chunks |
| `timescaledb.enable_compressed_merge` | `off` | Allow `MERGE` command on compressed hypertables |
| `constraint_exclusion` | `partition` | PostgreSQL's standard exclusion (not used by TimescaleDB) |

**Sources:** [src/planner/planner.c:437-440](), [src/planner/planner.c:956-958](), [tsl/src/planner.c:105](), [tsl/src/planner.c:152]()

## Testing and Validation

The `plan_expand_hypertable` test suite validates chunk exclusion through EXPLAIN output:

### Test Categories

1. **Upper Bounds**: `WHERE time < value`
2. **Lower Bounds**: `WHERE time >= value AND time < value2`
3. **Equality**: `WHERE time = value`
4. **Expression Evaluation**: `WHERE time < (5*2)::smallint`
5. **Boundary Values**: INT64_MAX handling
6. **Space Constraints**: Hash partitioning with `device_id = 'value'`
7. **IN Clauses**: `WHERE device_id IN ('dev1', 'dev2')`
8. **Subqueries and CTEs**: Chunk exclusion in nested contexts
9. **`now()` Constification**: Tests for `now()` and `current_timestamp` with intervals.

**Sources:** [test/expected/plan_expand_hypertable-15.out](), [test/expected/plan_expand_hypertable-16.out](), [test/sql/include/plan_expand_hypertable_query.sql:10-135](), [tsl/test/shared/sql/constify_now.sql.in]()

---

**Key Implementation Files:**
- [src/planner/planner.c]() - Main planner hooks and coordination
- [src/planner/expand_hypertable.c]() - Core expansion and exclusion logic
- [src/planner/constify_now.c]() - `now()` constification logic
- [src/hypertable_restrict_info.c]() - Dimension restriction info management
- [src/planner/planner.h]() - Data structures and utility functions
- [tsl/src/planner.c]() - TSL-specific planner hooks and optimizations (e.g., `ColumnarScan`)
- [src/planner/CMakeLists.txt]() - Build configuration

---

# Page: Custom Plan Nodes

# Custom Plan Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9702](.unreleased/pr_9702)
- [src/compat/compat.h](src/compat/compat.h)
- [src/import/planner.c](src/import/planner.c)
- [src/import/planner.h](src/import/planner.h)
- [src/nodes/chunk_append/CMakeLists.txt](src/nodes/chunk_append/CMakeLists.txt)
- [src/nodes/chunk_append/chunk_append.c](src/nodes/chunk_append/chunk_append.c)
- [src/nodes/chunk_append/chunk_append.h](src/nodes/chunk_append/chunk_append.h)
- [src/nodes/chunk_append/exec.c](src/nodes/chunk_append/exec.c)
- [src/nodes/chunk_append/planner.c](src/nodes/chunk_append/planner.c)
- [src/nodes/constraint_aware_append/constraint_aware_append.c](src/nodes/constraint_aware_append/constraint_aware_append.c)
- [src/nodes/constraint_aware_append/constraint_aware_append.h](src/nodes/constraint_aware_append/constraint_aware_append.h)
- [src/sort_transform.c](src/sort_transform.c)
- [test/expected/sort_optimization.out](test/expected/sort_optimization.out)
- [test/sql/sort_optimization.sql](test/sql/sort_optimization.sql)
- [tsl/src/nodes/columnar_scan/columnar_scan.c](tsl/src/nodes/columnar_scan/columnar_scan.c)
- [tsl/src/nodes/columnar_scan/columnar_scan.h](tsl/src/nodes/columnar_scan/columnar_scan.h)
- [tsl/src/nodes/columnar_scan/planner.c](tsl/src/nodes/columnar_scan/planner.c)
- [tsl/src/reorder.c](tsl/src/reorder.c)
- [tsl/test/expected/agg_partials_pushdown.out](tsl/test/expected/agg_partials_pushdown.out)
- [tsl/test/expected/cagg_direct_compress.out](tsl/test/expected/cagg_direct_compress.out)
- [tsl/test/expected/columnar_scan_cost.out](tsl/test/expected/columnar_scan_cost.out)
- [tsl/test/expected/compress_unordered_sort.out](tsl/test/expected/compress_unordered_sort.out)
- [tsl/test/expected/compression_insert.out](tsl/test/expected/compression_insert.out)
- [tsl/test/expected/compression_sorted_merge_unordered.out](tsl/test/expected/compression_sorted_merge_unordered.out)
- [tsl/test/expected/plan_skip_scan_dagg-16.out](tsl/test/expected/plan_skip_scan_dagg-16.out)
- [tsl/test/expected/plan_skip_scan_dagg-17.out](tsl/test/expected/plan_skip_scan_dagg-17.out)
- [tsl/test/expected/plan_skip_scan_dagg-18.out](tsl/test/expected/plan_skip_scan_dagg-18.out)
- [tsl/test/expected/recompress_chunk_segmentwise.out](tsl/test/expected/recompress_chunk_segmentwise.out)
- [tsl/test/expected/vector_agg_default.out](tsl/test/expected/vector_agg_default.out)
- [tsl/test/shared/expected/parameterized_chunkappend.out](tsl/test/shared/expected/parameterized_chunkappend.out)
- [tsl/test/shared/sql/parameterized_chunkappend.sql](tsl/test/shared/sql/parameterized_chunkappend.sql)
- [tsl/test/sql/agg_partials_pushdown.sql](tsl/test/sql/agg_partials_pushdown.sql)
- [tsl/test/sql/cagg_direct_compress.sql](tsl/test/sql/cagg_direct_compress.sql)
- [tsl/test/sql/columnar_scan_cost.sql](tsl/test/sql/columnar_scan_cost.sql)
- [tsl/test/sql/compress_unordered_sort.sql](tsl/test/sql/compress_unordered_sort.sql)
- [tsl/test/sql/compression_insert.sql](tsl/test/sql/compression_insert.sql)
- [tsl/test/sql/compression_sorted_merge_unordered.sql](tsl/test/sql/compression_sorted_merge_unordered.sql)
- [tsl/test/sql/recompress_chunk_segmentwise.sql](tsl/test/sql/recompress_chunk_segmentwise.sql)
- [tsl/test/sql/vector_agg_default.sql](tsl/test/sql/vector_agg_default.sql)

</details>



## Purpose and Scope

This document details the custom plan nodes implemented in TimescaleDB for efficient time-series query processing. TimescaleDB extends PostgreSQL's extensible node framework with specialized scan and execution nodes that leverage time-series data properties for improved performance.

This page covers:
- `ChunkAppend` - runtime chunk exclusion and ordered chunk scans
- `ConstraintAwareAppend` - early chunk filtering during planning
- Other custom scan nodes: `ColumnarScan`, `ColumnarIndexScan`, `SkipScan`, `VectorAgg`, `Gapfill`
- How these nodes integrate into PostgreSQL's query execution framework

For hypertable expansion and chunk pruning, see page 6.1. For query optimization techniques, see page 6.3.

Sources:
- [src/compat/compat.h:6-25]()
- [src/nodes/chunk_append/chunk_append.h]()
- [src/nodes/constraint_aware_append/constraint_aware_append.h]()
- [tsl/src/nodes/columnar_scan/columnar_scan.h]()

## Overview of Custom Plan Nodes

TimescaleDB extends PostgreSQL's extensible node framework to implement custom execution nodes that handle time-series workloads efficiently. These nodes are registered using PostgreSQL's `CustomScanMethods` interface via the `TryRegisterCustomScanMethods()` utility function and integrate seamlessly into the query execution pipeline.

**Custom Plan Node Registration and Execution**

```mermaid
flowchart TD
    subgraph "Extension Initialization"
        Init["_PG_init()"] --> RegCustomNodes["Register Custom Scan Methods"]
        RegCustomNodes --> RegChunkAppend["TryRegisterCustomScanMethods(chunk_append_methods)"]
        RegCustomNodes --> RegConstraintAware["TryRegisterCustomScanMethods(constraint_aware_append_methods)"]
        RegCustomNodes --> RegColumnarScan["TryRegisterCustomScanMethods(columnar_scan_methods)"]
    end
    
    subgraph "PostgreSQL Planner"
        Query["SQL Query"] --> PGPlanner["PostgreSQL Planner"]
        PGPlanner --> TSHooks["timescaledb_planner_hook"]
        TSHooks --> ClassifyRel["ts_classify_relation()"]
        ClassifyRel --> ExpandHT["ts_plan_expand_hypertable_chunks()"]
    end
    
    subgraph "Path Creation"
        ExpandHT --> CreatePaths["Create Custom Paths"]
        CreatePaths --> ChunkAppendPath["ChunkAppendPath"]
        CreatePaths --> ConstraintAwarePath["ConstraintAwareAppendPath"]
        CreatePaths --> ColumnarScanPath["ColumnarScanPath"]
    end
    
    subgraph "Execution"
        ChunkAppendPath --> ChunkAppendExec["chunk_append_begin/exec/end"]
        ConstraintAwarePath --> CAAppendExec["constraint_aware_append_begin/exec/end"]
        ColumnarScanPath --> ColumnarExec["columnar_scan_begin/exec/end"]
        
        ChunkAppendExec --> Results["Query Results"]
        CAAppendExec --> Results
        ColumnarExec --> Results
    end
```

The custom scan methods structure includes function pointers for:
- `CustomName` - identifies the node type in EXPLAIN output
- `CreateCustomScanState` - initializes execution state
- `BeginCustomScan`, `ExecCustomScan`, `EndCustomScan` - execution callbacks
- `ReScanCustomScan` - handles rescanning for nested loops
- `ExplainCustomScan` - provides EXPLAIN output

Sources:
- [src/nodes/chunk_append/planner.c:35-38]()
- [src/nodes/chunk_append/planner.c:48-51]()
- [tsl/src/nodes/columnar_scan/columnar_scan.c:48-51]()

## ColumnarScan Node

The `ColumnarScan` node enables transparent decompression of compressed chunks. When a query accesses compressed data, this custom scan node reads columnar-compressed data, applies vectorized predicates, and returns decompressed rows.

**ColumnarScan Architecture**

```mermaid
flowchart TD
    subgraph "Planning Phase"
        CompressedChunk["Compressed Chunk"] --> CheckCompression{"Compression Enabled?"}
        CheckCompression --> |"Yes"| GeneratePaths["ts_columnar_scan_generate_paths"]
        GeneratePaths --> ColumnarScanPath["ColumnarScanPath"]
        ColumnarScanPath --> AnalyzeQuals["Analyze Predicates"]
        AnalyzeQuals --> VectorQuals["Identify Vectorizable Quals"]
    end
    
    subgraph "Execution Phase"
        ColumnarScanState["ColumnarScanState"] --> ReadBatch["Read Compressed Batch"]
        ReadBatch --> ApplyVectorQuals["Apply Vector Quals"]
        ApplyVectorQuals --> CreateFilterMask["Create Filter Bitmap"]
        CreateFilterMask --> BulkDecompress["Bulk Decompress Filtered Rows"]
        BulkDecompress --> OutputRows["Output Decompressed Rows"]
    end
    
    VectorQuals -.-> ApplyVectorQuals
```

### Key Components

| Component | File Path | Description |
|-----------|-----------|-------------|
| Path creation | [tsl/src/nodes/columnar_scan/columnar_scan.c:48-51]() | Generates `ColumnarScan` paths during planning |
| Execution state | [tsl/src/nodes/columnar_scan/exec.c]() | Manages decompression state and batch processing |
| Vector predicates | [tsl/src/nodes/columnar_scan/qual_pushdown.c]() | Implements vectorized filtering on compressed data |
| Bulk decompression | [tsl/src/compression/compression.c]() | Provides columnar-to-row decompression |

### Vectorized Qualification

The `ColumnarScan` node implements vectorized predicates that apply filters directly to compressed batches without full decompression. The system analyzes query predicates to determine which can be vectorized:

```mermaid
flowchart LR
    SQLPred["SQL Predicate: metric > 100"] --> CheckOp{"Operator Vectorizable?"}
    CheckOp --> |"Yes"| CheckType{"Data Type Supported?"}
    CheckType --> |"Yes"| VectorPred["Vector Predicate"]
    CheckType --> |"No"| RowPred["Row-by-Row Predicate"]
    CheckOp --> |"No"| RowPred
    
    VectorPred --> BatchFilter["Filter Entire Batch"]
    BatchFilter --> Bitmap["Result Bitmap"]
    
    RowPred --> DecompFirst["Decompress First"]
    DecompFirst --> RowFilter["Filter Row-by-Row"]
```

Vectorized predicates support comparison operators (`<`, `<=`, `=`, `>=`, `>`), null checks (`IS NULL`, `IS NOT NULL`), and scalar array operators (`= ANY`, `> ALL`) for supported data types.

Sources:
- [tsl/src/nodes/columnar_scan/qual_pushdown.c]()
- [tsl/test/sql/columnar_scan_cost.sql]()
- [tsl/test/expected/columnar_scan_cost.out]()

## ColumnarIndexScan Node

The `ColumnarIndexScan` node is a specialized scan node used for compressed chunks when an index on a `segmentby` or `orderby` column can be utilized. It combines the benefits of columnar storage with index-based filtering and ordering.

**ColumnarIndexScan Architecture**

```mermaid
flowchart TD
    subgraph "Planning Phase"
        CompressedChunk["Compressed Chunk"] --> CheckIndex{"Index on segmentby/orderby?"}
        CheckIndex --> |"Yes"| GenerateIndexPaths["ts_columnar_index_scan_generate_paths"]
        GenerateIndexPaths --> ColumnarIndexScanPath["ColumnarIndexScanPath"]
        ColumnarIndexScanPath --> AnalyzeQuals["Analyze Predicates"]
        AnalyzeQuals --> IndexQuals["Identify Indexable Quals"]
    end
    
    subgraph "Execution Phase"
        ColumnarIndexScanState["ColumnarIndexScanState"] --> IndexScan["Perform Index Scan"]
        IndexScan --> ReadBatch["Read Compressed Batch (filtered by index)"]
        ReadBatch --> ApplyVectorQuals["Apply Vector Quals"]
        ApplyVectorQuals --> CreateFilterMask["Create Filter Bitmap"]
        CreateFilterMask --> BulkDecompress["Bulk Decompress Filtered Rows"]
        BulkDecompress --> OutputRows["Output Decompressed Rows"]
    end
    
    IndexQuals -.-> IndexScan
    ApplyVectorQuals -.-> BulkDecompress
```

The `ColumnarIndexScan` node is chosen when:
1. The query targets a compressed chunk.
2. There are predicates on `segmentby` or `orderby` columns that can be satisfied by an index.
3. The cost of using the index scan on the compressed metadata is lower than a full `ColumnarScan`.

This node leverages the metadata columns (e.g., `_ts_meta_min_1`, `_ts_meta_max_1`) that store min/max values for `orderby` columns within each segment. An index on these metadata columns can quickly narrow down which segments (and thus which compressed batches) need to be read and decompressed.

Sources:
- [tsl/src/nodes/columnar_scan/columnar_scan.c:66-69]() (references `create_compressed_scan_paths`)
- [tsl/src/nodes/columnar_scan/planner.c]() (contains `columnar_scan_plan_create` which handles index paths)
- [tsl/test/expected/recompress_chunk_segmentwise.out:68-69]() (shows index usage in recompression, similar logic applies to query scans)

## SkipScan Node

The `SkipScan` node optimizes `DISTINCT` and distinct aggregation queries by leveraging sorted data to skip over duplicate values. Instead of scanning all rows and removing duplicates, it jumps directly to the first occurrence of each distinct value.

**SkipScan Optimization**

```mermaid
flowchart TD
    subgraph "Traditional Scan"
        T1["Scan All Rows"] --> T2["Sort/Hash"] --> T3["Remove Duplicates"]
    end
    
    subgraph "SkipScan"
        S1["Index/Ordered Scan"] --> S2{"Found Value"}
        S2 --> |"Output"| S3["Jump to Next Distinct Value"]
        S3 --> S2
        S2 --> |"End"| S4["Complete"]
    end
```

The `SkipScan` node is added during upper path generation when the query contains:
- `DISTINCT` clauses on indexed columns
- Distinct aggregates like `COUNT(DISTINCT column)`
- Queries with `ORDER BY` that matches the distinct column

### Implementation

The planner identifies skip scan opportunities in `tsl_skip_scan_paths_add()` by checking:
1. Whether the query has distinct or ordered aggregate requirements
2. If the relation has appropriate indexes or natural ordering
3. Cost comparison with traditional hash aggregate paths

Sources:
- [tsl/src/import/allpaths.c]() (contains `tsl_skip_scan_paths_add`)
- [tsl/test/expected/plan_skip_scan_dagg-16.out]()
- [tsl/test/expected/plan_skip_scan_dagg-17.out]()
- [tsl/test/expected/plan_skip_scan_dagg-18.out]()

## ChunkAppend Node

The `ChunkAppend` node extends PostgreSQL's `Append` node with two key capabilities:
1. **Runtime chunk exclusion** - filters chunks at execution time based on runtime parameters
2. **Ordered chunk scanning** - maintains sorted order when chunks have non-overlapping time ranges

While PostgreSQL's constraint exclusion happens during planning with constant values, `ChunkAppend` can exclude chunks at execution time based on parameters, expressions, or function calls that cannot be evaluated during planning.

**ChunkAppend Architecture**

```mermaid
flowchart TD
    subgraph "Planning Phase"
        Query["Query with WHERE clause"] --> ExpandHT["ts_plan_expand_hypertable_chunks()"]
        ExpandHT --> AnalyzeQuals["Analyze WHERE conditions"]
        AnalyzeQuals --> CheckRuntime{"Contains runtime params?"}
        CheckRuntime -->|"Yes"| CreateCAP["Create ChunkAppendPath"]
        CheckRuntime -->|"No"| CreateStd["Use standard Append"]
        CreateCAP --> StoreConstraints["Store chunk constraints"]
    end
    
    subgraph "Execution Phase"
        StoreConstraints --> InitState["chunk_append_begin()"]
        InitState --> EvalParams["Evaluate runtime parameters"]
        EvalParams --> TestConstraints["Test each chunk constraint"]
        
        TestConstraints --> Chunk1{"Chunk 1 matches?"}
        Chunk1 -->|"Yes"| IncludeC1["Add to scan list"]
        Chunk1 -->|"No"| ExcludeC1["Skip chunk"]
        
        TestConstraints --> Chunk2{"Chunk 2 matches?"}
        Chunk2 -->|"Yes"| IncludeC2["Add to scan list"]
        Chunk2 -->|"No"| ExcludeC2["Skip chunk"]
        
        IncludeC1 --> ChunkAppendExec["chunk_append_exec()"]
        IncludeC2 --> ChunkAppendExec
        ChunkAppendExec --> Results["Return rows from matching chunks"]
    end
```

### Runtime Chunk Exclusion

The `ChunkAppend` node maintains chunk constraints that couldn't be evaluated during planning:

| Constraint Type | Example | Handling |
|----------------|---------|----------|
| Constant | `time < '2023-01-01'` | Excluded during planning |
| Parameter | `time < $1` | Evaluated at `chunk_append_begin()` |
| Volatile function | `time < now()` | Evaluated at `chunk_append_begin()` |
| External param | `time < (SELECT max(time) FROM other)` | Evaluated at `chunk_append_begin()` |

At execution time, `chunk_append_begin()` evaluates these constraints and builds a list of chunks to scan. The `chunk_append_exec()` function then iterates only through matching chunks.
The `chunk_append_state_create` function initializes the `ChunkAppendState` from the `CustomScan` node, copying relevant information such as initial subplans, restrictinfo clauses, and sort options. [src/nodes/chunk_append/exec.c:170-193]()
The `do_startup_exclusion` function performs the initial filtering of subplans based on constraints that can be evaluated at startup. [src/nodes/chunk_append/exec.c:157]()

### Ordered Append Optimization

When chunks have non-overlapping time ranges and the query has an `ORDER BY` on the time dimension, `ChunkAppend` can maintain sorted order without an explicit sort node:

```mermaid
flowchart LR
    subgraph "Standard Approach"
        S1["Scan all chunks"] --> S2["Sort all rows"]
        S2 --> S3["Return sorted"]
    end
    
    subgraph "Ordered ChunkAppend"
        O1["Scan chunks in time order"] --> O2["Return pre-sorted rows"]
    end
```

The planner detects this optimization opportunity in `ts_chunk_append_path_create()` by checking:
1. Query has `ORDER BY` on time dimension
2. Chunk time ranges don't overlap
3. Order direction matches chunk ordering (ASC or DESC)

When these conditions are met, the `ChunkAppend` node is marked with `Order: <column_name>` in EXPLAIN output and scans chunks in the appropriate order.
The `adjust_childscan` function ensures that child plans produce sorted output if the `ChunkAppend` node requires it. If a child plan's existing sort order does not match the required order, a `Sort` node is injected. [src/nodes/chunk_append/planner.c:53-83]()

### Use Cases

`ChunkAppend` is particularly effective for:
- **Prepared statements**: `SELECT * FROM hypertable WHERE time BETWEEN $1 AND $2`
- **Current time queries**: `SELECT * FROM hypertable WHERE time > now() - interval '1 hour'`
- **Parameterized APIs**: Application code with dynamic time ranges
- **Subquery filters**: `SELECT * FROM ht WHERE time > (SELECT min(time) FROM other_table)`
- **Ordered scans**: `SELECT * FROM hypertable ORDER BY time DESC LIMIT 100`

The node evaluates chunk constraints once at the start of execution, then scans only matching chunks, providing both correct results and improved performance.

Sources:
- [src/nodes/chunk_append/chunk_append.c]()
- [src/nodes/chunk_append/exec.c]()
- [src/nodes/chunk_append/planner.c]()
- [tsl/test/shared/sql/parameterized_chunkappend.sql]()
- [tsl/test/shared/expected/parameterized_chunkappend.out]()

## ConstraintAwareAppend Node

The `ConstraintAwareAppend` node is an optimization that performs chunk exclusion earlier in the planning process, before PostgreSQL creates detailed access paths for each chunk. This is distinct from both PostgreSQL's standard constraint exclusion (which happens after expanding all inheritance children) and `ChunkAppend`'s runtime exclusion.

**Planning Phase Comparison**

```mermaid
flowchart TD
    subgraph "PostgreSQL Standard Planning"
        PG1["expand_inherited_tables()"] --> PG2["Create RelOptInfo for all chunks"]
        PG2 --> PG3["get_relation_info() on all chunks"]
        PG3 --> PG4["Generate paths for all chunks"]
        PG4 --> PG5["relation_excluded_by_constraints()"]
        PG5 --> PG6["Final Append plan"]
    end
    
    subgraph "TimescaleDB ConstraintAwareAppend"
        TS1["ts_plan_expand_hypertable_chunks()"] --> TS2["Analyze WHERE constraints"]
        TS2 --> TS3["HypertableRestrictInfo exclusion"]
        TS3 --> TS4["Filter to matching chunks only"]
        TS4 --> TS5["Create RelOptInfo for matched chunks"]
        TS5 --> TS6["Generate paths for matched chunks"]
        TS6 --> TS7["ConstraintAwareAppend plan"]
    end
```

### Early Chunk Filtering

The key innovation of `ConstraintAwareAppend` is moving chunk exclusion before the expensive `get_relation_info()` and path generation phases:

| Phase | PostgreSQL Standard | ConstraintAwareAppend |
|-------|-------------------|----------------------|
| Expand chunks | All chunks | All chunks |
| Create RelOptInfo | All chunks | All chunks (lightweight) |
| get_relation_info() | All chunks | **Filtered chunks only** |
| Generate paths | All chunks | **Filtered chunks only** |
| Constraint exclusion | After path generation | **Before RelOptInfo detail** |

The optimization is implemented in `ts_plan_expand_hypertable_chunks()` which:
1. Calls `ts_hypertable_restrict_info_get()` to analyze WHERE clauses
2. Filters chunks based on time dimension constraints
3. Only creates detailed RelOptInfo for matching chunks
4. Generates an `AppendPath` or `MergeAppendPath` over filtered chunks

### HypertableRestrictInfo

The chunk filtering logic uses `HypertableRestrictInfo` to extract time range constraints from WHERE clauses:

```mermaid
flowchart LR
    WhereClause["WHERE time >= '2023-01-01' AND time < '2023-02-01'"] --> ParseQuals["ts_hypertable_restrict_info_get()"]
    ParseQuals --> ExtractRanges["Extract time ranges"]
    ExtractRanges --> CompareChunks["Compare with chunk bounds"]
    CompareChunks --> Include["Include chunk if overlaps"]
    CompareChunks --> Exclude["Exclude chunk if no overlap"]
```

This constraint analysis handles:
- Simple comparison operators: `<`, `<=`, `=`, `>=`, `>`
- `BETWEEN` clauses
- `IN` lists with constant values
- Combined constraints with `AND`
- Time bucket functions: `time_bucket()` comparisons

### Performance Impact

By eliminating irrelevant chunks before path creation, `ConstraintAwareAppend` reduces:

1. **Planning time**: Avoids calling `get_relation_info()` which opens files and reads statistics for excluded chunks
2. **Memory usage**: Doesn't create detailed `RelOptInfo` structures for excluded chunks
3. **Path explosion**: Reduces the number of paths that need to be generated, costed, and compared

This optimization is particularly beneficial for:
- Hypertables with hundreds or thousands of chunks
- Queries with narrow time ranges (e.g., last hour, last day)
- OLTP workloads with frequent queries on recent data
- High-concurrency environments where planning time matters

### Configuration

The optimization is controlled by GUC parameters:
- `timescaledb.enable_optimizations` - master switch
- `timescaledb.enable_constraint_exclusion` - specific to this optimization

When disabled, TimescaleDB falls back to PostgreSQL's standard planning with later constraint exclusion.

Sources:
- [src/nodes/constraint_aware_append/constraint_aware_append.c]()
- [src/nodes/constraint_aware_append/constraint_aware_append.h]()

## VectorAgg Node

The `VectorAgg` node implements SIMD-accelerated aggregation for compressed data. It replaces PostgreSQL's standard `Agg` node when processing compressed chunks, providing significant performance improvements for common aggregate functions.

**VectorAgg Architecture**

```mermaid
flowchart TD
    subgraph "Planning"
        AggNode["Standard Agg Node"] --> Analyze["Analyze Aggregates"]
        Analyze --> CheckVectorizable{"Vectorizable?"}
        CheckVectorizable --> |"Yes"| VecAggPlan["Replace with VectorAgg"]
        CheckVectorizable --> |"No"| Keep["Keep Standard Agg"]
    end
    
    subgraph "Execution"
        VecAggPlan --> InitAccum["Initialize SIMD Accumulators"]
        InitAccum --> ReadBatch["Read Compressed Batch"]
        ReadBatch --> SIMDProcess["SIMD Aggregate Processing"]
        SIMDProcess --> NextBatch{"More Batches?"}
        NextBatch --> |"Yes"| ReadBatch
        NextBatch --> |"No"| Finalize["Finalize Results"]
    end
```

### Supported Aggregates

The `VectorAgg` node supports vectorized execution for:
- `SUM()`, `AVG()`, `COUNT()` on numeric types
- `MIN()`, `MAX()` on comparable types
- Partial aggregation for distributed queries
- Multiple aggregates in a single query

The planner inserts `VectorAgg` nodes during post-processing in `tsl_postprocess_plan()`, analyzing the plan tree to identify opportunities for vectorization.

### SIMD Optimization

Vector aggregation uses SIMD instructions when available to process multiple values per CPU instruction. The implementation uses UMASH hashing for grouping operations on platforms that support PCLMUL instructions.

Sources:
- [tsl/test/sql/vector_agg_default.sql]()
- [tsl/test/expected/vector_agg_default.out]()

## Gapfill Node

The `Gapfill` node fills missing time buckets in time-series queries, ensuring continuous time-series output even when source data has gaps. It's inserted for queries using `time_bucket_gapfill()` function.

**Gapfill Operation**

```mermaid
flowchart TD
    subgraph "Input Data"
        Bucket1["2023-01-01: 100"] --> GapfillNode["Gapfill Node"]
        Gap["(missing 2023-01-02)"] -.-> GapfillNode
        Bucket3["2023-01-03: 150"] --> GapfillNode
    end
    
    subgraph "Gapfill Processing"
        GapfillNode --> DetectGap["Detect Missing Bucket"]
        DetectGap --> FillMethod{"Fill Method"}
        FillMethod --> |"NULL"| InsertNull["Insert NULL Row"]
        FillMethod --> |"LOCF"| CopyPrev["Copy Previous Value"]
        FillMethod --> |"Interpolate"| CalcInterp["Calculate Interpolated Value"]
    end
    
    subgraph "Output Data"
        InsertNull --> Out1["2023-01-01: 100"]
        CopyPrev --> Out2["2023-01-02: 100"]
        CalcInterp --> Out3["2023-01-03: 150"]
    end
```

### Gap Filling Methods

The `Gapfill` node supports multiple strategies:
- **NULL fill**: Insert rows with NULL values for missing buckets
- **LOCF (Last Observation Carried Forward)**: Use the last observed value
- **Interpolation**: Calculate intermediate values based on surrounding points

The node is added during upper path planning when `plan_add_gapfill()` detects gapfill function calls in the query target list.

Sources:
- [tsl/src/import/planner.c:155-220]() (related to partial grouping target, which can be used in gapfill)

## Other Custom Scan Nodes

TimescaleDB implements several additional custom scan nodes for specific optimization scenarios. These nodes complement `ChunkAppend` and `ConstraintAwareAppend` by handling specialized workloads.

### ColumnarScan

The `ColumnarScan` node enables transparent decompression of compressed chunks. When a query accesses compressed data, this custom scan node reads columnar-compressed data and returns decompressed rows.

**ColumnarScan Node Structure**

```mermaid
flowchart TD
    subgraph "Planning"
        CompChunk["Compressed Chunk"] --> CheckComp{"Compression enabled?"}
        CheckComp -->|"Yes"| GenPath["ts_columnar_scan_generate_paths()"]
        GenPath --> ColumnarPath["ColumnarScanPath"]
    end
    
    subgraph "Execution"
        ColumnarPath --> InitState["columnar_scan_begin()"]
        InitState --> ReadBatch["Read compressed batch"]
        ReadBatch --> Decompress["Decompress columns"]
        Decompress --> ApplyQuals["Apply row predicates"]
        ApplyQuals --> OutputRows["Output decompressed rows"]
        OutputRows --> NextBatch{"More batches?"}
        NextBatch -->|"Yes"| ReadBatch
        NextBatch -->|"No"| End["columnar_scan_end()"]
    end
```

The node reads data from compressed chunk tables (with names like `_timescaledb_internal.compress_hyper_N_M_chunk`) which store:
- `_ts_meta_count` - number of rows in the compressed batch
- `_ts_meta_min_1`, `_ts_meta_max_1` - min/max values for orderby columns
- `_ts_meta_sequence_num` - optional sequence number for ordering
- Compressed column data arrays

**Vector Predicates**: The node can apply predicates on compressed data before decompression using metadata columns, significantly reducing decompression overhead.

Sources:
- [tsl/src/nodes/columnar_scan/columnar_scan.c]()
- [tsl/test/expected/compression_insert.out:23-24]() (example of compressed chunk name)

### ColumnarIndexScan

The `ColumnarIndexScan` node is a specialized scan node for compressed chunks that leverages indexes on `segmentby` or `orderby` columns. It allows for efficient filtering and ordering of compressed data by using indexes on the metadata columns.

```mermaid
flowchart LR
    Query["SELECT * FROM compressed_ht WHERE time > '...' ORDER BY time"] --> CheckIndex{"Index on time (orderby)?"}
    CheckIndex -->|"Yes"| ColumnarIndexScan["ColumnarIndexScan Node"]
    CheckIndex -->|"No"| ColumnarScan["ColumnarScan Node"]
    
    ColumnarIndexScan --> IndexLookup["Index Scan on _ts_meta_min_1/_ts_meta_max_1"]
    IndexLookup --> FilterSegments["Filter segments based on index"]
    FilterSegments --> ReadCompressedData["Read and decompress relevant batches"]
    ReadCompressedData --> OutputRows["Output ordered rows"]
```

This node is particularly useful for queries with range conditions or ordering on the time dimension or other `orderby` columns, as it can quickly identify and retrieve only the necessary compressed segments.

Sources:
- [tsl/src/nodes/columnar_scan/columnar_scan.c:66-69]()
- [tsl/src/nodes/columnar_scan/planner.c]()

### SkipScan

The `SkipScan` node optimizes `DISTINCT` queries by leveraging sorted data to skip over duplicate values instead of scanning all rows.

```mermaid
flowchart LR
    Query["SELECT DISTINCT device_id FROM ht"] --> CheckIndex{"Index on device_id?"}
    CheckIndex -->|"Yes"| SkipScan["SkipScan Node"]
    CheckIndex -->|"No"| HashAgg["Standard HashAggregate"]
    
    SkipScan --> ReadFirst["Read first value"]
    ReadFirst --> SeekNext["Seek to next distinct value"]
    SeekNext --> Output["Output distinct value"]
    Output --> Done{"More values?"}
    Done -->|"Yes"| SeekNext
```

The node is added during upper path generation by `tsl_skip_scan_paths_add()` when:
- Query has `DISTINCT` on indexed columns
- Relation has appropriate index or natural ordering
- Cost is lower than hash aggregate

Sources:
- [tsl/src/import/allpaths.c]() (contains `tsl_skip_scan_paths_add`)
- [test/expected/sort_optimization.out]()
- [test/sql/sort_optimization.sql]()

### VectorAgg

The `VectorAgg` node implements SIMD-accelerated aggregation for compressed data, replacing PostgreSQL's standard `Agg` node when processing compressed chunks.

```mermaid
flowchart TD
    AggQuery["SELECT time_bucket(time), SUM(value) FROM compressed_ht"] --> Analyze["Analyze aggregates"]
    Analyze --> CheckVec{"Aggregates vectorizable?"}
    CheckVec -->|"Yes"| InsertVecAgg["Replace Agg with VectorAgg"]
    CheckVec -->|"No"| KeepStd["Keep standard Agg"]
    
    InsertVecAgg --> InitSIMD["Initialize SIMD accumulators"]
    InitSIMD --> ProcessBatch["Process compressed batch with SIMD"]
    ProcessBatch --> NextBatch{"More batches?"}
    NextBatch -->|"Yes"| ProcessBatch
    NextBatch -->|"No"| Finalize["Finalize aggregate results"]
```

Supported aggregates:
- `SUM()`, `AVG()`, `COUNT()` on numeric types
- `MIN()`, `MAX()` on comparable types
- Multiple aggregates in a single query
- Partial aggregation for parallel query processing

The planner inserts `VectorAgg` in `tsl_postprocess_plan()` by analyzing the plan tree post-planning.

Sources:
- [tsl/test/sql/agg_partials_pushdown.sql]()
- [tsl/test/expected/agg_partials_pushdown.out]()

### Gapfill

The `Gapfill` node fills missing time buckets in time-series queries, ensuring continuous output even when source data has gaps.

```mermaid
flowchart TD
    Query["SELECT time_bucket_gapfill(time, '1 hour'), avg(temp) FROM sensor_data"] --> ParseGapfill["Detect time_bucket_gapfill()"]
    ParseGapfill --> InsertNode["plan_add_gapfill()"]
    
    InsertNode --> ExecGapfill["Execute query"]
    ExecGapfill --> ReadBucket["Read next time bucket"]
    ReadBucket --> CheckGap{"Gap detected?"}
    
    CheckGap -->|"No gap"| Output["Output actual data"]
    CheckGap -->|"Gap"| FillMethod{"Fill method"}
    
    FillMethod -->|"NULL"| InsertNull["Insert NULL row"]
    FillMethod -->|"LOCF"| CopyPrev["Copy last value"]
    FillMethod -->|"Interpolate"| CalcInterp["Interpolate value"]
    
    InsertNull --> NextBucket{"More buckets?"}
    CopyPrev --> NextBucket
    CalcInterp --> NextBucket
    Output --> NextBucket
    
    NextBucket -->|"Yes"| ReadBucket
```

Gap filling methods:
- **NULL fill**: Insert rows with NULL values for missing buckets
- **LOCF (Last Observation Carried Forward)**: Repeat the last observed value
- **Linear interpolation**: Calculate intermediate values

The node is added during upper path planning when `plan_add_gapfill()` detects `time_bucket_gapfill()` function calls.

Sources:
- [src/sort_transform.c:223-250]() (related to sort transforms for time functions, which can be relevant for gapfill ordering)

### Summary Table

| Custom Node | Purpose | EXPLAIN Output | Key Functions |
|-------------|---------|----------------|---------------|
| ChunkAppend | Runtime chunk exclusion, ordered scans | `Custom Scan (ChunkAppend)` | `chunk_append_begin/exec/end` |
| ConstraintAwareAppend | Early planning-time chunk filtering | Standard `Append` or `MergeAppend` | `ts_plan_expand_hypertable_chunks` |
| ColumnarScan | Compressed chunk scanning | `Custom Scan (ColumnarScan)` | `columnar_scan_begin/exec/end` |
| ColumnarIndexScan | Indexed scan on compressed chunks | `Custom Scan (ColumnarIndexScan)` | `columnar_scan_begin/exec/end` |
| SkipScan | DISTINCT optimization | `Custom Scan (SkipScan)` | `skip_scan_begin/exec/end` |
| VectorAgg | SIMD aggregation | `Custom Scan (VectorAgg)` | `vector_agg_begin/exec/end` |
| Gapfill | Time-series gap filling | `Custom Scan (Gapfill)` | `gapfill_begin/exec/end` |

Sources:
- [src/nodes/chunk_append/planner.c:35-38]()
- [tsl/src/nodes/columnar_scan/columnar_scan.c:48-51]()

## How Optimizations Work Together

These optimizations work in concert to provide significant performance improvements for time-series queries:

1.  **Query Planning Phase**:
    *   Constraint-aware append performs early chunk exclusion, reducing planning overhead.
    *   For compressed chunks, `ColumnarScan` or `ColumnarIndexScan` paths are generated, leveraging columnar storage and indexes.
    *   `SkipScan` paths are considered for `DISTINCT` queries.

2.  **Query Execution Phase**:
    *   `ChunkAppend` handles runtime chunk exclusion and ensures ordered scanning of chunks.
    *   `ColumnarScan` and `ColumnarIndexScan` nodes efficiently read and decompress data from compressed chunks, applying vectorized predicates.
    *   `VectorAgg` nodes perform SIMD-accelerated aggregations on compressed data.
    *   `Gapfill` nodes ensure continuous time-series output by filling missing data points.

This integrated approach allows TimescaleDB to process time-series queries orders of magnitude faster than would be possible with standard PostgreSQL query processing alone.

Sources:
- [src/nodes/chunk_append/chunk_append.c]()
- [tsl/src/nodes/columnar_scan/columnar_scan.c]()
- [src/nodes/constraint_aware_append/constraint_aware_append.c]()

---

# Page: Time Bucket and Query Optimizations

# Time Bucket and Query Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/columnar-case](.unreleased/columnar-case)
- [.unreleased/pr_9479](.unreleased/pr_9479)
- [sql/time_bucket.sql](sql/time_bucket.sql)
- [src/estimate.c](src/estimate.c)
- [src/func_cache.c](src/func_cache.c)
- [src/func_cache.h](src/func_cache.h)
- [src/planner/agg_bookend.c](src/planner/agg_bookend.c)
- [src/time_bucket.c](src/time_bucket.c)
- [src/time_bucket.h](src/time_bucket.h)
- [test/expected/agg_bookends-15.out](test/expected/agg_bookends-15.out)
- [test/expected/agg_bookends-16.out](test/expected/agg_bookends-16.out)
- [test/expected/agg_bookends-17.out](test/expected/agg_bookends-17.out)
- [test/expected/agg_bookends-18.out](test/expected/agg_bookends-18.out)
- [test/expected/append-18.out](test/expected/append-18.out)
- [test/expected/relocate_extension.out](test/expected/relocate_extension.out)
- [test/expected/timestamp-15.out](test/expected/timestamp-15.out)
- [test/expected/timestamp-16.out](test/expected/timestamp-16.out)
- [test/expected/timestamp-17.out](test/expected/timestamp-17.out)
- [test/expected/timestamp-18.out](test/expected/timestamp-18.out)
- [test/sql/agg_bookends.sql.in](test/sql/agg_bookends.sql.in)
- [test/sql/include/agg_bookends_query.sql](test/sql/include/agg_bookends_query.sql)
- [test/sql/relocate_extension.sql](test/sql/relocate_extension.sql)
- [test/sql/timestamp.sql.in](test/sql/timestamp.sql.in)
- [tsl/src/compression/arrow_c_data_interface.h](tsl/src/compression/arrow_c_data_interface.h)
- [tsl/src/nodes/gapfill/gapfill_exec.c](tsl/src/nodes/gapfill/gapfill_exec.c)
- [tsl/src/nodes/gapfill/gapfill_plan.c](tsl/src/nodes/gapfill/gapfill_plan.c)
- [tsl/src/nodes/skip_scan/exec.c](tsl/src/nodes/skip_scan/exec.c)
- [tsl/src/nodes/skip_scan/planner.c](tsl/src/nodes/skip_scan/planner.c)
- [tsl/src/nodes/skip_scan/skip_scan.h](tsl/src/nodes/skip_scan/skip_scan.h)
- [tsl/src/nodes/vector_agg/exec.c](tsl/src/nodes/vector_agg/exec.c)
- [tsl/src/nodes/vector_agg/exec.h](tsl/src/nodes/vector_agg/exec.h)
- [tsl/src/nodes/vector_agg/grouping_policy.h](tsl/src/nodes/vector_agg/grouping_policy.h)
- [tsl/src/nodes/vector_agg/grouping_policy_batch.c](tsl/src/nodes/vector_agg/grouping_policy_batch.c)
- [tsl/src/nodes/vector_agg/grouping_policy_hash.c](tsl/src/nodes/vector_agg/grouping_policy_hash.c)
- [tsl/src/nodes/vector_agg/hashing/CMakeLists.txt](tsl/src/nodes/vector_agg/hashing/CMakeLists.txt)
- [tsl/src/nodes/vector_agg/hashing/batch_hashing_params.h](tsl/src/nodes/vector_agg/hashing/batch_hashing_params.h)
- [tsl/src/nodes/vector_agg/hashing/hash_strategy_common.c](tsl/src/nodes/vector_agg/hashing/hash_strategy_common.c)
- [tsl/src/nodes/vector_agg/hashing/hash_strategy_impl.c](tsl/src/nodes/vector_agg/hashing/hash_strategy_impl.c)
- [tsl/src/nodes/vector_agg/hashing/hash_strategy_impl_single_fixed_key.c](tsl/src/nodes/vector_agg/hashing/hash_strategy_impl_single_fixed_key.c)
- [tsl/src/nodes/vector_agg/hashing/hashing_strategy.h](tsl/src/nodes/vector_agg/hashing/hashing_strategy.h)
- [tsl/src/nodes/vector_agg/hashing/umash_fingerprint_key.h](tsl/src/nodes/vector_agg/hashing/umash_fingerprint_key.h)
- [tsl/src/nodes/vector_agg/vector_slot.h](tsl/src/nodes/vector_agg/vector_slot.h)
- [tsl/test/expected/plan_skip_scan-15.out](tsl/test/expected/plan_skip_scan-15.out)
- [tsl/test/expected/plan_skip_scan-16.out](tsl/test/expected/plan_skip_scan-16.out)
- [tsl/test/expected/plan_skip_scan-17.out](tsl/test/expected/plan_skip_scan-17.out)
- [tsl/test/expected/plan_skip_scan-18.out](tsl/test/expected/plan_skip_scan-18.out)
- [tsl/test/expected/plan_skip_scan_dagg-15.out](tsl/test/expected/plan_skip_scan_dagg-15.out)
- [tsl/test/expected/plan_skip_scan_dagg.out](tsl/test/expected/plan_skip_scan_dagg.out)
- [tsl/test/expected/plan_skip_scan_notnull.out](tsl/test/expected/plan_skip_scan_notnull.out)
- [tsl/test/expected/skip_scan.out](tsl/test/expected/skip_scan.out)
- [tsl/test/expected/skip_scan_dagg.out](tsl/test/expected/skip_scan_dagg.out)
- [tsl/test/expected/vector_agg_expr.out](tsl/test/expected/vector_agg_expr.out)
- [tsl/test/expected/vector_agg_planning-15.out](tsl/test/expected/vector_agg_planning-15.out)
- [tsl/test/expected/vector_agg_planning-16.out](tsl/test/expected/vector_agg_planning-16.out)
- [tsl/test/expected/vector_agg_planning-17.out](tsl/test/expected/vector_agg_planning-17.out)
- [tsl/test/expected/vector_agg_planning-18.out](tsl/test/expected/vector_agg_planning-18.out)
- [tsl/test/expected/vectorized_aggregation.out](tsl/test/expected/vectorized_aggregation.out)
- [tsl/test/shared/expected/gapfill-15.out](tsl/test/shared/expected/gapfill-15.out)
- [tsl/test/shared/expected/gapfill-16.out](tsl/test/shared/expected/gapfill-16.out)
- [tsl/test/shared/expected/gapfill-17.out](tsl/test/shared/expected/gapfill-17.out)
- [tsl/test/shared/expected/gapfill-18.out](tsl/test/shared/expected/gapfill-18.out)
- [tsl/test/shared/expected/gapfill_bug.out](tsl/test/shared/expected/gapfill_bug.out)
- [tsl/test/shared/sql/gapfill.sql.in](tsl/test/shared/sql/gapfill.sql.in)
- [tsl/test/shared/sql/gapfill_bug.sql](tsl/test/shared/sql/gapfill_bug.sql)
- [tsl/test/sql/include/skip_scan_dagg_load_comp_query.sql](tsl/test/sql/include/skip_scan_dagg_load_comp_query.sql)
- [tsl/test/sql/include/skip_scan_dagg_query_ht.sql](tsl/test/sql/include/skip_scan_dagg_query_ht.sql)
- [tsl/test/sql/include/skip_scan_load.sql](tsl/test/sql/include/skip_scan_load.sql)
- [tsl/test/sql/include/skip_scan_load_comp_query.sql](tsl/test/sql/include/skip_scan_load_comp_query.sql)
- [tsl/test/sql/include/skip_scan_query.sql](tsl/test/sql/include/skip_scan_query.sql)
- [tsl/test/sql/include/vector_agg_planning_query.sql](tsl/test/sql/include/vector_agg_planning_query.sql)
- [tsl/test/sql/skip_scan.sql](tsl/test/sql/skip_scan.sql)
- [tsl/test/sql/vector_agg_expr.sql](tsl/test/sql/vector_agg_expr.sql)
- [tsl/test/sql/vector_agg_planning.sql.in](tsl/test/sql/vector_agg_planning.sql.in)
- [tsl/test/sql/vectorized_aggregation.sql](tsl/test/sql/vectorized_aggregation.sql)

</details>



## Purpose and Scope

This page describes TimescaleDB's query optimization techniques related to the `time_bucket()` function and time-based constraints. These optimizations enable efficient chunk exclusion by transforming time bucket comparisons into direct time constraints and constifying stable time expressions at planning time. This page also covers Skip Scans, Vectorized Aggregation, and Gapfill.

For information about chunk exclusion and hypertable expansion, see [Hypertable Expansion and Chunk Pruning](#6.1). For custom plan nodes used during execution, see [Custom Plan Nodes](#6.2).

## Overview

TimescaleDB implements several query optimizations that improve performance for time-series queries:

1.  **Time Bucket Comparison Transformation**: Converts predicates like `time_bucket('1 day', time) < '2020-01-15'` into direct time constraints that enable chunk exclusion
2.  **Timestamptz + Interval Constification**: Evaluates stable expressions like `timestamptz + interval` at planning time when safe to do so
3.  **Chunk Exclusion**: Uses transformed constraints to prune chunks during query planning
4.  **Skip Scans**: Optimizes `DISTINCT ON` queries by skipping over rows that do not contribute to new distinct values, leveraging indexes.
5.  **Vectorized Aggregation**: Accelerates aggregation queries on compressed chunks by processing data in columnar batches.
6.  **Gapfill**: Fills in missing time intervals in time-series data with generated rows, supporting interpolation and `LOCF` (Last Observation Carried Forward).

These optimizations reduce planning time and improve query execution by minimizing the number of chunks that must be scanned and by using more efficient execution strategies.

Sources: [src/planner/expand_hypertable.c:1-50](), [src/planner/planner.c:1-100]()

## Time Bucket Comparison Transformation

### Core Concept

The time bucket comparison transformation converts predicates involving `time_bucket()` function calls into equivalent constraints on the underlying time column. This enables chunk exclusion during query planning.

```mermaid
graph LR
    A["Query with<br/>time_bucket predicate"]
    B["extract_time_bucket_qual"]
    C["transform_time_bucket_comparison"]
    D["Direct time<br/>constraints"]
    E["Chunk Exclusion"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

**Diagram: Time Bucket Transformation Pipeline**

The transformation works by recognizing that if `time_bucket(width, time) OP value`, then we can derive bounds on the `time` column itself.

Sources: [src/planner/expand_hypertable.c:75-475]()

### Key Data Structures

```mermaid
classDiagram
    class TimeBucketInfo {
        +Oid rettype
        +Const* width
        +Node* timeval
        +Oid timetype
        +uint16 numargs
    }
    
    class TimeBucketQual {
        +TimeBucketInfo tb
        +int strategy
        +Const* value
    }
    
    TimeBucketQual --> TimeBucketInfo
```

**Diagram: Time Bucket Data Structures**

-   `TimeBucketInfo`: Stores information about a `time_bucket()` function call including bucket width, time value, and types [src/planner/expand_hypertable.c:379-384]()
-   `TimeBucketQual`: Represents a complete comparison predicate involving `time_bucket()`, including the comparison strategy (e.g., `<`, `>=`) and comparison value [src/planner/expand_hypertable.c:386-390]()

Sources: [src/planner/expand_hypertable.c:379-398]()

### Transformation Algorithm

The transformation process involves several steps:

| Step | Function | Description |
| :--- | :------- | :---------- |
| 1. Detection | `is_time_bucket_function()` | Identifies `time_bucket()` function calls in expressions [src/planner/expand_hypertable.c:78-86]() |
| 2. Parsing | `extract_time_bucket_qual()` | Extracts bucket width, time column, comparison operator, and comparison value [src/planner/expand_hypertable.c:400-474]() |
| 3. Constraint Generation | `generate_time_bucket_constraints()` | Derives lower and upper bounds on the time column [src/planner/expand_hypertable.c:504-700]() |
| 4. Integration | `ts_transform_time_bucket_comparison()` | Applies transformed constraints to the query [src/planner/planner.h:94]() |

**Example Transformation:**

```
Input:  time_bucket('1 day', time) >= '2020-01-10'::timestamptz
Output: time >= '2020-01-10' AND time < '2020-01-11'
```

The transformation recognizes that if a bucket starting at `'2020-01-10'` is included, all times in that bucket (from `'2020-01-10'` to `'2020-01-11'`) must be considered.

Sources: [src/planner/expand_hypertable.c:406-474](), [src/planner/expand_hypertable.c:504-700]()

### Supported Comparison Operators

The optimization supports multiple comparison operators:

| Operator | Strategy | Transformation Logic |
| :------- | :------- | :------------------- |
| `<` | `BTLessStrategyNumber` | Upper bound: bucket start |
| `<=` | `BTLessEqualStrategyNumber` | Upper bound: bucket end |
| `=` | `BTEqualStrategyNumber` | Range: bucket start to bucket end |
| `>=` | `BTGreaterEqualStrategyNumber` | Lower bound: bucket start |
| `>` | `BTGreaterStrategyNumber` | Lower bound: bucket end |

Sources: [src/planner/expand_hypertable.c:470-472]()

### Width Conversion

The bucket width must be converted to an internal representation for constraint generation:

```mermaid
graph TD
    A["Bucket Width<br/>Const*"]
    B{Type?}
    C["Integer Types<br/>INT2/INT4/INT8"]
    D["INTERVALOID"]
    E["const_to_integral_timeval"]
    F["ts_interval_value_to_internal"]
    G["int64 width"]
    
    A --> B
    B -->|Integer| C
    B -->|Interval| D
    C --> E
    D --> F
    E --> G
    F --> G
```

**Diagram: Bucket Width Conversion Flow**

The function `time_bucket_width_to_integral()` handles conversion from various width types (integers or intervals) to a unified `int64` microsecond representation. [src/planner/expand_hypertable.c:476-524]()

Sources: [src/planner/expand_hypertable.c:476-524](), [src/utils.c:225-249]()

## Timestamptz + Interval Constification

### Motivation

PostgreSQL marks operators like `timestamptz + interval` as `STABLE` rather than `IMMUTABLE` because the result can depend on timezone settings. However, when the interval has no month component, the calculation is timezone-independent and can be safely constified at planning time.

### Detection and Validation

```mermaid
graph TD
    A["OpExpr in WHERE clause"]
    B["is_timestamptz_op_interval"]
    C{Valid for<br/>constification?}
    D["constify_timestamptz_op_interval"]
    E["Check interval<br/>has no month"]
    F{Month == 0?}
    G["Evaluate at<br/>planning time"]
    H["Add safety buffer<br/>for day component"]
    I["Return constified<br/>OpExpr"]
    J["Return original<br/>OpExpr"]
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| J
    D --> E
    E --> F
    F -->|Yes| G
    F -->|No| J
    G --> H
    H --> I
```

**Diagram: Timestamptz + Interval Constification Flow**

The pre-check function `is_timestamptz_op_interval()` quickly determines if an expression is a candidate for constification by checking:
-   Expression is an `OpExpr`
-   Result type is `TIMESTAMPTZOID`
-   Two arguments, both `Const`
-   One is `TIMESTAMPTZ`, the other is `INTERVAL`

Sources: [src/planner/expand_hypertable.c:109-133](), [src/planner/expand_hypertable.c:228-377]()

### Supported Operations

The constification supports three operator combinations:

| Expression Pattern | Operator OID | Function |
| :----------------- | :----------- | :------- |
| `timestamptz + interval` | `ts_pl_int` | `timestamptz_pl_interval` |
| `timestamptz - interval` | `ts_mi_int` | `timestamptz_mi_interval` |
| `interval + timestamptz` | `int_pl_ts` | `timestamptz_pl_interval` |

Sources: [src/planner/expand_hypertable.c:273-299]()

### Safety Buffer for Day Components

When an interval contains day components, a safety buffer is added to account for potential timezone differences around daylight saving time transitions:

```c
/*
 * The safety buffer is chosen to be 4 hours because daylight saving time
 * changes seem to be in the range between -1 and 2 hours.
 */
if (add)
    constified_tstz += 4 * USECS_PER_HOUR;
else
    constified_tstz -= 4 * USECS_PER_HOUR;
```

The buffer direction depends on whether the variable is on the left or right side of the comparison and the comparison operator type. [src/planner/expand_hypertable.c:326-360]()

Sources: [src/planner/expand_hypertable.c:326-360]()

## Integration with Query Planning

### Planning Phase Integration

```mermaid
graph TD
    A["timescaledb_planner hook"]
    B["preprocess_query"]
    C["FromExpr with quals"]
    D["ts_constify_now"]
    E["constify_timestamptz_op_interval"]
    F["ts_add_space_constraints"]
    G["ts_plan_expand_hypertable_chunks"]
    H["ts_plan_expand_timebucket_annotate"]
    I["ts_transform_time_bucket_comparison"]
    J["Chunk Exclusion"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

**Diagram: Query Planning Integration**

The optimizations are applied at different stages:
1.  **Preprocessing** (`preprocess_query`): Constifies `now()` and `timestamptz + interval` expressions [src/planner/planner.c:354-482]()
2.  **Hypertable Expansion** (`ts_plan_expand_hypertable_chunks`): Applies chunk exclusion based on constraints [src/planner/expand_hypertable.c:850-1100]()
3.  **Time Bucket Annotation** (`ts_plan_expand_timebucket_annotate`): Marks time bucket expressions for transformation [src/planner/planner.h:93]()
4.  **Comparison Transformation** (`ts_transform_time_bucket_comparison`): Converts time bucket comparisons to time constraints [src/planner/planner.h:94]()

Sources: [src/planner/planner.c:354-482](), [src/planner/expand_hypertable.c:850-1100]()

### Example: Complete Transformation Pipeline

Consider this query:

```sql
SELECT * FROM hypertable 
WHERE time_bucket('1 day', time) >= '2020-01-10'::timestamptz + interval '7 days'
```

**Transformation steps:**

1.  **Constification**: `'2020-01-10'::timestamptz + interval '7 days'` → `'2020-01-17'::timestamptz` [src/planner/expand_hypertable.c:228-377]()
2.  **Time Bucket Transformation**: `time_bucket('1 day', time) >= '2020-01-17'` → `time >= '2020-01-17' AND time < '2020-01-18'` [src/planner/expand_hypertable.c:504-700]()
3.  **Chunk Exclusion**: Only chunks with time ranges overlapping `['2020-01-17', '2020-01-18')` are included

Sources: [src/planner/expand_hypertable.c:228-377](), [src/planner/expand_hypertable.c:504-700]()

## Type Support and Internal Representation

### Time Type Conversion

All time values are converted to an internal `int64` representation in microseconds for uniform handling:

```mermaid
graph TD
    A["Time Value<br/>various types"]
    B{Type?}
    C["INT2/INT4/INT8"]
    D["TIMESTAMPTZ"]
    E["TIMESTAMPOID"]
    F["DATEOID"]
    G["UUIDOID v7"]
    H["ts_time_value_to_internal"]
    I["int64 microseconds"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
```

**Diagram: Time Type Conversion to Internal Representation**

The function `ts_time_value_to_internal()` handles conversions from:
-   Integer types (`INT2`, `INT4`, `INT8`) [src/utils.c:139-148]()
-   Timestamp types (`TIMESTAMP`, `TIMESTAMPTZ`) [src/utils.c:150-161]()
-   Date type (`DATE`) [src/utils.c:163-167]()
-   UUID version 7 (extracts timestamp) [src/utils.c:169-180]()

Sources: [src/utils.c:136-223](), [src/planner/expand_hypertable.c:135-189]()

### Reverse Conversion

The reverse operation `integral_timeval_to_const()` converts the internal `int64` representation back to a `Const` node of the appropriate type:

| Target Type | Conversion Function | Special Handling |
| :---------- | :------------------ | :--------------- |
| `INT2`/`INT4`/`INT8` | Direct cast | Check bounds [src/planner/expand_hypertable.c:140-150]() |
| `DATEOID` | `DateADTGetDatum` | - [src/planner/expand_hypertable.c:152-155]() |
| `TIMESTAMPOID` | `TimestampGetDatum` | - [src/planner/expand_hypertable.c:157-160]() |
| `TIMESTAMPTZOID` | `TimestampTzGetDatum` | - [src/planner/expand_hypertable.c:162-165]() |
| `UUIDOID` | `ts_create_uuid_v7_from_timestamptz` | Restrict to UNIX epoch minimum [src/planner/expand_hypertable.c:167-180]() |

Sources: [src/planner/expand_hypertable.c:135-189](), [src/utils.c:346-387]()

## Control Flow in Chunk Exclusion

### Restriction Generation

```mermaid
graph TD
    A["CollectQualCtx"]
    B["Collect WHERE clauses"]
    C["Extract time constraints"]
    D["Transform time_bucket"]
    E["Build HypertableRestrictInfo"]
    F["Evaluate against<br/>chunk ranges"]
    G{Chunk<br/>excluded?}
    H["Include chunk"]
    I["Skip chunk"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|No| H
    G -->|Yes| I
```

**Diagram: Chunk Exclusion via Restriction Info**

The `CollectQualCtx` structure is used during hypertable expansion to gather all relevant WHERE clause constraints. These constraints are then evaluated against each chunk's dimension slices to determine if the chunk can be excluded from the query plan. [src/planner/expand_hypertable.c:66-77](), [src/planner/expand_hypertable.c:850-950]()

Sources: [src/planner/expand_hypertable.c:66-77](), [src/planner/expand_hypertable.c:850-950]()

## Skip Scans

Skip Scans are a custom plan node (`SkipScan`) designed to optimize queries that use `DISTINCT ON` or `FIRST/LAST` aggregates, especially when combined with `ORDER BY` clauses on indexed columns. This optimization allows the planner to "skip" over rows that are guaranteed not to produce new distinct values, significantly reducing the number of rows processed.

### Core Concept

When a query requests distinct values of a column (or `FIRST/LAST` aggregates which implicitly require distinctness on the ordering column), and an index exists on that column, a `SkipScan` can be used. Instead of scanning all rows and then filtering for distinctness, the `SkipScan` iteratively seeks the next distinct value using the index.

```mermaid
graph TD
    A["Query with DISTINCT ON / FIRST/LAST"]
    B["PlannerInfo (root)"]
    C["_skip_scan_init()"]
    D["skip_scan_plan_create()"]
    E["IndexScan / IndexOnlyScan / ColumnarScan"]
    F["SkipScan (CustomScan)"]
    G["Execute SkipScan"]
    H["Fetch next distinct value"]
    I["Return result"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Diagram: Skip Scan Planning and Execution Flow**

The `_skip_scan_init()` function registers the custom scan methods for `SkipScan`. [tsl/src/nodes/skip_scan/planner.c:114-117]() The `skip_scan_plan_create()` function is responsible for constructing the `SkipScan` plan node. [tsl/src/nodes/skip_scan/planner.c:147-150]()

### Key Data Structures

-   `SkipKeyInfo`: Stores information about each column used for skipping, including the index clause, attribute numbers, and comparison operators. [tsl/src/nodes/skip_scan/planner.c:39-71]()
-   `SkipScanPath`: Represents a custom path for `SkipScan` during planning, holding the underlying `IndexPath` and `SkipKeyInfo`. [tsl/src/nodes/skip_scan/planner.c:73-83]()
-   `CustomScanMethods`: Defines the functions for creating and executing the `SkipScan` node. [tsl/src/nodes/skip_scan/planner.c:108-111]()

### Planning and Execution

1.  **Detection**: The PostgreSQL planner, augmented by TimescaleDB's hooks, identifies queries that can benefit from `SkipScan`. This typically involves `DISTINCT ON` clauses or `FIRST/LAST` aggregates on indexed columns.
2.  **Path Generation**: If a `SkipScan` is deemed beneficial, a `SkipScanPath` is generated. This path wraps an `IndexPath` (or `ColumnarScan` wrapping an `IndexPath` for compressed data) that will be used to find the distinct values. [tsl/src/nodes/skip_scan/planner.c:73-83]()
3.  **Plan Creation**: The `skip_scan_plan_create()` function creates the `CustomScan` node for `SkipScan`. It sets up the underlying index scan and populates the `SkipScan` node with `SkipKeyInfo` for each distinct column. [tsl/src/nodes/skip_scan/planner.c:147-220]()
4.  **Execution**: During execution, the `tsl_skip_scan_state_create()` function initializes the `SkipScanState`. [tsl/src/nodes/skip_scan/planner.c:110]() The `SkipScan` executor (`tsl_skip_scan_exec()`) then repeatedly calls the underlying index scan, but with modified scan keys. After fetching a row, it updates the scan keys to seek the *next* value greater than the current distinct value, effectively skipping all intermediate rows. [tsl/src/nodes/skip_scan/exec.c:1-1000]()

### `FIRST/LAST` Aggregates

The `FIRST()` and `LAST()` aggregate functions are optimized using a similar mechanism. When these aggregates are detected, the planner attempts to replace them with subqueries that use `ORDER BY` and `LIMIT 1` on the relevant column. If an index exists, this subquery can be efficiently executed using an index scan, potentially enhanced by `SkipScan` if multiple `FIRST/LAST` aggregates are present.

The `ts_preprocess_first_last_aggregates()` function is the entry point for this optimization, which is called during the `UPPERREL_GROUP_AGG` stage of planning. [src/planner/agg_bookend.c:226-227]() It identifies `FIRST/LAST` aggregates and builds a `MinMaxAggPath` (reusing PostgreSQL's `MinMaxAggPath` infrastructure) to represent the optimized plan. [src/planner/agg_bookend.c:238-239]() The `mutate_aggref_node()` function then replaces the `Aggref` nodes in the target list with `Param` nodes that will receive the results from the optimized subqueries. [src/planner/agg_bookend.c:95-123]()

Sources: [tsl/src/nodes/skip_scan/planner.c:1-220](), [tsl/src/nodes/skip_scan/exec.c:1-1000](), [src/planner/agg_bookend.c:1-240](), [tsl/test/expected/skip_scan.out:1-1000](), [tsl/test/expected/plan_skip_scan-15.out:1-1000]()

## Vectorized Aggregation

Vectorized aggregation is a performance optimization for queries involving aggregate functions on compressed hypertables. Instead of decompressing data row-by-row and then aggregating, this feature processes data in columnar batches, leading to significant speedups.

### Core Concept

When querying compressed chunks, TimescaleDB can leverage the columnar storage format. For certain aggregate functions (e.g., `SUM`, `COUNT`, `AVG`), the aggregation can be performed directly on compressed or partially decompressed columnar data, often without materializing full rows. This is achieved through a `VectorAgg` custom scan node.

```mermaid
graph TD
    A["Query with Aggregates on Compressed Hypertable"]
    B["Planner"]
    C["ColumnarScan (CustomScan)"]
    D["VectorAgg (CustomScan)"]
    E["CompressedBatch"]
    F["DecompressContext"]
    G["GroupingPolicy (Batch/Hash)"]
    H["Aggregate Function (vectorized)"]
    I["Result (partial aggregates)"]
    J["Finalize Aggregate"]
    K["Final Result"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

**Diagram: Vectorized Aggregation Flow**

The `VectorAgg` node is a `CustomScan` that sits on top of a `ColumnarScan`. [tsl/test/expected/vectorized_aggregation.out:58-60]() The `ColumnarScan` provides data in `CompressedBatch`es, which are then processed by the `VectorAgg` node. [tsl/src/nodes/vector_agg/exec.c:26-32]()

### Key Components

-   **`VectorAgg` Node**: A custom scan node (`T_CustomScan`) that performs vectorized aggregation. It receives columnar batches from its child `ColumnarScan` and applies vectorized aggregate functions. [tsl/src/nodes/vector_agg/exec.c:28]()
-   **`ColumnarScan` Node**: The child node of `VectorAgg`, responsible for reading data from compressed chunks and providing it in a columnar format. [tsl/src/nodes/columnar_scan/columnar_scan.h]()
-   **`DecompressContext`**: Manages the decompression of columnar data within a batch. [tsl/src/nodes/vector_agg/exec.c:39]()
-   **`CompressedBatch`**: Represents a batch of columnar data, potentially still compressed. [tsl/src/nodes/columnar_scan/compressed_batch.h]()
-   **`GroupingPolicy`**: Determines how rows are grouped for aggregation.
    -   `grouping_policy_batch`: Used when no `GROUP BY` clause is present or when grouping by a `segmentby` column, allowing aggregation over entire batches. [tsl/src/nodes/vector_agg/grouping_policy_batch.c:1-1000]()
    -   `grouping_policy_hash`: Used for `GROUP BY` clauses on other columns, employing a hash table to accumulate aggregates for different groups. [tsl/src/nodes/vector_agg/grouping_policy_hash.c:1-112]()
-   **Vectorized Aggregate Functions**: Specialized implementations of aggregate functions that operate on entire vectors (columns) of data rather than individual rows. These are defined within the `VectorAggDef` structure. [tsl/src/nodes/vector_agg/plan.h]()

### Execution Details

1.  **Initialization**: The `VectorAgg` node is initialized, setting up the `DecompressContext` and the appropriate `GroupingPolicy` based on the query's `GROUP BY` clause. [tsl/src/nodes/vector_agg/exec.c:223-232]()
2.  **Batch Processing**: The `VectorAgg` node repeatedly requests `CompressedBatch`es from its `ColumnarScan` child.
3.  **Filtering**: If `WHERE` clauses are present, `VectorAgg` applies vector-aware filters to the columnar data, potentially skipping entire segments or rows within a batch. [tsl/src/nodes/vector_agg/exec.c:39-40]()
4.  **Aggregation**: The `compute_single_aggregate()` function iterates through the filtered rows in the batch and calls the vectorized aggregate functions. These functions update the aggregate states for each group. [tsl/src/nodes/vector_agg/grouping_policy_hash.c:132-233]()
5.  **Result Generation**: Once all batches are processed, the `VectorAgg` node produces partial aggregate results, which are then combined by a `Finalize Aggregate` node (a standard PostgreSQL node) to produce the final query result. [tsl/test/expected/vectorized_aggregation.out:55-57]()

Sources: [tsl/src/nodes/vector_agg/exec.c:1-1000](), [tsl/src/nodes/vector_agg/grouping_policy_hash.c:1-1000](), [tsl/src/nodes/vector_agg/grouping_policy_batch.c:1-1000](), [tsl/test/expected/vectorized_aggregation.out:1-1000]()

## Gapfill

Gapfill is a TimescaleDB feature that allows users to fill in missing time intervals in time-series data. This is particularly useful for visualizing continuous data or performing calculations that assume a complete time series.

### Core Concept

The `time_bucket_gapfill()` function, when used in conjunction with `GROUP BY` and `ORDER BY` clauses, generates rows for time buckets that have no data in the underlying table. It can also apply interpolation or Last Observation Carried Forward (LOCF) to fill values in other columns for these generated rows.

```mermaid
graph TD
    A["Query with time_bucket_gapfill()"]
    B["Planner"]
    C["GapFill (CustomScan)"]
    D["Subplan (e.g., GroupAggregate)"]
    E["Raw Data (from hypertable)"]
    F["Generated Time Buckets"]
    G["Interpolation / LOCF Logic"]
    H["Output (filled time series)"]

    A --> B
    B --> C
    C --> D
    D --> E
    C --> F
    C --> G
    G --> H
```

**Diagram: Gapfill Planning and Execution Flow**

The `GapFill` node is a `CustomScan` that wraps the original query's subplan. [tsl/src/nodes/gapfill/gapfill_exec.c:230-236]() It intercepts the results from the subplan, identifies gaps in the time series, and generates new rows to fill those gaps.

### Key Data Structures and Functions

-   **`GapFillState`**: The execution state for the `GapFill` custom scan node. It holds information about the time bucket arguments, start/end times, and the state for each column (grouping, interpolation, LOCF). [tsl/src/nodes/gapfill/gapfill_exec.c:230-236]()
-   **`GapFillColumnState`**: Base structure for managing the state of individual columns during gapfilling. Subtypes include `GapFillGroupColumnState`, `GapFillInterpolateColumnState`, and `GapFillLocfColumnState`. [tsl/src/nodes/gapfill/gapfill_exec.c:47-50]()
-   **`gapfill_begin()` / `gapfill_exec()` / `gapfill_end()`**: Standard custom scan execution methods. `gapfill_exec()` is the core function that fetches tuples from the subplan, detects gaps, generates gap tuples, and applies fill strategies. [tsl/src/nodes/gapfill/gapfill_exec.c:58-62]()
-   **`gapfill_datum_get_internal()` / `gapfill_internal_get_datum()`**: Functions to convert time values to and from an internal `int64` representation, similar to other time-based optimizations. [tsl/src/nodes/gapfill/gapfill_exec.c:86-143]()
-   **`gapfill_state_gaptuple_create()`**: Creates a new `TupleTableSlot` for a generated gap row. [tsl/src/nodes/gapfill/gapfill_exec.c:63]()
-   **`gapfill_is_group_column()`**: Determines if a column is part of the `GROUP BY` clause, which affects how its values are handled in gap rows. [tsl/src/nodes/gapfill/gapfill_exec.c:71]()

### Gapfill Strategies

TimescaleDB supports different strategies for filling values in the generated gap rows:

-   **`NULL`**: By default, non-grouping columns in generated gap rows will have `NULL` values.
-   **`LOCF` (Last Observation Carried Forward)**: The `locf()` aggregate function can be used to carry forward the last observed non-NULL value from the previous time bucket. [tsl/src/nodes/gapfill/locf.h]()
-   **Interpolation**: The `interpolate()` aggregate function can be used to linearly interpolate values between observed data points. [tsl/src/nodes/gapfill/interpolate.h]()

The `gapfill_state_initialize_columns()` function sets up the appropriate `GapFillColumnState` for each column based on the aggregate functions used in the query. [tsl/src/nodes/gapfill/gapfill_exec.c:69]()

Sources: [tsl/src/nodes/gapfill/gapfill_exec.c:1-1000](), [tsl/src/nodes/gapfill/gapfill_plan.c:1-1000](), [tsl/test/shared/sql/gapfill.sql.in:1-1000](), [tsl/test/shared/expected/gapfill-15.out:1-1000]()

## Implementation Functions Reference

### Key Functions by Category

**Time Bucket Detection and Parsing:**

| Function | Location | Purpose |
| :------- | :------- | :------ |
| `is_time_bucket_function()` | [src/planner/expand_hypertable.c:78-86]() | Detects if an expression is a `time_bucket()` call |
| `extract_time_bucket_qual()` | [src/planner/expand_hypertable.c:400-474]() | Parses `time_bucket()` comparison into components |
| `time_bucket_width_to_integral()` | [src/planner/expand_hypertable.c:476-524]() | Converts bucket width to internal representation |

**Constification:**

| Function | Location | Purpose |
| :------- | :------- | :------ |
| `is_timestamptz_op_interval()` | [src/planner/expand_hypertable.c:109-133]() | Pre-check for constification eligibility |
| `constify_timestamptz_op_interval()` | [src/planner/expand_hypertable.c:228-377]() | Performs constification of timestamp operations |

**Transformation and Integration:**

| Function | Location | Purpose |
| :------- | :------- | :------ |
| `ts_transform_time_bucket_comparison()` | [src/planner/planner.h:94]() | Main entry point for time bucket transformation |
| `ts_plan_expand_timebucket_annotate()` | [src/planner/planner.h:93]() | Annotates time bucket expressions during planning |

**Time Utilities:**

| Function | Location | Purpose |
| :------- | :------- | :------ |
| `ts_time_value_to_internal()` | [src/utils.c:139-223]() | Converts time values to internal int64 |
| `ts_internal_to_time_value()` | [src/utils.c:346-387]() | Converts internal int64 to time values |
| `ts_interval_value_to_internal()` | [src/utils.c:225-249]() | Converts intervals to internal int64 |

**Skip Scan:**

| Function | Location | Purpose |
| :------- | :------- | :------ |
| `_skip_scan_init()` | [tsl/src/nodes/skip_scan/planner.c:114-117]() | Registers custom scan methods for SkipScan |
| `skip_scan_plan_create()` | [tsl/src/nodes/skip_scan/planner.c:147-150]() | Creates the SkipScan plan node |
| `tsl_skip_scan_state_create()` | [tsl/src/nodes/skip_scan/planner.c:110]() | Initializes the SkipScan execution state |
| `tsl_skip_scan_exec()` | [tsl/src/nodes/skip_scan/exec.c:1-1000]() | Executes the SkipScan, fetching distinct rows |
| `ts_preprocess_first_last_aggregates()` | [src/planner/agg_bookend.c:226-227]() | Optimizes FIRST/LAST aggregates |

**Vectorized Aggregation:**

| Function | Location | Purpose |
| :------- | :------- | :------ |
| `create_grouping_policy_hash()` | [tsl/src/nodes/vector_agg/grouping_policy_hash.c:48-112]() | Creates a hash-based grouping policy |
| `gp_hash_add_batch()` | [tsl/src/nodes/vector_agg/grouping_policy_hash.c:235-240]() | Adds a batch of data to the hash grouping policy |
| `compute_single_aggregate()` | [tsl/src/nodes/vector_agg/grouping_policy_hash.c:132-233]() | Performs vectorized aggregation for a single aggregate |
| `columnar_result_set_row()` | [tsl/src/nodes/vector_agg/exec.c:133-221]() | Sets a row value in a columnar result buffer |

**Gapfill:**

| Function | Location | Purpose |
| :------- | :------- | :------ |
| `gapfill_state_create()` | [tsl/src/nodes/gapfill/gapfill_exec.c:230-241]() | Creates the GapFill custom scan state |
| `gapfill_exec()` | [tsl/src/nodes/gapfill/gapfill_exec.c:62]() | Main execution function for GapFill |
| `gapfill_datum_get_internal()` | [tsl/src/nodes/gapfill/gapfill_exec.c:86-113]() | Converts Datum to internal int64 for gapfill |
| `gapfill_internal_get_datum()` | [tsl/src/nodes/gapfill/gapfill_exec.c:119-143]() | Converts internal int64 to Datum for gapfill |

Sources: [src/planner/expand_hypertable.c:1-900](), [src/utils.c:136-472](), [src/planner/planner.h:90-98](), [tsl/src/nodes/skip_scan/planner.c:1-220](), [tsl/src/nodes/skip_scan/exec.c:1-1000](), [src/planner/agg_bookend.c:1-240](), [tsl/src/nodes/vector_agg/exec.c:1-1000](), [tsl/src/nodes/vector_agg/grouping_policy_hash.c:1-1000](), [tsl/src/nodes/gapfill/gapfill_exec.c:1-1000]()

## Configuration and Control

### GUC Parameters

The time bucket and query optimizations are controlled by several GUC parameters:

| GUC Parameter | Default | Effect |
| :------------ | :------ | :----- |
| `timescaledb.enable_optimizations` | `on` | Master switch for all query optimizations |
| `timescaledb.enable_constraint_exclusion` | `on` | Enables chunk exclusion optimizations |
| `timescaledb.enable_now_constify` | `on` | Enables constification of `now()` expressions |
| `timescaledb.enable_skip_scan` | `on` | Enables the Skip Scan optimization |
| `timescaledb.enable_vector_agg` | `on` | Enables vectorized aggregation on compressed chunks |

When `timescaledb.enable_optimizations` is disabled, the time bucket transformation and constification logic is skipped, falling back to PostgreSQL's standard behavior.

Sources: [src/planner/planner.c:360-385](), [src/guc.h]()

## Performance Characteristics

The optimizations provide several performance benefits:

1.  **Planning Time Reduction**: By enabling early chunk exclusion, fewer chunks need detailed statistics gathering.
2.  **Execution Time Reduction**: Fewer chunks to scan means less data access and processing. Skip Scans and Vectorized Aggregation further reduce execution time by processing data more efficiently.
3.  **Index Utilization**: Transformed time constraints can better utilize indexes on the time column. Skip Scans directly leverage indexes for faster distinct value retrieval.

However, the transformation itself adds some planning overhead, which is negligible compared to the benefits for queries touching large numbers of chunks.

Sources: [src/planner/expand_hypertable.c:1-21](), [test/expected/plan_expand_hypertable-15.out:1-200]()

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9458](.unreleased/pr_9458)
- [sql/chunk_constraint.sql](sql/chunk_constraint.sql)
- [sql/util_internal_table_ddl.sql](sql/util_internal_table_ddl.sql)
- [sql/util_time.sql](sql/util_time.sql)
- [src/time_utils.c](src/time_utils.c)
- [src/time_utils.h](src/time_utils.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [test/expected/constraint.out](test/expected/constraint.out)
- [test/expected/partitioning.out](test/expected/partitioning.out)
- [test/expected/util.out](test/expected/util.out)
- [test/sql/constraint.sql](test/sql/constraint.sql)
- [test/sql/partitioning.sql](test/sql/partitioning.sql)
- [test/sql/util.sql](test/sql/util.sql)
- [test/src/test_time_utils.c](test/src/test_time_utils.c)
- [tsl/src/bgw_policy/policy_utils.c](tsl/src/bgw_policy/policy_utils.c)
- [tsl/src/bgw_policy/policy_utils.h](tsl/src/bgw_policy/policy_utils.h)
- [tsl/src/continuous_aggs/finalize.h](tsl/src/continuous_aggs/finalize.h)

</details>



This page documents various utility functions within the TimescaleDB codebase that provide common services such as time handling, size calculations, and other helper operations. These functions are crucial for maintaining consistency and efficiency across different TimescaleDB features.

This is a PARENT page. For detailed information on specific utility categories, please refer to the child pages:
- [Time Conversions and Internal Representation](#7.1) — Explains `ts_time_value_to_internal`, the `int64` microsecond representation, and interval conversions.
- [Time Bucket Functions](#7.2) — Documents `time_bucket`, time bucket comparisons, and bucketing strategies.
- [Relation Size and Statistics Functions](#7.3) — Documents `ts_relation_size`, `ts_hypertable_approximate_size`, and other size calculation functions.

## Overview of Utilities

The utility functions in TimescaleDB serve several key purposes:

1.  **Time Management**: Centralized handling of time values, including conversions between various PostgreSQL time types and TimescaleDB's internal `int64` microsecond representation. This ensures consistent time-based partitioning, aggregation, and policy execution.
2.  **Size and Statistics**: Functions to calculate the size of relations (tables, indexes) and hypertables, providing insights into storage usage and aiding in capacity planning.
3.  **General Helpers**: A collection of miscellaneous helper functions for tasks like string manipulation, type coercion, and PostgreSQL catalog lookups.

These utilities are primarily implemented in `src/utils.c` [src/utils.c:1-1002]() and `src/time_utils.c` [src/time_utils.c:1-300](), with corresponding header files `src/utils.h` [src/utils.h:1-177]() and `src/time_utils.h` [src/time_utils.h:1-113](). Many are exposed as SQL functions for user interaction.

### Utility Function Categories

The following diagram illustrates the main categories of utility functions and their high-level interactions within TimescaleDB.

```mermaid
graph TD
    A[TimescaleDB Core] --> B{Utility Functions}

    B --> C1[Time Handling]
    B --> C2[Size & Statistics]
    B --> C3[General Helpers]

    C1 --> C1a[Time Conversions]
    C1 --> C1b[Time Bucketing]
    C1 --> C1c[Interval Operations]

    C2 --> C2a[Relation Size]
    C2 --> C2b[Hypertable Size]

    C3 --> C3a[Type Coercion]
    C3 --> C3b[Catalog Lookups]
    C3 --> C3c[Error Handling]

    C1a -- "Internal int64 µs" --> D1[Hypertables]
    C1b -- "Bucket boundaries" --> D2[Continuous Aggregates]
    C1c -- "Policy intervals" --> D3[Policies]
    C2a -- "Storage metrics" --> D4[Monitoring]
    C2b -- "Storage metrics" --> D4
    C3a -- "Data type flexibility" --> D1
    C3b -- "Metadata access" --> D1
    C3c -- "Robustness" --> A

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#bbf,stroke:#333,stroke-width:2px
    style C3 fill:#bfb,stroke:#333,stroke-width:2px
```
Sources: [src/utils.c:1-1002](), [src/utils.h:1-177](), [src/time_utils.c:1-300](), [src/time_utils.h:1-113]()

## Time Handling Utilities

TimescaleDB's time handling utilities provide a robust and consistent way to manage time-series data across various PostgreSQL data types. This system is fundamental to features like hypertable partitioning, continuous aggregates, and data retention policies.

For a detailed explanation of how time values are converted and represented internally, see [Time Conversions and Internal Representation](#7.1).
For information on functions related to grouping data into time intervals, see [Time Bucket Functions](#7.2).

Sources: [src/utils.c:45-53](), [src/time_utils.h:59-61]()

## Relation Size and Statistics Functions

TimescaleDB provides functions to query the size and other statistics of hypertables and their underlying chunks. These functions are essential for monitoring storage usage, understanding data distribution, and optimizing database performance.

For a comprehensive guide to these functions, see [Relation Size and Statistics Functions](#7.3).

Sources: [src/utils.h:108-110]()

---

# Page: Time Conversions and Internal Representation

# Time Conversions and Internal Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9458](.unreleased/pr_9458)
- [sql/chunk_constraint.sql](sql/chunk_constraint.sql)
- [sql/util_internal_table_ddl.sql](sql/util_internal_table_ddl.sql)
- [sql/util_time.sql](sql/util_time.sql)
- [sql/uuidv7.sql](sql/uuidv7.sql)
- [src/bgw/timer.c](src/bgw/timer.c)
- [src/bgw/timer.h](src/bgw/timer.h)
- [src/time_utils.c](src/time_utils.c)
- [src/time_utils.h](src/time_utils.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [src/uuid.c](src/uuid.c)
- [src/uuid.h](src/uuid.h)
- [test/expected/c_unit_tests.out](test/expected/c_unit_tests.out)
- [test/expected/constraint.out](test/expected/constraint.out)
- [test/expected/partitioning.out](test/expected/partitioning.out)
- [test/expected/test_utils.out](test/expected/test_utils.out)
- [test/expected/util.out](test/expected/util.out)
- [test/expected/uuid.out](test/expected/uuid.out)
- [test/sql/c_unit_tests.sql](test/sql/c_unit_tests.sql)
- [test/sql/constraint.sql](test/sql/constraint.sql)
- [test/sql/partitioning.sql](test/sql/partitioning.sql)
- [test/sql/test_utils.sql](test/sql/test_utils.sql)
- [test/sql/util.sql](test/sql/util.sql)
- [test/sql/uuid.sql](test/sql/uuid.sql)
- [test/src/CMakeLists.txt](test/src/CMakeLists.txt)
- [test/src/bgw/params.h](test/src/bgw/params.h)
- [test/src/test_time_to_internal.c](test/src/test_time_to_internal.c)
- [test/src/test_time_utils.c](test/src/test_time_utils.c)
- [test/src/test_utils.c](test/src/test_utils.c)
- [test/src/test_utils.h](test/src/test_utils.h)
- [tsl/src/bgw_policy/policy_utils.c](tsl/src/bgw_policy/policy_utils.c)
- [tsl/src/bgw_policy/policy_utils.h](tsl/src/bgw_policy/policy_utils.h)
- [tsl/src/continuous_aggs/finalize.h](tsl/src/continuous_aggs/finalize.h)
- [tsl/test/expected/cagg_uuid.out](tsl/test/expected/cagg_uuid.out)
- [tsl/test/expected/compression_uuid.out](tsl/test/expected/compression_uuid.out)
- [tsl/test/expected/vector_agg_uuid.out](tsl/test/expected/vector_agg_uuid.out)
- [tsl/test/sql/cagg_uuid.sql](tsl/test/sql/cagg_uuid.sql)
- [tsl/test/sql/compression_uuid.sql](tsl/test/sql/compression_uuid.sql)
- [tsl/test/sql/vector_agg_uuid.sql](tsl/test/sql/vector_agg_uuid.sql)

</details>





## Purpose and Scope

This page documents TimescaleDB's internal time representation system and the conversion functions that translate between PostgreSQL time types and the internal format. TimescaleDB normalizes all time values to a single int64 microsecond representation for efficient storage in catalog tables, chunk boundary calculations, and time-based comparisons.

For information about time bucketing and bucketing functions used in continuous aggregates and query optimization, see page 7.2 (Time Bucket Functions).

---

## Internal Time Representation

TimescaleDB stores all time values internally as **int64 microseconds relative to the Unix epoch** (1970-01-01 00:00:00 UTC). This unified representation allows:

- Consistent storage in catalog tables regardless of the hypertable's time column type
- Efficient chunk boundary comparisons and overlap detection
- Simplified dimension slice calculations
- Type-agnostic time arithmetic in internal code

| Aspect | Details |
|--------|---------|
| **Internal Type** | `int64` |
| **Unit** | Microseconds |
| **Epoch** | Unix epoch (1970-01-01 00:00:00 UTC) |
| **Range** | Approximately -292,000 years to +292,000 years from Unix epoch |
| **Special Values** | `TS_TIME_NOBEGIN` (PG_INT64_MIN) and `TS_TIME_NOEND` (PG_INT64_MAX) for infinity |

Sources: [src/utils.c:139-223](), [src/utils.h:94-95]()

---

## Epoch Difference and Constants

PostgreSQL's timestamp types use the **PostgreSQL epoch (2000-01-01 00:00:00 UTC)** as their base, while TimescaleDB uses the **Unix epoch (1970-01-01 00:00:00 UTC)**. Conversion requires adjusting by this difference.

```mermaid
graph LR
    PG_TS["PostgreSQL TIMESTAMPTZ<br/>(microseconds from 2000-01-01)"]
    INTERNAL["Internal int64<br/>(microseconds from 1970-01-01)"]
    UNIX_TS["Unix Timestamp<br/>(seconds from 1970-01-01)"]
    
    PG_TS -->|"+ TS_EPOCH_DIFF_MICROSECONDS"| INTERNAL
    INTERNAL -->|"- TS_EPOCH_DIFF_MICROSECONDS"| PG_TS
    INTERNAL -->|"÷ 1,000,000"| UNIX_TS
```

### Key Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `TS_EPOCH_DIFF_MICROSECONDS` | 946,684,800,000,000 μs | Difference between PG epoch (2000) and Unix epoch (1970): 30 years |
| `TS_TIMESTAMP_MIN` | Minimum valid timestamp | Lower bound for timestamp conversions |
| `TS_TIMESTAMP_END` | Maximum valid timestamp | Upper bound for timestamp conversions |
| `USECS_PER_DAY` | 86,400,000,000 μs | Microseconds in one day |
| `USECS_PER_HOUR` | 3,600,000,000 μs | Microseconds in one hour |
| `USECS_PER_MINUTE` | 60,000,000 μs | Microseconds in one minute |
| `USECS_PER_SEC` | 1,000,000 μs | Microseconds in one second |

Sources: [src/utils.c:66-86](), [src/utils.c:96-117]()

---

## Supported Time Types

TimescaleDB supports the following PostgreSQL types as time dimensions, each with specific conversion behavior:

### Time Type Conversion Matrix

```mermaid
graph TB
    subgraph "PostgreSQL Types"
        TSTZ["TIMESTAMPTZ"]
        TS["TIMESTAMP"]
        DATE["DATE"]
        INT8["BIGINT"]
        INT4["INTEGER"]
        INT2["SMALLINT"]
        INTERVAL["INTERVAL"]
        UUID["UUID (v7 only)"]
    end
    
    subgraph "Internal Representation"
        INTERNAL["int64 microseconds<br/>Unix epoch"]
    end
    
    TSTZ -->|"ts_time_value_to_internal"| INTERNAL
    TS -->|"ts_time_value_to_internal"| INTERNAL
    DATE -->|"date → timestamp → internal"| INTERNAL
    INT8 -->|"direct cast"| INTERNAL
    INT4 -->|"cast to int64"| INTERNAL
    INT2 -->|"cast to int64"| INTERNAL
    INTERVAL -->|"extract time + days"| INTERNAL
    UUID -->|"extract unixtime_ms × 1000"| INTERNAL
    
    INTERNAL -->|"ts_internal_to_time_value"| TSTZ
    INTERNAL -->|"ts_internal_to_time_value"| TS
    INTERNAL -->|"internal → timestamp → date"| DATE
    INTERNAL -->|"direct cast"| INT8
    INTERNAL -->|"cast from int64"| INT4
    INTERNAL -->|"cast from int64"| INT2
    INTERNAL -->|"ts_internal_to_interval_value"| INTERVAL
    INTERNAL -->|"create v7 UUID"| UUID
```

### Type-Specific Behavior

| Type | Conversion Method | Special Handling |
|------|-------------------|------------------|
| **TIMESTAMPTZ** | Add `TS_EPOCH_DIFF_MICROSECONDS` to convert from PG epoch to Unix epoch | Supports `-infinity` and `+infinity` |
| **TIMESTAMP** | Same as TIMESTAMPTZ (timezone ignored) | Treats as UTC |
| **DATE** | Convert to TIMESTAMP, then to internal | Supports `-infinity` and `+infinity` |
| **BIGINT** | Direct cast to int64 | No infinity support; min/max are literal values |
| **INTEGER** | Cast to int64 | No infinity support |
| **SMALLINT** | Cast to int64 | No infinity support |
| **INTERVAL** | Extract `time + (day * USECS_PER_DAY)` | Month component must be 0 (error if non-zero) |
| **UUID** | Extract 48-bit unix_time_ms, multiply by 1000 | Only version 7 UUIDs supported |

Sources: [src/utils.c:139-223](), [src/utils.c:172-222]()

---

## Core Conversion Functions

### Conversion Function Architecture

```mermaid
graph TB
    subgraph "SQL Layer"
        SQL_TO_INTERNAL["_timescaledb_functions.time_to_internal()"]
        SQL_TO_UNIX["_timescaledb_functions.to_unix_microseconds()"]
        SQL_FROM_UNIX["_timescaledb_functions.to_timestamp()"]
        SQL_TO_DATE["_timescaledb_functions.to_date()"]
        SQL_TO_INTERVAL["_timescaledb_functions.to_interval()"]
    end
    
    subgraph "C API Layer"
        TO_INTERNAL["ts_time_value_to_internal()<br/>[src/utils.c:157]"]
        TO_INTERNAL_INF["ts_time_value_to_internal_or_infinite()<br/>[src/utils.c:268]"]
        INTERVAL_TO_INT["ts_interval_value_to_internal()<br/>[src/utils.c:254]"]
        FROM_INTERNAL["ts_internal_to_time_value()<br/>[src/utils.c:346]"]
        FROM_INTERNAL_INT64["ts_internal_to_time_int64()<br/>[src/utils.c:389]"]
        FROM_INTERVAL["ts_internal_to_interval_value()<br/>[src/utils.c:454]"]
    end
    
    subgraph "Low-Level Converters"
        PG_TO_UNIX["ts_pg_timestamp_to_unix_microseconds()<br/>[src/utils.c:66]"]
        UNIX_TO_PG["ts_pg_unix_microseconds_to_timestamp()<br/>[src/utils.c:103]"]
        UNIX_TO_DATE["ts_pg_unix_microseconds_to_date()<br/>[src/utils.c:134]"]
        INTEGER_TO_INT["ts_integer_to_internal()<br/>[src/utils.c:251]"]
    end
    
    SQL_TO_INTERNAL --> TO_INTERNAL
    SQL_TO_UNIX --> PG_TO_UNIX
    SQL_FROM_UNIX --> UNIX_TO_PG
    SQL_TO_DATE --> UNIX_TO_DATE
    SQL_TO_INTERVAL --> FROM_INTERVAL
    
    TO_INTERNAL --> PG_TO_UNIX
    TO_INTERNAL --> INTEGER_TO_INT
    FROM_INTERNAL --> UNIX_TO_PG
    FROM_INTERNAL --> UNIX_TO_DATE
    INTERVAL_TO_INT --> INTEGER_TO_INT
```

### Primary Conversion Functions

#### `ts_time_value_to_internal()`

Converts any supported time type to internal int64 representation.

**Declaration:** [src/utils.h:94]()  
**Implementation:** [src/utils.c:157-251]()

**Algorithm:**
1. Check if value is a custom type with binary int8 compatibility [src/utils.c:164-168]()
2. For integer/UUID types, check for min/max values (not infinity for these types) [src/utils.c:174-187]()
3. Check for special infinity values (`NOBEGIN`/`NOEND`) [src/utils.c:190-197]()
4. Dispatch based on type OID: [src/utils.c:200]()
   - `INT8OID`, `INT4OID`, `INT2OID`: Call `ts_integer_to_internal()` [src/utils.c:202-205]()
   - `TIMESTAMPOID`, `TIMESTAMPTZOID`: Call `ts_pg_timestamp_to_unix_microseconds()` [src/utils.c:206-217]()
   - `DATEOID`: Convert to timestamp, then to internal [src/utils.c:218-222]()
   - `UUIDOID`: Extract unix timestamp from v7 UUID [src/utils.c:223-246]()

**Example Flow for TIMESTAMPTZ:**
```
User value: '2024-01-15 10:30:00+00'
  ↓ PostgreSQL internal: int64 microseconds from 2000-01-01
  ↓ ts_pg_timestamp_to_unix_microseconds()
  ↓ Add TS_EPOCH_DIFF_MICROSECONDS
Internal value: int64 microseconds from 1970-01-01
```

#### `ts_internal_to_time_value()`

Converts internal int64 representation back to specified time type.

**Declaration:** [src/utils.h:102]()  
**Implementation:** [src/utils.c:346-387]()

**Algorithm:**
1. Check for infinity values and return appropriate type-specific infinity [src/utils.c:350-363]()
2. Dispatch based on target type OID: [src/utils.c:365]()
   - `INT2OID`, `INT4OID`, `INT8OID`: Call `ts_internal_to_time_int64()` [src/utils.c:367-370]()
   - `TIMESTAMPOID`, `TIMESTAMPTZOID`: Call `ts_pg_unix_microseconds_to_timestamp()` [src/utils.c:371-374]()
   - `DATEOID`: Call `ts_pg_unix_microseconds_to_date()` [src/utils.c:375-378]()
   - `UUIDOID`: Create v7 UUID with timestamp [src/utils.c:379-384]()

#### `ts_time_value_to_internal_or_infinite()`

Variant that maps finite PostgreSQL infinity to `PG_INT64_MIN`/`PG_INT64_MAX`.

**Declaration:** [src/utils.h:95]()  
**Implementation:** [src/utils.c:268-327]()

This function is used when true infinity semantics are needed (e.g., for chunk boundaries that extend infinitely). For timestamp types, it:
- Returns `PG_INT64_MIN` for `-infinity` [src/utils.c:274-277]()
- Returns `PG_INT64_MAX` for `+infinity` [src/utils.c:280-283]()
- Otherwise delegates to `ts_time_value_to_internal()` [src/utils.c:325]()

Sources: [src/utils.c:157-327](), [src/utils.h:94-102]()

---

## Special Values and Edge Cases

### Infinity Handling

TimescaleDB distinguishes between two types of infinity representations:

```mermaid
graph TB
    subgraph "Timestamp Types (TIMESTAMP, TIMESTAMPTZ, DATE)"
        TS_INF["-infinity / +infinity values"]
        CHECK_INF["TIMESTAMP_IS_NOBEGIN()<br/>TIMESTAMP_IS_NOEND()"]
        MAP_INF["Map to TS_TIME_NOBEGIN<br/>or TS_TIME_NOEND"]
    end
    
    subgraph "Integer Types (INT2, INT4, INT8)"
        INT_MINMAX["Min/Max literal values"]
        CHECK_MINMAX["TS_TIME_DATUM_IS_MIN()<br/>TS_TIME_DATUM_IS_MAX()"]
        KEEP_LITERAL["Keep as literal min/max<br/>NOT converted to infinity"]
    end
    
    subgraph "Internal Values"
        TS_NOBEGIN["TS_TIME_NOBEGIN<br/>(used for -infinity)"]
        TS_NOEND["TS_TIME_NOEND<br/>(used for +infinity)"]
        LITERAL["Literal min/max<br/>(for integer types)"]
    end
    
    TS_INF --> CHECK_INF
    CHECK_INF --> MAP_INF
    MAP_INF --> TS_NOBEGIN
    MAP_INF --> TS_NOEND
    
    INT_MINMAX --> CHECK_MINMAX
    CHECK_MINMAX --> KEEP_LITERAL
    KEEP_LITERAL --> LITERAL
```

### Special Value Constants

| Constant | Value | Usage |
|----------|-------|-------|
| `TS_TIME_NOBEGIN` | Implementation-defined negative sentinel | Represents `-infinity` for timestamp types |
| `TS_TIME_NOEND` | Implementation-defined positive sentinel | Represents `+infinity` for timestamp types |
| `PG_INT64_MIN` | -9,223,372,036,854,775,808 | Used for infinite lower bounds in `ts_time_value_to_internal_or_infinite()` |
| `PG_INT64_MAX` | 9,223,372,036,854,775,807 | Used for infinite upper bounds in `ts_time_value_to_internal_or_infinite()` |

### Edge Case: Integer Types and Infinity

For integer time dimensions (BIGINT, INTEGER, SMALLINT), TimescaleDB **does not** convert min/max values to infinity. This is intentional:

```c
// From src/utils.c:174-187
if (IS_INTEGER_TYPE(type_oid) || IS_UUID_TYPE(type_oid))
{
    /* Integer time types have no distinction between min, max and
     * infinity. We don't want min and max to be turned into infinity for
     * these types so check for those values first. */
    if (TS_TIME_DATUM_IS_MIN(time_val, type_oid))
    {
        return ts_time_get_min(type_oid);
    }

    if (TS_TIME_DATUM_IS_MAX(time_val, type_oid))
    {
        return ts_time_get_max(type_oid);
    }
}
```

**Rationale:** Integer types have no native infinity representation. A chunk boundary at `INT64_MAX` should remain as the literal value `INT64_MAX`, not be treated as "infinite future."

### Range Validation for Timestamps

Timestamp conversions validate the input range to prevent overflow:

```c
// From src/utils.c:77-83
if (timestamp < TS_TIMESTAMP_MIN)
{
    ereport(ERROR,
            (errcode(ERRCODE_DATETIME_VALUE_OUT_OF_RANGE), errmsg("timestamp out of range")));
}

if (timestamp >= TS_TIMESTAMP_END)
{
    ereport(ERROR,
            (errcode(ERRCODE_DATETIME_VALUE_OUT_OF_RANGE), errmsg("timestamp out of range")));
}
```

Sources: [src/utils.c:174-187](), [src/utils.c:268-327](), [src/utils.c:77-84]()

---

## Interval Handling

Intervals are converted differently than absolute timestamps because they represent durations rather than points in time.

### Interval Conversion Function

**Function:** `ts_interval_value_to_internal()`  
**Declaration:** [src/utils.h:97]()  
**Implementation:** [src/utils.c:254-266]()

### Interval Conversion Rules

```mermaid
graph TB
    INTERVAL["PostgreSQL INTERVAL<br/>{month, day, time}"]
    CHECK_MONTH{"month != 0?"}
    ERROR["ereport(ERROR)<br/>months not supported"]
    CALC["(day × USECS_PER_DAY) + time"]
    INTERNAL["int64 microseconds"]
    
    INTERVAL --> CHECK_MONTH
    CHECK_MONTH -->|Yes| ERROR
    CHECK_MONTH -->|No| CALC
    CALC --> INTERNAL
```

### Fixed vs Variable-Width Intervals

| Component | Handling | Reason |
|-----------|----------|--------|
| **Month** | **Not Allowed** (raises error) | Variable duration (28-31 days) cannot be represented as fixed microseconds |
| **Day** | Converted to `day × USECS_PER_DAY` | Treated as exactly 24 hours (ignoring DST) |
| **Time** | Microseconds component used directly | Already in microseconds |

**Example Valid Intervals:**
- `'7 days'::interval` → `7 × 86,400,000,000 = 604,800,000,000` μs
- `'2 hours 30 minutes'::interval` → `9,000,000,000` μs
- `'1 week'::interval` → `604,800,000,000` μs

**Example Invalid Intervals:**
- `'1 month'::interval` → **ERROR**: "months and years not supported"
- `'3 months 2 days'::interval` → **ERROR**: "months and years not supported"

### Approximate Interval Periods

For planning purposes, TimescaleDB provides approximation functions:

**Function:** `ts_get_interval_period_approx()`  
**Implementation:** [src/utils.h:43-47]()

```c
// From src/utils.h:43-47
static inline int64
interval_to_usec(const Interval *interval)
{
	return (interval->month * DAYS_PER_MONTH * USECS_PER_DAY) + (interval->day * USECS_PER_DAY) +
		   interval->time;
}
```

**Function:** `ts_date_trunc_interval_period_approx()`  
**Implementation:** [src/utils.c:507-553]()

This function estimates the period for date_trunc units like 'month', 'year', etc. Used for choosing appropriate chunk intervals.

Sources: [src/utils.c:254-266](), [src/utils.h:43-47](), [src/utils.c:507-553]()

---

## UUID Version 7 Support

TimescaleDB supports UUID v7 as a time dimension, extracting the embedded unix timestamp.

### UUID v7 Time Extraction

```mermaid
graph LR
    UUID["UUID v7<br/>128-bit value"]
    EXTRACT["ts_uuid_v7_extract_unixtime()<br/>Extract 48-bit unix_time_ms"]
    MS["Unix timestamp<br/>milliseconds"]
    US["Unix timestamp<br/>microseconds"]
    INTERNAL["Internal int64<br/>microseconds"]
    
    UUID --> EXTRACT
    EXTRACT --> MS
    MS -->|"× 1000"| US
    US --> INTERNAL
```

### UUID v7 Format (RFC 4122)

```
   0                   1                   2                   3
   0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
  +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
  |                           unix_time_ms                        |
  +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
  |         unix_time_ms          |  ver  |       rand_a          |
  +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
  |var|                       rand_b                              |
  +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
  |                           rand_b                              |
  +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

**Key Points:**
- First 48 bits: Unix timestamp in milliseconds (from 1970-01-01)
- TimescaleDB only extracts the millisecond timestamp component
- Sub-millisecond precision (if present) is ignored for partitioning
- Only v7 UUIDs are supported; other versions raise an error

### UUID Conversion Example

From [src/utils.c:223-246]():

```c
case UUIDOID:
{
    uint64 unixtime_ms = 0;

    /*
     * Extract the unix timestamp from the UUID. Note that we cannot
     * use the (optional) sub-milliseconds part because there is no
     * way to know whether it represents time or is random.
     *
     * If the UUID is not v7, error out.
     */
    if (!ts_uuid_v7_extract_unixtime(DatumGetUUIDP(time_val), &unixtime_ms, NULL))
    {
        ereport(ERROR,
                errcode(ERRCODE_FEATURE_NOT_SUPPORTED),
                errmsg("%s is not a version 7 UUID",
                       DatumGetCString(DirectFunctionCall1(uuid_out, time_val))),
                errdetail(
                    "UUID \"time\" partitioning columns only support version 7 UUIDs."));
    }

    /* Convert to microseconds */
    return unixtime_ms * 1000;
}
```

### Creating UUIDs from Internal Time

When converting back from internal time to UUID (e.g., for chunk boundaries), TimescaleDB creates a v7 UUID with the timestamp portion set and other bits zeroed:

From [src/utils.c:379-384]():

```c
case UUIDOID:
{
    /* Convert the internal unixtime in ms to a UUID with the
     * non-timestamp bits set to zero. We do not set the version
     * either, because for ranges we only care about the prefix in
     * order to divide the whole UUID space into a set of slices. */
    const pg_uuid_t *uuid = ts_create_uuid_v7_from_unixtime_us(value, true, false);
    return UUIDPGetDatum(uuid);
}
```

Sources: [src/utils.c:223-246](), [src/utils.c:379-384]()

---

## SQL API Functions

TimescaleDB exposes time conversion functions through SQL for user queries and internal operations.

### User-Facing SQL Functions

| Function | C Implementation | Purpose |
|----------|------------------|---------|
| `_timescaledb_functions.to_unix_microseconds(TIMESTAMPTZ)` | `ts_pg_timestamp_to_unix_microseconds` | Convert timestamp to Unix microseconds |
| `_timescaledb_functions.to_timestamp(BIGINT)` | `ts_pg_unix_microseconds_to_timestamp` | Convert Unix microseconds to TIMESTAMPTZ |
| `_timescaledb_functions.to_timestamp_without_timezone(BIGINT)` | `ts_pg_unix_microseconds_to_timestamp` | Convert Unix microseconds to TIMESTAMP |
| `_timescaledb_functions.to_date(BIGINT)` | `ts_pg_unix_microseconds_to_date` | Convert Unix microseconds to DATE |
| `_timescaledb_functions.to_interval(BIGINT)` | `ts_pg_unix_microseconds_to_interval` | Convert microseconds to INTERVAL |
| `_timescaledb_functions.time_to_internal(ANYELEMENT)` | `ts_time_to_internal` | Generic conversion to internal format |
| `_timescaledb_functions.interval_to_usec(INTERVAL)` | SQL implementation | Convert INTERVAL to microseconds |

### Internal SQL Helpers

| Function | Purpose |
|----------|---------|
| `_timescaledb_functions.get_internal_time_min(REGTYPE)` | Get minimum internal time value for a type |
| `_timescaledb_functions.get_internal_time_max(REGTYPE)` | Get maximum internal time value for a type |
| `_timescaledb_functions.make_range_from_internal_time()` | Construct ranges from internal time values |
| `_timescaledb_functions.make_multirange_from_internal_time()` | Construct multiranges from internal time values |

### Example SQL Usage

```sql
-- Convert current time to internal format
SELECT _timescaledb_functions.to_unix_microseconds(now());
-- Returns: 1705329000000000 (example)

-- Convert internal time back to timestamp
SELECT _timescaledb_functions.to_timestamp(1705329000000000);
-- Returns: '2024-01-15 10:30:00+00'

-- Convert interval to microseconds
SELECT _timescaledb_functions.interval_to_usec('7 days');
-- Returns: 604800000000

-- Generic conversion (polymorphic)
SELECT _timescaledb_functions.time_to_internal('2024-01-15'::date);
-- Returns: 1705276800000000
```

Sources: [sql/util_time.sql:1-88](), [src/utils.c:329-337]()

---

## Usage in Internal Systems

The time conversion system is used throughout TimescaleDB's internal operations:

### Catalog Storage

All time-related metadata in catalog tables uses int64 internal representation:

```mermaid
graph TB
    subgraph "User Query"
        USER_TIME["Time value<br/>(any supported type)"]
    end
    
    subgraph "Conversion Layer"
        TO_INTERNAL["ts_time_value_to_internal()"]
    end
    
    subgraph "Catalog Tables"
        DIMENSION["_timescaledb_catalog.dimension<br/>interval_length: int64"]
        CHUNK["_timescaledb_catalog.dimension_slice<br/>range_start: int64<br/>range_end: int64"]
        CAGG["_timescaledb_catalog.continuous_agg<br/>watermark: int64"]
    end
    
    subgraph "Query Execution"
        FROM_INTERNAL["ts_internal_to_time_value()"]
        RESULT["Time value<br/>(original type)"]
    end
    
    USER_TIME --> TO_INTERNAL
    TO_INTERNAL --> DIMENSION
    TO_INTERNAL --> CHUNK
    TO_INTERNAL --> CAGG
    
    DIMENSION --> FROM_INTERNAL
    CHUNK --> FROM_INTERNAL
    CAGG --> FROM_INTERNAL
    FROM_INTERNAL --> RESULT
```

### Key Internal Consumers

| Component | Usage |
|-----------|-------|
| **Chunk Creation** | Convert time bounds to internal format for dimension slice storage |
| **Chunk Exclusion** | Compare query constraints against internal chunk boundaries |
| **Continuous Aggregates** | Store watermark values in internal format |
| **Retention Policies** | Calculate drop thresholds using internal time |
| **Compression Policies** | Determine compress_after threshold in internal format |
| **Integer Now Function** | Subtract intervals from current time in internal format |

### Performance Considerations

The unified internal representation provides several performance benefits:

1. **No repeated conversions**: Time values are converted once when entering the system
2. **Integer comparisons**: Chunk boundary checks use fast int64 comparisons
3. **Type-agnostic code**: Internal algorithms work regardless of user's time column type
4. **Efficient storage**: int64 is compact in catalog tables
5. **Index-friendly**: int64 values are efficiently indexed in PostgreSQL

Sources: [src/utils.c:157-251]()

---

## Summary

TimescaleDB's time conversion system provides a robust foundation for handling diverse time types in a unified manner:

- **Unified representation**: All time values normalized to int64 microseconds from Unix epoch
- **Comprehensive type support**: TIMESTAMP, DATE, INTEGER, INTERVAL, and UUID v7
- **Special value handling**: Proper infinity semantics for timestamp types, literal min/max for integers
- **Bidirectional conversion**: Efficient conversion to and from internal representation
- **SQL accessibility**: User-facing functions for time manipulation
- **Internal consistency**: Catalog storage and internal operations use single format

This architecture enables TimescaleDB to efficiently manage time-series data across different time column types while maintaining consistent partitioning, chunk management, and query optimization behavior.

Sources: [src/utils.c:1-1500](), [src/utils.h:1-419](), [sql/util_time.sql:1-88]()

---

# Page: Time Bucket Functions

# Time Bucket Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9479](.unreleased/pr_9479)
- [sql/time_bucket.sql](sql/time_bucket.sql)
- [src/agg_bookend.c](src/agg_bookend.c)
- [src/estimate.c](src/estimate.c)
- [src/func_cache.c](src/func_cache.c)
- [src/func_cache.h](src/func_cache.h)
- [src/histogram.c](src/histogram.c)
- [src/planner/agg_bookend.c](src/planner/agg_bookend.c)
- [src/time_bucket.c](src/time_bucket.c)
- [src/time_bucket.h](src/time_bucket.h)
- [test/expected/agg_bookends-15.out](test/expected/agg_bookends-15.out)
- [test/expected/agg_bookends-16.out](test/expected/agg_bookends-16.out)
- [test/expected/agg_bookends-17.out](test/expected/agg_bookends-17.out)
- [test/expected/agg_bookends-18.out](test/expected/agg_bookends-18.out)
- [test/expected/append-18.out](test/expected/append-18.out)
- [test/expected/relocate_extension.out](test/expected/relocate_extension.out)
- [test/expected/timestamp-15.out](test/expected/timestamp-15.out)
- [test/expected/timestamp-16.out](test/expected/timestamp-16.out)
- [test/expected/timestamp-17.out](test/expected/timestamp-17.out)
- [test/expected/timestamp-18.out](test/expected/timestamp-18.out)
- [test/sql/agg_bookends.sql.in](test/sql/agg_bookends.sql.in)
- [test/sql/include/agg_bookends_query.sql](test/sql/include/agg_bookends_query.sql)
- [test/sql/relocate_extension.sql](test/sql/relocate_extension.sql)
- [test/sql/timestamp.sql.in](test/sql/timestamp.sql.in)

</details>



## Purpose and Scope

This document describes TimescaleDB's `time_bucket` function and how the query planner optimizes queries involving time bucket comparisons. The `time_bucket` function divides time into discrete intervals (buckets) for aggregation queries. The planner can transform comparisons like `time_bucket(interval, column) < value` into direct column comparisons like `column < computed_value`, enabling efficient chunk exclusion during query planning.

For information about continuous aggregates that use time bucketing, see [Continuous Aggregates](#4). For time handling and internal representation details, see [Time Conversions and Internal Representation](#7.1).

## The time_bucket Function

The `time_bucket` function divides time into uniform intervals (buckets) and returns the start of the bucket containing the given timestamp. It is the fundamental building block for time-series aggregation queries.

**Function Signature Diagram**

```mermaid
graph TB
    subgraph "time_bucket Function Variants"
        BASIC["time_bucket(bucket_width, time)<br/>Basic bucketing"]
        OFFSET["time_bucket(bucket_width, time, offset)<br/>Shift bucket boundaries"]
        ORIGIN["time_bucket(bucket_width, time, origin)<br/>Set reference point"]
        TIMEZONE["time_bucket(bucket_width, time, timezone)<br/>Timezone-aware bucketing"]
    end

    BASIC --> RESULT["Returns: Start of bucket<br/>containing 'time'"]
    OFFSET --> RESULT
    ORIGIN --> RESULT
    TIMEZONE --> RESULT
```

**Supported Types**

| Time Type | Width Type | Example Usage |
|-----------|------------|---------------|
| TIMESTAMPTZ | INTERVAL | `time_bucket('1 hour', timestamp_column)` |
| TIMESTAMP | INTERVAL | `time_bucket('1 day', timestamp_column)` |
| DATE | INTERVAL | `time_bucket('7 days', date_column)` |
| INT2/INT4/INT8 | INT2/INT4/INT8 | `time_bucket(100, integer_column)` |
| UUID (v7 only) | INTERVAL | `time_bucket('1 hour', uuid_column)` |

**Basic Bucketing Example**

```sql
SELECT time_bucket('1 hour', observation_time) AS bucket,
       avg(temperature) AS avg_temp
FROM weather_data
WHERE observation_time >= '2024-01-01' AND observation_time < '2024-01-02'
GROUP BY bucket
ORDER BY bucket;
```

For 1-hour buckets, timestamps like `2024-01-01 10:37:42` are bucketed to `2024-01-01 10:00:00`.

The core logic for integer-based `time_bucket` is implemented using the `TIME_BUCKET` macro [src/time_bucket.c:22-54](). This macro handles the calculation of the bucket start, including applying an offset and checking for numeric overflow.

For `TIMESTAMP`, `TIMESTAMPTZ`, and `DATE` types, the `time_bucket` functions convert the interval and timestamp into an internal `int64` representation (microseconds since epoch for `TIMESTAMPTZ`, or days/microseconds for `DATE`/`TIMESTAMP` relative to a default origin) before applying the bucketing logic. The default origin for `TIMESTAMPTZ` and `TIMESTAMP` is Monday 2000-01-03, which aligns with `date_trunc` behavior for week-based bucketing [src/time_bucket.c:98-105]().

Sources: [src/time_bucket.c:22-54](), [src/time_bucket.c:56-96](), [src/time_bucket.c:98-105](), [src/time_bucket.c:106-139](), [src/time_bucket.c:141-174](), [src/time_bucket.c:176-209](), [src/time_bucket.c:211-244](), [src/time_bucket.c:246-279](), [src/time_bucket.c:281-314](), [src/time_bucket.c:316-349](), [src/time_bucket.c:351-384](), [src/time_bucket.c:386-419](), [src/time_bucket.c:421-454](), [src/time_bucket.c:456-489](), [src/time_bucket.c:491-524](), [src/time_bucket.c:526-559](), [src/time_bucket.c:561-594](), [src/time_bucket.c:596-629](), [src/time_bucket.c:631-664](), [src/time_bucket.c:666-699](), [src/time_bucket.c:701-734](), [src/time_bucket.c:736-769](), [src/time_bucket.c:771-804](), [src/time_bucket.c:806-839](), [src/time_bucket.c:841-874](), [src/time_bucket.c:876-909](), [src/time_bucket.c:911-944](), [src/time_bucket.c:946-979](), [src/time_bucket.c:981-1014](), [src/time_bucket.c:1016-1049](), [src/time_bucket.c:1051-1084](), [src/time_bucket.c:1086-1119](), [src/time_bucket.c:1121-1154](), [src/time_bucket.c:1156-1189](), [src/time_bucket.c:1191-1224](), [src/time_bucket.c:1226-1259](), [src/time_bucket.c:1261-1294](), [src/time_bucket.c:1296-1329](), [src/time_bucket.c:1331-1364](), [src/time_bucket.c:1366-1399](), [src/time_bucket.c:1401-1434](), [src/time_bucket.c:1436-1469](), [src/time_bucket.c:1471-1504](), [src/time_bucket.c:1506-1539](), [src/time_bucket.c:1541-1574](), [src/time_bucket.c:1576-1609](), [src/time_bucket.c:1611-1644](), [src/time_bucket.c:1646-1679](), [src/time_bucket.c:1681-1714](), [src/time_bucket.c:1716-1749](), [src/time_bucket.c:1751-1784](), [src/time_bucket.c:1786-1819](), [src/time_bucket.c:1821-1854](), [src/time_bucket.c:1856-1889](), [src/time_bucket.c:1891-1924](), [src/time_bucket.c:1926-1959](), [src/time_bucket.c:1961-1994](), [src/time_bucket.c:1996-2029](), [src/time_bucket.c:2031-2064](), [src/time_bucket.c:2066-2099](), [src/time_bucket.c:2101-2134](), [src/time_bucket.c:2136-2169](), [src/time_bucket.c:2171-2204](), [src/time_bucket.c:2206-2239](), [src/time_bucket.c:2241-2274](), [src/time_bucket.c:2276-2309](), [src/time_bucket.c:2311-2344](), [src/time_bucket.c:2346-2379](), [src/time_bucket.c:2381-2414](), [src/time_bucket.c:2416-2449](), [src/time_bucket.c:2451-2484](), [src/time_bucket.c:2486-2519](), [src/time_bucket.c:2521-2554](), [src/time_bucket.c:2556-2589](), [src/time_bucket.c:2591-2624](), [src/time_bucket.c:2626-2659](), [src/time_bucket.c:2661-2694](), [src/time_bucket.c:2696-2729](), [src/time_bucket.c:2731-2764](), [src/time_bucket.c:2766-2799](), [src/time_bucket.c:2801-2834](), [src/time_bucket.c:2836-2869](), [src/time_bucket.c:2871-2904](), [src/time_bucket.c:2906-2939](), [src/time_bucket.c:2941-2974](), [src/time_bucket.c:2976-3009](), [src/time_bucket.c:3011-3044](), [src/time_bucket.c:3046-3079](), [src/time_bucket.c:3081-3114](), [src/time_bucket.c:3116-3149](), [src/time_bucket.c:3151-3184](), [src/time_bucket.c:3186-3219](), [src/time_bucket.c:3221-3254](), [src/time_bucket.c:3256-3289](), [src/time_bucket.c:3291-3324](), [src/time_bucket.c:3326-3359](), [src/time_bucket.c:3361-3394](), [src/time_bucket.c:3396-3429](), [src/time_bucket.c:3431-3464](), [src/time_bucket.c:3466-3499](), [src/time_bucket.c:3501-3534](), [src/time_bucket.c:3536-3569](), [src/time_bucket.c:3571-3604](), [src/time_bucket.c:3606-3639](), [src/time_bucket.c:3641-3674](), [src/time_bucket.c:3676-3709](), [src/time_bucket.c:3711-3744](), [src/time_bucket.c:3746-3779](), [src/time_bucket.c:3781-3814](), [src/time_bucket.c:3816-3849](), [src/time_bucket.c:3851-3884](), [src/time_bucket.c:3886-3919](), [src/time_bucket.c:3921-3954](), [src/time_bucket.c:3956-3989](), [src/time_bucket.c:3991-4024](), [src/time_bucket.c:4026-4059](), [src/time_bucket.c:4061-4094](), [src/time_bucket.c:4096-4129](), [src/time_bucket.c:4131-4164](), [src/time_bucket.c:4166-4199](), [src/time_bucket.c:4201-4234](), [src/time_bucket.c:4236-4269](), [src/time_bucket.c:4271-4304](), [src/time_bucket.c:4306-4339](), [src/time_bucket.c:4341-4374](), [src/time_bucket.c:4376-4409](), [src/time_bucket.c:4411-4444](), [src/time_bucket.c:4446-4479](), [src/time_bucket.c:4481-4514](), [src/time_bucket.c:4516-4549](), [src/time_bucket.c:4551-4584](), [src/time_bucket.c:4586-4619](), [src/time_bucket.c:4621-4654](), [src/time_bucket.c:4656-4689](), [src/time_bucket.c:4691-4724](), [src/time_bucket.c:4726-4759](), [src/time_bucket.c:4761-4794](), [src/time_bucket.c:4796-4829](), [src/time_bucket.c:4831-4864](), [src/time_bucket.c:4866-4899](), [src/time_bucket.c:4901-4934](), [src/time_bucket.c:4936-4969](), [src/time_bucket.c:4971-5004](), [src/time_bucket.c:5006-5039](), [src/time_bucket.c:5041-5074](), [src/time_bucket.c:5076-5109](), [src/time_bucket.c:5111-5144](), [src/time_bucket.c:5146-5179](), [src/time_bucket.c:5181-5214](), [src/time_bucket.c:5216-5249](), [src/time_bucket.c:5251-5284](), [src/time_bucket.c:5286-5319](), [src/time_bucket.c:5321-5354](), [src/time_bucket.c:5356-5389](), [src/time_bucket.c:5391-5424](), [src/time_bucket.c:5426-5459](), [src/time_bucket.c:5461-5494](), [src/time_bucket.c:5496-5529](), [src/time_bucket.c:5531-5564](), [src/time_bucket.c:5566-5599](), [src/time_bucket.c:5601-5634](), [src/time_bucket.c:5636-5669](), [src/time_bucket.c:5671-5704](), [src/time_bucket.c:5706-5739](), [src/time_bucket.c:5741-5774](), [src/time_bucket.c:5776-5809](), [src/time_bucket.c:5811-5844](), [src/time_bucket.c:5846-5879](), [src/time_bucket.c:5881-5914](), [src/time_bucket.c:5916-5949](), [src/time_bucket.c:5951-5984](), [src/time_bucket.c:5986-6019](), [src/time_bucket.c:6021-6054](), [src/time_bucket.c:6056-6089](), [src/time_bucket.c:6091-6124](), [src/time_bucket.c:6126-6159](), [src/time_bucket.c:6161-6194](), [src/time_bucket.c:6196-6229](), [src/time_bucket.c:6231-6264](), [src/time_bucket.c:6266-6299](), [src/time_bucket.c:6301-6334](), [src/time_bucket.c:6336-6369](), [src/time_bucket.c:6371-6404](), [src/time_bucket.c:6406-6439](), [src/time_bucket.c:6441-6474](), [src/time_bucket.c:6476-6509](), [src/time_bucket.c:6511-6544](), [src/time_bucket.c:6546-6579](), [src/time_bucket.c:6581-6614](), [src/time_bucket.c:6616-6649](), [src/time_bucket.c:6651-6684](), [src/time_bucket.c:6686-6719](), [src/time_bucket.c:6721-6754](), [src/time_bucket.c:6756-6789](), [src/time_bucket.c:6791-6824](), [src/time_bucket.c:6826-6859](), [src/time_bucket.c:6861-6894](), [src/time_bucket.c:6896-6929](), [src/time_bucket.c:6931-6964](), [src/time_bucket.c:6966-6999](), [src/time_bucket.c:7001-7034](), [src/time_bucket.c:7036-7069](), [src/time_bucket.c:7071-7104](), [src/time_bucket.c:7106-7139](), [src/time_bucket.c:7141-7174](), [src/time_bucket.c:7176-7209](), [src/time_bucket.c:7211-7244](), [src/time_bucket.c:7246-7279](), [src/time_bucket.c:7281-7314](), [src/time_bucket.c:7316-7349](), [src/time_bucket.c:7351-7384](), [src/time_bucket.c:7386-7419](), [src/time_bucket.c:7421-7454](), [src/time_bucket.c:7456-7489](), [src/time_bucket.c:7491-7524](), [src/time_bucket.c:7526-7559](), [src/time_bucket.c:7561-7594](), [src/time_bucket.c:7596-7629](), [src/time_bucket.c:7631-7664](), [src/time_bucket.c:7666-7699](), [src/time_bucket.c:7701-7734](), [src/time_bucket.c:7736-7769](), [src/time_bucket.c:7771-7804](), [src/time_bucket.c:7806-7839](), [src/time_bucket.c:7841-7874](), [src/time_bucket.c:7876-7909](), [src/time_bucket.c:7911-7944](), [src/time_bucket.c:7946-7979](), [src/time_bucket.c:7981-8014](), [src/time_bucket.c:8016-8049](), [src/time_bucket.c:8051-8084](), [src/time_bucket.c:8086-8119](), [src/time_bucket.c:8121-8154](), [src/time_bucket.c:8156-8189](), [src/time_bucket.c:8191-8224](), [src/time_bucket.c:8226-8259](), [src/time_bucket.c:8261-8294](), [src/time_bucket.c:8296-8329](), [src/time_bucket.c:8331-8364](), [src/time_bucket.c:8366-8399](), [src/time_bucket.c:8401-8434](), [src/time_bucket.c:8436-8469](), [src/time_bucket.c:8471-8504](), [src/time_bucket.c:8506-8539](), [src/time_bucket.c:8541-8574](), [src/time_bucket.c:8576-8609](), [src/time_bucket.c:8611-8644](), [src/time_bucket.c:8646-8679](), [src/time_bucket.c:8681-8714](), [src/time_bucket.c:8716-8749](), [src/time_bucket.c:8751-8784](), [src/time_bucket.c:8786-8819](), [src/time_bucket.c:8821-8854](), [src/time_bucket.c:8856-8889](), [src/time_bucket.c:8891-8924](), [src/time_bucket.c:8926-8959](), [src/time_bucket.c:8961-8994](), [src/time_bucket.c:8996-9029](), [src/time_bucket.c:9031-9064](), [src/time_bucket.c:9066-9099](), [src/time_bucket.c:9101-9134](), [src/time_bucket.c:9136-9169](), [src/time_bucket.c:9171-9204](), [src/time_bucket.c:9206-9239](), [src/time_bucket.c:9241-9274](), [src/time_bucket.c:9276-9309](), [src/time_bucket.c:9311-9344](), [src/time_bucket.c:9346-9379](), [src/time_bucket.c:9381-9414](), [src/time_bucket.c:9416-9449](), [src/time_bucket.c:9451-9484](), [src/time_bucket.c:9486-9519](), [src/time_bucket.c:9521-9554](), [src/time_bucket.c:9556-9589](), [src/time_bucket.c:9591-9624](), [src/time_bucket.c:9626-9659](), [src/time_bucket.c:9661-9694](), [src/time_bucket.c:9696-9729](), [src/time_bucket.c:9731-9764](), [src/time_bucket.c:9766-9799](), [src/time_bucket.c:9801-9834](), [sql/time_bucket.sql:5-61]()

## Time Bucket Qual Structure

During query planning, TimescaleDB detects and parses `time_bucket` expressions that appear in WHERE clause comparisons. The planner represents these as `TimeBucketQual` structures.

**TimeBucketQual Structure Diagram**

```mermaid
graph TB
    subgraph "TimeBucketQual"
        TB["TimeBucketInfo tb"]
        STRATEGY["int strategy<br/>Comparison operator strategy<br/>(BTLessStrategyNumber, etc.)"]
        VALUE["Const* value<br/>Comparison value"]
    end

    subgraph "TimeBucketInfo"
        RETTYPE["Oid rettype<br/>Return type of time_bucket"]
        WIDTH["Const* width<br/>Bucket width parameter"]
        TIMEVAL["Node* timeval<br/>Time column expression"]
        TIMETYPE["Oid timetype<br/>Type of time column"]
        NUMARGS["uint16 numargs<br/>Number of arguments (2, 3, or 5)"]
    end

    TB --> TimeBucketInfo
```

**Extraction Process**

The `extract_time_bucket_qual` function [src/planner/expand_hypertable.c:379-398]() parses expressions of the form:

```
time_bucket(width, column) OP value
```

Where `OP` is a comparison operator like `<`, `<=`, `>`, `>=`, or `=`.

**Supported Expression Patterns**

| Pattern | Example | Notes |
|---------|---------|-------|
| `time_bucket(...) < value` | `time_bucket('1 hour', time) < '2024-01-01'::timestamptz` | Standard form |
| `value > time_bucket(...)` | `'2024-01-01'::timestamptz > time_bucket('1 hour', time)` | Commuted form |
| With offset | `time_bucket('1 hour', time, INTERVAL '15 min') < value` | 3-argument form |
| With origin | `time_bucket('1 hour', time, '2024-01-01 00:00'::timestamptz) < value` | 3-argument form |
| With timezone (5 args) | `time_bucket('1 day', time, 'UTC', origin, offset)` | Timezone-aware form |

Sources: [src/planner/expand_hypertable.c:379-398](), [src/planner/expand_hypertable.c:406-474]()

## Time Bucket Comparison Optimization

The planner transforms comparisons involving `time_bucket` into equivalent direct column comparisons. This optimization enables chunk exclusion during query planning, significantly improving query performance on hypertables with many chunks.

**Optimization Transformation Diagram**

```mermaid
graph LR
    subgraph "Original Query"
        ORIG["WHERE time_bucket('1 hour', time) < '2024-01-01 15:00'"]
    end

    subgraph "Optimized Query"
        OPT["WHERE time < '2024-01-01 16:00'"]
    end

    ORIG -->|"constify_time_bucket_comparison"| OPT
```

**Transformation Function: constify_time_bucket_comparison**

This function in [src/planner/expand_hypertable.c:524-612]() performs the transformation:

```mermaid
graph TB
    INPUT["time_bucket(width, column) OP value"]

    PARSE["extract_time_bucket_qual<br/>Parse bucket parameters"]

    CHECK_WIDTH{"Can convert width<br/>to integral?"}

    CHECK_OVERFLOW{"Would computation<br/>overflow?"}

    TRANSFORM["Transform to:<br/>column OP new_value"]

    RETURN_ORIG["Return original<br/>expression unchanged"]

    INPUT --> PARSE
    PARSE --> CHECK_WIDTH
    CHECK_WIDTH -->|"No"| RETURN_ORIG
    CHECK_WIDTH -->|"Yes"| CHECK_OVERFLOW
    CHECK_OVERFLOW -->|"Yes"| RETURN_ORIG
    CHECK_OVERFLOW -->|"No"| TRANSFORM
```

**Transformation Rules**

The transformation depends on the comparison operator:

| Original Comparison | Transformed Comparison | Reason |
|---------------------|------------------------|--------|
| `time_bucket(w, t) < v` | `t < v + w` | Any t in bucket [v, v+w) satisfies this |
| `time_bucket(w, t) <= v` | `t < v + w` | Same as `<` for bucketed values |
| `time_bucket(w, t) > v` | `t >= v + w` | Any t in bucket [v+w, ...) satisfies this |
| `time_bucket(w, t) >= v` | `t >= v` | Any t in bucket [v, ...) satisfies this |
| `time_bucket(w, t) = v` | `t >= v AND t < v + w` | Only t in bucket [v, v+w) satisfies this |

**Example Transformation**

Given the query:
```sql
SELECT * FROM metrics
WHERE time_bucket('1 hour', time) < '2024-01-01 15:00:00'::timestamptz;
```

The planner transforms it to:
```sql
SELECT * FROM metrics
WHERE time < '2024-01-01 16:00:00'::timestamptz;
```

This allows chunk exclusion to eliminate chunks with time ranges >= '2024-01-01 16:00:00'.

Sources: [src/planner/expand_hypertable.c:524-612](), [src/planner/expand_hypertable.c:476-522]()

## Handling Offset and Origin Parameters

The `time_bucket` function supports optional `offset` and `origin` parameters that shift bucket boundaries. The planner must account for these when transforming comparisons.

**Parameter Effects Diagram**

```mermaid
graph TB
    subgraph "Without Offset/Origin"
        BASIC_BUCKET["Buckets start at multiples of width:<br/>00:00, 01:00, 02:00, 03:00, ..."]
    end

    subgraph "With Offset"
        OFFSET_BUCKET["Buckets shifted by offset:<br/>00:15, 01:15, 02:15, 03:15, ...<br/>(offset = 15 minutes)"]
    end

    subgraph "With Origin"
        ORIGIN_BUCKET["Buckets aligned to origin:<br/>origin, origin+width, origin+2*width, ...<br/>(origin = '2024-01-01 00:30')"]
    end
```

**Transformation with Parameters**

When `offset` or `origin` is present, the transformation is adjusted:

```
time_bucket(width, column, offset) OP value
→ column OP adjusted_value
```

Where `adjusted_value` accounts for the offset/origin shift. The `integral_timeval_to_const` function [src/planner/expand_hypertable.c:136-189]() converts the computed value back to a Const node of the appropriate type.

**Type-Specific Handling**

Different time types require different handling:

| Type | Width Representation | Conversion Function |
|------|---------------------|---------------------|
| TIMESTAMPTZ/TIMESTAMP | INTERVAL (microseconds) | `ts_interval_value_to_internal` |
| DATE | INTERVAL (days) | `ts_interval_value_to_internal` |
| INT2/INT4/INT8 | Same integer type | Direct integer arithmetic |

**Overflow Protection**

The `time_bucket_width_to_integral` function [src/planner/expand_hypertable.c:476-522]() checks for potential overflow:

```c
if (integral_value >= ts_time_get_max(bucket_type) - *integral_width)
    return false;  // Would overflow, cannot optimize
```

This prevents incorrect transformations near type boundaries.

Sources: [src/planner/expand_hypertable.c:476-522](), [src/planner/expand_hypertable.c:136-189](), [src/planner/expand_hypertable.c:192-226]()

## Detection During Query Planning

The planner detects `time_bucket` expressions during the query preprocessing phase. The detection happens in the `preprocess_query` function via the `is_time_bucket_function` check.

**Detection Flow Diagram**

```mermaid
graph TB
    PARSE["Query Parse Tree"]

    PREPROCESS["preprocess_query<br/>Walk expression tree"]

    CHECK_FUNC{"Is FuncExpr?"}

    CHECK_NAME{"Function name<br/>== 'time_bucket'?"}

    MARK["Mark for optimization"]

    CONTINUE["Continue traversal"]

    PARSE --> PREPROCESS
    PREPROCESS --> CHECK_FUNC
    CHECK_FUNC -->|"Yes"| CHECK_NAME
    CHECK_FUNC -->|"No"| CONTINUE
    CHECK_NAME -->|"Yes"| MARK
    CHECK_NAME -->|"No"| CONTINUE
```

**is_time_bucket_function Function**

The check is straightforward [src/planner/expand_hypertable.c:79-86]():

```c
static bool
is_time_bucket_function(Expr *node)
{
    if (IsA(node, FuncExpr) &&
        strncmp(get_func_name(castNode(FuncExpr, node)->funcid),
                "time_bucket",
                NAMEDATALEN) == 0)
        return true;
    return false;
}
```

**Integration with Hypertable Expansion**

When the planner expands a hypertable during chunk exclusion, it looks for `time_bucket` comparisons in WHERE clauses. These comparisons are then transformed before chunk exclusion logic runs, enabling better pruning.

The transformation is called from `ts_plan_expand_hypertable_chunks` in [src/planner/expand_hypertable.c]().

Sources: [src/planner/expand_hypertable.c:79-86](), [src/planner/planner.c:354-396]()

## Constifying TIMESTAMPTZ Operations

Before optimizing `time_bucket` comparisons, the planner also constifies certain TIMESTAMPTZ arithmetic expressions that appear stable but are actually safe to evaluate at planning time.

**Constifiable Expression Pattern**

```mermaid
graph LR
    EXPR["column OP (timestamptz ± interval)"]

    CHECK["Is interval month-free?"]

    CONSTIFY["Evaluate at planning time"]

    TRANSFORMED["column OP constant_value"]

    EXPR --> CHECK
    CHECK -->|"Yes"| CONSTIFY
    CHECK -->|"No"| EXPR
    CONSTIFY --> TRANSFORMED
```

**constify_timestamptz_op_interval Function**

This function [src/planner/expand_hypertable.c:228-377]() handles expressions like:

```sql
WHERE time < now()::timestamptz - INTERVAL '1 hour'
```

The expression `now()::timestamptz - INTERVAL '1 hour'` is stable (marked as STABLE in PostgreSQL), but can be safely constified if the interval has no month component.

**Safety Buffer for Day Components**

When intervals include day components (but no months), the function adds a 4-hour safety buffer to account for daylight saving time transitions:

```c
if (interval->day != 0)
{
    // Add or subtract 4 hours based on operator direction
    if (add)
        constified_tstz += 4 * USECS_PER_HOUR;
    else
        constified_tstz -= 4 * USECS_PER_HOUR;
}
```

This ensures correctness around DST boundaries where day length varies.

**Pre-check Function**

The `is_timestamptz_op_interval` function [src/planner/expand_hypertable.c:113-133]() performs a quick check before attempting full constification:

```c
if (op->opresulttype != TIMESTAMPTZOID || op->args->length != 2 ||
    !IsA(linitial(op->args), Const) || !IsA(llast(op->args), Const))
    return false;
```

Sources: [src/planner/expand_hypertable.c:113-133](), [src/planner/expand_hypertable.c:228-377]()

## Integration with Chunk Exclusion

The time bucket optimization is a critical component of chunk exclusion during query planning. By transforming `time_bucket` comparisons into direct column comparisons, the planner can accurately determine which chunks to exclude.

**Chunk Exclusion Flow with time_bucket**

```mermaid
graph TB
    QUERY["SELECT * FROM hypertable<br/>WHERE time_bucket('1 hour', time) < '2024-01-01 15:00'"]

    EXPAND["ts_plan_expand_hypertable_chunks<br/>Expand hypertable to chunks"]

    CONSTIFY["constify_time_bucket_comparison<br/>Transform to: time < '2024-01-01 16:00'"]

    PRUNE["Chunk Exclusion Logic<br/>Compare chunk time ranges<br/>to constraint: time < '2024-01-01 16:00'"]

    EXCLUDE["Exclude chunks with<br/>range_start >= '2024-01-01 16:00'"]

    PLAN["Generate plan with<br/>only relevant chunks"]

    QUERY --> EXPAND
    EXPAND --> CONSTIFY
    CONSTIFY --> PRUNE
    PRUNE --> EXCLUDE
    EXCLUDE --> PLAN
```

**Example: Chunk Exclusion with time_bucket**

Consider a hypertable with 1-day chunks:

| Chunk | Time Range |
|-------|------------|
| chunk_1 | [2024-01-01 00:00, 2024-01-02 00:00) |
| chunk_2 | [2024-01-02 00:00, 2024-01-03 00:00) |
| chunk_3 | [2024-01-03 00:00, 2024-01-04 00:00) |

Query:
```sql
SELECT * FROM metrics
WHERE time_bucket('1 hour', time) < '2024-01-02 15:00:00';
```

Transformation:
```sql
WHERE time < '2024-01-02 16:00:00'
```

Result: Chunks 1 and 2 are included; chunk_3 is excluded because its range_start (2024-01-03 00:00) >= 2024-01-02 16:00.

**Performance Impact**

Without this optimization, the planner would need to scan all chunks because `time_bucket(time)` cannot be directly compared to chunk boundaries. The transformation enables the planner to use chunk metadata for exclusion, avoiding unnecessary chunk scans.

Sources: [src/planner/expand_hypertable.c:524-612](), [src/planner/expand_hypertable.c:615-1061]()

## Integration with Continuous Aggregates

Time bucketing is fundamental to continuous aggregate operations, affecting materialization, invalidation, and refresh.

**Continuous Aggregate Bucket Information Flow**

```mermaid
graph TB
    subgraph "Creation"
        CREATE["CREATE CONTINUOUS AGGREGATE<br/>WITH time_bucket(...) in query"]
        EXTRACT["Extract bucket function info<br/>from SELECT clause"]
        STORE["Store in ContinuousAgg<br/>bucket_function field"]
    end

    subgraph "Invalidation"
        INVAL_ENTRY["Invalidation entry<br/>[start, end]"]
        EXPAND["invalidation_expand_to_bucket_boundaries<br/>Expand to full buckets"]
        INVAL_LOG["Store in invalidation log<br/>Aligned to buckets"]
    end

    subgraph "Refresh"
        REFRESH_CALL["refresh_continuous_aggregate"]
        INSCRIBED["Inscribed bucketing<br/>of refresh window"]
        PROCESS["Process invalidations<br/>per bucket"]
        CIRCUM["Circumscribed bucketing<br/>of each invalidation"]
        MATERIALIZE["Materialize<br/>bucketed data"]
    end

    CREATE --> EXTRACT
    EXTRACT --> STORE
    
    STORE --> INVAL_ENTRY
    INVAL_ENTRY --> EXPAND
    EXPAND --> INVAL_LOG
    
    STORE --> REFRESH_CALL
    REFRESH_CALL --> INSCRIBED
    INSCRIBED --> PROCESS
    PROCESS --> CIRCUM
    CIRCUM --> MATERIALIZE
    INVAL_LOG --> PROCESS
```

**Bucketing Context Matrix**

| Operation | Bucketing Strategy | Reason |
|-----------|-------------------|---------|
| User refresh (start/end specified) | Inscribed | Prevent partial bucket refresh where data may be dropped |
| User refresh (open-ended) | None | Refresh all available data |
| Policy refresh | Inscribed | Consistent with manual refresh |
| Invalidation processing | Circumscribed | Ensure complete bucket coverage |
| Invalidation logging | Circumscribed | Store complete buckets in log |
| Drop chunks (refresh on drop) | Circumscribed | Refresh all affected buckets |

**Materialization Window Calculation**

The `continuous_agg_update_materialization` function receives an `InternalTimeRange` that is already bucketed:

```mermaid
sequenceDiagram
    participant Refresh as continuous_agg_refresh_execute
    participant Context as MaterializationContext
    participant Materialize as continuous_agg_update_materialization
    participant SPI as SPI (SQL)

    Refresh->>Context: Initialize with bucketed_refresh_window
    Context->>Materialize: Call with InternalTimeRange
    Materialize->>Materialize: Convert to TimeRange (Datum values)
    Materialize->>SPI: Execute INSERT/DELETE/MERGE<br/>WHERE time >= $1 AND time < $2
    SPI-->>Materialize: Rows processed
```

The materialization uses the bucketed window boundaries as-is, without additional bucketing, because the refresh process has already aligned the windows correctly.

Sources: [tsl/src/continuous_aggs/refresh.c:582-614](), [tsl/src/continuous_aggs/materialize.c:162-205](), [tsl/src/continuous_aggs/invalidation.c:354-381]()

## Grouping and Sorting Optimizations

TimescaleDB provides custom optimizations for `time_bucket` when used in `GROUP BY` clauses and `ORDER BY` clauses.

### Group Estimate for time_bucket

When `time_bucket` is used in a `GROUP BY` clause, TimescaleDB can provide a more accurate estimate of the number of groups than PostgreSQL's default planner. This is done by estimating the total spread of the time column and dividing it by the bucket width.

The `time_bucket_group_estimate` function [src/func_cache.c:148-180]() calculates this estimate:

```c
static double
time_bucket_group_estimate(PlannerInfo *root, FuncExpr *expr, double path_rows)
{
	Node *first_arg = eval_const_expressions(root, linitial(expr->args));
	Expr *second_arg = lsecond(expr->args);
	Const *c;
	double period;

	// ... extract period from first_arg ...

	return ts_estimate_group_expr_interval(root, second_arg, period);
}
```

The `ts_estimate_group_expr_interval` function [src/estimate.c:112-129]() estimates the maximum spread of the time expression (`estimate_max_spread_expr`) and divides it by the `interval_period`. This provides a better cardinality estimate for the `GROUP BY` operation, which can influence join order and other planning decisions.

Sources: [src/func_cache.c:148-180](), [src/estimate.c:112-129](), [src/estimate.c:30-53](), [src/estimate.c:55-92](), [src/estimate.c:94-106](), [src/estimate.c:131-150](), [src/estimate.c:152-163](), [src/estimate.c:165-179](), [src/estimate.c:181-211](), [src/estimate.c:213-267]()

### Sort Transformation for time_bucket

TimescaleDB can optimize queries that `ORDER BY time_bucket(...)` by transforming the sort key to the underlying time column, provided the bucket width and offset are constants. This allows the planner to use an index on the raw time column, even if the `ORDER BY` clause specifies `time_bucket`.

The `time_bucket_sort_transform` function [src/func_cache.c:107-124]() performs this transformation:

```c
static Expr *
time_bucket_sort_transform(FuncExpr *func)
{
	Assert(list_length(func->args) >= 2);
	/*
	 * If period and offset are not constants we must not do the optimization
	 */
	if (!time_bucket_has_const_offset(func))
	{
		return (Expr *) func;
	}

	if (!time_bucket_has_const_period(func))
	{
		return (Expr *) func;
	}

	return do_sort_transform(func);
}
```

The `do_sort_transform` function [src/func_cache.c:75-83]() extracts the second argument (the time column) from the `time_bucket` function call. This transformation is registered in the `FuncInfo` cache [src/func_cache.c:214-466]() for `time_bucket` variants.

This optimization is crucial for queries involving `FIRST()` and `LAST()` aggregates, which often rely on sorting by time. For example, if a query uses `last(value, time)` and `time_bucket(interval, time)` is in the `GROUP BY` clause, the sort transformation can help optimize the `last` aggregate by allowing it to use an index on the `time` column.

Sources: [src/func_cache.c:107-124](), [src/func_cache.c:75-83](), [src/func_cache.c:66-70](), [src/func_cache.c:214-466](), [src/func_cache.h:15-46](), [src/planner/agg_bookend.c:146-165](), [src/planner/agg_bookend.c:206-212]()

---

# Page: Relation Size and Statistics Functions

# Relation Size and Statistics Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/dump_meta_data.sql](scripts/dump_meta_data.sql)
- [sql/chunk_constraint.sql](sql/chunk_constraint.sql)
- [sql/size_utils.sql](sql/size_utils.sql)
- [sql/util_internal_table_ddl.sql](sql/util_internal_table_ddl.sql)
- [sql/util_time.sql](sql/util_time.sql)
- [sql/version.sql](sql/version.sql)
- [src/telemetry/stats.c](src/telemetry/stats.c)
- [src/telemetry/stats.h](src/telemetry/stats.h)
- [src/telemetry/telemetry.c](src/telemetry/telemetry.c)
- [src/telemetry/telemetry.h](src/telemetry/telemetry.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [src/version.c](src/version.c)
- [src/version.h](src/version.h)
- [test/expected/constraint.out](test/expected/constraint.out)
- [test/expected/create_chunks.out](test/expected/create_chunks.out)
- [test/expected/dump_meta.out](test/expected/dump_meta.out)
- [test/expected/partitioning.out](test/expected/partitioning.out)
- [test/expected/size_utils.out](test/expected/size_utils.out)
- [test/expected/telemetry.out](test/expected/telemetry.out)
- [test/sql/constraint.sql](test/sql/constraint.sql)
- [test/sql/create_chunks.sql](test/sql/create_chunks.sql)
- [test/sql/dump_meta.sql](test/sql/dump_meta.sql)
- [test/sql/partitioning.sql](test/sql/partitioning.sql)
- [test/sql/size_utils.sql](test/sql/size_utils.sql)
- [test/sql/telemetry.sql](test/sql/telemetry.sql)
- [test/sql/utils/testsupport.sql](test/sql/utils/testsupport.sql)
- [test/src/telemetry/test_privacy.c](test/src/telemetry/test_privacy.c)
- [test/src/telemetry/test_telemetry.c](test/src/telemetry/test_telemetry.c)
- [tsl/test/expected/telemetry_stats.out](tsl/test/expected/telemetry_stats.out)
- [tsl/test/sql/telemetry_stats.sql](tsl/test/sql/telemetry_stats.sql)

</details>



This page documents TimescaleDB's utility functions for calculating and reporting the size of database relations (tables, indexes, chunks) and hypertables. These functions provide both exact and approximate size calculations, with specialized support for hypertables that aggregate size information across all chunks.

For information about time conversion functions and internal time representation, see [Time Conversions and Internal Representation](#7.1). For chunk management and lifecycle operations, see [Chunk Lifecycle Management](#2.2).

## Overview

TimescaleDB provides three main categories of size calculation functions:

| Function | Purpose | Performance | Accuracy |
|----------|---------|-------------|----------|
| `ts_relation_size` | Exact size of a single relation | Slower (I/O required) | Exact |
| `ts_relation_approximate_size` | Cached size of a single relation | Faster (uses cache) | Approximate |
| `ts_hypertable_approximate_size` | Total size of hypertable and all chunks | Faster (uses cache) | Approximate |

All functions return a `RelationSize` structure containing the total size broken down by component (heap, indexes, toast).

Sources: [src/utils.c:1023-1355](), [src/utils.h:234-242]()

## RelationSize Data Structure

The `RelationSize` struct is the return type for all size calculation functions:

```c
typedef struct RelationSize
{
    int64 total_size;   // Total size of relation in bytes
    int64 heap_size;    // Size of main heap storage
    int64 toast_size;   // Size of TOAST table and indexes
    int64 index_size;   // Size of all indexes (excluding TOAST indexes)
} RelationSize;
```

**Key characteristics:**
- All sizes are in bytes
- `total_size` equals `heap_size + index_size + toast_size`
- `index_size` excludes TOAST table indexes (those are counted in `toast_size`)
- `heap_size` is calculated as the residual: `total_size - (index_size + toast_size)`

Sources: [src/utils.h:234-242]()

## Function Call Hierarchy

```mermaid
graph TD
    SQL["SQL Function Call"]
    
    subgraph "Exact Size Calculation"
        RelSize["ts_relation_size()"]
        RelSizeImpl["ts_relation_size_impl()"]
        PGFuncs["PostgreSQL Functions:<br/>pg_total_relation_size<br/>pg_indexes_size"]
    end
    
    subgraph "Approximate Size Calculation"
        ApproxRelSize["ts_relation_approximate_size()"]
        ApproxRelSizeImpl["ts_relation_approximate_size_impl()"]
        TryCached["ts_try_relation_cached_size()"]
        SMgr["smgr_cached_nblocks<br/>smgrnblocks()"]
    end
    
    subgraph "Hypertable Aggregation"
        HTApproxSize["ts_hypertable_approximate_size()"]
        ChunkScan["Chunk Catalog Scan"]
        ChunkSize["Per-chunk<br/>ts_relation_approximate_size_impl"]
    end
    
    SQL --> RelSize
    SQL --> ApproxRelSize
    SQL --> HTApproxSize
    
    RelSize --> RelSizeImpl
    RelSizeImpl --> PGFuncs
    
    ApproxRelSize --> ApproxRelSizeImpl
    ApproxRelSizeImpl --> TryCached
    TryCached --> SMgr
    
    HTApproxSize --> ApproxRelSizeImpl
    HTApproxSize --> ChunkScan
    ChunkScan --> ChunkSize
    ChunkSize --> TryCached
```

Sources: [src/utils.c:1023-1355]()

## Exact Size Functions

### ts_relation_size

The `ts_relation_size` function provides exact size information for a single relation by calling PostgreSQL's built-in size functions.

**SQL Signature:**
```sql
_timescaledb_functions.relation_size(relation REGCLASS) RETURNS TABLE (total_size BIGINT, heap_size BIGINT, index_size BIGINT, toast_size BIGINT)
```

**Implementation Flow:**

```mermaid
graph LR
    Input["Input: relid OID"]
    OpenRel["Open relation with<br/>AccessShareLock"]
    GetTotal["pg_total_relation_size()<br/>Get total size"]
    GetIndex["pg_indexes_size()<br/>Get index size"]
    GetToast["pg_total_relation_size()<br/>on TOAST relation"]
    CalcHeap["Calculate heap_size =<br/>total - index - toast"]
    CloseRel["Close relation"]
    Return["Return RelationSize"]
    
    Input --> OpenRel
    OpenRel --> GetTotal
    GetTotal --> GetIndex
    GetIndex --> GetToast
    GetToast --> CalcHeap
    CalcHeap --> CloseRel
    CloseRel --> Return
```

**Key Implementation Details:**

1. **Locking**: Opens the relation with `AccessShareLock` to ensure consistency during size calculation [src/utils.c:1067]()
2. **Debug wait point**: Includes a `DEBUG_WAITPOINT("relation_size_before_lock")` for testing [src/utils.c:1065]()
3. **PostgreSQL integration**: Delegates actual size calculation to PostgreSQL's `pg_total_relation_size` and `pg_indexes_size` [src/utils.c:1073-1076]()
4. **TOAST handling**: If the relation has a TOAST table (`rel->rd_rel->reltoastrelid`), includes its total size [src/utils.c:1079-1084]()
5. **Heap calculation**: Derives heap size as residual to avoid double-counting [src/utils.c:1089]()

**NULL handling**: Returns a zeroed `RelationSize` if the relation cannot be opened [src/utils.c:1069-1070]()

Sources: [src/utils.c:1023-1092](), [sql/size_utils.sql:11-13]()

## Approximate Size Functions

### ts_relation_approximate_size

This function uses cached statistics from PostgreSQL's relation cache to provide fast, approximate size information without requiring disk I/O in most cases.

**SQL Signature:**
```sql
_timescaledb_functions.relation_approximate_size(relation REGCLASS) RETURNS TABLE (total_size BIGINT, heap_size BIGINT, index_size BIGINT, toast_size BIGINT)
```

**Performance Advantage**: The approximate function is significantly faster because it uses `smgr_cached_nblocks` from the storage manager cache rather than performing I/O operations.

**Cache Behavior:**
- First access populates cache via `smgrnblocks()`
- Subsequent accesses read from `smgr_cached_nblocks`
- Cache invalidated asynchronously by PostgreSQL relcache invalidation events
- Refresh/cache cycle repeats after invalidation

Sources: [src/utils.c:1208-1242](), [src/utils.c:1095-1140](), [sql/size_utils.sql:15-17]()

### ts_try_relation_cached_size

This helper function attempts to read size information from the relation cache and falls back to actual disk queries if needed.

```mermaid
graph TD
    Start["Input: Relation"]
    CheckStorage["Check if relation<br/>has storage<br/>RELKIND_HAS_STORAGE"]
    InitBlocks["Initialize:<br/>nblocks = 0<br/>cached = true"]
    
    LoopForks["For each fork:<br/>0 to MAX_FORKNUM"]
    GetCached["Read smgr_cached_nblocks"]
    CheckValid["Is cached value<br/>InvalidBlockNumber?"]
    
    UseCached["nblocks += cached value"]
    CheckExists["smgrexists()?"]
    CallSMgr["smgrnblocks()<br/>cached = false"]
    AddBlocks["nblocks += result"]
    
    CalcBytes["Convert to bytes:<br/>nblocks * BLCKSZ"]
    LogDebug["DEBUG2 log if verbose"]
    Return["Return size in bytes"]
    
    Start --> CheckStorage
    CheckStorage -->|No storage| Return
    CheckStorage -->|Has storage| InitBlocks
    InitBlocks --> LoopForks
    LoopForks --> GetCached
    GetCached --> CheckValid
    
    CheckValid -->|Valid| UseCached
    CheckValid -->|Invalid| CheckExists
    
    CheckExists -->|Exists| CallSMgr
    CallSMgr --> AddBlocks
    
    UseCached --> LoopForks
    AddBlocks --> LoopForks
    CheckExists -->|Not exists| LoopForks
    
    LoopForks -->|Done| CalcBytes
    CalcBytes --> LogDebug
    LogDebug --> Return
```

**Fork Types**: The function iterates through all PostgreSQL storage forks:
- Main fork (relation data)
- Free Space Map (FSM)
- Visibility Map (VM)
- Init fork (for unlogged tables)

**Cache Population**: When `smgr_cached_nblocks` returns `InvalidBlockNumber`, the function calls `smgrnblocks()` which:
1. Performs actual disk I/O to count blocks
2. Populates the cache for future calls
3. Sets `cached = false` for logging purposes

Sources: [src/utils.c:1103-1140]()

### ts_relation_approximate_size_impl

This implementation function calculates approximate sizes for a relation and all its indexes and TOAST tables.

**Algorithm:**

1. **Main heap**: Calls `ts_try_relation_cached_size()` on the main relation [src/utils.c:1156]()
2. **Indexes**: If relation has indexes (`rel->rd_rel->relhasindex`):
   - Gets list of index OIDs via `RelationGetIndexList()` [src/utils.c:1161]()
   - Opens each index with `AccessShareLock` [src/utils.c:1169]()
   - Calls `ts_try_relation_cached_size()` on each index [src/utils.c:1170]()
   - Accumulates index sizes [src/utils.c:1170]()
3. **TOAST table**: If relation has TOAST (`rel->rd_rel->reltoastrelid`):
   - Opens TOAST relation [src/utils.c:1182]()
   - Calls `ts_try_relation_cached_size()` on TOAST table [src/utils.c:1183]()
   - Gets TOAST index list and sizes [src/utils.c:1186-1194]()
   - Accumulates TOAST and index sizes [src/utils.c:1183-1194]()
4. **Total calculation**: Sums heap, index, and toast sizes [src/utils.c:1203]()

Sources: [src/utils.c:1142-1206]()

## Hypertable Size Functions

### ts_hypertable_approximate_size

This function provides size information for an entire hypertable by aggregating sizes across all chunks, including compressed chunks.

**SQL Signature:**
```sql
@extschema@.hypertable_detailed_size(hypertable REGCLASS) RETURNS TABLE (table_bytes BIGINT, index_bytes BIGINT, toast_bytes BIGINT, total_bytes BIGINT, node_name NAME)
```
The `hypertable_detailed_size` SQL function internally calls `_timescaledb_functions.hypertable_local_size` which then aggregates sizes from `_timescaledb_internal.hypertable_chunk_local_size`. The `_timescaledb_internal.hypertable_chunk_local_size` view uses `_timescaledb_functions.relation_size` for both regular and compressed chunks.

**Chunk Aggregation Logic:**

```mermaid
graph TD
    Input["Input: Hypertable OID"]
    Resolve["ts_resolve_hypertable_from_table_or_cagg()"]
    MainSize["Get main hypertable size<br/>ts_relation_approximate_size_impl()"]
    
    InitScan["Initialize chunk catalog scan<br/>CHUNK table"]
    ScanChunks["Scan chunks by<br/>hypertable_id"]
    
    CheckOSM["Is OSM chunk?"]
    CheckDeleted["Is deleted?"]
    GetChunkID["Get chunk_id"]
    GetCompID["Get compressed_chunk_id"]
    
    HasComp["Has compressed<br/>chunk?"]
    UseComp["Use compressed chunk<br/>relid for size"]
    UseUncomp["Use uncompressed chunk<br/>relid for size"]
    
    CalcSize["ts_relation_approximate_size_impl()<br/>on chunk"]
    AddSize["ADD_RELATIONSIZE macro:<br/>accumulate to total"]
    
    NextChunk["Next chunk"]
    Done["Return aggregated<br/>RelationSize"]
    
    Input --> Resolve
    Resolve --> MainSize
    MainSize --> InitScan
    InitScan --> ScanChunks
    
    ScanChunks --> CheckOSM
    CheckOSM -->|Yes - Skip| NextChunk
    CheckOSM -->|No| CheckDeleted
    CheckDeleted -->|Yes - Skip| NextChunk
    CheckDeleted -->|No| GetChunkID
    
    GetChunkID --> GetCompID
    GetCompID --> HasComp
    
    HasComp -->|Yes| UseComp
    HasComp -->|No| UseUncomp
    
    UseComp --> CalcSize
    UseUncomp --> CalcSize
    CalcSize --> AddSize
    AddSize --> NextChunk
    
    NextChunk --> ScanChunks
    NextChunk -->|No more chunks| Done
```

**Special Cases Handled:**

1. **Compressed chunks**: When a chunk has a `compressed_chunk_id`, uses the compressed chunk's size instead of the uncompressed chunk [src/utils.c:1319-1333]()

2. **OSM chunks**: Skips chunks marked as OSM (Object Storage Manager) chunks by checking the catalog [src/utils.c:1315-1318]()

3. **Deleted chunks**: Skips chunks with deleted status [src/utils.c:1313-1314]()

4. **Continuous aggregates**: Function works with both regular hypertables and continuous aggregate materialization hypertables [src/utils.c:1290]()

**ADD_RELATIONSIZE Macro**: Accumulates sizes across all components:

```c
#define ADD_RELATIONSIZE(total, rel)
    (total).heap_size += (rel).heap_size;
    (total).toast_size += (rel).toast_size;
    (total).index_size += (rel).index_size;
    (total).total_size += (rel).total_size;
```

Sources: [src/utils.c:1264-1355](), [src/utils.c:1255-1262](), [sql/size_utils.sql:120-127]()

## Chunk Catalog Scanning

The hypertable size function scans the chunk catalog to find all chunks belonging to the hypertable.

**Catalog Tables Used:**

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `_timescaledb_catalog.chunk` | Chunk metadata | `id`, `hypertable_id`, `compressed_chunk_id`, `status` |
| `_timescaledb_catalog.hypertable` | Hypertable definitions | `id`, `table_name` |

**Scan Setup:**

```mermaid
graph LR
    Init["init_scan_by_hypertable_id()"]
    SetIndex["Set index:<br/>CHUNK_HYPERTABLE_ID_INDEX"]
    SetKey["Set scan key:<br/>hypertable_id = ht_id"]
    Scan["ts_scan_iterator_create()"]
    Foreach["ts_scanner_foreach()"]
    
    Init --> SetIndex
    SetIndex --> SetKey
    SetKey --> Scan
    Scan --> Foreach
```

The scan uses the `CHUNK_HYPERTABLE_ID_INDEX` for efficient lookup of all chunks belonging to a specific hypertable [src/utils.c:1247-1252]().

Sources: [src/utils.c:1245-1253](), [src/utils.c:1300-1302]()

## Usage Examples and Performance

### When to Use Exact vs Approximate Functions

**Use `ts_relation_size` (exact) when:**
- Precise size is critical for operational decisions
- Size information is needed infrequently
- I/O overhead is acceptable
- Relation size changes frequently

**Use `ts_relation_approximate_size` (approximate) when:**
- Fast response time is important
- Approximate size is sufficient (e.g., monitoring, dashboards)
- Called frequently
- Read-mostly workloads where cache hit rate is high

**Use `ts_hypertable_approximate_size` when:**
- Need total size of a hypertable including all chunks
- Working with compressed hypertables
- Building monitoring or reporting tools
- Size trends are more important than exact values

### Performance Characteristics

**Cache Hit Behavior:**

1. **First call** (cache miss):
   - `smgrnblocks()` performs I/O
   - Populates `smgr_cached_nblocks`
   - Similar performance to exact functions

2. **Subsequent calls** (cache hit):
   - Reads from `smgr_cached_nblocks`
   - No I/O required
   - Orders of magnitude faster

**Cache Invalidation**: PostgreSQL invalidates the cache when:
- Relation is modified (INSERT, UPDATE, DELETE, TRUNCATE)
- DDL operations occur (ALTER TABLE, VACUUM, ANALYZE)
- Relation is dropped or recreated
- Explicit cache invalidation via system functions

Sources: [src/utils.c:1095-1140]()

## Integration with PostgreSQL Size Functions

TimescaleDB's size functions integrate with PostgreSQL's built-in size reporting:

**PostgreSQL Functions Called:**

| PostgreSQL Function | Purpose | Called By |
|-------------------|---------|-----------|
| `pg_total_relation_size()` | Total size including indexes and TOAST | `ts_relation_size_impl()` |
| `pg_indexes_size()` | Size of all relation indexes | `ts_relation_size_impl()` |
| `smgrnblocks()` | Block count from storage manager | `ts_try_relation_cached_size()` |
| `smgrexists()` | Check if storage fork exists | `ts_try_relation_cached_size()` |

**Storage Manager Cache Access:**
```c
// Reading cached block count for a relation
result = RelationGetSmgr(rel)->smgr_cached_nblocks[forkNum];
if (result != InvalidBlockNumber) {
    // Cache hit - use cached value
    nblocks += result;
} else {
    // Cache miss - fetch from disk
    if (smgrexists(RelationGetSmgr(rel), forkNum)) {
        nblocks += smgrnblocks(RelationGetSmgr(rel), forkNum);
    }
}
```

Sources: [src/utils.c:1073-1086](), [src/utils.c:1116-1129]()

## Error Handling and Edge Cases

**NULL OID Handling**: Functions return NULL or zeroed `RelationSize` when given an invalid OID [src/utils.c:1041-1042](), [src/utils.c:1227-1228](), [src/utils.c:1285-1286]()

**Relation Open Failures**: `ts_relation_size_impl()` uses `try_relation_open()` which returns NULL if the relation cannot be opened [src/utils.c:1067]()

**Missing Hypertable**: `ts_hypertable_approximate_size()` returns NULL if the OID does not correspond to a hypertable or continuous aggregate [src/utils.c:1291-1295]()

**Debug Wait Points**: The implementation includes debug wait points for testing:
- `DEBUG_WAITPOINT("relation_size_before_lock")` [src/utils.c:1065]()
- `DEBUG_WAITPOINT("relation_approximate_size_before_lock")` [src/utils.c:1148]()

These allow test frameworks to inject controlled delays or failures during testing.

Sources: [src/utils.c:1041-1042](), [src/utils.c:1065](), [src/utils.c:1067-1070](), [src/utils.c:1148](), [src/utils.c:1227-1228](), [src/utils.c:1285-1295]()

---

# Page: Configuration System (GUCs)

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

# Page: Version Management and Updates

# Version Management and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/label-released-prs.yaml](.github/workflows/label-released-prs.yaml)
- [cmake/GenerateScripts.cmake](cmake/GenerateScripts.cmake)
- [cmake/ScriptFiles.cmake](cmake/ScriptFiles.cmake)
- [scripts/label-released.py](scripts/label-released.py)
- [scripts/test_pg_upgrade.py](scripts/test_pg_upgrade.py)
- [sql/compat.sql](sql/compat.sql)
- [sql/updates/README.md](sql/updates/README.md)
- [sql/updates/post-update.sql](sql/updates/post-update.sql)
- [sql/updates/pre-update.sql](sql/updates/pre-update.sql)
- [sql/updates/pre-version-change.sql](sql/updates/pre-version-change.sql)
- [test/sql/updates/post.catalog.sql](test/sql/updates/post.catalog.sql)
- [test/sql/updates/post.pg_upgrade.sql](test/sql/updates/post.pg_upgrade.sql)
- [test/sql/updates/setup.pg_upgrade.sql](test/sql/updates/setup.pg_upgrade.sql)
- [tsl/test/shared/expected/compat.out](tsl/test/shared/expected/compat.out)
- [tsl/test/shared/sql/compat.sql](tsl/test/shared/sql/compat.sql)

</details>



This document explains the TimescaleDB versioning system, how update paths are generated, and the database migration mechanisms used to transition between versions.

## Version Configuration System

TimescaleDB's version information is centrally managed in `version.config`:

```
version = 2.26.0-dev
previous_version = 2.25.1
```

This configuration file drives:
- Build system versioning (`PROJECT_VERSION_MOD`)
- Update path generation (all updates from `previous_version` forward)
- Extension installation file naming (`timescaledb--2.26.0-dev.sql`)
- Update script generation (`timescaledb--2.25.1--2.26.0-dev.sql`)

The version string follows semantic versioning with an optional `-dev` suffix for development builds.

Sources: [version.config:1-3](), [sql/CMakeLists.txt:1-10]()

## Module Versioning

TimescaleDB consists of multiple loadable modules, each with version-specific naming:

| Module | File Pattern | Purpose |
|--------|--------------|---------|
| Core Extension | `timescaledb-{VERSION}.so` | Apache-licensed core functionality |
| TSL Module | `timescaledb-tsl-{VERSION}.so` | Time-Series Licensed features |
| Loader | `timescaledb.so` | Version-agnostic entry point |

The loader (`timescaledb.so`) is version-agnostic and loads the appropriate versioned modules at runtime, enabling multiple TimescaleDB versions to coexist on the same PostgreSQL installation.

Sources: [sql/CMakeLists.txt:67-76](), [src/loader/bgw_message_queue.c:1-25]()

## Overview

TimescaleDB follows PostgreSQL's extension update mechanism. When a user runs `ALTER EXTENSION timescaledb UPDATE TO 'x.y.z'`, PostgreSQL executes the appropriate update script to modify extension objects and catalog data.

```mermaid
flowchart TD
    A["User runs ALTER EXTENSION timescaledb UPDATE"] --> B["PostgreSQL locates update script\ntimescaledb--X.Y.Z--A.B.C.sql"]
    B --> C["Execute version_check.sql\nVerify START_VERSION"]
    C --> D["Apply catalog migrations\n(latest-dev.sql)"]
    D --> E["Update function definitions\n(SOURCE_FILES)"]
    E --> F["Run post-update validation\n(POST_UPDATE_FILES)"]
    F --> G["Extension updated to new version"]
```

Sources: [sql/CMakeLists.txt:175-263]()

## Update Script Generation

TimescaleDB generates update scripts for all supported version transitions using a modular approach. Rather than maintaining separate scripts for every possible path, it concatenates modfiles with current source code. For details, see [Update Script Generation](#9.1).

### MOD_FILES System

The `MOD_FILES` list in CMakeLists.txt defines all version transitions:

```cmake
set(MOD_FILES
    updates/2.9.0--2.9.1.sql
    updates/2.9.1--2.9.2.sql
    ...
    updates/2.25.0--2.25.1.sql)
```

Each modfile contains schema changes and catalog migrations specific to that version transition. For example, `updates/2.25.0--2.25.1.sql` would contain any breaking changes between those versions.

Sources: [sql/CMakeLists.txt:11-61]()

### Update Script Components

Update scripts are assembled from multiple components:

```mermaid
flowchart LR
    subgraph "Update Script Assembly"
        A["updates/version_check.sql\n(Verify source version)"] --> B["updates/START_VERSION.sql\n(Origin-specific fixes)"]
        B --> C["Transition MOD_FILES\n(Accumulated changes)"]
        C --> D["updates/latest-dev.sql\n(Current dev changes)"]
        D --> E["PRE_INSTALL_FUNCTION_FILES\n(Function definitions)"]
        E --> F["SOURCE_FILES\n(All extension objects)"]
        F --> G["POST_UPDATE_FILES\n(Post-update validation)"]
    end
```

For example, an update from 2.9.0 to 2.26.0-dev includes:
- Version check for 2.9.0
- All modfiles from 2.9.0 through 2.25.1
- Latest development changes
- All current function definitions

Sources: [sql/CMakeLists.txt:218-263]()

### CMake Generation Process

The build system processes modfiles in reverse order to construct update paths:

```mermaid
graph TD
    A["Read version.config\nCURRENT=2.26.0-dev\nPREVIOUS=2.25.1"] --> B["Parse MOD_FILES list\nExtract version transitions"]
    B --> C["For each START_VERSION:\nBuild cumulative update"]
    C --> D["Concatenate:\nversion_check +\norigin fixes +\nmodfiles +\nlatest-dev +\nsource files"]
    D --> E["Generate:\ntimescaledb--START--2.26.0-dev.sql"]
    E --> F["Install to:\nPG_SHAREDIR/extension/"]
```

The generation logic in `sql/CMakeLists.txt` implements this by:

1. Iterating through `MOD_FILES` in reverse (descending version order)
2. Accumulating modfiles into `CURR_MOD_FILES` for each starting version
3. Generating a version-specific check file with `START_VERSION` substituted
4. Concatenating all components using `cat_files()`

Sources: [sql/CMakeLists.cmake:192-263](), [version.config:1-3]()

### Version Check Mechanism

Each update script begins with a version check to prevent applying updates from incorrect starting versions:

```sql
-- updates/version_check.sql (after START_VERSION substitution)
DO $$BEGIN 
  PERFORM from pg_available_extension_versions 
  WHERE name='timescaledb' AND version='@START_VERSION@'; 
  IF NOT FOUND THEN 
    RAISE 'Version @START_VERSION@ not available'; 
  END IF; 
END$$;
```

This ensures that if a user attempts to apply an update script from version X to Y, their database must actually be at version X.

Sources: [sql/CMakeLists.cmake:233-239](), [scripts/test_update_from_version.sh:36-38]()

## Catalog Migrations

Catalog migrations modify the internal metadata tables that track hypertables, chunks, dimensions, and other TimescaleDB objects. These migrations must preserve all existing data while transforming schema.

### Migration Example: Removing dropped Column

The `updates/latest-dev.sql` file contains the most recent catalog migration. For example, rebuilding the `_timescaledb_catalog.chunk` table to remove the `dropped` column:

```sql
-- Create temporary backup
CREATE TABLE _timescaledb_internal.tmp_chunk AS 
  SELECT * from _timescaledb_catalog.chunk WHERE NOT dropped;

-- Drop dependent foreign keys
ALTER TABLE _timescaledb_catalog.chunk_constraint 
  DROP CONSTRAINT chunk_constraint_chunk_id_fkey;
...

-- Drop dependent views
DROP VIEW IF EXISTS timescaledb_information.hypertables;
DROP VIEW IF EXISTS timescaledb_information.chunks;
...

-- Recreate table without dropped column
DROP TABLE _timescaledb_catalog.chunk;
CREATE TABLE _timescaledb_catalog.chunk (
  id integer NOT NULL DEFAULT nextval('_timescaledb_catalog.chunk_id_seq'),
  hypertable_id int NOT NULL,
  schema_name name NOT NULL,
  table_name name NOT NULL,
  compressed_chunk_id integer,
  status integer NOT NULL DEFAULT 0,
  osm_chunk boolean NOT NULL DEFAULT FALSE,
  creation_time timestamptz NOT NULL,
  CONSTRAINT chunk_pkey PRIMARY KEY (id),
  CONSTRAINT chunk_schema_name_table_name_key UNIQUE (schema_name, table_name)
);

-- Restore data
INSERT INTO _timescaledb_catalog.chunk(...)
SELECT id, hypertable_id, ... FROM _timescaledb_internal.tmp_chunk;

-- Recreate indexes and constraints
CREATE INDEX chunk_hypertable_id_idx ON _timescaledb_catalog.chunk (hypertable_id);
...
ALTER TABLE _timescaledb_catalog.chunk 
  ADD CONSTRAINT chunk_compressed_chunk_id_fkey 
  FOREIGN KEY (compressed_chunk_id) REFERENCES _timescaledb_catalog.chunk(id);
```

This migration pattern is necessary because PostgreSQL does not support `ALTER TABLE DROP COLUMN` on catalog tables, requiring a full table rebuild.

Sources: [sql/updates/latest-dev.sql:1-90]()

### Downgrade Migration

The `sql/updates/reverse-dev.sql` file provides the inverse migration to downgrade from the current version to the previous version:

```sql
-- Recreate table WITH dropped column
CREATE TABLE _timescaledb_catalog.chunk (
  ...
  dropped boolean NOT NULL DEFAULT FALSE,
  ...
);

-- Restore data with dropped=false
INSERT INTO _timescaledb_catalog.chunk(..., dropped, ...)
SELECT id, hypertable_id, ..., false, ... FROM _timescaledb_internal.tmp_chunk;
```

This allows emergency rollbacks to the immediate previous version when needed.

Sources: [sql/updates/reverse-dev.sql:1-118]()

### Migration Safety

Catalog migrations follow strict safety protocols:

1. **Transaction Isolation**: All migrations run in a single transaction
2. **Foreign Key Ordering**: Drop dependent foreign keys before modifying tables
3. **View Recreation**: Drop and recreate views that depend on modified tables
4. **Data Preservation**: Always create temporary copies before destructive operations
5. **Sequence Preservation**: Save and restore sequence values to maintain ID continuity

```mermaid
flowchart TD
    A["Begin catalog migration"] --> B["CREATE TABLE tmp_chunk\n(Backup existing data)"]
    B --> C["DROP foreign keys\nDROP dependent views"]
    C --> D["DROP TABLE chunk\nCREATE TABLE chunk\n(New schema)"]
    D --> E["INSERT INTO chunk\nFROM tmp_chunk"]
    E --> F["Recreate indexes,\nconstraints, views"]
    F --> G["DROP TABLE tmp_chunk\n(Cleanup)"]
```

Sources: [sql/updates/latest-dev.sql:6-90]()

## Cross-Module Function Updates

TimescaleDB uses a cross-module function dispatch system to allow the Apache-licensed core to call into TSL-licensed features when available. During updates, function pointers must be refreshed.

### Function Dispatch Mechanism

The `ts_cm_functions` global pointer in `src/cross_module_fn.c` defaults to community stubs:

```c
// Default implementations that error if TSL not loaded
TSDLLEXPORT CrossModuleFunctions ts_cm_functions_default = {
    .compress_chunk = error_no_default_fn_pg_community,
    .decompress_chunk = error_no_default_fn_pg_community,
    ...
};

TSDLLEXPORT CrossModuleFunctions *ts_cm_functions = &ts_cm_functions_default;
```

When the TSL module loads via `ts_module_init()`, it replaces this pointer:

```c
// tsl/src/init.c
Datum ts_module_init(PG_FUNCTION_ARGS)
{
    ts_cm_functions = &tsl_cm_functions;
    ...
}
```

During extension updates, both the core and TSL modules are replaced with new versions, and the function dispatch table is reinitialized.

Sources: [src/cross_module_fn.c:279-398](), [tsl/src/init.c:206-259]()

## Downgrade Support

TimescaleDB supports downgrading to the immediate previous version for emergency rollbacks. This requires enabling `GENERATE_DOWNGRADE_SCRIPT` during build.

### Downgrade Script Generation

When `GENERATE_DOWNGRADE_SCRIPT=ON`, CMake generates a downgrade script:

```cmake
generate_downgrade_script(
    SOURCE_VERSION ${PROJECT_VERSION_MOD}
    TARGET_VERSION ${PREVIOUS_VERSION}
    INPUT_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/updates
    FILES ${CURRENT_REV_FILE})
```

This creates `timescaledb--2.26.0-dev--2.25.1.sql` that reverses changes from `updates/latest-dev.sql` using `updates/reverse-dev.sql`.

Sources: [sql/CMakeLists.cmake:78-93]()

### Downgrade Mechanics

The downgrade script inverts catalog migrations. For example, to reverse removal of the `dropped` column:

```sql
-- reverse-dev.sql recreates the dropped column
CREATE TABLE _timescaledb_catalog.chunk (
  id integer NOT NULL,
  hypertable_id int NOT NULL,
  ...
  dropped boolean NOT NULL DEFAULT FALSE,  -- Re-add dropped column
  ...
);

-- Set dropped=false for all existing chunks
INSERT INTO _timescaledb_catalog.chunk(..., dropped, ...)
SELECT ..., false, ... FROM _timescaledb_internal.tmp_chunk;
```

The downgrade migration must be manually maintained to be the logical inverse of the upgrade.

Sources: [sql/updates/reverse-dev.sql:31-80]()

### Downgrade Limitations

Downgrade scripts have inherent limitations:

1. **Single-step only**: Only immediate previous version supported
2. **Feature loss**: New features from newer version are removed
3. **Data compatibility**: May not preserve data using new features
4. **Manual maintenance**: Requires developers to write inverse migrations

Testing downgrade paths:

```bash
# scripts/test_downgrade.sh
FROM_VERSION=${CURRENT_VERSION} 
TO_VERSION=${PREV_VERSION} 
TEST_REPAIR=false 
./test_update_from_version.sh
```

Sources: [scripts/test_downgrade.sh:1-46]()

## Testing Update Paths

TimescaleDB extensively tests all update paths from supported historical versions to the current version. For details, see [Testing Update Paths](#9.3).

### Test Methodology

The `scripts/test_updates.sh` script tests updates from all supported historical versions:

```bash
# Determine supported versions based on PostgreSQL version
for version in ${ALL_VERSIONS}; do
  if [ "${minor_version}" -le 8 ]; then
    continue  # Not part of any valid update path
  elif [ "${minor_version}" -le 12 ]; then
    if [ "${PG_MAJOR_VERSION}" -le 15 ]; then
        VERSIONS="${VERSIONS} ${version}"
    fi
  ...
done

# Test each version
for version in ${VERSIONS}; do
  FROM_VERSION=${version} ./test_update_from_version.sh
done
```

Minimum supported versions by PostgreSQL version:

| PostgreSQL | Minimum TimescaleDB |
|------------|---------------------|
| PG 14      | 2.5+                |
| PG 15      | 2.9+                |
| PG 16      | 2.13+               |
| PG 17      | 2.17+               |
| PG 18      | 2.23+               |

Sources: [scripts/test_updates.sh:20-64]()

### Update Test Process

For each source version, `test_update_from_version.sh` creates four test databases:

```mermaid
flowchart TD
    A["Create 'baseline' database\nCREATE EXTENSION timescaledb VERSION 'TO_VERSION'"] --> B["Create 'updated' database\nCREATE EXTENSION timescaledb VERSION 'FROM_VERSION'\nALTER EXTENSION timescaledb UPDATE TO 'TO_VERSION'"]
    B --> C["Create 'restored' database\npg_dump updated\npg_restore to restored"]
    C --> D["Create 'repair' database\n(if TEST_REPAIR=true)\nRun integrity checks"]
    D --> E["Compare outputs:\nbaseline vs updated\nbaseline vs restored"]
    E --> F{Outputs match?}
    F -->|Yes| G["Test passes"]
    F -->|No| H["Test fails\nShow diff"]
```

The test scripts execute identical SQL workloads against all databases:

```bash
# test_update_from_version.sh
run_sql_file test/sql/updates/setup.${TEST_VERSION}.sql baseline
run_sql_file test/sql/updates/post.${TEST_VERSION}.sql baseline > post.baseline.log
run_sql_file test/sql/updates/post.${TEST_VERSION}.sql updated > post.updated.log
run_sql_file test/sql/updates/post.${TEST_VERSION}.sql restored > post.restored.log

diff -u post.baseline.log post.updated.log
diff -u post.baseline.log post.restored.log
```

Any difference in output between baseline and updated/restored indicates an update bug.

Sources: [scripts/test_update_from_version.sh:73-140]()

### Test Workloads

The test workloads (`test/sql/updates/setup.v10.sql`, etc.) exercise all major features:

- Creating and configuring hypertables
- Inserting and querying data
- Creating continuous aggregates
- Enabling compression
- Adding policies
- Testing permission systems

After update, the `post.*.sql` scripts verify:
- Catalog consistency
- Data integrity
- Feature functionality
- View definitions
- Function behavior

Sources: [scripts/test_update_from_version.sh:15-16]()

## Background Worker Coordination

Background workers must be notified of extension updates to reload with the new version. TimescaleDB uses a shared memory message queue for coordination.

### Message Queue System

The `bgw_message_queue` in `src/loader/bgw_message_queue.c` implements a circular buffer in shared memory:

```c
typedef struct MessageQueue
{
    pid_t reader_pid;     // Scheduler launcher PID
    slock_t mutex;        // Protects reader_pid
    LWLock *lock;         // Protects queue operations
    uint8 read_upto;      // Next message to read
    uint8 num_elements;   // Current queue size
    BgwMessage buffer[BGW_MQ_MAX_MESSAGES];
} MessageQueue;
```

During updates, user backends send messages to the scheduler:

```c
bool ts_bgw_message_send_and_wait(BgwMessageType message_type, Oid db_oid)
{
    BgwMessage *message = bgw_message_create(message_type, db_oid);
    
    // Enqueue message and wait for acknowledgment
    send_result = queue_add(mq, message);
    if (send_result != MESSAGE_SENT)
        return false;
    
    // Wait for scheduler to acknowledge
    mq_res = ts_shm_mq_wait_for_attach(queue, ack_queue_handle);
    ...
}
```

The scheduler launcher receives messages and restarts affected workers with the new extension version.

Sources: [src/loader/bgw_message_queue.c:38-204](), [src/loader/bgw_message_queue.c:306-329]()

### Update Flow with Workers

```mermaid
flowchart TD
    A["User: ALTER EXTENSION timescaledb UPDATE"] --> B["Update SQL script executes"]
    B --> C["ts_bgw_message_send_and_wait\n(START message)"]
    C --> D["Message queued in shared memory"]
    D --> E["Scheduler launcher reads message"]
    E --> F["Scheduler stops all workers"]
    F --> G["Update script completes"]
    G --> H["Scheduler restarts workers\nwith new version"]
```

Sources: [src/loader/bgw_message_queue.c:306-329]()

## GUC Configuration Management

Some GUCs (Grand Unified Configuration parameters) are registered differently in the TSL module to avoid duplicate registration issues.

### TSL-Specific GUC Registration

Certain GUCs like `bloom1_column_prefix` are only registered in the TSL module after `ts_module_init()`:

```c
// tsl/src/init.c
Datum ts_module_init(PG_FUNCTION_ARGS)
{
    if (register_proc_exit)
    {
        bloom1_column_prefix = default_bloom1_column_prefix;
        DefineCustomStringVariable(
            MAKE_EXTOPTION("bloom1_column_prefix"),
            "bloom filter column prefix",
            "The prefix used for metadata columns...",
            (char **) &bloom1_column_prefix,
            default_bloom1_column_prefix,
            PGC_INTERNAL, 0, NULL, NULL, NULL);
    }
}
```

This prevents issues where parallel workers would attempt to re-register the same GUC when loading the TSL module.

Sources: [tsl/src/init.c:234-256](), [src/guc.c:1-300]()

## Best Practices for Extension Updates

When updating TimescaleDB in production environments:

1. Always back up your database before updating
2. Test updates in a staging environment first
3. Schedule updates during maintenance windows
4. Monitor the update process for errors
5. Verify functionality after updates complete

Sources: [CHANGELOG.md:3-6](), [sql/updates/README.md:1-10]()

## Update Path Compatibility

TimescaleDB maintains update paths from specific minimum versions based on PostgreSQL version:

| PostgreSQL Version | Minimum TimescaleDB Version |
|-------------------|----------------------------|
| PostgreSQL 15     | TimescaleDB 2.9+           |
| PostgreSQL 16     | TimescaleDB 2.13+          |
| PostgreSQL 17     | TimescaleDB 2.17+          |

Sources: [scripts/test_updates.sh:28-60](), [CHANGELOG.md:49-52](), [CHANGELOG.md:511-516]()

## Conclusion

The Extension Update System is a critical component of TimescaleDB that ensures reliable transitions between versions while preserving data integrity. By using a modular approach to generate update scripts and extensive testing, TimescaleDB provides a robust mechanism for evolving the extension over time.

---

# Page: Update Script Generation

# Update Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backport-trigger.yaml](.github/workflows/backport-trigger.yaml)
- [.github/workflows/backport.yaml](.github/workflows/backport.yaml)
- [.github/workflows/changelog-check.yaml](.github/workflows/changelog-check.yaml)
- [.github/workflows/label-handling.yaml](.github/workflows/label-handling.yaml)
- [.github/workflows/loader_check.yml](.github/workflows/loader_check.yml)
- [.github/workflows/pr-approvals.yaml](.github/workflows/pr-approvals.yaml)
- [.github/workflows/pr-handling.yaml](.github/workflows/pr-handling.yaml)
- [.github/workflows/pr-validation.yaml](.github/workflows/pr-validation.yaml)
- [.pull-review](.pull-review)
- [CHANGELOG.md](CHANGELOG.md)
- [cmake/GenerateScripts.cmake](cmake/GenerateScripts.cmake)
- [cmake/ScriptFiles.cmake](cmake/ScriptFiles.cmake)
- [scripts/backport.py](scripts/backport.py)
- [scripts/changelog/generate.sh](scripts/changelog/generate.sh)
- [scripts/changelog/template.rfc822](scripts/changelog/template.rfc822)
- [scripts/check_changelog_format.py](scripts/check_changelog_format.py)
- [scripts/release/build_release_artefacts.sh](scripts/release/build_release_artefacts.sh)
- [scripts/test_regressions.sh](scripts/test_regressions.sh)
- [sql/CMakeLists.txt](sql/CMakeLists.txt)
- [sql/compat.sql](sql/compat.sql)
- [sql/pre_install/tables.sql](sql/pre_install/tables.sql)
- [sql/updates/README.md](sql/updates/README.md)
- [sql/updates/latest-dev.sql](sql/updates/latest-dev.sql)
- [sql/updates/reverse-dev.sql](sql/updates/reverse-dev.sql)
- [src/cross_module_fn.c](src/cross_module_fn.c)
- [src/cross_module_fn.h](src/cross_module_fn.h)
- [tsl/src/init.c](tsl/src/init.c)
- [tsl/test/shared/expected/compat.out](tsl/test/shared/expected/compat.out)
- [tsl/test/shared/expected/extension.out](tsl/test/shared/expected/extension.out)
- [tsl/test/shared/sql/compat.sql](tsl/test/shared/sql/compat.sql)
- [version.config](version.config)

</details>



## Purpose and Scope

This document describes TimescaleDB's build-time system for automatically generating SQL update scripts that allow users to upgrade their TimescaleDB installation from any historical version to the current version. The system is implemented in CMake and processes SQL source files to create PostgreSQL extension update scripts.

For information about the version management runtime system, see [Version Management and Updates](#9). For information about testing update paths, see [Testing Update Paths](#9.3).

---

## Overview

TimescaleDB maintains backward compatibility by generating update scripts for every supported historical version. When a user runs `ALTER EXTENSION timescaledb UPDATE`, PostgreSQL executes the appropriate update script to migrate their database schema and functions from their current version to the target version.

The update script generation system:
- Generates one update script per historical version (e.g., `timescaledb--2.24.0--2.26.0-dev.sql`)
- Concatenates incremental changes (MOD_FILES) along the version path
- Handles version-specific migrations and schema changes
- Validates version compatibility at runtime
- Strips potentially dangerous SQL constructs from CREATE scripts

---

## Key Components

### Version Configuration

The [version.config:1-3]() file defines the current and previous versions:

```
version = 2.27.0-dev
previous_version = 2.26.4
```

These values are parsed by CMake and used throughout the build system to:
- Generate appropriately named update script files
- Configure version checks in SQL scripts
- Determine the update path boundaries

**Sources:** [version.config:1-3](), [sql/CMakeLists.txt:88-111]()

---

### MOD_FILES List

The `MOD_FILES` list in [sql/CMakeLists.txt:11-67]() enumerates every version transition:

```cmake
set(MOD_FILES
    updates/2.9.0--2.9.1.sql
    updates/2.9.1--2.9.2.sql
    updates/2.9.2--2.9.3.sql
    ...
    updates/2.26.3--2.26.4.sql)
```

Each MOD_FILE contains:
- Schema changes for that version transition
- Data migrations
- Function updates (handled separately via PRE_INSTALL_FUNCTION_FILES)
- Catalog modifications

**Important:** A new entry must be added to MOD_FILES for every release, even if the file doesn't exist on disk (indicating no schema changes for that version).

**Sources:** [sql/CMakeLists.txt:11-67]()

---

### Update Script Generation Flow

```mermaid
graph TB
    VC["version.config<br/>(version, previous_version)"]
    MODFILES["MOD_FILES List<br/>(all version transitions)"]
    SOURCES["Source SQL Files<br/>(functions, views, tables)"]
    LATEST["latest-dev.sql<br/>(current modifications)"]
    
    CMAKE["CMake Configuration"]
    
    VC --> CMAKE
    MODFILES --> CMAKE
    SOURCES --> CMAKE
    LATEST --> CMAKE
    
    CMAKE --> LOOP["For Each Historical Version"]
    
    LOOP --> COLLECT["Collect MOD_FILES<br/>from start_version to current"]
    
    COLLECT --> CONCAT["Concatenate Script Components"]
    
    CONCAT --> PRE["PRE_UPDATE_FILES<br/>(version check)"]
    CONCAT --> MODS["Collected MOD_FILES"]
    CONCAT --> FUNCS["PRE_INSTALL_FUNCTION_FILES"]
    CONCAT --> SRC["SOURCE_FILES<br/>(extension SQL)"]
    CONCAT --> POST["POST_UPDATE_FILES"]
    
    PRE --> OUTPUT["timescaledb--X.Y.Z--CURRENT.sql"]
    MODS --> OUTPUT
    FUNCS --> OUTPUT
    SRC --> OUTPUT
    POST --> OUTPUT
    
    OUTPUT --> INSTALL["Install to pg_sharedir/extension"]
```

**Diagram: Update Script Generation Pipeline**

**Sources:** [sql/CMakeLists.txt:192-263]()

---

## Script Generation Algorithm

### Main Loop

The update script generation occurs in [sql/CMakeLists.txt:219-263](). The algorithm:

1. **Reverses the MOD_FILES list** to process versions in descending order [sql/CMakeLists.txt:179]()
2. **For each version transition** (e.g., 2.24.0 → 2.25.0):
   - Parses the START_VERSION and END_VERSION from the filename [sql/CMakeLists.txt:196]()
   - Accumulates MOD_FILES from newest to oldest [sql/CMakeLists.txt:228-230]()
   - Prepends version-specific fixes if they exist [sql/CMakeLists.txt:231-235]()
   - Concatenates all components into the final update script [sql/CMakeLists.txt:249-261]()

### Component Assembly

```mermaid
graph LR
    subgraph "Update Script Components (in order)"
        V["version_check.sql<br/>(validates source version)"]
        O["origin_version.sql<br/>(version-specific fixes)"]
        M["MOD_FILES chain<br/>(incremental changes)"]
        F["PRE_INSTALL_FUNCTION_FILES<br/>(function definitions)"]
        S["SOURCE_FILES<br/>(full extension SQL)"]
        P["POST_UPDATE_FILES<br/>(cleanup, post-processing)"]
    end
    
    V --> O --> M --> F --> S --> P
```

**Diagram: Update Script Component Order**

For example, updating from 2.24.0 to 2.27.0-dev would include:
- Version check for 2.24.0
- Any version-specific fixes for 2.24.0
- `updates/2.24.0--2.25.0.sql`
- `updates/2.25.0--2.25.1.sql`
- `updates/2.25.1--2.25.2.sql`
- `updates/2.25.2--2.26.0.sql`
- `updates/2.26.0--2.26.1.sql`
- `updates/2.26.1--2.26.2.sql`
- `updates/2.26.2--2.26.3.sql`
- `updates/2.26.3--2.26.4.sql`
- `updates/latest-dev.sql`
- Function definitions
- Complete extension SQL
- Post-update processing

**Sources:** [sql/CMakeLists.txt:219-263](), [sql/CMakeLists.txt:228-246]()

---

## File Processing Functions

### version_files()

The `version_files()` function [sql/CMakeLists.txt:97-109]() processes source files by:
- Replacing `@MODULE_PATHNAME@` with the actual library path
- Copying files from source to build directory
- Creating versioned output files

```cmake
function(version_files SRC_FILE_LIST OUTPUT_FILE_LIST)
  foreach(unversioned_file ${SRC_FILE_LIST})
    set(versioned_file ${unversioned_file})
    list(APPEND result ${CMAKE_CURRENT_BINARY_DIR}/${versioned_file})
    if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/${unversioned_file})
      configure_file(${unversioned_file} ${versioned_file} @ONLY)
    endif()
  endforeach()
endfunction()
```

### version_check_file()

The `version_check_file()` function (defined in `cmake/GenerateScripts.cmake`) creates version-specific check files:
- Generates a unique file for each START_VERSION
- Configures `START_VERSION` variable for runtime validation
- Used to ensure users are upgrading from the expected version

### cat_files() and cat_create_files()

These functions [sql/CMakeLists.txt:141-154]() and (implicitly `cat_create_files` via `STRIP_REPLACE` flag) concatenate multiple SQL files:

- **cat_files()**: Simple concatenation
- **cat_create_files()**: Concatenation with `OR REPLACE` stripping

The `OR REPLACE` removal is a security measure to prevent privilege escalation attacks during extension installation.

**Sources:** [sql/CMakeLists.txt:97-182]()

---

## Version Check Mechanism

Each update script begins with a version check to validate the source version:

```mermaid
graph TB
    START["Update Script Execution"]
    CHECK["Version Check SQL<br/>(configured with START_VERSION)"]
    VALIDATE{"Current Version<br/>== START_VERSION?"}
    
    PROCEED["Continue with Update"]
    ERROR["Abort with Error"]
    
    START --> CHECK
    CHECK --> VALIDATE
    VALIDATE -->|Yes| PROCEED
    VALIDATE -->|No| ERROR
```

**Diagram: Version Validation Flow**

The version check file is generated with the START_VERSION configured [sql/CMakeLists.txt:238-239]():

```cmake
version_check_file("updates/version_check.sql" VERSION_CHECK_VERSIONED)
list(PREPEND PRE_FILES ${VERSION_CHECK_VERSIONED})
```

This ensures that a user cannot accidentally apply an update script for the wrong source version.

**Sources:** [sql/CMakeLists.txt:238-239]()

---

## Modification Files (MOD_FILES)

### Structure

Each MOD_FILE represents schema changes for a specific version transition. Recent examples:

**latest-dev.sql** [sql/updates/latest-dev.sql:1-170]() - Current development changes:
- Drops procedures and functions like `_timescaledb_functions.repair_relation_acls()` and `_timescaledb_functions.makeaclitem()` [sql/updates/latest-dev.sql:2-3]().
- Creates watermark records for continuous aggregates for users upgrading from before 2.11.0 [sql/updates/latest-dev.sql:8-67]().
- Cleans up orphaned `compression_chunk_size` entries [sql/updates/latest-dev.sql:70-77]().
- Removes self-referential foreign keys to avoid `pg_dump` circular dependency warnings [sql/updates/latest-dev.sql:80-81]().
- Blocks upgrades if bloom filter sparse indexes exist on smallint (int2) columns due to hash function changes [sql/updates/latest-dev.sql:85-156]().
- Drops various functions, including `_timescaledb_functions.job_history_bsearch` and `_timescaledb_functions.compressed_data_column_size` [sql/updates/latest-dev.sql:159-168]().

### Adding New MOD_FILES

When creating a new release, developers must:

1. **Add entry to MOD_FILES list** [sql/CMakeLists.txt:11-67]()
2. **Create the SQL file** (if there are changes) in `sql/updates/`
3. **Update version.config** with new version numbers
4. **Test the update path** (see [Testing Update Paths](#9.3))

**Sources:** [sql/CMakeLists.txt:11-67](), [sql/updates/latest-dev.sql:1-170]()

---

## Downgrade Script Generation

TimescaleDB optionally generates downgrade scripts using Git to create reverse modifications:

```mermaid
graph LR
    CUR["Current Version SQL"]
    PREV["Previous Version SQL<br/>(from Git)"]
    
    GIT["Git Diff"]
    REV["Reverse Changes"]
    
    CUR --> GIT
    PREV --> GIT
    GIT --> REV
    
    REV --> DOWN["Downgrade Script<br/>(reverse-dev.sql)"]
    
    DOWN --> UPDATE["Update Script Generation<br/>(as MOD_FILE)"]
```

**Diagram: Downgrade Script Generation**

Configuration [sql/CMakeLists.txt:78-93]():

```cmake
if(NOT GENERATE_DOWNGRADE_SCRIPT)
  message(STATUS "Not generating downgrade script: downgrade generation disabled.")
elseif(NOT GIT_FOUND)
  message(STATUS "Not generating downgrade script: Git not available.")
else()
  generate_downgrade_script(...)
endif()
```

The `reverse-dev.sql` file [sql/updates/reverse-dev.sql:1-12]() contains the inverse operations of `latest-dev.sql`, allowing users to downgrade if needed. For example, it re-adds self-referential foreign keys that were dropped in `latest-dev.sql` [sql/updates/reverse-dev.sql:2-4](). It also drops the `BIGINT`-returning version of `compressed_data_column_size` so that the `INTEGER`-returning version can be recreated during downgrade [sql/updates/reverse-dev.sql:9-11]().

**Sources:** [sql/CMakeLists.txt:78-93](), [sql/updates/reverse-dev.sql:1-12]()

---

## Installation and Output

### Generated Files

The build process creates:

1. **Main extension SQL** [sql/CMakeLists.txt:185-189]():
   - `timescaledb--2.27.0-dev.sql` (current version, based on `PROJECT_VERSION_MOD` from [version.config:1]())
   - Used for `CREATE EXTENSION timescaledb`

2. **Update scripts** [sql/CMakeLists.txt:249-261]():
   - `timescaledb--2.9.0--2.27.0-dev.sql`
   - `timescaledb--2.9.1--2.27.0-dev.sql`
   - ... (one for each historical version)
   - Used for `ALTER EXTENSION timescaledb UPDATE`

### Installation Location

All scripts are installed to [sql/CMakeLists.txt:268-269]():
```
${PG_SHAREDIR}/extension/
```

PostgreSQL automatically discovers and uses these scripts when extension commands are executed.

**Sources:** [sql/CMakeLists.txt:185-189](), [sql/CMakeLists.txt:249-269]()

---

## Integration with Build System

### CMake Variables

Key variables configured [sql/CMakeLists.txt:1-83]():

| Variable | Source | Purpose |
|----------|--------|---------|
| `INSTALL_FILE` | `PROJECT_NAME`, `PROJECT_VERSION_MOD` | Name of the main extension SQL file |
| `MOD_FILES` | Hardcoded list | List of incremental update SQL files |
| `CURRENT_REV_FILE` | Hardcoded | Name of the downgrade script file |
| `MODULE_PATHNAME` | `libdir`, `PROJECT_VERSION_MOD` | Path to the TimescaleDB shared library |
| `LOADER_PATHNAME` | `libdir` | Path to the TimescaleDB loader library |
| `TS_MODULE_PATHNAME` | `MODULE_PATHNAME` | TimescaleDB module path for parent scope |
| `TSL_MODULE_PATHNAME` | `libdir`, `PROJECT_VERSION_MOD` | TimescaleDB TSL module path for parent scope |

### Build Targets

Update script generation is part of the `sqlupdatescripts` target [sql/CMakeLists.txt:265]():

```cmake
add_custom_target(sqlupdatescripts ALL DEPENDS ${UPDATE_SCRIPTS})
```

This ensures update scripts are built whenever the project is built.

**Sources:** [sql/CMakeLists.txt:1-83](), [sql/CMakeLists.txt:265]()

---

## Cross-Module Considerations

### TSL vs Apache

The update script system handles both Apache-licensed and TSL-licensed code:

```mermaid
graph TB
    UPDATE["Update Script"]
    
    APACHE["Apache Core<br/>(always included)"]
    TSL["TSL Features<br/>(conditionally included)"]
    
    DISPATCH["CrossModuleFunctions<br/>Dispatch System"]
    
    UPDATE --> APACHE
    UPDATE --> TSL
    
    APACHE --> DISPATCH
    TSL --> DISPATCH
    
    DISPATCH --> STUB["Default Stubs<br/>(Apache-only build)"]
    DISPATCH --> IMPL["TSL Implementation<br/>(Full build)"]
```

**Diagram: Update Scripts and Module Loading**

The update scripts install SQL function wrappers that dispatch to either:
- Default stub implementations [src/cross_module_fn.c:118-127]() (Apache-only)
- Full TSL implementations [tsl/src/init.c:70-198]() (full build)

This allows the same update script to work for both build configurations.

**Sources:** [src/cross_module_fn.c:118-396](), [tsl/src/init.c:70-198]()

---

## Testing Integration

### Test Schedules

Update script generation affects test execution. Test files are organized per PostgreSQL version:

```mermaid
graph LR
    TEMPLATES["Test Templates<br/>(*.sql.in files)"]
    VERSION["PostgreSQL Version"]
    
    CONFIGURE["Configure Template"]
    
    TEMPLATES --> CONFIGURE
    VERSION --> CONFIGURE
    
    CONFIGURE --> OUTPUT["Versioned Test File<br/>(test-15.sql, test-16.sql)"]
    
    OUTPUT --> SCHEDULE["Test Schedule"]
```

**Diagram: Test File Generation**

Similar to update scripts, test files are generated per PostgreSQL version (e.g., `test/sql/CMakeLists.txt` and `tsl/test/shared/sql/CMakeLists.txt`). The `tsl/test/shared/expected/extension.out` file lists all extension functions, and any changes to this output require adjustments in update and downgrade scripts [tsl/test/shared/expected/extension.out:10-11]().

### Update Testing

The update path testing system (see [Testing Update Paths](#9.3)) validates that all generated update scripts work correctly.

**Sources:** [tsl/test/shared/expected/extension.out:10-11]()

---

## Maintenance Guidelines

### Adding a New Version

When releasing a new version, developers must:

1. **Update version.config:**
   ```
   version = 2.27.0-dev
   previous_version = 2.26.4
   ```

2. **Add to MOD_FILES in sql/CMakeLists.txt:**
   ```cmake
   updates/2.26.4--2.27.0.sql
   ```

3. **Create MOD_FILE if needed:**
   - Create `sql/updates/2.26.4--2.27.0.sql`
   - Include schema changes, data migrations
   - Test thoroughly

4. **Update CHANGELOG.md** with release notes [CHANGELOG.md:1-268826]()

5. **Build and test:**
   ```bash
   cmake --build build
   # Run update tests
   ```

### Common Pitfalls

| Issue | Cause | Solution |
|-------|-------|----------|
| Missing update script | Forgot to add MOD_FILE entry | Always add entry, even if file is empty |
| Version check failure | Wrong START_VERSION | Verify version.config and MOD_FILE naming |
| Missing OR REPLACE | Used cat_files() instead of cat_create_files() | Use `STRIP_REPLACE` flag with `cat_files()` for CREATE scripts |
| Module path error | `@MODULE_PATHNAME@` not replaced | Ensure `version_files()` is called |

**Sources:** [sql/CMakeLists.txt:11-67](), [version.config:1-3](), [CHANGELOG.md:1-268826]()

---

## Related Files Reference

### Core Build Files
- `CMakeLists.txt` - Main project CMake
- [sql/CMakeLists.txt:1-270]() - SQL script generation
- [version.config:1-3]() - Version configuration

### Update Files
- [sql/updates/latest-dev.sql:1-170]() - Current development changes
- [sql/updates/reverse-dev.sql:1-12]() - Downgrade script

### Test Integration
- `test/sql/CMakeLists.txt` - Apache tests
- `tsl/test/sql/CMakeLists.txt` - TSL tests
- `tsl/test/shared/sql/CMakeLists.txt` - Shared tests

### Version Management
- `src/version.c` - Runtime version checking (implementation)
- `src/guc.c` - Configuration system
- [CHANGELOG.md:1-268826]() - Version history and changes

**Sources:** All files listed above

---

# Page: Backup and Restore with pg_dump

# Backup and Restore with pg_dump

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check_sql_script.py](scripts/check_sql_script.py)
- [sql/header.sql](sql/header.sql)
- [sql/metadata.sql](sql/metadata.sql)
- [sql/pre_install/cache.sql](sql/pre_install/cache.sql)
- [sql/restoring.sql](sql/restoring.sql)
- [sql/views.sql](sql/views.sql)
- [test/expected/alternate_users.out](test/expected/alternate_users.out)
- [test/expected/create_hypertable.out](test/expected/create_hypertable.out)
- [test/expected/ddl.out](test/expected/ddl.out)
- [test/expected/drop_rename_hypertable.out](test/expected/drop_rename_hypertable.out)
- [test/expected/insert_single.out](test/expected/insert_single.out)
- [test/expected/metadata.out](test/expected/metadata.out)
- [test/expected/pg_dump.out](test/expected/pg_dump.out)
- [test/expected/pg_dump_unprivileged.out](test/expected/pg_dump_unprivileged.out)
- [test/expected/tablespace.out](test/expected/tablespace.out)
- [test/sql/create_hypertable.sql](test/sql/create_hypertable.sql)
- [test/sql/ddl.sql](test/sql/ddl.sql)
- [test/sql/drop_rename_hypertable.sql](test/sql/drop_rename_hypertable.sql)
- [test/sql/insert_single.sql](test/sql/insert_single.sql)
- [test/sql/metadata.sql](test/sql/metadata.sql)
- [test/sql/pg_dump.sql](test/sql/pg_dump.sql)
- [test/sql/pg_dump_unprivileged.sql](test/sql/pg_dump_unprivileged.sql)
- [test/sql/tablespace.sql](test/sql/tablespace.sql)
- [test/sql/utils/pg_dump_aux_dump.sh](test/sql/utils/pg_dump_aux_dump.sh)
- [test/sql/utils/pg_dump_aux_restore.sh](test/sql/utils/pg_dump_aux_restore.sh)
- [test/sql/utils/pg_dump_unprivileged.sh](test/sql/utils/pg_dump_unprivileged.sh)
- [tsl/test/expected/cagg_dump.out](tsl/test/expected/cagg_dump.out)
- [tsl/test/sql/cagg_dump.sql](tsl/test/sql/cagg_dump.sql)

</details>





## Purpose and Scope

This document describes TimescaleDB's integration with PostgreSQL's `pg_dump` and `pg_restore` utilities for backing up and restoring hypertable databases. The backup and restore process preserves hypertable metadata, chunk structure, indexes, constraints, triggers, and other database objects while ensuring data consistency.

For information about version upgrades, see [Update Script Generation](#9.1). For testing update paths, see [Testing Update Paths](#9.3).

## Overview

TimescaleDB extends PostgreSQL's standard backup/restore workflow with two control functions that manage the extension state during restore operations. The process requires careful coordination to ensure that hypertable metadata and chunks are properly reconstructed in the target database.

### Backup and Restore Workflow

```mermaid
graph TD
    Source["Source Database<br/>(with TimescaleDB)"]
    PreRestore["timescaledb_pre_restore()"]
    StopBGW["Stop Background Workers"]
    Dump["pg_dump"]
    Target["Target Database<br/>(TimescaleDB installed)"]
    PreRestoreTarget["timescaledb_pre_restore()"]
    Restore["pg_restore / psql"]
    PostRestore["timescaledb_post_restore()"]
    Complete["Restored Database"]
    
    Source --> PreRestore
    PreRestore --> StopBGW
    StopBGW --> Dump
    Dump --> |"SQL dump file"| Target
    Target --> PreRestoreTarget
    PreRestoreTarget --> Restore
    Restore --> PostRestore
    PostRestore --> Complete
    
    PreRestore -.-> |"Sets timescaledb.restoring=on"| PreRestore
    PreRestoreTarget -.-> |"Sets timescaledb.restoring=on"| PreRestoreTarget
    PostRestore -.-> |"Sets timescaledb.restoring=off"| PostRestore
```

**Sources:** [test/sql/pg_dump.sql:90-110](), [test/expected/pg_dump.out:218-262]()

## Pre-Restore Phase

The `timescaledb_pre_restore()` function prepares the database for backup or restore by disabling TimescaleDB hooks and background workers.

### Function Behavior

```mermaid
stateDiagram-v2
    [*] --> Normal: Database Running
    Normal --> Restoring: timescaledb_pre_restore()
    Restoring --> Normal: timescaledb_post_restore()
    
    state Normal {
        [*] --> HooksActive
        HooksActive --> BGWActive
        BGWActive --> NormalOps: Hypertable operations
    }
    
    state Restoring {
        [*] --> HooksDisabled
        HooksDisabled --> BGWStopped
        BGWStopped --> RestoreMode: GUC restoring=on
    }
```

**Key Operations:**
- Sets the GUC parameter `timescaledb.restoring` to `on` [test/sql/pg_dump.sql:101]()
- Persists across database sessions [test/sql/pg_dump.sql:103-104]()
- Disables TimescaleDB-specific hooks during restore
- Stops background workers to prevent interference

**Sources:** [test/expected/pg_dump.out:227-243](), [test/sql/pg_dump.sql:100-104]()

### Stopping Background Workers

Before creating a backup, background workers must be stopped to ensure no active connections interfere with the dump:

```mermaid
graph LR
    PreRestore["timescaledb_pre_restore()"]
    BGWWait["bgw_wait()"]
    TerminateConns["Terminate Connections"]
    Dump["pg_dump"]
    
    PreRestore --> BGWWait
    BGWWait --> TerminateConns
    TerminateConns --> Dump
```

**Sources:** [test/sql/pg_dump.sql:192-194](), [test/expected/pg_dump.out:495-504]()

## Dump Phase

The dump phase uses standard PostgreSQL utilities with special handling for TimescaleDB catalog tables.

### What Gets Dumped

```mermaid
graph TB
    subgraph "Dumped Objects"
        HT["Hypertable Definition<br/>(CREATE TABLE)"]
        HTMeta["Hypertable Metadata<br/>(_timescaledb_catalog.hypertable)"]
        Chunks["Chunk Tables<br/>(_hyper_X_Y_chunk)"]
        ChunkMeta["Chunk Metadata<br/>(_timescaledb_catalog.chunk)"]
        Indexes["Indexes on Chunks"]
        Constraints["Constraints<br/>(CHECK, UNIQUE, FK)"]
        Triggers["Triggers"]
        ChunkSizing["Chunk Sizing Functions"]
        Metadata["Metadata Table<br/>(exported_uuid, etc.)"]
    end
    
    subgraph "NOT Dumped"
        Views["Internal Views<br/>(cache_inval_*)"]
        Stats["Job Statistics<br/>(bgw_job_stat)"]
        TempTables["Temporary Tables"]
    end
    
    HT --> HTMeta
    HTMeta --> Chunks
    Chunks --> ChunkMeta
    Chunks --> Indexes
    Chunks --> Constraints
    HT --> Triggers
    HTMeta --> ChunkSizing
    HTMeta --> Metadata
```

**Sources:** [test/expected/pg_dump.out:425-465](), [test/sql/pg_dump.sql:157-166]()

### Extension Configuration Tables

TimescaleDB uses PostgreSQL's extension configuration (`extconfig`) to mark which catalog tables should be included in `pg_dump`:

**Included in dump:**
- `_timescaledb_catalog.hypertable`
- `_timescaledb_catalog.chunk`
- `_timescaledb_catalog.dimension`
- `_timescaledb_catalog.dimension_slice`
- `_timescaledb_catalog.chunk_constraint`
- `_timescaledb_catalog.metadata`
- Other user-facing catalog tables

**Excluded from dump:**
- `_timescaledb_cache.*` (cache tables)
- `_timescaledb_internal.bgw_job_stat*` (runtime statistics)
- `_timescaledb_catalog.telemetry_event`
- Views in `timescaledb_information.*`

**Sources:** [test/expected/pg_dump.out:425-465]()

## Restore Phase

The restore phase recreates the database structure and data in the target database.

### Target Database Preparation

```mermaid
sequenceDiagram
    participant Admin
    participant TargetDB
    participant TSExtension
    participant RestoreProcess
    
    Admin->>TargetDB: CREATE EXTENSION timescaledb CASCADE
    Admin->>TargetDB: INSERT metadata (mocks existing telemetry)
    Admin->>TargetDB: UPDATE bgw_job SET scheduled=false
    Admin->>TSExtension: timescaledb_pre_restore()
    TSExtension->>TargetDB: Set timescaledb.restoring=on
    Admin->>RestoreProcess: pg_restore / psql -f dump.sql
    RestoreProcess->>TargetDB: CREATE TABLE statements
    RestoreProcess->>TargetDB: INSERT data into chunks
    RestoreProcess->>TargetDB: CREATE INDEX statements
    RestoreProcess->>TargetDB: ADD CONSTRAINT statements
    RestoreProcess->>TargetDB: CREATE TRIGGER statements
```

**Sources:** [test/sql/pg_dump.sql:92-106](), [test/expected/pg_dump.out:220-244]()

### Restoring Mode GUC

The `timescaledb.restoring` GUC is critical during restore:

| State | Value | Behavior |
|-------|-------|----------|
| Normal Operation | `off` | All TimescaleDB hooks active, normal hypertable operations |
| Restoring | `on` | Hooks disabled, allows direct catalog manipulation, prevents constraint validation |

The GUC persists across sessions, ensuring it remains active throughout the restore process:

**Sources:** [test/expected/pg_dump.out:232-254]()

## Post-Restore Phase

The `timescaledb_post_restore()` function completes the restore by re-enabling TimescaleDB functionality.

### Post-Restore Operations

```mermaid
graph TD
    Restore["Restore Complete"]
    PostRestore["timescaledb_post_restore()"]
    ResetGUC["Set timescaledb.restoring=off"]
    RestartBGW["Restart Background Workers"]
    Validation["Validate Catalog Consistency"]
    Complete["Database Ready"]
    
    Restore --> PostRestore
    PostRestore --> ResetGUC
    ResetGUC --> RestartBGW
    RestartBGW --> Validation
    Validation --> Complete
```

**Sources:** [test/sql/pg_dump.sql:108-113](), [test/expected/pg_dump.out:246-262]()

### Validation After Restore

The restore process preserves critical database properties:

**Schema Preservation:**
- All table columns with correct types and NOT NULL constraints [test/expected/pg_dump.out:290-305]()
- All indexes with correct columns and properties [test/expected/pg_dump.out:310-345]()
- All constraints (CHECK, UNIQUE, FOREIGN KEY) [test/expected/pg_dump.out:346-355]()
- All triggers with correct timing and functions [test/expected/pg_dump.out:356-365]()

**Metadata Preservation:**
- Chunk sizing functions and their references [test/expected/pg_dump.out:405-416]()
- Custom chunk interval calculation functions [test/expected/pg_dump.out:59-87]()
- Exported UUID for telemetry tracking [test/expected/pg_dump.out:272-288]()
- Hypertable configuration (compression, adaptive chunking) [test/expected/pg_dump.out:77-81]()

**Data Integrity:**
- All chunk data restored correctly [test/expected/pg_dump.out:367-382]()
- Chunk constraints properly reconstructed [test/expected/pg_dump.out:384-385]()
- Dimension slices mapped to correct chunks

**Sources:** [test/expected/pg_dump.out:263-416](), [test/sql/pg_dump.sql:115-154]()

## Preserved Objects

### Catalog Tables and Relationships

```mermaid
erDiagram
    HYPERTABLE ||--o{ DIMENSION : "has"
    HYPERTABLE ||--o{ CHUNK : "contains"
    DIMENSION ||--o{ DIMENSION_SLICE : "defines"
    CHUNK ||--o{ CHUNK_CONSTRAINT : "has"
    DIMENSION_SLICE ||--o{ CHUNK_CONSTRAINT : "referenced by"
    HYPERTABLE ||--o| CHUNK_SIZING_FUNC : "uses"
    
    HYPERTABLE {
        int id
        name schema_name
        name table_name
        name chunk_sizing_func_schema
        name chunk_sizing_func_name
        bigint chunk_target_size
    }
    
    CHUNK {
        int id
        int hypertable_id
        name schema_name
        name table_name
    }
    
    DIMENSION_SLICE {
        int id
        int dimension_id
        bigint range_start
        bigint range_end
    }
    
    CHUNK_CONSTRAINT {
        int chunk_id
        int dimension_slice_id
        name constraint_name
    }
```

**Sources:** [test/expected/pg_dump.out:196-211](), [test/expected/pg_dump.out:389-404]()

### Chunk Sizing Functions

Custom chunk sizing functions are preserved through the backup/restore process:

**Function Components:**
- Function name and schema [test/sql/pg_dump.sql:36-47]()
- Function arguments and return type [test/sql/pg_dump.sql:37-40]()
- Function body (PL/pgSQL or other language) [test/sql/pg_dump.sql:41-46]()
- Reference in `_timescaledb_catalog.hypertable` [test/expected/pg_dump.out:77-81]()

**Example Flow:**
1. Custom function created: `custom_calculate_chunk_interval(dimension_id, dimension_coord, chunk_target_size)` [test/sql/pg_dump.sql:36-47]()
2. Associated with hypertable via `set_adaptive_chunking()` [test/sql/pg_dump.sql:49-50]()
3. Function dumped as part of schema
4. Hypertable metadata references function by schema.name [test/expected/pg_dump.out:77-81]()
5. After restore, function and reference both preserved [test/expected/pg_dump.out:405-416]()

**Sources:** [test/sql/pg_dump.sql:36-54](), [test/expected/pg_dump.out:59-87](), [test/expected/pg_dump.out:405-416]()

### Indexes and Constraints

All indexes and constraints on hypertables are automatically propagated to chunks and preserved:

**Index Types Preserved:**
- B-tree indexes (time-based, composite) [test/expected/pg_dump.out:120-127]()
- Unique indexes (must include all partition keys) [test/expected/pg_dump.out:47-49](), [test/expected/pg_dump.out:120]()
- Partial indexes (with WHERE clauses) [test/expected/pg_dump.out:18-22]()
- Expression indexes

**Constraint Types Preserved:**
- CHECK constraints (dimension bounds)
- UNIQUE constraints (partition-key inclusive) [test/expected/pg_dump.out:47-49]()
- Exclusion constraints
- Chunk-specific constraints (dimension_slice references) [test/expected/pg_dump.out:196-211]()

**Sources:** [test/expected/pg_dump.out:117-152](), [test/expected/pg_dump.out:310-345]()

### Triggers

Triggers defined on hypertables are preserved and automatically propagated to chunks:

**Trigger Preservation:**
- Trigger function definitions [test/sql/pg_dump.sql:27-33]()
- Trigger timing (BEFORE/AFTER) [test/sql/pg_dump.sql:56]()
- Trigger events (INSERT/UPDATE/DELETE) [test/sql/pg_dump.sql:56]()
- FOR EACH ROW/STATEMENT specification [test/sql/pg_dump.sql:57]()
- Propagation to existing and future chunks

**Sources:** [test/sql/pg_dump.sql:27-58](), [test/expected/pg_dump.out:153-162](), [test/expected/pg_dump.out:346-355]()

## Metadata Handling

### Exported UUID

The `exported_uuid` in the metadata table tracks database identity for telemetry:

**Backup Behavior:**
- Original database's `exported_uuid` is preserved in dump [test/sql/pg_dump.sql:83]()
- Target database may have a different UUID before restore [test/sql/pg_dump.sql:95-96]()

**Restore Behavior:**
- Original `exported_uuid` overwrites target database's UUID [test/expected/pg_dump.out:272-273]()
- Ensures telemetry continuity across backup/restore
- Only one `exported_uuid` entry exists after restore [test/expected/pg_dump.out:274-275]()

**Sources:** [test/sql/pg_dump.sql:83-84](), [test/sql/pg_dump.sql:95-96](), [test/expected/pg_dump.out:212-213](), [test/expected/pg_dump.out:272-288]()

### User Metadata

Custom metadata entries (not telemetry-related) are also preserved:

```sql
INSERT INTO _timescaledb_catalog.metadata 
VALUES ('metadata_test', 'FOO', false);
```

All such entries are included in the dump and restored with their original values.

**Sources:** [test/sql/pg_dump.sql:84](), [test/expected/pg_dump.out:213](), [test/expected/pg_dump.out:283-288]()

## Permissions and Security

### Required Privileges

**For `timescaledb_pre_restore()`:**
- Must be executed by superuser or database owner
- Regular users cannot call this function (error code 42501) [test/expected/pg_dump.out:480-484]()

**For `timescaledb_post_restore()`:**
- Must be executed by superuser or database owner
- Regular users cannot call this function (error code 42501) [test/expected/pg_dump.out:485-489]()

**For `pg_dump`:**
- Requires SELECT permission on all dumped tables
- Typically requires superuser or database owner

**For `pg_restore`:**
- Requires CREATE permission on schemas
- Requires ownership or superuser for creating tables/indexes

**Sources:** [test/sql/pg_dump.sql:168-186](), [test/expected/pg_dump.out:467-490]()

### Permission Test Results

```mermaid
graph LR
    User["Regular User"]
    PreRestore["timescaledb_pre_restore()"]
    PostRestore["timescaledb_post_restore()"]
    Error["ERROR 42501<br/>Insufficient Privilege"]
    
    User -->|"Attempts"| PreRestore
    User -->|"Attempts"| PostRestore
    PreRestore --> Error
    PostRestore --> Error
```

**Sources:** [test/expected/pg_dump.out:480-489]()

## Database Cloning with CREATE DATABASE

TimescaleDB databases can be cloned using PostgreSQL's `CREATE DATABASE ... WITH TEMPLATE` syntax:

### Clone Process

```mermaid
sequenceDiagram
    participant Admin
    participant SourceDB
    participant TSExtension
    participant PostgreSQL
    participant TargetDB
    
    Admin->>SourceDB: timescaledb_pre_restore()
    TSExtension->>SourceDB: Stop background workers
    Admin->>SourceDB: REVOKE CONNECT, set allow_connections=off
    Admin->>SourceDB: Terminate active connections
    Admin->>PostgreSQL: CREATE DATABASE target WITH TEMPLATE source
    PostgreSQL->>TargetDB: Copy all data and schema
    Admin->>SourceDB: GRANT CONNECT, set allow_connections=on
    Admin->>TargetDB: Test basic operations
    TargetDB->>TargetDB: create_hypertable() works
    TargetDB->>TargetDB: INSERT works
```

**Key Steps:**
1. Call `timescaledb_pre_restore()` on source database [test/sql/pg_dump.sql:191]()
2. Ensure no active connections to source [test/sql/pg_dump.sql:196-207]()
3. Use `CREATE DATABASE ... WITH TEMPLATE` [test/sql/pg_dump.sql:209]()
4. Extension is automatically copied with the template
5. No need to call `timescaledb_post_restore()` (already in normal state)

**Sources:** [test/sql/pg_dump.sql:191-222](), [test/expected/pg_dump.out:491-547]()

### Template Database Restrictions

When using a database as a template:
- No other sessions can be connected to the template database [test/sql/pg_dump.sql:196]()
- Background workers must be stopped [test/sql/pg_dump.sql:192-194]()
- The `allow_connections` flag should be set to `off` during cloning [test/sql/pg_dump.sql:198]()

**Sources:** [test/sql/pg_dump.sql:196-207](), [test/expected/pg_dump.out:506-520]()

## Complete Example

### Backup Procedure

```sql
-- On source database (as superuser)
\c source_db postgres

-- Stop background workers
SELECT timescaledb_pre_restore();
SELECT bgw_wait('source_db', 60, FALSE);

-- Perform backup
\! pg_dump -h localhost -U postgres -d source_db -f backup.sql

-- Re-enable TimescaleDB (optional, if continuing to use source)
-- SELECT timescaledb_post_restore();
```

### Restore Procedure

```sql
-- On target database (as superuser)
\c target_db postgres

-- Install extension
CREATE EXTENSION timescaledb CASCADE;

-- Disable background jobs (optional, but recommended)
UPDATE _timescaledb_catalog.bgw_job SET scheduled = false;

-- Prepare for restore
SELECT timescaledb_pre_restore();

-- Verify GUC is set
SHOW timescaledb.restoring;  -- Should show 'on'

-- Restore from dump
\! psql -h localhost -U postgres -d target_db -f backup.sql

-- Complete restore
SELECT timescaledb_post_restore();

-- Verify GUC is reset
SHOW timescaledb.restoring;  -- Should show 'off'

-- Stop background workers before using as template
SELECT _timescaledb_functions.stop_background_workers();
```

**Sources:** [test/sql/pg_dump.sql:86-113](), [test/expected/pg_dump.out:214-262]()

## Validation Queries

After restore, verify the following:

### Dependent Objects Count
```sql
-- Should match count from source database
SELECT count(*) FROM pg_depend
WHERE refclassid = 'pg_extension'::regclass
  AND refobjid = (SELECT oid FROM pg_extension WHERE extname = 'timescaledb');
```

**Sources:** [test/sql/pg_dump.sql:115-119](), [test/expected/pg_dump.out:263-270]()

### Catalog Consistency
```sql
-- Verify hypertable metadata
SELECT * FROM _timescaledb_catalog.hypertable;

-- Verify chunks exist
SELECT * FROM _timescaledb_catalog.chunk;

-- Verify chunk constraints
SELECT * FROM _timescaledb_catalog.chunk_constraint;
```

**Sources:** [test/sql/pg_dump.sql:146](), [test/sql/pg_dump.sql:157-166](), [test/expected/pg_dump.out:384-385](), [test/expected/pg_dump.out:425-465]()

### Schema Verification
```sql
-- Compare table schemas
SELECT * FROM test.show_columns('hypertable_name');
SELECT * FROM test.show_columns('_timescaledb_internal._hyper_X_Y_chunk');

-- Compare indexes
SELECT * FROM test.show_indexes('hypertable_name');

-- Compare constraints
SELECT * FROM test.show_constraints('hypertable_name');
```

**Sources:** [test/sql/pg_dump.sql:129-136](), [test/expected/pg_dump.out:290-365]()

### Data Verification
```sql
-- Verify data matches
SELECT count(*) FROM hypertable_name;
SELECT * FROM hypertable_name ORDER BY time LIMIT 10;
```

**Sources:** [test/sql/pg_dump.sql:139-144](), [test/expected/pg_dump.out:367-382]()

---

# Page: Testing Update Paths

# Testing Update Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/label-released-prs.yaml](.github/workflows/label-released-prs.yaml)
- [.github/workflows/trigger-package-tests.yaml](.github/workflows/trigger-package-tests.yaml)
- [scripts/docker-build.sh](scripts/docker-build.sh)
- [scripts/label-released.py](scripts/label-released.py)
- [scripts/test_downgrade.sh](scripts/test_downgrade.sh)
- [scripts/test_pg_upgrade.py](scripts/test_pg_upgrade.py)
- [scripts/test_update_from_version.sh](scripts/test_update_from_version.sh)
- [scripts/test_update_smoke.sh](scripts/test_update_smoke.sh)
- [scripts/test_updates.sh](scripts/test_updates.sh)
- [sql/updates/post-update.sql](sql/updates/post-update.sql)
- [sql/updates/pre-update.sql](sql/updates/pre-update.sql)
- [sql/updates/pre-version-change.sql](sql/updates/pre-version-change.sql)
- [test/sql/updates/cleanup.bigint.sql](test/sql/updates/cleanup.bigint.sql)
- [test/sql/updates/cleanup.chunk_skipping.sql](test/sql/updates/cleanup.chunk_skipping.sql)
- [test/sql/updates/cleanup.compression.sql](test/sql/updates/cleanup.compression.sql)
- [test/sql/updates/cleanup.constraints.sql](test/sql/updates/cleanup.constraints.sql)
- [test/sql/updates/cleanup.continuous_aggs.v2.sql](test/sql/updates/cleanup.continuous_aggs.v2.sql)
- [test/sql/updates/cleanup.policies.sql](test/sql/updates/cleanup.policies.sql)
- [test/sql/updates/cleanup.timestamp.sql](test/sql/updates/cleanup.timestamp.sql)
- [test/sql/updates/cleanup.v8.sql](test/sql/updates/cleanup.v8.sql)
- [test/sql/updates/cleanup.v9.sql](test/sql/updates/cleanup.v9.sql)
- [test/sql/updates/post.catalog.sql](test/sql/updates/post.catalog.sql)
- [test/sql/updates/post.continuous_aggs.sql](test/sql/updates/post.continuous_aggs.sql)
- [test/sql/updates/post.continuous_aggs.v2.sql](test/sql/updates/post.continuous_aggs.v2.sql)
- [test/sql/updates/post.continuous_aggs.v3.sql](test/sql/updates/post.continuous_aggs.v3.sql)
- [test/sql/updates/post.integrity_test.sql](test/sql/updates/post.integrity_test.sql)
- [test/sql/updates/post.pg_upgrade.sql](test/sql/updates/post.pg_upgrade.sql)
- [test/sql/updates/post.v7.sql](test/sql/updates/post.v7.sql)
- [test/sql/updates/post.v8.sql](test/sql/updates/post.v8.sql)
- [test/sql/updates/setup.catalog.sql](test/sql/updates/setup.catalog.sql)
- [test/sql/updates/setup.continuous_aggs.sql](test/sql/updates/setup.continuous_aggs.sql)
- [test/sql/updates/setup.pg_upgrade.sql](test/sql/updates/setup.pg_upgrade.sql)
- [test/sql/updates/setup.policies.sql](test/sql/updates/setup.policies.sql)
- [test/sql/updates/setup.roles.sql](test/sql/updates/setup.roles.sql)

</details>





## Purpose and Scope

This document describes the TimescaleDB update path testing system, which validates that users can successfully upgrade from any supported previous version to the current version. The testing framework ensures data integrity, catalog consistency, and feature compatibility across version transitions.

For information about how update scripts are generated, see [Update Script Generation](#9.1). For details on backup and restore integration, see [Backup and Restore with pg_dump](#9.2).

## Overview

The update testing system validates three critical upgrade scenarios:

| Scenario | Description | Purpose |
|----------|-------------|---------|
| **Updated Database** | Install old version → upgrade to new version | Validates ALTER EXTENSION UPDATE path |
| **Restored Database** | Dump updated database → restore to fresh instance | Validates pg_dump/pg_restore compatibility |
| **Repair Database** | Update with integrity testing enabled | Validates catalog consistency and repair functions |

The system automatically tests all applicable previous versions based on PostgreSQL version compatibility and creates a baseline database with the current version for comparison.

**Sources:** [scripts/test_updates.sh:1-131](), [scripts/test_update_from_version.sh:1-141]()

## Test Infrastructure Components

```mermaid
graph TB
    subgraph "Entry Points"
        TU["test_updates.sh<br/>(orchestrator)"]
        TUV["test_update_from_version.sh<br/>(single version test)"]
        TD["test_downgrade.sh<br/>(downgrade test)"]
        TSM["test_update_smoke.sh<br/>(smoke test)"]
        TPG["test_pg_upgrade.py<br/>(pg_upgrade test)"]
    end
    
    subgraph "Version Management"
        VC["version.config<br/>previous_version, version"]
        GT["git tag --sort=taggerdate"]
        VF["Version Filter Logic<br/>(lines 28-64)"]
    end
    
    subgraph "Build System"
        BD["build_update_pg{N}<br/>(build directory)"]
        CMAKE["CMake with<br/>GENERATE_DOWNGRADE_SCRIPT=ON"]
        INSTALL["make install<br/>(to PG_EXTENSION_DIR)"]
    end
    
    subgraph "Test Databases"
        BASELINE["baseline:<br/>fresh install of TO_VERSION"]
        UPDATED["updated:<br/>FROM_VERSION → TO_VERSION"]
        RESTORED["restored:<br/>pg_dump → pg_restore"]
        REPAIR["repair:<br/>with integrity tests"]
        SMOKE_UPGRADE["smoke_upgrade:<br/>FROM_VERSION → TO_VERSION"]
        SMOKE_CLEAN["smoke_clean:<br/>fresh install of TO_VERSION"]
        SMOKE_RESTORE["smoke_restore:<br/>pg_dump → pg_restore"]
        PG_UPGRADE_OLD["pg_upgrade_old:<br/>old PG version"]
        PG_UPGRADE_NEW["pg_upgrade_new:<br/>new PG version"]
    end
    
    subgraph "Test SQL Files"
        ROLES["setup.roles.sql"]
        PRE["pre.testing.sql"]
        SETUP["setup.{TEST_VERSION}.sql"]
        CHECK["setup.check.sql"]
        POST["post.{TEST_VERSION}.sql"]
        INTEGRITY["post.integrity_test.sql"]
        PRE_SMOKE["pre.smoke.sql"]
        POST_SMOKE["post.smoke.sql"]
        SETUP_PG_UPGRADE["setup.pg_upgrade.sql"]
        POST_PG_UPGRADE["post.pg_upgrade.sql"]
    end
    
    subgraph "Validation"
        DIFF["diff -u baseline vs updated"]
        LOGS["*.log files in OUTPUT_DIR"]
    end
    
    TU --> VC
    TU --> GT
    GT --> VF
    VC --> VF
    VF --> TUV
    TD --> TUV
    
    TU --> BD
    BD --> CMAKE
    CMAKE --> INSTALL
    
    TUV --> BASELINE
    TUV --> UPDATED
    TUV --> RESTORED
    TUV --> REPAIR
    
    TSM --> SMOKE_UPGRADE
    TSM --> SMOKE_CLEAN
    TSM --> SMOKE_RESTORE
    
    TPG --> PG_UPGRADE_OLD
    TPG --> PG_UPGRADE_NEW
    
    BASELINE --> ROLES
    BASELINE --> PRE
    BASELINE --> SETUP
    BASELINE --> CHECK
    BASELINE --> POST
    
    UPDATED --> ROLES
    UPDATED --> PRE
    UPDATED --> SETUP
    UPDATED --> CHECK
    UPDATED --> POST
    
    RESTORED --> POST
    
    REPAIR --> INTEGRITY
    
    SMOKE_UPGRADE --> PRE_SMOKE
    SMOKE_UPGRADE --> SETUP
    SMOKE_UPGRADE --> POST_SMOKE
    
    SMOKE_CLEAN --> PRE_SMOKE
    SMOKE_CLEAN --> SETUP
    SMOKE_CLEAN --> POST_SMOKE
    
    SMOKE_RESTORE --> POST_SMOKE
    
    PG_UPGRADE_OLD --> ROLES
    PG_UPGRADE_OLD --> PRE
    PG_UPGRADE_OLD --> SETUP
    PG_UPGRADE_OLD --> SETUP_PG_UPGRADE
    PG_UPGRADE_OLD --> CHECK
    PG_UPGRADE_OLD --> POST_PG_UPGRADE
    
    PG_UPGRADE_NEW --> POST_PG_UPGRADE
    
    POST --> DIFF
    DIFF --> LOGS
```

**Sources:** [scripts/test_updates.sh:1-131](), [scripts/test_update_from_version.sh:1-141](), [scripts/test_downgrade.sh:1-47](), [scripts/test_update_smoke.sh:1-200](), [scripts/test_pg_upgrade.py:1-120]()

## Version Filtering Logic

The `test_updates.sh` script determines which versions to test based on PostgreSQL compatibility. Not all TimescaleDB versions support all PostgreSQL versions.

```mermaid
graph TD
    START["All git tags<br/>^[2].[0-9]+.[0-9]+$"]
    
    MAXVER["MAX_VERSION from<br/>version.config"]
    
    CHECK1{"minor > max_minor<br/>OR<br/>patch > max_patch?"}
    
    CHECK2{"minor <= 8?"}
    
    CHECK3{"minor <= 12?"}
    
    CHECK4{"minor <= 16?"}
    
    CHECK5{"minor <= 22?"}
    
    PG14["PG 14-15<br/>Include version"]
    PG15["PG 14-16<br/>Include version"]
    PG16["PG 14-17<br/>Include version"]
    ALWAYS["All PG versions<br/>Include version"]
    
    SKIP1["Skip:<br/>Too new"]
    SKIP2["Skip:<br/>Too old (<=2.8)"]
    
    START --> MAXVER
    MAXVER --> CHECK1
    CHECK1 -->|Yes| SKIP1
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| SKIP2
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| PG14
    CHECK3 -->|No| CHECK4
    CHECK4 -->|Yes| PG15
    CHECK4 -->|No| CHECK5
    CHECK5 -->|Yes| PG16
    CHECK5 -->|No| ALWAYS
```

**Version Compatibility Table:**

| TimescaleDB Minor Version | Minimum PostgreSQL | Maximum PostgreSQL | Notes |
|---------------------------|-------------------|-------------------|-------|
| ≤ 2.8 | N/A | N/A | Not tested (too old) |
| 2.9 - 2.12 | 14 | 15 | PG 16+ not supported |
| 2.13 - 2.16 | 14 | 16 | PG 17+ not supported |
| 2.17 - 2.22 | 14 | 17 | Full support range |
| ≥ 2.23 | 14 | Latest | Current development |

**Sources:** [scripts/test_updates.sh:20-64]()

## Build Process for Update Testing

Before running tests, the script ensures all necessary version files are installed:

```mermaid
sequenceDiagram
    participant S as test_updates.sh
    participant B as Build System
    participant G as Git
    participant I as make install
    participant E as PG_EXTENSION_DIR
    
    S->>S: Create build_update_pg{N} dir
    S->>S: Initialize with bootstrap
    
    loop For each test version
        S->>E: Check timescaledb--{version}.sql exists?
        alt Version not installed
            S->>G: git checkout {version}
            G-->>S: Version checked out
            S->>B: make -C build_dir
            B-->>S: Build complete
            S->>I: sudo make install
            I-->>E: Install to extension dir
            S->>G: git checkout {GIT_REF}
        end
    end
    
    Note over S,E: Build current version last
    S->>G: git checkout {GIT_REF}
    S->>B: make -C build_dir
    S->>I: sudo make install
    
    Note over S,E: Current loader always used
```

The build uses specific CMake flags for update testing:

- `CMAKE_BUILD_TYPE=Release` - Optimize for testing speed
- `GENERATE_DOWNGRADE_SCRIPT=ON` - Create downgrade paths
- `ASSERTIONS=ON` - Enable runtime checks
- `REGRESS_CHECKS=OFF` / `TAP_CHECKS=OFF` - Skip normal test suite

**Sources:** [scripts/test_updates.sh:68-86]()

## Test Database Creation Process

The `test_update_from_version.sh` script creates multiple databases to validate different upgrade scenarios:

```mermaid
sequenceDiagram
    participant Script as test_update_from_version.sh
    participant PG as PostgreSQL Instance
    participant B as baseline DB
    participant U as updated DB
    participant R as restored DB
    participant Rep as repair DB
    
    Script->>PG: initdb
    Script->>PG: pg_ctl start with settings
    Script->>PG: CREATE ROLE statements
    
    Note over Script,B: Baseline: Fresh Install
    Script->>PG: CREATE DATABASE baseline
    Script->>B: CREATE EXTENSION timescaledb VERSION TO_VERSION
    Script->>B: Execute pre.testing.sql
    Script->>B: Execute setup.{TEST_VERSION}.sql
    Script->>B: CHECKPOINT
    Script->>B: Execute setup.check.sql
    
    Note over Script,U: Updated: Upgrade Path
    Script->>PG: CREATE DATABASE updated
    Script->>U: CREATE EXTENSION timescaledb VERSION FROM_VERSION
    Script->>U: Execute pre.testing.sql
    Script->>U: Execute setup.{TEST_VERSION}.sql
    Script->>U: CHECKPOINT
    Script->>U: ALTER EXTENSION timescaledb UPDATE TO TO_VERSION
    Script->>U: Execute setup.check.sql
    
    Note over Script,R: Restored: Dump/Restore
    Script->>PG: CREATE DATABASE restored
    Script->>R: CREATE EXTENSION timescaledb VERSION TO_VERSION
    Script->>R: ALTER DATABASE SET timescaledb.restoring='on'
    Script->>U: pg_dump -Fc
    U-->>Script: updated.dump
    Script->>R: pg_restore updated.dump
    Script->>R: ALTER DATABASE RESET timescaledb.restoring
    
    Note over Script,Rep: Repair: Integrity Testing
    alt TEST_REPAIR=true
        Script->>PG: CREATE DATABASE repair
        Script->>Rep: CREATE EXTENSION timescaledb VERSION FROM_VERSION
        Script->>Rep: Execute setup.repair.sql
        Script->>Rep: ALTER EXTENSION timescaledb UPDATE TO TO_VERSION
        Script->>Rep: Execute post.repair.sql
        Script->>Rep: Execute post.integrity_test.sql
    end
```

**Environment Variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `FROM_VERSION` | `previous_version` from version.config | Starting version for upgrade |
| `TO_VERSION` | `version` from version.config | Target version for upgrade |
| `TEST_REPAIR` | `false` | Enable integrity testing |
| `TEST_VERSION` | `v10` | Test suite version (v8/v9/v10) |
| `OUTPUT_DIR` | `update_test/{FROM}_{TO}` | Output directory for logs |
| `PGPORT` | Auto-selected | Port for test instance |

**Sources:** [scripts/test_update_from_version.sh:9-106]()

## Test SQL File Structure

The update tests use a versioned hierarchy of SQL files:

```mermaid
graph TB
    subgraph "Setup Phase"
        ROLES["setup.roles.sql<br/>Create test roles"]
        PRE["pre.testing.sql<br/>Pre-upgrade setup"]
        V8["setup.v8.sql<br/>PG 14-15 compatibility"]
        V9["setup.v9.sql<br/>Includes v8 + chunk skipping"]
        V10["setup.v10.sql<br/>Latest test suite"]
        CHECK["setup.check.sql<br/>Verify initial state"]
        SETUP_CAGG["setup.continuous_aggs.sql"]
        SETUP_POLICIES["setup.policies.sql"]
        SETUP_PG_UPGRADE["setup.pg_upgrade.sql"]
    end
    
    subgraph "Post-Upgrade Validation"
        POST8["post.v8.sql"]
        POST9["post.v9.sql"]
        POST10["post.v10.sql"]
        REPAIR["post.repair.sql<br/>Repair operations"]
        INTEGRITY["post.integrity_test.sql<br/>Catalog consistency"]
        POST_CAGG["post.continuous_aggs.sql"]
        POST_CAGG_V2["post.continuous_aggs.v2.sql"]
        POST_CAGG_V3["post.continuous_aggs.v3.sql"]
        POST_PG_UPGRADE["post.pg_upgrade.sql"]
        POST_CATALOG["post.catalog.sql"]
    end
    
    subgraph "Cleanup"
        CLEAN8["cleanup.v8.sql"]
        CLEAN9["cleanup.v9.sql<br/>Includes chunk_skipping"]
        CLEANCHUNK["cleanup.chunk_skipping.sql"]
        CLEAN_CAGG_V2["cleanup.continuous_aggs.v2.sql"]
        CLEAN_POLICIES["cleanup.policies.sql"]
    end
    
    V9 --> V8
    V10 --> V9
    V10 --> SETUP_CAGG
    V10 --> SETUP_POLICIES
    
    POST9 --> POST8
    POST10 --> POST9
    POST10 --> POST_CAGG
    POST10 --> POST_CAGG_V2
    POST10 --> POST_CAGG_V3
    POST10 --> POST_CATALOG
    
    CLEAN9 --> CLEAN8
    CLEAN9 --> CLEANCHUNK
    CLEAN9 --> CLEAN_CAGG_V2
    CLEAN9 --> CLEAN_POLICIES
```

**Test Version Selection Logic:**

```
if ts_minor_version >= 22:
    TEST_VERSION = v11
elif ts_minor_version >= 20:
    TEST_VERSION = v10
elif ts_minor_version >= 16:
    TEST_VERSION = v9
else:
    TEST_VERSION = v8
```

**Sources:** [scripts/test_updates.sh:94-110](), [test/sql/updates/cleanup.v9.sql:1-7](), [test/sql/updates/cleanup.v8.sql:1-6](), [test/sql/updates/setup.continuous_aggs.sql:1-200](), [test/sql/updates/post.continuous_aggs.sql:1-105](), [test/sql/updates/post.continuous_aggs.v2.sql:1-36](), [test/sql/updates/post.continuous_aggs.v3.sql:1-10](), [test/sql/updates/setup.policies.sql:1-58](), [test/sql/updates/post.catalog.sql:1-176]()

## Validation and Comparison

After creating all test databases, the script executes post-upgrade validation and compares results:

```mermaid
graph LR
    subgraph "Execute Post Scripts"
        B["baseline DB"]
        U["updated DB"]
        R["restored DB"]
        
        POST["post.{TEST_VERSION}.sql"]
        
        B --> POST
        U --> POST
        R --> POST
    end
    
    subgraph "Generate Outputs"
        BLOG["post.baseline.log"]
        ULOG["post.updated.log"]
        RLOG["post.restored.log"]
        
        POST --> BLOG
        POST --> ULOG
        POST --> RLOG
    end
    
    subgraph "Normalize Outputs"
        NORM["sed: Normalize bloom filter names<br/>_ts_meta_v2_bl* → regress-test-bloom_*"]
        
        BLOG --> NORM
        ULOG --> NORM
        RLOG --> NORM
    end
    
    subgraph "Compare Results"
        DIFF1["diff -u baseline vs updated"]
        DIFF2["diff -u baseline vs restored"]
        
        NORM --> DIFF1
        NORM --> DIFF2
        
        DIFF1 --> D1FILE["baseline_vs_updated.diff"]
        DIFF2 --> D2FILE["baseline_vs_restored.diff"]
    end
    
    subgraph "Test Result"
        CHECK{"Any diff files<br/>exist?"}
        PASS["Exit 0: Success"]
        FAIL["Exit 1: Failure"]
        
        D1FILE --> CHECK
        D2FILE --> CHECK
        CHECK -->|No diffs| PASS
        CHECK -->|Diffs found| FAIL
    end
```

The normalization step removes non-deterministic identifiers from logs:

```bash
sed -i -E -e 's!"*_ts_meta_v2_bl[0-9A-Za-z]+_([_0-9A-Za-z]+)"*!regress-test-bloom_\1!g'
```

This ensures bloom filter names don't cause spurious test failures.

**Sources:** [scripts/test_update_from_version.sh:108-141]()

## Downgrade Testing

The `test_downgrade.sh` script validates that downgrade paths work correctly:

```mermaid
sequenceDiagram
    participant Script as test_downgrade.sh
    participant VC as version.config
    participant Build as Build System
    participant Test as test_update_from_version.sh
    
    Script->>VC: Read CURRENT_VERSION
    Script->>VC: Read PREV_VERSION
    
    Note over Script: Build previous version
    Script->>Build: git checkout PREV_VERSION
    Script->>Build: make & install
    
    Note over Script: Build current version
    Script->>Build: git checkout GIT_REF
    Script->>Build: make & install
    
    Note over Script: Run downgrade test
    Script->>Test: FROM_VERSION=CURRENT_VERSION
    Script->>Test: TO_VERSION=PREV_VERSION
    Script->>Test: TEST_REPAIR=false
    Test-->>Script: return_code
    
    alt return_code != 0
        Script->>Script: Exit 1 (failure)
    else
        Script->>Script: Exit 0 (success)
    end
```

Downgrade scripts are generated when `GENERATE_DOWNGRADE_SCRIPT=ON` is set during CMake configuration. These scripts reverse the changes made by upgrade scripts, allowing rollback to previous versions.

**Sources:** [scripts/test_downgrade.sh:1-47]()

## Smoke Testing

The `test_update_smoke.sh` script provides a lightweight update test designed for environments with limited permissions, such as Timescale Forge. It focuses on basic functionality and `pg_dump`/`pg_restore` compatibility without requiring superuser privileges or the ability to create new roles/databases.

```mermaid
sequenceDiagram
    participant Script as test_update_smoke.sh
    participant PG as PostgreSQL Instance
    participant UPGRADE_DB as "Upgrade DB"
    participant CLEAN_DB as "Clean DB"
    participant RESTORE_DB as "Restore DB"
    
    Script->>Script: Parse CONNECTION_STRING
    Script->>Script: Set PG environment variables
    
    Note over Script,PG: Setup Upgrade DB
    Script->>UPGRADE_DB: cleanup.{TEST_VERSION}.sql
    Script->>UPGRADE_DB: DROP EXTENSION IF EXISTS timescaledb CASCADE
    Script->>UPGRADE_DB: pre.cleanup.sql
    Script->>UPGRADE_DB: CREATE EXTENSION timescaledb VERSION CURRENT_VERSION
    Script->>UPGRADE_DB: pre.smoke.sql
    Script->>UPGRADE_DB: setup.{TEST_VERSION}.sql
    Script->>UPGRADE_DB: ALTER EXTENSION timescaledb UPDATE TO NEXT_VERSION
    
    Script->>UPGRADE_DB: pg_dump -Fc (to DUMPFILE)
    Script->>UPGRADE_DB: post.{TEST_VERSION}.sql (to UPGRADE_OUT)
    Script->>UPGRADE_DB: cleanup.{TEST_VERSION}.sql
    
    Note over Script,PG: Setup Clean DB
    Script->>CLEAN_DB: DROP EXTENSION IF EXISTS timescaledb CASCADE
    Script->>CLEAN_DB: pre.cleanup.sql
    Script->>CLEAN_DB: CREATE EXTENSION timescaledb VERSION NEXT_VERSION
    Script->>CLEAN_DB: pre.smoke.sql
    Script->>CLEAN_DB: setup.{TEST_VERSION}.sql
    Script->>CLEAN_DB: post.{TEST_VERSION}.sql (to CLEAN_OUT)
    Script->>CLEAN_DB: cleanup.{TEST_VERSION}.sql
    
    Note over Script,PG: Setup Restore DB
    Script->>RESTORE_DB: DROP EXTENSION IF EXISTS timescaledb CASCADE
    Script->>RESTORE_DB: pre.cleanup.sql
    Script->>RESTORE_DB: CREATE EXTENSION timescaledb VERSION NEXT_VERSION
    Script->>RESTORE_DB: SELECT timescaledb_pre_restore()
    Script->>RESTORE_DB: pg_restore DUMPFILE
    Script->>RESTORE_DB: SELECT timescaledb_post_restore()
    Script->>RESTORE_DB: post.{TEST_VERSION}.sql (to RESTORE_OUT)
    Script->>RESTORE_DB: cleanup.{TEST_VERSION}.sql
    
    Script->>Script: diff -u UPGRADE_OUT CLEAN_OUT
    Script->>Script: diff -u RESTORE_OUT CLEAN_OUT
    Script->>Script: Report results
```

The script uses `PGOPTS` to pass variables like `TEST_VERSION`, `WITH_SUPERUSER=false`, and `WITH_ROLES=false` to `psql` to adapt to restricted environments.

**Sources:** [scripts/test_update_smoke.sh:1-200]()

## `pg_upgrade` Testing

The `test_pg_upgrade.py` script validates TimescaleDB's compatibility with PostgreSQL's `pg_upgrade` utility. This test ensures that a TimescaleDB-enabled database can be upgraded to a newer PostgreSQL major version while preserving TimescaleDB's internal state and data.

```mermaid
sequenceDiagram
    participant Script as test_pg_upgrade.py
    participant OLD_PG as "Old PostgreSQL Node"
    participant NEW_PG as "New PostgreSQL Node"
    
    Script->>Script: Get PGVERSIONOLD, PGVERSIONNEW from environment
    Script->>Script: Initialize working directory
    
    Script->>OLD_PG: Initialize node (initdb, set_default_conf)
    Script->>OLD_PG: Start node
    Script->>OLD_PG: CREATE DATABASE pg_upgrade_test
    Script->>OLD_PG: CREATE EXTENSION timescaledb
    Script->>OLD_PG: Execute pre.testing.sql
    Script->>OLD_PG: Execute setup.{TEST_VERSION}.sql
    Script->>OLD_PG: Execute setup.pg_upgrade.sql
    Script->>OLD_PG: CHECKPOINT
    Script->>OLD_PG: Execute setup.check.sql
    Script->>OLD_PG: Execute post.pg_upgrade.sql (capture output)
    Script->>OLD_PG: Stop node
    
    Script->>NEW_PG: Initialize node (initdb, set_default_conf)
    Script->>NEW_PG: Perform pg_upgrade from OLD_PG
    Script->>NEW_PG: Start node
    Script->>NEW_PG: Execute post.pg_upgrade.sql (capture output)
    Script->>NEW_PG: Stop node
    
    Script->>Script: Compare outputs from OLD_PG and NEW_PG
    Script->>Script: Report success/failure
```

The script uses the `testgres` library to manage PostgreSQL nodes. It sets up an old PostgreSQL instance with TimescaleDB, populates it with data, performs the `pg_upgrade` operation, and then verifies the integrity of the upgraded database.

**Sources:** [scripts/test_pg_upgrade.py:1-120]()

## CI/CD Integration

The update testing system integrates with GitHub Actions workflows:

```mermaid
graph TB
    subgraph "CI Configuration"
        MATRIX["gh_matrix_builder.py<br/>Generate test matrix"]
        UPDATE_YAML["update-test.yaml<br/>Workflow definition"]
    end
    
    subgraph "Test Execution"
        CHECKOUT["Checkout repository"]
        SETUP["Setup PostgreSQL"]
        BUILD["Build TimescaleDB"]
        RUN["Run test_updates.sh"]
    end
    
    subgraph "Parallel Testing"
        PG14["PostgreSQL 14<br/>Test versions 2.9+"]
        PG15["PostgreSQL 15<br/>Test versions 2.9+"]
        PG16["PostgreSQL 16<br/>Test versions 2.13+"]
        PG17["PostgreSQL 17<br/>Test versions 2.17+"]
    end
    
    subgraph "Results"
        LOGS["Collect logs"]
        ARTIFACTS["Upload artifacts"]
        STATUS["Report status"]
    end
    
    MATRIX --> UPDATE_YAML
    UPDATE_YAML --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> BUILD
    BUILD --> RUN
    
    RUN --> PG14
    RUN --> PG15
    RUN --> PG16
    RUN --> PG17
    
    PG14 --> LOGS
    PG15 --> LOGS
    PG16 --> LOGS
    PG17 --> LOGS
    
    LOGS --> ARTIFACTS
    ARTIFACTS --> STATUS
```

The CI system runs update tests for each supported PostgreSQL version in parallel, testing all applicable TimescaleDB versions. Logs and diff files are collected as artifacts for debugging failures.

**Sources:** [scripts/test_updates.sh:1-131](), [.github/workflows/trigger-package-tests.yaml:1-56]()

## Key Test Functions and Variables

### Main Entry Points

| Function/Script | Purpose | Key Parameters |
|----------------|---------|----------------|
| `test_updates.sh` | Orchestrates testing of all versions | `PG_MAJOR_VERSION`, `GIT_REF` |
| `test_update_from_version.sh` | Tests upgrade from single version | `FROM_VERSION`, `TO_VERSION`, `TEST_VERSION` |
| `test_downgrade.sh` | Tests downgrade paths | `CURRENT_VERSION`, `PREV_VERSION` |
| `test_update_smoke.sh` | Lightweight update test for restricted environments | `CURRENT_VERSION`, `NEXT_VERSION`, `CONNECTION_STRING` |
| `test_pg_upgrade.py` | Tests `pg_upgrade` compatibility | `PGVERSIONOLD`, `PGVERSIONNEW`, `TEST_VERSION` |

### Helper Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `run_sql()` | [scripts/test_update_from_version.sh:26-29]() | Execute SQL command with error checking |
| `run_sql_file()` | [scripts/test_update_from_version.sh:31-34]() | Execute SQL file with error checking |
| `check_version()` | [scripts/test_update_from_version.sh:36-38]() | Verify extension version is available |
| `cleanup()` | [scripts/test_update_from_version.sh:42-51]() | Stop PostgreSQL and clean up test data |
| `set_default_conf()` | [scripts/test_pg_upgrade.py:11-20]() | Sets common PostgreSQL configuration for `pg_upgrade` nodes |
| `initialize_node()` | [scripts/test_pg_upgrade.py:36-40]() | Initializes a PostgreSQL node for `pg_upgrade` testing |

### PostgreSQL Configuration

The test PostgreSQL instance uses specific settings for reliability:

```bash
-c unix_socket_directories=${UNIX_SOCKET_DIR}
-c timezone=GMT
-c client_min_messages=warning
-c port=${PGPORT}
-c max_prepared_transactions=100
-c shared_preload_libraries=timescaledb
-c timescaledb.telemetry_level=off
-c timescaledb.enable_compression_ratio_warnings=off
-c max_worker_processes=0
-c log_statement=all
```

Note: `max_worker_processes=0` disables background workers during testing to ensure deterministic behavior.

**Sources:** [scripts/test_update_from_version.sh:62-62]()

## Troubleshooting Update Test Failures

When update tests fail, examine these artifacts in the `OUTPUT_DIR`:

| File | Contents | Purpose |
|------|----------|---------|
| `initdb.log` | Database initialization output | Check cluster creation |
| `postgres.log` | PostgreSQL server logs | Review server errors |
| `baseline.log` | Baseline database creation | Verify fresh install |
| `updated.log` | Updated database creation | Check upgrade process |
| `restored.log` | Restored database creation | Validate dump/restore |
| `repair.log` | Repair database operations | Review integrity checks |
| `post.baseline.log` | Post-upgrade baseline queries | Expected results |
| `post.updated.log` | Post-upgrade updated queries | Actual results after upgrade |
| `post.restored.log` | Post-upgrade restored queries | Results after restore |
| `baseline_vs_updated.diff` | Differences between baseline and updated | Upgrade inconsistencies |
| `baseline_vs_restored.diff` | Differences between baseline and restored | Restore inconsistencies |

Common failure patterns:

1. **Catalog schema mismatch**: Check for missing migrations in update scripts
2. **Data loss**: Verify chunk data preservation during upgrade
3. **Function signature changes**: Ensure backward compatibility or proper migration
4. **Index inconsistencies**: Check index recreation logic

**Sources:** [scripts/test_update_from_version.sh:53-141]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci_settings.py](.github/ci_settings.py)
- [.github/gh_config_reader.py](.github/gh_config_reader.py)
- [.github/gh_matrix_builder.py](.github/gh_matrix_builder.py)
- [.github/workflows/abi.yaml](.github/workflows/abi.yaml)
- [.github/workflows/coccinelle.yaml](.github/workflows/coccinelle.yaml)
- [.github/workflows/code_style.yaml](.github/workflows/code_style.yaml)
- [.github/workflows/coverity.yaml](.github/workflows/coverity.yaml)
- [.github/workflows/libfuzzer.yaml](.github/workflows/libfuzzer.yaml)
- [.github/workflows/linux-32bit-build-and-test.yaml](.github/workflows/linux-32bit-build-and-test.yaml)
- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/memory-tests.yaml](.github/workflows/memory-tests.yaml)
- [.github/workflows/pg_upgrade-test.yaml](.github/workflows/pg_upgrade-test.yaml)
- [.github/workflows/sanitizer-build-and-test.yaml](.github/workflows/sanitizer-build-and-test.yaml)
- [.github/workflows/shellcheck.yaml](.github/workflows/shellcheck.yaml)
- [.github/workflows/snapshot-abi.yaml](.github/workflows/snapshot-abi.yaml)
- [.github/workflows/sqlsmith.yaml](.github/workflows/sqlsmith.yaml)
- [.github/workflows/tests-fail-on-old-code.yaml](.github/workflows/tests-fail-on-old-code.yaml)
- [.github/workflows/update-test.yaml](.github/workflows/update-test.yaml)
- [.github/workflows/windows-build-and-test.yaml](.github/workflows/windows-build-and-test.yaml)
- [.unreleased/pr_9610](.unreleased/pr_9610)
- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/build-defs.cmake](src/build-defs.cmake)
- [src/cache.c](src/cache.c)
- [src/cache.h](src/cache.h)
- [src/init.c](src/init.c)
- [tsl/src/CMakeLists.txt](tsl/src/CMakeLists.txt)
- [tsl/src/build-defs.cmake](tsl/src/build-defs.cmake)
- [tsl/test/src/CMakeLists.txt](tsl/test/src/CMakeLists.txt)

</details>





## Purpose and Scope

This guide provides practical instructions for developers contributing to TimescaleDB. It covers setting up your development environment, building the extension, running tests, and understanding the CI/CD pipeline. For architectural concepts, see page 1.1 (Extension Architecture and License Model). For detailed build system documentation, see page 10.1 (Build System and Compilation).

This guide assumes familiarity with C programming, PostgreSQL extension development, and Git workflows.

---

## Development Workflow Overview

The typical development workflow for TimescaleDB involves local development followed by automated CI testing:

**Diagram: Development Workflow**
```mermaid
graph TB
    Setup["Initial Setup"]
    Edit["Edit Source Code"]
    Build["Build Extension"]
    Install["Install Extension"]
    Test["Run Tests Locally"]
    Commit["Git Commit"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    CI["CI/CD Pipeline"]
    Review["Code Review"]
    Merge["Merge"]
    
    Setup --> Edit
    Edit --> Build
    Build -->|Success| Install
    Build -->|Failure| Edit
    Install --> Test
    Test -->|Pass| Commit
    Test -->|Fail| Edit
    Commit --> Push
    Push --> PR
    PR --> CI
    CI -->|Pass| Review
    CI -->|Fail| Edit
    Review -->|Approved| Merge
    Review -->|Changes Requested| Edit
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:1-396](), [CMakeLists.txt:1-727]()

---

## Getting Started

### Prerequisites

Before contributing to TimescaleDB, ensure you have:

**Diagram: Development Environment Setup**
```mermaid
graph LR
    Dev["Development<br/>Machine"]
    PG["PostgreSQL<br/>15/16/17/18"]
    CMake["CMake 3.15+"]
    Compiler["C Compiler<br/>GCC/Clang"]
    Git["Git"]
    Tools["Development Tools<br/>pg_config, make"]
    
    Dev --> PG
    Dev --> CMake
    Dev --> Compiler
    Dev --> Git
    Dev --> Tools
```

| Tool | Purpose | Version | Detection |
|------|---------|---------|-----------|
| PostgreSQL | Target database | 15.10+, 16.6+, 17.2+, 18.0+ | [CMakeLists.txt:78-86]() |
| CMake | Build system | 3.15+ | [CMakeLists.txt:1]() |
| C Compiler | Code compilation | GCC 8+, Clang 14+ | [CMakeLists.txt:205-213]() |
| Git | Version control | Any recent | [CMakeLists.txt:344]() |
| pg_config | PostgreSQL config | From PG install | [CMakeLists.txt:78-86]() |

**Supported Platforms:**
- Linux: Ubuntu 22.04+, Debian, RHEL, CentOS
- macOS: Intel and Apple Silicon
- Windows: Windows Server 2025 (limited support)

**PostgreSQL Version Support:**

Defined in [.github/ci_settings.py:14-28]():
- PostgreSQL 15: 15.10 - 15.17
- PostgreSQL 16: 16.6 - 16.13
- PostgreSQL 17: 17.2 - 17.9
- PostgreSQL 18: 18.0 - 18.3

The build system validates PostgreSQL version at [CMakeLists.txt:372-376]().

**Sources:** [CMakeLists.txt:1-86](), [.github/ci_settings.py:1-32](), [CMakeLists.txt:205-213](), [CMakeLists.txt:372-376]()

### Initial Setup

**1. Clone the repository:**
```bash
git clone https://github.com/timescale/timescaledb.git
cd timescaledb
```

**2. Ensure PostgreSQL is installed and accessible:**
```bash
# Verify pg_config is in PATH
which pg_config
pg_config --version

# Or specify explicitly
export PG_CONFIG=/path/to/pg_config
```

**3. Install development dependencies:**

On Ubuntu/Debian:
```bash
sudo apt-get install cmake gcc make postgresql-server-dev-15
```

On macOS:
```bash
brew install cmake gcc postgresql@15
```

**Sources:** [CMakeLists.txt:64-86]()

---

## Building TimescaleDB

### Quick Build

The simplest way to build TimescaleDB:

```bash
# Configure and build (creates build/ directory)
./bootstrap
make -C build

# Install to PostgreSQL
sudo make -C build install
```

The `bootstrap` script is a wrapper around CMake that configures the build in the `build/` directory. For details, see [Build System and Compilation](#10.1).

**Sources:** [CMakeLists.txt:1-10]()

### Common Build Configurations

**Debug build with assertions:**
```bash
./bootstrap -DCMAKE_BUILD_TYPE=Debug -DASSERTIONS=ON
make -C build
sudo make -C build install
```

**Apache-only build (no TSL features):**
```bash
./bootstrap -DAPACHE_ONLY=ON
make -C build
sudo make -C build install
```

**Build with code coverage:**
```bash
./bootstrap -DCODECOVERAGE=ON
make -C build
make -C build installcheck
make -C build coverage  # Generate HTML report
```

**Build with linting enabled:**
```bash
./bootstrap -DLINTER=ON -DWARNINGS_AS_ERRORS=ON
make -C build
```

**Sources:** [CMakeLists.txt:11-36](), [CMakeLists.txt:154-231](), [CMakeLists.txt:524-571]()

### Build System Overview

**Diagram: Build System Components**
```mermaid
graph TB
    Bootstrap["./bootstrap"]
    CMakeRoot["CMakeLists.txt"]
    VersionCfg["version.config"]
    
    Bootstrap --> CMakeRoot
    CMakeRoot --> VersionCfg
    CMakeRoot --> FindPG["Find PostgreSQL<br/>pg_config"]
    CMakeRoot --> SrcBuild["src/CMakeLists.txt"]
    CMakeRoot --> TSLBuild["tsl/CMakeLists.txt"]
    CMakeRoot --> SQLBuild["sql/CMakeLists.txt"]
    CMakeRoot --> TestBuild["test/CMakeLists.txt"]
    
    FindPG --> Validate["Validate Version<br/>15-18 supported"]
    
    SrcBuild --> CoreSO["timescaledb-VERSION.so"]
    TSLBuild --> TSLSO["timescaledb-tsl-VERSION.so"]
    SQLBuild --> SQLFiles["*.sql, *.control"]
    TestBuild --> TestSched["Test schedules"]
    
    CoreSO --> Install["make install"]
    TSLSO --> Install
    SQLFiles --> Install
```

The build system uses CMake to detect PostgreSQL, validate versions, and compile the extension. Key build options are defined at [CMakeLists.txt:11-36]() and compiler flags at [CMakeLists.txt:233-322]().

For detailed build system documentation, see [Build System and Compilation](#10.1).

**Sources:** [CMakeLists.txt:1-727](), [src/CMakeLists.txt:1-137]()

### Module Initialization

When the extension is loaded, PostgreSQL calls the `_PG_init()` function defined at [src/init.c:94-133](). This function:

1. Validates extension version and server compatibility
2. Initializes internal caches (`_cache_init` at [src/cache.c:100-103](), `_hypertable_cache_init` at [src/hypertable_cache.c:100-103]())
3. Sets up cache invalidation callbacks (`_cache_invalidate_init` at [src/cache_invalidate.c:100-103]())
4. Registers planner and executor hooks (`_planner_init` at [src/planner/planner.c:100-103](), `_executor_init` at [src/executor/executor.c:100-103]())
5. Initializes process utility hooks (`_process_utility_init` at [src/process_utility.c:100-103]())
6. Sets up GUC parameters (`_guc_init` at [src/guc.c:100-103]())
7. Registers cleanup callback (`cleanup_on_pg_proc_exit` at [src/init.c:70-91]())

The TSL module is loaded separately via `ts_post_load_init()` at [src/init.c:136-146]() to avoid parallel worker issues.

For detailed module initialization documentation, see [Module Initialization](#10.2).

**Diagram: Extension Initialization Sequence**
```mermaid
sequenceDiagram
    participant PG as PostgreSQL
    participant Init as _PG_init
    participant Subsys as Subsystems
    participant TSL as TSL Module
    
    PG->>Init: "Load extension"
    Init->>Init: "ts_extension_check_version()"
    Init->>Init: "ts_extension_check_server_version()"
    Init->>Subsys: "_cache_init()"
    Init->>Subsys: "_hypertable_cache_init()"
    Init->>Subsys: "_cache_invalidate_init()"
    Init->>Subsys: "_planner_init()"
    Init->>Subsys: "_process_utility_init()"
    Init->>Subsys: "_guc_init()"
    Init->>Subsys: "_executor_init()"
    Init->>PG: "Register on_proc_exit callback"
    
    Note over Init,TSL: "TSL loaded later via ts_post_load_init()"
    
    PG->>TSL: "Call ts_post_load_init()"
    TSL->>TSL: "ts_license_enable_module_loading()"
```

**Sources:** [src/init.c:94-146](), [src/init.c:70-91]()

---

## Testing

### Test Types

TimescaleDB uses multiple test frameworks to ensure correctness:

| Test Type | Framework | Location | Purpose |
|-----------|-----------|----------|---------|
| SQL Regression | `pg_regress` | `test/sql/`, `tsl/test/sql/` | Functional correctness |
| Isolation | `pg_isolation_regress` | `test/isolation/specs/` | Concurrency behavior |
| TAP | Perl `Test::More` | `test/perl/` | Complex scenarios |
| Update | Shell script | `scripts/test_updates.sh` | Version migrations |

For detailed testing framework documentation, see [Testing Framework](#10.3).

**Sources:** [test/sql/CMakeLists.txt:1-176](), [CMakeLists.txt:500-521](), [CMakeLists.txt:668-700]()

### Running Tests

**Run all regression tests:**
```bash
make -C build installcheck
```

**Run specific tests:**
```bash
make -C build installcheck TESTS="create_hypertable compression"
```

**Run TSL tests:**
```bash
make -C build regresschecklocal-t
```

**Run with ignored tests:**
```bash
make -C build installcheck IGNORES="bgw_launcher telemetry net"
```

**Run update tests:**
```bash
./scripts/test_updates.sh
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:205-215](), [.github/workflows/update-test.yaml:54-63]()

### Test Organization

Tests are organized into parallel groups for efficiency:

**Diagram: Test Execution Organization**
```mermaid
graph TB
    TestSuite["Test Suite"]
    
    Solo["Solo Tests<br/>Run serially first"]
    Parallel["Parallel Tests<br/>Run in groups"]
    
    TestSuite --> Solo
    TestSuite --> Parallel
    
    Solo --> SoloList["alter<br/>bgw_launcher<br/>index<br/>tablespace<br/>telemetry"]
    
    Parallel --> Group1["Group 1<br/>20 tests"]
    Parallel --> Group2["Group 2<br/>20 tests"]
    Parallel --> GroupN["Group N<br/>..."]
```

Solo tests defined at [test/sql/CMakeLists.txt:93-104]() run first to avoid interference. Parallel groups are generated at [test/sql/CMakeLists.txt:166-173]().

**Sources:** [test/sql/CMakeLists.txt:93-104](), [test/sql/CMakeLists.txt:166-173]()

### Understanding Test Failures

When tests fail, check:

**1. Regression diffs:**
```bash
find build -name regression.diffs -exec cat {} \;
```

**2. PostgreSQL logs:**
```bash
cat postmaster.log
cat postmaster.json  # Structured log format
```

**3. Test output:**
```bash
cat build/test/results/*.out
diff -u test/expected/testname.out build/test/results/testname.out
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:235-253]()

---

## CI/CD Pipeline

The CI/CD pipeline runs automatically on pull requests and provides comprehensive testing across platforms and PostgreSQL versions. For detailed CI/CD documentation, see [CI/CD Pipeline](#10.4).

### CI Workflow Overview

**Diagram: CI/CD Pipeline Execution**
```mermaid
graph TB
    PR["Pull Request<br/>or Push"]
    PathFilter["Path Filter<br/>Check changed files"]
    MatrixGen["Matrix Generator<br/>gh_matrix_builder.py"]
    
    PR --> PathFilter
    PathFilter -->|Changed .github/,src/,test/| MatrixGen
    PathFilter -->|No relevant changes| Skip["Skip CI"]
    
    MatrixGen --> Matrix["Test Matrix"]
    
    Matrix --> Linux["Linux Jobs<br/>PG 15-18"]
    Matrix --> Windows["Windows Jobs<br/>PG 15-18"]
    Matrix --> Mac["macOS Jobs<br/>PG 15-18"]
    Matrix --> Special["Special Jobs<br/>32-bit, sanitizer"]
    
    Linux --> BuildTest["Build & Test"]
    Windows --> BuildTest
    Mac --> BuildTest
    Special --> BuildTest
    
    BuildTest --> Artifacts["Collect Artifacts"]
    BuildTest --> Upload["Upload Results"]
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:18-76](), [.github/gh_matrix_builder.py:1-418]()

### Key CI Workflows

| Workflow | File | Purpose |
|----------|------|---------|
| Regression | `linux-build-and-test.yaml` | Main test suite on Linux |
| Windows | `windows-build-and-test.yaml` | Windows platform tests |
| 32-bit | `linux-32bit-build-and-test.yaml` | 32-bit architecture |
| Sanitizer | `sanitizer-build-and-test.yaml` | Memory error detection |
| Update | `update-test.yaml` | Version migration |
| ABI | `abi.yaml` | Binary compatibility |
| SQLsmith | `sqlsmith.yaml` | Fuzz testing |
| Memory Tests | `memory-tests.yaml` | Memory leak detection |
| Code Style | `code_style.yaml` | Code formatting and linting |
| Coccinelle | `coccinelle.yaml` | Semantic patching |

**Sources:** [.github/workflows/linux-build-and-test.yaml:1-397](), [.github/workflows/windows-build-and-test.yaml:1-366](), [.github/workflows/linux-32bit-build-and-test.yaml:1-183](), [.github/workflows/sanitizer-build-and-test.yaml:1-174](), [.github/workflows/update-test.yaml:1-131](), [.github/workflows/abi.yaml:1-140](), [.github/workflows/sqlsmith.yaml:1-174](), [.github/workflows/memory-tests.yaml](), [.github/workflows/code_style.yaml:1-170](), [.github/workflows/coccinelle.yaml]()

### CI Test Matrix

The matrix builder at [.github/gh_matrix_builder.py:45-414]() generates test configurations based on:

**For Pull Requests:**
- PostgreSQL 15.17, 16.13, 17.9, 18.3 (latest versions)
- Debug build type
- Ubuntu 22.04, macOS 15
- Coverage enabled on PG 18

**For Scheduled/Push:**
- All PostgreSQL versions (earliest and latest)
- Debug, Release, and ApacheOnly builds
- Additional platforms and configurations
- PostgreSQL snapshot testing

**Sources:** [.github/gh_matrix_builder.py:45-414](), [.github/ci_settings.py:14-31]()

### Monitoring CI Results

**Check CI status:**
1. View GitHub Actions tab in pull request
2. Click on failed jobs to see logs
3. Download artifacts (regression diffs, coredumps, logs)

**Common CI failures:**
- Regression test differences: Check `regression.diffs` artifact
- Coredumps: Check `Stacktraces` artifact
- Build errors: Check job logs

**Sources:** [.github/workflows/linux-build-and-test.yaml:254-311]()

---

## Code Quality and Formatting

### Code Formatting

TimescaleDB enforces consistent formatting with automated tools:

```bash
# Format all code
make -C build format

# Format C code only
make -C build clang-format

# Format CMake files
make -C build cmake-format

# Format Perl tests
make -C build perltidy
```

| Tool | Language | Configuration | Required Version |
|------|----------|---------------|------------------|
| clang-format | C | `.clang-format` | 14+ |
| cmake-format | CMake | (defaults) | Any |
| perltidy | Perl | `.perltidyrc` | Any |

The formatting targets are defined at [CMakeLists.txt:425-498]().

**Sources:** [CMakeLists.txt:425-498](), [.github/workflows/code_style.yaml:10-108]()

### Static Analysis

**Enable clang-tidy linting:**
```bash
./bootstrap -DLINTER=ON
make -C build
```

Configured at [CMakeLists.txt:524-571]() with checks:
- `clang-diagnostic-*`: Compiler diagnostics
- `clang-analyzer-*`: Static analyzer
- `bugprone-*`: Bug-prone patterns
- `readability-*`: Code readability

**Sources:** [CMakeLists.txt:524-571]()

### Compiler Warnings

Warning flags are configured at [CMakeLists.txt:233-322](). Key settings:

**Strict warnings enabled:**
- `-Wall -Wextra`: Standard sets
- `-Wmissing-prototypes`: Require function declarations
- `-Werror=vla`: Ban variable-length arrays
- `-Wimplicit-fallthrough`: Require fallthrough annotations

**Warnings as errors:** Enabled by default in Debug builds, controlled by `-DWARNINGS_AS_ERRORS`.

**Sources:** [CMakeLists.txt:217-231](), [CMakeLists.txt:233-322]()

---

## Common Development Tasks

### Adding a New Feature

**1. Create a branch:**
```bash
git checkout -b feature/my-feature
```

**2. Implement the feature:**
- Add C code in `src/` (Apache) or `tsl/src/` (TSL)
- Add SQL functions in `sql/` or `tsl/sql/`
- Update catalog schema if needed

**3. Add tests:**
- Create test file in `test/sql/` or `tsl/test/sql/`
- Add expected output in `test/expected/`
- Update test schedule in CMakeLists.txt if adding new test

**4. Build and test:**
```bash
./bootstrap
make -C build
sudo make -C build install
make -C build installcheck
```

**5. Format and lint:**
```bash
make -C build format
```

### Fixing a Bug

**1. Reproduce the issue:**
- Create a minimal test case
- Add to test suite if not covered

**2. Debug:**
```bash
# Build with debug symbols
./bootstrap -DCMAKE_BUILD_TYPE=Debug -DASSERTIONS=ON
make -C build
sudo make -C build install

# Run specific test
make -C build installcheck TESTS="failing_test"

# Use GDB if needed
gdb --args postgres -D /path/to/datadir
```

**3. Fix and verify:**
- Make code changes
- Rebuild and retest
- Ensure all tests pass

### Updating Tests

**When test output changes legitimately:**

```bash
# Run test and capture new output
make -C build installcheck TESTS="test_name"

# Copy new output to expected/
cp build/test/results/test_name.out test/expected/test_name.out

# Commit the updated expected output
git add test/expected/test_name.out
git commit -m "Update test_name expected output"
```

### Working with TSL Features

TSL (Timescale Software License) features are in `tsl/`:

```bash
# Build with TSL (default)
./bootstrap
make -C build

# Build Apache-only (no TSL)
./bootstrap -DAPACHE_ONLY=ON
make -C build
```

The CrossModuleFunctions system at [src/cross_module_fn.c]() dispatches between Apache and TSL implementations. See page 1.1 (Extension Architecture and License Model).

### Debugging Coredumps

**On Linux:**
```bash
# List coredumps
coredumpctl list

# Examine most recent
coredumpctl gdb

# Commands in GDB:
bt full          # Full backtrace
frame N          # Switch to frame
info locals      # Local variables
```

**On macOS:**
```bash
# Coredumps in /cores
ls -l /cores

# Debug with lldb
lldb /path/to/postgres -c /cores/core.PID
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:270-291]()

---

## Best Practices

### Before Submitting a Pull Request

**Pre-submission checklist:**

```bash
# 1. Format code
make -C build format

# 2. Build with warnings as errors
./bootstrap -DWARNINGS_AS_ERRORS=ON
make -C build

# 3. Run full test suite
make -C build installcheck

# 4. Check symbol exports
./build/scripts/export_prefix_check.sh

# 5. Run update tests (if changing catalog/SQL)
./scripts/test_updates.sh
```

**Sources:** [CMakeLists.txt:425-498](), [.github/workflows/linux-build-and-test.yaml:202-203]()

### Code Style Guidelines

**General principles:**
- Follow existing code style in the file
- Use descriptive variable and function names
- Add comments for complex logic
- Avoid variable-length arrays (VLAs)
- Mark intentional switch fallthroughs with `/* fallthrough */`

**Function naming:**
- Public API: `ts_*` prefix
- Internal: `module_*` prefix
- Static functions: no prefix

**Memory management:**
- Use PostgreSQL memory contexts
- Free allocated memory or use appropriate context
- Check for NULL returns from allocation

**Error handling:**
- Use `ereport()` for errors
- Set appropriate error codes (ERRCODE_*)
- Provide helpful error messages

### Testing Best Practices

**Write good tests:**
- Test both success and failure cases
- Use meaningful test names
- Keep tests focused and independent
- Add comments explaining test purpose

**Test organization:**
- Core functionality: `test/sql/`
- TSL features: `tsl/test/sql/`
- Concurrency: `test/isolation/specs/`
- Complex scenarios: `test/perl/`

**Version-specific tests:**
- Use templates (`.sql.in`) for version differences
- Test with all supported PostgreSQL versions locally if possible

### Performance Considerations

**When adding new features:**
- Profile performance impact on large datasets
- Consider impact on query planning time
- Avoid unnecessary catalog lookups
- Use caches where appropriate

**Memory usage:**
- Be mindful of memory context lifetime
- Clean up long-lived allocations
- Test with large datasets

### Documentation

**When adding public APIs:**
- Add SQL function documentation
- Update relevant wiki pages
- Add examples in comments
- Consider user-facing documentation needs

**Internal documentation:**
- Document complex algorithms
- Explain non-obvious design decisions
- Add references to related code

---

## Troubleshooting Common Issues

### Build Failures

**PostgreSQL not found:**
- Ensure `pg_config` is in PATH
- Use `PG_CONFIG=/path/to/pg_config ./bootstrap`

**OpenSSL mismatch:**
- PostgreSQL must be built with `--with-openssl`
- Error at [CMakeLists.txt:604-609]()

**Compiler version mismatch:**
- Build system tries to use same compiler as PostgreSQL
- Logic at [CMakeLists.txt:118-145]()

### Test Failures

**Test output differs from expected:**
- May be due to PostgreSQL version differences
- Check if test has version-specific expected output
- Update test template if needed

**Test database startup fails:**
- Check port conflicts (tests use non-standard ports)
- Check `postmaster.log` for startup errors

**Coredumps:**
- CI automatically captures stack traces
- Locally: `coredumpctl list` and `coredumpctl gdb`

**Sources:** [CMakeLists.txt:570-609](), [.github/workflows/linux-build-and-test.yaml:263-291]()

---

## Summary

Contributing to TimescaleDB involves:

1. **Building**: Use CMake-based build system with PostgreSQL detection
2. **Testing**: Run regression, isolation, and TAP tests via pg_regress
3. **CI/CD**: Automated testing across multiple platforms and PostgreSQL versions
4. **Quality**: Code formatting, linting, and sanitizer testing

The comprehensive CI/CD pipeline ensures code quality and prevents regressions across a wide range of configurations. Local development follows the standard edit-build-test cycle with extensive tooling support for debugging failures.

**Sources:** [CMakeLists.txt:1-724](), [.github/workflows/linux-build-and-test.yaml:1-355](), [.github/gh_matrix_builder.py:1-415]()

---

# Page: Build System and Compilation

# Build System and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9610](.unreleased/pr_9610)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [LICENSE-APACHE](LICENSE-APACHE)
- [NOTICE](NOTICE)
- [cmake/GenerateScripts.cmake](cmake/GenerateScripts.cmake)
- [cmake/ScriptFiles.cmake](cmake/ScriptFiles.cmake)
- [scripts/CMakeLists.txt](scripts/CMakeLists.txt)
- [scripts/export_prefix_check.sh.in](scripts/export_prefix_check.sh.in)
- [scripts/memory_leaks.sql](scripts/memory_leaks.sql)
- [scripts/out_of_order_random_direct.sql](scripts/out_of_order_random_direct.sql)
- [scripts/suppressions/suppr_asan.txt](scripts/suppressions/suppr_asan.txt)
- [scripts/suppressions/suppr_leak.txt](scripts/suppressions/suppr_leak.txt)
- [scripts/suppressions/suppr_ub.txt](scripts/suppressions/suppr_ub.txt)
- [scripts/test_memory_spikes.py](scripts/test_memory_spikes.py)
- [sql/compat.sql](sql/compat.sql)
- [sql/updates/README.md](sql/updates/README.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/build-defs.cmake](src/build-defs.cmake)
- [src/cache.c](src/cache.c)
- [src/cache.h](src/cache.h)
- [src/init.c](src/init.c)
- [tsl/src/CMakeLists.txt](tsl/src/CMakeLists.txt)
- [tsl/src/build-defs.cmake](tsl/src/build-defs.cmake)
- [tsl/test/shared/expected/compat.out](tsl/test/shared/expected/compat.out)
- [tsl/test/shared/sql/compat.sql](tsl/test/shared/sql/compat.sql)
- [tsl/test/src/CMakeLists.txt](tsl/test/src/CMakeLists.txt)

</details>



## Purpose and Scope

This document covers the CMake-based build system used to compile TimescaleDB, including configuration options, PostgreSQL integration, compilation process, and artifact generation. For information about module initialization and extension loading, see [Module Initialization](#10.2). For details on testing infrastructure, see [Testing Framework](#10.3) and [CI/CD Pipeline](#10.4).

## Overview of the Build System

TimescaleDB uses CMake as its primary build system to manage compilation across multiple platforms (Linux, macOS, Windows) and PostgreSQL versions (15-18). The build system handles:

- Detection and integration with PostgreSQL installations via `pg_config`
- Conditional compilation of Apache-licensed core and TSL-licensed features
- Generation of SQL scripts and test schedules
- Code formatting and linting integration
- Multi-configuration support (Debug, Release, RelWithDebInfo, MinSizeRel)

**Main Build Targets:**

| Target | Description |
|--------|-------------|
| `timescaledb-<version>.so` | Main shared library for PostgreSQL extension |
| SQL scripts | Generated from templates for version-specific behavior |
| Test schedules | Dynamically generated test execution plans |
| Coverage reports | Optional code coverage analysis (when enabled) |

Sources: [CMakeLists.txt:1-727]()

## CMake Configuration

### Root CMakeLists.txt Structure

```mermaid
graph TB
    Root["CMakeLists.txt"]
    VersionConfig["version.config"]
    PgConfig["pg_config Detection"]
    BuildOptions["Build Options"]
    
    SrcCMake["src/CMakeLists.txt"]
    SqlCMake["sql/CMakeLists.txt"]
    TestCMake["test/CMakeLists.txt"]
    TslCMake["tsl/CMakeLists.txt"]
    
    Root --> VersionConfig
    Root --> PgConfig
    Root --> BuildOptions
    
    Root --> SrcCMake
    Root --> SqlCMake
    Root --> TestCMake
    Root --> TslCMake
    
    SrcCMake --> GitCommit["gitcommit.h Generation"]
    SrcCMake --> LibOutput["timescaledb-VERSION.so"]
    
    TestCMake --> TestSchedule["Test Schedule Generation"]
    
    BuildOptions --> ApacheOnly["APACHE_ONLY flag"]
    BuildOptions --> OpenSSL["USE_OPENSSL flag"]
    BuildOptions --> Coverage["CODECOVERAGE flag"]
```

**Root CMake Configuration Flow**

Sources: [CMakeLists.txt:1-113]()

### Core Build Options

The build system exposes several critical configuration options defined at [CMakeLists.txt:11-36]():

| Option | Default | Description |
|--------|---------|-------------|
| `APACHE_ONLY` | OFF | Compile only Apache-licensed code, excluding TSL features |
| `USE_OPENSSL` | ON | Enable OpenSSL support (must match PostgreSQL build) |
| `USE_TELEMETRY` | ON | Include telemetry functionality in build |
| `SEND_TELEMETRY_DEFAULT` | ON | Default telemetry setting for users |
| `REGRESS_CHECKS` | ON | Enable PostgreSQL regress tests via installcheck |
| `ASSERTIONS` | OFF | Enable assertion checks in non-Debug builds |
| `CODECOVERAGE` | OFF | Enable code coverage instrumentation |
| `TAP_CHECKS` | ON | Enable Perl TAP test support |
| `REQUIRE_ALL_TESTS` | OFF | Fail if any tests are skipped due to missing tools |
| `ENABLE_OPTIMIZER_DEBUG` | OFF | Enable optimizer debugging (requires PG with OPTIMIZER_DEBUG) |
| `ENABLE_DEBUG_UTILS` | ON | Include debug utility functions |
| `WARNINGS_AS_ERRORS` | ON (Debug) / OFF (other) | Treat compiler warnings as errors |
| `LINTER` | OFF | Enable clang-tidy linting during build |
| `EXPERIMENTAL` | OFF | Skip PostgreSQL version compatibility checks |

Sources: [CMakeLists.txt:11-36](), [CMakeLists.txt:186-223](), [CMakeLists.txt:524-571]()

### PostgreSQL Detection and Integration

The build system locates and validates the PostgreSQL installation through multiple steps:

```mermaid
graph LR
    FindPg["Find pg_config"]
    GetPgInfo["Extract PG Configuration"]
    ValidateVer["Validate PG Version"]
    CheckHeaders["Check pg_config.h"]
    ExtractFlags["Extract Compile Flags"]
    
    FindPg --> GetPgInfo
    GetPgInfo --> ValidateVer
    ValidateVer --> CheckHeaders
    CheckHeaders --> ExtractFlags
    
    GetPgInfo --> PgBinDir["PG_BINDIR"]
    GetPgInfo --> PgInclude["PG_INCLUDEDIR"]
    GetPgInfo --> PgLib["PG_PKGLIBDIR"]
    GetPgInfo --> PgShare["PG_SHAREDIR"]
    
    ExtractFlags --> Cflags["PG_CFLAGS"]
    ExtractFlags --> Ldflags["PG_LDFLAGS"]
```

**PostgreSQL Configuration Extraction**

**Key Functions:**

1. **`GET_PG_CONFIG` Function** [CMakeLists.txt:38-61]()
   - Executes `pg_config` with specified arguments
   - Handles Windows-specific "not recorded" values
   - Caches results to avoid repeated calls

2. **PostgreSQL Path Discovery** [CMakeLists.txt:64-86]()
   - Searches common installation paths
   - Platform-specific search patterns (Windows vs Unix)
   - Supports multiple PostgreSQL versions (15, 16, 17, 18)

3. **Version Validation** [CMakeLists.txt:347-376]()
   - Extracts major and minor version numbers
   - Enforces supported version range (PG 15-18)
   - Can bypass check with `EXPERIMENTAL` flag

**Extracted PostgreSQL Variables:**

| Variable | Description |
|----------|-------------|
| `PG_CONFIG` | Path to pg_config executable |
| `PG_INCLUDEDIR` | PostgreSQL include directory |
| `PG_INCLUDEDIR_SERVER` | Server-side include directory |
| `PG_LIBDIR` | PostgreSQL library directory |
| `PG_PKGLIBDIR` | Package library directory (extension install path) |
| `PG_SHAREDIR` | Shared data directory |
| `PG_BINDIR` | PostgreSQL binaries directory |
| `PG_CFLAGS` | C compiler flags from PostgreSQL |
| `PG_LDFLAGS` | Linker flags from PostgreSQL |

Sources: [CMakeLists.txt:38-86](), [CMakeLists.txt:347-397]()

### Compiler Configuration

**Compiler Selection** [CMakeLists.txt:118-145]()

The build system attempts to use the same compiler as PostgreSQL by default:
1. Reads PostgreSQL's CC setting via `pg_config --cc`
2. Handles ccache or similar compiler launchers
3. Falls back to system default if PG compiler not found

**Supported Compilers** [CMakeLists.txt:205-213]():
- GNU GCC
- Clang
- AppleClang
- MSVC

**Compiler Flags** [CMakeLists.txt:233-322]()

For GCC/Clang/AppleClang, the following flags are applied:

```
-Wall -Wextra -Wempty-body -Wvla -Wno-unused-parameter -Wundef
-Wmissing-prototypes -Wpointer-arith -Werror=vla -Wendif-labels
-fno-strict-aliasing -fno-omit-frame-pointer -fvisibility=hidden
```

Conditional flags (checked for compiler support):
- `-Wno-unused-command-line-argument`
- `-Wno-format-truncation`
- `-Wno-stringop-truncation`
- `-Wimplicit-fallthrough`
- `-Wnewline-eof`

**Debug Build Flags** [CMakeLists.txt:195-203]():
```cmake
CMAKE_C_FLAGS_DEBUG = "${CMAKE_C_FLAGS_DEBUG} -DDEBUG=1 -DTS_DEBUG=1"
```

Sources: [CMakeLists.txt:118-322]()

### OpenSSL Integration

OpenSSL support must match PostgreSQL's configuration:

```mermaid
graph TB
    CheckPgSSL["Check PG USE_OPENSSL<br/>in pg_config.h"]
    UseSSLOpt["USE_OPENSSL option"]
    
    CheckPgSSL --> PgHasSSL{"PostgreSQL<br/>built with<br/>OpenSSL?"}
    UseSSLOpt --> WantSSL{"Want<br/>OpenSSL?"}
    
    PgHasSSL -->|Yes| WantSSL
    PgHasSSL -->|No| WantSSL
    
    WantSSL -->|Yes + PG No| Error["FATAL_ERROR:<br/>PG needs --with-openssl"]
    WantSSL -->|Yes + PG Yes| FindOpenSSL["find_package(OpenSSL)"]
    WantSSL -->|No| NoSSL["Continue without OpenSSL"]
    
    FindOpenSSL --> Windows{"Windows<br/>build?"}
    Windows -->|Yes| LinkSSL["Link OpenSSL libraries"]
    Windows -->|No| IncludeOnly["Include OpenSSL headers only"]
```

**OpenSSL Configuration Process**

**Implementation Details:**

1. **PostgreSQL OpenSSL Check** [CMakeLists.txt:605-612]()
   - Uses `check_symbol_exists(USE_OPENSSL)` on `pg_config.h`
   - Must match to avoid compilation errors

2. **Windows-Specific Handling** [CMakeLists.txt:617-656]()
   - Direct linking required on Windows (MSVC)
   - Handles Debug vs Release library naming
   - Minimum version: OpenSSL 1.0

3. **Configuration Output** [src/CMakeLists.txt:104-111]()
   - Sets `TS_USE_OPENSSL` in `config.h`
   - Adds OpenSSL include directories

Sources: [CMakeLists.txt:601-656](), [src/CMakeLists.txt:104-111]()

## Version Management

Version information is managed through `version.config` and propagated throughout the build:

**Version Configuration** [CMakeLists.txt:88-111]()

```
version.config format:
version = X.Y.Z[-modifier]
previous_version = X.Y.Z[-modifier]
```

**Version Variables:**

| Variable | Example | Usage |
|----------|---------|-------|
| `VERSION` | `2.14.0` | Base version number |
| `VERSION_MOD` | `dev` or `rc1` | Optional modifier (used in config.h) |
| `PROJECT_VERSION_MOD` | `2.14.0-dev` | Full version string with modifier |
| `PREVIOUS_VERSION` | `2.13.0` | Previous version for update path generation |

**SQL Schema Variable:**
```cmake
set(extschema "@extschema@")  # [CMakeLists.txt:114]()
```
This special variable is preserved for SQL script templating.

Sources: [CMakeLists.txt:88-114]()

## Compilation Process

### Source Directory Build

```mermaid
graph TB
    SrcCMake["src/CMakeLists.txt"]
    
    Sources["Source Files List<br/>(uuid.c, chunk.c, etc.)"]
    DebugSrc["Debug-Only Sources<br/>(debug_point.c)"]
    GitTarget["gitcheck Custom Target"]
    
    SrcCMake --> Sources
    SrcCMake --> DebugSrc
    SrcCMake --> GitTarget
    
    GitTarget --> GitCommit["gitcommit.h Generation"]
    
    Sources --> Library["timescaledb MODULE"]
    DebugSrc --> Library
    GitCommit --> Library
    
    Library --> Install["Install to PG_PKGLIBDIR"]
    
    Subdirs["Subdirectories"]
    SrcCMake --> Subdirs
    
    Subdirs --> BgwDir["bgw/"]
    Subdirs --> NetDir["net/"]
    Subdirs --> TelemetryDir["telemetry/<br/>(if USE_TELEMETRY)"]
    Subdirs --> LoaderDir["loader/"]
    Subdirs --> NodesDir["nodes/"]
    Subdirs --> PlannerDir["planner/"]
```

**Source Compilation Structure**

**Source File Organization** [src/CMakeLists.txt:1-52]()

Core source files include:
- `init.c` - Extension initialization
- `chunk.c`, `chunk_*.c` - Chunk management
- `hypertable.c`, `hypertable_*.c` - Hypertable implementation
- `dimension.c`, `dimension_*.c` - Dimension handling
- `process_utility.c` - DDL hook implementation
- `guc.c` - Configuration parameters
- `cross_module_fn.c` - TSL/Apache dispatch

Debug-only sources added in Debug builds:
- `debug_point.c` [src/CMakeLists.txt:59]()

**Git Commit Hash Generation** [src/CMakeLists.txt:63-81]()

The build generates `gitcommit.h` on every build:
1. Custom target `gitcheck` runs `gitcommit.cmake`
2. Generates to temporary file `tmp_gitcommit.h`
3. Only updates `gitcommit.h` if content changed (avoids unnecessary recompilation)
4. Includes git commit hash, branch, and dirty status

**Library Target Configuration** [src/CMakeLists.txt:83-101]()

```cmake
add_library(${PROJECT_NAME} MODULE ${SOURCES} ${GITCOMMIT_H})
set_target_properties(${PROJECT_NAME} 
  PROPERTIES 
  OUTPUT_NAME ${PROJECT_NAME}-${PROJECT_VERSION_MOD}
  PREFIX "")
```

Output: `timescaledb-<version>.so` (or `.dll` on Windows)

Sources: [src/CMakeLists.txt:1-137]()

### TSL Module Compilation

When `APACHE_ONLY=OFF`, the TSL (Time Series License) module is compiled:

```mermaid
graph TB
    RootCheck{"APACHE_ONLY?"}
    RootCheck -->|OFF| TslDir["add_subdirectory(tsl/)"]
    RootCheck -->|ON| Skip["Skip TSL compilation"]
    
    TslDir --> TslSrc["tsl/src/"]
    TslDir --> TslTest["tsl/test/"]
    
    TslSrc --> Features["TSL Features:<br/>- Compression<br/>- Continuous Aggregates<br/>- Background Jobs<br/>- Remote Operations"]
    
    TslTest --> SharedTest["tsl/test/shared/"]
    TslTest --> IsolationTest["tsl/test/isolation/"]
```

**TSL Build Configuration**

The TSL module is conditionally included at [CMakeLists.txt:710-712]() (not shown in provided `CMakeLists.txt` but implied by `tsl/src/CMakeLists.txt` existence and `APACHE_ONLY` option).

TSL provides enterprise features compiled into the same shared library but accessed through the CrossModuleFunctions dispatch system (see [Extension Architecture and License Model](#1.1)).

Sources: [tsl/src/CMakeLists.txt:1-115]()

### Build Artifacts

**Primary Artifacts:**

| Artifact | Location | Description |
|----------|----------|-------------|
| `timescaledb-<version>.so` | `${PG_PKGLIBDIR}` | Main extension shared library |
| `timescaledb.control` | `${PG_SHAREDIR}/extension` | Extension control file |
| SQL scripts | `${PG_SHAREDIR}/extension` | Installation and update scripts |
| Test schedules | Test directories | Generated test execution order |

**Generated Files:**

1. **Extension Control File** [CMakeLists.txt:419-423]()
   ```cmake
   configure_file(${EXT_CONTROL_FILE}.in ${EXT_CONTROL_FILE})
   install(FILES ${CMAKE_CURRENT_BINARY_DIR}/${EXT_CONTROL_FILE} 
           DESTINATION "${PG_SHAREDIR}/extension")
   ```

2. **Config Header** [src/CMakeLists.txt:113]()
   ```cmake
   configure_file(config.h.in config.h)
   ```
   Contains build-time configuration like `TS_USE_OPENSSL`, `TELEMETRY_DEFAULT`, etc.

3. **Git Commit Header** [src/CMakeLists.txt:64-81]()
   - Contains current git hash for version tracking
   - Regenerated on every build

Sources: [CMakeLists.txt:419-423](), [src/CMakeLists.txt:63-114]()

## Test Build Configuration

### Test Schedule Generation

The build system generates test schedules dynamically to control test execution order and parallelism:

```mermaid
graph TB
    TestFiles["Test SQL Files"]
    SoloTests["SOLO_TESTS List"]
    GroupSize["PARALLEL_GROUP_SIZE"]
    
    GenSchedule["GenerateTestSchedule Module"]
    
    TestFiles --> GenSchedule
    SoloTests --> GenSchedule
    GroupSize --> GenSchedule
    
    GenSchedule --> Schedule["Test Schedule File"]
    
    Schedule --> Parallel["Parallel Test Groups"]
    Schedule --> Solo["Solo Tests<br/>(run individually)"]
    
    Parallel --> Group1["test: test1 test2 ... testN"]
    Parallel --> Group2["test: testN+1 testN+2 ..."]
    
    Solo --> SoloEntry["test: solo_test1<br/>test: solo_test2"]
```

**Test Schedule Generation Process**

**SQL Test Configuration** [test/sql/CMakeLists.txt:1-176]()

Core test files are listed explicitly, with additional files added conditionally:

```cmake
set(TEST_FILES
    alter.sql
    chunks.sql
    create_hypertable.sql
    # ... more tests
)

# Debug-only tests
if(CMAKE_BUILD_TYPE MATCHES Debug)
  list(APPEND TEST_FILES
    bgw_launcher.sql
    c_unit_tests.sql
    # ... more debug tests
  )
endif()
```

**Template Processing** [test/sql/CMakeLists.txt:149-157]()

Version-specific test files are generated from templates:
```cmake
foreach(TEMPLATE_FILE ${TEST_TEMPLATES})
  # Extract base name (remove .sql.in)
  set(TEST_FILE ${TEMPLATE}-${TEST_VERSION_SUFFIX}.sql)
  configure_file(${TEMPLATE_FILE} 
                 ${CMAKE_CURRENT_SOURCE_DIR}/${TEST_FILE} @ONLY)
  list(APPEND TEST_FILES ${TEST_FILE})
endforeach()
```

**Solo Tests** [test/sql/CMakeLists.txt:93-104]()

Certain tests must run alone due to:
- Background worker interactions (`bgw_launcher`)
- Global state modifications (`alter`, `tablespace`)
- Privilege/security tests (`alternate_users`, `pg_dump_unprivileged`)
- Telemetry/network operations (`telemetry`, `net`)

**Schedule Generation** [test/sql/CMakeLists.txt:165-174]()

```cmake
generate_test_schedule(
  ${TEST_SCHEDULE}
  TEST_FILES ${TEST_FILES}
  SOLO ${SOLO_TESTS}
  GROUP_SIZE ${PARALLEL_GROUP_SIZE}
)
```

Default `PARALLEL_GROUP_SIZE` is 20 tests per group.

Sources: [test/sql/CMakeLists.txt:1-176]()

### TSL Test Configuration

TSL tests follow a similar pattern with shared tests:

**Shared TSL Tests** [tsl/test/shared/sql/CMakeLists.txt:1-84]()

```cmake
set(TEST_FILES_SHARED
    compression_nulls_not_distinct.sql
    constraint_aware_append.sql
    decompress_join.sql
    # ... more shared tests
)

# Generate schedule
foreach(TEST_FILE ${TEST_FILES_SHARED})
  file(APPEND ${TEST_SCHEDULE_SHARED} "${TESTS_TO_RUN} ")
  math(EXPR GROUP_MEMBERS "(${GROUP_MEMBERS}+1)%${PARALLEL_GROUP_SIZE}")
endforeach()
```

Solo tests for TSL include compression and merge operations:
```cmake
set(SOLO_TESTS 
    cagg_compression.sql 
    compression_dml.sql 
    merge_dml.sql
)
```

Sources: [tsl/test/shared/sql/CMakeLists.txt:1-84]()

## Development Tools Integration

### Code Formatting Tools

The build system integrates several code formatting tools:

```mermaid
graph LR
    ClangFmt["clang-format<br/>(C code)"]
    CMakeFmt["cmake-format<br/>(CMake files)"]
    PerlTidy["perltidy<br/>(Perl TAP tests)"]
    
    ClangFmt --> FmtTarget["format target"]
    CMakeFmt --> FmtTarget
    PerlTidy --> FmtTarget
    
    FmtTarget --> RunAll["make format<br/>(runs all formatters)"]
```

**Code Formatting Tool Configuration**

**clang-format** [CMakeLists.txt:425-455]()
- Requires version 14 or greater
- Target: `clang-format`
- Script: `scripts/clang_format_all.sh`

**cmake-format** [CMakeLists.txt:457-467]()
- Target: `cmake-format`
- Script: `scripts/cmake_format_all.sh`

**perltidy** [CMakeLists.txt:469-483]()
- Configuration: `.perltidyrc`
- Target: `perltidy`
- Script: `scripts/perltidy_format_all.sh`

**Combined Format Target** [CMakeLists.txt:485-498]()
```cmake
add_custom_target(format)
if(TARGET clang-format)
  add_dependencies(format clang-format)
endif()
# ... similar for other formatters
```

Sources: [CMakeLists.txt:425-498]()

### Linting Integration

**clang-tidy Integration** [CMakeLists.txt:524-571]()

When `LINTER=ON`:
```cmake
set(CMAKE_C_CLANG_TIDY 
  "${CLANG_TIDY}"
  ";--checks=clang-diagnostic-*,clang-analyzer-*,bugprone-*,readability-*"
  # ... with exclusions
)
```

Excluded checks:
- `clang-analyzer-security.insecureAPI.DeprecatedOrUnsafeBufferHandling`
- `bugprone-branch-clone`, `bugprone-easily-swappable-parameters`
- `readability-braces-around-statements`, `readability-magic-numbers`

**Imported Source Exclusion** [src/CMakeLists.txt:129-136]()

PostgreSQL-imported sources are excluded from linting:
```cmake
set(IMPORTED_SOURCES 
    import/allpaths.c 
    import/heapswap.c 
    import/list.c
    import/planner.c 
    import/ts_explain.c
)
set_source_files_properties(${IMPORTED_SOURCES} 
                             PROPERTIES SKIP_LINTING ON)
```

Sources: [CMakeLists.txt:524-571](), [src/CMakeLists.txt:129-136]()

### Test Discovery Tools

**PostgreSQL Regress Tools** [CMakeLists.txt:500-521]()

The build locates PostgreSQL testing tools:

1. **pg_regress** - Standard SQL regression tests
   ```cmake
   find_program(PG_REGRESS pg_regress
                HINTS "${PG_BINDIR}" "${PG_PKGLIBDIR}/pgxs/src/test/regress/")
   ```

2. **pg_isolation_regress** - Isolation/concurrency tests
   ```cmake
   find_program(PG_ISOLATION_REGRESS
                NAMES pg_isolation_regress
                HINTS ${PG_BINDIR} ${PG_PKGLIBDIR}/pgxs/src/test/isolation)
   ```

**TAP Test Support** [CMakeLists.txt:668-700]()

Requires Perl 5.8+ with IPC::Run module:
```cmake
find_package(Perl 5.8)
find_program(PROVE prove HINTS ${PERL_BIN_PATH})
execute_process(COMMAND ${PERL_EXECUTABLE} -MIPC::Run -e "")
```

Sources: [CMakeLists.txt:500-521](), [CMakeLists.txt:668-700]()

## Code Coverage Support

When `CODECOVERAGE=ON` [CMakeLists.txt:658-665]():

```cmake
add_compile_options(--coverage -O0)
add_link_options(--coverage)
```

This enables gcov instrumentation for code coverage analysis:
- Generates `.gcno` files at compile time
- Generates `.gcda` files at runtime
- Used with `lcov` for coverage reports

A dedicated coverage subdirectory processes the results [CMakeLists.txt:719-721]().

Sources: [CMakeLists.txt:658-665](), [CMakeLists.txt:719-721]()

## Build Process Summary

### Helper Infrastructure

The `cmake/` and `scripts/` directories contain helper modules and scripts that facilitate the build process.

**`cmake/` Modules:**

- `CheckCCompilerFlag.cmake`: Checks if a C compiler flag is supported.
- `CheckSymbolExists.cmake`: Checks for the existence of a symbol in a library or header.
- `GitCommands.cmake`: Provides CMake functions to interact with Git, used for versioning and fetching historical file states.
- `GenerateScripts.cmake`: Contains functions like `generate_downgrade_script` [cmake/GenerateScripts.cmake:31-105]() which creates SQL downgrade scripts by concatenating prolog, downgrade-specific files, and epilog from different versions.
- `ScriptFiles.cmake`: Defines lists of SQL files (`PRE_INSTALL_SOURCE_FILES`, `SOURCE_FILES`, `PRE_UPDATE_FILES`, `POST_UPDATE_FILES`) that constitute the extension's SQL schema and update scripts. These lists are used by `GenerateScripts.cmake` to assemble the final SQL files. [cmake/ScriptFiles.cmake:12-96]()

**`scripts/` Scripts:**

- `export_prefix_check.sh.in`: A shell script template used to verify that exported symbols from the TimescaleDB shared library adhere to a strict naming convention (e.g., `ts_`, `pg_finfo`). This helps prevent symbol collisions with PostgreSQL or other extensions. [scripts/export_prefix_check.sh.in:1-87]()
- `clang_format_all.sh`, `cmake_format_all.sh`, `perltidy_format_all.sh`: Scripts used by the `format` CMake target to apply code formatting rules across the codebase.
- `test_updates.sh`: Orchestrates the testing of update paths between different TimescaleDB versions.
- `memory_leaks.sql`, `out_of_order_random_direct.sql`: SQL scripts used for specific testing scenarios.
- `suppressions/`: Contains suppression files for various sanitizers (ASan, UBSan, LeakSanitizer) to ignore known issues or third-party library warnings during testing.

Sources: [cmake/GenerateScripts.cmake:31-105](), [cmake/ScriptFiles.cmake:12-96](), [scripts/export_prefix_check.sh.in:1-87]()

### Build Process Overview

**Complete Build Flow:**

```mermaid
graph TB
    Start["cmake .."]
    
    Start --> DetectPg["Detect PostgreSQL<br/>(pg_config)"]
    DetectPg --> ParseVersion["Parse version.config"]
    ParseVersion --> CheckCompiler["Check Compiler Support"]
    
    CheckCompiler --> ConfigOpts["Process Build Options<br/>(APACHE_ONLY, USE_OPENSSL, etc.)"]
    
    ConfigOpts --> GenConfig["Generate config.h"]
    ConfigOpts --> GenControl["Generate timescaledb.control"]
    
    GenConfig --> CompileSrc["Compile src/<br/>(Apache core)"]
    GenControl --> CompileSrc
    
    CompileSrc --> ApacheCheck{"APACHE_ONLY?"}
    
    ApacheCheck -->|OFF| CompileTsl["Compile tsl/<br/>(TSL features)"]
    ApacheCheck -->|ON| LinkLib["Link Library"]
    
    CompileTsl --> LinkLib
    
    LinkLib --> GenTests["Generate Test Schedules"]
    
    GenTests --> BuildComplete["Build Complete"]
    
    BuildComplete --> MakeInstall["make install"]
    MakeInstall --> InstallLib["Install .so to PG_PKGLIBDIR"]
    MakeInstall --> InstallSQL["Install SQL to PG_SHAREDIR"]
    MakeInstall --> InstallControl["Install .control to PG_SHAREDIR"]
```

**Typical Build Commands:**

```bash
# Configure
mkdir build && cd build
cmake .. -DUSE_OPENSSL=ON

# Build
cmake --build .

# Install
cmake --build . --target install

# Run tests
ctest
```

**Common Build Configurations:**

| Configuration | CMake Options |
|--------------|---------------|
| Apache-only release | `-DAPACHE_ONLY=ON -DCMAKE_BUILD_TYPE=Release` |
| Debug build with tests | `-DCMAKE_BUILD_TYPE=Debug` |
| Coverage analysis | `-DCODECOVERAGE=ON -DCMAKE_BUILD_TYPE=Debug` |
| Linting enabled | `-DLINTER=ON` |
| No telemetry | `-DUSE_TELEMETRY=OFF` |

Sources: [CMakeLists.txt:1-727]()

---

# Page: Module Initialization

# Module Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9610](.unreleased/pr_9610)
- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/build-defs.cmake](src/build-defs.cmake)
- [src/cache.c](src/cache.c)
- [src/cache.h](src/cache.h)
- [src/cache_invalidate.c](src/cache_invalidate.c)
- [src/extension.c](src/extension.c)
- [src/extension.h](src/extension.h)
- [src/extension_utils.c](src/extension_utils.c)
- [src/hypertable_cache.c](src/hypertable_cache.c)
- [src/hypertable_cache.h](src/hypertable_cache.h)
- [src/init.c](src/init.c)
- [src/loader/bgw_launcher.c](src/loader/bgw_launcher.c)
- [src/loader/bgw_launcher.h](src/loader/bgw_launcher.h)
- [src/loader/loader.c](src/loader/loader.c)
- [src/partitioning.c](src/partitioning.c)
- [src/partitioning.h](src/partitioning.h)
- [src/scan_iterator.c](src/scan_iterator.c)
- [src/scan_iterator.h](src/scan_iterator.h)
- [src/scanner.c](src/scanner.c)
- [src/scanner.h](src/scanner.h)
- [test/expected/bgw_launcher.out](test/expected/bgw_launcher.out)
- [test/sql/bgw_launcher.sql](test/sql/bgw_launcher.sql)
- [test/sql/include/bgw_launcher_utils.sql](test/sql/include/bgw_launcher_utils.sql)
- [test/sql/include/bgw_launcher_utils_cleanup.sql](test/sql/include/bgw_launcher_utils_cleanup.sql)
- [tsl/CMakeLists.txt](tsl/CMakeLists.txt)
- [tsl/src/CMakeLists.txt](tsl/src/CMakeLists.txt)
- [tsl/src/build-defs.cmake](tsl/src/build-defs.cmake)
- [tsl/test/expected/bgw_scheduler_restart.out](tsl/test/expected/bgw_scheduler_restart.out)
- [tsl/test/sql/bgw_scheduler_restart.sql](tsl/test/sql/bgw_scheduler_restart.sql)
- [tsl/test/src/CMakeLists.txt](tsl/test/src/CMakeLists.txt)

</details>



## Purpose and Scope

This document explains the PostgreSQL extension initialization process for TimescaleDB, covering the `_PG_init()` entry point, hook registration sequence, cache initialization, and the extension loading process. This includes both the Apache-licensed core initialization and the optional TSL module loading.

For information about the CrossModuleFunctions dispatch system that connects Apache and TSL code, see [Extension Architecture and License Model](#1.1). For details about the build system that compiles these modules, see [Build System and Compilation](#10.1).

---

## Extension Entry Point

PostgreSQL extensions must implement a `_PG_init()` function that serves as the entry point when the extension is loaded into a backend process. TimescaleDB's implementation is located in [src/init.c:94-133]().

```c
void _PG_init(void)
```

This function is called automatically by PostgreSQL when:
- The extension is specified in `shared_preload_libraries` (at server startup)
- The extension is loaded via `LOAD` command
- A function from the extension is first called

The initialization process follows a specific order to ensure dependencies between subsystems are properly handled. The function includes a guard to prevent multiple initializations ([src/init.c:96-110]()):

| Check | Purpose | Location |
|-------|---------|----------|
| `init_done` flag | Prevents re-initialization | [src/init.c:96-110]() |
| Version check | Validates extension version matches | [src/init.c:102]() |
| Server version check | Ensures PostgreSQL version is supported | [src/init.c:103]() |
| Loader API check | Validates background worker API compatibility | [src/init.c:104]() |

**Sources:** [src/init.c:94-133]()

---

## Version Validation

Before any subsystem initialization, TimescaleDB performs multiple validation checks to prevent version mismatches and incompatibilities.

```mermaid
graph TD
    PG_init["_PG_init()"]
    VersionCheck["ts_extension_check_version()"]
    ServerCheck["ts_extension_check_server_version()"]
    LoaderCheck["ts_bgw_check_loader_api_version()"]
    InitGuard{"init_done?"}
    Proceed["Proceed with initialization"]
    Return["Return early"]
    
    PG_init --> VersionCheck
    VersionCheck --> ServerCheck
    ServerCheck --> LoaderCheck
    LoaderCheck --> InitGuard
    InitGuard -->|false| Proceed
    InitGuard -->|true| Return
```

**Version Checks Performed**

The validation sequence in [src/init.c:102-104]():

1. **Extension Version Check** - `ts_extension_check_version(TIMESCALEDB_VERSION_MOD)` ensures the loaded extension version matches the SQL script version installed in the database
2. **PostgreSQL Version Check** - `ts_extension_check_server_version()` validates that the PostgreSQL server version is within the supported range (PG15-18 as of the code inspection)
3. **Background Worker API Check** - `ts_bgw_check_loader_api_version()` ensures the background worker loader interface is compatible

These checks catch common deployment errors such as:
- Installing SQL scripts from one version but loading a shared library from another
- Running on an unsupported PostgreSQL version
- API incompatibilities between extension versions

**Sources:** [src/init.c:102-104](), [CMakeLists.txt:88-111]()

---

## Initialization Sequence

The initialization proceeds through a carefully ordered sequence of subsystem setup calls. Each initialization function is named with a `_` prefix followed by the subsystem name and `_init` suffix (e.g., `_cache_init()`).

```mermaid
graph TD
    Start["_PG_init() begins"]
    Cache["_cache_init()"]
    HTCache["_hypertable_cache_init()"]
    CacheInv["_cache_invalidate_init()"]
    Planner["_planner_init()"]
    CAA["_constraint_aware_append_init()"]
    ChunkAppend["_chunk_append_init()"]
    EventTrig["_event_trigger_init()"]
    ProcUtil["_process_utility_init()"]
    GUC["_guc_init()"]
    ConnPlain["_conn_plain_init()"]
    Executor["_executor_init()"]
    SSL{"TS_USE_OPENSSL?"}
    ConnSSL["_conn_ssl_init()"]
    Debug{"TS_DEBUG?"}
    ConnMock["_conn_mock_init()"]
    Register["on_proc_exit(cleanup_on_pg_proc_exit, 0)"]
    Done["Initialization complete"]
    
    Start --> Cache
    Cache --> HTCache
    HTCache --> CacheInv
    CacheInv --> Planner
    Planner --> CAA
    CAA --> ChunkAppend
    ChunkAppend --> EventTrig
    EventTrig --> ProcUtil
    ProcUtil --> GUC
    GUC --> ConnPlain
    ConnPlain --> Executor
    Executor --> SSL
    SSL -->|yes| ConnSSL
    SSL -->|no| Debug
    ConnSSL --> Debug
    Debug -->|yes| ConnMock
    Debug -->|no| Register
    ConnMock --> Register
    Register --> Done
```

**Initialization Order and Dependencies**

| Order | Function | Purpose | Dependencies |
|-------|----------|---------|--------------|
| 1 | `_cache_init()` | Initialize base cache infrastructure | None - foundational |
| 2 | `_hypertable_cache_init()` | Set up hypertable metadata cache | Base cache |
| 3 | `_cache_invalidate_init()` | Register cache invalidation callbacks | Caches exist |
| 4 | `_planner_init()` | Register planner hook | None |
| 5 | `_constraint_aware_append_init()` | Register custom scan nodes | Planner initialized |
| 6 | `_chunk_append_init()` | Register chunk append scan node | Planner initialized |
| 7 | `_event_trigger_init()` | Register event trigger hooks | None |
| 8 | `_process_utility_init()` | Register ProcessUtility hook | None |
| 9 | `_guc_init()` | Define custom GUC variables | None |
| 10 | `_conn_plain_init()` | Initialize plain connection handling | None |
| 11 | `_executor_init()` | Register executor hooks | None |
| 12 | `_conn_ssl_init()` (optional) | Initialize SSL connections | OpenSSL enabled |
| 13 | `_conn_mock_init()` (optional) | Initialize mock connections for testing | Debug build |

**Sources:** [src/init.c:112-128](), [src/CMakeLists.txt:54-59]()

---

## Hook Registration

TimescaleDB integrates deeply with PostgreSQL by registering hook functions that intercept and enhance various stages of query processing. These hooks are registered during the initialization sequence.

```mermaid
graph LR
    subgraph "PostgreSQL Hook Points"
        PlannerHook["planner_hook"]
        ProcUtilHook["ProcessUtility_hook"]
        ExecStartHook["ExecutorStart_hook"]
        EventTrigHook["event trigger hooks"]
    end
    
    subgraph "TimescaleDB Hook Registration"
        PlannerInit["_planner_init()"]
        ProcUtilInit["_process_utility_init()"]
        ExecutorInit["_executor_init()"]
        EventTrigInit["_event_trigger_init()"]
    end
    
    subgraph "Hook Implementation"
        TSPlanner["timescaledb_planner()"]
        TSProcUtil["timescaledb_ProcessUtility()"]
        TSExecutor["timescaledb_ExecutorStart()"]
        TSEventTrig["timescaledb event triggers"]
    end
    
    PlannerInit --> PlannerHook
    ProcUtilInit --> ProcUtilHook
    ExecutorInit --> ExecStartHook
    EventTrigInit --> EventTrigHook
    
    PlannerHook --> TSPlanner
    ProcUtilHook --> TSProcUtil
    ExecStartHook --> TSExecutor
    EventTrigHook --> TSEventTrig
```

**Hook Functions and Their Purposes**

| Hook | Registered By | Purpose | When Called |
|------|---------------|---------|-------------|
| `planner_hook` | `_planner_init()` | Intercept query planning to expand hypertables and optimize queries | Before standard planner runs |
| `ProcessUtility_hook` | `_process_utility_init()` | Intercept DDL commands to handle hypertable operations | For DDL statements (CREATE, ALTER, DROP, etc.) |
| `ExecutorStart_hook` | `_executor_init()` | Initialize custom scan nodes and set up execution state | At executor startup |
| Event triggers | `_event_trigger_init()` | Track DDL changes and maintain metadata consistency | On DDL events when triggers fire |

Each hook follows the chain-of-responsibility pattern: TimescaleDB's hook function performs its operations and then calls the previous hook function (if any) to allow other extensions to participate.

**Sources:** [src/init.c:36-49]()

---

## Cache System Setup

TimescaleDB maintains several caches to avoid repeated catalog lookups. The cache initialization is one of the first steps in the startup sequence due to its foundational role.

```mermaid
graph TD
    CacheInit["_cache_init()"]
    HTCacheInit["_hypertable_cache_init()"]
    CacheInvInit["_cache_invalidate_init()"]
    
    subgraph "Cache Infrastructure"
        BaseCache["Base cache framework"]
        MemContext["Memory contexts"]
        LookupTable["Hash tables"]
    end
    
    subgraph "Hypertable Cache"
        HTMetadata["Hypertable metadata"]
        DimInfo["Dimension info"]
        ChunkInfo["Chunk mappings"]
    end
    
    subgraph "Cache Invalidation"
        SysCacheCallback["Register syscache callbacks"]
        RelCacheCallback["Register relcache callbacks"]
        InvalidateOnDDL["Invalidate on DDL events"]
    end
    
    CacheInit --> BaseCache
    BaseCache --> MemContext
    MemContext --> LookupTable
    
    HTCacheInit --> HTMetadata
    HTCacheInit --> DimInfo
    HTCacheInit --> ChunkInfo
    
    CacheInvInit --> SysCacheCallback
    CacheInvInit --> RelCacheCallback
    CacheInvInit --> InvalidateOnDDL
```

**Cache Initialization Functions**

1. **`_cache_init()`** - Establishes the base cache infrastructure including memory contexts and hash table structures for general-purpose caching. This is implemented in [src/cache.c:39-62]().

2. **`_hypertable_cache_init()`** - Creates specialized cache for hypertable metadata, including:
   - Hypertable schema information
   - Dimension and partitioning configuration
   - Chunk-to-hypertable mappings
   - SubspaceStore for chunk lookup optimization
   This is implemented in [src/hypertable_cache.c:256-260]().

3. **`_cache_invalidate_init()`** - Registers callback functions with PostgreSQL's cache invalidation system:
   - Syscache invalidation callbacks
   - Relcache invalidation callbacks
   - Ensures caches stay consistent with catalog changes
   This is implemented in [src/cache_invalidate.c]().

The cache system is critical for performance as it avoids expensive catalog queries on every operation. Cache entries are automatically invalidated when underlying catalog tables change.

**Sources:** [src/init.c:30-34](), [src/init.c:112-114](), [src/cache.c:39-62](), [src/hypertable_cache.c:256-260](), [src/cache_invalidate.c]()

---

## TSL Module Loading

TimescaleDB uses a two-stage initialization process to support both Apache-licensed and TSL-licensed (proprietary) features. The TSL module is loaded separately and registers itself through the CrossModuleFunctions dispatch system.

```mermaid
graph TD
    ApacheInit["Apache _PG_init()"]
    InitCMFPtr["Initialize ts_cm_functions pointer"]
    SetDefaults["Set default error_no_default_fn_community"]
    CompleteApache["Apache init complete"]
    
    PostLoad["ts_post_load_init() called"]
    EnableTSL["ts_license_enable_module_loading()"]
    TSLInit["TSL _PG_init() in tsl/src/init.c"]
    OverrideCMF["Override ts_cm_functions with tsl_cm_functions"]
    TSLFeatures["TSL features now available"]
    
    ApacheInit --> InitCMFPtr
    InitCMFPtr --> SetDefaults
    SetDefaults --> CompleteApache
    CompleteApache --> PostLoad
    PostLoad --> EnableTSL
    EnableTSL --> TSLInit
    TSLInit --> OverrideCMF
    OverrideCMF --> TSLFeatures
    
    subgraph "Apache Core"
        InitCMFPtr
        SetDefaults
        CompleteApache
    end
    
    subgraph "TSL Module"
        EnableTSL
        TSLInit
        OverrideCMF
        TSLFeatures
    end
```

**TSL Loading Process**

The TSL (Time Series License) module loading follows a specific pattern to avoid parallel worker loading issues:

1. **Apache Initialization** - The Apache core initializes first with default implementations that error when TSL features are attempted
2. **Function Pointer Setup** - The `ts_cm_functions` global pointer is initialized to point to `error_no_default_fn_community` functions
3. **Deferred TSL Loading** - The `ts_post_load_init()` function ([src/init.c:135-146]()) is called after Apache initialization completes
4. **License Check** - `ts_license_enable_module_loading()` checks for valid TSL license and enables TSL loading
5. **TSL Override** - The TSL module's `_PG_init()` (in `tsl/src/init.c`) overrides `ts_cm_functions` with actual TSL implementations
6. **Feature Availability** - TSL features (compression, continuous aggregates, policies) become available

**Why Deferred Loading?**

The TSL module cannot be loaded during `_PG_init()` because parallel workers would attempt to load TSL before the main TimescaleDB extension, causing link-time errors ([src/init.c:139-142]()). The deferred loading via `ts_post_load_init()` ensures proper initialization order.

**Build-Time TSL Control**

The build system controls TSL inclusion through the `APACHE_ONLY` CMake option:

| Build Configuration | TSL Included | Defined In |
|---------------------|--------------|------------|
| `APACHE_ONLY=OFF` (default) | Yes | [CMakeLists.txt:11]() |
| `APACHE_ONLY=ON` | No | [CMakeLists.txt:710-712]() |

When `APACHE_ONLY=ON`, the TSL subdirectory is not added to the build, resulting in a purely Apache-licensed binary.

**Sources:** [src/init.c:135-146](), [CMakeLists.txt:11](), [CMakeLists.txt:710-712]()

---

## Cleanup on Exit

TimescaleDB registers a cleanup handler that is invoked when the backend process exits. This ensures proper resource deallocation and unhooking from PostgreSQL subsystems.

```mermaid
graph TD
    Register["on_proc_exit(cleanup_on_pg_proc_exit, 0)"]
    ProcExit["Backend process exits"]
    CleanupStart["cleanup_on_pg_proc_exit() called"]
    
    subgraph "Cleanup Sequence (Reverse Order)"
        C1["_conn_mock_fini()"]
        C2["_conn_ssl_fini()"]
        C3["_conn_plain_fini()"]
        C4["_process_utility_fini()"]
        C5["_event_trigger_fini()"]
        C6["_planner_fini()"]
        C7["_cache_invalidate_fini()"]
        C8["_hypertable_cache_fini()"]
        C9["_cache_fini()"]
        C10["_executor_fini()"]
    end
    
    Register -->|registered at init| ProcExit
    ProcExit --> CleanupStart
    CleanupStart --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> C6
    C6 --> C7
    C7 --> C8
    C8 --> C9
    C9 --> C10
```

**Cleanup Function Registration**

The cleanup handler is registered at the end of `_PG_init()` using PostgreSQL's `on_proc_exit()` mechanism ([src/init.c:131]()):

```c
on_proc_exit(cleanup_on_pg_proc_exit, 0);
```

**Cleanup Order**

The `cleanup_on_pg_proc_exit()` function ([src/init.c:70-91]()) executes cleanup in **strict reverse order** of initialization:

| Order | Function | Purpose |
|-------|----------|---------|
| 1 | `_conn_mock_fini()` | Clean up mock connection testing (debug builds) |
| 2 | `_conn_ssl_fini()` | Release SSL connection resources |
| 3 | `_conn_plain_fini()` | Clean up plain connection handling |
| 4 | `_process_utility_fini()` | Unhook ProcessUtility |
| 5 | `_event_trigger_fini()` | Unregister event triggers |
| 6 | `_planner_fini()` | Unhook planner |
| 7 | `_cache_invalidate_fini()` | Unregister cache invalidation callbacks |
| 8 | `_hypertable_cache_fini()` | Free hypertable cache |
| 9 | `_cache_fini()` | Free base cache infrastructure |
| 10 | `_executor_fini()` | Unhook executor |

The reverse order ensures that dependencies are cleaned up before the subsystems they depend on. For example, the cache invalidation system must be shut down before the caches themselves are freed.

**Sources:** [src/init.c:70-91](), [src/init.c:131]()

---

## Build-Time Configuration

The initialization process is affected by several build-time options that control which features and code paths are compiled into the extension.

**Key Build Options Affecting Initialization**

| CMake Option | Default | Effect on Initialization | Location |
|--------------|---------|--------------------------|----------|
| `APACHE_ONLY` | OFF | When ON, excludes TSL subdirectory and features | [CMakeLists.txt:11]() |
| `USE_OPENSSL` | ON | Controls SSL connection initialization (`_conn_ssl_init()`) | [CMakeLists.txt:15]() |
| `CMAKE_BUILD_TYPE` | Release | Debug builds include mock connections and debug symbols | [CMakeLists.txt:154-162]() |
| `USE_TELEMETRY` | ON | Controls telemetry subsystem initialization | [CMakeLists.txt:19-21]() |
| `ASSERTIONS` | OFF | Enables assertion checks throughout code | [CMakeLists.txt:35]() |

**Conditional Compilation Directives**

The initialization code uses preprocessor directives to include/exclude features:

```c
#ifdef TS_USE_OPENSSL
extern void _conn_ssl_init();
extern void _conn_ssl_fini();
#endif

#ifdef TS_DEBUG
extern void _conn_mock_init();
extern void _conn_mock_fini();
#endif
```

**Module Magic Version**

Every PostgreSQL extension must declare module magic to ensure ABI compatibility. TimescaleDB includes this at the top of [src/init.c:26-28]():

```c
#ifdef PG_MODULE_MAGIC
PG_MODULE_MAGIC;
#endif
```

This macro expands to version information that PostgreSQL checks at load time to ensure the extension was compiled against a compatible PostgreSQL version.

**Debug vs Release Builds**

Debug builds (`CMAKE_BUILD_TYPE=Debug`) include additional initialization:
- Mock connection support for testing
- Debug utilities
- Additional logging and assertion checks
- Source file symbol preservation for debugging

The debug flag is set in [CMakeLists.txt:195-203]() and propagated through preprocessor defines.

**Sources:** [CMakeLists.txt:11](), [CMakeLists.txt:15](), [CMakeLists.txt:154-203](), [src/init.c:26-28](), [src/init.c:51-59](), [src/CMakeLists.txt:54-59]()

---

## Initialization Summary

**Complete Initialization Flow**

```mermaid
graph TB
    LoadExt["PostgreSQL loads extension"]
    PG_init["_PG_init() entry point"]
    
    subgraph "Pre-Initialization Checks"
        VC["Version check"]
        SC["Server version check"]
        LC["Loader API check"]
        Guard{"Already initialized?"}
    end
    
    subgraph "Core Subsystems"
        Cache["Cache infrastructure"]
        Hooks["Hook registration"]
        GUC["GUC configuration"]
    end
    
    subgraph "Optional Features"
        SSL["SSL support (if enabled)"]
        Debug["Debug features (if debug build)"]
    end
    
    subgraph "TSL Module"
        PostLoad["ts_post_load_init()"]
        TSL["TSL initialization (if licensed)"]
    end
    
    ExitHandler["Register on_proc_exit() handler"]
    Ready["Extension ready"]
    
    LoadExt --> PG_init
    PG_init --> VC
    VC --> SC
    SC --> LC
    LC --> Guard
    Guard -->|no| Cache
    Guard -->|yes| Ready
    Cache --> Hooks
    Hooks --> GUC
    GUC --> SSL
    SSL --> Debug
    Debug --> ExitHandler
    ExitHandler --> PostLoad
    PostLoad --> TSL
    TSL --> Ready
```

The initialization process ensures that:
1. All version checks pass before any initialization occurs
2. Subsystems are initialized in dependency order
3. PostgreSQL hooks are properly registered
4. Caches are ready for use
5. TSL features load without breaking parallel workers
6. Cleanup handlers are registered for proper shutdown
7. Build-time configuration is respected

**Sources:** [src/init.c:1-147]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/perltidy_format_all.sh](scripts/perltidy_format_all.sh)
- [src/bgw/scheduler.h](src/bgw/scheduler.h)
- [src/bgw/timer.c](src/bgw/timer.c)
- [src/bgw/timer.h](src/bgw/timer.h)
- [src/loader/bgw_counter.c](src/loader/bgw_counter.c)
- [src/with_clause/with_clause_parser.c](src/with_clause/with_clause_parser.c)
- [src/with_clause/with_clause_parser.h](src/with_clause/with_clause_parser.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/expected/c_unit_tests.out](test/expected/c_unit_tests.out)
- [test/expected/test_utils.out](test/expected/test_utils.out)
- [test/perl/TimescaleNode.pm](test/perl/TimescaleNode.pm)
- [test/pg_prove.sh](test/pg_prove.sh)
- [test/pg_regress.sh](test/pg_regress.sh)
- [test/postgresql.conf.in](test/postgresql.conf.in)
- [test/runner.sh](test/runner.sh)
- [test/runner_shared.sh](test/runner_shared.sh)
- [test/sql/.gitignore](test/sql/.gitignore)
- [test/sql/CMakeLists.txt](test/sql/CMakeLists.txt)
- [test/sql/c_unit_tests.sql](test/sql/c_unit_tests.sql)
- [test/sql/test_utils.sql](test/sql/test_utils.sql)
- [test/src/CMakeLists.txt](test/src/CMakeLists.txt)
- [test/src/bgw/params.c](test/src/bgw/params.c)
- [test/src/bgw/params.h](test/src/bgw/params.h)
- [test/src/bgw/timer_mock.c](test/src/bgw/timer_mock.c)
- [test/src/bgw/timer_mock.h](test/src/bgw/timer_mock.h)
- [test/src/test_time_to_internal.c](test/src/test_time_to_internal.c)
- [test/src/test_utils.c](test/src/test_utils.c)
- [test/src/test_utils.h](test/src/test_utils.h)
- [test/src/test_with_clause_parser.c](test/src/test_with_clause_parser.c)
- [test/test-defs.cmake](test/test-defs.cmake)
- [tsl/test/CMakeLists.txt](tsl/test/CMakeLists.txt)
- [tsl/test/postgresql.conf.in](tsl/test/postgresql.conf.in)
- [tsl/test/shared/expected/decompress_placeholdervar.out](tsl/test/shared/expected/decompress_placeholdervar.out)
- [tsl/test/shared/expected/with_clause_parser.out](tsl/test/shared/expected/with_clause_parser.out)
- [tsl/test/shared/sql/.gitignore](tsl/test/shared/sql/.gitignore)
- [tsl/test/shared/sql/CMakeLists.txt](tsl/test/shared/sql/CMakeLists.txt)
- [tsl/test/shared/sql/decompress_placeholdervar.sql](tsl/test/shared/sql/decompress_placeholdervar.sql)
- [tsl/test/shared/sql/include/shared_setup.sql](tsl/test/shared/sql/include/shared_setup.sql)
- [tsl/test/shared/sql/with_clause_parser.sql](tsl/test/shared/sql/with_clause_parser.sql)
- [tsl/test/sql/.gitignore](tsl/test/sql/.gitignore)
- [tsl/test/t/001_job_crash_log.pl](tsl/test/t/001_job_crash_log.pl)
- [tsl/test/t/004_truncate_or_delete_spin_lock.pl](tsl/test/t/004_truncate_or_delete_spin_lock.pl)

</details>



This page documents the comprehensive testing systems used in TimescaleDB development. It covers how to run existing tests, write new tests, and understand the continuous integration testing infrastructure. For information about building TimescaleDB, see [Build System](#8.1).

## Test Types and Organization

TimescaleDB employs several testing methodologies to ensure code quality and correctness:

```mermaid
flowchart TD
    subgraph "Test Types"
        RegTests["Regression Tests"]
        IsolTests["Isolation Tests"]
        TAPTests["TAP Tests"]
        CUnitTests["C Unit Tests"]
        SpecialTests["Specialized Tests"]
    end

    subgraph "Regression Framework"
        PGSQL["pg_regress"]
        Expected["Expected Output Files"]
        Schedule["Test Schedule"]
    end

    subgraph "TAP Framework"
        Perl["Perl Test Harness"]
        IPC["IPC::Run Module"]
    end

    subgraph "Specialized Testing"
        SQLSmith["SQLsmith Fuzzing"]
        MemTests["Memory Tests"]
        Sanitizers["Sanitizer Tests"]
        ABI["ABI Compatibility"]
        Update["Update/Downgrade Tests"]
    end

    RegTests --> PGSQL
    IsolTests --> PGSQL
    PGSQL --> Expected
    PGSQL --> Schedule
    
    TAPTests --> Perl
    Perl --> IPC
    
    SpecialTests --> SQLSmith
    SpecialTests --> MemTests
    SpecialTests --> Sanitizers
    SpecialTests --> ABI
    SpecialTests --> Update
```

Sources: [test/CMakeLists.txt:18-105](), [test/sql/CMakeLists.txt:1-172]()

### Regression Tests

Regression tests form the core of TimescaleDB testing. These are SQL scripts that exercise specific functionality with corresponding expected output files.

```mermaid
flowchart TD
    subgraph "Regression Test Structure"
        SQL["SQL Test Files\n(test/sql/*.sql)"] --> Runner["pg_regress Runner"]
        Runner --> Expected["Expected Output Files\n(test/expected/*.out)"]
        Templates["SQL Templates\n(test/sql/*.sql.in)"] --> Generator["Template Generator"]
        Generator --> SQL
        Runner --> Results["Test Results"]
    end
```

The tests are organized into:
- Regular test files (`*.sql`): Run for all PostgreSQL versions
- Test templates (`*.sql.in`): Generated for specific PostgreSQL versions
- Solo tests: Run separately to avoid interference with other tests

Location:
- Main SQL tests: `test/sql/`
- TSL (Timescale License) tests: `tsl/test/shared/sql/`
- Expected outputs: `test/expected/` and `tsl/test/shared/expected/`

Test naming pattern:
- Regular tests: `<test_name>.sql`
- Version-specific tests: `<test_name>-<pg_version>.sql`

Sources: [test/sql/CMakeLists.txt:3-140](), [test/sql/.gitignore:1-23](), [tsl/test/shared/sql/CMakeLists.txt:1-55](), [tsl/test/shared/sql/.gitignore:1-11]()

### Isolation Tests

Isolation tests verify correct behavior under concurrent operations. They use a special syntax to define multiple sessions and expected interactions.

```mermaid
flowchart TD
    subgraph "Isolation Test Structure"
        IsoFile["Isolation Test Files\n(test/isolation/*.spec)"] --> IsoRunner["pg_isolation_regress"]
        IsoRunner --> IsoExpected["Expected Output Files\n(test/isolation/expected/*.out)"]
        IsoRunner --> IsoResults["Test Results"]
    end
```

Isolation tests are particularly important for testing concurrent operations like background workers, concurrent DDL operations, and locking behavior.

Sources: [test/CMakeLists.txt:50-81]()

### TAP Tests

Test Anything Protocol (TAP) tests are primarily used for testing shell scripts and other components that aren't easily tested with SQL. TimescaleDB uses Perl's TAP framework.

```mermaid
flowchart TD
    subgraph "TAP Test Structure"
        TAPFile["TAP Test Files\n(test/t/*.pl)"] --> TAPRunner["Perl Test Harness"]
        TAPRunner --> TAPResults["Test Results"]
    end
```

Sources: [test/CMakeLists.txt:89-105]()

### C Unit Tests

C-level unit tests exercise internal functions directly. These tests are included in debug builds and are exposed via the `c_unit_tests.sql` SQL interface.

```mermaid
flowchart TD
    subgraph "C Unit Test Structure"
        CTest["C Test Functions\n(test/src/*_test.c)"] --> SQLWrapper["SQL Wrapper Functions"]
        SQLWrapper --> TestRunner["SQL Test Runner"]
        TestRunner --> Results["Test Results"]
    end
```

Sources: [test/sql/CMakeLists.txt:113](), [test/sql/c_unit_tests.sql:1-1](), [test/expected/c_unit_tests.out:1-1](), [test/src/CMakeLists.txt:1-1](), [test/src/test_utils.c:1-1](), [test/src/test_with_clause_parser.c:1-1](), [test/src/test_time_to_internal.c:1-1](), [test/src/bgw/params.c:1-1](), [test/src/bgw/timer_mock.c:1-1]()

## Running Tests

### Local Testing

To run the regression test suite locally:

```bash
# Run all regression tests
make -C build installcheck

# Run specific tests
make -C build installcheck TESTS="chunk create_hypertable"

# Skip specific tests
make -C build installcheck SKIPS="bgw_launcher telemetry"

# Ignore specific tests (run but failure doesn't fail the build)
make -C build installcheck IGNORES="bgw_db_scheduler"
```

For isolation tests:

```bash
make -C build isolationcheck
```

For running TSL (Timescale License) tests:

```bash
# All TSL regression tests
make -C build installcheck-t

# All TSL isolation tests
make -C build isolationcheck-t
```

| Test Command | Description |
|--------------|-------------|
| `installcheck` | Run all regression tests |
| `isolationcheck` | Run all isolation tests |
| `installcheck-t` | Run all TSL regression tests |
| `isolationcheck-t` | Run all TSL isolation tests |
| `regresscheck` | Run regression tests without installing |
| `pginstallcheck` | Run PostgreSQL's own tests with TimescaleDB loaded |

Sources: [test/CMakeLists.txt:18-47](), [test/CMakeLists.txt:50-81](), [tsl/test/CMakeLists.txt:1-1]()

### Test Schedule

Tests are scheduled for execution by the `generate_test_schedule` CMake function, which creates a test schedule file based on:

1. Parallel vs. serial execution grouping
2. Test group size (default is 20 tests per parallel group)
3. Solo tests that must run individually

```mermaid
flowchart TD
    TestFiles["SQL Test Files"] --> TestSchedule["generate_test_schedule\nCMake Function"]
    SoloTests["Solo Tests\n(Defined in CMakeLists.txt)"] --> TestSchedule
    GroupSize["Group Size\n(TEST_GROUP_SIZE)"] --> TestSchedule
    
    TestSchedule --> ScheduleFile["test_schedule File"]
    
    RegTest["pg_regress Test Runner"] -- "Reads" --> ScheduleFile
    
    RegTest --> TestResults["Test Results"]
```

The test schedule is crucial for efficient test execution, as it determines which tests can run in parallel and which must run serially. Solo tests are those that might interfere with other tests if run concurrently, such as tests that modify global settings.

Sources: [test/sql/CMakeLists.txt:1-1](), [test/sql/CMakeLists.txt:96-107](), [test/sql/CMakeLists.txt:160-170]()

### Common Test Options

| Option | Description |
|--------|-------------|
| `TESTS` | Space-separated list of tests to run |
| `SKIPS` | Space-separated list of tests to skip |
| `IGNORES` | Space-separated list of tests that can fail without failing the build |
| `TEST_INSTANCE_OPTS` | Additional PostgreSQL instance options |
| `TEST_PG_LOG_DIRECTORY` | Directory to write PostgreSQL log files |
| `GENERATE` | Generate expected output files instead of comparing |
| `PG_REGRESS_OPTS` | Additional options to pass to pg_regress |

Sources: [test/pg_regress.sh:9-11](), [test/pg_regress.sh:108-123](), [test/pg_regress.sh:205-206](), [test/test-defs.cmake:55-59]()

## Writing Tests

### Regression Tests

```mermaid
flowchart TD
    subgraph "Regression Test Creation Process"
        CreateSQL["Create SQL Test File\n(test/sql/my_test.sql)"] --> AddToCMake["Add to TEST_FILES\nin CMakeLists.txt"]
        AddToCMake --> GenerateExpected["Generate Expected Output\nGENERATE=true"]
        GenerateExpected --> ReviewOutput["Review Expected Output\n(test/expected/my_test.out)"]
        ReviewOutput --> AdjustTest["Adjust Test and\nExpected Output"]
        AdjustTest --> RunTest["Run Test"]
    end
```

To create a new regression test:

1. Create an SQL file in `test/sql/` (or `tsl/test/shared/sql/` for TSL features)
2. Add the test to the appropriate `TEST_FILES` list in the corresponding `CMakeLists.txt`
3. Run the test once with `GENERATE=true` to create the expected output file:
   ```bash
   make -C build installcheck TESTS="my_new_test" GENERATE=true
   ```
4. Review the generated expected output in `test/expected/` (or `tsl/test/shared/expected/`)
5. Adjust the test and expected output as needed

For version-specific tests:
1. Create a template file with `.sql.in` extension
2. Add template-specific PostgreSQL version placeholders (e.g., `@POSTGRESQL_VERSION_AT_LEAST@`)
3. Add the template to the `TEST_TEMPLATES` list in `CMakeLists.txt`

Sources: [test/sql/CMakeLists.txt:71-86](), [test/sql/CMakeLists.txt:150-158](), [tsl/test/shared/sql/CMakeLists.txt:20-27](), [tsl/test/shared/sql/CMakeLists.txt:47-55]()

### Isolation Tests

Isolation tests use a special syntax to define multiple sessions and their interactions. A minimal isolation test looks like:

```
# Session 1
setup
{
    CREATE TABLE test(id int);
    SELECT create_hypertable('test', 'id', chunk_time_interval => 10);
}

# Session 1
step s1 { INSERT INTO test VALUES (1); }

# Session 2
step s2 { INSERT INTO test VALUES (2); }

# Session 1
step s3 { SELECT * FROM test ORDER BY id; }

# Expected output from Session 1, step s3
id
--
 1
 2
(2 rows)
```

Isolation tests are particularly useful for testing:
- Concurrent DDL operations
- Background worker interactions
- Locking behavior
- Race conditions

The isolation test framework runs each step in a separate session and controls the order of execution to ensure deterministic behavior.

### Shared Test Setup Infrastructure

The `runner.sh` and `runner_shared.sh` scripts are used to set up the PostgreSQL environment for running regression tests. They handle database creation, extension installation, and user role setup.

```mermaid
graph TD
    A[pg_regress] --> B{runner.sh or runner_shared.sh}
    B --> C[Create Database TEST_DBNAME]
    B --> D[Install timescaledb extension]
    B --> E[Set up test roles: TEST_ROLE_SUPERUSER, TEST_ROLE_DEFAULT_PERM_USER, etc.]
    B --> F[Execute shared_setup.sql (for TSL tests)]
    B --> G[Execute test SQL file]
    G --> H[runner_cleanup_output.sh]
```

Key aspects of the shared setup:
- **Database Naming**: Each test gets a unique database name `db_<CURRENT_TEST>` to allow parallel execution [test/runner.sh:24-25]().
- **User Roles**: Several predefined user roles are created for testing permissions and access control, including `super_user`, `default_perm_user`, `test_role_1`, `test_role_2`, `test_role_3`, `test_role_4`, and `test_role_read_only` [test/test-defs.cmake:1-9](). Passwords for some roles are also set [test/test-defs.cmake:12-16]().
- **Extension Installation**: The `timescaledb` extension is installed in the test database [test/runner.sh:120]().
- **Shared Setup SQL**: For TSL tests, `tsl/test/shared/sql/include/shared_setup.sql` is executed to create common hypertables, compressed tables, and other test data structures [tsl/test/shared/sql/include/shared_setup.sql:1-109](). This script also demonstrates how to alter metadata column layout in compressed chunks for backward compatibility testing [tsl/test/shared/sql/include/shared_setup.sql:62-90]().
- **Timeout**: Individual tests are run with a timeout to prevent hangs [test/runner.sh:31-40]().
- **Output Cleanup**: `runner_cleanup_output.sh` processes the output to remove non-deterministic elements before comparison with expected files [test/runner.sh:161]().

Sources: [test/runner.sh:1-162](), [test/runner_shared.sh:1-96](), [test/test-defs.cmake:1-166](), [tsl/test/shared/sql/include/shared_setup.sql:1-109]()

### Using Debug Utilities

In debug builds, TimescaleDB provides several functions for debugging and testing:

1. Debug points to simulate error conditions:
   ```sql
   SELECT _timescaledb_internal.debug_point_enable('name');
   SELECT _timescaledb_internal.debug_point_release('name');
   ```

2. C unit test functions:
   ```sql
   SELECT _timescaledb_internal.test_func();
   ```

| Debug Point | Purpose |
|-------------|---------|
| `create_chunk` | Simulate failures during chunk creation |
| `chunk_create_for_point` | Simulate failures during point chunk creation |
| `chunk_create_for_partition` | Simulate failures during partition chunk creation |
| `hypertable_insert_blocker` | Test insert blocker behavior |
| `freeze_chunk` | Test chunk freezing functionality |

Sources: [test/sql/CMakeLists.txt:113](), [test/sql/test_utils.sql:1-1](), [test/src/test_utils.h:1-1]()

## Continuous Integration

TimescaleDB uses GitHub Actions for automated testing across multiple configurations:

```mermaid
flowchart TD
    PR["Pull Request / Push"] --> MatrixBuilder["gh_matrix_builder.py"]
    Schedule["Scheduled Runs"] --> MatrixBuilder
    
    MatrixBuilder --> LinuxTest["linux-build-and-test.yaml"]
    MatrixBuilder --> MacTest["macOS Tests"]
    MatrixBuilder --> WinTest["windows-build-and-test.yaml"]
    MatrixBuilder --> LinuxARM["ARM64 Tests"]
    MatrixBuilder --> Linux32["linux-32bit-build-and-test.yaml"]
    
    subgraph "Test Configurations"
        PG["PostgreSQL Versions\n15, 16, 17"]
        BuildTypes["Build Types\nDebug, Release, RelWithDebInfo"]
        CompilerTypes["Compiler Types\nGCC, Clang"]
    end
    
    LinuxTest --> PG
    LinuxTest --> BuildTypes
    LinuxTest --> CompilerTypes
    
    subgraph "Specialized Tests"
        SQLSmith["sqlsmith.yaml\nSQL Fuzzer"]
        Sanitizers["sanitizer-build-and-test.yaml\nASAN, UBSAN"]
        MemTest["memory-tests.yaml\nMemory Leak Tests"]
        ABITest["abi.yaml\nABI Compatibility"]
        UpdateTest["update-test.yaml\nUpdate Testing"]
        Coverage["Code Coverage"]
        Libfuzzer["libfuzzer.yaml\nLibFuzzer Tests"]
    end
```

The CI system is driven by a dynamic matrix generation script that determines which test configurations to run based on the event type (pull request, push, or scheduled run) and the files changed.

Sources: [tsl/test/CMakeLists.txt:1-1]()

### Test Matrix

The CI system uses a dynamic matrix generation system to determine which test configurations to run. This is controlled by `.github/gh_matrix_builder.py`, which generates different matrices for pull requests vs. scheduled runs:

```mermaid
flowchart TD
    subgraph "Matrix Generation"
        Event["Event Type\n(PR, Push, Schedule)"] --> MatrixBuilder["gh_matrix_builder.py"]
        ChangedFiles["Changed Files"] --> MatrixBuilder
        MatrixBuilder --> Matrix["Test Matrix JSON"]
        Matrix --> GHActions["GitHub Actions Workflow"]
    end
```

- For **pull requests**: Basic set of tests on common PostgreSQL versions
  - PG 15, 16, 17 with Debug build
  - Flaky test detection for changed tests
  
- For **scheduled runs**: Comprehensive testing across all supported PostgreSQL versions and platforms
  - PG 15, 16, 17 with Debug and Release builds
  - Multiple compiler types (GCC, Clang)
  - Multiple platforms (Linux, macOS, Windows)
  - ARM64 and 32-bit testing
  - Snapshot builds of PostgreSQL

Sources: [tsl/test/CMakeLists.txt:1-1]()

### Special CI Tests

In addition to basic regression testing, several specialized tests run in CI:

| Test | Purpose | Trigger | Workflow File |
|------|---------|---------|--------------|
| SQLsmith | SQL fuzzing to find unexpected crashes | Daily schedule | `sqlsmith.yaml` |
| Sanitizer | Memory and undefined behavior detection | On demand / schedule | `sanitizer-build-and-test.yaml` |
| Memory tests | Memory leak detection | On push to specific branches | `memory-tests.yaml` |
| ABI compatibility | Binary compatibility across PostgreSQL versions | Daily schedule | `abi.yaml` |
| Update tests | Testing update and downgrade paths | On all PRs | `update-test.yaml` |
| Coverity | Static analysis | Weekly schedule | `coverity.yaml` |
| LibFuzzer | Targeted fuzzing of specific components | Daily schedule | `libfuzzer.yaml` |
| Code style | Code formatting and style checks | On all PRs | `code_style.yaml` |

Sources: [tsl/test/CMakeLists.txt:1-1]()

### Flaky Test Detection

For pull requests that modify test files, the CI system can run affected tests multiple times to detect flakiness:

```mermaid
flowchart TD
    PR["Pull Request"] --> GitDiff["git diff --name-only\nExpected Output Files"]
    GitDiff --> TestList["List of Changed Tests"]
    TestList --> FilterTests["Filter Out Known\nFlaky Tests"]
    FilterTests --> ShuffleTests["Shuffle and Repeat\n20 Times"]
    ShuffleTests --> MultipleRuns["Run Tests in\nFlaky Check Job"]
    MultipleRuns --> FlakynessReport["Flakiness Report"]
```

The flaky test detection system:
1. Identifies which test files have changed in the PR by examining the expected output files
2. Filters out tests that are known to be problematic in flaky detection
3. Runs the changed tests 20 times in random order
4. Reports any inconsistent results

This helps identify tests that might pass individually but fail when run in certain sequences or under specific timing conditions.

Sources: [tsl/test/CMakeLists.txt:1-1]()

## Specialized Testing Techniques

### SQLsmith Testing

SQLsmith is a random SQL query generator used to find bugs through fuzzing. The TimescaleDB CI system runs SQLsmith against both the core extension and the TSL features.

```mermaid
flowchart TD
    SQLsmith["sqlsmith\nSQL Query Generator"] --> Setup["Setup Test Environment\nwith TimescaleDB"]
    Setup --> TestData["Load Test Data\n(shared_setup.sql)"]
    TestData --> RunFuzzer["Run SQLsmith\nwith Random Seeds"]
    RunFuzzer --> Monitor["Monitor for\nCrashes/Errors"]
    Monitor --> Results["Test Results"]
```

The SQLsmith workflow:
1. Sets up a PostgreSQL instance with TimescaleDB
2. Loads test data including hypertables, continuous aggregates, and compressed chunks
3. Runs SQLsmith with multiple random seeds to generate diverse queries
4. Monitors for crashes, assertion failures, or unexpected errors

Sources: [tsl/test/CMakeLists.txt:1-1]()

### Sanitizer Testing

TimescaleDB uses address sanitizer (ASAN) and undefined behavior sanitizer (UBSAN) to detect memory and undefined behavior issues:

```mermaid
flowchart TD
    Source["TimescaleDB Source"] --> PGPatch["Apply PostgreSQL\nASAN Instrumentation"]
    PGPatch --> Compile["Compile with\nSanitizer Flags"]
    Compile --> SetupEnv["Configure Sanitizer\nEnvironment Variables"]
    SetupEnv --> Run["Run Regression Tests"]
    Run --> CollectLogs["Collect Sanitizer Logs"]
    CollectLogs --> Analyze["Analyze Reports"]
```

The sanitizer tests use special compiler flags and runtime options to detect:
- Memory leaks
- Buffer overflows
- Use-after-free errors
- Undefined behavior
- Other memory-related issues

Sources: [tsl/test/CMakeLists.txt:1-1]()

### Memory Testing

Specific tests target memory usage and potential leaks:

```mermaid
flowchart TD
    Setup["Set Up Test Database\nwith TimescaleDB"] --> Configure["Configure PostgreSQL\nfor Memory Testing"]
    Configure --> Monitor["Start Memory Monitor\n(test_memory_spikes.py)"]
    Monitor --> Queries["Run Test Queries\n(memory_leaks.sql)"]
    Queries --> MemSpikes["Check for Memory Spikes\nand Leaks"]
```

The memory tests focus on:
- Detecting memory leaks during normal operations
- Identifying memory spikes during specific operations
- Testing out-of-order inserts for memory efficiency
- Verifying proper cleanup of internal structures

Sources: [tsl/test/CMakeLists.txt:1-1]()

### Update and Downgrade Testing

Tests that verify upgrades and downgrades work correctly across versions:

```mermaid
flowchart TD
    OldVersion["Install Old Version\nfrom Package"] --> CreateData["Create Test Data\nwith Old Version"]
    CreateData --> Upgrade["Upgrade to\nNew Version"]
    Upgrade --> VerifyUpgrade["Verify Data Integrity\nAfter Upgrade"]
    VerifyUpgrade --> Downgrade["Downgrade to\nOld Version"]
    Downgrade --> VerifyDowngrade["Verify Data Integrity\nAfter Downgrade"]
```

The update and downgrade tests ensure:
- Data integrity is maintained during version transitions
- Schema changes are handled correctly
- Extension functions continue to work as expected
- Downgrades preserve data where possible

Sources: [tsl/test/CMakeLists.txt:1-1]()

## Working with Test Results

### Debugging Test Failures

When tests fail in CI, several artifacts are available:

1. **Regression diffs**: Differences between expected and actual output
2. **PostgreSQL logs**: Server logs that may contain error messages
3. **Core dumps**: For crash debugging (with stack traces)
4. **TAP test logs**: Detailed logs for TAP tests

To debug locally:
1. Run the failing test with verbose output:
   ```bash
   make -C build installcheck TESTS="failing_test" PG_REGRESS_OPTS="--verbose"
   ```
2. Examine the PostgreSQL log in the log directory
3. For crashes, use a debugger:
   ```bash
   gdb --args postgres -D /path/to/data
   ```

Sources: [tsl/test/CMakeLists.txt:1-1]()

### Test Coverage

Code coverage is measured in debug builds with the `CODECOVERAGE=ON` option:

```bash
make -C build coverage
```

This generates HTML coverage reports in the `build/codecov/codecov-report` directory.

Sources: [tsl/test/CMakeLists.txt:1-1]()

## Conclusion

The TimescaleDB testing infrastructure is designed to catch issues across multiple dimensions:
- Functionality (regression tests)
- Concurrency (isolation tests)
- Memory safety (sanitizers and memory tests)
- Compatibility (ABI and update tests)
- Random failures (SQLsmith)

When developing new features, write comprehensive regression tests that verify both the happy path and edge cases. For complex features, consider adding isolation tests to verify correct behavior under concurrency.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci_settings.py](.github/ci_settings.py)
- [.github/gh_config_reader.py](.github/gh_config_reader.py)
- [.github/gh_matrix_builder.py](.github/gh_matrix_builder.py)
- [.github/workflows/abi.yaml](.github/workflows/abi.yaml)
- [.github/workflows/apt-packages.yaml](.github/workflows/apt-packages.yaml)
- [.github/workflows/backport-trigger.yaml](.github/workflows/backport-trigger.yaml)
- [.github/workflows/backport.yaml](.github/workflows/backport.yaml)
- [.github/workflows/changelog-check.yaml](.github/workflows/changelog-check.yaml)
- [.github/workflows/coccinelle.yaml](.github/workflows/coccinelle.yaml)
- [.github/workflows/code_style.yaml](.github/workflows/code_style.yaml)
- [.github/workflows/coverity.yaml](.github/workflows/coverity.yaml)
- [.github/workflows/docker-images.yaml](.github/workflows/docker-images.yaml)
- [.github/workflows/homebrew.yaml](.github/workflows/homebrew.yaml)
- [.github/workflows/label-handling.yaml](.github/workflows/label-handling.yaml)
- [.github/workflows/libfuzzer.yaml](.github/workflows/libfuzzer.yaml)
- [.github/workflows/linux-32bit-build-and-test.yaml](.github/workflows/linux-32bit-build-and-test.yaml)
- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/llm-fuzzer.yaml](.github/workflows/llm-fuzzer.yaml)
- [.github/workflows/loader_check.yml](.github/workflows/loader_check.yml)
- [.github/workflows/memory-tests.yaml](.github/workflows/memory-tests.yaml)
- [.github/workflows/nightly_cloud_smoke_test.yaml](.github/workflows/nightly_cloud_smoke_test.yaml)
- [.github/workflows/pg_upgrade-test.yaml](.github/workflows/pg_upgrade-test.yaml)
- [.github/workflows/pgspot.yaml](.github/workflows/pgspot.yaml)
- [.github/workflows/pr-approvals.yaml](.github/workflows/pr-approvals.yaml)
- [.github/workflows/pr-handling.yaml](.github/workflows/pr-handling.yaml)
- [.github/workflows/pr-validation.yaml](.github/workflows/pr-validation.yaml)
- [.github/workflows/release_build_packages.yml](.github/workflows/release_build_packages.yml)
- [.github/workflows/release_feature_freeze_ceremony.yaml](.github/workflows/release_feature_freeze_ceremony.yaml)
- [.github/workflows/release_post_release_ceremony.yaml](.github/workflows/release_post_release_ceremony.yaml)
- [.github/workflows/rpm-packages.yaml](.github/workflows/rpm-packages.yaml)
- [.github/workflows/sanitizer-build-and-test.yaml](.github/workflows/sanitizer-build-and-test.yaml)
- [.github/workflows/shellcheck.yaml](.github/workflows/shellcheck.yaml)
- [.github/workflows/snapshot-abi.yaml](.github/workflows/snapshot-abi.yaml)
- [.github/workflows/sqlsmith.yaml](.github/workflows/sqlsmith.yaml)
- [.github/workflows/tests-fail-on-old-code.yaml](.github/workflows/tests-fail-on-old-code.yaml)
- [.github/workflows/update-test.yaml](.github/workflows/update-test.yaml)
- [.github/workflows/windows-build-and-test.yaml](.github/workflows/windows-build-and-test.yaml)
- [.github/workflows/windows-packages.yaml](.github/workflows/windows-packages.yaml)
- [.pull-review](.pull-review)
- [scripts/backport.py](scripts/backport.py)
- [scripts/changelog/generate.sh](scripts/changelog/generate.sh)
- [scripts/changelog/template.rfc822](scripts/changelog/template.rfc822)
- [scripts/check_changelog_format.py](scripts/check_changelog_format.py)
- [scripts/release/build_post_release_artefacts.sh](scripts/release/build_post_release_artefacts.sh)
- [scripts/release/build_release_artefacts.sh](scripts/release/build_release_artefacts.sh)
- [scripts/test_regressions.sh](scripts/test_regressions.sh)
- [sql/updates/2.20.2--2.20.1.sql](sql/updates/2.20.2--2.20.1.sql)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for TimescaleDB, which is implemented using GitHub Actions. The system automatically builds, tests, and validates the extension across multiple PostgreSQL versions, operating systems, and build configurations. For information about the test framework itself, see [Testing Framework](#10.3). For build system configuration, see [Build System and Compilation](#10.1).

## Overview

The CI/CD pipeline consists of multiple GitHub Actions workflows that execute on different triggers (push, pull request, schedule) and test various aspects of the codebase. The system uses dynamic matrix generation to optimize test coverage while minimizing resource usage, and integrates with external services for coverage reporting and statistics collection.

**Primary Workflows:**

| Workflow File | Purpose | Trigger |
|--------------|---------|---------|
| `linux-build-and-test.yaml` | Main regression tests across PG versions | Push, PR, daily schedule |
| `windows-build-and-test.yaml` | Windows/WSL compatibility testing | Push, PR, daily schedule |
| `linux-32bit-build-and-test.yaml` | 32-bit architecture testing | Push, PR, daily schedule |
| `sanitizer-build-and-test.yaml` | Memory error detection | Push, daily schedule |
| `update-test.yaml` | Version upgrade/downgrade paths | Push, PR |
| `abi.yaml` | PostgreSQL ABI compatibility | Daily schedule |
| `pgspot.yaml` | SQL security best practices | Push, PR |
| `sqlsmith.yaml` | Fuzz testing with random queries | Daily schedule, manual |
| `libfuzzer.yaml` | Fuzz testing with libFuzzer | Daily schedule, manual |
| `llm-fuzzer.yaml` | Fuzz testing with LLM-generated queries | Daily schedule, manual |
| `apt-packages.yaml` | APT package installation and upgrade/downgrade | Daily schedule, PR, push tags |
| `rpm-packages.yaml` | RPM package installation and upgrade/downgrade | Daily schedule, PR, push tags |
| `docker-images.yaml` | Docker image builds and tests | Daily schedule, PR, push tags |
| `homebrew.yaml` | Homebrew package installation and tests | Daily schedule, PR, push tags |
| `coccinelle.yaml` | Semantic patching and code analysis | Push, PR |
| `code_style.yaml` | Code style and quality checks | Push, PR |
| `shellcheck.yaml` | Shell script linting | Push, PR |
| `changelog-check.yaml` | Changelog format validation | Push, PR |
| `pr-validation.yaml` | PR title and label validation | Pull Request |
| `pr-approvals.yaml` | PR approval checks | Pull Request |
| `pr-handling.yaml` | PR merge/close handling | Pull Request |
| `label-handling.yaml` | Label synchronization | Push, PR |
| `backport.yaml` | Backport automation | Push, PR |
| `backport-trigger.yaml` | Backport trigger | Push |
| `release_build_packages.yml` | Release package builds | Manual, push tags |
| `release_feature_freeze_ceremony.yaml` | Release feature freeze checks | Manual |
| `release_post_release_ceremony.yaml` | Post-release checks | Manual |
| `tests-fail-on-old-code.yaml` | Detects tests failing on old code | Daily schedule |
| `nightly_cloud_smoke_test.yaml` | Nightly cloud smoke tests | Daily schedule |
| `pg_upgrade-test.yaml` | PostgreSQL pg_upgrade compatibility | Daily schedule |
| `coverity.yaml` | Coverity static analysis | Daily schedule |
| `loader_check.yml` | Loader tool checks | Push, PR |

Sources: [.github/workflows/linux-build-and-test.yaml:1-397](), [.github/workflows/windows-build-and-test.yaml:1-366](), [.github/workflows/linux-32bit-build-and-test.yaml:1-346](), [.github/workflows/sanitizer-build-and-test.yaml:1-172](), [.github/workflows/update-test.yaml:1-132](), [.github/workflows/abi.yaml:1-141](), [.github/workflows/pgspot.yaml:1-81](), [.github/workflows/sqlsmith.yaml:1-174](), [.github/workflows/libfuzzer.yaml:1-343](), [.github/workflows/llm-fuzzer.yaml:1-159](), [.github/workflows/apt-packages.yaml:1-126](), [.github/workflows/rpm-packages.yaml:1-120](), [.github/workflows/docker-images.yaml:1-100](), [.github/workflows/homebrew.yaml:1-100](), [.github/workflows/coccinelle.yaml:1-50](), [.github/workflows/code_style.yaml:1-170](), [.github/workflows/shellcheck.yaml:1-30](), [.github/workflows/changelog-check.yaml:1-30](), [.github/workflows/pr-validation.yaml:1-30](), [.github/workflows/pr-approvals.yaml:1-30](), [.github/workflows/pr-handling.yaml:1-30](), [.github/workflows/label-handling.yaml:1-30](), [.github/workflows/backport.yaml:1-30](), [.github/workflows/backport-trigger.yaml:1-30](), [.github/workflows/release_build_packages.yml:1-30](), [.github/workflows/release_feature_freeze_ceremony.yaml:1-30](), [.github/workflows/release_post_release_ceremony.yaml:1-30](), [.github/workflows/tests-fail-on-old-code.yaml:1-30](), [.github/workflows/nightly_cloud_smoke_test.yaml:1-30](), [.github/workflows/pg_upgrade-test.yaml:1-30](), [.github/workflows/coverity.yaml:1-30](), [.github/workflows/loader_check.yml:1-30]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main/?.*.x"]
        PR["Pull Request"]
        SCHEDULE["Daily Cron Schedule"]
        MANUAL["workflow_dispatch"]
        TAGS["Push Tags"]
    end
    
    subgraph "Path Detection"
        CHECK_PATHS["check_paths job<br/>dorny/paths-filter@v4"]
        FILTERS[".github/filters.yaml<br/>src, sql, shell filters"]
    end
    
    subgraph "Matrix Generation"
        MATRIXBUILDER["matrixbuilder job"]
        GH_MATRIX["gh_matrix_builder.py"]
        CI_SETTINGS["ci_settings.py<br/>PG versions"]
        MATRIX_JSON["matrix JSON output"]
    end
    
    subgraph "Main Test Jobs"
        REGRESS["regress job<br/>Multi-configuration matrix"]
        BUILD_PG["Build PostgreSQL<br/>Cache: postgresql-$PG-$DATE"]
        BUILD_TSDB["Build TimescaleDB<br/>./bootstrap + make"]
        RUN_TESTS["make installcheck<br/>IGNORES/SKIPS"]
        COLLECT_LOGS["Collect artifacts<br/>regression.diffs, coredumps"]
    end
    
    subgraph "Specialized Jobs"
        WINDOWS["Windows WSL Tests"]
        LINUX_32BIT["Linux 32-bit Tests"]
        SANITIZER["ASan/LSan/UBSan"]
        ABI_TEST["ABI Compatibility"]
        UPDATE_TEST["Update Paths"]
        PGSPOT["SQL Security Checks"]
        SQLSMITH["SQLsmith Fuzzing"]
        LIBFUZZER["libFuzzer Fuzzing"]
        LLM_FUZZER["LLM Fuzzing"]
        APT_PACKAGES["APT Package Tests"]
        RPM_PACKAGES["RPM Package Tests"]
        DOCKER_IMAGES["Docker Image Builds"]
        HOMEBREW["Homebrew Package Tests"]
        COCCINELLE["Coccinelle Analysis"]
        CODE_STYLE["Code Style Checks"]
        SHELLCHECK["Shell Script Linting"]
        CHANGELOG_CHECK["Changelog Validation"]
        PR_VALIDATION["PR Validation"]
        PR_APPROVALS["PR Approvals"]
        PR_HANDLING["PR Merge/Close"]
        LABEL_HANDLING["Label Sync"]
        BACKPORT["Backport Automation"]
        RELEASE_BUILD["Release Package Builds"]
        RELEASE_FREEZE["Release Feature Freeze"]
        RELEASE_POST["Post-Release Checks"]
        TESTS_FAIL_OLD_CODE["Old Code Failure Detection"]
        CLOUD_SMOKE_TEST["Nightly Cloud Smoke Test"]
        PG_UPGRADE_TEST["pg_upgrade Compatibility"]
        COVERITY["Coverity Static Analysis"]
        LOADER_CHECK["Loader Tool Checks"]
    end
    
    subgraph "Results & Artifacts"
        UPLOAD_ARTIFACTS["Upload artifacts<br/>actions/upload-artifact@v7"]
        CODECOV["Codecov Integration"]
        CI_STATS_DB["CI Statistics Database<br/>upload_ci_stats.sh"]
        COREDUMPS["Coredump Analysis<br/>coredumpctl gdb"]
    end
    
    PUSH --> CHECK_PATHS
    PR --> CHECK_PATHS
    SCHEDULE --> CHECK_PATHS
    MANUAL --> CHECK_PATHS
    TAGS --> CHECK_PATHS
    
    CHECK_PATHS --> FILTERS
    FILTERS --> MATRIXBUILDER
    
    MATRIXBUILDER --> GH_MATRIX
    GH_MATRIX --> CI_SETTINGS
    CI_SETTINGS --> MATRIX_JSON
    
    MATRIX_JSON --> REGRESS
    REGRESS --> BUILD_PG
    BUILD_PG --> BUILD_TSDB
    BUILD_TSDB --> RUN_TESTS
    RUN_TESTS --> COLLECT_LOGS
    
    MATRIX_JSON --> WINDOWS
    MATRIX_JSON --> LINUX_32BIT
    MATRIX_JSON --> SANITIZER
    MATRIX_JSON --> ABI_TEST
    MATRIX_JSON --> UPDATE_TEST
    MATRIX_JSON --> PGSPOT
    MATRIX_JSON --> SQLSMITH
    MATRIX_JSON --> LIBFUZZER
    MATRIX_JSON --> LLM_FUZZER
    MATRIX_JSON --> APT_PACKAGES
    MATRIX_JSON --> RPM_PACKAGES
    MATRIX_JSON --> DOCKER_IMAGES
    MATRIX_JSON --> HOMEBREW
    MATRIX_JSON --> COCCINELLE
    MATRIX_JSON --> CODE_STYLE
    MATRIX_JSON --> SHELLCHECK
    MATRIX_JSON --> CHANGELOG_CHECK
    MATRIX_JSON --> PR_VALIDATION
    MATRIX_JSON --> PR_APPROVALS
    MATRIX_JSON --> PR_HANDLING
    MATRIX_JSON --> LABEL_HANDLING
    MATRIX_JSON --> BACKPORT
    MATRIX_JSON --> RELEASE_BUILD
    MATRIX_JSON --> RELEASE_FREEZE
    MATRIX_JSON --> RELEASE_POST
    MATRIX_JSON --> TESTS_FAIL_OLD_CODE
    MATRIX_JSON --> CLOUD_SMOKE_TEST
    MATRIX_JSON --> PG_UPGRADE_TEST
    MATRIX_JSON --> COVERITY
    MATRIX_JSON --> LOADER_CHECK

    COLLECT_LOGS --> UPLOAD_ARTIFACTS
    RUN_TESTS --> CODECOV
    RUN_TESTS --> CI_STATS_DB
    COLLECT_LOGS --> COREDUMPS
```

Sources: [.github/workflows/linux-build-and-test.yaml:18-76](), [.github/gh_matrix_builder.py:1-418]()

## Dynamic Matrix Generation

The `gh_matrix_builder.py` script dynamically generates test matrices based on the trigger event type, reducing CI resource usage for pull requests while maintaining comprehensive coverage for scheduled runs.

### Matrix Builder Logic

```mermaid
graph LR
    subgraph "Input"
        EVENT_TYPE["event_type<br/>sys.argv[1]"]
        BASE_REF["git base branch<br/>(for PR only)"]
    end
    
    subgraph "Configuration Functions"
        BUILD_DEBUG["build_debug_config()<br/>Debug + assertions"]
        BUILD_RELEASE["build_release_config()<br/>RelWithDebInfo"]
        BUILD_APACHE["build_apache_config()<br/>APACHE_ONLY=1"]
        MACOS_CONFIG["macos_config()<br/>macOS specific"]
    end
    
    subgraph "Version Sources"
        CI_SETTINGS_PY["ci_settings.py"]
        PG15_LATEST["PG15_LATEST: 15.16"]
        PG16_LATEST["PG16_LATEST: 16.12"]
        PG17_LATEST["PG17_LATEST: 17.8"]
        PG18_LATEST["PG18_LATEST: 18.2"]
        EARLIEST["PG*_EARLIEST versions"]
    end
    
    subgraph "Matrix Entries"
        MINIMAL["Pull Request Matrix<br/>PG15,16,17,18 latest<br/>Debug only"]
        FULL["Push/Schedule Matrix<br/>+ earliest versions<br/>+ Release builds<br/>+ Apache builds"]
        FLAKY["Flaky Test Detection<br/>git diff for changed tests<br/>run 20x"]
    end
    
    subgraph "Output"
        GITHUB_OUTPUT["GITHUB_OUTPUT<br/>matrix JSON"]
    end
    
    EVENT_TYPE --> MINIMAL
    EVENT_TYPE --> FULL
    BASE_REF --> FLAKY
    
    CI_SETTINGS_PY --> PG15_LATEST
    CI_SETTINGS_PY --> PG16_LATEST
    CI_SETTINGS_PY --> PG17_LATEST
    CI_SETTINGS_PY --> PG18_LATEST
    CI_SETTINGS_PY --> EARLIEST
    
    PG15_LATEST --> BUILD_DEBUG
    PG16_LATEST --> BUILD_DEBUG
    PG17_LATEST --> BUILD_DEBUG
    PG18_LATEST --> BUILD_DEBUG
    
    BUILD_DEBUG --> MINIMAL
    BUILD_DEBUG --> FULL
    BUILD_RELEASE --> FULL
    BUILD_APACHE --> FULL
    MACOS_CONFIG --> FULL
    
    MINIMAL --> GITHUB_OUTPUT
    FULL --> GITHUB_OUTPUT
    FLAKY --> GITHUB_OUTPUT
```

**Key Functions:**

- **`build_debug_config(overrides)`** [.github/gh_matrix_builder.py:81-110](): Creates debug configuration with assertions, LLVM support, and `-DWARNINGS_AS_ERRORS=ON`
- **`build_release_config(overrides)`** [.github/gh_matrix_builder.py:117-128](): Creates `RelWithDebInfo` build with warnings as errors
- **`build_apache_config(overrides)`** [.github/gh_matrix_builder.py:143-154](): Apache-only build with `-DAPACHE_ONLY=1`
- **`macos_config(overrides)`** [.github/gh_matrix_builder.py:157-191](): macOS-specific configuration with OpenSSL path overrides

**Pull Request Optimization:**

For pull requests, the matrix includes only latest PostgreSQL versions with debug builds [.github/gh_matrix_builder.py:194-236](). For scheduled runs and pushes to specific branches, the full matrix includes:

- Earliest and latest versions of each supported PostgreSQL major version
- Release builds (`RelWithDebInfo`)
- Apache-only builds
- macOS testing across all PG versions
- PostgreSQL snapshot builds from development branches

Sources: [.github/gh_matrix_builder.py:42-76](), [.github/ci_settings.py:1-32]()

## Flaky Test Detection

When a pull request modifies test output files, the system automatically runs those tests 20 times to detect flakiness:

```mermaid
graph TB
    PR["Pull Request Event"]
    GIT_DIFF["git diff base branch<br/>'**expected/*.out'"]
    PARSE["Parse test names<br/>from output files"]
    LIMIT_CHECK{"Changed tests <= 10?"}
    SHUFFLE["Shuffle and repeat 20x"]
    MATRIX_ADD["Add Flaky Check Debug<br/>to matrix"]
    SKIP["Skip flaky check"]
    
    PR --> GIT_DIFF
    GIT_DIFF --> PARSE
    PARSE --> LIMIT_CHECK
    LIMIT_CHECK -->|Yes| SHUFFLE
    LIMIT_CHECK -->|No| SKIP
    SHUFFLE --> MATRIX_ADD
```

The flaky check is skipped if more than 10 tests are modified to avoid excessive CI runtime. Tests in `flaky_exclude_tests` (e.g., `bgw_launcher`, `bgw_scheduler_restart`) are never included in flaky testing due to their resource-intensive nature.

Sources: [.github/gh_matrix_builder.py:351-413]()

## Main Linux Regression Workflow

The `linux-build-and-test.yaml` workflow is the primary testing pipeline, executing regression tests across multiple PostgreSQL versions and configurations.

### Job Execution Flow

```mermaid
graph TB
    subgraph "Setup Phase"
        CHECKOUT["Checkout source<br/>actions/checkout@v6"]
        INSTALL_DEPS["Install dependencies<br/>apt-get: flex, bison, lcov, gdb"]
        GET_DATE["Cache key date<br/>date +%d"]
    end
    
    subgraph "PostgreSQL Build"
        CACHE_CHECK{"Cache hit?<br/>actions/cache@v5"}
        DL_PG["Download PostgreSQL<br/>ftp.postgresql.org"]
        CONFIGURE_PG["./configure<br/>--enable-debug --enable-cassert<br/>--with-llvm"]
        MAKE_PG["make -j _NPROCESSORS_ONLN"]
        INSTALL_PG["make install"]
    end
    
    subgraph "TimescaleDB Build"
        BOOTSTRAP["./bootstrap<br/>-DCMAKE_BUILD_TYPE<br/>-DPG_PATH"]
        MAKE_TSDB["make -j -C build"]
        INSTALL_TSDB["make -C build install"]
        CHECK_EXPORTS["export_prefix_check.sh"]
    end
    
    subgraph "Test Execution"
        INSTALLCHECK["make installcheck<br/>IGNORES/SKIPS"]
        PGINSTALLCHECK["make pginstallcheck"]
        COVERAGE{"Coverage enabled?"}
        GEN_COVERAGE["make coverage<br/>lcov + genhtml"]
    end
    
    subgraph "Result Collection"
        FIND_DIFFS["Find regression.diffs"]
        CHECK_CORES{"Coredumps?<br/>coredumpctl"}
        STACK_TRACE["Generate stack trace<br/>gdb + coredumpctl"]
        UPLOAD["Upload artifacts:<br/>- regression.diffs<br/>- postmaster.log<br/>- coredumps<br/>- coverage report"]
        UPLOAD_STATS["upload_ci_stats.sh"]
    end
    
    CHECKOUT --> INSTALL_DEPS
    INSTALL_DEPS --> GET_DATE
    GET_DATE --> CACHE_CHECK
    
    CACHE_CHECK -->|Miss| DL_PG
    DL_PG --> CONFIGURE_PG
    CONFIGURE_PG --> MAKE_PG
    CACHE_CHECK -->|Hit| INSTALL_PG
    MAKE_PG --> INSTALL_PG
    
    INSTALL_PG --> BOOTSTRAP
    BOOTSTRAP --> MAKE_TSDB
    MAKE_TSDB --> INSTALL_TSDB
    INSTALL_TSDB --> CHECK_EXPORTS
    
    CHECK_EXPORTS --> INSTALLCHECK
    INSTALLCHECK --> PGINSTALLCHECK
    PGINSTALLCHECK --> COVERAGE
    COVERAGE -->|Yes| GEN_COVERAGE
    COVERAGE -->|No| FIND_DIFFS
    GEN_COVERAGE --> FIND_DIFFS
    
    FIND_DIFFS --> CHECK_CORES
    CHECK_CORES -->|Yes| STACK_TRACE
    CHECK_CORES -->|No| UPLOAD
    STACK_TRACE --> UPLOAD
    UPLOAD --> UPLOAD_STATS
```

**PostgreSQL Caching Strategy:**

The workflow caches the PostgreSQL build directory (not the install directory) to avoid tainted caches from extension installations. Cache keys include:
- Operating system
- PostgreSQL version
- Compiler
- Current day of month (to force rebuilds daily)
- Hash of `.github/**` files

[.github/workflows/linux-build-and-test.yaml:130-137]()

**Test Ignores and Skips:**

Tests can be ignored or skipped via matrix configuration:
- **`ignored_tests`**: Tests known to be flaky or have platform-specific issues (e.g., `bgw_launcher`, `telemetry`, `net`)
- **`skipped_tests`**: Tests that should not run in specific configurations

Different PostgreSQL versions have different ignore lists due to version-specific behavior:
- `ignored_before_pg16`: Includes `columnar_scan_cost` due to relation size estimate changes [.github/gh_matrix_builder.py:63]()
- `ignored_before_pg17`: Includes `merge_append_partially_compressed` due to MergeAppend cost model issues [.github/gh_matrix_builder.py:60]()

Sources: [.github/workflows/linux-build-and-test.yaml:78-219](), [.github/gh_matrix_builder.py:49-75]()

## Windows Testing Pipeline

The Windows workflow uses a hybrid approach, building on Windows but running tests via WSL (Windows Subsystem for Linux) to leverage the PostgreSQL test infrastructure.

### Windows-WSL Hybrid Architecture

```mermaid
graph TB
    subgraph "Windows Host"
        UNINSTALL["Remove existing PostgreSQL<br/>Get-Package, Uninstall-Package"]
        SETUP_WSL["Setup WSL<br/>Vampire/setup-wsl@v7<br/>Distribution: Debian"]
        INSTALL_PG_WIN["Install PostgreSQL<br/>winget install --id PostgreSQL.PostgreSQL.*"]
        CMAKE_WIN["CMake configure<br/>-DPG_CONFIG=C:/Progra~1/.../pg_config"]
        BUILD_WIN["cmake --build build_win"]
        INSTALL_WIN["cmake --install build_win"]
        INIT_CLUSTER["initdb + pg_ctl start<br/>Port: 55432"]
    end
    
    subgraph "WSL Linux Environment"
        INSTALL_WSL_DEPS["apt-get install:<br/>cmake, gcc, git, make<br/>postgresql-client<br/>postgresql-server-dev"]
        CMAKE_WSL["CMake configure<br/>-DTEST_PGPORT_LOCAL=55432"]
        RUN_TESTS["make isolationchecklocal<br/>make regresschecklocal"]
    end
    
    subgraph "Test Execution"
        CONNECT["Connect to Windows PostgreSQL<br/>via localhost:55432"]
        REGRESSION["Run regression tests"]
        TSL_TESTS["Reinit cluster for TSL tests<br/>make regresschecklocal-t"]
    end
    
    UNINSTALL --> SETUP_WSL
    SETUP_WSL --> INSTALL_PG_WIN
    INSTALL_PG_WIN --> CMAKE_WIN
    CMAKE_WIN --> BUILD_WIN
    BUILD_WIN --> INSTALL_WIN
    INSTALL_WIN --> INIT_CLUSTER
    
    SETUP_WSL --> INSTALL_WSL_DEPS
    INSTALL_WSL_DEPS --> CMAKE_WSL
    CMAKE_WSL --> CONNECT
    
    INIT_CLUSTER --> CONNECT
    CONNECT --> REGRESSION
    REGRESSION --> TSL_TESTS
```

**Key Configuration:**

- PostgreSQL runs on Windows host at port `55432` [.github/workflows/windows-build-and-test.yaml:81]()
- Tests execute from WSL using `TEST_PGPORT_LOCAL` [.github/workflows/windows-build-and-test.yaml:249]()
- Separate cluster initialization for base tests and TSL tests [.github/workflows/windows-build-and-test.yaml:254-264]()
- Git line ending configuration: `core.autocrlf=false`, `core.eol=lf` to prevent shell script corruption [.github/workflows/windows-build-and-test.yaml:164-166]()

**Windows-Specific Test Ignores:**

Windows has additional ignored tests due to platform differences:
- `bgw_launcher`, `chunk_adaptive`: Background worker issues
- Compression tests with sparse indexes: Different behavior on Windows
- `vector_agg_*`: Hash-based aggregation differences
- `telemetry`: Network-dependent behavior

Sources: [.github/workflows/windows-build-and-test.yaml:56-277]()

## Linux 32-bit Testing Pipeline

The `linux-32bit-build-and-test.yaml` workflow runs regression tests within an `i386/debian:bookworm-slim` Docker container to ensure compatibility with 32-bit architectures.

**Key Configuration:**

- Uses `i386/debian:bookworm-slim` Docker image [.github/workflows/linux-32bit-build-and-test.yaml:49]()
- `CFLAGS="-msse2"` is required for PostgreSQL compilation on i386 with Clang [.github/workflows/linux-32bit-build-and-test.yaml:150]()
- Specific tests are ignored due to 32-bit architecture differences or compiler limitations:
    - `vectorized_aggregation`, `vector_agg_byte`, `vector_agg_expr`, `vector_agg_filter`, `vector_agg_groupagg`, `vector_agg_grouping`, `vector_agg_planning-*`, `vector_agg_text`, `vector_agg_uuid`: Due to `int8` reference behavior and UMASH hashing library compilation issues on i386.
    - `compress_bloom_sparse_compat`, `compress_bloom_sparse_debug`, `compress_compbloom_hash_pushdown`, `compress_composite_bloom_debug`, `compress_qualpushdown_saop`, `compress_sort_transform`: Bloom filter tests ignored due to hashing differences.
    - `columnar_scan_cost`: Ignored for PG < 16.
    - `net`, `telemetry`, `pg_dump`, `bgw_db_scheduler*`, `compression_allocation`, `merge_append_partially_compressed`, `transparent_decompress_chunk-*`, `transparent_decompression-*`, `uncompressed_size`, `append-*`: Other platform-specific ignores.

Sources: [.github/workflows/linux-32bit-build-and-test.yaml:43-93](), [.github/workflows/linux-32bit-build-and-test.yaml:140-155]()

## Sanitizer Testing

The sanitizer workflow runs tests under AddressSanitizer (ASan), LeakSanitizer (LSan), and UndefinedBehaviorSanitizer (UBSan) to detect memory errors, leaks, and undefined behavior.

### Sanitizer Configuration

```mermaid
graph TB
    subgraph "Compiler Flags"
        CFLAGS["CFLAGS:<br/>-fsanitize=address,undefined<br/>-fno-omit-frame-pointer<br/>-Og -fno-inline-functions"]
        LDFLAGS["LDFLAGS:<br/>-fsanitize=address,undefined"]
    end
    
    subgraph "Runtime Options"
        ASAN_OPTS["ASAN_OPTIONS:<br/>suppressions=suppr_asan.txt<br/>log_path=sanitizer_logs/<br/>exitcode=27<br/>detect_leaks=0"]
        LSAN_OPTS["LSAN_OPTIONS:<br/>suppressions=suppr_leak.txt<br/>log_path=sanitizer_logs/<br/>exitcode=27"]
        UBSAN_OPTS["UBSAN_OPTIONS:<br/>suppressions=suppr_ub.txt<br/>halt_on_error=1<br/>exitcode=27"]
    end
    
    subgraph "PostgreSQL Patching"
        PG_PATCH{"PG version < 18?"}
        PATCH_OLD["Apply postgres-asan-instrumentation.patch"]
        PATCH_NEW["Apply postgres-asan-instrumentation-PG18GE.patch"]
    end
    
    subgraph "Test Execution"
        BUILD_PG["Build PostgreSQL<br/>without --with-llvm"]
        BUILD_TSDB["Build TimescaleDB"]
        RUN_TESTS["make installcheck<br/>IGNORES=..."]
        CHECK_LOGS["Check sanitizer logs"]
    end
    
    CFLAGS --> BUILD_PG
    LDFLAGS --> BUILD_PG
    
    PG_PATCH -->|Yes| PATCH_OLD
    PG_PATCH -->|No| PATCH_NEW
    PATCH_OLD --> BUILD_PG
    PATCH_NEW --> BUILD_PG
    
    BUILD_PG --> BUILD_TSDB
    
    ASAN_OPTS --> RUN_TESTS
    LSAN_OPTS --> RUN_TESTS
    UBSAN_OPTS --> RUN_TESTS
    
    BUILD_TSDB --> RUN_TESTS
    RUN_TESTS --> CHECK_LOGS
```

**PostgreSQL Memory Context Instrumentation:**

The workflow applies patches to add ASan instrumentation to PostgreSQL's memory contexts for better error detection:
- `test/postgres-asan-instrumentation.patch` for PG < 18 [.github/workflows/sanitizer-build-and-test.yaml:129]()
- `test/postgres-asan-instrumentation-PG18GE.patch` for PG >= 18 [.github/workflows/sanitizer-build-and-test.yaml:131]()

**Suppression Files:**

Sanitizers use suppression files to ignore known issues:
- `scripts/suppressions/suppr_asan.txt`: Address sanitizer suppressions [.github/workflows/sanitizer-build-and-test.yaml:38]()
- `scripts/suppressions/suppr_leak.txt`: Leak sanitizer suppressions [.github/workflows/sanitizer-build-and-test.yaml:43]()
- `scripts/suppressions/suppr_ub.txt`: Undefined behavior suppressions [.github/workflows/sanitizer-build-and-test.yaml:48]()

All sanitizer issues exit with code 27 for easy identification.

Sources: [.github/workflows/sanitizer-build-and-test.yaml:16-49](), [.github/workflows/sanitizer-build-and-test.yaml:117-162]()

## Update and ABI Testing

### Update Path Testing

The `update-test.yaml` workflow validates upgrade and downgrade paths between TimescaleDB versions using installed packages and the current source tree.

```mermaid
graph LR
    subgraph "Setup"
        INSTALL_DEPS["Install PostgreSQL<br/>+ timescaledb-2-postgresql-*<br/>from packagecloud"]
        FETCH_TAGS["git fetch --tags"]
    end
    
    subgraph "Update Tests"
        TEST_UPDATES["scripts/test_updates.sh<br/>Test upgrade paths"]
    end
    
    subgraph "Downgrade Tests"
        TEST_DOWNGRADE["scripts/test_downgrade.sh<br/>Test downgrade paths"]
    end
    
    subgraph "Artifacts"
        DIFFS["*.diff files"]
        PG_LOGS["postgres.log errors"]
        COREDUMPS["Coredump analysis"]
    end
    
    INSTALL_DEPS --> FETCH_TAGS
    FETCH_TAGS --> TEST_UPDATES
    TEST_UPDATES --> TEST_DOWNGRADE
    TEST_UPDATES --> DIFFS
    TEST_DOWNGRADE --> DIFFS
    DIFFS --> PG_LOGS
    PG_LOGS --> COREDUMPS
```

The workflow runs on pushes to `main`, `?.*.x` branches, and pull requests, but only when SQL files are modified (controlled by path filtering).

Sources: [.github/workflows/update-test.yaml:1-132]()

### ABI Compatibility Testing

The `abi.yaml` workflow verifies PostgreSQL ABI compatibility by building TimescaleDB against the minimum supported PostgreSQL version and testing against the latest version (or vice versa).

```mermaid
graph TB
    subgraph "Configuration"
        PG15_ABI_MIN["PG15_ABI_MIN: 15.10"]
        PG16_ABI_MIN["PG16_ABI_MIN: 16.6"]
        PG17_ABI_MIN["PG17_ABI_MIN: 17.2"]
        PG18_ABI_MIN["PG18_ABI_MIN: 18.0"]
        LATEST["PG*_LATEST versions"]
    end
    
    subgraph "Build Phase"
        BUILDER_IMAGE["Docker: postgres:$abi_min-alpine"]
        BUILD_EXT["Build TimescaleDB<br/>./bootstrap<br/>make install"]
        COPY_EXT["Copy .so and .sql files<br/>to build_abi/install_*"]
    end
    
    subgraph "Test Phase"
        TEST_IMAGE["Docker: postgres:$latest-alpine"]
        INSTALL_EXT["Copy extension files<br/>to pg_config paths"]
        RUN_TESTS["make regresscheck<br/>as postgres user"]
    end
    
    PG15_ABI_MIN --> BUILDER_IMAGE
    PG16_ABI_MIN --> BUILDER_IMAGE
    PG17_ABI_MIN --> BUILDER_IMAGE
    PG18_ABI_MIN --> BUILDER_IMAGE
    
    BUILDER_IMAGE --> BUILD_EXT
    BUILD_EXT --> COPY_EXT
    
    LATEST --> TEST_IMAGE
    COPY_EXT --> INSTALL_EXT
    TEST_IMAGE --> INSTALL_EXT
    INSTALL_EXT --> RUN_TESTS
```

The test runs in Alpine Linux Docker containers to ensure portability and uses the same OpenSSL version for both build and test phases (attempting to use `openssl1.1-compat-dev` first, falling back to `openssl-dev`) [.github/workflows/abi.yaml:77-84]().

Sources: [.github/workflows/abi.yaml:1-138](), [.github/ci_settings.py:14-28]()

## Specialized Testing Workflows

### SQL Security Scanning (pgspot)

The `pgspot.yaml` workflow uses the `pgspot` tool to analyze SQL scripts for security best practices, specifically checking for functions without explicit `search_path` settings.

**Key Exemptions:**

Some functions are intentionally excluded from `search_path` requirements:
- `policy_compression` and `policy_compression_execute`: Require transaction control, which conflicts with `search_path` settings [.github/workflows/pgspot.yaml:33-35]()

Sources: [.github/workflows/pgspot.yaml:1-81]()

### SQLsmith Fuzz Testing

The `sqlsmith.yaml` workflow runs randomized SQL query generation against TimescaleDB to detect crashes and unexpected errors.

```mermaid
graph TB
    subgraph "Setup"
        BUILD_SQLSMITH["Build SQLsmith from<br/>timescale/sqlsmith fork"]
        INIT_DB["Initialize test database<br/>with hypertables + CAGGs"]
    end
    
    subgraph "Fuzzing Loop"
        GENERATE["SQLsmith generates<br/>random SQL queries"]
        EXECUTE["Execute against<br/>TimescaleDB"]
        CHECK_CRASH{"Crash or<br/>assertion?"}
        CONTINUE["Continue to<br/>next iteration"]
    end
    
    LOOPS{"Event type?"}
    SCHEDULE["20 loops<br/>(200k queries)"]
    OTHER["10 loops<br/>(100k queries)"]
    
    BUILD_SQLSMITH --> INIT_DB
    INIT_DB --> LOOPS
    LOOPS -->|schedule| SCHEDULE
    LOOPS -->|other| OTHER
    SCHEDULE --> GENERATE
    OTHER --> GENERATE
    GENERATE --> EXECUTE
    EXECUTE --> CHECK_CRASH
    CHECK_CRASH -->|No| CONTINUE
    CHECK_CRASH -->|Yes| CHECK_CORES["Coredump analysis"]
    CONTINUE --> GENERATE
```

The workflow runs 10,000 queries per loop, with 10 loops for regular runs and 20 loops for scheduled nightly runs [.github/workflows/sqlsmith.yaml:101-107]().

Sources: [.github/workflows/sqlsmith.yaml:1-174]()

### libFuzzer Fuzz Testing

The `libfuzzer.yaml` workflow uses `libFuzzer` to perform fuzz testing on specific TimescaleDB functions. It targets functions that parse or process complex data structures.

**Key Configuration:**

- **Fuzzing Targets**: Defined in `src/fuzzing/fuzz_*.c` files.
- **Build Type**: `Debug` with `ASAN` and `UBSAN` enabled.
- **Corpus Management**: Uses GitHub Actions cache for `bulk_corpus` and `row_by_row_corpus` to store and reuse fuzzing inputs, accelerating subsequent runs.
- **Fuzzing Modes**: Supports `bulk` mode (single large input) and `row_by_row` mode (multiple small inputs).
- **Duration**: Runs for 10 minutes on pull requests and 60 minutes on scheduled runs.

Sources: [.github/workflows/libfuzzer.yaml:1-343]()

### LLM Fuzz Testing

The `llm-fuzzer.yaml` workflow leverages Large Language Models (LLMs) to generate SQL queries for fuzz testing. This approach aims to find bugs by exploring a wider range of syntactically and semantically valid, yet unusual, queries.

**Key Configuration:**

- **LLM Integration**: Uses an external LLM service to generate SQL queries.
- **Query Execution**: Generated queries are executed against a TimescaleDB instance.
- **Error Detection**: Monitors for crashes, errors, and unexpected behavior.
- **Artifacts**: Collects generated queries and PostgreSQL logs for analysis.

Sources: [.github/workflows/llm-fuzzer.yaml:1-159]()

### Package Build and Installation Tests

TimescaleDB provides packages for various Linux distributions and platforms. Dedicated workflows test the installation, upgrade, and downgrade paths for these packages.

#### APT Packages

The `apt-packages.yaml` workflow tests Debian/Ubuntu packages.

**Key Steps:**

1. **Add Repositories**: Configures PostgreSQL PGDG and TimescaleDB Packagecloud APT repositories.
2. **Install TimescaleDB**: Installs `timescaledb-2-postgresql-${PG_VERSION}` and `timescaledb-tools`.
3. **Test Installation**: Creates extension and verifies version.
4. **Test Downgrade**: Downgrades to the `previous_version` specified in `version.config` and verifies.
5. **Install Toolkit**: Installs `timescaledb-toolkit-postgresql-${PG_VERSION}`.

Sources: [.github/workflows/apt-packages.yaml:1-126]()

#### RPM Packages

The `rpm-packages.yaml` workflow tests RHEL/Rocky Linux packages.

**Key Steps:**

1. **Add Repositories**: Configures PostgreSQL PGDG and TimescaleDB Packagecloud RPM repositories.
2. **Install TimescaleDB**: Installs `timescaledb-2-postgresql-${PG_VERSION}`.
3. **Test Installation**: Initializes PostgreSQL, creates extension, and verifies version.
4. **Test Downgrade**: Downgrades to the `previous_version` and verifies (skipped for PG18 as it only has one version).
5. **Install Toolkit**: Installs `timescaledb-toolkit-postgresql-${PG_VERSION}` (skipped for PG17 and Rocky9 due to availability).

Sources: [.github/workflows/rpm-packages.yaml:1-120]()

#### Docker Images

The `docker-images.yaml` workflow builds and tests TimescaleDB Docker images.

**Key Steps:**

1. **Build Images**: Builds Docker images for various PostgreSQL versions and licenses (Apache/TSL).
2. **Test Installation**: Runs a container, creates the extension, and verifies its version.
3. **Test Upgrade**: Tests upgrading the extension within a Docker container.

Sources: [.github/workflows/docker-images.yaml:1-100]()

#### Homebrew Packages

The `homebrew.yaml` workflow tests the Homebrew package for macOS.

**Key Steps:**

1. **Install Homebrew**: Sets up Homebrew on macOS.
2. **Tap TimescaleDB**: Adds the TimescaleDB Homebrew tap.
3. **Install TimescaleDB**: Installs `timescaledb` formula.
4. **Test Installation**: Creates the extension and verifies its version.
5. **Test Upgrade**: Tests upgrading the extension.

Sources: [.github/workflows/homebrew.yaml:1-100]()

### Code Quality Tools

#### Coccinelle

The `coccinelle.yaml` workflow uses Coccinelle, a static analysis tool, to find and fix common C code patterns. It applies semantic patches (spatch files) to enforce coding standards and detect potential issues.

**Key Steps:**

1. **Install Coccinelle**: Installs the Coccinelle tool.
2. **Checkout Source**: Retrieves the TimescaleDB source code.
3. **Run Coccinelle**: Executes `spatch` with various semantic patches defined in the repository.
4. **Check for Diffs**: Fails if Coccinelle suggests any changes, indicating a violation of a coding standard or a detected pattern.

Sources: [.github/workflows/coccinelle.yaml:1-50]()

#### Code Style Checks

The `code_style.yaml` workflow enforces consistent code formatting and style across different languages.

**Key Checks:**

- **CMake**: Uses `cmake-format` to check and format CMake files. [.github/workflows/code_style.yaml:10-23]()
- **Perl**: Uses `perltidy` to format Perl files and checks for trailing whitespace. [.github/workflows/code_style.yaml:25-44]()
- **YAML**: Uses `yamllint` to lint YAML files. [.github/workflows/code_style.yaml:46-57]()
- **Spelling**: Uses `codespell` to check for common spelling errors in various file types, ignoring words listed in `.github/codespell-ignore-words`. [.github/workflows/code_style.yaml:59-71]()
- **C/C++**: Uses `clang-format` to check and format C/C++ files and checks for trailing whitespace. [.github/workflows/code_style.yaml:73-108]()
- **FIXME Annotations**: Ensures no `FIXME` annotations are left in the code, encouraging `TODO` for long-term notes. [.github/workflows/code_style.yaml:109-112]()
- **Python**: Uses `prospector` and `black` to lint and format Python code. [.github/workflows/code_style.yaml:114-138]()
- **Miscellaneous Checks**: Includes checks for license headers, git commit hooks, unreferenced test files, missing `.gitignore` entries, and unnecessary template tests. [.github/workflows/code_style.yaml:140-169]()

Sources: [.github/workflows/code_style.yaml:1-170]()

#### Shellcheck

The `shellcheck.yaml` workflow uses `shellcheck` to lint shell scripts for common errors and bad practices.

Sources: [.github/workflows/shellcheck.yaml:1-30]()

#### Changelog Check

The `changelog-check.yaml` workflow validates the format of changelog entries. It uses `scripts/check_changelog_format.py` to ensure new entries adhere to the expected structure.

Sources: [.github/workflows/changelog-check.yaml:1-30](), [scripts/check_changelog_format.py:1-100]()

### Coverage Integration

Code coverage is collected on specific test runs using `lcov` and reported to Codecov.

**Coverage Workflow:**

1. **Baseline Collection** (`coverage_base` target): Captures zero-coverage state before tests
2. **Test Execution**: Runs test suite with coverage instrumentation
3. **Test Coverage Collection** (`coverage_test` target): Captures post-test coverage
4. **Report Generation** (`coverage` target): Combines baseline and test coverage, generates HTML report with `genhtml`

The workflow uses LLVM's `llvm-cov` for Clang builds and regular `gcov` for GCC builds, automatically selecting the appropriate tool based on the compiler.

[coverage/CMakeLists.txt:94-106]()

Sources: [.github/workflows/linux-build-and-test.yaml:217-233](), [coverage/CMakeLists.txt:1-173]()

## Artifact and Log Management

### Artifact Collection Strategy

```mermaid
graph TB
    subgraph "Always Collected"
        CMAKE_LOGS["CMake Logs:<br/>CMakeCache.txt<br/>CMakeFiles/*.yaml<br/>compile_commands.json"]
        PG_LOGS["PostgreSQL Logs:<br/>postmaster.log<br/>postmaster.json"]
        TAP_LOGS["TAP Test Logs:<br/>build/test/tmp_check/log"]
    end
    
    subgraph "On Failure"
        REGRESSION_DIFFS["Regression Diffs:<br/>regression.diffs<br/>installcheck.log"]
        COREDUMPS["Coredumps + Stack Traces:<br/>coredumps/<br/>stacktrace.log"]
    end
    
    subgraph "On Coverage"
        LCOV_REPORT["LCOV Report:<br/>build/coverage/lcov-report/"]
        COVERAGE_INFO["Coverage Data:<br/>timescaledb-coverage.info"]
    end
    
    subgraph "Upload Destinations"
        GH_ARTIFACTS["GitHub Artifacts<br/>actions/upload-artifact@v7"]
        CODECOV_API["Codecov API<br/>codecov/codecov-action@v5"]
        CI_DB["CI Statistics DB<br/>upload_ci_stats.sh"]
    end
    
    CMAKE_LOGS --> GH_ARTIFACTS
    PG_LOGS --> GH_ARTIFACTS
    TAP_LOGS --> GH_ARTIFACTS
    REGRESSION_DIFFS --> GH_ARTIFACTS
    COREDUMPS --> GH_ARTIFACTS
    LCOV_REPORT --> GH_ARTIFACTS
    
    COVERAGE_INFO --> CODECOV_API
    PG_LOGS --> CI_DB
    REGRESSION_DIFFS --> CI_DB
```

**Coredump Analysis:**

When crashes occur, the system automatically:

1. Detects coredumps via `coredumpctl list` (Linux) or scanning `/cores` (macOS)
2. Generates stack traces with `gdb` or `coredumpctl gdb`
3. Extracts key information:
   - Failed query (`debug_query_string`)
   - Failed assertion (`ExceptionalCondition` frame)
   - Full backtrace with local variables
4. Bundles coredumps with `scripts/bundle_coredumps.sh`

[.github/workflows/linux-build-and-test.yaml:270-292]()

### CI Statistics Upload

The `scripts/upload_ci_stats.sh` script uploads test results to a central database for trend analysis. Environment variables control the upload:

```bash
CI_STATS_DB          # Database connection string
JOB_NAME             # Test job name
GITHUB_EVENT_NAME    # push, pull_request, schedule
GITHUB_REF_NAME      # Branch name
GITHUB_RUN_ID        # Unique run identifier
GITHUB_PR_NUMBER     # PR number (if applicable)
JOB_STATUS           # success, failure, cancelled
```

The upload includes:
- Test execution times
- Pass/fail status per test
- PostgreSQL log analysis (errors, warnings)
- Job metadata

Sources: [.github/workflows/linux-build-and-test.yaml:336-361]()

## Build Caching Strategy

The CI system uses GitHub Actions cache to speed up builds:

### PostgreSQL Build Cache

**Cache Key Format:**
```
{os}-postgresql-{pg_version}-{compiler}-{day_of_month}-{hash(.github/**)}
```

Example: `ubuntu-22.04-postgresql-16.12-gcc-15-a1b2c3d4`

**Cache Strategy:**
- Caches `~/pgbuild` (build directory, not install directory)
- Daily expiration via date component forces periodic rebuilds
- Rebuild triggered by changes to `.github/**` files
- Separate caches for different OS, PG versions, and compilers

[.github/workflows/linux-build-and-test.yaml:130-137]()

### Specialized Caches

- **Libfuzzer Corpus**: Fuzzing inputs cached separately for bulk vs row-by-row modes with unique run-specific suffixes [.github/workflows/libfuzzer.yaml:181-343]()
- **Windows PostgreSQL**: Cached PostgreSQL installation on Windows runners [.github/workflows/windows-build-and-test.yaml:177-183]()

## Path Filtering and Conditional Execution

All major workflows use `dorny/paths-filter@v4` to skip unnecessary builds:

```yaml
# .github/filters.yaml
src:
  - 'CMakeLists.txt'
  - 'cmake/**'
  - 'scripts/**'
  - 'sql/**'
  - 'src/**'
  - 'test/**'
  - 'tsl/**'
  - '.github/**'

sql:
  - 'sql/**'
  - '.github/**'

shell:
  - '**.sh'
  - .github/workflows/shellcheck.yaml
```

The `check_paths` job runs path filtering and outputs `run_ci` boolean. Subsequent jobs check this output and skip if no relevant files changed (except on push events or without `skip-ci` label).

[.github/filters.yaml:1-20]()

**Conditional Execution Example:**

```yaml
if: needs.check_paths.outputs.run_ci == 'true'
```

This pattern appears in:
- `regress` job in `linux-build-and-test.yaml` [.github/workflows/linux-build-and-test.yaml:52]()
- `build` job in `windows-build-and-test.yaml` [.github/workflows/windows-build-and-test.yaml:61]()
- `update_test` job in `update-test.yaml` [.github/workflows/update-test.yaml:27]()
- `pgspot` job in `pgspot.yaml` [.github/workflows/pgspot.yaml:26]()

Sources: [.github/workflows/linux-build-and-test.yaml:37-49](), [.github/filters.yaml:1-20]()

## Test Result Validation

### Internal Error Detection

The CI system specifically checks for PostgreSQL internal errors (`XX000` state code) in JSON-formatted logs:

```bash
jq 'select(
    (.state_code == "XX000" and .error_severity != "LOG")
    or (.message | test("resource was not closed"))
) | [.message, .func_name, .statement] | @tsv'
```

This check ensures no new internal program errors are introduced. The query uses JSON logs (configured via `log_destination=jsonlog`) for structured error analysis.

[.github/workflows/linux-build-and-test.yaml:322-334]()

## Summary of Key CI Components

| Component | File/Entity | Purpose |
|-----------|-------------|---------|
| Matrix Generator | `gh_matrix_builder.py` | Dynamic test configuration |
| Version Config | `ci_settings.py` | PostgreSQL version definitions |
| Path Filter | `filters.yaml` | Skip unnecessary builds |
| Main Regression | `linux-build-and-test.yaml` | Primary test pipeline |
| Windows Tests | `windows-build-and-test.yaml` | Windows/WSL compatibility |
| Linux 32-bit Tests | `linux-32bit-build-and-test.yaml` | 32-bit architecture compatibility |
| Sanitizer Tests | `sanitizer-build-and-test.yaml` | Memory error detection |
| Update Tests | `update-test.yaml` | Version migration validation |
| ABI Tests | `abi.yaml` | PostgreSQL ABI compatibility |
| SQL Security | `pgspot.yaml` | SQL security best practices |
| SQL Fuzzing | `sqlsmith.yaml` | Randomized SQL query generation |
| libFuzzer | `libfuzzer.yaml` | Targeted fuzz testing of C functions |
| LLM Fuzzer | `llm-fuzzer.yaml` | LLM-generated SQL query fuzzing |
| APT Package Tests | `apt-packages.yaml` | Debian/Ubuntu package validation |
| RPM Package Tests | `rpm-packages.yaml` | RHEL/Rocky Linux package validation |
| Docker Image Tests | `docker-images.yaml` | Docker image build and test |
| Homebrew Tests | `homebrew.yaml` | Homebrew package validation |
| Coccinelle | `coccinelle.yaml` | Semantic patching and code analysis |
| Code Style | `code_style.yaml` | Code formatting and style checks |
| Shellcheck | `shellcheck.yaml` | Shell script linting |
| Changelog Check | `changelog-check.yaml` | Changelog format validation |
| Coverage Build | `coverage/CMakeLists.txt` | Code coverage reporting |
| Coredump Handler | `scripts/bundle_coredumps.sh` | Crash analysis |
| Stats Upload | `scripts/upload_ci_stats.sh` | CI metrics collection |

Sources: [.github/workflows/linux-build-and-test.yaml:1-397](), [.github/gh_matrix_builder.py:1-418](), [.github/ci_settings.py:1-32](), [.github/workflows/windows-build-and-test.yaml:1-366](), [.github/workflows/linux-32bit-build-and-test.yaml:1-346](), [.github/workflows/sanitizer-build-and-test.yaml:1-172](), [.github/workflows/update-test.yaml:1-132](), [.github/workflows/abi.yaml:1-141](), [.github/workflows/pgspot.yaml:1-81](), [.github/workflows/sqlsmith.yaml:1-174](), [.github/workflows/libfuzzer.yaml:1-343](), [.github/workflows/llm-fuzzer.yaml:1-159](), [.github/workflows/apt-packages.yaml:1-126](), [.github/workflows/rpm-packages.yaml:1-120](), [.github/workflows/docker-images.yaml:1-100](), [.github/workflows/homebrew.yaml:1-100](), [.github/workflows/coccinelle.yaml:1-50](), [.github/workflows/code_style.yaml:1-170](), [.github/workflows/shellcheck.yaml:1-30](), [.github/workflows/changelog-check.yaml:1-30]()

---

# Page: Glossary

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