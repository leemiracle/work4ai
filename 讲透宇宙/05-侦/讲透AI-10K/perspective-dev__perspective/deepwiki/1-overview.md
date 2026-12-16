<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [PROJECT_CHARTER.md](PROJECT_CHARTER.md)
- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [docs/static/img/openjs_foundation-logo-horizontal-black.png](docs/static/img/openjs_foundation-logo-horizontal-black.png)
- [docs/static/img/openjs_foundation-logo-horizontal-white.png](docs/static/img/openjs_foundation-logo-horizontal-white.png)
- [docs/static/img/openjs_foundation-logo-stacked-black.svg](docs/static/img/openjs_foundation-logo-stacked-black.svg)
- [docs/static/img/openjs_foundation-logo-stacked-white.svg](docs/static/img/openjs_foundation-logo-stacked-white.svg)
- [examples/esbuild-example/package.json](examples/esbuild-example/package.json)
- [examples/python-aiohttp/package.json](examples/python-aiohttp/package.json)
- [examples/python-starlette/package.json](examples/python-starlette/package.json)
- [examples/python-tornado-streaming/package.json](examples/python-tornado-streaming/package.json)
- [examples/python-tornado/package.json](examples/python-tornado/package.json)
- [examples/webpack-example/package.json](examples/webpack-example/package.json)
- [package.json](package.json)
- [rust/perspective-python/build.mjs](rust/perspective-python/build.mjs)
- [rust/perspective-python/requirements.txt](rust/perspective-python/requirements.txt)
- [rust/perspective-viewer/package.json](rust/perspective-viewer/package.json)
- [tools/scripts/workspace.mjs](tools/scripts/workspace.mjs)

</details>



## Purpose and Scope

This document provides a high-level introduction to Perspective: its core purpose, architectural design, and how the major systems fit together. It serves as an entry point for understanding the codebase structure and design philosophy for technical contributors.

Perspective is an interactive analytics and data visualization component for large and streaming datasets. It allows users to build configurable reports, dashboards, and notebooks with a high-performance query engine that can run in-browser via WebAssembly, server-side in Python/Rust, or delegate to external databases.

**Sources:** [README.md:16-20](), [package.json:1-7]()

---

## What is Perspective?

Perspective is a suite of libraries and UI components designed for high-performance data exploration. Its primary features include:

- **Data-Reactive UI**: Packaged as a [Custom Element](https://developer.mozilla.org/en-US/docs/Web/Web_Components/Using_custom_elements) (`<perspective-viewer>`), it provides a drag-and-drop query configuration interface, an editable virtual-scrolling data grid, and a WebGL charting engine with 15+ chart types.
- **Pluggable Data Model**: An API that enables the UI to query external data sources like [DuckDB](https://duckdb.org/), [ClickHouse](https://clickhouse.com/), [PostgreSQL](https://www.postgresql.org/), or [Polars](https://pola.rs/) by translating view configurations into native queries.
- **High-Performance Engine**: A streaming data model written in C++ and compiled for [WebAssembly](https://webassembly.org/) (including a 64-bit `wasm64` build for datasets >4GB), [Python](https://www.python.org/), and [Rust](https://www.rust-lang.org/). It features a columnar expression language based on [ExprTK](https://github.com/ArashPartow/exprtk) and native support for [Apache Arrow](https://arrow.apache.org/).
- **Multi-Environment Support**: Integration for browser-side WASM, server-side Python (Tornado, Starlette, AIOHTTP), and Rust.
- **JupyterLab Integration**: A [JupyterLab](https://jupyter.org/) widget built on [anywidget](https://anywidget.dev/) and a Python client library for interactive data analysis in notebooks.

**Sources:** [README.md:28-59](), [CHANGELOG.md:43-43]()

---

## Core Architecture Layers

Perspective is built as a multi-layered system where a C++ core engine is wrapped in progressively higher-level abstractions.

### System Entity Mapping

The following diagram maps high-level system concepts to their specific code entities and package locations.

**Title: System Entity Mapping**
```mermaid
graph TB
    subgraph "Core Engine (C++)"
        CPP["cpp/perspective/<br/>libpsp.a<br/>Data structures, Aggregations,<br/>ExprTK Expressions"]
    end
    
    subgraph "Abstraction Layer (Rust)"
        RustCore["rust/perspective<br/>Core types"]
        RustClient["rust/perspective-client<br/>Table, View, Client APIs"]
        RustServer["rust/perspective-server<br/>Session management, C++ hosting"]
    end
    
    subgraph "Language Bindings & Distribution"
        JSBind["rust/perspective-js<br/>@perspective-dev/client<br/>WASM/TS Bindings"]
        PyBind["rust/perspective-python<br/>perspective-python<br/>PyO3/Python Bindings"]
    end
    
    subgraph "UI & Plugins (TypeScript/Rust)"
        Viewer["rust/perspective-viewer<br/>@perspective-dev/viewer<br/>Yew UI + Custom Element"]
        Grid["packages/viewer-datagrid<br/>@perspective-dev/viewer-datagrid<br/>regular-table plugin"]
        Charts["packages/viewer-charts<br/>@perspective-dev/viewer-charts<br/>WebGL chart plugins"]
    end
    
    CPP --> RustServer
    RustServer --> RustCore
    RustCore --> RustClient
    RustClient --> JSBind
    RustClient --> PyBind
    JSBind --> Viewer
    Viewer --> Grid
    Viewer --> Charts
```

- **Layer 1 (C++)**: The performance-critical engine at `cpp/perspective/` implements the core data processing, including the `Table` and `View` logic.
- **Layer 2 (Rust)**: Crates in `rust/` provide safe wrappers. `perspective-server` hosts the C++ engine, while `perspective-client` provides the API for interacting with it.
- **Layer 3 (Bindings)**: 
    - **JavaScript**: `rust/perspective-js` uses `wasm-bindgen` to expose the client to the browser as `@perspective-dev/client`.
    - **Python**: `rust/perspective-python` uses PyO3 to create native Python extensions.
- **Layer 4 (UI)**: The `<perspective-viewer>` custom element is implemented in Rust using the Yew framework (`rust/perspective-viewer`) and compiled to WASM. It loads visualization plugins from `packages/`.

**Sources:** [package.json:23-38](), [rust/perspective-viewer/package.json:2-4](), [README.md:36-49]()

---

## Data Flow: Table to Viewer

The fundamental data flow in Perspective follows a pipeline from raw data to a materialized view, then to a visual representation.

**Title: Table to Viewer Data Flow**
```mermaid
graph LR
    Data["Input Data<br/>(Arrow, JSON, CSV)"]
    
    subgraph "Data Engine"
        Table["Table<br/>(perspective.table)<br/>Raw Columnar Store"]
        View["View<br/>(table.view)<br/>Query Result / Pivot"]
    end
    
    subgraph "UI Layer"
        Viewer["&lt;perspective-viewer&gt;<br/>(Custom Element)<br/>State Management"]
        Plugin["Visualization Plugin<br/>(Datagrid / Charts)<br/>Rendering"]
    end
    
    Data --> Table
    Table --> View
    View --> Viewer
    Viewer --> Plugin
    
    Config["ViewConfig<br/>(group_by, split_by,<br/>filter, sort)"] -.-> View
```

- **Table**: The primary data structure. Created via `client.table(data)`. It is a columnar store that supports incremental updates and reactive joins.
- **View**: A "query" or "window" into a Table. Created via `table.view(config)`. It handles aggregations, pivots (group by/split by), and filtering.
- **Viewer**: The `<perspective-viewer>` custom element. It manages the lifecycle of the `Table` and `View`, providing a UI for users to change the `ViewConfig` interactively.
- **Virtual Servers**: A capability allowing the `Viewer` to query external engines like DuckDB, ClickHouse, or Polars without loading the full dataset into Perspective's memory by translating view configurations into native SQL queries.

**Sources:** [README.md:28-55](), [CHANGELOG.md:136-138](), [CHANGELOG.md:162-162]()

---

## Deployment Modes

Perspective's architecture supports multiple deployment strategies:

| Mode | Engine Location | Communication | Use Case |
| :--- | :--- | :--- | :--- |
| **Client-side WASM** | Browser (WebWorker) | PostMessage / WASM | Interactive web apps with < 4GB data (or >4GB with `wasm64`). |
| **Python Server** | Python Process | WebSocket (Tornado/Starlette/AIOHTTP) | Data science, JupyterLab, large datasets. |
| **Rust Server** | Rust Process | WebSocket / gRPC | High-concurrency, low-latency production. |
| **Virtual Server** | External DB (e.g. DuckDB, Polars) | SQL Translation | Querying 100GB+ datasets in-place without ETL. |

**Sources:** [README.md:16-20](), [README.md:45-55](), [package.json:32-35](), [CHANGELOG.md:43-43]()

---

## Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Core Engine** | C++17 | Performance-critical data processing and ExprTK. |
| **Bindings** | Rust | Safe abstraction layer and language FFI. |
| **Web UI** | Yew (Rust) | Reactive UI for the viewer component. |
| **WASM Compiler** | Emscripten | Compiling C++/Rust to WebAssembly (32-bit and 64-bit). |
| **Python FFI** | PyO3 / Maturin | Exposing Rust/C++ to Python. |
| **JS FFI** | wasm-bindgen | Exposing Rust/C++ to JavaScript. |
| **Data Format** | Apache Arrow | Columnar data exchange and streaming. |
| **Toolchain** | LLVM 17 / Binaryen | Compilation and WASM optimization. |

**Sources:** [package.json:16-18](), [README.md:36-43](), [package.json:23-38]()

---

## Repository Structure

Perspective is managed as a `pnpm` monorepo.

- **`cpp/`**: The core C++ engine source.
- **`rust/`**: Rust crates for the client, server, viewer, and language bindings (`perspective-js`, `perspective-python`).
- **`packages/`**: TypeScript/JavaScript packages for plugins (`viewer-datagrid`, `viewer-charts`), React bindings, and JupyterLab integration.
- **`tools/`**: Build scripts (`tools/scripts`), CI configuration, and testing utilities (`tools/test`).
- **`examples/`**: Integration examples for Webpack, React, and various server frameworks (Tornado, Starlette, AIOHTTP).

**Sources:** [package.json:23-38](), [.gitignore:28-31](), [examples/webpack-example/package.json:1-5]()

---

