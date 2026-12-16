<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 5 Core C++ Engine · fetched 2026-11-19 -->

# Core C++ Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/group_rollup_mode.spec.js](rust/perspective-js/test/js/group_rollup_mode.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-js/test/js/sort.spec.js](rust/perspective-js/test/js/sort.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_regressions.spec.js](rust/perspective-js/test/js/to_format/to_format_regressions.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_viewport.spec.js](rust/perspective-js/test/js/to_format/to_format_viewport.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-server/cpp/perspective/src/cpp/server.cpp](rust/perspective-server/cpp/perspective/src/cpp/server.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/table.cpp](rust/perspective-server/cpp/perspective/src/cpp/table.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/view.cpp](rust/perspective-server/cpp/perspective/src/cpp/view.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/table.h](rust/perspective-server/cpp/perspective/src/include/perspective/table.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h](rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view.h](rust/perspective-server/cpp/perspective/src/include/perspective/view.h)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)

</details>



## Purpose and Scope

This document describes Perspective's core C++ query engine, which provides high-performance, memory-efficient data processing for all Perspective implementations. The engine implements the fundamental data structures, aggregation algorithms, and query execution logic that power both client-side (WASM) and server-side deployments across JavaScript, Python, and Rust environments.

The C++ engine is designed as a columnar data store that supports real-time, incremental updates and multi-dimensional pivoting.

For details on specific subsystems, see the following child pages:
- [Build System and CMake](#5.1) — Explain the CMake build configuration, compilation options, and build targets.
- [Dependencies and Toolchain](#5.2) — Document external dependencies (Arrow, Boost, re2, exprtk) and required toolchain versions.
- [Data Processing Engine](#5.3) — Describe the core data structures, query processing, and memory management.
- [Aggregation System](#5.4) — Detail the aggregation engine, supported operations, and implementation details.

## Architecture Overview

The C++ engine sits at the foundation of Perspective's multi-language architecture. It provides the computational core that all higher-level abstractions depend upon.

### System Component Mapping

The following diagram maps high-level system concepts to their specific C++ class implementations and file locations.

**Engine Entity Map**
```mermaid
graph TB
    subgraph "Public API Layer"
        TABLE_CLASS["Table<br/>(Table Management)"]
        VIEW_CLASS["View<br/>(Query Result)"]
    end
    
    subgraph "Execution Engine"
        POOL["t_pool<br/>(Update Orchestration)"]
        GNODE["t_gnode<br/>(Graph Node/State Management)"]
        GSTATE["t_gstate<br/>(Global State/PKey Mapping)"]
        STREE["t_stree<br/>(Sparse Aggregation Tree)"]
        EXPR_TABLES["t_expression_tables<br/>(Computed Columns Storage)"]
    end

    subgraph "Context Specializations"
        CTXUNIT["t_ctxunit<br/>(Unit Context)"]
        CTX0["t_ctx0<br/>(Flat/Zero-sided)"]
        CTX1["t_ctx1<br/>(1-sided Pivot)"]
        CTX2["t_ctx2<br/>(2-sided Pivot)"]
    end
    
    TABLE_CLASS -->|Manages| GNODE
    GNODE -->|Manages| GSTATE
    GNODE -->|Registers| POOL
    VIEW_CLASS -->|Wraps| CTXUNIT
    VIEW_CLASS -->|Wraps| CTX0
    VIEW_CLASS -->|Wraps| CTX1
    VIEW_CLASS -->|Wraps| CTX2
    CTXUNIT -->|Uses| EXPR_TABLES
    CTX0 -->|Uses| EXPR_TABLES
    CTX1 -->|Uses| STREE
    CTX1 -->|Uses| EXPR_TABLES
    CTX2 -->|Uses| STREE
    CTX2 -->|Uses| EXPR_TABLES
```
Sources: [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-220](), [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:78-83](), [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:46-57]()

## Core Components

### Table (`Table`)
The `Table` class (defined in [rust/perspective-server/cpp/perspective/src/include/perspective/table.h]()) manages data storage, schema definition, and update operations. It uses a columnar memory layout optimized for SIMD operations and cache locality. Each `Table` instance is associated with a `t_gnode` which handles its internal state and processing.
Sources: [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:38-60]()

### View (`View`)
The `View` class (defined in [rust/perspective-server/cpp/perspective/src/include/perspective/view.h]()) represents a materialized query result. It maintains a live connection to its parent `Table` and recomputes results incrementally as new data arrives. A `View` wraps a specific context object (`t_ctx0`, `t_ctx1`, `t_ctx2`, or `t_ctxunit`) based on its configuration.
Sources: [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:46-57]()

### Context Objects (`t_ctxunit`, `t_ctx0`, `t_ctx1`, `t_ctx2`)
Context objects implement different query execution strategies based on the number of pivot dimensions. They are responsible for managing aggregations, sorting, and filtering for a specific view.

| Context | Pivoting | Description |
|---------|----------|-------------|
| `t_ctxunit` | None | A basic context for raw data, primarily used for internal operations. |
| `t_ctx0` | None | Flat table queries with filtering and sorting, no row or column pivots. |
| `t_ctx1` | Row-only | Group by operations with aggregation, supporting one-sided pivoting. |
| `t_ctx2` | Row + Column | Full pivot tables with dual aggregation, supporting two-sided pivoting. |

Sources: [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-220]()

### GNode (`t_gnode`) and GState (`t_gstate`)
The `t_gnode` class is central to managing the internal state of a `Table`. It handles updates, calculates the transition state between `update()` calls, and manages/notifies contexts. The `t_gnode` uses a `t_gstate` object to manage the canonical state of the dataset, including primary key mappings and the master `t_data_table`.
Sources: [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:78-83](), [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:113-119]()

### Sparse Tree (`t_stree`)
The `t_stree` class is a core data structure for efficiently computing hierarchical aggregations for pivot operations. This structure stores only non-null aggregation nodes and supports incremental updates, avoiding full table scans when new data is appended.
Sources: [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:22]()

## Data Types and Schema

The engine supports fundamental column types: `integer`, `float`, `string`, `boolean`, `date`, and `datetime`. Schema information is validated at both the table and view level. The `t_schema` class represents the schema of a `t_data_table`.
Sources: [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:121-135]()

## Aggregate Operations

Perspective provides a robust set of aggregation functions that operate on columnar data.

### Aggregate Class Structure
The C++ server implementation handles aggregate specifications via `t_aggspec`.

```mermaid
graph LR
    subgraph "Natural Language"
        S_AGG["'sum'"]
        M_AGG["'weighted mean'"]
    end

    subgraph "Code Entity: t_aggspec"
        SPEC["t_aggspec"]
        NAME["m_name"]
        COLUMNS["m_columns"]
    end

    S_AGG -.->|Maps to| SPEC
    M_AGG -.->|Maps to| SPEC
```

Sources: [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:60](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:140]()

## Query Processing Pipeline

The query pipeline transforms raw table data into a materialized view through several stages:
1. **Filter Application**: Rows are excluded based on predicates defined in `view_config`.
2. **Sort Application**: Data is ordered based on one or more columns using `sortspec`.
3. **Pivoting**: Data is grouped into a hierarchical structure based on row and column pivots.
4. **Aggregation**: Aggregate functions are applied to each group.

Sources: [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:79-80](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:108-110](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:139-143]()

## Integration and Performance

### Memory Efficiency
Perspective leverages Apache Arrow for its internal columnar representation, allowing for zero-copy data sharing between the C++ engine and other environments like JavaScript (via WASM) or Python.
Sources: [rust/perspective-js/src/rust/typed_array.rs:88-101]()

### WebAssembly and Server Integration
The C++ engine is compiled to WebAssembly for browser use and linked as a static library for native server use. The `ProtoServer` handles incoming protobuf-encoded requests and dispatches them to the underlying C++ components.
Sources: [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:69-70](), [rust/perspective-server/build.rs:139-155]()

---

