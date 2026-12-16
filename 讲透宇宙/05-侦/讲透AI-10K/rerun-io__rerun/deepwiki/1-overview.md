<!-- source: DeepWiki mcp.deepwiki.com · repo rerun-io/rerun · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [BUILD.md](BUILD.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/store/re_importer/Cargo.toml](crates/store/re_importer/Cargo.toml)
- [crates/store/re_importer/src/importer_archetype.rs](crates/store/re_importer/src/importer_archetype.rs)
- [crates/store/re_importer/src/lib.rs](crates/store/re_importer/src/lib.rs)
- [crates/store/re_importer/tests/snapshots/test_mp4_importer__tests__h264_nobframes.snap](crates/store/re_importer/tests/snapshots/test_mp4_importer__tests__h264_nobframes.snap)
- [crates/store/re_importer/tests/test_mp4_importer.rs](crates/store/re_importer/tests/test_mp4_importer.rs)
- [crates/store/re_mp4_reader/Cargo.toml](crates/store/re_mp4_reader/Cargo.toml)
- [crates/top/rerun-cli/README.md](crates/top/rerun-cli/README.md)
- [crates/top/rerun/README.md](crates/top/rerun/README.md)
- [crates/viewer/re_viewer/Cargo.toml](crates/viewer/re_viewer/Cargo.toml)
- [crates/viewer/re_viewer/data/quick_start_guides/cpp_connect.md](crates/viewer/re_viewer/data/quick_start_guides/cpp_connect.md)
- [crates/viewer/re_viewer/data/quick_start_guides/cpp_spawn.md](crates/viewer/re_viewer/data/quick_start_guides/cpp_spawn.md)
- [crates/viewer/re_viewer/src/lib.rs](crates/viewer/re_viewer/src/lib.rs)
- [crates/viewer/re_viewer/src/ui/top_panel.rs](crates/viewer/re_viewer/src/ui/top_panel.rs)
- [deny.toml](deny.toml)
- [docs/content/concepts/how-does-rerun-work.md](docs/content/concepts/how-does-rerun-work.md)
- [docs/content/concepts/logging-and-ingestion/chunk-processing-api.md](docs/content/concepts/logging-and-ingestion/chunk-processing-api.md)
- [docs/content/concepts/logging-and-ingestion/chunks.md](docs/content/concepts/logging-and-ingestion/chunks.md)
- [docs/content/concepts/logging-and-ingestion/entity-path.md](docs/content/concepts/logging-and-ingestion/entity-path.md)
- [docs/content/concepts/logging-and-ingestion/video.md](docs/content/concepts/logging-and-ingestion/video.md)
- [docs/content/concepts/query-and-transform/catalog-object-model.md](docs/content/concepts/query-and-transform/catalog-object-model.md)
- [docs/content/concepts/query-and-transform/dataframe-queries.md](docs/content/concepts/query-and-transform/dataframe-queries.md)
- [docs/content/concepts/query-and-transform/properties-and-segments.md](docs/content/concepts/query-and-transform/properties-and-segments.md)
- [docs/content/getting-started/configure-the-viewer.md](docs/content/getting-started/configure-the-viewer.md)
- [docs/content/howto/integrations/ros2-nav-turtlebot.md](docs/content/howto/integrations/ros2-nav-turtlebot.md)
- [docs/content/howto/logging-and-ingestion/custom-data.md](docs/content/howto/logging-and-ingestion/custom-data.md)
- [docs/content/howto/logging-and-ingestion/optimize-chunks.md](docs/content/howto/logging-and-ingestion/optimize-chunks.md)
- [docs/content/howto/logging-and-ingestion/send-columns.md](docs/content/howto/logging-and-ingestion/send-columns.md)
- [docs/content/overview/what-is-rerun.md](docs/content/overview/what-is-rerun.md)
- [docs/snippets/all/concepts/chunk_processing.py](docs/snippets/all/concepts/chunk_processing.py)
- [docs/snippets/all/concepts/chunk_processing_intro.py](docs/snippets/all/concepts/chunk_processing_intro.py)
- [docs/snippets/all/concepts/query-and-transform/segment_properties.py](docs/snippets/all/concepts/query-and-transform/segment_properties.py)
- [docs/snippets/all/howto/optimize_chunks.py](docs/snippets/all/howto/optimize_chunks.py)
- [examples/README.md](examples/README.md)
- [examples/python/README.md](examples/python/README.md)
- [examples/python/ros_node/README.md](examples/python/ros_node/README.md)
- [examples/python/ros_node/main.py](examples/python/ros_node/main.py)
- [examples/python/ros_node/requirements.txt](examples/python/ros_node/requirements.txt)
- [examples/rust/clock/Cargo.toml](examples/rust/clock/Cargo.toml)
- [examples/rust/dna/Cargo.toml](examples/rust/dna/Cargo.toml)
- [examples/rust/extend_viewer_ui/Cargo.toml](examples/rust/extend_viewer_ui/Cargo.toml)
- [examples/rust/minimal/Cargo.toml](examples/rust/minimal/Cargo.toml)
- [examples/rust/minimal_options/Cargo.toml](examples/rust/minimal_options/Cargo.toml)
- [examples/rust/minimal_serve/Cargo.toml](examples/rust/minimal_serve/Cargo.toml)
- [examples/rust/objectron/Cargo.toml](examples/rust/objectron/Cargo.toml)
- [examples/rust/raw_mesh/Cargo.toml](examples/rust/raw_mesh/Cargo.toml)
- [examples/rust/template/Cargo.toml](examples/rust/template/Cargo.toml)
- [rerun_py/Cargo.toml](rerun_py/Cargo.toml)
- [rerun_py/README.md](rerun_py/README.md)
- [rust-toolchain](rust-toolchain)
- [scripts/ci/check_d2_diagrams.py](scripts/ci/check_d2_diagrams.py)
- [scripts/render_d2.py](scripts/render_d2.py)
- [tests/python/release_checklist/README.md](tests/python/release_checklist/README.md)
- [tests/python/release_checklist/check_hover_select_reset.py](tests/python/release_checklist/check_hover_select_reset.py)
- [tests/python/release_checklist/check_parallelism_caching_reentrancy.py](tests/python/release_checklist/check_parallelism_caching_reentrancy.py)
- [tests/python/release_checklist/check_plot_overrides.py](tests/python/release_checklist/check_plot_overrides.py)
- [tests/python/release_checklist/main.py](tests/python/release_checklist/main.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Rerun project: its architecture, core components, and development infrastructure. Rerun is a multimodal data visualization platform designed for modeling, ingesting, storing, querying, and viewing physical AI and robotics-style data, including 2D, 3D, text, time series, tensors, and video [README.md:16-20](). It consists of language-specific SDKs (Python, Rust, C++) for logging data, a native and web-based Viewer for visualization, and a query engine for data analysis [README.md:20-22]().

This overview covers:
- The overall system architecture and how components interact.
- SDK design and multi-language support strategy.
- Data flow from logging to visualization.
- Build system and development workflow.

**Sources:** [README.md:16-22](), [README.md:102-123](), [ARCHITECTURE.md:1-15]()

## System Architecture

Rerun follows a hub-and-spoke architecture where multiple SDKs can log data to various destinations (local Viewer, file storage, or remote servers), and multiple Viewers can consume data from various sources.

### High-Level Architecture Diagram
```mermaid
graph TB
    subgraph "Language SDKs"
        PySDK["Python SDK<br/>(rerun_py)"]
        RustSDK["Rust SDK<br/>(crates/top/re_sdk)"]
        CppSDK["C++ SDK<br/>(rerun_c)"]
    end
    
    subgraph "Core Rust Layer"
        ReSdk["re_sdk<br/>RecordingStream"]
        ReLogTypes["re_log_types<br/>Data Types"]
        ReLogEncoding["re_log_encoding<br/>Serialization"]
        ReChunk["re_chunk<br/>Chunk Storage Units"]
    end
    
    subgraph "Data Destinations (LogSinks)"
        RRDFile[".rrd File<br/>(FileSink)"]
        GrpcStream["gRPC Stream<br/>(GrpcSink)"]
        MemorySink["MemorySink<br/>(In-process)"]
    end
    
    subgraph "Viewer Applications"
        NativeViewer["Native Viewer<br/>(re_viewer + egui)"]
        WebViewer["Web Viewer<br/>(WASM)"]
    end
    
    subgraph "Remote & Data Services"
        CatalogAPI["Catalog API<br/>(re_server)"]
        RedapServers["Redap Servers<br/>(re_redap_client)"]
        DataframeAPI["Dataframe API<br/>(re_dataframe)"]
    end
    
    PySDK --> ReSdk
    RustSDK --> ReSdk
    CppSDK -->|rerun_c FFI| ReSdk
    
    ReSdk --> ReLogTypes
    ReSdk --> ReLogEncoding
    ReLogEncoding --> ReChunk
    
    ReSdk --> RRDFile
    ReSdk --> GrpcStream
    ReSdk --> MemorySink
    
    RRDFile --> NativeViewer
    RRDFile --> WebViewer
    GrpcStream --> NativeViewer
    GrpcStream --> WebViewer
    
    NativeViewer --> CatalogAPI
    WebViewer --> CatalogAPI
    CatalogAPI --> RedapServers
    NativeViewer --> DataframeAPI
```

The architecture separates concerns into distinct layers:

| Layer | Purpose | Key Crates/Modules |
|-------|---------|-------------------|
| **SDK Interface** | Language-specific APIs for logging | `rerun_py`, `rerun`, `rerun_c` [Cargo.toml:99-102]() |
| **Core Recording** | Type-safe data structures and serialization | `re_sdk`, `re_log_types`, `re_log_encoding` [Cargo.toml:82-99]() |
| **Storage** | Arrow-based in-memory and persistent storage | `re_chunk`, `re_chunk_store`, `re_entity_db` [Cargo.toml:71-77]() |
| **Transport** | Data transmission protocols | `re_grpc_server`, `re_grpc_client`, `re_log_channel` [Cargo.toml:78-81]() |
| **Visualization** | Interactive data exploration | `re_viewer`, `re_viewport`, `re_renderer` [Cargo.toml:113-115](), [crates/viewer/re_viewer/Cargo.toml:1-115]() |
| **Data Analysis** | SQL-like queries and dataframe access | `re_dataframe`, `re_datafusion`, `re_query` [Cargo.toml:75-88]() |

**Sources:** [Cargo.toml:63-122](), [README.md:16-53](), [rerun_py/Cargo.toml:57-86](), [ARCHITECTURE.md:15-131]()

## Multi-Language SDK Design

Rerun provides SDKs in three languages with a unified type system generated from FlatBuffers IDL definitions via `re_types_builder` [Cargo.toml:67](). This ensures API consistency while providing language-specific ergonomics.

### Code Generation Flow
```mermaid
graph TB
    subgraph "Type Definitions"
        FBS["FlatBuffers IDL<br/>(re_types_builder)"]
    end
    
    subgraph "Code Generation"
        TypesBuilder["re_types_builder<br/>Code Generator"]
    end
    
    subgraph "Generated Code"
        RustTypes["re_sdk_types<br/>(Rust)"]
        PyTypes["rerun_sdk/rerun/<br/>archetypes/*.py"]
        CppTypes["rerun_cpp/src/<br/>archetypes/*.hpp"]
    end
    
    subgraph "Runtime Layers"
        PyRuntime["Python Runtime<br/>(PyO3 Bindings)"]
        CppRuntime["C++ Runtime<br/>(rerun_c FFI)"]
        RustRuntime["Rust Runtime<br/>(Direct)"]
    end
    
    subgraph "Core Implementation"
        CoreRust["re_sdk<br/>(RecordingStream)"]
    end
    
    FBS --> TypesBuilder
    TypesBuilder --> RustTypes
    TypesBuilder --> PyTypes
    TypesBuilder --> CppTypes
    
    RustTypes --> RustRuntime
    PyTypes --> PyRuntime
    CppTypes --> CppRuntime
    
    PyRuntime --> CoreRust
    CppRuntime --> CoreRust
    RustRuntime --> CoreRust
```

### SDK Implementation Strategy

| SDK | Binding Approach | Key Files |
|-----|-----------------|-----------|
| **Python** | PyO3 native extensions | [rerun_py/Cargo.toml:12-14](), [rerun_py/Cargo.toml:104-107]() |
| **Rust** | Direct library usage | [Cargo.toml:99-100]() |
| **C++** | C FFI via `rerun_c` | [Cargo.toml:101-101](), [rerun_py/Cargo.toml:133-134]() |

The Python SDK uses `pyo3` to create native Python modules (defined as `rerun_bindings` in `rerun_py/Cargo.toml`) that call the Rust core [rerun_py/Cargo.toml:12-14]().

**Sources:** [rerun_py/Cargo.toml:12-14](), [rerun_py/Cargo.toml:104-107](), [Cargo.toml:99-101]()

## Data Flow Pipeline

Data flows from SDK logging calls through batching, serialization, storage, and ultimately to visualization or query. The pipeline is optimized for streaming performance using Apache Arrow [rerun_py/Cargo.toml:89](), [ARCHITECTURE.md:49-54]().

### Data Ingestion Diagram
```mermaid
graph LR
    subgraph "Application"
        LogCall["rr.log() / RecordingStream::log()"]
    end
    
    subgraph "SDK Layer"
        RecStream["re_sdk::RecordingStream"]
        LogSink["re_sdk::LogSink Trait"]
    end
    
    subgraph "Serialization"
        Chunk["re_chunk::Chunk<br/>(Arrow Data)"]
        LogEncoding["re_log_encoding"]
    end
    
    subgraph "Transport"
        LogChannel["re_log_channel"]
        GrpcClient["re_grpc_client"]
        FileSink["re_sdk::FileSink (.rrd)"]
    end
    
    subgraph "Storage"
        ChunkStore["re_chunk_store::ChunkStore"]
        EntityDb["re_entity_db::EntityDb"]
    end
    
    subgraph "Query Layer"
        QueryEngine["re_query"]
        DataframeAPI["re_dataframe"]
    end
    
    subgraph "Visualization"
        ViewerUI["re_viewer::App"]
    end
    
    LogCall --> RecStream
    RecStream --> LogSink
    LogSink --> Chunk
    Chunk --> LogEncoding
    
    LogEncoding --> LogChannel
    LogEncoding --> GrpcClient
    LogEncoding --> FileSink
    
    LogChannel --> ChunkStore
    GrpcClient --> ChunkStore
    FileSink --> ChunkStore
    
    ChunkStore --> EntityDb
    EntityDb --> QueryEngine
    EntityDb --> DataframeAPI
    
    QueryEngine --> ViewerUI
```

### Key Pipeline Components

| Component | Responsibility | Location |
|-----------|---------------|----------|
| `RecordingStream` | Primary logging interface for users | [Cargo.toml:99-99]() |
| `re_chunk` | Arrow-based columnar data container | [Cargo.toml:71-71]() |
| `re_chunk_store` | Indexed storage for chunks | [Cargo.toml:72-72]() |
| `re_entity_db` | Entity-centric database view | [Cargo.toml:77-77]() |
| `re_log_encoding` | Encoder/Decoder for `.rrd` and transport | [Cargo.toml:82-82]() |

**Sources:** [Cargo.toml:71-99](), [README.md:38-53](), [rerun_py/Cargo.toml:61-64](), [ARCHITECTURE.md:17-24]()

## Viewer Architecture

Rerun provides two viewer implementations sharing the same Rust core: a native desktop application using `egui` and a web viewer compiled to WebAssembly [rerun_py/Cargo.toml:50-54](), [crates/viewer/re_viewer/src/lib.rs:108-116]().

### Viewer Component Diagram
```mermaid
graph TB
    subgraph "Native Viewer"
        NativeApp["rerun-cli"]
        WgpuBackend["re_renderer (wgpu)"]
    end
    
    subgraph "Web Viewer"
        WasmApp["re_viewer (WASM)"]
        WebGpuBackend["re_renderer (WebGPU)"]
    end
    
    subgraph "Shared Viewer Core"
        App["re_viewer::App"]
        AppState["re_viewer::AppState"]
        ViewerContext["re_viewer_context::ViewerContext"]
        
        Viewport["re_viewport::Viewport"]
        Blueprint["re_viewport_blueprint::ViewportBlueprint"]
    end
    
    subgraph "View System"
        Spatial["re_view_spatial"]
        TimeSeries["re_view_time_series"]
        Graph["re_view_graph"]
        Map["re_view_map"]
    end
    
    NativeApp --> App
    WasmApp --> App
    
    App --> AppState
    App --> ViewerContext
    
    ViewerContext --> Viewport
    Viewport --> Blueprint
    
    Viewport --> Spatial
    Viewport --> TimeSeries
    Viewport --> Graph
    Viewport --> Map
```

The viewer uses `re_renderer` for high-performance rendering across both native and web platforms [ARCHITECTURE.md:55-62](). The state of the viewer (layout, visible entities) is managed by the **Blueprint** system [crates/viewer/re_viewer/src/lib.rs:65-65](), [Cargo.toml:113]().

**Sources:** [crates/viewer/re_viewer/Cargo.toml:61-115](), [rerun_py/Cargo.toml:50-54](), [ARCHITECTURE.md:25-40](), [crates/viewer/re_viewer/src/lib.rs:1-156]()

## Build System and Development Infrastructure

Rerun uses [Pixi](https://pixi.sh/) as its primary task orchestration tool, managing development dependencies and build workflows across multiple languages [Cargo.lock:28-29]().

### Build and CI Diagram
```mermaid
graph TB
    subgraph "Developer Interface"
        Pixi["pixi run <task>"]
    end
    
    subgraph "Tasks"
        PyBuild["py-build"]
        CppBuild["cpp-build-all"]
        RerunLaunch["rerun"]
        Codegen["codegen"]
    end
    
    subgraph "Build Tools"
        Cargo["cargo"]
        UV["uv"]
    end
    
    subgraph "CI/CD (GitHub Actions)"
        PRWorkflow["on_pull_request.yml"]
        CommentBot["on_pr_comment.yml"]
    end
    
    Pixi --> PyBuild
    Pixi --> CppBuild
    Pixi --> RerunLaunch
    Pixi --> Codegen
    
    PyBuild --> Cargo
    PyBuild --> UV
    CppBuild --> Cargo
    Codegen --> Cargo
    
    PRWorkflow --> Pixi
    CommentBot --> Pixi
```

**Sources:** [Cargo.toml:1-17](), [rerun_py/Cargo.toml:132-135](), [ARCHITECTURE.md:7-14]()

## Remote Data Services

Rerun supports remote dataset management through its Catalog API and Redap (Remote Data Access Protocol) servers [rerun_py/Cargo.toml:68-70]().

| Component | Purpose | Location |
|-----------|---------|----------|
| `re_server` | Catalog service and storage server | [Cargo.toml:92-92]() |
| `re_redap_client` | Client for remote data access | [Cargo.toml:89-89]() |
| `re_grpc_server` | gRPC ingestion server | [Cargo.toml:79-79]() |
| `re_auth` | Authentication for remote services | [Cargo.toml:107-107]() |

**Sources:** [Cargo.toml:79-107](), [rerun_py/Cargo.toml:68-70](), [crates/viewer/re_viewer/Cargo.toml:88-89]()

---

