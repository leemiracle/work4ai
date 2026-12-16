<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 3 Architecture · fetched 2026-11-19 -->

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

