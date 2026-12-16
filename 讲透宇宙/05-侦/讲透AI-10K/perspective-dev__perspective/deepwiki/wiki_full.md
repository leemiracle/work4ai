# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.gitignore](.gitignore)
- [.vscode/settings.default.json](.vscode/settings.default.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/esbuild-example/package.json](examples/esbuild-example/package.json)
- [examples/python-aiohttp/package.json](examples/python-aiohttp/package.json)
- [examples/python-starlette/package.json](examples/python-starlette/package.json)
- [examples/python-tornado-streaming/package.json](examples/python-tornado-streaming/package.json)
- [examples/python-tornado/package.json](examples/python-tornado/package.json)
- [examples/webpack-example/package.json](examples/webpack-example/package.json)
- [package.json](package.json)
- [rust/perspective-python/build.mjs](rust/perspective-python/build.mjs)
- [rust/perspective-python/requirements.txt](rust/perspective-python/requirements.txt)
- [rust/perspective-viewer/README.md](rust/perspective-viewer/README.md)
- [rust/perspective-viewer/package.json](rust/perspective-viewer/package.json)
- [tools/scripts/workspace.mjs](tools/scripts/workspace.mjs)

</details>



This guide covers installing Perspective, building it from source, and running your first examples. It focuses on the technical setup required to interact with the monorepo and the core library components.

## Scope

This page provides practical instructions for:
- Installing pre-built Perspective packages for JavaScript, Python, or Rust.
- Configuring the development environment and toolchains.
- Building Perspective from source using the unified build system.
- Running the included example applications to verify the installation.
- Basic usage patterns for the `Table` and `View` entities.

---

## Installation from Published Packages

Perspective is published as a set of language-specific libraries. Choose the installation method appropriate for your target environment.

### JavaScript/TypeScript (Browser or Node.js)

Install the core client and viewer packages via `npm`:

```bash
npm install @perspective-dev/client @perspective-dev/viewer
```

For visualization plugins:

```bash
npm install @perspective-dev/viewer-datagrid @perspective-dev/viewer-charts
```

Sources: [examples/webpack-example/package.json:13-16](), [rust/perspective-viewer/package.json:62-63]()

### Python

Install via `pip`:

```bash
pip install perspective-python
```

This includes the native C++ engine bound via Rust/PyO3 and support for JupyterLab widgets via `anywidget`.

Sources: [README.md:13](), [CHANGELOG.md:46]()

### Rust

Add the following crates to your `Cargo.toml`:

```toml
[dependencies]
perspective = "5.3.0"
```

Sources: [README.md:14](), [README.md:82]()

---

## System Requirements and Toolchain

Perspective requires a specific toolchain to compile its C++ core and generate WebAssembly/Python bindings.

### Required Tools

| Tool | Version / Requirement | Role |
|:---|:---|:---|
| **Node.js** | `>=16 <24` | JS build orchestration and package management |
| **pnpm** | Workspace manager | Enforced via `only-allow pnpm` |
| **LLVM** | `17.0.6` | C++ Compilation (Clang/Clangd) |
| **Emscripten** | `4.0.9` | WebAssembly compilation for the browser |
| **Binaryen** | `version_132` | WebAssembly optimization |
| **Pyodide** | `0.29.4` | Python in the browser support |

Sources: [package.json:20-21](), [package.json:16-19](), [package.json:61]()

### Environment Configuration

The repository includes a `.vscode/settings.default.json` which is automatically copied to `settings.json` during post-installation to provide a standard build environment.

```mermaid
graph TD
    subgraph "Build Environment Configuration"
        PostInstall["postinstall:vscode script"]
        VSDefault[".vscode/settings.default.json"]
        VSActive[".vscode/settings.json"]
        TSConfig["tsconfig.json"]
    end

    PostInstall --> VSDefault
    VSDefault -- "copy-if-missing" --> VSActive
    VSActive -- "references" --> TSConfig
```

Sources: [package.json:66](), [.gitignore:3-6]()

---

## Building from Source

### Automated Setup

Perspective uses a monorepo structure managed by `pnpm`. To build the entire project from a fresh clone:

```bash
git clone https://github.com/perspective-dev/perspective
cd perspective
pnpm install
pnpm run setup
```

The `pnpm install` command executes `postinstall` scripts to fetch toolchain binaries (`emsdk`, `binaryen`, `playwright`). The `pnpm run setup` command orchestrates the initial build of all workspace packages.

Sources: [package.json:62-66](), [package.json:74](), [package.json:23-38]()

### Build Process Flow

The build process bridges the C++ core with high-level language runtimes. The following diagram maps the build entities to their code locations.

```mermaid
graph TD
    subgraph "C++ Engine"
        CPP_Core["cpp/perspective/"]
    end

    subgraph "Rust Bindings Layer"
        ClientCrate["rust/perspective-client/"]
        ServerCrate["rust/perspective-server/"]
        PythonCrate["rust/perspective-python/"]
        JSCrate["rust/perspective-js/"]
    end

    subgraph "JS/TS UI Layer"
        ViewerCrate["rust/perspective-viewer/"]
        DatagridPkg["packages/viewer-datagrid/"]
        ChartsPkg["packages/viewer-charts/"]
    end

    subgraph "Build Orchestration"
        BuildMJS["tools/scripts/build.mjs"]
    end

    CPP_Core --> ClientCrate
    ClientCrate --> ServerCrate
    ClientCrate --> PythonCrate
    ClientCrate --> JSCrate
    JSCrate --> ViewerCrate
    ViewerCrate --> DatagridPkg
    ViewerCrate --> ChartsPkg
    BuildMJS -- "runs" --> ClientCrate
```

Sources: [package.json:70-72](), [package.json:23-38](), [rust/perspective-viewer/package.json:62]()

---

## Running Examples

The `examples/` directory contains various integration patterns, from simple bundler setups to complex Python servers.

### Basic Webpack Integration

The Webpack example shows how to import and use the `@perspective-dev/viewer` custom element.

```javascript
// From examples/webpack-example/src/index.js
import perspective from "@perspective-dev/client";
import "@perspective-dev/viewer";
import "@perspective-dev/viewer-datagrid";
import "@perspective-dev/viewer-charts";

const worker = await perspective.worker();
const table = await worker.table(data);
const viewer = document.querySelector("perspective-viewer");
await viewer.load(table);
```

Sources: [examples/webpack-example/package.json:12-17]()

### Python Server Examples

Perspective supports various Python web frameworks for streaming data to a browser client.

| Example | Framework | Script |
|:---|:---|:---|
| `python-tornado` | Tornado | `server.py` |
| `python-starlette` | Starlette | `server.py` |
| `python-aiohttp` | Aiohttp | `server.py` |

Sources: [examples/python-tornado/package.json:7](), [examples/python-starlette/package.json:7](), [examples/python-aiohttp/package.json:7]()

---

## Basic Usage Patterns

### Data Flow: Table to Viewer

The following diagram bridges the Natural Language concepts of "Data" and "Visualization" to the specific Code Entities used in Perspective.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawData["Raw Data (Arrow/JSON/CSV)"]
        Query["Query (Aggs/Filters/Groups)"]
        Display["Visual Display"]
    end

    subgraph "Code Entity Space"
        TableClass["perspective.table() [Table]"]
        ViewClass["table.view() [View]"]
        ViewerElement["<perspective-viewer> [Custom Element]"]
    end

    RawData -- "load/update" --> TableClass
    Query -- "ViewConfig" --> ViewClass
    TableClass -- "load()" --> ViewerElement
    ViewClass -- "internal state" --> ViewerElement
    ViewerElement -- "render" --> Display
```

Sources: [README.md:16-20](), [README.md:40-43]()

### Configuration Persistence

The `<perspective-viewer>` state can be serialized and restored using `save()` and `restore()`. This includes plugin selection, aggregations, and expressions.

```javascript
// Restore a specific view state
await viewer.restore({
    plugin: "Datagrid",
    group_by: ["Category"],
    aggregates: { "Sales": "sum" },
    expressions: ["\"Sales\" * 1.1"]
});
```

Sources: [README.md:30-34](), [CHANGELOG.md:132]()

---

## Common Development Commands

| Command | Action |
|:---|:---|
| `pnpm run build` | Compiles all packages using `tools/scripts/build.mjs`. |
| `pnpm run test` | Executes the full test suite via `tools/scripts/test.mjs`. |
| `pnpm run clean` | Removes build artifacts via `tools/scripts/clean.mjs`. |
| `pnpm run lint` | Runs linting checks across the monorepo. |
| `pnpm run bench` | Runs performance benchmarks via `tools/scripts/bench.mjs`. |

Sources: [package.json:71](), [package.json:73](), [package.json:77](), [package.json:81](), [package.json:85]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/md/explanation/architecture/client_server.md](docs/md/explanation/architecture/client_server.md)
- [docs/md/explanation/architecture/server_only.md](docs/md/explanation/architecture/server_only.md)
- [docs/package.json](docs/package.json)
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

This page provides an overview of Perspective's system architecture, explaining the design principles, core component relationships, and how the major subsystems interact. For details on specific aspects of the architecture:

- For information about the multi-language compilation strategy, see [Multi-Language Design](#3.1)
- For deployment configurations and runtime modes, see [Deployment Modes](#3.2)
- For the data processing pipeline and component interactions, see [Component Architecture](#3.3)
- For the monorepo structure and package organization, see [Monorepo Organization](#4)

## Design Philosophy

Perspective is architected around three core principles:

1.  **Single C++ Core, Multiple Runtimes**: A high-performance C++ data engine compiled to multiple targets (WebAssembly, native Python extensions, native Rust libraries) ensures identical behavior and performance across all language bindings. [README.md:18-21](), [README.md:36-41]()
2.  **Layered Abstraction**: Rust provides type-safe wrappers over the C++ core, with language-specific bindings (JavaScript, Python) built on top. This creates a clear separation between the performance-critical engine and the user-facing APIs. [package.json:32-35]()
3.  **Client-Server Flexibility**: The architecture supports both client-side (in-browser WASM) and server-side (Python/Rust) data processing, with automatic synchronization when operating in distributed mode. [README.md:45-50]()

Sources: [README.md:16-50](), [package.json:32-35]()

## High-Level System Structure

The following diagram maps the high-level system components to their respective code entities in the monorepo.

```mermaid
graph TB
    subgraph "Core Engine Layer"
        CPP["cpp/perspective/<br/>C++ Data Engine<br/>Apache Arrow, ExprTK"]
    end
    
    subgraph "Rust Abstraction Layer"
        PClient["rust/perspective-client<br/>Table/View/Client API<br/>Protobuf serialization"]
        PServer["rust/perspective-server<br/>Session management<br/>C++ FFI bridge"]
    end
    
    subgraph "Language Bindings"
        PJS["rust/perspective-js<br/>WASM module<br/>@perspective-dev/client"]
        PPython["rust/perspective-python<br/>PyO3 bindings<br/>perspective-python package"]
        PRust["rust/perspective<br/>Native Rust API"]
    end
    
    subgraph "UI Components"
        PViewer["rust/perspective-viewer<br/>Yew-based Web Component<br/>&lt;perspective-viewer&gt;"]
        Plugins["packages/viewer-charts<br/>packages/viewer-datagrid"]
        Workspace["rust/perspective-viewer/src/rust/components/workspace<br/>Integrated Workspace UI"]
    end
    
    CPP --> PServer
    CPP --> PClient
    
    PServer --> PPython
    PServer --> PRust
    
    PClient --> PJS
    PClient --> PPython
    PClient --> PRust
    PClient --> PViewer
    
    PViewer --> Plugins
    PViewer --> Workspace
```

**Perspective High-Level Architecture**: The C++ engine is wrapped by Rust abstractions, which provide the foundation for language bindings and UI components. Note that as of v5.0.0, the Workspace functionality is integrated directly into the `perspective-viewer` Rust crate. [CHANGELOG.md:39-39]()

Sources: [package.json:23-38](), [rust/perspective-viewer/package.json:1-4](), [CHANGELOG.md:39-39]()

## Core Component Layers

The system is organized into distinct layers, each with specific responsibilities:

```mermaid
graph LR
    subgraph "Data Model Layer"
        Table["Table<br/>(perspective-server)"]
        View["View<br/>(perspective-client)"]
        Schema["Schema metadata"]
    end
    
    subgraph "Communication Layer"
        Client["Client<br/>(perspective-client)"]
        Server["Server<br/>(perspective-server)"]
        WebSocketServer["WebSocketServer<br/>(@perspective-dev/client)"]
    end
    
    subgraph "Configuration Layer"
        ViewConfig["ViewConfig<br/>group_by, aggregates<br/>filter, sort"]
        ViewerConfig["ViewerConfig<br/>plugin, theme<br/>columns_config"]
        SessionMetadata["SessionMetadata<br/>schema, column types"]
    end
    
    subgraph "Presentation Layer"
        Renderer["Renderer<br/>(perspective-viewer)"]
        Plugin["Plugin interface"]
        Session["Session<br/>(perspective-viewer)"]
    end
    
    Server --> Table
    Table --> View
    Client --> Table
    Client --> View
    
    ViewConfig --> View
    View --> SessionMetadata
    
    WebSocketServer --> Client
    WebSocketServer --> Server
    
    Session --> View
    Session --> ViewerConfig
    ViewerConfig --> Renderer
    Renderer --> Plugin
```

**Component Layer Diagram**: Each layer has distinct responsibilities with clear interfaces between them.

Sources: [rust/perspective-viewer/package.json:61-65](), [README.md:45-50](), [package.json:41-48]()

## Data Processing Pipeline

Perspective implements a three-stage pipeline for data processing and visualization:

| Stage | Component | Responsibility | Implementation |
|:------|:----------|:---------------|:---------------|
| **Storage** | `Table` | Raw data storage, schema management, indexing | `perspective-server` (Rust wrapping C++) |
| **Transformation** | `View` | Filtering, grouping, aggregation, sorting | `perspective-client` (Rust wrapping C++) |
| **Rendering** | `Renderer`/`Plugin` | Visual output, interaction, updates | `perspective-viewer` (Yew + TypeScript) |

The pipeline follows this data flow:

```mermaid
graph LR
    Input["Data Input<br/>Arrow, CSV, JSON<br/>Pandas, Polars"]
    
    Table["Table.update()<br/>Schema validation<br/>Index maintenance"]
    
    View["View<br/>Apply ViewConfig<br/>group_by, aggregate"]
    
    OnUpdate["on_update callback<br/>View.on_update()"]
    
    Render["Renderer.draw()<br/>Plugin.draw()<br/>DOM update"]
    
    Input -->|"client.table(data)"| Table
    Table -->|"table.view(config)"| View
    View -->|"Async notification"| OnUpdate
    OnUpdate --> Render
    
    Table -.->|"table.update()"| Table
```

**Data Processing Flow**: Data flows from input through the table, is transformed by views, and triggers rendering updates. Perspective also supports "Virtual Servers" which delegate this pipeline to external engines like DuckDB or Polars. [README.md:51-55]()

Sources: [README.md:36-55](), [rust/perspective-viewer/package.json:2-4]()

## Compilation Targets

The C++ core is compiled to different targets for different runtime environments using specific toolchains defined in the root configuration. [package.json:16-18]()

| Target | Toolchain | Output | Package | Entry Point |
|:-------|:----------|:-------|:--------|:------------|
| **WebAssembly** | Emscripten 4.0.9 | `perspective.wasm` | `@perspective-dev/client` | Browser/Node.js |
| **Python Native** | PyO3 + CMake | Native Extension | `perspective-python` | CPython 3.9+ |
| **Rust Native** | CXX bridge + CMake | Static/Dynamic Lib | `perspective` | Native Rust applications |

Sources: [package.json:16-18](), [README.md:36-41](), [rust/perspective-viewer/package.json:24-25]()

## Directory Structure

The monorepo is organized to separate concerns across `rust/`, `packages/`, and `cpp/`:

```
perspective/
├── cpp/perspective/          # C++ core engine
├── rust/
│   ├── perspective-client/   # Core client API (Rust)
│   ├── perspective-server/   # Server and session management (Rust)
│   ├── perspective-js/       # JavaScript/WASM bindings
│   ├── perspective-python/   # Python bindings (PyO3)
│   ├── perspective-viewer/   # Web component (Yew)
│   └── perspective/          # Native Rust API
├── packages/
│   ├── viewer-datagrid/      # Datagrid plugin (TypeScript)
│   ├── viewer-charts/        # Charts plugin (TypeScript)
│   ├── react/                # React components
│   ├── jupyterlab/           # JupyterLab extension
│   └── anywidget/            # VS Code/Jupyter integration
├── examples/                 # Example applications
└── tools/                    # Build scripts and tooling
```

Sources: [package.json:23-38](), [CHANGELOG.md:46-46]()

## Key Abstractions

The architecture defines several key abstractions that appear consistently across all language bindings:

| Abstraction | Purpose | Code Entity |
|:------------|:--------|:------------|
| `Client` | Connection manager, table factory | `perspective-client` |
| `Server` | Table hosting, session management | `perspective-server` |
| `Table` | Data storage, schema, updates | `Table` class |
| `View` | Query, aggregation, filtering | `View` class |
| `Viewer` | UI component for visualization | `<perspective-viewer>` |
| `Virtual Server` | External engine proxy (DuckDB, etc) | `perspective.virtual_servers` |

Sources: [README.md:65-83](), [rust/perspective-viewer/package.json:2-4](), [CHANGELOG.md:162-162]()

---

# Page: Multi-Language Design

# Multi-Language Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [examples/rust-axum/Cargo.toml](examples/rust-axum/Cargo.toml)
- [examples/rust-axum/package.json](examples/rust-axum/package.json)
- [rust/perspective-client/Cargo.toml](rust/perspective-client/Cargo.toml)
- [rust/perspective-client/perspective.proto](rust/perspective-client/perspective.proto)
- [rust/perspective-client/src/rust/client.rs](rust/perspective-client/src/rust/client.rs)
- [rust/perspective-client/src/rust/lib.rs](rust/perspective-client/src/rust/lib.rs)
- [rust/perspective-client/src/rust/table.rs](rust/perspective-client/src/rust/table.rs)
- [rust/perspective-client/src/rust/utils/mod.rs](rust/perspective-client/src/rust/utils/mod.rs)
- [rust/perspective-client/src/rust/view.rs](rust/perspective-client/src/rust/view.rs)
- [rust/perspective-js/Cargo.toml](rust/perspective-js/Cargo.toml)
- [rust/perspective-js/package.json](rust/perspective-js/package.json)
- [rust/perspective-js/src/rust/client.rs](rust/perspective-js/src/rust/client.rs)
- [rust/perspective-js/src/rust/lib.rs](rust/perspective-js/src/rust/lib.rs)
- [rust/perspective-js/src/rust/table.rs](rust/perspective-js/src/rust/table.rs)
- [rust/perspective-js/src/rust/utils/errors.rs](rust/perspective-js/src/rust/utils/errors.rs)
- [rust/perspective-js/src/rust/view.rs](rust/perspective-js/src/rust/view.rs)
- [rust/perspective-js/src/ts/perspective.node.ts](rust/perspective-js/src/ts/perspective.node.ts)
- [rust/perspective-python/Cargo.toml](rust/perspective-python/Cargo.toml)
- [rust/perspective-python/package.json](rust/perspective-python/package.json)
- [rust/perspective-python/perspective/__init__.py](rust/perspective-python/perspective/__init__.py)
- [rust/perspective-python/pyproject.toml](rust/perspective-python/pyproject.toml)
- [rust/perspective-python/src/client/client_async.rs](rust/perspective-python/src/client/client_async.rs)
- [rust/perspective-python/src/client/client_sync.rs](rust/perspective-python/src/client/client_sync.rs)
- [rust/perspective-server/Cargo.toml](rust/perspective-server/Cargo.toml)
- [rust/perspective-viewer/Cargo.toml](rust/perspective-viewer/Cargo.toml)
- [rust/perspective/Cargo.toml](rust/perspective/Cargo.toml)

</details>



## Purpose and Scope

This document describes how Perspective's C++ data engine is compiled and exposed to multiple programming language ecosystems through a Rust-based compilation layer. It covers the architecture of language bindings, the shared serialization protocol, and the build toolchains that produce WASM, Python, and native Rust artifacts from a single C++ codebase.

Perspective is designed as a high-performance engine that can be deployed in a variety of environments, from a browser-based WebAssembly module to a native Python server or a Rust-based microservice.

## Architecture Overview

Perspective employs a polyglot architecture where a high-performance C++ engine is wrapped by Rust crates that provide Foreign Function Interface (FFI) bindings, compilation targets, and language-specific APIs. The C++ core is compiled via CMake to multiple targets, and Rust acts as the compilation hub that connects these targets to JavaScript (via WebAssembly), Python (via PyO3), and native Rust applications.

### System Component Mapping

The following diagram bridges the natural language concepts of the multi-language system to the specific code entities and crates that implement them.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        CoreEngine["C++ Data Engine"]
        FFILayer["FFI Bridge Layer"]
        JSBinding["JavaScript/WASM Binding"]
        PyBinding["Python Binding"]
        ClientAPI["Unified Client API"]
    end

    subgraph "Code Entity Space"
        CPP_CORE["cpp/perspective/<br/>(C++ Implementation)"]
        PSP_SERVER["perspective-server<br/>(rust/perspective-server)"]
        PSP_JS["perspective-js<br/>(rust/perspective-js)"]
        PSP_PYTHON["perspective-python<br/>(rust/perspective-python)"]
        PSP_CLIENT["perspective-client<br/>(rust/perspective-client)"]
    end

    CoreEngine --- CPP_CORE
    FFILayer --- PSP_SERVER
    JSBinding --- PSP_JS
    PyBinding --- PSP_PYTHON
    ClientAPI --- PSP_CLIENT

    PSP_SERVER -->|"links"| CPP_CORE
    PSP_JS -->|"depends on"| PSP_CLIENT
    PSP_PYTHON -->|"depends on"| PSP_SERVER
    PSP_PYTHON -->|"depends on"| PSP_CLIENT
    PSP_JS -->|"depends on"| PSP_SERVER
```

**Sources:** [rust/perspective-server/Cargo.toml:13-32](), [rust/perspective-js/Cargo.toml:66-67](), [rust/perspective-python/Cargo.toml:60-61](), [rust/perspective-client/Cargo.toml:13-31]()

## Rust Compilation Hub

The Rust workspace is organized as a hub-and-spoke model where `perspective-client` provides shared abstractions and `perspective-server` provides the bridge to the C++ engine.

### Crate Dependency Structure

| Crate Name | Role | Primary Dependencies |
|:---|:---|:---|
| `perspective-client` | Defines the wire protocol, Protobuf messages, and shared API traits. | `prost`, `arrow-array`, `serde` |
| `perspective-server` | Hosts the C++ engine, manages FFI, and implements the server-side logic. | `perspective-client`, `cmake`, `link-cplusplus` |
| `perspective-js` | Compiles to WebAssembly to provide the JavaScript engine and client. | `perspective-client`, `wasm-bindgen`, `js-sys` |
| `perspective-python` | Provides PyO3-based bindings for the Python ecosystem. | `perspective-client`, `perspective-server`, `pyo3` |
| `perspective-viewer` | A Yew-based UI component compiled to WASM. | `perspective-client`, `perspective-js`, `yew` |

**Sources:** [rust/perspective-client/Cargo.toml:68-96](), [rust/perspective-server/Cargo.toml:42-67](), [rust/perspective-js/Cargo.toml:66-82](), [rust/perspective-python/Cargo.toml:60-78](), [rust/perspective-viewer/Cargo.toml:50-51]()

### perspective-client: Shared Abstractions

The `perspective-client` crate is the foundation of the multi-language design. It contains the Protocol Buffer definitions (`perspective.proto`) and the generated Rust code that ensures all languages speak the same "language" when configuring views or sending updates.

- **Serialization**: Uses `prost` for high-performance Protobuf handling [rust/perspective-client/Cargo.toml:90-94]().
- **System Metadata**: Defines `SystemInfo`, which provides runtime metrics like `heap_size` and `used_size` across different backends [rust/perspective-client/src/rust/client.rs:41-69]().
- **Client Trait**: Defines the `ClientHandler` trait, allowing different transport implementations (In-process, WebSocket, etc.) [rust/perspective-client/src/rust/client.rs:181-186]().

**Sources:** [rust/perspective-client/src/rust/client.rs:25-36](), [rust/perspective-client/Cargo.toml:30]()

### perspective-server: The C++ Bridge

The `perspective-server` crate is responsible for compiling and linking the C++ engine. It uses a `build.rs` script that invokes `cmake` to build the core library [rust/perspective-server/Cargo.toml:23-42]().

- **FFI Linking**: Uses `link-cplusplus` to ensure the C++ standard library is correctly linked into the final Rust binary [rust/perspective-server/Cargo.toml:55]().
- **Feature Flags**: Supports `external-cpp` for development against a local C++ tree and `disable-cpp` for environments where the engine isn't needed [rust/perspective-server/Cargo.toml:36-39]().

**Sources:** [rust/perspective-server/Cargo.toml:13-32](), [rust/perspective-server/src/lib.rs:23]()

## JavaScript/WASM Compilation Path

Perspective's JavaScript bindings are unique because they support both a "Client" mode (connecting to a remote server) and an "Engine" mode (running the full C++ engine in the browser via WebAssembly).

### Build Workflow

The `perspective-js` package is compiled using the `wasm32-unknown-emscripten` target for the engine and `wasm32-unknown-unknown` for the client logic.

```mermaid
sequenceDiagram
    participant TS as TypeScript/JS
    participant WB as wasm-bindgen
    participant RUST as perspective-js (Rust)
    participant CPP as perspective-server (C++)

    TS->>WB: Call table()
    WB->>RUST: Dispatch to Client::table
    RUST->>CPP: FFI call to C++ Table::new
    CPP-->>RUST: Pointer to t_table
    RUST-->>WB: Wrap in Rust Table struct
    WB-->>TS: Return JS Table Object
```

- **WASM Exports**: Uses `wasm-bindgen` to expose Rust structs and functions to JavaScript [rust/perspective-js/Cargo.toml:96-98]().
- **Browser APIs**: Leverages `web-sys` for console logging, performance marking, and window management [rust/perspective-js/Cargo.toml:100-110]().
- **Allocators**: Supports `talc-allocator` and `trace-allocator` for monitoring WASM heap usage [rust/perspective-js/Cargo.toml:49-56]().

**Sources:** [rust/perspective-js/src/ts/perspective.node.ts:1-10](), [rust/perspective-js/src/rust/lib.rs:30-31]()

## Python Compilation Path

The Python bindings (`perspective-python`) use PyO3 to create a native Python extension module. This allows Perspective to run with near-native performance while providing a familiar Pythonic API.

### PyO3 Integration

The integration bridges Rust's async ecosystem with Python's `asyncio` using `pyo3-async-runtimes` [rust/perspective-python/Cargo.toml:82-88]().

- **Synchronous API**: For REPL and script usage, `perspective-python` provides a synchronous `Client` that blocks on the underlying Rust futures [rust/perspective-python/src/client/client_sync.rs:85-86]().
- **Asynchronous API**: Perspective provides `AsyncClient` and `AsyncServer` for integration with web frameworks like FastAPI, Starlette, or Tornado [rust/perspective-python/perspective/__init__.py:22-23]().
- **Data Support**: Implements specialized logic for converting Python types (Pandas, Polars, NumPy) into Perspective-compatible formats [rust/perspective-python/perspective/__init__.py:151-167]().

### Python-to-Rust Type Mapping

| Python Type | Perspective Type | Conversion Mechanism |
|:---|:---|:---|
| `pandas.DataFrame` | Arrow | `pyarrow` serialization |
| `dict` (row-oriented) | JSON | `pythonize` [rust/perspective-python/Cargo.toml:77]() |
| `str` (CSV) | CSV | Internal C++ Parser |
| `bytes` | Arrow | Direct memory pass-through |

**Sources:** [rust/perspective-python/src/client/client_sync.rs:30-41](), [rust/perspective-python/perspective/__init__.py:112-121]()

## Serialization and Data Flow

Perspective uses a dual-protocol approach for data and control.

### Control Plane: Protobuf

All configuration changes (pivots, filters, sorts) are serialized using Protocol Buffers. This ensures that a JavaScript client can control a Python server without versioning mismatches in the configuration schema.

- **Schema**: Defined in `perspective.proto` [rust/perspective-client/Cargo.toml:30]().
- **Codegen**: Rust types are generated via `prost-build` during the build phase [rust/perspective-client/Cargo.toml:62]().

### Data Plane: Apache Arrow

For high-volume data transfer, Perspective uses Apache Arrow. This allows for zero-copy (or near zero-copy) data transfer between the C++ engine and the language bindings.

- **Arrow Support**: Integrated via the `arrow-array` and `arrow-ipc` crates [rust/perspective-client/Cargo.toml:68-69]().
- **Implementation**: The `to_arrow()` method in all languages extracts data directly from the C++ engine's memory into an Arrow IPC stream [rust/perspective-python/perspective/__init__.py:45]().

**Sources:** [rust/perspective-client/src/rust/client.rs:25-31](), [rust/perspective-python/src/client/client_sync.rs:169-175]()

## Build System Orchestration

Perspective uses a complex build orchestration to handle multiple toolchains (LLVM, Emscripten, Rust, Python).

1.  **CMake**: Compiles the C++ core engine [rust/perspective-server/Cargo.toml:42]().
2.  **Cargo**: Compiles the Rust crates and manages dependencies [rust/perspective-viewer/Cargo.toml:13-17]().
3.  **Maturin**: Specific to Python, it coordinates the Rust build and packages it into a wheel [rust/perspective-python/pyproject.toml:14-15]().
4.  **pnpm/node**: Orchestrates the final JavaScript bundling and WASM generation [rust/perspective-js/package.json:62-66]().

**Sources:** [rust/perspective-server/Cargo.toml:42-44](), [rust/perspective-python/Cargo.toml:54-58](), [rust/perspective-js/Cargo.toml:58-60]()

---

# Page: Deployment Modes

# Deployment Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/explanation/architecture/client_server.md](docs/md/explanation/architecture/client_server.md)
- [docs/md/explanation/architecture/server_only.md](docs/md/explanation/architecture/server_only.md)
- [docs/md/how_to/javascript/importing.md](docs/md/how_to/javascript/importing.md)
- [docs/md/how_to/python/multithreading.md](docs/md/how_to/python/multithreading.md)
- [examples/python-tornado-streaming/server.py](examples/python-tornado-streaming/server.py)
- [rust/perspective-js/src/ts/perspective.browser.ts](rust/perspective-js/src/ts/perspective.browser.ts)
- [rust/perspective-js/src/ts/perspective.cdn.ts](rust/perspective-js/src/ts/perspective.cdn.ts)
- [rust/perspective-js/src/ts/wasm/engine.ts](rust/perspective-js/src/ts/wasm/engine.ts)
- [rust/perspective-js/src/ts/wasm/features.ts](rust/perspective-js/src/ts/wasm/features.ts)
- [rust/perspective-js/test/js/wasm64.spec.js](rust/perspective-js/test/js/wasm64.spec.js)
- [rust/perspective-python/src/client/mod.rs](rust/perspective-python/src/client/mod.rs)
- [rust/perspective-python/src/server/server_async.rs](rust/perspective-python/src/server/server_async.rs)
- [rust/perspective-python/src/server/server_sync.rs](rust/perspective-python/src/server/server_sync.rs)
- [rust/perspective-server/build.mjs](rust/perspective-server/build.mjs)
- [rust/perspective-server/src/server.rs](rust/perspective-server/src/server.rs)

</details>



## Purpose and Scope

This document describes the different deployment architectures available in Perspective and how to choose between them. Perspective supports multiple deployment modes to accommodate different use cases, from fully client-side visualizations to distributed server-client architectures. Each mode has different performance characteristics, data size limitations, and implementation requirements.

For information about the overall system architecture and component relationships, see [Architecture](). For details on the multi-language design that enables these deployment modes, see [Multi-Language Design]().

---

## Overview of Deployment Options

Perspective's architecture allows the data engine to run in different locations depending on your requirements:

| Deployment Mode | Engine Location | Data Location | Use Case |
|----------------|-----------------|---------------|----------------------------------------------------|
| Client-Side WASM | Browser | Browser | Small-medium datasets, privacy-sensitive data, offline applications |
| Server-Side Python | Python Process | Server | Large datasets, server-side aggregation, streaming data |
| Server-Side Rust | Rust Process | Server | Maximum performance, minimal memory footprint |
| Server-Side Node.js | Node.js Process | Server | JavaScript ecosystem integration |
| JupyterLab | Python Kernel + Browser | Kernel or Browser | Interactive data science, notebooks |
| Virtual Server | External Engine | External DB (DuckDB/ClickHouse) | Querying massive external data without loading into Perspective |

Sources: [docs/md/explanation/architecture/client_server.md:5-20](), [docs/md/explanation/architecture/server_only.md:5-22](), [docs/md/how_to/javascript/importing.md:175-189]()

---

## Architecture Diagram: Deployment Modes

```mermaid
graph TB
    subgraph "Client-Side Deployment"
        Browser1["Browser"]
        WASM["perspective.wasm<br/>@perspective-dev/client"]
        LocalTable["Table (in-memory)"]
        Viewer1["&lt;perspective-viewer&gt;"]
        
        Browser1 --> WASM
        WASM --> LocalTable
        LocalTable --> Viewer1
    end
    
    subgraph "Python Server Deployment"
        Browser2["Browser"]
        PyServer["Python Server<br/>perspective.Server"]
        PyHandlers["PerspectiveTornadoHandler<br/>PerspectiveStarletteHandler<br/>PerspectiveAIOHTTPHandler"]
        PyTable["Hosted Table<br/>client.table(data, name='...')"]
        PyEngine["perspective-server<br/>(Rust + C++ Core)"]
        
        Browser2 -.->|"WebSocket<br/>Apache Arrow"| PyHandlers
        PyHandlers --> PyServer
        PyServer --> PyTable
        PyTable --> PyEngine
    end
    
    subgraph "Virtual Server (DuckDB/ClickHouse)"
        BrowserV["Browser"]
        VClient["perspective.Client"]
        VServer["VirtualServer (Rust)"]
        Handler["DuckDBHandler<br/>ClickHouseHandler"]
        SQLModel["GenericSQLVirtualServerModel"]
        ExtDB["External Database Engine"]
        
        BrowserV --> VClient
        VClient --> VServer
        VServer --> Handler
        Handler --> SQLModel
        SQLModel --> ExtDB
    end
    
    subgraph "Rust Server Deployment"
        Browser3["Browser"]
        RustServer["Axum Server<br/>perspective::server::Server"]
        RustWS["WebSocket Handler"]
        RustTable["Hosted Table"]
        RustEngine["perspective-server crate"]
        
        Browser3 -.->|"WebSocket<br/>Apache Arrow"| RustWS
        RustWS --> RustServer
        RustServer --> RustTable
        RustTable --> RustEngine
    end
```

Sources: [docs/md/explanation/architecture/client_server.md:1-20](), [docs/md/explanation/architecture/server_only.md:1-25](), [rust/perspective-js/src/ts/perspective.browser.ts:23-33]()

---

## Client-Side (WebAssembly) Mode

### Description

In client-side mode, the entire Perspective engine runs as WebAssembly in the browser. Perspective provides both 32-bit and 64-bit (Memory64) binaries. The wasm64 engine raises the heap ceiling from 4GB to 16GB, which is automatically selected if the host browser supports it [rust/perspective-js/src/ts/perspective.browser.ts:48-56]().

### Key Components

- **`perspective-server.wasm`**: The core engine binary.
- **`PerspectiveServer`**: A TypeScript class that wraps the Emscripten-compiled module and manages sessions [rust/perspective-js/src/ts/wasm/engine.ts:88-103]().
- **`PerspectiveSession`**: Manages the state of a single client-to-server connection within the WASM environment [rust/perspective-js/src/ts/wasm/engine.ts:144-152]().
- **`AsyncLock`**: A server-wide FIFO async mutex used to ensure thread-safe access to the WASM heap [rust/perspective-js/src/ts/wasm/engine.ts:28-39]().

### Data Flow

```mermaid
sequenceDiagram
    participant App as "JS Application"
    participant PS as "PerspectiveServer (JS)"
    participant EM as "Emscripten Module"
    participant Core as "C++ Engine"
    
    App->>PS: init_server(wasm)
    PS->>EM: _psp_new_server()
    App->>PS: make_session()
    PS->>EM: _psp_new_session()
    App->>PS: handle_request(buffer)
    PS->>PS: lock.run()
    PS->>EM: _psp_handle_request()
    EM->>Core: Process Table/View
    Core-->>EM: Response
    EM-->>PS: decode_api_responses()
    PS-->>App: callback(data)
```

Sources: [rust/perspective-js/src/ts/perspective.browser.ts:89-116](), [rust/perspective-js/src/ts/wasm/engine.ts:88-142](), [rust/perspective-js/src/ts/wasm/engine.ts:154-185]()

---

## Python Server Mode

### Description

Python server mode hosts `Table` instances in a Python process. The server uses `perspective.Server` (a Rust-backed class) to manage data and sessions [rust/perspective-python/src/server/server_sync.rs:39-42](). It supports both synchronous and asynchronous execution models [rust/perspective-python/src/client/mod.rs:13-14]().

### Key Components

- **`perspective.Server`**: Manages isolation of tables and flushing of updates via `poll()` [rust/perspective-python/src/server/server_sync.rs:118-125]().
- **`PerspectiveTornadoHandler`**: Integrates Perspective with the Tornado web framework [examples/python-tornado-streaming/server.py:20]().
- **`on_poll_request`**: A callback optimization that allows batching updates before flushing them to the engine [rust/perspective-python/src/server/server_sync.rs:30-36]().

### Implementation Details

A typical Python server setup involves creating a `Server` instance and hosting a table via a local client:

```python
perspective_server = perspective.Server(
    on_poll_request=partial(on_poll_request, lock, executor),
)
client = perspective_server.new_local_client()
table = client.table(schema, name="my_table")
```
[examples/python-tornado-streaming/server.py:125-127](), [examples/python-tornado-streaming/server.py:66-80]()

Sources: [rust/perspective-python/src/server/server_sync.rs:39-68](), [docs/md/how_to/python/multithreading.md:20-42](), [examples/python-tornado-streaming/server.py:105-119]()

---

## Virtual Server Mode

### Description

Virtual Servers allow Perspective to query external data sources without loading them into memory. The `VirtualServer` class in the browser [rust/perspective-js/src/ts/perspective.browser.ts:23-27]() and Rust [rust/perspective-server/src/server.rs:53-57]() bridges Perspective's Protobuf protocol to external engines.

### Key Components

- **`GenericSQLVirtualServerModel`**: A model for translating Perspective queries into SQL [rust/perspective-js/src/ts/perspective.browser.ts:23-27]().
- **`VirtualServerHandler`**: A TypeScript/Rust interface for implementing custom backends [rust/perspective-js/src/ts/perspective.browser.ts:70-74]().

Sources: [rust/perspective-js/src/ts/perspective.browser.ts:23-33](), [docs/md/explanation/architecture/server_only.md:21-33]()

---

## Rust Server Mode

### Description

The Rust server is the high-performance backbone of Perspective. It uses the `perspective-server` crate to manage sessions and the C++ engine FFI [rust/perspective-server/src/server.rs:53-57]().

### Implementation Details

The Rust `Server` uses an `Arc<ffi::Server>` to interact with the C++ core and maintains a map of session callbacks [rust/perspective-server/src/server.rs:53-57](). It provides `new_session` to create stateful client connections [rust/perspective-server/src/server.rs:126-135]().

Sources: [rust/perspective-server/src/server.rs:49-85](), [rust/perspective-server/src/server.rs:138-140](), [rust/perspective-server/build.mjs:65-85]()

---

## Deployment Mode Comparison

| Mode | Data Size | Serialization | Engine |
|------|-----------|---------------|--------|
| Client WASM | < 4GB (wasm32) / < 16GB (wasm64) | Direct Memory | C++ via Emscripten |
| Python Server | Unlimited (RAM dependent) | Apache Arrow | C++ via Rust FFI |
| Rust Server | Unlimited (RAM dependent) | Apache Arrow | C++ via Rust FFI |
| Virtual Server | Database Limit | SQL / Arrow | External (DuckDB/ClickHouse) |

Sources: [docs/md/how_to/javascript/importing.md:39-48](), [docs/md/explanation/architecture/client_server.md:8-14](), [rust/perspective-js/src/ts/wasm/engine.ts:154-172]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/perspective.proto](rust/perspective-client/perspective.proto)
- [rust/perspective-client/src/rust/client.rs](rust/perspective-client/src/rust/client.rs)
- [rust/perspective-client/src/rust/table.rs](rust/perspective-client/src/rust/table.rs)
- [rust/perspective-client/src/rust/utils/mod.rs](rust/perspective-client/src/rust/utils/mod.rs)
- [rust/perspective-client/src/rust/view.rs](rust/perspective-client/src/rust/view.rs)
- [rust/perspective-js/src/rust/client.rs](rust/perspective-js/src/rust/client.rs)
- [rust/perspective-js/src/ts/perspective.node.ts](rust/perspective-js/src/ts/perspective.node.ts)
- [rust/perspective-js/test/js/group_rollup_mode.spec.js](rust/perspective-js/test/js/group_rollup_mode.spec.js)
- [rust/perspective-js/test/js/sort.spec.js](rust/perspective-js/test/js/sort.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_regressions.spec.js](rust/perspective-js/test/js/to_format/to_format_regressions.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_viewport.spec.js](rust/perspective-js/test/js/to_format/to_format_viewport.spec.js)
- [rust/perspective-python/src/client/client_async.rs](rust/perspective-python/src/client/client_async.rs)
- [rust/perspective-python/src/client/client_sync.rs](rust/perspective-python/src/client/client_sync.rs)
- [rust/perspective-server/cpp/perspective/src/cpp/server.cpp](rust/perspective-server/cpp/perspective/src/cpp/server.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/table.cpp](rust/perspective-server/cpp/perspective/src/cpp/table.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/view.cpp](rust/perspective-server/cpp/perspective/src/cpp/view.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/table.h](rust/perspective-server/cpp/perspective/src/include/perspective/table.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h](rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view.h](rust/perspective-server/cpp/perspective/src/include/perspective/view.h)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)

</details>



## Purpose and Scope

This page documents the core component architecture of Perspective, focusing on the data flow from `Table` → `View` → `Viewer` and the relationships between the main components that manage application state, configuration, and rendering.

For information about the multi-language compilation architecture, see page 3.1 (Multi-Language Design). For information about how components are deployed and communicate at runtime, see page 3.2 (Deployment Modes). For information about the monorepo package structure, see page 4 (Monorepo Organization).

## Component Overview

Perspective's architecture is organized around a data transformation pipeline: raw data in a `Table` is transformed into a `View` (filtered, aggregated, and sorted), which is then rendered by a `Viewer` component using pluggable visualization engines.

```mermaid
graph TB
    subgraph "Data Layer"
        Table["perspective_client::Table<br/>Raw data storage<br/>Schema definition"]
        View["perspective_client::View<br/>Query result<br/>Filtered/aggregated projection"]
    end
    
    subgraph "State Management"
        Session["Session<br/>rust/perspective-viewer/src/rust/session.rs<br/>Table/View lifecycle<br/>ViewConfig state"]
        ViewSubscription["ViewSubscription<br/>rust/perspective-viewer/src/rust/session/view_subscription.rs<br/>on_update() callbacks<br/>ViewStats tracking"]
    end
    
    subgraph "UI Components"
        PerspectiveViewerElement["PerspectiveViewerElement<br/>rust/perspective-viewer/src/rust/custom_elements/viewer.rs<br/>&lt;perspective-viewer&gt; custom element"]
        PerspectiveViewer["PerspectiveViewer<br/>rust/perspective-viewer/src/rust/components/viewer.rs<br/>Yew root component"]
        Renderer["Renderer<br/>rust/perspective-viewer/src/rust/renderer.rs<br/>Plugin activation<br/>Draw coordination"]
        Plugin["JsPerspectiveViewerPlugin<br/>Datagrid / D3FC / etc<br/>Visualization implementation"]
    end
    
    subgraph "Configuration"
        ViewConfig["ViewConfig<br/>perspective_client::config<br/>group_by, split_by, filter, sort, aggregates, expressions"]
        ViewerConfig["ViewerConfig<br/>Plugin selection<br/>settings, theme, title"]
    end
    
    Table -->|"view(ViewConfig)"| View
    View --> ViewSubscription
    ViewSubscription --> Session
    Session --> PerspectiveViewerElement
    PerspectiveViewerElement --> PerspectiveViewer
    PerspectiveViewer --> Renderer
    Renderer --> Plugin
    ViewConfig -.->|"configures"| View
    ViewerConfig -.->|"configures"| PerspectiveViewer
    Session -->|"manages"| Table
    Session -->|"owns"| ViewConfig
```

**Sources:** [rust/perspective-viewer/src/rust/session.rs:52-132](), [rust/perspective-viewer/src/rust/renderer.rs:79-111](), [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-170](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:1-38]()

## The Table → View → Viewer Pipeline

Perspective uses a decoupled client-server model even when running entirely in the browser. The `Table` and `View` are virtual handles that communicate with the core engine (C++ or Rust) via a `Client`.

**Data Flow: Table → View → Viewer → Plugin**

```mermaid
sequenceDiagram
    participant User
    participant PerspectiveViewerElement
    participant Session
    participant Client
    participant Table
    participant View
    participant Renderer
    participant Plugin
    
    User->>PerspectiveViewerElement: load(JsClientLoad)
    PerspectiveViewerElement->>Session: begin_pending_load()
    Session->>Client: get_table(name)
    Client-->>Session: Table
    
    User->>PerspectiveViewerElement: restore(JsRestoreOptions)
    PerspectiveViewerElement->>Session: set_view_config(ViewConfigUpdate)
    Session->>Table: view(ViewConfig)
    Table->>View: Create View
    View-->>Session: View reference
    
    Session->>Renderer: draw_view(RenderContext)
    Renderer->>Plugin: draw(view, limits)
    Plugin->>View: to_arrow(window)
    View-->>Plugin: Arrow data
    Plugin->>Plugin: render visualization
```

**Key Data Structures:**

| Component | Type | Purpose | File Reference |
|-----------|------|---------|----------------|
| `Table` | `perspective_client::Table` | Raw data storage with schema | [rust/perspective-client/src/rust/table.rs:1-50]() |
| `View` | `perspective_client::View` | Query result with group_by/filter/sort applied | [rust/perspective-client/src/rust/view.rs:1-50]() |
| `ViewConfig` | `perspective_client::config::ViewConfig` | Configuration for View creation | [rust/perspective-client/src/rust/client.rs:26-26]() |
| `Session` | `Session` | Manages Table/View lifecycle and state | [rust/perspective-viewer/src/rust/session.rs:187-188]() |
| `Renderer` | `Renderer` | Manages plugin activation and drawing | [rust/perspective-viewer/src/rust/renderer.rs:115-117]() |

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-170](), [rust/perspective-viewer/src/rust/session.rs:138-185](), [rust/perspective-viewer/src/rust/renderer.rs:79-86](), [rust/perspective-client/src/rust/client.rs:180-186]()

## Session: State Management and Lifecycle

The `Session` struct is the central state manager for the viewer, coordinating the `Table`, `View`, `ViewConfig`, and `ViewSubscription`. It maintains a `SessionHandle` which contains `PubSub` events for state changes.

**Session Internal Structure**

```mermaid
graph TB
    subgraph "Session (Rc<SessionHandle>)"
        SessionHandle["SessionHandle<br/>rust/perspective-viewer/src/rust/session.rs:53-132"]
        SessionData["SessionData<br/>rust/perspective-viewer/src/rust/session.rs:146-185"]
        
        subgraph "State Fields"
            client["client: Option&lt;Client&gt;"]
            table["table: Option&lt;Table&gt;"]
            config["config: ViewConfig"]
            view_sub["view_sub: Option&lt;ViewSubscription&gt;"]
            load_generation["load_generation: Cell&lt;u32&gt;"]
        end
        
        subgraph "PubSub Events"
            table_updated["table_updated: PubSub&lt;()&gt;"]
            table_loaded["table_loaded: PubSub&lt;()&gt;"]
            view_created["view_created: PubSub&lt;()&gt;"]
            run_state_changed["run_state_changed: PubSub&lt;u32&gt;"]
        end
    end
    
    SessionHandle --> SessionData
    SessionData --> client
    SessionData --> table
    SessionData --> config
    SessionData --> view_sub
    SessionHandle --> table_updated
    SessionHandle --> table_loaded
    SessionHandle --> view_created
    SessionHandle --> run_state_changed
```

**Key Session Lifecycle Mechanisms:**
- **Load Generation Tracking**: The `load_generation` counter [rust/perspective-viewer/src/rust/session.rs:126-131]() ensures that stale asynchronous loads (e.g., from rapid React prop updates) do not clobber newer loads.
- **Config Reconcile**: The `commit_reconciled` signal [rust/perspective-viewer/src/rust/session.rs:65-72]() fires whenever a `ViewConfig` commit is applied, regardless of whether a new `View` was actually constructed or reused.
- **Column Stats**: The session maintains a `column_stats` cache [rust/perspective-viewer/src/rust/session.rs:100-105]() for numeric columns to allow plugins to calculate gradients without repeated engine round-trips.

**Sources:** [rust/perspective-viewer/src/rust/session.rs:53-185]()

## Renderer: Plugin Management and Drawing

The `Renderer` manages the active plugin and coordinates drawing. It uses a `DebounceMutex` [rust/perspective-viewer/src/rust/renderer.rs:101-101]() to ensure that draw calls are coalesced and do not overlap.

**Renderer Component Structure**

```mermaid
graph TB
    subgraph "Renderer (Rc<RendererData>)"
        RendererData["RendererData<br/>rust/perspective-viewer/src/rust/renderer.rs:99-159"]
        
        subgraph "Plugin State"
            plugin_store["plugin_store: PluginStore"]
            active_context["active_context: RefCell&lt;Option&lt;Rc&lt;RenderContext&gt;&gt;&gt;"]
            has_drawn["has_drawn: Cell&lt;bool&gt;"]
        end
        
        subgraph "Geometry Management"
            geometry_slot["geometry_slot: DebounceSlot"]
            geometry_cmd["geometry_cmd: Cell&lt;Option&lt;GeometryCmd&gt;&gt;"]
        end
    end
    
    RendererData --> plugin_store
    RendererData --> active_context
    RendererData --> geometry_slot
```

**RenderContext Invariant:**
The `RenderContext` [rust/perspective-viewer/src/rust/renderer.rs:79-86]() contains all information a plugin might need during a render (View, Table, Client, Config, Theme). This context is pinned during a render run using a `ContextPin` [rust/perspective-viewer/src/rust/renderer.rs:90-96]() to ensure that the plugin ABI sees a consistent snapshot of the system state (Invariant I5).

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:79-159]()

## PerspectiveViewer: Yew Component Tree

The `PerspectiveViewer` component is the root of the Yew UI tree. It consumes state from the `Session`, `Renderer`, and `Presentation` handles and renders the layout.

**Component Hierarchy**

```mermaid
graph TB
    PerspectiveViewer["PerspectiveViewer<br/>rust/perspective-viewer/src/rust/components/viewer.rs"]
    
    subgraph "Layout Components"
        StatusBar["StatusBar<br/>rust/perspective-viewer/src/rust/components/status_bar.rs"]
        PluginSelector["PluginSelector<br/>rust/perspective-viewer/src/rust/components/plugin_selector.rs"]
    end
    
    subgraph "Status & Feedback"
        StatusIndicator["StatusIndicator<br/>rust/perspective-viewer/src/rust/components/status_indicator.rs"]
        StatusBarRowsCounter["StatusBarRowsCounter<br/>rust/perspective-viewer/src/rust/components/status_bar_counter.rs"]
    end
    
    PerspectiveViewer --> StatusBar
    PerspectiveViewer --> PluginSelector
    StatusBar --> StatusIndicator
    StatusBar --> StatusBarRowsCounter
```

**State Snapshots:**
UI components receive data via "Props" structs like `SessionProps` [rust/perspective-viewer/src/rust/session.rs:36-36]() and `RendererProps` [rust/perspective-viewer/src/rust/renderer.rs:45-45](). These props contain stable `Rc` pointers to the underlying state, ensuring that Yew's `PartialEq` checks only trigger re-renders when the data actually changes.

**Sources:** [rust/perspective-viewer/src/rust/components/status_bar.rs:36-77](), [rust/perspective-viewer/src/rust/components/viewer.rs:34-34](), [rust/perspective-viewer/src/rust/session.rs:107-115]()

---

# Page: Monorepo Organization

# Monorepo Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/package.json](docs/package.json)
- [examples/esbuild-example/package.json](examples/esbuild-example/package.json)
- [examples/python-aiohttp/package.json](examples/python-aiohttp/package.json)
- [examples/python-starlette/package.json](examples/python-starlette/package.json)
- [examples/python-tornado-streaming/package.json](examples/python-tornado-streaming/package.json)
- [examples/python-tornado/package.json](examples/python-tornado/package.json)
- [examples/webpack-example/package.json](examples/webpack-example/package.json)
- [package.json](package.json)
- [packages/viewer-datagrid/src/ts/event_handlers/focus.ts](packages/viewer-datagrid/src/ts/event_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts](packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/column_header.ts](packages/viewer-datagrid/src/ts/style_handlers/column_header.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/focus.ts](packages/viewer-datagrid/src/ts/style_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/group_header.ts](packages/viewer-datagrid/src/ts/style_handlers/group_header.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [rust/perspective-viewer/package.json](rust/perspective-viewer/package.json)

</details>



## Purpose and Scope

This document describes the monorepo structure of the Perspective repository, including workspace configuration, package management strategy, and organizational principles. It covers the high-level layout of the codebase and how different packages relate to each other through the pnpm workspace system.

Perspective is a multi-language project bridging C++, Rust, JavaScript, and Python. The monorepo structure allows for atomic changes across these boundaries, ensuring that a change in the C++ engine or Rust core is reflected immediately in the JavaScript bindings and UI components.

For details about specific packages and their purposes, see [Package Catalog](#4.2). For information about build scripts and orchestration, see [Build Scripts and Orchestration](#4.3). For developer workflow and commands, see [Development Workflow](#4.4).

---

## Monorepo Structure

Perspective is organized as a **pnpm workspace monorepo**. The root `package.json` serves as the workspace coordinator, defining workspace members and providing unified build/test/development commands.

The monorepo architecture enables:
- **Shared toolchain configuration** across all JavaScript/TypeScript packages.
- **Atomic cross-package changes** through unified versioning.
- **Consistent build orchestration** via root-level scripts in `tools/scripts/`.
- **Simplified dependency management** using a central dependency catalog in `pnpm-workspace.yaml`.

### Directory Structure

```mermaid
graph TB
    Root["Repository Root<br/>(package.json)"]
    
    subgraph Tools["tools/"]
        ToolsTest["test/<br/>@perspective-dev/test"]
        ToolsScripts["scripts/<br/>Build orchestration"]
        ToolsPlugin["esbuild-plugin/<br/>@perspective-dev/esbuild-plugin"]
        ToolsBench["bench/<br/>Benchmarking"]
    end
    
    subgraph Packages["packages/"]
        PkgReact["react/<br/>@perspective-dev/react"]
        PkgDatagrid["viewer-datagrid/<br/>@perspective-dev/viewer-datagrid"]
        PkgCharts["viewer-charts/<br/>@perspective-dev/viewer-charts"]
        PkgAnywidget["anywidget/<br/>@perspective-dev/anywidget"]
        PkgJupyter["jupyterlab/<br/>@perspective-dev/jupyterlab"]
        PkgCLI["cli/<br/>@perspective-dev/cli"]
    end
    
    subgraph Rust["rust/"]
        RustJS["perspective-js/<br/>@perspective-dev/client"]
        RustViewer["perspective-viewer/<br/>@perspective-dev/viewer"]
        RustPython["perspective-python/<br/>perspective-python (PyPI)"]
        RustServer["perspective-server/<br/>@perspective-dev/server"]
        RustMeta["metadata/<br/>@perspective-dev/metadata"]
    end
    
    subgraph Other["Other Workspaces"]
        Examples["examples/*/<br/>blocks, webpack, react, etc."]
        Docs["docs/<br/>@perspective-dev/docs"]
    end
    
    Root --> Tools
    Root --> Packages
    Root --> Rust
    Root --> Examples
    Root --> Docs
```

**Sources:** [package.json:23-38](), [pnpm-workspace.yaml:1-21]()

---

## Workspace Configuration

The workspace configuration is defined in `pnpm-workspace.yaml` and the root `package.json`. It uses a "catalog" feature to centralize dependency versions across all packages.

### Workspace Members

| Category | Workspace Pattern | Description |
|----------|------------------|-------------|
| Tools | `tools/test`, `tools/scripts`, `tools/esbuild-plugin`, `tools/bench` | Build tooling, test utilities, and performance benchmarks |
| Packages | `packages/*` | UI components, plugins, and framework integrations |
| Rust | `rust/*` | Core engine, WASM/JS bindings, Python bindings, and Server logic |
| Examples | `examples/*` | Example applications and integration demos |
| Docs | `docs` | Documentation site and project gallery |

**Sources:** [pnpm-workspace.yaml:1-21](), [package.json:23-38]()

### Package Manager Configuration

The repository uses:
- **pnpm** as the package manager (enforced via `preinstall` script [package.json:61]()).
- **Dependency Catalogs**: Common dependencies like `d3`, `react`, and `playwright` are managed in a central `catalog` in `pnpm-workspace.yaml` [pnpm-workspace.yaml:23-100]().
- **Private workspace root**: The root `package.json` is marked `"private": true` [package.json:2]().

**Sources:** [package.json:1-15](), [pnpm-workspace.yaml:23-100]()

---

## Package Dependency Graph

Packages within the monorepo reference each other using the `workspace:` protocol. This ensures that changes in core packages (like `@perspective-dev/client`) are immediately reflected in dependent packages (like `@perspective-dev/viewer`) during local development.

### Workspace Dependency Pattern

```mermaid
graph LR
    subgraph Core["Core Packages"]
        Client["@perspective-dev/client<br/>(rust/perspective-js)"]
        Viewer["@perspective-dev/viewer<br/>(rust/perspective-viewer)"]
        Server["@perspective-dev/server<br/>(rust/perspective-server)"]
    end
    
    subgraph Plugins["Viewer Plugins"]
        Datagrid["@perspective-dev/viewer-datagrid"]
        Charts["@perspective-dev/viewer-charts"]
    end
    
    subgraph Integration["Integration Packages"]
        React["@perspective-dev/react"]
        Jupyter["@perspective-dev/jupyterlab"]
        Anywidget["@perspective-dev/anywidget"]
    end
    
    Client --> Viewer
    Client --> Server
    Viewer --> Datagrid
    Viewer --> Charts
    Viewer --> React
    Viewer --> Jupyter
    Jupyter --> Anywidget
    
    subgraph Examples["Example Apps"]
        WebpackEx["webpack-example"]
        EsbuildEx["esbuild-example"]
    end

    Client --> WebpackEx
    Viewer --> WebpackEx
    Client --> EsbuildEx
    Viewer --> EsbuildEx
```

**Sources:** [package.json:41-48](), [rust/perspective-viewer/package.json:61-65](), [examples/webpack-example/package.json:12-17](), [examples/esbuild-example/package.json:12-18]()

---

## Package Naming Conventions

### NPM Packages (JavaScript/TypeScript)

All published JavaScript packages use the `@perspective-dev` scope:

| Package Name | Directory | Purpose |
|--------------|-----------|---------|
| `@perspective-dev/client` | `rust/perspective-js` | Core client API and WebAssembly module |
| `@perspective-dev/viewer` | `rust/perspective-viewer` | Main viewer custom element (Rust/Yew based) |
| `@perspective-dev/viewer-datagrid` | `packages/viewer-datagrid` | High-performance datagrid plugin |
| `@perspective-dev/viewer-charts` | `packages/viewer-charts` | WebGL-based visualization plugins |
| `@perspective-dev/react` | `packages/react` | React component wrappers |
| `@perspective-dev/server` | `rust/perspective-server` | Node.js/Server-side engine integration |

**Sources:** [rust/perspective-viewer/package.json:2](), [package.json:41-48](), [pnpm-workspace.yaml:5-19]()

### Python Packages

- `perspective-python` - Core Python bindings, built from `rust/perspective-python` [package.json:34]().

---

## Versioning Strategy

All packages in the monorepo share a **unified version number**, currently `5.3.0`. This ensures compatibility across the entire ecosystem.

The version is declared in:
- Root `package.json` [package.json:7]()
- Each workspace package's `package.json` [rust/perspective-viewer/package.json:3]()
- The `version.mjs` script [package.json:87]() is responsible for updating these values across the monorepo.

**Sources:** [package.json:7](), [rust/perspective-viewer/package.json:3](), [CHANGELOG.md:1]()

---

## Root Package Scripts

The root `package.json` provides the primary entry points for development:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node tools/scripts/build.mjs` | Full monorepo build (JS/WASM/Python) |
| `test` | `node tools/scripts/test.mjs` | Run all tests |
| `setup` | `node tools/scripts/setup.mjs` | Environment setup and dependency installation |
| `lint` | `node tools/scripts/lint.mjs` | Run linters across the repository |
| `clean` | `node tools/scripts/clean.mjs` | Wipe all build artifacts |

**Sources:** [package.json:60-89]()

---

## Toolchain Requirements

Perspective requires specific toolchain versions to ensure deterministic builds of the C++ and WASM components:

- **Emscripten**: `4.0.9` [package.json:16]()
- **LLVM**: `17.0.6` [package.json:18]()
- **Binaryen**: `version_132` [package.json:17]()
- **Node.js**: `>=16 <24` [package.json:21]()

Installation of these tools is automated via `postinstall` scripts:
- `postinstall:emsdk` calls `tools/scripts/install_emsdk.mjs` [package.json:64]().
- `install_llvm` calls `tools/scripts/install_llvm.mjs` [package.json:67]().

**Sources:** [package.json:16-22](), [package.json:62-68]()

---

## Summary

The Perspective monorepo is a complex, multi-language project coordinated by **pnpm** and **Cargo**. It uses a centralized dependency catalog to manage third-party libraries and unified build scripts to handle the compilation of C++, Rust, and TypeScript.

For implementation details of specific organizational aspects, see:
- [Workspace Structure](#4.1) - Directory layout and conventions
- [Package Catalog](#4.2) - Complete package descriptions
- [Build Scripts and Orchestration](#4.3) - Build system details
- [Development Workflow](#4.4) - Day-to-day development commands

---

# Page: Workspace Structure

# Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/esbuild-example/package.json](examples/esbuild-example/package.json)
- [examples/python-aiohttp/package.json](examples/python-aiohttp/package.json)
- [examples/python-starlette/package.json](examples/python-starlette/package.json)
- [examples/python-tornado-streaming/package.json](examples/python-tornado-streaming/package.json)
- [examples/python-tornado/package.json](examples/python-tornado/package.json)
- [examples/webpack-example/package.json](examples/webpack-example/package.json)
- [package.json](package.json)
- [packages/viewer-datagrid/src/ts/event_handlers/focus.ts](packages/viewer-datagrid/src/ts/event_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts](packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/column_header.ts](packages/viewer-datagrid/src/ts/style_handlers/column_header.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/focus.ts](packages/viewer-datagrid/src/ts/style_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/group_header.ts](packages/viewer-datagrid/src/ts/style_handlers/group_header.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [rust/perspective-python/build.mjs](rust/perspective-python/build.mjs)
- [rust/perspective-python/requirements.txt](rust/perspective-python/requirements.txt)
- [rust/perspective-viewer/package.json](rust/perspective-viewer/package.json)
- [tools/scripts/workspace.mjs](tools/scripts/workspace.mjs)

</details>



This page documents the physical directory layout and workspace organization of the Perspective monorepo. It describes the top-level directory structure, how pnpm workspaces are configured, and how packages are organized by functional area. For details about individual packages and their purposes, see [Package Catalog](#4.2). For information about how builds are coordinated across the workspace, see [Build Scripts and Orchestration](#4.3).

---

## Directory Layout

The Perspective repository is organized as a pnpm workspace monorepo with a clear separation between different functional areas. The top-level structure groups related code by technology stack and purpose.

### Top-Level Directory Structure

```mermaid
graph TB
    Root["perspective/<br/>(repository root)"]
    
    Root --> CPP["cpp/<br/>C++ core engine"]
    Root --> Rust["rust/<br/>Rust crates"]
    Root --> Packages["packages/<br/>JavaScript packages"]
    Root --> Tools["tools/<br/>Build and test infrastructure"]
    Root --> Examples["examples/<br/>Example applications"]
    Root --> Docs["docs/<br/>Documentation site"]
    
    CPP --> CPPPersp["perspective/<br/>Core data engine"]
    
    Rust --> RustClient["perspective-client/<br/>Client API crate"]
    Rust --> RustServer["perspective-server/<br/>Server components crate"]
    Rust --> RustJS["perspective-js/<br/>WASM bindings"]
    Rust --> RustViewer["perspective-viewer/<br/>Viewer component"]
    Rust --> RustPython["perspective-python/<br/>Python bindings"]
    
    Packages --> PkgReact["react/<br/>React components"]
    Packages --> PkgDatagrid["viewer-datagrid/<br/>Datagrid plugin"]
    Packages --> PkgCharts["viewer-charts/<br/>Charts plugin"]
    Packages --> PkgJupyter["jupyterlab/<br/>JupyterLab extension"]
    Packages --> PkgCLI["cli/<br/>CLI tools"]
    Packages --> PkgAnywidget["anywidget/<br/>VS Code & Jupyter integration"]
    
    Tools --> ToolsTest["test/<br/>Test utilities"]
    Tools --> ToolsScripts["scripts/<br/>Build scripts"]
    Tools --> ToolsPlugin["esbuild-plugin/<br/>Build plugin"]
    
    Examples --> ExBlocks["blocks/<br/>Simple examples"]
    Examples --> ExWebpack["webpack-example/<br/>Webpack integration"]
```

**Sources:** [package.json:23-38](), [docs/package.json:1-32](), [examples/webpack-example/package.json:1-26]()

---

## Workspace Configuration

The monorepo uses **pnpm workspaces** for package management and dependency resolution. The workspace configuration is defined in the root `package.json`, controlling how packages discover and depend on each other.

### Workspace Declaration

The `workspaces` field in the root `package.json` declares all workspace members:

| Workspace Pattern | Type | Description |
|-------------------|------|-------------|
| `tools/test` | Tool | Test framework and utilities |
| `tools/scripts` | Tool | Unified build/test scripts |
| `tools/esbuild-plugin` | Tool | Custom esbuild plugin for Perspective |
| `packages/react` | UI Package | React component bindings |
| `packages/viewer-datagrid` | Plugin | Datagrid visualization plugin |
| `packages/viewer-charts` | Plugin | Charts plugin |
| `packages/jupyterlab` | Integration | JupyterLab extension |
| `packages/cli` | Tool | Command-line interface |
| `rust/perspective-js` | Binding | JavaScript/WASM bindings (`@perspective-dev/client`) |
| `rust/perspective-viewer` | UI Package | Core viewer component (`@perspective-dev/viewer`) |
| `rust/perspective-python` | Binding | Python bindings (PyO3) |
| `rust/perspective-server` | Core | Server components (`@perspective-dev/server`) |
| `examples/*` | Example | All example applications (e.g., `blocks`, `webpack-example`) |
| `docs` | Documentation | Docusaurus documentation site |

**Sources:** [package.json:23-38]()

### Workspace Dependency Model

```mermaid
graph LR
    subgraph "Workspace Protocol"
        RootPkg["Root package.json<br/>devDependencies"]
        
        WS1["workspace:^<br/>Version agnostic"]
        
        RootPkg --> WS1
    end
    
    subgraph "Package References"
        Client["@perspective-dev/client"]
        Viewer["@perspective-dev/viewer"]
        React["@perspective-dev/react"]
        Server["@perspective-dev/server"]
        
        Client --> WS1
        Viewer --> WS1
        React --> WS1
        Server --> WS1
    end
    
    subgraph "Local Resolution"
        RustJS["rust/perspective-js/<br/>builds @perspective-dev/client"]
        RustViewer["rust/perspective-viewer/<br/>builds @perspective-dev/viewer"]
        PkgReact["packages/react/<br/>builds @perspective-dev/react"]
        RustServer["rust/perspective-server/<br/>builds @perspective-dev/server"]
        
        Client -.->|resolves to| RustJS
        Viewer -.->|resolves to| RustViewer
        React -.->|resolves to| PkgReact
        Server -.->|resolves to| RustServer
    end
```

Workspace packages use the `workspace:` protocol to reference other packages in the monorepo. This ensures that local versions are always used during development rather than published npm versions.

**Sources:** [package.json:41-48](), [rust/perspective-viewer/package.json:62](), [examples/webpack-example/package.json:13-16]()

---

## Directory Organization by Purpose

### Core Engine (`cpp/`)

The `cpp/perspective/` directory contains the C++ implementation of Perspective's data processing engine. This is the performance-critical foundation that all language bindings compile and link against.

**Key Characteristics:**
- Statically compiled C++ library.
- Built using CMake.
- Provides the core Table and View implementation.
- Compiled to multiple targets: native library and WebAssembly.

**Sources:** [README.md:36-43]()

### Rust Crates (`rust/`)

The `rust/` directory contains all Rust crates, which provide type-safe APIs, language bindings, and the viewer implementation.

```
rust/
├── perspective-client/    # Core client API (Rust crate)
├── perspective-server/    # Server components, C++ integration
├── perspective-js/        # JavaScript/WASM bindings (@perspective-dev/client)
├── perspective-viewer/    # Yew-based viewer (@perspective-dev/viewer)
└── perspective-python/    # PyO3 Python bindings (perspective-python)
```

**Key Characteristics:**
- Each directory is a Cargo workspace member.
- `rust/perspective-js` and `rust/perspective-viewer` compile to WebAssembly using `wasm-bindgen`.
- `rust/perspective-python` builds native Python extensions using PyO3 and `maturin`.
- `rust/perspective-client` contains the Virtual Server implementation and Protobuf logic.

**Sources:** [package.json:32-35](), [rust/perspective-viewer/package.json:1-57](), [rust/perspective-python/build.mjs:1-10]()

### JavaScript Packages (`packages/`)

The `packages/` directory contains JavaScript/TypeScript packages for UI components, plugins, and integrations.

```
packages/
├── react/              # React component wrappers
├── viewer-datagrid/    # Datagrid visualization plugin
├── viewer-charts/      # Charts plugin
├── jupyterlab/         # JupyterLab extension
└── cli/                # Command-line tools
```

**Key Characteristics:**
- Each package is a pnpm workspace member.
- Packages have dependencies on `@perspective-dev/viewer` and `@perspective-dev/client`.
- Built as ES modules.
- Published to npm as `@perspective-dev/*` scoped packages.

**Sources:** [package.json:27-31](), [rust/perspective-viewer/package.json:61-62]()

### Build and Test Infrastructure (`tools/`)

The `tools/` directory contains infrastructure for building, testing, and managing the monorepo.

```
tools/
├── scripts/          # Unified build/test/lint scripts (.mjs)
├── test/             # Shared test utilities and helpers
└── esbuild-plugin/   # Custom esbuild plugin for Perspective
```

**Build Script Organization:**

| Script | Purpose | Entry Point |
|--------|---------|-------------|
| `build.mjs` | Unified build orchestration | `tools/scripts/build.mjs` |
| `test.mjs` | Test runner coordinator | `tools/scripts/test.mjs` |
| `lint.mjs` | Code quality checker | `tools/scripts/lint.mjs` |
| `fix.mjs` | Auto-formatter runner | `tools/scripts/fix.mjs` |
| `clean.mjs` | Workspace cleanup | `tools/scripts/clean.mjs` |
| `version.mjs` | Version management | `tools/scripts/version.mjs` |

These scripts are invoked through root-level npm commands defined in the root `package.json`.

**Sources:** [package.json:24-26](), [package.json:70-87]()

### Example Applications (`examples/`)

The `examples/` directory contains integration examples demonstrating different use cases and bundler configurations.

```mermaid
graph TB
    subgraph "Example Applications"
        Webpack["webpack-example/<br/>Webpack bundler"]
        PythonTornado["python-tornado/<br/>Python server integration"]
        Esbuild["esbuild-example/<br/>Esbuild bundler"]
    end
    
    subgraph "Common Dependencies"
        Client["@perspective-dev/client<br/>(workspace:)"]
        Viewer["@perspective-dev/viewer<br/>(workspace:)"]
        Datagrid["@perspective-dev/viewer-datagrid<br/>(workspace:)"]
        Charts["@perspective-dev/viewer-charts<br/>(workspace:)"]
    end
    
    Webpack --> Client
    Webpack --> Viewer
    Webpack --> Datagrid
    Webpack --> Charts
    
    PythonTornado --> Client
    PythonTornado --> Viewer
    PythonTornado --> Datagrid
    PythonTornado --> Charts
```

**Sources:** [examples/webpack-example/package.json:12-17](), [examples/python-tornado/package.json:11-16](), [examples/esbuild-example/package.json:12-17]()

---

## Workspace Metadata and Configuration

### Root Package Metadata

The root `package.json` serves multiple purposes beyond workspace configuration, including toolchain version enforcement:

| Field | Purpose | Value |
|-------|---------|-------|
| `private` | Prevents accidental publishing | `true` |
| `version` | Monorepo version | `5.3.0` |
| `emscripten` | Required Emscripten version | `4.0.9` |
| `llvm` | Required LLVM version | `17.0.6` |
| `pyodide` | Required Pyodide version | `0.29.4` |
| `engines.node` | Required Node.js version range | `>=16 <24` |
| `type` | Module system | `"module"` |

**Sources:** [package.json:1-22]()

### Dependency Management

The monorepo uses a central `catalogs` in `pnpm-lock.yaml` to manage shared dependency versions across all packages.

| Dependency | Version |
|------------|---------|
| `apache-arrow` | `17.0.0` |
| `esbuild` | `^0.25.5` |
| `lightningcss` | `^1.29.0` |
| `playwright` | `=1.58.0` |
| `react` | `>17 <20` |
| `regular-table` | `=0.9.0` |
| `typescript` | `>=5 <6` |

This allows packages to reference dependencies using the `catalog:` protocol, ensuring version consistency.

**Sources:** [pnpm-lock.yaml:7-171](), [package.json:40-58]()

### Physical to Logical Mapping

The following table maps physical directories to their published package names and primary languages:

| Directory Path | Package Name | Language(s) | Build Output |
|----------------|--------------|-------------|--------------|
| `cpp/perspective/` | *(library only)* | C++ | `libpsp.a` |
| `rust/perspective-client/` | *(crate only)* | Rust | Library crate |
| `rust/perspective-server/` | `@perspective-dev/server` | Rust, C++ | npm package, library crate |
| `rust/perspective-js/` | `@perspective-dev/client` | Rust, TypeScript | npm package, WASM module |
| `rust/perspective-viewer/` | `@perspective-dev/viewer` | Rust (Yew), TypeScript | npm package, WASM custom element |
| `rust/perspective-python/` | `perspective-python` | Rust, Python | Python wheel (PyPI) |
| `packages/react/` | `@perspective-dev/react` | TypeScript, React | npm package |
| `packages/viewer-datagrid/` | `@perspective-dev/viewer-datagrid` | TypeScript | npm package |
| `packages/viewer-charts/` | `@perspective-dev/viewer-charts` | TypeScript | npm package |

**Sources:** [package.json:23-38](), [rust/perspective-viewer/package.json:2-3](), [README.md:12-14]()

---

# Page: Package Catalog

# Package Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/esbuild-clickhouse-virtual/package.json](examples/esbuild-clickhouse-virtual/package.json)
- [examples/esbuild-duckdb-virtual/package.json](examples/esbuild-duckdb-virtual/package.json)
- [examples/python-clickhouse-virtual/package.json](examples/python-clickhouse-virtual/package.json)
- [examples/python-duckdb-virtual/package.json](examples/python-duckdb-virtual/package.json)
- [examples/python-polars-virtual/package.json](examples/python-polars-virtual/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/jupyterlab/package.json](packages/jupyterlab/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/viewer-charts/package.json](packages/viewer-charts/package.json)
- [packages/viewer-datagrid/package.json](packages/viewer-datagrid/package.json)

</details>



This page provides a comprehensive catalog of all packages in the Perspective monorepo, organized by category and describing the purpose and key exports of each package. For information about how these packages are organized in the workspace structure, see [Workspace Structure](). For details on how packages are built and orchestrated, see [Build Scripts and Orchestration]().

---

## Overview

The Perspective monorepo contains distinct packages managed as a pnpm workspace. These packages fall into several categories: core engine bindings, UI components, visualization plugins, framework integrations, tooling, examples, and documentation. All packages share a unified version number and are released together.

---

## Package Categories

The following diagram maps the high-level system categories to the specific code entities and workspace paths defined in the monorepo.

**Category to Entity Mapping**

```mermaid
graph TB
    subgraph Core["Core Engine Bindings"]
        PerspectiveClient["@perspective-dev/client<br/>(rust/perspective-client)"]
        PerspectiveServer["@perspective-dev/server<br/>(rust/perspective-server)"]
        PerspectivePython["perspective-python<br/>(rust/perspective-python)"]
    end
    
    subgraph UI["UI Components"]
        Viewer["@perspective-dev/viewer<br/>(rust/perspective-viewer)"]
    end
    
    subgraph Plugins["Visualization Plugins"]
        Datagrid["@perspective-dev/viewer-datagrid<br/>(packages/viewer-datagrid)"]
        Charts["@perspective-dev/viewer-charts<br/>(packages/viewer-charts)"]
    end
    
    subgraph Framework["Framework Integrations"]
        React["@perspective-dev/react<br/>(packages/react)"]
        JupyterLab["@perspective-dev/jupyterlab<br/>(packages/jupyterlab)"]
        Anywidget["@perspective-dev/anywidget<br/>(packages/anywidget)"]
    end
    
    subgraph Tools["Build & Development Tools"]
        TestPkg["@perspective-dev/test<br/>(tools/test)"]
        ESBuildPlugin["@perspective-dev/esbuild-plugin<br/>(tools/esbuild-plugin)"]
        CLI["@perspective-dev/cli<br/>(packages/cli)"]
    end
    
    subgraph Examples["Examples"]
        DuckDBEx["python-duckdb-virtual<br/>(examples/python-duckdb-virtual)"]
        PolarsEx["python-polars-virtual<br/>(examples/python-polars-virtual)"]
        ClickhouseEx["esbuild-clickhouse-virtual<br/>(examples/esbuild-clickhouse-virtual)"]
    end
    
    PerspectiveClient --> Viewer
    PerspectiveClient --> PerspectiveServer
    
    Viewer --> Datagrid
    Viewer --> Charts
    Viewer --> React
    
    PerspectivePython --> JupyterLab
    PerspectivePython --> Anywidget
```

**Sources:** [packages/react/package.json:36-42](), [packages/jupyterlab/package.json:25-33](), [packages/cli/package.json:24-31]()

---

## Core Engine Bindings

These packages expose the C++/Rust core engine to different language ecosystems.

### @perspective-dev/client

**Workspace Path:** `rust/perspective-client`  
**Package Name:** `@perspective-dev/client`  
**Published:** Yes (npm)

The JavaScript/WebAssembly bindings for Perspective's core data engine. This package provides the interface for interacting with Perspective `Table` and `View` objects, whether they are local (WASM) or remote (WebSocket).

**Sources:** [packages/react/package.json:37](), [packages/viewer-datagrid/package.json:36]()

---

### @perspective-dev/server

**Workspace Path:** `rust/perspective-server`  
**Package Name:** `@perspective-dev/server`  
**Published:** Yes (npm)

The server-side package that hosts tables and provides communication protocols for remote clients. It is a dependency for advanced integrations like JupyterLab and custom virtual server examples.

**Sources:** [packages/jupyterlab/package.json:30](), [examples/esbuild-duckdb-virtual/package.json:15]()

---

### perspective-python

**Workspace Path:** `rust/perspective-python`  
**Package Name:** `perspective-python`  
**Published:** Yes (PyPI)

Python bindings providing native access to the Perspective engine. It is used extensively in the virtual server examples to bridge Python data science libraries (Polars, DuckDB) with the Perspective UI.

**Sources:** [examples/python-duckdb-virtual/package.json:7](), [examples/python-polars-virtual/package.json:7]()

---

## UI Components

### @perspective-dev/viewer

**Workspace Path:** `rust/perspective-viewer`  
**Package Name:** `@perspective-dev/viewer`  
**Published:** Yes (npm)

The core `<perspective-viewer>` custom element. It serves as the orchestration layer for visualization plugins and the user interface for data manipulation (filtering, sorting, aggregating).

**Key Dependencies:**
- `@perspective-dev/client` [packages/viewer-datagrid/package.json:36-37]()

**Sources:** [packages/react/package.json:38](), [packages/viewer-datagrid/package.json:37]()

---

## Visualization Plugins

### @perspective-dev/viewer-datagrid

**Workspace Path:** `packages/viewer-datagrid`  
**Package Name:** `@perspective-dev/viewer-datagrid`  
**Published:** Yes (npm)

A high-performance virtual scrolling data grid plugin based on the `regular-table` library [packages/viewer-datagrid/package.json:4, 38](). It handles the tabular display of Perspective data within the viewer.

**Implementation Details:**
- Exports ESM and CDN bundles [packages/viewer-datagrid/package.json:8-12]().
- Uses `lightningcss` for style processing [packages/viewer-datagrid/package.json:41]().

**Sources:** [packages/viewer-datagrid/package.json:1-48]()

---

### @perspective-dev/viewer-charts

**Workspace Path:** `packages/viewer-charts`  
**Package Name:** `@perspective-dev/viewer-charts`  
**Published:** Yes (npm)

The WebGL-based charting plugin for Perspective. It provides various chart types (scatter, line, bar, etc.) using a high-performance rendering pipeline.

**Implementation Details:**
- Uses `webpack-glsl-minify` for shader optimization [packages/viewer-charts/package.json:45]().
- Exports multiple entry points including `esm` and `cdn` [packages/viewer-charts/package.json:8-18]().

**Sources:** [packages/viewer-charts/package.json:1-47]()

---

## Framework Integrations

### @perspective-dev/react

**Workspace Path:** `packages/react`  
**Package Name:** `@perspective-dev/react`  
**Published:** Yes (npm)

React component wrappers for `<perspective-viewer>`. This package allows developers to use Perspective within React applications with idiomatic component props and lifecycle management.

**Key Dependencies:**
- `react` and `react-dom` [packages/react/package.json:40-41]().
- `@perspective-dev/viewer` [packages/react/package.json:38]().

**Sources:** [packages/react/package.json:1-50]()

---

### @perspective-dev/jupyterlab

**Workspace Path:** `packages/jupyterlab`  
**Package Name:** `@perspective-dev/jupyterlab`  
**Published:** Yes (npm)

JupyterLab file renderers for Perspective formats (CSV, JSON, Arrow). It integrates the Perspective viewer into the JupyterLab environment.

**Key Dependencies:**
- `@jupyterlab/application` [packages/jupyterlab/package.json:31]().
- `@perspective-dev/anywidget` [packages/jupyterlab/package.json:35]().

**Sources:** [packages/jupyterlab/package.json:1-56]()

---

### @perspective-dev/anywidget

**Workspace Path:** `packages/anywidget`  
**Package Name:** `@perspective-dev/anywidget`

The bridge between `perspective-python` and the browser UI using the `anywidget` framework. This package is responsible for shipping the `PerspectiveWidget` within the Python wheel.

**Sources:** [packages/jupyterlab/package.json:4, 35]()

---

## Build & Development Tools

### @perspective-dev/cli

**Workspace Path:** `packages/cli`  
**Package Name:** `@perspective-dev/cli`  
**Published:** Yes (npm)

The Perspective.js CLI tool. It allows users to launch a Perspective viewer from the terminal, often used for quickly inspecting data files.

**Key Dependencies:**
- `commander` for CLI argument parsing [packages/cli/package.json:29]().
- `puppeteer` for headless browser operations [packages/cli/package.json:30]().

**Sources:** [packages/cli/package.json:1-35]()

### @perspective-dev/esbuild-plugin

**Workspace Path:** `tools/esbuild-plugin`  
**Package Name:** `@perspective-dev/esbuild-plugin`

A custom ESBuild plugin used across the monorepo to handle Perspective's unique build requirements, such as WebAssembly bundling and worker loading.

**Sources:** [packages/react/package.json:44](), [packages/viewer-datagrid/package.json:42]()

---

## Examples (Virtual Servers)

Perspective supports "Virtual Servers," which allow the UI to query external databases without loading the entire dataset into the Perspective engine.

| Example | Database | Language | Description |
| :--- | :--- | :--- | :--- |
| `python-duckdb-virtual` | DuckDB | Python | Streaming a DuckDB-backed server to the browser [examples/python-duckdb-virtual/package.json:5](). |
| `python-polars-virtual` | Polars | Python | Polars-backed virtual server [examples/python-polars-virtual/package.json:5](). |
| `python-clickhouse-virtual` | ClickHouse | Python | ClickHouse-backed server streaming [examples/python-clickhouse-virtual/package.json:5](). |
| `esbuild-duckdb-virtual` | DuckDB | JS (Worker) | Custom VirtualServer running in a Web Worker [examples/esbuild-duckdb-virtual/package.json:6](). |
| `esbuild-clickhouse-virtual` | ClickHouse | JS (Worker) | ClickHouse VirtualServer in a Web Worker [examples/esbuild-clickhouse-virtual/package.json:6](). |

---

## Workspace Hierarchy

The following diagram illustrates the monorepo structure and the relationship between the package groups.

**Workspace Hierarchy**

```mermaid
graph TB
    Root["pnpm-workspace.yaml"]
    
    subgraph RustPackages["rust/*"]
        Client["perspective-client"]
        Viewer["perspective-viewer"]
        Python["perspective-python"]
        Server["perspective-server"]
    end
    
    subgraph JS_Packages["packages/*"]
        ReactPkg["react"]
        DatagridPkg["viewer-datagrid"]
        ChartsPkg["viewer-charts"]
        JupyterPkg["jupyterlab"]
        CLIPkg["cli"]
        AnywidgetPkg["anywidget"]
    end
    
    subgraph Tools["tools/*"]
        Test["test"]
        ESBuild["esbuild-plugin"]
    end
    
    subgraph Examples["examples/*"]
        VirtualEx["*-virtual"]
    end
    
    Root --> RustPackages
    Root --> JS_Packages
    Root --> Tools
    Root --> Examples
```

**Sources:** [packages/react/package.json:37-38](), [packages/jupyterlab/package.json:25-30](), [examples/esbuild-duckdb-virtual/package.json:14-18]()

---

# Page: Build Scripts and Orchestration

# Build Scripts and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.cargo/release.toml](.cargo/release.toml)
- [docs/deploy.mjs](docs/deploy.mjs)
- [rust/perspective-js/test/js/pivot_nulls.spec.js](rust/perspective-js/test/js/pivot_nulls.spec.js)
- [tools/esbuild-plugin/package.json](tools/esbuild-plugin/package.json)
- [tools/scripts/install_emsdk.mjs](tools/scripts/install_emsdk.mjs)
- [tools/scripts/lint_headers.mjs](tools/scripts/lint_headers.mjs)
- [tools/scripts/package.json](tools/scripts/package.json)
- [tools/scripts/publish.mjs](tools/scripts/publish.mjs)
- [tools/scripts/setup.mjs](tools/scripts/setup.mjs)
- [tools/scripts/sh_perspective.mjs](tools/scripts/sh_perspective.mjs)

</details>



## Purpose and Scope

This page documents the unified build scripts and npm commands that orchestrate Perspective's multi-language build process. Perspective utilizes a central orchestration layer located in `tools/scripts/` to coordinate the compilation of C++, Rust, WebAssembly, JavaScript, and Python components. This system ensures that dependencies across different toolchains (e.g., WASM artifacts required by JavaScript packages) are built in the correct sequence.

---

## Script Entry Points

The root `package.json` serves as the primary interface for developers, defining scripts that delegate to specialized JavaScript orchestrators [package.json:71-90](). These scripts typically utilize `zx` or `node` to execute logic defined in `.mjs` files within the `tools/scripts/` directory.

### Core Build Scripts

| Script | Implementation | Purpose |
|--------|----------------|---------|
| `build` | `node tools/scripts/build.mjs` | Main build entry point; builds all packages by default [package.json:80](). |
| `build_js` | `node tools/scripts/build.mjs` | Specifically targets JavaScript/WASM outputs [package.json:81](). |
| `build_python` | `node tools/scripts/build.mjs` | Specifically targets Python wheel generation [package.json:82](). |

### Development and Maintenance Scripts

| Script | Implementation | Purpose |
|--------|----------------|---------|
| `setup` | `node tools/scripts/setup.mjs` | Interactive configuration for the development environment [package.json:84](). |
| `clean` | `node tools/scripts/clean.mjs` | Recursively removes build artifacts like `dist` and `target` [package.json:90](). |
| `lint` | `node tools/scripts/lint.mjs` | Runs linters (ESLint, Clippy, Ruff) across the monorepo [package.json:90](). |
| `fix` | `node tools/scripts/fix.mjs` | Automatically fixes linting and formatting issues [package.json:90](). |
| `publish` | `node tools/scripts/publish.mjs` | Downloads release assets from GitHub and publishes to NPM, PyPI, and Crates.io [tools/scripts/publish.mjs:71-116](). |

**Sources:** [package.json:71-90](), [tools/scripts/publish.mjs:71-116]()

---

## Build Orchestration Architecture

Perspective uses a dependency-aware execution model. The `build.mjs` orchestrator reads configuration from `.perspectiverc` (managed by `setup.mjs`) to determine the build scope [tools/scripts/setup.mjs:18-21]().

### Build Data Flow and Toolchain Coordination

```mermaid
graph TD
    subgraph "Orchestration Logic"
        SETUP["setup.mjs"] -- writes --> RC[".perspectiverc"]
        BUILD["build.mjs"] -- reads --> RC
        SH_PER["sh_perspective.mjs"] -- parses --> SCOPE["get_scope()"]
    end

    subgraph "Compilation Steps"
        direction TB
        METADATA["Metadata Generation<br/>(Protobuf/TS Types)"]
        RUST_CORE["Rust/C++ Engine<br/>(perspective-client/server)"]
        EMCC["Emscripten WASM<br/>(perspective-js/viewer)"]
        ESBUILD["esbuild Bundling<br/>(@perspective-dev/esbuild-plugin)"]
        MATURIN["Maturin Python Build<br/>(perspective-python)"]
    end

    RC --> SCOPE
    SCOPE --> METADATA
    METADATA --> RUST_CORE
    RUST_CORE --> EMCC
    EMCC --> ESBUILD
    RUST_CORE --> MATURIN
```

### Selective Package Building
The `get_scope` function in `tools/scripts/sh_perspective.mjs` allows developers to filter the build to specific packages using the `PACKAGE` environment variable [tools/scripts/sh_perspective.mjs:79-106](). It uses `pnpm m ls --json` to resolve package names within the workspace and matches them against the `include`/`exclude` patterns provided in the environment [tools/scripts/sh_perspective.mjs:94-103]().

**Sources:** [tools/scripts/setup.mjs:18-21](), [tools/scripts/sh_perspective.mjs:79-106](), [tools/scripts/sh_perspective.mjs:94-103]()

---

## Toolchain Management

Perspective automates the installation of complex toolchains to ensure environment consistency.

### Emscripten SDK (emsdk)
The `tools/scripts/install_emsdk.mjs` script manages the Emscripten environment required for WASM compilation.
- It reads the required version from the workspace `package.json` [tools/scripts/install_emsdk.mjs:21-23]().
- It clones the `emsdk` repository into a `.emsdk` directory at the workspace root [tools/scripts/install_emsdk.mjs:28-33]().
- It executes `emsdk install` and `emsdk activate` for the specified version [tools/scripts/install_emsdk.mjs:42-48]().

### Cargo Configuration
The Rust toolchain is configured via `.cargo/config.toml` to handle cross-compilation and WASM-specific flags:
- **WASM Features**: Enables `bulk-memory`, `simd128`, and `relaxed-simd` for the `wasm32-unknown-unknown` target [ .cargo/config.toml:14-19]().
- **Release Overrides**: The `.cargo/release.toml` file provides path overrides for `perspective-*` crates, ensuring that local versions are used during the packaging process rather than stale versions from crates.io [ .cargo/release.toml:1-14]().

**Sources:** [tools/scripts/install_emsdk.mjs:21-23](), [tools/scripts/install_emsdk.mjs:28-33](), [tools/scripts/install_emsdk.mjs:42-48](), [ .cargo/config.toml:14-19](), [ .cargo/release.toml:1-14]()

---

## The esbuild Plugin

Perspective provides a dedicated esbuild plugin located in `tools/esbuild-plugin/` to simplify the integration of Perspective's WASM and Worker files into web applications.

### Entity Association: Build Scripts to Code

```mermaid
graph LR
    subgraph "Script Entities"
        S_SETUP["setup.mjs"]
        S_PUBLISH["publish.mjs"]
        S_LINT["lint_headers.mjs"]
        S_SH["sh_perspective.mjs"]
    end

    subgraph "Functions & Actions"
        F_WRITE["write()"]
        F_PUB_ASSETS["publish_release_assets()"]
        F_CHECK_HDR["check()"]
        F_CLEAN["clean()"]
    end

    S_SETUP -- defines --> F_WRITE
    S_PUBLISH -- defines --> F_PUB_ASSETS
    S_LINT -- defines --> F_CHECK_HDR
    S_SH -- defines --> F_CLEAN

    F_WRITE -- updates --> RC_FILE[".perspectiverc"]
    F_PUB_ASSETS -- calls --> CARGO_PUB["cargo publish"]
    F_CHECK_HDR -- validates --> LICENSE["Apache 2.0 Headers"]
```

**Sources:** [tools/scripts/setup.mjs:50-85](), [tools/scripts/publish.mjs:71-116](), [tools/scripts/lint_headers.mjs:59-109](), [tools/scripts/sh_perspective.mjs:32-39]()

---

## Release and Publishing

The `publish.mjs` script automates the distribution of Perspective artifacts across multiple registries.

1. **Asset Retrieval**: It uses the GitHub API via `Octokit` to find and download assets (wheels, tarballs, crates) associated with the current git tag [tools/scripts/publish.mjs:30-64]().
2. **NPM/PyPI**: It uploads `.whl` and `.tar.gz` files to PyPI using `twine` and `.tgz` files to NPM [tools/scripts/publish.mjs:73-83]().
3. **Cargo**: It iterates through the Rust crates (`perspective-server`, `perspective-client`, etc.) and publishes them to crates.io using the specialized `.cargo/release.toml` configuration [tools/scripts/publish.mjs:88-116]().

**Sources:** [tools/scripts/publish.mjs:30-64](), [tools/scripts/publish.mjs:73-83](), [tools/scripts/publish.mjs:88-116]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.husky/pre-push](.husky/pre-push)
- [.vscode/settings.default.json](.vscode/settings.default.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [PROJECT_CHARTER.md](PROJECT_CHARTER.md)
- [docs/static/img/openjs_foundation-logo-horizontal-black.png](docs/static/img/openjs_foundation-logo-horizontal-black.png)
- [docs/static/img/openjs_foundation-logo-horizontal-white.png](docs/static/img/openjs_foundation-logo-horizontal-white.png)
- [docs/static/img/openjs_foundation-logo-stacked-black.svg](docs/static/img/openjs_foundation-logo-stacked-black.svg)
- [docs/static/img/openjs_foundation-logo-stacked-white.svg](docs/static/img/openjs_foundation-logo-stacked-white.svg)
- [packages/react/tsconfig.json](packages/react/tsconfig.json)
- [rust/perspective-viewer/README.md](rust/perspective-viewer/README.md)
- [rust/perspective-viewer/tsconfig.json](rust/perspective-viewer/tsconfig.json)
- [tools/scripts/fix.mjs](tools/scripts/fix.mjs)
- [tools/scripts/lint.mjs](tools/scripts/lint.mjs)
- [tools/scripts/prepush.mjs](tools/scripts/prepush.mjs)

</details>



This page documents the day-to-day development workflow for contributors working on the Perspective codebase. It covers local development commands, testing procedures, code quality tools, and the automated checks that run before code is pushed.

For information about the overall monorepo structure and package organization, see **4.1 Workspace Structure**. For details on the unified build scripts, see **4.3 Build Scripts and Orchestration**. For testing infrastructure details, see **11 Testing Infrastructure**.

---

## Quick Start Development Commands

The root `package.json` exposes a set of unified commands that orchestrate development tasks across the entire monorepo:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `pnpm install` | Install dependencies and setup toolchain | Runs postinstall hooks for emsdk, playwright, vscode |
| `pnpm run build` | Build all packages | `node tools/scripts/build.mjs` |
| `pnpm run test` | Run all test suites | `node tools/scripts/test.mjs` |
| `pnpm start` | Start development server | Delegates to workspace-specific `start` scripts |
| `pnpm run lint` | Check code formatting | `node tools/scripts/lint.mjs` |
| `pnpm run fix` | Auto-fix code formatting | `node tools/scripts/fix.mjs` |
| `pnpm run clean` | Remove build artifacts | `node tools/scripts/clean.mjs` |
| `pnpm run prepush` | Run pre-push validation | Runs `prepush.mjs` + linting |

---

## Initial Setup Workflow

### Development Workflow: From Clone to First Build

"Natural Language Space" to "Code Entity Space" - Setup
```mermaid
graph TB
    Clone["git clone perspective"]
    Install["pnpm install"]
    PostInstallEmsdk["postinstall:emsdk<br/>install_emsdk.mjs"]
    PostInstallPlaywright["postinstall:playwright<br/>playwright install chromium"]
    PostInstallVSCode["postinstall:vscode<br/>copy settings.default.json"]
    HuskyInstall["husky install<br/>Setup git hooks"]
    BuildReady["Ready for Development"]
    
    Clone --> Install
    Install --> PostInstallEmsdk
    Install --> PostInstallPlaywright
    Install --> PostInstallVSCode
    Install --> HuskyInstall
    PostInstallEmsdk --> BuildReady
    PostInstallPlaywright --> BuildReady
    PostInstallVSCode --> BuildReady
    HuskyInstall --> BuildReady
```

When `pnpm install` runs, it triggers critical postinstall scripts:

1.  **`postinstall:emsdk`**: Executes `node tools/scripts/install_emsdk.mjs` to install the Emscripten SDK required for WebAssembly compilation.
2.  **`postinstall:playwright`**: Runs `npx playwright install --with-deps chromium` to install the browser engine for end-to-end testing.
3.  **`postinstall:vscode`**: Copies `.vscode/settings.default.json` to `.vscode/settings.json` if it doesn't exist, configuring editor settings like `rust-analyzer` and `prettier`.

Additionally, the `prepare` hook runs `husky install` to set up git hooks for pre-push validation.

Sources: [CONTRIBUTING.md:37-39](), [.vscode/settings.default.json:1-58]()

---

## Local Development Servers

### Starting Example Applications

Each example directory has its own development server configuration. The root `start` script delegates to workspace-specific start commands using the `--filter` flag.

```mermaid
graph LR
    RootStart["pnpm start --filter"]
    BlocksServer["examples/blocks<br/>node server.mjs"]
    WebpackServer["examples/webpack-example<br/>webpack serve"]
    ReactServer["examples/react-example<br/>http-server dist"]
    DocsServer["docs<br/>docusaurus start"]
    
    RootStart --> BlocksServer
    RootStart --> WebpackServer
    RootStart --> ReactServer
    RootStart --> DocsServer
```

**Example Usage:**

To start the blocks example server:
```bash
pnpm start --filter blocks
```

To start the documentation site:
```bash
pnpm start --filter @perspective-dev/docs
```

Sources: [CONTRIBUTING.md:37-39](), [rust/perspective-viewer/README.md:1-4]()

---

## Code Quality and Formatting

### Linting and Formatting Pipeline

Perspective enforces strict coding standards via automated linting.

```mermaid
graph LR
    Developer["Developer Writes Code"]
    ManualLint["pnpm run lint"]
    ManualFix["pnpm run fix"]
    GitPush["git push"]
    PrepushHook["prepush hook<br/>via Husky"]
    LintScript["tools/scripts/lint.mjs"]
    
    Developer --> ManualLint
    Developer --> ManualFix
    ManualLint --> LintScript
    GitPush --> PrepushHook
    PrepushHook --> LintScript
```

The `lint.mjs` script orchestrates various linters and formatters across languages.

"Natural Language Space" to "Code Entity Space" - Linting
```mermaid
graph TD
    A["tools/scripts/lint.mjs"] --> B{"is_fix = true?"}
    B -- "Yes" --> C["eslint --fix"]
    B -- "No" --> D["eslint"]
    C --> E["prettier --write"]
    D --> E
    E --> F["cargo clippy -p perspective-viewer"]
    F --> G["cargo fmt"]
    G --> H{"get_scope()"}
    H -- "perspective-python" --> I["ruff check --fix (if is_fix)"]
    H -- "perspective-python" --> J["ruff check (if not is_fix)"]
    I --> K["Exit"]
    J --> K
    E --> L["prettier --prose-wrap=always"]
    L --> F
```
Sources: [tools/scripts/lint.mjs:19-59](), [tools/scripts/fix.mjs:15-25]()

### Formatting Standards

The project uses several formatters coordinated through the build system:
*   **Prettier**: Handles JavaScript, TypeScript, JSON, Markdown, and CSS. The configuration ensures `proseWrap: "always"` [.vscode/settings.default.json:57]().
*   **Clang-Format**: Manages C++ code style. It is configured for `IndentWidth: 4` and `Standard: c++17` [.clang-format:129-219]().
*   **Black**: The default formatter for Python code [.vscode/settings.default.json:8]().
*   **Rustfmt**: Managed via `perspective-lint` for Rust code [.vscode/settings.default.json:18-23]().
*   **Clang-Tidy**: Used for C++ static analysis and linting [.clang-tidy:1-16]().

Sources: [.clang-format:1-234](), [.vscode/settings.default.json:48-57](), [tools/scripts/lint.mjs:19-59](), [.clang-tidy:1-16]()

---

## Git Hooks

The project uses `husky` to manage Git hooks, specifically a `pre-push` hook.

### `pre-push` Hook

The `.husky/pre-push` script executes `pnpm run prepush` before a push operation [ .husky/pre-push:3 ]().

The `tools/scripts/prepush.mjs` script performs DCO (Developer Certificate of Origin) validation for each commit being pushed. It reads the push input from stdin [ tools/scripts/prepush.mjs:42-58 ](), extracts the `local_object_name` (commit SHA), and then checks if the commit message contains a "Signed-off-by:" line using `git log` [ tools/scripts/prepush.mjs:15-29 ](). If any commit lacks this sign-off, the push is aborted with an error message [ tools/scripts/prepush.mjs:20-28 ]().

```mermaid
graph TD
    A["git push"] --> B[".husky/pre-push"]
    B --> C["pnpm run prepush"]
    C --> D["tools/scripts/prepush.mjs"]
    D -- "readPrePushInput()" --> E["Parse push info"]
    E --> F{"For each commit SHA"}
    F --> G["lint_git(sha)"]
    G -- "Success" --> H["Continue"]
    G -- "Failure" --> I["Error: Missing Signed-off-by"]
    I --> J["process.exit(1)"]
    H --> K["All commits checked"]
    K --> L["Allow push"]
```
Sources: [.husky/pre-push:3](), [tools/scripts/prepush.mjs:13-29](), [tools/scripts/prepush.mjs:60-69]()

---

## Contribution Guidelines and DCO

Perspective follows the **Developer Certificate of Origin (DCO)** policy. All commits must be signed (e.g., `git commit -s`) to certify that the contributor has the right to submit the code.

### Pull Request Checklist
Before opening a PR, developers must ensure:
1.  **DCO Sign-off**: All commits are signed [CONTRIBUTING.md:59-71]().
2.  **AI Disclosure**: Any use of AI assistance (code generation or documentation) must be disclosed in the PR description [CONTRIBUTING.md:87-95]().
3.  **Tests**: New tests must be included that assert the behavior of modified features [CONTRIBUTING.md:43]().
4.  **Benchmarks**: Performance-critical changes require benchmarks [CONTRIBUTING.md:45-46]().
5.  **Clean History**: PRs should be clean, squashed, and rebased against master [CONTRIBUTING.md:48-54]().

Sources: [CONTRIBUTING.md:5-54](), [.github/PULL_REQUEST_TEMPLATE.md:1-22]()

---

## Development Tools Configuration

### VS Code Integration

The project provides a comprehensive `.vscode/settings.default.json` to ensure a consistent environment:

| Category | Setting | Role |
|----------|---------|------|
| **C++** | `cmake.sourceDirectory` | Points to `cpp/perspective/` [.vscode/settings.default.json:3]() |
| **C++** | `clangd.arguments` | Enables clangd configuration for LSP [.vscode/settings.default.json:47]() |
| **Rust** | `rust-analyzer.check.overrideCommand` | Runs `cargo clippy` on the workspace [.vscode/settings.default.json:37-43]() |
| **Rust** | `rust-analyzer.rustfmt.overrideCommand` | Uses `perspective-lint` for formatting [.vscode/settings.default.json:18-23]() |
| **Python** | `python.testing.pytestArgs` | Points to `rust/perspective-python/perspective/tests/` [.vscode/settings.default.json:10]() |
| **Testing** | `playwright.env` | Sets `TZ: "UTC"` for consistent snapshot testing [.vscode/settings.default.json:44-46]() |

### Environment Variables
Key environment variables used during development:
*   `PSP_ENABLE_WASM`: Enables WebAssembly build in CMake [.vscode/settings.default.json:6]().
*   `PSP_DISABLE_CPP`: Disables C++ compilation for faster Rust-only iteration in `rust-analyzer` [.vscode/settings.default.json:13]().
*   `PSP_ROOT_DIR`: Used by `rust-analyzer` to locate the project root [.vscode/settings.default.json:12]().

Sources: [.vscode/settings.default.json:1-58](), [rust/perspective-viewer/README.md:1-4]()

---

## Benchmarking and Performance

Performance is a core pillar of Perspective. Developers are encouraged to run benchmarks locally before submission. Performance-critical changes must include benchmarks as part of the PR [CONTRIBUTING.md:45-46]().

Sources: [CONTRIBUTING.md:45-46](), [rust/perspective-viewer/README.md:1-4]()

---

# Page: Core C++ Engine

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

# Page: Build System and CMake

# Build System and CMake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/src/data/projects/blocks.ts](docs/src/data/projects/blocks.ts)
- [docs/src/data/projects/dashboards.ts](docs/src/data/projects/dashboards.ts)
- [docs/src/data/projects/market_layouts.json](docs/src/data/projects/market_layouts.json)
- [rust/metadata/main.rs](rust/metadata/main.rs)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindInstallDependency.cmake](rust/perspective-server/cmake/modules/FindInstallDependency.cmake)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/bench/python_suite.mjs](tools/bench/python_suite.mjs)

</details>



## Purpose and Scope

This document describes the CMake-based build system for the C++ core engine in Perspective. It covers the CMake configuration structure, build targets, compilation options, and how CMake integrates with the broader multi-language build pipeline, including the Rust-based server and Python build orchestration.

For information about external dependencies and toolchain requirements, see [5.2 Dependencies and Toolchain](). For the overall CI/CD pipeline and multi-platform builds, see [10. Build and CI/CD](). For JavaScript-specific WASM compilation, see [10.3 JavaScript Build Path]().

Sources: [rust/perspective-server/cpp/perspective/CMakeLists.txt:1-2](), [rust/perspective-server/build.rs:35-36]()

---

## CMake Configuration Overview

The C++ core engine build system uses CMake (minimum version 3.18.2) to manage compilation. The configuration is designed to be cross-platform, supporting Linux, macOS, and Windows, as well as cross-compilation to WebAssembly via Emscripten [rust/perspective-server/cpp/perspective/CMakeLists.txt:1-49]().

### Configuration File Structure

The CMake configuration is organized with a root file and modular helper scripts:

- **`rust/perspective-server/cpp/perspective/CMakeLists.txt`**: The main entry point for the C++ engine build. It defines project-wide settings, compiler flags, and build options [rust/perspective-server/cpp/perspective/CMakeLists.txt:1-124]().
- **`rust/perspective-server/cmake/modules/`**: Contains specialized modules for finding and installing dependencies:
    - `FindInstallDependency.cmake`: Logic for fetching and building dependencies like Arrow, re2, and rapidjson [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:9-98]().
    - `FindProtoc.cmake`: Locates or downloads the `protoc` compiler required for serialization [rust/perspective-server/cmake/modules/FindProtoc.cmake:6-55]().

```mermaid
graph TB
    subgraph "CMake Configuration Files"
        Root["CMakeLists.txt<br/>(cpp/perspective/)"]
        Modules["cmake/modules/<br/>(Helper Modules)"]
    end

    subgraph "Configuration Responsibilities"
        Toolchain["Toolchain Detection<br/>(WIN32/MACOS/LINUX/EMSCRIPTEN)"]
        Deps["FindInstallDependency.cmake<br/>(Arrow, Boost, re2, exprtk)"]
        Protobuf["FindProtoc.cmake<br/>(Protobuf Compiler)"]
        Flags["Compiler Flags<br/>(C++17, MSVC /EHsc, Ccache)"]
    end

    subgraph "Generated Build Files"
        Native["Native Makefiles<br/>(Unix/Linux/macOS)"]
        VS["Visual Studio Projects<br/>(Windows)"]
        Ninja["Ninja Build Files<br/>(Windows/CI)"]
    end

    Root --> Modules
    Modules --> Toolchain
    Modules --> Deps
    Modules --> Protobuf
    Root --> Flags

    Toolchain --> Native
    Toolchain --> VS
    Toolchain --> Ninja
```

**Diagram: CMake Configuration Structure**

Sources: [rust/perspective-server/cpp/perspective/CMakeLists.txt:1-49](), [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:1-10](), [rust/perspective-server/cmake/modules/FindProtoc.cmake:1-5]()

---

## Build Targets

CMake defines multiple build targets depending on the environment and desired bindings. The build is typically driven by the Rust `perspective-server` crate's `build.rs` script [rust/perspective-server/build.rs:20-33]().

### Primary Build Targets

| Target Name | Description | Configuration Flag |
|------------|-------------|-----------------|
| `psp` | C++ core engine static library. This is the main artifact linked by Rust [rust/perspective-server/build.rs:151](). | `PSP_CPP_BUILD` [rust/perspective-server/cpp/perspective/CMakeLists.txt:88]() |
| `WASM` | WebAssembly build via Emscripten, used for the browser client [rust/perspective-server/cpp/perspective/CMakeLists.txt:159](). | `PSP_WASM_BUILD` [rust/perspective-server/cpp/perspective/CMakeLists.txt:87]() |
| `Python` | Native extension support for Python bindings [rust/perspective-server/cpp/perspective/CMakeLists.txt:175](). | `PSP_PYTHON_BUILD` [rust/perspective-server/cpp/perspective/CMakeLists.txt:89]() |

### Dependency Resolution Flow
Perspective uses a "Bundled" dependency strategy for several core libraries to ensure version compatibility across platforms. The `psp_build_dep` function in `FindInstallDependency.cmake` handles downloading and configuring these libraries [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:9-40]().

```mermaid
graph LR
    subgraph "Source Code"
        CPPSrc["cpp/perspective/src/"]
    end

    subgraph "CMake Targets"
        LibPSP["psp<br/>(Static Library)"]
        WASMTarget["WASM Binding"]
        PythonLib["Python Binding"]
    end

    subgraph "External Dependencies (Bundled)"
        Arrow["Apache Arrow<br/>(CSV, LZ4, ZSTD)"]
        RE2["RE2<br/>(Regex)"]
        RapidJSON["RapidJSON<br/>(SIMD enabled)"]
        ExprTK["ExprTK<br/>(Header-only)"]
    end

    CPPSrc --> LibPSP
    Arrow --> LibPSP
    RE2 --> LibPSP
    RapidJSON --> LibPSP
    ExprTK --> LibPSP

    LibPSP --> WASMTarget
    LibPSP --> PythonLib
```

**Diagram: CMake Build Targets and Dependencies**

Sources: [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:41-98](), [rust/perspective-server/cpp/perspective/CMakeLists.txt:80-100]()

---

## Compilation Options and Flags

### Global Settings
- **C++ Standard**: Perspective requires C++17 [rust/perspective-server/cpp/perspective/CMakeLists.txt:6]().
- **Build Type**: Defaults to `Release` but switches to `Debug` if the `PSP_DEBUG` environment variable is set [rust/perspective-server/cpp/perspective/CMakeLists.txt:106-112]().
- **Ccache**: Support for `ccache` and `sccache` is built-in to speed up incremental builds, controlled via `PSP_USE_CCACHE` [rust/perspective-server/cpp/perspective/CMakeLists.txt:126-136]().

### Platform-Specific Flags
- **Windows**: Uses `/EHsc` for exception handling and `/bigobj` for large object files [rust/perspective-server/cpp/perspective/CMakeLists.txt:51-58](). The `MultiThreaded` runtime library is preferred [rust/perspective-server/cpp/perspective/CMakeLists.txt:32]().
- **WebAssembly**: 
    - `PSP_WASM64`: Enables WASM Memory64 support [rust/perspective-server/cpp/perspective/CMakeLists.txt:34]().
    - `PSP_WASM_OPFS`: Enables on-disk tables via the Origin Private File System [rust/perspective-server/cpp/perspective/CMakeLists.txt:35]().
    - `PSP_WASM_EXCEPTIONS`: Controls whether WASM exceptions are enabled [rust/perspective-server/cpp/perspective/CMakeLists.txt:224-225]().

### Debug Hardening
In `Debug` builds, Perspective enables several safety features:
- `PSP_STORAGE_VERIFY`: Enables internal memory checks [rust/perspective-server/cpp/perspective/CMakeLists.txt:196]().
- `_LIBCPP_HARDENING_MODE_FAST`: Enables LLVM libc++ hardening [rust/perspective-server/cpp/perspective/CMakeLists.txt:197]().
- `_GLIBCXX_ASSERTIONS`: Enables GNU libstdc++ assertions [rust/perspective-server/cpp/perspective/CMakeLists.txt:198]().

Sources: [rust/perspective-server/cpp/perspective/CMakeLists.txt:5-225]()

---

## Rust `build.rs` Integration

The `perspective-server` Rust crate orchestrates the C++ build using the `cmake` crate. This bridges the Rust and C++ build ecosystems [rust/perspective-server/build.rs:20-33]().

### The Orchestration Process
1. **Configuration**: `build.rs` initializes a `cmake::Config` pointing to the `cpp/perspective` directory [rust/perspective-server/build.rs:36]().
2. **Feature Mapping**: Rust features are mapped to CMake variables. For example, `CARGO_FEATURE_PYTHON` enables `PSP_PYTHON_BUILD` [rust/perspective-server/build.rs:97-100]().
3. **Toolchain Injection**: For macOS cross-compilation, `build.rs` selects specific toolchain files based on `PSP_ARCH` [rust/perspective-server/build.rs:65-86]().
4. **Linking**: After the C++ build completes, `build.rs` emits `cargo:rustc-link-lib=static=psp` to tell the Rust compiler to link the resulting library [rust/perspective-server/build.rs:151]().

```mermaid
graph TD
    [Cargo Build] --> RustBuildRS["rust/perspective-server/build.rs"]
    RustBuildRS --> CMakeConfig["cmake::Config (Rust Crate)"]
    CMakeConfig --> CMakeBinary["cmake (System Binary)"]
    CMakeBinary --> PSPTarget["psp (C++ Target)"]
    PSPTarget --> StaticLib["libpsp.a / psp.lib"]
    StaticLib --> RustLink["cargo:rustc-link-lib"]
    RustLink --> FinalBinary["perspective_server (Rust Binary)"]
```

**Diagram: Rust-to-C++ Build Orchestration**

Sources: [rust/perspective-server/build.rs:35-154](), [rust/perspective-server/build.rs:135]()

---

## CI and Automation

The build system is heavily integrated with GitHub Actions. The `install-deps` action ensures that the correct versions of `cmake` (v3.29.6) and `ninja` are present [.github/actions/install-deps/action.yaml:77-91]().

### Build Caching
Perspective utilizes multiple layers of caching in CI to minimize build times:
- **Rust Cache**: Caches dependency-crate artifacts [.github/workflows/build.yaml:96-104]().
- **Emsdk Cache**: Caches the Emscripten toolchain and generated sysroot libraries [.github/actions/install-deps/action.yaml:103-112]().
- **Ccache/Sccache**: Caches C++ object files across job runs [.github/actions/install-deps/action.yaml:137-144]().

### Metadata Generation
Before the main compilation, a `metadata` build step generates TypeScript types and Protobuf bindings to ensure that all language layers are synchronized [rust/metadata/main.rs:15-27](), [.github/workflows/build.yaml:105-109]().

Sources: [.github/workflows/build.yaml:93-109](), [.github/actions/install-deps/action.yaml:77-144](), [rust/metadata/main.rs:141-147]()

---

# Page: Dependencies and Toolchain

# Dependencies and Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/src/data/projects/blocks.ts](docs/src/data/projects/blocks.ts)
- [docs/src/data/projects/dashboards.ts](docs/src/data/projects/dashboards.ts)
- [docs/src/data/projects/market_layouts.json](docs/src/data/projects/market_layouts.json)
- [rust/metadata/main.rs](rust/metadata/main.rs)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindInstallDependency.cmake](rust/perspective-server/cmake/modules/FindInstallDependency.cmake)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/bench/python_suite.mjs](tools/bench/python_suite.mjs)

</details>



This page documents the external dependencies and required toolchain versions for building Perspective's C++ core engine. It covers compiler requirements, build tools, language runtimes, and the various libraries that Perspective depends on.

For information about the CMake build configuration and build targets, see [Build System and CMake](5.1). For information about the data processing implementation that uses these dependencies, see [Data Processing Engine](5.3).

---

## Overview

Perspective's C++ core has a complex dependency graph that includes both header-only libraries and compiled static libraries. The build system must coordinate multiple toolchains across different target platforms (native, WebAssembly, Pyodide) and architectures (x86_64, aarch64). The toolchain requirements are strictly versioned to ensure reproducible builds across CI and development environments.

---

## Toolchain Version Requirements

The following table summarizes the required toolchain versions used in CI builds:

| Tool | Version | Purpose |
|------|---------|---------|
| CMake | 3.29.6 | C++ build system orchestration |
| Rust | nightly-2026-01-01 | Rust compilation and wasm-bindgen |
| Node.js | 22.x | JavaScript runtime and build tools |
| pnpm | 9 | JavaScript package manager |
| Python | 3.11 | Python runtime and build dependencies |
| Emscripten | (via emsdk cache) | WebAssembly compilation |
| LLVM/Clang | 17 (preferred) | C++ compiler for native builds |
| MSVC | (Windows default) | Windows C++ compiler |

**Diagram: Toolchain Components and Relationships**

```mermaid
graph TB
    subgraph "BuildOrchestration"["Build Orchestration"]
        CMake["CMake 3.29.6"]
        Cargo["Cargo (Rust nightly-2026-01-01)"]
        pnpm["pnpm 9"]
    end
    
    subgraph "Compilers"["Compilers"]
        LLVM["LLVM/Clang 17"]
        MSVC["MSVC (Windows)"]
        Emscripten["Emscripten SDK"]
        RustC["rustc nightly-2026-01-01"]
    end
    
    subgraph "LanguageRuntimes"["Language Runtimes"]
        Node["Node.js 22.x"]
        Python["Python 3.11"]
    end
    
    subgraph "BuildScripts"["Build Scripts"]
        BuildRS["build.rs"]
        PackageJSON["package.json"]
        PyProject["pyproject.toml"]
    end
    
    Cargo --> BuildRS
    BuildRS --> CMake
    CMake --> LLVM
    CMake --> MSVC
    CMake --> Emscripten
    
    pnpm --> PackageJSON
    PackageJSON --> Node
    
    Python --> PyProject
    
    Cargo --> RustC
```

Sources: [.github/actions/install-deps/action.yaml:77-81](), [.github/actions/install-deps/action.yaml:93-97](), [.github/actions/install-deps/action.yaml:124-129](), [.github/actions/install-deps/action.yaml:169-173]()

### CMake Setup

CMake 3.29.6 is explicitly installed in CI to avoid issues with newer versions. A specific setup is used to ensure stability:

```yaml
- name: Setup cmake
  uses: jwlawson/actions-setup-cmake@v2
  with:
      cmake-version: "3.29.6"
```

Sources: [.github/actions/install-deps/action.yaml:77-81]()

### Rust Toolchain

The Rust toolchain is used with specific targets depending on the build configuration:

- **Native builds**: Default target for the platform.
- **WebAssembly builds**: `wasm32-unknown-unknown` [rust/perspective-server/build.rs:88-91]().
- **macOS aarch64**: `aarch64-apple-darwin` [rust/perspective-server/build.rs:73]().
- **Linux aarch64**: `aarch64-unknown-linux-gnu`.

Sources: [.github/actions/install-deps/action.yaml:124-136](), [rust/perspective-server/build.rs:71-78](), [rust/perspective-server/build.rs:88-91]()

### Emscripten SDK

Emscripten is cached and installed via the `.emsdk` directory. The build system uses it to compile C++ to WebAssembly. The cache key includes the `package.json` hash to ensure consistency:

```yaml
- name: Setup emsdk cache
  uses: actions/cache@v4
  id: emsdk-cache
  if: ${{ inputs.skip_cache == 'false' && inputs.emsdk_cache != '' }}
  with:
      path: .emsdk/
      key: ${{ runner.os }}-emsdk-${{ inputs.emsdk_cache }}-${{ hashFiles('package.json') }}
```

Sources: [.github/actions/install-deps/action.yaml:103-112]()

---

## C++ Dependencies

The C++ engine depends on several third-party libraries, managed through CMake's `FindInstallDependency.cmake` module. Dependencies are categorized as header-only or compiled libraries.

**Diagram: C++ Dependency Graph**

```mermaid
graph TD
    PSP["libpsp (Perspective Core)"]
    
    subgraph "HeaderOnlyDependencies"["Header-Only Dependencies"]
        Date["date (Time utilities)"]
        Hopscotch["hopscotch (Hash maps)"]
        OrderedMap["ordered-map (Ordered maps)"]
        RapidJSON["rapidjson (JSON parsing)"]
        Boost["Boost (Various utilities)"]
        ExprTK["exprtk (Expression parsing)"]
    end
    
    subgraph "CompiledDependencies"["Compiled Dependencies"]
        Arrow["Apache Arrow (arrow_static)"]
        RE2["re2 (Regex engine)"]
        Protobuf["libprotobuf (Serialization)"]
    end
    
    PSP --> Date
    PSP --> Hopscotch
    PSP --> OrderedMap
    PSP --> RapidJSON
    PSP --> Boost
    PSP --> ExprTK
    PSP --> Arrow
    PSP --> RE2
    PSP --> Protobuf
```

Sources: [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:41-97]()

### Dependency Management Implementation

The `psp_build_dep` function in `FindInstallDependency.cmake` handles the retrieval and configuration of dependencies. It distinguishes between compiled libraries (which require `add_subdirectory`) and header-only libraries:

| Library | Type | Purpose | Configuration Details |
|---------|------|---------|-----------------------|
| `arrow` | Compiled | Columnar data format | `ARROW_CSV ON`, `ARROW_LZ4 ON`, `ARROW_JEMALLOC OFF` [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:41-60]() |
| `re2` | Compiled | Regex engine | Custom CMakeLists wrapper [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:70-77]() |
| `protobuf` | Compiled | Serialization | Source in `protobuf-src` [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:78-82]() |
| `rapidjson` | Compiled | JSON parsing | `RAPIDJSON_SSE42 ON` [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:83-89]() |
| `Boost` | Header-only | Utilities | No build step [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:91-92]() |
| `exprtk` | Header-only | Math engine | No build step [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:91-92]() |

Sources: [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:9-98]()

### Apache Arrow

Apache Arrow is the primary format for high-performance data interchange. In the C++ build, it is configured as a static library with threading enabled for native builds and disabled for WASM:

```cmake
if(PSP_WASM_BUILD)
    set(ARROW_ENABLE_THREADING OFF)
else()
    set(ARROW_ENABLE_THREADING ON)
endif()
```

Sources: [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:56-60]()

### Protocol Buffers

Protocol Buffers (protobuf) is used for serializing data structures in client-server communication. The build system requires `protoc` (the compiler) and `libprotobuf`.

**Diagram: Protobuf Build Process**

```mermaid
graph LR
    FindProtoc["FindProtoc.cmake"]
    ProtocBinary["protoc binary (v33.2 default)"]
    ProtoFiles["*.proto files (perspective-client)"]
    GeneratedCpp["Generated C++ files *.pb.cc / *.pb.h"]
    LibProtobuf["libprotobuf (compiled library)"]
    PSP["libpsp"]
    
    FindProtoc --> ProtocBinary
    ProtocBinary --> GeneratedCpp
    ProtoFiles --> GeneratedCpp
    GeneratedCpp --> PSP
    LibProtobuf --> PSP
```

Sources: [rust/perspective-server/cmake/modules/FindProtoc.cmake:1-126]()

#### Protoc Installation

The `FindProtoc.cmake` module attempts to find an existing `protoc` binary via `PSP_PROTOC_PATH`. If not found, it downloads a pre-built binary (default version 33.2):

```cmake
set(DEFAULT_PROTOBUF_VERSION "33.2")
# ...
download_protoc(${DEFAULT_PROTOBUF_VERSION} ${CMAKE_BINARY_DIR}/protoc-release)
```

Sources: [rust/perspective-server/cmake/modules/FindProtoc.cmake:1-42]()

---

## Rust Build Integration

The Rust build script `rust/perspective-server/build.rs` orchestrates the C++ build via the `cmake` crate.

**Diagram: Rust-to-CMake Build Flow**

```mermaid
graph TD
    Cargo["cargo build"]
    BuildRS["build.rs"]
    CMakeConfig["cmake::Config"]
    CMakeBuild["CMake Build"]
    LibPSP["libpsp.a"]
    LinkArchives["link_cmake_static_archives()"]
    
    Cargo --> BuildRS
    BuildRS --> CMakeConfig
    CMakeConfig -->|"Config::new('cpp/perspective')"| CMakeBuild
    CMakeBuild --> LibPSP
    CMakeBuild --> LinkArchives
    
    subgraph "EnvironmentVariables"["Environment Variables"]
        PSPCPPBuildDir["PSP_CPP_BUILD_DIR"]
        PSPArch["PSP_ARCH"]
        CMAKE_ARGS["CMAKE_ARGS"]
        PSPProtoPath["DEP_PERSPECTIVE_CLIENT_PROTO_PATH"]
    end
    
    PSPCPPBuildDir --> CMakeConfig
    PSPArch --> CMakeConfig
    CMAKE_ARGS --> CMakeConfig
    PSPProtoPath --> CMakeConfig
```

Sources: [rust/perspective-server/build.rs:20-137]()

### Static Library Linking

The `link_cmake_static_archives` function walks the CMake output directory to find and link all static archives (`.a` on Unix, `.lib` on Windows):

```rust
fn link_cmake_static_archives(dir: &Path) -> Result<(), std::io::Error> {
    // ...
    let is_archive = (cfg!(windows)
        && ext.as_deref() == Some("lib")
        && stem.as_deref() != Some("perspective"))
        || (!cfg!(windows) && ext.as_deref() == Some("a"));
    if is_archive {
        println!("cargo:rustc-link-search=native={}", dir.display());
        println!("cargo:rustc-link-lib=static={a}");
    }
}
```

Sources: [rust/perspective-server/build.rs:160-183]()

---

## Platform-Specific Toolchain Variations

### Linux (manylinux)

Linux builds use manylinux containers for compatibility. The Python environment is specifically mapped to the containerized version:

```bash
- run: echo "/opt/python/cp311-cp311/bin" >> $GITHUB_PATH
  shell: bash
  if: ${{ runner.os == 'Linux' }}
```

Sources: [.github/actions/install-deps/action.yaml:151-154]()

### macOS

macOS builds require dynamic setting of the deployment target to match the runner environment:

```bash
- if: ${{ runner.os == 'macOS' }}
  shell: bash
  run: echo "MACOSX_DEPLOYMENT_TARGET=$(sw_vers -productVersion)" >> $GITHUB_ENV
```

Sources: [.github/actions/install-deps/action.yaml:147-149]()

### Windows

Windows builds utilize the `Ninja` generator and the MSVC environment:

```yaml
- name: Setup MSVC environment (Windows)
  if: ${{ runner.os == 'Windows' }}
  uses: ilammy/msvc-dev-cmd@v1
  with:
      arch: ${{ inputs.arch == 'aarch64' && 'amd64_arm64' || 'x64' }}

- name: Force Ninja generator (Windows)
  if: ${{ runner.os == 'Windows' }}
  shell: bash
  run: echo "CMAKE_GENERATOR=Ninja" >> "$GITHUB_ENV"
```

Sources: [.github/actions/install-deps/action.yaml:82-91]()

---

## Dependency Caching Strategy

Perspective employs a multi-layered caching strategy in CI to handle the large volume of dependencies:

| Cache Type | Key Components | Implementation |
|------------|----------------|----------------|
| **emsdk** | `package.json` | `actions/cache@v4` for toolchain and sysroot [/.github/actions/install-deps/action.yaml:103-112]() |
| **pip** | `requirements.txt` | Used for manylinux container jobs [/.github/actions/install-deps/action.yaml:115-123]() |
| **cargo** | `Cargo.lock` | Caches registry, index, and git databases [/.github/actions/install-deps/action.yaml:124-136]() |
| **ccache** | `ccache` / `sccache` | Caches C++ object files and Rust artifacts [/.github/actions/install-deps/action.yaml:137-145]() |

Sources: [.github/actions/install-deps/action.yaml:103-145]()

---

# Page: Data Processing Engine

# Data Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-js/test/js/group_rollup_mode.spec.js](rust/perspective-js/test/js/group_rollup_mode.spec.js)
- [rust/perspective-js/test/js/sort.spec.js](rust/perspective-js/test/js/sort.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_regressions.spec.js](rust/perspective-js/test/js/to_format/to_format_regressions.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_viewport.spec.js](rust/perspective-js/test/js/to_format/to_format_viewport.spec.js)
- [rust/perspective-server/cpp/perspective/src/cpp/column.cpp](rust/perspective-server/cpp/perspective/src/cpp/column.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/context_grouped_pkey.cpp](rust/perspective-server/cpp/perspective/src/cpp/context_grouped_pkey.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/context_one.cpp](rust/perspective-server/cpp/perspective/src/cpp/context_one.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/context_two.cpp](rust/perspective-server/cpp/perspective/src/cpp/context_two.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/context_unit.cpp](rust/perspective-server/cpp/perspective/src/cpp/context_unit.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp](rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp](rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/gnode_state.cpp](rust/perspective-server/cpp/perspective/src/cpp/gnode_state.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/residency.cpp](rust/perspective-server/cpp/perspective/src/cpp/residency.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/server.cpp](rust/perspective-server/cpp/perspective/src/cpp/server.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/table.cpp](rust/perspective-server/cpp/perspective/src/cpp/table.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/view.cpp](rust/perspective-server/cpp/perspective/src/cpp/view.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/context_common_decls.h](rust/perspective-server/cpp/perspective/src/include/perspective/context_common_decls.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/gnode.h](rust/perspective-server/cpp/perspective/src/include/perspective/gnode.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/gnode_state.h](rust/perspective-server/cpp/perspective/src/include/perspective/gnode_state.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/residency.h](rust/perspective-server/cpp/perspective/src/include/perspective/residency.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/server.h](rust/perspective-server/cpp/perspective/src/include/perspective/server.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/storage.h](rust/perspective-server/cpp/perspective/src/include/perspective/storage.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/table.h](rust/perspective-server/cpp/perspective/src/include/perspective/table.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h](rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view.h](rust/perspective-server/cpp/perspective/src/include/perspective/view.h)

</details>



The Data Processing Engine is the core C++ component responsible for in-memory data storage, transformation, and query execution in Perspective. This engine implements the fundamental operations for creating tables, generating views with aggregations and pivots, and processing data updates efficiently.

For information about the C++ build system and compilation, see [5.1 Build System and CMake](). For details on specific aggregation algorithms, see [5.4 Aggregation System](). For the Rust and JavaScript APIs that wrap this engine, see [7. Language Bindings]().

## Purpose and Scope

This document describes the core data processing engine implemented in C++, covering:

-   **Table**: The primary data container holding raw columnar data with a schema.
-   **View**: Filtered, aggregated, and pivoted projections of table data.
-   **Query Processing**: How operations like grouping, filtering, and sorting are executed.
-   **Update Mechanisms**: Append and partial update operations.
-   **Data Types**: Supported column types and their handling.
-   **Memory Management**: Columnar storage and efficient data access patterns.

The engine is compiled to multiple targets (WebAssembly, native Python extensions, native Rust) but maintains a single C++ implementation located in `rust/perspective-server/cpp/perspective/`.

## Core Data Structures

### Table and View Architecture

The following diagram associates natural language concepts with specific code entities used in the engine.

```mermaid
graph TB
    subgraph "Table Layer"
        TableData["t_data_table<br/>Raw columnar data<br/>Schema definition<br/>Primary key index"]:::code
        Schema["t_schema<br/>Column names<br/>t_dtype mapping"]:::code
        PKey["t_tscalar<br/>Enables partial updates<br/>via t_gnode::process"]:::code
        GNode["t_gnode<br/>Manages Table state<br/>Processes updates"]:::code
        GState["t_gstate<br/>Canonical dataset state<br/>PKey to row index mapping"]:::code
    end

    subgraph "View Layer"
        View["View<CTX_T><br/>Virtual projection<br/>Query configuration<br/>Update subscriptions"]:::code
        ViewConfig["t_view_config<br/>group_by: string[]<br/>split_by: string[]<br/>aggregates: t_aggspec[]"]:::code
        Context["t_ctx0 / t_ctx1 / t_ctx2<br/>Execution state<br/>Aggregation trees"]:::code
    end

    subgraph "Query Engine"
        GroupBy["t_stree<br/>Build aggregation trees<br/>Row path generation"]:::code
        Filter["t_filter<br/>Predicate evaluation<br/>t_mask generation"]:::code
        Sort["t_sortspec<br/>Result ordering<br/>Multi-key sorting"]:::code
    end

    TableData --> GNode
    Schema --> GNode
    PKey --> GState
    GNode --> GState
    GNode --> Context
    View --> Context
    ViewConfig --> View
    Context --> GroupBy
    Context --> Filter
    Context --> Sort
```
Sources: [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:53-66](), [rust/perspective-server/cpp/perspective/src/cpp/gnode_state.cpp:28-37](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:76-80](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:104-109](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:142-147](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:193-202](), [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:38-57](), [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:46-57]()

### Table

The `Table` (implemented as `Table` in C++ [rust/perspective-server/cpp/perspective/src/include/perspective/table.h:37]()) is the fundamental data structure that stores columnar data with a strongly-typed schema. Each table:

-   **Stores data in columnar format** for efficient compression and vectorized operations.
-   **Maintains a schema** mapping column names to data types (`t_dtype`).
-   **Optionally maintains a primary key index** for partial update support [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:43-54]().
-   **Tracks row insertion order** for operations like `first by index` and `last by index`.

Tables can be created from various formats, including JSON, CSV, and Apache Arrow.

| Creation Mode | Behavior | Use Case |
|---------------|----------|----------|
| From data | Schema inferred from first data batch | Immediate data loading |
| From schema | Empty table with predefined types | Streaming data ingestion |
| With index | Primary key column for partial updates | Mutable datasets |

The `Table` class manages a `t_gnode` instance [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:80-83]() which is the core processing unit for updates and context management. The `t_gnode` in turn holds a `t_gstate` [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:112-115]() which is the canonical representation of the dataset.

Sources: [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:38-57](), [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:80-83](), [rust/perspective-server/cpp/perspective/src/include/perspective/table.h:37](), [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:112-115]()

### View

A `View` (implemented as `View<CTX_T>` [rust/perspective-server/cpp/perspective/src/include/perspective/view.h:46]()) represents a virtual projection of table data with applied transformations. Views are configured through `t_view_config` [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:51]() and execute queries lazily when data is requested via methods like `to_arrow`, `to_rows`, `to_ndjson`, or `to_columns` [rust/perspective-server/cpp/perspective/src/include/perspective/server.h:156-215]().

```mermaid
graph LR
    subgraph "t_view_config"
        GroupByConfig["get_row_pivots()<br/>Row pivoting"]:::code
        SplitByConfig["get_column_pivots()<br/>Column pivoting"]:::code
        ColumnsConfig["get_columns()<br/>Visible columns"]:::code
        AggConfig["get_aggspecs()<br/>Column → Aggregate"]:::code
        FilterConfig["get_fterm()<br/>Predicate list"]:::code
        SortConfig["get_sortspec()<br/>Result ordering"]:::code
        ExprConfig["get_expressions()<br/>Computed columns"]:::code
    end

    subgraph "View Output"
        RowPath["__ROW_PATH__<br/>Hierarchical keys"]
        DataCols["Data Columns<br/>Aggregated values"]
        ExprSchema["expression_schema()<br/>Computed types"]:::code
    end

    GroupByConfig --> RowPath
    ExprConfig --> ExprSchema
    ColumnsConfig --> DataCols
    AggConfig --> DataCols
    FilterConfig --> RowPath
    SortConfig --> RowPath
```
Sources: [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:58-65](), [rust/perspective-server/cpp/perspective/src/include/perspective/server.h:156-215](), [rust/perspective-server/cpp/perspective/src/include/perspective/view.h:46]()

#### View Types

Views are categorized by their pivot configuration and are backed by different context classes:

| View Type | Configuration | Context |
|-----------|---------------|---------|
| Unit | No columns, no pivots | `t_ctxunit` [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-96]() |
| 0-sided | No pivots | `t_ctx0` [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:98-129]() |
| 1-sided | `group_by` only | `t_ctx1` [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:131-181]() |
| 2-sided | `group_by` + `split_by` | `t_ctx2` [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:183-229]() |
| Grouped PKey | `group_by` with `grouping_label_column` | `t_ctx_grouped_pkey` [rust/perspective-server/cpp/perspective/src/cpp/context_grouped_pkey.cpp:34-40]() |

The `make_context` template function [rust/perspective-server/cpp/perspective/src/include/perspective/server.h:131-137]() is responsible for instantiating the correct context type based on the `t_view_config`.

Sources: [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-229](), [rust/perspective-server/cpp/perspective/src/include/perspective/server.h:131-137](), [rust/perspective-server/cpp/perspective/src/cpp/context_grouped_pkey.cpp:34-40]()

## Query Processing Pipeline

### Execution Flow

The engine processes data through several stages to transform raw table rows into aggregated view results.

1.  **Input Port**: Data is received via `t_port` and managed by `t_gnode` [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:119-124]().
2.  **Flattening**: Input data is flattened into a `t_data_table` [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:140-141]().
3.  **Filter Stage**: Evaluates `t_filter` predicates against columns to build a `t_mask` of active rows [rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp:108-112]().
4.  **Expression Stage**: Executes ExprTk-based expressions to generate virtual columns. Each context (`t_ctx0`, `t_ctx1`, `t_ctx2`) maintains its own `t_expression_tables` [rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp:42-45]().
5.  **Group By Stage**: Builds aggregation trees (`t_stree`) within the context. Each unique combination of `group_by` values forms a node in the tree [rust/perspective-server/cpp/perspective/src/cpp/context_one.cpp:40-44]().
6.  **Split By Stage**: For `t_ctx2`, performs column pivoting, creating a separate column for each unique value in the `split_by` columns [rust/perspective-server/cpp/perspective/src/cpp/context_two.cpp:68-73]().
7.  **Sort Stage**: Applies `t_sortspec` to the resulting rows or columns. Supports multi-key sorting and "hidden" sorts [rust/perspective-server/cpp/perspective/src/cpp/context_one.cpp:98-100]().
8.  **Output Stage**: Applies windowing (`start_row`, `end_row`, `start_col`, `end_col`) and formats the data into JSON, Arrow, or CSV [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:249-252]().

```mermaid
sequenceDiagram
    participant User
    participant Table
    participant GNode
    participant Context
    participant Traversal
    participant AggregationTree

    User->>Table: update(data)
    Table->>GNode: send(port_id, data_table)
    GNode->>GNode: _process_table(port_id)
    GNode->>GNode: Flatten input data
    GNode->>GState: update_master_table()
    GNode->>Context: notify(flattened, delta, prev, curr, transitions, existed)
    Context->>Context: Calculate expression columns (t_expression_tables)
    Context->>Context: Apply filters (t_mask)
    Context->>Traversal: add/update/delete_row()
    Traversal->>AggregationTree: update_node_data()
    AggregationTree->>AggregationTree: Recalculate aggregates
    Context->>GNode: Signal update complete
    User->>View: get_data(start_row, end_row, start_col, end_col)
    View->>Context: get_data(start_row, end_row, start_col, end_col)
    Context->>Traversal: get_tree_index(row_idx)
    Traversal->>AggregationTree: get_value(node_idx)
    AggregationTree->>Context: Return aggregated values
    Context->>View: Return data
    View->>User: Return formatted data
```
Sources: [rust/perspective-server/cpp/perspective/src/cpp/context_one.cpp:40-44](), [rust/perspective-server/cpp/perspective/src/cpp/context_one.cpp:98-100](), [rust/perspective-server/cpp/perspective/src/cpp/context_two.cpp:68-73](), [rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp:42-45](), [rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp:108-112](), [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:119-124](), [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:140-141](), [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:249-252]()

## Data Types and Schema

### Supported Data Types

Perspective uses a strictly typed system for its columnar storage. The `t_dtype` enum defines these types.

| Type | `t_dtype` | Description | Example Values |
|------|-----------|-------------|----------------|
| `integer` | `DTYPE_INT32` | 32-bit signed integer | `1, -5, 1000` |
| `float` | `DTYPE_FLOAT64` | 64-bit floating point | `1.5, -3.14, NaN` |
| `string` | `DTYPE_STR` | UTF-8 text | `"abc", "hello"` |
| `boolean` | `DTYPE_BOOL` | True/false | `true, false` |
| `date` | `DTYPE_DATE` | Calendar date | `2019/01/03` |
| `datetime` | `DTYPE_DATETIME` | Date with time | `2019/07/25T09:00:00` |

Sources: [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:57-67]()

### Computed Columns (Expressions)

The engine integrates **ExprTk** to allow users to define new columns based on existing ones. Expressions are validated against the table schema before execution.

-   **Validation**: `Table::validate_expressions()` [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:138-144]() returns the expected schema or syntax errors.
-   **Type Inference**: The engine automatically determines the result type of an expression (e.g., `a + b` results in `float`) [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:184-195]().
-   **Isolation**: Each context stores its own expression columns in separate `t_data_table`s (`t_expression_tables`) to ensure isolation and prevent side effects between contexts [rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp:40-45]().

Sources: [rust/perspective-server/cpp/perspective/src/cpp/context_zero.cpp:40-45](), [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:138-144](), [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:184-195]()

## Update Mechanisms

Perspective is designed for high-frequency updates. When `table.update()` is called, the engine processes the new data and incrementally updates all dependent views.

-   **Append**: New rows are added to the end of columns.
-   **Partial Updates**: If an `index` is provided, rows with matching keys are overwritten in-place [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:43-54](). The `t_gnode` manages the `t_gstate`'s primary key mapping to efficiently locate and update rows [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:206-207]().
-   **Symmetric Arrow Updates**: Data can be round-tripped through Arrow format efficiently, including LZ4 compression support.

The `t_gnode::process()` method [rust/perspective-server/cpp/perspective/src/include/perspective/gnode.h:138]() is central to handling updates, reconciling new data with the existing `t_gstate`, and notifying contexts.

Sources: [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:206-207](), [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:43-54](), [rust/perspective-server/cpp/perspective/src/include/perspective/gnode.h:138]()

## Memory Management

### Columnar Storage and Arrow

The engine utilizes contiguous memory buffers for each column, managed by the `t_column` class [rust/perspective-server/cpp/perspective/src/include/perspective/column.h:15](). This layout is directly compatible with the **Apache Arrow** IPC format, allowing for zero-copy (or near zero-copy) data transfer between C++, Rust, and Python.

-   **Dictionary Encoding**: String columns are often dictionary-encoded during Arrow export to reduce payload size.
-   **Compression**: Supports LZ4 compression for Arrow buffers to optimize network/IPC transfer.
-   **Backing Store**: `t_data_table` can be configured with `BACKING_STORE_MEMORY` or `BACKING_STORE_DISK` [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:56-71](). When `BACKING_STORE_DISK` is used, column files are stored in a temporary directory, enabling larger-than-memory datasets.

Sources: [rust/perspective-server/cpp/perspective/src/cpp/gnode.cpp:56-71](), [rust/perspective-server/cpp/perspective/src/include/perspective/column.h:15]()

### Resource Lifecycle

Because the core engine is C++, manual resource management is required via the language bindings:
-   `Table::delete()`: Frees the underlying `t_gnode` and its associated `t_data_table` and buffers.
-   `View::~View()`: The `View` destructor [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:92-100]() unregisters its context (`t_ctx`) from the `t_pool` and `t_gnode`, allowing the context's memory to be reclaimed.

Sources: [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:92-100]()

---

# Page: Aggregation System

# Aggregation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/explanation/view/config/grouping_and_pivots.md](docs/md/explanation/view/config/grouping_and_pivots.md)
- [packages/viewer-charts/src/ts/webgl/context-manager.ts](packages/viewer-charts/src/ts/webgl/context-manager.ts)
- [packages/viewer-charts/test/ts/context-leak.spec.ts](packages/viewer-charts/test/ts/context-leak.spec.ts)
- [packages/viewer-charts/test/ts/helpers.ts](packages/viewer-charts/test/ts/helpers.ts)
- [packages/viewer-charts/test/ts/xy_symbols.spec.ts](packages/viewer-charts/test/ts/xy_symbols.spec.ts)
- [rust/perspective-client/src/rust/config/aggregates.rs](rust/perspective-client/src/rust/config/aggregates.rs)
- [rust/perspective-js/test/js/aggregates.spec.js](rust/perspective-js/test/js/aggregates.spec.js)
- [rust/perspective-python/perspective/tests/table/test_view.py](rust/perspective-python/perspective/tests/table/test_view.py)
- [rust/perspective-server/cmake/modules/SetupClangd.cmake](rust/perspective-server/cmake/modules/SetupClangd.cmake)
- [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp](rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/base.cpp](rust/perspective-server/cpp/perspective/src/cpp/base.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/config.cpp](rust/perspective-server/cpp/perspective/src/cpp/config.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/extract_aggregate.cpp](rust/perspective-server/cpp/perspective/src/cpp/extract_aggregate.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp](rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp](rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp](rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/base.h](rust/perspective-server/cpp/perspective/src/include/perspective/base.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/sparse_tree.h](rust/perspective-server/cpp/perspective/src/include/perspective/sparse_tree.h)

</details>



## Purpose and Scope

The Aggregation System defines how data is summarized when creating grouped or pivoted views in Perspective. When a `View` is configured with `group_by` or `split_by` parameters, aggregates determine how multiple data rows are combined into single summary values. This document covers the supported aggregate types, configuration syntax, implementation details in the C++ engine, and behavior with updates and null values.

For information about the overall View configuration structure, see [ViewConfig Structure](). For details about expression-based computed columns, see [Expression Language]().

---

## Overview

The Aggregation System operates as part of the View creation pipeline. When a user creates a View with grouping enabled:

1.  The `ViewConfig` specifies which aggregates to apply to which columns via the `aggregates` field.
2.  The aggregation engine groups rows according to `group_by` and `split_by` parameters.
3.  For each group, aggregate functions compute summary values for each column.
4.  Results are stored in a sparse tree structure and exposed through the View API.

### Data Flow and Entity Mapping

The following diagram maps natural language concepts to the specific code entities in the C++, Rust, and JavaScript layers.

Title: Aggregation System Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        Group["Grouping Logic"]
        Summary["Summary Value"]
        Pivot["Pivot/Split"]
        Expression["Expression Column"]
    end

    subgraph "Code Entity Space"
        Table["perspective::t_data_table"]
        View["perspective::t_view_config"]
        AggregateEnum["rust::Aggregate<br/>(aggregates.rs)"]
        AggList["proto::view_config::AggList"]
        t_stree["cpp::t_stree<br/>(sparse_tree.cpp)"]
        t_aggspec["cpp::t_aggspec<br/>(aggspec.cpp)"]
    end

    Group --> View
    Summary --> AggregateEnum
    Pivot --> View
    Expression --> View

    Table --> t_stree
    View -- "Configures" --> t_stree
    AggregateEnum -- "From/Into" --> AggList
    t_stree -- "Uses" --> t_aggspec
```

**Sources:**
- [rust/perspective-client/src/rust/config/aggregates.rs:20-25]()
- [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:78-94]()
- [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp:20-53]()
- [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:29-37]()

---

## Aggregate Configuration

Aggregates are specified in the `ViewConfig` as a mapping from column names to aggregate operations.

| Configuration Field | Type | Description |
| :--- | :--- | :--- |
| `aggregates` | `Map<string, Aggregate>` | Maps column name to aggregate function |
| `group_by` | `string[]` | Columns to group by (triggers aggregation) |
| `split_by` | `string[]` | Columns to pivot by (also uses aggregates) |
| `columns` | `string[]` | Visible columns (aggregates only apply to these) |

**JavaScript Usage Example:**
```javascript
const view = await table.view({
    group_by: ['z'],
    columns: ['y', 'z'],
    aggregates: {
        z: 'last',
        y: 'last'
    }
});
```

**Validation and Default Behavior:**
- **Validation**: The C++ `t_view_config::validate` function ensures that all aggregate columns and arguments exist in the schema or expression aliases [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp:83-137]().
- **Default Aggregates**: If not specified, Perspective defaults to `sum` for numeric columns and `count` for others [docs/md/explanation/view/config/grouping_and_pivots.md:172-179]().
- **Ordering**: Aggregates are processed in the order of the `columns` array [rust/perspective-js/test/js/aggregates.spec.js:144-165]().

**Sources:**
- [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp:83-137]()
- [rust/perspective-js/test/js/aggregates.spec.js:144-165]()
- [docs/md/explanation/view/config/grouping_and_pivots.md:172-179]()

---

## Aggregate Types

### Core Data Structures

The `Aggregate` enum in the Rust client represents the two forms of aggregate configuration.

Title: Aggregate Structure Implementation
```mermaid
classDiagram
    class Aggregate {
        <<enum>>
        +SingleAggregate(String)
        +MultiAggregate(String, Vec~String~)
    }

    class AggList {
        +aggregations: Vec~String~
    }

    Aggregate ..> AggList : "From<Aggregate>"
    AggList ..> Aggregate : "From<AggList>"

    note for Aggregate "Defined in rust/perspective-client/src/rust/config/aggregates.rs"
```

**Sources:**
- [rust/perspective-client/src/rust/config/aggregates.rs:20-25]()
- [rust/perspective-client/src/rust/config/aggregates.rs:51-81]()

### Supported Aggregate Operations

The C++ core defines a comprehensive set of aggregate types in `t_aggtype` [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:112-250]().

#### Statistical Aggregates
- `"sum"`: Total of the group's values [docs/md/explanation/view/config/grouping_and_pivots.md:231]().
- `"sum not null"`: Sum skipping `NaN` values [docs/md/explanation/view/config/grouping_and_pivots.md:232]().
- `"mean"` / `"avg"`: Arithmetic mean [rust/perspective-js/test/js/aggregates.spec.js:106-124]().
- `"variance"`: Population variance [rust/perspective-js/test/js/aggregates.spec.js:106-119]().
- `"stddev"`: Standard deviation [rust/perspective-js/test/js/aggregates.spec.js:121-123]().
- `"min"` / `"max"`: Minimum/Maximum value [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:198-201]().
- `"median"`: Median value [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:152]().

#### Counting and Selection
- `"count"`: Count of non-null rows [docs/md/explanation/view/config/grouping_and_pivots.md:178]().
- `"distinct count"`: Count of unique values [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:233]().
- `"first"`: First value by insertion order [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:170]().
- `"last"`: Last value by insertion order [rust/perspective-js/test/js/aggregates.spec.js:150-151]().
- `"dominant"`: Most frequent value, calculated in a single pass [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:42-68]().

#### Multi-Column Aggregates
- `"weighted mean"`: Mean weighted by another column [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:137]().
- `"max by"`: Picks value at the row with the maximum of a second column [rust/perspective-js/test/js/aggregates.spec.js:190-211]().

**Sources:**
- [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:117-250]()
- [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:42-68]()
- [docs/md/explanation/view/config/grouping_and_pivots.md:227-240]()
- [rust/perspective-js/test/js/aggregates.spec.js:106-124]()

---

## Single vs Multi Aggregates

### SingleAggregate
A simple aggregate specified as a string (e.g., `"sum"`). In Rust, this is `Aggregate::SingleAggregate(String)`. [rust/perspective-client/src/rust/config/aggregates.rs:23]()

### MultiAggregate
An aggregate that depends on additional columns, such as `"max by"`.
- **Parsing**: The Rust layer parses strings containing `" by "` to split the operation from the reference columns [rust/perspective-client/src/rust/config/aggregates.rs:29-38]().
- **Validation**: `t_view_config::validate` checks if the required column argument is provided for these types [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp:118-137]().

**Sources:**
- [rust/perspective-client/src/rust/config/aggregates.rs:27-39]()
- [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp:118-137]()

---

## Implementation Details

### C++ Core Aggregation (`t_stree`)

The core aggregation logic resides in the `t_stree` (Sparse Tree) class [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:78-94]().

- **Initialization**: `t_stree::init()` sets up the `m_aggregates` table, which is a `t_data_table` designed to store the computed aggregate values for each node in the tree [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:158-161]().
- **Node Management**: Nodes are stored in `m_nodes` [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:135](). The root node typically represents the "Grand Aggregate" [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:93]().
- **Phase 1 Building**: `build_strand_table_phase_1` processes row changes (pivots and aggregates) to determine if nodes need to be updated or created [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:192-211]().

Title: t_stree Data Flow
```mermaid
graph TD
    InputTable["Input t_data_table"] --> Pivots["Pivot Columns"]
    InputTable --> Aggs["Aggregate Columns"]
    
    Pivots --> Strand["Strand Building"]
    Aggs --> Strand
    
    Strand --> TreeNodes["m_nodes (t_tnode)"]
    Strand --> AggTable["m_aggregates (t_data_table)"]
    
    AggTable --> Output["View Results"]
```

**Sources:**
- [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:134-171]()
- [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:192-230]()

### Scalar Operations

Aggregations rely on `t_tscalar` for type-safe arithmetic. The system handles various numeric types (INT64, FLOAT64, etc.) by promoting them during calculation to avoid overflow [rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp:36-61]().

- **Numeric Check**: `is_numeric_type` identifies types capable of mathematical aggregation [rust/perspective-server/cpp/perspective/src/cpp/base.cpp:27-45]().
- **Size Metadata**: `get_dtype_size` provides the byte-width for memory allocation in the aggregate tables [rust/perspective-server/cpp/perspective/src/cpp/base.cpp:107-155]().

**Sources:**
- [rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp:36-61]()
- [rust/perspective-server/cpp/perspective/src/cpp/base.cpp:27-45]()
- [rust/perspective-server/cpp/perspective/src/cpp/base.cpp:107-155]()

### Serialization and Display
The Rust `Aggregate` implementation provides `Display` and `From` traits for seamless conversion between internal engine states, protobuf messages, and user-facing strings.

- **Display**: `SingleAggregate` prints the operation name. `MultiAggregate` prints `"{op} by {col1}, {col2}"`. [rust/perspective-client/src/rust/config/aggregates.rs:41-49]()
- **Protobuf**: When converting to `view_config::AggList`, a `MultiAggregate` is flattened into a vector where the second element is a comma-separated string of column names. [rust/perspective-client/src/rust/config/aggregates.rs:51-61]()

**Sources:**
- [rust/perspective-client/src/rust/config/aggregates.rs:41-81]()

---

# Page: Rust Layer

# Rust Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [examples/rust-axum/Cargo.toml](examples/rust-axum/Cargo.toml)
- [examples/rust-axum/package.json](examples/rust-axum/package.json)
- [rust/bundle/Cargo.toml](rust/bundle/Cargo.toml)
- [rust/bundle/main.rs](rust/bundle/main.rs)
- [rust/perspective-client/Cargo.toml](rust/perspective-client/Cargo.toml)
- [rust/perspective-js/Cargo.toml](rust/perspective-js/Cargo.toml)
- [rust/perspective-js/package.json](rust/perspective-js/package.json)
- [rust/perspective-python/Cargo.toml](rust/perspective-python/Cargo.toml)
- [rust/perspective-python/package.json](rust/perspective-python/package.json)
- [rust/perspective-python/perspective/__init__.py](rust/perspective-python/perspective/__init__.py)
- [rust/perspective-python/pyproject.toml](rust/perspective-python/pyproject.toml)
- [rust/perspective-server/Cargo.toml](rust/perspective-server/Cargo.toml)
- [rust/perspective-server/src/ffi.rs](rust/perspective-server/src/ffi.rs)
- [rust/perspective-server/src/lib.rs](rust/perspective-server/src/lib.rs)
- [rust/perspective-server/src/local_session.rs](rust/perspective-server/src/local_session.rs)
- [rust/perspective-viewer/Cargo.toml](rust/perspective-viewer/Cargo.toml)
- [rust/perspective-viewer/src/rust/config/viewer_config.rs](rust/perspective-viewer/src/rust/config/viewer_config.rs)
- [rust/perspective/Cargo.toml](rust/perspective/Cargo.toml)

</details>



The Rust Layer serves as the technical bridge between the high-performance C++ data engine and the target distribution environments (WebAssembly for browsers and native extensions for Python). It provides safe, type-safe abstractions over the C++ core and implements the core UI components using the Yew framework.

For details on the underlying engine, see [Core C++ Engine](#5). For the distribution-specific logic, see [JavaScript and WebAssembly Bindings](#7.1) and [Python Bindings](#7.2).

## Crate Architecture

The Rust codebase is organized as a workspace containing several specialized crates that build a layered API.

```mermaid
graph TD
    subgraph "Interface Layer"
        JS["perspective-js<br/>(WASM Bindings)"]
        PY["perspective-python<br/>(PyO3 Bindings)"]
        TOP["perspective<br/>(High-level Rust API)"]
    end

    subgraph "UI Layer"
        VIEWER["perspective-viewer<br/>(Yew UI & Custom Element)"]
    end

    subgraph "Service Layer"
        SERVER["perspective-server<br/>(C++ FFI & Session Mgmt)"]
    end

    subgraph "Core Layer"
        CLIENT["perspective-client<br/>(Types & Protobuf)"]
    end

    VIEWER --> CLIENT
    VIEWER --> JS
    JS --> CLIENT
    PY --> SERVER
    PY --> CLIENT
    SERVER --> CLIENT
    TOP --> SERVER
    TOP --> CLIENT
    
    subgraph "External"
        CPP["C++ Core Engine"]
    end
    
    SERVER -.-> CPP
```

**Sources:** [rust/perspective-client/Cargo.toml:13-102](), [rust/perspective-server/Cargo.toml:13-71](), [rust/perspective-viewer/Cargo.toml:13-180](), [rust/perspective-js/Cargo.toml:13-110](), [rust/perspective-python/Cargo.toml:13-89](), [rust/perspective/Cargo.toml:13-54]()

For a deep dive into crate dependencies and build orchestration, see [Crate Architecture](#6.1).

## perspective-client

The `perspective-client` crate is the "leaf" dependency of the Rust stack. It defines the universal data structures, the Protobuf-based wire protocol, and the client-side logic for interacting with a Perspective session.

- **Type Safety**: Defines the core API contracts and data models used across all bindings.
- **Serialization**: Uses `prost` [rust/perspective-client/Cargo.toml:90-93]() for Protobuf and `serde` [rust/perspective-client/Cargo.toml:83-83]() for JSON/Arrow metadata. It also supports `ts-rs` [rust/perspective-client/Cargo.toml:95-102]() for generating TypeScript definitions.
- **Memory Management**: Optionally integrates `talc` [rust/perspective-client/Cargo.toml:86-86]() via the `talc-allocator` feature [rust/perspective-client/Cargo.toml:52-54]() for enhanced runtime metrics.

For details on the client implementation and serialization, see [perspective-client](#6.2).

## perspective-server

The `perspective-server` crate hosts the C++ engine. It manages the lifecycle of engine objects and provides the FFI layer to manipulate them from Rust.

- **FFI**: Wraps the C++ core using `link-cplusplus` [rust/perspective-server/Cargo.toml:55-55]() and custom FFI bindings [rust/perspective-server/src/ffi.rs]().
- **Session Management**: Implements the `LocalSession` [rust/perspective-server/src/local_session.rs]() for in-process data manipulation.
- **Build System**: The `build.rs` [rust/perspective-server/Cargo.toml:23-23]() coordinates the C++ build, utilizing `cmake` [rust/perspective-server/Cargo.toml:42-42]() and `protobuf-src` [rust/perspective-server/Cargo.toml:45-45]().

For details on C++ integration and session hosting, see [perspective-server](#6.3).

## perspective-viewer Implementation

The `perspective-viewer` crate is a large-scale WebAssembly application built with the **Yew** framework [rust/perspective-viewer/Cargo.toml:118-118](). It provides the `<perspective-viewer>` Custom Element.

- **UI Components**: Implements the settings panel, column selectors, and status bars as reactive Yew components.
- **Async Handling**: Uses `async-lock` [rust/perspective-viewer/Cargo.toml:55-55]() for thread-safe rendering and `wasm-bindgen-futures` [rust/perspective-viewer/Cargo.toml:115-115]() for bridge async Rust to the JS event loop.
- **Web Bindings**: Heavily utilizes `web-sys` [rust/perspective-viewer/Cargo.toml:121-180]() to interact with Browser APIs like `ShadowRoot` [rust/perspective-viewer/Cargo.toml:174-176](), `IntersectionObserver`, and `Clipboard` [rust/perspective-viewer/Cargo.toml:128-128]().

For details on the UI architecture and rendering pipeline, see [perspective-viewer Implementation](#6.4).

## Cross-Language Support

The Rust layer is the primary vehicle for delivering Perspective to other ecosystems:

| Crate | Target Ecosystem | Primary Technology |
|-------|------------------|-------------------|
| `perspective-js` | JavaScript/TypeScript | `wasm-bindgen` [rust/perspective-js/Cargo.toml:96-98]() |
| `perspective-python` | Python/Data Science | `pyo3` [rust/perspective-python/Cargo.toml:72-76]() |
| `perspective` | Rust (Native) | `axum` [rust/perspective/Cargo.toml:43-43]() & `tokio` [rust/perspective/Cargo.toml:48-48]() |

### Binding Integration Diagram

```mermaid
graph LR
    subgraph "Python_Environment"
        PY_MOD["perspective-python<br/>(extension-module)"]
        PY_BIND["pyo3::Python"]
        PY_MOD --> PY_BIND
    end

    subgraph "Browser_Environment"
        JS_WASM["perspective-js<br/>(cdylib)"]
        W_BIND["wasm_bindgen"]
        JS_WASM --> W_BIND
    end

    PY_BIND --> SERVER["perspective-server"]
    W_BIND --> CLIENT["perspective-client"]
    SERVER --> CPP["libpsp.a / libpsp.so"]
```

**Sources:** [rust/perspective-python/Cargo.toml:50-52](), [rust/perspective-js/Cargo.toml:30-31](), [rust/perspective-js/package.json:1-35](), [rust/perspective-python/pyproject.toml:47-50]()

For information on how these bindings are surfaced to end-users, see [Language Bindings](#7).

---

# Page: Crate Architecture

# Crate Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [examples/rust-axum/Cargo.toml](examples/rust-axum/Cargo.toml)
- [examples/rust-axum/package.json](examples/rust-axum/package.json)
- [rust/bundle/Cargo.toml](rust/bundle/Cargo.toml)
- [rust/bundle/main.rs](rust/bundle/main.rs)
- [rust/lint/Cargo.toml](rust/lint/Cargo.toml)
- [rust/perspective-client/Cargo.toml](rust/perspective-client/Cargo.toml)
- [rust/perspective-js/Cargo.toml](rust/perspective-js/Cargo.toml)
- [rust/perspective-js/package.json](rust/perspective-js/package.json)
- [rust/perspective-python/Cargo.toml](rust/perspective-python/Cargo.toml)
- [rust/perspective-python/package.json](rust/perspective-python/package.json)
- [rust/perspective-python/perspective/__init__.py](rust/perspective-python/perspective/__init__.py)
- [rust/perspective-python/pyproject.toml](rust/perspective-python/pyproject.toml)
- [rust/perspective-server/Cargo.toml](rust/perspective-server/Cargo.toml)
- [rust/perspective-server/src/ffi.rs](rust/perspective-server/src/ffi.rs)
- [rust/perspective-server/src/lib.rs](rust/perspective-server/src/lib.rs)
- [rust/perspective-server/src/local_session.rs](rust/perspective-server/src/local_session.rs)
- [rust/perspective-viewer/Cargo.toml](rust/perspective-viewer/Cargo.toml)
- [rust/perspective-viewer/src/rust/config/viewer_config.rs](rust/perspective-viewer/src/rust/config/viewer_config.rs)
- [rust/perspective/Cargo.toml](rust/perspective/Cargo.toml)

</details>



This document describes the organization of Rust crates in the Perspective repository, their dependencies, compilation targets, and feature flags. The Rust layer provides type-safe wrappers around the C++ core engine and exposes Perspective functionality to multiple language ecosystems.

---

## Crate Organization

The Perspective Rust layer is organized into several primary crates, each with a distinct responsibility:

| Crate | Path | Purpose | Crate Type |
|-------|------|---------|------------|
| `perspective-client` | `rust/perspective-client/` | Core client-side data engine logic, Protobuf serialization, memory management | `rlib` |
| `perspective-server` | `rust/perspective-server/` | Server-side table hosting, session management, C++ FFI bindings | `rlib` |
| `perspective-js` | `rust/perspective-js/` | JavaScript/WebAssembly bindings via `wasm-bindgen` | `cdylib`, `rlib` |
| `perspective-viewer` | `rust/perspective-viewer/` | Yew-based viewer UI component | `cdylib`, `rlib` |
| `perspective-python` | `rust/perspective-python/` | Python bindings via PyO3 | `cdylib` |
| `perspective` | `rust/perspective/` | Top-level crate combining client and server for Rust-native usage | `rlib` |

**Sources:** [rust/perspective-client/Cargo.toml:13-31](), [rust/perspective-server/Cargo.toml:13-32](), [rust/perspective-js/Cargo.toml:13-32](), [rust/perspective-viewer/Cargo.toml:13-32](), [rust/perspective-python/Cargo.toml:13-38](), [rust/perspective/Cargo.toml:13-27]()

---

## Crate Dependency Graph

```mermaid
graph TB
    subgraph "Foundation Layer"
        client["perspective-client<br/>(rlib)<br/>Core data engine<br/>Protobuf types"]
    end
    
    subgraph "Server Layer"
        server["perspective-server<br/>(rlib)<br/>C++ FFI<br/>Session management"]
    end
    
    subgraph "Language Bindings"
        js["perspective-js<br/>(cdylib, rlib)<br/>wasm-bindgen<br/>@perspective-dev/client"]
        python["perspective-python<br/>(cdylib)<br/>PyO3<br/>perspective-python"]
        viewer["perspective-viewer<br/>(cdylib, rlib)<br/>Yew framework<br/>&lt;perspective-viewer&gt;"]
    end
    
    subgraph "Top-Level"
        perspective["perspective<br/>(rlib)<br/>Axum integration"]
    end
    
    subgraph "Examples"
        axum["rust-axum<br/>Example server"]
    end
    
    client --> server
    client --> js
    client --> viewer
    client --> python
    client --> perspective
    
    server --> python
    server --> perspective
    
    js --> viewer
    
    perspective --> axum
```

**Dependency Details:**

- `perspective-client` has no dependencies on other Perspective crates—it forms the foundation.
- `perspective-server` depends on `perspective-client` [rust/perspective-server/Cargo.toml:48]().
- `perspective-js` depends on `perspective-client` with the `sendable` feature [rust/perspective-js/Cargo.toml:66]().
- `perspective-viewer` depends on both `perspective-client` and `perspective-js` [rust/perspective-viewer/Cargo.toml:51-52]().
- `perspective-python` depends on both `perspective-client` and `perspective-server` [rust/perspective-python/Cargo.toml:61-62]().
- `perspective` (top-level) depends on both `perspective-client` and `perspective-server` [rust/perspective/Cargo.toml:40-41]().

**Sources:** [rust/perspective-client/Cargo.toml:67-85](), [rust/perspective-server/Cargo.toml:48](), [rust/perspective-js/Cargo.toml:66](), [rust/perspective-viewer/Cargo.toml:51-52](), [rust/perspective-python/Cargo.toml:61-62](), [rust/perspective/Cargo.toml:40-41]()

---

## perspective-client Crate

The `perspective-client` crate provides the core client-side data engine logic. It contains Protobuf-based serialization, type definitions, and the fundamental data structures used throughout Perspective.

### Key Characteristics

- **Crate Type:** `rlib` only [rust/perspective-client/Cargo.toml:57-58]().
- **Links:** `perspective_client` - declares linkage to C++ static library [rust/perspective-client/Cargo.toml:23]().
- **Primary Dependencies:**
  - `prost` (0.12.3) - Protobuf serialization [rust/perspective-client/Cargo.toml:90-93]().
  - `serde` with derive feature [rust/perspective-client/Cargo.toml:83]().
  - `indexmap` (2.2.6) with serde feature [rust/perspective-client/Cargo.toml:74]().
  - `arrow-array`, `arrow-ipc`, `arrow-schema` (57.3.0) [rust/perspective-client/Cargo.toml:68-71]().

### Feature Flags

| Feature | Purpose |
|---------|---------|
| `sendable` | Removes `Send` restriction from core `Future` traits for easier WASM integration [rust/perspective-client/Cargo.toml:38](). |
| `generate-proto` | Builds `proto.rs` from source via `protoc` [rust/perspective-client/Cargo.toml:42](). |
| `protobuf-src` | Builds protobuf from source [rust/perspective-client/Cargo.toml:46](). |
| `talc-allocator` | Uses `talc` as global allocator for enhanced runtime metrics [rust/perspective-client/Cargo.toml:54](). |

**Sources:** [rust/perspective-client/Cargo.toml:33-55](), [rust/perspective-client/Cargo.toml:67-94]()

---

## perspective-server Crate

The `perspective-server` crate implements server-side functionality including table hosting, session management, and C++ FFI bindings to the core engine.

### Key Characteristics

- **Crate Type:** `rlib` only [rust/perspective-server/Cargo.toml:69-71]().
- **Build Script:** Compiles C++ core engine via CMake [rust/perspective-server/Cargo.toml:23]().
- **Build Dependencies:**
  - `cmake` (0.1.58) - C++ build system [rust/perspective-server/Cargo.toml:42]().
  - `num_cpus` (1.15.0) - Parallel build configuration [rust/perspective-server/Cargo.toml:43]().

### C++ Integration

The server crate includes extensive C++ source files and CMake configuration:
- C++ source directory: `cpp/` [rust/perspective-server/Cargo.toml:28]().
- C++ headers: `include/` [rust/perspective-server/Cargo.toml:27]().
- CMake configuration: `cmake/` [rust/perspective-server/Cargo.toml:30]().

### Feature Flags

| Feature | Purpose |
|---------|---------|
| `external-cpp` | Uses external C++ build instead of building from included source [rust/perspective-server/Cargo.toml:36](). |
| `wasm-exceptions` | Enables WebAssembly exception handling [rust/perspective-server/Cargo.toml:37](). |
| `python` | Python-specific compilation settings [rust/perspective-server/Cargo.toml:38](). |

**Sources:** [rust/perspective-server/Cargo.toml:34-39](), [rust/perspective-server/Cargo.toml:41-71]()

---

## perspective-js Crate

The `perspective-js` crate provides JavaScript and WebAssembly bindings, compiling to the `@perspective-dev/client` npm package.

### Key Characteristics

- **Crate Type:** `cdylib` (for WASM) and `rlib` [rust/perspective-js/Cargo.toml:29-31]().
- **Primary Dependencies:**
  - `perspective-client` with `sendable` feature [rust/perspective-js/Cargo.toml:66]().
  - `wasm-bindgen` (=0.2.108) with `enable-interning` [rust/perspective-js/Cargo.toml:96-98]().
  - `web-sys` (0.3.85) - Browser API bindings [rust/perspective-js/Cargo.toml:100-110]().

### Feature Flags

| Feature | Purpose |
|---------|---------|
| `export-init` | Exports WASM initialization methods [rust/perspective-js/Cargo.toml:39](). |
| `external-cpp` | Builds from Perspective source tree rather than packaged copy [rust/perspective-js/Cargo.toml:44-47](). |
| `talc-allocator` | Uses `talc` allocator for enhanced runtime metrics [rust/perspective-js/Cargo.toml:51](). |

**Sources:** [rust/perspective-js/Cargo.toml:29-110]()

---

## perspective-viewer Crate

The `perspective-viewer` crate implements the Yew-based viewer UI component, compiling to the `<perspective-viewer>` custom element.

### Key Characteristics

- **Crate Type:** `cdylib` (for WASM) and `rlib` [rust/perspective-viewer/Cargo.toml:30-32]().
- **Build Script:** Processes CSS via `lightningcss` [rust/perspective-viewer/Cargo.toml:23], [rust/perspective-viewer/Cargo.toml:43]().

### Primary Dependencies

- **Data Engine:**
  - `perspective-client` (5.3.0) [rust/perspective-viewer/Cargo.toml:51]().
  - `perspective-js` (5.3.0) [rust/perspective-viewer/Cargo.toml:52]().
- **UI Framework:**
  - `yew` (0.23.0) with `csr` feature [rust/perspective-viewer/Cargo.toml:118]().
  - `web-sys` (0.3.85) with extensive browser API features [rust/perspective-viewer/Cargo.toml:121-180]().

**Sources:** [rust/perspective-viewer/Cargo.toml:34-180]()

---

## perspective-python Crate

The `perspective-python` crate provides Python bindings via PyO3, compiling to the `perspective-python` pip package.

### Key Characteristics

- **Crate Type:** `cdylib` only - Python extension module [rust/perspective-python/Cargo.toml:51-52]().
- **Build System:** Maturin (1.13.3+) [rust/perspective-python/pyproject.toml:14-15]().
- **Primary Dependencies:**
  - `perspective-client` (5.3.0) [rust/perspective-python/Cargo.toml:61]().
  - `perspective-server` (5.3.0) [rust/perspective-python/Cargo.toml:62]().
  - `pyo3` (0.25.1) with `experimental-async`, `extension-module`, `serde` [rust/perspective-python/Cargo.toml:72-76]().

**Sources:** [rust/perspective-python/Cargo.toml:13-89](), [rust/perspective-python/pyproject.toml:13-16]()

---

## perspective Crate (Top-Level)

The top-level `perspective` crate provides Rust-native usage with optional Axum integration.

### Feature Flags

| Feature | Purpose |
|---------|---------|
| `axum-ws` | Includes `tokio`, `axum`, and `futures` for WebSocket server [rust/perspective/Cargo.toml:31](). |
| `external-cpp` | Cascades `external-cpp` and protobuf features to dependencies [rust/perspective/Cargo.toml:32-36](). |

**Sources:** [rust/perspective/Cargo.toml:13-54]()

---

## Compilation Targets and Build Outputs

```mermaid
graph LR
    subgraph "Rust Crates"
        client_crate["perspective-client<br/>(rlib)"]
        server_crate["perspective-server<br/>(rlib)"]
        js_crate["perspective-js<br/>(cdylib + rlib)"]
        viewer_crate["perspective-viewer<br/>(cdylib + rlib)"]
        python_crate["perspective-python<br/>(cdylib)"]
    end
    
    subgraph "Compilation Targets"
        wasm["WebAssembly<br/>perspective.wasm"]
        python_ext["Python Extension<br/>perspective.*.so"]
        viewer_wasm["Viewer WASM<br/>perspective-viewer.wasm"]
    end
    
    subgraph "Published Artifacts"
        npm["NPM Package<br/>@perspective-dev/client"]
        pypi["PyPI Package<br/>perspective-python"]
        viewer_npm["NPM Package<br/>@perspective-dev/viewer"]
    end
    
    js_crate -->|Emscripten| wasm
    viewer_crate -->|Emscripten| viewer_wasm
    python_crate -->|Native| python_ext
    
    wasm --> npm
    viewer_wasm --> viewer_npm
    python_ext --> pypi
    
    client_crate -.->|linked into| wasm
    server_crate -.->|linked into| python_ext
```

### Build Process Details

**WebAssembly Compilation:**
- `perspective-js` compiles to `perspective.wasm` via Emscripten [rust/perspective-js/Cargo.toml:29-31]().
- Published as `@perspective-dev/client` [rust/perspective-js/package.json:2]().

**Python Extension Compilation:**
- `perspective-python` compiles to native extension via Maturin [rust/perspective-python/pyproject.toml:15]().
- Published as `perspective-python` on PyPI [rust/perspective-python/pyproject.toml:18]().

**Viewer Compilation:**
- `perspective-viewer` compiles to `perspective-viewer.wasm` [rust/perspective-viewer/Cargo.toml:30-32]().

---

## Version Synchronization

All Perspective crates maintain synchronized versions: `5.3.0` across the repository.

### Version Declaration Locations

| Crate | Version Declaration |
|-------|---------------------|
| `perspective-client` | [rust/perspective-client/Cargo.toml:15]() |
| `perspective-server` | [rust/perspective-server/Cargo.toml:15]() |
| `perspective-js` | [rust/perspective-js/Cargo.toml:15]() |
| `perspective-viewer` | [rust/perspective-viewer/Cargo.toml:15]() |
| `perspective-python` | [rust/perspective-python/Cargo.toml:15]() |
| `perspective` | [rust/perspective/Cargo.toml:15]() |

**Sources:** [rust/perspective-client/Cargo.toml:15](), [rust/perspective-server/Cargo.toml:15](), [rust/perspective-js/Cargo.toml:15](), [rust/perspective-viewer/Cargo.toml:15](), [rust/perspective-python/Cargo.toml:15](), [rust/perspective/Cargo.toml:15]()

---

# Page: perspective-client

# perspective-client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/package.json](rust/perspective-client/package.json)
- [rust/perspective-client/perspective.proto](rust/perspective-client/perspective.proto)
- [rust/perspective-client/src/rust/client.rs](rust/perspective-client/src/rust/client.rs)
- [rust/perspective-client/src/rust/lib.rs](rust/perspective-client/src/rust/lib.rs)
- [rust/perspective-client/src/rust/table.rs](rust/perspective-client/src/rust/table.rs)
- [rust/perspective-client/src/rust/utils/mod.rs](rust/perspective-client/src/rust/utils/mod.rs)
- [rust/perspective-client/src/rust/view.rs](rust/perspective-client/src/rust/view.rs)
- [rust/perspective-js/src/rust/client.rs](rust/perspective-js/src/rust/client.rs)
- [rust/perspective-js/src/rust/lib.rs](rust/perspective-js/src/rust/lib.rs)
- [rust/perspective-js/src/rust/table.rs](rust/perspective-js/src/rust/table.rs)
- [rust/perspective-js/src/rust/utils/errors.rs](rust/perspective-js/src/rust/utils/errors.rs)
- [rust/perspective-js/src/rust/view.rs](rust/perspective-js/src/rust/view.rs)
- [rust/perspective-js/src/ts/perspective.node.ts](rust/perspective-js/src/ts/perspective.node.ts)
- [rust/perspective-python/src/client/client_async.rs](rust/perspective-python/src/client/client_async.rs)
- [rust/perspective-python/src/client/client_sync.rs](rust/perspective-python/src/client/client_sync.rs)

</details>



## Purpose and Scope

The `perspective-client` crate is the foundational Rust library that provides type-safe access to Perspective's core data engine. It serves as the bridge between the C/C++ engine implementation and higher-level Rust APIs, handling data structure definitions, Protobuf-based serialization, memory management, and the core client-side data manipulation logic.

This page documents the internal architecture and implementation details of the `perspective-client` crate. It defines the `Table` and `View` abstractions used across all bindings (JavaScript, Python, and Rust).

**Sources:** [rust/perspective-client/src/rust/client.rs:12-37](), [rust/perspective-client/src/rust/table.rs:12-33](), [rust/perspective-client/src/rust/view.rs:12-35]()

## Position in the Architecture

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "Language Bindings Layer"
        PerspectiveJS["perspective-js<br/>(WASM Bindings)"]
        PerspectivePython["perspective-python<br/>(PyO3 Bindings)"]
        PerspectiveViewer["perspective-viewer<br/>(Yew UI)"]
    end
    
    subgraph "Core Rust Layer"
        PerspectiveClient["perspective-client<br/>• Table/View API<br/>• Protobuf Serialization<br/>• Memory Management<br/>• Type Safety"]
        PerspectiveServer["perspective-server<br/>• C++ Integration<br/>• Session Management"]
    end
    
    subgraph "Core Engine"
        CPPEngine["libpsp.a<br/>C++ Data Engine<br/>Apache Arrow<br/>ExprTK"]
        VirtualServer["VirtualServer<br/>DuckDB / ClickHouse / Polars"]
    end
    
    PerspectiveJS --> PerspectiveClient
    PerspectivePython --> PerspectiveClient
    PerspectiveViewer --> PerspectiveClient
    
    PerspectiveServer --> PerspectiveClient
    PerspectiveServer --> CPPEngine
    
    PerspectiveClient -.->|"Defines Protocol"| CPPEngine
    PerspectiveClient --> VirtualServer
    
    style PerspectiveClient stroke-width:3px
```

The `perspective-client` crate sits at the center of Perspective's Rust layer, consumed by all language bindings and UI components. It defines the protocol for communicating with the data engine and provides the primary API surface for table and view operations.

**Sources:** [rust/perspective-js/src/rust/client.rs:22-24](), [rust/perspective-python/src/client/client_async.rs:19-23](), [rust/perspective-js/src/rust/lib.rs:28-35]()

## Core Entities and Data Flow

### Client and Session Management

The `Client` struct represents a connection to a `Server`. It can be initialized with a callback for handling requests or bound to a local in-process server.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Client as "perspective_client::Client"
    participant Proto as "Protobuf Marshaller"
    participant Handler as "ClientHandler / Callback"

    App->>Client: table(data, options)
    Client->>Proto: Encode MakeTableReq
    Proto->>Handler: send_request(bytes)
    Handler-->>Proto: Receive bytes
    Proto-->>Client: Decode MakeTableResp
    Client-->>App: Return Table Object
```

**Key Code Entities:**
- `Client`: The main entry point for interacting with Perspective [rust/perspective-client/src/rust/client.rs:181-181]().
- `ClientHandler`: A trait for types that can send request bytes to a server [rust/perspective-client/src/rust/client.rs:181-186]().
- `ProxySession`: A bridge used in WASM to handle requests and responses via a generic interface [rust/perspective-js/src/rust/client.rs:71-71]().

**Sources:** [rust/perspective-client/src/rust/client.rs:180-186](), [rust/perspective-js/src/rust/client.rs:71-94]()

### Table and View Abstractions

#### Table

The `Table` struct represents a columnar data frame. It supports operations like creating new tables, updating data, and creating views.

```mermaid
classDiagram
    class Client {
        +table(data, options)
        +join(left, right, options)
    }
    class Table {
        +name: String
        +update(data, options)
        +delete(options)
        +view(config)
        +schema()
        +size()
    }
    class TableInitOptions {
        +name: Option<String>
        +format: Option<TableReadFormat>
        +index: Option<String>
        +limit: Option<u32>
        +page_to_disk: Option<bool>
    }
    class TableReadFormat {
        <<enum>>
        Csv
        JsonString
        ColumnsString
        Arrow
        Ndjson
    }

    Client --> Table : creates
    Table --> TableInitOptions : uses
    TableInitOptions --> TableReadFormat : uses
```

**Key Code Entities:**
- `Table`: Client-side representation of a Perspective table [rust/perspective-client/src/rust/table.rs:205-205]().
- `TableInitOptions`: Configuration for creating a new table [rust/perspective-client/src/rust/table.rs:72-111]().
- `TableReadFormat`: Enum defining supported data input formats [rust/perspective-client/src/rust/table.rs:38-53]().
- `UpdateOptions`: Configuration for updating a table [rust/perspective-client/src/rust/table.rs:189-192]().

**Sources:** [rust/perspective-client/src/rust/table.rs:38-205]()

#### View

The `View` struct represents a query on a `Table`'s dataset. It is "live" and updates incrementally as its parent `Table` changes.

```mermaid
classDiagram
    class Table {
        +view(config) View
    }
    class View {
        +name: String
        +column_paths(window)
        +dimensions()
        +to_arrow(window)
        +to_csv(window)
        +on_update(callback, options)
    }
    class ViewWindow {
        +start_row: Option<f64>
        +start_col: Option<f64>
        +end_row: Option<f64>
        +end_col: Option<f64>
        +formatted: Option<bool>
    }
    class OnUpdateOptions {
        +mode: Option<OnUpdateMode>
    }

    Table --> View : creates
    View --> ViewWindow : uses
    View --> OnUpdateOptions : uses
```

**Key Code Entities:**
- `View`: Client-side representation of a Perspective query [rust/perspective-client/src/rust/view.rs:159-159]().
- `ViewWindow`: Options for specifying a rectangular slice of data [rust/perspective-client/src/rust/view.rs:78-119]().
- `OnUpdateOptions`: Configuration for subscribing to view updates [rust/perspective-client/src/rust/view.rs:35-37]().
- `OnUpdateMode`: Defines how update data is provided (e.g., `Row` mode) [rust/perspective-client/src/rust/view.rs:46-50]().

**Sources:** [rust/perspective-client/src/rust/view.rs:35-159]()

## Memory Management and Metrics

### System Information

The client provides metadata about the engine runtime through the `SystemInfo` struct. This includes heap utilization for both the server and the client (if `trace-allocator` is enabled).

```rust
pub struct SystemInfo<T = u64> {
    pub heap_size: T,
    pub used_size: T,
    pub cpu_time: u32,
    pub cpu_time_epoch: u32,
    pub timestamp: Option<T>,
    pub client_heap: Option<T>,
    pub client_used: Option<T>,
}
```

**Sources:** [rust/perspective-client/src/rust/client.rs:41-69]()

## Protocol Serialization (Protobuf)

Perspective uses Google Protocol Buffers for all client-server communication. The `perspective.proto` file defines the structure of all requests and responses.

```mermaid
graph TD
    ClientReq[ClientReq] --> MakeTableReq
    ClientReq --> TableUpdateReq
    ClientReq --> TableMakeViewReq
    ClientReq --> ViewToArrowReq

    ClientResp[ClientResp] --> MakeTableResp
    ClientResp --> TableUpdateResp
    ClientResp --> ViewToArrowResp
    ClientResp --> ServerError
```

**Sources:** [rust/perspective-client/perspective.proto:116-162](), [rust/perspective-client/perspective.proto:165-211]()

## Language Bindings Integration

### JavaScript / WASM
In `perspective-js`, the `Client` and `View` structs are exported to JavaScript using `wasm_bindgen`. The implementation uses a `LocalPollLoop` to manage asynchronous message passing between the WASM module and the JavaScript host.

**Sources:** [rust/perspective-js/src/rust/client.rs:147-150](), [rust/perspective-js/src/rust/view.rs:73-74](), [rust/perspective-js/src/rust/client.rs:77-84]()

### Python / PyO3
The Python client provides both `Client` (synchronous) and `AsyncClient` (asynchronous) interfaces. The synchronous client uses `py_block_on` to wait for internal Rust futures while allowing the Python GIL to be released.

**Sources:** [rust/perspective-python/src/client/client_sync.rs:86-116](), [rust/perspective-python/src/client/client_async.rs:74-77](), [rust/perspective-python/src/client/client_sync.rs:65-72]()

---

# Page: perspective-server

# perspective-server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rust-axum/src/main.rs](examples/rust-axum/src/main.rs)
- [rust/perspective-js/test/js/group_rollup_mode.spec.js](rust/perspective-js/test/js/group_rollup_mode.spec.js)
- [rust/perspective-js/test/js/sort.spec.js](rust/perspective-js/test/js/sort.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_regressions.spec.js](rust/perspective-js/test/js/to_format/to_format_regressions.spec.js)
- [rust/perspective-js/test/js/to_format/to_format_viewport.spec.js](rust/perspective-js/test/js/to_format/to_format_viewport.spec.js)
- [rust/perspective-server/cpp/perspective/src/cpp/server.cpp](rust/perspective-server/cpp/perspective/src/cpp/server.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/table.cpp](rust/perspective-server/cpp/perspective/src/cpp/table.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/view.cpp](rust/perspective-server/cpp/perspective/src/cpp/view.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/table.h](rust/perspective-server/cpp/perspective/src/include/perspective/table.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h](rust/perspective-server/cpp/perspective/src/include/perspective/traversal.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view.h](rust/perspective-server/cpp/perspective/src/include/perspective/view.h)
- [rust/perspective-server/package.json](rust/perspective-server/package.json)
- [rust/perspective/src/lib.rs](rust/perspective/src/lib.rs)
- [rust/perspective/src/virtual_server.rs](rust/perspective/src/virtual_server.rs)

</details>



## Purpose and Scope

The `perspective-server` crate is a Rust library that provides server-side hosting capabilities for Perspective's C++ analytics engine. It serves as the critical bridge between the low-level C++ data processing core and high-level server implementations in Python and Rust. This crate handles C++ Foreign Function Interface (FFI) bindings, session management, and provides the foundation for hosting `Table` and `View` instances that can be accessed remotely via WebSocket protocols.

The server implementation is responsible for instantiating the C++ `ProtoServer` [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:69](), managing the lifecycle of `Table` and `View` objects, and translating between high-level configurations (like `ViewConfig`) and the low-level C++ contexts (`t_ctx0`, `t_ctx1`, `t_ctx2`) [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:98-220]().

**Sources:** [rust/perspective-server/package.json:1-22](), [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:69-220](), [rust/perspective/src/lib.rs:64-66]()

## Architecture Overview

The `perspective-server` crate occupies a crucial middle layer in Perspective's multi-language architecture. It directly wraps the C++ query engine and exposes server-side functionality to both Python bindings (via PyO3) and Rust server implementations (via native Rust).

```mermaid
graph TB
    subgraph "C++ Core (libpsp)"
        CPP_SERVER["ProtoServer<br/>server.cpp"]
        CTX_UNIT["t_ctxunit (Unit)<br/>context_unit.h"]
        CTX_0["t_ctx0 (0-sided)<br/>context_zero.h"]
        CTX_1["t_ctx1 (1-sided)<br/>context_one.h"]
        CTX_2["t_ctx2 (2-sided)<br/>context_two.h"]
    end
    
    subgraph "perspective-server (Rust)"
        FFI["ffi.rs<br/>FFI Bindings"]
        SERVER_API["lib.rs<br/>Server API"]
        LOCAL_SESSION["local_session.rs<br/>Session Logic"]
    end
    
    subgraph "Language Bindings"
        PY_SERVER["perspective-python<br/>Python Server"]
        RUST_CLIENT["perspective-client<br/>Rust Client"]
    end
    
    subgraph "Server Implementations"
        AXUM["Axum WebSocket Handler"]
        VIRTUAL["VirtualServer"]
    end
    
    CPP_SERVER -->|"FFI Calls"| FFI
    FFI --> SERVER_API
    SERVER_API --> LOCAL_SESSION
    
    SERVER_API --> PY_SERVER
    SERVER_API --> RUST_CLIENT
    
    RUST_CLIENT --> AXUM
    AXUM --> VIRTUAL
```

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:54-220](), [rust/perspective/src/lib.rs:64-66](), [rust/perspective/src/virtual_server.rs:28-49]()

## C++ Engine Integration

The `perspective-server` crate interfaces with the C++ query engine through FFI. This integration involves build-time compilation and runtime FFI function calls.

### Context Creation and Management
The C++ server implementation uses a template-based `make_context` function to instantiate the appropriate analytical context based on the user's `ViewConfig` [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-220]().

| Context Type | C++ Class | Usage | Source |
| :--- | :--- | :--- | :--- |
| **Unit** | `t_ctxunit` | Basic table view, no pivots | [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-96]() |
| **Zero-Sided** | `t_ctx0` | Filtered and sorted views | [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:98-129]() |
| **One-Sided** | `t_ctx1` | Row pivots (aggregations) | [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:131-181]() |
| **Two-Sided** | `t_ctx2` | Row and Column pivots | [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:183-220]() |

### View Lifecycle and Metadata
The `View` class in C++ encapsulates the interaction with these contexts. It tracks `m_row_offset` and `m_col_offset` to handle viewport calculations for different pivot modes [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:78-89](). When a `View` is destroyed, it calls `pool->unregister_context` to free engine resources [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:92-100]().

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/server.cpp:71-220](), [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:46-100](), [rust/perspective-server/cpp/perspective/src/include/perspective/view.h:44-54]()

## Table and GNode Management

The `Table` class acts as an orchestrator for the `t_pool` and `t_gnode` components [rust/perspective-server/cpp/perspective/src/include/perspective/table.h:35-42]().

### Data Loading Flow
1. **Initialization**: `Table::init` registers the `t_data_table` with the pool and creates a `t_gnode` if one doesn't exist [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:62-89]().
2. **Bulk Load**: `Table::init_bulk` provides a fast-path for initial data loading, skipping input port copies [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:91-111]().
3. **Expression Validation**: `Table::validate_expressions` checks user-provided expressions against the master table schema and the `t_expression_vocab` [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:137-200]().

```mermaid
graph LR
    subgraph "Table Class (table.cpp)"
        INIT["init()"]
        BULK["init_bulk()"]
        VAL["validate_expressions()"]
    end
    
    subgraph "Engine Core"
        POOL["t_pool"]
        GNODE["t_gnode"]
        SCHEMA["t_schema"]
    end
    
    INIT --> POOL
    INIT --> GNODE
    BULK --> GNODE
    VAL --> SCHEMA
```

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/table.cpp:62-200](), [rust/perspective-server/cpp/perspective/src/include/perspective/table.h:145-155]()

## Integration in Rust Servers (Axum)

The `perspective` crate provides an Axum integration that leverages `perspective-server`.

### WebSocket Message Loop
The `process_message_loop` function handles the full-duplex stream of binary messages between a client and a `VirtualServer` [rust/perspective/src/virtual_server.rs:28-49]().

1. **Processor Setup**: Creates a `VirtualServer` with a provided `handler` [rust/perspective/src/virtual_server.rs:33]().
2. **Message Handling**: Receives binary messages via `socket.recv()` [rust/perspective/src/virtual_server.rs:35-36]().
3. **Request Processing**: Calls `processor.handle_request(msg)` to generate a response [rust/perspective/src/virtual_server.rs:38]().
4. **Response Dispatch**: Sends the resulting binary response back to the client [rust/perspective/src/virtual_server.rs:37-39]().

### Custom WebSocket Handler
The `custom_websocket_handler` [rust/perspective/src/virtual_server.rs:60-79]() is a high-level utility for mounting Perspective onto an Axum route. It manages the connection lifecycle, logging "Connected" and "Disconnected" events for specific socket addresses [rust/perspective/src/virtual_server.rs:68-74]().

**Sources:** [rust/perspective/src/virtual_server.rs:28-79](), [rust/perspective/src/lib.rs:59-62]()

## Data Retrieval and Viewports

Perspective supports fine-grained data retrieval through viewports, which is essential for handling large datasets in the browser.

- **Column Names**: `View::column_names` and `View::column_names_range` provide metadata about the current view structure, handling interleaved hidden sort columns in 2-sided views [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:155-194]().
- **Data Slices**: `View::get_data` returns a `t_data_slice`, which contains the underlying data for a specific window defined by `start_row`, `end_row`, `start_col`, and `end_col` [rust/perspective-server/cpp/perspective/src/include/perspective/view.h:207-212]().
- **Serialization**: The server supports multiple output formats, including JSON via `to_rows` [rust/perspective-server/cpp/perspective/src/include/perspective/view.h:214-217]() and Arrow via the `arrow_writer.h` integration [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:15]().

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/view.cpp:155-194](), [rust/perspective-server/cpp/perspective/src/include/perspective/view.h:207-217]()

---

# Page: perspective-viewer Implementation

# perspective-viewer Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector.rs](rust/perspective-viewer/src/rust/components/column_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/mod.rs](rust/perspective-viewer/src/rust/components/containers/mod.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs)
- [rust/perspective-viewer/src/rust/components/containers/split_panel.rs](rust/perspective-viewer/src/rust/components/containers/split_panel.rs)
- [rust/perspective-viewer/src/rust/components/expression_editor.rs](rust/perspective-viewer/src/rust/components/expression_editor.rs)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/components/viewer.rs](rust/perspective-viewer/src/rust/components/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)

</details>



## Purpose and Scope

This document describes the Rust implementation of the `<perspective-viewer>` web component, which compiles to WebAssembly via the Yew framework. The implementation provides an interactive data visualization interface through a layered architecture: a Custom Element wrapper (`PerspectiveViewerElement`), a Yew-based reactive UI (`PerspectiveViewer`), session state management (`Session`), and plugin orchestration (`Renderer`).

**Related Documentation:**
- For Session internals, see page [Session Management](#6.4.1)
- For Renderer internals, see page [Renderer and Plugin Orchestration](#6.4.2)
- For Yew component details, see page [Yew UI Components](#6.4.3)
- For broader architecture, see page 3 (Architecture)
- For JavaScript/WASM bindings, see page 7.1 (JavaScript and WebAssembly Bindings)
- For plugin system, see page 8.3 (Plugin System)

## Architecture Overview

The `perspective-viewer` Rust implementation follows a layered architecture that separates web platform concerns from application logic. The entry point is the `lib.rs` file which handles Web Component registration.

### System Architecture Diagram
```mermaid
graph TB
    subgraph "Browser Environment"
        DOM["DOM / Custom Elements Registry"]
    end
    
    subgraph "Custom Element Layer"
        PVE["PerspectiveViewerElement<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160)"]
        SHADOW["Shadow DOM<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:205)"]
    end
    
    subgraph "Yew Application Layer"
        VIEWER["PerspectiveViewer Component<br/>(rust/perspective-viewer/src/rust/components/viewer.rs:71)"]
        PROPS["PerspectiveViewerProps<br/>(rust/perspective-viewer/src/rust/components/viewer.rs:52)"]
    end
    
    subgraph "State Management"
        SESSION["Session<br/>(rust/perspective-viewer/src/rust/session.rs:187)"]
        RENDERER["Renderer<br/>(rust/perspective-viewer/src/rust/renderer.rs:115)"]
        PRESENTATION["Presentation<br/>(rust/perspective-viewer/src/rust/presentation.rs)"]
        WORKSPACE["Workspace<br/>(rust/perspective-viewer/src/rust/workspace.rs)"]
    end
    
    subgraph "Core Components"
        PLUGIN_SEL["PluginSelector<br/>(rust/perspective-viewer/src/rust/components/plugin_selector.rs)"]
        COL_SEL["ColumnSelector<br/>(rust/perspective-viewer/src/rust/components/column_selector.rs:135)"]
        STATUS["StatusBar<br/>(rust/perspective-viewer/src/rust/components/status_bar.rs:103)"]
    end
    
    subgraph "Plugin System"
        PLUGIN_STORE["PluginStore<br/>(rust/perspective-viewer/src/rust/renderer/plugin_store.rs)"]
        ACTIVE_PLUGIN["JsPerspectiveViewerPlugin<br/>(rust/perspective-viewer/src/rust/js/plugin.rs)"]
        PLUGIN_REGISTRY["PLUGIN_REGISTRY<br/>(rust/perspective-viewer/src/rust/renderer/registry.rs)"]
    end
    
    DOM --> PVE
    PVE --> SHADOW
    SHADOW --> VIEWER
    VIEWER --> PROPS
    PROPS --> SESSION
    PROPS --> RENDERER
    PROPS --> PRESENTATION
    PROPS --> WORKSPACE
    
    VIEWER --> COL_SEL
    VIEWER --> STATUS
    
    RENDERER --> PLUGIN_STORE
    PLUGIN_STORE --> ACTIVE_PLUGIN
    ACTIVE_PLUGIN --> PLUGIN_REGISTRY
    
    SESSION --> VIEW["perspective_client::View"]
    VIEW --> TABLE["perspective_client::Table"]
```

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-205](), [rust/perspective-viewer/src/rust/components/viewer.rs:52-71](), [rust/perspective-viewer/src/rust/session.rs:187](), [rust/perspective-viewer/src/rust/renderer.rs:115](), [rust/perspective-viewer/src/rust/lib.rs:177-182]()

## Custom Element Layer

### PerspectiveViewerElement

The `PerspectiveViewerElement` struct [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160]() wraps the Yew application and implements the web component API. It is registered as `<perspective-viewer>` in the browser's custom elements registry via `bootstrap_web_components` [rust/perspective-viewer/src/rust/lib.rs:177-182]().

### Custom Element State Mapping
```mermaid
graph LR
    subgraph "PerspectiveViewerElement Fields"
        ELEM["elem: HtmlElement<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:163)"]
        ROOT["root: Root&lt;PerspectiveViewer&gt;<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:164)"]
        WORKSPACE["workspace: Workspace<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:162)"]
        PRESENTATION["presentation: Presentation<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:161)"]
        SUBS["_subscriptions: Rc&lt;[Subscription; 2]&gt;<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:168)"]
        CUSTOM_EVENT_SUBS["_custom_event_subs: Rc&lt;Vec&lt;Subscription&gt;&gt;<br/>(rust/perspective-viewer/src/rust/custom_elements/viewer.rs:169)"]
    end
    
    ELEM --> SHADOW["Shadow DOM"]
    ROOT --> YEW["Yew App Instance"]
    WORKSPACE --> PANELS["Multi-panel State"]
    CUSTOM_EVENT_SUBS --> CUSTOM_EVENTS["CustomEvent Dispatchers"]
```

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `load()` | Loads a Table or Client into the viewer | [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:213-214]() |
| `restore()` | Restores single-panel state from a config | [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:300-301]() |
| `restoreWorkspace()` | Restores multi-panel workspace configuration | [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:360-361]() |
| `resolve_panel()` | Resolves a PanelId to a Panel instance | [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:188-193]() |

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-361](), [rust/perspective-viewer/src/rust/lib.rs:177-182]()

## Yew Application Layer

The `PerspectiveViewer` component [rust/perspective-viewer/src/rust/components/viewer.rs:71]() is the root Yew component. It manages multi-panel orchestration via the `Workspace` and tracks active handles for the settings chrome.

**Key Message Types [rust/perspective-viewer/src/rust/components/viewer.rs:39-40]():**

| Message | Purpose |
|---------|---------|
| `PerspectiveViewerMsg::Reset` | Resets the viewer state (config, table, or expressions) |
| `PerspectiveViewerMsg::SetActivePanel` | Retargets active session/renderer handles |
| `PerspectiveViewerMsg::LayoutChanged` | Fired when the workspace panel set changes |
| `PerspectiveViewerMsg::UpdateSession` | Propagates session state changes to UI |

The component renders a complex layout using `SplitPanel` [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:148]() to manage the settings drawer and main visualization area. For details on UI rendering, see page [Yew UI Components](#6.4.3).

**Sources:** [rust/perspective-viewer/src/rust/components/viewer.rs:71-139](), [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:148]()

## Session Management Overview

The `Session` struct [rust/perspective-viewer/src/rust/session.rs:187]() manages the lifecycle of `Table` and `View` objects. It handles the "config-driven" pipeline where configuration changes trigger engine re-binds.

**Core Responsibilities:**
- Tracks the active `perspective_client::Table` and `perspective_client::View` [rust/perspective-viewer/src/rust/session.rs:111-112]().
- Maintains `SessionMetadata` [rust/perspective-viewer/src/rust/session/metadata.rs:35]() for schema and features.
- Publishes lifecycle events via `PubSub` channels like `table_loaded` and `view_created` [rust/perspective-viewer/src/rust/session.rs:56-64]().
- Manages in-flight config runs to drive the status indicator [rust/perspective-viewer/src/rust/session.rs:83-92]().

For detailed Session internals, see page [Session Management](#6.4.1).

**Sources:** [rust/perspective-viewer/src/rust/session.rs:53-187](), [rust/perspective-viewer/src/rust/session/metadata.rs:35-82]()

## Renderer and Plugin System Overview

The `Renderer` struct [rust/perspective-viewer/src/rust/renderer.rs:115]() manages the active visualization plugin and coordinates rendering operations.

**Core Responsibilities:**
- Wraps `RendererData` [rust/perspective-viewer/src/rust/renderer.rs:99]() which holds plugin selection and state.
- Uses a `DebounceMutex` [rust/perspective-viewer/src/rust/renderer.rs:101]() to lock drawing operations.
- Manages `RenderContext` [rust/perspective-viewer/src/rust/renderer.rs:79]() which pins engine handles for a plugin's draw call.
- Tracks `RenderLimits` [rust/perspective-viewer/src/rust/renderer.rs:42]() to notify the UI of data windowing.

For detailed Renderer internals, see page [Renderer and Plugin Orchestration](#6.4.2).

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:79-160]()

## Custom Events and External API

The implementation wires engine PubSub fanout to JavaScript `CustomEvent` dispatch. This is split into element-level and panel-level events [rust/perspective-viewer/src/rust/custom_events.rs:13-18]().

**Key Dispatched Events [rust/perspective-viewer/src/rust/custom_events.rs:35-176]():**
- `perspective-config-update`: Dispatched when a panel's configuration changes [rust/perspective-viewer/src/rust/custom_events.rs:147]().
- `perspective-toggle-column-settings`: Dispatched when the column settings sidebar is toggled [rust/perspective-viewer/src/rust/custom_events.rs:96]().
- `perspective-plugin-update`: Dispatched when the active plugin changes [rust/perspective-viewer/src/rust/custom_events.rs:131]().

**Sources:** [rust/perspective-viewer/src/rust/custom_events.rs:13-160]()

## Export and Clipboard Integration

The viewer provides built-in support for exporting data and copying to the clipboard:
- **Export Menu**: Managed by `ExportDropDownMenu` [rust/perspective-viewer/src/rust/components/status_bar.rs:21](), triggered via `StatusBarMsg::Export` [rust/perspective-viewer/src/rust/components/status_bar.rs:92]().
- **Copy Menu**: Managed by `CopyDropDownMenu` [rust/perspective-viewer/src/rust/components/status_bar.rs:20](), triggered via `StatusBarMsg::Copy` [rust/perspective-viewer/src/rust/components/status_bar.rs:93]().
- **Formatters**: The `ExpressionEditor` [rust/perspective-viewer/src/rust/components/expression_editor.rs:54]() and column selector components allow for deep configuration of data presentation.

**Sources:** [rust/perspective-viewer/src/rust/components/status_bar.rs:20-157](), [rust/perspective-viewer/src/rust/components/expression_editor.rs:54]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/config/view_config.rs](rust/perspective-viewer/src/rust/config/view_config.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/session/view_subscription.rs](rust/perspective-viewer/src/rust/session/view_subscription.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)

</details>



The `Session` component in `rust/perspective-viewer` serves as the principal interface between the UI and the Perspective data engine. It manages the lifecycle of `Table` and `View` objects, maintains view configuration state (`ViewConfig`), handles error conditions with reconnection support, and coordinates event notifications to UI components. The Session acts as a state coordinator that ensures consistent data flow between user interactions, the underlying C++ engine, and the rendered visualization.

For information about the Renderer component that manages plugin lifecycle and drawing operations, see [6.4.2](). For details on the overall viewer component architecture, see [6.4]().

## Architecture Overview

The Session system is implemented as a reference-counted smart pointer wrapping immutable and mutable state. This design enables shared ownership across the application while centralizing data management logic.

Title: Session Structure and State
```mermaid
graph TB
    subgraph "Session Smart Pointer Structure"
        Session["Session<br/>(Rc wrapper)"]
        SessionHandle["SessionHandle<br/>(Immutable state)"]
        SessionData["SessionData<br/>(RefCell - Mutable state)"]
    end
    
    subgraph "Immutable State (SessionHandle)"
        PubSubTable["table_updated: PubSub"]
        PubSubLoaded["table_loaded: PubSub"]
        PubSubUnloaded["table_unloaded: PubSub"]
        PubSubCreated["view_created: PubSub"]
        PubSubConfig["view_config_changed: PubSub"]
        PubSubTitle["title_changed: PubSub"]
        PubSubStatusIndicatorClicked["status_indicator_clicked: PubSub"]
        ColumnStats["column_stats: RefCell<HashMap<String, ColumnStats>>"]
        CachedConfig["cached_config: RefCell<Option<PtrEqRc<ViewConfig>>>"]
        CachedMetadata["cached_metadata: RefCell<Option<SessionMetadataRc>>"]
        RunStateChanged["run_state_changed: PubSub<u32>"]
        InFlightRuns["in_flight_config_runs: Cell<u32>"]
    end
    
    subgraph "Mutable State (SessionData)"
        Client["client: Option<perspective_client::Client>"]
        Table["table: Option&lt;perspective_client::Table&gt;"]
        Metadata["metadata: SessionMetadata"]
        OldConfig["old_config: Option&lt;ViewConfig&gt;"]
        Config["config: ViewConfig"]
        ViewSub["view_sub: Option&lt;ViewSubscription&gt;"]
        Stats["stats: Option&lt;ViewStats&gt;"]
        IsLoading["is_loading: bool"]
        IsClean["is_clean: bool"]
        IsPaused["is_paused: bool"]
        ErrorState["error: Option&lt;TableErrorState&gt;"]
        Title["title: Option<String>"]
        LoadGen["load_generation: Cell<u32>"]
    end
    
    Session --> SessionHandle
    SessionHandle --> SessionData
    SessionHandle --> PubSubTable
    SessionHandle --> PubSubLoaded
    SessionHandle --> PubSubUnloaded
    SessionHandle --> PubSubCreated
    SessionHandle --> PubSubConfig
    SessionHandle --> PubSubTitle
    SessionHandle --> RunStateChanged
    SessionData --> Client
    SessionData --> Table
    SessionData --> Metadata
    SessionData --> Config
    SessionData --> ViewSub
    SessionData --> Stats
```

**Sources:** [rust/perspective-viewer/src/rust/session.rs:53-105](), [rust/perspective-viewer/src/rust/session.rs:110-141]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `Session` | `Rc<SessionHandle>` | Reference-counted wrapper enabling shared ownership [rust/perspective-viewer/src/rust/session.rs:187-187]() |
| `SessionHandle` | Struct | Contains immutable PubSub event channels and cached state [rust/perspective-viewer/src/rust/session.rs:53-131]() |
| `SessionData` | Struct | Wrapped in `RefCell` for interior mutability of engine state [rust/perspective-viewer/src/rust/session.rs:110-158]() |
| `SessionMetadata` | Struct | Schema and column type information from the current table [rust/perspective-viewer/src/rust/session/metadata.rs:35-35]() |
| `ViewSubscription` | Struct | Manages view lifecycle, update callbacks, and stats [rust/perspective-viewer/src/rust/session/view_subscription.rs:48-50]() |
| `TableErrorState` | Struct | Encapsulates an `ApiError` with an optional `ReconnectCallback` [rust/perspective-viewer/src/rust/session.rs:159-160]() |
| `ViewStats` | Struct | Snapshot of table/view dimensions and aggregation state [rust/perspective-viewer/src/rust/session/view_subscription.rs:27-33]() |
| `ColumnStats` | Struct | Per-column numeric stats sourced from `View::get_min_max` [rust/perspective-viewer/src/rust/session.rs:47-49]() |

## State Management

The Session manages multiple layers of state with different lifecycles and mutability requirements. It uses a monotone `load_generation` counter to identify the latest load request and prevent stale async operations from clobbering newer state [rust/perspective-viewer/src/rust/session.rs:126-131]().

### Table and View Lifecycle

The Session coordinates the creation and destruction of Perspective `Table` and `View` objects. It ensures that old views are deleted before new ones are created. The `view_created` signal fires only when a new engine `View` is constructed [rust/perspective-viewer/src/rust/session.rs:64-64](), while `commit_reconciled` fires once per run that reconciled config against state [rust/perspective-viewer/src/rust/session.rs:72-72]().

Title: View Creation Sequence
```mermaid
sequenceDiagram
    participant UI as PerspectiveViewerElement
    participant Session as Session
    participant Table as perspective_client::Table
    participant ViewSub as ViewSubscription
    participant View as perspective_client::View
    
    UI->>Session: load(table_or_client)
    Session->>Session: begin_pending_load()
    Session->>Table: get_schema()
    Table-->>Session: Schema
    Session->>Session: metadata::from_table()
    Session->>Session: table_loaded.emit()
    
    UI->>Session: validate()
    Session->>Session: metadata.update_expressions()
    Session-->>UI: ValidSession guard
    
    UI->>Session: create_view()
    Session->>Table: view(config)
    Table-->>Session: View
    Session->>ViewSub: new(view, config, callbacks)
    ViewSub->>View: on_update(callback)
    View-->>ViewSub: callback_id
    ViewSub->>View: dimensions()
    View-->>ViewSub: ViewStats
    Session->>Session: view_created.emit()
```

**Sources:** [rust/perspective-viewer/src/rust/session.rs:267-300](), [rust/perspective-viewer/src/rust/session.rs:786-874](), [rust/perspective-viewer/src/rust/session/metadata.rs:77-89](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:107-146]()

### ViewConfig Validation

Before creating a View, the Session validates the `ViewConfig`. This involves checking column existence against `SessionMetadata` and validating expressions via the engine. 

The `SessionMetadata` object stores the `table_schema`, `view_schema`, and `expression_schema` [rust/perspective-viewer/src/rust/session/metadata.rs:65-73](). It provides methods like `get_column_table_type` to resolve column types across these different schemas [rust/perspective-viewer/src/rust/session/metadata.rs:207-217]().

**Sources:** [rust/perspective-viewer/src/rust/session/metadata.rs:1-170](), [rust/perspective-viewer/src/rust/session.rs:689-777]()

## Error Handling and Reconnection

The Session implements error handling with support for automatic reconnection. The `TableErrorState` struct encapsulates the error and an optional `ReconnectCallback` [rust/perspective-viewer/src/rust/session.rs:159-160](). When a table is errored, the session tracks this state to prevent invalid operations [rust/perspective-viewer/src/rust/session.rs:155-155]().

**Sources:** [rust/perspective-viewer/src/rust/session.rs:159-160](), [rust/perspective-viewer/src/rust/session.rs:332-359]()

## ViewSubscription Management

The `ViewSubscription` struct manages the Perspective `View` lifecycle. It uses a `LocalPollLoop` to handle update notifications from the engine [rust/perspective-viewer/src/rust/session/view_subscription.rs:125-131]().

Title: ViewSubscription Data Flow
```mermaid
graph TB
    subgraph "ViewSubscription (view_subscription.rs)"
        View["perspective_client::View"]
        Config["perspective_client::config::ViewConfig"]
        CallbackID["callback_id: Rc<Cell<u32>>"]
        OnStats["on_stats: Callback<ViewStats>"]
        OnUpdate["on_update: Option<Callback<()>>"]
    end
    
    subgraph "Event Handling"
        NewSubscription["new()"]
        OnViewUpdate["on_view_update()"]
        FetchDimensions["view.dimensions().await"]
        EmitStats["on_stats.emit(stats)"]
        InternalDelete["internal_delete()"]
    end
    
    NewSubscription --> View
    View -- "on_update event" --> OnViewUpdate
    OnViewUpdate --> FetchDimensions
    FetchDimensions --> EmitStats
    
    ViewSubscription -- "delete()" --> InternalDelete
    InternalDelete --> View
```

**Sources:** [rust/perspective-viewer/src/rust/session/view_subscription.rs:36-44](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:53-80](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:107-146]()

### ViewStats Structure

`ViewStats` provides a snapshot of the current view state:

| Field | Type | Purpose |
|-------|------|---------|
| `is_group_by` | `bool` | True if `group_by` is not empty [rust/perspective-viewer/src/rust/session/view_subscription.rs:74-74]() |
| `is_split_by` | `bool` | True if `split_by` is not empty [rust/perspective-viewer/src/rust/session/view_subscription.rs:75-75]() |
| `is_filtered` | `bool` | True if `virtual_rows != num_rows` [rust/perspective-viewer/src/rust/session/view_subscription.rs:73-73]() |
| `num_table_cells` | `Option<(u32, u32)>` | Table row/column count [rust/perspective-viewer/src/rust/session/view_subscription.rs:71-71]() |
| `num_view_cells` | `Option<(u32, u32)>` | View row/column count [rust/perspective-viewer/src/rust/session/view_subscription.rs:72-72]() |

**Sources:** [rust/perspective-viewer/src/rust/session/view_subscription.rs:27-33]()

## Configuration Operations

The Session provides methods for manipulating the `ViewConfig`. Updates are applied via `ViewConfigUpdate`. The `SessionHandle` tracks `in_flight_config_runs` to drive the "updating" spinner in the UI [rust/perspective-viewer/src/rust/session.rs:77-83]().

| Method | Purpose |
|--------|---------|
| `update_view_config` | Applies a `ViewConfigUpdate` [rust/perspective-viewer/src/rust/session.rs:595-609]() |
| `reset` | Resets state based on `ResetOptions` [rust/perspective-viewer/src/rust/session.rs:190-218]() |
| `set_title` | Updates the session title [rust/perspective-viewer/src/rust/session.rs:180-184]() |

**Sources:** [rust/perspective-viewer/src/rust/session.rs:180-218](), [rust/perspective-viewer/src/rust/session.rs:595-609]()

## Integration with Viewer Components

The Session is the source of truth for the `PerspectiveViewer` component. It is passed through `SessionProps` to child components like `StatusBar` [rust/perspective-viewer/src/rust/components/status_bar.rs:47-47]().

Title: Session Integration
```mermaid
graph TD
    subgraph "PerspectiveViewerElement (viewer.rs)"
        Elem["PerspectiveViewerElement"]
        S["Session"]
    end
    
    subgraph "Yew Components"
        V["PerspectiveViewer (Component)"]
        SB["StatusBar"]
    end
    
    Elem -- "root" --> V
    V -- "session_props" --> SB
    
    S -- "run_state_changed" --> SB:update_count
    S -- "title_changed" --> SB:title
```

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-170](), [rust/perspective-viewer/src/rust/components/status_bar.rs:37-77](), [rust/perspective-viewer/src/rust/session.rs:92-92]()

---

# Page: Renderer and Plugin Orchestration

# Renderer and Plugin Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/select.rs](rust/perspective-viewer/src/rust/components/containers/select.rs)
- [rust/perspective-viewer/src/rust/components/datetime_column_style.rs](rust/perspective-viewer/src/rust/components/datetime_column_style.rs)
- [rust/perspective-viewer/src/rust/components/modal.rs](rust/perspective-viewer/src/rust/components/modal.rs)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/components/string_column_style.rs](rust/perspective-viewer/src/rust/components/string_column_style.rs)
- [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs](rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/js/plugin.rs](rust/perspective-viewer/src/rust/js/plugin.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)
- [rust/perspective-viewer/src/ts/extensions.ts](rust/perspective-viewer/src/ts/extensions.ts)
- [rust/perspective-viewer/src/ts/perspective-viewer.ts](rust/perspective-viewer/src/ts/perspective-viewer.ts)
- [rust/perspective-viewer/src/ts/plugin.ts](rust/perspective-viewer/src/ts/plugin.ts)

</details>



## Purpose and Scope

This document describes the `Renderer` component and its role in managing visualization plugins within `perspective-viewer`. The `Renderer` is responsible for:

- Maintaining a registry of available plugins (e.g., Datagrid, D3FC charts) via `PluginStore`.
- Activating and deactivating plugins based on user selection or state restoration.
- Orchestrating the render cycle, including `draw` calls, `update` cycles, and `resize` operations.
- Calculating and enforcing `RenderLimits` for performance optimization.
- Synchronizing plugin operations with the underlying data `View`.

The `Renderer` is implemented as a smart pointer to `RendererData`, allowing it to be shared across the Yew component hierarchy and custom element lifecycle.

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:13-18](), [rust/perspective-viewer/src/rust/renderer.rs:98-159]()

---

## Architecture Overview

The `Renderer` acts as the intermediary between the `Session` (data state) and the plugin Custom Elements (visual state). It manages a `DebounceMutex` to ensure that render operations are serialized and non-overlapping.

### Core Entities and Relationships

```mermaid
classDiagram
    class Renderer {
        +Rc~RendererData~ 0
        +new(viewer_elem)
        +delete()
        +update(view)
        +restyle_all(view)
        +metadata() Rc~PluginStaticConfig~
        +is_chart() bool
        +can_render_column_styles() bool
    }
    class RendererData {
        +RefCell~RendererMutData~ plugin_data
        +DebounceMutex draw_lock
        +PubSub~JsPerspectiveViewerPlugin~ plugin_changed
        +PubSub~()~ style_changed
        +PubSub~()~ reset_changed
        +PubSub~Option~ViewWindow~~ selection_changed
        +PubSub~ColumnConfigMap~ column_style_changed
        +PubSub~serde_json::Map~String, serde_json::Value~~ plugin_config_changed
        +Cell~bool~ render_warning
        +RefCell~Option~Callback~RenderLimits~~~ on_render_limits_changed
    }
    class RendererMutData {
        +HtmlElement viewer_elem
        +Rc~PluginStaticConfig~ metadata
        +PluginStore plugin_store
        +Option~usize~ plugins_idx
        +MovingWindowRenderTimer timer
        +Option~ViewWindow~ selection
        +Option~usize~ pending_plugin
        +HashMap~String, PluginScopedConfig~ plugin_states
    }
    class PluginStore {
        +Vec~JsPerspectiveViewerPlugin~ plugins
        +HashMap~String, Vec~String~~ plugin_records
    }
    class JsPerspectiveViewerPlugin {
        <<interface>>
        +get_static_config(): PluginStaticConfig
        +column_style_config(view_type, group): any
        +draw(view): Promise~void~
        +update(view): Promise~void~
        +clear(): Promise~void~
        +resize(view): Promise~void~
        +restyle(): void
        +restore(config): void
        +delete(): void
        +supports_streaming(): boolean
    }
    class PluginStaticConfig {
        +name: String
        +category: Option~String~
        +select_mode: ColumnSelectMode
        +priority: Option~i32~
        +can_render_column_styles: bool
        +config_column_names: Vec~String~
        +min_config_columns: Option~u32~
    }
    class PluginScopedConfig {
        +columns: ColumnConfigMap
        +plugin: serde_json::Map~String, serde_json::Value~
    }

    Renderer *-- RendererData
    RendererData *-- RendererMutData
    RendererData *-- DebounceMutex
    RendererMutData *-- PluginStore
    RendererMutData *-- PluginStaticConfig
    RendererMutData *-- PluginScopedConfig
    PluginStore "1" *-- "n" JsPerspectiveViewerPlugin
    JsPerspectiveViewerPlugin -- PluginStaticConfig
```

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:99-160](), [rust/perspective-viewer/src/ts/plugin.ts:80-165](), [rust/perspective-viewer/src/rust/js/plugin.rs:120-140]()

### Component Roles

| Component | Role | File |
|-----------|------|------|
| `Renderer` | Principal interface for triggering renders and managing plugin state. | [rust/perspective-viewer/src/rust/renderer.rs:98-159]() |
| `PluginStore` | Manages the collection of registered plugins and their metadata. | [rust/perspective-viewer/src/rust/renderer/plugin_store.rs]() |
| `MovingWindowRenderTimer` | Tracks render durations to calculate adaptive throttling. | [rust/perspective-viewer/src/rust/renderer/render_timer.rs]() |
| `DebounceMutex` | Ensures mutually exclusive access to the plugin's draw/update methods. | [rust/perspective-viewer/src/rust/utils/debounce.rs]() |
| `PluginScopedConfig` | Stores per-plugin configuration, including column styles and plugin-specific settings. | [rust/perspective-viewer/src/rust/renderer.rs:43-43]() |
| `PluginStaticConfig` | Static metadata about a plugin, such as its name, category, and capabilities. | [rust/perspective-viewer/src/rust/config.rs:100-110]() |

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:43-46](), [rust/perspective-viewer/src/rust/config.rs:100-110]()

---

## Plugin Management

### Registration and Discovery

Plugins are registered globally via `registerPlugin`, which adds them to the `PLUGIN_REGISTRY`. The `Renderer` initializes its `PluginStore` by querying this registry. The `PLUGIN_REGISTRY` is a `thread_local!` static variable. Each record stores the plugin's tag name and its `PluginStaticConfig`.

```mermaid
sequenceDiagram
    participant JS as Global JS
    participant PR as PLUGIN_REGISTRY
    participant R as Renderer
    participant PS as PluginStore
    participant PD as PluginRecord

    JS->>PR: registerPlugin(name: &str)
    activate PR
    PR->>PR: register_plugin(name)
    PR->>PR: Add to internal Vec
    deactivate PR

    Note over R: On Renderer Initialization
    R->>PS: new()
    activate PS
    PS->>PR: plugins()
    activate PR
    PR-->>PS: Vec<JsPerspectiveViewerPlugin>
    deactivate PR
    PS-->>R: PluginStore
    deactivate PS
```

**Sources:** [rust/perspective-viewer/src/rust/lib.rs:125-130](), [rust/perspective-viewer/src/rust/renderer/registry.rs:45-50](), [rust/perspective-viewer/src/rust/renderer/plugin_store.rs:20-35]()

### Activation Lifecycle

When a plugin is selected (either via the `PluginSelector` UI or `restore()`), it enters a "pending" state. The `Renderer` must resolve requirements before final activation.

1.  **Pending Selection**: The `pending_plugin` index is set in `RendererMutData`.
2.  **Activation**: `apply_pending_plugin()` swaps the active plugin, updates `metadata` in `RendererMutData`, and notifies subscribers via `plugin_changed`.
3.  **DOM Attachment**: `activate_plugin()` ensures the plugin's Custom Element is attached to the `viewer_elem` in the Shadow DOM.

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:157-159](), [rust/perspective-viewer/src/rust/renderer/activate.rs:20-50]()

---

## Render Orchestration

### Draw vs. Update

The `Renderer` distinguishes between a full `draw` (initialization) and an `update` (incremental data changes).

-   **`draw(view)`**: Used for new views or plugin changes. It acquires a lock and calls the plugin's `draw()` method. Implementations may treat `draw` as a "new data shape" license to reset zoom/scroll state.
-   **`update(view)`**: Used for data updates on the same `View`. It uses `debounce()` on the `draw_lock`, applying adaptive throttling based on the `MovingWindowRenderTimer`.

**Sources:** [rust/perspective-viewer/src/rust/js/plugin.rs:72-83](), [rust/perspective-viewer/src/rust/renderer.rs:100-102]()

### Adaptive Throttling

The `MovingWindowRenderTimer` prevents the UI from becoming unresponsive during high-frequency updates. It calculates a "throttle" period based on the last few render durations. If a render takes significant time, subsequent updates may be delayed to maintain a consistent frame rate.

**Sources:** [rust/perspective-viewer/src/rust/renderer/render_timer.rs:20-45](), [rust/perspective-viewer/src/rust/renderer.rs:47-47]()

---

## Render Limits Calculation

To maintain performance with large datasets, the `Renderer` calculates `RenderLimits`. This determines whether a plugin should receive the full dataset or a virtualized window.

```mermaid
flowchart TD
    A["Renderer::draw/update"] --> B["calculate_render_limits()"]
    B --> C{"Plugin.supports_streaming()?"}
    C -- "No" --> D["Limit = Total Rows/Cols"]
    C -- "Yes" --> E["Limit = Visible Viewport Rows/Cols"]
    D --> F["Plugin.draw(view, limits)"]
    E --> F
    F --> G["Emit on_render_limits_changed"]
```

The limits are calculated in `limits.rs`. If the plugin reports a `render_warning` requirement, the viewer may display a performance warning if the data volume exceeds the plugin's efficient threshold. The `on_render_limits_changed` PubSub is used to notify components like `StatusBar` to display this warning.

**Sources:** [rust/perspective-viewer/src/rust/renderer/limits.rs:20-60](), [rust/perspective-viewer/src/rust/renderer.rs:137-138](), [rust/perspective-viewer/src/rust/renderer.rs:115-118]()

---

## UI Components and Orchestration

### PluginSelector

The `PluginSelector` Yew component renders the list of available plugins. It uses `PluginSelectorProps` to receive the current `plugin_name` and `available_plugins` list.

**Sources:** [rust/perspective-viewer/src/rust/components/plugin_selector.rs:19-29]()

### Custom Events

The system wires internal Rust/Yew state changes into standard DOM `CustomEvent` objects. This allows external JavaScript to react to viewer changes.

| Event Name | Trigger | Source PubSub |
|------------|---------|---------------|
| `perspective-plugin-update` | Plugin changed | `renderer.plugin_changed` |
| `perspective-config-update` | View/Viewer config changed | `session.view_created`, `session.commit_reconciled` |
| `perspective-toggle-settings` | Settings panel opened/closed | `presentation.settings_open_changed` |
| `perspective-toggle-column-settings` | Column settings panel toggled | `presentation.column_settings_open_changed` |
| `perspective-select` | Selection changed | `renderer.selection_changed` |
| `perspective-status-indicator-click` | Status indicator clicked | `session.status_indicator_clicked` |

**Sources:** [rust/perspective-viewer/src/rust/custom_events.rs:34-45](), [rust/perspective-viewer/src/rust/custom_events.rs:131-139](), [rust/perspective-viewer/src/rust/custom_events.rs:147-160]()

### Resizing Orchestration

Resizing is handled via `resize()` and `presize()`. `presize` is specifically used when opening or closing UI panels (like the Settings panel) to coordinate the animation with the plugin's internal layout logic. It uses a `DebounceSlot` and `GeometryCmd` to coalesce multiple resize requests.

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:56-70](), [rust/perspective-viewer/src/rust/renderer.rs:129-135]()

---

## Data Flow Summary

```mermaid
sequenceDiagram
    participant PV as PerspectiveViewerElement
    participant S as Session
    participant R as Renderer
    participant P as JsPerspectiveViewerPlugin
    
    PV->>S: load(table/client)
    S->>S: create_view()
    S->>S: view_created.emit()
    S->>R: update(view)
    activate R
    R->>R: draw_lock.debounce()
    Note over R: Wait for Throttle (if needed)
    R->>R: calculate_render_limits()
    R->>P: update(view)
    activate P
    P-->>R: Promise resolved
    deactivate P
    R->>R: timer.capture_time()
    R->>R: on_render_limits_changed.emit()
    deactivate R
```

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:158-170](), [rust/perspective-viewer/src/rust/session.rs:64-72](), [rust/perspective-viewer/src/rust/renderer.rs:101-104]()

---

# Page: Yew UI Components

# Yew UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/build.rs](rust/perspective-viewer/build.rs)
- [rust/perspective-viewer/src/rust/components/column_dropdown.rs](rust/perspective-viewer/src/rust/components/column_dropdown.rs)
- [rust/perspective-viewer/src/rust/components/column_selector.rs](rust/perspective-viewer/src/rust/components/column_selector.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/empty_column.rs](rust/perspective-viewer/src/rust/components/column_selector/empty_column.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/filter_column.rs](rust/perspective-viewer/src/rust/components/column_selector/filter_column.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs](rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/sort_column.rs](rust/perspective-viewer/src/rust/components/column_selector/sort_column.rs)
- [rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs](rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs)
- [rust/perspective-viewer/src/rust/components/containers/mod.rs](rust/perspective-viewer/src/rust/components/containers/mod.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs)
- [rust/perspective-viewer/src/rust/components/containers/split_panel.rs](rust/perspective-viewer/src/rust/components/containers/split_panel.rs)
- [rust/perspective-viewer/src/rust/components/expression_editor.rs](rust/perspective-viewer/src/rust/components/expression_editor.rs)
- [rust/perspective-viewer/src/rust/components/filter_dropdown.rs](rust/perspective-viewer/src/rust/components/filter_dropdown.rs)
- [rust/perspective-viewer/src/rust/components/form/code_editor.rs](rust/perspective-viewer/src/rust/components/form/code_editor.rs)
- [rust/perspective-viewer/src/rust/components/function_dropdown.rs](rust/perspective-viewer/src/rust/components/function_dropdown.rs)
- [rust/perspective-viewer/src/rust/components/style/mod.rs](rust/perspective-viewer/src/rust/components/style/mod.rs)
- [rust/perspective-viewer/src/rust/components/viewer.rs](rust/perspective-viewer/src/rust/components/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_elements/modal.rs](rust/perspective-viewer/src/rust/custom_elements/modal.rs)

</details>



This page documents the Yew-based user interface components that make up the `<perspective-viewer>` web component. These components are written in Rust using the Yew framework and compile to WebAssembly to provide the interactive configuration interface for Perspective visualizations.

For information about the underlying Renderer system that manages plugins, see [Renderer and Plugin Orchestration](6.4.2). For Session state management, see [6.4.1 Session Management]().

---

## Architecture Overview

The `<perspective-viewer>` UI is built as a hierarchy of Yew components that compile to WebAssembly. The root component orchestrates child components for plugin selection, column configuration, status display, and settings panels. The UI is integrated into the host element via a Shadow DOM to ensure style encapsulation.

### Component Hierarchy and Data Flow

```mermaid
graph TB
    PV["PerspectiveViewer (viewer.rs)"]
    SP["SplitPanel (split_panel.rs)"]
    CS["ColumnSelector (column_selector.rs)"]
    CFS["ConfigSelector (config_selector.rs)"]
    EE["ExpressionEditor (expression_editor.rs)"]
    DDL["DragDropList (dragdrop_list.rs)"]
    SCP["ScrollPanel (scroll_panel.rs)"]

    PV --> SP
    SP --> CS
    CS --> SCP
    CS --> CFS
    CFS --> DDL
    EE --> PV
    
    subgraph "Logic Links"
        Session["Session (SessionProps)"]
        Renderer["Renderer (RendererProps)"]
        Presentation["Presentation (PresentationProps)"]
    end

    Session -.-> PV
    Renderer -.-> PV
    Presentation -.-> PV
```

**Sources:** [rust/perspective-viewer/src/rust/components/viewer.rs:71-139](), [rust/perspective-viewer/src/rust/components/column_selector.rs:56-106]()

---

## Root Component: PerspectiveViewer

The `PerspectiveViewer` struct is the root Yew component. It manages top-level UI state and orchestrates child components through a message dispatch table defined in `msg.rs` and engine wiring in `wiring.rs`.

### Component State and Lifecycle
The component maintains handles to the active `Session` and `Renderer`, falling back to "empty" handles if no panels are active in the `Workspace` [rust/perspective-viewer/src/rust/components/viewer.rs:82-93]().

| Field | Type | Purpose |
|-------|------|---------|
| `active_session` | `Session` | Handle to the current data engine state [rust/perspective-viewer/src/rust/components/viewer.rs:85](). |
| `active_renderer` | `Renderer` | Handle to the current plugin/rendering state [rust/perspective-viewer/src/rust/components/viewer.rs:86](). |
| `session_props` | `SessionProps` | Value-semantic snapshot of session state for reactive rendering [rust/perspective-viewer/src/rust/components/viewer.rs:116](). |
| `settings_open` | `bool` | Toggle for the configuration sidebar [rust/perspective-viewer/src/rust/components/viewer.rs:100](). |
| `global_filters` | `Vec<Filter>` | Snapshot of filters applied across the workspace [rust/perspective-viewer/src/rust/components/viewer.rs:106](). |

**Sources:** [rust/perspective-viewer/src/rust/components/viewer.rs:71-139](), [rust/perspective-viewer/src/rust/components/viewer.rs:145-168]()

---

## Layout and Container Components

Perspective uses specialized containers to handle complex layout requirements like virtual scrolling and resizable panels.

### SplitPanel
The `SplitPanel` provides resizable sub-panels separated by a draggable divider. It supports a `deferred` mode where resizing does not apply pane sizes directly until the parent is ready, preventing geometry from outrunning content rendering [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:71-78]().

### ScrollPanel
The `ScrollPanel` implements virtual scrolling to handle long lists of columns efficiently. It calculates a `total_height` based on children's sizes and renders only the `content_window` visible in the viewport [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs:72-79](), [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs:196-205]().

**Sources:** [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:22-79](), [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs:95-104]()

---

## Configuration and Column Selectors

The UI allows users to configure the view through drag-and-drop lists and specific column selectors.

### ConfigSelector
The `ConfigSelector` manages pivots, filters, and sorts. It listens for drop events from the `Presentation` handle to update the `ViewConfig` [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs:103-110]().

| Sub-component | Role | Data Target |
|---------------|------|-------------|
| `PivotColumn` | Draggable pill for pivots | `DragTarget::GroupBy` / `SplitBy` [rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs:32](). |
| `FilterColumn` | Input and operator selector for filters | `DragTarget::Filter` [rust/perspective-viewer/src/rust/components/column_selector/filter_column.rs:77-81](). |
| `SortColumn` | Toggle for sort direction | `DragTarget::Sort` [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs:134-141](). |

### DragDropList
A generic component that manages lists of draggable items. It uses a `Freeze` message to lock the container width during `dragenter` to prevent layout thrashing when new items are previewed [rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs:159-178]().

**Sources:** [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs:79-90](), [rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs:104-126](), [rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs:94-108]()

---

## Expression Editor

The `ExpressionEditor` provides a syntax-highlighted `CodeEditor` for writing Perspective expressions.

### Validation Logic
1. **Input**: User typing triggers `ExpressionEditorMsg::SetExpr` [rust/perspective-viewer/src/rust/components/expression_editor.rs:90]().
2. **Async Validation**: The component calls `validate_expression` with a `validation_req_id` to handle out-of-order responses from the engine [rust/perspective-viewer/src/rust/components/expression_editor.rs:96-102]().
3. **Completion**: If `ValidateComplete` returns no error, the UI emits `on_validate(true)` and updates the session metadata [rust/perspective-viewer/src/rust/components/expression_editor.rs:104-128]().

### CodeEditor Implementation
The `CodeEditor` is a functional component that uses `MirroredTextarea` to overlay syntax-highlighted HTML on top of a transparent `textarea` [rust/perspective-viewer/src/rust/components/form/code_editor.rs:188-201](). It integrates a `FunctionDropDownPortal` for auto-suggestion [rust/perspective-viewer/src/rust/components/form/code_editor.rs:203-206]().

**Sources:** [rust/perspective-viewer/src/rust/components/expression_editor.rs:54-67](), [rust/perspective-viewer/src/rust/components/form/code_editor.rs:57-70]()

---

## Modal and Portal Integration

Perspective UI elements often need to "break out" of their parent containers (e.g., dropdowns, context menus).

### ModalElement
`ModalElement` wraps a Yew component in a Custom Element and attaches it to a `ShadowRoot` [rust/perspective-viewer/src/rust/custom_elements/modal.rs:64-75](). It provides methods to `open()` the modal relative to a target element, calculating the best position within the viewport [rust/perspective-viewer/src/rust/custom_elements/modal.rs:106-145]().

### FilterDropDown
The `FilterDropDownElement` manages the state for filter autocompletion. It fetches column values via `crate::queries::get_column_values` and notifies the UI to render the results in a `PortalModal` [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:104-131](), [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:219-224]().

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/modal.rs:44-57](), [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:37-43](), [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:181-183]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [examples/rust-axum/Cargo.toml](examples/rust-axum/Cargo.toml)
- [examples/rust-axum/package.json](examples/rust-axum/package.json)
- [rust/perspective-client/Cargo.toml](rust/perspective-client/Cargo.toml)
- [rust/perspective-client/perspective.proto](rust/perspective-client/perspective.proto)
- [rust/perspective-client/src/rust/client.rs](rust/perspective-client/src/rust/client.rs)
- [rust/perspective-client/src/rust/table.rs](rust/perspective-client/src/rust/table.rs)
- [rust/perspective-client/src/rust/utils/mod.rs](rust/perspective-client/src/rust/utils/mod.rs)
- [rust/perspective-client/src/rust/view.rs](rust/perspective-client/src/rust/view.rs)
- [rust/perspective-js/Cargo.toml](rust/perspective-js/Cargo.toml)
- [rust/perspective-js/package.json](rust/perspective-js/package.json)
- [rust/perspective-js/src/rust/client.rs](rust/perspective-js/src/rust/client.rs)
- [rust/perspective-js/src/ts/perspective.node.ts](rust/perspective-js/src/ts/perspective.node.ts)
- [rust/perspective-python/Cargo.toml](rust/perspective-python/Cargo.toml)
- [rust/perspective-python/package.json](rust/perspective-python/package.json)
- [rust/perspective-python/perspective/__init__.py](rust/perspective-python/perspective/__init__.py)
- [rust/perspective-python/pyproject.toml](rust/perspective-python/pyproject.toml)
- [rust/perspective-python/src/client/client_async.rs](rust/perspective-python/src/client/client_async.rs)
- [rust/perspective-python/src/client/client_sync.rs](rust/perspective-python/src/client/client_sync.rs)
- [rust/perspective-server/Cargo.toml](rust/perspective-server/Cargo.toml)
- [rust/perspective-viewer/Cargo.toml](rust/perspective-viewer/Cargo.toml)
- [rust/perspective/Cargo.toml](rust/perspective/Cargo.toml)

</details>



## Purpose and Scope

This document describes how Perspective's Rust layer is exposed to JavaScript and Python environments through language-specific bindings. The bindings enable the same C++ data engine to be used from multiple programming languages while maintaining a consistent API surface. For information about the C++ engine itself, see [Core C++ Engine](#5). For details about the Rust wrapper layer, see [Rust Layer](#6).

## Overview

Perspective uses Rust as a compilation and binding hub to expose the C++ engine to multiple language ecosystems. The architecture consists of:

1.  **`perspective-client`** - Shared Rust crate providing Protobuf serialization and client-side abstractions. [rust/perspective-client/Cargo.toml:14-31]()
2.  **`perspective-server`** - Rust crate with FFI bindings to the C++ engine. [rust/perspective-server/Cargo.toml:14-32]()
3.  **Language-specific binding crates**:
    *   **`perspective-js`** - Compiled to WebAssembly for JavaScript/browser environments. [rust/perspective-js/Cargo.toml:14-23]()
    *   **`perspective-python`** - Compiled to native extensions via PyO3 for Python. [rust/perspective-python/Cargo.toml:14-38]()

### Binding Architecture Flow

The following diagram illustrates the relationship between the core C++ engine, the intermediate Rust crates, and the final language-specific distributions.

```mermaid
graph TB
    subgraph "C++ Engine"
        CPP_ENGINE["C++ Data Engine"]
    end

    subgraph "Rust Foundation"
        P_SERVER["perspective-server"]
        P_CLIENT["perspective-client"]
    end

    subgraph "Language Bindings"
        P_JS["perspective-js"]
        P_PY["perspective-python"]
    end

    subgraph "Target Ecosystems"
        NPM["@perspective-dev/client (NPM)"]
        PYPI["perspective-python (PyPI)"]
    end

    CPP_ENGINE -->|"FFI"| P_SERVER
    P_SERVER --> P_JS
    P_SERVER --> P_PY
    
    P_CLIENT --> P_JS
    P_CLIENT --> P_PY
    
    P_JS -->|"wasm-bindgen"| NPM
    P_PY -->|"PyO3 / Maturin"| PYPI
```

**Sources:** [rust/perspective-client/Cargo.toml:51-52](), [rust/perspective-server/Cargo.toml:48](), [rust/perspective-js/Cargo.toml:66](), [rust/perspective-python/Cargo.toml:60-61]()

## Shared Foundation

Both language bindings depend on `perspective-client` and `perspective-server` crates, which provide common functionality:

| Component | Role | Key Types / Files |
| :--- | :--- | :--- |
| `perspective-client` | Protobuf serialization, configuration structures | `Table`, `View`, `perspective.proto` |
| `perspective-server` | FFI bindings to C++, Table/View implementations | `Server`, `Session`, `link-cplusplus` |

The `perspective-client` crate uses Protocol Buffers (`perspective.proto`) for cross-language serialization, ensuring that view configurations and data can be serialized consistently across JavaScript, Python, and the C++ engine. [rust/perspective-client/Cargo.toml:30-31]()

**Sources:** [rust/perspective-client/Cargo.toml:14-97](), [rust/perspective-server/Cargo.toml:14-71](), [rust/perspective-client/src/rust/client.rs:25-31]()

## 7.1 JavaScript and WebAssembly Bindings

The `perspective-js` crate compiles the Rust/C++ stack to WebAssembly, producing the `@perspective-dev/client` npm package. This package runs in both browser and Node.js environments. [rust/perspective-js/package.json:2-21]()

For details, see [JavaScript and WebAssembly Bindings](#7.1).

### Build and Features
The JavaScript binding uses `wasm-bindgen` to facilitate interop between Rust and JavaScript. [rust/perspective-js/Cargo.toml:96-98]() It supports feature flags like `talc-allocator` for memory metrics and `external-cpp` for development. [rust/perspective-js/Cargo.toml:49-56]()

### JavaScript Package Structure
The compiled package provides multiple entry points for different environments:
*   **Browser**: `dist/esm/perspective.js` [rust/perspective-js/package.json:33]()
*   **Node.js**: `dist/esm/perspective.node.js` [rust/perspective-js/package.json:28]()
*   **CDN**: `dist/cdn/perspective.js` [rust/perspective-js/package.json:23]()

**Sources:** [rust/perspective-js/Cargo.toml:1-110](), [rust/perspective-js/package.json:1-96]()

## 7.2 Python Bindings

The `perspective-python` crate uses PyO3 to create native Python extension modules. The build process is managed by Maturin, producing platform-specific wheels. [rust/perspective-python/pyproject.toml:13-15]()

For details, see [Python Bindings](#7.2).

### Python API Surface
The Python binding exposes a high-level API including `Table`, `View`, and `Server` classes. [rust/perspective-python/perspective/__init__.py:16-23]() It supports common data formats like `pandas.DataFrame`, `polars.DataFrame`, and Apache Arrow. [rust/perspective-python/perspective/__init__.py:113-120]()

### Python Entity Mapping

This diagram maps common Perspective concepts to their specific implementations within the `perspective-python` package.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_TABLE["Data Table"]
        NL_VIEW["Data View"]
        NL_ENGINE["Calculation Engine"]
        NL_WIDGET["UI Component"]
    end

    subgraph "Code Entity Space (perspective-python)"
        PY_TABLE["class Table"]
        PY_VIEW["class View"]
        PY_SERVER["class Server"]
        PY_ASYNC_SERVER["class AsyncServer"]
        PY_WIDGET["class PerspectiveWidget"]
    end

    NL_TABLE --> PY_TABLE
    NL_VIEW --> PY_VIEW
    NL_ENGINE --> PY_SERVER
    NL_ENGINE --> PY_ASYNC_SERVER
    NL_WIDGET --> PY_WIDGET
```

**Sources:** [rust/perspective-python/perspective/__init__.py:16-23](), [rust/perspective-python/perspective/__init__.py:78-81](), [rust/perspective-python/src/client/client_sync.rs:85-86]()

### Framework Integrations
`perspective-python` includes built-in handlers for popular web frameworks to host virtual tables:
*   `PerspectiveTornadoHandler` for Tornado. [rust/perspective-python/perspective/__init__.py:82-83]()
*   `PerspectiveStarletteHandler` for Starlette/FastAPI. [rust/perspective-python/perspective/__init__.py:84-86]()
*   `PerspectiveAIOHTTPHandler` for AIOHTTP. [rust/perspective-python/perspective/__init__.py:87-88]()

**Sources:** [rust/perspective-python/Cargo.toml:1-89](), [rust/perspective-python/perspective/__init__.py:1-175](), [rust/perspective-python/pyproject.toml:1-65]()

---

# Page: JavaScript and WebAssembly Bindings

# JavaScript and WebAssembly Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/how_to/javascript/importing.md](docs/md/how_to/javascript/importing.md)
- [rust/perspective-client/src/rust/lib.rs](rust/perspective-client/src/rust/lib.rs)
- [rust/perspective-client/src/rust/session.rs](rust/perspective-client/src/rust/session.rs)
- [rust/perspective-js/src/rust/lib.rs](rust/perspective-js/src/rust/lib.rs)
- [rust/perspective-js/src/rust/table.rs](rust/perspective-js/src/rust/table.rs)
- [rust/perspective-js/src/rust/utils/console_logger.rs](rust/perspective-js/src/rust/utils/console_logger.rs)
- [rust/perspective-js/src/rust/utils/errors.rs](rust/perspective-js/src/rust/utils/errors.rs)
- [rust/perspective-js/src/rust/view.rs](rust/perspective-js/src/rust/view.rs)
- [rust/perspective-js/src/ts/perspective.browser.ts](rust/perspective-js/src/ts/perspective.browser.ts)
- [rust/perspective-js/src/ts/perspective.cdn.ts](rust/perspective-js/src/ts/perspective.cdn.ts)
- [rust/perspective-js/src/ts/wasm/browser.ts](rust/perspective-js/src/ts/wasm/browser.ts)
- [rust/perspective-js/src/ts/wasm/engine.ts](rust/perspective-js/src/ts/wasm/engine.ts)
- [rust/perspective-js/src/ts/wasm/features.ts](rust/perspective-js/src/ts/wasm/features.ts)
- [rust/perspective-js/test/js/multi_server.spec.js](rust/perspective-js/test/js/multi_server.spec.js)
- [rust/perspective-js/test/js/wasm64.spec.js](rust/perspective-js/test/js/wasm64.spec.js)
- [rust/perspective-js/test/js/workers.spec.js](rust/perspective-js/test/js/workers.spec.js)
- [rust/perspective-server/build.mjs](rust/perspective-server/build.mjs)

</details>



## Purpose and Scope

This document describes the JavaScript and WebAssembly bindings for Perspective, specifically the `perspective-js` Rust crate (published as `@perspective-dev/client` on NPM). This page covers:

- The Rust-to-WebAssembly compilation pipeline using `wasm-bindgen`
- Integration with the C++ core engine via Emscripten
- NPM package structure and build artifacts
- Features and configuration options for different deployment scenarios
- Memory64 (wasm64) support and WebAssembly initialization strategies

For information about the Python language bindings, see [7.2 Python Bindings](). For details on the underlying Rust client crate that provides the core data structures, see [6.2 perspective-client](). For the viewer component implementation, see [6.4 perspective-viewer Implementation]().

**Sources:** [rust/perspective-js/package.json:1-96](), [rust/perspective-js/src/rust/lib.rs:13-35]()

---

## Architecture Overview

The JavaScript bindings provide a WebAssembly-based implementation of Perspective that runs in web browsers and Node.js. The architecture consists of multiple compilation layers that transform C++ and Rust code into WebAssembly modules accessible from JavaScript.

**Compilation Pipeline: C++ → Rust → WebAssembly → JavaScript**

```mermaid
graph TB
    subgraph "C++ Layer"
        CPP["C++ Core Engine<br/>Data Processing<br/>Apache Arrow<br/>ExprTK"]
    end

    subgraph "Rust Layer"
        Client["perspective-client crate<br/>Client/Table/View API<br/>Protobuf Serialization<br/>Type-safe wrappers"]
    end

    subgraph "WASM Bindings Layer"
        PerspJS["perspective-js crate<br/>rust/perspective-js/<br/>WASM bindings<br/>JS API surface"]
    end

    subgraph "JavaScript Layer"
        NPM["@perspective-dev/client<br/>NPM package<br/>Browser & Node.js support"]
        Types["TypeScript Definitions<br/>perspective.browser.d.ts<br/>perspective.node.d.ts"]
    end

    subgraph "Build Tools"
        WasmBindgen["wasm-bindgen<br/>Rust/JS FFI<br/>Type conversions"]
        Emscripten["Emscripten<br/>C++ to WASM"]
        TsRs["ts-rs<br/>TypeScript generation"]
    end

    CPP -->|"Static library"| Client
    Client -->|"Rust dependency"| PerspJS
    PerspJS -->|"wasm-bindgen"| WasmBindgen
    CPP -->|"Emscripten"| Emscripten
    Emscripten -->|"perspective.wasm"| NPM
    WasmBindgen -->|"JS glue code"| NPM
    PerspJS -->|"ts-rs"| TsRs
    TsRs --> Types
    Types --> NPM
```

**Sources:** [rust/perspective-js/package.json:1-96](), [rust/perspective-client/src/rust/lib.rs:13-30]()

---

## Crate Structure and Bindings implementation

The `perspective-js` crate is located at [rust/perspective-js/]() and serves as the WebAssembly binding layer. It uses `wasm-bindgen` to export the Rust `Client`, `Table`, and `View` structs to JavaScript.

### Key Rust-to-JS Mappings

| Rust Struct | JS Export | Purpose |
|:---|:---|:---|
| `Client` | `Client` | Primary entry point for creating tables and managing connections [rust/perspective-js/src/rust/lib.rs:40]() |
| `Table` | `Table` | Columnar data frame with update/delete capabilities [rust/perspective-js/src/rust/table.rs:27]() |
| `View` | `View` | Query and serialization interface for a Table [rust/perspective-js/src/rust/view.rs:74]() |
| `VirtualServer` | `VirtualServer` | Interface for remote/virtual data sources [rust/perspective-js/src/rust/lib.rs:45]() |

### Memory Management and Serialization
Perspective uses `serde-wasm-bindgen` and `JsValueSerdeExt` to efficiently pass complex configuration objects (like `ViewConfig`) between the JavaScript heap and the Rust/WASM linear memory [rust/perspective-js/src/rust/view.rs:103-107]().

For high-performance data transfer (e.g., `to_arrow`), the bindings use `Uint8Array` or `ArrayBuffer` directly to avoid serialization overhead [rust/perspective-js/src/ts/wasm/engine.ts:209-223]().

**Sources:** [rust/perspective-js/src/rust/lib.rs:28-45](), [rust/perspective-js/src/rust/table.rs:25-35](), [rust/perspective-js/src/rust/view.rs:59-82](), [rust/perspective-js/src/rust/utils/mod.rs:1-32]()

---

## WebAssembly Compilation and Initialization

The build process for the WebAssembly binary is orchestrated by a custom build script [rust/perspective-server/build.mjs:1-127]().

### The Multi-Bitness Strategy (Wasm32 vs Wasm64)
Perspective supports both standard 32-bit WebAssembly and 64-bit WebAssembly (Memory64).
- **Wasm32**: Default, 4GB heap limit.
- **Wasm64**: Opt-in, 16GB heap limit, requires browser support for `memory64` [rust/perspective-js/src/ts/perspective.browser.ts:49-56]().

### Server Initialization Flow
The `init_server` function manages the selection and loading of the WASM binary [rust/perspective-js/src/ts/perspective.browser.ts:186-218]().

```mermaid
graph TD
    Start["init_server(source)"] --> Probe["host_supports_memory64()"]
    Probe --> Selection{"Select Binary"}
    Selection -->|"wasm64 supported"| W64["Materialize Wasm64"]
    Selection -->|"fallback/default"| W32["Materialize Wasm32"]
    W64 --> Stage0{"Stage 0 Decompression?"}
    W32 --> Stage0
    Stage0 -->|"Yes"| Load0["load_wasm_stage_0()"]
    Stage0 -->|"No"| Direct["Return ArrayBuffer"]
    Load0 --> Ready["WASM Module Ready"]
    Direct --> Ready
```

**Sources:** [rust/perspective-js/src/ts/perspective.browser.ts:186-218](), [rust/perspective-js/src/ts/perspective.browser.ts:118-156](), [rust/perspective-server/build.mjs:87-123]()

---

## The Messaging Layer (PerspectiveServer)

Because Perspective often runs in a Web Worker, it uses a message-passing architecture. The `PerspectiveServer` class in JavaScript acts as a host for the WASM engine.

### Data Flow: Request/Response

1.  **Request**: JavaScript calls `client.table()`.
2.  **Serialization**: The request is serialized to Protobuf via the `perspective-client` crate.
3.  **Transport**: The bytes are sent via `postMessage` to the worker [rust/perspective-js/src/ts/wasm/browser.ts:94-98]().
4.  **Execution**: `PerspectiveSession.handle_request` receives the bytes, allocates WASM memory, and calls `_psp_handle_request` [rust/perspective-js/src/ts/wasm/engine.ts:154-185]().
5.  **Response**: The engine writes results to a buffer, which is then decoded and sent back to the client [rust/perspective-js/src/ts/wasm/engine.ts:174-176]().

### Async Locking
Since the underlying C++ engine is not thread-safe for concurrent calls from JS, a server-wide FIFO async mutex (`AsyncLock`) ensures that requests are processed sequentially [rust/perspective-js/src/ts/wasm/engine.ts:28-39]().

**Sources:** [rust/perspective-js/src/ts/wasm/engine.ts:88-142](), [rust/perspective-js/src/ts/wasm/engine.ts:144-207](), [rust/perspective-js/src/ts/wasm/browser.ts:70-114]()

---

## NPM Package Structure and Importing

The `@perspective-dev/client` package provides multiple build targets to support different bundling environments [docs/md/how_to/javascript/importing.md:1-189]().

### Distribution Folders
- `dist/wasm/`: Contains the raw `.wasm` binaries (`perspective-server.wasm` and `perspective-server.memory64.wasm`).
- `dist/esm/`: ES Module builds for modern bundlers.
- `dist/cdn/`: Self-contained builds that do not require bootstrapping.

### Usage Example (Vite/ESBuild)
Users must provide the WASM URL to `init_server` before creating a worker.

```javascript
import perspective from "@perspective-dev/client";
import SERVER_WASM from "@perspective-dev/server/dist/wasm/perspective-server.wasm?url";

await perspective.init_server(fetch(SERVER_WASM));
const worker = await perspective.worker();
const table = await worker.table([{x: 1, y: 2}]);
```

**Sources:** [docs/md/how_to/javascript/importing.md:56-79](), [rust/perspective-js/package.json:25-50](), [rust/perspective-js/src/ts/perspective.browser.ts:13-33]()

---

## Error Handling and Logging

The bindings include a robust error conversion system between Rust's `Result` and JavaScript's `Error`.

- **ApiError**: A bespoke Rust error enum that captures stack traces from the JS environment using `js_sys::Error` [rust/perspective-js/src/rust/utils/errors.rs:62-120]().
- **Console Logging**: The `WasmLogger` implements the `tracing::Subscriber` trait, allowing Rust `tracing` events to appear in the browser console with appropriate colors and performance marks [rust/perspective-js/src/rust/utils/console_logger.rs:125-180]().

**Sources:** [rust/perspective-js/src/rust/utils/errors.rs:1-120](), [rust/perspective-js/src/rust/utils/console_logger.rs:55-122]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [examples/python-aiohttp/server.py](examples/python-aiohttp/server.py)
- [examples/python-starlette/server.py](examples/python-starlette/server.py)
- [examples/python-tornado/server.py](examples/python-tornado/server.py)
- [rust/perspective-client/perspective.proto](rust/perspective-client/perspective.proto)
- [rust/perspective-client/src/rust/client.rs](rust/perspective-client/src/rust/client.rs)
- [rust/perspective-client/src/rust/table.rs](rust/perspective-client/src/rust/table.rs)
- [rust/perspective-client/src/rust/utils/mod.rs](rust/perspective-client/src/rust/utils/mod.rs)
- [rust/perspective-client/src/rust/view.rs](rust/perspective-client/src/rust/view.rs)
- [rust/perspective-client/src/rust/virtual_server/error.rs](rust/perspective-client/src/rust/virtual_server/error.rs)
- [rust/perspective-js/src/rust/client.rs](rust/perspective-js/src/rust/client.rs)
- [rust/perspective-js/src/ts/perspective.node.ts](rust/perspective-js/src/ts/perspective.node.ts)
- [rust/perspective-python/perspective/handlers/aiohttp.py](rust/perspective-python/perspective/handlers/aiohttp.py)
- [rust/perspective-python/perspective/handlers/starlette.py](rust/perspective-python/perspective/handlers/starlette.py)
- [rust/perspective-python/perspective/handlers/tornado.py](rust/perspective-python/perspective/handlers/tornado.py)
- [rust/perspective-python/perspective/templates/exported_widget.html.template](rust/perspective-python/perspective/templates/exported_widget.html.template)
- [rust/perspective-python/perspective/tests/table/test_table_polars.py](rust/perspective-python/perspective/tests/table/test_table_polars.py)
- [rust/perspective-python/perspective/tests/table/test_to_polars.py](rust/perspective-python/perspective/tests/table/test_to_polars.py)
- [rust/perspective-python/perspective/tests/widget/test_widget_html_export.py](rust/perspective-python/perspective/tests/widget/test_widget_html_export.py)
- [rust/perspective-python/perspective/widget/__init__.py](rust/perspective-python/perspective/widget/__init__.py)
- [rust/perspective-python/src/client/client_async.rs](rust/perspective-python/src/client/client_async.rs)
- [rust/perspective-python/src/client/client_sync.rs](rust/perspective-python/src/client/client_sync.rs)
- [rust/perspective-python/src/client/polars.rs](rust/perspective-python/src/client/polars.rs)
- [rust/perspective-server/src/local_client.rs](rust/perspective-server/src/local_client.rs)
- [rust/perspective-viewer/src/ts/bootstrap.ts](rust/perspective-viewer/src/ts/bootstrap.ts)

</details>



This page documents the `perspective-python` package, which provides Python bindings for the Perspective core engine. It covers the `maturin` build process, synchronous and asynchronous client APIs, server handlers for web frameworks, the `PerspectiveWidget` for JupyterLab, and integration with Polars and Pandas data structures.

## Maturin Build

The `perspective-python` package is built using `maturin`, a tool for building and publishing Python packages with Rust extensions. `maturin` handles the compilation of the Rust code, which in turn interfaces with the C++ core of Perspective. This allows `perspective-python` to leverage the performance of the C++ engine while providing a Pythonic API.

The build process involves compiling the Rust crates `perspective-client` and `perspective-server` into a Python-loadable shared library. This shared library exposes the core Perspective functionalities to Python.

Sources:
- [rust/perspective-python/src/client/client_sync.rs:85-86]()
- [rust/perspective-python/src/client/client_async.rs:72-74]()

## Client APIs

`perspective-python` offers both synchronous and asynchronous client APIs to interact with a Perspective server.

### Synchronous Client API

The `Client` class provides a synchronous interface to a Perspective server. This API is suitable for use in REPLs or scripts where a single client connects to its server. It uses `pollster` to block the Python thread while waiting for asynchronous Rust futures to complete [rust/perspective-python/src/client/client_sync.rs:64-73]().

The `Client` is initialized with a `handle_request` callback, which is responsible for sending messages to the server, and an optional `close_cb` for handling client closure.

```python
# Example of synchronous client initialization
import perspective

# Assuming a server is already running or created
# server = perspective.Server()
# client = server.new_local_client()
```
The `Client` can create `Table` instances using the `table()` method, which accepts either a schema or data in various formats (Arrow, CSV, JSON, NDJSON) [rust/perspective-python/src/client/client_sync.rs:118-168]().

```python
# Create a table from CSV data
table = client.table("x,y\n1,2\n3,4")
```
The `handle_response()` method is part of the low-level message-handling API and is used to process responses from the server [rust/perspective-python/src/client/client_sync.rs:108-116]().

The `Client` class is defined in [rust/perspective-python/src/client/client_sync.rs:85-86]().

Sources:
- [rust/perspective-python/src/client/client_sync.rs:77-86]()
- [rust/perspective-python/src/client/client_sync.rs:90-99]()
- [rust/perspective-python/src/client/client_sync.rs:108-116]()
- [rust/perspective-python/src/client/client_sync.rs:170-205]()
- [rust/perspective-client/src/rust/table.rs:33-53]()

### Asynchronous Client API

The `AsyncClient` class provides an asynchronous interface, designed for integration with Python event loops like `asyncio`. This is ideal for web frameworks or scenarios requiring multiple client connections.

The `AsyncClient` is initialized similarly to `Client`, but its `handle_request` callback can be an `awaitable` [rust/perspective-python/src/client/client_async.rs:91-119]().

```python
# Example of asynchronous client initialization
import asyncio
import perspective

async def main():
    async def handle_request(msg):
        # Logic to send msg to server asynchronously
        pass

    async_client = perspective.AsyncClient(handle_request)
    # ... use async_client ...

if __name__ == "__main__":
    asyncio.run(main())
```
The `handle_response()` method for `AsyncClient` is also asynchronous, processing server responses [rust/perspective-python/src/client/client_async.rs:133-138]().

The `AsyncClient` class is defined in [rust/perspective-python/src/client/client_async.rs:72-74]().

Sources:
- [rust/perspective-python/src/client/client_async.rs:66-74]()
- [rust/perspective-python/src/client/client_async.rs:89-125]()
- [rust/perspective-python/src/client/client_async.rs:133-138]()
- [rust/perspective-python/src/client/client_async.rs:140-203]()

### Client-Server Interaction Flow

The core interaction between a Perspective client and server involves message passing using a Protobuf-based protocol defined in `perspective.proto`.

#### Client-Server Message Flow
```mermaid
sequenceDiagram
    participant Client as "Python Client (Client/AsyncClient)"
    participant Server as "Python Server (Server)"
    participant CoreEngine as "Rust/C++ Core Engine"

    Note over Client, CoreEngine: Protobuf-based RPC (perspective.proto)

    Client->>Server: "table()" or "update()" (Python API call)
    activate Client
    Client->>CoreEngine: "MakeTableReq" or "TableUpdateReq" (Protobuf message)
    activate CoreEngine
    CoreEngine-->>Client: "MakeTableResp" or "TableUpdateResp" (Protobuf message)
    deactivate CoreEngine
    
    Note right of Client: handle_request callback triggered
    
    Client->>Server: handle_request(bytes)
    activate Server
    Server->>CoreEngine: handle_request(slice)
    activate CoreEngine
    CoreEngine-->>Server: Response generated
    deactivate CoreEngine
    Server->>Client: handle_response(bytes)
    deactivate Server
    deactivate Client
```
Sources:
- [rust/perspective-client/perspective.proto:116-163]()
- [rust/perspective-client/perspective.proto:165-212]()
- [rust/perspective-python/src/client/client_sync.rs:114-116]()
- [rust/perspective-python/src/client/client_async.rs:98-119]()
- [rust/perspective-client/src/rust/client.rs:181-186]()

## Server Handlers

`perspective-python` provides handlers for popular Python web frameworks, enabling server-side Perspective deployments. These handlers facilitate communication between a JavaScript client (e.g., `perspective-viewer`) and a Python `Server` instance via WebSockets.

### `Server` Class

The `Server` class in `perspective-python` represents an instance of the Perspective server. Each `Server` is isolated and does not share `Table` data with other `Server` instances.

The `new_local_client()` method creates a new `Client` instance bound directly to this `Server` [rust/perspective-python/src/client/client_sync.rs:104-106]().
The `new_session()` method creates a `Session` for a given `Server`, suitable for a single client connection. This session handles the server-side state of the client-server interaction.

Sources:
- [rust/perspective-python/src/client/client_sync.rs:104-106]()
- [rust/perspective-python/perspective/handlers/tornado.py:27-33]()

### Tornado Handler

The `PerspectiveTornadoHandler` integrates Perspective with the Tornado web framework. It allows a JavaScript client to connect to a Python `Server` via WebSockets and interact with `Table` instances hosted on the server.

```python
# Example Tornado setup
from tornado.websocket import WebSocketHandler
import tornado.web
import perspective
from perspective.handlers.tornado import PerspectiveTornadoHandler

# ... server and table setup ...

app = tornado.web.Application([
    (r"/websocket", PerspectiveTornadoHandler, {"perspective_server": perspective_server})
])
```
The handler's `initialize` method sets up the `perspective_server`, `IOLoop`, and an optional `executor` [rust/perspective-python/perspective/handlers/tornado.py:156-167](). The `open` method establishes a new session with the `perspective_server` and sets up the `send_response` callback to send messages back to the client [rust/perspective-python/perspective/handlers/tornado.py:169-182]().

Sources:
- [rust/perspective-python/perspective/handlers/tornado.py:113-132]()
- [rust/perspective-python/perspective/handlers/tornado.py:156-167]()
- [rust/perspective-python/perspective/handlers/tornado.py:169-182]()

### Aiohttp Handler

The `PerspectiveAIOHTTPHandler` provides similar functionality for the `aiohttp` web framework. It enables asynchronous WebSocket communication between a JavaScript client and a Python `Server`.

```python
# Example Aiohttp setup
from aiohttp import web, WSMsgType
import perspective
from perspective.handlers.aiohttp import PerspectiveAIOHTTPHandler

async def websocket_handler(request):
    handler = PerspectiveAIOHTTPHandler(perspective_server=perspective_server, request=request)
    return await handler.run()

app = web.Application()
app.router.add_get("/websocket", websocket_handler)
```
The `run()` method of `PerspectiveAIOHTTPHandler` establishes the WebSocket connection, creates a new session with the `perspective_server`, and asynchronously handles incoming BINARY messages [rust/perspective-python/perspective/handlers/aiohttp.py:53-69]().

Sources:
- [rust/perspective-python/perspective/handlers/aiohttp.py:18-44]()
- [rust/perspective-python/perspective/handlers/aiohttp.py:46-51]()
- [rust/perspective-python/perspective/handlers/aiohttp.py:53-69]()

### Server-Side Data Flow with WebSockets
```mermaid
sequenceDiagram
    participant JSClient as "JavaScript Client (perspective-js)"
    participant WebServer as "Python Web Server (Tornado/Aiohttp)"
    participant PySession as "Python Session (Server.new_session)"
    participant CoreEngine as "Rust/C++ Core Engine"

    JSClient->>WebServer: WebSocket Connection
    activate WebServer
    WebServer->>PySession: Create Session (callback=send_bytes)
    activate PySession
    WebServer->>JSClient: Connection Open

    loop RPC Loop
        JSClient->>WebServer: Binary Message (Request)
        WebServer->>PySession: handle_request(data)
        PySession->>CoreEngine: Process Protobuf
        activate CoreEngine
        CoreEngine-->>PySession: Protobuf Response
        deactivate CoreEngine
        PySession->>WebServer: callback(msg)
        WebServer->>JSClient: Binary Message (Response)
    end
    
    JSClient->>WebServer: Close
    WebServer->>PySession: close()
    deactivate PySession
    deactivate WebServer
```
Sources:
- [rust/perspective-python/perspective/handlers/tornado.py:169-182]()
- [rust/perspective-python/perspective/handlers/aiohttp.py:53-69]()

## `PerspectiveWidget`

The `PerspectiveWidget` is a JupyterLab widget built on `anywidget` [rust/perspective-python/perspective/widget/__init__.py:23](). It embeds a Perspective viewer directly into Jupyter notebooks, supporting both "client" and "server" binding modes [rust/perspective-python/perspective/widget/__init__.py:133-140]().

It inherits from `PerspectiveViewer` and allows for fast transformations of various data formats (dict, list, pandas, polars, bytes, str) [rust/perspective-python/perspective/widget/__init__.py:97-128]().

Sources:
- [rust/perspective-python/perspective/widget/__init__.py:33-94]()
- [rust/perspective-python/perspective/widget/__init__.py:97-128]()
- [rust/perspective-python/perspective/widget/__init__.py:133-173]()

## Polars and Pandas Integration

`perspective-python` offers seamless integration with popular Python data analysis libraries.

### Polars Integration

Data can be loaded from Polars DataFrames into Perspective `Table`s by converting to Apache Arrow format. The `arrow_to_polars` function in `polars.rs` handles the conversion of Arrow byte streams back into Polars DataFrames [rust/perspective-python/src/client/polars.rs:10-20]().

Sources:
- [rust/perspective-python/src/client/polars.rs:10-20]()
- [rust/perspective-python/src/client/client_async.rs:31]()

### Pandas Integration

Similar to Polars, `perspective-python` supports conversion to Pandas DataFrames via `arrow_to_pandas` [rust/perspective-python/src/client/pandas.rs:10-20]().

Sources:
- [rust/perspective-python/src/client/pandas.rs:10-20]()
- [rust/perspective-python/src/client/client_async.rs:30]()

### Data Conversion Flow
```mermaid
graph LR
    subgraph "Python Space"
        P[Pandas DataFrame]
        PL[Polars DataFrame]
    end
    
    subgraph "Conversion Layer"
        A{Apache Arrow}
    end
    
    subgraph "Perspective Core"
        T[Table]
    end
    
    P -->|arrow_to_pandas| A
    PL -->|arrow_to_polars| A
    A -->|table_update_req| T
    T -->|view_to_arrow_resp| A
    A --> P
    A --> PL
```
Sources:
- [rust/perspective-python/src/client/polars.rs:10-20]()
- [rust/perspective-python/src/client/pandas.rs:10-20]()
- [rust/perspective-client/src/rust/table.rs:49]()

---

# Page: Viewer Plugins and UI

# Viewer Plugins and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/select.rs](rust/perspective-viewer/src/rust/components/containers/select.rs)
- [rust/perspective-viewer/src/rust/components/datetime_column_style.rs](rust/perspective-viewer/src/rust/components/datetime_column_style.rs)
- [rust/perspective-viewer/src/rust/components/modal.rs](rust/perspective-viewer/src/rust/components/modal.rs)
- [rust/perspective-viewer/src/rust/components/string_column_style.rs](rust/perspective-viewer/src/rust/components/string_column_style.rs)
- [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs](rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs)
- [rust/perspective-viewer/src/rust/js/plugin.rs](rust/perspective-viewer/src/rust/js/plugin.rs)
- [rust/perspective-viewer/src/ts/extensions.ts](rust/perspective-viewer/src/ts/extensions.ts)
- [rust/perspective-viewer/src/ts/perspective-viewer.ts](rust/perspective-viewer/src/ts/perspective-viewer.ts)
- [rust/perspective-viewer/src/ts/plugin.ts](rust/perspective-viewer/src/ts/plugin.ts)

</details>



Perspective provides a powerful and extensible visualization system through its viewer plugins and UI components. This section offers a high-level overview of how these components work together to display and interact with data. It covers the core plugin architecture, the built-in datagrid and charting plugins, the workspace layout manager for multi-viewer dashboards, and framework integrations like React. Detailed explanations for each topic are provided in their respective child pages.

## Viewer Configuration and State

The state and behavior of a Perspective viewer are managed through configuration objects. The `ViewerConfig` defines the overall settings for a `<perspective-viewer>` instance, including the selected plugin, column configurations, and other display properties. This configuration can be serialized and restored via `save()` and `restore()` methods, allowing users to save and share their visualization setups [rust/perspective-viewer/src/ts/plugin.ts:51-55]().

For details, see [Viewer Configuration and State](#8.1).

Sources:
- [rust/perspective-viewer/src/ts/perspective-viewer.ts:51-52]()
- [rust/perspective-viewer/src/ts/plugin.ts:51-55]()

## Plugin Architecture

Perspective's visualization capabilities are built on a plugin system. Each plugin is a custom HTML element that implements the `IPerspectiveViewerPlugin` interface [rust/perspective-viewer/src/ts/plugin.ts:80-205]() and is responsible for rendering data provided by a `View` object. The core `perspective-viewer` element acts as a container, managing the lifecycle of these plugins and providing them with data updates.

### Plugin Interface

The `IPerspectiveViewerPlugin` interface defines the contract for any Perspective viewer plugin. Key methods include:
- `get_static_config()`: Returns static metadata about the plugin, such as its name and supported column types [rust/perspective-viewer/src/ts/plugin.ts:86-86]().
- `draw(view: View)`: Renders the plugin's visualization based on a **new** engine `View` [rust/perspective-viewer/src/ts/plugin.ts:131-131]().
- `update(view: View)`: Updates the visualization when the underlying data or style changes but the `View` remains the same [rust/perspective-viewer/src/ts/plugin.ts:145-145]().
- `clear()`: Clears the plugin's display [rust/perspective-viewer/src/ts/plugin.ts:160-160]().
- `resize(view: View)`: Handles geometry or visibility changes [rust/perspective-viewer/src/ts/plugin.ts:170-170]().
- `restore(config: any)` / `save()`: State transfer methods for persisting plugin-specific settings [rust/perspective-viewer/src/ts/plugin.ts:188-198]().

The `PerspectiveDebugPluginElement` [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:33-35]() serves as the default implementation and base class for custom plugins.

### Plugin Interaction Logic

```mermaid
graph TD
    subgraph "Custom Element Space"
        A["<perspective-viewer>"] -- "calls" --> B["IPerspectiveViewerPlugin"]
        B -- "defines" --> C["draw(view)"]
        B -- "defines" --> D["update(view)"]
        B -- "defines" --> E["resize(view)"]
    end

    subgraph "Rust/Yew Renderer Space"
        F["Renderer"] -- "manages" --> G["JsPerspectiveViewerPlugin"]
        G -- "maps to" --> B
        F -- "triggers" --> H["RenderGuard"]
    end

    subgraph "Data Space"
        I["JsViewWindow"] -- "provides data to" --> C
        I -- "provides data to" --> D
    end

    H -- "serializes calls to" --> G
```
**Diagram: Plugin Interaction and Rendering Flow**

For details, see [Plugin Architecture](#8.2).

Sources:
- [rust/perspective-viewer/src/ts/plugin.ts:80-205]()
- [rust/perspective-viewer/src/rust/js/plugin.rs:120-130]()
- [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:33-35]()

## Datagrid Plugin

The Datagrid plugin (`<perspective-viewer-datagrid>`) provides a high-performance tabular display. It integrates with `regular-table` for efficient rendering of large datasets and supports features like sorting, filtering, and column styling. The plugin handles user interactions such as cell clicks, which emit `perspective-click` events containing row and configuration data [rust/perspective-viewer/src/ts/extensions.ts:74-79]().

For details, see [Datagrid Plugin](#8.3).

Sources:
- [rust/perspective-viewer/src/ts/perspective-viewer.ts:34-34]()
- [rust/perspective-viewer/src/ts/extensions.ts:74-79]()

## Charts Plugin

The Charts plugin (`<perspective-viewer-charts>`) offers interactive visualizations leveraging WebGL. It includes chart types such as scatter plots, line charts, and treemaps. The interaction system allows for complex selections that can be communicated back to the viewer via `PerspectiveSelectDetail` [rust/perspective-viewer/src/ts/extensions.ts:23-53]().

For details, see [Charts Plugin](#8.4).

Sources:
- [rust/perspective-viewer/src/ts/extensions.ts:23-53]()

## Plugin Render Limits

Perspective implements render limits to maintain responsiveness. These limits prevent plugins from attempting to render millions of points in a browser, instead utilizing windowing or sampling. The `Renderer` in the Rust layer calculates these limits before dispatching to the plugin's `update` or `draw` methods [rust/perspective-viewer/src/rust/js/plugin.rs:88-89]().

For details, see [Plugin Render Limits](#8.5).

Sources:
- [rust/perspective-viewer/src/rust/js/plugin.rs:88-89]()

## Workspace (Multi-Panel Layout)

The Workspace system (integrated into the `perspective-viewer` Rust crate) manages multi-panel layouts. It coordinates multiple viewer instances, allowing for master/detail relationships where selecting data in one panel filters another. It uses `PerspectiveSelectDetail` to handle global filtering across panels [rust/perspective-viewer/src/ts/extensions.ts:23-53]().

### Workspace Entity Mapping
```mermaid
graph LR
    subgraph "Logic Entities"
        A["WorkspaceConfig"] -- "contains" --> B["ViewerConfig"]
        C["PerspectiveSelectDetail"] -- "filters" --> D["Global Filter"]
    end

    subgraph "Code Entities"
        E["rust/perspective-viewer/src/ts/ts-rs/WorkspaceConfig.d.ts"]
        F["rust/perspective-viewer/src/ts/extensions.ts:PerspectiveSelectDetail"]
        G["rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs"]
    end

    A -.-> E
    C -.-> F
    D -.-> G
```
**Diagram: Workspace Logic to Code Mapping**

For details, see [Workspace (Multi-Panel Layout)](#8.6).

Sources:
- [rust/perspective-viewer/src/ts/perspective-viewer.ts:53-54]()
- [rust/perspective-viewer/src/ts/extensions.ts:23-53]()

## React Bindings

The `@perspective-dev/react` package provides React components. These bindings handle the registration of the `perspective-viewer` custom element and expose properties for declarative configuration. The bindings use `JsxPerspectiveViewerElement` to provide type safety for React 18 and 19 [rust/perspective-viewer/src/ts/extensions.ts:103-151]().

For details, see [React Bindings](#8.7).

Sources:
- [rust/perspective-viewer/src/ts/extensions.ts:103-151]()

## JupyterLab Extension

The `@perspective-dev/jupyterlab` extension integrates Perspective into notebooks via `@perspective-dev/anywidget`. This allows `PerspectiveWidget` to bridge the Python `Table` state with the browser-based `perspective-viewer` UI.

For details, see [JupyterLab Extension](#8.8).

---

# Page: Viewer Configuration and State

# Viewer Configuration and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [rust/bundle/Cargo.toml](rust/bundle/Cargo.toml)
- [rust/bundle/main.rs](rust/bundle/main.rs)
- [rust/perspective-server/src/ffi.rs](rust/perspective-server/src/ffi.rs)
- [rust/perspective-server/src/lib.rs](rust/perspective-server/src/lib.rs)
- [rust/perspective-server/src/local_session.rs](rust/perspective-server/src/local_session.rs)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/components/viewer/msg.rs](rust/perspective-viewer/src/rust/components/viewer/msg.rs)
- [rust/perspective-viewer/src/rust/components/viewer/settings.rs](rust/perspective-viewer/src/rust/components/viewer/settings.rs)
- [rust/perspective-viewer/src/rust/components/viewer/snapshots.rs](rust/perspective-viewer/src/rust/components/viewer/snapshots.rs)
- [rust/perspective-viewer/src/rust/config/viewer_config.rs](rust/perspective-viewer/src/rust/config/viewer_config.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/renderer/dispatch.rs](rust/perspective-viewer/src/rust/renderer/dispatch.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/tasks/presize_panels.rs](rust/perspective-viewer/src/rust/tasks/presize_panels.rs)
- [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs](rust/perspective-viewer/src/rust/tasks/restore_and_render.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)
- [rust/perspective-viewer/test/js/column_settings/drawer.spec.ts](rust/perspective-viewer/test/js/column_settings/drawer.spec.ts)
- [rust/perspective-viewer/test/js/settings_panel/toggle.spec.ts](rust/perspective-viewer/test/js/settings_panel/toggle.spec.ts)
- [rust/perspective-viewer/test/js/windows.spec.ts](rust/perspective-viewer/test/js/windows.spec.ts)

</details>



## Purpose and Scope

This page documents how `<perspective-viewer>` manages its configuration and state, including the `ViewerConfig` structure, save/restore functionality, and configuration serialization. This covers the complete state of the viewer component itself, including UI settings, plugin selection, theme, and embedded view configuration.

The viewer's state management is implemented in Rust within the `perspective-viewer` crate, utilizing the Yew framework for UI reactivity and `wasm-bindgen` for the JavaScript API surface.

---

## ViewerConfig Structure

The `ViewerConfig` type represents the complete serializable state of a `PerspectiveViewerElement` component and its active plugin. It includes both UI-specific properties (plugin, theme, settings panel visibility) and the embedded `ViewConfig` that controls the underlying data engine.

**Viewer Configuration Hierarchy**
```mermaid
graph TB
    ViewerConfig["ViewerConfig"]
    
    ViewerConfig --> settings["settings: bool<br/>(Settings panel open/closed)"]
    ViewerConfig --> panel["panel: PanelViewerConfig<br/>(Per-panel state)"]
    
    panel --> version["version: String<br/>(API_VERSION)"]
    panel --> plugin["plugin: String<br/>(Active plugin name)"]
    panel --> plugin_config["plugin_config: Map&lt;String, Value&gt;<br/>(PluginConfig)"]
    panel --> theme["theme: Option&lt;String&gt;<br/>(Selected theme)"]
    panel --> title["title: Option&lt;String&gt;<br/>(Viewer title)"]
    panel --> table["table: String<br/>(Table name)"]
    panel --> columns_config["columns_config: ColumnConfigMap<br/>(Per-column display config)"]
    panel --> view_config["view_config: ViewConfig<br/>(Data view configuration)"]
    
    view_config --> group_by["group_by, split_by,<br/>columns, filter,<br/>sort, aggregates,<br/>expressions"]
```
Sources: [rust/perspective-viewer/src/rust/config/viewer_config.rs:31-38](), [rust/perspective-viewer/src/rust/config/viewer_config.rs:43-85]()

### Core Components

The configuration is split into element-level state (`settings`) and panel-level state (`PanelViewerConfig`). This allows the Workspace layout manager to serialize multiple panels without duplicating element-level flags.

| Field | Type | Description |
|-------|------|-------------|
| `version` | `String` | API version for migration compatibility (e.g., "3.2.1") [rust/perspective-viewer/src/rust/config/viewer_config.rs:48]() |
| `plugin` | `String` | Name of the active plugin (e.g., "Datagrid") [rust/perspective-viewer/src/rust/config/viewer_config.rs:62]() |
| `plugin_config` | `Map<String, Value>` | Plugin-wide settings defined by the active plugin [rust/perspective-viewer/src/rust/config/viewer_config.rs:67]() |
| `settings` | `bool` | Whether the settings sidebar is currently open [rust/perspective-viewer/src/rust/config/viewer_config.rs:34]() |
| `theme` | `Option<String>` | Selected theme name [rust/perspective-viewer/src/rust/config/viewer_config.rs:78]() |
| `title` | `Option<String>` | Custom title displayed in the viewer header [rust/perspective-viewer/src/rust/config/viewer_config.rs:81]() |
| `table` | `String` | Name of the `Table` this panel renders [rust/perspective-viewer/src/rust/config/viewer_config.rs:73]() |
| `columns_config` | `ColumnConfigMap` | Per-column display configuration (formats, colors) [rust/perspective-viewer/src/rust/config/viewer_config.rs:55]() |
| `view_config` | `ViewConfig` | Embedded data view configuration (flattened) [rust/perspective-viewer/src/rust/config/viewer_config.rs:84]() |

Sources: [rust/perspective-viewer/src/rust/config/viewer_config.rs:31-85]()

---

## Save and Restore Operations

The viewer provides asynchronous methods for managing configuration state, primarily orchestrated by the `Session` and `Renderer` modules.

**Data Flow: Save and Restore**
```mermaid
sequenceDiagram
    participant JS as "JavaScript Environment"
    participant Viewer as "PerspectiveViewerElement"
    participant Session as "Session"
    participant Renderer as "Renderer"
    participant Plugin as "JsPerspectiveViewerPlugin"
    
    JS->>Viewer: save()
    Viewer->>Renderer: get_viewer_config()
    Renderer->>Session: get_view_config()
    Renderer->>Plugin: save()
    Plugin-->>Renderer: plugin_config
    Renderer-->>Viewer: ViewerConfig
    Viewer-->>JS: Promise<ViewerConfig>
    
    JS->>Viewer: restore(config)
    Viewer->>Viewer: decode ViewerConfigUpdate
    Viewer->>Session: update_view_config()
    Viewer->>Renderer: update_plugin()
    Viewer->>Viewer: dispatch perspective-config-update
```
Sources: [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:158-190](), [rust/perspective-viewer/src/rust/custom_events.rs:147-164](), [rust/perspective-viewer/src/rust/queries/mod.rs:21-25]()

### Configuration Serialization

The `ViewerConfig` struct provides an `encode` method to convert the internal Rust state into a `JsValue` for consumption by the JavaScript environment using `serde-wasm-bindgen`.

```rust
impl ViewerConfig {
    pub fn encode(&self) -> ApiResult<JsValue> {
        Ok(JsValue::from_serde_ext(self)?)
    }
}
```
Sources: [rust/perspective-viewer/src/rust/config/viewer_config.rs:106-110]()

The `Session` maintains a `last_dispatched_config` cell to suppress redundant `perspective-config-update` events if the configuration hasn't changed between pipeline runs.
Sources: [rust/perspective-viewer/src/rust/session.rs:117-124](), [rust/perspective-viewer/src/rust/custom_events.rs:166-170]()

---

## State Management Modules

### Session
The `Session` manages the lifecycle of the `Table` and `View`. It holds `SessionMetadata`, which contains table schemas, features, and validated expression results.
- `SessionMetadata`: Caches schema and features to allow synchronous access for UI rendering. [rust/perspective-viewer/src/rust/session/metadata.rs:34-73]()
- `TableLoadState`: Tracks if a table is currently loading, loaded, or errored. [rust/perspective-viewer/src/rust/session/props.rs:20-25]()

### Renderer
The `Renderer` owns the active plugin and manages the "Render Context" — a snapshot of the view configuration, view handle, and theme pinned during a render cycle.
- `RenderContext`: Pins a specific version of state for the plugin to read during `draw`. [rust/perspective-viewer/src/rust/renderer.rs:79-86]()
- `PluginStore`: Manages the registry of available plugins and the currently active instance. [rust/perspective-viewer/src/rust/renderer/plugin_store.rs:24-30]()

### Presentation
The `Presentation` module manages non-persistable GUI state, such as drag-and-drop operations, theme detection, and settings panel visibility.
- `themes`: A memoized list of available themes detected from the document's stylesheets. [rust/perspective-viewer/src/rust/presentation.rs:75-84]()
- `drag_state`: Tracks in-progress column drags for the UI. [rust/perspective-viewer/src/rust/presentation.rs:110]()

Sources: [rust/perspective-viewer/src/rust/session.rs:53-145](), [rust/perspective-viewer/src/rust/renderer.rs:99-160](), [rust/perspective-viewer/src/rust/presentation.rs:66-154]()

---

## Configuration Updates and Partial State

The `ViewerConfigUpdate` type enables partial updates. It uses the `OptionalUpdate<T>` pattern to distinguish between fields that are missing, fields explicitly set to `null` (reset to default), and fields provided with a new value.

| Update Type | Behavior |
|-------------|----------|
| `PluginUpdate` | Changes the active visualization plugin. [rust/perspective-viewer/src/rust/config/viewer_config.rs:134]() |
| `ThemeUpdate` | Updates the UI theme. [rust/perspective-viewer/src/rust/config/viewer_config.rs:162]() |
| `SettingsUpdate` | Toggles the visibility of the settings sidebar. [rust/perspective-viewer/src/rust/config/viewer_config.rs:170]() |
| `ViewConfigUpdate` | Modifies the underlying data engine configuration. [rust/perspective-viewer/src/rust/config/viewer_config.rs:188]() |

Sources: [rust/perspective-viewer/src/rust/config/viewer_config.rs:125-190]()

---

## API Version Management

The `API_VERSION` constant is derived from the `package.json` version at compile time. This version is stamped on every saved `ViewerConfig` to facilitate future migrations of stored configuration tokens.

```rust
pub static API_VERSION: LazyLock<&'static str> = LazyLock::new(|| {
    #[derive(Deserialize)]
    struct Package {
        version: &'static str,
    }
    let pkg: &'static str = include_str!("../../../package.json");
    let pkg: Package = serde_json::from_str(pkg).unwrap();
    pkg.version
});
```
Sources: [rust/perspective-viewer/src/rust/config/viewer_config.rs:95-103]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/select.rs](rust/perspective-viewer/src/rust/components/containers/select.rs)
- [rust/perspective-viewer/src/rust/components/datetime_column_style.rs](rust/perspective-viewer/src/rust/components/datetime_column_style.rs)
- [rust/perspective-viewer/src/rust/components/modal.rs](rust/perspective-viewer/src/rust/components/modal.rs)
- [rust/perspective-viewer/src/rust/components/string_column_style.rs](rust/perspective-viewer/src/rust/components/string_column_style.rs)
- [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs](rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs)
- [rust/perspective-viewer/src/rust/js/plugin.rs](rust/perspective-viewer/src/rust/js/plugin.rs)
- [rust/perspective-viewer/src/ts/extensions.ts](rust/perspective-viewer/src/ts/extensions.ts)
- [rust/perspective-viewer/src/ts/perspective-viewer.ts](rust/perspective-viewer/src/ts/perspective-viewer.ts)
- [rust/perspective-viewer/src/ts/plugin.ts](rust/perspective-viewer/src/ts/plugin.ts)

</details>



## Purpose and Scope

This document describes the plugin architecture that enables `<perspective-viewer>` to support multiple visualization types through a modular, extensible interface. Plugins are JavaScript Custom Elements that implement a standardized API for rendering Perspective `View` data. This architecture allows the Rust-based viewer core to orchestrate diverse rendering engines (like D3FC or regular-table) while maintaining a unified state and data flow.

For information about specific plugin implementations, see [Datagrid Plugin](8.3) and [Charts Plugin](8.4). For details about plugin render performance optimization, see [Plugin Render Limits](8.5). For the overall component architecture, see [Component Architecture](3.3).

---

## Plugin Interface and Registration

### Plugin Registration

Plugins must be registered globally before they can be used by any `<perspective-viewer>` instance. Registration is performed via the `registerPlugin` method on the viewer element, which is called automatically when importing a plugin module.

**Sources:** [rust/perspective-viewer/src/ts/extensions.ts:183-197]()

---

### Plugin Interface Contract

The Rust layer interacts with JavaScript plugins via WebAssembly FFI. The `JsPerspectiveViewerPlugin` type defines the expected interface for a plugin Custom Element, while the TypeScript `IPerspectiveViewerPlugin` interface provides the development contract for plugin authors.

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_static_config()` | `PluginStaticConfig` | Static configuration, called once at registration and cached [rust/perspective-viewer/src/ts/plugin.ts:82-86]() |
| `draw(view)` | `Promise<void>` | Initial render of a NEW `View` [rust/perspective-viewer/src/ts/plugin.ts:111-131]() |
| `update(view)` | `Promise<void>` | Repaint of the SAME `View` due to data/config/CSS changes [rust/perspective-viewer/src/ts/plugin.ts:133-145]() |
| `resize()` | `Promise<void>` | Repaint due to geometry/visibility changes [rust/perspective-viewer/src/ts/plugin.ts:162-172]() |
| `restyle()` | `void` | Called immediately before `draw`/`update` if themes changed [rust/perspective-viewer/src/ts/plugin.ts:48-50]() |
| `column_config_schema(...)` | `{ fields: ... }` | Returns schema for column style controls [rust/perspective-viewer/src/ts/plugin.ts:101-108]() |
| `save()` | `Promise<any>` | Serializes plugin-specific state [rust/perspective-viewer/src/ts/plugin.ts:182-185]() |
| `restore(config)` | `Promise<void>` | Deserializes and applies plugin-specific state [rust/perspective-viewer/src/ts/plugin.ts:187-190]() |
| `delete()` | `Promise<void>` | Cleanup resources [rust/perspective-viewer/src/ts/plugin.ts:200-203]() |

**Dispatch Contract Invariants:**
The host dispatches methods according to a strict contract to ensure performance and correctness:
- **`draw`** is ONLY called when the `View` is new to the plugin (e.g., first render or engine rebuild) [rust/perspective-viewer/src/rust/js/plugin.rs:72-79]().
- **`update`** is called for the same `View` when data, CSS, or render limits change [rust/perspective-viewer/src/rust/js/plugin.rs:80-93]().
- **Serialization:** Rendering methods are serialized per element; the host never overlaps them [rust/perspective-viewer/src/ts/plugin.ts:57-59]().

**Sources:** [rust/perspective-viewer/src/rust/js/plugin.rs:25-138](), [rust/perspective-viewer/src/ts/plugin.ts:16-203]()

---

## Plugin Lifecycle and Management

### Plugin Storage and Selection

The `Renderer` component manages plugin instances. The `JsPerspectiveViewerPlugin` type serves as the FFI bridge between the Rust `Renderer` and the JavaScript Custom Element.

```mermaid
graph TD
    RENDERER["Renderer<br/>(rust/perspective-viewer/src/rust/renderer.rs)"]
    PLUGIN_JS["JsPerspectiveViewerPlugin<br/>(rust/perspective-viewer/src/rust/js/plugin.rs)"]
    STATIC_CONFIG["PluginStaticConfig<br/>(rust/perspective-viewer/src/rust/config.rs)"]
    VIEW_JS["JsViewWindow<br/>(perspective_js::JsViewWindow)"]
    
    RENDERER -- "invokes" --> PLUGIN_JS
    PLUGIN_JS -- "returns" --> STATIC_CONFIG
    PLUGIN_JS -- "consumes" --> VIEW_JS
    
    subgraph "Natural Language Space"
        P1["'Active Plugin'"]
        P2["'Plugin Configuration'"]
        P3["'Data View'"]
    end
    
    P1 -.-> PLUGIN_JS
    P2 -.-> STATIC_CONFIG
    P3 -.-> VIEW_JS
```

**Plugin Entity Association**

**Sources:** [rust/perspective-viewer/src/rust/js/plugin.rs:120-130](), [rust/perspective-viewer/src/ts/plugin.ts:13-14]()

---

### Plugin Requirements System

Plugins declare their capabilities through the `PluginStaticConfig` structure. This metadata informs the viewer about data constraints and UI behavior:

```rust
pub struct PluginStaticConfig {
    pub name: String,
    pub category: Option<String>,
    pub select_mode: String,
    pub min_config_columns: Option<usize>,
    pub config_column_names: Vec<String>,
    pub max_columns: Option<usize>,
    pub max_cells: Option<usize>,
    pub initial_config: Option<serde_json::Value>,
    pub render_warning: Option<bool>,
    pub can_render_column_styles: Option<bool>,
    pub supports_streaming: Option<bool>,
}
```
- **`select_mode`**: Determines if clicking columns performs single ("select") or multi-selection ("toggle") [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:54-56]().
- **`config_column_names`**: Specifies named column slots (e.g., "X Axis", "Y Axis") required by the plugin [rust/perspective-viewer/src/ts/plugin.ts:66-66]().

**Sources:** [rust/perspective-viewer/src/rust/config.rs:21-21](), [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:49-66](), [rust/perspective-viewer/src/ts/plugin.ts:86-86]()

---

## Plugin Styling and Configuration

### Column Style Controls

Plugins can provide custom UI controls for column-level styling. The viewer renders these dynamically based on the schema returned by `column_config_schema`.

Standard styling components include:
- **`StringColumnStyle`**: Provides formatting modes (Foreground, Background) [rust/perspective-viewer/src/rust/components/string_column_style.rs:53-55]().
- **`DatetimeColumnStyle`**: Supports timezone selection and toggle between Simple and Custom formatting [rust/perspective-viewer/src/rust/components/datetime_column_style.rs:71-73]().
- **`AggregateSelector`**: Allows choosing aggregation functions (Single or Multi-Aggregate) for grouped views [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs:57-60]().

```mermaid
graph TD
    STYLE_TAB["StyleTab"]
    STR_STYLE["StringColumnStyle<br/>(rust/perspective-viewer/src/rust/components/string_column_style.rs)"]
    DT_STYLE["DatetimeColumnStyle<br/>(rust/perspective-viewer/src/rust/components/datetime_column_style.rs)"]
    AGG_SELECT["AggregateSelector<br/>(rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs)"]
    MODAL["Modal<br/>(rust/perspective-viewer/src/rust/components/modal.rs)"]
    
    STYLE_TAB -- "renders" --> STR_STYLE
    STYLE_TAB -- "renders" --> DT_STYLE
    STYLE_TAB -- "renders" --> AGG_SELECT
    STR_STYLE -- "uses" --> MODAL
    DT_STYLE -- "uses" --> MODAL
    
    subgraph "Natural Language Space"
        P1["'Column Settings UI'"]
        P2["'Format Options'"]
    end
    
    P1 -.-> STYLE_TAB
    P2 -.-> STR_STYLE
```

**Styling Component Hierarchy**

**Sources:** [rust/perspective-viewer/src/rust/components/string_column_style.rs:53-102](), [rust/perspective-viewer/src/rust/components/datetime_column_style.rs:124-165](), [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs:90-131]()

---

## Plugin State Management

### Save and Restore

Plugins maintain their own configuration state separately from the core `ViewConfig`. This allows plugins to store visualization-specific settings like chart types or zoom levels.

- **`save()`**: The plugin returns its internal state as a `JsValue`. The `PerspectiveDebugPluginElement` returns `null` as it is stateless [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:117-119]().
- **`restore(config)`**: The host passes the saved state back to the plugin. Plugins must NOT render from `restore()`; a restore is always followed by an `update()` call [rust/perspective-viewer/src/ts/plugin.ts:51-55]().

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:117-123](), [rust/perspective-viewer/src/ts/plugin.ts:51-55]()

---

## Default Implementation: Debug Plugin

The `PerspectiveDebugPluginElement` serves as the base class for custom plugins and provides a default implementation that renders data as CSV in a `<pre>` tag.

- **`draw(view)`**: Fetches CSV from the `View` and updates `innerHTML` [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:96-105]().
- **`update(view)`**: Delegates to the JavaScript `draw` method to ensure that subclasses overriding only `draw` still receive updates [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:79-89]().

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:18-131]()

---

# Page: Datagrid Plugin

# Datagrid Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/viewer-datagrid/src/css/regular_table.css](packages/viewer-datagrid/src/css/regular_table.css)
- [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts](packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts)
- [packages/viewer-datagrid/src/ts/custom_elements/toolbar.ts](packages/viewer-datagrid/src/ts/custom_elements/toolbar.ts)
- [packages/viewer-datagrid/src/ts/data_listener/format_cell.ts](packages/viewer-datagrid/src/ts/data_listener/format_cell.ts)
- [packages/viewer-datagrid/src/ts/data_listener/index.ts](packages/viewer-datagrid/src/ts/data_listener/index.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/dispatch_click.ts](packages/viewer-datagrid/src/ts/event_handlers/dispatch_click.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/focus.ts](packages/viewer-datagrid/src/ts/event_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/header_click.ts](packages/viewer-datagrid/src/ts/event_handlers/header_click.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts](packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/select_region.ts](packages/viewer-datagrid/src/ts/event_handlers/select_region.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/sort.ts](packages/viewer-datagrid/src/ts/event_handlers/sort.ts)
- [packages/viewer-datagrid/src/ts/model/column_overrides.ts](packages/viewer-datagrid/src/ts/model/column_overrides.ts)
- [packages/viewer-datagrid/src/ts/model/create.ts](packages/viewer-datagrid/src/ts/model/create.ts)
- [packages/viewer-datagrid/src/ts/model/toolbar.ts](packages/viewer-datagrid/src/ts/model/toolbar.ts)
- [packages/viewer-datagrid/src/ts/plugin/activate.ts](packages/viewer-datagrid/src/ts/plugin/activate.ts)
- [packages/viewer-datagrid/src/ts/plugin/column_config_schema.ts](packages/viewer-datagrid/src/ts/plugin/column_config_schema.ts)
- [packages/viewer-datagrid/src/ts/plugin/draw.ts](packages/viewer-datagrid/src/ts/plugin/draw.ts)
- [packages/viewer-datagrid/src/ts/plugin/restore.ts](packages/viewer-datagrid/src/ts/plugin/restore.ts)
- [packages/viewer-datagrid/src/ts/plugin/save.ts](packages/viewer-datagrid/src/ts/plugin/save.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/body.ts](packages/viewer-datagrid/src/ts/style_handlers/body.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/column_header.ts](packages/viewer-datagrid/src/ts/style_handlers/column_header.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/editable.ts](packages/viewer-datagrid/src/ts/style_handlers/editable.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/focus.ts](packages/viewer-datagrid/src/ts/style_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/group_header.ts](packages/viewer-datagrid/src/ts/style_handlers/group_header.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/table_cell/numeric.ts](packages/viewer-datagrid/src/ts/style_handlers/table_cell/numeric.ts)
- [packages/viewer-datagrid/src/ts/types.ts](packages/viewer-datagrid/src/ts/types.ts)
- [packages/viewer-datagrid/test/js/column_settings.spec.ts](packages/viewer-datagrid/test/js/column_settings.spec.ts)
- [packages/viewer-datagrid/test/js/dispatch_gating.spec.ts](packages/viewer-datagrid/test/js/dispatch_gating.spec.ts)
- [packages/viewer-datagrid/test/js/presize_stability.spec.ts](packages/viewer-datagrid/test/js/presize_stability.spec.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

The Datagrid Plugin is the default table-based visualization plugin for `<perspective-viewer>`, providing a high-performance, virtualized grid interface for displaying tabular data. This document covers the plugin's implementation, architecture, features, and configuration options. It specifically details the integration with `regular-table` and the data flow between the Perspective engine and the DOM.

## Overview

The Datagrid Plugin renders Perspective `View` data as an interactive table with features such as sorting, editing, column formatting, and infinite scrolling. It is built on top of the `regular-table` library, a lightweight virtualization engine that efficiently handles large datasets by only rendering visible cells in the viewport.

The plugin is implemented as a Custom Element and registered to integrate with the `perspective-viewer` component. It is the most commonly used plugin for data exploration and is optimized for both performance and usability.

**Key Characteristics:**
- **Virtualization**: Only renders visible rows and columns, enabling smooth interaction with millions of rows.
- **Primary Key Support**: Displays row identifiers when tables are configured with primary keys.
- **Cell Editing**: Supports inline editing when connected to a mutable data source.
- **Column Formatting**: Provides configurable formatting for different data types.
- **Render Limits**: Implements heuristics to prevent accidental rendering of excessive data.

Sources: [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:49-52](), [packages/viewer-datagrid/src/ts/types.ts:51-63]()

## Architecture and Implementation

### Component Structure

The Datagrid Plugin consists of several key components that work together to render and manage the table interface:

```mermaid
graph TB
    subgraph "Datagrid Plugin Package"
        PLUGIN["HTMLPerspectiveViewerDatagridPluginElement<br/>Custom Element"]
        RT["regular-table<br/>Virtualization Engine"]
        DATA_LISTENER["createDataListener()<br/>Data Provider for regular-table"]
        STYLE_HANDLERS["applyBodyCellStyles()<br/>CSS Styling Logic"]
        EVENT_HANDLERS["Event Handlers<br/>(sort, click, focus, select)"]
        MODEL["DatagridModel<br/>Plugin State & Configuration"]
        TOOLBAR["HTMLPerspectiveViewerDatagridToolbarElement<br/>UI for edit modes, scroll lock"]
    end
    
    subgraph "Perspective Viewer"
        VIEWER["HTMLPerspectiveViewerElement"]
        VIEW["Perspective.View"]
        TABLE["Perspective.Table"]
    end
    
    PLUGIN -- "instantiates" --> RT
    PLUGIN -- "manages" --> MODEL
    PLUGIN -- "attaches" --> TOOLBAR
    RT -- "requests data via" --> DATA_LISTENER
    RT -- "applies styles via" --> STYLE_HANDLERS
    RT -- "handles interactions via" --> EVENT_HANDLERS
    DATA_LISTENER -- "queries" --> VIEW
    MODEL -- "holds config from" --> VIEW
    MODEL -- "holds schema from" --> TABLE
    VIEWER -- "passes View to" --> PLUGIN.activate()
    VIEWER -- "updates plugin config" --> PLUGIN.restore()
    VIEWER -- "retrieves plugin config" --> PLUGIN.save()
    TOOLBAR -- "modifies" --> MODEL._edit_mode
    TOOLBAR -- "modifies" --> PLUGIN._is_scroll_lock
```

**Diagram: Datagrid Plugin Component Architecture**

Sources:
[packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:49-52](), [packages/viewer-datagrid/src/ts/model/create.ts:207-213](), [packages/viewer-datagrid/src/ts/data_listener/index.ts:39-47](), [packages/viewer-datagrid/src/ts/style_handlers/body.ts:83-91](), [packages/viewer-datagrid/src/ts/event_handlers/sort.ts:32-55](), [packages/viewer-datagrid/src/ts/custom_elements/toolbar.ts:27-27]()

### `regular-table` Integration

The `regular-table` library provides the core virtualization functionality. It manages:

1.  **Viewport Management**: Calculates which rows and columns are visible based on scroll position.
2.  **Lazy Data Loading**: Requests only the data needed for the current viewport.
3.  **Event Handling**: Manages scroll, click, and keyboard events.
4.  **DOM Recycling**: Reuses DOM elements for performance.

The Datagrid Plugin configures `regular-table` with custom data model callbacks that fetch data from the Perspective `View`. The `createDataListener` function [packages/viewer-datagrid/src/ts/data_listener/index.ts:39-47]() is responsible for providing data to `regular-table` based on the requested viewport.

```mermaid
graph LR
    subgraph "regular-table Lifecycle"
        SCROLL["Scroll Event"]
        CALC["Calculate<br/>Visible Range (x0, y0, x1, y1)"]
        REQUEST["regularTable.setDataListener(dataListener)"]
        FETCH["dataListener(x0, y0, x1, y1)<br/>queries Perspective.View"]
        UPDATE["Update DOM"]
    end
    
    SCROLL --> CALC
    CALC --> REQUEST
    REQUEST --> FETCH
    FETCH --> UPDATE
    UPDATE -.->|User scrolls| SCROLL
```

**Diagram: regular-table Virtualization Cycle**

Sources:
[packages/viewer-datagrid/src/ts/data_listener/index.ts:39-47](), [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:123-126]()

### Plugin Registration

The Datagrid Plugin registers itself with the global plugin registry. The `HTMLPerspectiveViewerDatagridPluginElement` class implements the `IPerspectiveViewerPlugin` interface [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:49-52]() and provides static configuration via `get_static_config` [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:177-200]().

Sources:
[packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:49-52](), [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:177-200]()

## Features

### Column Type Rendering

The Datagrid Plugin provides specialized rendering for different column types. Formatting is applied through handlers that implement type-specific formatters reading configuration from the `View` metadata.

| Data Type | Rendering Behavior |
| :-------- | :----------------- |
| `integer` | Right-aligned, supports `number_fg_mode` (bar, color) and `number_bg_mode` (gradient, pulse). |
| `float` | Right-aligned, configurable decimal precision via `number_format`. |
| `string` | Left-aligned, supports `link`, `image`, `bold` formats via `string_color_mode`. |
| `date` | Formatted via `date_format` configuration. |
| `datetime` | Formatted via `date_format` configuration. |
| `boolean` | Rendered as text or checkboxes, supports boolean editing. |

Sources:
[packages/viewer-datagrid/src/ts/style_handlers/table_cell/numeric.ts:100-190](), [packages/viewer-datagrid/src/ts/style_handlers/body.ts:133-167](), [packages/viewer-datagrid/src/ts/types.ts:108-192]()

### Cell Editing

When `edit_mode` is set to `"EDIT"`, cells become editable. The Datagrid handles pointer and keyboard events to trigger edits on the underlying Perspective `Table`.

- **Text Editable**: Strings, integers, floats, and dates (depending on format).
- **Boolean Editable**: Toggles boolean values on click.

Sources:
[packages/viewer-datagrid/src/ts/types.ts:57-63](), [packages/viewer-datagrid/src/ts/style_handlers/body.ts:164-167](), [packages/viewer-datagrid/src/ts/event_handlers/edit_focus.ts:28-28]()

### Theme and Styling

The plugin reads theme-derived style values from CSS custom properties defined on the host element. The `readThemeStyle` function caches these values in the `DatagridModel` to ensure performance during render cycles.

**Key CSS Variables:**
- `--psp-theme-name`: Identifies the active theme.
- `--psp-datagrid--pos-cell--color`: Color for positive numeric values.
- `--psp-datagrid--neg-cell--color`: Color for negative numeric values.
- `--psp-active--color`: Primary accent color for UI elements like the toolbar buttons.

Sources:
[packages/viewer-datagrid/src/ts/model/create.ts:154-205](), [packages/viewer-datagrid/src/css/regular_table.css:37-86]()

## Integration with `perspective-viewer`

### Data Flow

The following diagram illustrates how data flows from a Perspective `View` through the Datagrid Plugin to rendered cells:

```mermaid
graph TB
    subgraph "Perspective Core"
        TABLE["Perspective.Table"]
        VIEW["Perspective.View"]
    end
    
    subgraph "perspective-viewer"
        VIEWER_ELEMENT["HTMLPerspectiveViewerElement"]
    end
    
    subgraph "Datagrid Plugin"
        DATAGRID_ELEMENT["HTMLPerspectiveViewerDatagridPluginElement"]
        RTABLE["regular-table instance"]
        DATA_LISTENER["dataListener callback"]
        MODEL["DatagridModel"]
        APPLY_STYLES["applyBodyCellStyles()"]
    end
    
    subgraph "Data Operations"
        TO_COL_STRING["view.to_columns_string(viewport)"]
        COLUMN_DATA["JSON Columnar Data"]
    end
    
    TABLE --> VIEW
    VIEWER_ELEMENT -- "activate(view)" --> DATAGRID_ELEMENT
    DATAGRID_ELEMENT -- "creates" --> MODEL
    RTABLE -- "requests data" --> DATA_LISTENER
    DATA_LISTENER -- "queries" --> VIEW
    VIEW -- "returns" --> COLUMN_DATA
    COLUMN_DATA -- "processed by" --> DATA_LISTENER
    RTABLE -- "triggers styles" --> APPLY_STYLES
    APPLY_STYLES -- "reads" --> MODEL
```

**Diagram: Data Flow from View to Rendered Cells**

Sources:
[packages/viewer-datagrid/src/ts/data_listener/index.ts:54-61](), [packages/viewer-datagrid/src/ts/style_handlers/body.ts:83-91](), [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:173-175]()

### Plugin Lifecycle

1.  **Instantiation**: The `HTMLPerspectiveViewerDatagridPluginElement` is created. It attaches a shadow root and a `regular-table` element [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:121-145]().
2.  **Activation**: `activate(view)` is called. It initializes the `DatagridModel`, sets up the `DatagridToolbarElement`, and registers event listeners [packages/viewer-datagrid/src/ts/plugin/activate.ts:62-83]().
3.  **Drawing**: The `draw(view)` function is called by the viewer renderer. It updates the `regular-table` viewport and triggers a re-draw of visible cells [packages/viewer-datagrid/src/ts/plugin/draw.ts]().
4.  **Configuration**: `save()` [packages/viewer-datagrid/src/ts/plugin/save.ts]() and `restore()` [packages/viewer-datagrid/src/ts/plugin/restore.ts]() handle the persistence of plugin-specific settings like `edit_mode` and `column_size_override`.
5.  **Cleanup**: `disconnectedCallback()` removes global event listeners and detaches the toolbar [packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:164-171]().

Sources:
[packages/viewer-datagrid/src/ts/custom_elements/datagrid.ts:121-175](), [packages/viewer-datagrid/src/ts/plugin/activate.ts:62-83](), [packages/viewer-datagrid/src/ts/custom_elements/toolbar.ts:30-40]()

---

# Page: Charts Plugin

# Charts Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/viewer-charts/src/ts/charts/candlestick/candlestick-build.ts](packages/viewer-charts/src/ts/charts/candlestick/candlestick-build.ts)
- [packages/viewer-charts/src/ts/charts/candlestick/candlestick.ts](packages/viewer-charts/src/ts/charts/candlestick/candlestick.ts)
- [packages/viewer-charts/src/ts/charts/cartesian/cartesian-render.ts](packages/viewer-charts/src/ts/charts/cartesian/cartesian-render.ts)
- [packages/viewer-charts/src/ts/charts/cartesian/glyphs/density.ts](packages/viewer-charts/src/ts/charts/cartesian/glyphs/density.ts)
- [packages/viewer-charts/src/ts/charts/cartesian/glyphs/lines.ts](packages/viewer-charts/src/ts/charts/cartesian/glyphs/lines.ts)
- [packages/viewer-charts/src/ts/charts/cartesian/glyphs/points.ts](packages/viewer-charts/src/ts/charts/cartesian/glyphs/points.ts)
- [packages/viewer-charts/src/ts/charts/chart.ts](packages/viewer-charts/src/ts/charts/chart.ts)
- [packages/viewer-charts/src/ts/charts/common/category-axis-resolver.ts](packages/viewer-charts/src/ts/charts/common/category-axis-resolver.ts)
- [packages/viewer-charts/src/ts/charts/heatmap/heatmap-build.ts](packages/viewer-charts/src/ts/charts/heatmap/heatmap-build.ts)
- [packages/viewer-charts/src/ts/charts/heatmap/heatmap-interact.ts](packages/viewer-charts/src/ts/charts/heatmap/heatmap-interact.ts)
- [packages/viewer-charts/src/ts/charts/heatmap/heatmap.ts](packages/viewer-charts/src/ts/charts/heatmap/heatmap.ts)
- [packages/viewer-charts/src/ts/charts/series/series-build.ts](packages/viewer-charts/src/ts/charts/series/series-build.ts)
- [packages/viewer-charts/src/ts/charts/series/series-interact.ts](packages/viewer-charts/src/ts/charts/series/series-interact.ts)
- [packages/viewer-charts/src/ts/charts/series/series-render.ts](packages/viewer-charts/src/ts/charts/series/series-render.ts)
- [packages/viewer-charts/src/ts/charts/series/series.ts](packages/viewer-charts/src/ts/charts/series/series.ts)
- [packages/viewer-charts/src/ts/layout/ticks.ts](packages/viewer-charts/src/ts/layout/ticks.ts)
- [packages/viewer-charts/src/ts/map/tile-layer.ts](packages/viewer-charts/src/ts/map/tile-layer.ts)
- [packages/viewer-charts/src/ts/plugin/charts.ts](packages/viewer-charts/src/ts/plugin/charts.ts)
- [packages/viewer-charts/src/ts/plugin/plugin.ts](packages/viewer-charts/src/ts/plugin/plugin.ts)
- [packages/viewer-charts/src/ts/shaders/line.vert.glsl](packages/viewer-charts/src/ts/shaders/line.vert.glsl)
- [packages/viewer-charts/src/ts/shaders/scatter.vert.glsl](packages/viewer-charts/src/ts/shaders/scatter.vert.glsl)
- [packages/viewer-charts/src/ts/theme/gradient.ts](packages/viewer-charts/src/ts/theme/gradient.ts)
- [packages/viewer-charts/src/ts/transport/protocol.ts](packages/viewer-charts/src/ts/transport/protocol.ts)
- [packages/viewer-charts/src/ts/transport/renderer-transport.ts](packages/viewer-charts/src/ts/transport/renderer-transport.ts)
- [packages/viewer-charts/src/ts/worker/dispatch.ts](packages/viewer-charts/src/ts/worker/dispatch.ts)
- [packages/viewer-charts/src/ts/worker/renderer.worker.ts](packages/viewer-charts/src/ts/worker/renderer.worker.ts)
- [packages/viewer-charts/test/ts/empty-view.spec.ts](packages/viewer-charts/test/ts/empty-view.spec.ts)
- [packages/viewer-charts/test/ts/gradient-legend.spec.ts](packages/viewer-charts/test/ts/gradient-legend.spec.ts)
- [packages/viewer-charts/test/ts/map-tile-sources.spec.ts](packages/viewer-charts/test/ts/map-tile-sources.spec.ts)
- [packages/viewer-charts/test/ts/rollup-mode-coercion.spec.ts](packages/viewer-charts/test/ts/rollup-mode-coercion.spec.ts)
- [rust/perspective-viewer/src/css/plugin-settings-panel.css](rust/perspective-viewer/src/css/plugin-settings-panel.css)
- [rust/perspective-viewer/src/themes/intl.css](rust/perspective-viewer/src/themes/intl.css)
- [rust/perspective-viewer/src/themes/intl/de.css](rust/perspective-viewer/src/themes/intl/de.css)
- [rust/perspective-viewer/src/themes/intl/es.css](rust/perspective-viewer/src/themes/intl/es.css)
- [rust/perspective-viewer/src/themes/intl/fr.css](rust/perspective-viewer/src/themes/intl/fr.css)
- [rust/perspective-viewer/src/themes/intl/ja.css](rust/perspective-viewer/src/themes/intl/ja.css)
- [rust/perspective-viewer/src/themes/intl/pt.css](rust/perspective-viewer/src/themes/intl/pt.css)
- [rust/perspective-viewer/src/themes/intl/zh.css](rust/perspective-viewer/src/themes/intl/zh.css)

</details>



The `@perspective-dev/viewer-charts` plugin provides WebGL-based rendering for various chart types within Perspective. It focuses on high-performance visualization of large datasets, offering a rich set of chart types, series rendering capabilities, and an interactive system for user engagement.

## Purpose and Scope

This page details the implementation of the `viewer-charts` plugin, covering its WebGL rendering pipeline, supported chart types, how data series are rendered, and the interaction mechanisms. It delves into the core components, data flow, and key functions that enable these visualizations.

## WebGL-based Rendering

The `viewer-charts` plugin leverages WebGL for high-performance rendering. This allows for efficient drawing of complex charts with potentially millions of data points, offloading rendering tasks to the GPU.

The rendering process typically involves:
1.  **Data Preparation**: Data from the Perspective `View` is transformed into a format suitable for GPU consumption. This often involves converting columnar data into typed arrays.
2.  **Shader Compilation**: Vertex and fragment shaders are compiled and linked into WebGL programs for each glyph type (e.g., bars, lines, arcs).
3.  **Buffer Management**: Vertex data (positions, colors, IDs) is uploaded to GPU buffers. The `WebGLContextManager` handles buffer allocation and capacity management to optimize uploads.
4.  **Drawing**: Instanced drawing is heavily used to render multiple glyphs (e.g., bars in a bar chart, arcs in a sunburst) with a single draw call, minimizing CPU overhead.
5.  **Chrome Overlay**: A 2D canvas is used for rendering non-data elements like axes, labels, legends, and tooltips, which are typically more complex to render efficiently with WebGL.

Sources:
- [packages/viewer-charts/src/ts/charts/series/series-render.ts:81-184]()
- [packages/viewer-charts/src/ts/webgl/context-manager.ts:1-50]()
- [packages/viewer-charts/src/ts/webgl/program-cache.ts:1-46]()
- [packages/viewer-charts/src/ts/webgl/instanced-attrs.ts:1-50]()

### Worker and Transport Architecture

To maintain UI responsiveness, rendering logic is offloaded to a `WorkerRenderer`. The `RendererTransport` manages communication between the main thread and the worker using a specialized `ControlMsg` protocol.

```mermaid
graph LR
    subgraph "Main Thread"
        A["RendererTransport"]
        B["HTMLPerspectiveViewerWebGLPluginElement"]
    end
    subgraph "Worker Thread"
        C["WorkerRenderer"]
        D["ChartImplementation"]
    end
    B --> A
    A -- "ControlMsg (Init, LoadAndRender)" --> C
    C --> D
    D -- "FrameBitmapMsg" --> A
```
**Diagram: Renderer Transport Architecture**

Sources:
- [packages/viewer-charts/src/ts/transport/renderer-transport.ts:116-173]()
- [packages/viewer-charts/src/ts/worker/renderer.worker.ts:101-154]()
- [packages/viewer-charts/src/ts/transport/protocol.ts:27-61]()

## Chart Types

The `viewer-charts` plugin supports a variety of chart types, each implemented as a specialized class inheriting from `ChartImplementation`.

```mermaid
graph TD
    A["ChartImplementation"] --> B["CategoricalYChart"]
    A --> C["CartesianChart"]
    B --> D["SeriesChart"]
    D --> D1["Y Bar"]
    D --> D2["Y Line"]
    D --> D3["Y Area"]
    C --> E["HeatmapChart"]
    C --> F["ScatterChart"]
    A --> G["TreemapChart"]
    A --> H["SunburstChart"]
    A --> I["CandlestickChart"]
    A --> J["MapChart"]
```
**Diagram: Chart Type Hierarchy**

Sources:
- [packages/viewer-charts/src/ts/charts/chart.ts:20-63]()
- [packages/viewer-charts/src/ts/charts/series/series.ts:113-119]()
- [packages/viewer-charts/src/ts/charts/cartesian/cartesian.ts:1-50]()
- [packages/viewer-charts/src/ts/charts/registry.ts:1-50]()

### Series Charts (Scatter, Line, Area, Bar)

The `SeriesChart` class [packages/viewer-charts/src/ts/charts/series/series.ts:113]() is a base class for charts that display data as series. It handles logic for categorical axes and numeric value axes.

Key properties of `SeriesChart`:
- `_isHorizontal`: Determines orientation (vertical vs horizontal) [packages/viewer-charts/src/ts/charts/series/series.ts:114]().
- `_bars`: Columnar storage for bar/area records, using `BarColumns` to avoid GC pressure from millions of objects [packages/viewer-charts/src/ts/charts/series/series-build.ts:130-148]().
- `_facetActive`: Tracks if small-multiples (faceting) is enabled [packages/viewer-charts/src/ts/charts/series/series.ts:159]().

Sources:
- [packages/viewer-charts/src/ts/charts/series/series.ts:113-184]()
- [packages/viewer-charts/src/ts/charts/series/series-build.ts:130-148]()

#### Treemap and Sunburst

These visualize hierarchical data. `TreemapChart` uses a squarified layout [packages/viewer-charts/src/ts/charts/treemap/treemap-render.ts:18](), while `SunburstChart` uses a radial partition [packages/viewer-charts/src/ts/charts/sunburst/sunburst-render.ts:123]().

#### Candlestick

Used for financial data, rendering open, high, low, and close prices via `drawCandlesticks` and `drawOhlc` glyphs.

Sources:
- [packages/viewer-charts/src/ts/charts/candlestick/candlestick.ts:1-50]()
- [packages/viewer-charts/src/ts/charts/candlestick/candlestick-build.ts:1-50]()

#### Map

The `MapChart` supports geographical visualization with configurable tile providers. `registerTileSource` allows runtime registration of XYZ tile providers [packages/viewer-charts/src/ts/plugin/plugin.ts:62-64]().

## Series Rendering

### Bar and Area Series

Rendering uses columnar `BarColumns` storage. The `uploadBarInstances` function performs a counting sort to emit instances in split-major order when faceted, allowing each facet to draw a contiguous range of the buffer [packages/viewer-charts/src/ts/charts/series/series-render.ts:118-184]().

Sources:
- [packages/viewer-charts/src/ts/charts/series/series-render.ts:118-184]()
- [packages/viewer-charts/src/ts/charts/series/series-build.ts:150-188]()

### Line and Scatter Series

`LineGlyph` and `ScatterGlyph` manage their own WebGL programs and buffers. Lines support various `InterpolateMode` settings (solid, transparent, skip) to handle null values [packages/viewer-charts/src/ts/charts/series/series-build.ts:71]().

Sources:
- [packages/viewer-charts/src/ts/charts/series/glyphs/draw-lines.ts:1-50]()
- [packages/viewer-charts/src/ts/charts/series/glyphs/draw-scatter.ts:1-50]()

## Interaction System

### Hover and Hit-Testing

Interaction logic resides in the worker. For `SeriesChart`, `handleBarHover` resolves the facet under the cursor and performs hit-testing against `_bars` or `_samples` [packages/viewer-charts/src/ts/charts/series/series-interact.ts:61-155]().

```mermaid
graph TD
    A["handleBarHover"] --> B{"Is Faceted?"}
    B -- "Yes" --> C["Resolve Facet Cell"]
    B -- "No" --> D["Use Main Layout"]
    C --> E["Invert Pixel to Data Coordinates"]
    D --> E
    E --> F["hitTestPoints / hitTestBars / hitTestAreas"]
    F --> G["Update _hoveredBarIdx"]
```
**Diagram: Series Chart Hit-Testing Flow**

Sources:
- [packages/viewer-charts/src/ts/charts/series/series-interact.ts:61-155]()
- [packages/viewer-charts/src/ts/interaction/tooltip-controller.ts:1-50]()

### Zoom and Pan

`ZoomController` manages the visible domain [packages/viewer-charts/src/ts/interaction/zoom-controller.ts:1-50](). In faceted mode, `facet_zoom_mode` determines if facets zoom independently or share a coordinated axis [packages/viewer-charts/src/ts/plugin/plugin.ts:106-112]().

Sources:
- [packages/viewer-charts/src/ts/interaction/zoom-controller.ts:1-50]()
- [packages/viewer-charts/src/ts/interaction/zoom-router.ts:23-27]()

## Plugin Configuration

The `FIELD_SCHEMAS` object defines the UI controls available in the settings panel, including enums for `facet_mode`, `legend_mode`, and `gradient_color_mode` [packages/viewer-charts/src/ts/plugin/plugin.ts:88-166]().

Sources:
- [packages/viewer-charts/src/ts/plugin/plugin.ts:88-166]()
- [packages/viewer-charts/src/ts/plugin/charts.ts:20]()

## Internationalization (i18n)

Chart labels and plugin settings are localized via CSS variables in `intl.css` and language-specific files (e.g., `es.css`, `ja.css`). These define content for axis roles, plugin names, and configuration labels.

| Variable | English (Default) | Japanese (`ja.css`) |
| :--- | :--- | :--- |
| `--psp-plugin-name--y-bar--content` | "Y Bar" | "アンドバー" |
| `--psp-label--facet-mode--content` | "Facet Mode" | "ファセットモード" |
| `--psp-label--include-zero--content` | "Include Zero" | "ゼロを含める" |

Sources:
- [rust/perspective-viewer/src/themes/intl/ja.css:31-154]()
- [rust/perspective-viewer/src/themes/intl/es.css:31-154]()

---

# Page: Plugin Render Limits

# Plugin Render Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector.rs](rust/perspective-viewer/src/rust/components/column_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/mod.rs](rust/perspective-viewer/src/rust/components/containers/mod.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs)
- [rust/perspective-viewer/src/rust/components/containers/split_panel.rs](rust/perspective-viewer/src/rust/components/containers/split_panel.rs)
- [rust/perspective-viewer/src/rust/components/expression_editor.rs](rust/perspective-viewer/src/rust/components/expression_editor.rs)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/components/viewer.rs](rust/perspective-viewer/src/rust/components/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)

</details>



## Purpose and Scope

This document describes the render limit mechanism that prevents browser lockups when visualizing large datasets in `perspective-viewer` plugins. It covers the `max_cells` and `max_columns` heuristics, their implementation within the `Renderer`, and the data flow between the Rust-based UI layer and JavaScript plugins.

## Overview

When a `View` produces a large result set, rendering it directly in a browser-based plugin (especially SVG or Canvas-based charts) can cause the browser to freeze. To prevent this, each plugin implements safety thresholds that require explicit user opt-in before rendering datasets that exceed predefined limits.

The protection mechanism uses two heuristic limits:
- **`max_cells`**: Maximum number of data cells (rows × columns) the plugin will render.
- **`max_columns`**: Maximum number of columns the plugin will render.

When a `View` exceeds these limits, the `Renderer` manages a `render_warning` state [rust/perspective-viewer/src/rust/renderer.rs:115-117](), allowing the UI to display a warning instead of rendering, until the user explicitly overrides the limits.

## Render Limit Architecture

The render limits are calculated and tracked within the `Renderer` and `Session` modules of the Rust viewer implementation.

### Data Flow and Validation

The following diagram maps the logical render limit check to the specific code entities involved in the process.

```mermaid
graph TB
    subgraph "Rust Layer (perspective-viewer)"
        Session["Session (session.rs)"]
        ViewStats["ViewStats (session/view_subscription.rs)"]
        Renderer["Renderer (renderer.rs)"]
        RenderLimits["RenderLimits (renderer/limits.rs)"]
        PluginStore["PluginStore (renderer/plugin_store.rs)"]
    end

    subgraph "JS Layer (plugins)"
        JsPlugin["JsPerspectiveViewerPlugin (js/plugin.rs)"]
        PluginStaticConfig["PluginStaticConfig (config.rs)"]
    end

    Session -- "provides" --> ViewStats
    ViewStats -- "row_count, column_count" --> Renderer
    Renderer -- "owns" --> PluginStore
    PluginStore -- "holds" --> JsPlugin
    JsPlugin -- "exposes" --> PluginStaticConfig
    
    Renderer -- "calculate_render_limits()" --> RenderLimits
    RenderLimits -- "compared against" --> ViewStats
    Renderer -- "sets" --> Warning["render_warning (Cell<bool>)"]

    style Renderer fill:#ffffff,stroke:#333,stroke-width:2px
    style Session fill:#ffffff,stroke:#333,stroke-width:2px
    style JsPlugin fill:#ffffff,stroke:#333,stroke-width:2px
```

The `Renderer` component orchestrates the rendering process. It maintains a `render_warning` flag [rust/perspective-viewer/src/rust/renderer.rs:115-117]() that indicates if the current data volume exceeds the active plugin's capacity. The `RenderLimits` struct [rust/perspective-viewer/src/rust/renderer.rs:42-42]() is populated by querying the plugin's static configuration.

The `Session` tracks the `ViewStats` [rust/perspective-viewer/src/rust/session.rs:37-37](), which includes the actual number of rows and columns currently produced by the engine. These stats are used by the `Renderer` to decide whether to trigger a draw or display a warning.

**Sources:**
- [rust/perspective-viewer/src/rust/renderer.rs:42-42]()
- [rust/perspective-viewer/src/rust/renderer.rs:115-117]()
- [rust/perspective-viewer/src/rust/session.rs:37-37]()
- [rust/perspective-viewer/src/rust/renderer.rs:137-138]()

## Implementation Details

### Renderer and Limits Calculation
The `Renderer` uses `DebounceSlot` and `DebounceMutex` to manage the lifecycle of render calls [rust/perspective-viewer/src/rust/renderer.rs:100-101](). When a render is triggered, it evaluates the `RenderLimits`. 

The `RenderLimits` are typically sourced from the `PluginStaticConfig` associated with the active plugin [rust/perspective-viewer/src/rust/components/column_selector.rs:70-70](). This configuration includes the thresholds for cells and columns.

### Session Metadata and Stats
The `SessionMetadata` struct maintains the schema information [rust/perspective-viewer/src/rust/session/metadata.rs:34-35](). This metadata, combined with `ViewStats`, allows the `Renderer` to determine the dimensions of the dataset before requesting it from the engine. 

- `SessionMetadata` tracks the `table_schema` and `view_schema` [rust/perspective-viewer/src/rust/session/metadata.rs:65-73]().
- `ViewStats` provides the dynamic row count of the current `View`.

**Sources:**
- [rust/perspective-viewer/src/rust/renderer.rs:100-101]()
- [rust/perspective-viewer/src/rust/session/metadata.rs:34-35]()
- [rust/perspective-viewer/src/rust/session/metadata.rs:65-73]()
- [rust/perspective-viewer/src/rust/components/column_selector.rs:70-70]()

## Plugin-to-Custom Element Mapping

The `PerspectiveViewerElement` manages the plugin registration through the `PLUGIN_REGISTRY` [rust/perspective-viewer/src/rust/lib.rs:128-129](). Each plugin is a Custom Element that must adhere to the `JsPerspectiveViewerPlugin` interface [rust/perspective-viewer/src/rust/custom_events.rs:26-26]().

```mermaid
graph LR
    subgraph "Registry Entities"
        Registry["PLUGIN_REGISTRY (renderer/registry.rs)"]
        Element["PerspectiveViewerElement (custom_elements/viewer.rs)"]
    end

    subgraph "Plugin Entities"
        JsPlugin["JsPerspectiveViewerPlugin (js/plugin.rs)"]
        StaticConfig["PluginStaticConfig (config.rs)"]
        Limits["max_cells / max_columns"]
    end

    Element -- "calls" --> Registry
    Registry -- "manages" --> JsPlugin
    JsPlugin -- "provides" --> StaticConfig
    StaticConfig -- "defines" --> Limits

    style Registry fill:#ffffff,stroke:#333,stroke-width:2px
    style JsPlugin fill:#ffffff,stroke:#333,stroke-width:2px
```

When a plugin is activated, the `Renderer` retrieves its `PluginStaticConfig` to determine the appropriate `RenderLimits`. This configuration is passed through the component hierarchy, for example, to the `ColumnSelector` [rust/perspective-viewer/src/rust/components/column_selector.rs:70-70]() and `SettingsPanel`.

**Sources:**
- [rust/perspective-viewer/src/rust/lib.rs:128-129]()
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-170]()
- [rust/perspective-viewer/src/rust/components/column_selector.rs:70-70]()
- [rust/perspective-viewer/src/rust/custom_events.rs:26-26]()

## UI Feedback and Overrides

The `StatusBar` component [rust/perspective-viewer/src/rust/components/status_bar.rs:103-104]() consumes the `update_count` and session properties to display the status of the current render. 

1. **Warning State**: If `RenderLimits` are exceeded, the `Renderer` sets `render_warning` to `true` [rust/perspective-viewer/src/rust/renderer.rs:115-117]().
2. **User Interaction**: The `StatusBar` or the plugin's own UI displays a "Too much data" message.
3. **Override**: The user can click a "Render anyway" button. This typically involves updating the `plugin_config` within the `ViewerConfig` to bypass the limit for the current view.
4. **Updating Spinner**: While the render is in flight, the `in_flight_config_runs` counter in the `Session` [rust/perspective-viewer/src/rust/session.rs:83-83]() increments, which the `StatusIndicator` [rust/perspective-viewer/src/rust/components/status_bar.rs:18-18]() uses to show a spinner.

**Sources:**
- [rust/perspective-viewer/src/rust/renderer.rs:115-117]()
- [rust/perspective-viewer/src/rust/session.rs:83-83]()
- [rust/perspective-viewer/src/rust/components/status_bar.rs:18-18]()
- [rust/perspective-viewer/src/rust/components/status_bar.rs:103-104]()

## Performance Optimization: Data Windowing

For plugins like the `Datagrid`, limits are less restrictive because they implement **Data Windowing** (Virtual Scrolling). Instead of rendering all cells, the plugin only requests and renders a `ViewWindow` [rust/perspective-viewer/src/rust/renderer.rs:105-105]().

The `Renderer` facilitates this by providing the `ViewWindow` to the plugin, which then uses it to fetch a specific slice of data from the `View`. This allows the Datagrid to handle millions of rows while staying within the browser's memory and rendering constraints.

**Sources:**
- [rust/perspective-viewer/src/rust/renderer.rs:105-105]()
- [rust/perspective-viewer/src/rust/renderer.rs:34-34]()

---

# Page: Workspace (Multi-Panel Layout)

# Workspace (Multi-Panel Layout)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [rust/bundle/Cargo.toml](rust/bundle/Cargo.toml)
- [rust/bundle/main.rs](rust/bundle/main.rs)
- [rust/perspective-server/src/ffi.rs](rust/perspective-server/src/ffi.rs)
- [rust/perspective-server/src/lib.rs](rust/perspective-server/src/lib.rs)
- [rust/perspective-server/src/local_session.rs](rust/perspective-server/src/local_session.rs)
- [rust/perspective-viewer/src/rust/components/column_selector.rs](rust/perspective-viewer/src/rust/components/column_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/mod.rs](rust/perspective-viewer/src/rust/components/containers/mod.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs)
- [rust/perspective-viewer/src/rust/components/containers/split_panel.rs](rust/perspective-viewer/src/rust/components/containers/split_panel.rs)
- [rust/perspective-viewer/src/rust/components/expression_editor.rs](rust/perspective-viewer/src/rust/components/expression_editor.rs)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/components/viewer.rs](rust/perspective-viewer/src/rust/components/viewer.rs)
- [rust/perspective-viewer/src/rust/config/viewer_config.rs](rust/perspective-viewer/src/rust/config/viewer_config.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)

</details>



The Perspective Workspace system provides a high-performance, multi-panel layout manager built directly into the `perspective-viewer` Rust crate. It enables complex arrangements of visualizations, master/detail filtering, and global state management. Formerly a separate `@perspective-dev/workspace` package, this functionality is now integrated into the core viewer using the Yew framework and a custom Rust-based layout engine.

## Overview and Integration

The Workspace is managed by the `Workspace` struct [rust/perspective-viewer/src/rust/workspace/mod.rs:53](), which orchestrates multiple `Panel` instances. Each `Panel` contains its own `Session` and `Renderer`, allowing independent data queries and plugin states within a single `<perspective-viewer>` element.

### Core Entities

| Entity | Description |
| :--- | :--- |
| `Workspace` | The top-level container managing the collection of panels and global filters. |
| `Panel` | A single visualization unit containing a `Session`, `Renderer`, and a unique `PanelId`. |
| `PanelId` | A unique identifier (string) for a panel, used for DOM slotting and configuration targeting. |
| `PerspectiveViewer` | The root Yew component that renders the Workspace layout. |

Sources:
* [rust/perspective-viewer/src/rust/workspace/mod.rs:53-100]()
* [rust/perspective-viewer/src/rust/components/viewer.rs:62-63]()
* [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-170]()

## Layout Management

The Workspace uses a combination of Rust-side state and Yew-based rendering to manage panels. Panels are mounted into the browser's Shadow DOM using a "slotting" mechanism, where each panel's plugin element is assigned a `slot` attribute corresponding to its `PanelId`.

### Panel Lifecycle

Panels are added via the `addPanel` method on the `PerspectiveViewerElement` [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:188-210](). The `Workspace` manages the active panel state, which determines which panel's settings are currently visible in the sidebar.

#### Diagram: Workspace Entity Relationship

```mermaid
graph TD
    subgraph "PerspectiveViewerElement (Custom Element)"
        ROOT["Root Component (Yew)"]
        WS["Workspace (Rust Struct)"]
    end

    subgraph "Workspace State"
        PANELS["HashMap<PanelId, Panel>"]
        ACTIVE["active_id: Option<PanelId>"]
        GF["global_filters: Vec<Filter>"]
    end

    subgraph "Panel Instance"
        S["Session"]
        R["Renderer"]
        PID["PanelId"]
    end

    ROOT --> WS
    WS --> PANELS
    WS --> ACTIVE
    WS --> GF
    PANELS --> S
    PANELS --> R
    PANELS --> PID
```

Sources:
* [rust/perspective-viewer/src/rust/workspace/mod.rs:53-60]()
* [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-170]()
* [rust/perspective-viewer/src/rust/components/viewer.rs:71-139]()

## Master/Detail and Global Filters

The Workspace implements a "Master/Detail" pattern where selections in one panel (the "Master") can drive filters in all other panels (the "Details").

### Selection Flow

1.  **Event Capture**: When a user clicks a data point in a plugin, the plugin dispatches a `perspective-click` or `perspective-select` event.
2.  **Global Filter Listener**: The `PerspectiveViewer` component attaches a `_global_filter_listener` [rust/perspective-viewer/src/rust/components/viewer.rs:136]() to the host element.
3.  **Filter Application**: Selections are translated into `Filter` objects and stored in `Workspace::global_filters`.
4.  **Propagation**: The `Workspace` ensures these filters are applied to the `ViewConfig` of all panels, triggering data updates across the entire layout.

### Global Filter Bar
Global filters are rendered in the `StatusBar` [rust/perspective-viewer/src/rust/components/status_bar.rs:103]() using the `GlobalFilterBar` component [rust/perspective-viewer/src/rust/components/status_bar.rs:22](). This provides a UI for users to view and remove filters that were applied via master interactions.

Sources:
* [rust/perspective-viewer/src/rust/components/viewer.rs:102-106]()
* [rust/perspective-viewer/src/rust/components/viewer.rs:136-137]()
* [rust/perspective-viewer/src/rust/components/status_bar.rs:58-66]()
* [rust/perspective-viewer/src/rust/custom_events.rs:96-130]()

## Save and Restore

The Workspace state can be serialized into a `WorkspaceConfig` and restored later. This configuration includes the layout structure, global filters, and individual `ViewerConfig` objects for every panel.

### WorkspaceConfig Structure

The `WorkspaceConfig` [rust/perspective-viewer/src/rust/config/viewer_config.rs]() (exposed via `JsWorkspaceConfigUpdate`) contains:
*   `viewers`: A map of `PanelId` to `ViewerConfig`.
*   `layout`: The hierarchical arrangement of panels (e.g., tabs, splits).
*   `global_filters`: The set of filters currently applied across the workspace.

### Implementation Functions

*   **`saveWorkspace`**: Traverses the `Workspace` panels, calling `save()` on each panel's `Session` and `Renderer` to build the full config [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:91-98]().
*   **`restoreWorkspace`**: Takes a `WorkspaceConfig`, clears existing panels, and reconstructs the panel set and layout [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:87-89]().

#### Diagram: Config Save/Restore Data Flow

```mermaid
sequenceDiagram
    participant JS as JavaScript API
    participant CE as PerspectiveViewerElement
    participant WS as Workspace (Rust)
    participant P as Panel (Session/Renderer)

    JS->>CE: saveWorkspace()
    CE->>WS: get_config()
    loop For each Panel
        WS->>P: save_config()
        P-->>WS: ViewerConfig
    end
    WS-->>CE: WorkspaceConfig
    CE-->>JS: Promise<WorkspaceConfig>
```

Sources:
* [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:87-98]()
* [rust/perspective-viewer/src/rust/workspace/mod.rs:100-150]()
* [rust/perspective-viewer/src/rust/config/viewer_config.rs:1-50]()

## UI Components and Layout Containers

The visual layout is managed by specialized Yew components designed for resizing and splitting.

### SplitPanel
The `SplitPanel` [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:148]() is a core layout primitive. It supports:
*   **Orientation**: Horizontal or vertical splitting [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:34]().
*   **Resizing**: A mouse-draggable divider for apportioning width/height [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:133-134]().
*   **Deferred Rendering**: A `deferred` mode where geometry updates are gated until content is ready [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:71-72]().

### ScrollPanel
Used in the settings sidebar, the `ScrollPanel` [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs]() provides a virtualized or managed scrolling area for column selectors and configuration menus, ensuring the UI remains responsive even with hundreds of columns.

Sources:
* [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:22-79]()
* [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:126-131]()
* [rust/perspective-viewer/src/rust/components/column_selector.rs:41-42]()

---

# Page: React Bindings

# React Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/esbuild-clickhouse-virtual/package.json](examples/esbuild-clickhouse-virtual/package.json)
- [examples/esbuild-duckdb-virtual/package.json](examples/esbuild-duckdb-virtual/package.json)
- [examples/esbuild-remote/package.json](examples/esbuild-remote/package.json)
- [examples/python-clickhouse-virtual/package.json](examples/python-clickhouse-virtual/package.json)
- [examples/python-duckdb-virtual/package.json](examples/python-duckdb-virtual/package.json)
- [examples/python-polars-virtual/package.json](examples/python-polars-virtual/package.json)
- [examples/react-example/package.json](examples/react-example/package.json)
- [examples/react-example/src/index.css](examples/react-example/src/index.css)
- [examples/react-example/src/index.tsx](examples/react-example/src/index.tsx)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/react/src/index.tsx](packages/react/src/index.tsx)
- [packages/react/src/utils.tsx](packages/react/src/utils.tsx)
- [packages/react/src/viewer.tsx](packages/react/src/viewer.tsx)
- [packages/react/test/js/basic.story.tsx](packages/react/test/js/basic.story.tsx)
- [packages/react/test/js/index.css](packages/react/test/js/index.css)
- [packages/react/test/js/react.spec.tsx](packages/react/test/js/react.spec.tsx)
- [packages/react/test/js/workspace.story.tsx](packages/react/test/js/workspace.story.tsx)
- [rust/perspective-js/test/js/duckdb/client.spec.js](rust/perspective-js/test/js/duckdb/client.spec.js)
- [rust/perspective-viewer/src/rust/workspace.rs](rust/perspective-viewer/src/rust/workspace.rs)

</details>



## Purpose and Scope

The React Bindings provide React component wrappers around Perspective's core visualization components, enabling seamless integration of `<perspective-viewer>` elements into React applications. This page documents the `@perspective-dev/react` package, its component API, data flow, and implementation details using React hooks and custom element refs.

The package specifically handles the imperative lifecycle of the WebAssembly-backed Custom Elements within React's declarative rendering model.

**Sources:** [packages/react/package.json:4](), [packages/react/src/viewer.tsx:172-180]()

---

## Monorepo Context

The `@perspective-dev/react` package is a workspace package that depends on the core client and viewer packages. It is designed to be used alongside plugin packages which provide the actual rendering logic (e.g., datagrid and charts).

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        ReactWrapper["React Component Wrapper"]
        CustomElement["Custom Element"]
        EventHandling["Event Bridge"]
        WorkspaceConfig["Multi-Panel Config"]
    end
    
    subgraph "Code Entity Space"
        PerspectiveViewerImpl["PerspectiveViewerImpl<br/>(packages/react/src/viewer.tsx)"]
        HTMLPerspectiveViewerElement["HTMLPerspectiveViewerElement<br/>(packages/viewer/src/ts/perspective-viewer.ts)"]
        usePspListener["usePspListener<br/>(packages/react/src/utils.tsx)"]
        WorkspaceRust["Workspace Module<br/>(rust/perspective-viewer/src/rust/workspace.rs)"]
    end
    
    ReactWrapper -.-> PerspectiveViewerImpl
    CustomElement -.-> HTMLPerspectiveViewerElement
    EventHandling -.-> usePspListener
    WorkspaceConfig -.-> WorkspaceRust
```

**Sources:** [packages/react/src/viewer.tsx:18](), [packages/react/src/utils.tsx:16](), [packages/react/package.json:37-41]()

---

## PerspectiveViewer Component

The `PerspectiveViewer` component wraps the `<perspective-viewer>` custom element. It manages the internal reference to the custom element and synchronizes props like `client` and `config`. Note that in recent versions, the workspace functionality (multi-panel layouts) has been integrated into the core viewer element, and the React component handles both single-view and multi-panel configurations.

### Implementation Details

The component manages the lifecycle of the viewer element through several key hooks:
1.  **`useState`**: Stores a reference to the `HTMLPerspectiveViewerElement` once it's rendered via the `ref` attribute [packages/react/src/viewer.tsx:19-20]().
2.  **`useEffect` (Cleanup)**: Calls `viewer?.delete()` when the component unmounts to release WebAssembly resources [packages/react/src/viewer.tsx:22-26]().
3.  **`useEffect` (Data and Config)**: 
    - If `props.client` is undefined, it calls `viewer.eject()` [packages/react/src/viewer.tsx:35-37]().
    - Otherwise, it calls `viewer.load(props.client)` [packages/react/src/viewer.tsx:40]().
    - If a `config` is provided, it determines whether to call `restoreWorkspace()` (for multi-panel layouts containing a `panels` key) or `restore()` (for standard views) [packages/react/src/viewer.tsx:45-49]().
4.  **`usePspListener`**: A custom utility hook that bridges Perspective's Custom Events to React callbacks [packages/react/src/viewer.tsx:57-64]().

### Data Flow and Event Bridging

```mermaid
sequenceDiagram
    participant App as React Application
    participant Wrapper as PerspectiveViewer (React)
    participant CustomElem as perspective-viewer (Custom Element)
    
    App->>Wrapper: Set client prop (Table | Client)
    Wrapper->>CustomElem: load(client)
    
    App->>Wrapper: Set config prop (ViewerConfigUpdate)
    alt is Workspace
        Wrapper->>CustomElem: restoreWorkspace(config)
    else is Standard
        Wrapper->>CustomElem: restore(config)
    end
    
    CustomElem->>CustomElem: User interacts (e.g., changes config)
    CustomElem->>Wrapper: Dispatch "perspective-config-update"
    Wrapper->>App: onConfigUpdate(newConfig)
```

**Sources:** [packages/react/src/viewer.tsx:18-78](), [examples/react-example/src/index.tsx:127-131]()

---

## Component Props

The `PerspectiveViewerProps` interface defines the interaction surface between React and Perspective.

| Prop | Type | Description |
| :--- | :--- | :--- |
| `client` | `Client \| Table \| Promise<...>` | The data source. Forwarded to the element's `load()` method [packages/react/src/viewer.tsx:100](). |
| `config` | `ViewerConfigUpdate \| WorkspaceConfigUpdate` | Declarative state for the viewer. Uses structural comparison to prevent unnecessary restores [packages/react/src/viewer.tsx:120](). |
| `onConfigUpdate` | `(config) => void` | Triggered by `perspective-config-update` event [packages/react/src/viewer.tsx:129](). |
| `onClick` | `(detail) => void` | Triggered by `perspective-click` event [packages/react/src/viewer.tsx:136](). |
| `onSelect` | `(detail) => void` | Triggered by `perspective-select` event [packages/react/src/viewer.tsx:142](). |

**Sources:** [packages/react/src/viewer.tsx:83-167]()

---

## Example Integration

A typical React application must initialize the Perspective environment before rendering components. This involves fetching the WASM binaries and initializing the server/client.

### Initialization Pattern

```typescript
import perspective from "@perspective-dev/client";
import perspective_viewer from "@perspective-dev/viewer";

// Load WASM files
import SERVER_WASM from "@perspective-dev/server/dist/wasm/perspective-server.wasm";
import CLIENT_WASM from "@perspective-dev/viewer/dist/wasm/perspective-viewer.wasm";

await Promise.all([
    perspective.init_server(fetch(SERVER_WASM)),
    perspective_viewer.init_client(fetch(CLIENT_WASM)),
]);
```

**Sources:** [examples/react-example/src/index.tsx:38-44](), [packages/react/test/js/workspace.story.tsx:28-36]()

### Workspace vs. Standard Usage

The same `PerspectiveViewer` component is used for both single-table views and multi-panel workspaces by varying the `config` shape.

```tsx
// Standard View
<PerspectiveViewer client={table} config={{ group_by: ["State"] }} />

// Multi-Panel Workspace
const workspaceConfig = {
    layout: { type: "split-layout", ... },
    panels: { one: { table: "data", ... } }
};
<PerspectiveViewer client={worker} config={workspaceConfig} />
```

**Sources:** [examples/react-example/src/index.tsx:150-164](), [packages/react/test/js/workspace.story.tsx:43-69]()

---

## Lifecycle Management Summary

| Action | React Implementation | Imperative Target |
| :--- | :--- | :--- |
| **Mount/Ref** | `ref={setViewer}` | Capture `HTMLPerspectiveViewerElement` [packages/react/src/viewer.tsx:68]() |
| **Data Load** | `useEffect(..., [props.client])` | `viewer.load(client)` [packages/react/src/viewer.tsx:40]() |
| **State Restore** | `useEffect(..., [props.config])` | `viewer.restore(config)` or `restoreWorkspace()` [packages/react/src/viewer.tsx:46-48]() |
| **Event Bridge** | `usePspListener` | `addEventListener` with auto-cleanup [packages/react/src/utils.tsx:16]() |
| **Unmount** | `useEffect` return cleanup | `viewer.delete()` [packages/react/src/viewer.tsx:24]() |

**Sources:** [packages/react/src/viewer.tsx:18-78](), [packages/react/src/utils.tsx:16]()

---

# Page: JupyterLab Extension

# JupyterLab Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/anywidget/src/js/index.js](packages/anywidget/src/js/index.js)
- [packages/jupyterlab/package.json](packages/jupyterlab/package.json)
- [packages/jupyterlab/test/jupyter/widget.spec.mjs](packages/jupyterlab/test/jupyter/widget.spec.mjs)
- [packages/viewer-datagrid/src/css/mitered-headers.css](packages/viewer-datagrid/src/css/mitered-headers.css)
- [rust/perspective-python/perspective/templates/exported_widget.html.template](rust/perspective-python/perspective/templates/exported_widget.html.template)
- [rust/perspective-python/perspective/tests/widget/test_widget_html_export.py](rust/perspective-python/perspective/tests/widget/test_widget_html_export.py)
- [rust/perspective-python/perspective/widget/__init__.py](rust/perspective-python/perspective/widget/__init__.py)
- [rust/perspective-python/perspective/widget/viewer/viewer.py](rust/perspective-python/perspective/widget/viewer/viewer.py)
- [rust/perspective-python/perspective/widget/viewer/viewer_traitlets.py](rust/perspective-python/perspective/widget/viewer/viewer_traitlets.py)
- [rust/perspective-viewer/src/css/config-selector.css](rust/perspective-viewer/src/css/config-selector.css)
- [rust/perspective-viewer/src/rust/components/viewer/render.rs](rust/perspective-viewer/src/rust/components/viewer/render.rs)

</details>



This page documents the `@perspective-dev/jupyterlab` extension, which integrates Perspective into the JupyterLab environment. It covers the `PerspectiveWidget` for interactive data visualization within notebooks, how Perspective renders in JupyterLab, and the underlying JupyterLab plugin architecture.

## Overview of `@perspective-dev/jupyterlab`

The `@perspective-dev/jupyterlab` package provides the frontend components to render Perspective visualizations within Jupyter notebooks. It is implemented as a JupyterLab prebuilt extension that provides file renderers for `CSV`, `JSON`, and `Arrow` formats. The interactive `PerspectiveWidget` itself is shipped via the `perspective-python` wheel using the `anywidget` framework for robust synchronization between Python and JavaScript.

Sources:
* [packages/jupyterlab/package.json:2-4]()
* [rust/perspective-python/perspective/widget/__init__.py:38-46]()

## `PerspectiveWidget` Integration

The `PerspectiveWidget` class is the primary interface for using Perspective in a Jupyter environment. It inherits from `anywidget.AnyWidget` and `PerspectiveViewer`.

### Creating a `PerspectiveWidget`

A `PerspectiveWidget` can be instantiated with various data sources, including a `perspective.Table`, a raw dataset (dictionary, list, Pandas DataFrame), or a schema.

```python
from perspective.widget import PerspectiveWidget
import perspective

# From a dataset
data = {"a": [1, 2, 3], "b": ["foo", "bar", "baz"]}
widget = PerspectiveWidget(data, group_by=["a"], sort=[["b", "desc"]])

# Update the underlying table to refresh the UI
widget.table.update({"a": [4, 5]})
```

Sources:
* [rust/perspective-python/perspective/widget/__init__.py:97-128]()
* [rust/perspective-python/perspective/widget/__init__.py:133-173]()

### Widget Configuration and State Synchronization

State synchronization is handled by `traitlets` in the `PerspectiveTraitlets` class. These attributes are automatically synchronized between the Python kernel and the browser frontend.

| Traitlet | Type | Description |
| :--- | :--- | :--- |
| `plugin` | `Unicode` | The active visualization plugin (e.g., "Datagrid"). |
| `columns` | `List` | The columns currently displayed in the viewer. |
| `group_by` | `List` | Columns used for row-level grouping/pivoting. |
| `split_by` | `List` | Columns used for column-level splitting/pivoting. |
| `aggregates` | `Dict` | Mapping of column names to aggregate functions. |
| `sort` | `List` | Sorting configuration (e.g., `[["column", "desc"]]`). |
| `filter` | `List` | Filtering configuration. |
| `expressions` | `Dict` | Custom calculated columns. |
| `theme` | `Unicode` | The active UI theme. |
| `binding_mode` | `Enum` | Either "server" or "client-server". |

Sources:
* [rust/perspective-python/perspective/widget/viewer/viewer_traitlets.py:20-58]()
* [rust/perspective-python/perspective/widget/viewer/viewer.py:36-50]()

### Diagram: `PerspectiveWidget` Data Flow

The data flow bridges the Python `PerspectiveViewer` logic to the browser-side `anywidget` implementation.

```mermaid
graph TD
    subgraph "Python Kernel (Natural Language Space)"
        A["PerspectiveWidget (Class)"] -->|inherits| B["PerspectiveViewer"]
        A -->|inherits| C["anywidget.AnyWidget"]
        B -->|defines| D["PerspectiveTraitlets"]
        D -->|syncs| E["plugin, columns, sort, etc."]
    end

    subgraph "Frontend (Code Entity Space)"
        F["perspective-anywidget.js"] -->|imports| G["@perspective-dev/client"]
        F -->|imports| H["@perspective-dev/viewer"]
        F -->|defines| I["render() function"]
        I -->|creates| J["perspective-viewer (Custom Element)"]
        J -->|calls| K["viewer.restore(traits)"]
    end

    E <== "anywidget Comm" ==> I
```
Title: "PerspectiveWidget Data Flow"
Sources:
* [rust/perspective-python/perspective/widget/__init__.py:97-132]()
* [rust/perspective-python/perspective/widget/viewer/viewer_traitlets.py:20-58]()
* [packages/anywidget/src/js/index.js:92-154]()

## JupyterLab Plugin Architecture

The `@perspective-dev/jupyterlab` extension integrates into the JupyterLab environment as a standard extension, while the widget logic is increasingly decoupled into the `anywidget` package for better compatibility across Jupyter environments (Notebook, Lab, VS Code).

### `package.json` Configuration

The extension is defined as a JupyterLab prebuilt extension.

* **Extension Metadata**: Marked with `"extension": true` and identifies `perspective-python` as its server-side base.
* **Dependencies**: It workspace-links core Perspective packages like `@perspective-dev/viewer`, `@perspective-dev/viewer-datagrid`, and `@perspective-dev/viewer-charts`.
* **Renderers**: Provides renderers for specific file types via the JupyterLab `DocumentRegistry`.

Sources:
* [packages/jupyterlab/package.json:2-4]()
* [packages/jupyterlab/package.json:25-32]()
* [packages/jupyterlab/package.json:41-55]()

### Static HTML Export

Perspective supports exporting widgets to standalone HTML. This is used when a notebook is saved as a static file. The export uses a template that fetches Perspective from a CDN and embeds the data as a Base64-encoded Arrow file.

Sources:
* [rust/perspective-python/perspective/templates/exported_widget.html.template:1-39]()
* [rust/perspective-python/perspective/tests/widget/test_widget_html_export.py:57-90]()

### Diagram: Extension and Widget Architecture

This diagram maps the relationship between the JupyterLab extension and the `anywidget` components.

```mermaid
graph TD
    subgraph "JupyterLab Plugin (@perspective-dev/jupyterlab)"
        J1["package.json"] -->|defines| J2["Extension Entrypoint"]
        J2 -->|registers| J3["File Renderers (CSV, Arrow)"]
    end

    subgraph "Widget Logic (@perspective-dev/anywidget)"
        W1["perspective-anywidget.js"] -->|exports| W2["render({ model, el })"]
        W2 -->|initializes| W3["perspective-viewer"]
        W3 -->|loads| W4["perspective.Table"]
        W2 -->|sets up| W5["Bidirectional Config Sync"]
    end

    subgraph "Python Integration (perspective-python)"
        P1["PerspectiveWidget"] -->|references| W1
        P1 -->|manages| P2["PerspectiveTable"]
    end

    J3 -.->|uses| W3
```
Title: "Extension and Widget Architecture"
Sources:
* [packages/jupyterlab/package.json:2-4]()
* [packages/anywidget/src/js/index.js:92-151]()
* [rust/perspective-python/perspective/widget/__init__.py:130-131]()

---

# Page: Configuration and State

# Configuration and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/config/view_config.rs](rust/perspective-client/src/rust/config/view_config.rs)
- [rust/perspective-server/cpp/perspective/src/include/perspective/config.h](rust/perspective-server/cpp/perspective/src/include/perspective/config.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h](rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h)
- [rust/perspective-viewer/src/rust/components/form/debug.rs](rust/perspective-viewer/src/rust/components/form/debug.rs)
- [rust/perspective-viewer/src/rust/components/settings_panel.rs](rust/perspective-viewer/src/rust/components/settings_panel.rs)
- [rust/perspective-viewer/src/rust/config/view_config.rs](rust/perspective-viewer/src/rust/config/view_config.rs)
- [rust/perspective-viewer/src/rust/session/column_defaults_update.rs](rust/perspective-viewer/src/rust/session/column_defaults_update.rs)
- [rust/perspective-viewer/src/rust/session/props.rs](rust/perspective-viewer/src/rust/session/props.rs)
- [rust/perspective-viewer/src/rust/session/replace_expression_update.rs](rust/perspective-viewer/src/rust/session/replace_expression_update.rs)
- [rust/perspective-viewer/src/rust/session/view_subscription.rs](rust/perspective-viewer/src/rust/session/view_subscription.rs)
- [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts](rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts)

</details>



This document describes the configuration system that controls how Perspective displays and processes data. Configuration in Perspective consists of two primary structures: `ViewConfig` (data processing configuration) and `ViewerConfig` (complete UI state including `ViewConfig`). These configurations control aggregations, filters, sorting, grouping, column visibility, plugin selection, themes, and all other visual and computational aspects of the viewer.

For information about how the Session manages state lifecycle and subscriptions, see [Session Management](#6.4.1). For details on how plugins use configuration, see [Datagrid Plugin](#8.3).

---

## Configuration Architecture Overview

Configuration in Perspective follows a hierarchical structure where `ViewerConfig` wraps `ViewConfig` along with viewer-specific settings. The system is designed to allow partial updates through `ViewConfigUpdate` and `ViewerConfigUpdate` structs, which use optional fields to represent incremental changes.

### Configuration Hierarchy and Data Flow

Perspective bridges the gap between high-level user intent and low-level engine execution through a structured configuration flow.

```mermaid
graph TB
    UserAction["User Interaction<br/>(UI, API calls)"]
    
    subgraph "Configuration Layer"
        ViewerConfig["ViewerConfig<br/>rust/perspective-viewer/src/rust/config/viewer_config.rs"]
        ViewConfig["ViewConfig<br/>rust/perspective-client/src/rust/config/view_config.rs"]
        
        ViewerConfig -->|"#[serde(flatten)]"| ViewConfig
    end
    
    subgraph "ViewConfig Entities"
        GroupBy["group_by: Vec&lt;String&gt;"]
        SplitBy["split_by: Vec&lt;String&gt;"]
        Columns["columns: Vec&lt;Option&lt;String&gt;&gt;"]
        Filter["filter: Vec&lt;Filter&gt;"]
        Sort["sort: Vec&lt;Sort&gt;"]
        Aggregates["aggregates: HashMap&lt;String, Aggregate&gt;"]
        Expressions["expressions: Expressions"]
    end
    
    subgraph "ViewerConfig Entities"
        Plugin["plugin: String"]
        PluginConfig["plugin_config: serde_json::Value"]
        Settings["settings: bool"]
        Theme["theme: Option&lt;String&gt;"]
        Title["title: Option&lt;String&gt;"]
        ColumnsConfig["columns_config: ColumnConfigMap"]
    end
    
    UserAction --> ViewerConfig
    ViewConfig --> GroupBy
    ViewConfig --> SplitBy
    ViewConfig --> Columns
    ViewConfig --> Filter
    ViewConfig --> Sort
    ViewConfig --> Aggregates
    ViewConfig --> Expressions
    
    ViewerConfig --> Plugin
    ViewerConfig --> PluginConfig
    ViewerConfig --> Settings
    ViewerConfig --> Theme
    ViewerConfig --> Title
    ViewerConfig --> ColumnsConfig
    
    Session["Session<br/>rust/perspective-viewer/src/rust/session/mod.rs"]
    Renderer["Renderer<br/>rust/perspective-viewer/src/rust/renderer/mod.rs"]
    View["View<br/>rust/perspective-client/src/rust/view.rs"]
    
    ViewerConfig -->|"save()/restore()"| Session
    ViewConfig --> View
    Plugin --> Renderer
```

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:113-155](), [rust/perspective-viewer/src/rust/session/props.rs:38-67](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:26-33]()

---

## ViewConfig Structure

`ViewConfig` defines how data is processed by the Perspective engine. It is the primary interface for the C++ engine's `t_view_config` class [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:36-66]().

### Core ViewConfig Fields

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `group_by` | `Vec<String>` | Columns to group by (row pivots) |
| `split_by` | `Vec<String>` | Columns to split by (column pivots) |
| `columns` | `Vec<Option<String>>` | Visible columns in order |
| `filter` | `Vec<Filter>` | Filter expressions to apply |
| `sort` | `Vec<Sort>` | Sort specifications |
| `aggregates` | `HashMap<String, Aggregate>` | Custom aggregation operation per column |
| `expressions` | `Expressions` | Computed columns defined by expressions |
| `group_rollup_mode` | `GroupRollupMode` | Controls rollup behavior (Rollup, Flat, Total) |
| `split_rollup_mode` | `SplitRollupMode` | Controls split behavior (Flat, Rollup) |

The `ViewConfig` struct [rust/perspective-client/src/rust/config/view_config.rs:113-155]() is the source of truth for the engine's query state. It supports complex operations like `create_replace_expression_update` [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]() to handle user edits to computed columns.

For in-depth details about all `ViewConfig` fields, see [ViewConfig Structure](#9.1).

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:113-155](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:36-66](), [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]()

---

## ViewerConfig Structure

`ViewerConfig` extends `ViewConfig` with viewer-specific settings including plugin selection, user theme, presentation configuration, and metadata. It represents the complete serializable state of a `<perspective-viewer>`.

### Configuration Update Logic
When a user interacts with the UI (e.g., dragging a column), the system generates a `ViewConfigUpdate` [rust/perspective-client/src/rust/config/view_config.rs:161-220](). The `SessionProps` struct uses helpers like `set_update_column_defaults` [rust/perspective-viewer/src/rust/session/props.rs:141-152]() to ensure that updates result in a valid engine state, such as ensuring a scatter plot has the minimum required numeric columns.

For comprehensive details, see [ViewerConfig Structure](#9.2).

**Sources:** [rust/perspective-viewer/src/rust/session/props.rs:38-67](), [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-166]()

---

## Aggregate Types and Operations

Aggregates define how columns are computed when data is grouped. Perspective supports both simple single-parameter (e.g., "sum", "mean") and multi-parameter aggregates (e.g., "weighted mean").

### Aggregate Data Structure
Aggregates are stored in a `HashMap` within the `ViewConfig` [rust/perspective-client/src/rust/config/view_config.rs:150](). The engine translates these into `t_aggspec` objects in C++ [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:111]().

For detailed explanation of supported aggregates, see [Aggregate Types and Operations](#9.3).

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:150](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:111]()

---

## Expression Language

Expressions allow defining computed columns using the ExprTk expression language. The `Expressions` type is a wrapper around a `HashMap<String, String>` mapping aliases to formula strings [rust/perspective-client/src/rust/config/view_config.rs:140]().

- **Validation**: Expressions are validated against the `SessionMetadata` before being applied to the engine.
- **Replacement**: When an expression is edited, `create_replace_expression_update` [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]() updates all references to that expression across pivots, filters, and sorts.

For in-depth documentation and editor UI, see [Expressions Engine](#9.4).

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:140](), [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]()

---

## Column Styling and Formatting

Column-level styling (number formatting, color ranges, etc.) is managed via the `columns_config` field. The `SettingsPanel` [rust/perspective-viewer/src/rust/components/settings_panel.rs:140-166]() provides the UI for these configurations, allowing users to toggle between "Style" and "Attributes" tabs in the `ColumnSettingsSidebar` [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts:24-59]().

For complete details see [Column Styling and Formatting](#9.5).

**Sources:** [rust/perspective-viewer/src/rust/components/settings_panel.rs:140-166](), [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts:24-59]()

---

## SessionMetadata

`SessionMetadata` is the bridge between the raw `Table` schema and the `ViewConfig`. It provides the necessary type information to validate configuration changes.

```mermaid
classDiagram
    class SessionMetadata {
        +get_column_table_type(name) ColumnType
        +get_table_columns() Vec~String~
        +get_expression_by_alias(alias) String
        +get_features() ConfigFeatures
    }
    
    class ViewConfigUpdate {
        +set_update_column_defaults(metadata, current, config_static)
        +set_update_rollup_defaults(metadata, current, config_static)
    }
    
    ViewConfigUpdate ..> SessionMetadata : uses for validation
```

The `set_update_column_defaults` function [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-166]() heavily relies on `SessionMetadata` to select appropriate default columns when a user switches plugins.

For details on `SessionMetadata` usage, see [SessionMetadata](#9.6).

**Sources:** [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-166](), [rust/perspective-viewer/src/rust/session/props.rs:55-59]()

---

# Child Pages

- [ViewConfig Structure](#9.1) — Document ViewConfig: group_by, split_by, columns, filter, sort, aggregates, expressions
- [ViewerConfig Structure](#9.2) — Document ViewerConfig: plugin selection, settings, theme, title, and full viewer state
- [Aggregate Types and Operations](#9.3) — Document aggregation types, behavior, and implementation
- [Expressions Engine](#9.4) — Document the ExprTk-based expression syntax, built-in functions, validation, and editing UI
- [Column Styling and Formatting](#9.5) — Document column-level styling: formatting, color ranges, symbol mapping, sidebar UI
- [SessionMetadata](#9.6) — Document metadata validation role derived from tables

---

# Page: ViewConfig Structure

# ViewConfig Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/config/view_config.rs](rust/perspective-client/src/rust/config/view_config.rs)
- [rust/perspective-server/cpp/perspective/src/include/perspective/config.h](rust/perspective-server/cpp/perspective/src/include/perspective/config.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h](rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h)
- [rust/perspective-viewer/src/rust/components/form/debug.rs](rust/perspective-viewer/src/rust/components/form/debug.rs)
- [rust/perspective-viewer/src/rust/components/settings_panel.rs](rust/perspective-viewer/src/rust/components/settings_panel.rs)
- [rust/perspective-viewer/src/rust/config/view_config.rs](rust/perspective-viewer/src/rust/config/view_config.rs)
- [rust/perspective-viewer/src/rust/session/column_defaults_update.rs](rust/perspective-viewer/src/rust/session/column_defaults_update.rs)
- [rust/perspective-viewer/src/rust/session/props.rs](rust/perspective-viewer/src/rust/session/props.rs)
- [rust/perspective-viewer/src/rust/session/replace_expression_update.rs](rust/perspective-viewer/src/rust/session/replace_expression_update.rs)
- [rust/perspective-viewer/src/rust/session/view_subscription.rs](rust/perspective-viewer/src/rust/session/view_subscription.rs)
- [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts](rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts)

</details>



## Purpose and Scope

This document describes the `ViewConfig` structure, which defines the data transformation and projection settings for a Perspective View. `ViewConfig` controls how data from a Table is filtered, sorted, grouped, aggregated, and projected into columns. This configuration is separate from presentation concerns like plugin selection and themes, which are documented in [ViewerConfig Structure](9.2).

For information about:
- Specific aggregate operations, see [Aggregate Types and Operations](9.3)
- Filter and sort syntax, see [Filter and Sort Operations](9.4)
- Expression column definitions, see [Expressions Engine](9.4)
- Table metadata used for configuration validation, see [SessionMetadata](9.6)

---

## Overview

`ViewConfig` is the core configuration object that controls data transformations in Perspective. It is applied to a `Table` to create a `View`, which represents a specific projection and aggregation of the underlying data. The configuration is serializable and can be saved, restored, and transferred between client and server via Protocol Buffers or JSON.

**Key Characteristics:**
- **Declarative**: Describes what transformations to apply, not how to apply them.
- **Serializable**: Can be encoded as JSON or Protocol Buffers (`perspective.proto`).
- **Validated**: Fields are validated against the table's schema and expression validity.

### ViewConfig in the Architecture

```mermaid
graph TB
    Table["Table (C++)<br/>t_table"]
    ViewConfig["ViewConfig (Rust)<br/>perspective_client::config::ViewConfig"]
    View["View (C++)<br/>View&lt;CTX_T&gt;"]
    t_view_config["t_view_config (C++)<br/>perspective::t_view_config"]
    t_config["t_config (C++)<br/>perspective::t_config"]
    
    Table --> View
    ViewConfig -.->|"Converted to"| t_view_config
    t_view_config -.->|"Initializes"| t_config
    t_config -.->|"Backs"| View
```

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:113-155](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:36-66](), [rust/perspective-server/cpp/perspective/src/include/perspective/config.h:33-100]()

---

## Structure and Fields

`ViewConfig` is defined in the `perspective-client` crate in Rust and mirrored in C++ as `t_view_config`.

### Field Summary Table

| Field | Type | Description |
|-------|------|-------------|
| `group_by` | `Vec<String>` | Columns to group by (pivot rows). |
| `split_by` | `Vec<String>` | Columns to split by (pivot columns). |
| `columns` | `Vec<Option<String>>` | Visible columns in the output. |
| `filter` | `Vec<Filter>` | Filter conditions to apply. |
| `sort` | `Vec<Sort>` | Sort specifications. |
| `aggregates` | `HashMap<String, Aggregate>` | Column-specific aggregations. |
| `expressions` | `Expressions` | Computed column definitions. |
| `group_rollup_mode`| `GroupRollupMode` | Controls "flat" vs "rollup" vs "total" views. |
| `split_rollup_mode`| `SplitRollupMode` | Controls "flat" vs "rollup" for split columns. |
| `windows` | `Windows` | Window functions (e.g. cumulative sums). |

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:113-155](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:199-208]()

---

## Field Details

### group_by (Row Pivots)

The `group_by` field (referred to as `row_pivots` in the C++ engine) specifies columns by which to group rows.

**Effect:**
- Triggers hierarchical aggregation.
- In C++, this leads to the creation of a `t_ctx1` (one-sided) or `t_ctx2` (two-sided) context.
- Order determines hierarchy depth.

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:117-117](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:107-107](), [rust/perspective-server/cpp/perspective/src/include/perspective/config.h:58-73]()

### split_by (Column Pivots)

The `split_by` field (referred to as `column_pivots` in C++) splits the dataset by unique values of the specified columns.

**Effect:**
- Creates a cross-tabulation.
- Requires a `t_ctx2` (two-sided) context in the C++ engine.

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:120-120](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:109-109](), [rust/perspective-server/cpp/perspective/src/include/perspective/config.h:76-97]()

### group_rollup_mode

Perspective supports different modes for displaying grouped data.

- `Rollup`: Default hierarchical view with grand totals and sub-totals. [rust/perspective-client/src/rust/config/view_config.rs:31-31]()
- `Flat`: Emits only the leaf nodes of the grouped tree. [rust/perspective-client/src/rust/config/view_config.rs:34-34]()
- `Total`: Returns only the grand total row. [rust/perspective-client/src/rust/config/view_config.rs:37-37]()

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:27-38]()

### columns

Specifies which columns should be included in the `View` output. This allows users to show or hide a specific subset of columns, as well as control their order. The `columns` field is a `Vec<Option<String>>`, where `None` represents an empty slot in the column list, often used by plugins to manage required vs. optional visual channels.

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:147-147](), [rust/perspective-viewer/src/rust/config/view_config.rs:21-22]()

### filter and filter_op

Defines conditions to filter rows. Filters are joined by a `FilterReducer` (default is `AND`). The `filter` field is a `Vec<Filter>`, where each `Filter` object specifies a column, an operator, and a value.

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:126-137](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:95-97]()

### sort

Specifies columns on which the query should be sorted. Supports absolute sorts and column-pivot sorts. The `sort` field is a `Vec<Sort>`, where each `Sort` tuple contains a column name and a `SortDir` enum.

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:123-123](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:117-119]()

### aggregates

A map of column names to aggregate functions. If a column is in `columns` but not in `aggregates`, a default is chosen based on type (e.g., `sum` for float, `count` for string).

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:150-150](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:187-191]()

### expressions

Defines computed columns using the Perspective expression language. These are validated against the `Table` before `View` creation.

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:140-140](), [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts:70-71]()

---

## ViewConfigUpdate and Defaults

Perspective uses a `ViewConfigUpdate` struct for partial updates. This struct mirrors `ViewConfig` but wraps fields in `Option<T>`, allowing incremental state changes.

### Defaulting Logic
The `set_update_column_defaults` function automatically populates column requirements based on the active plugin's needs (e.g., ensuring a scatter plot has at least two numeric columns).

**Logic Flow:**
1. **Rollup Coercion**: Checks if the requested `group_rollup_mode` or `split_rollup_mode` is supported by the current plugin's `PluginStaticConfig`. [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:38-79]()
2. **Column Requirements**: If `columns` is missing in the update, it pads the list to meet the plugin's `min_config_columns`. [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:96-120]()
3. **Type Filtering**: Prioritizes columns of appropriate types (e.g., `Float` or `Integer` for numeric slots). [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:99-107]()

**Sources:** [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:22-175](), [rust/perspective-viewer/src/rust/session/props.rs:141-152]()

---

## Code Mapping Diagram

The following diagram bridges the high-level configuration concepts to the specific code entities in both Rust and C++.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Pivots["Pivots (Rows/Cols)"]
        Aggs["Aggregates"]
        Filters["Filters"]
        Exprs["Expressions"]
    end

    subgraph "Rust Layer"
        ViewConfig_rs["ViewConfig Struct<br/>`perspective_client::config::ViewConfig`"]
        ViewConfigUpdate_rs["ViewConfigUpdate Struct<br/>`perspective_client::config::ViewConfigUpdate`"]
        SessionProps["SessionProps<br/>`perspective_viewer::session::SessionProps`"]
    end

    subgraph "C++ Engine"
        t_view_config["t_view_config Class<br/>`perspective::t_view_config`"]
        t_config["t_config Class<br/>`perspective::t_config`"]
        t_aggspec["t_aggspec<br/>`perspective::t_aggspec`"]
        t_fterm["t_fterm<br/>`perspective::t_fterm`"]
    end

    Pivots --> ViewConfig_rs
    Aggs --> ViewConfig_rs
    Filters --> ViewConfig_rs
    Exprs --> ViewConfig_rs

    ViewConfig_rs -- "C++ Binding" --> t_view_config
    t_view_config -- "fill_aggspecs()" --> t_aggspec
    t_view_config -- "fill_fterm()" --> t_fterm
    t_view_config -- "init()" --> t_config
    
    SessionProps -- "apply_update()" --> ViewConfigUpdate_rs
    ViewConfigUpdate_rs -- "set_update_column_defaults()" --> ViewConfig_rs
```

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:113-155](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:36-66](), [rust/perspective-viewer/src/rust/session/props.rs:38-67](), [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-93]()

---

## Expression Updates

When a user edits an expression, the system must update all references to that expression (aggregates, filters, sorts) to maintain consistency. This is handled by `create_replace_expression_update`.

**Transformation Steps:**
1. **Expressions Map**: Replaces the expression body in the `Expressions` map. [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:43-52]()
2. **Aggregates**: Updates the key in the `aggregates` HashMap if the alias changed. [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:54-63]()
3. **Pivots & Columns**: Scans `group_by`, `split_by`, and `columns` lists to replace the old alias with the new one. [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:65-93]()
4. **Filters & Sorts**: Updates the column name in `Filter` and `Sort` objects. [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:95-116]()

**Sources:** [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:18-133](), [rust/perspective-viewer/src/rust/session/props.rs:156-169]()

---

## View Statistics and Metadata

The `ViewSubscription` manages the lifecycle of a `View` and provides a `ViewStats` snapshot to the UI.

- `num_table_cells`: Total cells in the source Table. [rust/perspective-viewer/src/rust/session/view_subscription.rs:31-31]()
- `num_view_cells`: Total cells in the current transformed View. [rust/perspective-viewer/src/rust/session/view_subscription.rs:32-32]()
- `is_filtered`: Boolean indicating if the row count differs from the source table. [rust/perspective-viewer/src/rust/session/view_subscription.rs:72-72]()

**Sources:** [rust/perspective-viewer/src/rust/session/view_subscription.rs:26-33](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:63-79]()

---

# Page: ViewerConfig Structure

# ViewerConfig Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [rust/bundle/Cargo.toml](rust/bundle/Cargo.toml)
- [rust/bundle/main.rs](rust/bundle/main.rs)
- [rust/perspective-server/src/ffi.rs](rust/perspective-server/src/ffi.rs)
- [rust/perspective-server/src/lib.rs](rust/perspective-server/src/lib.rs)
- [rust/perspective-server/src/local_session.rs](rust/perspective-server/src/local_session.rs)
- [rust/perspective-viewer/src/rust/components/viewer/msg.rs](rust/perspective-viewer/src/rust/components/viewer/msg.rs)
- [rust/perspective-viewer/src/rust/components/viewer/settings.rs](rust/perspective-viewer/src/rust/components/viewer/settings.rs)
- [rust/perspective-viewer/src/rust/components/viewer/snapshots.rs](rust/perspective-viewer/src/rust/components/viewer/snapshots.rs)
- [rust/perspective-viewer/src/rust/config/viewer_config.rs](rust/perspective-viewer/src/rust/config/viewer_config.rs)
- [rust/perspective-viewer/src/rust/renderer/dispatch.rs](rust/perspective-viewer/src/rust/renderer/dispatch.rs)
- [rust/perspective-viewer/src/rust/tasks/presize_panels.rs](rust/perspective-viewer/src/rust/tasks/presize_panels.rs)
- [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs](rust/perspective-viewer/src/rust/tasks/restore_and_render.rs)
- [rust/perspective-viewer/test/js/column_settings/drawer.spec.ts](rust/perspective-viewer/test/js/column_settings/drawer.spec.ts)
- [rust/perspective-viewer/test/js/settings_panel/toggle.spec.ts](rust/perspective-viewer/test/js/settings_panel/toggle.spec.ts)
- [rust/perspective-viewer/test/js/windows.spec.ts](rust/perspective-viewer/test/js/windows.spec.ts)

</details>



## Purpose and Scope

The `ViewerConfig` structure represents the complete serializable state of a `<perspective-viewer>` custom element, including both the data view configuration and the presentation/UI state. This document describes the structure's fields, how it is assembled from various application state objects, and how it is updated via the `ViewerConfigUpdate` mechanism.

For information about the underlying data view configuration (group_by, filters, aggregates, etc.), see [ViewConfig Structure](9.1).

**Sources:** [rust/perspective-viewer/src/rust/config/viewer_config.rs:25-38](), [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs:13-15]()

---

## Structure Overview

The `ViewerConfig` structure is defined in Rust and serialized to JavaScript. It separates element-level state (like the `settings` sidebar visibility) from panel-level state (`PanelViewerConfig`). This separation supports the workspace format where multiple panels share element-level state.

### ViewerConfig Data Hierarchy
```mermaid
graph TB
    ViewerConfig["ViewerConfig"]
    
    ViewerConfig --> settings["settings: bool<br/>Settings panel visibility"]
    ViewerConfig --> panel["panel: PanelViewerConfig<V><br/>Flattened panel state"]
    
    panel --> version["version: V<br/>API version identifier"]
    panel --> plugin["plugin: String<br/>Active plugin name"]
    panel --> plugin_config["plugin_config: Map&lt;String, Value&gt;<br/>Plugin-specific JSON config"]
    panel --> theme["theme: Option&lt;String&gt;<br/>Selected theme name"]
    panel --> title["title: Option&lt;String&gt;<br/>Panel title"]
    panel --> table["table: String<br/>Source table name"]
    panel --> columns_config["columns_config: ColumnConfigMap<br/>Per-column formatting"]
    panel --> view_config["view_config: ViewConfig<br/>Data view configuration<br/>(flattened)"]
```

**Sources:** [rust/perspective-viewer/src/rust/config/viewer_config.rs:31-85]()

---

## Core Fields

### Versioning and Migration

The `version` field tracks the `@perspective-dev/viewer` version that authored the config. This is used to migrate older tokens. The version is derived from `package.json` at compile time via `API_VERSION`.

[rust/perspective-viewer/src/rust/config/viewer_config.rs:95-103]()
```rust
pub static API_VERSION: LazyLock<&'static str> = LazyLock::new(|| {
    // ...
    let pkg: &'static str = include_str!("../../../package.json");
    let pkg: Package = serde_json::from_str(pkg).unwrap();
    pkg.version
});
```

**Sources:** [rust/perspective-viewer/src/rust/config/viewer_config.rs:45-49](), [rust/perspective-viewer/src/rust/config/viewer_config.rs:95-103]()

### Plugin Configuration

| Field | Type | Description |
|-------|------|-------------|
| `plugin` | `String` | Name of the active visualization plugin (e.g., "Datagrid", "X Bar") |
| `plugin_config` | `serde_json::Map<String, Value>` | Plugin-wide settings opaque to the viewer |
| `columns_config` | `ColumnConfigMap` | Per-column styling keyed by column name |

The `plugin` field determines how `columns`, `group_by`, and `split_by` are interpreted visually. `plugin_config` stores global plugin state, while `columns_config` stores per-column overrides (e.g., number formatting or chart series types).

**Sources:** [rust/perspective-viewer/src/rust/config/viewer_config.rs:50-67]()

### UI and Presentation State

- **settings**: A boolean flag indicating if the settings sidebar is open. This is element-level state [rust/perspective-viewer/src/rust/config/viewer_config.rs:25-30]().
- **theme**: The name of the Perspective theme (e.g., "Pro Dark"). Valid names are those currently loaded on the page [rust/perspective-viewer/src/rust/config/viewer_config.rs:75-78]().
- **title**: The panel title shown in its tab [rust/perspective-viewer/src/rust/config/viewer_config.rs:80-81]().

**Sources:** [rust/perspective-viewer/src/rust/config/viewer_config.rs:34-38](), [rust/perspective-viewer/src/rust/config/viewer_config.rs:75-81]()

---

## Update Mechanism

### ViewerConfigUpdate

Updates to the viewer state are processed using `ViewerConfigUpdate`. Unlike the static `ViewerConfig`, fields in an update are optional, allowing partial state changes.

### System Entity Mapping: Update Flow
```mermaid
graph TD
    JS["JavaScript: viewer.restore(config)"] --> Update["ViewerConfigUpdate Struct"]
    Update --> RA["restore_and_render()"]
    
    subgraph "Logic: restore_and_render"
        RA --> S1["Set element settings/title"]
        RA --> S2["Resolve Plugin via Renderer"]
        RA --> S3["Commit ViewConfig to Session"]
        RA --> S4["locked_run()"]
    end
    
    S4 --> Plugin["Plugin.update()"]
    S4 --> View["View Creation"]
```

**Sources:** [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs:44-60](), [rust/perspective-viewer/src/rust/config/viewer_config.rs:125-177]()

### OptionalUpdate Enum

The viewer uses an `OptionalUpdate<T>` enum to distinguish between missing fields, explicit resets, and new values:

| Variant | JSON Input | Behavior |
|---------|------------|----------|
| `Missing` | (omitted) | Field remains unchanged |
| `SetDefault` | `null` | Field is reset to its default value |
| `Update(T)` | `Value` | Field is updated to the provided value |

**Sources:** [rust/perspective-viewer/src/rust/config/viewer_config.rs:143-160]()

---

## Implementation Details

### State Persistence and Geometry

The `SettingsGeometry` struct tracks non-persisted UI state such as sidebar widths and "pinned" status for the column settings drawer. This state is session-specific and not included in the saved `ViewerConfig`.

[rust/perspective-viewer/src/rust/components/viewer/settings.rs:35-86]()
```rust
pub(super) struct SettingsGeometry {
    pub pane_width_override: Option<i32>,
    pub selected_tab: SelectedTab,
    pub column_settings_pinned: bool,
    // ...
}
```

**Sources:** [rust/perspective-viewer/src/rust/components/viewer/settings.rs:35-86]()

### Restore Pipeline

The `restore_and_render` function orchestrates the application of a `ViewerConfigUpdate`. It handles theme mirroring, plugin resolution, and ensures that `ViewConfig` changes are committed to the `Session` before the plugin renders.

**Sources:** [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs:44-105]()

### Key Functions and Classes

| Entity | Role |
|--------|------|
| `ViewerConfig` | The full serializable state of the viewer [rust/perspective-viewer/src/rust/config/viewer_config.rs:31](). |
| `ViewerConfigUpdate` | The structure used for partial state updates [rust/perspective-viewer/src/rust/config/viewer_config.rs:125](). |
| `restore_and_render` | The task that applies a config update to the engine and UI [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs:44](). |
| `locked_run` | Executes a render task under the renderer's draw lock [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs:107](). |
| `Renderer::restyle_all` | Forces the active plugin to re-read CSS and re-draw [rust/perspective-viewer/src/rust/renderer/dispatch.rs:67](). |

**Sources:** [rust/perspective-viewer/src/rust/config/viewer_config.rs:31-125](), [rust/perspective-viewer/src/rust/tasks/restore_and_render.rs:44-107](), [rust/perspective-viewer/src/rust/renderer/dispatch.rs:67-70]()

---

# Page: Aggregate Types and Operations

# Aggregate Types and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/explanation/view/config/grouping_and_pivots.md](docs/md/explanation/view/config/grouping_and_pivots.md)
- [packages/viewer-charts/src/ts/webgl/context-manager.ts](packages/viewer-charts/src/ts/webgl/context-manager.ts)
- [packages/viewer-charts/test/ts/context-leak.spec.ts](packages/viewer-charts/test/ts/context-leak.spec.ts)
- [packages/viewer-charts/test/ts/helpers.ts](packages/viewer-charts/test/ts/helpers.ts)
- [packages/viewer-charts/test/ts/xy_symbols.spec.ts](packages/viewer-charts/test/ts/xy_symbols.spec.ts)
- [rust/perspective-client/src/rust/config/aggregates.rs](rust/perspective-client/src/rust/config/aggregates.rs)
- [rust/perspective-js/test/js/aggregates.spec.js](rust/perspective-js/test/js/aggregates.spec.js)
- [rust/perspective-python/perspective/tests/table/test_view.py](rust/perspective-python/perspective/tests/table/test_view.py)
- [rust/perspective-server/cmake/modules/SetupClangd.cmake](rust/perspective-server/cmake/modules/SetupClangd.cmake)
- [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp](rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/base.cpp](rust/perspective-server/cpp/perspective/src/cpp/base.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/config.cpp](rust/perspective-server/cpp/perspective/src/cpp/config.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/extract_aggregate.cpp](rust/perspective-server/cpp/perspective/src/cpp/extract_aggregate.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp](rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp](rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp](rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/base.h](rust/perspective-server/cpp/perspective/src/include/perspective/base.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/sparse_tree.h](rust/perspective-server/cpp/perspective/src/include/perspective/sparse_tree.h)

</details>



This page documents the aggregate functions available in Perspective's view configuration system and how they are defined, serialized, and applied to data. Aggregates determine how data is reduced when grouping operations are performed on a view. For information about the overall view configuration structure, see [ViewConfig Structure](). For details on how aggregates are processed in the C++ engine, see [Data Processing Engine]().

## Overview

Perspective supports two categories of aggregates: **single aggregates** that operate independently on a column (e.g., `sum`, `mean`, `max`), and **multi-aggregates** that require additional column parameters (e.g., `weighted mean`, `max by`). When a view is created with `group_by` or `split_by` configurations, aggregates determine how values are combined within each group.

The aggregate system is defined in Rust and serialized via Protobuf for cross-language communication. JavaScript, Python, and C++ clients all use the same underlying aggregate operations.

**Sources:** [rust/perspective-client/src/rust/config/aggregates.rs:1-81]()

## Aggregate Enum Structure

The `Aggregate` enum represents both simple and parameterized aggregate operations:

Title: Aggregate Structure and Serialization
```mermaid
classDiagram
    class Aggregate {
        <<enumeration>>
        "SingleAggregate(String)"
        "MultiAggregate(String, Vec<String>)"
    }
    
    class SingleAggregate {
        +operation: String
    }
    
    class MultiAggregate {
        +operation: String
        +columns: Vec<String>
    }
    
    class "view_config::AggList" {
        +aggregations: Vec<String>
    }
    
    Aggregate --> SingleAggregate
    Aggregate --> MultiAggregate
    Aggregate --> "view_config::AggList" : "converts to"
    
    note for Aggregate "Defined in aggregates.rs\nSerialized to/from Protobuf"
    note for SingleAggregate "Examples: sum, mean, median"
    note for MultiAggregate "Examples: weighted mean, max by, min by"
```

**Sources:** [rust/perspective-client/src/rust/config/aggregates.rs:20-25](), [rust/perspective-client/src/rust/config/aggregates.rs:51-81]()

## Single Aggregate Operations

Single aggregates operate on a single column without requiring additional parameters. These are specified as simple strings in the configuration.

### Mathematical Aggregates

| Aggregate | Description | Applicable Types | Result Type | C++ `t_aggtype` |
|-----------|-------------|------------------|-------------|-----------------|
| `sum` | Total of the group's values | numeric | `integer` or `float` | `AGGTYPE_SUM` |
| `sum not null` | Sum skipping non-finite (NaN) values | numeric | `integer` or `float` | `AGGTYPE_SUM_NOT_NULL` |
| `sum abs` | Sum of absolute values — `Σ abs(v)` | numeric | `integer` or `float` | `AGGTYPE_SUM_ABS` |
| `abs sum` | Absolute value of sum — `abs(Σ v)` | numeric | `integer` or `float` | `AGGTYPE_ABS_SUM` |
| `mul` | Product of all values | numeric | `integer` or `float` | `AGGTYPE_MUL` |
| `mean` | Arithmetic mean | numeric | `float` | `AGGTYPE_MEAN` |
| `median` | Median value | numeric | `float` | `AGGTYPE_MEDIAN` |
| `q1` | First quartile (25th percentile) | numeric | `float` | `AGGTYPE_Q1` |
| `q3` | Third quartile (75th percentile) | numeric | `float` | `AGGTYPE_Q3` |
| `variance` | Population variance | numeric | `float` | `AGGTYPE_VARIANCE` |
| `stddev` | Population standard deviation | numeric | `float` | `AGGTYPE_STANDARD_DEVIATION` |
| `gmv` | Gross market value | numeric | `integer` or `float` | `AGGTYPE_GMV` |
| `pct sum parent` | Percentage of parent total | numeric | `float` | `AGGTYPE_PCT_SUM_PARENT` |
| `pct sum total` | Percentage of grand total | numeric | `float` | `AGGTYPE_PCT_SUM_GRAND_TOTAL` |

**Sources:** [docs/md/explanation/view/config/grouping_and_pivots.md:227-251](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:118-251](), [rust/perspective-server/cpp/perspective/src/cpp/extract_aggregate.cpp:26-53]()

### Extrema Aggregates

| Aggregate | Description | Applicable Types | Notes | C++ `t_aggtype` |
|-----------|-------------|------------------|-------|-----------------|
| `min` | Minimum value | numeric, date, string | Lexicographic for strings | `AGGTYPE_MIN` |
| `max` | Maximum value | numeric, date, string | Lexicographic for strings | `AGGTYPE_MAX` |
| `high` | Historical high | numeric | Tracks max across updates | `AGGTYPE_HIGH_WATER_MARK` |
| `low` | Historical low | numeric | Tracks min across updates | `AGGTYPE_LOW_WATER_MARK` |

**Sources:** [docs/md/explanation/view/config/grouping_and_pivots.md:255-265](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:197-208]()

### Sequence Aggregates

| Aggregate | Description | Applicable Types | Notes | C++ `t_aggtype` |
|-----------|-------------|------------------|-------|-----------------|
| `first` | First value in natural order | all | Based on append order | `AGGTYPE_FIRST` |
| `last` | Last value in natural order | all | Based on append order | `AGGTYPE_LAST_VALUE` |
| `last by index` | Last value by primary key | all | Requires indexed table | `AGGTYPE_LAST_BY_INDEX` |

**Sources:** [docs/md/explanation/view/config/grouping_and_pivots.md:275-280](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:170-174](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:188-190]()

### Count Aggregates

| Aggregate | Description | Null Behavior | C++ `t_aggtype` |
|-----------|-------------|---------------|-----------------|
| `count` | Count of all rows | Nulls counted | `AGGTYPE_COUNT` |
| `distinct count` | Count of unique values | Nulls counted as one distinct value | `AGGTYPE_DISTINCT_COUNT` |
| `unique` | Value if all identical, else null | N/A | `AGGTYPE_UNIQUE` |
| `dominant` | Most frequent value | N/A | `AGGTYPE_DOMINANT` |

**Sources:** [docs/md/explanation/view/config/grouping_and_pivots.md:284-290](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:131-133](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:232-234](), [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:43-68]()

## Multi-Aggregate Operations

Multi-aggregates require additional column parameters, specified as an array where the first element is the operation name and subsequent elements are column names.

### Weighted Mean

The `weighted mean` aggregate computes a weighted average using values from another column as weights.

```javascript
aggregates: {
    x: ["weighted mean", ["y"]]  // mean of x weighted by y
}
```

The C++ implementation uses `AGGTYPE_WEIGHTED_MEAN` and expects two dependencies (the value and the weight).

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:137-138](), [rust/perspective-client/src/rust/config/aggregates.rs:24-25]()

### Conditional Extrema

The `max by` and `min by` aggregates return the value from one column corresponding to the maximum or minimum of another column.

```javascript
aggregates: {
    c: ["max by", ["a"]]  // returns c value where a is maximum
}
```

In the engine, `max by` maps to `AGGTYPE_MAX_BY` and `min by` maps to `AGGTYPE_MIN_BY`.

**Sources:** [rust/perspective-js/test/js/aggregates.spec.js:190-211](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:191-196]()

## Implementation and Data Flow

Perspective validates aggregates during `t_view_config` initialization in C++. The engine checks if the aggregate type is implemented and if it requires arguments.

Title: Aggregate Validation and Initialization
```mermaid
graph TD
    "t_view_config::init"["t_view_config::init"] --> "t_view_config::validate"["t_view_config::validate"]
    "t_view_config::validate" --> "check_schema"["Does column exist in schema?"]
    "check_schema" --> "check_agg_type"["maybe_str_to_aggtype"]
    "check_agg_type" --> "check_impl"["is_implemented_aggtype"]
    "check_impl" --> "check_args"["aggtype_takes_argument"]
    
    subgraph "Engine Components"
        "maybe_str_to_aggtype"
        "is_implemented_aggtype"
        "aggtype_takes_argument"
    end
```

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/view_config.cpp:55-137]()

### Aggregate Application in Sparse Trees

Aggregates are calculated during the construction and unification of strands in `t_stree`. The engine manages a dedicated aggregate table (`m_aggregates`) that stores the computed values for each tree node.

- **Phase 1**: Building strand tables involves extracting scalar values from source columns based on the aggregate specification [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:192-230]().
- **Phase 2**: Aggregates are unified and reduced into the tree structure.
- **Dominant Calculation**: Frequency counting for the `dominant` aggregate is performed using a `tsl::hopscotch_map` for O(n) performance [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:43-68]().

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:43-171]()

## Aggregate Behavior with Null Values

Perspective provides consistent null handling across different aggregate types:

- **Mathematical**: `sum`, `mean`, `var`, `stddev` generally ignore nulls. `sum not null` specifically skips `NaN` to prevent poisoning the result [docs/md/explanation/view/config/grouping_and_pivots.md:232]().
- **Dominant**: The frequency counter explicitly checks `!val.is_valid()` and continues, ensuring nulls do not become the dominant element [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:57-59]().
- **Scalar Operations**: `t_tscalar` operations (like `+`, `-`, `*`, `/`) check `is_valid()` and `is_numeric()` before proceeding. If inputs are invalid, the result status is set to `STATUS_CLEAR` [rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp:36-61]().

**Sources:** [rust/perspective-server/cpp/perspective/src/cpp/sparse_tree.cpp:57-59](), [rust/perspective-server/cpp/perspective/src/cpp/scalar.cpp:36-61](), [docs/md/explanation/view/config/grouping_and_pivots.md:232]()

## Variance and Standard Deviation Implementation

Perspective implements variance and standard deviation using Welford's algorithm, which allows for single-pass calculation. This is tested in the JS suite against a reference implementation to ensure precision for floating-point data.

```javascript
const variance = (nums) => {
    let k = 0, m = 0, s = 0;
    for (const num of nums) {
        k++;
        const next_m = m + (num - m) / k;
        s += (num - m) * (num - next_m);
        m = next_m;
    }
    return s / nums.length;
};
```

**Sources:** [rust/perspective-js/test/js/aggregates.spec.js:106-123](), [rust/perspective-server/cpp/perspective/src/cpp/aggspec.cpp:244-249]()

---

# Page: Expressions Engine

# Expressions Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/config/expressions.rs](rust/perspective-client/src/rust/config/expressions.rs)
- [rust/perspective-js/test/js/expressions/numeric.spec.js](rust/perspective-js/test/js/expressions/numeric.spec.js)
- [rust/perspective-js/test/js/expressions/string.spec.js](rust/perspective-js/test/js/expressions/string.spec.js)
- [rust/perspective-js/test/js/expressions/string_slices.spec.js](rust/perspective-js/test/js/expressions/string_slices.spec.js)
- [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp](rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/computed_function.cpp](rust/perspective-server/cpp/perspective/src/cpp/computed_function.cpp)
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h](rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_function.h](rust/perspective-server/cpp/perspective/src/include/perspective/computed_function.h)
- [rust/perspective-viewer/src/rust/components/column_selector.rs](rust/perspective-viewer/src/rust/components/column_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/mod.rs](rust/perspective-viewer/src/rust/components/containers/mod.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs)
- [rust/perspective-viewer/src/rust/components/containers/split_panel.rs](rust/perspective-viewer/src/rust/components/containers/split_panel.rs)
- [rust/perspective-viewer/src/rust/components/expression_editor.rs](rust/perspective-viewer/src/rust/components/expression_editor.rs)
- [rust/perspective-viewer/src/rust/components/viewer.rs](rust/perspective-viewer/src/rust/components/viewer.rs)
- [rust/perspective-viewer/src/rust/exprtk/tokenize.rs](rust/perspective-viewer/src/rust/exprtk/tokenize.rs)
- [rust/perspective-viewer/src/rust/exprtk/tokenize/string.rs](rust/perspective-viewer/src/rust/exprtk/tokenize/string.rs)

</details>



Perspective's Expressions Engine allows users to define virtual columns whose values are computed based on existing columns in a `Table`. These expressions are written in an extended version of [ExprTK](https://github.com/ArashPartow/exprtk), a C++ mathematical expression parsing and evaluation library. This system provides powerful data transformation capabilities directly within the Perspective engine, enabling dynamic calculations and custom data views.

## Overview of Expression System

The core of the expression system is built around the ExprTK library, which provides a robust and high-performance engine for parsing and evaluating mathematical expressions. Perspective extends ExprTK with custom functions, type handling, and integration with its internal data structures.

Expressions are defined as part of the `ViewConfig` and are evaluated by the C++ core. The results are treated as new columns, which can then be used for grouping, filtering, sorting, or visualization.

Sources:
- [rust/perspective-client/src/rust/config/expressions.rs:13-18]()
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:29-30]()

### ExprTK Integration

Perspective integrates ExprTK by defining custom symbol tables and functions that operate on `t_tscalar` types, which are Perspective's internal representation for scalar values. This allows expressions to seamlessly access and manipulate data from `Table` columns.

The `t_computed_expression_parser` class [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:45-46]() is responsible for parsing and validating expressions. It uses an `exprtk::parser` [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:111]() to compile expressions into an executable form.

Sources:
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:29-30]()
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:45-46]()
- [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:111-112]()

### Data Flow

The lifecycle of an expression involves several stages:

1.  **Definition**: Expressions are provided as a `HashMap<String, String>` where keys are the new column aliases and values are the expression strings [rust/perspective-client/src/rust/config/expressions.rs:173-175](). This can be done via the UI or API.
2.  **Parsing and Validation**: When an expression is defined or updated, it is sent to the C++ engine for parsing and validation. The `t_computed_expression_parser::get_dtype()` method [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:98-109]() attempts to determine the output data type of the expression and checks for syntax errors or type mismatches.
3.  **Compilation**: If valid, the expression is compiled into an internal representation by ExprTK. The `t_computed_expression_parser::precompute()` method [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:66-76]() creates a `t_computed_expression` object.
4.  **Computation**: When the underlying `Table` data changes, or a `View` requests data, the `t_computed_expression::compute()` method [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:106-112]() is invoked. This method iterates through the rows of the source `Table`, evaluates the expression for each row, and populates a new column in the destination `Table`.

```mermaid
graph TD
    A["User Input/API Call"] --> B["{Expression String & Alias}"]
    B --> C["SessionMetadata.update_expressions()"]
    C --> D["validate_expression() (Rust Task)"]
    D --> E["Perspective Client (WASM/Python)"]
    E --> F["C++ Core: t_computed_expression_parser::get_dtype()"]
    F -- "Validation Result (DType, Errors)" --> E
    E -- "Validation Result" --> D
    D -- "Validation Result" --> C
    C -- "Validation Result" --> G["ExpressionEditor UI"]
    G -- "Valid" --> H["Expression Saved/Applied to ViewConfig"]
    H --> I["C++ Core: t_computed_expression_parser::precompute()"]
    I -- "Compiled Expression" --> J["t_computed_expression Object"]
    J --> K["t_computed_expression::compute() on data update"]
    K -- "Evaluated Values" --> L["New Column in DataTable"]
    L --> M["View/Visualization"]

    subgraph "Rust Frontend"
        C
        D
        G
    end

    subgraph "C++ Backend"
        F
        I
        J
        K
        L
    end
```
**Diagram: Expression Data Flow**

Sources:
- [rust/perspective-client/src/rust/config/expressions.rs:173-175]()
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:66-76]()
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:98-109]()
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:106-112]()

## Expression Syntax

Perspective's expression language is based on ExprTK, with several extensions.

### Core ExprTK Syntax

ExprTK supports:
*   **Numeric Literals**: `1`, `1.0`, `1e-5`
*   **Variables**: `var x := 10;`
*   **Operators**: `+`, `-`, `*`, `/`, `%`, `^`, comparison operators (`==`, `!=`, `>`, `<`, `>=`, `<=`), logical operators (`and`, `or`, `not`).
*   **Functions**: A wide range of mathematical functions (e.g., `sin`, `cos`, `log`, `abs`), statistical functions, and control flow (`if-then-else`).
*   **Control Flow**: `if (condition) { ... } else { ... }`
*   **Constants**: `pi`, `infinity`

For a comprehensive list of core ExprTK features, refer to the [ExprTK documentation](http://www.partow.net/programming/exprtk/).

Sources:
- [rust/perspective-client/src/rust/config/expressions.rs:44-48]()
- [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:117]()

### Perspective Extensions

Perspective adds the following features:

*   **Static Typing**: Beyond `float`, Perspective supports `date`, `datetime`, `integer`, and `boolean` types. Type-checking is performed, and errors are reported if arguments do not match expected types [rust/perspective-client/src/rust/config/expressions.rs:50-60]().
*   **Type Casting Functions**: Functions like `integer(x)`, `string(x)`, `float(x)`, `boolean(x)`, `date(year, month, day)`, `datetime(year, month, day, hour, minute, second)` are provided for explicit type conversion [rust/perspective-client/src/rust/config/expressions.rs:58-60]().
*   **Expression Column Naming**: The key in the `expressions` `HashMap` serves as the column alias. Comments like `// My Column Name` can also define the alias [rust/perspective-client/src/rust/config/expressions.rs:62-77]().
*   **Referencing Table Columns**: Original `Table` columns are referenced using double quotes, e.g., `"Sales"` [rust/perspective-client/src/rust/config/expressions.rs:79-87]().
*   **String Literals**: String literals are enclosed in single quotes, e.g., `'Stonks'` [rust/perspective-client/src/rust/config/expressions.rs:88-100]().
*   **Extended Library**: Many custom functions are added for `datetime` and `string` manipulation [rust/perspective-client/src/rust/config/expressions.rs:102-109]().

Sources:
- [rust/perspective-client/src/rust/config/expressions.rs:50-109]()

### Built-in Functions

Perspective extends ExprTK with several custom functions, defined in the `computed_function` namespace [rust/perspective-server/cpp/perspective/src/cpp/computed_function.cpp:20](). These functions are registered with the ExprTK symbol table by `t_computed_function_store::register_computed_functions()` [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:126]().

Some notable built-in functions include:

| Function | Description | Source |
| :--- | :--- | :--- |
| `coalesce` | Returns the first non-null/non-empty argument. | [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:127]() |
| `bucket` | Buckets numeric or datetime columns into discrete intervals. | [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:109]() |
| `contains` | Checks if a string contains a substring. | [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:131]() |
| `length` | Returns the length of a string. | [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:145]() |
| `upper` | Converts a string to uppercase. | [rust/perspective-server/cpp/perspective/src/cpp/computed_function.cpp:122]() |
| `lower` | Converts a string to lowercase. | [rust/perspective-server/cpp/perspective/src/cpp/computed_function.cpp:176]() |
| `concat` | Concatenates multiple strings. | [rust/perspective-server/cpp/perspective/src/cpp/computed_function.cpp:55]() |
| `make_date` | Creates a date scalar from numeric components. | [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:163]() |
| `random` | Returns a random float. | [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:170]() |

Sources:
- [rust/perspective-server/cpp/perspective/src/cpp/computed_function.cpp:20-227]()
- [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:109-173]()

## Expression Validation

Expression validation ensures that user-defined expressions are syntactically correct and type-compatible with the `Table`'s schema.

### Validation Guards

To prevent malicious or accidental hangs, Perspective implements runtime checks during validation:
*   **Iteration Budget**: A `t_validation_loop_check` enforces a budget of `VALIDATION_MAX_LOOP_ITERATIONS` (1,000,000) [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:48-82]().
*   **Vector Access Check**: A `t_validation_vector_access_check` prevents out-of-range dynamic vector access from corrupting the heap [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:32-44]().

### Validation Process

1.  **Frontend Trigger**: When a user types into the `ExpressionEditor` [rust/perspective-viewer/src/rust/components/expression_editor.rs:74](), it dispatches `ExpressionEditorMsg::SetExpr` [rust/perspective-viewer/src/rust/components/expression_editor.rs:90]().
2.  **Debounced Validation**: The editor increments a `validation_req_id` [rust/perspective-viewer/src/rust/components/expression_editor.rs:93]() and calls `validate_expression()` [rust/perspective-viewer/src/rust/components/expression_editor.rs:96]().
3.  **Backend Call**: The validation task calls the C++ core's `t_computed_expression_parser::get_dtype()` [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:98]().
4.  **Result Handling**: The `ValidateComplete` message [rust/perspective-viewer/src/rust/components/expression_editor.rs:104]() processes the result. If `req_id` matches the `last_dispatched_req_id` [rust/perspective-viewer/src/rust/components/expression_editor.rs:105](), the error state is updated.

Sources:
- [rust/perspective-viewer/src/rust/components/expression_editor.rs:74-130]()
- [rust/perspective-server/cpp/perspective/src/cpp/computed_expression.cpp:32-82]()
- [rust/perspective-server/cpp/perspective/src/include/perspective/computed_expression.h:98]()

```mermaid
sequenceDiagram
    participant UI as "ExpressionEditor (Yew)"
    participant RustClient as "perspective-client (Rust)"
    participant CPPCore as "C++ Core (ExprTK)"

    UI->>UI: User types expression
    UI->>UI: ExpressionEditorMsg::SetExpr (debounced)
    UI->>RustClient: validate_expression(expr_string, req_id)
    RustClient->>CPPCore: t_computed_expression_parser::get_dtype(expr_string)
    CPPCore->>CPPCore: Parse and type-check expression
    alt Expression is valid
        CPPCore-->>RustClient: DTYPE_FLOAT (or other valid type)
        RustClient-->>UI: ExprValidation { req_id, error: None }
        UI->>UI: Display no error, enable save
    else Expression is invalid
        CPPCore-->>RustClient: DTYPE_NONE, t_expression_error
        RustClient-->>UI: ExprValidation { req_id, error: Some(...) }
        UI->>UI: Display error message, disable save
    end
```
**Diagram: Expression Validation Flow**

## Expression Editor UI

The `ExpressionEditor` component [rust/perspective-viewer/src/rust/components/expression_editor.rs:54]() provides the user interface for creating and editing expressions.

### Component Structure

The `ExpressionEditor` manages:
*   The current expression string (`expr`) [rust/perspective-viewer/src/rust/components/expression_editor.rs:55]().
*   Any validation errors (`error`) [rust/perspective-viewer/src/rust/components/expression_editor.rs:56]().
*   The Yew `CodeEditor` component for text input [rust/perspective-viewer/src/rust/components/expression_editor.rs:139]().

### Syntax Highlighting

Perspective implements a custom tokenizer for ExprTK in Rust using the `nom` parser library [rust/perspective-viewer/src/rust/exprtk/tokenize.rs:18](). This allows for fast, client-side syntax highlighting in the `CodeEditor`.

The `tokenize` function [rust/perspective-viewer/src/rust/exprtk/tokenize.rs:124]() converts the expression string into a `Vec<Token>`, where tokens can be `Comment`, `Symbol`, `Literal`, `Operator`, or `Column` [rust/perspective-viewer/src/rust/exprtk/tokenize.rs:37-61](). Each token type is mapped to a CSS class for styling [rust/perspective-viewer/src/rust/exprtk/tokenize.rs:78-89]().

Sources:
- [rust/perspective-viewer/src/rust/components/expression_editor.rs:54-157]()
- [rust/perspective-viewer/src/rust/exprtk/tokenize.rs:18-153]()
- [rust/perspective-viewer/src/rust/exprtk/tokenize/string.rs:84-98]()

```mermaid
graph TD
    A["ExpressionEditor Component"] --> B["CodeEditor (Input Field)"]
    A --> C["Error Display"]
    A -- "on_input" --> D["ExpressionEditor::update(SetExpr)"]
    D -- "validation_req_id" --> E["validate_expression(session, callback, req_id, expr)"]
    E -- "Async Call" --> F["Perspective Client"]
    F -- "Call C++ Core" --> G["t_computed_expression_parser::get_dtype()"]
    G -- "Returns ExprValidation" --> F
    F -- "Returns ExprValidation" --> E
    E -- "Callback" --> D["ExpressionEditor::update(ValidateComplete)"]
    D -- "Update error state" --> C
    D -- "on_validate" --> H["Parent Component (e.g., ColumnSelector)"]
    A -- "metadata prop" --> I["SessionMetadata"]
    I -- "get_expression_by_alias" --> A
    D -- "set_edit_by_alias" --> I

    subgraph "Rust Frontend"
        A
        B
        C
        D
        E
        H
        I
    end

    subgraph "C++ Backend"
        G
    end
```
**Diagram: Expression Editor UI Interaction**

Sources:
- [rust/perspective-viewer/src/rust/components/expression_editor.rs:69-130]()
- [rust/perspective-viewer/src/rust/components/column_selector.rs:59]()

---

# Page: Column Styling and Formatting

# Column Styling and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector/active_column.rs](rust/perspective-viewer/src/rust/components/column_selector/active_column.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/inactive_column.rs](rust/perspective-viewer/src/rust/components/column_selector/inactive_column.rs)
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs](rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs)
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs](rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs)
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol.rs](rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol.rs)
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol/row_selector.rs](rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol/row_selector.rs)
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol/symbol_pairs.rs](rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol/symbol_pairs.rs)
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol/symbol_selector.rs](rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol/symbol_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/select.rs](rust/perspective-viewer/src/rust/components/containers/select.rs)
- [rust/perspective-viewer/src/rust/components/datetime_column_style.rs](rust/perspective-viewer/src/rust/components/datetime_column_style.rs)
- [rust/perspective-viewer/src/rust/components/editable_header.rs](rust/perspective-viewer/src/rust/components/editable_header.rs)
- [rust/perspective-viewer/src/rust/components/empty_row.rs](rust/perspective-viewer/src/rust/components/empty_row.rs)
- [rust/perspective-viewer/src/rust/components/mod.rs](rust/perspective-viewer/src/rust/components/mod.rs)
- [rust/perspective-viewer/src/rust/components/modal.rs](rust/perspective-viewer/src/rust/components/modal.rs)
- [rust/perspective-viewer/src/rust/components/string_column_style.rs](rust/perspective-viewer/src/rust/components/string_column_style.rs)
- [rust/perspective-viewer/src/rust/custom_elements/mod.rs](rust/perspective-viewer/src/rust/custom_elements/mod.rs)
- [rust/perspective-viewer/src/rust/js/plugin.rs](rust/perspective-viewer/src/rust/js/plugin.rs)

</details>



This page details the column-level styling and formatting configurations available in Perspective. These settings allow users to customize how data is displayed within individual columns, including number, string, and datetime formatting, color ranges, symbol mapping, and other visual attributes. These configurations are managed through the Column Settings sidebar in the Perspective viewer.

## Column Settings Sidebar

The Column Settings sidebar is the primary interface for users to configure column-specific styling and formatting. It is a component implemented in Rust using the Yew framework. When a user clicks the "edit" button next to a column in the column selector, this sidebar opens, providing tabs for "Attributes", "Style", and "Window".

The `ColumnSettingsPanel` [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:167-186]() component is responsible for rendering this sidebar. It receives a `ColumnLocator` [rust/perspective-viewer/src/rust/presentation.rs:30]() to identify the selected column and a `ColumnSettingsTab` [rust/perspective-viewer/src/rust/presentation.rs:30]() to determine which tab is active.

### Initialization and State Management

The `ColumnSettingsPanel` component initializes its internal state (`column_name`, `expr_value`, `header_value`, `expr_valid`, `header_valid`, etc.) based on the `selected_column` and `view_config` props via the `Initials::of` helper [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:123-150](). When props change, the `changed` lifecycle method [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:252-257]() re-initializes the component's state.

The sidebar manages the following key pieces of state:
- `column_name`: The name of the column being configured [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:168]().
- `expr_value`: The current expression string if the column is an expression [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:170]().
- `header_value`: The display name (alias) of the column [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:172]().
- `expr_valid`, `header_valid`: Boolean flags indicating the validity of the expression and header name [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:169-171]().
- `initial_expr_value`, `initial_header_value`: Used to track changes and enable/disable "Reset" and "Save" buttons [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:173-174]().
- `tabs`: A list of available tabs, determined by column type and context [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs:185]().

### Header Editing

The header of the column settings sidebar features an `EditableHeader` [rust/perspective-viewer/src/rust/components/editable_header.rs:79-80]() component. This allows users to rename expression columns.

The `EditableHeader` component handles:
- Displaying the column name or a placeholder if empty [rust/perspective-viewer/src/rust/components/editable_header.rs:142-143]().
- Allowing inline editing when `editable` is true [rust/perspective-viewer/src/rust/components/editable_header.rs:138]().
- Validating the new name against existing column names to prevent conflicts using `is_valid` [rust/perspective-viewer/src/rust/components/editable_header.rs:57-77]().
- Emitting `on_change` events with the new value and its validity [rust/perspective-viewer/src/rust/components/editable_header.rs:104]().

Sources:
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar.rs]()
- [rust/perspective-viewer/src/rust/components/editable_header.rs]()
- [rust/perspective-viewer/src/rust/presentation.rs]()

## Styling Tab

The "Style" tab within the Column Settings sidebar provides controls for visual customization of the selected column. This tab is rendered by the `StyleTab` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs:71]() component.

The `StyleTab` dynamically renders controls based on the column's type and the current `ViewConfig`. It queries the plugin for a schema of available styling options using `get_column_config_schema` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs:117-124](). This schema dictates which primitive fields (e.g., `NumberFieldPrimitive`, `ColorField`, `EnumField`) and complex components (e.g., `NumberSeriesStyle`, `DatetimeColumnStyle`, `StringColumnStyle`, `SymbolStyle`) are displayed.

### Data Flow for Styling Configuration

```mermaid
graph TD
    A["User Interaction in StyleTab"] --> B["StyleTab Component"]
    B -- "on_change Callback" --> C["send_column_config Task"]
    C -- "Updates ViewConfig" --> D["Session Component"]
    D -- "ViewConfig Changed" --> E["Renderer Component"]
    E -- "Calls plugin.get_column_config_schema()" --> F["JsPerspectiveViewerPlugin (JS)"]
    F -- "Returns ControlSpec Schema" --> B
    B -- "Renders UI based on Schema" --> G["Primitive Fields & Style Components"]
    G -- "User Input" --> B
```
Title: Styling Configuration Data Flow

Sources:
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs]()
- [rust/perspective-viewer/src/rust/js/plugin.rs:132-141]()
- [rust/perspective-viewer/src/rust/tasks.rs]()

### Number Formatting

For numeric columns, the `StyleTab` can render `NumberSeriesStyle` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs:172-177]() components. This component allows configuration of:
- **Custom Number Format**: Defined by `CustomNumberFormatConfig` [rust/perspective-viewer/src/rust/config.rs](), which includes options for:
    - `prefix`, `suffix`: Text to prepend or append to the number.
    - `thousands_separator`: Character for thousands separation.
    - `decimal_separator`: Character for decimal separation.
    - `decimal_places`: Number of decimal places.
    - `abbreviate`: Whether to abbreviate large numbers (e.g., 1,000,000 as 1M).
    - `zero_as_empty`: Display zero values as empty strings.
    - `null_as_empty`: Display null values as empty strings.
- **Color Ranges**: Configured via primitive fields in the style tab, allowing users to define color gradients or discrete color bands based on numeric values. This often involves fetching `abs_max` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs:84-96]() for the column to properly scale color ranges.

Sources:
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs]()
- [rust/perspective-viewer/src/rust/components/number_series_style.rs]()
- [rust/perspective-viewer/src/rust/components/style_controls.rs]()
- [rust/perspective-viewer/src/rust/config.rs]()

### String Formatting

For string columns, the `StyleTab` can render `StringColumnStyle` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs:189-194]() components. This component primarily controls the `FormatMode` [rust/perspective-viewer/src/rust/config.rs]() for string display, such as:
- `Text`: Default text display.
- `Link`: Renders the string as a clickable hyperlink.
- `Image`: Interprets the string as an image URL and displays the image.

The `StringColumnStyle` component uses a `SelectEnumField` [rust/perspective-viewer/src/rust/components/string_column_style.rs:93-97]() to allow users to choose the desired `FormatMode`.

Sources:
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs]()
- [rust/perspective-viewer/src/rust/components/string_column_style.rs]()
- [rust/perspective-viewer/src/rust/config.rs]()

### Datetime Formatting

For datetime columns, the `StyleTab` can render `DatetimeColumnStyle` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs:180-188]() components. This component allows detailed configuration of how dates and times are displayed.

Key features include:
- **Timezone Selection**: Users can select a timezone from a predefined list (`ALL_TIMEZONES`) or use the user's local timezone (`USER_TIMEZONE`) [rust/perspective-viewer/src/rust/components/datetime_column_style.rs:129-135]().
- **Simple vs. Custom Format**:
    - **Simple**: Provides predefined date and time format options via `DatetimeStyleSimple` [rust/perspective-viewer/src/rust/components/datetime_column_style/simple.rs]().
    - **Custom**: Allows users to specify a custom format string via `DatetimeStyleCustom` [rust/perspective-viewer/src/rust/components/datetime_column_style/custom.rs]().
- **Toggle between Simple and Custom**: Buttons are provided to switch between simple and custom formatting modes [rust/perspective-viewer/src/rust/components/datetime_column_style.rs:140-163]().

Sources:
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab.rs]()
- [rust/perspective-viewer/src/rust/components/datetime_column_style.rs]()
- [rust/perspective-viewer/src/rust/config.rs]()

### Symbol Mapping

For columns where symbolic representation is desired (e.g., in charts), the `StyleTab` can include `SymbolStyle` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol.rs:53](). This component allows users to map specific column values to symbols.

The `SymbolStyle` component manages a list of `SymbolKVPair` [rust/perspective-viewer/src/rust/config.rs]() objects. It uses `PairsList` [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol/symbol_pairs.rs]() to render and manage these pairs, allowing users to add, edit, and remove mappings. The `next_default_symbol` method [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol.rs:43-46]() provides a default symbol for new mappings based on `KeyValueOpts`.

Sources:
- [rust/perspective-viewer/src/rust/components/column_settings_sidebar/style_tab/symbol.rs]()
- [rust/perspective-viewer/src/rust/config.rs]()

## Column Configuration Schema

The available styling and formatting options for a column are determined by a dynamic schema provided by the active plugin. This schema is retrieved via the `get_column_config_schema` method of the `JsPerspectiveViewerPlugin` [rust/perspective-viewer/src/rust/js/plugin.rs:132-141]().

The `get_column_config_schema` function [rust/perspective-viewer/src/rust/queries.rs]() in the Rust frontend calls this JavaScript method, passing the current `view_config`, `metadata`, column name, and any existing `raw_config` for the column. The plugin then returns a `ControlSpec` [rust/perspective-viewer/src/rust/config.rs]() which describes the UI controls to render.

```mermaid
graph TD
    A["Renderer Component"] --> B["get_column_config_schema()"]
    B -- "Calls FFI" --> C["JsPerspectiveViewerPlugin.get_column_config_schema()"]
    C -- "Returns ControlSpec Schema" --> B
    B -- "Deserializes to ControlSpec" --> D["StyleTab Component"]
    D -- "Renders UI based on ControlSpec" --> E["Styling Controls (NumberField, ColorField, etc.)"]
```
Title: Column Configuration Schema Retrieval

Sources:
- [rust/perspective-viewer/src/rust/js/plugin.rs:132-141]()
- [rust/perspective-viewer/src/rust/queries.rs]()
- [rust/perspective-viewer/src/rust/config.rs]()

## Column Selection and Activation

The `ColumnSelector` component manages the list of available and active columns. It displays columns in two main categories:
- **Inactive Columns**: Columns not currently used in the `ViewConfig`'s `columns` array. These are rendered by `InactiveColumn` [rust/perspective-viewer/src/rust/components/column_selector/inactive_column.rs:93]().
- **Active Columns**: Columns included in the `ViewConfig`'s `columns` array. These are rendered by `ActiveColumn` [rust/perspective-viewer/src/rust/components/column_selector/active_column.rs:123]().

Users can drag and drop columns between these lists or click to activate/deactivate them. When a column is activated, it is added to the `view_config.columns` array [rust/perspective-viewer/src/rust/components/column_selector/inactive_column.rs:111-115](). When deactivated, it is removed [rust/perspective-viewer/src/rust/components/column_selector/active_column.rs:141-145]().

Active columns also support aggregate selection via the `AggregateSelector` [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs:57](). This component provides a dropdown using `Select<Aggregate>` [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs:121-127]() to choose from available aggregates based on the column's type [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs:151-193]().

Sources:
- [rust/perspective-viewer/src/rust/components/column_selector/active_column.rs]()
- [rust/perspective-viewer/src/rust/components/column_selector/inactive_column.rs]()
- [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs]()

---

# Page: SessionMetadata

# SessionMetadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/config/view_config.rs](rust/perspective-client/src/rust/config/view_config.rs)
- [rust/perspective-server/cpp/perspective/src/include/perspective/config.h](rust/perspective-server/cpp/perspective/src/include/perspective/config.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h](rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h)
- [rust/perspective-viewer/src/rust/components/form/debug.rs](rust/perspective-viewer/src/rust/components/form/debug.rs)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/settings_panel.rs](rust/perspective-viewer/src/rust/components/settings_panel.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/column_defaults_update.rs](rust/perspective-viewer/src/rust/session/column_defaults_update.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/session/props.rs](rust/perspective-viewer/src/rust/session/props.rs)
- [rust/perspective-viewer/src/rust/session/replace_expression_update.rs](rust/perspective-viewer/src/rust/session/replace_expression_update.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)
- [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts](rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts)

</details>



## Purpose and Scope

`SessionMetadata` is a Rust struct that stores metadata derived from a Perspective `Table`. It encapsulates information about the table's schema, column types, expressions, and feature capabilities. This metadata serves as the source of truth for configuration validation and is used throughout the viewer to ensure that user configurations reference valid columns and expressions.

**Note**: For information about plugin-specific rendering requirements, see `PluginStaticConfig` which is stored in the `Renderer` component. `SessionMetadata` describes the **data** (table schema), while `PluginStaticConfig` describes **plugin constraints**.

---

## Structure and Storage

`SessionMetadata` is stored as a field within the `SessionData` struct and accessed through the `Session` wrapper.

### Metadata Ownership and Access

Title: Session Metadata Ownership
```mermaid
graph TB
    Session["Session<br/>(Rc&lt;SessionHandle&gt;)"]
    SessionHandle["SessionHandle"]
    SessionData["SessionData<br/>(RefCell)"]
    Metadata["SessionMetadata"]
    
    Session -->|"Deref"| SessionHandle
    SessionHandle -->|"Deref"| SessionData
    SessionData -->|"metadata field"| Metadata
    
    SessionHandle -->|"cached_metadata"| Cached["RefCell&lt;Option&lt;SessionMetadataRc&gt;&gt;"]
```
Sources: [rust/perspective-viewer/src/rust/session.rs:53-132](), [rust/perspective-viewer/src/rust/session.rs:115-115](), [rust/perspective-viewer/src/rust/session/metadata.rs:34-35]()

### Storage Location

| Component | Field Name | Type | Access Pattern |
|-----------|-----------|------|----------------|
| `SessionData` | `metadata` | `SessionMetadata` | Immutable via `RefCell::borrow()` |
| `SessionHandle` | `cached_metadata` | `RefCell<Option<SessionMetadataRc>>` | Memoized snapshot for `PtrEqRc` stability |

Sources: [rust/perspective-viewer/src/rust/session.rs:107-115](), [rust/perspective-viewer/src/rust/session/metadata.rs:37-37]()

---

## Lifecycle

### Creation from Table

`SessionMetadata` is created asynchronously from a `Table` when a new table is loaded into the session. The creation happens through the static async method `SessionMetadata::from_table()`.

Title: SessionMetadata Initialization Flow
```mermaid
sequenceDiagram
    participant Viewer as PerspectiveViewerElement
    participant Session as Session
    participant Metadata as SessionMetadata
    participant Table as perspective_client::Table
    
    Viewer->>Session: load(JsClientLoad)
    Session->>Table: get_features()
    Session->>Table: columns()
    Session->>Table: schema()
    Session->>Metadata: from_table(&table)
    Metadata-->>Session: SessionMetadata instance
    Session->>Session: update_view_schema()
```
Sources: [rust/perspective-viewer/src/rust/session/metadata.rs:77-89](), [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:266-334]()

### Key Lifecycle Events

| Event | Action | Result |
|-------|--------|--------|
| Table Load | `SessionMetadata::from_table(&table).await?` | New metadata created with table schema and features |
| View Creation | `metadata.update_view_schema(&view_schema)` | View-specific schema cached for query optimization |
| Expression Validation | `metadata.update_expressions(&valid_recs)` | Expression registry and schemas updated |
| Window Update | `metadata.update_windows(&windows)` | Pre-aggregation types for window columns recorded |

Sources: [rust/perspective-viewer/src/rust/session/metadata.rs:77-89](), [rust/perspective-viewer/src/rust/session/metadata.rs:91-97](), [rust/perspective-viewer/src/rust/session/metadata.rs:101-120](), [rust/perspective-viewer/src/rust/session/metadata.rs:144-169]()

---

## Metadata Contents

`SessionMetadata` encapsulates the state of the underlying data source and its relationship to the current view.

Title: SessionMetadata Code Entity Space
```mermaid
classDiagram
    class SessionMetadata {
        +from_table(table) SessionMetadata
        +get_features() Option~Features~
        +get_table_columns() Option~Vec~String~~
        +get_column_table_type(name) Option~ColumnType~
        +get_expression_schema() Option~HashMap~
        +update_view_schema(view_schema)
        +update_windows(windows)
        +has_view_schema() bool
    }
    
    class SessionMetadataState {
        -features Features
        -column_names Vec~String~
        -table_schema HashMap
        -view_schema Option~HashMap~
        -window_schema HashMap
    }
    
    SessionMetadata *-- SessionMetadataState
```
Sources: [rust/perspective-viewer/src/rust/session/metadata.rs:34-35](), [rust/perspective-viewer/src/rust/session/metadata.rs:65-73](), [rust/perspective-viewer/src/rust/session/metadata.rs:172-174](), [rust/perspective-viewer/src/rust/session/metadata.rs:178-187]()

### Stored Information

| Category | Purpose |
|----------|---------|
| **Table Schema** | `column_names` and `table_schema` provide the raw structure of the input data. |
| **Features** | `perspective_client::Features` flags like group/split rollup support. |
| **Expression Metadata** | Stores `ExprValidationResult` and mapping of edited expressions. |
| **Window Schema** | Types of columns created via window functions (e.g., trailing means). |
| **Edit Port** | The port ID used for submitting edits back to the `Table`. |

Sources: [rust/perspective-viewer/src/rust/session/metadata.rs:65-73](), [rust/perspective-viewer/src/rust/session/metadata.rs:78-81]()

---

## Configuration Validation and Defaults

`SessionMetadata` is used to coerce and validate `ViewConfigUpdate` objects, particularly when switching plugins or restoring state.

Title: Column Default and Rollup Coercion
```mermaid
flowchart TD
    Update["ViewConfigUpdate"]
    Meta["SessionMetadata"]
    Static["PluginStaticConfig"]
    
    Update -->|"set_update_rollup_defaults"| Rollup["Coerce Rollup Modes"]
    Rollup -->|"metadata.get_features()"| Filter["Filter by Engine Capability"]
    Filter -->|"static.get_group_rollups()"| Result["Final Rollup Mode"]
    
    Update -->|"set_update_column_defaults"| Cols["Pick Numeric Columns"]
    Cols -->|"metadata.get_column_table_type()"| TypeCheck["Check for Float/Integer"]
    TypeCheck -->|"static.min_config_columns"| FinalCols["Apply Default Columns"]
```
Sources: [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:38-79](), [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-166]()

### Validation Logic

1. **Rollup Coercion**: Ensures `group_rollup_mode` and `split_rollup_mode` are supported by both the engine (via `metadata.get_features()`) and the active plugin (via `PluginStaticConfig`). [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:44-78]()
2. **Column Requirements**: If a plugin requires a minimum number of columns (e.g., a scatter chart needing 2), it uses `metadata.get_column_table_type()` to find appropriate numeric columns from the table to populate the view. [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:96-145]()

---

## Relationship to Rendering

While `SessionMetadata` is a session-level construct, it is consumed by the `Renderer` to provide context to plugins.

Title: RenderContext Construction
```mermaid
graph LR
    Session["Session"]
    Renderer["Renderer"]
    Context["RenderContext"]
    
    Session -->|"metadata()"| Meta["SessionMetadata"]
    Renderer -->|"draw_view()"| Context
    
    Context -->|"view_config"| VC["ViewConfig"]
    Context -->|"table"| T["Table"]
    Context -->|"client"| C["Client"]
```
Sources: [rust/perspective-viewer/src/rust/renderer.rs:79-86](), [rust/perspective-viewer/src/rust/session.rs:115-115]()

### RenderContext
The `RenderContext` pins a snapshot of the session state, including the `ViewConfig`. `SessionMetadata` ensures that the `ViewConfig` being rendered has been validated against the actual table schema, preventing plugins from attempting to render non-existent or incompatible columns. [rust/perspective-viewer/src/rust/renderer.rs:72-78]()

---

## Integration with UI Components

UI components like the `StatusBar` and `PluginSelector` use metadata to display state and handle user interactions.

| Component | Metadata Usage |
|-----------|----------------|
| `StatusBar` | Uses `SessionProps` (derived from metadata) to show row counts and table status. |
| `PluginSelector` | Parent component uses metadata to determine if a plugin is compatible with current data. |
| `SettingsPanel` | Uses expression metadata to populate the expression editor and validate syntax. |

Sources: [rust/perspective-viewer/src/rust/components/status_bar.rs:182-199](), [rust/perspective-viewer/src/rust/components/plugin_selector.rs:19-29](), [rust/perspective-viewer/src/rust/session/metadata.rs:144-169]()

---

# Page: Build and CI/CD

# Build and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.cargo/release.toml](.cargo/release.toml)
- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/deploy.mjs](docs/deploy.mjs)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-js/test/js/pivot_nulls.spec.js](rust/perspective-js/test/js/pivot_nulls.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/scripts/install_emsdk.mjs](tools/scripts/install_emsdk.mjs)
- [tools/scripts/lint_headers.mjs](tools/scripts/lint_headers.mjs)
- [tools/scripts/publish.mjs](tools/scripts/publish.mjs)
- [tools/scripts/setup.mjs](tools/scripts/setup.mjs)
- [tools/scripts/sh_perspective.mjs](tools/scripts/sh_perspective.mjs)

</details>



This page documents the build system architecture and continuous integration/deployment pipeline for the Perspective monorepo. It covers the multi-stage build process that compiles C++ to WebAssembly, packages Python wheels, builds Rust crates, and coordinates testing across all target platforms and languages.

For detailed information about the monorepo structure and workspace organization, see [Monorepo Organization](#4). For language-specific build details, see [JavaScript Build Path](#10.3), [Python Build Path](#10.4), and [Rust Layer](#6).

---

## Build System Architecture

The build system orchestrates compilation across multiple languages (C++, Rust, JavaScript/TypeScript, Python) and targets multiple platforms (Linux, macOS, Windows) and architectures (x86_64, aarch64, wasm32).

### Build Orchestration Flow

```mermaid
graph TB
    Root["package.json<br/>Root Workspace"]
    Scripts["tools/scripts/<br/>Build Scripts"]
    
    subgraph "Build Entry Points"
        BuildCmd["pnpm run build"]
        TestCmd["pnpm run test"]
        BenchCmd["pnpm run bench"]
    end
    
    subgraph "Build Script Layer"
        BuildMJS["build.mjs"]
        TestMJS["test.mjs"]
        BenchMJS["bench.mjs"]
    end
    
    subgraph "Language-Specific Builds"
        JSBuild["JavaScript/WASM Build<br/>rust/perspective-js/build.rs<br/>Emscripten + wasm-pack"]
        PyBuild["Python Build<br/>rust/perspective-python/build.rs<br/>PyO3 + maturin"]
        RustBuild["Rust Build<br/>cargo build<br/>Native compilation"]
        CPPBuild["C++ Build<br/>cmake::Config<br/>CMakeLists.txt"]
    end
    
    subgraph "Artifact Generation"
        WASMModule["perspective-server.wasm<br/>perspective-server.js"]
        NPMPkgs["NPM Packages<br/>@perspective-dev/*"]
        PyWheels["Python Wheels<br/>*.whl files"]
        RustCrates["Rust Crates<br/>*.crate files"]
    end
    
    Root --> BuildCmd
    Root --> TestCmd
    Root --> BenchCmd
    
    BuildCmd --> BuildMJS
    TestCmd --> TestMJS
    BenchCmd --> BenchMJS
    
    BuildMJS --> Scripts
    Scripts --> JSBuild
    Scripts --> PyBuild
    Scripts --> RustBuild
    
    JSBuild --> CPPBuild
    PyBuild --> CPPBuild
    RustBuild --> CPPBuild
    
    JSBuild --> WASMModule
    JSBuild --> NPMPkgs
    PyBuild --> PyWheels
    RustBuild --> RustCrates
```

**Sources:** `package.json` [package.json:71-90](), `tools/scripts/build.mjs`

### Build Configuration

The root `package.json` defines key toolchain versions and workspace configuration:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `emscripten` | `4.0.9` | WebAssembly compiler version |
| `llvm` | `17.0.6` | C++ toolchain version |
| `pyodide` | `0.29.3` | Python-in-browser runtime version |
| `engines.node` | `>=16 <23` | Supported Node.js versions |
| `workspaces` | 16 packages | pnpm workspace members |

**Sources:** `package.json` [package.json:16-39]()

---

## CI/CD Pipeline Architecture

The GitHub Actions workflow [`.github/workflows/build.yaml`]() defines a multi-stage pipeline that builds, tests, and publishes artifacts for all supported platforms. For details, see [CI/CD Pipeline](#10.1).

### CI/CD Job Dependency Graph

```mermaid
graph TB
    Trigger["Trigger Events<br/>push, pull_request, workflow_dispatch"]
    
    subgraph "Stage 1: Lint and Metadata"
        Lint["lint_and_docs<br/>ubuntu-22.04<br/>Python 3.11, Node 22"]
    end
    
    subgraph "Stage 2: Build Artifacts"
        BuildJS["build_js<br/>ubuntu-22.04<br/>WASM + NPM packages"]
        BuildPy["build_python<br/>Matrix: 4 platforms<br/>manylinux/macOS/Windows"]
        BuildRust["build_and_test_rust<br/>ubuntu + windows<br/>Native Rust builds"]
        BuildPyodide["build_emscripten_wheel<br/>ubuntu-22.04<br/>Pyodide wheel"]
    end
    
    subgraph "Stage 3: Testing"
        TestJS["test_js<br/>Playwright tests"]
        TestPy["test_python<br/>pytest on all platforms"]
        TestPyodide["test_emscripten_wheel<br/>Pyodide tests"]
        TestJupyter["build_and_test_jupyterlab<br/>JupyterLab extension"]
        TestPySDist["test_python_sdist<br/>Source distribution tests"]
    end
    
    subgraph "Stage 4: Benchmarking"
        BenchJS["benchmark_js<br/>JavaScript benchmarks"]
        BenchPy["benchmark_python<br/>Python benchmarks"]
    end
    
    subgraph "Stage 5: Publishing"
        Publish["publish<br/>GitHub Release<br/>PyPI + npm"]
    end
    
    Trigger --> Lint
    
    Lint --> BuildJS
    Lint --> BuildPy
    Lint --> BuildRust
    Lint --> BuildPyodide
    
    BuildJS --> TestJS
    BuildPy --> TestPy
    BuildPyodide --> TestPyodide
    BuildJS --> TestJupyter
    BuildPy --> TestJupyter
    BuildRust --> TestJupyter
    
    TestJupyter --> TestPySDist
    BuildRust --> TestPySDist
    
    BuildJS --> BenchJS
    BuildPy --> BenchPy
    BuildJS --> BenchPy
    
    TestJS --> Publish
    TestPy --> Publish
    TestPyodide --> Publish
    TestJupyter --> Publish
    TestPySDist --> Publish
    BenchJS --> Publish
    BenchPy --> Publish
    BuildRust --> Publish
    Lint --> Publish
```

**Sources:** `.github/workflows/build.yaml` [.github/workflows/build.yaml:67-112](), [.github/workflows/build.yaml:131-175](), [.github/workflows/build.yaml:194-221]()

### CI/CD Job Matrix

The pipeline uses build matrices to target multiple platforms and architectures. For details, see [Multi-Platform Builds](#10.2).

| Job | OS | Architectures | Container | Purpose |
|-----|----|--------------|-----------| --------|
| `build_python` | ubuntu-22.04, ubuntu-22.04-arm, macos-14, windows-2025 | x86_64, aarch64 | manylinux_2_28 | Build native Python wheels |
| `build_js` | ubuntu-22.04 | x86_64 | - | Build WASM + NPM packages |
| `build_and_test_rust` | ubuntu-22.04, windows-2025 | x86_64 | - | Build and test Rust crates |

**Sources:** `.github/workflows/build.yaml` [.github/workflows/build.yaml:132-142](), [.github/workflows/build.yaml:194-210]()

---

## Dependency Installation

The reusable action [`.github/actions/install-deps/action.yaml`]() handles dependency installation across different build configurations. For details, see [Toolchain Setup](#10.5).

### Dependency Installation Flow

```mermaid
graph TB
    Start["install-deps Action"]
    
    subgraph "Cache Layer"
        EmsdkCache["Emscripten Cache<br/>.emsdk/"]
        PipCache["Python pip Cache<br/>~/.cache/pip"]
        CargoCache["Cargo Cache<br/>~/.cargo/"]
    end
    
    subgraph "System Dependencies"
        CMake["CMake 3.29.6<br/>actions-setup-cmake"]
        PNPM["pnpm 9<br/>pnpm/action-setup"]
        Python["Python matrix-version<br/>actions/setup-python"]
        Node["Node.js matrix-version<br/>actions/setup-node"]
        Rust["Rust toolchain<br/>dtolnay/rust-toolchain"]
    end
    
    subgraph "Language-Specific Setup"
        JSSetup["JavaScript Setup<br/>pnpm install<br/>playwright install"]
        PySetup["Python Setup<br/>pip install -r requirements.txt"]
        RustSetup["Rust Setup<br/>targets: wasm32-unknown-unknown"]
    end
    
    subgraph "Platform Adjustments"
        MacOS["macOS Fixes<br/>MACOSX_DEPLOYMENT_TARGET"]
        Windows["Windows Fixes<br/>MSVC env + Ninja"]
        Manylinux["manylinux Setup<br/>/opt/python/cp311-cp311/bin"]
    end
    
    Start --> EmsdkCache
    Start --> PipCache
    Start --> CargoCache
    
    Start --> CMake
    Start --> PNPM
    Start --> Python
    Start --> Node
    Start --> Rust
    
    PNPM --> JSSetup
    Python --> PySetup
    Rust --> RustSetup
    
    Start --> MacOS
    Start --> Windows
    Start --> Manylinux
```

**Sources:** `.github/actions/install-deps/action.yaml` [.github/actions/install-deps/action.yaml:60-228]()

### Cache Strategy

The CI/CD pipeline uses three primary cache layers:

1.  **Emscripten Cache** (`emsdk-cache`): Stores Emscripten SDK and toolchain sysroots.
    -   Key: `${{ runner.os }}-emsdk-${{ inputs.emsdk_cache }}-${{ hashFiles('package.json') }}`
    -   Path: `.emsdk/` [ .github/actions/install-deps/action.yaml:103-112]()

2.  **Pip Cache** (`pip`): Stores Python packages, specifically for manylinux environments.
    -   Key: `${{ runner.os }}-pip-${{ hashFiles('rust/perspective-python/requirements.txt') }}`
    -   Path: `~/.cache/pip` [.github/actions/install-deps/action.yaml:115-123]()

3.  **Cargo Cache** (`cargo`): Stores Rust registry and git databases.
    -   Key: `${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.lock') }}`
    -   Path: `~/.cargo/` [.github/actions/install-deps/action.yaml:124-136]()

**Sources:** `.github/actions/install-deps/action.yaml` [.github/actions/install-deps/action.yaml:103-136]()

---

## JavaScript/WASM Build Path

The JavaScript build compiles C++ to WebAssembly using Emscripten and packages the result as NPM modules. For details, see [JavaScript Build Path](#10.3).

### WASM Compilation Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        CPPSrc["C++ Source<br/>rust/perspective-server/cpp/"]
        RustSrc["Rust Bindings<br/>rust/perspective-js/src/"]
    end
    
    subgraph "Build System"
        BuildRS["rust/perspective-js/build.rs<br/>calls perspective-server build"]
        CMake["CMakeLists.txt<br/>Emscripten toolchain"]
        Emscripten["emcc 4.0.9<br/>-O3 -fwasm-exceptions"]
    end
    
    subgraph "Compilation Output"
        WASM["perspective-server.wasm"]
        JSGlue["perspective-server.js<br/>Module loader"]
    end
    
    subgraph "Packaging"
        WasmPack["wasm-pack build<br/>wasm-bindgen"]
        NPM["@perspective-dev/client<br/>@perspective-dev/viewer"]
    end
    
    CPPSrc --> CMake
    RustSrc --> BuildRS
    BuildRS --> CMake
    CMake --> Emscripten
    
    Emscripten --> WASM
    Emscripten --> JSGlue
    
    WASM --> WasmPack
    JSGlue --> WasmPack
    WasmPack --> NPM
```

**Sources:** `.github/workflows/build.yaml` [.github/workflows/build.yaml:170-175](), `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:88-95]()

### Emscripten and CMake Configuration

The Rust crate `perspective-server` contains the logic for invoking CMake to build the C++ engine.

-   `cmake_build()`: Configures the CMake build with definitions like `PSP_WASM_BUILD`, `PSP_PYTHON_BUILD`, and `PSP_WASM_EXCEPTIONS` [rust/perspective-server/build.rs:35-137]().
-   `link_cmake_static_archives()`: Walks the build output to link static libraries (`.a` or `.lib`) into the Rust binary [rust/perspective-server/build.rs:160-183]().

**Sources:** `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:20-183]()

---

## Python Build Path

The Python build compiles C++ and Rust to native extensions using PyO3 and maturin, producing platform-specific wheels. For details, see [Python Build Path](#10.4).

### PyO3 Build Configuration

The Rust build script [`rust/perspective-server/build.rs`]() configures CMake for Python builds:

-   `PSP_PYTHON_BUILD=1`: Enable Python-specific compilation [rust/perspective-server/build.rs:99]().
-   `CMAKE_POSITION_INDEPENDENT_CODE=ON`: Required for shared libraries [rust/perspective-server/build.rs:98]().
-   `PSP_ARCH`: Target architecture (x86_64/aarch64) used to select macOS toolchain files [rust/perspective-server/build.rs:71-86]().

**Sources:** `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:65-101]()

---

## Toolchain Requirements

### Core Toolchain Versions

| Tool | Version | Purpose |
|------|---------|---------|
| CMake | 3.29.6 | C++ build system |
| Emscripten | 4.0.9 | WebAssembly compiler |
| Rust | - | Rust compiler (managed via toolchain file) |
| Protoc | 33.2 | Protobuf compiler |

**Sources:** `.github/actions/install-deps/action.yaml` [.github/actions/install-deps/action.yaml:77-80](), `rust/perspective-server/cmake/modules/FindProtoc.cmake` [rust/perspective-server/cmake/modules/FindProtoc.cmake:1]()

### macOS Cross-Compilation

Cross-compiling between x86_64 and aarch64 on macOS requires specific toolchain files defined in `rust/perspective-server/build.rs`:

-   `darwin-x86_64.cmake`: Intel architecture.
-   `darwin-arm64.cmake`: Apple Silicon.

These are selected based on the `PSP_ARCH` environment variable [rust/perspective-server/build.rs:71-86]().

**Sources:** `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:65-86]()

---

This page documents the build and CI/CD systems. For details on specific build paths, see [JavaScript Build Path](#10.3) and [Python Build Path](#10.4).

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.cargo/release.toml](.cargo/release.toml)
- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/deploy.mjs](docs/deploy.mjs)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-js/test/js/pivot_nulls.spec.js](rust/perspective-js/test/js/pivot_nulls.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/scripts/install_emsdk.mjs](tools/scripts/install_emsdk.mjs)
- [tools/scripts/lint_headers.mjs](tools/scripts/lint_headers.mjs)
- [tools/scripts/publish.mjs](tools/scripts/publish.mjs)
- [tools/scripts/setup.mjs](tools/scripts/setup.mjs)
- [tools/scripts/sh_perspective.mjs](tools/scripts/sh_perspective.mjs)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented using GitHub Actions for the Perspective repository. The pipeline orchestrates building, testing, and publishing artifacts across multiple languages (JavaScript/WebAssembly, Python, Rust), platforms (Linux, macOS, Windows), and architectures (x86_64, aarch64).

## Overview

The CI/CD pipeline is defined in [.github/workflows/build.yaml:13-1058]() and consists of distinct jobs organized into a multi-stage directed acyclic graph (DAG). It supports high-performance data visualization by ensuring consistent builds of the C++ core across all target environments.

The pipeline supports multiple trigger conditions, including `push` to master, `v*` tags, and `pull_request` [.github/workflows/build.yaml:16-33](). It can be customized through `workflow_dispatch` inputs for full runs, cache skipping, or architecture-specific builds [.github/workflows/build.yaml:34-56]().

## Pipeline Architecture

The pipeline is structured to ensure that metadata and core C++ components are synchronized across all language bindings.

### Job Dependency Graph

```mermaid
graph TD
    lint["lint_and_docs<br/>(Metadata & Quality)"]
    
    build_js["build_js<br/>(WASM/TS)"]
    build_py["build_python<br/>(Native Wheels)"]
    build_rust["build_and_test_rust<br/>(Crates)"]
    build_pyo["build_emscripten_wheel<br/>(Pyodide)"]
    
    test_js["test_js<br/>(Playwright)"]
    test_py["test_python<br/>(Pytest)"]
    test_pyo["test_emscripten_wheel<br/>(Pyodide Tests)"]
    
    jupyter["build_and_test_jupyterlab"]
    sdist["test_python_sdist"]
    
    publish["publish<br/>(GitHub Release)"]
    
    lint --> build_js
    lint --> build_py
    lint --> build_rust
    lint --> build_pyo
    
    build_js --> test_js
    build_js --> jupyter
    
    build_py --> test_py
    build_py --> jupyter
    
    build_pyo --> test_pyo
    
    jupyter --> sdist
    build_rust --> sdist
    
    test_js --> publish
    test_py --> publish
    test_pyo --> publish
    sdist --> publish
```
**Sources:** [.github/workflows/build.yaml:67-922]()

### Stage 1: Metadata and Linting
The `lint_and_docs` job [.github/workflows/build.yaml:67-124]() is the root of the pipeline. It performs:
1. **Metadata Build**: Runs `pnpm run build --ci` with `PACKAGE="metadata"` [.github/workflows/build.yaml:105-109](). This generates C++ headers, CMake files, and TypeScript definitions that are required by downstream jobs.
2. **Linting**: Executes `pnpm run lint --nightly` [.github/workflows/build.yaml:110-111]().
3. **Artifact Upload**: Uploads the `perspective-metadata` artifact containing generated source files from `rust/perspective-server/cpp/`, `rust/perspective-client/src/`, and other core directories [.github/workflows/build.yaml:113-124]().

### Stage 2: Parallel Builds
Once metadata is available, the pipeline forks into parallel build tracks:

*   **JavaScript/WASM** (`build_js`): Compiles the C++ core to WebAssembly and builds the TypeScript packages using `emsdk` and `ccache` [.github/workflows/build.yaml:131-191]().
*   **Python Native** (`build_python`): Uses a matrix of OS (Ubuntu, macOS, Windows) and architectures (x86_64, aarch64) to build wheels [.github/workflows/build.yaml:205-288](). It utilizes `manylinux` containers for Linux compatibility [.github/workflows/build.yaml:236-241]().
*   **Rust** (`build_and_test_rust`): Validates the Rust workspace and prepares crates [.github/workflows/build.yaml:318-400]().
*   **Pyodide** (`build_emscripten_wheel`): Specifically builds Python wheels for the Emscripten/WASM environment [.github/workflows/build.yaml:407-453]().

### Stage 3: Testing and Validation
Downstream jobs consume build artifacts to run comprehensive test suites:
*   **Playwright Tests**: The `test_js` job runs browser-based tests for the viewer and plugins [.github/workflows/build.yaml:635-674]().
*   **Pytest**: The `test_python` job validates native wheels [.github/workflows/build.yaml:681-744]().
*   **Pyodide Validation**: The `test_emscripten_wheel` job uses `pytest-pyodide` to test the WASM-based Python distribution [.github/workflows/build.yaml:455-506]().

**Sources:** [.github/workflows/build.yaml:67-826]()

## Build Configuration and Toolchain

Perspective uses a custom composite action `install-deps` to manage its complex toolchain requirements across platforms.

### Toolchain Specification
The pipeline pins specific versions to ensure build reproducibility [.github/actions/install-deps/action.yaml:60-221]():
*   **CMake**: 3.29.6 [.github/actions/install-deps/action.yaml:77-80]()
*   **pnpm**: 9 [.github/actions/install-deps/action.yaml:93-96]()
*   **Node.js**: Pin defined by `matrix.node-version` [.github/actions/install-deps/action.yaml:169-172]()
*   **Ninja**: Used as the default generator on Windows [.github/actions/install-deps/action.yaml:88-91]()

### C++ Core Build (CMake)
The C++ engine is built via `cmake-rs` in the `perspective-server` crate. The `build.rs` file configures the CMake environment:

| Variable | Implementation Detail | Source |
| :--- | :--- | :--- |
| `CMAKE_BUILD_TYPE` | Matches Cargo profile (`debug`/`release`) | [rust/perspective-server/build.rs:44]() |
| `PSP_WASM_BUILD` | Set to `1` if target contains `wasm32` | [rust/perspective-server/build.rs:88-95]() |
| `PSP_PROTOC_PATH` | Path to the `protoc` binary | [rust/perspective-server/build.rs:48-53]() |
| `PSP_ARCH` | Used to select macOS toolchain files | [rust/perspective-server/build.rs:71-86]() |

### Protobuf Management
Perspective manages Protocol Buffers through a custom CMake module `FindProtoc.cmake`. If `protoc` is not found on the system, it automatically downloads the appropriate version (default `33.2`) for the host OS and architecture [.rust/perspective-server/cmake/modules/FindProtoc.cmake:1-48]().

**Sources:** [.github/actions/install-deps/action.yaml:1-228](), [rust/perspective-server/build.rs:1-184](), [rust/perspective-server/cmake/modules/FindProtoc.cmake:1-126]()

## Data Flow: From Code to Artifact

The following diagram illustrates how code entities transition through the CI pipeline to become distributable artifacts.

```mermaid
graph LR
    subgraph "Source Space"
        cpp_src["cpp/perspective/src"]
        proto_src["perspective.proto"]
        rust_src["rust/perspective-server/src"]
    end

    subgraph "Build Entity Space"
        cmake_cfg["FindProtoc.cmake"]
        build_rs["perspective-server/build.rs"]
        maturin["Maturin (Python)"]
        emsdk["Emscripten (WASM)"]
    end

    subgraph "Artifact Space"
        js_dist["@perspective-dev/js (NPM)"]
        py_wheel["perspective-python (Wheel)"]
        rust_crate["perspective (Crate)"]
    end

    cpp_src --> build_rs
    proto_src --> cmake_cfg
    cmake_cfg --> build_rs
    
    build_rs --> emsdk
    emsdk --> js_dist
    
    rust_src --> maturin
    maturin --> py_wheel
    
    rust_src --> rust_crate
```
**Sources:** [rust/perspective-server/build.rs:20-136](), [rust/perspective-server/cmake/modules/FindProtoc.cmake:95-126](), [.github/workflows/build.yaml:170-175, 269-288]()

## Testing Infrastructure Integration

The CI pipeline integrates multiple testing frameworks to validate the multi-language architecture.

### JavaScript/WASM Testing
JavaScript tests are run via Playwright. The `test_js` job downloads the `perspective-js-dist` artifact and runs `pnpm run test --ci` [.github/workflows/build.yaml:635-674](). This includes leak detection tests that monitor the WASM heap size during repeated operations [rust/perspective-js/test/js/leaks.spec.js:33-53]().

### Python Testing
Python tests utilize `pytest`. The CI pipeline validates both native wheels and the Pyodide/WASM distribution.
*   **Native**: Standard `pytest` on native wheels [.github/workflows/build.yaml:724-744]().
*   **Pyodide**: The `test_emscripten_wheel` job uses `pytest-pyodide` to execute tests in a browser environment [.github/workflows/build.yaml:455-506]().

### Memory Safety and Normalization
Tests like `typed_arrays.spec.js` ensure that data passed between the C++ engine and JavaScript via Arrow IPC is normalized. For example, `zero_invalid_slots` in the Rust layer ensures that invalid slots in Arrow buffers are zeroed out to prevent `NaN` poisoning during aggregations [rust/perspective-js/src/rust/typed_array.rs:52-75, 128-160]().

**Sources:** [.github/workflows/build.yaml:635-744](), [rust/perspective-js/test/js/leaks.spec.js:33-53](), [rust/perspective-js/src/rust/typed_array.rs:52-160]()

## Release and Publishing

The `publish` job [.github/workflows/build.yaml:943-1079]() aggregates all artifacts and performs the final release steps.

### Release Process
1. **Download All**: Collects artifacts from `build_js`, `build_python`, `build_rust`, etc. [.github/workflows/build.yaml:978-1022]().
2. **NPM Packaging**: Runs `pnpm pack` for all packages in the workspace [.github/workflows/build.yaml:1023-1051]().
3. **Draft Release**: For tags matching `v*`, it creates a draft GitHub release using `softprops/action-gh-release@v2` and attaches wheels, source distributions (`.tar.gz`), and Rust crates [.github/workflows/build.yaml:1065-1078]().
4. **Publication Script**: The `tools/scripts/publish.mjs` utility is used for manual or automated publication to registries (NPM, PyPI, Cargo) [tools/scripts/publish.mjs:71-120](). It uses `twine` for Python wheels and `cargo publish` for Rust crates [tools/scripts/publish.mjs:78-116]().

**Sources:** [.github/workflows/build.yaml:943-1079](), [tools/scripts/publish.mjs:1-143]()

---

# Page: Multi-Platform Builds

# Multi-Platform Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/src/data/projects/blocks.ts](docs/src/data/projects/blocks.ts)
- [docs/src/data/projects/dashboards.ts](docs/src/data/projects/dashboards.ts)
- [docs/src/data/projects/market_layouts.json](docs/src/data/projects/market_layouts.json)
- [rust/metadata/main.rs](rust/metadata/main.rs)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindInstallDependency.cmake](rust/perspective-server/cmake/modules/FindInstallDependency.cmake)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/bench/python_suite.mjs](tools/bench/python_suite.mjs)

</details>



## Purpose and Scope

This document describes how Perspective builds native artifacts for multiple operating systems and CPU architectures. It covers platform detection, cross-compilation strategies, container-based builds, and platform-specific configuration. Perspective supports four primary operating systems (Linux, macOS, Windows, WebAssembly) and two CPU architectures (x86_64, aarch64).

The core of Perspective is written in C++, which is linked into a Rust server layer. This native stack is then exposed to high-level languages through WebAssembly (for JavaScript) and native extensions (for Python).

## Supported Platforms and Architectures

The build system produces native artifacts for the following platform-architecture combinations:

| Platform | Architecture | Build Target | Primary Use Case |
|----------|--------------|--------------|------------------|
| Linux | x86_64 | `x86_64-unknown-linux-gnu` | Server deployments, CI/CD |
| Linux | aarch64 | `aarch64-unknown-linux-gnu` | ARM servers, Apple Silicon CI |
| macOS | aarch64 | `aarch64-apple-darwin` | Apple Silicon development |
| Windows | x86_64 | `x86_64-pc-windows-msvc` | Windows development/deployment |
| WebAssembly | wasm32 | `wasm32-unknown-unknown` | Browser (JavaScript bindings) |
| WebAssembly | wasm32 | `wasm32-emscripten` | Browser (Pyodide/Python) |

Sources: [.github/workflows/build.yaml:186-220](), [rust/perspective-server/build.rs:65-95]()

## Build Matrix Architecture

The build process is orchestrated by GitHub Actions using a matrix strategy to parallelize across operating systems and architectures.

Title: Build Matrix and Code Entities
```mermaid
graph TB
    subgraph "GitHub Actions Matrix [.github/workflows/build.yaml]"
        Matrix["Build Matrix Strategy"]
        
        subgraph "Native Builds"
            LinuxX64["ubuntu-22.04<br/>x86_64"]
            LinuxArm["ubuntu-22.04-arm<br/>aarch64"]
            MacArm["macos-14<br/>aarch64"]
            WinX64["windows-2025<br/>x86_64"]
        end
        
        subgraph "WASM Builds"
            JSBuild["WebAssembly Build<br/>Emscripten"]
        end
    end
    
    Matrix --> LinuxX64
    Matrix --> LinuxArm
    Matrix --> MacArm
    Matrix --> WinX64
    Matrix --> JSBuild

    subgraph "Code Entity Mapping"
        build_js["build_js job"]
        build_python["build_python job"]
        install_deps["install-deps action"]
        cmake_build["cmake_build() in build.rs"]
    end

    JSBuild --> build_js
    LinuxX64 --> build_python
    install_deps --> LinuxX64
    cmake_build --> WinX64
```

Sources: [.github/workflows/build.yaml:131-221](), [.github/actions/install-deps/action.yaml:13-59](), [rust/perspective-server/build.rs:35-137]()

## Platform-Specific Build Paths

### Linux and manylinux
For Python compatibility, Linux builds often occur within `manylinux` containers to ensure broad glibc compatibility. The build system detects this via the `PSP_MANYLINUX` environment variable [rust/perspective-server/cpp/perspective/CMakeLists.txt:120-124]().

- **Toolchain**: Uses GCC or Clang depending on the specific runner.
- **Python**: In Linux environments, the path to the specific Python interpreter is often forced to `/opt/python/cp311-cp311/bin` to match the `manylinux` standard [.github/actions/install-deps/action.yaml:151-155]().

### macOS (Darwin)
macOS builds support both Intel and Apple Silicon. The `perspective-server` build script uses specific toolchain files for cross-compilation when `PSP_ARCH` is provided:
- `x86_64`: `./cmake/toolchains/darwin-x86_64.cmake` [rust/perspective-server/build.rs:72]()
- `aarch64`: `./cmake/toolchains/darwin-arm64.cmake` [rust/perspective-server/build.rs:73]()

The build system also automatically sets `MACOSX_DEPLOYMENT_TARGET` based on the runner's product version to ensure SDK compatibility [.github/actions/install-deps/action.yaml:146-150]().

### Windows
Windows builds utilize the MSVC toolchain. Key configurations include:
- **Generator**: Forced to `Ninja` for performance and consistency [.github/actions/install-deps/action.yaml:88-91]().
- **Runtime**: Uses `MultiThreaded` (MT) runtime for static linking [rust/perspective-server/cpp/perspective/CMakeLists.txt:32]().
- **Pathing**: The build script redirects CMake output to `PSP_CPP_BUILD_DIR` to avoid long path issues common on Windows [rust/perspective-server/build.rs:37-40]().

Sources: [.github/actions/install-deps/action.yaml:82-91](), [rust/perspective-server/build.rs:65-86](), [rust/perspective-server/cpp/perspective/CMakeLists.txt:37-55]()

## Native Dependency Management

Perspective manages complex C++ dependencies (Arrow, Boost, Protobuf, RE2) using a custom CMake-based fetch-and-build system.

Title: Native Dependency Flow
```mermaid
graph TD
    subgraph "CMake Orchestration [CMakeLists.txt]"
        find_install["FindInstallDependency.cmake"]
        find_protoc["FindProtoc.cmake"]
    end

    subgraph "Dependency Fetching"
        psp_build_dep["psp_build_dep() function"]
        download_protoc["download_protoc() function"]
    end

    subgraph "Specific Packages"
        Arrow["Apache Arrow<br/>(Static)"]
        Protobuf["Protobuf<br/>(Code Gen)"]
        RE2["RE2<br/>(Regex)"]
        Boost["Boost<br/>(Header-only)"]
    end

    find_install --> psp_build_dep
    find_protoc --> download_protoc
    psp_build_dep --> Arrow
    psp_build_dep --> RE2
    psp_build_dep --> Boost
    download_protoc --> Protobuf
```

### Protocol Buffers (Protoc)
The build requires `protoc` to generate communication schemas. The `FindProtoc.cmake` module detects the host system and architecture to download the correct binary if not present [rust/perspective-server/cmake/modules/FindProtoc.cmake:6-36](). It supports:
- `win64`
- `osx-x86_64`
- `linux-aarch_64`
- `linux-x86_64`

Sources: [rust/perspective-server/cmake/modules/FindInstallDependency.cmake:9-98](), [rust/perspective-server/cmake/modules/FindProtoc.cmake:1-36]()

## The Rust-C++ Bridge

The `perspective-server` crate acts as the primary integration point, compiling the C++ core and linking it into the Rust binary.

### Build Script (`build.rs`)
The `main` function in `rust/perspective-server/build.rs` triggers the C++ build via the `cmake` crate [rust/perspective-server/build.rs:20-33]().

1. **Configuration**: `cmake_build()` sets definitions like `PSP_WASM_BUILD`, `PSP_PYTHON_BUILD`, and `PSP_WASM_EXCEPTIONS` based on target environment variables [rust/perspective-server/build.rs:35-137]().
2. **Linking**: `cmake_link_deps()` adds the native search paths and links the static library `psp` [rust/perspective-server/build.rs:139-155]().
3. **Archive Discovery**: `link_cmake_static_archives()` recursively walks the build directory to find and link all third-party static libraries (e.g., `.a` or `.lib` files) [rust/perspective-server/build.rs:160-184]().

### Metadata Generation
Before the primary build, a `metadata` binary is run to generate cross-language assets:
- **TypeScript Bindings**: Uses `ts-rs` to export Rust structs to TypeScript types in `perspective-js` and `perspective-viewer` [rust/metadata/main.rs:48-86]().
- **Protobuf Bindings**: Generates the `proto.rs` client bindings [rust/metadata/main.rs:15-19]().
- **Documentation**: Generates ExprTk function documentation [rust/metadata/main.rs:88-102]().

Sources: [rust/perspective-server/build.rs:139-184](), [rust/metadata/main.rs:15-147]()

## Build Configuration Flags

The C++ core supports several CMake options to control platform-specific features:

| Option | Default | Description |
|--------|---------|-------------|
| `PSP_WASM_BUILD` | ON/OFF | Toggles WebAssembly specific code paths [rust/perspective-server/cpp/perspective/CMakeLists.txt:87]() |
| `PSP_CPP_BUILD` | ON/OFF | Toggles native C++ project build [rust/perspective-server/cpp/perspective/CMakeLists.txt:88]() |
| `PSP_WASM64` | OFF | Enables WASM Memory64 support [rust/perspective-server/cpp/perspective/CMakeLists.txt:34]() |
| `PSP_WASM_OPFS` | ON | Enables on-disk (OPFS) tables in the browser [rust/perspective-server/cpp/perspective/CMakeLists.txt:35]() |
| `PSP_USE_CCACHE` | - | Enables compiler caching via `ccache` or `sccache` [rust/perspective-server/cpp/perspective/CMakeLists.txt:126-136]() |

Sources: [rust/perspective-server/cpp/perspective/CMakeLists.txt:34-100]()

---

# Page: JavaScript Build Path

# JavaScript Build Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/md/how_to/javascript/importing.md](docs/md/how_to/javascript/importing.md)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/src/ts/perspective.browser.ts](rust/perspective-js/src/ts/perspective.browser.ts)
- [rust/perspective-js/src/ts/perspective.cdn.ts](rust/perspective-js/src/ts/perspective.cdn.ts)
- [rust/perspective-js/src/ts/wasm/engine.ts](rust/perspective-js/src/ts/wasm/engine.ts)
- [rust/perspective-js/src/ts/wasm/features.ts](rust/perspective-js/src/ts/wasm/features.ts)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-js/test/js/wasm64.spec.js](rust/perspective-js/test/js/wasm64.spec.js)
- [rust/perspective-server/build.mjs](rust/perspective-server/build.mjs)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/esbuild-plugin/package.json](tools/esbuild-plugin/package.json)

</details>



## Purpose and Scope

This document describes the complete build process for Perspective's JavaScript/WebAssembly packages, from C++ source compilation through Emscripten to final npm package artifacts. The build produces `@perspective-dev/client`, `@perspective-dev/server`, `@perspective-dev/viewer`, and plugin packages (`viewer-datagrid`, `viewer-charts`, `react`).

For Python wheel builds, see [Python Build Path](#10.4). For C++ build configuration details, see [Build System and CMake](#5.1). For CI/CD orchestration, see [CI/CD Pipeline](#10.1).

---

## Build Pipeline Overview

The JavaScript build path consists of multiple compilation stages that transform C++ and Rust source code into WebAssembly modules and JavaScript packages:

### System Architecture and Data Flow

The following diagram maps the high-level build stages to specific code entities and build scripts.

**Perspective JS/WASM Build Flow**
```mermaid
graph TB
    subgraph "Source_Code" ["Source Code"]
        CPP["C++ Core<br/>rust/perspective-server/cpp/perspective/"]
        RustServer["Rust Server Crate<br/>rust/perspective-server/"]
        RustJS["Rust JS Bindings<br/>rust/perspective-js/"]
        TS["TypeScript Sources<br/>rust/perspective-js/src/ts/"]
    end
    
    subgraph "Build_Orchestration" ["Build Orchestration"]
        Cargo["cargo build<br/>rust/perspective-server/build.rs"]
        CMake["cmake::Config<br/>rust/perspective-server/cpp/perspective/CMakeLists.txt"]
        ZX["zx build.mjs<br/>rust/perspective-server/build.mjs"]
    end
    
    subgraph "Toolchain" ["Toolchain"]
        EMSDK["Emscripten SDK<br/>emcmake / emmake"]
        Protoc["FindProtoc.cmake<br/>protoc binary"]
    end
    
    subgraph "Artifacts" ["Artifacts"]
        WASM32["perspective-server.wasm<br/>(32-bit)"]
        WASM64["perspective-server.memory64.wasm<br/>(64-bit)"]
        JSDist["rust/perspective-js/dist/"]
    end
    
    CPP --> CMake
    RustServer --> Cargo
    Cargo --> CMake
    CMake --> EMSDK
    EMSDK --> Protoc
    ZX --> EMSDK
    
    EMSDK --> WASM32
    EMSDK --> WASM64
    TS --> JSDist
    WASM32 --> JSDist
```
Sources: [.github/workflows/build.yaml:170-175](), [rust/perspective-server/build.rs:35-37](), [rust/perspective-server/build.mjs:29-44](), [rust/perspective-server/cpp/perspective/CMakeLists.txt:87-100]()

---

## Emscripten Toolchain Setup

### SDK and Environment

Perspective requires a specific Emscripten version (defined in `package.json`) to compile the C++ engine to WebAssembly. The build environment is activated via `emsdk_env.sh` and `emsdk activate` [rust/perspective-server/build.mjs:39-41]().

| Component | Role | File Reference |
|-----------|------|----------------|
| `emcmake` | Wraps CMake for Emscripten | [rust/perspective-server/build.mjs:68]() |
| `emmake` | Wraps Make for Emscripten | [rust/perspective-server/build.mjs:80]() |
| `protoc` | Protobuf compiler for C++ | [rust/perspective-server/cmake/modules/FindProtoc.cmake:3-5]() |

### Memory Models (WASM32 vs WASM64)

Perspective supports two distinct WebAssembly memory models:
1.  **WASM32**: The default 32-bit module with a 4GB heap ceiling.
2.  **WASM64 (Memory64)**: An opt-in 64-bit module that raises the heap ceiling to 16GB [rust/perspective-js/src/ts/perspective.browser.ts:49-51](). This is enabled via the `PSP_WASM64` environment variable and the `-DPSP_WASM64=ON` CMake flag [rust/perspective-server/build.mjs:107-109]().

Sources: [rust/perspective-server/build.mjs:39-41](), [rust/perspective-js/src/ts/perspective.browser.ts:49-51](), [rust/perspective-server/build.mjs:107-109]()

---

## C++ Core to WebAssembly Compilation

### Build Script Implementation

The compilation is driven by two primary scripts:
1.  **Rust Build Script (`build.rs`)**: When compiling the Rust crates, `build.rs` invokes `cmake_build()` to compile the underlying C++ code [rust/perspective-server/build.rs:35-37](). It defines critical paths like `PSP_PROTO_PATH` for Protobuf schemas [rust/perspective-server/build.rs:55-58]().
2.  **JS Build Script (`build.mjs`)**: For the JavaScript package distribution, this script manages the Emscripten toolchain specifically, handling multi-bitness builds (WASM32 and WASM64) [rust/perspective-server/build.mjs:90-110]().

### CMake Configuration

The `CMakeLists.txt` file in `rust/perspective-server/cpp/perspective/` detects the Emscripten environment and sets `PSP_WASM_BUILD` to `ON` [rust/perspective-server/cpp/perspective/CMakeLists.txt:94-96]().

**Engine Compilation Parameters:**
- **Optimization**: Release builds use standard optimizations, while Debug builds enable `PSP_DEBUG` and `PSP_STORAGE_VERIFY` [rust/perspective-server/cpp/perspective/CMakeLists.txt:193-196]().
- **CCache**: Enabled via `PSP_USE_CCACHE` to speed up subsequent builds [rust/perspective-server/cpp/perspective/CMakeLists.txt:126-136]().
- **Parallelism**: Defaults to the number of CPUs available [rust/perspective-server/build.mjs:82]().

Sources: [rust/perspective-server/build.rs:35-37](), [rust/perspective-server/build.mjs:90-110](), [rust/perspective-server/cpp/perspective/CMakeLists.txt:94-96](), [rust/perspective-server/cpp/perspective/CMakeLists.txt:193-196]()

---

## JavaScript/WASM Interface

### Emscripten API Bridge

The JavaScript layer interacts with the compiled C++ engine through a set of exported functions. The `PerspectiveServer` class in TypeScript manages the lifecycle of the Emscripten module.

**C++/JS Function Mapping**
| JS Entity | C++ Exported Function | Description |
|-----------|-----------------------|-------------|
| `PerspectiveServer` constructor | `_psp_new_server` | Instantiates the C++ engine [rust/perspective-js/src/ts/wasm/engine.ts:100-102]() |
| `PerspectiveServer.poll()` | `_psp_poll` | Polls the engine for async responses [rust/perspective-js/src/ts/wasm/engine.ts:123-125]() |
| `PerspectiveSession.handle_request()` | `_psp_handle_request` | Sends a Protobuf-encoded request to the engine [rust/perspective-js/src/ts/wasm/engine.ts:164-169]() |
| `PerspectiveSession.close()` | `_psp_close_session` | Terminates a client session [rust/perspective-js/src/ts/wasm/engine.ts:205]() |

### Data Flow: Typed Arrays to C++ Memory

When passing data (like Arrow buffers) from JS to C++, Perspective performs manual memory management.

```mermaid
sequenceDiagram
    participant JS as PerspectiveSession
    participant Core as MainModule (Emscripten)
    participant C++ as C++ Engine
    
    JS->>Core: _psp_alloc(byteLength)
    Core-->>JS: Returns PspPtr
    JS->>Core: HEAPU8.set(Uint8Array, PspPtr)
    JS->>C++: _psp_handle_request(server, client_id, PspPtr, len)
    C++-->>JS: Returns ApiResponse (Ptr)
    JS->>Core: _psp_free(PspPtr)
```
Sources: [rust/perspective-js/src/ts/wasm/engine.ts:209-224](), [rust/perspective-js/src/ts/wasm/engine.ts:164-169]()

---

## NPM Packaging and Distribution

### Package Structure

The build produces several key artifacts in the `rust/perspective-js/dist` and `rust/perspective-server/dist` directories.

- **`perspective-js.js`**: The generated `wasm-bindgen` glue code [rust/perspective-js/src/ts/perspective.browser.ts:17]().
- **`perspective-server.wasm`**: The core engine binary [rust/perspective-server/build.mjs:96]().
- **`perspective-server.memory64.wasm`**: The 64-bit variant [rust/perspective-server/build.mjs:114]().

### Binary Selection in Browser

The `perspective.browser.ts` file implements the logic for selecting the appropriate WASM binary at runtime based on host support.

1.  **Registration**: Users call `init_server()` with a URL or `ServerWasmSource` [rust/perspective-js/src/ts/perspective.browser.ts:186-189]().
2.  **Feature Detection**: `host_supports_memory64()` is used to probe the environment [rust/perspective-js/src/ts/perspective.browser.ts:20]().
3.  **Materialization**: The selected binary is downloaded and, if necessary, decompressed via `load_wasm_stage_0()` [rust/perspective-js/src/ts/perspective.browser.ts:114]().

Sources: [rust/perspective-js/src/ts/perspective.browser.ts:17-21](), [rust/perspective-js/src/ts/perspective.browser.ts:114](), [rust/perspective-server/build.mjs:96-114]()

---

## Testing and Validation

### Leak Detection

The JS build includes a specific suite for detecting memory leaks in the WASM heap. The `leak_test` function monitors `system_info().heap_size` and `used_size` across thousands of iterations of operations like `to_json` or `update` [rust/perspective-js/test/js/leaks.spec.js:33-53]().

### Typed Array Integration

Perspective provides a `with_typed_arrays` API for zero-copy data access. The Rust implementation in `typed_array.rs` decodes Arrow IPC batches and creates JS `TypedArray` views directly into the WASM memory [rust/perspective-js/src/rust/typed_array.rs:88-102](). It specifically handles:
- **Null normalization**: `zero_invalid_slots` ensures that invalid Arrow slots read as 0 in JS to prevent NaN poisoning [rust/perspective-js/src/rust/typed_array.rs:52-54]().
- **Dictionary decoding**: Maps Arrow dictionary keys to JS string arrays [rust/perspective-js/src/rust/typed_array.rs:109]().

Sources: [rust/perspective-js/test/js/leaks.spec.js:33-53](), [rust/perspective-js/src/rust/typed_array.rs:52-102]()

---

# Page: Python Build Path

# Python Build Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-python/build.mjs](rust/perspective-python/build.mjs)
- [rust/perspective-python/pyodide-tests/README.md](rust/perspective-python/pyodide-tests/README.md)
- [rust/perspective-python/pyodide-tests/tests/conftest.py](rust/perspective-python/pyodide-tests/tests/conftest.py)
- [rust/perspective-python/pyodide-tests/tests/test_smoke.py](rust/perspective-python/pyodide-tests/tests/test_smoke.py)
- [rust/perspective-python/requirements-pyodide.txt](rust/perspective-python/requirements-pyodide.txt)
- [rust/perspective-python/requirements.txt](rust/perspective-python/requirements.txt)
- [rust/perspective-python/test.mjs](rust/perspective-python/test.mjs)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/scripts/workspace.mjs](tools/scripts/workspace.mjs)

</details>



## Purpose and Scope

This document describes the Python package build process for Perspective, including the Maturin build system, PyO3 bindings, C++ engine integration, and distribution via wheels. The Python build path transforms Rust code in `rust/perspective-python` into distributable Python wheels that expose the C++ engine through high-performance Python APIs. This path supports both standard CPython environments and WebAssembly-based Python runtimes via Pyodide.

For information about the JavaScript/WASM build process, see [JavaScript Build Path](10.3). For overall build orchestration, see [Build Scripts and Orchestration](4.3).

## Build Pipeline Overview

The Python build path follows a multi-stage compilation process that bridges three languages: C++ (core engine), Rust (bindings layer), and Python (API surface).

### Build Flow Diagram

```mermaid
graph TB
    subgraph "Source Code"
        CPP_SRC["rust/perspective-server/cpp/perspective/"]
        RUST_PY_SRC["rust/perspective-python/src/"]
        PY_PKG["rust/perspective-python/perspective/"]
    end

    subgraph "Build Configuration"
        CARGO_TOML["rust/perspective-python/Cargo.toml"]
        PYPROJECT["rust/perspective-python/pyproject.toml"]
        REQ_FILE["rust/perspective-python/requirements.txt"]
    end

    subgraph "Compilation Stage 1: C++ Engine"
        CPP_BUILD["cmake (via build.rs)"]
        CPP_CORE["libpsp.a / psp.lib"]
    end

    subgraph "Compilation Stage 2: Rust Bindings"
        CARGO_BUILD["cargo build / maturin develop"]
        PSP_SERVER["perspective-server crate"]
        PSP_CLIENT["perspective-client crate"]
        PYO3_LAYER["PyO3 Bindings"]
    end

    subgraph "Compilation Stage 3: Maturin"
        MATURIN_BUILD["maturin build"]
        WHEEL_GEN["Wheel Assembly"]
        PYODIDE_WHEEL["Emscripten/Pyodide Wheel"]
        SDIST_GEN["Source Distribution (sdist)"]
    end

    subgraph "Artifacts"
        WHL["perspective_python-*.whl"]
        EMSCRIPTEN_WHL["perspective_python-*-emscripten.whl"]
        SDIST["perspective_python-*.tar.gz"]
    end

    CPP_SRC --> CPP_BUILD
    CPP_BUILD --> CPP_CORE

    RUST_PY_SRC --> CARGO_BUILD
    CARGO_TOML --> CARGO_BUILD
    PYO3_LAYER --> CARGO_BUILD
    CPP_CORE --> PSP_SERVER
    PSP_SERVER --> CARGO_BUILD
    PSP_CLIENT --> CARGO_BUILD

    CARGO_BUILD --> MATURIN_BUILD
    PYPROJECT --> MATURIN_BUILD
    REQ_FILE --> MATURIN_BUILD

    MATURIN_BUILD --> WHEEL_GEN
    MATURIN_BUILD --> PYODIDE_WHEEL
    MATURIN_BUILD --> SDIST_GEN

    WHEEL_GEN --> WHL
    PYODIDE_WHEEL --> EMSCRIPTEN_WHL
    SDIST_GEN --> SDIST
```

**Sources:** [rust/perspective-python/requirements.txt:1-26](), [rust/perspective-python/build.mjs:106-110](), [rust/perspective-server/build.rs:20-33](), [rust/perspective-python/build.mjs:112-164]()

## Maturin Build System

Maturin is the build backend used to package the Rust crates as Python wheels. It manages the complex interaction between the Rust compiler (`rustc`), the C++ toolchain (via `cmake`), and the Python packaging metadata. The `build.mjs` script orchestrates the `maturin` commands [rust/perspective-python/build.mjs:1-176]().

### Build Flags and Features

The `maturin build` command is invoked with various flags and features depending on the target environment and build type:
- `--release`: Used for optimized builds, otherwise debug builds are generated [rust/perspective-python/build.mjs:26-30]().
- `--target`: Specifies the target architecture and platform (e.g., `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`, `wasm32-unknown-emscripten`) [rust/perspective-python/build.mjs:64-78]().
- `--features`: Enables specific Rust features, such as `abi3` for stable Python ABI, `generate-proto` for protobuf code generation, and `protobuf-src` for using the bundled protobuf compiler [rust/perspective-python/build.mjs:97-103]().
- `--compatibility manylinux_2_28`: Used for Linux `x86_64` builds to ensure compatibility with the `manylinux` standard [rust/perspective-python/build.mjs:75]().
- `--interpreter`: Can be used to specify the Python interpreter for `maturin` to use, especially in Conda environments [rust/perspective-python/build.mjs:89]().
- `--uv`: Enables `uv` as the Python package installer [rust/perspective-python/build.mjs:166-168]().

### Source Distribution (sdist)

The `build.mjs` script also handles the creation of source distributions (`sdist`) when `PSP_BUILD_SDIST` is set [rust/perspective-python/build.mjs:62](). This process manually assembles the `sdist` because `maturin sdist` has known issues with Cargo workspaces [rust/perspective-python/build.mjs:113]().
1. It reads `Cargo.toml` and `pyproject.toml` to extract package metadata [rust/perspective-python/build.mjs:115-118]().
2. It generates a `PKG-INFO` file based on the project metadata using `generatePkgInfo` [rust/perspective-python/build.mjs:144-145]().
3. It creates a `tar.gz` archive containing the necessary source files and the `PKG-INFO` file using `tar.create` [rust/perspective-python/build.mjs:155-164]().

### Dependency Management

The Python build path relies on a specific set of dependencies for both runtime and testing, defined in `requirements.txt`.

| Dependency | Purpose |
|------------|---------|
| `maturin` | Build backend and wheel generator [rust/perspective-python/requirements.txt:8]() |
| `pyarrow` | Arrow data integration for `Table` [rust/perspective-python/requirements.txt:15]() |
| `pandas` | DataFrame support and testing [rust/perspective-python/requirements.txt:11]() |
| `numpy` | Numerical array support [rust/perspective-python/requirements.txt:9]() |
| `ipywidgets` | JupyterLab widget integration [rust/perspective-python/requirements.txt:5]() |
| `ruff` | Python linter and formatter [rust/perspective-python/requirements.txt:21]() |
| `anywidget` | Core dependency for `PerspectiveWidget` [rust/perspective-python/requirements.txt:1]() |

**Sources:** [rust/perspective-python/requirements.txt:1-26](), [rust/perspective-python/build.mjs:26-180]()

## Pyodide and Emscripten Build Path

Perspective supports a specialized Python build for WebAssembly environments (Pyodide). This allows the Python version of Perspective to run entirely within a browser's Python runtime.

### Pyodide Build Workflow

When the `PSP_PYODIDE` environment variable is set, the build and test process switches to an Emscripten-targeted workflow [rust/perspective-python/build.mjs:32]().
- The `emsdk_prefix` variable is set to activate the Emscripten SDK environment before running `maturin` [rust/perspective-python/build.mjs:45-51]().
- The `maturin build` command is invoked with `--target=wasm32-unknown-emscripten` and `-i${python_version}` to specify the Pyodide target and Python version [rust/perspective-python/build.mjs:65-66]().

```mermaid
graph LR
    subgraph "Pyodide Toolchain"
        EMSCRIPTEN_SDK["Emscripten SDK"]
        PYODIDE_DIST["Pyodide Distribution"]
    end

    subgraph "Build Process"
        PSP_PYODIDE_ENV["PSP_PYODIDE=true"]
        BUILD_MJS["rust/perspective-python/build.mjs"]
        MATURIN_BUILD_PYODIDE["maturin build --target=wasm32-unknown-emscripten"]
    end

    subgraph "Testing"
        TEST_MJS["rust/perspective-python/test.mjs"]
        PYTEST_PYODIDE["pytest (pyodide-tests/)"]
        PLAYWRIGHT_RUNNER["Playwright Runner"]
    end

    PSP_PYODIDE_ENV --> BUILD_MJS
    BUILD_MJS --> MATURIN_BUILD_PYODIDE
    MATURIN_BUILD_PYODIDE --> TEST_MJS
    EMSCRIPTEN_SDK --> MATURIN_BUILD_PYODIDE
    PYODIDE_DIST --> TEST_MJS
    TEST_MJS --> PYTEST_PYODIDE
    PYTEST_PYODIDE --> PLAYWRIGHT_RUNNER
```

The `test.mjs` script coordinates this by:
1. Locating the Pyodide distribution using `getPyodideDistDir()` [rust/perspective-python/test.mjs:24]().
2. Locating the Emscripten-targeted wheel using `getEmscriptenWheelPath()` [rust/perspective-python/test.mjs:31]().
3. Executing `pytest` with the `--runner=playwright` and `--runtime=chrome` flags, along with `--dist-dir` and `--perspective-emscripten-wheel` to point to the Pyodide environment and the built wheel [rust/perspective-python/test.mjs:38-46]().

**Sources:** [rust/perspective-python/test.mjs:23-54](), [rust/perspective-python/build.mjs:32-78]()

## C++ Engine Integration

The Python build path is deeply integrated with the C++ engine, which is compiled as a static library and linked into the Python extension module.

### CMake Orchestration

The `rust/perspective-server/build.rs` script is responsible for building the C++ core using `cmake`. It defines various CMake options, including `PSP_PYTHON_BUILD` when the `CARGO_FEATURE_PYTHON` feature is enabled, ensuring the C++ build is configured for Python integration [rust/perspective-server/build.rs:97-100]().

Key build steps in `build.rs`:
- **Configuration**: Sets `CMAKE_BUILD_TYPE` based on the Rust profile [rust/perspective-server/build.rs:44]().
- **Protobuf**: Defines `PSP_PROTOC_PATH` and `PSP_PROTO_PATH` to ensure protobuf schemas are correctly located and compiled [rust/perspective-server/build.rs:48-58]().
- **Linking**: The `cmake_link_deps` function emits link instructions for the resulting `psp` static library [rust/perspective-server/build.rs:139-155]().
- **Recursive Archive Linking**: `link_cmake_static_archives` walks the build directory to find and link all static `.a` or `.lib` archives [rust/perspective-server/build.rs:160-184]().

### CMake Build Flags

The `rust/perspective-server/cpp/perspective/CMakeLists.txt` handles the low-level C++ compilation settings:
- **Build Type**: Defaults to `Release` [rust/perspective-server/cpp/perspective/CMakeLists.txt:5]().
- **Standard**: Uses C++17 [rust/perspective-server/cpp/perspective/CMakeLists.txt:6]().
- **CCache**: Integrates `ccache` or `sccache` for faster incremental builds if `PSP_USE_CCACHE` is defined [rust/perspective-server/cpp/perspective/CMakeLists.txt:126-136]().
- **Python-specific logic**: If `PSP_PYTHON_BUILD` is ON, it sets up thread handling and undefined dynamic lookup for macOS [rust/perspective-server/cpp/perspective/CMakeLists.txt:203-215]().

**Sources:** [rust/perspective-server/build.rs:35-184](), [rust/perspective-server/cpp/perspective/CMakeLists.txt:1-215]()

## Testing Infrastructure

The Python build path includes a comprehensive test suite that validates the integration between Python, Rust, and C++.

### Pytest Configuration

Tests are executed using `pytest`. The `test.mjs` script acts as a wrapper to ensure environment variables and paths are correctly configured before invoking the test runner [rust/perspective-python/test.mjs:56-65]().
- `pytest-asyncio` is used for testing asynchronous Python code [rust/perspective-python/requirements.txt:16]().
- `pytest-timeout` is configured to prevent tests from hanging [rust/perspective-python/test.mjs:61]().

### Test Environments

| Environment | Command/Runner | Scope |
|-------------|----------------|-------|
| **Standard CPython** | `pytest perspective/tests` | Core engine, table/view APIs, server handlers [rust/perspective-python/test.mjs:59]() |
| **Pyodide/WASM** | `pytest pyodide-tests/ --runner=playwright` | Browser-based Python execution, Emscripten wheel validation [rust/perspective-python/test.mjs:41-42]() |

**Sources:** [rust/perspective-python/test.mjs:38-66](), [rust/perspective-python/requirements.txt:16-19]()

## Packaging and CI/CD

The final stage of the build path is the generation of wheels and source distributions for PyPI.

1.  **Wheel Building**: Maturin generates wheels based on the configuration in `pyproject.toml`. The `build.mjs` script invokes `maturin build` to create these wheels [rust/perspective-python/build.mjs:106-109]().
2.  **Manylinux Containers**: For Linux builds, the CI pipeline uses `manylinux` containers to ensure binary compatibility. The `install-deps` action handles specific manylinux exceptions and pip caching [.github/actions/install-deps/action.yaml:23-25](), [.github/actions/install-deps/action.yaml:115-123]().
3.  **Artifact Upload**: The `build.yaml` workflow uploads the resulting JS and Python artifacts after successful compilation [.github/workflows/build.yaml:179-191]().
4.  **Pip Cache**: To optimize CI runs, pip dependencies are cached based on the `requirements.txt` hash [.github/actions/install-deps/action.yaml:120]().

**Sources:** [rust/perspective-python/build.mjs:106-109](), [.github/actions/install-deps/action.yaml:23-123](), [.github/workflows/build.yaml:179-191]()

---

# Page: Toolchain Setup

# Toolchain Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/src/data/projects/blocks.ts](docs/src/data/projects/blocks.ts)
- [docs/src/data/projects/dashboards.ts](docs/src/data/projects/dashboards.ts)
- [docs/src/data/projects/market_layouts.json](docs/src/data/projects/market_layouts.json)
- [rust/metadata/main.rs](rust/metadata/main.rs)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindInstallDependency.cmake](rust/perspective-server/cmake/modules/FindInstallDependency.cmake)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/bench/python_suite.mjs](tools/bench/python_suite.mjs)
- [tools/esbuild-plugin/package.json](tools/esbuild-plugin/package.json)

</details>



## Purpose and Scope

This document describes the required toolchain versions and setup procedures for building Perspective from source. It covers the installation and configuration of compilers, build tools, and runtime environments needed for all supported build targets (native C++, WebAssembly, Python bindings, and JavaScript packages).

Perspective's build system is complex due to its multi-language architecture, requiring synchronization between C++ (core engine), Rust (client/server layers), JavaScript (WASM and viewer UI), and Python (bindings and Jupyter integration).

## Toolchain Components Overview

Perspective's multi-language architecture requires a comprehensive toolchain that supports compilation to multiple targets. The system relies on a specific set of tools to bridge the high-performance C++ core with high-level language bindings.

### System-Level Dependencies

The following diagram illustrates the relationship between core build tools and the various language-specific toolchains:

**Toolchain Dependency Flow**
```mermaid
graph TB
    subgraph "Core Build Tools"
        "CMake 3.29.6" as CMake
        "LLVM/Clang (17+)" as LLVM
        "Protobuf Compiler (protoc 3.x+)" as Protoc
    end
    
    subgraph "Rust Toolchain"
        "Rust Nightly nightly-2026-01-01" as RustNightly
        "Cargo Targets: wasm32, aarch64-apple, aarch64-linux" as RustTargets
    end
    
    subgraph "JavaScript Toolchain"
        "Node.js 22.x" as NodeJS
        "pnpm 9" as pnpm
        "Emscripten SDK (emsdk)" as Emscripten
    end
    
    subgraph "Python Toolchain"
        "Python 3.11" as Python
        "Maturin 1.10.2" as Maturin
    end
    
    subgraph "Platform-Specific"
        "manylinux_2_28 (Linux)" as ManyLinux
        "Xcode Tools (macOS)" as Xcode
        "MSVC Build Tools (Windows)" as MSVC
    end
    
    CMake --> LLVM
    CMake --> Protoc
    RustNightly --> RustTargets
    pnpm --> Emscripten
    Python --> Maturin
    
    ManyLinux -.->|Linux| CMake
    Xcode -.->|macOS| LLVM
    MSVC -.->|Windows| CMake
```

Sources: [.github/actions/install-deps/action.yaml:1-228](), [.github/workflows/build.yaml:1-1058]()

## Required Toolchain Versions

The following table lists the exact versions required for each toolchain component to ensure build reproducibility:

| Component | Version | Purpose | Configuration Source |
|-----------|---------|---------|---------------------|
| **CMake** | 3.29.6 | C++ build system | [.github/actions/install-deps/action.yaml:80]() |
| **Rust** | nightly-2026-01-01 | Core Rust crates and WASM compilation | [.github/actions/install-deps/action.yaml:148]() |
| **Node.js** | 22.x | JavaScript runtime and tooling | [.github/workflows/build.yaml:76]() |
| **pnpm** | 9 | JavaScript package manager | [.github/actions/install-deps/action.yaml:96]() |
| **Python** | 3.11 | Python bindings and packaging | [.github/workflows/build.yaml:75]() |
| **Protobuf Compiler** | 3.x+ (default 33.2) | Protocol buffer code generation | [rust/perspective-server/cmake/modules/FindProtoc.cmake:1]() |
| **Maturin** | 1.10.2 | Python wheel building | [rust/perspective-python/requirements.txt:7]() |
| **LLVM/Clang** | 17+ (recommended) | C++ compilation | [.github/actions/install-deps/action.yaml:169-175]() |

Sources: [.github/actions/install-deps/action.yaml:62-203](), [rust/perspective-python/requirements.txt:1-25](), [rust/perspective-server/cmake/modules/FindProtoc.cmake:1-126]()

## Rust Toolchain Configuration

### Nightly Version and Targets

Perspective requires a specific Rust nightly version (`nightly-2026-01-01`) to ensure consistent compilation across all platforms, particularly for features used in the WASM target and the `perspective-viewer` UI.

**Required Targets and Components**:
- `wasm32-unknown-unknown`: Essential for building the browser-side engine and viewer.
- `aarch64-apple-darwin` & `aarch64-unknown-linux-gnu`: Support for modern ARM-based infrastructure.
- `rustfmt` & `clippy`: Enforced via CI for code quality.

Sources: [.github/actions/install-deps/action.yaml:144-166](), [.cargo/config.toml:1-36]()

### Cargo Configuration

The `.cargo/config.toml` file defines critical build settings that affect how Rust interacts with the underlying C++ and the browser environment.

**Key Settings**:
- **WASM Features**: Enables `bulk-memory`, `simd128`, and `relaxed-simd` to optimize the performance of the data engine in the browser [[.cargo/config.toml:14-19]()].
- **Unstable APIs**: The `web_sys_unstable_apis` flag is required for certain modern browser features used by the viewer [[.cargo/config.toml:5]()].
- **Symbol Mangling**: Uses `v0` mangling for improved FFI compatibility [[.cargo/config.toml:5]()].

Sources: [.cargo/config.toml:1-36]()

## CMake and C++ Toolchain

### C++ Build Configuration

The C++ build is configured through CMake variables, many of which are dynamically set by `rust/perspective-server/build.rs` during the Cargo build process.

**CMake Build Entity Association**
```mermaid
graph LR
    subgraph "rust/perspective-server/build.rs"
        "cmake_build()" as BuildRsCmakeBuild
        "dst.define()" as BuildRsDefine
    end

    subgraph "C++ CMake Configuration"
        "CMAKE_BUILD_TYPE" as CmakeBuildType
        "PSP_WASM_BUILD" as PspWasmBuild
        "PSP_PYTHON_BUILD" as PspPythonBuild
    end

    subgraph "C++ Core Engine"
        "perspective::Table" as CppTable
        "perspective::View" as CppView
    end

    BuildRsCmakeBuild -- "calls" --> "Config::new('cpp/perspective')"
    BuildRsDefine -- "sets variable" --> CmakeBuildType
    BuildRsDefine -- "sets variable" --> PspWasmBuild
    BuildRsDefine -- "sets variable" --> PspPythonBuild

    PspWasmBuild -- "influences compilation of" --> CppTable
    PspPythonBuild -- "influences compilation of" --> CppView
```

**Key CMake Defines**:
- `PSP_WASM_BUILD`: Set to `1` for WASM targets [[rust/perspective-server/build.rs:92]()].
- `PSP_PYTHON_BUILD`: Set to `1` when building Python bindings [[rust/perspective-server/build.rs:99]()].
- `CMAKE_BUILD_TYPE`: Derived from the Rust `PROFILE` environment variable (Release/Debug) [[rust/perspective-server/build.rs:44]()].

Sources: [rust/perspective-server/build.rs:1-184](), [rust/perspective-server/cpp/perspective/CMakeLists.txt:1-225]()

## Protobuf Compiler Setup

Perspective uses Protocol Buffers for cross-language communication (e.g., between a Python server and a JS client). The build system includes logic to automatically manage the `protoc` compiler.

**Protoc Discovery Logic**
```mermaid
graph TD
    A["Start Protoc Discovery"] --> B{"Is PSP_PROTOC_PATH defined?"};
    B -- "Yes" --> C["Use Protobuf_EXECUTABLE from PSP_PROTOC_PATH"];
    B -- "No" --> D["Search for 'protoc' in system PATH"];
    D -- "Not Found" --> E{"Download protoc 33.2"};
    E --> F["Extract to CMAKE_BINARY_DIR/protoc-release"];
    F --> G["Set PROTOC_EXECUTABLE to downloaded binary"];
    C --> H{"Check Protoc Version"};
    G --> H;
    H -- "Version < 3.0.0" --> I["FATAL_ERROR: Protoc version too old"];
    H -- "Version >= 3.0.0" --> J["Protoc Found and Validated"];
    J --> K["Generate C++ Protobuf sources"];

    subgraph "rust/perspective-server/cmake/modules/FindProtoc.cmake"
        B; C; D; E; F; G; H; I; J; K;
    end
```

**Protoc Discovery Logic**:
1. Search for a system-installed `protoc` using `PSP_PROTOC_PATH` or `ENV PATH` [[rust/perspective-server/cmake/modules/FindProtoc.cmake:38]()].
2. If not found, download version `33.2` from GitHub releases based on the host platform (Windows, macOS, or Linux) [[rust/perspective-server/cmake/modules/FindProtoc.cmake:42](), [rust/perspective-server/cmake/modules/FindProtoc.cmake:6-36]()].
3. Validate that the version is at least `3.0.0` [[rust/perspective-server/cmake/modules/FindProtoc.cmake:82-86]()].

Sources: [rust/perspective-server/cmake/modules/FindProtoc.cmake:1-126](), [rust/perspective-server/build.rs:48-53]()

## esbuild Plugin

The `@perspective-dev/esbuild-plugin` package provides essential integration for bundling Perspective within modern JavaScript applications. It ensures that WASM files and worker scripts are correctly resolved and included in the bundle [[tools/esbuild-plugin/package.json:2-4]()].

The plugin is part of the workspace and relies on `esbuild` as a dependency [[tools/esbuild-plugin/package.json:15-17]()].

Sources: [tools/esbuild-plugin/package.json:1-22]()

## Python Toolchain

### Python Version and Dependencies

**Required Python Version**: 3.11 [[.github/workflows/build.yaml:75]()].

The Python toolchain relies on `maturin` to bridge the Rust-based bindings with the Python ecosystem.

| Package | Version | Purpose |
|---------|---------|---------|
| `maturin` | 1.10.2 | Build Python wheels from Rust |
| `pyarrow` | 21 | Apache Arrow Python bindings |
| `numpy` | 2.2.6 | Numerical computing |
| `pandas` | 2.3.0 | Data analysis |

Sources: [rust/perspective-python/requirements.txt:1-25](), [.github/workflows/build.yaml:179-286]()

## Platform-Specific Setup

### Build Matrix and Architecture Detection

The build system dynamically detects the target architecture and applies the appropriate toolchain settings.

**Architecture Detection Logic**
```mermaid
graph TD
    A["Start Build Process"] --> B{"Detect Target OS"};
    B -- "macOS" --> C{"Detect PSP_ARCH environment variable"};
    C -- "x86_64" --> D["Apply darwin-x86_64.cmake toolchain"];
    C -- "aarch64" --> E["Apply darwin-arm64.cmake toolchain"];
    B -- "Linux" --> F{"Detect TARGET environment variable"};
    F -- "wasm32" --> G["Set PSP_WASM_BUILD=1"];
    F -- "Other" --> H["Set PSP_WASM_BUILD=0"];
    B -- "Windows" --> I["Default MSVC toolchain"];

    subgraph "rust/perspective-server/build.rs"
        B; C; D; E; F; G; H; I;
    end
```

Sources: [rust/perspective-server/build.rs:65-95](), [.github/workflows/build.yaml:191-220]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/config/action.yaml](.github/actions/config/action.yaml)
- [.github/actions/install-wheel/action.yaml](.github/actions/install-wheel/action.yaml)
- [tools/scripts/repack_wheel.mjs](tools/scripts/repack_wheel.mjs)
- [tools/scripts/test_js.mjs](tools/scripts/test_js.mjs)
- [tools/test/package.json](tools/test/package.json)
- [tools/test/playwright.config.ts](tools/test/playwright.config.ts)

</details>



## Purpose and Scope

This document describes Perspective's testing infrastructure, including the test frameworks, continuous integration workflows, test execution patterns, and platform coverage. The testing system validates functionality across multiple languages (JavaScript/TypeScript, Python, Rust), execution environments (browser, Node.js, Python interpreter), and platforms (Linux, macOS, Windows, with x86_64 and aarch64 architectures).

Perspective utilizes a monorepo structure where testing is orchestrated through a unified `pnpm` interface, while the underlying execution relies on language-specific runners like Playwright, pytest, and cargo test.

For details on specific test suites, see the following child pages:
- [Test Framework and Runners](#11.1) — Details on Playwright, pytest, and `tools/test/` utilities.
- [JavaScript Test Suites](#11.2) — Coverage of JS/TS organization and snapshot testing.
- [Python Test Suites](#11.3) — Details on native Python, Pyodide, and JupyterLab tests.
- [Benchmarking](#11.4) — Analysis of testing goals and performance measurement.

---

## 11.1 Test Framework and Runners

Perspective uses **Playwright** as its primary test framework for JavaScript/TypeScript components and browser-based integration tests. Additional test runners are employed for language-specific unit testing and server-side logic.

### Test Framework Components

```mermaid
graph TB
    subgraph "Test_Orchestration"
        PNPM["pnpm_Workspace<br/>Test_Scripts"]
        MJS["test_js.mjs<br/>tools/scripts/test_js.mjs"]
    end
    
    subgraph "Test_Frameworks"
        PW["Playwright<br/>@playwright/test"]
        PW_CT["Playwright_CT<br/>@playwright/experimental-ct-react"]
        PYTEST["pytest<br/>(Python_tests)"]
        CARGO["cargo_test<br/>(Rust_tests)"]
    end
    
    subgraph "Test_Config"
        PWC["playwright.config.ts<br/>tools/test/playwright.config.ts"]
        TPKG["@perspective-dev/test<br/>tools/test/package.json"]
    end
    
    subgraph "Test_Targets"
        JS_TESTS["JS/WASM_Tests<br/>Browser_+_Node.js"]
        PY_TESTS["Python_Tests<br/>Native_+_Pyodide"]
        RUST_TESTS["Rust_Tests<br/>Unit_+_Integration"]
        JLAB_TESTS["JupyterLab_Tests<br/>Widget_Integration"]
    end
    
    PNPM --> MJS
    MJS --> PW
    MJS --> PYTEST
    MJS --> CARGO
    PW --> PWC
    PWC --> TPKG
    PW --> JS_TESTS
    PW_CT --> JS_TESTS
    PW --> JLAB_TESTS
    PYTEST --> PY_TESTS
    CARGO --> RUST_TESTS
```

**Sources:** [tools/test/package.json:22-31](), [tools/test/playwright.config.ts:13-20](), [tools/scripts/test_js.mjs:13-166]()

### Test Execution Interface

Tests are executed through the monorepo's unified script interface. The `tools/scripts/test_js.mjs` script orchestrates execution based on the `PACKAGE` environment variable and command-line arguments. It detects the scope of the test run using `get_scope()` and determines whether to run Playwright, Python, or Rust test suites. [tools/scripts/test_js.mjs:14-45]()

| Component | Runner | Configuration / Script |
|-----------|--------|------------------------|
| **JavaScript** | Playwright | `tools/test/playwright.config.ts` [tools/test/playwright.config.ts:91]() |
| **Python** | pytest | `pnpm run --filter @perspective-dev/python test` [tools/scripts/test_js.mjs:125]() |
| **Rust** | cargo | `cargo test -p perspective -p perspective-client` [tools/scripts/test_js.mjs:161]() |

The Playwright configuration defines specific device options for "Desktop Chrome", locking the `deviceScaleFactor` to 1 and using `swiftshader` for WebGL rendering to ensure consistent pixel snapshots across different hardware. [tools/test/playwright.config.ts:65-92]()

**Sources:** [tools/scripts/test_js.mjs:114-164](), [tools/test/playwright.config.ts:65-92]()

---

## 11.2 JavaScript Test Suites

JavaScript tests target the `@perspective-dev/client`, `@perspective-dev/viewer`, and various plugin packages. These tests ensure that the WebAssembly core interacts correctly with the DOM and frontend frameworks. The `tools/test` package provides the foundational utilities and configuration for these suites. [tools/test/package.json:1-8]()

The test suite organization is defined in `playwright.config.ts`, which maps packages to their respective test directories:
- **viewer**: `rust/perspective-viewer/test/js` [tools/test/playwright.config.ts:98]()
- **react**: `packages/react/test/js` [tools/test/playwright.config.ts:102]()
- **viewer-datagrid**: `packages/viewer-datagrid/test/js` [tools/test/playwright.config.ts:106]()
- **viewer-charts**: `packages/viewer-charts/test/ts` [tools/test/playwright.config.ts:110]()

Snapshot testing is critical for UI components. The infrastructure supports updating and fetching snapshots via environment variables like `PSP_FETCH_SNAPSHOTS` and `PSP_UPDATE_SNAPSHOTS`, which are passed through the `playwright()` function in the test runner script. [tools/scripts/test_js.mjs:71-77]()

For details, see [JavaScript Test Suites](#11.2).

**Sources:** [tools/test/playwright.config.ts:95-116](), [tools/scripts/test_js.mjs:71-77]()

---

## 11.3 Python Test Suites

The Python testing infrastructure covers native bindings and integration with Jupyter environments.

1.  **Native CPython:** Tests the `perspective-python` bindings. The CI pipeline often involves installing the built wheel using the `install-wheel` action before running tests. [.github/actions/install-wheel/action.yaml:27-45]()
2.  **JupyterLab:** Integration tests for the Jupyter widget. The `test_js.mjs` script includes specific logic to handle JupyterLab tests, setting `PSP_JUPYTERLAB_TESTS=1` and defining a specific port for the Jupyter server. [tools/scripts/test_js.mjs:66-69]()
3.  **Wheel Verification:** After building, wheels are repacked using `tools/scripts/repack_wheel.mjs` to inject assets like the `anywidget` bundle and static labextension files, ensuring the distributed package contains all necessary UI components for testing and production. [tools/scripts/repack_wheel.mjs:1-56]()

For details, see [Python Test Suites](#11.3).

**Sources:** [.github/actions/install-wheel/action.yaml:1-45](), [tools/scripts/test_js.mjs:66-69](), [tools/scripts/repack_wheel.mjs:40-52]()

---

## 11.4 Benchmarking

Perspective includes benchmarking infrastructure to track performance regressions in the engine and UI components. The `@perspective-dev/test` package includes a `bench` script that executes `bench/versions.js`. [tools/test/package.json:18]()

The benchmarking strategy involves:
- **Version Comparison:** Comparing performance across different versions of the library.
- **Automated Execution:** Benchmarks can be triggered via the `pnpm bench` command. [tools/test/package.json:18]()
- **CI Integration:** Build configurations in `.github/actions/config/action.yaml` allow for "Full Runs" which may include performance validation. [.github/actions/config/action.yaml:68]()

For details, see [Benchmarking](#11.4).

**Sources:** [tools/test/package.json:16-19](), [.github/actions/config/action.yaml:60-68]()

---

# Page: Test Framework and Runners

# Test Framework and Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/config/action.yaml](.github/actions/config/action.yaml)
- [.github/actions/install-wheel/action.yaml](.github/actions/install-wheel/action.yaml)
- [tools/scripts/repack_wheel.mjs](tools/scripts/repack_wheel.mjs)
- [tools/scripts/test_js.mjs](tools/scripts/test_js.mjs)
- [tools/test/package.json](tools/test/package.json)
- [tools/test/playwright.config.ts](tools/test/playwright.config.ts)
- [tools/test/src/js/global_startup.ts](tools/test/src/js/global_startup.ts)
- [tools/test/src/js/global_teardown.ts](tools/test/src/js/global_teardown.ts)
- [tools/test/src/js/snapshot-sync.ts](tools/test/src/js/snapshot-sync.ts)
- [tools/test/src/js/utils.ts](tools/test/src/js/utils.ts)

</details>



## Purpose and Scope

This document describes the test frameworks and test runners used across the Perspective codebase. It covers the testing infrastructure for JavaScript/TypeScript tests (using Playwright) and Python tests (using pytest), the test utilities provided by the `@perspective-dev/test` package, and common patterns for writing and running tests.

For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](10.1). For details about specific test suites and coverage, see [JavaScript Test Suites](11.2) and [Python Test Suites](11.3).

---

## Test Frameworks Overview

Perspective uses different test frameworks for each language binding, unified under a consistent command structure from the monorepo root.

### Unified Test Architecture

Title: Test Infrastructure Data Flow
```mermaid
graph TB
    subgraph "Test Execution"
        NPMTest["npm test<br/>(root command)"]
        TestScript["tools/scripts/test_js.mjs<br/>Unified test orchestration"]
    end
    
    subgraph "JavaScript/TypeScript Tests"
        Playwright["Playwright Test Runner<br/>@playwright/test"]
        ViewerTests["rust/perspective-viewer/test/js/<br/>*.spec.js, *.spec.ts"]
        PackageTests["packages/*/test/<br/>Various test files"]
    end
    
    subgraph "Python Tests"
        Pytest["pytest<br/>Python test runner"]
        PyTests["rust/perspective-python/test/<br/>test_*.py"]
    end

    subgraph "Rust Tests"
        CargoTest["cargo test<br/>Rust test runner"]
        RustTests["rust/perspective/<br/>rust/perspective-client"]
    end
    
    subgraph "Test Utilities"
        TestPackage["@perspective-dev/test<br/>Shared test utilities"]
        TestHelpers["Test helpers:<br/>compareContentsToSnapshot<br/>shadow_click<br/>DEFAULT_CONFIG"]
    end
    
    NPMTest --> TestScript
    TestScript --> Playwright
    TestScript --> Pytest
    TestScript --> CargoTest
    
    Playwright --> ViewerTests
    Playwright --> PackageTests
    ViewerTests --> TestPackage
    PackageTests --> TestPackage
    
    TestPackage --> TestHelpers
    
    TestScript --> PyTests

    CargoTest --> RustTests
```
**Sources:** [tools/scripts/test_js.mjs:87-95](), [tools/scripts/test_js.mjs:122-128](), [tools/scripts/test_js.mjs:160-164](), [tools/test/package.json:28-29]()

### Playwright for JavaScript Testing

Playwright is the primary test framework for JavaScript and TypeScript tests. It provides browser automation capabilities and runs end-to-end tests in real browser environments. The `tools/scripts/test_js.mjs` script orchestrates Playwright test execution, handling arguments like `--ci`, `--jupyter`, `--fetch-snapshots`, and `--update-snapshots` [tools/scripts/test_js.mjs:52-95]().

| Feature | Description |
|---------|-------------|
| **Test Runner** | `@playwright/test` - Modern test runner with built-in fixtures [tools/test/package.json:28]() |
| **Browser Support** | Chromium, Firefox, WebKit. Configured with specific flags for consistent WebGL rendering (e.g., `swiftshader`) [tools/test/playwright.config.ts:86-87]() |
| **Configuration** | `tools/test/playwright.config.ts` defines projects for `viewer`, `react`, `viewer-datagrid`, `viewer-charts`, and `jupyterlab` [tools/test/playwright.config.ts:95-116]() |
| **Execution Mode** | Headless by default, with `deviceScaleFactor: 1` to ensure identical pixel snapshots across machines [tools/test/playwright.config.ts:70]() |

The `playwright` function in `tools/scripts/test_js.mjs` invokes Playwright tests and sets environment variables such as `PSP_JUPYTERLAB_TESTS`, `PSP_FETCH_SNAPSHOTS`, and `PSP_UPDATE_SNAPSHOTS` based on command-line arguments [tools/scripts/test_js.mjs:66-77]().

**Sources:** [tools/scripts/test_js.mjs:52-95](), [tools/test/playwright.config.ts:65-116](), [tools/test/package.json:28]()

### pytest for Python Testing

Python tests use `pytest` as the test framework. The `tools/scripts/test_js.mjs` script executes Python tests by running `pnpm run --recursive --filter @perspective-dev/python test` when the target package is identified as Python [tools/scripts/test_js.mjs:118-128]().

**Sources:** [tools/scripts/test_js.mjs:118-128]()

### Cargo Test for Rust Testing

Rust tests are executed using `cargo test`. The `tools/scripts/test_js.mjs` script handles the execution for `perspective` and `perspective-client` crates [tools/scripts/test_js.mjs:160-164](). It supports cross-compilation targets for macOS and Linux (x86_64 and aarch64) [tools/scripts/test_js.mjs:137-158]().

**Sources:** [tools/scripts/test_js.mjs:130-164]()

---

## Test Utilities Package

The `@perspective-dev/test` package (`tools/test/`) provides shared utilities used across JavaScript/TypeScript test suites [tools/test/package.json:2-6]().

### Core Imports and Exports

Title: Test Utility Associations
```mermaid
graph LR
    subgraph "@perspective-dev/test Package"
        SnapshotUtil["compareContentsToSnapshot<br/>Snapshot testing"]
        GetSvgContentString["getSvgContentString<br/>SVG cleaning"]
        ShadowClick["shadow_click<br/>Shadow DOM interaction"]
        Constants["DEFAULT_CONFIG<br/>API_VERSION"]
        FetchSnapshots["fetchSnapshots<br/>Snapshot sync"]
        WritebackSnapshots["writebackSnapshots<br/>Snapshot sync"]
    end
    
    subgraph "Test Execution"
        GlobalStartup["global_startup.ts"]
        GlobalTeardown["global_teardown.ts"]
    end
    
    GlobalStartup --> FetchSnapshots
    GlobalTeardown --> WritebackSnapshots
    SnapshotUtil --> GetSvgContentString
```
**Sources:** [tools/test/src/js/utils.ts:27-45](), [tools/test/src/js/utils.ts:163-195](), [tools/test/src/js/snapshot-sync.ts:78-155](), [tools/test/src/js/global_startup.ts:13-19](), [tools/test/src/js/global_teardown.ts:13-19]()

### Snapshot Testing Utilities

The `compareContentsToSnapshot()` function provides snapshot-based regression testing. It formats HTML using `prettier` before comparison to ensure consistency [tools/test/src/js/utils.ts:172-174](). It automatically generates snapshot filenames based on the test title path [tools/test/src/js/utils.ts:176-193]().

The `compareSVGContentsToSnapshot()` function cleans `<svg>` elements before comparison using `getSvgContentString()`, which removes volatile attributes like `transform`, `viewBox`, and specific coordinates that might vary between browser versions [tools/test/src/js/utils.ts:53-150]().

Snapshot synchronization is managed by `tools/test/src/js/snapshot-sync.ts`:
- `fetchSnapshots()`: Clones a remote repository (`PSP_SNAPSHOT_REPO`) into a local cache and mirrors it to the test directory [tools/test/src/js/snapshot-sync.ts:78-138]().
- `writebackSnapshots()`: Copies updated snapshots from the test results back to the local cache for committing [tools/test/src/js/snapshot-sync.ts:140-155]().

**Sources:** [tools/test/src/js/utils.ts:53-203](), [tools/test/src/js/snapshot-sync.ts:78-155](), [tools/test/src/js/global_startup.ts:13-19](), [tools/test/src/js/global_teardown.ts:13-19]()

### DOM Interaction Utilities

- `shadow_click(page, ...path)`: Navigates through shadow roots to perform a click on a nested element [tools/test/src/js/utils.ts:211-225]().
- `getSvgContentString(selector)`: An async evaluator that walks the DOM (including shadow roots), removing layout-specific SVG attributes to create stable snapshots [tools/test/src/js/utils.ts:53-150]().

**Sources:** [tools/test/src/js/utils.ts:53-225]()

### Configuration Constants

| Constant | Purpose |
|----------|---------|
| `DEFAULT_CONFIG` | A standard `ViewerConfigUpdate` object for resetting viewer state [tools/test/src/js/utils.ts:27-45]() |
| `API_VERSION` | Current version string derived from the test package's `package.json` [tools/test/src/js/utils.ts:23-25]() |

**Sources:** [tools/test/src/js/utils.ts:23-45]()

---

## Test Execution and Orchestration

### Environment Variables

The test runner behavior is controlled via environment variables, often set by `tools/scripts/test_js.mjs`:

| Variable | Description |
|----------|-------------|
| `CI` | Set to `1` when running in continuous integration [tools/scripts/test_js.mjs:47-50]() |
| `PSP_FETCH_SNAPSHOTS` | Triggers `fetchSnapshots` in global startup [tools/test/src/js/global_startup.ts:16-18]() |
| `PSP_UPDATE_SNAPSHOTS` | Triggers `writebackSnapshots` in global teardown [tools/test/src/js/global_teardown.ts:16-18]() |
| `PSP_JUPYTERLAB_TESTS` | Enables JupyterLab-specific test projects [tools/test/playwright.config.ts:33]() |
| `PACKAGE` | Filters tests to a specific package scope [tools/scripts/test_js.mjs:83-85]() |

**Sources:** [tools/scripts/test_js.mjs:47-85](), [tools/test/src/js/global_startup.ts:16-18](), [tools/test/src/js/global_teardown.ts:16-18](), [tools/test/playwright.config.ts:33]()

### Python Wheel Testing

For Python testing, wheels are often repacked to include assets like the `anywidget` bundle and labextensions that are built after the initial wheel creation [tools/scripts/repack_wheel.mjs:23-56](). The CI uses `install-wheel` actions to install these platform-specific wheels before running tests [ .github/actions/install-wheel/action.yaml:27-46]().

**Sources:** [tools/scripts/repack_wheel.mjs:23-56](), [.github/actions/install-wheel/action.yaml:27-45]()

---

# Page: JavaScript Test Suites

# JavaScript Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/explanation/view/config/selection_and_ordering.md](docs/md/explanation/view/config/selection_and_ordering.md)
- [rust/perspective-js/test/arrow/bad_row_count.arrow](rust/perspective-js/test/arrow/bad_row_count.arrow)
- [rust/perspective-js/test/js/constructors.spec.js](rust/perspective-js/test/js/constructors.spec.js)
- [rust/perspective-js/test/js/constructors/arrow.spec.ts](rust/perspective-js/test/js/constructors/arrow.spec.ts)
- [rust/perspective-js/test/js/duckdb/filter.spec.js](rust/perspective-js/test/js/duckdb/filter.spec.js)
- [rust/perspective-js/test/js/expressions/functionality.spec.js](rust/perspective-js/test/js/expressions/functionality.spec.js)
- [rust/perspective-js/test/js/expressions/multiple_views.spec.js](rust/perspective-js/test/js/expressions/multiple_views.spec.js)
- [rust/perspective-js/test/js/expressions/vectors.spec.js](rust/perspective-js/test/js/expressions/vectors.spec.js)
- [rust/perspective-js/test/js/filters.spec.js](rust/perspective-js/test/js/filters.spec.js)
- [rust/perspective-js/test/js/updates.spec.js](rust/perspective-js/test/js/updates.spec.js)
- [rust/perspective-server/cpp/perspective/src/cpp/aggregate.cpp](rust/perspective-server/cpp/perspective/src/cpp/aggregate.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/arrow_loader.cpp](rust/perspective-server/cpp/perspective/src/cpp/arrow_loader.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/filter.cpp](rust/perspective-server/cpp/perspective/src/cpp/filter.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/flat_traversal.cpp](rust/perspective-server/cpp/perspective/src/cpp/flat_traversal.cpp)
- [rust/perspective-viewer/test/js/helpers.ts](rust/perspective-viewer/test/js/helpers.ts)
- [rust/perspective-viewer/test/js/viewer_api/dom.spec.ts](rust/perspective-viewer/test/js/viewer_api/dom.spec.ts)
- [rust/perspective-viewer/test/js/viewer_api/events.spec.ts](rust/perspective-viewer/test/js/viewer_api/events.spec.ts)

</details>



## Purpose and Scope

This document describes the JavaScript and TypeScript test suites for Perspective's engine, viewer components, and plugins. These tests utilize Playwright for browser-based end-to-end testing and Node.js for engine-level validation. The suites cover a wide range of functionality, including data ingestion (JSON, Arrow), view configuration (pivots, filters, expressions), event handling, memory management, and UI regression testing via snapshots.

For information about the test framework and runners, see [Test Framework and Runners](11.1). For benchmarking infrastructure, see [Benchmarking](11.4).

---

## Test Organization

JavaScript tests are partitioned into two primary areas: engine-level tests within `perspective-js` and UI/component tests within `perspective-viewer`.

### Code-to-Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        CoreEngine["Perspective Engine Logic"]
        ViewerUI["Viewer UI & Interactions"]
        PluginIntegrations["Visualization Plugins"]
    end

    subgraph "Code Entity Space"
        JS_Tests["rust/perspective-js/test/js/"]
        Viewer_Tests["rust/perspective-viewer/test/js/"]
        
        JS_Tests --> Constructors["constructors.spec.js"]
        JS_Tests --> Filters["filters.spec.js"]
        JS_Tests --> Expressions["expressions/functionality.spec.js"]
        JS_Tests --> Joins["joins/inner_join.spec.ts"]
        
        Viewer_Tests --> Events["viewer_api/events.spec.ts"]
        Viewer_Tests --> DOM["viewer_api/dom.spec.ts"]
        Viewer_Tests --> ColSettings["column_settings/interactions.spec.ts"]
    end

    CoreEngine -.-> JS_Tests
    ViewerUI -.-> Viewer_Tests
    PluginIntegrations -.-> Viewer_Tests
```
**Sources:** [rust/perspective-js/test/js/constructors.spec.js:13-17](), [rust/perspective-viewer/test/js/viewer_api/events.spec.ts:13-19](), [rust/perspective-js/test/js/joins/inner_join.spec.ts:1-20]()

---

## Core Engine Tests (`perspective-js`)

The engine tests validate the WebAssembly-backed data processing layer.

### Data Ingestion and Constructors
The `constructors.spec.js` and `constructors/arrow.spec.ts` suites verify that `perspective.table()` correctly handles diverse inputs:
- **Formats**: Supports row-oriented JSON, column-oriented JSON, and Apache Arrow IPC (stream and file) [rust/perspective-js/test/js/constructors.spec.js:19-50]().
- **Arrow Integration**: Specifically validates that `Date` and `Timestamp` columns are preserved with correct offsets across IPC boundaries [rust/perspective-js/test/js/constructors/arrow.spec.ts:26-48]().
- **Regression Handling**: Ensures null values are preserved in multi-batch Arrow streams and that `time32` columns do not overflow [rust/perspective-js/test/js/constructors/arrow.spec.ts:79-118](), [rust/perspective-js/test/js/constructors/arrow.spec.ts:166-172]().

### Expressions Engine
The expressions suite (in `expressions/`) tests the `ExprTk`-based calculation engine:
- **Functionality**: Validates `if/else` logic, ensuring that polymorphic returns are handled or rejected correctly [rust/perspective-js/test/js/expressions/functionality.spec.js:25-83]().
- **Vectors**: Tests user-defined vectors within expressions, including bounds checking. For example, `norm3(v)` is rejected if the vector length is less than 3 [rust/perspective-js/test/js/expressions/vectors.spec.js:121-129]().
- **Runtime Errors**: Validates that out-of-bounds vector access or excessive loop iterations trigger validation errors rather than engine crashes [rust/perspective-js/test/js/expressions/vectors.spec.js:160-169]().

### Relational Joins
Perspective supports relational operations between tables via the `joins/` test suites:
- **Join Types**: Validates `inner`, `left`, `right`, and `outer` joins [rust/perspective-js/test/js/joins/inner_join.spec.ts:17-40](), [rust/perspective-js/test/js/joins/left_join.spec.ts:17-40]().
- **Reactive Joins**: Ensures that an `update()` to a source table correctly propagates through the join to all dependent views [rust/perspective-js/test/js/joins/inner_join.spec.ts:65-94]().

---

## Viewer UI Tests (`perspective-viewer`)

UI tests focus on the `<perspective-viewer>` custom element and its interaction with the browser DOM.

### Event System
The `events.spec.ts` suite validates the CustomEvent API exposed by the viewer:
- **`perspective-config-update`**: Fires when the user modifies the UI state (e.g., changing a group-by, switching a plugin, or editing the viewer title) [rust/perspective-viewer/test/js/viewer_api/events.spec.ts:39-82]().
- **Committed State**: Ensures the event detail carries the fully resolved configuration, even during complex transitions like simultaneous plugin and theme switches [rust/perspective-viewer/test/js/viewer_api/events.spec.ts:141-166]().

### DOM API and Lifecycle
The `dom.spec.ts` suite ensures the viewer handles the standard Web Component lifecycle:
- **Detached Operations**: Validates that `load()` and `restore()` can be called before the element is appended to the DOM [rust/perspective-viewer/test/js/viewer_api/dom.spec.ts:137-171]().
- **Race Conditions**: Tests that `save()` correctly reflects the state even if `load()` or `restore()` calls were not explicitly awaited by the user [rust/perspective-viewer/test/js/viewer_api/dom.spec.ts:72-134]().

---

## Snapshot Testing and Regression

Perspective uses a custom snapshot utility to prevent visual and structural regressions.

### Implementation Flow

```mermaid
sequenceDiagram
    participant Spec as "Test Spec (.spec.ts)"
    participant Page as "Playwright Page"
    participant Helper as "helpers.ts"
    participant Snap as "Snapshot File (.txt)"

    Spec->>Page: evaluate(viewer.restore(config))
    Spec->>Helper: getShadowContents(page)
    Helper->>Page: shadowRoot.innerHTML
    Page-->>Helper: raw_html
    Helper->>Helper: prettier.format(raw_html)
    Helper-->>Spec: formatted_html
    Spec->>Helper: compareContentsToSnapshot(formatted_html)
    Helper->>Snap: Match against stored baseline
```
**Sources:** [rust/perspective-viewer/test/js/helpers.ts:59-94](), [rust/perspective-viewer/test/js/helpers.ts:111-121](), [rust/perspective-viewer/test/js/viewer_api/events.spec.ts:84-86]()

### Snapshot Sanitization
To ensure snapshots are deterministic across different environments, the `compareContentsToSnapshot` utility strips dynamic styling attributes:
- Removes `style=""` attributes [rust/perspective-viewer/test/js/helpers.ts:86]().
- Removes regex-matched width/height declarations (e.g., `width: 100.5px`) that might vary due to sub-pixel rendering [rust/perspective-viewer/test/js/helpers.ts:87]().
- Formats the resulting HTML using `prettier` for readable diffs [rust/perspective-viewer/test/js/helpers.ts:89-91]().

---

## Virtual Server Testing (DuckDB)

Tests in `duckdb/` validate the "Virtual Server" architecture, where Perspective acts as a UI for an external SQL engine.
- **SQL Translation**: The `filter.spec.js` suite ensures that Perspective filter operators (e.g., `begins with`, `contains`) are correctly translated into SQL `LIKE` clauses for DuckDB [rust/perspective-js/test/js/duckdb/filter.spec.js:119-146]().
- **Negation Logic**: Validates that negated string operations (e.g., `not contains`) correctly complement the positive operations in the underlying DuckDB table [rust/perspective-js/test/js/duckdb/filter.spec.js:148-171]().

**Sources:** [rust/perspective-js/test/js/duckdb/filter.spec.js:16-32](), [rust/perspective-js/test/js/duckdb/filter.spec.js:119-146]()

---

# Page: Python Test Suites

# Python Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/how_to/javascript/events.md](docs/md/how_to/javascript/events.md)
- [docs/md/how_to/javascript/virtual_server/duckdb.md](docs/md/how_to/javascript/virtual_server/duckdb.md)
- [docs/md/how_to/python/table.md](docs/md/how_to/python/table.md)
- [docs/md/how_to/python/table_data.md](docs/md/how_to/python/table_data.md)
- [docs/md/how_to/python/virtual_server/duckdb.md](docs/md/how_to/python/virtual_server/duckdb.md)
- [packages/react/README.md](packages/react/README.md)
- [packages/viewer-datagrid/test/js/superstore.spec.ts](packages/viewer-datagrid/test/js/superstore.spec.ts)
- [rust/perspective-js/test/js/constructors/date_timezone.spec.ts](rust/perspective-js/test/js/constructors/date_timezone.spec.ts)
- [rust/perspective-python/docs/lib.md](rust/perspective-python/docs/lib.md)
- [rust/perspective-python/perspective/tests/async/test_websocket_client.py](rust/perspective-python/perspective/tests/async/test_websocket_client.py)
- [rust/perspective-python/perspective/tests/conftest.py](rust/perspective-python/perspective/tests/conftest.py)
- [rust/perspective-python/perspective/tests/multi_threaded/__init__.py](rust/perspective-python/perspective/tests/multi_threaded/__init__.py)
- [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py](rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py)
- [rust/perspective-python/perspective/tests/table/test_table_arrow.py](rust/perspective-python/perspective/tests/table/test_table_arrow.py)
- [rust/perspective-python/perspective/tests/table/test_table_datetime.py](rust/perspective-python/perspective/tests/table/test_table_datetime.py)
- [rust/perspective-python/perspective/tests/table/test_update.py](rust/perspective-python/perspective/tests/table/test_update.py)
- [rust/perspective-python/pyodide-tests/README.md](rust/perspective-python/pyodide-tests/README.md)
- [rust/perspective-python/pyodide-tests/tests/conftest.py](rust/perspective-python/pyodide-tests/tests/conftest.py)
- [rust/perspective-python/pyodide-tests/tests/test_smoke.py](rust/perspective-python/pyodide-tests/tests/test_smoke.py)
- [rust/perspective-python/requirements-pyodide.txt](rust/perspective-python/requirements-pyodide.txt)
- [rust/perspective-python/test.mjs](rust/perspective-python/test.mjs)
- [rust/perspective-server/cpp/perspective/src/cpp/date.cpp](rust/perspective-server/cpp/perspective/src/cpp/date.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/time.cpp](rust/perspective-server/cpp/perspective/src/cpp/time.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/utils.cpp](rust/perspective-server/cpp/perspective/src/cpp/utils.cpp)

</details>



## Purpose and Scope

This document describes the Python test infrastructure for Perspective, covering test organization, execution modes, and CI/CD integration. The Python test suites validate the `perspective-python` package across multiple environments including native CPython, Pyodide/WebAssembly, and JupyterLab.

## Test Organization

The Python test suites are organized into distinct locations based on the testing target:

| Test Location | Purpose | Execution Environment |
|--------------|---------|----------------------|
| `rust/perspective-python/perspective/tests/` | Native Python API tests | CPython 3.11+ |
| `rust/perspective-python/pyodide-tests/` | Pyodide/WASM tests | Browser via Playwright |
| `packages/jupyterlab/test/` | JupyterLab extension tests | JupyterLab environment |

Native tests validate core engine functionality such as Arrow loading [rust/perspective-python/perspective/tests/table/test_table_arrow.py:52-155](), data updates [rust/perspective-python/perspective/tests/table/test_update.py:24-186](), and schema inference. Pyodide tests specifically target the WebAssembly build of the Python library [rust/perspective-python/pyodide-tests/tests/test_smoke.py:13-21]().

Sources: [rust/perspective-python/test.mjs:55-66](), [rust/perspective-python/perspective/tests/table/test_table_arrow.py:52-155](), [rust/perspective-python/perspective/tests/table/test_update.py:24-186](), [rust/perspective-python/pyodide-tests/tests/test_smoke.py:13-21]()

## Test Framework and Dependencies

### Core Test Dependencies

The Python test infrastructure relies on `pytest` as the primary test runner with several plugins for specialized functionality.

```mermaid
graph TB
    pytest["pytest 8.2.2<br/>Core Test Runner"]

    subgraph "Test Plugins"
        asyncio["pytest-asyncio 0.25.3<br/>Async Test Support"]
        sugar["pytest-sugar 1.0.0<br/>Progress Display"]
        timeout["pytest-timeout 2.3.1<br/>Test Timeouts"]
    end

    subgraph "Pyodide Testing"
        playwright["pytest-playwright 0.5.2<br/>Browser Automation"]
        pyodide["pytest-pyodide 0.58.6<br/>WASM Test Harness"]
    end

    subgraph "Data Libraries"
        numpy["numpy 2.2.6"]
        pandas["pandas 2.3.0"]
        polars["polars 1.13.1"]
        pyarrow["pyarrow 21"]
        duckdb["duckdb 1.4.4"]
    end

    pytest --> asyncio
    pytest --> sugar
    pytest --> timeout
    pytest --> playwright
    pytest --> pyodide

    pytest --> numpy
    pytest --> pandas
    pytest --> polars
    pytest --> pyarrow
    pytest --> duckdb
```

**Diagram: Python Test Dependencies**

The test suite requires specific data processing libraries to validate interoperability, including `pyarrow` for Arrow stream/file loading and `pandas` for DataFrame integration. For Pyodide, `pytest-pyodide` and `pytest-playwright` are used to orchestrate tests within a browser-based Python runtime [rust/perspective-python/requirements-pyodide.txt:2-5]().

Sources: [rust/perspective-python/requirements-pyodide.txt:1-5]()

## Test Execution Architecture

### Test Runner Script

The test execution is orchestrated by `test.mjs`, which provides a unified interface for running both native and Pyodide tests.

```mermaid
flowchart TD
    Start["pnpm run test"]
    CheckEnv{"process.env.PSP_PYODIDE<br/>Set?"}

    subgraph "Native Path"
        RunNative["execFileSync('pytest', ...)<br/>Path: perspective/tests"]
        NativeArgs["-W error<br/>--timeout=300"]
    end

    subgraph "Pyodide Path"
        GetDist["getPyodideDistDir()"]
        GetWheel["getEmscriptenWheelPath()"]
        RunPyodide["execFileSync('pytest', ...)<br/>Path: pyodide-tests/"]
        PyodideArgs["--runner=playwright<br/>--runtime=chrome<br/>--timeout_method=thread"]
    end

    Start --> CheckEnv
    CheckEnv -->|No| RunNative
    RunNative --> NativeArgs

    CheckEnv -->|Yes| GetDist
    GetDist --> GetWheel
    GetWheel --> RunPyodide
    RunPyodide --> PyodideArgs
```

**Diagram: Test Execution Flow**

The script determines the execution mode by checking `process.env.PSP_PYODIDE` [rust/perspective-python/test.mjs:23](). For native tests, it targets `perspective/tests` [rust/perspective-python/test.mjs:59](). For Pyodide tests, it requires a Pyodide distribution and an Emscripten-compiled wheel [rust/perspective-python/test.mjs:24-37](), then runs pytest against `pyodide-tests/` using the Playwright runner [rust/perspective-python/test.mjs:38-54]().

Sources: [rust/perspective-python/test.mjs:13-66]()

## Pyodide/WASM Test Implementation

Pyodide tests execute Python code in a WebAssembly environment within a browser. Because the regular Python test suite does not yet fully support `pytest-pyodide`, these tests are maintained separately in `pyodide-tests/` [rust/perspective-python/test.mjs:41]().

### Test Fixtures

Pyodide tests use specialized fixtures to manage the WASM environment:

*   `psp_wheel_url`: Spawns a web server to serve the local Emscripten wheel to the browser.
*   `psp_installed`: Uses `micropip` within the Pyodide environment to install the Perspective wheel.
*   `client`: Sets up an `AsyncClient` and `AsyncServer` pair for testing async communication.

Sources: [rust/perspective-python/pyodide-tests/README.md:1-43](), [rust/perspective-python/test.mjs:38-54]()

## Native Python Test Categories

Native tests focus on the C++ engine bindings and data interoperability.

### Arrow Loading Tests
The `TestTableArrow` class validates the loading of various Arrow formats:
*   **Integer Types:** Validates `int8` through `uint64` and float types [rust/perspective-python/perspective/tests/table/test_table_arrow.py:52-70]().
*   **Date/Time Types:** Tests loading `date32` and `date64` Arrow files, ensuring correct timestamp conversion [rust/perspective-python/perspective/tests/table/test_table_arrow.py:71-126]().
*   **Dictionary Encoding:** Validates string columns with dictionary encoding [rust/perspective-python/perspective/tests/table/test_table_arrow.py:127-135]().
*   **Streams:** Tests loading Arrow data from IPC streams [rust/perspective-python/perspective/tests/table/test_table_arrow.py:139-156]().

### Data Update Tests
The `TestUpdate` class validates the `Table.update()` method:
*   **Format Support:** Tests updates via JSON, columnar dicts, and CSV strings.
*   **Indexed Updates:** Validates partial updates and row overrides when a table has an `index`.
*   **Partial Updates:** Ensures that updating a subset of columns does not affect unspecified columns for existing rows.

Sources: [rust/perspective-python/perspective/tests/table/test_table_arrow.py:33-156](), [rust/perspective-python/perspective/tests/table/test_update.py:1-186]()

### Multithreading Tests
The `TestServer` class in `test_multi_threaded.py` focuses on validating thread-safety and concurrent operations within the Python `Server` and `Table` objects [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py:24-201]().

```mermaid
graph TD
    subgraph "TestServer (rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py)"
        A["test_sync_updates_with_loop_callback_are_sync"] --> B{"Table.update() in separate thread"}
        B --> C["View.on_update() callback"]
        C --> D["Assert all updates processed synchronously"]

        E["test_concurrent_updates"] --> F{"Table.update() with asyncio.sleep()"}
        F --> G["View.on_update() callback"]
        G --> H["Assert all updates processed concurrently"]

        I["test_concurrent_updates_with_limit_tables_are_threadsafe"] --> J{"Multiple threads updating and serializing Table"}
        J --> K["Table with limit option"]
        K --> L["View.to_arrow() and View.to_json()"]
        L --> M["Assert no null values in serialized data"]

        N["test_concurrent_view_creation_on_separate_servers_are_threadsafe"] --> O{"Multiple threads creating Server, Table, View"}
        O --> P["Each thread operates on its own Server instance"]
        P --> Q["Assert no deadlocks or race conditions"]

        R["test_concurrent_view_creation_with_updates_are_threadsafe"] --> S{"One thread generating Views, another updating Table"}
        S --> T["Table.update() with random data"]
        T --> U["Table.view() with various configurations"]
        U --> V["Assert no deadlocks or race conditions"]
    end
```
**Diagram: Multithreading Test Scenarios**

Key tests include:
*   `test_sync_updates_with_loop_callback_are_sync`: Verifies that `Table.update()` calls from a separate thread, when processed via an `asyncio` loop callback, are handled synchronously [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py:25-56]().
*   `test_concurrent_updates`: Uses `asyncio.run_coroutine_threadsafe` to feed updates, ensuring concurrent updates are correctly processed [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py:58-90]().
*   `test_concurrent_updates_with_limit_tables_are_threadsafe`: Tests the thread-safety of `Table` instances with a `limit` option when subjected to concurrent updates and serialization requests (`to_arrow`, `to_json`) from multiple threads [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py:92-143]().
*   `test_concurrent_view_creation_on_separate_servers_are_threadsafe`: Ensures that creating `Server`, `Table`, and `View` objects concurrently in different threads does not lead to race conditions [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py:144-161]().
*   `test_concurrent_view_creation_with_updates_are_threadsafe`: Validates thread-safety when one thread continuously updates a `Table` while another thread concurrently creates `View` objects [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py:162-201]().

Sources: [rust/perspective-python/perspective/tests/multi_threaded/test_multi_threaded.py:24-201]()

## Running Tests Locally

### Native Tests
To run native tests, ensure the Python package is built and installed, then execute:
```bash
# From rust/perspective-python
pnpm run test
```
This executes `pytest perspective/tests` with a 300-second timeout [rust/perspective-python/test.mjs:56-65]().

### Pyodide Tests
Pyodide tests require a specific setup:
1.  Build the Pyodide wheel: `PSP_BUILD_WHEEL=1 pnpm run build`.
2.  Install Pyodide distribution: `pnpm -w run install_pyodide`.
3.  Run with the environment variable:
```bash
PSP_PYODIDE=1 pnpm run test
```
This triggers the Playwright-based runner targeting `pyodide-tests/` [rust/perspective-python/test.mjs:38-54]().

Sources: [rust/perspective-python/test.mjs:13-66](), [rust/perspective-python/pyodide-tests/README.md:1-43]()

---

# Page: Benchmarking

# 11.4. Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/explanation/join.md](docs/md/explanation/join.md)
- [docs/md/explanation/join/join_types.md](docs/md/explanation/join/join_types.md)
- [docs/md/explanation/join/options.md](docs/md/explanation/join/options.md)
- [docs/md/explanation/join/reactivity.md](docs/md/explanation/join/reactivity.md)
- [docs/md/how_to/javascript/join.md](docs/md/how_to/javascript/join.md)
- [docs/md/how_to/python/join.md](docs/md/how_to/python/join.md)
- [docs/md/how_to/rust.md](docs/md/how_to/rust.md)
- [tools/bench/basic_suite.mjs](tools/bench/basic_suite.mjs)
- [tools/bench/cross_platform_suite.mjs](tools/bench/cross_platform_suite.mjs)
- [tools/bench/package.json](tools/bench/package.json)
- [tools/bench/puppeteer_suite.mjs](tools/bench/puppeteer_suite.mjs)
- [tools/scripts/bench.mjs](tools/scripts/bench.mjs)

</details>



This page documents the benchmarking infrastructure within the Perspective monorepo, located primarily in the `tools/bench/` directory. It covers the structure of benchmark suites, the use of Puppeteer for browser-based performance measurement, and the methodology for collecting and analyzing performance data. The infrastructure is designed to track performance regressions and improvements across different versions of the Perspective library by comparing the current workspace build against historical versions published to NPM.

## Benchmark Suites

The benchmarking system uses a modular approach, defining suites for various aspects of the Perspective library. These suites are designed to be cross-platform, meaning they can be executed in Node.js, browser environments (via Puppeteer), and even Python.

The core benchmark logic is defined in `cross_platform_suite.mjs`. This file exports several asynchronous functions, each representing a distinct benchmark suite:
*   `table_suite`: Benchmarks operations related to `Table` creation and updates. [tools/bench/cross_platform_suite.mjs:210]()
*   `view_suite`: Benchmarks operations on `View` objects, such as creating views with different pivots, sorts, and filters. [tools/bench/cross_platform_suite.mjs:210]()
*   `to_data_suite`: Benchmarks the performance of `to_json()`, `to_arrow()`, `to_columns()`, and `to_csv()`. [tools/bench/cross_platform_suite.mjs:150-208]()
*   `join_suite`: Benchmarks the `perspective.join()` operation, including reactive updates. [tools/bench/cross_platform_suite.mjs:19-61]()
*   `window_suite`: Benchmarks the performance of window functions, specifically testing `cumsum` and `sma20` aggregates, as well as incremental window index maintenance during `table.update()`. [tools/bench/cross_platform_suite.mjs:63-148]()

These suites accept a `perspective` client object and `metadata` (containing version information). They use the `benchmark` utility to wrap test logic with `before_all`, `after_all`, `before`, and `after` hooks to ensure clean state between runs. [tools/bench/cross_platform_suite.mjs:13-17]()

Sources:
*   [tools/bench/cross_platform_suite.mjs:19-208]()
*   [docs/md/explanation/join.md:1-12]()
*   [docs/md/how_to/javascript/join.md:1-30]()

## Benchmark Runners

Perspective's benchmarking infrastructure includes specialized runners for different targets. Both runners execute the same `cross_platform_suite.mjs` benchmarks but adapt to their respective execution contexts.

### Node.js Runner (`basic_suite.mjs`)

The `basic_suite.mjs` script runs benchmarks in a Node.js environment. It benchmarks the current workspace version (`@perspective-dev/client`) against a list of historical versions defined in `tools/bench/package.json`.

The `VERSIONS` list is dynamically generated by reading the `dependencies` field of the benchmark package, which contains aliases to various NPM versions of Perspective (e.g., `perspective-5-1-0`). [tools/bench/basic_suite.mjs:30-33](), [tools/bench/package.json:33-65]()

The `perspective_bench.suite()` function orchestrates the execution, importing each version and calling the suite functions. [tools/bench/basic_suite.mjs:36-76]() It also provides a `globalThis.__SEND__` hook to pass data to the parent process. [tools/bench/basic_suite.mjs:68]()

```mermaid
graph TD
    A["tools/scripts/bench.mjs"] -- "scope includes 'client'" --> B["tools/bench/basic_suite.mjs"]
    B --> C["perspective_bench.suite()"]
    C --> D["VERSIONS (from package.json dependencies)"]
    D --> E["Loop: import(version_path)"]
    E --> F["all_benchmarks.table_suite()"]
    E --> G["all_benchmarks.view_suite()"]
    E --> H["all_benchmarks.to_data_suite()"]
    E --> I["all_benchmarks.join_suite()"]
    E --> J["all_benchmarks.window_suite()"]
    F & G & H & I & J --> K["process.send(stats)"]
    K --> L["dist/benchmark-js.arrow"]
```
**Diagram 1: Node.js Benchmark Flow**

Sources:
*   [tools/bench/basic_suite.mjs:30-76]()
*   [tools/bench/package.json:33-65]()
*   [tools/scripts/bench.mjs:25-26]()

### Puppeteer-based Runner (`puppeteer_suite.mjs`)

The `puppeteer_suite.mjs` script performs browser-based benchmarking. It uses Puppeteer to launch a headless Chrome instance, navigating to a local server to execute benchmarks within a real browser environment. [tools/bench/puppeteer_suite.mjs:41-47]()

Inside the browser context via `page.evaluate()`, the runner:
1.  Imports the Perspective library from the ESM distribution (e.g., `perspective.inline.js`). [tools/bench/puppeteer_suite.mjs:52-54]()
2.  Initializes a Perspective worker. [tools/bench/puppeteer_suite.mjs:68]()
3.  Executes the suites from `cross_platform_suite.mjs`. [tools/bench/puppeteer_suite.mjs:69]()
4.  Captures results via `window.__SEND__` and passes them back to the Node.js process. [tools/bench/puppeteer_suite.mjs:64-66](), [tools/bench/puppeteer_suite.mjs:75-77]()

```mermaid
graph TD
    A["tools/scripts/bench.mjs"] -- "scope includes 'viewer-charts'" --> B["tools/bench/puppeteer_suite.mjs"]
    B --> C["puppeteer.launch()"]
    C --> D["page.goto('http://localhost:8081/empty.html')"]
    D --> E["page.evaluate()"]
    subgraph "Browser Context"
        E --> F["import perspective.inline.js"]
        F --> G["perspective.worker()"]
        G --> H["cross_platform_suite.mjs suites"]
        H --> I["window.__SEND__(stats)"]
    end
    I --> J["process.send() to parent"]
    J --> K["dist/benchmark-js.arrow"]
```
**Diagram 2: Puppeteer Benchmark Flow**

Sources:
*   [tools/bench/puppeteer_suite.mjs:35-86]()
*   [tools/scripts/bench.mjs:21-24]()

## Performance Measurement Methodology

The benchmarking infrastructure relies on a standardized methodology to ensure results are reproducible and comparable across environments.

### Orchestration and Scope
The `tools/scripts/bench.mjs` script acts as the entry point. It uses the `get_scope()` utility to determine which benchmarks to run based on the `.perspectiverc` configuration:
*   `viewer-charts` scope triggers `bench_charts` (Puppeteer). [tools/scripts/bench.mjs:22]()
*   `client` scope triggers `bench_js` (Node.js). [tools/scripts/bench.mjs:26]()
*   `python` scope triggers `bench_python`. [tools/scripts/bench.mjs:28]()

### Execution Environment
All benchmarks are executed using Node.js with the `--experimental-wasm-memory64` flag to support large-memory WebAssembly modules. [tools/bench/package.json:17-20]()

### Data Collection and Persistence
Results are collected as `obs_records` (observation records) and `stats`. [tools/bench/puppeteer_suite.mjs:75]() These are serialized into an Apache Arrow file located at `dist/benchmark-js.arrow`. [tools/bench/basic_suite.mjs:39]() This format allows for efficient downstream analysis of performance trends across the library's history.

Sources:
*   [tools/scripts/bench.mjs:13-31]()
*   [tools/bench/package.json:17-20]()
*   [tools/bench/basic_suite.mjs:39-40]()

---

# Page: Examples and Documentation

# Examples and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/FAQ.md](docs/md/FAQ.md)
- [docs/md/SUMMARY.md](docs/md/SUMMARY.md)
- [docs/md/explanation/view/config/windows.md](docs/md/explanation/view/config/windows.md)
- [docs/md/explanation/virtual_servers.md](docs/md/explanation/virtual_servers.md)
- [docs/md/how_to/python/virtual_server.md](docs/md/how_to/python/virtual_server.md)
- [docs/md/how_to/python/virtual_server/custom.md](docs/md/how_to/python/virtual_server/custom.md)
- [docs/md/how_to/python/virtual_server/postgres.md](docs/md/how_to/python/virtual_server/postgres.md)
- [examples/esbuild-remote/package.json](examples/esbuild-remote/package.json)
- [examples/python-postgres-virtual/index.html](examples/python-postgres-virtual/index.html)
- [examples/python-postgres-virtual/package.json](examples/python-postgres-virtual/package.json)
- [examples/python-postgres-virtual/server.py](examples/python-postgres-virtual/server.py)
- [examples/react-example/package.json](examples/react-example/package.json)

</details>



This page documents the example applications and documentation infrastructure in the Perspective repository. Examples demonstrate integration patterns and usage scenarios, while the documentation system provides comprehensive API references and user guides.

For information about building and testing the repository, see [Build and CI/CD](#10). For development workflow and tooling, see [Development Workflow](#4.4).

---

## Purpose and Scope

The Perspective repository includes two primary systems for user education:

1.  **Example Applications** (`examples/` directory) - Working demonstrations of various integration patterns, deployment modes, and feature usage.
2.  **Documentation Site** (`docs/` directory) - Docusaurus-based static site with API documentation, user guides, and interactive demos.

This page covers the structure, purpose, and maintenance of both systems.

---

## Example Applications Overview

The repository contains multiple example applications demonstrating different use cases and integration patterns. These are located in the `examples/` directory and configured as pnpm workspace members. Each example is a self-contained application with its own `package.json` and build configuration.

### Workspace Configuration and Dependencies
Examples use the workspace protocol (`workspace:`) to reference local Perspective packages such as `@perspective-dev/client`, `@perspective-dev/viewer`, and plugins. This ensures that examples always run against the current version of the code in the monorepo.

```mermaid
graph LR
    subgraph "Example App [examples/react-example]"
        Pkg["package.json"]
        Build["build.js"]
    end

    subgraph "Monorepo Packages"
        Client["@perspective-dev/client"]
        Viewer["@perspective-dev/viewer"]
        React["@perspective-dev/react"]
    end

    Pkg -- "workspace:" --> Client
    Pkg -- "workspace:" --> Viewer
    Pkg -- "workspace:" --> React
    Build -- "esbuild" --> Dist["dist/index.js"]
```

**Sources:** [examples/react-example/package.json:13-18](), [examples/esbuild-remote/package.json:11-15]()

---

## Integration Patterns in Examples

The `examples/` directory showcases specific architectural patterns:

*   **Remote Streaming**: The `esbuild-remote` example demonstrates a client and server streaming data via Apache Arrow over WebSockets [examples/esbuild-remote/package.json:5-7]().
*   **Framework Integration**: The `react-example` shows how to use `@perspective-dev/react` and initialize the WASM environment [examples/react-example/package.json:5-18]().
*   **Virtual Servers**: Examples like `python-postgres-virtual` demonstrate connecting the viewer to a backend database (PostgreSQL) where queries are executed natively rather than in Perspective's engine [examples/python-postgres-virtual/package.json:5-8]().

### Virtual Server Example Architecture
The following diagram maps the Python-based virtual server example to its code components.

```mermaid
graph TD
    subgraph "Client [examples/python-postgres-virtual/index.html]"
        WebC["perspective-viewer"]
        ClientJS["perspective.js"]
    end

    subgraph "Server [examples/python-postgres-virtual/server.py]"
        Tornado["PerspectiveTornadoHandler"]
        VS["PostgresVirtualServer"]
        DB["psycopg / PostgreSQL"]
    end

    ClientJS -- "WebSocket (ws://...)" --> Tornado
    Tornado -- "handle_request" --> VS
    VS -- "SQL Query" --> DB
```

**Sources:** [examples/python-postgres-virtual/server.py:89-111](), [examples/python-postgres-virtual/index.html:15-27]()

---

## Documentation Site

The documentation site is built with Docusaurus and organized in the `docs/md` directory. The structure is defined by `SUMMARY.md`, which categorizes content into Concepts, Language-specific guides (JS, Python, Rust), and API References.

### Documentation Content Organization
The site covers core engine concepts like `Table` and `View`, as well as advanced features like `Join` and `Virtual Servers`.

| Section | Key Files / Topics |
| :--- | :--- |
| **Concepts** | Data Architecture, `Table` operations, `View` querying [docs/md/SUMMARY.md:7-30]() |
| **JavaScript** | Bundler integration (Vite/Webpack), WebWorkers, React component [docs/md/SUMMARY.md:33-53]() |
| **Python** | Pandas/Polars integration, `PerspectiveWidget`, Tornado/Starlette handlers [docs/md/SUMMARY.md:57-71]() |
| **Virtual Servers** | DuckDB, ClickHouse, PostgreSQL, and Custom implementations [docs/md/SUMMARY.md:49-52](), [docs/md/how_to/python/virtual_server.md:1-22]() |

**Sources:** [docs/md/SUMMARY.md:1-87](), [docs/md/FAQ.md:1-118]()

---

## API Documentation Generation

Perspective generates comprehensive API documentation from source code across multiple languages.

*   **TypeScript/JS**: Generated for `@perspective-dev/client` and `@perspective-dev/viewer`.
*   **Python**: Documented via docstrings and integrated into the site, covering `Table`, `View`, and `VirtualServerHandler` [docs/md/how_to/python/virtual_server/custom.md:13-64]().
*   **Rust**: Documentation for the underlying crates is typically managed via `cargo doc`.

### Documentation as Code
The project uses its own configuration types to drive documentation. For example, the `get_features()` method in virtual servers serves as a form of self-documentation for what a backend supports (e.g., `group_by`, `split_by`, `filter_ops`) [docs/md/explanation/virtual_servers.md:71-85]().

**Sources:** [docs/md/api_reference.md:1-3](), [docs/md/how_to/python/virtual_server/custom.md:24-37]()

---

## Contributing to Documentation

Contributors are expected to maintain the `docs/md` directory. For FAQ updates, common issues like Python installation failures on specific platforms or bundler-specific WASM loading issues are documented in `FAQ.md`.

**Sources:** [docs/md/FAQ.md:5-29](), [docs/md/FAQ.md:64-75]()

For more details, see the child pages:
*   [Example Applications](#12.1) — Details on blocks, webpack, and server integration patterns.
*   [Documentation Site](#12.2) — Docusaurus structure, plugins, and contribution workflows.
*   [API Documentation Generation](#12.3) — Technical details on how TypeScript, Python, and Rust docs are built.

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/esbuild-remote/package.json](examples/esbuild-remote/package.json)
- [examples/python-tornado-streaming/index.html](examples/python-tornado-streaming/index.html)
- [examples/python-tornado/client_server_editing.html](examples/python-tornado/client_server_editing.html)
- [examples/python-tornado/index.html](examples/python-tornado/index.html)
- [examples/python-tornado/server_mode.html](examples/python-tornado/server_mode.html)
- [examples/react-example/package.json](examples/react-example/package.json)
- [examples/rust-axum/src/main.rs](examples/rust-axum/src/main.rs)
- [examples/vite-example/package.json](examples/vite-example/package.json)
- [rust/perspective/src/lib.rs](rust/perspective/src/lib.rs)
- [rust/perspective/src/virtual_server.rs](rust/perspective/src/virtual_server.rs)

</details>



This document describes the example applications included in the Perspective repository that demonstrate various features, integration patterns, and use cases. These examples serve as both documentation and starting points for implementing Perspective in different contexts.

## Purpose and Scope

The examples directory contains standalone applications demonstrating Perspective's capabilities across different deployment scenarios, data sources, and visualization techniques. Each example is a complete, runnable application that showcases specific features or integration patterns. These examples are designed to be:

- **Self-contained**: Each example can run independently with minimal dependencies.
- **Educational**: Demonstrates best practices and common patterns.
- **Interactive**: Provides live, modifiable demonstrations of Perspective features.
- **Production-ready starting points**: Can be adapted for real-world applications.

## Example Organization

The examples are organized in the repository under two primary structures: the `examples/blocks/` directory for interactive demonstrations, and additional directories for integration pattern examples.

```mermaid
graph TB
    subgraph "Repository Structure"
        ExamplesRoot["examples/"]
        Blocks["examples/blocks/"]
        Vite["examples/vite-example/"]
        React["examples/react-example/"]
        Esbuild["examples/esbuild-remote/"]
        RustAxum["examples/rust-axum/"]
        PythonTornado["examples/python-tornado/"]
    end
    
    subgraph "Blocks Structure"
        ExamplesJS["index.mjs<br/>LOCAL_EXAMPLES array"]
        SrcDir["src/"]
        IndividualExamples["Individual Example Dirs<br/>editable/, market/, etc."]
    end
    
    subgraph "Example Components"
        HTML["index.html<br/>Main HTML file"]
        JS["market.js<br/>Logic file"]
        Package["package.json<br/>Dependencies"]
    end
    
    ExamplesRoot --> Blocks
    ExamplesRoot --> Vite
    ExamplesRoot --> React
    ExamplesRoot --> Esbuild
    ExamplesRoot --> RustAxum
    ExamplesRoot --> PythonTornado
    
    Blocks --> ExamplesJS
    Blocks --> SrcDir
    SrcDir --> IndividualExamples
    
    IndividualExamples --> HTML
    IndividualExamples --> JS
    IndividualExamples --> Package
```

**Sources:** [examples/blocks/index.mjs:49-88](), [examples/vite-example/package.json:1-20](), [examples/react-example/package.json:1-29](), [examples/esbuild-remote/package.json:1-21](), [examples/rust-axum/src/main.rs:1-91]()

## Client-Server and Distributed Patterns

Perspective supports complex data synchronization patterns between clients (browsers) and servers (Python or Rust).

### Python Tornado Examples
The Python examples demonstrate two primary modes of operation:
1. **Server Mode**: The browser client acts as a proxy to a `Table` hosted on the Python server. All operations (viewing, filtering, sorting) are executed on the server [examples/python-tornado-streaming/index.html:34-42]().
2. **Distributed/Editing Mode**: Synchronizes state between a local `Table` in the browser (running in WASM) and a remote `Table` on the server. This allows for collaborative editing where client edits are forwarded to the server and propagated to other clients [examples/python-tornado/client_server_editing.html:34-42]().

```mermaid
graph LR
    subgraph "Client (Browser/WASM)"
        Viewer["perspective-viewer"]
        ClientTable["Table (Indexed)"]
        ClientView["View"]
        EditPort["Client Edit Port"]
    end

    subgraph "Server (Python/Rust)"
        ServerTable["Table (Source)"]
        ServerView["View"]
        ServerPort["Server Port"]
    end

    Viewer -- "load()" --> ClientTable
    ClientView -- "on_update(EditPort)" --> ServerTable
    ServerView -- "on_update()" --> ClientTable
    ServerTable -- "update()" --> ServerView
```

**Sources:** [examples/python-tornado/client_server_editing.html:43-97](), [examples/python-tornado-streaming/index.html:32-46]()

### Rust Axum Integration
The `rust-axum` example demonstrates hosting a Perspective `Server` within a Rust web application. It uses the `perspective::axum::websocket_handler()` to bridge WebSocket connections to the Perspective engine [examples/rust-axum/src/main.rs:67]().

Key entities in the Rust example:
- `perspective::server::Server`: The central engine instance [examples/rust-axum/src/main.rs:87]().
- `perspective::client::TableInitOptions`: Used to name and configure the hosted table [examples/rust-axum/src/main.rs:51-53]().
- `axum::Router`: Configures the `/ws` route for Perspective communication [examples/rust-axum/src/main.rs:65-70]().

**Sources:** [examples/rust-axum/src/main.rs:45-56](), [examples/rust-axum/src/main.rs:62-79](), [rust/perspective/src/lib.rs:22-44]()

## Virtual Server Patterns

Virtual Servers allow Perspective to interface with external data sources like DuckDB or Polars. The Rust implementation provides a `VirtualServer` processor and a `VirtualServerHandler` trait for implementing custom backends.

```mermaid
graph TD
    subgraph "Virtual Server Flow"
        WS["axum::extract::ws::WebSocket"]
        Handler["VirtualServerHandler (Impl)"]
        Processor["perspective_client::virtual_server::VirtualServer"]
        Loop["process_message_loop"]
    end

    WS -- "Binary Request" --> Loop
    Loop -- "handle_request()" --> Processor
    Processor -- "Query" --> Handler
    Handler -- "Result" --> Processor
    Processor -- "Binary Response" --> WS
```

**Sources:** [rust/perspective/src/virtual_server.rs:28-49](), [rust/perspective/src/virtual_server.rs:60-79]()

## Build System and Framework Examples

### React
The `react-example` demonstrates the use of `@perspective-dev/react` and `@perspective-dev/viewer`. It uses `esbuild` for bundling and imports `react` and `react-dom` [examples/react-example/package.json:13-21](). The application is typically served via `http-server` after a build step [examples/react-example/package.json:9]().

### Modern Bundlers
- **Vite**: The `vite-example` shows a standard Vite configuration for a Perspective project, importing `@perspective-dev/client` and plugins [examples/vite-example/package.json:10-16]().
- **Esbuild Remote**: Demonstrates a "client-server" architecture where two Perspective instances stream data via Apache Arrow over WebSockets [examples/esbuild-remote/package.json:5]().

## Running Examples Locally

Examples can be run using the monorepo's unified development commands.

1. **Python Examples**: Navigate to the directory and run `npm start`, which executes the Python server.
2. **Rust Examples**: The `rust-axum` example is a standard Cargo project that can be run with `cargo run`.
3. **Bundled Examples**: Run `npm run build` followed by `npm start` to bundle and serve via `http-server` [examples/react-example/package.json:7-10]().

**Sources:** [examples/react-example/package.json:7-10](), [examples/esbuild-remote/package.json:6-8](), [examples/vite-example/package.json:6-9]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/FAQ.md](docs/md/FAQ.md)
- [docs/md/SUMMARY.md](docs/md/SUMMARY.md)
- [docs/md/explanation/view/config/windows.md](docs/md/explanation/view/config/windows.md)
- [docs/md/explanation/virtual_servers.md](docs/md/explanation/virtual_servers.md)
- [docs/md/how_to/python/virtual_server.md](docs/md/how_to/python/virtual_server.md)
- [docs/md/how_to/python/virtual_server/custom.md](docs/md/how_to/python/virtual_server/custom.md)
- [docs/md/how_to/python/virtual_server/postgres.md](docs/md/how_to/python/virtual_server/postgres.md)
- [docs/src/data/projects/blocks.ts](docs/src/data/projects/blocks.ts)
- [docs/src/data/projects/dashboards.ts](docs/src/data/projects/dashboards.ts)
- [docs/src/data/projects/market_layouts.json](docs/src/data/projects/market_layouts.json)
- [examples/python-postgres-virtual/index.html](examples/python-postgres-virtual/index.html)
- [examples/python-postgres-virtual/package.json](examples/python-postgres-virtual/package.json)
- [examples/python-postgres-virtual/server.py](examples/python-postgres-virtual/server.py)
- [rust/metadata/main.rs](rust/metadata/main.rs)
- [rust/perspective-server/cmake/modules/FindInstallDependency.cmake](rust/perspective-server/cmake/modules/FindInstallDependency.cmake)
- [tools/bench/python_suite.mjs](tools/bench/python_suite.mjs)

</details>



Perspective's documentation is built using [Docusaurus](https://docusaurus.io/), a static site generator that creates an interactive documentation website. The documentation site is located in the `docs/` directory of the monorepo and is deployed to [https://perspective-dev.github.io/](https://perspective-dev.github.io/).

## Documentation Site Structure

The documentation site consists of several key components organized within the `docs/` directory. It integrates static Markdown content with dynamic example loading and generated API references.

Title: Documentation Site Directory Structure
```mermaid
graph TB
    docsRoot["docs/"]
    
    subgraph "Source Content"
        src["src/<br/>React Components"]
        static["static/<br/>Static Assets"]
        docsPages["docs/md/<br/>Markdown Pages"]
    end
    
    subgraph "Configuration"
        docusaurusConfig["docusaurus.config.js<br/>Main Configuration"]
        packageJson["package.json<br/>Build Scripts"]
    end
    
    subgraph "Build Outputs"
        docusaurusCache["\.docusaurus/<br/>Build Cache"]
        buildDir["dist/<br/>Static Site Output"]
        blocksDir["static/blocks/<br/>Example Files"]
    end
    
    docsRoot --> src
    docsRoot --> static
    docsRoot --> docsPages
    docsRoot --> docusaurusConfig
    docsRoot --> packageJson
    
    docusaurusConfig -.->|generates| docusaurusCache
    docusaurusConfig -.->|generates| buildDir
```
Sources: [docs/md/SUMMARY.md:1-84](), [docs/src/data/projects/blocks.ts:28-42]()

### Key Directories and Files

| Directory/File | Purpose |
|:---|:---|
| `docs/md/` | Primary documentation content in Markdown format, organized by Concepts, Language Guides, and Tutorials. |
| `docs/md/SUMMARY.md` | The navigation tree and table of contents for the documentation site [docs/md/SUMMARY.md:1-84](). |
| `docs/src/data/` | Dynamic data for documentation examples, including project definitions like `SUPERSTORE` and `MOVIES` [docs/src/data/projects/blocks.ts:28-42](). |
| `rust/metadata/main.rs` | Generates documentation artifacts, such as `expression_gen.md` for ExprTK extensions [rust/metadata/main.rs:88-102](). |

Sources: [docs/md/SUMMARY.md:1-84](), [rust/metadata/main.rs:15-27](), [docs/src/data/projects/blocks.ts:28-42]()

## Content Organization

The documentation content is structured into logical sections defined in the `SUMMARY.md` file, which serves as the manifest for the site's sidebar.

### Summary Manifest Structure
* **Concepts**: High-level explanations of Perspective's architecture, `Table`, `View`, and `Join` mechanics [docs/md/SUMMARY.md:5-29]().
* **Language Guides**: Platform-specific documentation for JavaScript, Python, and Rust [docs/md/SUMMARY.md:31-75]().
* **Virtual Servers**: Documentation for connecting to external data sources like DuckDB, ClickHouse, and PostgreSQL [docs/md/SUMMARY.md:49-52](), [docs/md/SUMMARY.md:66-71]().
* **API Reference**: Links to generated documentation for various language bindings [docs/md/SUMMARY.md:81-84]().

Sources: [docs/md/SUMMARY.md:1-87]()

## Metadata and API Generation

A significant portion of the documentation is automatically generated from the source code to ensure synchronization between the implementation and the docs.

The `metadata` binary in the Rust layer is responsible for generating TypeScript type bindings and expression engine documentation.

* **ExprTK Extensions**: The function `generate_exprtk_docs` iterates over `perspective_client::config::COMPLETIONS` to generate `expression_gen.md` [rust/metadata/main.rs:88-102]().
* **Type Bindings**: `generate_type_bindings_viewer` and `generate_type_bindings_js` export Rust structs to TypeScript using `ts-rs`, ensuring that `ViewerConfig` and `ViewConfig` types are consistent across the stack [rust/metadata/main.rs:48-86](), [rust/metadata/main.rs:105-123]().

Title: Metadata Generation Flow
```mermaid
graph TD
    rustCore["Rust Source Code"]
    metaBin["rust/metadata/main.rs"]
    exprGen["expression_gen.md"]
    tsRS["TypeScript Bindings (ts-rs)"]
    docsSite["Documentation Site"]

    rustCore --> metaBin
    metaBin -->|generate_exprtk_docs| exprGen
    metaBin -->|generate_type_bindings| tsRS
    exprGen --> docsSite
    tsRS --> docsSite
```
Sources: [rust/metadata/main.rs:15-27](), [rust/metadata/main.rs:141-147]()

## Virtual Server Documentation

The documentation site provides extensive guides on "Virtual Servers," which allow Perspective to query external databases without loading data into memory [docs/md/explanation/virtual_servers.md:3-7]().

### Built-in Implementation Docs
The site includes specific "How-To" guides for:
* **DuckDB**: Browser (WASM) and Python usage [docs/md/how_to/python/virtual_server.md:12-13]().
* **ClickHouse**: Remote server querying [docs/md/how_to/python/virtual_server.md:14-15]().
* **Polars**: In-memory DataFrame integration [docs/md/how_to/python/virtual_server.md:16-17]().
* **PostgreSQL**: Querying Postgres 16+ via `psycopg` [docs/md/how_to/python/virtual_server.md:18-19]().

### Custom Implementations
Developers can implement their own handlers by subclassing `VirtualServerHandler` [docs/md/how_to/python/virtual_server/custom.md:3-6](). The documentation defines the required interface methods such as `get_hosted_tables`, `table_schema`, and `view_get_data` [docs/md/how_to/python/virtual_server/custom.md:17-64]().

Sources: [docs/md/explanation/virtual_servers.md:1-85](), [docs/md/how_to/python/virtual_server.md:1-22](), [docs/md/how_to/python/virtual_server/custom.md:1-120]()

## Development Workflow

### Local Development
To run the documentation site locally for testing:
1. Ensure the project is built, as some documentation relies on generated assets from the Rust metadata tool [rust/metadata/main.rs:26-27]().
2. Navigate to the `docs/` directory.
3. Run `pnpm start` to launch the Docusaurus development server.

### Examples and Projects
The documentation includes interactive examples defined in `docs/src/data/projects/`. These files specify data sources (e.g., `superstore.lz4.arrow`) and initial `ViewerConfig` layouts [docs/src/data/projects/blocks.ts:28-64]().

Title: Example Project Data Structure
| Entity | Code Reference | Description |
|:---|:---|:---|
| `ProjectSource` | [docs/src/data/projects/types.js]() | Defines the URL, format, and engine for data [docs/src/data/projects/blocks.ts:28-34](). |
| `Project` | [docs/src/data/projects/types.js]() | Combines a source with a workspace layout [docs/src/data/projects/blocks.ts:44-64](). |
| `SUPERSTORE` | [docs/src/data/projects/blocks.ts:28-34]() | Standard sample dataset configuration. |

Sources: [docs/src/data/projects/blocks.ts:1-174](), [rust/metadata/main.rs:141-147]()

---

# Page: API Documentation Generation

# API Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/FAQ.md](docs/md/FAQ.md)
- [docs/md/SUMMARY.md](docs/md/SUMMARY.md)
- [docs/md/explanation/view/config/windows.md](docs/md/explanation/view/config/windows.md)
- [docs/md/explanation/virtual_servers.md](docs/md/explanation/virtual_servers.md)
- [docs/md/how_to/python/table.md](docs/md/how_to/python/table.md)
- [docs/md/how_to/python/virtual_server.md](docs/md/how_to/python/virtual_server.md)
- [docs/md/how_to/python/virtual_server/custom.md](docs/md/how_to/python/virtual_server/custom.md)
- [docs/md/how_to/python/virtual_server/postgres.md](docs/md/how_to/python/virtual_server/postgres.md)
- [examples/python-postgres-virtual/index.html](examples/python-postgres-virtual/index.html)
- [examples/python-postgres-virtual/package.json](examples/python-postgres-virtual/package.json)
- [examples/python-postgres-virtual/server.py](examples/python-postgres-virtual/server.py)
- [rust/perspective-js/test/js/constructors/date_timezone.spec.ts](rust/perspective-js/test/js/constructors/date_timezone.spec.ts)
- [rust/perspective-python/docs/lib.md](rust/perspective-python/docs/lib.md)
- [rust/perspective-python/perspective/tests/conftest.py](rust/perspective-python/perspective/tests/conftest.py)
- [rust/perspective-python/perspective/tests/table/test_table_datetime.py](rust/perspective-python/perspective/tests/table/test_table_datetime.py)
- [rust/perspective-server/cpp/perspective/src/cpp/date.cpp](rust/perspective-server/cpp/perspective/src/cpp/date.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/time.cpp](rust/perspective-server/cpp/perspective/src/cpp/time.cpp)
- [rust/perspective-server/cpp/perspective/src/cpp/utils.cpp](rust/perspective-server/cpp/perspective/src/cpp/utils.cpp)

</details>



## Purpose and Scope

This page documents how API documentation is automatically generated from TypeScript, Python, and Rust source code in the Perspective monorepo. The documentation generation process produces reference materials that are integrated into the main documentation site. For information about the documentation site structure and content authoring, see [Documentation Site](#12.2).

## Documentation Architecture Overview

Perspective's documentation is unified via a Docusaurus-based site [docs/md/SUMMARY.md:81-83](). The architecture bridges three distinct language ecosystems, each utilizing native tooling to extract API signatures and docstrings.

```mermaid
graph TB
    subgraph "Natural Language Space (Documentation)"
        DocsRS["docs.rs<br/>Rust Crate Docs"]
        Docusaurus["Docusaurus Site<br/>api_reference.md"]
        MDDocs["Markdown Explanations<br/>docs/md/explanation/"]
    end
    
    subgraph "Code Entity Space"
        TSSource["TypeScript Sources<br/>packages/*/src"]
        PySource["Python Bindings<br/>rust/perspective-python/perspective"]
        RustSource["Rust Crates<br/>rust/perspective-*"]
        CppEngine["C++ Core<br/>rust/perspective-server/cpp"]
    end
    
    subgraph "Extraction Layer"
        TypeDoc["TypeDoc"]
        PyDoc["Sphinx/Docstrings"]
        CargoDoc["cargo doc"]
    end

    TSSource -- "extracts" --> TypeDoc
    PySource -- "extracts" --> PyDoc
    RustSource -- "extracts" --> CargoDoc
    
    TypeDoc -- "generates" --> Docusaurus
    PyDoc -- "generates" --> Docusaurus
    CargoDoc -- "publishes" --> DocsRS
    MDDocs -- "references" --> Docusaurus
```

**Documentation Data Flow**

Sources: [docs/md/SUMMARY.md:81-83](), [rust/perspective-python/docs/lib.md:1-7]()

---

## TypeScript API Documentation

### TypeDoc Integration

TypeScript packages generate API documentation using TypeDoc, which extracts documentation from JSDoc comments and TypeScript type definitions. The `@perspective-dev/viewer` package includes a dedicated documentation script for generating its TypeScript API documentation [rust/perspective-viewer/package.json:33]().

### Key TypeScript Packages with Generated Docs

| Package | Location | Primary API Surface |
|---------|----------|---------------------|
| `@perspective-dev/viewer` | [rust/perspective-viewer/]() | `HTMLPerspectiveViewerElement` custom element API |

TypeDoc is specified as a development dependency in packages that generate API documentation [rust/perspective-viewer/package.json:51]().

Sources: [rust/perspective-viewer/package.json:33](), [rust/perspective-viewer/package.json:51]()

---

## Python API Documentation

The Python API documentation is derived from the `perspective-python` package. This package provides high-level bindings for the Perspective engine, including support for data science libraries like `pandas` and `polars` [rust/perspective-python/docs/lib.md:21-27]().

### Python Documentation Sources

The Python API documentation covers several key areas:
- **Core Engine Classes**: `perspective.Server` [rust/perspective-python/docs/lib.md:51](), `perspective.Table` [rust/perspective-python/docs/lib.md:95](), and `perspective.View` [rust/perspective-python/docs/lib.md:128]().
- **Web Framework Handlers**: Integration for `Tornado`, `Starlette`, `FastAPI`, and `AIOHTTP` [rust/perspective-python/docs/lib.md:54-62]().
- **Virtual Servers**: Documentation for connecting to external databases like `DuckDB`, `ClickHouse`, `PostgreSQL`, and `Polars` [docs/md/how_to/python/virtual_server.md:10-19]().

### Documentation Extraction Logic

Python documentation is generated from docstrings following standard Python documentation conventions. The documentation includes detailed information on time zone handling, where naive `datetime` objects are treated as UTC [docs/md/how_to/python/table.md:72-81]().

```mermaid
graph LR
    subgraph "perspective-python Entities"
        ServerClass["class Server"]
        TableClass["class Table"]
        ViewClass["class View"]
        VSHandler["class VirtualServerHandler"]
    end

    subgraph "Documentation Output"
        TableAPI["Table API Reference<br/>loading_data.md"]
        ViewAPI["View API Reference<br/>querying.md"]
        VSAPI["Virtual Server API<br/>custom.md"]
    end

    ServerClass --> TableAPI
    TableClass --> TableAPI
    ViewClass --> ViewAPI
    VSHandler --> VSAPI
```

**Python Code to Documentation Mapping**

Sources: [rust/perspective-python/docs/lib.md:49-66](), [docs/md/how_to/python/virtual_server/custom.md:13-20](), [docs/md/how_to/python/table.md:72-81]()

---

## Rust API Documentation

### cargo doc and docs.rs

Rust crates use the standard Rust documentation toolchain. `cargo doc` generates documentation locally, while docs.rs automatically builds and hosts documentation when crates are published.

### Rust Crates with Public APIs

The Rust workspace contains multiple crates with documented public APIs:
- `perspective-client`: Core table and view abstractions.
- `perspective-server`: Server hosting and WebSocket session management.
- `perspective-viewer`: Yew-based viewer component implementation [rust/perspective-viewer/README.md:1-4]().

The development environment is configured to exclude `dist/` and `target/` directories from indexing to maintain performance [ .vscode/settings.default.json:24-32]().

Sources: [rust/perspective-viewer/README.md:1-4](), [.vscode/settings.default.json:24-32]()

---

## Package-Level Documentation Scripts

Individual packages can generate their own API documentation independent of the main site build. The `@perspective-dev/viewer` package defines its own docs script [rust/perspective-viewer/package.json:33]():

```json
"docs": "node ./docs.mjs"
```

This allows the package to generate TypeScript API documentation independently, which is then collected by the root documentation build process.

Sources: [rust/perspective-viewer/package.json:33]()

---

## Output Artifacts and Publishing

### Documentation Publishing Targets

Generated documentation is published to multiple targets:

| Target | Content | Update Trigger |
|--------|---------|----------------|
| GitHub Pages | Complete Docusaurus site with API references | Merges to main branch |
| docs.rs | Rust crate documentation | Crate publication to crates.io |
| npm packages | TypeScript type definitions (.d.ts files) | Package publication to npm |

### Type Definitions in Published Packages

TypeScript packages include generated type definitions in their distributions [rust/perspective-viewer/package.json:29]():
```json
"types": "dist/esm/perspective-viewer.d.ts"
```

Sources: [rust/perspective-viewer/package.json:29]()

---

## Documentation Maintenance

### Coding Standards and Formatting

Documentation quality is maintained through strict coding standards enforced by linting tools:
- **C++**: Formatted using `.clang-format` [ .clang-format:1-234]() and checked via `.clang-tidy` [ .clang-tidy:1-17]().
- **Python**: Formatted using `black` [ .vscode/settings.default.json:8]().
- **Rust**: Formatted via `perspective-lint` [ .vscode/settings.default.json:18-23]().

### API Documentation Updates

API documentation stays synchronized with code through:
- **Type Inference**: TypeDoc extracts types directly from TypeScript source.
- **Rust Doc Comments**: Standard `cargo doc` workflow generates docs from comments.
- **Python Docstrings**: Documentation extracted from function/class docstrings in `perspective-python` [rust/perspective-python/docs/lib.md:5-7]().

Sources: [.clang-format:1-234](), [.clang-tidy:1-17](), [.vscode/settings.default.json:8-23](), [rust/perspective-python/docs/lib.md:5-7]()

---

# Page: Virtual Servers

# Virtual Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/virtual_server/data.rs](rust/perspective-client/src/rust/virtual_server/data.rs)
- [rust/perspective-client/src/rust/virtual_server/features.rs](rust/perspective-client/src/rust/virtual_server/features.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs)
- [rust/perspective-client/src/rust/virtual_server/mod.rs](rust/perspective-client/src/rust/virtual_server/mod.rs)
- [rust/perspective-client/src/rust/virtual_server/server.rs](rust/perspective-client/src/rust/virtual_server/server.rs)
- [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts](rust/perspective-js/src/ts/virtual_servers/clickhouse.ts)
- [rust/perspective-js/src/ts/virtual_servers/duckdb.ts](rust/perspective-js/src/ts/virtual_servers/duckdb.ts)
- [rust/perspective-js/test/js/duckdb/setup.js](rust/perspective-js/test/js/duckdb/setup.js)
- [rust/perspective-python/perspective/virtual_servers/clickhouse.py](rust/perspective-python/perspective/virtual_servers/clickhouse.py)
- [rust/perspective-python/perspective/virtual_servers/duckdb.py](rust/perspective-python/perspective/virtual_servers/duckdb.py)
- [rust/perspective-python/src/lib.rs](rust/perspective-python/src/lib.rs)
- [rust/perspective-python/src/server/virtual_server_sync.rs](rust/perspective-python/src/server/virtual_server_sync.rs)

</details>



The **Virtual Server API** allows Perspective to query external data sources—such as **DuckDB**, **ClickHouse**, and **Polars**—without loading the underlying data into Perspective's C++ engine. This architecture enables Perspective to act as a high-performance visualization frontend for multi-terabyte datasets or specialized OLAP engines while maintaining its reactive UI and powerful analytical features.

Perspective treats a Virtual Server as a remote peer that speaks the Perspective protocol. Instead of the engine calculating aggregates or pivots, it translates these requests into the native query language (typically SQL) of the backend.

### System Overview: Virtual Server Bridge

The following diagram illustrates how the `VirtualServer` acts as a protocol bridge between the frontend `Request` messages and the backend-specific `VirtualServerHandler`.

**Perspective Protocol Bridge**
```mermaid
graph TD
    subgraph "Perspective Client"
        A["Request (Protobuf)"]
    end

    subgraph "VirtualServer Bridge [rust/perspective-client/src/rust/virtual_server/server.rs]"
        B["VirtualServer::handle_request()"]
        C["Internal Dispatcher"]
    end

    subgraph "Custom Implementation"
        D["VirtualServerHandler (Trait/Interface)"]
        E["DuckDB / ClickHouse / Polars"]
    end

    A --> B
    B --> C
    C -- "Calls Methods" --> D
    D -- "Executes Query" --> E
    E -- "Returns Data" --> D
    D -- "VirtualDataSlice" --> C
    C -- "Response (Protobuf)" --> A
```
Sources: [rust/perspective-client/src/rust/virtual_server/server.rs:58-101](), [rust/perspective-client/src/rust/virtual_server/handler.rs:32-33]()

---

## Core Components

The Virtual Server implementation is split between a generic protocol handler in Rust and specific language-level interfaces for JavaScript and Python.

### VirtualServer and Handler
The `VirtualServer` struct [rust/perspective-client/src/rust/virtual_server/server.rs:58-63]() is the primary entry point. It decodes `Request` objects [rust/perspective-client/src/rust/virtual_server/server.rs:80-84]() and dispatches them to a `VirtualServerHandler`.

The `VirtualServerHandler` is an interface (a Rust trait, Python class, or JS interface) that must implement operations such as:
- `get_hosted_tables`: Returns available table names [rust/perspective-client/src/rust/virtual_server/handler.rs:38-41]().
- `table_schema`: Returns the column types for a table [rust/perspective-client/src/rust/virtual_server/handler.rs:43-46]().
- `table_make_view`: Creates a "virtual view" based on a `ViewConfig` [rust/perspective-client/src/rust/virtual_server/handler.rs:61-66]().
- `view_get_data`: Fetches a slice of data for rendering [rust/perspective-client/src/rust/virtual_server/handler.rs:105-112]().

### Generic SQL Model
Most virtual servers use the `GenericSQLVirtualServerModel` [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:173-176](). This component handles the complex task of translating Perspective's `ViewConfig` (pivots, aggregates, filters) into SQL strings compatible with engines like DuckDB. It supports advanced features like window functions [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:129-134]() and grouping via `ROLLUP` [rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs:77-80]().

For details on the translation logic and SQL generation, see [Virtual Server Architecture](#13.1).

---

## Language Implementations

Virtual Servers are exposed in both the JavaScript and Python environments, allowing developers to connect Perspective to backends residing in the browser or on a remote server.

### JavaScript Virtual Servers
In JavaScript, Virtual Servers are typically used with **DuckDB-WASM** or the **ClickHouse Web Client**. 
- The `DuckDB` implementation [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:14-22]() maps DuckDB types to Perspective types [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:162-200]() and advertises supported aggregates [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:33-57]().
- The `ClickHouse` implementation [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:13-22]() provides similar mapping for ClickHouse-specific types and functions.

For implementation details, see [JavaScript Virtual Servers](#13.2).

### Python Virtual Servers
The Python implementation provides pre-built handlers for major data libraries:
- **DuckDB**: `DuckDBVirtualServerHandler` [rust/perspective-python/perspective/virtual_servers/duckdb.py:166-173]().
- **ClickHouse**: `ClickhouseVirtualServerHandler` [rust/perspective-python/perspective/virtual_servers/clickhouse.py:121-130]().
- **Polars**: Native integration for Polars DataFrames.

These are exposed via the `PyVirtualServer` class [rust/perspective-python/src/lib.rs:74](), which wraps the Rust core using PyO3. The `PyServerHandler` [rust/perspective-python/src/server/virtual_server_sync.rs:44-46]() bridges Python calls to the Rust `VirtualServerHandler` trait.

For usage examples and configuration, see [Python Virtual Servers](#13.3).

---

## Data Flow and Serialization

When a `view_get_data` request is made, the Virtual Server must return data in a format Perspective understands. 

1. **Query Execution**: The handler executes a SQL query (e.g., `SELECT ... FROM view_name LIMIT 100`).
2. **Data Population**: The results are populated into a `VirtualDataSlice`.
3. **Column Builders**: Data is written into type-specific `ColumnBuilder` instances (Boolean, String, Float, etc.) [rust/perspective-client/src/rust/virtual_server/data.rs:40-46]().
4. **Arrow Conversion**: The slice is eventually "frozen" into an **Apache Arrow** `RecordBatch` for high-speed transfer to the Perspective viewer [rust/perspective-client/src/rust/virtual_server/data.rs:30-31]().

**Data Marshalling Entity Map**
```mermaid
graph LR
    subgraph "Python/JS Space"
        H["VirtualServerHandler::view_get_data()"]
        D["VirtualDataCell [rust/perspective-client/src/rust/virtual_server/data.rs]"]
    end

    subgraph "Rust Virtual Server Core"
        B["ColumnBuilder [rust/perspective-client/src/rust/virtual_server/data.rs]"]
        S["VirtualDataSlice [rust/perspective-client/src/rust/virtual_server/data.rs]"]
        A["RecordBatch (Arrow)"]
    end

    H --> D
    D -- "write_to()" --> B
    B --> S
    S -- "StreamWriter" --> A
```
Sources: [rust/perspective-client/src/rust/virtual_server/data.rs:40-46](), [rust/perspective-client/src/rust/virtual_server/data.rs:83-92](), [rust/perspective-client/src/rust/virtual_server/data.rs:114-126]()

---

## Features and Limitations

Virtual Servers can opt-in to specific Perspective features by implementing `get_features` [rust/perspective-client/src/rust/virtual_server/handler.rs:36-37]().

| Feature | Description | Supported by SQL Model |
| :--- | :--- | :--- |
| `group_by` | Pivot rows (aggregations) | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:177]() |
| `split_by` | Pivot columns | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:178]() |
| `sort` | Server-side sorting | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:179]() |
| `expressions` | Computed columns | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:180]() |
| `filter_ops` | Supported comparison operators | Customizable [rust/perspective-python/perspective/virtual_servers/duckdb.py:183-190]() |

Sources: [rust/perspective-python/perspective/virtual_servers/duckdb.py:175-190](), [rust/perspective-python/perspective/virtual_servers/clickhouse.py:132-166]()

---

# Page: Virtual Server Architecture

# Virtual Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/virtual_server/data.rs](rust/perspective-client/src/rust/virtual_server/data.rs)
- [rust/perspective-client/src/rust/virtual_server/features.rs](rust/perspective-client/src/rust/virtual_server/features.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs)
- [rust/perspective-client/src/rust/virtual_server/mod.rs](rust/perspective-client/src/rust/virtual_server/mod.rs)
- [rust/perspective-client/src/rust/virtual_server/server.rs](rust/perspective-client/src/rust/virtual_server/server.rs)
- [rust/perspective-js/src/rust/generic_sql_model.rs](rust/perspective-js/src/rust/generic_sql_model.rs)
- [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts](rust/perspective-js/src/ts/virtual_servers/clickhouse.ts)
- [rust/perspective-js/src/ts/virtual_servers/duckdb.ts](rust/perspective-js/src/ts/virtual_servers/duckdb.ts)
- [rust/perspective-js/test/js/duckdb/setup.js](rust/perspective-js/test/js/duckdb/setup.js)
- [rust/perspective-js/test/js/duckdb/windows.spec.js](rust/perspective-js/test/js/duckdb/windows.spec.js)
- [rust/perspective-js/test/js/windows.spec.js](rust/perspective-js/test/js/windows.spec.js)
- [rust/perspective-python/perspective/virtual_servers/clickhouse.py](rust/perspective-python/perspective/virtual_servers/clickhouse.py)
- [rust/perspective-python/perspective/virtual_servers/duckdb.py](rust/perspective-python/perspective/virtual_servers/duckdb.py)
- [rust/perspective-python/src/lib.rs](rust/perspective-python/src/lib.rs)
- [rust/perspective-python/src/server/generic_sql_model.rs](rust/perspective-python/src/server/generic_sql_model.rs)
- [rust/perspective-python/src/server/virtual_server_sync.rs](rust/perspective-python/src/server/virtual_server_sync.rs)
- [rust/perspective-server/cpp/perspective/src/cpp/window.cpp](rust/perspective-server/cpp/perspective/src/cpp/window.cpp)

</details>



The **Virtual Server** architecture in Perspective allows the library to act as a frontend and query engine for external data sources (e.g., DuckDB, ClickHouse, Polars) without loading the raw data into Perspective's own C++ memory space. Instead of processing data locally, Perspective translates user interactions (pivots, filters, sorts) into queries that are executed by the remote or external engine.

## Overview

The Virtual Server system operates by intercepting the Perspective protocol. When a `Client` makes a request, the `VirtualServer` decodes the Protobuf message and dispatches it to a `VirtualServerHandler`. This handler is responsible for executing the logic against the backing database and returning results in a format Perspective understands (typically Apache Arrow or row-oriented JSON).

### Key Components

| Component | Responsibility | Location |
|:---|:---|:---|
| `VirtualServer` | Protocol orchestration, request decoding, and response encoding. | [rust/perspective-client/src/rust/virtual_server/server.rs:58-63]() |
| `VirtualServerHandler` | Trait/Interface defining mandatory data operations (schema, query, etc.). | [rust/perspective-client/src/rust/virtual_server/handler.rs:25-102]() |
| `GenericSQLVirtualServerModel` | A stateless utility that translates Perspective `ViewConfig` objects into SQL strings. | [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:173-177]() |
| `VirtualDataSlice` | A container for collecting query results into Arrow `RecordBatch` objects. | [rust/perspective-client/src/rust/virtual_server/data.rs:224-229]() |

**Sources:** [rust/perspective-client/src/rust/virtual_server/server.rs:58-63](), [rust/perspective-client/src/rust/virtual_server/data.rs:224-229](), [rust/perspective-client/src/rust/virtual_server/handler.rs:25-102](), [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:173-177]()

## Data Flow and Request Handling

The `VirtualServer` acts as a stateful proxy. It maintains mappings between `View` identifiers and their corresponding `Table` identifiers and configurations.

### Request Lifecycle
1. **Receive**: The `handle_request` function receives a Protobuf-encoded `Bytes` payload [rust/perspective-client/src/rust/virtual_server/server.rs:80-83]().
2. **Decode**: The payload is decoded into a `Request` struct using `prost` [rust/perspective-client/src/rust/virtual_server/server.rs:84]().
3. **Dispatch**: The server matches the `ClientReq` type (e.g., `TableSchemaReq`, `TableMakeViewReq`) and calls the corresponding method on the `VirtualServerHandler` [rust/perspective-client/src/rust/virtual_server/server.rs:145-180]().
4. **Execute**: The handler interacts with the external database (e.g., executing a SQL query via `DuckDB`).
5. **Respond**: Results are wrapped in a `ClientResp` and re-encoded into Protobuf using the `respond!` macro [rust/perspective-client/src/rust/virtual_server/server.rs:36-51]().

### Sequence Diagram: View Creation and Data Fetching

The following diagram illustrates how a `Table.view()` call transitions from the Perspective Client to a SQL-backed Virtual Server.

```mermaid
sequenceDiagram
    participant C as "Perspective Client"
    participant VS as "VirtualServer (server.rs)"
    participant H as "VirtualServerHandler (handler.rs)"
    participant SQL as "ViewQueryContext (table_make_view.rs)"
    participant DB as "External Engine (DuckDB/Polars)"

    C->>VS: "TableMakeViewReq(config)"
    VS->>H: "table_make_view(table_id, view_id, config)"
    H->>SQL: "new(model, table, config)"
    SQL-->>H: "ViewQueryContext Instance"
    H->>SQL: "build_query()"
    SQL-->>H: "SELECT ... FROM ... GROUP BY ROLLUP(...)"
    H->>DB: "Execute SQL Statement"
    H-->>VS: "Success (view_id)"
    VS-->>C: "TableMakeViewResp(view_id)"

    C->>VS: "ViewToArrowReq(view_id)"
    VS->>H: "view_get_data(view_id, config, viewport)"
    H->>DB: "Fetch Results (Arrow/Rows)"
    H-->>VS: "VirtualDataSlice (Arrow RecordBatch)"
    VS-->>C: "ViewToArrowResp(bytes)"
```

**Sources:** [rust/perspective-client/src/rust/virtual_server/server.rs:176-180](), [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:442-450](), [rust/perspective-python/src/server/virtual_server_sync.rs:174-200]()

## The Handler Interface

The `VirtualServerHandler` is the core integration point. It must implement methods that map to Perspective's internal table and view operations.

### Mandatory Methods
* `get_features()`: Returns `Features`, describing capabilities like `group_by`, `split_by`, and supported `filter_ops` [rust/perspective-client/src/rust/virtual_server/features.rs:27-60]().
* `table_schema()`: Returns an `IndexMap<String, ColumnType>` for a specific table [rust/perspective-client/src/rust/virtual_server/handler.rs:44-47]().
* `view_get_data()`: The primary data retrieval method. It populates a `VirtualDataSlice` with the results of a query [rust/perspective-client/src/rust/virtual_server/handler.rs:95-101]().

### SQL Translation with `ViewQueryContext`
To simplify implementation for SQL-based backends, Perspective provides `ViewQueryContext` (via `GenericSQLVirtualServerModel`). This handles the complex task of generating SQL dialects for:
* **Aggregations**: Mapping Perspective aggregates to SQL via `aggregate_to_string` [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:22-27]().
* **Window Functions**: Translating Perspective window specs into SQL `OVER` clauses, supporting `ROWS`, `RANGE`, and `CUMULATIVE` frames [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:64-110]().
* **Pivoting**: Generating `PIVOT` and `GROUP BY ROLLUP` clauses for multidimensional views [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:442-450]().
* **Filtering**: Translating Perspective's filter terms into `WHERE` clauses, including string operations like `begins with` or `matches` [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:260-310]().

**Sources:** [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:22-27](), [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:64-110](), [rust/perspective-client/src/rust/virtual_server/features.rs:27-60]()

## Implementation Mapping

This table bridges high-level Virtual Server concepts to specific code entities in the Rust and Python implementations.

| Logic Entity | Code Entity (Rust) | Code Entity (Python) |
|:---|:---|:---|
| **Protocol Entry** | `VirtualServer::handle_request` | `PyServerHandler` |
| **SQL Generator** | `GenericSQLVirtualServerModel` | `PyGenericSQLVirtualServerModel` |
| **Data Buffer** | `VirtualDataSlice` | `PyVirtualDataSlice` |
| **Type Mapping** | `ColumnType` (Enum) | `duckdbTypeToPsp` |

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Perspective Client Space"
        Client["Client (perspective-client)"]
    end

    subgraph "Virtual Server Space"
        VS["VirtualServer (server.rs)"]
        Model["GenericSQLVirtualServerModel (generic_sql_model.rs)"]
        Handler["VirtualServerHandler (Trait)"]
        VDS["VirtualDataSlice (data.rs)"]
    end

    subgraph "External Backend"
        Engine["DuckDB / ClickHouse / Polars"]
    end

    Client -- "Protobuf (Request)" --> VS
    VS -- "Dispatches to" --> Handler
    Handler -- "Request SQL" --> Model
    Model -- "SQL String" --> Handler
    Handler -- "Query" --> Engine
    Engine -- "Data" --> Handler
    Handler -- "Populate" --> VDS
    VDS -- "Arrow RecordBatch" --> VS
    VS -- "Protobuf (Response)" --> Client
```

**Sources:** [rust/perspective-client/src/rust/virtual_server/server.rs:58-74](), [rust/perspective-python/src/server/virtual_server_sync.rs:46-65](), [rust/perspective-client/src/rust/virtual_server/data.rs:224-229](), [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:162-202]()

## Data Serialization: `VirtualDataSlice`

When a handler retrieves data from an external source, it must populate a `VirtualDataSlice`. This structure uses `ColumnBuilder` instances to construct Apache Arrow arrays in a type-safe manner [rust/perspective-client/src/rust/virtual_server/data.rs:40-46]().

* **ColumnBuilders**: Support `Boolean`, `String` (as `StringDictionaryBuilder`), `Float`, `Integer`, and `Datetime` (as `TimestampMillisecondBuilder`) [rust/perspective-client/src/rust/virtual_server/data.rs:40-46]().
* **Sequential Construction**: The `SetVirtualDataColumn` trait ensures that values are appended to columns in the correct order to maintain row integrity [rust/perspective-client/src/rust/virtual_server/data.rs:114-126]().
* **Freezing**: Once all data for a request is collected, the slice is converted into a `RecordBatch` [rust/perspective-client/src/rust/virtual_server/data.rs:326-335](), which can then be serialized to the Arrow IPC stream format using `StreamWriter` [rust/perspective-client/src/rust/virtual_server/data.rs:31]().

**Sources:** [rust/perspective-client/src/rust/virtual_server/data.rs:40-46](), [rust/perspective-client/src/rust/virtual_server/data.rs:114-126](), [rust/perspective-client/src/rust/virtual_server/data.rs:326-335]()

---

# Page: JavaScript Virtual Servers

# JavaScript Virtual Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs)
- [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts](rust/perspective-js/src/ts/virtual_servers/clickhouse.ts)
- [rust/perspective-js/src/ts/virtual_servers/duckdb.ts](rust/perspective-js/src/ts/virtual_servers/duckdb.ts)
- [rust/perspective-js/test/js/duckdb/combined.spec.js](rust/perspective-js/test/js/duckdb/combined.spec.js)
- [rust/perspective-js/test/js/duckdb/setup.js](rust/perspective-js/test/js/duckdb/setup.js)
- [rust/perspective-js/test/js/duckdb/split_by.spec.js](rust/perspective-js/test/js/duckdb/split_by.spec.js)
- [rust/perspective-python/perspective/virtual_servers/clickhouse.py](rust/perspective-python/perspective/virtual_servers/clickhouse.py)
- [rust/perspective-python/perspective/virtual_servers/duckdb.py](rust/perspective-python/perspective/virtual_servers/duckdb.py)

</details>



JavaScript Virtual Servers allow Perspective to interface with external SQL-compliant databases running in the browser or via web APIs, such as **DuckDB-Wasm** and **ClickHouse**. Instead of loading the entire dataset into Perspective's WebAssembly memory, the Virtual Server translates Perspective queries into SQL, executes them on the external engine, and returns the results as Arrow or row-oriented data.

## Architecture and Data Flow

The implementation relies on a bridge between the Perspective protocol (Protobuf) and the database-specific driver. The system is composed of a generic Rust-based protocol handler and specific TypeScript implementations for each database.

### System Component Diagram
The following diagram illustrates how a request from a `perspective-viewer` travels through the Virtual Server layers to an external database like DuckDB.

"Virtual Server Architecture"
```mermaid
graph TD
    subgraph "Browser / Client"
        Viewer["perspective-viewer"]
        Client["perspective-client (JS)"]
        
        subgraph "Virtual Server Layer (WASM)"
            VS["VirtualServer (Rust)"]
            Model["GenericSQLVirtualServerModel"]
        end
        
        subgraph "Database Handler (TS)"
            Handler["DuckDBHandler / ClickhouseHandler"]
            DB["DuckDB-Wasm / ClickHouse Client"]
        end
    end

    Viewer -->|Query| Client
    Client -->|Protobuf Request| VS
    VS -->|Method Call| Handler
    Handler -->|build_query()| Model
    Model -->|SQL String| Handler
    Handler -->|Execute SQL| DB
    DB -->|Result Set| Handler
    Handler -->|Populate| VS
    VS -->|Protobuf Response| Client
    Client -->|Data| Viewer
```
Sources: [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:245-300](), [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:13-33]()

## Implementation Classes

### VirtualServer (Rust)
The `VirtualServer` implementation in the JavaScript/WASM layer bridges the Rust core logic with JavaScript-defined handlers. It uses `wasm_bindgen` to call methods on the TypeScript classes.

*   **`JsServerHandler`**: A Rust wrapper for the JavaScript handler object that implements the `VirtualServerHandler` trait.
*   **`get_hosted_tables`**: Invokes the JS `getHostedTables` method and converts the resulting array of strings or objects into Rust `HostedTable` structs.

### GenericSQLVirtualServerModel
This component contains the logic for translating `ViewConfig` objects (grouping, filtering, sorting) into SQL strings. It is a stateless SQL query generator [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:13-17]().

*   **SQL Dialect Configuration**: The model is configured via `GenericSQLVirtualServerModelArgs`, which allows specifying dialect-specific behaviors like `row_id_expr` (e.g., `rowid` for DuckDB, `unordered` for ClickHouse), `regex_fn`, and `like_escape_clause` [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:76-120]().
*   **Query Generation**: It handles complex translations including `GROUP BY ROLLUP` for tree views and `PIVOT` for split-by views [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:44-62]().

### VirtualServerHandler (TypeScript)
Each database implementation must implement the `VirtualServerHandler` interface.

| Method | Description |
| :--- | :--- |
| `getFeatures()` | Returns capabilities like supported `filter_ops`, `aggregates`, and `window_aggregates` [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:217-243](). |
| `tableSchema()` | Returns column names and Perspective types [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:255-270](). |
| `tableMakeView()` | Instructs the DB to create a view/table for a specific Perspective configuration [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:276-280](). |
| `viewGetData()` | Executes SQL and populates the `VirtualDataSlice` [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:315-330](). |

Sources: [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:215-330](), [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:173-210]()

## DuckDB-Wasm Implementation

The DuckDB implementation uses `@duckdb/duckdb-wasm` to execute analytical queries directly in the browser.

### Type Mapping
`duckdbTypeToPsp` maps DuckDB types to Perspective types:
*   `tinyint`, `smallint`, `integer` -> `integer` [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:169-177]().
*   `bigint`, `float`, `double`, `decimal` -> `float` [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:180-190]().
*   `date` -> `date` [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:192-194]().
*   `timestamp`, `time` -> `datetime` [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:198-200]().
*   `bool` -> `boolean` [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:165-167]().

Sources: [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:162-205]()

"DuckDB Handler Entity Mapping"
```mermaid
classDiagram
    class DuckDBHandler {
        -db: AsyncDuckDBConnection
        -sqlBuilder: GenericSQLVirtualServerModel
        +getHostedTables()
        +tableSchema(tableId)
        +viewGetData(viewId, config)
    }
    class GenericSQLVirtualServerModel {
        +table_schema(table_name)
        +table_make_view(table_name, view_name, config)
        +view_get_data(view_name, config, viewport)
    }
    DuckDBHandler --> GenericSQLVirtualServerModel : uses for SQL generation
```
Sources: [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:215-235](), [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:173-210]()

## ClickHouse Implementation

The ClickHouse implementation connects to ClickHouse via the `@clickhouse/client-web` driver.

### Concurrency Control
The `ClickhouseHandler` implementation includes a `Lock` mechanism to ensure that queries are executed sequentially, preventing race conditions on the web client [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:181-197]().

### Differences from DuckDB
*   **Dialect**: Configures the `sqlBuilder` to use `VIEW` for entity creation and `GROUPING` for the grouping function [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:214-217]().
*   **Pivoting**: `split_by` is explicitly disabled in `getFeatures` [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:223]().
*   **Type Handling**: Includes specific logic for converting ClickHouse `Decimal` types (represented as `Uint32Array` or `Int32Array`) into JavaScript numbers by applying the scale factor [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:162-179]().

Sources: [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:162-245]()

## Data Population and Windowing

Virtual Servers support advanced window functions (e.g., `moving_average`, `cumulative_sum`) by translating Perspective's `WindowSpec` into SQL `OVER` clauses [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:64-110]().

### Window Function Mapping
The `window_sql` function translates Perspective window operations:
*   Standard aggregates (`sum`, `avg`, `min`, `max`, etc.) use `window_frame_sql` to generate `ROWS BETWEEN ...` [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:112-124]().
*   Ranking functions (`row_number`, `rank`) are mapped directly [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:183-192]().
*   Navigation functions (`lag`, `lead`, `nth_value`) include offset parameters [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:194-210]().

### Data Extraction
When `viewGetData` is called, the handler executes the SQL generated by the `sqlBuilder`. It then iterates through the result rows and populates the Perspective data container using `data.set_col`.

```typescript
// Example from DuckDBHandler.viewGetData logic
const results = await runQuery(this.db, query, { columns: true });
const { rows, columns, dtypes } = results;
for (let cidx = 0; cidx < columns.length; cidx++) {
    const dtype = duckdbTypeToPsp(dtypes[cidx]);
    for (let ridx = 0; ridx < rows.length; ridx++) {
        const row = rows[ridx];
        const grouping_id = row["__GROUPING_ID__"];
        // data is the VirtualDataSlice proxy
        data.set_col(dtype, columns[cidx], ridx, row[columns[cidx]], grouping_id);
    }
}
```
Sources: [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:315-330](), [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:129-210]()

---

# Page: Python Virtual Servers

# Python Virtual Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/FAQ.md](docs/md/FAQ.md)
- [docs/md/SUMMARY.md](docs/md/SUMMARY.md)
- [docs/md/explanation/view/config/windows.md](docs/md/explanation/view/config/windows.md)
- [docs/md/explanation/virtual_servers.md](docs/md/explanation/virtual_servers.md)
- [docs/md/how_to/python/virtual_server.md](docs/md/how_to/python/virtual_server.md)
- [docs/md/how_to/python/virtual_server/custom.md](docs/md/how_to/python/virtual_server/custom.md)
- [docs/md/how_to/python/virtual_server/polars.md](docs/md/how_to/python/virtual_server/polars.md)
- [docs/md/how_to/python/virtual_server/postgres.md](docs/md/how_to/python/virtual_server/postgres.md)
- [examples/python-clickhouse-virtual/server.py](examples/python-clickhouse-virtual/server.py)
- [examples/python-duckdb-virtual/index.html](examples/python-duckdb-virtual/index.html)
- [examples/python-duckdb-virtual/server.py](examples/python-duckdb-virtual/server.py)
- [examples/python-polars-virtual/index.html](examples/python-polars-virtual/index.html)
- [examples/python-polars-virtual/server.py](examples/python-polars-virtual/server.py)
- [examples/python-postgres-virtual/index.html](examples/python-postgres-virtual/index.html)
- [examples/python-postgres-virtual/package.json](examples/python-postgres-virtual/package.json)
- [examples/python-postgres-virtual/server.py](examples/python-postgres-virtual/server.py)
- [rust/perspective-client/src/rust/virtual_server/handler.rs](rust/perspective-client/src/rust/virtual_server/handler.rs)
- [rust/perspective-python/perspective/tests/virtual_servers/test_duckdb.py](rust/perspective-python/perspective/tests/virtual_servers/test_duckdb.py)
- [rust/perspective-python/perspective/tests/virtual_servers/test_polars.py](rust/perspective-python/perspective/tests/virtual_servers/test_polars.py)
- [rust/perspective-python/perspective/virtual_servers/__init__.py](rust/perspective-python/perspective/virtual_servers/__init__.py)

</details>



Python Virtual Servers allow Perspective to interface with external high-performance data engines like **DuckDB**, **ClickHouse**, **Polars**, and **PostgreSQL** without loading the entire dataset into Perspective's own C++ memory space. Instead of acting as the primary data store, Perspective acts as a query translation layer and UI controller, delegating heavy-duty processing (aggregations, pivots, filters) to the specialized Python backend.

## Overview

The Virtual Server implementation in Python leverages the `perspective-python` bindings to bridge Python-native data libraries with the Perspective protocol. This enables the Perspective UI to visualize datasets that are too large for local memory or are already resident in a specialized database.

### Key Components

| Component | Role | File Reference |
|:---|:---|:---|
| `VirtualServerHandler` | An abstract interface defining how Perspective requests data from the backend. | [rust/perspective-python/perspective/virtual_servers/__init__.py:14-33]() |
| `GenericSQLVirtualServerModel` | A utility class that generates SQL strings from Perspective configurations. | [rust/perspective-python/perspective/virtual_servers/duckdb.py:108-108]() |
| `DuckDBVirtualServer` | A specialized implementation for DuckDB using its SQL engine. | [rust/perspective-python/perspective/virtual_servers/duckdb.py:93-98]() |
| `PolarsVirtualServer` | A specialized implementation for Polars using its native DataFrame and LazyFrame API. | [rust/perspective-python/perspective/virtual_servers/polars.py:75-80]() |
| `ClickhouseVirtualServer` | A specialized implementation for ClickHouse. | [rust/perspective-python/perspective/virtual_servers/clickhouse.py:80-85]() |
| `PostgresVirtualServer` | A specialized implementation for PostgreSQL 16+. | [docs/md/how_to/python/virtual_server/postgres.md:22-27]() |

## Virtual Server Architecture

The data flow for a Virtual Server involves a "Pull" model where the Perspective UI requests specific viewports of data, which the Python handler translates into backend-specific queries.

### Data Flow Diagram: Natural Language to Code Entities

This diagram illustrates how a UI interaction (like adding a "Group By") translates through the system into a backend database query using specific Python classes.

**Query Translation Flow**
```mermaid
sequenceDiagram
    participant UI as "perspective-viewer (JS)"
    participant PS as "perspective.VirtualServer (Python)"
    participant VSH as "DuckDBVirtualServerHandler (Python)"
    participant SQLB as "GenericSQLVirtualServerModel"
    participant DB as "duckdb.PyConnection"

    UI->>PS: "Request View (config: {group_by: ['Region']})"
    PS->>VSH: "table_make_view(table_name, view_name, config)"
    VSH->>SQLB: "table_make_view(table_name, view_name, config)"
    SQLB-->>VSH: "SQL: 'CREATE VIEW ... GROUP BY Region'"
    VSH->>DB: "db.execute(query)"
    VSH-->>PS: "view_id"
    PS-->>UI: "View Created"

    UI->>PS: "get_data(viewport: {start_row: 0, end_row: 50})"
    PS->>VSH: "view_get_data(view_name, config, viewport, data)"
    VSH->>SQLB: "view_get_data(view_name, config, viewport)"
    SQLB-->>VSH: "SQL: 'SELECT ... LIMIT 50 OFFSET 0'"
    VSH->>DB: "db.sql(query).fetch_arrow_table()"
    VSH->>PS: "data.from_arrow_ipc(bytes)"
    PS-->>UI: "Arrow Data"
```
**Sources:** [rust/perspective-python/perspective/virtual_servers/duckdb.py:101-191](), [rust/perspective-python/perspective/virtual_servers/__init__.py:99-142](), [docs/md/explanation/virtual_servers.md:26-32]()

## Implementation Details

### The `VirtualServerHandler` Interface
The Python interface `VirtualServerHandler` defines the contract that any virtual backend must fulfill. It includes methods for schema discovery, view creation, and data retrieval.

- `get_features()`: Returns a dictionary defining what the backend supports (e.g., `group_by`, `split_by`, `filter_ops`). [rust/perspective-python/perspective/virtual_servers/__init__.py:35-64]()
- `table_schema(table_name)`: Returns the mapping of column names to Perspective types. [rust/perspective-python/perspective/virtual_servers/__init__.py:73-82]()
- `table_make_view(table_name, view_name, config)`: Translates a Perspective `ViewConfig` into a backend-specific query or temporary table. [rust/perspective-python/perspective/virtual_servers/__init__.py:99-105]()
- `view_get_data(view_name, config, viewport, data)`: Serializes a specific rectangular slice of the result set into the `data` accessor. [rust/perspective-python/perspective/virtual_servers/__init__.py:133-142]()

### Feature Support Mapping
Each implementation defines its capabilities via `get_features`.

| Feature | DuckDB | Polars | ClickHouse | PostgreSQL |
|:---|:---|:---|:---|:---|
| `group_by` | True | True | True | True |
| `split_by` | True | True | False | False |
| `expressions` | True | True | True | True |
| `window_functions`| True | True | True | True |

**Sources:** [rust/perspective-python/perspective/virtual_servers/duckdb.py:110-133](), [rust/perspective-python/perspective/virtual_servers/polars.py:93-116](), [rust/perspective-python/perspective/virtual_servers/clickhouse.py:99-122](), [docs/md/how_to/python/virtual_server/postgres.md:77-81]()

## Specific Backend Implementations

### DuckDB Virtual Server
The DuckDB implementation translates Perspective configurations directly into SQL via `GenericSQLVirtualServerModel`. It uses Arrow for high-performance data transfer between DuckDB and Perspective.

- **Type Mapping**: Converts DuckDB types (e.g., `VARCHAR`, `HUGEINT`, `TIMESTAMP`) to Perspective types (`string`, `float`, `datetime`). [rust/perspective-python/perspective/virtual_servers/duckdb.py:198-214]()
- **Data Retrieval**: Uses `fetch_arrow_table()` and `pyarrow.ipc` to stream results. [rust/perspective-python/perspective/virtual_servers/duckdb.py:185-190]()

### Polars Virtual Server
The Polars implementation utilizes the Polars Python API to manipulate DataFrames. Unlike the SQL-based handlers, it directly calls Polars methods like `group_by`, `select`, and `filter`.

- **View Creation**: `table_make_view` constructs a result DataFrame based on the `ViewConfig`, supporting complex rollups and pivots. [rust/perspective-python/perspective/virtual_servers/polars.py:150-209]()
- **Aggregation Mapping**: Maps Perspective aggregate names to Polars expressions (e.g., `any_value` -> `e.first()`). [rust/perspective-python/perspective/virtual_servers/polars.py:52-63]()

### ClickHouse Virtual Server
The ClickHouse handler generates ClickHouse-specific SQL (e.g., using `GROUPING` functions and `VIEW` entities).

- **SQL Customization**: Configures the `GenericSQLVirtualServerModel` with `{"create_entity": "VIEW", "grouping_fn": "GROUPING"}`. [rust/perspective-python/perspective/virtual_servers/clickhouse.py:95-97]()
- **Data Handling**: Iterates through query results to populate the `data` object row-by-row. [rust/perspective-python/perspective/virtual_servers/clickhouse.py:172-185]()

### PostgreSQL Virtual Server
The PostgreSQL implementation requires version 16 or later to support `any_value` as a default aggregate. It materializes queries as connection-scoped `TEMPORARY VIEW`s.

- **Window Functions**: Supports standard SQL window functions including `stddev_samp`, `var_samp`, and ranking functions like `dense_rank`. [docs/md/how_to/python/virtual_server/postgres.md:61-71]()
- **Limitations**: Does not support `split_by` (PIVOT) or natural-order window functions. [docs/md/how_to/python/virtual_server/postgres.md:77-81]()

**Entity Relationship: Python Virtual Server Hierarchy**
```mermaid
classDiagram
    class VirtualServerHandler {
        <<interface>>
        +get_features()
        +get_hosted_tables()
        +table_schema()
        +table_make_view()
        +view_get_data()
    }
    class DuckDBVirtualServerHandler {
        -db: "duckdb.PyConnection"
        -sql_builder: "GenericSQLVirtualServerModel"
    }
    class PolarsVirtualServerHandler {
        -tables: "dict[str, pl.DataFrame]"
        -views: "dict[str, pl.DataFrame]"
    }
    class PostgresVirtualServerHandler {
        -dsn: "str"
        -sql_builder: "GenericSQLVirtualServerModel"
    }
    
    VirtualServerHandler <|-- DuckDBVirtualServerHandler
    VirtualServerHandler <|-- PolarsVirtualServerHandler
    VirtualServerHandler <|-- PostgresVirtualServerHandler
```
**Sources:** [rust/perspective-python/perspective/virtual_servers/__init__.py:14-33](), [rust/perspective-python/perspective/virtual_servers/duckdb.py:101-109](), [rust/perspective-python/perspective/virtual_servers/polars.py:83-91](), [docs/md/how_to/python/virtual_server/postgres.md:22-27]()

## Usage Example: PostgreSQL
Integrating a PostgreSQL virtual server into a Tornado application:

```python
import tornado.web
from perspective.virtual_servers.postgres import PostgresVirtualServer
from perspective.handlers.tornado import PerspectiveTornadoHandler

# 1. Initialize Virtual Server
server = PostgresVirtualServer("postgresql://user@localhost:5432/mydb")

# 2. Serve over WebSocket
app = tornado.web.Application([
    (r"/websocket", PerspectiveTornadoHandler, {"perspective_server": server}),
])

app.listen(8080)
```
**Sources:** [docs/md/how_to/python/virtual_server/postgres.md:19-36](), [examples/python-postgres-virtual/server.py:89-108]()

---

# Page: Glossary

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