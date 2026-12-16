<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/esbuild-example/package.json](examples/esbuild-example/package.json)
- [examples/python-aiohttp/package.json](examples/python-aiohttp/package.json)
- [examples/python-starlette/package.json](examples/python-starlette/package.json)
- [examples/python-tornado-streaming/package.json](examples/python-tornado-streaming/package.json)
- [examples/python-tornado/package.json](examples/python-tornado/package.json)
- [examples/rust-axum/Cargo.toml](examples/rust-axum/Cargo.toml)
- [examples/rust-axum/package.json](examples/rust-axum/package.json)
- [examples/webpack-example/package.json](examples/webpack-example/package.json)
- [package.json](package.json)
- [rust/perspective-client/Cargo.toml](rust/perspective-client/Cargo.toml)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs)
- [rust/perspective-js/Cargo.toml](rust/perspective-js/Cargo.toml)
- [rust/perspective-js/package.json](rust/perspective-js/package.json)
- [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts](rust/perspective-js/src/ts/virtual_servers/clickhouse.ts)
- [rust/perspective-js/src/ts/virtual_servers/duckdb.ts](rust/perspective-js/src/ts/virtual_servers/duckdb.ts)
- [rust/perspective-js/test/js/duckdb/setup.js](rust/perspective-js/test/js/duckdb/setup.js)
- [rust/perspective-js/test/js/group_rollup_mode.spec.js](rust/perspective-js/test/js/group_rollup_mode.spec.js)
- [rust/perspective-js/test/js/sort.spec.js](rust/perspective-js/test/js/sort.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_regressions.spec.js](rust/perspective-js/test/js/to_format/to_format_regressions.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_viewport.spec.js](rust/perspective-js/test/js/to_format/to_format_viewport.spec.js)
- [rust/perspective-python/Cargo.toml](rust/perspective-python/Cargo.toml)
- [rust/perspective-python/build.mjs](rust/perspective-python/build.mjs)
- [rust/perspective-python/package.json](rust/perspective-python/package.json)
- [rust/perspective-python/perspective/__init__.py](rust/perspective-python/perspective/__init__.py)
- [rust/perspective-python/perspective/virtual_servers/clickhouse.py](rust/perspective-python/perspective/virtual_servers/clickhouse.py)
- [rust/perspective-python/perspective/virtual_servers/duckdb.py](rust/perspective-python/perspective/virtual_servers/duckdb.py)
- [rust/perspective-python/pyproject.toml](rust/perspective-python/pyproject.toml)
- [rust/perspective-python/requirements.txt](rust/perspective-python/requirements.txt)
- [rust/perspective-server/Cargo.toml](rust/perspective-server/Cargo.toml)
- [rust/perspective-server/cpp/perspective/src/cpp/server.cpp](rust/perspective-server/cpp/perspective/src/cpp/server.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/table.cpp](rust/perspective-server/cpp/perspective/src/cpp/table.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/view.cpp](rust/perspective-server/cpp/perspective/src/cpp/view.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/table.h](rust/perspective-server/cpp/perspective/src/include/perspective/table.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h](rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view.h](rust/perspective-server/cpp/perspective/src/include/perspective/view.h)
- [rust/perspective-viewer/Cargo.toml](rust/perspective-viewer/Cargo.toml)
- [rust/perspective-viewer/package.json](rust/perspective-viewer/package.json)
- [rust/perspective/Cargo.toml](rust/perspective/Cargo.toml)
- [tools/scripts/workspace.mjs](tools/scripts/workspace.mjs)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used throughout the Perspective codebase. It serves as a reference for onboarding engineers to understand the relationships between the C++ engine, Rust middle-layer, and various language bindings.

## Core Concepts

### Table
The fundamental data container in Perspective. A `Table` holds the raw data in a columnar format and supports incremental updates (streaming). In the C++ engine, it manages the underlying memory and schema.
*   **Code Pointer:** `Table` implementation in Rust client [rust/perspective-client/src/rust/lib.rs:58](); C++ implementation [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:23](); Python interface [rust/perspective-python/perspective/__init__.py:18]().

### View
A query or "snapshot" of a `Table`. A `View` represents a specific transformation of the data, including aggregations, filters, sorts, and pivots. Unlike a `Table`, a `View` is reactive; it updates as the underlying `Table` changes.
*   **Code Pointer:** `View` implementations are managed via the `perspective-server` and exposed to clients [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:1](); C++ context creation [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-221]().

### Perspective Engine (Core)
The high-performance C++ engine that performs data processing, pivot calculations, and aggregations. It is compiled into WebAssembly for the browser and linked as a native library for Python and Rust.
*   **Code Pointer:** The C++ source is integrated into the `perspective-server` crate [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:1](); C++ Table definition [rust/perspective-server/cpp/perspective/src/include/perspective/table.h:1]().

## Architectural Components

### Virtual Server
An abstraction layer that allows Perspective to query external databases (like DuckDB, ClickHouse, or Polars) as if they were internal Perspective tables. It translates Perspective `ViewConfig` objects into the native query language of the target database (e.g., SQL).
*   **Code Pointer:** Implementations exist for DuckDB [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:1](), ClickHouse [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:1](), and Python Polars [rust/perspective-python/perspective/__init__.py:26](). The generic SQL model is implemented in Rust [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:1]().

### perspective-viewer
A Custom Element (`<perspective-viewer>`) that provides a UI for configuring views. It is implemented in Rust using the Yew framework and compiled to WebAssembly.
*   **Code Pointer:** [rust/perspective-viewer/src/rust/lib.rs:32](), [rust/perspective-viewer/package.json:2-4](). It utilizes the Yew framework [rust/perspective-viewer/Cargo.toml:118]().

### perspective-client
The communication layer used by both the UI and language bindings to talk to a Perspective `Server`. It uses Protocol Buffers (Protobuf) for serialized communication.
*   **Code Pointer:** [rust/perspective-client/Cargo.toml:14-18](), [rust/perspective-client/src/rust/lib.rs:58]().

### perspective-server
The host for `Table` and `View` objects. It manages the lifecycle of data and dispatches queries to the underlying C++ engine.
*   **Code Pointer:** [rust/perspective-server/Cargo.toml:1]().

## System Mapping: Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific implementations within the Rust and C++ crates.

**Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Data Container"]
        B["Query/Snapshot"]
        C["UI Component"]
        D["Remote Connection"]
    end

    subgraph "Code Entity Space"
        A --- E["Table (perspective_client::table::Table)"]
        B --- F["View (perspective_server::cpp::View)"]
        C --- G["perspective-viewer (Custom Element)"]
        D --- H["Client (perspective_client::client::Client)"]
    end

    E --> I["C++ Core Engine (perspective::Table)"]
    F --> I
    G --> H
    H -- "Protobuf (perspective.proto)" --> F
```
Sources: [rust/perspective-client/src/rust/lib.rs:58](), [rust/perspective-viewer/package.json:2-4](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:23-25]().

## Technical Terms & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Aggregate** | A function applied to a column when grouping (e.g., "sum", "mean", "last"). | [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:140]() |
| **Group By** | Pivoting data by one or more columns to create a tree structure (Row Pivot). | [rust/perspective-js/test/js/group_rollup_mode.spec.js:1]() |
| **Split By** | Pivoting data by one or more columns to create sub-columns (Column Pivot). | [CHANGELOG.md:93]() |
| **ExprTK** | The C++ expression library used for calculated columns in Perspective. | [rust/perspective-viewer/Cargo.toml:82-83]() |
| **WASM Bindgen** | The tool used to generate JavaScript bindings for the Rust/WASM components. | [rust/perspective-viewer/Cargo.toml:109-115]() |
| **PyO3** | The library used to create native Python extensions from Rust code. | [rust/perspective-python/Cargo.toml:72-76]() |
| **Talc** | An optional high-performance memory allocator used in WASM for better metrics. | [rust/perspective-client/Cargo.toml:86](), [rust/perspective-viewer/Cargo.toml:38]() |
| **Anywidget** | The framework used to integrate Perspective into JupyterLab and VS Code. | [package.json:30](), [rust/perspective-python/perspective/widget/static/perspective-anywidget.js:34]() |

## Data Flow: Client-Server Communication

Perspective uses a request-response model over a transport (like WebSockets or in-memory postMessage) using Protocol Buffers.

**Request/Response Flow**
```mermaid
sequenceDiagram
    participant JS as "@perspective-dev/client"
    participant RS_Client as "perspective-client (Rust)"
    participant RS_Server as "perspective-server (Rust)"
    participant CPP as "ProtoServer (C++)"

    JS->>RS_Client: table.view(config)
    RS_Client->>RS_Client: Serialize via prost (perspective.proto)
    RS_Client->>RS_Server: Send Request
    RS_Server->>RS_Server: Deserialize via prost
    RS_Server->>CPP: make_context<t_ctx0/1/2>
    CPP-->>RS_Server: std::shared_ptr<View>
    RS_Server-->>RS_Client: View Created (Success)
    RS_Client-->>JS: View Instance
```
Sources: [rust/perspective-client/Cargo.toml:90-93](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-221]().

## Monorepo Package Catalog

The project is organized as a pnpm workspace containing multiple languages and frameworks.

| Package | Path | Purpose |
| :--- | :--- | :--- |
| `@perspective-dev/client` | `rust/perspective-js` | JS/WASM client for browser/Node. |
| `@perspective-dev/viewer` | `rust/perspective-viewer` | The main UI Custom Element. |
| `perspective-python` | `rust/perspective-python` | Python bindings via PyO3/Maturin. |
| `@perspective-dev/jupyterlab` | `packages/jupyterlab` | JupyterLab extension for Perspective. |
| `perspective-server` | `rust/perspective-server` | Rust server-side engine host. |

Sources: [package.json:23-38](), [rust/perspective-viewer/package.json:2-3](), [rust/perspective-python/Cargo.toml:14-15]().