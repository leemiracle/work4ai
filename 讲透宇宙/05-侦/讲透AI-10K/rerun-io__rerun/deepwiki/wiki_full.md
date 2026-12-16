# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [BUILD.md](BUILD.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/store/re_log_types/src/index/absolute_time_range.rs](crates/store/re_log_types/src/index/absolute_time_range.rs)
- [crates/store/re_log_types/src/index/duration.rs](crates/store/re_log_types/src/index/duration.rs)
- [crates/store/re_log_types/src/index/mod.rs](crates/store/re_log_types/src/index/mod.rs)
- [crates/store/re_log_types/src/index/non_min_i64.rs](crates/store/re_log_types/src/index/non_min_i64.rs)
- [crates/store/re_log_types/src/index/time_cell.rs](crates/store/re_log_types/src/index/time_cell.rs)
- [crates/store/re_log_types/src/index/time_int.rs](crates/store/re_log_types/src/index/time_int.rs)
- [crates/store/re_log_types/src/index/time_point.rs](crates/store/re_log_types/src/index/time_point.rs)
- [crates/store/re_log_types/src/index/time_real.rs](crates/store/re_log_types/src/index/time_real.rs)
- [crates/store/re_log_types/src/index/time_type.rs](crates/store/re_log_types/src/index/time_type.rs)
- [crates/store/re_log_types/src/index/timeline.rs](crates/store/re_log_types/src/index/timeline.rs)
- [crates/store/re_log_types/src/index/timestamp.rs](crates/store/re_log_types/src/index/timestamp.rs)
- [crates/store/re_log_types/src/index/timestamp_format.rs](crates/store/re_log_types/src/index/timestamp_format.rs)
- [crates/store/re_log_types/src/lib.rs](crates/store/re_log_types/src/lib.rs)
- [crates/top/rerun-cli/README.md](crates/top/rerun-cli/README.md)
- [crates/top/rerun/README.md](crates/top/rerun/README.md)
- [crates/utils/re_format/Cargo.toml](crates/utils/re_format/Cargo.toml)
- [crates/utils/re_format/src/duration.rs](crates/utils/re_format/src/duration.rs)
- [crates/utils/re_format/src/lib.rs](crates/utils/re_format/src/lib.rs)
- [crates/utils/re_format/src/time.rs](crates/utils/re_format/src/time.rs)
- [crates/viewer/re_component_ui/src/video_timestamp.rs](crates/viewer/re_component_ui/src/video_timestamp.rs)
- [crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs](crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs)
- [crates/viewer/re_ui/src/list_item/navigation.rs](crates/viewer/re_ui/src/list_item/navigation.rs)
- [crates/viewer/re_ui/src/time.rs](crates/viewer/re_ui/src/time.rs)
- [crates/viewer/re_viewer/Cargo.toml](crates/viewer/re_viewer/Cargo.toml)
- [crates/viewer/re_viewer/data/quick_start_guides/cpp_connect.md](crates/viewer/re_viewer/data/quick_start_guides/cpp_connect.md)
- [crates/viewer/re_viewer/data/quick_start_guides/cpp_spawn.md](crates/viewer/re_viewer/data/quick_start_guides/cpp_spawn.md)
- [crates/viewer/re_viewer/src/lib.rs](crates/viewer/re_viewer/src/lib.rs)
- [crates/viewer/re_viewer/src/ui/top_panel.rs](crates/viewer/re_viewer/src/ui/top_panel.rs)
- [deny.toml](deny.toml)
- [examples/README.md](examples/README.md)
- [examples/python/README.md](examples/python/README.md)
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
- [tests/python/release_checklist/README.md](tests/python/release_checklist/README.md)
- [tests/python/release_checklist/check_hover_select_reset.py](tests/python/release_checklist/check_hover_select_reset.py)
- [tests/python/release_checklist/check_parallelism_caching_reentrancy.py](tests/python/release_checklist/check_parallelism_caching_reentrancy.py)
- [tests/python/release_checklist/check_plot_overrides.py](tests/python/release_checklist/check_plot_overrides.py)
- [tests/python/release_checklist/main.py](tests/python/release_checklist/main.py)

</details>



## Purpose and Scope

This document provides an overview of the major architectural components in the Rerun codebase and how they interact. It covers the system's layered structure from SDK interfaces through data storage to visualization, focusing on the relationships between core subsystems.

For detailed information about specific architectural aspects:
- Data flow from logging to visualization: see [Data Flow Pipeline](#2.1)
- Multi-language SDK implementation: see [Multi-Language SDK Architecture](#2.2)
- Type generation from IDL: see [Type System and Code Generation](#2.3)

## System Overview

Rerun's architecture is organized into five major layers that work together to provide multimodal data logging and visualization. The system is built on [Apache Arrow](https://arrow.apache.org/) for high-performance data interchange [ARCHITECTURE.md:49-51]().

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "SDK Layer"
        PythonSDK["Python SDK<br/>rerun_py"]
        RustSDK["Rust SDK<br/>re_sdk"]
        CppSDK["C++ SDK<br/>rerun_c"]
    end
    
    subgraph "FFI Bridges"
        PyO3["PyO3 Bindings<br/>rerun_bindings"]
        RerunC["C FFI Layer<br/>rerun_c"]
    end
    
    subgraph "Core Recording Layer"
        RecStream["RecordingStream<br/>re_sdk::RecordingStream"]
        Batcher["ChunkBatcher<br/>re_chunk::ChunkBatcher"]
    end
    
    subgraph "Storage Layer"
        ChunkStore["ChunkStore<br/>re_chunk_store::ChunkStore"]
        EntityDb["EntityDb<br/>re_entity_db::EntityDb"]
    end
    
    subgraph "Query Layer"
        QueryCache["QueryCache<br/>re_query::QueryCache"]
        DataframeQuery["QueryEngine<br/>re_dataframe::QueryEngine"]
    end
    
    subgraph "Transport & Persistence"
        FileSink["FileSink<br/>.rrd files"]
        GrpcSink["GrpcSink<br/>re_grpc_client"]
        MemorySink["MemorySink<br/>re_sdk::MemorySink"]
    end
    
    PythonSDK --> PyO3
    CppSDK --> RerunC
    RustSDK --> RecStream
    PyO3 --> RecStream
    RerunC --> RecStream
    
    RecStream --> Batcher
    Batcher --> ChunkStore
    
    RecStream --> FileSink
    RecStream --> GrpcSink
    RecStream --> MemorySink
    
    ChunkStore --> EntityDb
    EntityDb --> QueryCache
    DataframeQuery --> EntityDb
```

**Sources:** [rerun_py/Cargo.toml:12-14](), [rerun_py/Cargo.toml:61-86](), [Cargo.toml:71-72](), [Cargo.toml:77-79](), [Cargo.toml:88-88](), [Cargo.toml:99-101](), [ARCHITECTURE.md:15-24]()

## Core Architectural Layers

### SDK Layer

The SDK layer provides user-facing APIs in three languages: Python, Rust, and C++. All SDKs share a common Rust core to ensure consistent behavior [ARCHITECTURE.md:19-21]().

| SDK | Entry Point | FFI Mechanism | Primary Module |
|-----|-------------|---------------|----------------|
| Python | `rerun.init()` | PyO3 (`rerun_bindings`) | [rerun_py/Cargo.toml:12-14]() |
| Rust | `RecordingStreamBuilder` | Direct | [Cargo.toml:99-99]() |
| C++ | `rerun::RecordingStream` | C FFI (`rerun_c`) | [Cargo.toml:101-101]() |

The Python SDK uses PyO3 bindings defined in `rerun_py` (compiled as `rerun_bindings`) to expose Rust functionality [rerun_py/Cargo.toml:12-14](). The C++ SDK uses a minimal C FFI layer in `rerun_c` for ABI stability [Cargo.toml:101-101]().

**Sources:** [rerun_py/Cargo.toml:12-14](), [Cargo.toml:99-101](), [ARCHITECTURE.md:19-21]()

### Recording Stream and Batching

The `RecordingStream` is the primary interface for logging data [Cargo.toml:99-99](). It accepts log calls and forwards them to a `ChunkBatcher` which accumulates rows into `Chunk` objects for efficient transport and storage [Cargo.toml:71-71]().

```mermaid
graph LR
    App["User Application"]
    LogAPI["rr.log()"]
    RecStream["RecordingStream<br/>re_sdk::RecordingStream"]
    Batcher["ChunkBatcher<br/>re_chunk::ChunkBatcher"]
    Chunk["Chunk<br/>re_chunk::Chunk"]
    
    App --> LogAPI
    LogAPI --> RecStream
    RecStream --> Batcher
    Batcher --> Chunk
```

**Sources:** [Cargo.toml:71-71](), [Cargo.toml:99-99](), [ARCHITECTURE.md:19-21]()

### Storage Layer Architecture

The storage layer uses a layered design centered around the `Chunk` (a set of rows for a single entity) and Apache Arrow [ARCHITECTURE.md:51-53]():

1. **ChunkStore** (`re_chunk_store`): Physical storage using Apache Arrow `RecordBatch` wrapped in `Chunk` objects [Cargo.toml:72-72](). It maintains temporal and static indices.
2. **EntityDb** (`re_entity_db`): High-level interface providing an entity-centric view and managing multiple stores for a specific recording [Cargo.toml:77-77]().
3. **QueryCache** (`re_query`): Caches query results to enable the immediate-mode viewer to perform performant per-frame updates [Cargo.toml:88-88](), [ARCHITECTURE.md:88-95]().

**Sources:** [Cargo.toml:72-72](), [Cargo.toml:77-77](), [Cargo.toml:88-88](), [ARCHITECTURE.md:51-53](), [ARCHITECTURE.md:88-95]()

### Query System

Rerun provides multiple query interfaces:

- **Point/Range Queries**: Optimized for the viewer's timeline, finding the most recent value for components at a given time point (Latest-At) or within a range [Cargo.toml:88-88]().
- **Dataframe Query API**: A SQL-like query engine (`re_dataframe`) that allows for complex filtering, sampling, and sparse-filling of data into Arrow `RecordBatch` results [Cargo.toml:75-75]().

**Sources:** [Cargo.toml:75-75](), [Cargo.toml:88-88]()

## Log Sinks and Transport

`RecordingStream` supports multiple sink types to route data [ARCHITECTURE.md:23-24]():
- **FileSink**: Write `.rrd` files using `re_log_encoding` [Cargo.toml:82-82]().
- **GrpcSink**: Stream to a remote viewer or server via `re_grpc_client` [Cargo.toml:78-78]().
- **MemorySink**: Store data in local memory for the embedded viewer [Cargo.toml:118-118]().

**Sources:** [Cargo.toml:78-78](), [Cargo.toml:82-82](), [Cargo.toml:118-118](), [ARCHITECTURE.md:23-24]()

## Type System and Code Generation

Rerun uses a code generation system (`re_types_builder`) to create archetypes, components, and datatypes from FlatBuffers IDL definitions [Cargo.toml:67-67](). This ensures that the Python, Rust, and C++ SDKs all share the same data layout and semantics based on `re_types_core` [Cargo.toml:95-95]().

**Sources:** [Cargo.toml:67-67](), [Cargo.toml:95-95](), [rerun_py/Cargo.toml:82-82]()

## FFI and Memory Management

### Python FFI (PyO3)

Python bindings use PyO3 [rerun_py/Cargo.toml:104-107](). Because Arrow data from Python carries FFI `release` callbacks that may require the Python GIL, Rerun uses specialized mechanisms to handle memory safely across the Rust/Python boundary.

### C++ FFI

The C++ SDK uses a minimal C FFI (`rerun_c`) for ABI stability [Cargo.toml:101-101](). Data transfer is designed for zero-copy efficiency using the Arrow memory format [ARCHITECTURE.md:49-51]().

**Sources:** [rerun_py/Cargo.toml:104-107](), [Cargo.toml:101-101](), [ARCHITECTURE.md:49-51]()

---

# Page: Data Flow Pipeline

# Data Flow Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/store/re_chunk/src/batcher.rs](crates/store/re_chunk/src/batcher.rs)
- [crates/store/re_chunk/src/builder.rs](crates/store/re_chunk/src/builder.rs)
- [crates/store/re_chunk/src/chunk.rs](crates/store/re_chunk/src/chunk.rs)
- [crates/store/re_chunk/src/iter.rs](crates/store/re_chunk/src/iter.rs)
- [crates/store/re_chunk/src/lib.rs](crates/store/re_chunk/src/lib.rs)
- [crates/store/re_chunk/src/merge.rs](crates/store/re_chunk/src/merge.rs)
- [crates/store/re_chunk/src/shuffle.rs](crates/store/re_chunk/src/shuffle.rs)
- [crates/store/re_chunk/src/slice.rs](crates/store/re_chunk/src/slice.rs)
- [crates/store/re_chunk/src/transport.rs](crates/store/re_chunk/src/transport.rs)
- [crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap](crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap)
- [crates/store/re_grpc_client/Cargo.toml](crates/store/re_grpc_client/Cargo.toml)
- [crates/store/re_grpc_client/src/lib.rs](crates/store/re_grpc_client/src/lib.rs)
- [crates/store/re_grpc_server/Cargo.toml](crates/store/re_grpc_server/Cargo.toml)
- [crates/store/re_grpc_server/src/lib.rs](crates/store/re_grpc_server/src/lib.rs)
- [crates/store/re_grpc_server/src/main.rs](crates/store/re_grpc_server/src/main.rs)
- [crates/store/re_log_encoding/Cargo.toml](crates/store/re_log_encoding/Cargo.toml)
- [crates/store/re_log_encoding/src/rrd/chunk_reader.rs](crates/store/re_log_encoding/src/rrd/chunk_reader.rs)
- [crates/store/re_log_encoding/src/rrd/decoder/iterator.rs](crates/store/re_log_encoding/src/rrd/decoder/iterator.rs)
- [crates/store/re_log_encoding/src/rrd/decoder/state_machine.rs](crates/store/re_log_encoding/src/rrd/decoder/state_machine.rs)
- [crates/store/re_log_encoding/src/rrd/decoder/stream.rs](crates/store/re_log_encoding/src/rrd/decoder/stream.rs)
- [crates/store/re_log_encoding/src/rrd/encoder.rs](crates/store/re_log_encoding/src/rrd/encoder.rs)
- [crates/store/re_log_encoding/src/rrd/footer/builders.rs](crates/store/re_log_encoding/src/rrd/footer/builders.rs)
- [crates/store/re_log_encoding/src/rrd/footer/mod.rs](crates/store/re_log_encoding/src/rrd/footer/mod.rs)
- [crates/store/re_log_encoding/src/rrd/footer/raw_rrd_manifest.rs](crates/store/re_log_encoding/src/rrd/footer/raw_rrd_manifest.rs)
- [crates/store/re_log_encoding/src/rrd/footer/rrd_manifest.rs](crates/store/re_log_encoding/src/rrd/footer/rrd_manifest.rs)
- [crates/store/re_log_encoding/src/rrd/footer_reader.rs](crates/store/re_log_encoding/src/rrd/footer_reader.rs)
- [crates/store/re_log_encoding/src/rrd/frames.rs](crates/store/re_log_encoding/src/rrd/frames.rs)
- [crates/store/re_log_encoding/src/rrd/log_msg.rs](crates/store/re_log_encoding/src/rrd/log_msg.rs)
- [crates/store/re_log_encoding/src/rrd/mod.rs](crates/store/re_log_encoding/src/rrd/mod.rs)
- [crates/store/re_log_encoding/tests/footers_and_manifests.rs](crates/store/re_log_encoding/tests/footers_and_manifests.rs)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint_schema.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint_schema.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording_schema.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording_schema.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch_schema.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch_schema.snap)
- [crates/store/re_log_types/src/index/absolute_time_range.rs](crates/store/re_log_types/src/index/absolute_time_range.rs)
- [crates/store/re_log_types/src/index/duration.rs](crates/store/re_log_types/src/index/duration.rs)
- [crates/store/re_log_types/src/index/mod.rs](crates/store/re_log_types/src/index/mod.rs)
- [crates/store/re_log_types/src/index/non_min_i64.rs](crates/store/re_log_types/src/index/non_min_i64.rs)
- [crates/store/re_log_types/src/index/time_cell.rs](crates/store/re_log_types/src/index/time_cell.rs)
- [crates/store/re_log_types/src/index/time_int.rs](crates/store/re_log_types/src/index/time_int.rs)
- [crates/store/re_log_types/src/index/time_point.rs](crates/store/re_log_types/src/index/time_point.rs)
- [crates/store/re_log_types/src/index/time_real.rs](crates/store/re_log_types/src/index/time_real.rs)
- [crates/store/re_log_types/src/index/time_type.rs](crates/store/re_log_types/src/index/time_type.rs)
- [crates/store/re_log_types/src/index/timeline.rs](crates/store/re_log_types/src/index/timeline.rs)
- [crates/store/re_log_types/src/index/timestamp.rs](crates/store/re_log_types/src/index/timestamp.rs)
- [crates/store/re_log_types/src/index/timestamp_format.rs](crates/store/re_log_types/src/index/timestamp_format.rs)
- [crates/store/re_log_types/src/lib.rs](crates/store/re_log_types/src/lib.rs)
- [crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap](crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap)
- [crates/store/re_types_core/src/lib.rs](crates/store/re_types_core/src/lib.rs)
- [crates/store/re_types_core/src/tuid.rs](crates/store/re_types_core/src/tuid.rs)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [crates/top/rerun/src/commands/rrd/route.rs](crates/top/rerun/src/commands/rrd/route.rs)
- [crates/utils/re_byte_size/src/arrow_sizes.rs](crates/utils/re_byte_size/src/arrow_sizes.rs)
- [crates/utils/re_byte_size/src/mem_usage_tree.rs](crates/utils/re_byte_size/src/mem_usage_tree.rs)
- [crates/utils/re_format/Cargo.toml](crates/utils/re_format/Cargo.toml)
- [crates/utils/re_format/src/duration.rs](crates/utils/re_format/src/duration.rs)
- [crates/utils/re_format/src/lib.rs](crates/utils/re_format/src/lib.rs)
- [crates/utils/re_format/src/time.rs](crates/utils/re_format/src/time.rs)
- [crates/utils/re_memory/src/lib.rs](crates/utils/re_memory/src/lib.rs)
- [crates/utils/re_memory/src/memory_limit.rs](crates/utils/re_memory/src/memory_limit.rs)
- [crates/utils/re_quota_channel/src/async_mpsc_channel.rs](crates/utils/re_quota_channel/src/async_mpsc_channel.rs)
- [crates/utils/re_tuid/src/lib.rs](crates/utils/re_tuid/src/lib.rs)
- [crates/viewer/re_component_ui/src/video_timestamp.rs](crates/viewer/re_component_ui/src/video_timestamp.rs)
- [crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs](crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png)
- [crates/viewer/re_ui/src/list_item/navigation.rs](crates/viewer/re_ui/src/list_item/navigation.rs)
- [crates/viewer/re_ui/src/time.rs](crates/viewer/re_ui/src/time.rs)
- [crates/viewer/re_viewer/src/external_memory.rs](crates/viewer/re_viewer/src/external_memory.rs)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)

</details>



This document describes the complete data flow pipeline from user logging calls through FFI bridges, serialization, batching, chunking, storage, and transport. The pipeline is designed around Apache Arrow for efficient zero-copy data handling across language boundaries.

## Overview

Data in Rerun flows through a structured pipeline from SDK logging calls through micro-batching, chunking, and storage into queryable form. The system uses Apache Arrow as its data format throughout, enabling zero-copy data transfers across language boundaries and efficient columnar storage.

The pipeline consists of these key stages:

1.  **Logging API** - Language-specific SDKs (Python, Rust, C++) provide user-facing logging functions.
2.  **FFI Bridge** - Cross-language data transfer using Arrow C Data Interface.
3.  **RecordingStream** - Thread-safe handle managing data flow and sinks.
4.  **ChunkBatcher** - Background thread accumulating rows into `Chunk` objects based on configurable thresholds.
5.  **LogSink** - Destination for chunk data (file, gRPC, memory, etc.).
6.  **ChunkStore** - In-memory indexed storage with multi-timeline support.
7.  **Query APIs** - Latest-at and range queries for accessing stored data.

### End-to-End Data Flow Pipeline
```mermaid
graph TB
    subgraph UserAPICalls["User API Calls"]
        PyLog["rr.log()"]
        RustLog["rec.log()"]
        CppLog["stream.log()"]
    end
    
    subgraph FFIBridges["FFI Bridges"]
        log_arrow_msg["log_arrow_msg()<br/>python_bridge.rs"]
        rr_recording_stream_log["rr_recording_stream_log()<br/>rerun.h"]
    end
    
    subgraph RecordingStreamLayer["RecordingStream Core"]
        RecordingStream["re_sdk::RecordingStream"]
        send_row["send_row()"]
        PendingRow["re_chunk::PendingRow"]
    end
    
    subgraph BatchingThread["ChunkBatcher (Background Thread)"]
        batcher_recv["crossbeam::Receiver"]
        push_pending_row["push_pending_row()"]
        pending_chunks["pending_chunks:<br/>HashMap&lt;EntityPath, ChunkBuilder&gt;"]
        check_flush["Check flush conditions:<br/>time, bytes, rows"]
        drain_pending_chunks["drain_pending_chunks()"]
    end
    
    subgraph ChunkLayer["Chunk Data Structure"]
        Chunk["re_chunk::Chunk:<br/>row_ids, timelines, components"]
        to_transport["to_chunk_batch()"]
        ChunkBatch["ChunkBatch (Arrow RecordBatch)"]
    end
    
    subgraph SinkLayer["LogSink Destinations"]
        LogSinkTrait["re_sdk::sink::LogSink::send()"]
        FileSink["re_sdk::sink::FileSink"]
        GrpcSink["re_sdk::sink::GrpcSink"]
        MemorySink["re_sdk::sink::MemorySinkStorage"]
    end
    
    subgraph StorageLayer["ChunkStore"]
        insert_chunk["re_chunk_store::ChunkStore::insert_chunk()"]
        chunks_per_chunk_id["chunks_per_chunk_id:<br/>HashMap&lt;ChunkId, Arc&lt;Chunk&gt;&gt;"]
    end
    
    PyLog --> log_arrow_msg
    CppLog --> rr_recording_stream_log
    RustLog --> send_row
    log_arrow_msg --> RecordingStream
    rr_recording_stream_log --> RecordingStream
    
    RecordingStream --> send_row
    send_row --> PendingRow
    PendingRow --> batcher_recv
    batcher_recv --> push_pending_row
    push_pending_row --> pending_chunks
    pending_chunks --> check_flush
    check_flush --> drain_pending_chunks
    drain_pending_chunks --> Chunk
    
    Chunk --> to_transport
    to_transport --> ChunkBatch
    ChunkBatch --> LogSinkTrait
    
    LogSinkTrait --> FileSink
    LogSinkTrait --> GrpcSink
    LogSinkTrait --> MemorySink
    
    MemorySink --> insert_chunk
    insert_chunk --> chunks_per_chunk_id
```
Sources: [rerun_py/src/python_bridge.rs:228](), [crates/top/re_sdk/src/recording_stream.rs:927-1032](), [crates/top/re_sdk/src/log_sink.rs:27](), [crates/top/re_sdk/src/recording_stream.rs:12-15]()

## Stage 1: User API to FFI Bridge

### Python API Entry Points

The Python SDK provides high-level logging functions in the `rerun` module. These functions route data to the active `RecordingStream`.

| Function | File Location | Purpose |
| :--- | :--- | :--- |
| `rr.init()` | [rerun_py/rerun_sdk/rerun/__init__.py:193-214]() | Initialize a global recording with application ID. |
| `rr.log()` | [rerun_py/rerun_sdk/rerun/_log.py:49]() | Log archetype data to an entity path. |
| `rr.send_columns()` | [rerun_py/rerun_sdk/rerun/_send_columns.py:75]() | Send columnar data directly as Arrow arrays. |
| `rr.set_time()` | [rerun_py/rerun_sdk/rerun/time.py:217]() | Set timeline values for subsequent logs. |

Sources: [rerun_py/rerun_sdk/rerun/__init__.py:24-216](), [rerun_py/rerun_sdk/rerun/recording_stream.py:153-200]()

### Python FFI Bridge Functions

Python API calls cross into Rust via PyO3 bindings defined in `python_bridge.rs`. The bridge uses Arrow's C Data Interface for zero-copy data transfer.

### Python to Rust FFI Bridge
```mermaid
graph LR
    subgraph PythonSpace["Python Space"]
        rr_log["rr.log(path, archetype)"]
        rr_send_columns["rr.send_columns()"]
    end
    
    subgraph PyO3Layer["PyO3 Bindings (python_bridge.rs)"]
        log_arrow_msg["log_arrow_msg()"]
        send_arrow_chunk["send_arrow_chunk()"]
        PyRecordingStream["PyRecordingInternal"]
        GARBAGE_QUEUE["GARBAGE_QUEUE"]
    end
    
    subgraph RustCore["Rust Core"]
        RecordingStream["re_sdk::RecordingStream"]
        send_row["send_row()"]
        send_chunk["send_chunk()"]
    end
    
    rr_log --> log_arrow_msg
    rr_send_columns --> send_arrow_chunk
    log_arrow_msg --> PyRecordingStream
    send_arrow_chunk --> PyRecordingStream
    PyRecordingStream --> RecordingStream
    RecordingStream --> send_row
    RecordingStream --> send_chunk
    log_arrow_msg --> GARBAGE_QUEUE
```

Key FFI components in `python_bridge.rs`:

| Entity | Purpose |
| :--- | :--- |
| `log_arrow_msg()` | Logs Arrow-encoded component data. [rerun_py/src/python_bridge.rs:228]() |
| `GARBAGE_QUEUE` | Manages Arrow `release` callbacks to avoid deadlocks with the Python GIL. [rerun_py/src/python_bridge.rs:88-92]() |
| `flush_garbage_queue()` | Explicitly triggers deallocation of accumulated Arrow data. [rerun_py/src/python_bridge.rs:97-102]() |

Sources: [rerun_py/src/python_bridge.rs:67-103](), [rerun_py/src/python_bridge.rs:42]()

## Stage 2: RecordingStream and Micro-Batching

### RecordingStream Structure

`RecordingStream` is the primary logging interface. It manages a `ChunkBatcher` and a `LogSink`.

### RecordingStream Architecture
```mermaid
graph TB
    RecordingStream["re_sdk::RecordingStream"]
    
    subgraph RecordingStreamInner["RecordingStreamInner"]
        info["info: StoreInfo"]
        batcher["batcher: re_chunk::ChunkBatcher"]
        sink["sink: Arc&lt;Box&lt;dyn LogSink&gt;&gt;"]
    end
    
    subgraph ChunkBatcher["re_chunk::ChunkBatcher"]
        tx["tx: Sender&lt;PendingRow&gt;"]
        batcher_thread["background thread"]
    end
    
    subgraph LogSinkImpls["re_sdk::sink::LogSink Implementations"]
        FileSinkImpl["FileSink"]
        GrpcSinkImpl["GrpcSink"]
        MemorySinkImpl["MemorySinkStorage"]
    end
    
    RecordingStream --> RecordingStreamInner
    RecordingStreamInner --> info
    RecordingStreamInner --> batcher
    RecordingStreamInner --> sink
    
    batcher --> tx
    batcher --> batcher_thread
    
    sink --> FileSinkImpl
    sink --> GrpcSinkImpl
    sink --> MemorySinkImpl
```

Key methods on `RecordingStream`:

| Method | Line Numbers | Purpose |
| :--- | :--- | :--- |
| `send_row()` | [crates/top/re_sdk/src/recording_stream.rs:927-1032]() | Submits a single row to the background batcher. |
| `send_chunk()` | [crates/top/re_sdk/src/recording_stream.rs:1034-1089]() | Bypasses batcher to send a complete chunk directly to sinks. |
| `flush_blocking()` | [crates/top/re_sdk/src/recording_stream.rs:1159-1187]() | Blocks until the batcher and sink have processed all data. |

Sources: [crates/top/re_sdk/src/recording_stream.rs:12-28](), [crates/top/re_sdk/src/recording_stream.rs:119-173]()

### ChunkBatcher Configuration

The `ChunkBatcher` runs in a background thread, accumulating `PendingRow` entries until flush conditions are met. Configuration is handled via `ChunkBatcherConfig`.

| Config Parameter | Default | Purpose |
| :--- | :--- | :--- |
| `flush_tick` | 200ms | Periodic flush interval. |
| `flush_num_bytes` | 1 MiB | Flush when payload size exceeds threshold. |

Sources: [crates/top/re_sdk/src/recording_stream.rs:12-15](), [rerun_py/src/python_bridge.rs:18]()

## Stage 3: Chunk Data Structure

### Chunk Field Layout

`Chunk` is the fundamental in-memory data structure representing N rows of data for a single entity. It stores row IDs, time columns, and component columns as Apache Arrow arrays.

### Chunk Internal Structure
```mermaid
graph TB
    Chunk["re_chunk::Chunk"]
    
    subgraph Identity["Identity"]
        id["id: ChunkId"]
        entity_path["entity_path: EntityPath"]
    end
    
    subgraph RowIdentifiers["Row Identifiers"]
        row_ids["row_ids: FixedSizeBinaryArray"]
    end
    
    subgraph TimeData["Time Data"]
        timelines["timelines: IntMap&lt;TimelineName, TimeColumn&gt;"]
    end
    
    subgraph ComponentData["Component Data"]
        components["components: ChunkComponents"]
    end
    
    Chunk --> id
    Chunk --> entity_path
    Chunk --> row_ids
    Chunk --> timelines
    Chunk --> components
```

The `ChunkComponents` struct [crates/store/re_chunk/src/chunk.rs:73]() is a wrapper around an `IntMap` of `ComponentIdentifier` to `SerializedComponentColumn`.

Sources: [crates/store/re_chunk/src/chunk.rs:209-228](), [crates/store/re_chunk/src/chunk.rs:72-73]()

## Stage 4: LogSink and Transport

### LogSink Trait

The `LogSink` trait defines the interface for destinations. Sinks receive data once it has been batched into `Chunk` objects.

Available sink implementations:

| Sink Type | File Location | Purpose |
| :--- | :--- | :--- |
| `FileSink` | [rerun_py/rerun_sdk/rerun/sinks.py:209]() | Write to .rrd files on disk. |
| `GrpcSink` | [rerun_py/rerun_sdk/rerun/sinks.py:210]() | Stream to remote viewer via gRPC transport. |
| `MemorySinkStorage` | [crates/top/re_sdk/src/sink.rs:23]() | Capture to in-memory buffer. |
| `BinaryStreamStorage`| [crates/top/re_sdk/src/sink.rs:23]() | Encode to RRD format for in-memory consumption. |

Sources: [crates/top/re_sdk/src/log_sink.rs:27](), [rerun_py/rerun_sdk/rerun/sinks.py:31-34]()

## Stage 5: gRPC Transport Layer

When using `connect_grpc` or `serve_grpc`, data is serialized into Arrow IPC format and sent over gRPC.

* **Server side**: `re_grpc_server` listens for incoming SDK connections and buffers messages for viewers.
* **Client side**: `re_grpc_client` connects to a server to pull data.
* **CLI**: The `rerun` command-line tool can act as a gRPC proxy using `--serve-grpc` [crates/top/rerun/src/commands/entrypoint.rs:118-123]().

Sources: [crates/top/rerun/src/commands/entrypoint.rs:61-68](), [rerun_py/rerun_sdk/rerun/sinks.py:116-171]()

## Stage 6: Storage and Query

Once data reaches the viewer or a server, it is inserted into a `ChunkStore`.

* **ChunkStore**: An in-memory indexed storage for chunks, allowing for efficient time-series queries.
* **Querying**: Supports "latest-at" and "range" queries via the `re_query` crate.
* **Dataframe API**: Allows SQL-like analytics over the stored chunks using the `re_dataframe` crate.

Sources: [crates/store/re_chunk/src/chunk.rs:1-50](), [rerun_py/rerun_bindings/rerun_bindings.pyi:174-212]()

---

# Page: Multi-Language SDK Architecture

# Multi-Language SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/store/re_data_source/src/load_stdin.rs](crates/store/re_data_source/src/load_stdin.rs)
- [crates/store/re_log_encoding/src/lib.rs](crates/store/re_log_encoding/src/lib.rs)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/rerun-cli/Cargo.toml](crates/top/rerun-cli/Cargo.toml)
- [crates/top/rerun/Cargo.toml](crates/top/rerun/Cargo.toml)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [crates/top/rerun/src/commands/mod.rs](crates/top/rerun/src/commands/mod.rs)
- [crates/top/rerun/src/commands/rrd/compare.rs](crates/top/rerun/src/commands/rrd/compare.rs)
- [crates/top/rerun/src/commands/rrd/filter.rs](crates/top/rerun/src/commands/rrd/filter.rs)
- [crates/top/rerun/src/commands/rrd/mod.rs](crates/top/rerun/src/commands/rrd/mod.rs)
- [crates/top/rerun/src/commands/rrd/print.rs](crates/top/rerun/src/commands/rrd/print.rs)
- [crates/top/rerun/src/commands/stdio.rs](crates/top/rerun/src/commands/stdio.rs)
- [crates/top/rerun/src/lib.rs](crates/top/rerun/src/lib.rs)
- [crates/top/rerun_c/src/lib.rs](crates/top/rerun_c/src/lib.rs)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/cpp/clock/main.cpp](examples/cpp/clock/main.cpp)
- [examples/cpp/dna/main.cpp](examples/cpp/dna/main.cpp)
- [examples/python/dna/dna.py](examples/python/dna/dna.py)
- [rerun_cpp/src/rerun/c/rerun.h](rerun_cpp/src/rerun/c/rerun.h)
- [rerun_cpp/src/rerun/error.hpp](rerun_cpp/src/rerun/error.hpp)
- [rerun_cpp/src/rerun/recording_stream.cpp](rerun_cpp/src/rerun/recording_stream.cpp)
- [rerun_cpp/src/rerun/recording_stream.hpp](rerun_cpp/src/rerun/recording_stream.hpp)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_cpp/tests/recording_stream.cpp](rerun_cpp/tests/recording_stream.cpp)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/src/arrow.rs](rerun_py/src/arrow.rs)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)

</details>



## Purpose and Scope

This document explains how Rerun's Python, Rust, and C++ SDKs share a common Rust core while providing language-specific APIs. It covers the Foreign Function Interface (FFI) mechanisms used to bridge each language to the core implementation, ensuring consistency across SDKs while maintaining idiomatic language ergonomics.

For information about how types (archetypes, components, datatypes) are generated for all SDKs, see [Type System and Code Generation](2.3). For details on the data flow pipeline from logging to storage, see [Data Flow Pipeline](2.1).

---

## Architecture Overview

Title: "Multi-Language SDK Architecture Layers"
```mermaid
graph TB
    subgraph "Python SDK"
        PyInit["rerun/__init__.py"]
        PyRecStream["rerun.RecordingStream"]
        PyBindings["rerun_bindings<br/>(PyO3 module)"]
    end
    
    subgraph "C++ SDK"
        CppRecStream["rerun::RecordingStream"]
        CppHeader["rerun.h"]
    end
    
    subgraph "FFI Layers"
        PyO3["python_bridge.rs<br/>(PyO3)"]
        RerunC["rerun_c crate<br/>(C ABI)"]
    end
    
    subgraph "Rust Core"
        ReSdk["re_sdk::RecordingStream"]
        ReSdkBuilder["re_sdk::RecordingStreamBuilder"]
        LogSink["re_sdk::sink::LogSink"]
    end
    
    subgraph "Rust SDK (native)"
        RustPublic["rerun crate<br/>(re-exports re_sdk)"]
    end
    
    PyInit --> PyRecStream
    PyRecStream --> PyBindings
    PyBindings --> PyO3
    PyO3 --> ReSdk
    
    CppRecStream --> CppHeader
    CppHeader --> RerunC
    RerunC --> ReSdk
    
    RustPublic --> ReSdk
    
    ReSdk --> ReSdkBuilder
    ReSdk --> LogSink
```
Sources: [rerun_py/src/python_bridge.rs:143-146](), [rerun_cpp/src/rerun/c/rerun.h:112-112](), [crates/top/re_sdk/src/recording_stream.rs:152-152]()

The Rerun SDK architecture consists of three main layers:
1.  **Language-Specific SDKs**: Python, C++, and Rust APIs providing idiomatic interfaces.
2.  **FFI Layers**: PyO3 for Python ([rerun_py/src/python_bridge.rs:143-146]()) and `rerun_c` for C++ ([rerun_cpp/src/rerun/c/rerun.h:2-4]()).
3.  **Rust Core**: The `re_sdk` crate containing the single source of truth for all SDK functionality.

---

## The Rust Core: `re_sdk`

The `re_sdk` crate serves as the foundation. Its primary entity is the `RecordingStream`, which manages the lifecycle of data from the SDK to a `LogSink`.

### Core Types and Responsibilities

| Type | Responsibility | File |
| :--- | :--- | :--- |
| `RecordingStream` | Primary logging interface; manages `ChunkBatcher`. | [crates/top/re_sdk/src/recording_stream.rs:152-152]() |
| `RecordingStreamBuilder` | Configures `ApplicationId`, `StoreKind`, and `LogSink`. | [crates/top/re_sdk/src/recording_stream.rs:173-191]() |
| `LogSink` | Trait for data destinations (gRPC, file, memory). | [crates/top/re_sdk/src/log_sink.rs:27-27]() |
| `ChunkBatcher` | Aggregates log calls into micro-batches for efficiency. | [crates/top/re_sdk/src/recording_stream.rs:12-15]() |

### Thread Safety and Synchronization
`RecordingStream` is designed to be thread-safe, allowing it to be shared across threads in C++ ([rerun_cpp/src/rerun/c/rerun.h:6-7]()) and Python ([rerun_py/rerun_sdk/rerun/recording_stream.py:159-164]()). Internally, operations are linearized into a pipeline, ensuring that data logged by a single thread maintains its relative order.

Sources: [crates/top/re_sdk/src/recording_stream.rs:1-191](), [rerun_cpp/src/rerun/c/rerun.h:1-112]()

---

## Python SDK via PyO3

The Python SDK leverages PyO3 to create the `rerun_bindings` module ([rerun_py/src/python_bridge.rs:144-146]()). This allows direct calls from Python into Rust without an intermediate C layer.

### The Garbage Queue and GIL Management
When Arrow data is logged from Python, it carries a `release` callback. If this callback runs on the Rust side while Rust is dropping a `LogMsg` (containing an `ArrowRecordBatch`), it may attempt to acquire the Python Global Interpreter Lock (GIL), leading to deadlocks or crashes ([rerun_py/src/python_bridge.rs:67-74]()).

To solve this, Rerun implements a **Garbage Queue**:
1.  Dropped Arrow data is sent to `GARBAGE_QUEUE` via a `crossbeam` channel ([rerun_py/src/python_bridge.rs:88-92]()).
2.  The `flush_garbage_queue` function ([rerun_py/src/python_bridge.rs:97-102]()) is called whenever the GIL is safely held (e.g., during `py.allow_threads()`).
3.  This triggers the Python GC and release callbacks safely within the Python-controlled thread context.

### Python SDK Structure
The Python layer wraps the native bindings to provide a user-friendly API:
- `rerun.init()`: Initializes the global recording ([rerun_py/rerun_sdk/rerun/__init__.py:185-198]()).
- `rerun.log()`: Dispatches data to the active `RecordingStream` ([rerun_py/rerun_sdk/rerun/__init__.py:45-52]()).
- `RecordingStream`: A Python class wrapping the Rust `PyRecordingStream` handle ([rerun_py/rerun_sdk/rerun/recording_stream.py:152-152]()).

Title: "Python to Rust Data Bridge"
```mermaid
graph LR
    subgraph "Python Context"
        PyLog["rerun.log()"]
        PyRec["rerun.RecordingStream"]
    end
    
    subgraph "PyO3 Bridge (python_bridge.rs)"
        PyBind["rerun_bindings"]
        GQueue["GARBAGE_QUEUE"]
    end
    
    subgraph "Rust SDK Core"
        RRec["re_sdk::RecordingStream"]
        Batcher["re_chunk::ChunkBatcher"]
    end
    
    PyLog --> PyRec
    PyRec --> PyBind
    PyBind --> RRec
    RRec --> Batcher
    Batcher -- "Drop Arrow Data" --> GQueue
    GQueue -- "flush_garbage_queue()" --> PyLog
```
Sources: [rerun_py/src/python_bridge.rs:42-103](), [rerun_py/rerun_sdk/rerun/recording_stream.py:152-200]()

---

## C++ SDK via `rerun_c`

The C++ SDK uses an ABI-stable C layer (`rerun_c`) to bridge C++ code to the Rust core.

### The C ABI (`rerun.h`)
The `rerun.h` header defines the stable interface:
- **Handles**: `rr_recording_stream` is an opaque `uint32_t` handle to a Rust-managed stream ([rerun_cpp/src/rerun/c/rerun.h:112-112]()).
- **Strings/Bytes**: Uses `rr_string` and `rr_bytes` structs to pass data without relying on null-termination ([rerun_cpp/src/rerun/c/rerun.h:27-47]()).
- **Arrow Interface**: Integrates with the Arrow C Data Interface (`ArrowArray` and `ArrowSchema`) to pass columnar data efficiently ([rerun_cpp/src/rerun/c/rerun.h:19-19]()).

### C++ Wrapper
The C++ SDK library provides RAII wrappers:
- `rerun::RecordingStream`: Manages the lifecycle of the `rr_recording_stream` handle ([rerun_cpp/src/rerun/recording_stream.hpp:1-50]()).
- `rerun::spawn()`: Uses `rr_spawn_options` to launch the Rerun Viewer process ([rerun_cpp/src/rerun/c/rerun.h:119-158]()).

Title: "C++ SDK to Rust Core via C ABI"
```mermaid
graph LR
    subgraph "C++ SDK"
        CppRec["rerun::RecordingStream"]
        CppLog["rec.log()"]
    end
    
    subgraph "C ABI (rerun_c)"
        CAPI["rr_recording_stream_log()"]
        CStore["rr_store_info"]
    end
    
    subgraph "Rust Core"
        RRec["re_sdk::RecordingStream"]
        RStore["RECORDING_STREAMS (Map)"]
    end
    
    CppLog --> CAPI
    CAPI --> RRec
    CppRec --> CStore
    CStore --> RStore
```
Sources: [rerun_cpp/src/rerun/c/rerun.h:1-195](), [crates/top/rerun_c/src/lib.rs:1-10]()

---

## Consistency and Ergonomics

The architecture ensures that all SDKs benefit from shared logic while feeling native to their respective languages.

### Shared Features
- **Sinks**: All SDKs support `connect_grpc`, `save` (to `.rrd`), and `spawn` ([rerun_py/rerun_sdk/rerun/sinks.py:34-213](), [rerun_cpp/src/rerun/c/rerun.h:119-158]()).
- **Time Management**: Standardized `set_time`, `reset_time`, and `disable_timeline` functions across Python ([rerun_py/rerun_sdk/rerun/__init__.py:220-220]()) and Rust core.
- **Batching**: The `ChunkBatcherConfig` allows all SDKs to tune how data is aggregated before being sent to a sink ([rerun_py/rerun_sdk/rerun/recording_stream.py:194-194](), [crates/top/re_sdk/src/recording_stream.rs:183-183]()).

### Language-Specific Ergonomics
- **Python**: Uses context managers for `RecordingStream` to ensure data is flushed upon exit ([rerun_py/rerun_sdk/rerun/recording_stream.py:166-179]()). It also supports context variables via `contextvars.ContextVar` to track active streams across threads ([rerun_py/rerun_sdk/rerun/recording_stream.py:34-39]()).
- **C++**: Provides a high-level `rerun::RecordingStream` class that wraps the C API and handles error conversion using `rerun::Error` ([rerun_cpp/src/rerun/recording_stream.hpp:1-50]()).
- **Rust**: Provides the `RecordingStreamBuilder` for a fluent configuration API and direct access to the `re_sdk` types without FFI overhead ([crates/top/re_sdk/src/recording_stream.rs:173-191]()).

Sources: [rerun_py/rerun_sdk/rerun/sinks.py:34-213](), [rerun_cpp/src/rerun/c/rerun.h:1-195](), [crates/top/re_sdk/src/recording_stream.rs:1-191](), [rerun_py/rerun_sdk/rerun/recording_stream.py:34-179]()

---

# Page: Type System and Code Generation

# Type System and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build/re_dev_tools/src/build_search_index/ingest/python.rs](crates/build/re_dev_tools/src/build_search_index/ingest/python.rs)
- [crates/build/re_types_builder/Cargo.toml](crates/build/re_types_builder/Cargo.toml)
- [crates/build/re_types_builder/README.md](crates/build/re_types_builder/README.md)
- [crates/build/re_types_builder/src/bin/build_re_types.rs](crates/build/re_types_builder/src/bin/build_re_types.rs)
- [crates/build/re_types_builder/src/codegen/cpp/array_builder.rs](crates/build/re_types_builder/src/codegen/cpp/array_builder.rs)
- [crates/build/re_types_builder/src/codegen/cpp/mod.rs](crates/build/re_types_builder/src/codegen/cpp/mod.rs)
- [crates/build/re_types_builder/src/codegen/docs/mod.rs](crates/build/re_types_builder/src/codegen/docs/mod.rs)
- [crates/build/re_types_builder/src/codegen/docs/website.rs](crates/build/re_types_builder/src/codegen/docs/website.rs)
- [crates/build/re_types_builder/src/codegen/mod.rs](crates/build/re_types_builder/src/codegen/mod.rs)
- [crates/build/re_types_builder/src/codegen/python/mod.rs](crates/build/re_types_builder/src/codegen/python/mod.rs)
- [crates/build/re_types_builder/src/codegen/rust/api.rs](crates/build/re_types_builder/src/codegen/rust/api.rs)
- [crates/build/re_types_builder/src/codegen/rust/arrow.rs](crates/build/re_types_builder/src/codegen/rust/arrow.rs)
- [crates/build/re_types_builder/src/codegen/rust/deserializer.rs](crates/build/re_types_builder/src/codegen/rust/deserializer.rs)
- [crates/build/re_types_builder/src/codegen/rust/reflection.rs](crates/build/re_types_builder/src/codegen/rust/reflection.rs)
- [crates/build/re_types_builder/src/codegen/rust/serializer.rs](crates/build/re_types_builder/src/codegen/rust/serializer.rs)
- [crates/build/re_types_builder/src/docs.rs](crates/build/re_types_builder/src/docs.rs)
- [crates/build/re_types_builder/src/lib.rs](crates/build/re_types_builder/src/lib.rs)
- [crates/build/re_types_builder/src/objects.rs](crates/build/re_types_builder/src/objects.rs)
- [crates/build/re_types_builder/src/report.rs](crates/build/re_types_builder/src/report.rs)
- [crates/build/re_types_builder/src/type_registry.rs](crates/build/re_types_builder/src/type_registry.rs)
- [crates/store/re_log_types/src/instance.rs](crates/store/re_log_types/src/instance.rs)
- [crates/store/re_log_types/src/path/entity_path.rs](crates/store/re_log_types/src/path/entity_path.rs)
- [crates/store/re_log_types/src/path/entity_path_part.rs](crates/store/re_log_types/src/path/entity_path_part.rs)
- [crates/store/re_protos/Cargo.toml](crates/store/re_protos/Cargo.toml)
- [crates/store/re_protos/proto/rerun/v1alpha1/common.proto](crates/store/re_protos/proto/rerun/v1alpha1/common.proto)
- [crates/store/re_protos/src/lib.rs](crates/store/re_protos/src/lib.rs)
- [crates/store/re_protos/src/v1alpha1/rerun.common.v1alpha1.ext.rs](crates/store/re_protos/src/v1alpha1/rerun.common.v1alpha1.ext.rs)
- [crates/store/re_protos/src/v1alpha1/rerun.common.v1alpha1.rs](crates/store/re_protos/src/v1alpha1/rerun.common.v1alpha1.rs)
- [crates/store/re_protos/src/v1alpha1/snapshots/re_protos__v1alpha1__rerun_cloud_v1alpha1_ext__tests__query_tasks_dataframe_schema.snap](crates/store/re_protos/src/v1alpha1/snapshots/re_protos__v1alpha1__rerun_cloud_v1alpha1_ext__tests__query_tasks_dataframe_schema.snap)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/instance_poses3d.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/instance_poses3d.fbs)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/pinhole.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/pinhole.fbs)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/transform3d.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/transform3d.fbs)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/transform_axes3d.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/transform_axes3d.fbs)
- [crates/store/re_sdk_types/definitions/rerun/attributes.fbs](crates/store/re_sdk_types/definitions/rerun/attributes.fbs)
- [crates/store/re_sdk_types/definitions/rerun/components.fbs](crates/store/re_sdk_types/definitions/rerun/components.fbs)
- [crates/store/re_sdk_types/src/components/.gitattributes](crates/store/re_sdk_types/src/components/.gitattributes)
- [crates/store/re_sdk_types/src/components/mod.rs](crates/store/re_sdk_types/src/components/mod.rs)
- [crates/store/re_sdk_types/src/reflection/mod.rs](crates/store/re_sdk_types/src/reflection/mod.rs)
- [crates/store/re_types_core/src/archetype.rs](crates/store/re_types_core/src/archetype.rs)
- [crates/store/re_types_core/src/loggable.rs](crates/store/re_types_core/src/loggable.rs)
- [crates/store/re_types_core/src/reflection.rs](crates/store/re_types_core/src/reflection.rs)
- [crates/store/re_types_core/src/view.rs](crates/store/re_types_core/src/view.rs)
- [crates/top/rerun/src/commands/rrd/verify.rs](crates/top/rerun/src/commands/rrd/verify.rs)
- [crates/utils/re_string_interner/src/lib.rs](crates/utils/re_string_interner/src/lib.rs)
- [docs/snippets/.gitattributes](docs/snippets/.gitattributes)
- [examples/cpp/custom_collection_adapter/README.md](examples/cpp/custom_collection_adapter/README.md)
- [examples/python/objectron/objectron/proto/a_r_capture_metadata.proto](examples/python/objectron/objectron/proto/a_r_capture_metadata.proto)
- [examples/rust/objectron/src/objectron.rs](examples/rust/objectron/src/objectron.rs)
- [rerun_cpp/.gitignore](rerun_cpp/.gitignore)
- [rerun_cpp/README.md](rerun_cpp/README.md)
- [rerun_cpp/arrow_cpp_install.md](rerun_cpp/arrow_cpp_install.md)
- [rerun_cpp/cmake_setup_in_detail.md](rerun_cpp/cmake_setup_in_detail.md)
- [rerun_cpp/docs/Doxyfile](rerun_cpp/docs/Doxyfile)
- [rerun_cpp/src/rerun.hpp](rerun_cpp/src/rerun.hpp)
- [rerun_cpp/src/rerun/components/video_codec.cpp](rerun_cpp/src/rerun/components/video_codec.cpp)
- [rerun_js/scripts/docs.mjs](rerun_js/scripts/docs.mjs)
- [rerun_py/rerun_sdk/rerun/archetypes/geo_points_ext.py](rerun_py/rerun_sdk/rerun/archetypes/geo_points_ext.py)
- [rerun_py/rerun_sdk/rerun/archetypes/video_frame_reference_ext.py](rerun_py/rerun_sdk/rerun/archetypes/video_frame_reference_ext.py)
- [rerun_py/rerun_sdk/rerun/components/clear_is_recursive_ext.py](rerun_py/rerun_sdk/rerun/components/clear_is_recursive_ext.py)
- [rerun_py/rerun_sdk/rerun/components/scale3d_ext.py](rerun_py/rerun_sdk/rerun/components/scale3d_ext.py)
- [rerun_py/rerun_sdk/rerun/datatypes/absolute_time_range_ext.py](rerun_py/rerun_sdk/rerun/datatypes/absolute_time_range_ext.py)
- [tests/rust/re_integration_test/tests/snapshots/add_entity_to_view_text_log_1.png](tests/rust/re_integration_test/tests/snapshots/add_entity_to_view_text_log_1.png)

</details>



## Purpose and Scope

This document describes Rerun's type system and the code generation infrastructure, specifically the `re_types_builder` crate. This system acts as the single source of truth, translating language-agnostic FlatBuffers IDL definitions into type-safe code for Rust, Python, and C++ SDKs. It ensures that archetypes, components, and datatypes remain consistent across all platforms and provides the reflection metadata required by the Rerun Viewer and data store.

---

## Architecture Overview

Rerun uses FlatBuffers IDL (`.fbs` files) to define its data model. The `re_types_builder` system processes these definitions through a multi-phase pipeline to generate SDK code, documentation, and Arrow-based serialization logic.

### Type System Foundation

Title: Type Generation Pipeline
```mermaid
graph TB
    subgraph "Natural Language Space (Definitions)"
        IDL_DEFS["FlatBuffers IDL<br/>.fbs files"]
        DOC_STRINGS["Docstrings<br/>'///' comments"]
        ATTRS["Attributes<br/>attr.rust.derive, etc."]
    end

    subgraph "Code Entity Space (re_types_builder)"
        direction TB
        RE_OBJ["Object struct<br/>crates/build/re_types_builder/src/objects.rs"]
        RE_FIELD["ObjectField struct<br/>crates/build/re_types_builder/src/objects.rs"]
        RE_KIND["ObjectKind enum<br/>Archetype | Component | Datatype"]
        
        REGISTRY["TypeRegistry struct<br/>crates/build/re_types_builder/src/type_registry.rs"]
        CODEGEN_TRAIT["CodeGenerator trait<br/>crates/build/re_types_builder/src/lib.rs"]
    end

    subgraph "Generated SDK Entities"
        RUST_TYPES["Rust Structs/Traits<br/>Loggable, Component, Archetype"]
        PY_TYPES["Python Classes<br/>attrs-based archetypes"]
        CPP_TYPES["C++ Classes<br/>rerun::archetypes::*"]
    end

    IDL_DEFS -->|"Object::from_raw_object()"| RE_OBJ
    RE_OBJ -->|"Objects::from_buf()"| REGISTRY
    REGISTRY -->|"RustCodeGenerator::generate()"| RUST_TYPES
    REGISTRY -->|"PythonCodeGenerator::generate()"| PY_TYPES
    REGISTRY -->|"CppCodeGenerator::generate()"| CPP_TYPES
```
Sources: [crates/build/re_types_builder/src/objects.rs:27-30](), [crates/build/re_types_builder/src/codegen/rust/api.rs:44-50](), [crates/build/re_types_builder/src/codegen/python/mod.rs:112-117](), [crates/build/re_types_builder/src/codegen/cpp/mod.rs:123-129]()

---

## The Semantic Pass (`Objects`)

The semantic pass transforms raw FlatBuffers reflection data into a high-level intermediate representation. The `Objects` struct maintains a map of fully-qualified type names to `Object` definitions [crates/build/re_types_builder/src/objects.rs:27-30]().

### Object Kinds
The system distinguishes between primary kinds of objects [crates/build/re_types_builder/src/objects.rs:87-105]():
1.  **Datatype**: Primitive or composite types (e.g., `Vec3D`).
2.  **Component**: The fundamental unit of logging (e.g., `Position3D`). Every component wraps a datatype or primitive.
3.  **Archetype**: A logical collection of components that are logged together (e.g., `Points3D`).
4.  **View**: Blueprint-specific types for viewer configuration.

### Validation Rules
The `Objects::from_raw_schema` function enforces strict structural rules [crates/build/re_types_builder/src/objects.rs:82-105]():
*   Archetypes may only contain Components as fields.
*   Components and Datatypes may only contain Datatypes or primitives as fields.
*   Views may only contain Archetypes as fields.

Sources: [crates/build/re_types_builder/src/objects.rs:32-111]()

---

## Rust Code Generation and Traits

The `RustCodeGenerator` [crates/build/re_types_builder/src/codegen/rust/api.rs:33-42]() produces the Rust SDK types. It implements the `CodeGenerator` trait, iterating over all discovered objects to produce `.rs` files.

### Core Traits (`re_types_core`)
Generated types implement several key traits defined in `re_types_core`:

*   **`Loggable`**: Defines how a type is serialized to and from Arrow [crates/store/re_types_core/src/loggable.rs:20-81](). It requires `arrow_datatype()` and `to_arrow_opt()`.
*   **`Component`**: Extends `Loggable` by adding a unique `ComponentType` name [crates/store/re_types_core/src/loggable.rs:87-90]().
*   **`Archetype`**: Defines a collection of components, providing metadata about required and recommended components [crates/store/re_types_core/src/archetype.rs:21-23]().

### Serialization Logic
The generator produces optimized serialization code. The generator utilizes `quote_arrow_serializer` [crates/build/re_types_builder/src/codegen/rust/serializer.rs:14-18]() to emit Arrow-specific serialization logic for each object.

Sources: [crates/store/re_types_core/src/loggable.rs:20-90](), [crates/build/re_types_builder/src/codegen/rust/api.rs:142-184](), [crates/build/re_types_builder/src/codegen/rust/serializer.rs:14-20]()

---

## Runtime Reflection

Rerun provides a reflection system to inspect types at runtime without knowing their concrete Rust types. This is used extensively by the Viewer and internal verification tools.

### The `Reflection` Struct
The `Reflection` struct [crates/store/re_types_core/src/reflection.rs:38-42]() acts as a central registry for:
*   `components`: Metadata about every registered component (`ComponentReflectionMap`).
*   `component_identifiers`: Map for looking up descriptors (`ComponentIdentifierReflectionMap`).
*   `archetypes`: Metadata about every registered archetype (`ArchetypeReflectionMap`).

### Reflection Capabilities
*   **Datatype Lookup**: `lookup_datatype` [crates/store/re_types_core/src/reflection.rs:46-55]() allows looking up the Arrow `DataType` for any `ComponentIdentifier`.
*   **Placeholders**: `generic_placeholder_for_datatype` [crates/store/re_types_core/src/reflection.rs:79-180]() generates default "zero" values for Arrow types (e.g., `0` for integers, `false` for booleans).
*   **Enums**: The `Enum` trait [crates/store/re_types_core/src/reflection.rs:11-34]() provides reflection for code-generated enums, including variant names and docstrings.

Title: Reflection Data Flow
```mermaid
graph LR
    subgraph "Reflection System (re_types_core)"
        REF["Reflection struct<br/>reflection.rs:38"]
        COMP_REF["ComponentReflection<br/>reflection.rs"]
        ARCH_REF["ArchetypeReflection<br/>reflection.rs"]
    end

    subgraph "Code Generated Source (re_sdk_types)"
        GEN_REF_FN["generate_reflection()<br/>reflection/mod.rs"]
        GEN_COMP_FN["generate_component_reflection()"]
        GEN_ARCH_FN["generate_archetype_reflection()"]
    end

    GEN_REF_FN -->|"Initializes"| REF
    GEN_COMP_FN -->|"Populates"| COMP_REF
    GEN_ARCH_FN -->|"Populates"| ARCH_REF
    REF --> COMP_REF
    REF --> ARCH_REF
```
Sources: [crates/store/re_types_core/src/reflection.rs:38-66](), [crates/build/re_types_builder/src/codegen/rust/reflection.rs:16-90](), [crates/store/re_sdk_types/src/reflection/mod.rs:26-34]()

---

## Python and C++ Generation

### Python Generation
The `PythonCodeGenerator` [crates/build/re_types_builder/src/codegen/python/mod.rs:97-109]() creates Python classes.
*   **Extensions**: It supports "mixins" via `ExtensionClass` [crates/build/re_types_builder/src/codegen/python/mod.rs:159-208](). If a `_ext.py` file exists, the generated class will inherit from the extension class.
*   **Archetypes**: Generated as `attrs`-defined classes. The generator handles field converter overrides via `FIELD_CONVERTER_SUFFIX` [crates/build/re_types_builder/src/codegen/python/mod.rs:46-46]() and custom `__init__` methods found in extensions [crates/build/re_types_builder/src/codegen/python/mod.rs:173-194]().

### C++ Generation
The `CppCodeGenerator` [crates/build/re_types_builder/src/codegen/cpp/mod.rs:119-121]() produces C++17 headers.
*   **Namespaces**: Objects are placed in namespaces corresponding to their kind (e.g., `rerun::archetypes`, `rerun::components`) [rerun_cpp/src/rerun.hpp:52-57]().
*   **SDK Components**: C++ types utilize `rerun::RecordingStream` [rerun_cpp/README.md:49-51]() for data ingestion, relying on the generated types for serialization.

Sources: [crates/build/re_types_builder/src/codegen/python/mod.rs:159-208](), [rerun_cpp/src/rerun.hpp:52-57](), [rerun_cpp/README.md:49-51]()

---

## Documentation Generation

The system automatically generates Markdown documentation for the Rerun website.
*   **Docstrings**: Markdown from IDL files is preserved and rendered via `doc_as_lines` during codegen [crates/build/re_types_builder/src/codegen/rust/reflection.rs:122-131]().
*   **Links**: Fully-qualified names are converted into links to the appropriate documentation pages using `doc_url` [crates/store/re_types_core/src/loggable.rs:151-163]().

Sources: [crates/store/re_types_core/src/loggable.rs:151-163](), [crates/build/re_types_builder/src/codegen/rust/reflection.rs:122-131]()

---

# Page: SDK Interfaces

# SDK Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [BUILD.md](BUILD.md)
- [README.md](README.md)
- [crates/top/rerun-cli/README.md](crates/top/rerun-cli/README.md)
- [crates/top/rerun/README.md](crates/top/rerun/README.md)
- [crates/viewer/re_viewer/data/quick_start_guides/cpp_connect.md](crates/viewer/re_viewer/data/quick_start_guides/cpp_connect.md)
- [crates/viewer/re_viewer/data/quick_start_guides/cpp_spawn.md](crates/viewer/re_viewer/data/quick_start_guides/cpp_spawn.md)
- [crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.Transform3D.snap](crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.Transform3D.snap)
- [docs/content/reference/migration/migration-0-15.md](docs/content/reference/migration/migration-0-15.md)
- [docs/content/reference/migration/migration-0-20.md](docs/content/reference/migration/migration-0-20.md)
- [docs/content/reference/migration/migration-0-22.md](docs/content/reference/migration/migration-0-22.md)
- [docs/content/reference/migration/migration-0-23.md](docs/content/reference/migration/migration-0-23.md)
- [docs/snippets/all/archetypes/image_column_updates.py](docs/snippets/all/archetypes/image_column_updates.py)
- [docs/snippets/all/archetypes/points3d_column_updates.py](docs/snippets/all/archetypes/points3d_column_updates.py)
- [docs/snippets/all/howto/any_batch_value_column_updates.py](docs/snippets/all/howto/any_batch_value_column_updates.py)
- [docs/snippets/all/howto/any_values_column_updates.py](docs/snippets/all/howto/any_values_column_updates.py)
- [examples/README.md](examples/README.md)
- [examples/python/README.md](examples/python/README.md)
- [examples/python/air_traffic_data/.gitignore](examples/python/air_traffic_data/.gitignore)
- [examples/python/air_traffic_data/air_traffic_data.py](examples/python/air_traffic_data/air_traffic_data.py)
- [examples/python/air_traffic_data/pyproject.toml](examples/python/air_traffic_data/pyproject.toml)
- [rerun_py/README.md](rerun_py/README.md)
- [rerun_py/rerun_sdk/rerun/_baseclasses.py](rerun_py/rerun_sdk/rerun/_baseclasses.py)
- [rerun_py/rerun_sdk/rerun/_log.py](rerun_py/rerun_sdk/rerun/_log.py)
- [rerun_py/rerun_sdk/rerun/_send_columns.py](rerun_py/rerun_sdk/rerun/_send_columns.py)
- [rerun_py/rerun_sdk/rerun/any_batch_value.py](rerun_py/rerun_sdk/rerun/any_batch_value.py)
- [rerun_py/rerun_sdk/rerun/any_value.py](rerun_py/rerun_sdk/rerun/any_value.py)
- [rerun_py/rerun_sdk/rerun/components/color.py](rerun_py/rerun_sdk/rerun/components/color.py)
- [rerun_py/rerun_sdk/rerun/components/color_ext.py](rerun_py/rerun_sdk/rerun/components/color_ext.py)
- [rerun_py/rerun_sdk/rerun/components/view_coordinates_ext.py](rerun_py/rerun_sdk/rerun/components/view_coordinates_ext.py)
- [rerun_py/rerun_sdk/rerun/datatypes/rgba32_ext.py](rerun_py/rerun_sdk/rerun/datatypes/rgba32_ext.py)
- [rerun_py/rerun_sdk/rerun/dynamic_archetype.py](rerun_py/rerun_sdk/rerun/dynamic_archetype.py)
- [rerun_py/rerun_sdk/rerun/time.py](rerun_py/rerun_sdk/rerun/time.py)
- [rerun_py/tests/unit/test_any_values.py](rerun_py/tests/unit/test_any_values.py)
- [rerun_py/tests/unit/test_archetype_builder.py](rerun_py/tests/unit/test_archetype_builder.py)
- [rerun_py/tests/unit/test_archetype_str.py](rerun_py/tests/unit/test_archetype_str.py)
- [rerun_py/tests/unit/test_rgba32.py](rerun_py/tests/unit/test_rgba32.py)
- [rerun_py/tests/unit/test_time.py](rerun_py/tests/unit/test_time.py)
- [rerun_py/tests/unit/test_time_column.py](rerun_py/tests/unit/test_time_column.py)
- [rust-toolchain](rust-toolchain)
- [tests/python/release_checklist/README.md](tests/python/release_checklist/README.md)
- [tests/python/release_checklist/check_hover_select_reset.py](tests/python/release_checklist/check_hover_select_reset.py)
- [tests/python/release_checklist/check_parallelism_caching_reentrancy.py](tests/python/release_checklist/check_parallelism_caching_reentrancy.py)
- [tests/python/release_checklist/check_plot_overrides.py](tests/python/release_checklist/check_plot_overrides.py)
- [tests/python/release_checklist/main.py](tests/python/release_checklist/main.py)

</details>



This page provides an overview of Rerun's language-specific Software Development Kits (SDKs) and their common patterns. These SDKs allow users to log and visualize data in Python, Rust, and C++, all sharing a common Rust core implementation. For detailed information on specific SDKs, see [Python SDK](#3.1), [C++ SDK](#3.2), and [Rust SDK](#3.3).

## SDK Architecture Overview

Rerun's SDK architecture follows a layered approach, with all SDKs communicating with a shared Rust core implementation. Python and C++ interact with the core via FFI layers (`PyO3` and `rerun_c` respectively).

Title: SDK Language Bridging
```mermaid
graph TD
    subgraph "User Applications"
        PythonApp["Python Application"]
        RustApp["Rust Application"]
        CppApp["C++ Application"]
    end
    
    subgraph "SDK Layer"
        PythonSDK["Python SDK<br/>'rerun_py'"]
        RustSDK["Rust SDK<br/>'re_sdk'"]
        CppSDK["C++ SDK<br/>'rerun_cpp'"]
        
        CppSDK --> CAPI["C ABI<br/>'rerun_c'"]
        CAPI --> RustCore["Rust Core<br/>'re_sdk'"]
        
        PythonSDK --> PyBridge["'python_bridge.rs'"]
        PyBridge --> RustCore
        
        RustSDK --> RustCore
    end
    
    subgraph "Transport & Sinks"
        RustCore --> LogSink["'LogSink' Abstraction"]
        LogSink --> GrpcSink["'GrpcSink'"]
        LogSink --> FileSink["'FileSink' (.rrd)"]
        LogSink --> MemorySink["'MemorySink'"]
    end
    
    PythonApp --> PythonSDK
    RustApp --> RustSDK
    CppApp --> CppSDK
```

Sources:
- [rerun_py/README.md:62-81]()
- [rerun_py/rerun_sdk/rerun/_log.py:7-10]()
- [BUILD.md:184-199]()

## Common Interface: RecordingStream

The central concept across all SDKs is the `RecordingStream`, which handles the lifecycle of a single "recording" (a stream of data associated with a specific `ApplicationId` and `RecordingId`).

Title: RecordingStream Entity Mapping
```mermaid
classDiagram
    class RecordingStream {
        <<re_sdk::RecordingStream>>
        +init(ApplicationId)
        +set_global()
        +set_thread_local()
        +is_enabled() bool
        +connect_grpc(url)
        +spawn(rr_spawn_options)
        +save(path)
        +log(EntityPath, Archetype)
        +send_columns(Timeline, TimeColumn, ComponentColumn)
        +flush_blocking()
    }
    class RecordingStreamBuilder {
        <<re_sdk::RecordingStreamBuilder>>
        +new(ApplicationId)
        +recording_id(RecordingId)
        +spawn() RecordingStream
        +save(path) RecordingStream
    }
    RecordingStreamBuilder ..> RecordingStream : creates
```

Sources:
- [rerun_py/rerun_sdk/rerun/_log.py:91-101]()
- [docs/content/reference/migration/migration-0-23.md:132-145]()
- [rerun_cpp/src/rerun/recording_stream.hpp:26-50]() (referenced from existing content)

### Creating a RecordingStream

Across all SDKs, the first step is to create a `RecordingStream`. Most users use the global recording stream initialized via an `init` call.

#### Python
In Python, `rr.init()` sets up a global recording stream [rerun_py/rerun_sdk/rerun/_log.py:94-95](). You can also create explicit instances using the `RecordingStream` class. Note that `rr.new_recording` is deprecated in favor of the direct constructor [docs/content/reference/migration/migration-0-23.md:132-145]().
```python
import rerun as rr
rr.init("my_app", spawn=True) # Global
rec = rr.RecordingStream("my_app") # Explicit
```
Sources: [README.md:38-53](), [rerun_py/README.md:26-36](), [docs/content/reference/migration/migration-0-23.md:132-145]()

#### Rust
Rust uses a `RecordingStreamBuilder` to configure the stream and its destination (sink) simultaneously.
```rust
let rec = rerun::RecordingStreamBuilder::new("my_app").spawn()?;
```
Sources: [docs/content/reference/migration/migration-0-22.md:100-118]()

#### C++
C++ provides a `rerun::RecordingStream` class that wraps the `rerun_c` handles.
```cpp
auto rec = rerun::RecordingStream("my_app");
rec.spawn();
```
Sources: [docs/content/reference/migration/migration-0-22.md:164-185]()

## Data Logging and Time

The primary entry point for logging data is the `log` function [rerun_py/rerun_sdk/rerun/_log.py:20-27](). In modern Rerun (v0.22+), logging supports partial updates via `from_fields` (Python) or `update_fields` (Rust/C++) to update specific components of an archetype without clearing others [docs/content/reference/migration/migration-0-22.md:44-61]().

### Time Management
Time is managed via timelines. In Python, `rr.set_time` replaces deprecated sequence/secs/nanos specific functions [docs/content/reference/migration/migration-0-23.md:55-68](). It requires explicit specification of `sequence`, `duration`, or `timestamp` [rerun_py/rerun_sdk/rerun/_send_columns.py:60-91]().

| Feature | Python | Rust | C++ |
|---------|--------|------|-----|
| Main Log | `rr.log()` [rerun_py/rerun_sdk/rerun/_log.py:20-27]() | `rec.log()` | `rec.log()` |
| Set Time | `rr.set_time()` [docs/content/reference/migration/migration-0-23.md:55-57]() | `rec.set_time()` | `rec.set_time_duration()` |
| Bulk Data | `rr.send_columns()` [rerun_py/rerun_sdk/rerun/_send_columns.py:190-200]() | `rec.send_columns()` | `rec.send_columns()` |

## Directing Output (Sinks)

After creating a `RecordingStream`, you must direct where the data should go. For more details on these destinations, see [RecordingStream and LogSinks](#3.4).

| Method | Description | Implementation Pointer |
|--------|-------------|----------------|
| `spawn()` | Spawns a Rerun Viewer and connects via gRPC. | [README.md:43-43]() |
| `connect_grpc()` | Connects to a remote viewer. | [README.md:45-45]() |
| `save(path)` | Streams all logs to disk as an `.rrd` file. | [README.md:44-44]() |

Sources:
- [README.md:38-53]()
- [rerun_py/README.md:46-60]()

## Language-Specific SDK Details

### Python SDK
The Python SDK provides high-level abstractions like `Archetype` [rerun_py/rerun_sdk/rerun/_baseclasses.py:90-123]() and `AnyValues` [rerun_py/rerun_sdk/rerun/any_value.py:10-28]() for logging arbitrary data. It handles `numpy` arrays and `pyarrow` arrays natively [rerun_py/rerun_sdk/rerun/any_value.py:58-64](). 
For details, see [Python SDK](#3.1).

Sources:
- [rerun_py/rerun_sdk/rerun/any_value.py:10-76]()
- [rerun_py/rerun_sdk/rerun/_baseclasses.py:90-154]()
- [rerun_py/tests/unit/test_any_values.py:12-25]()

### C++ SDK
The C++ SDK is a library providing a type-safe interface over the `rerun_c` FFI layer. It integrates via CMake and manages dependencies like Apache Arrow [BUILD.md:184-199]().
For details, see [C++ SDK](#3.2).

Sources:
- [BUILD.md:184-199]()
- [docs/content/reference/migration/migration-0-23.md:46-53]()

### Rust SDK
The Rust SDK (`rerun` crate) is the native implementation. It provides the most performant access to the logging pipeline without FFI overhead and supports direct usage of `RecordingStreamBuilder` [README.md:68-68]().
For details, see [Rust SDK](#3.3).

Sources:
- [README.md:68-68]()
- [docs/content/reference/migration/migration-0-23.md:38-44]()

## C ABI Interface (`rerun_c`)

The `rerun_c` crate defines the stable C ABI that both Python and C++ use to talk to the Rust core.

Title: C ABI Bridge Mechanism
```mermaid
graph LR
    subgraph "C ABI (rerun.h)"
        Handle["'rr_recording_stream' (uint32_t)"]
        LogFn["'rr_recording_stream_log'"]
        SpawnFn["'rr_recording_stream_spawn'"]
    end
    
    subgraph "Rust Implementation (rerun_c/src/lib.rs)"
        Map["Static Map: Handle -> 'Arc<RecordingStream>'"]
        Impl["'re_sdk::RecordingStream'"]
    end
    
    LogFn --> Map
    Map --> Impl
```

Sources:
- [.gitignore:18-19]()
- [BUILD.md:184-199]()

## Error Handling

Each SDK handles errors according to language idioms:
- **Python**: Uses a `strict_mode` setting. When enabled, validation errors raise exceptions; otherwise, they are logged as warnings to the `__warnings/` entity path [docs/content/reference/migration/migration-0-23.md:7-9](). The `@catch_and_log_exceptions` decorator is used extensively [rerun_py/rerun_sdk/rerun/_log.py:19-27]().
- **Rust**: Uses standard `Result` patterns for logging operations.
- **C++**: Uses `rerun::Error` types for operation results.

Sources:
- [rerun_py/rerun_sdk/rerun/_log.py:10-27]()
- [docs/content/reference/migration/migration-0-23.md:7-11]()
- [rerun_py/rerun_sdk/rerun/error_utils.py:10-15]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/store/re_importer/src/importer_urdf/urdf_tree.rs](crates/store/re_importer/src/importer_urdf/urdf_tree.rs)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [crates/viewer/re_viewer/src/startup_options.rs](crates/viewer/re_viewer/src/startup_options.rs)
- [crates/viewer/re_viewer/src/web.rs](crates/viewer/re_viewer/src/web.rs)
- [crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.Transform3D.snap](crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.Transform3D.snap)
- [docs/content/howto/logging-and-ingestion/urdf.md](docs/content/howto/logging-and-ingestion/urdf.md)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/content/reference/migration/migration-0-15.md](docs/content/reference/migration/migration-0-15.md)
- [docs/content/reference/migration/migration-0-20.md](docs/content/reference/migration/migration-0-20.md)
- [docs/content/reference/migration/migration-0-22.md](docs/content/reference/migration/migration-0-22.md)
- [docs/content/reference/migration/migration-0-23.md](docs/content/reference/migration/migration-0-23.md)
- [docs/content/reference/types/archetypes/depth_image.md](docs/content/reference/types/archetypes/depth_image.md)
- [docs/content/reference/types/archetypes/encoded_image.md](docs/content/reference/types/archetypes/encoded_image.md)
- [docs/content/reference/types/archetypes/image.md](docs/content/reference/types/archetypes/image.md)
- [docs/content/reference/types/archetypes/points3d.md](docs/content/reference/types/archetypes/points3d.md)
- [docs/content/reference/types/archetypes/segmentation_image.md](docs/content/reference/types/archetypes/segmentation_image.md)
- [docs/content/reference/types/archetypes/tensor.md](docs/content/reference/types/archetypes/tensor.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/all/archetypes/image_column_updates.py](docs/snippets/all/archetypes/image_column_updates.py)
- [docs/snippets/all/archetypes/points3d_column_updates.py](docs/snippets/all/archetypes/points3d_column_updates.py)
- [docs/snippets/all/howto/any_batch_value_column_updates.py](docs/snippets/all/howto/any_batch_value_column_updates.py)
- [docs/snippets/all/howto/any_values_column_updates.py](docs/snippets/all/howto/any_values_column_updates.py)
- [docs/snippets/all/views/bar_chart.py](docs/snippets/all/views/bar_chart.py)
- [docs/snippets/all/views/graph.py](docs/snippets/all/views/graph.py)
- [docs/snippets/all/views/tensor.py](docs/snippets/all/views/tensor.py)
- [docs/snippets/all/views/timeseries.py](docs/snippets/all/views/timeseries.py)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [examples/python/air_traffic_data/.gitignore](examples/python/air_traffic_data/.gitignore)
- [examples/python/air_traffic_data/air_traffic_data.py](examples/python/air_traffic_data/air_traffic_data.py)
- [examples/python/air_traffic_data/pyproject.toml](examples/python/air_traffic_data/pyproject.toml)
- [examples/python/animated_urdf/README.md](examples/python/animated_urdf/README.md)
- [examples/python/animated_urdf/animated_urdf.py](examples/python/animated_urdf/animated_urdf.py)
- [examples/python/animated_urdf/pyproject.toml](examples/python/animated_urdf/pyproject.toml)
- [examples/python/blueprint/blueprint.py](examples/python/blueprint/blueprint.py)
- [examples/rust/animated_urdf/src/main.rs](examples/rust/animated_urdf/src/main.rs)
- [rerun_cpp/src/rerun/archetypes/depth_image.cpp](rerun_cpp/src/rerun/archetypes/depth_image.cpp)
- [rerun_cpp/src/rerun/archetypes/encoded_image.hpp](rerun_cpp/src/rerun/archetypes/encoded_image.hpp)
- [rerun_cpp/src/rerun/archetypes/encoded_image_ext.cpp](rerun_cpp/src/rerun/archetypes/encoded_image_ext.cpp)
- [rerun_cpp/src/rerun/archetypes/image.cpp](rerun_cpp/src/rerun/archetypes/image.cpp)
- [rerun_cpp/src/rerun/archetypes/image.hpp](rerun_cpp/src/rerun/archetypes/image.hpp)
- [rerun_cpp/src/rerun/archetypes/points3d.cpp](rerun_cpp/src/rerun/archetypes/points3d.cpp)
- [rerun_cpp/src/rerun/archetypes/segmentation_image.cpp](rerun_cpp/src/rerun/archetypes/segmentation_image.cpp)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_js/package.json](rerun_js/package.json)
- [rerun_js/web-viewer-react/index.js](rerun_js/web-viewer-react/index.js)
- [rerun_js/web-viewer/index.ts](rerun_js/web-viewer/index.ts)
- [rerun_js/yarn.lock](rerun_js/yarn.lock)
- [rerun_notebook/README.md](rerun_notebook/README.md)
- [rerun_notebook/build.mjs](rerun_notebook/build.mjs)
- [rerun_notebook/package-lock.json](rerun_notebook/package-lock.json)
- [rerun_notebook/package.json](rerun_notebook/package.json)
- [rerun_notebook/src/js/widget.ts](rerun_notebook/src/js/widget.ts)
- [rerun_notebook/src/rerun_notebook/__init__.py](rerun_notebook/src/rerun_notebook/__init__.py)
- [rerun_notebook/src/rerun_notebook/asset_server.py](rerun_notebook/src/rerun_notebook/asset_server.py)
- [rerun_notebook/src/rerun_notebook/error_widget.js](rerun_notebook/src/rerun_notebook/error_widget.js)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/__init__.py](rerun_py/rerun_bindings/__init__.py)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_bindings/types.py](rerun_py/rerun_bindings/types.py)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_baseclasses.py](rerun_py/rerun_sdk/rerun/_baseclasses.py)
- [rerun_py/rerun_sdk/rerun/_log.py](rerun_py/rerun_sdk/rerun/_log.py)
- [rerun_py/rerun_sdk/rerun/_send_columns.py](rerun_py/rerun_sdk/rerun/_send_columns.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/_tracing_session.py](rerun_py/rerun_sdk/rerun/_tracing_session.py)
- [rerun_py/rerun_sdk/rerun/any_batch_value.py](rerun_py/rerun_sdk/rerun/any_batch_value.py)
- [rerun_py/rerun_sdk/rerun/any_value.py](rerun_py/rerun_sdk/rerun/any_value.py)
- [rerun_py/rerun_sdk/rerun/archetypes/arrows2d.py](rerun_py/rerun_sdk/rerun/archetypes/arrows2d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/arrows3d.py](rerun_py/rerun_sdk/rerun/archetypes/arrows3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/bar_chart.py](rerun_py/rerun_sdk/rerun/archetypes/bar_chart.py)
- [rerun_py/rerun_sdk/rerun/archetypes/boxes2d.py](rerun_py/rerun_sdk/rerun/archetypes/boxes2d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/boxes3d.py](rerun_py/rerun_sdk/rerun/archetypes/boxes3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/capsules3d.py](rerun_py/rerun_sdk/rerun/archetypes/capsules3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/depth_image.py](rerun_py/rerun_sdk/rerun/archetypes/depth_image.py)
- [rerun_py/rerun_sdk/rerun/archetypes/ellipsoids3d.py](rerun_py/rerun_sdk/rerun/archetypes/ellipsoids3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/encoded_image.py](rerun_py/rerun_sdk/rerun/archetypes/encoded_image.py)
- [rerun_py/rerun_sdk/rerun/archetypes/encoded_image_ext.py](rerun_py/rerun_sdk/rerun/archetypes/encoded_image_ext.py)
- [rerun_py/rerun_sdk/rerun/archetypes/graph_edges.py](rerun_py/rerun_sdk/rerun/archetypes/graph_edges.py)
- [rerun_py/rerun_sdk/rerun/archetypes/graph_nodes.py](rerun_py/rerun_sdk/rerun/archetypes/graph_nodes.py)
- [rerun_py/rerun_sdk/rerun/archetypes/image.py](rerun_py/rerun_sdk/rerun/archetypes/image.py)
- [rerun_py/rerun_sdk/rerun/archetypes/line_strips2d.py](rerun_py/rerun_sdk/rerun/archetypes/line_strips2d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/line_strips3d.py](rerun_py/rerun_sdk/rerun/archetypes/line_strips3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/mesh3d.py](rerun_py/rerun_sdk/rerun/archetypes/mesh3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/points2d.py](rerun_py/rerun_sdk/rerun/archetypes/points2d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/points3d.py](rerun_py/rerun_sdk/rerun/archetypes/points3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/segmentation_image.py](rerun_py/rerun_sdk/rerun/archetypes/segmentation_image.py)
- [rerun_py/rerun_sdk/rerun/archetypes/tensor.py](rerun_py/rerun_sdk/rerun/archetypes/tensor.py)
- [rerun_py/rerun_sdk/rerun/archetypes/text_document.py](rerun_py/rerun_sdk/rerun/archetypes/text_document.py)
- [rerun_py/rerun_sdk/rerun/archetypes/text_log.py](rerun_py/rerun_sdk/rerun/archetypes/text_log.py)
- [rerun_py/rerun_sdk/rerun/blueprint/__init__.py](rerun_py/rerun_sdk/rerun/blueprint/__init__.py)
- [rerun_py/rerun_sdk/rerun/blueprint/api.py](rerun_py/rerun_sdk/rerun/blueprint/api.py)
- [rerun_py/rerun_sdk/rerun/blueprint/containers.py](rerun_py/rerun_sdk/rerun/blueprint/containers.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/bar_chart_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/bar_chart_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/spatial2d_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/spatial2d_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/spatial3d_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/spatial3d_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/tensor_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/tensor_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/text_document_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/text_document_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/text_log_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/text_log_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/time_series_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/time_series_view.py)
- [rerun_py/rerun_sdk/rerun/components/color.py](rerun_py/rerun_sdk/rerun/components/color.py)
- [rerun_py/rerun_sdk/rerun/components/color_ext.py](rerun_py/rerun_sdk/rerun/components/color_ext.py)
- [rerun_py/rerun_sdk/rerun/components/view_coordinates_ext.py](rerun_py/rerun_sdk/rerun/components/view_coordinates_ext.py)
- [rerun_py/rerun_sdk/rerun/datatypes/rgba32_ext.py](rerun_py/rerun_sdk/rerun/datatypes/rgba32_ext.py)
- [rerun_py/rerun_sdk/rerun/dynamic_archetype.py](rerun_py/rerun_sdk/rerun/dynamic_archetype.py)
- [rerun_py/rerun_sdk/rerun/notebook.py](rerun_py/rerun_sdk/rerun/notebook.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/rerun_sdk/rerun/time.py](rerun_py/rerun_sdk/rerun/time.py)
- [rerun_py/rerun_sdk/rerun/urdf.py](rerun_py/rerun_sdk/rerun/urdf.py)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)
- [rerun_py/src/tracing_session.rs](rerun_py/src/tracing_session.rs)
- [rerun_py/src/urdf.rs](rerun_py/src/urdf.rs)
- [rerun_py/tests/unit/test_any_values.py](rerun_py/tests/unit/test_any_values.py)
- [rerun_py/tests/unit/test_archetype_builder.py](rerun_py/tests/unit/test_archetype_builder.py)
- [rerun_py/tests/unit/test_archetype_str.py](rerun_py/tests/unit/test_archetype_str.py)
- [rerun_py/tests/unit/test_rgba32.py](rerun_py/tests/unit/test_rgba32.py)
- [rerun_py/tests/unit/test_time.py](rerun_py/tests/unit/test_time.py)
- [rerun_py/tests/unit/test_time_column.py](rerun_py/tests/unit/test_time_column.py)
- [rerun_py/tests/unit/test_tracing_session.py](rerun_py/tests/unit/test_tracing_session.py)
- [rerun_py/tests/unit/test_urdf_tree.py](rerun_py/tests/unit/test_urdf_tree.py)
- [scripts/ci/publish_wheels.py](scripts/ci/publish_wheels.py)
- [tests/assets/rrd/snippets/howto/load_urdf.rrd](tests/assets/rrd/snippets/howto/load_urdf.rrd)
- [tests/assets/rrd/snippets/views/bar_chart.rrd](tests/assets/rrd/snippets/views/bar_chart.rrd)
- [tests/python/blueprint/main.py](tests/python/blueprint/main.py)

</details>



The Python SDK provides a high-level interface for logging data to Rerun, implemented as a PyO3-based FFI bridge to the Rust core SDK. The SDK exposes logging APIs, recording stream management, and sink configuration through the `rerun` Python package, which wraps the compiled `rerun_bindings` native extension module.

For information about the Rust SDK core that underlies this implementation, see [Rust SDK](#3.3). For details about data storage and queries, see [Data Storage and Query System](#4).

## Architecture Overview

The Python SDK implements a three-layer architecture: (1) high-level Python API in `rerun_py/rerun_sdk/rerun/`, (2) PyO3 FFI bindings in `rerun_py/src/`, and (3) the Rust core SDK from `crates/top/re_sdk/`.

### SDK Layer Structure

Title: Python SDK Architecture Layers
```mermaid
graph TB
    subgraph "Python User Space"
        UserCode["User Python Code"]
        InitFunc["rerun.init()"]
        LogFunc["rerun.log()"]
        RecStreamPy["rerun.RecordingStream"]
    end
    
    subgraph "Python API Layer"
        RerunInit["rerun/__init__.py"]
        RecStreamMod["recording_stream.py"]
        SinksMod["sinks.py"]
        SendColumnsMod["_send_columns.py"]
    end
    
    subgraph "PyO3 FFI Bindings"
        BindingsModule["rerun_bindings<br/>(PyO3 module)"]
        PyRecStream["bindings.PyRecordingStream"]
        PyChunkBatcher["bindings.ChunkBatcherConfig"]
        PySinks["bindings.FileSink<br/>bindings.GrpcSink"]
    end
    
    subgraph "Rust FFI Bridge"
        PythonBridgeRs["python_bridge.rs"]
        NewRecordingFn["new_recording()"]
        LogArrowMsg["log_arrow_msg()"]
        SetSinksFn["set_sinks()"]
        AllRecordings["ALL_RECORDINGS<br/>static Mutex<Vec>"]
        GarbageQueue["GARBAGE_QUEUE<br/>crossbeam channel"]
    end
    
    subgraph "Rust Core SDK"
        ReSdk["re_sdk::RecordingStream"]
        ChunkBatcher["re_chunk::ChunkBatcher"]
        LogSinkTrait["re_sdk::sink::LogSink"]
    end
    
    UserCode --> InitFunc
    UserCode --> LogFunc
    InitFunc --> RecStreamPy
    LogFunc --> RecStreamMod
    RecStreamPy --> RecStreamMod
    
    RerunInit --> BindingsModule
    RecStreamMod --> PyRecStream
    SinksMod --> PySinks
    SendColumnsMod --> PyRecStream
    
    PyRecStream --> PythonBridgeRs
    PyChunkBatcher --> PythonBridgeRs
    PySinks --> PythonBridgeRs
    
    NewRecordingFn --> ReSdk
    LogArrowMsg --> ReSdk
    SetSinksFn --> ReSdk
    PythonBridgeRs --> AllRecordings
    PythonBridgeRs --> GarbageQueue
    
    ReSdk --> ChunkBatcher
    ReSdk --> LogSinkTrait
```
Sources: [rerun_py/rerun_sdk/rerun/__init__.py:24-90](), [rerun_py/src/python_bridge.rs:144-154](), [rerun_py/rerun_sdk/rerun/recording_stream.py:151-200]()

## FFI Bridge Layer

The FFI bridge in `rerun_py/src/python_bridge.rs` implements the `rerun_bindings` PyO3 module that exposes Rust functionality to Python. This bridge manages Python-Rust interop, memory safety across the FFI boundary, and GIL (Global Interpreter Lock) interactions.

### PyO3 Module Structure

Title: PyO3 Module Entity Map
```mermaid
graph TB
    subgraph "PyO3 Module Definition"
        PyModuleDef["#[pymodule] rerun_bindings"]
        ModFunctions["new_recording()<br/>new_blueprint()<br/>log_arrow_msg()<br/>set_sinks()<br/>shutdown()"]
        ModClasses["PyRecordingStream<br/>PyChunkBatcherConfig<br/>PyMemorySinkStorage<br/>PyFileSink<br/>PyGrpcSink"]
    end
    
    subgraph "Recording Stream Management"
        PyRecStream["PyRecordingInternal<br/>(wrapper struct)"]
        AllRecordings["ALL_RECORDINGS<br/>OnceLock<Mutex<Vec>>"]
        RustRecStream["re_sdk::RecordingStream<br/>(inner)"]
    end
    
    subgraph "Arrow Memory Management"
        GarbageQueue["GARBAGE_QUEUE<br/>LazyLock<(GarbageSender, GarbageReceiver)>"]
        OnRelease["BatcherHooks::on_release"]
        FlushGarbage["flush_garbage_queue()"]
    end
    
    subgraph "Sink Types"
        PyMemSink["PyMemorySinkStorage"]
        PyBinSink["PyBinaryStreamStorage"]
        PyFileSinkCls["FileSink"]
        PyGrpcSinkCls["GrpcSink"]
    end
    
    PyModuleDef --> ModFunctions
    PyModuleDef --> ModClasses
    ModFunctions --> PyRecStream
    ModFunctions --> AllRecordings
    
    PyRecStream --> RustRecStream
    AllRecordings --> RustRecStream
    
    RustRecStream --> OnRelease
    OnRelease --> GarbageQueue
    GarbageQueue --> FlushGarbage
    
    ModClasses --> PyMemSink
    ModClasses --> PyBinSink
    ModClasses --> PyFileSinkCls
    ModClasses --> PyGrpcSinkCls
```
Sources: [rerun_py/src/python_bridge.rs:43-61](), [rerun_py/src/python_bridge.rs:88-102](), [rerun_py/rerun_bindings/rerun_bindings.pyi:228-240]()

### Recording Stream Lifecycle

The `PyRecordingStream` class (defined in `rerun_bindings`) wraps the Rust `re_sdk::RecordingStream` [rerun_py/rerun_bindings/rerun_bindings.pyi:228-228](). All recording streams are tracked in the static `ALL_RECORDINGS` mutex at [rerun_py/src/python_bridge.rs:50-52]() to maintain ownership and prevent premature deallocation from Python's garbage collector.

When creating a recording, the SDK:
1. Creates a `RecordingStreamBuilder` with the application ID [crates/top/re_sdk/src/recording_stream.rs:173-191]().
2. Configures `BatcherHooks` to route dropped chunks to the garbage queue.
3. Registers the stream in `ALL_RECORDINGS` [rerun_py/src/python_bridge.rs:49-52]().

### Arrow FFI Memory Management

The `GARBAGE_QUEUE` at [rerun_py/src/python_bridge.rs:88-91]() solves a critical FFI problem: Arrow arrays passed from Python carry `release` callbacks that attempt to acquire the GIL when dropped. If these callbacks execute at arbitrary times (e.g., from a Rust background thread), they cause deadlocks or crashes.

The queue mechanism works as follows:
1. When Arrow data logged from Python is dropped on the Rust side, it is sent to this queue [rerun_py/src/python_bridge.rs:77-82]().
2. The presence of the data in the queue prevents the underlying Arrow refcount from reaching zero, thus delaying the `release` callback [rerun_py/src/python_bridge.rs:80-82]().
3. `flush_garbage_queue()` at [rerun_py/src/python_bridge.rs:97-102]() drains the queue during GIL-safe moments.
4. Only when flushed do the `release` callbacks execute safely [rerun_py/src/python_bridge.rs:99-101]().

Sources: [rerun_py/src/python_bridge.rs:66-102](), [crates/top/re_sdk/src/recording_stream.rs:12-15]()

## High-Level Python API

The high-level API in `rerun_py/rerun_sdk/rerun/` provides user-facing functions and classes that wrap the `rerun_bindings` native module.

### Initialization Flow

Title: Initialization and Recording Creation
```mermaid
graph LR
    subgraph "User Code"
        UserInit["rr.init('app_id')"]
    end
    
    subgraph "rerun/__init__.py"
        InitFunc["init()"]
    end
    
    subgraph "RecordingStream"
        RecStreamInit["RecordingStream.__init__()"]
        BindingsNewRec["bindings.new_recording()"]
        SetGlobal["set_global_data_recording()"]
    end
    
    subgraph "Optional Spawn"
        SpawnCheck["if spawn=True"]
        SpawnFunc["spawn()"]
    end
    
    UserInit --> InitFunc
    InitFunc --> RecStreamInit
    RecStreamInit --> BindingsNewRec
    RecStreamInit --> SetGlobal
    InitFunc --> SpawnCheck
    SpawnCheck --> SpawnFunc
```
Sources: [rerun_py/rerun_sdk/rerun/recording_stream.py:152-195](), [rerun_py/rerun_sdk/rerun/sinks.py:217-217]()

### RecordingStream Class

The `RecordingStream` class at [rerun_py/rerun_sdk/rerun/recording_stream.py:152-195]() manages the lifecycle of a recording and provides the primary logging interface.

**Context Management:**
- Global context: `set_global_data_recording()` / `get_global_data_recording()` [rerun_py/rerun_sdk/rerun/recording_stream.py:199-204]().
- Thread-local context: `set_thread_local_data_recording()` [rerun_py/rerun_sdk/rerun/recording_stream.py:205-205]().
- Context manager: `with rec:` temporarily sets the active recording for the current thread [rerun_py/rerun_sdk/rerun/recording_stream.py:168-171]().
- Generator tracking: `active_recording_stream` ContextVar at [rerun_py/rerun_sdk/rerun/recording_stream.py:34]().

**Configuration:**
The `ChunkBatcherConfig` class controls batching behavior [rerun_py/rerun_sdk/rerun/recording_stream.py:194-194]().
Parameters include size thresholds and periodic flush intervals [rerun_py/rerun_bindings/rerun_bindings.pyi:240-250]().

Sources: [rerun_py/rerun_sdk/rerun/recording_stream.py:34-207](), [crates/top/re_sdk/src/recording_stream.rs:173-191]()

### Logging Functions

The primary logging interface consists of:

**Archetype Logging:**
- `log(entity_path, archetype, ...)` - Primary entry point for logging data [rerun_py/rerun_sdk/rerun/_log.py:48-48]().
- `log_file_from_path(entity_path, filepath, ...)` - Log files from disk [rerun_py/rerun_sdk/rerun/_log.py:50-50]().

**Columnar API:**
- `send_columns(entity_path, times, components)` - High-performance batch logging [rerun_py/rerun_sdk/rerun/_send_columns.py:74-74]().
- `send_dataframe(dataframe, ...)` - Log data directly from a pandas/polars/datafusion dataframe [rerun_py/rerun_sdk/rerun/_send_dataframe.py:87-87]().
- Time column types: `TimeColumn` [rerun_py/rerun_sdk/rerun/_send_columns.py:72-72]().

**Timeline Control:**
- `set_time(timeline, value)` - Sets the time for subsequent log calls [rerun_py/rerun_sdk/rerun/time.py:217-217]().
- `reset_time()` - Clears all timelines [rerun_py/rerun_sdk/rerun/time.py:219-219]().

Sources: [rerun_py/rerun_sdk/rerun/__init__.py:45-89](), [rerun_py/rerun_sdk/rerun/time.py:217-220]()

## Sink Architecture

Sinks determine where logged data is sent. The SDK provides several sink types implementing the `LogSink` trait.

### Sink Implementation Details

**GrpcSink** ([rerun_py/rerun_sdk/rerun/sinks.py:11-11]()):
- Connects to Rerun gRPC proxy endpoints.
- Created via `connect_grpc(url)` [rerun_py/rerun_sdk/rerun/sinks.py:116-171]().
- Streams data in real-time to connected viewers.

**FileSink** ([rerun_py/rerun_sdk/rerun/sinks.py:10-10]()):
- Writes RRD (Rerun Recording Data) format.
- Created via `save(path)` [rerun_py/rerun_sdk/rerun/sinks.py:174-203]().
- Continuous writing allows viewer to tail the file.

**BinaryStream** ([rerun_py/rerun_sdk/rerun/recording_stream.py:42-78]()):
- Provides streaming byte access via `BinaryStream` object.
- Created via `binary_stream()`.
- Useful for in-memory processing or custom transport.

**Spawn** ([rerun_py/rerun_sdk/rerun/sinks.py:217-217]()):
- Spawns a new Rerun Viewer process and connects to it over gRPC.
- Uses `_spawn_viewer` internal helper [rerun_py/rerun_sdk/rerun/sinks.py:14-14]().

Sources: [rerun_py/rerun_sdk/rerun/sinks.py:1-219](), [rerun_py/rerun_sdk/rerun/recording_stream.py:42-78]()

## Notebook and Jupyter Integration

Rerun provides a first-class Jupyter widget for embedding the viewer directly in notebooks.

**Viewer Widget:**
The `Viewer` class in [rerun_py/rerun_sdk/rerun/notebook.py:121-230]() wraps the `rerun_notebook.Viewer` widget.
- Supports setting default size via `set_default_size()` [rerun_py/rerun_sdk/rerun/notebook.py:99-119]().
- Can display specific recordings or pick up the global recording [rerun_py/rerun_sdk/rerun/notebook.py:159-174]().
- Integrates with `rerun_notebook` to provide interactive event handling [rerun_py/rerun_sdk/rerun/notebook.py:63-65]().
- Handles authentication credentials via `bindings.get_credentials()` [rerun_py/rerun_sdk/rerun/notebook.py:192-194]().

**Data Flow:**
1. Log calls go to the `RecordingStream`.
2. Encoded data is routed to the destination sink.
3. For notebook embedding, the data is pushed to the Jupyter widget's frontend.
4. The embedded WASM viewer (compiled with `web_viewer` feature [rerun_py/src/python_bridge.rs:26-27]()) renders the data in the browser.

Sources: [rerun_py/rerun_sdk/rerun/notebook.py:1-230](), [rerun_py/src/python_bridge.rs:26-27](), [crates/viewer/re_viewer/src/web.rs:1-10]()

## Blueprint API

The Blueprint API allows programmatically defining the viewer layout and configuration.

**Key Components:**
- `View`: Base class for defining views (Spatial2D, TimeSeries, etc.).
- `Container`: Manages layout hierarchy (Tabs, Horizontal, Vertical).
- `Blueprint`: The root object sent via `send_blueprint()` [rerun_py/rerun_sdk/rerun/sinks.py:214-214]().

Blueprints are logged to a special blueprint recording stream and interpreted by the viewer to set up the UI state. The Python SDK provides a `blueprint` module for these operations [rerun_py/rerun_sdk/rerun/__init__.py:27-27]().

Sources: [rerun_py/rerun_sdk/rerun/blueprint/api.py:1-10](), [rerun_py/rerun_sdk/rerun/sinks.py:214-214]()

---

# Page: C++ SDK

# C++ SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.rustfmt.toml](.rustfmt.toml)
- [CMakeLists.txt](CMakeLists.txt)
- [CODE_STYLE.md](CODE_STYLE.md)
- [crates/build/re_types_builder/README.md](crates/build/re_types_builder/README.md)
- [crates/build/re_types_builder/src/bin/build_re_types.rs](crates/build/re_types_builder/src/bin/build_re_types.rs)
- [crates/build/re_types_builder/src/codegen/docs/mod.rs](crates/build/re_types_builder/src/codegen/docs/mod.rs)
- [crates/build/re_types_builder/src/codegen/mod.rs](crates/build/re_types_builder/src/codegen/mod.rs)
- [crates/build/re_types_builder/src/lib.rs](crates/build/re_types_builder/src/lib.rs)
- [crates/build/re_types_builder/src/report.rs](crates/build/re_types_builder/src/report.rs)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/instance_poses3d.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/instance_poses3d.fbs)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/pinhole.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/pinhole.fbs)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/transform3d.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/transform3d.fbs)
- [crates/store/re_sdk_types/definitions/rerun/archetypes/transform_axes3d.fbs](crates/store/re_sdk_types/definitions/rerun/archetypes/transform_axes3d.fbs)
- [crates/store/re_sdk_types/definitions/rerun/attributes.fbs](crates/store/re_sdk_types/definitions/rerun/attributes.fbs)
- [crates/top/rerun_c/src/lib.rs](crates/top/rerun_c/src/lib.rs)
- [crates/utils/re_byte_size/src/bookkeeping_btreemap.rs](crates/utils/re_byte_size/src/bookkeeping_btreemap.rs)
- [docs/content/reference/types/archetypes/instance_poses3d.md](docs/content/reference/types/archetypes/instance_poses3d.md)
- [docs/content/reference/types/archetypes/transform3d.md](docs/content/reference/types/archetypes/transform3d.md)
- [docs/snippets/.gitattributes](docs/snippets/.gitattributes)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/cpp/clock/CMakeLists.txt](examples/cpp/clock/CMakeLists.txt)
- [examples/cpp/clock/main.cpp](examples/cpp/clock/main.cpp)
- [examples/cpp/custom_collection_adapter/README.md](examples/cpp/custom_collection_adapter/README.md)
- [examples/cpp/dna/CMakeLists.txt](examples/cpp/dna/CMakeLists.txt)
- [examples/cpp/dna/main.cpp](examples/cpp/dna/main.cpp)
- [examples/cpp/minimal/CMakeLists.txt](examples/cpp/minimal/CMakeLists.txt)
- [examples/cpp/minimal/main.cpp](examples/cpp/minimal/main.cpp)
- [examples/cpp/spawn_viewer/CMakeLists.txt](examples/cpp/spawn_viewer/CMakeLists.txt)
- [examples/python/dna/dna.py](examples/python/dna/dna.py)
- [rerun_cpp/CMakeLists.txt](rerun_cpp/CMakeLists.txt)
- [rerun_cpp/README.md](rerun_cpp/README.md)
- [rerun_cpp/arrow_cpp_install.md](rerun_cpp/arrow_cpp_install.md)
- [rerun_cpp/cmake_setup_in_detail.md](rerun_cpp/cmake_setup_in_detail.md)
- [rerun_cpp/docs/Doxyfile](rerun_cpp/docs/Doxyfile)
- [rerun_cpp/docs/readme_snippets.cpp](rerun_cpp/docs/readme_snippets.cpp)
- [rerun_cpp/download_and_build_arrow.cmake](rerun_cpp/download_and_build_arrow.cmake)
- [rerun_cpp/patches/mimalloc_cmake4.patch](rerun_cpp/patches/mimalloc_cmake4.patch)
- [rerun_cpp/src/rerun.hpp](rerun_cpp/src/rerun.hpp)
- [rerun_cpp/src/rerun/archetypes/annotation_context.hpp](rerun_cpp/src/rerun/archetypes/annotation_context.hpp)
- [rerun_cpp/src/rerun/archetypes/arrows3d.hpp](rerun_cpp/src/rerun/archetypes/arrows3d.hpp)
- [rerun_cpp/src/rerun/archetypes/boxes2d.hpp](rerun_cpp/src/rerun/archetypes/boxes2d.hpp)
- [rerun_cpp/src/rerun/archetypes/boxes2d_ext.cpp](rerun_cpp/src/rerun/archetypes/boxes2d_ext.cpp)
- [rerun_cpp/src/rerun/archetypes/boxes3d.hpp](rerun_cpp/src/rerun/archetypes/boxes3d.hpp)
- [rerun_cpp/src/rerun/archetypes/boxes3d_ext.cpp](rerun_cpp/src/rerun/archetypes/boxes3d_ext.cpp)
- [rerun_cpp/src/rerun/archetypes/depth_image.hpp](rerun_cpp/src/rerun/archetypes/depth_image.hpp)
- [rerun_cpp/src/rerun/archetypes/depth_image_ext.cpp](rerun_cpp/src/rerun/archetypes/depth_image_ext.cpp)
- [rerun_cpp/src/rerun/archetypes/image_ext.cpp](rerun_cpp/src/rerun/archetypes/image_ext.cpp)
- [rerun_cpp/src/rerun/archetypes/instance_poses3d.hpp](rerun_cpp/src/rerun/archetypes/instance_poses3d.hpp)
- [rerun_cpp/src/rerun/archetypes/line_strips2d.hpp](rerun_cpp/src/rerun/archetypes/line_strips2d.hpp)
- [rerun_cpp/src/rerun/archetypes/line_strips3d.hpp](rerun_cpp/src/rerun/archetypes/line_strips3d.hpp)
- [rerun_cpp/src/rerun/archetypes/mesh3d.hpp](rerun_cpp/src/rerun/archetypes/mesh3d.hpp)
- [rerun_cpp/src/rerun/archetypes/pinhole.hpp](rerun_cpp/src/rerun/archetypes/pinhole.hpp)
- [rerun_cpp/src/rerun/archetypes/points2d.hpp](rerun_cpp/src/rerun/archetypes/points2d.hpp)
- [rerun_cpp/src/rerun/archetypes/points3d.hpp](rerun_cpp/src/rerun/archetypes/points3d.hpp)
- [rerun_cpp/src/rerun/archetypes/segmentation_image.hpp](rerun_cpp/src/rerun/archetypes/segmentation_image.hpp)
- [rerun_cpp/src/rerun/archetypes/segmentation_image_ext.cpp](rerun_cpp/src/rerun/archetypes/segmentation_image_ext.cpp)
- [rerun_cpp/src/rerun/archetypes/tensor.hpp](rerun_cpp/src/rerun/archetypes/tensor.hpp)
- [rerun_cpp/src/rerun/archetypes/transform3d.hpp](rerun_cpp/src/rerun/archetypes/transform3d.hpp)
- [rerun_cpp/src/rerun/archetypes/transform3d_ext.cpp](rerun_cpp/src/rerun/archetypes/transform3d_ext.cpp)
- [rerun_cpp/src/rerun/c/rerun.h](rerun_cpp/src/rerun/c/rerun.h)
- [rerun_cpp/src/rerun/collection.hpp](rerun_cpp/src/rerun/collection.hpp)
- [rerun_cpp/src/rerun/collection_adapter.hpp](rerun_cpp/src/rerun/collection_adapter.hpp)
- [rerun_cpp/src/rerun/components/image_buffer.hpp](rerun_cpp/src/rerun/components/image_buffer.hpp)
- [rerun_cpp/src/rerun/components/image_format.hpp](rerun_cpp/src/rerun/components/image_format.hpp)
- [rerun_cpp/src/rerun/datatypes/image_format.hpp](rerun_cpp/src/rerun/datatypes/image_format.hpp)
- [rerun_cpp/src/rerun/error.hpp](rerun_cpp/src/rerun/error.hpp)
- [rerun_cpp/src/rerun/image_utils.hpp](rerun_cpp/src/rerun/image_utils.hpp)
- [rerun_cpp/src/rerun/recording_stream.cpp](rerun_cpp/src/rerun/recording_stream.cpp)
- [rerun_cpp/src/rerun/recording_stream.hpp](rerun_cpp/src/rerun/recording_stream.hpp)
- [rerun_cpp/tests/CMakeLists.txt](rerun_cpp/tests/CMakeLists.txt)
- [rerun_cpp/tests/archetypes/image.cpp](rerun_cpp/tests/archetypes/image.cpp)
- [rerun_cpp/tests/archetypes/segmentation_and_depth_image.cpp](rerun_cpp/tests/archetypes/segmentation_and_depth_image.cpp)
- [rerun_cpp/tests/collection.cpp](rerun_cpp/tests/collection.cpp)
- [rerun_cpp/tests/recording_stream.cpp](rerun_cpp/tests/recording_stream.cpp)
- [rerun_py/rerun_sdk/rerun/archetypes/instance_poses3d.py](rerun_py/rerun_sdk/rerun/archetypes/instance_poses3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/pinhole.py](rerun_py/rerun_sdk/rerun/archetypes/pinhole.py)
- [rerun_py/rerun_sdk/rerun/archetypes/transform3d.py](rerun_py/rerun_sdk/rerun/archetypes/transform3d.py)
- [rerun_py/rerun_sdk/rerun/archetypes/transform3d_ext.py](rerun_py/rerun_sdk/rerun/archetypes/transform3d_ext.py)
- [rerun_py/tests/unit/test_transform3d.py](rerun_py/tests/unit/test_transform3d.py)
- [scripts/ci/bundle_and_upload_rerun_cpp.py](scripts/ci/bundle_and_upload_rerun_cpp.py)
- [scripts/zombie_todos.py](scripts/zombie_todos.py)
- [tests/rust/re_integration_test/tests/snapshots/add_entity_to_view_text_log_1.png](tests/rust/re_integration_test/tests/snapshots/add_entity_to_view_text_log_1.png)

</details>



The C++ SDK provides native C++ bindings for logging multimodal data to Rerun. It enables logging of images, point clouds, 3D meshes, tensors, and other data types directly from C++ applications with minimal overhead. The SDK wraps the Rust core through a C FFI layer (`rerun_c`) and uses Apache Arrow for efficient data serialization [rerun_cpp/README.md:6-7](), [rerun_cpp/README.md:72-78]().

For general SDK concepts that apply across all languages, see [SDK Interfaces](). For details on the Python SDK, see [Python SDK](). For the Rust SDK, see [Rust SDK](). For the recording stream interface shared across SDKs, see [RecordingStream and LogSinks]().

## Architecture Overview

The C++ SDK follows a multi-layer architecture designed to balance performance, portability, and ergonomics. It bridges the C++ type system to the Rust-based logging core via a stable C ABI defined in `rerun.h` [rerun_cpp/src/rerun/c/rerun.h:1-11]().

### System Architecture Diagram
The following diagram illustrates the relationship between C++ code entities and the underlying system components.

```mermaid
graph TB
    subgraph "User Application Space"
        UserCode["User C++ Code"]
    end
    
    subgraph "C++ SDK Layer (rerun_cpp/src)"
        RecordingStreamCpp["rerun::RecordingStream<br/>(recording_stream.hpp)"]
        ArchetypesCpp["Generated Archetypes<br/>(rerun/archetypes/*.hpp)"]
        ComponentsCpp["Generated Components<br/>(rerun/components/*.hpp)"]
        DatatypesCpp["Generated Datatypes<br/>(rerun/datatypes/*.hpp)"]
    end
    
    subgraph "C FFI Layer (rerun_c)"
        RerunC_H["rerun.h<br/>(C Headers)"]
        LibRerunC["librerun_c.a / .lib<br/>(Rust FFI Implementation)"]
    end
    
    subgraph "Rust Core (re_sdk)"
        ReSdkCore["re_sdk::RecordingStream"]
        Batcher["re_chunk::ChunkBatcher"]
    end
    
    UserCode --> RecordingStreamCpp
    UserCode --> ArchetypesCpp
    ArchetypesCpp --> ComponentsCpp
    ComponentsCpp --> DatatypesCpp
    
    RecordingStreamCpp --> RerunC_H
    RerunC_H --> LibRerunC
    LibRerunC --> ReSdkCore
    ReSdkCore --> Batcher
```
**Sources:** [rerun_cpp/src/rerun/recording_stream.hpp:73-88](), [rerun_cpp/src/rerun/c/rerun.h:10-112](), [crates/top/rerun_c/src/lib.rs:27-31]()

### Layer Responsibilities

| Layer | Purpose | Key Entities |
|-------|---------|-----------|
| **C++ SDK** | Type-safe API, ergonomic logging | `rerun::RecordingStream`, `rerun::archetypes::Points3D` |
| **C ABI** | Stable FFI bridge | `rr_recording_stream`, `rr_store_info`, `rr_string` |
| **Rust FFI** | Implementation of C ABI in Rust | `rerun_c` crate, `CRecordingStream` |
| **Rust Core** | Data batching, transport, storage | `re_sdk::RecordingStream`, `re_sdk::log::Chunk` |

**Sources:** [rerun_cpp/src/rerun/c/rerun.h:112-195](), [crates/top/rerun_c/src/lib.rs:1-44](), [crates/top/rerun_c/src/lib.rs:120-125]()

## Core Components

### RecordingStream

The `rerun::RecordingStream` class is the primary interface for logging data. It manages the connection to the Rerun Viewer and handles data serialization [rerun_cpp/src/rerun/recording_stream.hpp:38-72](). It mirrors the functionality of the Rust `re_sdk::RecordingStream`.

**Key Functions:**
- `log()`: The main entry point for sending data. It accepts an entity path and archetypes or component batches [rerun_cpp/src/rerun/recording_stream.hpp:251-260]().
- `connect_grpc()`: Connects to a remote Rerun Viewer via gRPC [rerun_cpp/src/rerun/recording_stream.hpp:174-174]().
- `save()`: Streams log data to an `.rrd` file [rerun_cpp/src/rerun/recording_stream.hpp:202-202](), [rerun_cpp/src/rerun/recording_stream.cpp:168-172]().
- `spawn()`: Spawns a new Rerun Viewer process and connects to it [rerun_cpp/src/rerun/recording_stream.hpp:195-195](), [rerun_cpp/src/rerun/recording_stream.cpp:160-166]().
- `set_global()` / `set_thread_local()`: Controls globally available stream instances [rerun_cpp/src/rerun/recording_stream.hpp:132-139](), [rerun_cpp/src/rerun/recording_stream.cpp:82-88]().
- `set_time_sequence()` / `set_time_duration_nanos()`: Updates the current timeline state for the stream [rerun_cpp/src/rerun/recording_stream.cpp:186-202]().

**Sources:** [rerun_cpp/src/rerun/recording_stream.hpp:73-210](), [rerun_cpp/src/rerun/recording_stream.cpp:36-202]()

### C ABI Layer (`rerun.h`)

The `rerun_c` library provides the stable C interface that the C++ SDK uses. This layer ensures that the C++ SDK can interact with the Rust core without needing a Rust toolchain for the end-user [rerun_cpp/README.md:72-76]().

```mermaid
graph LR
    subgraph "C ABI Entities (rerun.h)"
        RR_Stream["rr_recording_stream"]
        RR_StoreInfo["rr_store_info"]
        RR_String["rr_string"]
        RR_Bytes["rr_bytes"]
        RR_SpawnOpts["rr_spawn_options"]
    end
    
    subgraph "Rust FFI (rerun_c/src/lib.rs)"
        FfiStream["RECORDING_STREAMS"]
        FfiLog["rr_recording_stream_log"]
        FfiNew["rr_recording_stream_new"]
    end

    RR_Stream --> FfiStream
    RR_SpawnOpts --> FfiLog
    RR_StoreInfo --> FfiNew
```
**Sources:** [rerun_cpp/src/rerun/c/rerun.h:26-158](), [crates/top/rerun_c/src/lib.rs:31-44](), [crates/top/rerun_c/src/lib.rs:120-141]()

## Build and Integration

### CMake Setup

The Rerun C++ SDK uses CMake as its primary build system. It manages dependencies like Apache Arrow and the `rerun_c` FFI library [rerun_cpp/CMakeLists.txt:1-10](). It targets C++17 as the minimum requirement [rerun_cpp/CMakeLists.txt:30-30]().

**Key CMake Variables:**
- `RERUN_DOWNLOAD_AND_BUILD_ARROW`: If `ON`, CMake will download and build a minimal version of Apache Arrow [rerun_cpp/CMakeLists.txt:112-112]().
- `RERUN_C_LIB`: Path to the pre-built `rerun_c` static library [rerun_cpp/CMakeLists.txt:75-78]().
- `RERUN_ARROW_LINK_SHARED`: Controls whether to link against Arrow shared or static libraries [rerun_cpp/CMakeLists.txt:124-124]().

**Sources:** [rerun_cpp/CMakeLists.txt:110-137](), [rerun_cpp/CMakeLists.txt:45-85](), [rerun_cpp/download_and_build_arrow.cmake:5-42]()

### FetchContent Integration

The recommended way to use the SDK is via CMake's `FetchContent`. This allows for a seamless setup that pulls in the necessary headers and pre-compiled FFI binaries [rerun_cpp/README.md:82-95]().

```cmake
include(FetchContent)
FetchContent_Declare(
  rerun_sdk
  URL https://github.com/rerun-io/rerun/releases/latest/download/rerun_cpp_sdk.zip
)
FetchContent_MakeAvailable(rerun_sdk)

target_link_libraries(your_app PRIVATE rerun_sdk)
```

**Sources:** [rerun_cpp/CMakeLists.txt:7-30](), [rerun_cpp/README.md:82-95](), [rerun_cpp/README.md:133-139]()

## Data Flow and Serialization

The path from a C++ `log()` call to the Rerun Viewer involves several stages of data transformation.

```mermaid
sequenceDiagram
    participant App as C++ Application
    participant SDK as rerun_cpp SDK
    participant FFI as rerun_c (C ABI)
    participant Core as re_sdk (Rust Core)
    participant Viewer as Rerun Viewer

    App->>SDK: log("points", Points3D{...})
    SDK->>SDK: Serialize to Arrow (via Arrow C++)
    SDK->>FFI: rr_recording_stream_log(stream, entity, data)
    FFI->>Core: Convert C types to Rust types
    Core->>Core: Batch data (re_chunk::ChunkBatcher)
    Core->>Viewer: Send via gRPC / Save to .rrd
```

**Sources:** [rerun_cpp/src/rerun/recording_stream.cpp:36-57](), [crates/top/rerun_c/src/lib.rs:120-141](), [rerun_cpp/src/rerun/c/rerun.h:90-112]()

### Apache Arrow Dependency

Rerun uses Apache Arrow for its data transport format. The C++ SDK requires `libarrow` [rerun_cpp/README.md:77-80]().
- By default, the SDK builds a minimal Arrow from source using `download_and_build_arrow.cmake` [rerun_cpp/download_and_build_arrow.cmake:1-5]().
- It uses the Arrow C Data Interface (`arrow_c_data_interface.h`) to pass data across the FFI boundary without copying [rerun_cpp/src/rerun/c/rerun.h:19-19]().
- Serialization is handled via the `Loggable<T>::to_arrow` interface, which transforms C++ types into `arrow::Array` objects [rerun_cpp/tests/recording_stream.cpp:31-42]().

**Sources:** [rerun_cpp/CMakeLists.txt:110-137](), [rerun_cpp/download_and_build_arrow.cmake:103-127](), [rerun_cpp/tests/recording_stream.cpp:31-42]()

## Platform Support

The SDK supports Windows, macOS, and Linux. Pre-built binaries for the `rerun_c` layer are provided for major architectures, including `x86_64` and `arm64` [rerun_cpp/CMakeLists.txt:51-73]().

**Sources:** [rerun_cpp/CMakeLists.txt:51-73](), [rerun_cpp/README.md:151-158]()

---

# Page: Rust SDK

# Rust SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/store/re_data_source/src/load_stdin.rs](crates/store/re_data_source/src/load_stdin.rs)
- [crates/store/re_lenses/src/lib.rs](crates/store/re_lenses/src/lib.rs)
- [crates/store/re_lenses_core/src/ast.rs](crates/store/re_lenses_core/src/ast.rs)
- [crates/store/re_lenses_core/src/builder.rs](crates/store/re_lenses_core/src/builder.rs)
- [crates/store/re_lenses_core/src/chunk.rs](crates/store/re_lenses_core/src/chunk.rs)
- [crates/store/re_lenses_core/src/lib.rs](crates/store/re_lenses_core/src/lib.rs)
- [crates/store/re_lenses_core/tests/test_chunk_splitting.rs](crates/store/re_lenses_core/tests/test_chunk_splitting.rs)
- [crates/store/re_log_encoding/src/lib.rs](crates/store/re_log_encoding/src/lib.rs)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lenses/mod.rs](crates/top/re_sdk/src/lenses/mod.rs)
- [crates/top/re_sdk/src/lenses/sink.rs](crates/top/re_sdk/src/lenses/sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/re_sdk/tests/lenses/operations.rs](crates/top/re_sdk/tests/lenses/operations.rs)
- [crates/top/re_sdk/tests/lenses/output_mode.rs](crates/top/re_sdk/tests/lenses/output_mode.rs)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_cast.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_cast.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_only.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_only.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns_static.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns_static.snap)
- [crates/top/rerun-cli/Cargo.toml](crates/top/rerun-cli/Cargo.toml)
- [crates/top/rerun/Cargo.toml](crates/top/rerun/Cargo.toml)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [crates/top/rerun/src/commands/mod.rs](crates/top/rerun/src/commands/mod.rs)
- [crates/top/rerun/src/commands/rrd/compare.rs](crates/top/rerun/src/commands/rrd/compare.rs)
- [crates/top/rerun/src/commands/rrd/filter.rs](crates/top/rerun/src/commands/rrd/filter.rs)
- [crates/top/rerun/src/commands/rrd/mod.rs](crates/top/rerun/src/commands/rrd/mod.rs)
- [crates/top/rerun/src/commands/rrd/print.rs](crates/top/rerun/src/commands/rrd/print.rs)
- [crates/top/rerun/src/commands/stdio.rs](crates/top/rerun/src/commands/stdio.rs)
- [crates/top/rerun/src/lib.rs](crates/top/rerun/src/lib.rs)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [examples/rust/README.md](examples/rust/README.md)
- [examples/rust/clock/src/main.rs](examples/rust/clock/src/main.rs)
- [examples/rust/custom_callback/src/viewer.rs](examples/rust/custom_callback/src/viewer.rs)
- [examples/rust/custom_view/src/main.rs](examples/rust/custom_view/src/main.rs)
- [examples/rust/dna/src/main.rs](examples/rust/dna/src/main.rs)
- [examples/rust/extend_viewer_ui/src/main.rs](examples/rust/extend_viewer_ui/src/main.rs)
- [examples/rust/lenses/src/main.rs](examples/rust/lenses/src/main.rs)
- [examples/rust/minimal/src/main.rs](examples/rust/minimal/src/main.rs)
- [examples/rust/minimal_options/src/main.rs](examples/rust/minimal_options/src/main.rs)
- [examples/rust/objectron/src/main.rs](examples/rust/objectron/src/main.rs)
- [examples/rust/raw_mesh/src/main.rs](examples/rust/raw_mesh/src/main.rs)
- [examples/rust/viewer_callbacks/src/main.rs](examples/rust/viewer_callbacks/src/main.rs)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)

</details>



## Purpose and Scope

The Rerun Rust SDK is the native implementation of the Rerun logging interface. Unlike the Python and C++ SDKs, which wrap functionality via PyO3 or `rerun_c` FFI, the Rust SDK provides direct, zero-overhead access to the core recording pipeline. It is centered around the `RecordingStream` and `RecordingStreamBuilder` types, leveraging Rust's type system to ensure high-performance, type-safe data ingestion. The SDK is distributed primarily through the `rerun` and `re_sdk` crates.

**Sources:** [crates/top/re_sdk/src/lib.rs:1-10](), [crates/top/rerun/src/lib.rs:1-15](), [crates/top/rerun/Cargo.toml:124-125]()

## Core Components and Data Flow

The Rust SDK operates by transforming high-level Rust structs (Archetypes) into serialized Arrow data, which is then batched and sent to a destination (Sink).

### System Entity Map
The following diagram maps high-level concepts to the specific code entities that implement them within the Rust SDK.

Title: "Rust SDK Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Logging["Logging Call"]
        Config["Stream Configuration"]
        Destination["Data Destination"]
        DataModel["Data Model"]
    end

    subgraph "CodeEntitySpace"
        LogFn["RecordingStream::log"]
        Builder["RecordingStreamBuilder"]
        SinkTrait["LogSink"]
        Archetype["re_sdk::AsComponents"]
    end

    Logging -.-> LogFn
    Config -.-> Builder
    Destination -.-> SinkTrait
    DataModel -.-> Archetype

    style LogFn stroke-dasharray: 5 5
    style Builder stroke-dasharray: 5 5
```
**Sources:** [crates/top/re_sdk/src/recording_stream.rs:173-191](), [crates/top/re_sdk/src/sink.rs:28-29](), [crates/top/re_sdk/src/recording_stream.rs:152-155](), [crates/top/re_sdk/src/recording_stream.rs:25-25]()

### Internal Data Pipeline
Data flows from the user application through the `RecordingStream`, into a `ChunkBatcher`, and finally to a `LogSink`.

Title: "Rust SDK Internal Data Flow"
```mermaid
graph LR
    User["User App"] -- "AsComponents" --> RS["RecordingStream"]
    RS -- "PendingRow" --> Batcher["ChunkBatcher"]
    Batcher -- "Chunk" --> Sink["LogSink"]
    
    subgraph "Sinks"
        Sink --> FileSink["FileSink"]
        Sink --> GrpcSink["GrpcSink"]
        Sink --> MemorySink["MemorySinkStorage"]
        Sink --> BinarySink["BinaryStreamStorage"]
    end
```
**Sources:** [crates/top/re_sdk/src/recording_stream.rs:12-28](), [crates/top/re_sdk/src/recording_stream.rs:173-191](), [crates/top/re_sdk/src/sink.rs:28-28]()

## RecordingStreamBuilder

The `RecordingStreamBuilder` is the primary entry point for configuring a session. It manages the `ApplicationId`, `RecordingId`, and the underlying `LogSink` configuration.

| Method | Description | Source |
|--------|-------------|--------|
| `new(app_id)` | Creates a builder for a specific application. | [crates/top/re_sdk/src/recording_stream.rs:194-194]() |
| `recording_id(id)` | Sets a custom UUID for the recording. | [crates/top/re_sdk/src/recording_stream.rs:222-225]() |
| `spawn()` | Spawns a Rerun Viewer and connects via gRPC. | [crates/top/re_sdk/src/recording_stream.rs:322-331]() |
| `save(path)` | Directs the stream to an `.rrd` file. | [crates/top/re_sdk/src/recording_stream.rs:364-367]() |
| `connect(url, port)` | Connects to a remote Rerun gRPC server. | [crates/top/re_sdk/src/recording_stream.rs:382-386]() |
| `enabled(bool)` | Explicitly enables or disables the stream. | [crates/top/re_sdk/src/recording_stream.rs:248-251]() |

**Sources:** [crates/top/re_sdk/src/recording_stream.rs:173-400]()

## Feature Flags

The `rerun` crate uses Cargo features to control its footprint and capabilities. This allows the SDK to be used in minimal headless environments or as a full-featured visualization suite.

| Feature | Description | Crate |
|---------|-------------|-------|
| `sdk` | Enables the core logging API and re-exports `re_sdk`. | `rerun` |
| `native_viewer` | Includes the native `egui`-based viewer application. | `rerun` |
| `web_viewer` | Includes the server required to host the WASM viewer. | `rerun` |
| `server` | Enables the gRPC server for hosting recordings. | `rerun` |
| `importers` | Enables support for loading files (meshes, images) from disk. | `rerun` |
| `perf_telemetry` | Integration with OpenTelemetry/Jaeger. | `rerun` |
| `clap` | Integration with the `clap` command-line argument parser. | `rerun` |

**Sources:** [crates/top/rerun/Cargo.toml:24-140]()

## Implementation Details

### Native Logging Patterns
The Rust SDK encourages the use of the `AsComponents` trait. Any type implementing this trait (including all generated archetypes) can be passed to `RecordingStream::log`.

```rust
// Typical usage pattern from examples/rust/minimal/src/main.rs
let rec = RecordingStreamBuilder::new("rerun_example_minimal").spawn()?;
rec.log("my_points", &Points3D::new([(1.0, 2.0, 3.0), (4.0, 5.0, 6.0)]))?;
```
**Sources:** [examples/rust/minimal/src/main.rs:1-15](), [crates/top/re_sdk/src/recording_stream.rs:25-25]()

### The Chunk Batcher
To maximize performance, the SDK does not send every log call individually. Instead, it uses a `ChunkBatcher` to aggregate rows into Arrow `Chunks` based on size or time thresholds. This configuration is controlled via `ChunkBatcherConfig`.

**Sources:** [crates/top/re_sdk/src/recording_stream.rs:12-15](), [crates/top/re_sdk/src/recording_stream.rs:183-183]()

### Global vs. Explicit Streams
The SDK supports two patterns:
1. **Explicit**: Passing a `RecordingStream` handle through the application, as seen in complex examples like `objectron`.
2. **Global**: The Python bridge maintains static storage for recordings, but in pure Rust, users typically manage the `RecordingStream` instance or use a thread-local/global default if implemented by the specific application wrapper.

**Sources:** [examples/rust/objectron/src/main.rs:1-100](), [rerun_py/src/python_bridge.rs:49-52]()

### Spawning the Viewer
The `spawn` functionality allows the SDK to launch the Rerun Viewer process. It handles port selection and can detach the process so the viewer stays open after the SDK script finishes.

Title: "Viewer Spawning Logic"
```mermaid
graph TD
    SpawnCall["RecordingStreamBuilder::spawn"] --> CheckEnv["Check RERUN environment variable"]
    CheckEnv -- "Enabled" --> PortSelection["PortArg::Auto or PortArg::Port"]
    PortSelection --> Launch["Spawn Rerun Process"]
    Launch --> Connect["Connect RecordingStream to spawned gRPC port"]
```
**Sources:** [crates/top/re_sdk/src/recording_stream.rs:322-331](), [crates/top/rerun/src/commands/entrypoint.rs:83-109]()

## Comparison with FFI-based SDKs

| Feature | Rust SDK | Python SDK | C++ SDK |
|---------|----------|------------|---------|
| **Core** | Native `re_sdk` | `rerun_bindings` (PyO3) | `rerun_c` (C ABI) |
| **Overhead** | None | GIL + Garbage Queue | C ABI Marshalling |
| **Memory Management** | RAII (Rust Native) | `GARBAGE_QUEUE` for Arrow | Manual/Smart Pointers |
| **Dependency Management** | Cargo | pip / maturin | CMake / FetchContent |

The Rust SDK avoids the complexity of cross-language memory management (like the Python `GARBAGE_QUEUE` used to prevent premature Arrow deallocation) by using native Rust ownership.

**Sources:** [rerun_py/src/python_bridge.rs:75-91](), [crates/top/rerun/Cargo.toml:124-126]()

---

# Page: RecordingStream and LogSinks

# RecordingStream and LogSinks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/store/re_grpc_client/Cargo.toml](crates/store/re_grpc_client/Cargo.toml)
- [crates/store/re_grpc_client/src/lib.rs](crates/store/re_grpc_client/src/lib.rs)
- [crates/store/re_grpc_server/Cargo.toml](crates/store/re_grpc_server/Cargo.toml)
- [crates/store/re_grpc_server/src/lib.rs](crates/store/re_grpc_server/src/lib.rs)
- [crates/store/re_grpc_server/src/main.rs](crates/store/re_grpc_server/src/main.rs)
- [crates/store/re_log_encoding/Cargo.toml](crates/store/re_log_encoding/Cargo.toml)
- [crates/store/re_log_encoding/src/rrd/chunk_reader.rs](crates/store/re_log_encoding/src/rrd/chunk_reader.rs)
- [crates/store/re_log_encoding/src/rrd/decoder/iterator.rs](crates/store/re_log_encoding/src/rrd/decoder/iterator.rs)
- [crates/store/re_log_encoding/src/rrd/decoder/state_machine.rs](crates/store/re_log_encoding/src/rrd/decoder/state_machine.rs)
- [crates/store/re_log_encoding/src/rrd/decoder/stream.rs](crates/store/re_log_encoding/src/rrd/decoder/stream.rs)
- [crates/store/re_log_encoding/src/rrd/encoder.rs](crates/store/re_log_encoding/src/rrd/encoder.rs)
- [crates/store/re_log_encoding/src/rrd/footer/builders.rs](crates/store/re_log_encoding/src/rrd/footer/builders.rs)
- [crates/store/re_log_encoding/src/rrd/footer/mod.rs](crates/store/re_log_encoding/src/rrd/footer/mod.rs)
- [crates/store/re_log_encoding/src/rrd/footer/raw_rrd_manifest.rs](crates/store/re_log_encoding/src/rrd/footer/raw_rrd_manifest.rs)
- [crates/store/re_log_encoding/src/rrd/footer/rrd_manifest.rs](crates/store/re_log_encoding/src/rrd/footer/rrd_manifest.rs)
- [crates/store/re_log_encoding/src/rrd/footer_reader.rs](crates/store/re_log_encoding/src/rrd/footer_reader.rs)
- [crates/store/re_log_encoding/src/rrd/frames.rs](crates/store/re_log_encoding/src/rrd/frames.rs)
- [crates/store/re_log_encoding/src/rrd/log_msg.rs](crates/store/re_log_encoding/src/rrd/log_msg.rs)
- [crates/store/re_log_encoding/src/rrd/mod.rs](crates/store/re_log_encoding/src/rrd/mod.rs)
- [crates/store/re_log_encoding/tests/footers_and_manifests.rs](crates/store/re_log_encoding/tests/footers_and_manifests.rs)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint_schema.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_blueprint_schema.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording_schema.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__rrd_manifest_recording_schema.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch.snap)
- [crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch_schema.snap](crates/store/re_log_encoding/tests/snapshots/footers_and_manifests__simple_manifest_batch_schema.snap)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [crates/top/rerun/src/commands/rrd/route.rs](crates/top/rerun/src/commands/rrd/route.rs)
- [crates/utils/re_byte_size/src/mem_usage_tree.rs](crates/utils/re_byte_size/src/mem_usage_tree.rs)
- [crates/utils/re_memory/src/lib.rs](crates/utils/re_memory/src/lib.rs)
- [crates/utils/re_memory/src/memory_limit.rs](crates/utils/re_memory/src/memory_limit.rs)
- [crates/utils/re_quota_channel/src/async_mpsc_channel.rs](crates/utils/re_quota_channel/src/async_mpsc_channel.rs)
- [crates/viewer/re_viewer/src/external_memory.rs](crates/viewer/re_viewer/src/external_memory.rs)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)

</details>



## Purpose and Scope

This page documents the `RecordingStream` API and `LogSink` types, which together form the primary interface for logging data to Rerun. The `RecordingStream` is the central object that applications use to log data, while `LogSink` implementations determine where that data is sent (files, gRPC servers, memory, stdout, etc.).

For information about the data batching mechanisms used internally by `RecordingStream`, see [Data Flow Pipeline](#2.1). For details about SDK-specific initialization functions that create recording streams, see [Python SDK](#3.1), [C++ SDK](#3.2), and [Rust SDK](#3.3).

## RecordingStream Overview

The `RecordingStream` is the main entry point for all logging operations in Rerun. It handles:
- Serializing logged data into Arrow format [crates/top/re_sdk/src/recording_stream.rs:24-25]().
- Batching data according to configured thresholds using `ChunkBatcher` [crates/top/re_sdk/src/recording_stream.rs:12-15]().
- Routing data to one or more configured sinks [crates/top/re_sdk/src/log_sink.rs:38-60]().
- Managing timeline state and time points, including default timelines like `log_time` and `log_tick` [crates/top/re_sdk/src/recording_stream.rs:58-67]().
- Thread-safe concurrent logging from multiple threads [rerun_py/rerun_sdk/rerun/recording_stream.py:160-165]().

### Natural Language to Code Entity Space: RecordingStream Architecture

The following diagram maps high-level logging concepts to the specific structs and traits used in the Rust core.

Title: RecordingStream Component Mapping
```mermaid
graph TB
    UserApp["User Application"]
    
    subgraph RecordingStream["RecordingStream (crates/top/re_sdk/src/recording_stream.rs)"]
        StoreInfo["StoreInfo (re_log_types)<br/>(ApplicationId, RecordingId, StoreKind)"]
        TimeState["Time State<br/>(Timelines, TimePoints)"]
        Batcher["ChunkBatcher (re_chunk)<br/>(batches PendingRows into Chunks)"]
        SinkRef["Arc&lt;dyn LogSink&gt;"]
    end
    
    subgraph Sinks["LogSink Implementations (crates/top/re_sdk/src/log_sink.rs)"]
        MemorySink["MemorySinkStorage"]
        FileSink["FileSink (re_log_encoding)"]
        GrpcSink["GrpcSink"]
        BufferedSink["BufferedSink"]
        MultiSink["MultiSink"]
        BinaryStreamSink["BinaryStreamStorage (crates/top/re_sdk/src/binary_stream_sink.rs)"]
        CallbackSink["CallbackSink"]
    end
    
    UserApp -->|"log(), set_time()"| RecordingStream
    RecordingStream -->|"LogMsg"| SinkRef
    SinkRef -.->|"routes to"| MemorySink
    SinkRef -.->|"routes to"| FileSink
    SinkRef -.->|"routes to"| GrpcSink
    SinkRef -.->|"routes to"| BufferedSink
    SinkRef -.->|"routes to"| MultiSink
    SinkRef -.->|"routes to"| BinaryStreamSink
    SinkRef -.->|"routes to"| CallbackSink
```
Sources: [crates/top/re_sdk/src/recording_stream.rs:172-191](), [crates/top/re_sdk/src/log_sink.rs:27-38](), [rerun_py/rerun_sdk/rerun/recording_stream.py:153-200]()

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `StoreInfo` | `re_log_types::StoreInfo` | Identifies the recording (app ID, recording ID, kind) [crates/top/re_sdk/src/recording_stream.rs:19](). |
| `ChunkBatcher` | `re_chunk::ChunkBatcher` | Accumulates logged data and batches it into `Chunk`s [crates/top/re_sdk/src/recording_stream.rs:13](). |
| `LogSink` | `Arc<dyn LogSink>` | Destination(s) for logged data [crates/top/re_sdk/src/log_sink.rs:38](). |
| `DefaultTimelines` | `DefaultTimelines` | Tracks if `log_tick` (opt-in) and `log_time` (opt-out) are enabled [crates/top/re_sdk/src/recording_stream.rs:63-67](). |

Sources: [crates/top/re_sdk/src/recording_stream.rs:11-28](), [crates/top/re_sdk/src/log_sink.rs:38-60]()

## RecordingStreamBuilder

Recording streams are constructed using the builder pattern via `RecordingStreamBuilder`. This allows configuration of various options before finalizing the stream.

Title: RecordingStream Construction Flow
```mermaid
graph LR
    Builder["RecordingStreamBuilder::new(app_id)"]
    Config1["recording_id()"]
    Config2["store_kind()"]
    Config3["enabled()"]
    Config4["batcher_config()"]
    
    Terminal1["buffered()"]
    Terminal2["spawn()"]
    Terminal3["connect_grpc()"]
    Terminal4["save()"]
    Terminal5["memory()"]
    
    Result["RecordingStream"]
    
    Builder --> Config1
    Builder --> Config2
    Builder --> Config3
    Builder --> Config4
    
    Config1 --> Terminal1
    Config2 --> Terminal2
    Config3 --> Terminal3
    Config4 --> Terminal4
    
    Terminal1 --> Result
    Terminal2 --> Result
    Terminal3 --> Result
    Terminal4 --> Result
    Terminal5 --> Result
```
Sources: [crates/top/re_sdk/src/recording_stream.rs:173-191](), [crates/top/re_sdk/src/recording_stream.rs:382-722]()

### Builder Configuration Methods

| Method | Description | Default |
|--------|-------------|---------|
| `new(app_id)` | Creates a builder for a specific application [crates/top/re_sdk/src/recording_stream.rs:194](). | N/A |
| `recording_id()` | Sets the recording UUID [crates/top/re_sdk/src/recording_stream.rs:213](). | Random UUID |
| `store_kind()` | Sets whether this is a `Recording` or `Blueprint` [crates/top/re_sdk/src/recording_stream.rs:201](). | `Recording` |
| `enabled()` | Explicitly enables/disables logging [crates/top/re_sdk/src/recording_stream.rs:238](). | Respects `RERUN` env var |
| `batcher_config()` | Configures micro-batching thresholds [crates/top/re_sdk/src/recording_stream.rs:252](). | `ChunkBatcherConfig::DEFAULT` |

Sources: [crates/top/re_sdk/src/recording_stream.rs:194-260]()

### Terminal Builder Methods

Terminal methods consume the builder and create the `RecordingStream` with a configured sink. For example, `save(path)` creates a `FileSink` [crates/top/re_sdk/src/recording_stream.rs:431](), while `connect_grpc(url)` creates a `GrpcSink` [crates/top/re_sdk/src/recording_stream.rs:518]().

Sources: [crates/top/re_sdk/src/recording_stream.rs:382-722]()

## LogSink Trait and Implementations

The `LogSink` trait defines the interface for all data destinations.

```rust
pub trait LogSink: Send + Sync + 'static {
    fn send(&self, msg: LogMsg);
    fn flush_blocking(&self, timeout: Duration) -> Result<(), SinkFlushError>;
}
```
Sources: [crates/top/re_sdk/src/log_sink.rs:38-60]()

### Sink Types and Use Cases

Title: LogSink Implementation Hierarchy
```mermaid
graph TB
    LogSink["LogSink trait (crates/top/re_sdk/src/log_sink.rs)"]
    
    subgraph Memory["In-Memory Sinks"]
        MemorySink["MemorySinkStorage"]
        BinaryStreamSink["BinaryStreamStorage (crates/top/re_sdk/src/binary_stream_sink.rs)"]
        BufferedSink["BufferedSink"]
    end
    
    subgraph Network["Network Sinks"]
        GrpcSink["GrpcSink"]
    end
    
    subgraph File["File Sinks"]
        FileSink["FileSink (re_log_encoding)"]
    end
    
    subgraph Composite["Composite Sinks"]
        MultiSink["MultiSink"]
        CallbackSink["CallbackSink"]
    end
    
    LogSink --> Memory
    LogSink --> Network
    LogSink --> File
    LogSink --> Composite
```
Sources: [crates/top/re_sdk/src/log_sink.rs:62-488](), [crates/top/re_sdk/src/binary_stream_sink.rs:26-27]()

### MemorySink and MemorySinkStorage
`MemorySinkStorage` stores log messages in a `VecDeque<LogMsg>` protected by a `Mutex` [crates/top/re_sdk/src/log_sink.rs:90-92](). It is primarily used for testing or when the application needs to manually inspect logged messages.

### BinaryStreamSink and BinaryStreamStorage
`BinaryStreamStorage` provides access to the raw RRD-encoded byte stream [crates/top/re_sdk/src/binary_stream_sink.rs:26-27](). In Python, this is exposed via `rr.binary_stream()` [rerun_py/rerun_sdk/rerun/recording_stream.py:42-78]().

### GrpcSink
`GrpcSink` sends data to a gRPC server (typically a Rerun Viewer or Proxy) [crates/top/re_sdk/src/log_sink.rs:237](). It is used by `connect_grpc()` [rerun_py/rerun_sdk/rerun/sinks.py:116-171]().

### MultiSink
`MultiSink` allows broadcasting messages to multiple sinks simultaneously [crates/top/re_sdk/src/log_sink.rs:62-64](). This is used by the `set_sinks()` API in Python [rerun_py/rerun_sdk/rerun/sinks.py:34-114]().

## Python SDK Interface

The Python SDK wraps the Rust `RecordingStream` using PyO3 bindings located in `rerun_py/src/python_bridge.rs`.

Title: Python to Rust RecordingStream Bridge
```mermaid
graph TB
    PyApp["Python App"]
    
    subgraph PySDK["Python SDK (rerun_py/rerun_sdk/rerun/)"]
        PyRec["RecordingStream (recording_stream.py)"]
        PySinks["sinks.py (spawn, connect_grpc, save)"]
    end
    
    subgraph Bridge["FFI Bridge (rerun_py/src/python_bridge.rs)"]
        PyBindings["rerun_bindings (pymodule)"]
        AllRecs["all_recordings() (Static Vec)"]
        GarbageQueue["GARBAGE_QUEUE (Arrow FFI Release)"]
    end
    
    subgraph RustCore["Rust Core (re_sdk)"]
        RustRec["RecordingStream"]
    end
    
    PyApp --> PyRec
    PyApp --> PySinks
    PyRec --> PyBindings
    PySinks --> PyBindings
    PyBindings --> RustRec
    PyBindings --> AllRecs
    PyBindings --> GarbageQueue
```
Sources: [rerun_py/src/python_bridge.rs:49-52](), [rerun_py/src/python_bridge.rs:88-91](), [rerun_py/rerun_sdk/rerun/recording_stream.py:153-200](), [rerun_py/rerun_sdk/rerun/sinks.py:34-213]()

### Key Python Functions
- `rr.init()`: Initializes the SDK and usually sets up a global `RecordingStream`.
- `rr.spawn()`: Spawns a viewer and connects the active stream to it [rerun_py/rerun_sdk/rerun/sinks.py:217]().
- `rr.set_sinks()`: Replaces existing sinks with a new set [rerun_py/rerun_sdk/rerun/sinks.py:34-114]().
- `GARBAGE_QUEUE`: A mechanism to prevent deadlocks when Arrow data logged from Python is dropped in Rust, ensuring the `release` callback runs only when the GIL is held [rerun_py/src/python_bridge.rs:75-85]().

## Micro-Batching and Flushing

`RecordingStream` uses a `ChunkBatcher` to aggregate data. Configuration is handled via `ChunkBatcherConfig` [crates/top/re_sdk/src/recording_stream.rs:12-13]().

- **Flushing:** `flush_blocking()` ensures all previously logged data from the calling thread has been processed and sent to the sink [crates/top/re_sdk/src/log_sink.rs:40-41]().
- **Forced Save:** The environment variable `_RERUN_TEST_FORCE_SAVE` can be used to override sinks and force output to a specific file path for testing purposes [crates/top/re_sdk/src/recording_stream.rs:36-46]().

Sources: [crates/top/re_sdk/src/recording_stream.rs:31-45](), [crates/top/re_sdk/src/log_sink.rs:40-41]()

---

# Page: Data Storage and Query System

# Data Storage and Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_chunk/src/batcher.rs](crates/store/re_chunk/src/batcher.rs)
- [crates/store/re_chunk/src/builder.rs](crates/store/re_chunk/src/builder.rs)
- [crates/store/re_chunk/src/chunk.rs](crates/store/re_chunk/src/chunk.rs)
- [crates/store/re_chunk/src/iter.rs](crates/store/re_chunk/src/iter.rs)
- [crates/store/re_chunk/src/lib.rs](crates/store/re_chunk/src/lib.rs)
- [crates/store/re_chunk/src/merge.rs](crates/store/re_chunk/src/merge.rs)
- [crates/store/re_chunk/src/shuffle.rs](crates/store/re_chunk/src/shuffle.rs)
- [crates/store/re_chunk/src/slice.rs](crates/store/re_chunk/src/slice.rs)
- [crates/store/re_chunk/src/transport.rs](crates/store/re_chunk/src/transport.rs)
- [crates/store/re_chunk_store/src/events.rs](crates/store/re_chunk_store/src/events.rs)
- [crates/store/re_chunk_store/src/gc.rs](crates/store/re_chunk_store/src/gc.rs)
- [crates/store/re_chunk_store/src/lib.rs](crates/store/re_chunk_store/src/lib.rs)
- [crates/store/re_chunk_store/src/lineage.rs](crates/store/re_chunk_store/src/lineage.rs)
- [crates/store/re_chunk_store/src/query.rs](crates/store/re_chunk_store/src/query.rs)
- [crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap](crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap)
- [crates/store/re_chunk_store/src/stats.rs](crates/store/re_chunk_store/src/stats.rs)
- [crates/store/re_chunk_store/src/store.rs](crates/store/re_chunk_store/src/store.rs)
- [crates/store/re_chunk_store/src/store_schema.rs](crates/store/re_chunk_store/src/store_schema.rs)
- [crates/store/re_chunk_store/src/writes.rs](crates/store/re_chunk_store/src/writes.rs)
- [crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap](crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap)
- [crates/store/re_datafusion/src/dataframe_query_provider/cpu_worker.rs](crates/store/re_datafusion/src/dataframe_query_provider/cpu_worker.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider/io_loop.rs](crates/store/re_datafusion/src/dataframe_query_provider/io_loop.rs)
- [crates/store/re_datafusion/src/segment_chunk_manifest.rs](crates/store/re_datafusion/src/segment_chunk_manifest.rs)
- [crates/store/re_entity_db/src/data_meta_per_timeline.rs](crates/store/re_entity_db/src/data_meta_per_timeline.rs)
- [crates/store/re_entity_db/src/entity_db.rs](crates/store/re_entity_db/src/entity_db.rs)
- [crates/store/re_query/src/cache.rs](crates/store/re_query/src/cache.rs)
- [crates/store/re_query/src/latest_at.rs](crates/store/re_query/src/latest_at.rs)
- [crates/store/re_query/src/lib.rs](crates/store/re_query/src/lib.rs)
- [crates/store/re_query/src/range.rs](crates/store/re_query/src/range.rs)
- [crates/store/re_redap_client/src/segment_chunk_provider.rs](crates/store/re_redap_client/src/segment_chunk_provider.rs)
- [crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap](crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap)
- [crates/store/re_sorbet/src/chunk_batch.rs](crates/store/re_sorbet/src/chunk_batch.rs)
- [crates/store/re_sorbet/src/chunk_schema.rs](crates/store/re_sorbet/src/chunk_schema.rs)
- [crates/store/re_sorbet/src/column_descriptor.rs](crates/store/re_sorbet/src/column_descriptor.rs)
- [crates/store/re_sorbet/src/column_descriptor_ref.rs](crates/store/re_sorbet/src/column_descriptor_ref.rs)
- [crates/store/re_sorbet/src/column_kind.rs](crates/store/re_sorbet/src/column_kind.rs)
- [crates/store/re_sorbet/src/component_column_descriptor.rs](crates/store/re_sorbet/src/component_column_descriptor.rs)
- [crates/store/re_sorbet/src/index_column_descriptor.rs](crates/store/re_sorbet/src/index_column_descriptor.rs)
- [crates/store/re_sorbet/src/lib.rs](crates/store/re_sorbet/src/lib.rs)
- [crates/store/re_sorbet/src/row_id_column_descriptor.rs](crates/store/re_sorbet/src/row_id_column_descriptor.rs)
- [crates/store/re_sorbet/src/sorbet_batch.rs](crates/store/re_sorbet/src/sorbet_batch.rs)
- [crates/store/re_sorbet/src/sorbet_columns.rs](crates/store/re_sorbet/src/sorbet_columns.rs)
- [crates/store/re_sorbet/src/sorbet_schema.rs](crates/store/re_sorbet/src/sorbet_schema.rs)
- [crates/store/re_types_core/src/lib.rs](crates/store/re_types_core/src/lib.rs)
- [crates/store/re_types_core/src/segment_id.rs](crates/store/re_types_core/src/segment_id.rs)
- [crates/store/re_types_core/src/tuid.rs](crates/store/re_types_core/src/tuid.rs)
- [crates/utils/re_byte_size/src/arrow_sizes.rs](crates/utils/re_byte_size/src/arrow_sizes.rs)
- [crates/utils/re_byte_size/src/std_sizes.rs](crates/utils/re_byte_size/src/std_sizes.rs)
- [crates/utils/re_memory/src/accounting_allocator.rs](crates/utils/re_memory/src/accounting_allocator.rs)
- [crates/utils/re_tuid/src/lib.rs](crates/utils/re_tuid/src/lib.rs)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png)

</details>



## Purpose and Scope

This document describes Rerun's time-series data storage and query system. It covers the core storage engine (`ChunkStore`), the atomic storage unit (`Chunk`), indexing strategies, query APIs (latest-at, range, and dataframe), caching mechanisms, virtual/remote data management, and garbage collection.

For information about how data flows from SDKs into this storage system, see [Data Flow Pipeline](#2.1). For the viewer's use of these query APIs, see [Application Structure](#5.1).

**Sources:** [crates/store/re_chunk_store/src/lib.rs:1-17]()

---

## Storage Architecture Overview

The storage system is organized in three main layers:

```mermaid
graph TB
    subgraph "High-Level Interface"
        EntityDb["EntityDb<br/>(entity_db.rs)"]
        StorageEngine["StorageEngine<br/>(re_query)"]
    end
    
    subgraph "Core Storage Layer"
        ChunkStore["ChunkStore<br/>(store.rs)"]
        QueryCache["QueryCache<br/>(cache.rs)"]
    end
    
    subgraph "Data Structures"
        Chunks["Chunks<br/>(chunk.rs)"]
        Indices["Temporal & Static Indices"]
    end
    
    subgraph "Virtual Data Management"
        RrdManifestIndex["RrdManifestIndex<br/>(rrd_manifest_index.rs)"]
        ChunkRequests["ChunkRequests<br/>(chunk_requests.rs)"]
    end
    
    EntityDb --> StorageEngine
    StorageEngine --> ChunkStore
    StorageEngine --> QueryCache
    ChunkStore --> Chunks
    ChunkStore --> Indices
    EntityDb --> RrdManifestIndex
    RrdManifestIndex --> ChunkRequests
    QueryCache -.invalidates on.-> ChunkStore
    
    style ChunkStore fill:none
    style QueryCache fill:none
    style RrdManifestIndex fill:none
```

**Diagram: Storage System Layers**

- **`EntityDb`**: High-level interface that owns a `StorageEngine` and provides convenience methods for logging, querying, and managing recordings. Maintains secondary indices like the entity tree and time histograms. [crates/store/re_entity_db/src/entity_db.rs:112-174]()
- **`StorageEngine`**: Encapsulates a `ChunkStore` and `QueryCache` handle, providing safe concurrent access through read guards. Prevents deadlocks by controlling access patterns. [crates/store/re_entity_db/src/entity_db.rs:153-162]()
- **`ChunkStore`**: The core storage engine built on Apache Arrow. Maintains all physical data chunks and indices. Supports O(log n) queries via sorted indices. [crates/store/re_chunk_store/src/lib.rs:1-12]()
- **`QueryCache`**: Lazy caching layer that memoizes query results. Listens to store events and invalidates affected cache entries. [crates/store/re_query/src/cache.rs:141-161]()
- **`RrdManifestIndex`**: Tracks virtual/remote chunks that haven't been loaded yet. Manages prefetching and on-demand loading. [crates/store/re_entity_db/src/rrd_manifest_index.rs:138-181]()

**Sources:** [crates/store/re_entity_db/src/entity_db.rs:112-174](), [crates/store/re_chunk_store/src/store.rs:18-87](), [crates/store/re_query/src/cache.rs:141-161]()

---

## Chunk: The Atomic Storage Unit

### Structure

A `Chunk` is the fundamental unit of storage, containing multiple rows of data for a single entity path. Each chunk is identified by a unique `ChunkId`.

```mermaid
graph TB
    Chunk["Chunk (chunk.rs)"]
    
    Chunk --> ChunkId["id: ChunkId"]
    Chunk --> EntityPath["entity_path: EntityPath"]
    Chunk --> RowIds["row_ids: FixedSizeBinaryArray<br/>(RowId)"]
    Chunk --> Timelines["timelines: IntMap<TimelineName, TimeColumn>"]
    Chunk --> Components["components: ChunkComponents"]
    
    Timelines --> TimeColumn1["TimeColumn (chunk.rs)<br/>timeline: Timeline<br/>times: ScalarBuffer<i64><br/>is_sorted: bool"]
    
    Components --> ComponentCol["SerializedComponentColumn (re_types_core)<br/>descriptor: ComponentDescriptor<br/>list_array: ListArray"]
    
    style Chunk fill:none
    style RowIds fill:none
    style Timelines fill:none
    style Components fill:none
```

**Diagram: Chunk Internal Structure**

| Field | Type | Description |
|-------|------|-------------|
| `id` | `ChunkId` | Unique identifier for this chunk |
| `entity_path` | `EntityPath` | The entity this chunk belongs to |
| `row_ids` | `RowId` column | 128-bit unique row identifiers |
| `timelines` | `IntMap<TimelineName, TimeColumn>` | Time data for each timeline |
| `components` | `ChunkComponents` | Sparse component columns (Arrow ListArrays) |

**Key characteristics:**
- **Arrow-native**: All data stored as Arrow arrays for zero-copy operations. [crates/store/re_chunk/src/chunk.rs:209-215]()
- **Sparse components**: Not every row has data for every component. `ChunkComponents` maps `ComponentIdentifier` to `SerializedComponentColumn`. [crates/store/re_chunk/src/chunk.rs:72-74]()
- **Multi-timeline**: Each chunk can have data on multiple timelines simultaneously. [crates/store/re_chunk/src/chunk.rs:135-149]()
- **Sortedness**: Chunks track whether their `RowId`s and time columns are sorted, which enables optimized binary search queries. [crates/store/re_chunk/src/iter.rs:63-79]()
- **Transport**: Chunks can be converted to/from Arrow `RecordBatch` or `re_sorbet::ChunkBatch` for IPC and storage. [crates/store/re_chunk/src/transport.rs:18-27]()

**Sources:** [crates/store/re_chunk/src/chunk.rs:72-164](), [crates/store/re_chunk/src/iter.rs:55-79](), [crates/store/re_chunk/src/transport.rs:18-140]()

---

## Storage Indices

The `ChunkStore` maintains multiple indices to enable efficient queries:

### Index Structure

```mermaid
graph TB
    subgraph "ChunkStore (store.rs) Indices"
        ChunksById["physical_chunks_per_chunk_id<br/>HashMap<ChunkId, Arc<Chunk>>"]
        ChunksByRowId["physical_chunk_ids_per_min_row_id<br/>BTreeMap<RowId, ChunkId>"]
        
        StaticIndex["static_chunk_ids_per_entity<br/>IntMap<EntityPath,<br/>  IntMap<ComponentIdentifier, ChunkId>>"]
        
        TemporalIndexPerComp["temporal_chunk_ids_per_entity_per_component<br/>IntMap<EntityPath,<br/>  IntMap<TimelineName,<br/>    IntMap<ComponentIdentifier, ChunkIdSetPerTime>>>"]
        
        TemporalIndexGlobal["temporal_chunk_ids_per_entity<br/>IntMap<EntityPath,<br/>  IntMap<TimelineName, ChunkIdSetPerTime>>"]
    end
    
    subgraph "ChunkIdSetPerTime (store.rs)"
        MaxInterval["max_interval_length: u64"]
        PerStart["per_start_time: BTreeMap<TimeInt, ChunkIdSet>"]
        PerEnd["per_end_time: BTreeMap<TimeInt, ChunkIdSet>"]
    end
    
    TemporalIndexPerComp --> PerStart
    TemporalIndexPerComp --> PerEnd
    TemporalIndexGlobal --> PerStart
    TemporalIndexGlobal --> PerEnd
    
    style ChunksById fill:none
    style StaticIndex fill:none
    style TemporalIndexPerComp fill:none
```

**Diagram: ChunkStore Index Organization**

### Index Types

| Index | Purpose | Query Type |
|-------|---------|------------|
| `physical_chunks_per_chunk_id` | Physical chunk storage | Direct chunk access |
| `physical_chunk_ids_per_min_row_id` | Row ID → Chunk mapping | Lookup by RowId |
| `static_chunk_ids_per_entity` | Static data per component | Static latest-at queries |
| `temporal_chunk_ids_per_entity_per_component` | Temporal data with component granularity | Component-specific range/latest-at |
| `temporal_chunk_ids_per_entity` | Temporal data without component granularity | Entity-level queries |

**Sources:** [crates/store/re_chunk_store/src/writes.rs:30-49](), [crates/store/re_chunk_store/src/query.rs:112-162](), [crates/store/re_chunk_store/src/store.rs:11-13]()

---

## Query APIs

### Latest-At Queries

Latest-at queries return the most recent value for each component at or before a given time.

```mermaid
graph TB
    LatestAtQuery["LatestAtQuery (re_chunk)<br/>timeline: TimelineName<br/>at: TimeInt"]
    
    LatestAtQuery --> Cache["QueryCache::latest_at (latest_at.rs)"]
    Cache --> Store["ChunkStore::latest_at_relevant_chunks"]
    
    Store --> StaticCheck{Static data?}
    StaticCheck -->|Yes| StaticIndex["static_chunk_ids_per_entity"]
    StaticCheck -->|No| TemporalLookup["temporal_chunk_ids_per_entity_per_component"]
    
    TemporalLookup --> FindChunks["Find chunks via per_end_time"]
    FindChunks --> ChunkLatestAt["Chunk::latest_at<br/>Binary search within chunk"]
    
    StaticIndex --> ChunkLatestAt
    
    ChunkLatestAt --> Results["LatestAtResults"]
    
    style Cache fill:none
    style Store fill:none
    style Results fill:none
```

**Diagram: Latest-At Query Flow**

**Query-time clears:**
The query system handles `Clear` components at query time. It recursively checks parents for recursive clears and compares the clear's `RowId` and `TimeInt` against the data index to determine visibility. [crates/store/re_query/src/latest_at.rs:62-150]()

**Sources:** [crates/store/re_query/src/latest_at.rs:37-150](), [crates/store/re_chunk_store/src/query.rs:170-187]()

---

### Dataframe Query API

The Dataframe system allows for SQL-like analytics over stored data, including bulk ingestion and projection. It uses a `QueryExpression` to define view contents, filters, and sampling strategies. `QueryHandle` provides an iterator-like interface for consuming results as Arrow `RecordBatch`es.

For details, see [Dataframe Query API](#4.2).

**Sources:** [crates/store/re_chunk_store/src/dataframe.rs:51-54](), [crates/store/re_chunk_store/src/lib.rs:51-54]()

---

## Query Caching

The `QueryCache` memoizes query results to avoid redundant store access. It is keyed by `QueryCacheKey` which includes `EntityPath`, `TimelineName`, and `ComponentIdentifier`. [crates/store/re_query/src/latest_at.rs:101-103]()

### Invalidation Strategy

The cache uses **lazy invalidation**:
1. `QueryCache` subscribes to `ChunkStoreEvent`s via the `StorageEngine`. [crates/store/re_entity_db/src/entity_db.rs:153-163]()
2. When data is inserted or deleted, affected cache keys are marked dirty.
3. On the next query, the cache entry checks for pending invalidations (`handle_pending_invalidation`) before returning data. [crates/store/re_query/src/latest_at.rs:111-113](), [crates/store/re_query/src/range.rs:60]()

**Sources:** [crates/store/re_query/src/latest_at.rs:108-113](), [crates/store/re_query/src/range.rs:58-62]()

---

## Virtual Data and Catalog System

Rerun supports remote dataset management via the **Catalog System**. This includes tracking chunks that exist on a remote server (e.g., via REDAP) but are not yet loaded into local memory. Chunks can be inserted as "virtual" additions using an `RrdManifest`. [crates/store/re_chunk_store/src/writes.rs:31-35]()

### Chunk Tracking
The store can track missing virtual chunks during queries using `ChunkTrackingMode`. If set to `Report`, queries will populate `missing_virtual` lists in results, allowing the viewer to trigger downloads. [crates/store/re_chunk_store/src/lib.rs:120-133](), [crates/store/re_query/src/range.rs:85-108]()

For details, see [Catalog System](#4.3).

**Sources:** [crates/store/re_chunk_store/src/writes.rs:31-156](), [crates/store/re_query/src/range.rs:85-108]()

---

## Garbage Collection

The `ChunkStore` performs garbage collection (GC) to manage memory usage based on a `GarbageCollectionTarget` and `GarbageCollectionOptions`. [crates/store/re_chunk_store/src/gc.rs:29-41](), [crates/store/re_chunk_store/src/gc.rs:72-117]()

### GC Strategies

1. **Time-based GC**: Removes chunks furthest from a specific `TimelinePoint` using `find_temporal_chunks_furthest_from`. [crates/store/re_chunk_store/src/gc.rs:103-110](), [crates/store/re_chunk_store/src/query.rs:42-81]()
2. **RowId-based GC**: Removes chunks based on their insertion order (`RowId`) if time-based collection is insufficient. [crates/store/re_chunk_store/src/gc.rs:175-178]()
3. **Protection**: Chunks can be protected from GC via `protected_chunks`, `protect_latest` (preserving N latest values), or by being within `protected_time_ranges`. [crates/store/re_chunk_store/src/gc.rs:88-101]()

**Sources:** [crates/store/re_chunk_store/src/gc.rs:163-184](), [crates/store/re_chunk_store/src/query.rs:42-81]()

---

## Configuration

### ChunkStoreConfig

Controls the behavior of the storage engine, including compaction thresholds, splitting behavior, and changelog settings. [crates/store/re_chunk_store/src/store.rs:19-32]()

| Field | Default | Description |
|-------|---------|-------------|
| `enable_changelog` | `true` | Whether to emit `ChunkStoreEvent`s on modification. |
| `chunk_max_bytes` | ~393KiB | Threshold for chunk compaction/splitting. [crates/store/re_chunk_store/src/store.rs:149]() |
| `chunk_max_rows` | 4096 | Maximum rows per temporal chunk. [crates/store/re_chunk_store/src/store.rs:153]() |
| `chunk_max_rows_if_unsorted` | 1024 | Maximum rows for non-time-sorted chunks. [crates/store/re_chunk_store/src/store.rs:155]() |

**Sources:** [crates/store/re_chunk_store/src/store.rs:138-156]()

---

# Page: Chunk Storage

# Chunk Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_chunk/src/batcher.rs](crates/store/re_chunk/src/batcher.rs)
- [crates/store/re_chunk/src/builder.rs](crates/store/re_chunk/src/builder.rs)
- [crates/store/re_chunk/src/chunk.rs](crates/store/re_chunk/src/chunk.rs)
- [crates/store/re_chunk/src/iter.rs](crates/store/re_chunk/src/iter.rs)
- [crates/store/re_chunk/src/latest_at.rs](crates/store/re_chunk/src/latest_at.rs)
- [crates/store/re_chunk/src/lib.rs](crates/store/re_chunk/src/lib.rs)
- [crates/store/re_chunk/src/merge.rs](crates/store/re_chunk/src/merge.rs)
- [crates/store/re_chunk/src/range.rs](crates/store/re_chunk/src/range.rs)
- [crates/store/re_chunk/src/shuffle.rs](crates/store/re_chunk/src/shuffle.rs)
- [crates/store/re_chunk/src/slice.rs](crates/store/re_chunk/src/slice.rs)
- [crates/store/re_chunk/src/split.rs](crates/store/re_chunk/src/split.rs)
- [crates/store/re_chunk/src/transport.rs](crates/store/re_chunk/src/transport.rs)
- [crates/store/re_chunk/tests/latest_at.rs](crates/store/re_chunk/tests/latest_at.rs)
- [crates/store/re_chunk/tests/range.rs](crates/store/re_chunk/tests/range.rs)
- [crates/store/re_chunk_store/src/compact.rs](crates/store/re_chunk_store/src/compact.rs)
- [crates/store/re_chunk_store/src/events.rs](crates/store/re_chunk_store/src/events.rs)
- [crates/store/re_chunk_store/src/gc.rs](crates/store/re_chunk_store/src/gc.rs)
- [crates/store/re_chunk_store/src/lazy_store.rs](crates/store/re_chunk_store/src/lazy_store.rs)
- [crates/store/re_chunk_store/src/lib.rs](crates/store/re_chunk_store/src/lib.rs)
- [crates/store/re_chunk_store/src/lineage.rs](crates/store/re_chunk_store/src/lineage.rs)
- [crates/store/re_chunk_store/src/profile.rs](crates/store/re_chunk_store/src/profile.rs)
- [crates/store/re_chunk_store/src/properties.rs](crates/store/re_chunk_store/src/properties.rs)
- [crates/store/re_chunk_store/src/query.rs](crates/store/re_chunk_store/src/query.rs)
- [crates/store/re_chunk_store/src/rebatch_videos.rs](crates/store/re_chunk_store/src/rebatch_videos.rs)
- [crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap](crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap)
- [crates/store/re_chunk_store/src/stats.rs](crates/store/re_chunk_store/src/stats.rs)
- [crates/store/re_chunk_store/src/store.rs](crates/store/re_chunk_store/src/store.rs)
- [crates/store/re_chunk_store/src/store_schema.rs](crates/store/re_chunk_store/src/store_schema.rs)
- [crates/store/re_chunk_store/src/writes.rs](crates/store/re_chunk_store/src/writes.rs)
- [crates/store/re_chunk_store/tests/compact.rs](crates/store/re_chunk_store/tests/compact.rs)
- [crates/store/re_chunk_store/tests/correctness.rs](crates/store/re_chunk_store/tests/correctness.rs)
- [crates/store/re_chunk_store/tests/gc.rs](crates/store/re_chunk_store/tests/gc.rs)
- [crates/store/re_chunk_store/tests/reads.rs](crates/store/re_chunk_store/tests/reads.rs)
- [crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap](crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap)
- [crates/store/re_datafusion/src/dataframe_query_provider/cpu_worker.rs](crates/store/re_datafusion/src/dataframe_query_provider/cpu_worker.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider/io_loop.rs](crates/store/re_datafusion/src/dataframe_query_provider/io_loop.rs)
- [crates/store/re_datafusion/src/segment_chunk_manifest.rs](crates/store/re_datafusion/src/segment_chunk_manifest.rs)
- [crates/store/re_entity_db/src/data_meta_per_timeline.rs](crates/store/re_entity_db/src/data_meta_per_timeline.rs)
- [crates/store/re_entity_db/src/entity_db.rs](crates/store/re_entity_db/src/entity_db.rs)
- [crates/store/re_log_encoding/src/chunk_provider/mod.rs](crates/store/re_log_encoding/src/chunk_provider/mod.rs)
- [crates/store/re_log_encoding/src/chunk_provider/rrd.rs](crates/store/re_log_encoding/src/chunk_provider/rrd.rs)
- [crates/store/re_log_types/src/index/absolute_time_range.rs](crates/store/re_log_types/src/index/absolute_time_range.rs)
- [crates/store/re_log_types/src/index/duration.rs](crates/store/re_log_types/src/index/duration.rs)
- [crates/store/re_log_types/src/index/mod.rs](crates/store/re_log_types/src/index/mod.rs)
- [crates/store/re_log_types/src/index/non_min_i64.rs](crates/store/re_log_types/src/index/non_min_i64.rs)
- [crates/store/re_log_types/src/index/time_cell.rs](crates/store/re_log_types/src/index/time_cell.rs)
- [crates/store/re_log_types/src/index/time_int.rs](crates/store/re_log_types/src/index/time_int.rs)
- [crates/store/re_log_types/src/index/time_point.rs](crates/store/re_log_types/src/index/time_point.rs)
- [crates/store/re_log_types/src/index/time_real.rs](crates/store/re_log_types/src/index/time_real.rs)
- [crates/store/re_log_types/src/index/time_type.rs](crates/store/re_log_types/src/index/time_type.rs)
- [crates/store/re_log_types/src/index/timeline.rs](crates/store/re_log_types/src/index/timeline.rs)
- [crates/store/re_log_types/src/index/timestamp.rs](crates/store/re_log_types/src/index/timestamp.rs)
- [crates/store/re_log_types/src/index/timestamp_format.rs](crates/store/re_log_types/src/index/timestamp_format.rs)
- [crates/store/re_log_types/src/lib.rs](crates/store/re_log_types/src/lib.rs)
- [crates/store/re_query/src/cache.rs](crates/store/re_query/src/cache.rs)
- [crates/store/re_query/src/latest_at.rs](crates/store/re_query/src/latest_at.rs)
- [crates/store/re_query/src/lib.rs](crates/store/re_query/src/lib.rs)
- [crates/store/re_query/src/range.rs](crates/store/re_query/src/range.rs)
- [crates/store/re_redap_client/src/segment_chunk_provider.rs](crates/store/re_redap_client/src/segment_chunk_provider.rs)
- [crates/store/re_redap_tests/Cargo.toml](crates/store/re_redap_tests/Cargo.toml)
- [crates/store/re_redap_tests/src/tests/column_projection.rs](crates/store/re_redap_tests/src/tests/column_projection.rs)
- [crates/store/re_redap_tests/src/tests/dataset_schema.rs](crates/store/re_redap_tests/src/tests/dataset_schema.rs)
- [crates/store/re_redap_tests/src/tests/entries_table.rs](crates/store/re_redap_tests/src/tests/entries_table.rs)
- [crates/store/re_redap_tests/src/tests/fetch_chunks.rs](crates/store/re_redap_tests/src/tests/fetch_chunks.rs)
- [crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap](crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap)
- [crates/store/re_redap_tests/src/tests/write_table.rs](crates/store/re_redap_tests/src/tests/write_table.rs)
- [crates/store/re_redap_tests/src/utils/mod.rs](crates/store/re_redap_tests/src/utils/mod.rs)
- [crates/store/re_server/src/store/resolved_store.rs](crates/store/re_server/src/store/resolved_store.rs)
- [crates/store/re_sorbet/src/chunk_batch.rs](crates/store/re_sorbet/src/chunk_batch.rs)
- [crates/store/re_sorbet/src/chunk_schema.rs](crates/store/re_sorbet/src/chunk_schema.rs)
- [crates/store/re_sorbet/src/column_descriptor.rs](crates/store/re_sorbet/src/column_descriptor.rs)
- [crates/store/re_sorbet/src/column_descriptor_ref.rs](crates/store/re_sorbet/src/column_descriptor_ref.rs)
- [crates/store/re_sorbet/src/column_kind.rs](crates/store/re_sorbet/src/column_kind.rs)
- [crates/store/re_sorbet/src/component_column_descriptor.rs](crates/store/re_sorbet/src/component_column_descriptor.rs)
- [crates/store/re_sorbet/src/index_column_descriptor.rs](crates/store/re_sorbet/src/index_column_descriptor.rs)
- [crates/store/re_sorbet/src/lib.rs](crates/store/re_sorbet/src/lib.rs)
- [crates/store/re_sorbet/src/row_id_column_descriptor.rs](crates/store/re_sorbet/src/row_id_column_descriptor.rs)
- [crates/store/re_sorbet/src/sorbet_batch.rs](crates/store/re_sorbet/src/sorbet_batch.rs)
- [crates/store/re_sorbet/src/sorbet_columns.rs](crates/store/re_sorbet/src/sorbet_columns.rs)
- [crates/store/re_sorbet/src/sorbet_schema.rs](crates/store/re_sorbet/src/sorbet_schema.rs)
- [crates/store/re_types_core/src/lib.rs](crates/store/re_types_core/src/lib.rs)
- [crates/store/re_types_core/src/segment_id.rs](crates/store/re_types_core/src/segment_id.rs)
- [crates/store/re_types_core/src/tuid.rs](crates/store/re_types_core/src/tuid.rs)
- [crates/top/rerun/src/commands/rrd/merge_optimize.rs](crates/top/rerun/src/commands/rrd/merge_optimize.rs)
- [crates/utils/re_arrow_util/Cargo.toml](crates/utils/re_arrow_util/Cargo.toml)
- [crates/utils/re_arrow_util/src/arrays.rs](crates/utils/re_arrow_util/src/arrays.rs)
- [crates/utils/re_arrow_util/src/batches.rs](crates/utils/re_arrow_util/src/batches.rs)
- [crates/utils/re_arrow_util/src/format.rs](crates/utils/re_arrow_util/src/format.rs)
- [crates/utils/re_arrow_util/src/lib.rs](crates/utils/re_arrow_util/src/lib.rs)
- [crates/utils/re_byte_size/src/arrow_sizes.rs](crates/utils/re_byte_size/src/arrow_sizes.rs)
- [crates/utils/re_byte_size/src/std_sizes.rs](crates/utils/re_byte_size/src/std_sizes.rs)
- [crates/utils/re_format/Cargo.toml](crates/utils/re_format/Cargo.toml)
- [crates/utils/re_format/src/duration.rs](crates/utils/re_format/src/duration.rs)
- [crates/utils/re_format/src/lib.rs](crates/utils/re_format/src/lib.rs)
- [crates/utils/re_format/src/time.rs](crates/utils/re_format/src/time.rs)
- [crates/utils/re_memory/src/accounting_allocator.rs](crates/utils/re_memory/src/accounting_allocator.rs)
- [crates/utils/re_tuid/src/lib.rs](crates/utils/re_tuid/src/lib.rs)
- [crates/viewer/re_component_ui/src/video_timestamp.rs](crates/viewer/re_component_ui/src/video_timestamp.rs)
- [crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs](crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png)
- [crates/viewer/re_ui/src/list_item/navigation.rs](crates/viewer/re_ui/src/list_item/navigation.rs)
- [crates/viewer/re_ui/src/time.rs](crates/viewer/re_ui/src/time.rs)
- [rerun_py/rerun_sdk/rerun/experimental/__init__.py](rerun_py/rerun_sdk/rerun/experimental/__init__.py)
- [rerun_py/rerun_sdk/rerun/experimental/_chunk_store.py](rerun_py/rerun_sdk/rerun/experimental/_chunk_store.py)
- [rerun_py/rerun_sdk/rerun/experimental/_lazy_chunk_stream.py](rerun_py/rerun_sdk/rerun/experimental/_lazy_chunk_stream.py)
- [rerun_py/rerun_sdk/rerun/experimental/_lazy_store.py](rerun_py/rerun_sdk/rerun/experimental/_lazy_store.py)
- [rerun_py/rerun_sdk/rerun/experimental/_optimization_profile.py](rerun_py/rerun_sdk/rerun/experimental/_optimization_profile.py)
- [rerun_py/src/chunk_stream/chunk_store.rs](rerun_py/src/chunk_stream/chunk_store.rs)
- [rerun_py/src/chunk_stream/engine.rs](rerun_py/src/chunk_stream/engine.rs)
- [rerun_py/src/chunk_stream/error.rs](rerun_py/src/chunk_stream/error.rs)
- [rerun_py/src/chunk_stream/lazy_store.rs](rerun_py/src/chunk_stream/lazy_store.rs)
- [rerun_py/src/chunk_stream/mod.rs](rerun_py/src/chunk_stream/mod.rs)
- [rerun_py/src/chunk_stream/py_stream.rs](rerun_py/src/chunk_stream/py_stream.rs)
- [rerun_py/src/chunk_stream/rrd_reader.rs](rerun_py/src/chunk_stream/rrd_reader.rs)
- [rerun_py/src/chunk_stream/stream.rs](rerun_py/src/chunk_stream/stream.rs)
- [rerun_py/tests/integration/test_chunk_store.py](rerun_py/tests/integration/test_chunk_store.py)
- [rerun_py/tests/integration/test_lazy_chunk_store.py](rerun_py/tests/integration/test_lazy_chunk_store.py)
- [rerun_py/tests/integration/test_lazy_chunk_stream.py](rerun_py/tests/integration/test_lazy_chunk_stream.py)
- [rerun_py/tests/unit/test_optimization_profile.py](rerun_py/tests/unit/test_optimization_profile.py)
- [rerun_py/tests/unit/test_optimization_profile_parity.py](rerun_py/tests/unit/test_optimization_profile_parity.py)

</details>



This page documents Rerun's physical storage layer, focusing on how data is stored and indexed in memory. The core components are `Chunk` (the atomic storage unit), `ChunkStore` (the indexed collection of chunks), and `EntityDb` (the entity-centric interface wrapping the store). This page covers chunk structure, indexing strategies, garbage collection, and the chunk lifecycle including splitting and compaction.

For information about querying this stored data, see [Dataframe Query API](#4.2). For remote dataset management, see [Catalog System](#4.3).

---

## The Chunk: Basic Storage Unit

### Structure and Organization

A `Chunk` is Rerun's atomic unit of storage, implemented as a column-oriented Arrow-based structure. Each chunk stores data for a single entity path and contains multiple rows of time-series data.

Title: Chunk Structure
```mermaid
graph TB
    subgraph Chunk["Chunk Structure [crates/store/re_chunk/src/chunk.rs]"]
        ChunkId["id: ChunkId<br/>(unique identifier)"]
        EntityPath["entity_path: EntityPath<br/>(single entity)"]
        RowIds["row_ids: FixedSizeBinaryArray<br/>(RowId per row)"]
        Timelines["timelines: IntMap&lt;TimelineName, TimeColumn&gt;<br/>(time data per timeline)"]
        Components["components: ChunkComponents<br/>(sparse component columns)"]
        Sorted["is_sorted: bool<br/>(sorted by RowId?)"]
    end
    
    subgraph TimeColumn["TimeColumn Details [crates/store/re_chunk/src/chunk.rs]"]
        Timeline["timeline: Timeline"]
        Times["times: ArrowScalarBuffer&lt;i64&gt;"]
        TimeRange["time_range: AbsoluteTimeRange"]
        TimeSorted["is_sorted: bool"]
    end
    
    subgraph Components_Detail["ChunkComponents Details [crates/store/re_chunk/src/chunk.rs]"]
        ComponentMap["IntMap&lt;ComponentIdentifier,<br/>SerializedComponentColumn&gt;"]
        ComponentCol["SerializedComponentColumn:<br/>- list_array: ArrowListArray<br/>- descriptor: ComponentDescriptor"]
    end
    
    Timelines --> TimeColumn
    Components --> Components_Detail
```

**Key Characteristics:**
- **Single Entity**: Each chunk stores data for exactly one `EntityPath` [crates/store/re_chunk/src/chunk.rs:218-220]().
- **Sorted by RowId**: Chunks must be sorted by `RowId` before insertion into the store [crates/store/re_chunk/src/chunk.rs:229-233]().
- **Sparse Components**: Component columns can have null values for rows where that component wasn't logged [crates/store/re_chunk/src/chunk.rs:72-87]().
- **Multiple Timelines**: A chunk can contain data on multiple timelines simultaneously [crates/store/re_chunk/src/chunk.rs:240-242]().
- **Arrow-Native**: All data stored as Arrow arrays for zero-copy serialization [crates/store/re_chunk/src/chunk.rs:209-215]().
- **Transportable**: Chunks can be converted to `re_sorbet::ChunkBatch` or `ArrowRecordBatch` for IPC/Transport [crates/store/re_chunk/src/transport.rs:18-27]().

Sources: [crates/store/re_chunk/src/chunk.rs:209-248](), [crates/store/re_chunk/src/transport.rs:18-140]()

### Row IDs and Ordering

Every row in a chunk has a unique `RowId`, which serves as the global ordering mechanism. The `RowId` is a 128-bit value ensuring global uniqueness across distributed logging.

Title: Row Ordering and Constraints
```mermaid
graph LR
    subgraph "Row Ordering [crates/store/re_chunk/src/chunk.rs]"
        RowId1["RowId::new()<br/>(earliest)"]
        RowId2["RowId::new()"]
        RowId3["RowId::new()<br/>(latest)"]
    end
    
    subgraph "Chunk Requirements [crates/store/re_chunk_store/src/writes.rs]"
        Sorted["Chunks must be sorted<br/>by RowId before insertion"]
        Unique["Duplicate RowIds cause<br/>undefined behavior"]
    end
    
    RowId1 --> RowId2 --> RowId3
    RowId3 --> Sorted
    Sorted --> Unique
```

Sources: [crates/store/re_chunk_store/src/writes.rs:89-91](), [crates/store/re_chunk/src/chunk.rs:229-233]()

---

## ChunkStore Architecture

### Core Data Structures

`ChunkStore` is the central storage engine, maintaining multiple indices to enable efficient queries. It distinguishes between **physical chunks** (loaded in memory) and **virtual chunks** (metadata-only, with data defined by an `RrdManifest`) [crates/store/re_chunk_store/src/writes.rs:35-42]().

Title: ChunkStore Internal Organization
```mermaid
graph TB
    subgraph ChunkStore["ChunkStore Main Fields [crates/store/re_chunk_store/src/store.rs]"]
        StoreId["id: StoreId"]
        Config["config: ChunkStoreConfig"]
        PhysicalChunks["physical_chunks_per_chunk_id:<br/>IntMap&lt;ChunkId, Arc&lt;Chunk&gt;&gt;<br/>(physical/loaded chunks only)"]
    end
    
    subgraph TemporalIndices["Temporal Indices"]
        WithComponent["temporal_chunk_ids_per_entity_per_component:<br/>Entity → Timeline → Component → ChunkIdSetPerTime"]
        WithoutComponent["temporal_chunk_ids_per_entity:<br/>Entity → Timeline → ChunkIdSetPerTime"]
    end
    
    subgraph StaticIndices["Static Indices"]
        StaticIndex["static_chunk_ids_per_entity:<br/>IntMap&lt;EntityPath, IntMap&lt;Component, ChunkId&gt;&gt;"]
    end
    
    ChunkStore --> TemporalIndices
    ChunkStore --> StaticIndices
    PhysicalChunks -.references.-> WithComponent
    PhysicalChunks -.references.-> WithoutComponent
    PhysicalChunks -.references.-> StaticIndex
```

Sources: [crates/store/re_chunk_store/src/store.rs:354-546](), [crates/store/re_chunk_store/src/writes.rs:30-50]()

### ChunkIdSetPerTime: Time-Based Indexing

The fundamental building block of temporal indices is `ChunkIdSetPerTime`, which organizes chunk IDs by their start and end times to allow `O(log N)` query bounds [crates/store/re_chunk_store/src/lib.rs:5-6]().

Title: Time-Based Indexing Structure
```mermaid
graph TB
    subgraph ChunkIdSetPerTime["ChunkIdSetPerTime Structure [crates/store/re_chunk_store/src/store.rs]"]
        MaxInterval["max_interval_length: u64<br/>(longest time span covered)"]
        PerStart["per_start_time:<br/>BTreeMap&lt;TimeInt, ChunkIdSet&gt;<br/>(chunks indexed by start time)"]
        PerEnd["per_end_time:<br/>BTreeMap&lt;TimeInt, ChunkIdSet&gt;<br/>(chunks indexed by end time)"]
    end
    
    subgraph QueryUsage["Used By Queries [crates/store/re_chunk_store/src/query.rs]"]
        LatestAt["latest_at queries<br/>walk backwards from per_end_time"]
        Range["range queries<br/>find overlapping chunks"]
        Optimization["max_interval_length bounds<br/>backward walk distance"]
    end
    
    PerEnd --> LatestAt
    PerStart --> Range
    PerEnd --> Range
    MaxInterval --> Optimization
```

Sources: [crates/store/re_chunk_store/src/store.rs:246-286](), [crates/store/re_chunk_store/src/query.rs:400-483]()

---

## Indexing Strategies

### Multi-Dimensional Indexing

The store maintains separate indices for different access patterns.

Title: Multi-Dimensional Index Access
```mermaid
graph TB
    subgraph Dimensions["Index Dimensions"]
        Entity["Entity Path"]
        Timeline["Timeline"]
        Component["Component"]
        Time["Time Value"]
    end
    
    subgraph TemporalWithComp["temporal_chunk_ids_per_entity_per_component"]
        TWC_Org["Entity → Timeline → Component<br/>→ ChunkIdSetPerTime"]
    end
    
    subgraph TemporalNoComp["temporal_chunk_ids_per_entity"]
        TNC_Org["Entity → Timeline<br/>→ ChunkIdSetPerTime"]
    end
    
    subgraph StaticIdx["static_chunk_ids_per_entity"]
        Static_Org["Entity → Component<br/>→ ChunkId"]
    end
    
    Entity --> TemporalWithComp
    Timeline --> TemporalWithComp
    Component --> TemporalWithComp
    Time --> TemporalWithComp
    
    Entity --> TemporalNoComp
    Timeline --> TemporalNoComp
    Time --> TemporalNoComp
    
    Entity --> StaticIdx
    Component --> StaticIdx
```

Sources: [crates/store/re_chunk_store/src/store.rs:407-506](), [crates/store/re_chunk_store/src/query.rs:123-162]()

### Static vs Temporal Data

- **Temporal Data**: Indexed by timeline and time range. Multiple chunks can exist for the same entity/component/timeline [crates/store/re_chunk_store/src/writes.rs:100-110]().
- **Static Data**: Indexed by entity and component. Newer static data (by `RowId`) overwrites older data in the index [crates/store/re_chunk_store/src/writes.rs:75-80]().

Sources: [crates/store/re_chunk_store/src/writes.rs:59-155]()

---

## EntityDb: Entity-Centric Interface

### Layered Architecture

`EntityDb` provides a higher-level, entity-centric view over `ChunkStore`, adding metadata tracking and event handling.

Title: EntityDb Layering
```mermaid
graph TB
    subgraph EntityDb["EntityDb Structure [crates/store/re_entity_db/src/entity_db.rs]"]
        StoreId["store_id: StoreId"]
        EnableIdx["enable_viewer_indexes: bool"]
        DataSource["data_source: Option&lt;LogSource&gt;"]
        StorageEngine["storage_engine: StorageEngine<br/>(ChunkStore + QueryCache)"]
    end
    
    subgraph SecondaryIndices["Secondary Indices"]
        EntityTree["entity_tree: EntityTree"]
        ManifestIndex["rrd_manifest_index: RrdManifestIndex"]
    end
    
    subgraph Metadata["Metadata Tracking"]
        SetStoreInfo["set_store_info: Option&lt;SetStoreInfo&gt;"]
        LatestRowId["latest_row_id: Option&lt;RowId&gt;"]
        LastModified["last_modified_at: Instant"]
    end
    
    EntityDb --> SecondaryIndices
    EntityDb --> Metadata
    StorageEngine -.contains.-> ChunkStore["ChunkStore"]
    StorageEngine -.contains.-> QueryCache["QueryCache"]
```

Sources: [crates/store/re_entity_db/src/entity_db.rs:112-174](), [crates/store/re_entity_db/src/entity_db.rs:204-210]()

### Storage Engine Safety

`EntityDb` uses `StorageEngine` which wraps both a `ChunkStore` and `QueryCache` with lifetime management to prevent deadlocks [crates/store/re_entity_db/src/entity_db.rs:154-162]().

Title: StorageEngine Access Pattern
```mermaid
graph TB
    subgraph Access["Safe Access [crates/store/re_entity_db/src/entity_db.rs]"]
        EntityDb_Read["EntityDb::storage_engine()<br/>→ StorageEngineReadGuard"]
        UseStore["guard.store()<br/>→ &ChunkStore"]
        UseCache["guard.cache()<br/>→ &QueryCache"]
    end
    
    EntityDb_Read --> UseStore
    EntityDb_Read --> UseCache
```

Sources: [crates/store/re_entity_db/src/entity_db.rs:223-245]()

---

## Garbage Collection

### GC Options and Strategies

Garbage collection can operate in **timestamp-based** (preferred) and **RowId-based** (fallback) modes [crates/store/re_chunk_store/src/gc.rs:169-180]().

Title: GC Strategy Selection
```mermaid
graph TB
    subgraph GCOptions["GarbageCollectionOptions [crates/store/re_chunk_store/src/gc.rs]"]
        Target["target: GarbageCollectionTarget"]
        Budget["time_budget: Duration"]
        ProtectLatest["protect_latest: usize"]
        FurthestFrom["furthest_from: Option&lt;(TimelineName, TimeInt)&gt;"]
    end
    
    subgraph Process["GC Logic"]
        TimestampPass["Pass 1: Distance-based<br/>(using furthest_from)"]
        RowIdPass["Pass 2: Oldest-first<br/>(using RowId)"]
    end
    
    FurthestFrom -->|Some| TimestampPass
    FurthestFrom -->|None| RowIdPass
```

Sources: [crates/store/re_chunk_store/src/gc.rs:72-117](), [crates/store/re_chunk_store/src/gc.rs:163-184]()

### Shallow vs Deep Removal

- **Shallow Removal**: Removes physical data but keeps virtual indices. Used when data can be re-fetched via manifest [crates/store/re_chunk_store/src/gc.rs:112-114]().
- **Deep Removal**: Removes both physical data and virtual indices. This will make it impossible to re-fetch the data on-demand later on [crates/store/re_chunk_store/src/gc.rs:115-117]().

Sources: [crates/store/re_chunk_store/src/gc.rs:112-117]()

---

## Chunk Lifecycle

### Insertion and Splitting

When a chunk is inserted, it may be automatically split if it exceeds thresholds defined in `ChunkStoreConfig` [crates/store/re_chunk_store/src/store.rs:21-28]().

Title: Chunk Ingestion and Splitting
```mermaid
graph TB
    subgraph Ingestion["Ingestion Flow [crates/store/re_chunk_store/src/writes.rs]"]
        Insert["ChunkStore::insert_chunk()"]
        Check["split_chunk_if_needed()"]
    end
    
    subgraph Splitting["Splitting Logic"]
        Eval["Check Rows/Bytes vs Config"]
        Split["Chunk::row_sliced_deep()"]
    end
    
    Insert --> Check
    Check --> Eval
    Eval -->|exceeds| Split
```

Sources: [crates/store/re_chunk_store/src/writes.rs:174-210](), [crates/store/re_chunk_store/src/store.rs:33-111]()

### Compaction

Temporal chunks can be compacted (merged) with neighbors during insertion to reduce metadata overhead, provided the combined size stays within thresholds [crates/store/re_chunk_store/src/store.rs:24-30]().

Title: Compaction Process
```mermaid
graph TB
    subgraph Elect["Election [crates/store/re_chunk_store/src/writes.rs]"]
        Candidate["find_and_elect_compaction_candidate()"]
        Score["Score by shared components/timelines"]
    end
    
    subgraph Merge["Merge Logic"]
        Concat["Chunk::concatenated()"]
        Lineage["Track leaky_compactions"]
    end
    
    Candidate --> Score
    Score --> Merge
```

Sources: [crates/store/re_chunk_store/src/store.rs:20-30](), [crates/store/re_chunk_store/src/writes.rs:525-702]()

---

## Configuration

`ChunkStoreConfig` defines target sizes for both compaction and splitting.

| Field | Default | Description |
|-------|---------|-------------|
| `enable_changelog` | `true` | Emit events for subscribers [crates/store/re_chunk_store/src/store.rs:40]() |
| `chunk_max_bytes` | 12 * 8 * 4096 | Max bytes per chunk [crates/store/re_chunk_store/src/store.rs:149]() |
| `chunk_max_rows` | 4,096 | Max rows for sorted chunks [crates/store/re_chunk_store/src/store.rs:153]() |
| `chunk_max_rows_if_unsorted` | 1,024 | Max rows for unsorted chunks [crates/store/re_chunk_store/src/store.rs:156]() |

Sources: [crates/store/re_chunk_store/src/store.rs:33-157]()

---

# Page: Dataframe Query API

# Dataframe Query API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_chunk_store/src/dataframe.rs](crates/store/re_chunk_store/src/dataframe.rs)
- [crates/store/re_dataframe/Cargo.toml](crates/store/re_dataframe/Cargo.toml)
- [crates/store/re_dataframe/src/engine.rs](crates/store/re_dataframe/src/engine.rs)
- [crates/store/re_dataframe/src/lib.rs](crates/store/re_dataframe/src/lib.rs)
- [crates/store/re_dataframe/src/query.rs](crates/store/re_dataframe/src/query.rs)
- [crates/store/re_datafusion/Cargo.toml](crates/store/re_datafusion/Cargo.toml)
- [crates/store/re_datafusion/src/analytics.rs](crates/store/re_datafusion/src/analytics.rs)
- [crates/store/re_datafusion/src/catalog_provider.rs](crates/store/re_datafusion/src/catalog_provider.rs)
- [crates/store/re_datafusion/src/chunk_fetcher.rs](crates/store/re_datafusion/src/chunk_fetcher.rs)
- [crates/store/re_datafusion/src/dataframe_query_common.rs](crates/store/re_datafusion/src/dataframe_query_common.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider.rs](crates/store/re_datafusion/src/dataframe_query_provider.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs](crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs)
- [crates/store/re_datafusion/src/grpc_streaming_provider.rs](crates/store/re_datafusion/src/grpc_streaming_provider.rs)
- [crates/store/re_datafusion/src/lib.rs](crates/store/re_datafusion/src/lib.rs)
- [crates/store/re_datafusion/src/local_chunk_store_provider.rs](crates/store/re_datafusion/src/local_chunk_store_provider.rs)
- [crates/store/re_datafusion/src/metrics_capture.rs](crates/store/re_datafusion/src/metrics_capture.rs)
- [crates/store/re_datafusion/src/pushdown_expressions.rs](crates/store/re_datafusion/src/pushdown_expressions.rs)
- [crates/store/re_datafusion/src/table_entry_provider.rs](crates/store/re_datafusion/src/table_entry_provider.rs)
- [crates/store/re_redap_client/Cargo.toml](crates/store/re_redap_client/Cargo.toml)
- [crates/store/re_redap_client/src/connection_registry.rs](crates/store/re_redap_client/src/connection_registry.rs)
- [crates/store/re_redap_client/src/grpc.rs](crates/store/re_redap_client/src/grpc.rs)
- [crates/store/re_redap_client/src/lib.rs](crates/store/re_redap_client/src/lib.rs)
- [crates/store/re_redap_tests/src/tests/query_index_values.rs](crates/store/re_redap_tests/src/tests/query_index_values.rs)
- [crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.Transform3D.snap](crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.Transform3D.snap)
- [docs/content/reference/migration/migration-0-15.md](docs/content/reference/migration/migration-0-15.md)
- [docs/content/reference/migration/migration-0-20.md](docs/content/reference/migration/migration-0-20.md)
- [docs/content/reference/migration/migration-0-22.md](docs/content/reference/migration/migration-0-22.md)
- [docs/content/reference/migration/migration-0-23.md](docs/content/reference/migration/migration-0-23.md)
- [examples/rust/dataframe_query/src/main.rs](examples/rust/dataframe_query/src/main.rs)
- [rerun_py/rerun_sdk/rerun/_baseclasses.py](rerun_py/rerun_sdk/rerun/_baseclasses.py)
- [rerun_py/rerun_sdk/rerun/_log.py](rerun_py/rerun_sdk/rerun/_log.py)
- [rerun_py/rerun_sdk/rerun/_send_columns.py](rerun_py/rerun_sdk/rerun/_send_columns.py)
- [rerun_py/rerun_sdk/rerun/components/view_coordinates_ext.py](rerun_py/rerun_sdk/rerun/components/view_coordinates_ext.py)
- [rerun_py/rerun_sdk/rerun/datatypes/rgba32_ext.py](rerun_py/rerun_sdk/rerun/datatypes/rgba32_ext.py)
- [rerun_py/rerun_sdk/rerun/time.py](rerun_py/rerun_sdk/rerun/time.py)
- [rerun_py/src/catalog/dataframe_rendering.rs](rerun_py/src/catalog/dataframe_rendering.rs)
- [rerun_py/src/catalog/datafusion_catalog.rs](rerun_py/src/catalog/datafusion_catalog.rs)
- [rerun_py/src/catalog/dataset_view.rs](rerun_py/src/catalog/dataset_view.rs)
- [rerun_py/src/catalog/errors.rs](rerun_py/src/catalog/errors.rs)
- [rerun_py/src/catalog/table_provider_adapter.rs](rerun_py/src/catalog/table_provider_adapter.rs)
- [rerun_py/tests/api_sandbox/test_current/test_dataframe_api.py](rerun_py/tests/api_sandbox/test_current/test_dataframe_api.py)
- [rerun_py/tests/api_sandbox/test_draft/test_dataframe_api.py](rerun_py/tests/api_sandbox/test_draft/test_dataframe_api.py)
- [rerun_py/tests/api_sandbox/test_draft/test_index_ranges.py](rerun_py/tests/api_sandbox/test_draft/test_index_ranges.py)
- [rerun_py/tests/e2e_redap_tests/__snapshots__/test_dataset_views.ambr](rerun_py/tests/e2e_redap_tests/__snapshots__/test_dataset_views.ambr)
- [rerun_py/tests/e2e_redap_tests/_helpers.py](rerun_py/tests/e2e_redap_tests/_helpers.py)
- [rerun_py/tests/e2e_redap_tests/conftest.py](rerun_py/tests/e2e_redap_tests/conftest.py)
- [rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py](rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py)
- [rerun_py/tests/e2e_redap_tests/test_client.py](rerun_py/tests/e2e_redap_tests/test_client.py)
- [rerun_py/tests/e2e_redap_tests/test_datafusion_tables.py](rerun_py/tests/e2e_redap_tests/test_datafusion_tables.py)
- [rerun_py/tests/e2e_redap_tests/test_datafusion_utils.py](rerun_py/tests/e2e_redap_tests/test_datafusion_utils.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_entry.py](rerun_py/tests/e2e_redap_tests/test_dataset_entry.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_query.py](rerun_py/tests/e2e_redap_tests/test_dataset_query.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_views.py](rerun_py/tests/e2e_redap_tests/test_dataset_views.py)
- [rerun_py/tests/e2e_redap_tests/test_index_ranges.py](rerun_py/tests/e2e_redap_tests/test_index_ranges.py)
- [rerun_py/tests/e2e_redap_tests/test_registration.py](rerun_py/tests/e2e_redap_tests/test_registration.py)
- [rerun_py/tests/e2e_redap_tests/test_table_create.py](rerun_py/tests/e2e_redap_tests/test_table_create.py)
- [rerun_py/tests/e2e_redap_tests/test_table_read.py](rerun_py/tests/e2e_redap_tests/test_table_read.py)
- [rerun_py/tests/e2e_redap_tests/test_table_write.py](rerun_py/tests/e2e_redap_tests/test_table_write.py)
- [rerun_py/tests/integration/test_chunk_store_reader.py](rerun_py/tests/integration/test_chunk_store_reader.py)
- [rerun_py/tests/unit/test_archetype_str.py](rerun_py/tests/unit/test_archetype_str.py)
- [rerun_py/tests/unit/test_rgba32.py](rerun_py/tests/unit/test_rgba32.py)
- [rerun_py/tests/unit/test_server.py](rerun_py/tests/unit/test_server.py)
- [rerun_py/tests/unit/test_time.py](rerun_py/tests/unit/test_time.py)
- [rerun_py/tests/unit/test_time_column.py](rerun_py/tests/unit/test_time_column.py)
- [tests/rust/re_integration_test/tests/redap_catalog_select.rs](tests/rust/re_integration_test/tests/redap_catalog_select.rs)

</details>



This document describes the Dataframe Query API, which provides SQL-like query capabilities over Rerun's time-series data. The API enables users to construct complex queries with filtering, sampling, and sparse-filling semantics, returning results as Arrow RecordBatches.

For information about the underlying storage layer, see [Chunk Storage](#4.1). For details on how queries are cached, see the `QueryCache` implementation in `re_query`.

---

## Purpose and Scope

The Dataframe Query API allows users to:
- Query specific entity paths and components using a declarative syntax.
- Filter data by timeline, time ranges, or specific index values.
- Sample data at arbitrary time points (even if no data exists at those points).
- Fill sparse data using latest-at semantics.
- Iterate through results with efficient pagination.
- Receive results as Apache Arrow RecordBatches for integration with other tools.

This system bridges Rerun's chunk-based storage with high-level analytical workflows, enabling both programmatic data access and integration with dataframe libraries like pandas and polars.

Sources: [crates/store/re_dataframe/src/lib.rs:1-26](), [crates/store/re_dataframe/src/engine.rs:1-49]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User API Layer"
        QE["QueryEngine&lt;E&gt;"]
        QExpr["QueryExpression"]
        VCS["ViewContentsSelector"]
    end
    
    subgraph "Query Execution"
        QH["QueryHandle&lt;E&gt;"]
        QHState["QueryHandleState"]
        ChunkFetch["fetch_view_chunks()"]
        ClearFetch["fetch_clear_chunks()"]
    end
    
    subgraph "Storage Layer"
        Store["ChunkStore"]
        Cache["QueryCache"]
        Chunks["Vec&lt;Chunk&gt;"]
    end
    
    subgraph "Results"
        RB["RecordBatch"]
        Schema["ArrowSchema"]
        ColumnDesc["ChunkColumnDescriptors"]
    end
    
    QE -->|"query()"| QH
    QExpr --> QE
    VCS --> QExpr
    
    QH -->|"lazy init"| QHState
    QHState --> ChunkFetch
    QHState --> ClearFetch
    
    ChunkFetch --> Store
    ChunkFetch --> Cache
    ClearFetch --> Store
    Store --> Chunks
    
    QH -->|"next_row()"| RB
    QH -->|"schema()"| Schema
    Store -->|"schema_for_query()"| ColumnDesc
    ColumnDesc --> Schema
```

**Diagram: Dataframe Query System Overview**

The query system consists of three main layers:
1. **User API**: `QueryEngine` accepts `QueryExpression` objects and returns `QueryHandle`s.
2. **Execution**: `QueryHandle` lazily fetches and processes chunks from storage.
3. **Results**: Arrow RecordBatches with consistent schemas matching the query.

Sources: [crates/store/re_dataframe/src/engine.rs:14-49](), [crates/store/re_dataframe/src/query.rs:54-152]()

---

## Core Components

### QueryEngine

`QueryEngine<E>` is the entry point for executing dataframe queries. It wraps a `StorageEngine` (which combines a `ChunkStore` and `QueryCache`) and provides methods for schema introspection and query execution.

```mermaid
classDiagram
    class QueryEngine {
        +engine: StorageEngine
        +schema() ChunkColumnDescriptors
        +schema_for_query(QueryExpression) ChunkColumnDescriptors
        +query(QueryExpression) QueryHandle
    }
    
    class StorageEngine {
        +store: ChunkStoreHandle
        +cache: QueryCacheHandle
        +with(fn) T
    }
    
    class QueryExpression {
        +view_contents: Option~ViewContentsSelector~
        +filtered_index: Option~TimelineName~
        +filtered_index_range: Option~AbsoluteTimeRange~
        +sparse_fill_strategy: SparseFillStrategy
        +selection: Option~Vec~ColumnSelector~~
    }
    
    QueryEngine --> StorageEngine
    QueryEngine --> QueryExpression
```

**Diagram: QueryEngine and Related Types**

The `QueryEngine` provides:
- `schema()`: Returns the complete schema of all entities and components in the store [crates/store/re_dataframe/src/engine.rs:68-71]().
- `schema_for_query()`: Returns the schema filtered by a specific `QueryExpression` [crates/store/re_dataframe/src/engine.rs:79-82]().
- `query()`: Creates a `QueryHandle` for iterating over results [crates/store/re_dataframe/src/engine.rs:86-88]().

Sources: [crates/store/re_dataframe/src/engine.rs:14-49](), [crates/store/re_chunk_store/src/dataframe.rs:134-246]()

---

### QueryExpression Structure

A `QueryExpression` declaratively specifies what data to query and how to process it:

| Field | Type | Purpose |
|-------|------|---------|
| `view_contents` | `Option<ViewContentsSelector>` | Which entities/components to include (None = everything) [crates/store/re_chunk_store/src/dataframe.rs:148](). |
| `include_semantically_empty_columns` | `bool` | Whether to include columns with only null/empty values [crates/store/re_chunk_store/src/dataframe.rs:156](). |
| `include_tombstone_columns` | `bool` | Whether to include Clear-related components [crates/store/re_chunk_store/src/dataframe.rs:162](). |
| `include_static_columns` | `StaticColumnSelection` | Both, StaticOnly, or NonStaticOnly [crates/store/re_chunk_store/src/dataframe.rs:167](). |
| `filtered_index` | `Option<Index>` | Which timeline to filter on (None = static data only) [crates/store/re_chunk_store/src/dataframe.rs:179](). |
| `filtered_index_range` | `Option<IndexRange>` | Time range filter [crates/store/re_chunk_store/src/dataframe.rs:182](). |
| `filtered_index_values` | `Option<BTreeSet<IndexValue>>` | Specific time values to filter [crates/store/re_chunk_store/src/dataframe.rs:185](). |
| `using_index_values` | `Option<BTreeSet<IndexValue>>` | Sample at these specific times (overrides filters) [crates/store/re_chunk_store/src/dataframe.rs:197](). |
| `filtered_is_not_null` | `Option<ComponentColumnSelector>` | Only rows where this component is non-null [crates/store/re_chunk_store/src/dataframe.rs:214](). |
| `sparse_fill_strategy` | `SparseFillStrategy` | How to fill null values (None or LatestAtGlobal) [crates/store/re_chunk_store/src/dataframe.rs:217](). |
| `selection` | `Option<Vec<ColumnSelector>>` | Which columns to return (None = all) [crates/store/re_chunk_store/src/dataframe.rs:220](). |

**Query Semantics:**
- **View contents**: Defines the columns available for querying.
- **Filters**: Remove rows that don't match criteria (cannot add rows).
- **Samplers** (`using_index_values`): Sample at specific times, potentially creating new rows.
- **Selection**: Chooses which columns to return (can reference columns not in view).

Sources: [crates/store/re_chunk_store/src/dataframe.rs:134-246](), [crates/store/re_dataframe/src/query.rs:54-69]()

---

### ViewContentsSelector

```mermaid
graph LR
    VCS["ViewContentsSelector"]
    VCS --> EP1["EntityPath: /world/points"]
    VCS --> EP2["EntityPath: /camera"]
    
    EP1 --> C1["Some({Position3D, Radius})"]
    EP2 --> C2["None (all components)"]
    
    style VCS fill:#f9f9f9
    style EP1 fill:#e8f4f8
    style EP2 fill:#e8f4f8
```

**Diagram: ViewContentsSelector Structure**

`ViewContentsSelector` is a `BTreeMap<EntityPath, Option<BTreeSet<ComponentIdentifier>>>` [crates/store/re_chunk_store/src/dataframe.rs:52]():
- Map keys are entity paths to include.
- Map values are either:
  - `None`: Include all components for this entity.
  - `Some(set)`: Include only these specific components.

An empty `ViewContentsSelector` (or `None` in `QueryExpression`) means query all entities and components.

Sources: [crates/store/re_chunk_store/src/dataframe.rs:46-85]()

---

## Query Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant QE as QueryEngine
    participant QH as QueryHandle
    participant Init as init_()
    participant Store as ChunkStore
    participant Cache as QueryCache
    
    User->>QE: query(QueryExpression)
    QE->>QH: new(engine, query)
    Note over QH: State not initialized yet
    
    User->>QH: next_row() or into_iter()
    QH->>Init: Lazy initialization
    
    Init->>Store: schema_for_query()
    Store-->>Init: ChunkColumnDescriptors
    
    Init->>Init: compute_user_selection()
    Init->>Init: Build Arrow schema
    
    Init->>Cache: range() for each component
    Cache->>Store: range_relevant_chunks()
    Store-->>Cache: Vec<Chunk>
    Cache-->>Init: Cached chunks
    
    Init->>Store: fetch_clear_chunks()
    Store-->>Init: Clear chunks
    
    Init->>Init: Merge chunks, build indexes
    Init-->>QH: QueryHandleState initialized
    
    QH->>QH: Iterate over unique_index_values
    QH-->>User: RecordBatch
```

**Diagram: Query Execution Sequence**

The execution follows these steps:

1. **Handle Creation**: `QueryEngine::query()` creates a `QueryHandle` (cheap, no actual querying yet) [crates/store/re_dataframe/src/engine.rs:86-88]().
2. **Lazy Initialization**: On first access, `QueryHandle::init()` executes [crates/store/re_dataframe/src/query.rs:160-163]():
   - Computes the view schema based on `QueryExpression` [crates/store/re_dataframe/src/query.rs:176-177]().
   - Fetches all relevant chunks from the store via the cache [crates/store/re_dataframe/src/query.rs:457-558]().
   - Fetches Clear chunks (tombstones) and converts them to empty arrays [crates/store/re_dataframe/src/query.rs:224-284]().
   - Builds the list of unique index values for iteration [crates/store/re_dataframe/src/query.rs:287-327]().
   - Queries static data that will override temporal results [crates/store/re_dataframe/src/query.rs:329-349]().
3. **Iteration**: `next_row()` or `into_iter()` walks through `unique_index_values`, assembling RecordBatches [crates/store/re_dataframe/src/query.rs:665-761]().

Sources: [crates/store/re_dataframe/src/query.rs:154-365](), [crates/store/re_dataframe/src/query.rs:457-558]()

---

## QueryHandle State

The `QueryHandleState` struct (lazily initialized) contains:

| Field | Purpose |
|-------|---------|
| `view_contents` | Full schema of columns in the view [crates/store/re_dataframe/src/query.rs:77](). |
| `selected_contents` | Schema of columns to return, with indices into `view_contents` [crates/store/re_dataframe/src/query.rs:89](). |
| `selected_static_values` | Static data for each selected column (queried once) [crates/store/re_dataframe/src/query.rs:96](). |
| `filtered_index` | The timeline being queried (or default if static-only) [crates/store/re_dataframe/src/query.rs:102](). |
| `arrow_schema` | Arrow schema for all returned RecordBatches [crates/store/re_dataframe/src/query.rs:107](). |
| `view_chunks` | All chunks for each column, with atomic cursors for iteration [crates/store/re_dataframe/src/query.rs:125](). |
| `cur_row` | Current row index (for pagination) [crates/store/re_dataframe/src/query.rs:135](). |
| `unique_index_values` | All unique time values that will be returned [crates/store/re_dataframe/src/query.rs:142](). |

The `view_chunks` field is particularly important: it's a `Vec<Vec<(AtomicU64, Chunk)>>` where:
- Outer vec corresponds to columns in `view_contents`.
- Inner vec contains chunks for that column, each with an atomic cursor.
- Chunks are sorted by time range and deduplicated for efficient latest-at queries.

Sources: [crates/store/re_dataframe/src/query.rs:71-142](), [crates/store/re_dataframe/src/query.rs:287-349]()

---

## Chunk Fetching and Processing

```mermaid
graph TB
    subgraph "Fetch Phase"
        RQ["RangeQuery"]
        Store["ChunkStore"]
        Cache["QueryCache"]
        
        RQ --> Cache
        Cache -->|"if cached"| Cached["Return cached chunks"]
        Cache -->|"if missing"| Store
        Store --> QueryOp["range_relevant_chunks()"]
        QueryOp --> Chunks["Vec&lt;Chunk&gt;"]
    end
    
    subgraph "Processing Phase"
        Chunks --> Densify["densify()"]
        Densify --> VSlice["component_slice()"]
        VSlice --> Dedup["deduped_latest_on_index()"]
        Dedup --> Sorted["Sorted by time range"]
    end
    
    subgraph "Clear Handling"
        ClearChunks["Clear archetype chunks"]
        ClearChunks --> Convert["Convert to empty arrays"]
        Convert --> Merge["Merge with view_chunks"]
    end
    
    Sorted --> Output["view_chunks: Vec&lt;Vec&lt;(cursor, Chunk)&gt;&gt;"]
    Merge --> Output
```

**Diagram: Chunk Processing Pipeline**

For each component column in the view:

1. **Fetch**: Query chunks using `QueryCache::range()`, which:
   - Returns cached results if available.
   - Falls back to `ChunkStore::range_relevant_chunks()` for cache misses [crates/store/re_dataframe/src/query.rs:457-558]().
   
2. **Process**: Each chunk is:
   - **Densified**: Ensures the index timeline appears in every row.
   - **Vertically sliced**: Keeps only the target component column.
   - **Deduplicated**: Removes duplicate rows at the same index using latest-at semantics [crates/store/re_dataframe/src/query.rs:638-644]().
   - **Sorted**: Ordered by time range min for efficient iteration.

3. **Clear handling**: Separate pass fetches `Clear` archetype chunks, converts them to empty arrays of the correct type, and merges them into `view_chunks` [crates/store/re_dataframe/src/query.rs:224-284]().

Sources: [crates/store/re_dataframe/src/query.rs:457-558](), [crates/store/re_dataframe/src/query.rs:560-663]()

---

## Sparse Filling

When `sparse_fill_strategy` is set to `LatestAtGlobal`, the query engine fills null values using global latest-at semantics:

```mermaid
graph LR
    subgraph "Without Sparse Fill"
        T1["t=0: [A, null]"]
        T2["t=1: [null, B]"]
        T3["t=2: [C, null]"]
    end
    
    subgraph "With LatestAtGlobal"
        T4["t=0: [A, null]"]
        T5["t=1: [A, B]"]
        T6["t=2: [C, B]"]
    end
    
    T1 -.->|"apply latest-at"| T4
    T2 -.->|"apply latest-at"| T5
    T3 -.->|"apply latest-at"| T6
```

**Diagram: Sparse Filling Example**

For each null cell in the result:
1. Perform a latest-at query on the *entire dataset* (not just the view) [crates/store/re_dataframe/src/query.rs:763-886]().
2. Use the result to fill the null value.
3. This can introduce data from outside the queried time range.

The implementation uses `latest_at_relevant_chunks()` with a query time set to the current row's index value [crates/store/re_dataframe/src/query.rs:806-810]().

Sources: [crates/store/re_dataframe/src/query.rs:763-886](), [crates/store/re_chunk_store/src/dataframe.rs:21-44]()

---

## Result Iteration

The `QueryHandle` implements iterator patterns for accessing results:

```rust
// Pattern 1: next_row() 
while let Some(batch) = query_handle.next_row()? {
    // Process batch
}

// Pattern 2: into_iter()
for batch in query_handle.into_iter() {
    // Process batch
}
```

Each iteration:
1. Gets the next index value from `unique_index_values[cur_row]` [crates/store/re_dataframe/src/query.rs:681-683]().
2. Advances cursors in each chunk to find data at that index [crates/store/re_dataframe/src/query.rs:693-718]().
3. Assembles a RecordBatch with one row per unique index value [crates/store/re_dataframe/src/query.rs:720-745]().
4. Applies sparse filling if configured [crates/store/re_dataframe/src/query.rs:747-750]().
5. Increments `cur_row`.

The batch size is controlled by the caller - each `next_row()` call returns a single-row batch, or multiple calls can be batched together via `get_record_batch_for_rows()` [crates/store/re_dataframe/src/query.rs:888-900]().

**Pagination**: The `get_record_batch_for_rows()` method enables efficient random access pagination by:
- Taking a row index range as input.
- Using `unique_index_values` for O(1) lookup of the corresponding time values [crates/store/re_dataframe/src/query.rs:913-915]().
- Only processing chunks that overlap the requested range.

Sources: [crates/store/re_dataframe/src/query.rs:665-761](), [crates/store/re_dataframe/src/query.rs:888-1051]()

---

## Schema Resolution

```mermaid
graph TB
    Store["ChunkStore"]
    Query["QueryExpression"]
    
    Store -->|"schema()"| Full["Full Schema:<br/>All entities, components, timelines"]
    Store -->|"schema_for_query(query)"| Filtered["Filtered Schema"]
    
    Query --> VCFilter["view_contents filter"]
    Query --> SemanticFilter["include_semantically_empty filter"]
    Query --> TombstoneFilter["include_tombstone filter"]
    Query --> StaticFilter["include_static filter"]
    
    Full --> VCFilter
    VCFilter --> SemanticFilter
    SemanticFilter --> TombstoneFilter
    TombstoneFilter --> StaticFilter
    StaticFilter --> Filtered
    
    Filtered --> Selection["apply selection"]
    Query -->|"selection field"| Selection
    Selection --> Result["Selected Schema:<br/>Columns to return"]
```

**Diagram: Schema Resolution Process**

The schema is built in stages:

1. **Full schema** (`ChunkStore::schema()`): Returns `ChunkColumnDescriptors` with:
   - `RowIdColumnDescriptor`: Always present.
   - `Vec<IndexColumnDescriptor>`: One per timeline in the store.
   - `Vec<ComponentColumnDescriptor>`: One per (entity, component) pair.
   
2. **Filtered schema** (`schema_for_query()`): Applies filters from `QueryExpression` [crates/store/re_chunk_store/src/dataframe.rs:452-511]():
   - View contents: Only entities/components in the selector.
   - Semantically empty: Removes columns with only nulls/empties.
   - Tombstone: Removes Clear-related components.
   - Static: Filters based on static vs temporal data.
   
3. **Selected schema**: If `QueryExpression::selection` is provided [crates/store/re_dataframe/src/query.rs:367-456]():
   - Reorders columns to match the selection.
   - Can include columns not in the view (will be null arrays).
   - Indices into the filtered schema for efficient lookup.

Sources: [crates/store/re_chunk_store/src/dataframe.rs:310-379](), [crates/store/re_chunk_store/src/dataframe.rs:452-511](), [crates/store/re_dataframe/src/query.rs:367-456]()

---

## Component Column Descriptors

Each column in the schema is described by a descriptor type:

| Descriptor Type | Contains | Example |
|----------------|----------|---------|
| `RowIdColumnDescriptor` | `is_sorted: bool` | Row IDs (always present) [crates/store/re_sorbet/src/selectors.rs:18](). |
| `IndexColumnDescriptor` | `timeline: Timeline`<br/>`is_sorted: bool` | Time columns (frame_nr, log_time, etc.) [crates/store/re_sorbet/src/selectors.rs:25](). |
| `ComponentColumnDescriptor` | `entity_path: EntityPath`<br/>`component: ComponentIdentifier`<br/>`component_type: Option<ComponentType>`<br/>`store_datatype: ArrowDatatype`<br/>`is_static: bool`<br/>`is_tombstone: bool`<br/>`is_semantically_empty: bool` | Component data columns [crates/store/re_sorbet/src/selectors.rs:38](). |

The `ComponentColumnDescriptor` contains rich metadata:
- **Semantic info**: Entity path, component name, archetype (if known).
- **Type info**: Component type (from code generation) and Arrow datatype.
- **Optimization hints**: Whether the column is static, empty, or a tombstone.

This metadata enables:
- Query optimization (skip empty columns).
- Type validation and conversion.
- Clear/tombstone handling.
- Static data overrides.

Sources: [crates/store/re_chunk_store/src/dataframe.rs:310-379](), [crates/store/re_chunk_store/src/dataframe.rs:401-450]()

---

## Datafusion and REDAP Integration

For complex SQL-like analytics and remote data access, Rerun integrates with Apache Datafusion and the Rerun Data Protocol (REDAP).

### Datafusion Table Provider

`re_datafusion` allows running standard SQL queries over Rerun data by implementing Datafusion's `TableProvider` [crates/store/re_datafusion/src/dataframe_query_common.rs:90-119]().

```mermaid
graph TB
    SQL["SQL Query"]
    DF["Datafusion Session"]
    TP["DataframeQueryTableProvider"]
    SSE["SegmentStreamExec"]
    API["DataframeClientAPI"]
    
    SQL --> DF
    DF --> TP
    TP --> SSE
    SSE --> API
    API -->|"query_dataset()"| REDAP["REDAP Server"]
    API -->|"fetch_chunks()"| REDAP
```

**Diagram: Datafusion Query Pipeline**

- **DataframeQueryTableProvider**: Connects Datafusion's logical planning to Rerun's schema and data fetching [crates/store/re_datafusion/src/dataframe_query_common.rs:90-119]().
- **SegmentStreamExec**: A physical execution plan that manages the IO pipeline for fetching chunks across network partitions [crates/store/re_datafusion/src/dataframe_query_provider.rs:70-134]().
- **DataframeClientAPI**: An async trait that abstracts the gRPC/REDAP calls for `query_dataset` and `fetch_chunks` [crates/store/re_datafusion/src/dataframe_query_common.rs:146-163]().

### Remote Query Execution (REDAP)

The `re_redap_client` provides the gRPC implementation for querying remote Rerun Cloud datasets.

- **ConnectionRegistry**: Manages credentials and cached `RedapClient` instances for multiple origins [crates/store/re_redap_client/src/connection_registry.rs:32-55]().
- **Streaming IO**: Uses `FetchChunksRequest` to pull data in parallel batches (controlled by `CPU_THREAD_IO_CHANNEL_SIZE`) [crates/store/re_datafusion/src/dataframe_query_provider.rs:51-54]().
- **Trace Propagation**: Attaches trace headers to requests to maintain visibility across the execution pipeline [crates/store/re_datafusion/src/dataframe_query_provider.rs:60-67]().

Sources: [crates/store/re_datafusion/src/dataframe_query_provider.rs:1-150](), [crates/store/re_datafusion/src/dataframe_query_common.rs:1-172](), [crates/store/re_redap_client/src/grpc.rs:1-185]()

---

## Python Dataframe Bindings and send_columns

Rerun's Python SDK provides high-level bindings for the dataframe query system and bulk ingestion.

### send_columns API

The `send_columns` API allows for efficient bulk ingestion of columnar data directly into Rerun [rerun_py/rerun_sdk/rerun/_send_columns.py:1-50]().

```mermaid
graph LR
    subgraph "Python SDK"
        SC["send_columns()"]
        CC["ComponentColumn"]
        TC["TimeColumn"]
    end
    
    subgraph "Internal"
        PB["python_bridge"]
        RS["RecordingStream"]
    end
    
    SC --> CC
    SC --> TC
    CC --> PB
    TC --> PB
    PB --> RS
```

**Diagram: send_columns Ingestion Pipeline**

- **ComponentColumn**: Represents a column of component data, partitioned into sub-batches [rerun_py/rerun_sdk/rerun/_baseclasses.py:43-64]().
- **TimeColumn**: Represents a column of index values for a specific timeline.

### LazyChunkStream

The `LazyChunkStream` class (experimental) allows users to build composable pipelines for processing data chunks.

- **filter/drop**: Keep or discard portions of chunks based on entity paths, timelines, or components.
- **map/flat_map**: Apply Python functions to transform chunks.
- **collect**: Terminal operation to execute the pipeline and return results.

Sources: [rerun_py/rerun_sdk/rerun/_send_columns.py:1-50](), [rerun_py/rerun_sdk/rerun/_baseclasses.py:19-66](), [rerun_py/rerun_sdk/rerun/_log.py:20-137]()

---

# Page: Catalog System

# Catalog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_datafusion/Cargo.toml](crates/store/re_datafusion/Cargo.toml)
- [crates/store/re_datafusion/src/analytics.rs](crates/store/re_datafusion/src/analytics.rs)
- [crates/store/re_datafusion/src/catalog_provider.rs](crates/store/re_datafusion/src/catalog_provider.rs)
- [crates/store/re_datafusion/src/chunk_fetcher.rs](crates/store/re_datafusion/src/chunk_fetcher.rs)
- [crates/store/re_datafusion/src/dataframe_query_common.rs](crates/store/re_datafusion/src/dataframe_query_common.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider.rs](crates/store/re_datafusion/src/dataframe_query_provider.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs](crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs)
- [crates/store/re_datafusion/src/grpc_streaming_provider.rs](crates/store/re_datafusion/src/grpc_streaming_provider.rs)
- [crates/store/re_datafusion/src/lib.rs](crates/store/re_datafusion/src/lib.rs)
- [crates/store/re_datafusion/src/metrics_capture.rs](crates/store/re_datafusion/src/metrics_capture.rs)
- [crates/store/re_datafusion/src/pushdown_expressions.rs](crates/store/re_datafusion/src/pushdown_expressions.rs)
- [crates/store/re_datafusion/src/table_entry_provider.rs](crates/store/re_datafusion/src/table_entry_provider.rs)
- [crates/store/re_log_types/src/path/data_path.rs](crates/store/re_log_types/src/path/data_path.rs)
- [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto](crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto)
- [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs](crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs)
- [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.rs](crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.rs)
- [crates/store/re_redap_client/Cargo.toml](crates/store/re_redap_client/Cargo.toml)
- [crates/store/re_redap_client/src/connection_client.rs](crates/store/re_redap_client/src/connection_client.rs)
- [crates/store/re_redap_client/src/connection_registry.rs](crates/store/re_redap_client/src/connection_registry.rs)
- [crates/store/re_redap_client/src/grpc.rs](crates/store/re_redap_client/src/grpc.rs)
- [crates/store/re_redap_client/src/lib.rs](crates/store/re_redap_client/src/lib.rs)
- [crates/store/re_redap_tests/README.md](crates/store/re_redap_tests/README.md)
- [crates/store/re_redap_tests/src/tests/common.rs](crates/store/re_redap_tests/src/tests/common.rs)
- [crates/store/re_redap_tests/src/tests/mod.rs](crates/store/re_redap_tests/src/tests/mod.rs)
- [crates/store/re_redap_tests/src/tests/query_dataset.rs](crates/store/re_redap_tests/src/tests/query_dataset.rs)
- [crates/store/re_redap_tests/src/tests/query_index_values.rs](crates/store/re_redap_tests/src/tests/query_index_values.rs)
- [crates/store/re_redap_tests/src/tests/register_asset_layer.rs](crates/store/re_redap_tests/src/tests/register_asset_layer.rs)
- [crates/store/re_redap_tests/src/tests/register_segment.rs](crates/store/re_redap_tests/src/tests/register_segment.rs)
- [crates/store/re_server/Cargo.toml](crates/store/re_server/Cargo.toml)
- [crates/store/re_server/src/entrypoint.rs](crates/store/re_server/src/entrypoint.rs)
- [crates/store/re_server/src/lib.rs](crates/store/re_server/src/lib.rs)
- [crates/store/re_server/src/rerun_cloud/register_with_dataset.rs](crates/store/re_server/src/rerun_cloud/register_with_dataset.rs)
- [crates/store/re_server/src/server.rs](crates/store/re_server/src/server.rs)
- [crates/store/re_server/src/store/dataset.rs](crates/store/re_server/src/store/dataset.rs)
- [crates/store/re_server/src/store/error.rs](crates/store/re_server/src/store/error.rs)
- [crates/store/re_server/src/store/in_memory_store.rs](crates/store/re_server/src/store/in_memory_store.rs)
- [crates/store/re_server/src/store/mod.rs](crates/store/re_server/src/store/mod.rs)
- [crates/store/re_server/src/store/segment.rs](crates/store/re_server/src/store/segment.rs)
- [crates/store/re_server/tests/memory_url.rs](crates/store/re_server/tests/memory_url.rs)
- [crates/store/re_server/tests/redap_tests.rs](crates/store/re_server/tests/redap_tests.rs)
- [crates/store/re_uri/Cargo.toml](crates/store/re_uri/Cargo.toml)
- [crates/store/re_uri/src/endpoints/dataset.rs](crates/store/re_uri/src/endpoints/dataset.rs)
- [crates/store/re_uri/src/fragment.rs](crates/store/re_uri/src/fragment.rs)
- [crates/store/re_uri/src/origin.rs](crates/store/re_uri/src/origin.rs)
- [crates/store/re_uri/src/redap_uri.rs](crates/store/re_uri/src/redap_uri.rs)
- [crates/store/re_uri/src/scheme.rs](crates/store/re_uri/src/scheme.rs)
- [crates/store/re_uri/src/time_selection.rs](crates/store/re_uri/src/time_selection.rs)
- [crates/viewer/re_viewer/src/event.rs](crates/viewer/re_viewer/src/event.rs)
- [crates/viewer/re_viewer/src/open_url_description.rs](crates/viewer/re_viewer/src/open_url_description.rs)
- [docs/content/reference/migration/migration-0-28.md](docs/content/reference/migration/migration-0-28.md)
- [rerun_py/rerun_sdk/rerun/catalog/__init__.py](rerun_py/rerun_sdk/rerun/catalog/__init__.py)
- [rerun_py/rerun_sdk/rerun/catalog/_catalog_client.py](rerun_py/rerun_sdk/rerun/catalog/_catalog_client.py)
- [rerun_py/rerun_sdk/rerun/catalog/_entry.py](rerun_py/rerun_sdk/rerun/catalog/_entry.py)
- [rerun_py/rerun_sdk/rerun/server.py](rerun_py/rerun_sdk/rerun/server.py)
- [rerun_py/src/catalog/catalog_client.rs](rerun_py/src/catalog/catalog_client.rs)
- [rerun_py/src/catalog/connection_handle.rs](rerun_py/src/catalog/connection_handle.rs)
- [rerun_py/src/catalog/dataframe_rendering.rs](rerun_py/src/catalog/dataframe_rendering.rs)
- [rerun_py/src/catalog/datafusion_catalog.rs](rerun_py/src/catalog/datafusion_catalog.rs)
- [rerun_py/src/catalog/dataset_entry.rs](rerun_py/src/catalog/dataset_entry.rs)
- [rerun_py/src/catalog/dataset_view.rs](rerun_py/src/catalog/dataset_view.rs)
- [rerun_py/src/catalog/entry.rs](rerun_py/src/catalog/entry.rs)
- [rerun_py/src/catalog/errors.rs](rerun_py/src/catalog/errors.rs)
- [rerun_py/src/catalog/mod.rs](rerun_py/src/catalog/mod.rs)
- [rerun_py/src/catalog/table_entry.rs](rerun_py/src/catalog/table_entry.rs)
- [rerun_py/src/server.rs](rerun_py/src/server.rs)
- [rerun_py/tests/api_sandbox/rerun_draft/catalog.py](rerun_py/tests/api_sandbox/rerun_draft/catalog.py)
- [rerun_py/tests/api_sandbox/rerun_draft/server.py](rerun_py/tests/api_sandbox/rerun_draft/server.py)
- [rerun_py/tests/api_sandbox/test_current/test_dataframe_api.py](rerun_py/tests/api_sandbox/test_current/test_dataframe_api.py)
- [rerun_py/tests/api_sandbox/test_current/test_dataset_basics.py](rerun_py/tests/api_sandbox/test_current/test_dataset_basics.py)
- [rerun_py/tests/api_sandbox/test_current/test_polars_interop.py](rerun_py/tests/api_sandbox/test_current/test_polars_interop.py)
- [rerun_py/tests/api_sandbox/test_current/test_table_api.py](rerun_py/tests/api_sandbox/test_current/test_table_api.py)
- [rerun_py/tests/api_sandbox/test_current/test_table_basics.py](rerun_py/tests/api_sandbox/test_current/test_table_basics.py)
- [rerun_py/tests/api_sandbox/test_draft/test_catalog_basics.py](rerun_py/tests/api_sandbox/test_draft/test_catalog_basics.py)
- [rerun_py/tests/api_sandbox/test_draft/test_dataframe_api.py](rerun_py/tests/api_sandbox/test_draft/test_dataframe_api.py)
- [rerun_py/tests/api_sandbox/test_draft/test_dataset_basics.py](rerun_py/tests/api_sandbox/test_draft/test_dataset_basics.py)
- [rerun_py/tests/api_sandbox/test_draft/test_dataset_views.py](rerun_py/tests/api_sandbox/test_draft/test_dataset_views.py)
- [rerun_py/tests/api_sandbox/test_draft/test_index_ranges.py](rerun_py/tests/api_sandbox/test_draft/test_index_ranges.py)
- [rerun_py/tests/api_sandbox/test_draft/test_polars_interop.py](rerun_py/tests/api_sandbox/test_draft/test_polars_interop.py)
- [rerun_py/tests/api_sandbox/test_draft/test_table_api.py](rerun_py/tests/api_sandbox/test_draft/test_table_api.py)
- [rerun_py/tests/api_sandbox/test_draft/test_table_basics.py](rerun_py/tests/api_sandbox/test_draft/test_table_basics.py)
- [rerun_py/tests/api_sandbox/test_draft/utils.py](rerun_py/tests/api_sandbox/test_draft/utils.py)
- [rerun_py/tests/e2e_redap_tests/__snapshots__/test_dataset_views.ambr](rerun_py/tests/e2e_redap_tests/__snapshots__/test_dataset_views.ambr)
- [rerun_py/tests/e2e_redap_tests/_helpers.py](rerun_py/tests/e2e_redap_tests/_helpers.py)
- [rerun_py/tests/e2e_redap_tests/conftest.py](rerun_py/tests/e2e_redap_tests/conftest.py)
- [rerun_py/tests/e2e_redap_tests/test_blueprint_dataset.py](rerun_py/tests/e2e_redap_tests/test_blueprint_dataset.py)
- [rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py](rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py)
- [rerun_py/tests/e2e_redap_tests/test_client.py](rerun_py/tests/e2e_redap_tests/test_client.py)
- [rerun_py/tests/e2e_redap_tests/test_datafusion_tables.py](rerun_py/tests/e2e_redap_tests/test_datafusion_tables.py)
- [rerun_py/tests/e2e_redap_tests/test_datafusion_utils.py](rerun_py/tests/e2e_redap_tests/test_datafusion_utils.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_entry.py](rerun_py/tests/e2e_redap_tests/test_dataset_entry.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_query.py](rerun_py/tests/e2e_redap_tests/test_dataset_query.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_views.py](rerun_py/tests/e2e_redap_tests/test_dataset_views.py)
- [rerun_py/tests/e2e_redap_tests/test_index_ranges.py](rerun_py/tests/e2e_redap_tests/test_index_ranges.py)
- [rerun_py/tests/e2e_redap_tests/test_registration.py](rerun_py/tests/e2e_redap_tests/test_registration.py)
- [rerun_py/tests/e2e_redap_tests/test_table_create.py](rerun_py/tests/e2e_redap_tests/test_table_create.py)
- [rerun_py/tests/e2e_redap_tests/test_table_read.py](rerun_py/tests/e2e_redap_tests/test_table_read.py)
- [rerun_py/tests/e2e_redap_tests/test_table_write.py](rerun_py/tests/e2e_redap_tests/test_table_write.py)
- [rerun_py/tests/unit/test_server.py](rerun_py/tests/unit/test_server.py)
- [tests/rust/re_integration_test/tests/redap_catalog_select.rs](tests/rust/re_integration_test/tests/redap_catalog_select.rs)

</details>



## Purpose and Scope

The REDAP (Rerun Data Protocol) Catalog System provides a gRPC-based service for managing and querying Rerun recordings and arbitrary tables in a remote catalog. It enables users to organize recordings into datasets with multiple segments and layers, register external data sources, and execute queries using DataFusion SQL or Rerun-native query expressions.

This document covers the catalog's data model, protocol definition, client-server architecture, and Python API. It describes the interaction between `re_server`, `re_redap_client`, `re_datafusion`, and the Python bindings.

**Sources:** [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:1-23](), [crates/store/re_redap_client/src/connection_client.rs:74-92](), [rerun_py/src/catalog/catalog_client.rs:40-53]()

## Architecture Overview

The REDAP catalog follows a client-server architecture where clients interact with a remote catalog service via gRPC. The catalog maintains metadata about datasets (collections of Rerun recordings) and tables (arbitrary Arrow-based data).

**Catalog System Architecture**

```mermaid
graph TB
    subgraph "Client Layer (Python/Rust)"
        PyCatalog["PyCatalogClientInternal<br/>(rerun_py)"]
        ConnHandle["ConnectionHandle<br/>(rerun_py)"]
        ConnRegistry["ConnectionRegistryHandle<br/>(re_redap_client)"]
        ConnClient["ConnectionClient<br/>(re_redap_client)"]
    end
    
    subgraph "Protocol Layer"
        gRPC["RerunCloudServiceClient<br/>(tonic)"]
        Protos["re_protos<br/>(v1alpha1)"]
    end
    
    subgraph "Server Layer (re_server)"
        CloudHandler["RerunCloudService<br/>(re_server)"]
        DatasetStore["Dataset<br/>(re_server/store)"]
    end
    
    subgraph "Storage Layer"
        Dataset["DatasetInner"]
        Segment["Segment"]
        Layer["Layer"]
        Source["Source"]
    end
    
    PyCatalog --> ConnHandle
    ConnHandle --> ConnRegistry
    ConnRegistry --> ConnClient
    ConnClient --> gRPC
    gRPC --> Protos
    Protos --> CloudHandler
    CloudHandler --> DatasetStore
    DatasetStore --> Dataset
    Dataset --> Segment
    Segment --> Layer
    Layer --> Source
```

**Sources:** [rerun_py/src/catalog/catalog_client.rs:46-55](), [rerun_py/src/catalog/connection_handle.rs:32-43](), [crates/store/re_redap_client/src/connection_client.rs:124-128](), [crates/store/re_server/src/store/dataset.rs:27-43](), [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:23-30]()

## Core Entities

The catalog organizes data into a hierarchical structure of entries, each identified by an `EntryId` (a unique Tuid).

### Entry

All catalog items are **entries** with common metadata. Entries have types (kinds) defined by `EntryKind`.

| Entry Kind | Description |
|------------|-------------|
| `DATASET` | A collection of Rerun recording segments [crates/store/re_server/src/store/dataset.rs:100]() |
| `BLUEPRINT_DATASET` | A special dataset containing blueprint data [crates/store/re_server/src/store/dataset.rs:101]() |
| `TABLE` | An arbitrary Arrow table (e.g., Lance) [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs:21-25]() |

**Sources:** [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:45-64](), [rerun_py/src/catalog/dataset_entry.rs:30-35](), [crates/store/re_server/src/store/dataset.rs:98-103]()

### Dataset

A `Dataset` is a collection of **segments**, where each segment typically corresponds to a single Rerun recording. 

```mermaid
graph TB
    Dataset["Dataset<br/>id: EntryId<br/>name: EntryName"]
    Segment1["Segment<br/>id: SegmentId"]
    Segment2["Segment<br/>id: SegmentId"]
    Layer1["Layer: 'base'<br/>Source"]
    Layer2["Layer: 'overlay'<br/>Source"]
    AssetLayer["AssetLayer<br/>Shared Source"]
    
    Dataset --> Segment1
    Dataset --> Segment2
    Dataset --> AssetLayer
    Segment1 --> Layer1
    Segment1 --> Layer2
    Segment1 -.-> AssetLayer
```

Each dataset maintains `DatasetDetails` including:
- `blueprint_dataset`: Reference to associated blueprint dataset [rerun_py/src/catalog/dataset_entry.rs:105-112]().
- `default_blueprint_segment`: Default blueprint segment ID [rerun_py/src/catalog/dataset_entry.rs:118-124]().

**Sources:** [rerun_py/src/catalog/dataset_entry.rs:30-45](), [crates/store/re_server/src/store/dataset.rs:44-74](), [crates/store/re_server/src/store/dataset.rs:171-189]()

### Table

A `Table` represents arbitrary tabular data. Tables can be registered with a storage URL and are queryable via DataFusion.

**Sources:** [rerun_py/src/catalog/connection_handle.rs:191-204](), [crates/store/re_redap_client/src/connection_client.rs:13-17]()

## Protocol Definition

The REDAP protocol is defined in `cloud.proto` as the `RerunCloudService` gRPC service.

### Catalog Operations

| RPC Method | Purpose |
|------------|---------|
| `FindEntries` | Search entries by `EntryFilter` [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:45]() |
| `CreateDatasetEntry` | Create a new dataset [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:51]() |
| `ReadDatasetEntry` | Fetch metadata about a specific dataset [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:58]() |
| `CreateTableEntry` | Create a new table entry [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:53]() |
| `DeleteEntry` | Remove an entry from the catalog [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:47]() |

### Data Management

| RPC Method | Purpose |
|------------|---------|
| `RegisterWithDataset` | Register new segments/layers [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:73]() |
| `WriteChunks` | Stream chunks to segments [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:91]() |
| `GetDatasetSchema` | Returns union schema of all segments [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:133]() |
| `ScanSegmentTable` | Inspect contents of the segment metadata table [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:110]() |

### Query Operations

| RPC Method | Purpose |
|------------|---------|
| `QueryDataset` | Perform Rerun-native queries (latest-at, range, dataframe) [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:172]() |
| `FetchChunks` | Fetch actual chunk data by keys [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:178]() |

**Sources:** [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:23-189](), [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.rs:1-43]()

## Client-Server Interaction Flow

The following diagram bridges the Natural Language Space to Code Entity Space for a dataset registration and query.

**Code Entity Interaction Flow**

```mermaid
sequenceDiagram
    participant Py as PyDatasetEntryInternal<br/>(rerun_py)
    participant CH as ConnectionHandle<br/>(rerun_py)
    participant CC as ConnectionClient<br/>(re_redap_client)
    participant Srv as RerunCloudServiceClient<br/>(re_protos)
    
    Note over Py,Srv: 1. Register Data
    Py->>CH: client().register_with_dataset()
    CH->>CC: client().register_with_dataset()
    CC->>Srv: RegisterWithDataset(RegisterWithDatasetRequest)
    Srv-->>CC: RegisterWithDatasetResponse
    CC-->>CH: RegisterWithDatasetResponse
    
    Note over Py,Srv: 2. Query Data
    Py->>CH: client().query_dataset(QueryDatasetRequest)
    CH->>CC: query_dataset(QueryDatasetRequest)
    CC->>Srv: QueryDataset(QueryDatasetRequest)
    Srv-->>CC: stream QueryDatasetResponse
    CC-->>CH: stream QueryDatasetResponse
```

**Sources:** [rerun_py/src/catalog/dataset_entry.rs:30-45](), [rerun_py/src/catalog/connection_handle.rs:48-53](), [crates/store/re_redap_client/src/connection_client.rs:146-163](), [crates/store/re_datafusion/src/dataframe_query_common.rs:152-155]()

## Python Catalog API

The Python API provides high-level access to the catalog via `rerun.catalog`.

### CatalogClient

The entry point for interacting with a catalog server. It manages a `ConnectionHandle` and initializes a DataFusion `SessionContext` if available [rerun_py/src/catalog/catalog_client.rs:46-53]().

```python
from rerun import catalog
client = catalog.CatalogClient(url="rerun+http://localhost:51234")

# List datasets
datasets = client.datasets()

# Get a specific dataset
ds = client.get_dataset(id="...")
```

**Sources:** [rerun_py/rerun_sdk/rerun/catalog/_catalog_client.py:27-100](), [rerun_py/src/catalog/catalog_client.rs:87-134]()

### DatasetEntry

Represents a collection of Rerun data. It supports operations like fetching schemas, listing segment IDs, and querying data as DataFusion DataFrames.

```python
# Register an RRD file
handle = ds.register(["file:///path/to/data.rrd"])
handle.wait()

# Get the schema
schema = ds.schema()

# Return segment metadata as a DataFrame
df = ds.segment_table()
```

**Sources:** [rerun_py/rerun_sdk/rerun/catalog/_entry.py:175-242](), [rerun_py/src/catalog/dataset_entry.rs:157-187]()

### TableEntry

Represents an arbitrary Arrow table. It allows inserting data and reading it back as a DataFusion DataFrame.

```python
table = client.get_table(name="my_lance_table")

# Read as a DataFusion DataFrame
df = table.df()
df.filter("value > 10").show()
```

**Sources:** [rerun_py/rerun_sdk/rerun/catalog/_entry.py:334-360](), [rerun_py/src/catalog/table_entry.rs:26-35]()

## Advanced Querying

### DataFusion Integration

`PyCatalogClientInternal` initializes a DataFusion `SessionContext` [rerun_py/src/catalog/catalog_client.rs:61-84](). Catalog entries are exposed via specialized providers like `SegmentTableProvider` and `DatasetManifestProvider` [rerun_py/src/catalog/dataset_entry.rs:9-14]().

**DataFusion Query Execution Plan**

```mermaid
graph TD
    subgraph "DataFusion Plan"
        Plan["ExecutionPlan"]
        StreamExec["SegmentStreamExec"]
    end
    
    subgraph "Execution Loops"
        IOLoop["chunk_stream_io_loop"]
        CPUWorker["chunk_store_cpu_worker_thread"]
    end
    
    subgraph "Client"
        Client["DataframeClientAPI"]
    end
    
    Plan --> StreamExec
    StreamExec --> IOLoop
    StreamExec --> CPUWorker
    IOLoop --> Client
    Client -- "FetchChunks" --> IOLoop
    IOLoop -- "CpuWorkerMsg" --> CPUWorker
    CPUWorker -- "RecordBatch" --> StreamExec
```

**Sources:** [crates/store/re_datafusion/src/dataframe_query_provider.rs:70-134](), [crates/store/re_datafusion/src/dataframe_query_provider.rs:22-37](), [crates/store/re_datafusion/src/dataframe_query_common.rs:146-163]()

### Query Optimization

The system supports pushdown of filter expressions and limit clauses to the remote server to minimize data transfer [crates/store/re_datafusion/src/dataframe_query_provider.rs:86-94](). It also implements a `PipelineBudget` to provide backpressure across the streaming execution pipeline [crates/store/re_datafusion/src/dataframe_query_provider.rs:119-122]().

**Sources:** [crates/store/re_datafusion/src/dataframe_query_provider.rs:119-122](), [crates/store/re_datafusion/src/dataframe_query_common.rs:114-118]()

## Implementation Details

### re_redap_client

The Rust client library handles:
- **Connection Management**: Via `ConnectionRegistry` and `ConnectionClient` [crates/store/re_redap_client/src/connection_client.rs:124-128]().
- **Protocol Logic**: Extracts trace IDs and handles gRPC response streams [crates/store/re_redap_client/src/connection_client.rs:42-55]().
- **Bandwidth Testing**: Implements RTT and bandwidth estimation via `DoBandwidthTest` [crates/store/re_redap_client/src/connection_client.rs:141-167]().

### re_server (RerunCloudService)

The server implementation:
- Manages `Dataset` and `Segment` metadata [crates/store/re_server/src/store/dataset.rs:44-54]().
- Handles registration of data sources (rrd, mcap, lance) [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:161-163]().
- Computes union schemas across all segments in a dataset [crates/store/re_server/src/store/dataset.rs:209-215]().

**Sources:** [crates/store/re_redap_client/src/connection_client.rs:124-171](), [crates/store/re_server/src/store/dataset.rs:44-74](), [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:133-143]()

---

# Page: Viewer Architecture

# Viewer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/store/re_data_source/src/data_source.rs](crates/store/re_data_source/src/data_source.rs)
- [crates/store/re_data_source/src/lib.rs](crates/store/re_data_source/src/lib.rs)
- [crates/store/re_entity_db/src/chunk_requests.rs](crates/store/re_entity_db/src/chunk_requests.rs)
- [crates/store/re_entity_db/src/rrd_manifest_index.rs](crates/store/re_entity_db/src/rrd_manifest_index.rs)
- [crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs](crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs)
- [crates/store/re_entity_db/src/store_bundle.rs](crates/store/re_entity_db/src/store_bundle.rs)
- [crates/store/re_log_channel/Cargo.toml](crates/store/re_log_channel/Cargo.toml)
- [crates/store/re_log_channel/src/data_source_message.rs](crates/store/re_log_channel/src/data_source_message.rs)
- [crates/store/re_log_channel/src/lib.rs](crates/store/re_log_channel/src/lib.rs)
- [crates/store/re_log_channel/src/receiver.rs](crates/store/re_log_channel/src/receiver.rs)
- [crates/store/re_log_channel/src/receiver_set.rs](crates/store/re_log_channel/src/receiver_set.rs)
- [crates/store/re_log_channel/src/sender.rs](crates/store/re_log_channel/src/sender.rs)
- [crates/viewer/re_data_ui/src/entity_db_ui.rs](crates/viewer/re_data_ui/src/entity_db_ui.rs)
- [crates/viewer/re_data_ui/src/item_ui.rs](crates/viewer/re_data_ui/src/item_ui.rs)
- [crates/viewer/re_dataframe_ui/src/grid_view.rs](crates/viewer/re_dataframe_ui/src/grid_view.rs)
- [crates/viewer/re_dataframe_ui/src/preview_renderer.rs](crates/viewer/re_dataframe_ui/src/preview_renderer.rs)
- [crates/viewer/re_recording_panel/src/data.rs](crates/viewer/re_recording_panel/src/data.rs)
- [crates/viewer/re_recording_panel/src/recording_panel_ui.rs](crates/viewer/re_recording_panel/src/recording_panel_ui.rs)
- [crates/viewer/re_test_context/src/lib.rs](crates/viewer/re_test_context/src/lib.rs)
- [crates/viewer/re_ui/Cargo.toml](crates/viewer/re_ui/Cargo.toml)
- [crates/viewer/re_ui/data/dark_theme.ron](crates/viewer/re_ui/data/dark_theme.ron)
- [crates/viewer/re_ui/data/light_theme.ron](crates/viewer/re_ui/data/light_theme.ron)
- [crates/viewer/re_ui/examples/re_ui_example/main.rs](crates/viewer/re_ui/examples/re_ui_example/main.rs)
- [crates/viewer/re_ui/src/context_ext.rs](crates/viewer/re_ui/src/context_ext.rs)
- [crates/viewer/re_ui/src/design_tokens.rs](crates/viewer/re_ui/src/design_tokens.rs)
- [crates/viewer/re_ui/src/egui_ext/mod.rs](crates/viewer/re_ui/src/egui_ext/mod.rs)
- [crates/viewer/re_ui/src/icons.rs](crates/viewer/re_ui/src/icons.rs)
- [crates/viewer/re_ui/src/lib.rs](crates/viewer/re_ui/src/lib.rs)
- [crates/viewer/re_ui/src/ui_ext.rs](crates/viewer/re_ui/src/ui_ext.rs)
- [crates/viewer/re_viewer/Cargo.toml](crates/viewer/re_viewer/Cargo.toml)
- [crates/viewer/re_viewer/src/app_state.rs](crates/viewer/re_viewer/src/app_state.rs)
- [crates/viewer/re_viewer/src/lib.rs](crates/viewer/re_viewer/src/lib.rs)
- [crates/viewer/re_viewer/src/loading.rs](crates/viewer/re_viewer/src/loading.rs)
- [crates/viewer/re_viewer/src/prefetch_chunks.rs](crates/viewer/re_viewer/src/prefetch_chunks.rs)
- [crates/viewer/re_viewer/src/ui/top_panel.rs](crates/viewer/re_viewer/src/ui/top_panel.rs)
- [crates/viewer/re_viewer/src/viewer_analytics/event.rs](crates/viewer/re_viewer/src/viewer_analytics/event.rs)
- [crates/viewer/re_viewer/src/web_tools.rs](crates/viewer/re_viewer/src/web_tools.rs)
- [crates/viewer/re_viewer/tests/blueprint_test.rs](crates/viewer/re_viewer/tests/blueprint_test.rs)
- [crates/viewer/re_viewer/tests/time_control_blueprint_test.rs](crates/viewer/re_viewer/tests/time_control_blueprint_test.rs)
- [crates/viewer/re_viewer_context/src/command_sender.rs](crates/viewer/re_viewer_context/src/command_sender.rs)
- [crates/viewer/re_viewer_context/src/item_collection.rs](crates/viewer/re_viewer_context/src/item_collection.rs)
- [crates/viewer/re_viewer_context/src/open_url.rs](crates/viewer/re_viewer_context/src/open_url.rs)
- [crates/viewer/re_viewer_context/src/store_hub.rs](crates/viewer/re_viewer_context/src/store_hub.rs)
- [crates/viewer/re_viewer_context/src/time_control/command.rs](crates/viewer/re_viewer_context/src/time_control/command.rs)
- [crates/viewer/re_viewer_context/src/time_control/mod.rs](crates/viewer/re_viewer_context/src/time_control/mod.rs)
- [crates/viewer/re_viewer_context/src/view/view_states.rs](crates/viewer/re_viewer_context/src/view/view_states.rs)
- [crates/viewer/re_viewer_context/src/viewer_context.rs](crates/viewer/re_viewer_context/src/viewer_context.rs)
- [deny.toml](deny.toml)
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

</details>



## Purpose and Scope

This document describes the technical architecture of the Rerun Viewer application, covering the native and web implementations. It focuses on the core data structures, UI organization, state management, and data flow from storage to visualization.

For details on application lifecycle and state, see [Application Structure](#5.1). For information on the view system and UI panels, see [View System and UI Panels](#5.2). For details on the blueprint system, see [Blueprint System](#5.3). For the rendering engine, see [Rendering Engine](#5.4).

---

## Core Components Overview

The Rerun Viewer is built around three primary architectural pillars: the `App` structure (application lifecycle), `StoreHub` (data management), and `ViewerContext` (per-frame rendering context).

Title: Viewer Architecture Overview
```mermaid
graph TB
    App["App (re_viewer::app::App)"]
    AppState["AppState (re_viewer::app_state::AppState)"]
    StoreHub["StoreHub (re_viewer_context::store_hub::StoreHub)"]
    CommandChannel["CommandChannel (re_viewer_context::command_sender)"]
    
    subgraph "Per-Frame Context"
        ViewerContext["ViewerContext (re_viewer_context::viewer_context::ViewerContext)"]
        AppContext["AppContext (re_viewer_context::app_context::AppContext)"]
        ActiveStoreContext["ActiveStoreContext (re_viewer_context::active_store_context::ActiveStoreContext)"]
    end
    
    subgraph "UI Rendering"
        Panels["UI Panels (SelectionPanel, TimePanel, etc.)"]
        Viewport["Viewport (re_viewport::ViewportUi)"]
        Views["Views (re_view_spatial, re_view_time_series, etc.)"]
    end
    
    App --> AppState
    App --> StoreHub
    App --> CommandChannel
    
    App --> ViewerContext
    ViewerContext --> AppContext
    ViewerContext --> ActiveStoreContext
    
    StoreHub --> ActiveStoreContext
    
    ViewerContext --> Panels
    ViewerContext --> Viewport
    Viewport --> Views
```
Sources: [crates/viewer/re_viewer/src/lib.rs:67-68](), [crates/viewer/re_viewer/src/app_state.rs:44-124](), [crates/viewer/re_viewer_context/src/store_hub.rs:107-135](), [crates/viewer/re_test_context/src/lib.rs:22-28]()

---

## Application Structure

### App: Main Application Entry Point

The `App` struct is the root of the viewer application, implementing the `eframe::App` trait for both native and web platforms. It manages the high-level lifecycle, command routing, and resource ownership. On web, the application is initialized via the `web` module [crates/viewer/re_viewer/src/lib.rs:108-109]().

Title: App Ownership Structure
```mermaid
graph LR
    subgraph "App Ownership"
        App["App (re_viewer::app::App)"]
        StartupOptions["StartupOptions (re_viewer::startup_options::StartupOptions)"]
        AppState["AppState (re_viewer::app_state::AppState)"]
        StoreHub["StoreHub (re_viewer_context::store_hub::StoreHub)"]
        CommandChannels["CommandSender / CommandReceiver"]
        ViewClassRegistry["ViewClassRegistry (re_viewer_context::view::ViewClassRegistry)"]
    end
    
    App --> StartupOptions
    App --> AppState
    App --> StoreHub
    App --> CommandChannels
    App --> ViewClassRegistry
```
Sources: [crates/viewer/re_viewer/src/lib.rs:67-75](), [crates/viewer/re_viewer/src/app_state.rs:44-124](), [crates/viewer/re_viewer/src/startup_options.rs:1-10]()

For details on application lifecycle, command processing, and navigation, see [Application Structure](#5.1).

---

## Data Management: StoreHub

The `StoreHub` is the central data management abstraction, tracking all recordings and blueprints. It provides the interface to resolve which data should be active based on the current `Route`.

### StoreHub Architecture

Key responsibilities of `StoreHub`:
- **Store Bundle**: Manages the `StoreBundle` which aggregates `EntityDb` instances [crates/viewer/re_viewer_context/src/store_hub.rs:118-118]().
- **Blueprint Management**: Tracks active and default blueprints per `ApplicationId` [crates/viewer/re_viewer_context/src/store_hub.rs:111-112]().
- **Persistence**: Handles loading and saving blueprints via `BlueprintPersistence` callbacks [crates/viewer/re_viewer_context/src/store_hub.rs:109-109]().
- **Caching**: Manages `StoreCache` instances for viewer-specific state like image/video decodes [crates/viewer/re_viewer_context/src/store_hub.rs:125-125]().

Sources: [crates/viewer/re_viewer_context/src/store_hub.rs:107-135](), [crates/viewer/re_viewer_context/src/store_hub.rs:171-177]()

---

## ViewerContext: Per-Frame Rendering Context

`ViewerContext` provides immutable access to all data needed for rendering a single frame. It bridges the gap between the persistent application state and the immediate-mode UI.

| Field | Type | Description |
|-------|------|-------------|
| `app_ctx` | `AppContext` | Shared context across all parts of the viewer. |
| `query_results` | `HashMap<ViewId, DataQueryResult>` | Pre-computed results for all views in the current frame. |
| `time_ctrl` | `&TimeControl` | UI config for the current recording timeline. |
| `store_context` | `&ActiveStoreContext` | References to the active recording and blueprint `EntityDb`. |

Sources: [crates/viewer/re_test_context/src/lib.rs:22-28](), [crates/viewer/re_viewer/src/app_state.rs:17-24]()

---

## Remote Data Integration: Redap Browser

The viewer integrates with remote Rerun Data API (Redap) servers. This is managed via `RedapServers` in the `AppState` [crates/viewer/re_viewer/src/app_state.rs:73-73]().

- **Server Browsing**: The `re_redap_browser` crate provides UI for exploring remote catalogs and datasets.
- **Credential Management**: Handled via `re_auth` [crates/viewer/re_viewer/src/lib.rs:62-62]() and passed to the viewer via `ConnectionRegistryHandle` [crates/viewer/re_test_context/src/lib.rs:79-79]().
- **Web Integration**: The viewer handles remote data sources via `re_data_source` and `re_redap_client` [crates/viewer/re_viewer/Cargo.toml:73-89]().

Sources: [crates/viewer/re_viewer/src/app_state.rs:72-73](), [crates/viewer/re_viewer/Cargo.toml:88-89]()

---

## UI and View System

The Rerun Viewer UI is a composition of specialized panels and a central viewport.

- **Panels**: Includes the `SelectionPanel`, `TimePanel`, `BlueprintTree`, and `RecordingPanel` [crates/viewer/re_viewer/src/app_state.rs:58-64]().
- **View System**: A plugin architecture where different `ViewClass` implementations (Spatial, TimeSeries, etc.) handle data visualization [crates/viewer/re_viewer/Cargo.toml:102-111]().
- **Blueprint**: A specialized `EntityDb` that stores the layout and configuration of the viewer.
- **Design Tokens**: The UI uses a unified system for colors, spacing, and icons defined in `re_ui` [crates/viewer/re_ui/src/ui_ext.rs:25-27]().

For more details, see:
- [View System and UI Panels](#5.2) — For details on how data is transformed into visual primitives.
- [Blueprint System](#5.3) — For details on how layouts are persisted and modified.
- [Rendering Engine](#5.4) — For details on the underlying `wgpu` renderer.

---

## Data Fetching and Prefetching

The viewer implements sophisticated prefetching to ensure a smooth experience when browsing remote data.
- **RrdManifestIndex**: Tracks which chunks are available on the server and which are already loaded [crates/store/re_entity_db/src/rrd_manifest_index.rs:113-150]().
- **ChunkPrioritizer**: Calculates the priority of missing chunks based on the current time cursor and visible entities [crates/store/re_entity_db/src/rrd_manifest_index.rs:127-127]().
- **Loading State**: Chunks transition from `Unloaded` to `InTransit` to `FullyLoaded` [crates/store/re_entity_db/src/rrd_manifest_index.rs:32-48]().

Sources: [crates/store/re_entity_db/src/rrd_manifest_index.rs:113-150](), [crates/viewer/re_viewer/src/prefetch_chunks.rs:1-10]()

---

## Memory Management

The viewer monitors memory usage and performs garbage collection on the `ChunkStore` when limits are reached.
- **Store Stats**: `StoreHub` tracks statistics for each recording and blueprint, including query cache and VRAM usage [crates/viewer/re_viewer_context/src/store_hub.rs:182-191]().
- **Garbage Collection**: Uses `GarbageCollectionOptions` to purge old data while respecting memory targets [crates/viewer/re_viewer_context/src/store_hub.rs:8-11]().
- **External Memory**: The viewer tracks external memory users to maintain a global budget [crates/viewer/re_viewer/src/external_memory.rs:1-10]().

Sources: [crates/viewer/re_viewer_context/src/store_hub.rs:194-200](), [crates/viewer/re_viewer/src/lib.rs:38-38]()

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_chunk_store/src/subscribers.rs](crates/store/re_chunk_store/src/subscribers.rs)
- [crates/store/re_data_source/src/data_source.rs](crates/store/re_data_source/src/data_source.rs)
- [crates/store/re_data_source/src/lib.rs](crates/store/re_data_source/src/lib.rs)
- [crates/store/re_entity_db/src/chunk_requests.rs](crates/store/re_entity_db/src/chunk_requests.rs)
- [crates/store/re_entity_db/src/rrd_manifest_index.rs](crates/store/re_entity_db/src/rrd_manifest_index.rs)
- [crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs](crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs)
- [crates/store/re_entity_db/src/store_bundle.rs](crates/store/re_entity_db/src/store_bundle.rs)
- [crates/store/re_log_channel/Cargo.toml](crates/store/re_log_channel/Cargo.toml)
- [crates/store/re_log_channel/src/data_source_message.rs](crates/store/re_log_channel/src/data_source_message.rs)
- [crates/store/re_log_channel/src/lib.rs](crates/store/re_log_channel/src/lib.rs)
- [crates/store/re_log_channel/src/receiver.rs](crates/store/re_log_channel/src/receiver.rs)
- [crates/store/re_log_channel/src/receiver_set.rs](crates/store/re_log_channel/src/receiver_set.rs)
- [crates/store/re_log_channel/src/sender.rs](crates/store/re_log_channel/src/sender.rs)
- [crates/viewer/re_component_ui/src/variant_uis/mod.rs](crates/viewer/re_component_ui/src/variant_uis/mod.rs)
- [crates/viewer/re_component_ui/src/variant_uis/redap_thumbnail.rs](crates/viewer/re_component_ui/src/variant_uis/redap_thumbnail.rs)
- [crates/viewer/re_data_ui/src/entity_db_ui.rs](crates/viewer/re_data_ui/src/entity_db_ui.rs)
- [crates/viewer/re_data_ui/src/item_ui.rs](crates/viewer/re_data_ui/src/item_ui.rs)
- [crates/viewer/re_dataframe_ui/Cargo.toml](crates/viewer/re_dataframe_ui/Cargo.toml)
- [crates/viewer/re_dataframe_ui/src/datafusion_adapter.rs](crates/viewer/re_dataframe_ui/src/datafusion_adapter.rs)
- [crates/viewer/re_dataframe_ui/src/datafusion_table_widget.rs](crates/viewer/re_dataframe_ui/src/datafusion_table_widget.rs)
- [crates/viewer/re_dataframe_ui/src/display_record_batch.rs](crates/viewer/re_dataframe_ui/src/display_record_batch.rs)
- [crates/viewer/re_dataframe_ui/src/lib.rs](crates/viewer/re_dataframe_ui/src/lib.rs)
- [crates/viewer/re_dataframe_ui/src/requested_object.rs](crates/viewer/re_dataframe_ui/src/requested_object.rs)
- [crates/viewer/re_dataframe_ui/src/table_blueprint.rs](crates/viewer/re_dataframe_ui/src/table_blueprint.rs)
- [crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_dark.png](crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_dark.png)
- [crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_light.png](crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_light.png)
- [crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_toggled_dark.png](crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_toggled_dark.png)
- [crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_toggled_light.png](crates/viewer/re_dataframe_ui/tests/snapshots/grid_view_flagging_toggled_light.png)
- [crates/viewer/re_recording_panel/src/data.rs](crates/viewer/re_recording_panel/src/data.rs)
- [crates/viewer/re_recording_panel/src/recording_panel_ui.rs](crates/viewer/re_recording_panel/src/recording_panel_ui.rs)
- [crates/viewer/re_redap_browser/Cargo.toml](crates/viewer/re_redap_browser/Cargo.toml)
- [crates/viewer/re_redap_browser/src/entries.rs](crates/viewer/re_redap_browser/src/entries.rs)
- [crates/viewer/re_redap_browser/src/lib.rs](crates/viewer/re_redap_browser/src/lib.rs)
- [crates/viewer/re_redap_browser/src/servers.rs](crates/viewer/re_redap_browser/src/servers.rs)
- [crates/viewer/re_test_context/src/lib.rs](crates/viewer/re_test_context/src/lib.rs)
- [crates/viewer/re_ui/data/icons/rerun_logo.png](crates/viewer/re_ui/data/icons/rerun_logo.png)
- [crates/viewer/re_ui/src/command.rs](crates/viewer/re_ui/src/command.rs)
- [crates/viewer/re_ui/src/egui_ext/card_layout.rs](crates/viewer/re_ui/src/egui_ext/card_layout.rs)
- [crates/viewer/re_viewer/src/app/add_data_source.rs](crates/viewer/re_viewer/src/app/add_data_source.rs)
- [crates/viewer/re_viewer/src/app/command_handling.rs](crates/viewer/re_viewer/src/app/command_handling.rs)
- [crates/viewer/re_viewer/src/app/logic.rs](crates/viewer/re_viewer/src/app/logic.rs)
- [crates/viewer/re_viewer/src/app/mod.rs](crates/viewer/re_viewer/src/app/mod.rs)
- [crates/viewer/re_viewer/src/app/ui.rs](crates/viewer/re_viewer/src/app/ui.rs)
- [crates/viewer/re_viewer/src/app_state.rs](crates/viewer/re_viewer/src/app_state.rs)
- [crates/viewer/re_viewer/src/history.rs](crates/viewer/re_viewer/src/history.rs)
- [crates/viewer/re_viewer/src/loading.rs](crates/viewer/re_viewer/src/loading.rs)
- [crates/viewer/re_viewer/src/prefetch_chunks.rs](crates/viewer/re_viewer/src/prefetch_chunks.rs)
- [crates/viewer/re_viewer/src/ui/dev_panel/chunk_event_stats.rs](crates/viewer/re_viewer/src/ui/dev_panel/chunk_event_stats.rs)
- [crates/viewer/re_viewer/src/ui/dev_panel/memory_history.rs](crates/viewer/re_viewer/src/ui/dev_panel/memory_history.rs)
- [crates/viewer/re_viewer/src/ui/dev_panel/mod.rs](crates/viewer/re_viewer/src/ui/dev_panel/mod.rs)
- [crates/viewer/re_viewer/src/ui/mod.rs](crates/viewer/re_viewer/src/ui/mod.rs)
- [crates/viewer/re_viewer/src/ui/rerun_menu.rs](crates/viewer/re_viewer/src/ui/rerun_menu.rs)
- [crates/viewer/re_viewer/src/ui/settings_screen.rs](crates/viewer/re_viewer/src/ui/settings_screen.rs)
- [crates/viewer/re_viewer/src/ui/welcome_screen/intro_section.rs](crates/viewer/re_viewer/src/ui/welcome_screen/intro_section.rs)
- [crates/viewer/re_viewer/src/ui/welcome_screen/welcome_section.rs](crates/viewer/re_viewer/src/ui/welcome_screen/welcome_section.rs)
- [crates/viewer/re_viewer/src/viewer_analytics/event.rs](crates/viewer/re_viewer/src/viewer_analytics/event.rs)
- [crates/viewer/re_viewer/src/viewer_test_utils/mod.rs](crates/viewer/re_viewer/src/viewer_test_utils/mod.rs)
- [crates/viewer/re_viewer/src/web_tools.rs](crates/viewer/re_viewer/src/web_tools.rs)
- [crates/viewer/re_viewer/tests/app_kittest.rs](crates/viewer/re_viewer/tests/app_kittest.rs)
- [crates/viewer/re_viewer/tests/blueprint_test.rs](crates/viewer/re_viewer/tests/blueprint_test.rs)
- [crates/viewer/re_viewer/tests/snapshots/about_rerun.png](crates/viewer/re_viewer/tests/snapshots/about_rerun.png)
- [crates/viewer/re_viewer/tests/snapshots/menu_without_recording.png](crates/viewer/re_viewer/tests/snapshots/menu_without_recording.png)
- [crates/viewer/re_viewer_context/src/app_options.rs](crates/viewer/re_viewer_context/src/app_options.rs)
- [crates/viewer/re_viewer_context/src/command_sender.rs](crates/viewer/re_viewer_context/src/command_sender.rs)
- [crates/viewer/re_viewer_context/src/item_collection.rs](crates/viewer/re_viewer_context/src/item_collection.rs)
- [crates/viewer/re_viewer_context/src/open_url.rs](crates/viewer/re_viewer_context/src/open_url.rs)
- [crates/viewer/re_viewer_context/src/store_hub.rs](crates/viewer/re_viewer_context/src/store_hub.rs)
- [crates/viewer/re_viewer_context/src/viewer_context.rs](crates/viewer/re_viewer_context/src/viewer_context.rs)
- [tests/rust/re_integration_test/tests/snapshots/dataset_ui_empty_form.png](tests/rust/re_integration_test/tests/snapshots/dataset_ui_empty_form.png)
- [tests/rust/re_integration_test/tests/snapshots/dataset_ui_table.png](tests/rust/re_integration_test/tests/snapshots/dataset_ui_table.png)
- [tests/rust/re_integration_test/tests/snapshots/grid_view_flagging_after.png](tests/rust/re_integration_test/tests/snapshots/grid_view_flagging_after.png)
- [tests/rust/re_integration_test/tests/snapshots/grid_view_flagging_before.png](tests/rust/re_integration_test/tests/snapshots/grid_view_flagging_before.png)

</details>



This page documents the core application architecture of the Rerun Viewer, focusing on the main components, state management patterns, and the command system that coordinates actions across the application. For information about the view rendering system and UI panels, see [View System and UI Panels](#5.2). For blueprint persistence and layout management, see [Blueprint System](#5.3).

## Overview

The Rerun Viewer uses an immediate-mode architecture built on [`eframe`](https://github.com/emilk/egui/tree/master/crates/eframe) and [`egui`](https://www.egui.rs/). The application consists of three main structural layers:

1.  **`App`** - The top-level eframe application that owns all state and manages the frame lifecycle.
2.  **`AppState`** - Serializable UI state including panels, time controls, and user preferences.
3.  **`StoreHub`** - Interface for accessing all recordings and blueprints, managing active stores.

Within each frame, the application constructs immutable context objects (`ViewerContext`, `StoreViewContext`) that provide read-only access to all necessary data, enforcing architectural discipline and preventing state inconsistencies.

**Sources:** [crates/viewer/re_viewer/src/app_state.rs:44-124](), [crates/viewer/re_viewer_context/src/store_hub.rs:107-132](), [crates/viewer/re_viewer_context/src/viewer_context.rs:23-54]()

---

## Core Application Components

The following diagram bridges the high-level application concepts to the specific Rust entities that implement them.

### Application Ownership Hierarchy
```mermaid
graph TB
    subgraph "eframe Application"
        App["App<br/>(re_viewer::app::App)"]
    end
    
    subgraph "Owned State"
        AppState["AppState<br/>(re_viewer::app_state::AppState)"]
        StoreHub["StoreHub<br/>(re_viewer_context::store_hub::StoreHub)"]
        CommandSystem["Command System<br/>(CommandSender/Receiver)"]
        ViewClassRegistry["ViewClassRegistry<br/>(re_viewer_context::ViewClassRegistry)"]
    end
    
    subgraph "UI & Logic Components"
        Screenshotter["Screenshotter"]
        Notifications["NotificationUi"]
        Navigation["Navigation<br/>(re_viewer::navigation::Navigation)"]
        DatastoreUi["DatastoreUi<br/>(re_chunk_store_ui::DatastoreUi)"]
    end
    
    subgraph "Per-Frame Context"
        ViewerContext["ViewerContext<br/>(re_viewer_context::viewer_context::ViewerContext)"]
        StorageContext["StorageContext<br/>(re_viewer_context::StorageContext)"]
        StoreViewContext["StoreViewContext<br/>(re_viewer_context::StoreViewContext)"]
    end
    
    App --> AppState
    App --> StoreHub
    App --> CommandSystem
    App --> ViewClassRegistry
    
    AppState --> Navigation
    AppState --> DatastoreUi
    
    App -.creates each frame.-> ViewerContext
    StoreHub -.provides via read_context.-> StorageContext
    StoreHub -.provides via read_context.-> StoreViewContext
    ViewerContext --> StorageContext
    ViewerContext --> StoreViewContext
```

The `App` struct is the root of the application and implements the `eframe::App` trait. It owns all persistent state and is responsible for coordinating subsystems via the command system and creating per-frame immutable contexts.

**Sources:** [crates/viewer/re_viewer/src/app_state.rs:44-124](), [crates/viewer/re_viewer_context/src/store_hub.rs:107-135](), [crates/viewer/re_viewer_context/src/viewer_context.rs:23-54]()

---

## State Management Architecture

The application separates mutable state (`AppState`) from immutable per-frame context (`ViewerContext`).

### State vs. Context Pattern
```mermaid
graph LR
    subgraph "Mutable State (AppState)"
        AppOptions["AppOptions<br/>Global settings"]
        TimeControls["time_controls<br/>HashMap<StoreId, TimeControl>"]
        SelectionState["selection_state<br/>ApplicationSelectionState"]
        ViewStates["view_states<br/>ViewStates"]
        NavigationStack["navigation<br/>Navigation stack"]
        RedapServers["redap_servers<br/>RedapServers"]
    end
    
    subgraph "Immutable Context (ViewerContext)"
        AppContext["app_ctx<br/>AppContext"]
        ComponentUiRegistry["component_ui_registry"]
        ViewClassRegistry2["view_class_registry"]
        StoreContext2["store_context<br/>ActiveStoreContext"]
    end
    
    AppOptions -.referenced by.-> AppContext
    ViewStates -.referenced by.-> ViewerContext
    SelectionState -.referenced by.-> ViewerContext
    StoreContext2 --> ViewerContext
```

### AppState Structure
The `AppState` struct ([crates/viewer/re_viewer/src/app_state.rs:44-124]()) contains UI state that persists across frames:

| Component | Type | Purpose | Serialized |
|-----------|------|---------|------------|
| `app_options` | `AppOptions` | Global viewer settings (e.g., theme, memory limit) | ✓ |
| `time_controls` | `HashMap<StoreId, TimeControl>` | Per-recording timeline state | ✗ |
| `selection_state` | `ApplicationSelectionState` | Current selection/hover items | ✗ |
| `navigation` | `Navigation` | Tab-like navigation stack and history | ✗ |
| `redap_servers` | `RedapServers` | Remote catalog and browser UI for REDAP | ✓ |
| `view_states` | `ViewStates` | Persistent storage for state of each individual View | ✗ |
| `datastore_ui` | `DatastoreUi` | Debug UI for inspecting the chunk store | ✗ |

Most fields are marked with `#[serde(skip)]` because they are reconstructed on startup or represent transient UI state that should not persist across sessions.

**Sources:** [crates/viewer/re_viewer/src/app_state.rs:44-154](), [crates/viewer/re_viewer_context/src/app_options.rs:18-100]()

---

## StoreHub and Data Flow

The `StoreHub` ([crates/viewer/re_viewer_context/src/store_hub.rs:107-135]()) serves as the central registry for all data stores (recordings and blueprints).

### StoreHub Architecture
```mermaid
graph TB
    subgraph "StoreHub Registry"
        StoreHub2["StoreHub"]
        StoreBundle["store_bundle<br/>(re_entity_db::StoreBundle)"]
        ActiveBlueprints["active_blueprint_by_app_id<br/>HashMap<AppId, StoreId>"]
        DefaultBlueprints["default_blueprint_by_app_id<br/>HashMap<AppId, StoreId>"]
        TableStores["table_stores<br/>HashMap<TableId, TableStore>"]
    end
    
    subgraph "Context Creation"
        ReadContext["read_context()"]
        StorageContext2["StorageContext"]
        ActiveStoreContext["ActiveStoreContext"]
    end
    
    StoreHub2 --> StoreBundle
    StoreHub2 --> ActiveBlueprints
    StoreHub2 --> DefaultBlueprints
    StoreHub2 --> TableStores
    
    StoreHub2 --> ReadContext
    ReadContext --> StorageContext2
    ReadContext --> ActiveStoreContext
```

`StoreHub` provides access to the `EntityDb` instances used for both blueprints and recordings ([crates/viewer/re_viewer_context/src/store_hub.rs:118]()). It manages `StoreCache` instances ([crates/viewer/re_viewer_context/src/store_hub.rs:125]()) and tracks blueprint save/GC generations ([crates/viewer/re_viewer_context/src/store_hub.rs:128-131]()).

**Sources:** [crates/viewer/re_viewer_context/src/store_hub.rs:107-135](), [crates/viewer/re_entity_db/src/store_bundle.rs:14-25]()

---

## Command System

The viewer uses a message-passing command system to coordinate actions.

### Command Flow
```mermaid
graph TB
    subgraph "Senders"
        UI["UI Components"]
        Events["Event Dispatcher"]
    end
    
    subgraph "Channels"
        CommandSender["CommandSender<br/>(re_viewer_context::CommandSender)"]
        CommandReceiver["CommandReceiver"]
    end
    
    subgraph "Command Types"
        SystemCommand["SystemCommand<br/>(SetRecordingId, CloseStore, etc.)"]
        UICommand["UICommand<br/>(SaveRecording, TogglePanel, etc.)"]
        TimeControlCommand["TimeControlCommand"]
    end
    
    UI --> CommandSender
    Events --> CommandSender
    CommandSender -.send.-> CommandReceiver
```

Key `UICommand` variants ([crates/viewer/re_ui/src/command.rs:27-135]()) include:
- `SaveRecording`: Save all data to a Rerun data file ([crates/viewer/re_ui/src/command.rs:34]()).
- `ToggleChunkStoreBrowser`: Show the debug UI for the chunk store ([crates/viewer/re_ui/src/command.rs:74]()).
- `AddRedapServer`: Command to add a new REDAP server to the browser ([crates/viewer/re_ui/src/command.rs:134]()).

`SystemCommand` ([crates/viewer/re_viewer_context/src/command_sender.rs:19-58]()) handles internal application state transitions like updating selection or closing stores.

**Sources:** [crates/viewer/re_ui/src/command.rs:27-135](), [crates/viewer/re_viewer_context/src/command_sender.rs:19-58]()

---

## Navigation and REDAP Integration

The Viewer supports multi-tab navigation via a `Route` stack and integrates with remote data platforms via REDAP.

### Route and Navigation
The `Navigation` stack ([crates/viewer/re_viewer/src/app_state.rs:88]()) manages the history of `Route` objects. A `Route` defines what is currently being viewed, such as a specific `StoreId` or the `WelcomeScreen`. The active recording ID is derived from the current navigation route ([crates/viewer/re_viewer/src/app_state.rs:166-168]()).

### REDAP Browser
Remote data is managed through `RedapServers` ([crates/viewer/re_redap_browser/src/servers.rs:28-37]()). 
- **`Server`**: Represents a remote origin, managing its own `Entries` and a DataFusion `SessionContext` ([crates/viewer/re_redap_browser/src/servers.rs:28-37]()).
- **`Entries`**: Asynchronously fetches and registers remote tables with DataFusion ([crates/viewer/re_redap_browser/src/entries.rs:117-119]()).
- **DataFusion Integration**: Remote tables are registered using `StreamingCacheTableProvider` to allow immediate UI updates during background fetching ([crates/viewer/re_redap_browser/src/entries.rs:198-208]()).

**Sources:** [crates/viewer/re_viewer/src/app_state.rs:86-95](), [crates/viewer/re_redap_browser/src/servers.rs:28-65](), [crates/viewer/re_redap_browser/src/entries.rs:161-230]()

---

## Debug and State Management Tools

### Chunk Store Browser
The `DatastoreUi` ([crates/viewer/re_viewer/src/app_state.rs:70]()) provides a low-level debug view of the internal `re_chunk_store`. It allows developers to inspect the raw chunks, timelines, and entity data directly.

### Chunk Prefetching
The viewer implements an aggressive prefetching system to optimize remote data viewing. The `ChunkPrioritizer` calculates which chunks to load based on `ChunkPrefetchOptions` ([crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs:66-79]()).
- **Stages**: Chunks are prioritized by `FetchStage` (Required, Similar, or Everything) ([crates/viewer/re_viewer/src/ui/settings_screen.rs:113-119]()).
- **Budgets**: Prefetching is limited by `max_bytes_on_wire_at_once` and memory limits ([crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs:77-79]()).

**Sources:** [crates/viewer/re_viewer/src/app_state.rs:70-71](), [crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs:66-79](), [crates/viewer/re_viewer/src/ui/settings_screen.rs:102-121]()

---

# Page: View System and UI Panels

# View System and UI Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_chunk/Cargo.toml](crates/store/re_chunk/Cargo.toml)
- [crates/store/re_chunk_store/Cargo.toml](crates/store/re_chunk_store/Cargo.toml)
- [crates/store/re_entity_db/Cargo.toml](crates/store/re_entity_db/Cargo.toml)
- [crates/store/re_log_types/Cargo.toml](crates/store/re_log_types/Cargo.toml)
- [crates/store/re_query/Cargo.toml](crates/store/re_query/Cargo.toml)
- [crates/store/re_sorbet/Cargo.toml](crates/store/re_sorbet/Cargo.toml)
- [crates/store/re_sorbet/src/migrations/v0_1_1__to__v0_1_2.rs](crates/store/re_sorbet/src/migrations/v0_1_1__to__v0_1_2.rs)
- [crates/store/re_sorbet/src/selectors.rs](crates/store/re_sorbet/src/selectors.rs)
- [crates/store/re_tf/src/frame_id_registry.rs](crates/store/re_tf/src/frame_id_registry.rs)
- [crates/store/re_types_core/Cargo.toml](crates/store/re_types_core/Cargo.toml)
- [crates/utils/re_tuid/Cargo.toml](crates/utils/re_tuid/Cargo.toml)
- [crates/viewer/re_blueprint_tree/src/blueprint_tree.rs](crates/viewer/re_blueprint_tree/src/blueprint_tree.rs)
- [crates/viewer/re_blueprint_tree/src/data.rs](crates/viewer/re_blueprint_tree/src/data.rs)
- [crates/viewer/re_chunk_store_ui/src/chunk_store_ui.rs](crates/viewer/re_chunk_store_ui/src/chunk_store_ui.rs)
- [crates/viewer/re_chunk_store_ui/src/chunk_ui.rs](crates/viewer/re_chunk_store_ui/src/chunk_ui.rs)
- [crates/viewer/re_component_ui/src/time_range.rs](crates/viewer/re_component_ui/src/time_range.rs)
- [crates/viewer/re_context_menu/src/actions/add_entities_to_new_view.rs](crates/viewer/re_context_menu/src/actions/add_entities_to_new_view.rs)
- [crates/viewer/re_context_menu/src/actions/collapse_expand_all.rs](crates/viewer/re_context_menu/src/actions/collapse_expand_all.rs)
- [crates/viewer/re_context_menu/src/actions/copy_entity_path.rs](crates/viewer/re_context_menu/src/actions/copy_entity_path.rs)
- [crates/viewer/re_context_menu/src/actions/mod.rs](crates/viewer/re_context_menu/src/actions/mod.rs)
- [crates/viewer/re_context_menu/src/actions/screenshot_action.rs](crates/viewer/re_context_menu/src/actions/screenshot_action.rs)
- [crates/viewer/re_context_menu/src/collapse_expand.rs](crates/viewer/re_context_menu/src/collapse_expand.rs)
- [crates/viewer/re_context_menu/src/lib.rs](crates/viewer/re_context_menu/src/lib.rs)
- [crates/viewer/re_dataframe_ui/src/header_tooltip.rs](crates/viewer/re_dataframe_ui/src/header_tooltip.rs)
- [crates/viewer/re_renderer/Cargo.toml](crates/viewer/re_renderer/Cargo.toml)
- [crates/viewer/re_selection_panel/src/defaults_ui.rs](crates/viewer/re_selection_panel/src/defaults_ui.rs)
- [crates/viewer/re_selection_panel/src/item_title.rs](crates/viewer/re_selection_panel/src/item_title.rs)
- [crates/viewer/re_selection_panel/src/lib.rs](crates/viewer/re_selection_panel/src/lib.rs)
- [crates/viewer/re_selection_panel/src/selection_panel.rs](crates/viewer/re_selection_panel/src/selection_panel.rs)
- [crates/viewer/re_selection_panel/src/visible_time_range_ui.rs](crates/viewer/re_selection_panel/src/visible_time_range_ui.rs)
- [crates/viewer/re_selection_panel/src/visualizer_ui.rs](crates/viewer/re_selection_panel/src/visualizer_ui.rs)
- [crates/viewer/re_test_viewport/src/lib.rs](crates/viewer/re_test_viewport/src/lib.rs)
- [crates/viewer/re_time_panel/Cargo.toml](crates/viewer/re_time_panel/Cargo.toml)
- [crates/viewer/re_time_panel/benches/bench_density_graph.rs](crates/viewer/re_time_panel/benches/bench_density_graph.rs)
- [crates/viewer/re_time_panel/src/data_density_graph.rs](crates/viewer/re_time_panel/src/data_density_graph.rs)
- [crates/viewer/re_time_panel/src/lib.rs](crates/viewer/re_time_panel/src/lib.rs)
- [crates/viewer/re_time_panel/src/recursive_chunks_per_timeline_subscriber.rs](crates/viewer/re_time_panel/src/recursive_chunks_per_timeline_subscriber.rs)
- [crates/viewer/re_time_panel/src/streams_tree_data.rs](crates/viewer/re_time_panel/src/streams_tree_data.rs)
- [crates/viewer/re_time_panel/src/time_axis.rs](crates/viewer/re_time_panel/src/time_axis.rs)
- [crates/viewer/re_time_panel/src/time_control_ui.rs](crates/viewer/re_time_panel/src/time_control_ui.rs)
- [crates/viewer/re_time_panel/src/time_panel.rs](crates/viewer/re_time_panel/src/time_panel.rs)
- [crates/viewer/re_time_panel/src/time_selection_ui.rs](crates/viewer/re_time_panel/src/time_selection_ui.rs)
- [crates/viewer/re_time_panel/tests/snapshots/time_panel_dense_data.png](crates/viewer/re_time_panel/tests/snapshots/time_panel_dense_data.png)
- [crates/viewer/re_time_panel/tests/snapshots/time_panel_filter_test_active_no_query.png](crates/viewer/re_time_panel/tests/snapshots/time_panel_filter_test_active_no_query.png)
- [crates/viewer/re_time_panel/tests/snapshots/time_panel_filter_test_inactive.png](crates/viewer/re_time_panel/tests/snapshots/time_panel_filter_test_inactive.png)
- [crates/viewer/re_time_panel/tests/snapshots/time_panel_two_sections.png](crates/viewer/re_time_panel/tests/snapshots/time_panel_two_sections.png)
- [crates/viewer/re_time_panel/tests/time_panel_tests.rs](crates/viewer/re_time_panel/tests/time_panel_tests.rs)
- [crates/viewer/re_view/src/blueprint_resolved_results.rs](crates/viewer/re_view/src/blueprint_resolved_results.rs)
- [crates/viewer/re_view/src/lib.rs](crates/viewer/re_view/src/lib.rs)
- [crates/viewer/re_view/src/query.rs](crates/viewer/re_view/src/query.rs)
- [crates/viewer/re_view_bar_chart/src/view_class.rs](crates/viewer/re_view_bar_chart/src/view_class.rs)
- [crates/viewer/re_view_bar_chart/src/visualizer_system.rs](crates/viewer/re_view_bar_chart/src/visualizer_system.rs)
- [crates/viewer/re_view_dataframe/src/dataframe_ui.rs](crates/viewer/re_view_dataframe/src/dataframe_ui.rs)
- [crates/viewer/re_view_dataframe/src/view_class.rs](crates/viewer/re_view_dataframe/src/view_class.rs)
- [crates/viewer/re_view_dataframe/src/view_query/blueprint.rs](crates/viewer/re_view_dataframe/src/view_query/blueprint.rs)
- [crates/viewer/re_view_dataframe/src/view_query/ui.rs](crates/viewer/re_view_dataframe/src/view_query/ui.rs)
- [crates/viewer/re_view_dataframe/tests/snapshots/null_timeline.png](crates/viewer/re_view_dataframe/tests/snapshots/null_timeline.png)
- [crates/viewer/re_view_graph/src/ui/draw.rs](crates/viewer/re_view_graph/src/ui/draw.rs)
- [crates/viewer/re_view_graph/src/ui/mod.rs](crates/viewer/re_view_graph/src/ui/mod.rs)
- [crates/viewer/re_view_graph/src/ui/state.rs](crates/viewer/re_view_graph/src/ui/state.rs)
- [crates/viewer/re_view_graph/src/view.rs](crates/viewer/re_view_graph/src/view.rs)
- [crates/viewer/re_view_graph/src/visualizers/edges.rs](crates/viewer/re_view_graph/src/visualizers/edges.rs)
- [crates/viewer/re_view_graph/src/visualizers/nodes.rs](crates/viewer/re_view_graph/src/visualizers/nodes.rs)
- [crates/viewer/re_view_map/src/map_view.rs](crates/viewer/re_view_map/src/map_view.rs)
- [crates/viewer/re_view_map/src/visualizers/geo_line_strings.rs](crates/viewer/re_view_map/src/visualizers/geo_line_strings.rs)
- [crates/viewer/re_view_map/src/visualizers/geo_points.rs](crates/viewer/re_view_map/src/visualizers/geo_points.rs)
- [crates/viewer/re_view_spatial/Cargo.toml](crates/viewer/re_view_spatial/Cargo.toml)
- [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs](crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs)
- [crates/viewer/re_view_spatial/src/eye.rs](crates/viewer/re_view_spatial/src/eye.rs)
- [crates/viewer/re_view_spatial/src/max_image_dimension_subscriber.rs](crates/viewer/re_view_spatial/src/max_image_dimension_subscriber.rs)
- [crates/viewer/re_view_spatial/src/picking_ui.rs](crates/viewer/re_view_spatial/src/picking_ui.rs)
- [crates/viewer/re_view_spatial/src/ui.rs](crates/viewer/re_view_spatial/src/ui.rs)
- [crates/viewer/re_view_spatial/src/ui_2d.rs](crates/viewer/re_view_spatial/src/ui_2d.rs)
- [crates/viewer/re_view_spatial/src/ui_3d.rs](crates/viewer/re_view_spatial/src/ui_3d.rs)
- [crates/viewer/re_view_spatial/src/view_2d.rs](crates/viewer/re_view_spatial/src/view_2d.rs)
- [crates/viewer/re_view_spatial/src/view_3d.rs](crates/viewer/re_view_spatial/src/view_3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/arrows2d.rs](crates/viewer/re_view_spatial/src/visualizers/arrows2d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/arrows3d.rs](crates/viewer/re_view_spatial/src/visualizers/arrows3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/assets3d.rs](crates/viewer/re_view_spatial/src/visualizers/assets3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/boxes2d.rs](crates/viewer/re_view_spatial/src/visualizers/boxes2d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/boxes3d.rs](crates/viewer/re_view_spatial/src/visualizers/boxes3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/cameras.rs](crates/viewer/re_view_spatial/src/visualizers/cameras.rs)
- [crates/viewer/re_view_spatial/src/visualizers/capsules3d.rs](crates/viewer/re_view_spatial/src/visualizers/capsules3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/depth_images.rs](crates/viewer/re_view_spatial/src/visualizers/depth_images.rs)
- [crates/viewer/re_view_spatial/src/visualizers/ellipsoids.rs](crates/viewer/re_view_spatial/src/visualizers/ellipsoids.rs)
- [crates/viewer/re_view_spatial/src/visualizers/images.rs](crates/viewer/re_view_spatial/src/visualizers/images.rs)
- [crates/viewer/re_view_spatial/src/visualizers/lines2d.rs](crates/viewer/re_view_spatial/src/visualizers/lines2d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/lines3d.rs](crates/viewer/re_view_spatial/src/visualizers/lines3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/meshes.rs](crates/viewer/re_view_spatial/src/visualizers/meshes.rs)
- [crates/viewer/re_view_spatial/src/visualizers/points2d.rs](crates/viewer/re_view_spatial/src/visualizers/points2d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/points3d.rs](crates/viewer/re_view_spatial/src/visualizers/points3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/segmentation_images.rs](crates/viewer/re_view_spatial/src/visualizers/segmentation_images.rs)
- [crates/viewer/re_view_spatial/src/visualizers/transform_axes_3d.rs](crates/viewer/re_view_spatial/src/visualizers/transform_axes_3d.rs)
- [crates/viewer/re_view_spatial/src/visualizers/utilities/entity_iterator.rs](crates/viewer/re_view_spatial/src/visualizers/utilities/entity_iterator.rs)
- [crates/viewer/re_view_spatial/src/visualizers/utilities/mod.rs](crates/viewer/re_view_spatial/src/visualizers/utilities/mod.rs)
- [crates/viewer/re_view_spatial/src/visualizers/utilities/textured_rect.rs](crates/viewer/re_view_spatial/src/visualizers/utilities/textured_rect.rs)
- [crates/viewer/re_view_spatial/src/visualizers/utilities/transform_retrieval.rs](crates/viewer/re_view_spatial/src/visualizers/utilities/transform_retrieval.rs)
- [crates/viewer/re_view_state_timeline/Cargo.toml](crates/viewer/re_view_state_timeline/Cargo.toml)
- [crates/viewer/re_view_state_timeline/src/data.rs](crates/viewer/re_view_state_timeline/src/data.rs)
- [crates/viewer/re_view_state_timeline/src/drop_handler.rs](crates/viewer/re_view_state_timeline/src/drop_handler.rs)
- [crates/viewer/re_view_state_timeline/src/lib.rs](crates/viewer/re_view_state_timeline/src/lib.rs)
- [crates/viewer/re_view_state_timeline/src/view_class.rs](crates/viewer/re_view_state_timeline/src/view_class.rs)
- [crates/viewer/re_view_state_timeline/src/visualizer.rs](crates/viewer/re_view_state_timeline/src/visualizer.rs)
- [crates/viewer/re_view_state_timeline/tests/basic.rs](crates/viewer/re_view_state_timeline/tests/basic.rs)
- [crates/viewer/re_view_state_timeline/tests/snapshots/help_view_state_timeline_view_mac.png](crates/viewer/re_view_state_timeline/tests/snapshots/help_view_state_timeline_view_mac.png)
- [crates/viewer/re_view_state_timeline/tests/snapshots/help_view_state_timeline_view_windows.png](crates/viewer/re_view_state_timeline/tests/snapshots/help_view_state_timeline_view_windows.png)
- [crates/viewer/re_view_state_timeline/tests/state_casting.rs](crates/viewer/re_view_state_timeline/tests/state_casting.rs)
- [crates/viewer/re_view_tensor/src/view_class.rs](crates/viewer/re_view_tensor/src/view_class.rs)
- [crates/viewer/re_view_tensor/src/visualizer_system.rs](crates/viewer/re_view_tensor/src/visualizer_system.rs)
- [crates/viewer/re_view_text_document/src/view_class.rs](crates/viewer/re_view_text_document/src/view_class.rs)
- [crates/viewer/re_view_text_log/src/view_class.rs](crates/viewer/re_view_text_log/src/view_class.rs)
- [crates/viewer/re_view_text_log/src/visualizer_system.rs](crates/viewer/re_view_text_log/src/visualizer_system.rs)
- [crates/viewer/re_view_time_series/src/fallbacks.rs](crates/viewer/re_view_time_series/src/fallbacks.rs)
- [crates/viewer/re_view_time_series/src/lib.rs](crates/viewer/re_view_time_series/src/lib.rs)
- [crates/viewer/re_view_time_series/src/line_visualizer_system.rs](crates/viewer/re_view_time_series/src/line_visualizer_system.rs)
- [crates/viewer/re_view_time_series/src/point_visualizer_system.rs](crates/viewer/re_view_time_series/src/point_visualizer_system.rs)
- [crates/viewer/re_view_time_series/src/series_query.rs](crates/viewer/re_view_time_series/src/series_query.rs)
- [crates/viewer/re_view_time_series/src/util.rs](crates/viewer/re_view_time_series/src/util.rs)
- [crates/viewer/re_view_time_series/src/view_class.rs](crates/viewer/re_view_time_series/src/view_class.rs)
- [crates/viewer/re_view_time_series/tests/automatic_mapping.rs](crates/viewer/re_view_time_series/tests/automatic_mapping.rs)
- [crates/viewer/re_view_time_series/tests/blueprint.rs](crates/viewer/re_view_time_series/tests/blueprint.rs)
- [crates/viewer/re_view_time_series/tests/snapshots/explicit_component_mapping.png](crates/viewer/re_view_time_series/tests/snapshots/explicit_component_mapping.png)
- [crates/viewer/re_view_time_series/tests/snapshots/explicit_component_mapping_nested.png](crates/viewer/re_view_time_series/tests/snapshots/explicit_component_mapping_nested.png)
- [crates/viewer/re_view_time_series/tests/snapshots/special_characters_in_entity_path.png](crates/viewer/re_view_time_series/tests/snapshots/special_characters_in_entity_path.png)
- [crates/viewer/re_viewer/src/screenshotter.rs](crates/viewer/re_viewer/src/screenshotter.rs)
- [crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.CoordinateFrame.snap](crates/viewer/re_viewer/tests/snapshots/all_component_fallbacks__arch_fallback_rerun.archetypes.CoordinateFrame.snap)
- [crates/viewer/re_viewer_context/Cargo.toml](crates/viewer/re_viewer_context/Cargo.toml)
- [crates/viewer/re_viewer_context/src/blueprint_helpers.rs](crates/viewer/re_viewer_context/src/blueprint_helpers.rs)
- [crates/viewer/re_viewer_context/src/collapsed_id.rs](crates/viewer/re_viewer_context/src/collapsed_id.rs)
- [crates/viewer/re_viewer_context/src/component_fallbacks.rs](crates/viewer/re_viewer_context/src/component_fallbacks.rs)
- [crates/viewer/re_viewer_context/src/component_ui_registry.rs](crates/viewer/re_viewer_context/src/component_ui_registry.rs)
- [crates/viewer/re_viewer_context/src/drag_and_drop.rs](crates/viewer/re_viewer_context/src/drag_and_drop.rs)
- [crates/viewer/re_viewer_context/src/item.rs](crates/viewer/re_viewer_context/src/item.rs)
- [crates/viewer/re_viewer_context/src/lib.rs](crates/viewer/re_viewer_context/src/lib.rs)
- [crates/viewer/re_viewer_context/src/query_context.rs](crates/viewer/re_viewer_context/src/query_context.rs)
- [crates/viewer/re_viewer_context/src/selection_state.rs](crates/viewer/re_viewer_context/src/selection_state.rs)
- [crates/viewer/re_viewer_context/src/typed_entity_collections.rs](crates/viewer/re_viewer_context/src/typed_entity_collections.rs)
- [crates/viewer/re_viewer_context/src/view/mod.rs](crates/viewer/re_viewer_context/src/view/mod.rs)
- [crates/viewer/re_viewer_context/src/view/system_execution_output.rs](crates/viewer/re_viewer_context/src/view/system_execution_output.rs)
- [crates/viewer/re_viewer_context/src/view/view_class.rs](crates/viewer/re_viewer_context/src/view/view_class.rs)
- [crates/viewer/re_viewer_context/src/view/view_class_registry.rs](crates/viewer/re_viewer_context/src/view/view_class_registry.rs)
- [crates/viewer/re_viewer_context/src/view/view_context.rs](crates/viewer/re_viewer_context/src/view/view_context.rs)
- [crates/viewer/re_viewer_context/src/view/view_query.rs](crates/viewer/re_viewer_context/src/view/view_query.rs)
- [crates/viewer/re_viewer_context/src/view/visualizer_entity_subscriber.rs](crates/viewer/re_viewer_context/src/view/visualizer_entity_subscriber.rs)
- [crates/viewer/re_viewer_context/src/view/visualizer_system.rs](crates/viewer/re_viewer_context/src/view/visualizer_system.rs)
- [crates/viewer/re_viewport/Cargo.toml](crates/viewer/re_viewport/Cargo.toml)
- [crates/viewer/re_viewport/src/lib.rs](crates/viewer/re_viewport/src/lib.rs)
- [crates/viewer/re_viewport/src/system_execution.rs](crates/viewer/re_viewport/src/system_execution.rs)
- [crates/viewer/re_viewport/src/view_loading_indicator.rs](crates/viewer/re_viewport/src/view_loading_indicator.rs)
- [crates/viewer/re_viewport/src/viewport_ui.rs](crates/viewer/re_viewport/src/viewport_ui.rs)
- [crates/viewer/re_viewport_blueprint/benches/data_query.rs](crates/viewer/re_viewport_blueprint/benches/data_query.rs)
- [crates/viewer/re_viewport_blueprint/src/container.rs](crates/viewer/re_viewport_blueprint/src/container.rs)
- [crates/viewer/re_viewport_blueprint/src/lib.rs](crates/viewer/re_viewport_blueprint/src/lib.rs)
- [crates/viewer/re_viewport_blueprint/src/view.rs](crates/viewer/re_viewport_blueprint/src/view.rs)
- [crates/viewer/re_viewport_blueprint/src/view_contents.rs](crates/viewer/re_viewport_blueprint/src/view_contents.rs)
- [crates/viewer/re_viewport_blueprint/src/view_properties.rs](crates/viewer/re_viewport_blueprint/src/view_properties.rs)
- [crates/viewer/re_viewport_blueprint/src/viewport_blueprint.rs](crates/viewer/re_viewport_blueprint/src/viewport_blueprint.rs)
- [docs/content/reference/types/archetypes/coordinate_frame.md](docs/content/reference/types/archetypes/coordinate_frame.md)
- [docs/content/reference/types/archetypes/geo_line_strings.md](docs/content/reference/types/archetypes/geo_line_strings.md)
- [docs/content/reference/types/archetypes/geo_points.md](docs/content/reference/types/archetypes/geo_points.md)
- [docs/content/reference/types/views/map_view.md](docs/content/reference/types/views/map_view.md)
- [examples/python/lidar/lidar/download_dataset.py](examples/python/lidar/lidar/download_dataset.py)
- [examples/python/nuscenes_dataset/README.md](examples/python/nuscenes_dataset/README.md)
- [examples/python/nuscenes_dataset/nuscenes_dataset/__main__.py](examples/python/nuscenes_dataset/nuscenes_dataset/__main__.py)
- [examples/python/nuscenes_dataset/nuscenes_dataset/download_dataset.py](examples/python/nuscenes_dataset/nuscenes_dataset/download_dataset.py)
- [examples/python/nuscenes_dataset/nuscenes_dataset/export_gps.py](examples/python/nuscenes_dataset/nuscenes_dataset/export_gps.py)
- [examples/python/openstreetmap_data/README.md](examples/python/openstreetmap_data/README.md)
- [examples/rust/custom_view/src/points3d_color_view.rs](examples/rust/custom_view/src/points3d_color_view.rs)
- [examples/rust/custom_view/src/points3d_color_visualizer.rs](examples/rust/custom_view/src/points3d_color_visualizer.rs)
- [rerun_cpp/src/rerun/archetypes/coordinate_frame.cpp](rerun_cpp/src/rerun/archetypes/coordinate_frame.cpp)
- [rerun_cpp/src/rerun/archetypes/coordinate_frame.hpp](rerun_cpp/src/rerun/archetypes/coordinate_frame.hpp)
- [rerun_cpp/src/rerun/archetypes/geo_line_strings.hpp](rerun_cpp/src/rerun/archetypes/geo_line_strings.hpp)
- [rerun_cpp/src/rerun/archetypes/geo_points.hpp](rerun_cpp/src/rerun/archetypes/geo_points.hpp)
- [rerun_py/rerun_sdk/rerun/archetypes/coordinate_frame.py](rerun_py/rerun_sdk/rerun/archetypes/coordinate_frame.py)
- [rerun_py/rerun_sdk/rerun/archetypes/geo_line_strings.py](rerun_py/rerun_sdk/rerun/archetypes/geo_line_strings.py)
- [rerun_py/rerun_sdk/rerun/archetypes/geo_points.py](rerun_py/rerun_sdk/rerun/archetypes/geo_points.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/map_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/map_view.py)
- [tests/rust/re_integration_test/tests/drop_component_to_state_timeline_view.rs](tests/rust/re_integration_test/tests/drop_component_to_state_timeline_view.rs)
- [tests/rust/re_integration_test/tests/snapshots/context_menu_multi_selection_08.png](tests/rust/re_integration_test/tests/snapshots/context_menu_multi_selection_08.png)
- [tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_1_initial.png](tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_1_initial.png)
- [tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_2_hover.png](tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_2_hover.png)
- [tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_3_after_drop.png](tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_3_after_drop.png)
- [tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_4_after_redrop.png](tests/rust/re_integration_test/tests/snapshots/drop_component_to_state_timeline_view_4_after_redrop.png)
- [tests/rust/re_integration_test/tests/snapshots/rrd_bw_compat_arkit_scenes.png](tests/rust/re_integration_test/tests/snapshots/rrd_bw_compat_arkit_scenes.png)
- [tests/rust/re_integration_test/tests/snapshots/rrd_bw_compat_nuscenes_dataset.png](tests/rust/re_integration_test/tests/snapshots/rrd_bw_compat_nuscenes_dataset.png)
- [tests/rust/re_integration_test/tests/snapshots/rrd_bw_compat_open_photogrammetry_format.png](tests/rust/re_integration_test/tests/snapshots/rrd_bw_compat_open_photogrammetry_format.png)
- [tests/rust/re_integration_test/tests/snapshots/series_count_exceeds_max.png](tests/rust/re_integration_test/tests/snapshots/series_count_exceeds_max.png)
- [tests/rust/re_integration_test/tests/snapshots/streams_context_single_select_5.png](tests/rust/re_integration_test/tests/snapshots/streams_context_single_select_5.png)
- [tests/rust/re_integration_test/tests/visualizer_instruction_errors_test.rs](tests/rust/re_integration_test/tests/visualizer_instruction_errors_test.rs)

</details>



## Purpose and Scope

This page documents the Rerun Viewer's **view system** and **UI panel architecture**. The view system defines how different data types are visualized (e.g., 3D scenes, time series plots, tables), while the UI panel system organizes the viewer's interface into functional areas (viewport, timeline, selection, blueprint). Together, these systems form the core of the Rerun Viewer's user interface.

For information about the overall viewer application structure and state management, see [Application Structure](5.1). For details on how view layouts are persisted and configured, see [Blueprint System](5.3).

---

## View System Overview

The Rerun Viewer uses a **plugin-based view system** where each view type implements the `ViewClass` trait. Views are registered in the `ViewClassRegistry` and can be dynamically created and configured. Each view is responsible for querying data, maintaining its own state, and rendering its visualization.

### ViewClass Trait and Registry

The `ViewClass` trait defines the interface that all view types must implement, including methods for registration, help UI, and creating view-specific state.

Title: View System Hierarchy
```mermaid
graph TB
    ViewClassTrait["ViewClass trait<br/>(re_viewer_context::ViewClass)"]
    ViewClassRegistry["ViewClassRegistry<br/>(re_viewer_context::ViewClassRegistry)"]
    
    SpatialView["re_view_spatial<br/>Spatial2DView/Spatial3DView"]
    TimeSeriesView["re_view_time_series<br/>TimeSeriesView"]
    GraphView["re_view_graph<br/>GraphView"]
    MapView["re_view_map<br/>MapView"]
    DataframeView["re_view_dataframe<br/>DataframeView"]
    
    ViewClassTrait --> ViewClassRegistry
    
    SpatialView -.implements.-> ViewClassTrait
    TimeSeriesView -.implements.-> ViewClassTrait
    GraphView -.implements.-> ViewClassTrait
    MapView -.implements.-> ViewClassTrait
    DataframeView -.implements.-> ViewClassTrait
    
    ViewClassRegistry --> SpatialView
    ViewClassRegistry --> TimeSeriesView
    ViewClassRegistry --> GraphView
    ViewClassRegistry --> MapView
    ViewClassRegistry --> DataframeView
```
Sources: [crates/viewer/re_viewer_context/src/view/view_class.rs:134-147](), [crates/viewer/re_view_time_series/src/view_class.rs:121-133](), [crates/viewer/re_view_spatial/src/view_3d.rs:43-46](), [crates/viewer/re_view_graph/src/view.rs:40-45]()

### View Lifecycle and Execution

Each frame, the viewer executes a multi-stage pipeline for each active view. This involves gathering visualizers, executing context systems, and finally rendering.

Title: View Execution Pipeline
```mermaid
sequenceDiagram
    participant ViewportUi as "re_viewport::ViewportUi"
    participant SystemExecution as "re_viewport::system_execution"
    participant VisualizerSystem as "re_viewer_context::VisualizerSystem"
    participant ViewClass as "re_viewer_context::ViewClass"
    
    ViewportUi->>SystemExecution: execute_systems_for_all_views()
    SystemExecution->>VisualizerSystem: execute() for all active visualizers
    SystemExecution-->>ViewportUi: SystemExecutionOutput
    ViewportUi->>ViewClass: ui() method called with output
```
Sources: [crates/viewer/re_viewport/src/viewport_ui.rs:91-98](), [crates/viewer/re_viewer_context/src/view/view_class.rs:134-147](), [crates/viewer/re_view_time_series/src/view_class.rs:164-173]()

---

## Core View Types

### Spatial Views (2D/3D)

The `Spatial2DView` and `Spatial3DView` render 2D and 3D scenes. They rely on the `TransformTreeContext` to handle the coordinate system hierarchy and `re_renderer` for high-performance graphics.

| Feature | Implementation |
|---------|----------------|
| Transforms | `re_tf::TransformForest` managed by `TransformTreeContext` |
| Video | `VideoAssetCache` and `VideoStreamCache` in `re_viewer_context` |
| Cameras | `CamerasVisualizer` for pinhole and projection handling |
| Eye/Camera | `Eye` struct handles 3D view-space (RUB: Right, Up, Back) |

Sources: [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:109-115](), [crates/viewer/re_view_spatial/src/visualizers/cameras.rs:27-30](), [crates/viewer/re_viewer_context/src/lib.rs:74-78](), [crates/viewer/re_view_spatial/src/eye.rs:22-31]()

### TimeSeries View

The `TimeSeriesView` displays scalar values over time. It registers `SeriesLinesSystem` and `SeriesPointsSystem` as its primary visualizers.

- **Implementation**: Uses `egui_plot` for the underlying charting engine [crates/viewer/re_view_time_series/src/view_class.rs:3-3]().
- **State**: `TimeSeriesViewState` tracks scalar ranges and `time_offset` to maintain precision for Unix timestamps [crates/viewer/re_view_time_series/src/view_class.rs:42-60]().
- **Visualizers**: `SeriesPointsSystem` builds `MeshDrawData` for scatter markers and `SeriesLinesSystem` for line segments [crates/viewer/re_view_time_series/src/point_visualizer_system.rs:172-185](), [crates/viewer/re_view_time_series/src/line_visualizer_system.rs:170-177]().

Sources: [crates/viewer/re_view_time_series/src/view_class.rs:42-70](), [crates/viewer/re_view_time_series/src/point_visualizer_system.rs:25-33]()

---

## UI Panel Architecture

The Viewer interface is divided into functional panels, each with a specific responsibility in the data exploration workflow.

### Time Panel

The **time panel** provides playback controls and timeline visualization. It features a **Data Density Graph** that shows the distribution of data points across time.

- **Data Density**: `DataDensityGraphPainter` calculates and renders histograms of data points per unit of time [crates/viewer/re_time_panel/src/data_density_graph.rs:39-46]().
- **Time Control**: `TimeControl` manages the current time, play state, and playback speed [crates/viewer/re_viewer_context/src/lib.rs:119-123]().
- **Subscribers**: Uses `PathRecursiveChunksPerTimelineStoreSubscriber` to efficiently track data presence across the hierarchy [crates/viewer/re_time_panel/src/time_panel.rs:178-182]().

Sources: [crates/viewer/re_time_panel/src/time_panel.rs:96-150](), [crates/viewer/re_time_panel/src/data_density_graph.rs:39-46](), [crates/viewer/re_time_panel/src/time_panel.rs:178-182]()

### Selection Panel

The **selection panel** is the primary inspector for the Viewer. It displays details for the currently selected `Item`.

- **Visualizer UI**: The `visualizer_ui` function allows users to see which visualizers are active for an entity and override their component values using a priority order: Override > Store > Default > Fallback [crates/viewer/re_selection_panel/src/visualizer_ui.rs:84-100]().
- **Components**: Displays component values and provides editing interfaces via the `ComponentUiRegistry` [crates/viewer/re_viewer_context/src/lib.rs:87-89]().
- **Breadcrumbs**: `item_heading_with_breadcrumbs` provides navigation context for the selected entity path [crates/viewer/re_selection_panel/src/selection_panel.rs:28-28]().

Sources: [crates/viewer/re_selection_panel/src/selection_panel.rs:42-48](), [crates/viewer/re_selection_panel/src/visualizer_ui.rs:44-50](), [crates/viewer/re_selection_panel/src/selection_panel.rs:125-136]()

---

## Visualizers and Rendering

Visualizers are the bridge between raw entity data and the view's display. They are registered per `ViewClass`.

### Data Flow for Rendering

1.  **Mapping**: `visualizers_for_entity` identifies which `VisualizerSystem` can handle the components present on an entity [crates/viewer/re_selection_panel/src/visualizer_ui.rs:33-42]().
2.  **Execution**: Visualizers query the `ChunkStore` (e.g., via `range_with_blueprint_resolved_data` in `SeriesPointsSystem`) [crates/viewer/re_view_time_series/src/point_visualizer_system.rs:6-6]().
3.  **Transformation**: The `TransformTreeContext` provides `target_from_source` matrices to move data into the view's coordinate space [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:109-115]().
4.  **Output**: Systems return `VisualizerExecutionOutput` containing draw primitives or plot data [crates/viewer/re_viewer_context/src/lib.rs:143-146]().

Sources: [crates/viewer/re_selection_panel/src/visualizer_ui.rs:33-42](), [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:109-115](), [crates/viewer/re_view_time_series/src/point_visualizer_system.rs:61-64]()

### Transform and TF System

Rerun uses a specialized transform system to handle hierarchical 2D and 3D data.

Title: Transform Data Flow
```mermaid
graph LR
    EntityDb["re_entity_db::EntityDb"]
    TransformForest["re_tf::TransformForest"]
    TransformTreeContext["re_view_spatial::TransformTreeContext"]
    VisualizerSystem["re_viewer_context::VisualizerSystem"]
    
    EntityDb -- "Logged Transforms" --> TransformForest
    TransformForest -- "Forest Update" --> TransformTreeContext
    TransformTreeContext -- "target_from_source" --> VisualizerSystem
```

- **TransformForest**: Stores the actual topology and resolved affine transforms using a tree structure [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:110-110]().
- **TransformTreeContext**: A per-frame cache that provides high-performance lookups for visualizers, resolving `TransformInfo` for specific entities [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:109-115]().
- **TransformInfo**: Contains the `target_from_source` affine transform and per-instance poses [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:27-51]().

Sources: [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:109-115](), [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:170-176](), [crates/viewer/re_view_spatial/src/contexts/transform_tree_context.rs:27-51]()

---

# Page: Blueprint System

# Blueprint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_sorbet/src/selectors.rs](crates/store/re_sorbet/src/selectors.rs)
- [crates/viewer/re_blueprint_tree/tests/blueprint_tree_tests.rs](crates/viewer/re_blueprint_tree/tests/blueprint_tree_tests.rs)
- [crates/viewer/re_blueprint_tree/tests/range_selection_test.rs](crates/viewer/re_blueprint_tree/tests/range_selection_test.rs)
- [crates/viewer/re_blueprint_tree/tests/view_structure_test.rs](crates/viewer/re_blueprint_tree/tests/view_structure_test.rs)
- [crates/viewer/re_chunk_store_ui/src/chunk_store_ui.rs](crates/viewer/re_chunk_store_ui/src/chunk_store_ui.rs)
- [crates/viewer/re_chunk_store_ui/src/chunk_ui.rs](crates/viewer/re_chunk_store_ui/src/chunk_ui.rs)
- [crates/viewer/re_component_ui/src/time_range.rs](crates/viewer/re_component_ui/src/time_range.rs)
- [crates/viewer/re_selection_panel/src/defaults_ui.rs](crates/viewer/re_selection_panel/src/defaults_ui.rs)
- [crates/viewer/re_selection_panel/src/visible_time_range_ui.rs](crates/viewer/re_selection_panel/src/visible_time_range_ui.rs)
- [crates/viewer/re_selection_panel/src/visualizer_ui.rs](crates/viewer/re_selection_panel/src/visualizer_ui.rs)
- [crates/viewer/re_test_viewport/src/lib.rs](crates/viewer/re_test_viewport/src/lib.rs)
- [crates/viewer/re_view/src/blueprint_resolved_results.rs](crates/viewer/re_view/src/blueprint_resolved_results.rs)
- [crates/viewer/re_view_dataframe/src/dataframe_ui.rs](crates/viewer/re_view_dataframe/src/dataframe_ui.rs)
- [crates/viewer/re_view_dataframe/src/view_query/blueprint.rs](crates/viewer/re_view_dataframe/src/view_query/blueprint.rs)
- [crates/viewer/re_view_dataframe/src/view_query/ui.rs](crates/viewer/re_view_dataframe/src/view_query/ui.rs)
- [crates/viewer/re_view_dataframe/tests/basic.rs](crates/viewer/re_view_dataframe/tests/basic.rs)
- [crates/viewer/re_view_dataframe/tests/snapshots/null_timeline.png](crates/viewer/re_view_dataframe/tests/snapshots/null_timeline.png)
- [crates/viewer/re_view_spatial/tests/annotations.rs](crates/viewer/re_view_spatial/tests/annotations.rs)
- [crates/viewer/re_view_spatial/tests/draw_order.rs](crates/viewer/re_view_spatial/tests/draw_order.rs)
- [crates/viewer/re_view_spatial/tests/pinhole_camera.rs](crates/viewer/re_view_spatial/tests/pinhole_camera.rs)
- [crates/viewer/re_view_spatial/tests/project_2d_and_3d.rs](crates/viewer/re_view_spatial/tests/project_2d_and_3d.rs)
- [crates/viewer/re_view_spatial/tests/snapshots/3d_in_2d.png](crates/viewer/re_view_spatial/tests/snapshots/3d_in_2d.png)
- [crates/viewer/re_view_spatial/tests/snapshots/draw_order.png](crates/viewer/re_view_spatial/tests/snapshots/draw_order.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_0.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_0.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_1.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_1.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_2.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_2.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_3.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_3.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_4.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_4.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_5.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_5.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_6.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_6.png)
- [crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_7.png](crates/viewer/re_view_spatial/tests/snapshots/transform_hierarchy_step_7.png)
- [crates/viewer/re_view_spatial/tests/transform_clamping.rs](crates/viewer/re_view_spatial/tests/transform_clamping.rs)
- [crates/viewer/re_view_spatial/tests/transform_hierarchy.rs](crates/viewer/re_view_spatial/tests/transform_hierarchy.rs)
- [crates/viewer/re_view_spatial/tests/visible_time_range.rs](crates/viewer/re_view_spatial/tests/visible_time_range.rs)
- [crates/viewer/re_view_time_series/tests/basic.rs](crates/viewer/re_view_time_series/tests/basic.rs)
- [crates/viewer/re_viewer/src/blueprint/validation_gen/mod.rs](crates/viewer/re_viewer/src/blueprint/validation_gen/mod.rs)
- [crates/viewer/re_viewer_context/src/blueprint_helpers.rs](crates/viewer/re_viewer_context/src/blueprint_helpers.rs)
- [crates/viewer/re_viewer_context/src/component_fallbacks.rs](crates/viewer/re_viewer_context/src/component_fallbacks.rs)
- [crates/viewer/re_viewer_context/src/component_ui_registry.rs](crates/viewer/re_viewer_context/src/component_ui_registry.rs)
- [crates/viewer/re_viewer_context/src/query_context.rs](crates/viewer/re_viewer_context/src/query_context.rs)
- [crates/viewer/re_viewer_context/src/view/view_class_registry.rs](crates/viewer/re_viewer_context/src/view/view_class_registry.rs)
- [crates/viewer/re_viewer_context/src/view/view_context.rs](crates/viewer/re_viewer_context/src/view/view_context.rs)
- [crates/viewer/re_viewer_context/src/view/view_query.rs](crates/viewer/re_viewer_context/src/view/view_query.rs)
- [crates/viewer/re_viewport_blueprint/benches/data_query.rs](crates/viewer/re_viewport_blueprint/benches/data_query.rs)
- [crates/viewer/re_viewport_blueprint/src/container.rs](crates/viewer/re_viewport_blueprint/src/container.rs)
- [crates/viewer/re_viewport_blueprint/src/lib.rs](crates/viewer/re_viewport_blueprint/src/lib.rs)
- [crates/viewer/re_viewport_blueprint/src/view.rs](crates/viewer/re_viewport_blueprint/src/view.rs)
- [crates/viewer/re_viewport_blueprint/src/view_contents.rs](crates/viewer/re_viewport_blueprint/src/view_contents.rs)
- [crates/viewer/re_viewport_blueprint/src/view_properties.rs](crates/viewer/re_viewport_blueprint/src/view_properties.rs)
- [crates/viewer/re_viewport_blueprint/src/viewport_blueprint.rs](crates/viewer/re_viewport_blueprint/src/viewport_blueprint.rs)
- [docs/snippets/all/views/bar_chart.py](docs/snippets/all/views/bar_chart.py)
- [docs/snippets/all/views/graph.py](docs/snippets/all/views/graph.py)
- [docs/snippets/all/views/tensor.py](docs/snippets/all/views/tensor.py)
- [docs/snippets/all/views/timeseries.py](docs/snippets/all/views/timeseries.py)
- [examples/python/blueprint/blueprint.py](examples/python/blueprint/blueprint.py)
- [rerun_cpp/src/rerun/blueprint/archetypes.hpp](rerun_cpp/src/rerun/blueprint/archetypes.hpp)
- [rerun_cpp/src/rerun/blueprint/archetypes/.gitattributes](rerun_cpp/src/rerun/blueprint/archetypes/.gitattributes)
- [rerun_cpp/src/rerun/blueprint/components.hpp](rerun_cpp/src/rerun/blueprint/components.hpp)
- [rerun_cpp/src/rerun/blueprint/components/.gitattributes](rerun_cpp/src/rerun/blueprint/components/.gitattributes)
- [rerun_py/rerun_sdk/rerun/blueprint/__init__.py](rerun_py/rerun_sdk/rerun/blueprint/__init__.py)
- [rerun_py/rerun_sdk/rerun/blueprint/api.py](rerun_py/rerun_sdk/rerun/blueprint/api.py)
- [rerun_py/rerun_sdk/rerun/blueprint/archetypes/.gitattributes](rerun_py/rerun_sdk/rerun/blueprint/archetypes/.gitattributes)
- [rerun_py/rerun_sdk/rerun/blueprint/archetypes/__init__.py](rerun_py/rerun_sdk/rerun/blueprint/archetypes/__init__.py)
- [rerun_py/rerun_sdk/rerun/blueprint/components/.gitattributes](rerun_py/rerun_sdk/rerun/blueprint/components/.gitattributes)
- [rerun_py/rerun_sdk/rerun/blueprint/components/__init__.py](rerun_py/rerun_sdk/rerun/blueprint/components/__init__.py)
- [rerun_py/rerun_sdk/rerun/blueprint/containers.py](rerun_py/rerun_sdk/rerun/blueprint/containers.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/bar_chart_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/bar_chart_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/spatial2d_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/spatial2d_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/spatial3d_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/spatial3d_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/tensor_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/tensor_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/text_document_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/text_document_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/text_log_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/text_log_view.py)
- [rerun_py/rerun_sdk/rerun/blueprint/views/time_series_view.py](rerun_py/rerun_sdk/rerun/blueprint/views/time_series_view.py)
- [tests/assets/rrd/snippets/views/bar_chart.rrd](tests/assets/rrd/snippets/views/bar_chart.rrd)
- [tests/python/blueprint/main.py](tests/python/blueprint/main.py)

</details>



The Blueprint System manages the persistence and configuration of the Rerun Viewer's layout, panel states, view properties, and other UI-related settings. It enables users to save customized viewer configurations and share them across sessions or with other users.

For information about the Viewer's application structure and state management, see [Application Structure](#5.1). For details on the view system and UI panels, see [View System and UI Panels](#5.2).

## Purpose and Scope

The blueprint system stores all viewer configuration as data in the same Arrow-based format used for recordings. This includes:
- **Viewport layout**: Container hierarchy (tabs, splits, grids of views).
- **View properties**: Space origins, display names, and visibility [crates/viewer/re_viewport_blueprint/src/view.rs:28-44]().
- **Panel states**: Expanded/collapsed states for the Blueprint, Selection, and Time panels [rerun_py/rerun_sdk/rerun/blueprint/api.py:25]().
- **Time control settings**: Play state, loop mode, and visible time ranges [rerun_py/rerun_sdk/rerun/blueprint/api.py:18-24]().

Blueprints are stored per-application using the `ApplicationId` as a key, allowing different recordings from the same application to share viewer configurations.

## Blueprint Storage Architecture

Blueprints are stored as `EntityDb` instances with `StoreKind::Blueprint`, using the same chunk-based storage as recordings. This unified approach means blueprint data benefits from the same querying, versioning, and serialization infrastructure.

### Blueprint Entity Hierarchy
The blueprint data is organized into a specific entity path hierarchy:

| Entity Path | Purpose | Key Components |
|-------------|---------|----------------|
| `blueprint/viewport` | Root of the viewport configuration | `RootContainer`, `AutoLayout`, `AutoViews` |
| `blueprint/viewport/container/*` | Layout containers (Tabs, Grids, etc.) | `ContainerKind`, `IncludedContent` |
| `blueprint/viewport/view/*` | Individual View configurations | `ViewBlueprint`, `ViewContents`, `Visible` |
| `blueprint/viewport/view/*/defaults` | Default values for components in a view | Variable based on visualizer [crates/viewer/re_viewport_blueprint/src/view.rs:54-56]() |
| `blueprint/panels/*` | UI Panel visibility states | `PanelState` |

Sources: [crates/viewer/re_viewport_blueprint/src/view.rs:28-56](), [rerun_py/rerun_sdk/rerun/blueprint/api.py:163-171](), [crates/viewer/re_viewport_blueprint/src/view_contents.rs:107-112]()

### Data Flow: From Store to UI
The `ViewportBlueprint` is the central struct representing the current state of the viewport. It is loaded from the blueprint database using a `LatestAtQuery` [crates/viewer/re_viewport_blueprint/src/view.rs:140-147]().

Title: Blueprint Loading and UI Synchronization
```mermaid
graph TD
    DB[("Blueprint EntityDb")]
    VBP["ViewportBlueprint::from_db"]
    VUI["ViewportUi::viewport_ui"]
    ET["egui_tiles::Tree"]
    CMD["ViewportCommand (Deferred)"]

    DB -->|"LatestAtQuery"| VBP
    VBP -->|"Constructs"| ET
    VBP -->|"Passed to"| VUI
    VUI -->|"User Interaction"| CMD
    CMD -->|"End of Frame"| DB
```
Sources: [crates/viewer/re_viewport_blueprint/src/view.rs:140-164](), [crates/viewer/re_viewport_blueprint/src/view_contents.rs:115-121]()

## Viewport and Containers

The viewport layout is a tree of `Contents`, which can be either a `View` or a `Container`.

### ViewBlueprint
The `ViewBlueprint` struct [crates/viewer/re_viewport_blueprint/src/view.rs:28-50]() tracks:
- `id`: Unique `ViewId`.
- `class_identifier`: The type of view (e.g., Spatial3D, TimeSeries).
- `space_origin`: The "anchor point" for all scene transforms in the view [crates/viewer/re_viewport_blueprint/src/view.rs:33-37]().
- `contents`: A `ViewContents` object managing entity filtering [crates/viewer/re_viewport_blueprint/src/view.rs:40]().
- `visible`: Visibility toggle in the UI [crates/viewer/re_viewport_blueprint/src/view.rs:43]().

### ViewContents
`ViewContents` defines which entities from the recording are visible in a specific view using a `ResolvedEntityPathFilter` [crates/viewer/re_viewport_blueprint/src/view_contents.rs:44-58](). It persists these filters as `QueryExpression` components in the blueprint store [crates/viewer/re_viewport_blueprint/src/view_contents.rs:127-130]().

Sources: [crates/viewer/re_viewport_blueprint/src/view.rs:28-50](), [crates/viewer/re_viewport_blueprint/src/view_contents.rs:44-58]()

## View Property and Visualizer Overrides

Blueprints allow fine-grained control over how specific entities are rendered within a view.

### ViewProperty
The `ViewProperty` utility handles querying blueprint-specific components for a view [crates/viewer/re_viewport_blueprint/src/view_properties.rs:36-52](). It manages fallbacks when a component is not explicitly set in the blueprint by consulting the `component_fallback_registry` [crates/viewer/re_viewport_blueprint/src/view_properties.rs:174-188]().

### Visualizer Instructions
The system supports overriding which visualizers are active for an entity. `ViewContents::base_override_path_for_entity` computes the path in the blueprint store where these overrides are persisted [crates/viewer/re_viewport_blueprint/src/view_contents.rs:107-112](). 

The `visualizer_ui` in the Selection Panel allows users to:
- Add or remove visualizers for a specific entity [crates/viewer/re_selection_panel/src/visualizer_ui.rs:69-82]().
- Manage `ActiveVisualizers` archetypes [crates/viewer/re_selection_panel/src/visualizer_ui.rs:135-137]().
- View component values resolved from overrides, the data store, or fallbacks [crates/viewer/re_selection_panel/src/visualizer_ui.rs:92-100]().

Sources: [crates/viewer/re_viewport_blueprint/src/view_properties.rs:36-110](), [crates/viewer/re_selection_panel/src/visualizer_ui.rs:33-145]()

## Python Blueprint API

The Python SDK provides a high-level API to define blueprints programmatically. This API mirrors the internal archetype structure but offers ergonomic helpers like `rrb.Vertical` or `rrb.Spatial3DView`.

### API Classes and Archetypes
- `rerun.blueprint.api.Blueprint`: The top-level container for a full layout [rerun_py/rerun_sdk/rerun/blueprint/api.py:150]().
- `rerun.blueprint.api.View`: Base class for all view types [rerun_py/rerun_sdk/rerun/blueprint/api.py:42-57]().
- `rerun.blueprint.archetypes.ViewportBlueprint`: The low-level archetype used to log viewport-wide settings [rerun_py/rerun_sdk/rerun/blueprint/api.py:21]().

Title: Python Blueprint API to Blueprint Archetypes
```mermaid
graph LR
    subgraph "Natural Language / Python API"
        PyBP["rerun.blueprint.api.Blueprint"]
        PyView["rerun.blueprint.api.View"]
        PyCont["rerun.blueprint.containers.Horizontal"]
    end

    subgraph "Code Entity Space (Archetypes)"
        ArchVBP["blueprint_archetypes.ViewportBlueprint"]
        ArchVB["blueprint_archetypes.ViewBlueprint"]
        ArchCB["blueprint_archetypes.ContainerBlueprint"]
        ArchVC["blueprint_archetypes.ViewContents"]
    end

    PyBP -->|"_log_to_stream"| ArchVBP
    PyView -->|"_log_to_stream"| ArchVB
    PyView -->|"_log_to_stream"| ArchVC
    PyCont -->|"_log_to_stream"| ArchCB
```
Sources: [rerun_py/rerun_sdk/rerun/blueprint/api.py:152-171](), [rerun_py/rerun_sdk/rerun/blueprint/api.py:12-24]()

## View Execution and Querying

The blueprint determines which views are active and what data they query.

1. **Blueprint Resolution**: `ViewBlueprint::try_from_db` loads the view configuration from the blueprint database [crates/viewer/re_viewport_blueprint/src/view.rs:140-150]().
2. **Data Querying**: `ViewContents` resolves the `EntityPathFilter` to determine which entities match the view's query [crates/viewer/re_viewport_blueprint/src/view_contents.rs:143-144]().
3. **Visualizer Resolution**: The `visualizers_for_entity` function identifies which visualizers can render a given entity based on its components [crates/viewer/re_selection_panel/src/visualizer_ui.rs:33-42]().
4. **Time Range**: `visible_time_range_ui_for_view` handles the resolution of time ranges for the view's query [crates/viewer/re_selection_panel/src/visible_time_range_ui.rs:18-24]().

Title: View Execution and Visualizer Data Flow
```mermaid
graph TD
    VBP["ViewBlueprint"]
    VCON["ViewContents"]
    EPF["ResolvedEntityPathFilter"]
    VSR["VisualizerSystem"]
    DQT["DataResultTree"]

    VBP -->|"contains"| VCON
    VCON -->|"resolves to"| EPF
    EPF -->|"filters EntityTree into"| DQT
    DQT -->|"passed to"| VSR
    VSR -->|"queries EntityDb"| Data[("Recording Data")]
```
Sources: [crates/viewer/re_viewport_blueprint/src/view.rs:140-173](), [crates/viewer/re_viewport_blueprint/src/view_contents.rs:34-42](), [crates/viewer/re_selection_panel/src/visualizer_ui.rs:33-42]()

## Blueprint Archetypes

The system relies on several core archetypes defined in `re_sdk_types`:

| Archetype | Description |
|-----------|-------------|
| `ViewportBlueprint` | Controls global viewport settings (root container, maximized view) [rerun_py/rerun_sdk/rerun/blueprint/api.py:21](). |
| `ViewBlueprint` | Defines a single view's class and origin [crates/viewer/re_viewport_blueprint/src/view.rs:28-50](). |
| `ViewContents` | A query expression (glob) defining which entities are included in a view [crates/viewer/re_viewport_blueprint/src/view_contents.rs:44-58](). |
| `VisibleTimeRanges` | Controls the time range used to display data in a view or for a specific entity [crates/viewer/re_selection_panel/src/visible_time_range_ui.rs:7-9](). |
| `ActiveVisualizers` | List of visualizers explicitly enabled for an entity [crates/viewer/re_selection_panel/src/visualizer_ui.rs:11](). |

Sources: [crates/viewer/re_viewport_blueprint/src/view.rs:28-50](), [crates/viewer/re_viewport_blueprint/src/view_contents.rs:44-58](), [crates/viewer/re_selection_panel/src/visible_time_range_ui.rs:7-9]()

---

# Page: Rendering Engine

# Rendering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_types_core/src/result.rs](crates/store/re_types_core/src/result.rs)
- [crates/utils/re_rvl/src/lib.rs](crates/utils/re_rvl/src/lib.rs)
- [crates/utils/re_span/src/lib.rs](crates/utils/re_span/src/lib.rs)
- [crates/utils/re_video/Cargo.toml](crates/utils/re_video/Cargo.toml)
- [crates/utils/re_video/benches/video_load_bench.rs](crates/utils/re_video/benches/video_load_bench.rs)
- [crates/utils/re_video/examples/frames.rs](crates/utils/re_video/examples/frames.rs)
- [crates/utils/re_video/src/decode/av1.rs](crates/utils/re_video/src/decode/av1.rs)
- [crates/utils/re_video/src/decode/image_decoder.rs](crates/utils/re_video/src/decode/image_decoder.rs)
- [crates/utils/re_video/src/decode/mod.rs](crates/utils/re_video/src/decode/mod.rs)
- [crates/utils/re_video/src/decode/rvl_decoder.rs](crates/utils/re_video/src/decode/rvl_decoder.rs)
- [crates/utils/re_video/src/decode/sync_decoder.rs](crates/utils/re_video/src/decode/sync_decoder.rs)
- [crates/utils/re_video/src/decode/sync_decoder_wrapper_native.rs](crates/utils/re_video/src/decode/sync_decoder_wrapper_native.rs)
- [crates/utils/re_video/src/decode/sync_decoder_wrapper_wasm.rs](crates/utils/re_video/src/decode/sync_decoder_wrapper_wasm.rs)
- [crates/utils/re_video/src/decode/web_image_decoder.rs](crates/utils/re_video/src/decode/web_image_decoder.rs)
- [crates/utils/re_video/src/decode/webcodecs.rs](crates/utils/re_video/src/decode/webcodecs.rs)
- [crates/utils/re_video/src/demux/mod.rs](crates/utils/re_video/src/demux/mod.rs)
- [crates/utils/re_video/src/demux/mp4.rs](crates/utils/re_video/src/demux/mp4.rs)
- [crates/utils/re_video/src/gop_detection.rs](crates/utils/re_video/src/gop_detection.rs)
- [crates/utils/re_video/src/lib.rs](crates/utils/re_video/src/lib.rs)
- [crates/utils/re_video/src/player/mod.rs](crates/utils/re_video/src/player/mod.rs)
- [crates/utils/re_video/src/stable_index_deque.rs](crates/utils/re_video/src/stable_index_deque.rs)
- [crates/viewer/re_data_ui/src/image_ui.rs](crates/viewer/re_data_ui/src/image_ui.rs)
- [crates/viewer/re_data_ui/src/video_ui.rs](crates/viewer/re_data_ui/src/video_ui.rs)
- [crates/viewer/re_dataframe_ui/src/grid_view.rs](crates/viewer/re_dataframe_ui/src/grid_view.rs)
- [crates/viewer/re_dataframe_ui/src/preview_renderer.rs](crates/viewer/re_dataframe_ui/src/preview_renderer.rs)
- [crates/viewer/re_renderer/shader/conversions/yuv_converter.wgsl](crates/viewer/re_renderer/shader/conversions/yuv_converter.wgsl)
- [crates/viewer/re_renderer/src/allocator/cpu_write_gpu_read_belt.rs](crates/viewer/re_renderer/src/allocator/cpu_write_gpu_read_belt.rs)
- [crates/viewer/re_renderer/src/allocator/gpu_readback_belt.rs](crates/viewer/re_renderer/src/allocator/gpu_readback_belt.rs)
- [crates/viewer/re_renderer/src/context.rs](crates/viewer/re_renderer/src/context.rs)
- [crates/viewer/re_renderer/src/context_test.rs](crates/viewer/re_renderer/src/context_test.rs)
- [crates/viewer/re_renderer/src/device_caps.rs](crates/viewer/re_renderer/src/device_caps.rs)
- [crates/viewer/re_renderer/src/draw_phases/outlines.rs](crates/viewer/re_renderer/src/draw_phases/outlines.rs)
- [crates/viewer/re_renderer/src/draw_phases/picking_layer.rs](crates/viewer/re_renderer/src/draw_phases/picking_layer.rs)
- [crates/viewer/re_renderer/src/draw_phases/screenshot.rs](crates/viewer/re_renderer/src/draw_phases/screenshot.rs)
- [crates/viewer/re_renderer/src/error_handling/error_tracker.rs](crates/viewer/re_renderer/src/error_handling/error_tracker.rs)
- [crates/viewer/re_renderer/src/error_handling/wgpu_core_error.rs](crates/viewer/re_renderer/src/error_handling/wgpu_core_error.rs)
- [crates/viewer/re_renderer/src/importer/cpu_model.rs](crates/viewer/re_renderer/src/importer/cpu_model.rs)
- [crates/viewer/re_renderer/src/importer/dae.rs](crates/viewer/re_renderer/src/importer/dae.rs)
- [crates/viewer/re_renderer/src/importer/gltf.rs](crates/viewer/re_renderer/src/importer/gltf.rs)
- [crates/viewer/re_renderer/src/importer/mod.rs](crates/viewer/re_renderer/src/importer/mod.rs)
- [crates/viewer/re_renderer/src/importer/obj.rs](crates/viewer/re_renderer/src/importer/obj.rs)
- [crates/viewer/re_renderer/src/importer/stl.rs](crates/viewer/re_renderer/src/importer/stl.rs)
- [crates/viewer/re_renderer/src/lib.rs](crates/viewer/re_renderer/src/lib.rs)
- [crates/viewer/re_renderer/src/mesh.rs](crates/viewer/re_renderer/src/mesh.rs)
- [crates/viewer/re_renderer/src/point_cloud_builder.rs](crates/viewer/re_renderer/src/point_cloud_builder.rs)
- [crates/viewer/re_renderer/src/renderer/compositor.rs](crates/viewer/re_renderer/src/renderer/compositor.rs)
- [crates/viewer/re_renderer/src/renderer/debug_overlay.rs](crates/viewer/re_renderer/src/renderer/debug_overlay.rs)
- [crates/viewer/re_renderer/src/renderer/depth_cloud.rs](crates/viewer/re_renderer/src/renderer/depth_cloud.rs)
- [crates/viewer/re_renderer/src/renderer/lines.rs](crates/viewer/re_renderer/src/renderer/lines.rs)
- [crates/viewer/re_renderer/src/renderer/mesh_renderer.rs](crates/viewer/re_renderer/src/renderer/mesh_renderer.rs)
- [crates/viewer/re_renderer/src/renderer/point_cloud.rs](crates/viewer/re_renderer/src/renderer/point_cloud.rs)
- [crates/viewer/re_renderer/src/renderer/rectangles.rs](crates/viewer/re_renderer/src/renderer/rectangles.rs)
- [crates/viewer/re_renderer/src/resource_managers/image_data_to_texture.rs](crates/viewer/re_renderer/src/resource_managers/image_data_to_texture.rs)
- [crates/viewer/re_renderer/src/resource_managers/mod.rs](crates/viewer/re_renderer/src/resource_managers/mod.rs)
- [crates/viewer/re_renderer/src/resource_managers/texture_manager.rs](crates/viewer/re_renderer/src/resource_managers/texture_manager.rs)
- [crates/viewer/re_renderer/src/resource_managers/yuv_converter.rs](crates/viewer/re_renderer/src/resource_managers/yuv_converter.rs)
- [crates/viewer/re_renderer/src/texture_readback.rs](crates/viewer/re_renderer/src/texture_readback.rs)
- [crates/viewer/re_renderer/src/video/chunk_decoder.rs](crates/viewer/re_renderer/src/video/chunk_decoder.rs)
- [crates/viewer/re_renderer/src/video/mod.rs](crates/viewer/re_renderer/src/video/mod.rs)
- [crates/viewer/re_renderer/src/view_builder.rs](crates/viewer/re_renderer/src/view_builder.rs)
- [crates/viewer/re_renderer/src/wgpu_resources/bind_group_pool.rs](crates/viewer/re_renderer/src/wgpu_resources/bind_group_pool.rs)
- [crates/viewer/re_renderer/src/wgpu_resources/buffer_pool.rs](crates/viewer/re_renderer/src/wgpu_resources/buffer_pool.rs)
- [crates/viewer/re_renderer/src/wgpu_resources/pipeline_layout_pool.rs](crates/viewer/re_renderer/src/wgpu_resources/pipeline_layout_pool.rs)
- [crates/viewer/re_renderer/src/wgpu_resources/render_pipeline_pool.rs](crates/viewer/re_renderer/src/wgpu_resources/render_pipeline_pool.rs)
- [crates/viewer/re_renderer_examples/framework.rs](crates/viewer/re_renderer_examples/framework.rs)
- [crates/viewer/re_ui/Cargo.toml](crates/viewer/re_ui/Cargo.toml)
- [crates/viewer/re_ui/data/dark_theme.ron](crates/viewer/re_ui/data/dark_theme.ron)
- [crates/viewer/re_ui/data/light_theme.ron](crates/viewer/re_ui/data/light_theme.ron)
- [crates/viewer/re_ui/examples/re_ui_example/main.rs](crates/viewer/re_ui/examples/re_ui_example/main.rs)
- [crates/viewer/re_ui/src/context_ext.rs](crates/viewer/re_ui/src/context_ext.rs)
- [crates/viewer/re_ui/src/design_tokens.rs](crates/viewer/re_ui/src/design_tokens.rs)
- [crates/viewer/re_ui/src/egui_ext/mod.rs](crates/viewer/re_ui/src/egui_ext/mod.rs)
- [crates/viewer/re_ui/src/icons.rs](crates/viewer/re_ui/src/icons.rs)
- [crates/viewer/re_ui/src/lib.rs](crates/viewer/re_ui/src/lib.rs)
- [crates/viewer/re_ui/src/ui_ext.rs](crates/viewer/re_ui/src/ui_ext.rs)
- [crates/viewer/re_view_spatial/src/mesh_loader.rs](crates/viewer/re_view_spatial/src/mesh_loader.rs)
- [crates/viewer/re_view_spatial/src/picking.rs](crates/viewer/re_view_spatial/src/picking.rs)
- [crates/viewer/re_view_spatial/src/proc_mesh.rs](crates/viewer/re_view_spatial/src/proc_mesh.rs)
- [crates/viewer/re_view_spatial/src/visualizers/video/mod.rs](crates/viewer/re_view_spatial/src/visualizers/video/mod.rs)
- [crates/viewer/re_view_spatial/src/visualizers/video/video_frame_reference.rs](crates/viewer/re_view_spatial/src/visualizers/video/video_frame_reference.rs)
- [crates/viewer/re_view_spatial/src/visualizers/video/video_stream.rs](crates/viewer/re_view_spatial/src/visualizers/video/video_stream.rs)
- [crates/viewer/re_view_spatial/tests/dae_mesh.rs](crates/viewer/re_view_spatial/tests/dae_mesh.rs)
- [crates/viewer/re_view_spatial/tests/snapshots/dae_mesh_import.png](crates/viewer/re_view_spatial/tests/snapshots/dae_mesh_import.png)
- [crates/viewer/re_view_spatial/tests/snapshots/dae_multi_triangle_groups.png](crates/viewer/re_view_spatial/tests/snapshots/dae_multi_triangle_groups.png)
- [crates/viewer/re_viewer/src/texture_readback.rs](crates/viewer/re_viewer/src/texture_readback.rs)
- [crates/viewer/re_viewer/tests/time_control_blueprint_test.rs](crates/viewer/re_viewer/tests/time_control_blueprint_test.rs)
- [crates/viewer/re_viewer_context/src/cache/image_decode_cache.rs](crates/viewer/re_viewer_context/src/cache/image_decode_cache.rs)
- [crates/viewer/re_viewer_context/src/cache/image_histogram_cache.rs](crates/viewer/re_viewer_context/src/cache/image_histogram_cache.rs)
- [crates/viewer/re_viewer_context/src/cache/image_stats_cache.rs](crates/viewer/re_viewer_context/src/cache/image_stats_cache.rs)
- [crates/viewer/re_viewer_context/src/cache/mod.rs](crates/viewer/re_viewer_context/src/cache/mod.rs)
- [crates/viewer/re_viewer_context/src/cache/tensor_stats_cache.rs](crates/viewer/re_viewer_context/src/cache/tensor_stats_cache.rs)
- [crates/viewer/re_viewer_context/src/cache/video_asset_cache.rs](crates/viewer/re_viewer_context/src/cache/video_asset_cache.rs)
- [crates/viewer/re_viewer_context/src/cache/video_stream_cache.rs](crates/viewer/re_viewer_context/src/cache/video_stream_cache.rs)
- [crates/viewer/re_viewer_context/src/cache/video_stream_cache/test_player/mod.rs](crates/viewer/re_viewer_context/src/cache/video_stream_cache/test_player/mod.rs)
- [crates/viewer/re_viewer_context/src/gpu_bridge/image_to_gpu.rs](crates/viewer/re_viewer_context/src/gpu_bridge/image_to_gpu.rs)
- [crates/viewer/re_viewer_context/src/image_info.rs](crates/viewer/re_viewer_context/src/image_info.rs)
- [crates/viewer/re_viewer_context/src/time_control/command.rs](crates/viewer/re_viewer_context/src/time_control/command.rs)
- [crates/viewer/re_viewer_context/src/time_control/mod.rs](crates/viewer/re_viewer_context/src/time_control/mod.rs)
- [crates/viewer/re_viewer_context/src/view/view_states.rs](crates/viewer/re_viewer_context/src/view/view_states.rs)
- [docs/snippets/all/concepts/explicit_recording.py](docs/snippets/all/concepts/explicit_recording.py)
- [rerun_py/tests/unit/test_asset3d.py](rerun_py/tests/unit/test_asset3d.py)
- [tests/assets/mesh/box.dae](tests/assets/mesh/box.dae)
- [tests/assets/mesh/cube.glb](tests/assets/mesh/cube.glb)
- [tests/assets/mesh/multi_triangle_groups.dae](tests/assets/mesh/multi_triangle_groups.dae)
- [tests/python/gil_stress/main.py](tests/python/gil_stress/main.py)

</details>



The `re_renderer` crate is a high-performance, cross-platform rendering engine built on top of `wgpu`. It is designed to handle the visualization needs of the Rerun Viewer, supporting both native (Vulkan, Metal, DX12) and WebAssembly (WebGPU, WebGL2) targets [crates/viewer/re_renderer/src/lib.rs:1-5]().

## Core Architecture

The engine is built around a "stateless" recording API where visualizers describe what to draw for a single frame, and the engine handles resource pooling, draw call bundling, and sorting.

### RenderContext
The `RenderContext` is the central owner of all long-lived GPU resources, including the `wgpu::Device`, `wgpu::Queue`, and various resource pools [crates/viewer/re_renderer/src/context.rs:93-133](). It manages:
*   **Resource Pools**: Caching of bind groups, pipelines, and buffers to avoid per-frame allocations [crates/viewer/re_renderer/src/context.rs:132-132]().
*   **Renderers**: A collection of specialized `Renderer` implementations (e.g., `MeshRenderer`, `PointCloudRenderer`) created lazily via `Renderers::get_or_create` [crates/viewer/re_renderer/src/context.rs:135-141](), [crates/viewer/re_renderer/src/context.rs:189-192]().
*   **Global Bindings**: A global UBO (Uniform Buffer Object) managed by `GlobalBindings`, always bound to slot 0 for all shaders, containing frame constants like time and camera matrices [crates/viewer/re_renderer/src/context.rs:101-103]().

### ViewBuilder
The `ViewBuilder` is the primary interface for recording a frame. Each `ViewBuilder` represents a rectangular screen area that is composited into the target surface via `ViewBuilder::composite` [crates/viewer/re_renderer/src/lib.rs:11-13](). It manages the lifecycle of a single view, including camera projection (Perspective or Orthographic) and specialized processors like outlines and picking [crates/viewer/re_renderer/src/view_builder.rs:27-37](), [crates/viewer/re_renderer/src/view_builder.rs:87-115]().

### System Flow: From View to GPU
The following diagram illustrates the relationship between high-level view construction and the internal rendering entities.

Title: View Construction Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Spatial View"]
        B["Draw Call"]
        C["Global Constants"]
    end

    subgraph "Code Entity Space"
        A --> VB["ViewBuilder"]
        VB --> DPM["DrawPhaseManager"]
        VB --> G0["GlobalBindings: FrameUniformBuffer"]
        
        B --> DD["DrawData"]
        DD --> R["Renderer"]
        R --> RP["GpuRenderPipelinePool"]
        
        VB --> TARGET["main_target_msaa: GpuTexture"]
    end
```
Sources: [crates/viewer/re_renderer/src/view_builder.rs:27-53](), [crates/viewer/re_renderer/src/context.rs:101-103](), [crates/viewer/re_renderer/src/renderer/mod.rs:13-17](), [crates/viewer/re_renderer/src/lib.rs:11-17]()

## Draw Phases and Sorting

To optimize rendering, `re_renderer` categorizes draw calls into `DrawPhase`s. This allows for efficient state grouping and correct transparency handling [crates/viewer/re_renderer/src/lib.rs:21-24]().

| Phase | Description | Sorting Strategy |
|---|---|---|
| `Opaque` | Standard solid geometry. | Front-to-back (depth testing). |
| `Transparent` | Alpha-blended geometry. | Back-to-front (facilitates blending). |
| `OutlineMask` | Objects contributing to selection outlines. | Grouped by object ID. |
| `Picking` | Rendering to a hidden buffer for mouse interaction. | Internal ID encoding via `PickingLayerProcessor`. |

Sources: [crates/viewer/re_renderer/src/draw_phases/mod.rs:21-28](), [crates/viewer/re_renderer/src/lib.rs:21-24](), [crates/viewer/re_renderer/src/draw_phases/picking_layer.rs:1-10]()

## Resource Management

### Resource Pools
`re_renderer` uses a pooling strategy for `wgpu` resources to minimize the overhead of creating and destroying objects. The `WgpuResourcePools` struct contains pools for:
*   `GpuBindGroupPool`
*   `GpuRenderPipelinePool`
*   `GpuShaderModulePool`
*   `GpuBufferPool`
*   `GpuTexturePool` [crates/viewer/re_renderer/src/wgpu_resources/texture_pool.rs:1-10]()

Sources: [crates/viewer/re_renderer/src/wgpu_resources/mod.rs:110-116](), [crates/viewer/re_renderer/src/context.rs:132-132]()

### Memory Belts
For efficient CPU-to-GPU data transfer, the engine uses "belts":
*   **`CpuWriteGpuReadBelt`**: Sub-allocates staging buffers for uploading vertex data, transforms, or textures [crates/viewer/re_renderer/src/allocator/cpu_write_gpu_read_belt.rs:55-67]().
*   **`GpuReadbackBelt`**: Manages buffers for reading data back from the GPU (e.g., for screenshots or picking) [crates/viewer/re_renderer/src/context.rs:110-110]().

## Specialized Rendering Paths

### Mesh Rendering
The `MeshRenderer` uses instancing to draw multiple instances of the same `GpuMesh` in a single draw call. Instance-specific data (transforms, tints, picking IDs) is stored in a vertex buffer with `VertexStepMode::Instance` [crates/viewer/re_renderer/src/renderer/mesh_renderer.rs:3-5]().

Title: Mesh Rendering Architecture
```mermaid
graph LR
    subgraph "Input Data"
        INST["GpuMeshInstance"]
        MESH["GpuMesh"]
    end

    subgraph "MeshRenderer Internals"
        MK["BatchKey"]
        MB["MeshBatch"]
        ID["InstanceData"]
    end

    INST --> MK
    MESH --> MB
    MK --> MB
    MB --> ID
    ID --> WGPU["wgpu::RenderPass::draw_indexed_indirect"]
```
Sources: [crates/viewer/re_renderer/src/renderer/mesh_renderer.rs:39-56](), [crates/viewer/re_renderer/src/renderer/mesh_renderer.rs:142-162](), [crates/viewer/re_renderer/src/renderer/mesh_renderer.rs:180-184]()

### Image and Rectangle Rendering
The `RectangleRenderer` handles textured 2D rectangles, including images and video frames [crates/viewer/re_renderer/src/renderer/rectangles.rs:1-12]().
*   **`ColormappedTexture`**: Describes how a texture's raw data (e.g., single-channel depth or multi-channel RGBA) is mapped to colors using a `ColorMapper` [crates/viewer/re_renderer/src/renderer/rectangles.rs:75-109]().
*   **Shader Decoding**: Supports on-the-fly decoding in the shader, such as BGR to RGB conversion [crates/viewer/re_renderer/src/renderer/rectangles.rs:51-55]().
*   **Alpha Handling**: Supports Opaque, Separate (unmultiplied), and Premultiplied alpha modes [crates/viewer/re_renderer/src/renderer/rectangles.rs:58-72]().

### Video Rendering and YUV Conversion
Video rendering is handled by the `re_renderer::video::Video` system, which manages asynchronous decoding into GPU textures [crates/viewer/re_renderer/src/video/mod.rs:88-95]().

*   **`VideoPlayer`**: Wraps the `re_video::player::VideoPlayer` to output `VideoTexture` objects [crates/viewer/re_renderer/src/video/mod.rs:14-15]().
*   **`YuvConverter`**: Performs hardware-accelerated YUV to RGBA conversion using WGSL shaders [crates/viewer/re_renderer/src/resource_managers/yuv_converter.rs:41-45](). It supports various pixel layouts such as `Y_U_V420` and `Y400` [crates/viewer/re_renderer/src/resource_managers/yuv_converter.rs:91-109]().
*   **Wasm Path**: On WebAssembly, the engine utilizes `web_sys::VideoFrame` and `copy_external_image_to_texture` for zero-copy uploads when possible [crates/viewer/re_renderer/src/video/chunk_decoder.rs:134-186]().
*   **Native Path**: On native platforms, decoded frames are uploaded to the GPU via `transfer_image_data_to_texture` [crates/viewer/re_renderer/src/video/chunk_decoder.rs:188-196]().

Title: Video Decoding and Texture Flow
```mermaid
graph TD
    subgraph "Data Storage"
        CHUNK["re_chunk: Video Samples"]
    end

    subgraph "Cache Layer"
        VSC["VideoStreamCache"]
        PVS["PlayableVideoStream"]
    end

    subgraph "Rendering Logic"
        RV["re_renderer::video::Video"]
        VP["VideoPlayer"]
        VT["VideoTexture"]
        YUV["YuvConverter"]
    end

    CHUNK --> VSC
    VSC --> PVS
    PVS --> RV
    RV --> VP
    VP --> VT
    VT --> YUV
    YUV --> RECT["RectangleRenderer"]
```
Sources: [crates/viewer/re_viewer_context/src/cache/video_stream_cache.rs:31-34](), [crates/viewer/re_renderer/src/video/mod.rs:88-95](), [crates/viewer/re_renderer/src/video/chunk_decoder.rs:8-12](), [crates/viewer/re_renderer/src/resource_managers/yuv_converter.rs:41-45]()

## Platform Support

### Native vs. WebAssembly
The engine distinguishes between different `DeviceCapabilityTier`s to handle platform-specific limitations [crates/viewer/re_renderer/src/device_caps.rs:13-29]():
*   **`Limited`**: Targeted at WebGL and older OpenGL drivers. Disables features like MSAA texture sampling and depth readback [crates/viewer/re_renderer/src/device_caps.rs:42-57]().
*   **`FullWebGpuSupport`**: Targeted at modern APIs (Vulkan, Metal, WebGPU). Supports full feature sets [crates/viewer/re_renderer/src/device_caps.rs:35-35]().

### Shader Management
Shaders are written in WGSL. In development, they can be loaded from disk for hot-reloading if the `load_shaders_from_disk` feature is enabled [crates/viewer/re_renderer/src/lib.rs:127-130](). For releases, they are bundled into the binary via `workspace_shaders.rs` [crates/viewer/re_renderer/src/lib.rs:67-70]().

Sources: [crates/viewer/re_renderer/src/context.rs:1-15](), [crates/viewer/re_renderer/src/view_builder.rs:27-53](), [crates/viewer/re_renderer/src/renderer/rectangles.rs:1-109](), [crates/viewer/re_renderer/src/device_caps.rs:1-29](), [crates/viewer/re_renderer/src/video/mod.rs:1-103]().

---

# Page: Development and Build System

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/contrib_checks.yml](.github/workflows/contrib_checks.yml)
- [.github/workflows/contrib_rerun_py.yml](.github/workflows/contrib_rerun_py.yml)
- [.github/workflows/labels.yml](.github/workflows/labels.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/on_pull_request.yml](.github/workflows/on_pull_request.yml)
- [.github/workflows/on_push_main.yml](.github/workflows/on_push_main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/reusable_bench.yml](.github/workflows/reusable_bench.yml)
- [.github/workflows/reusable_build_and_upload_rerun_c.yml](.github/workflows/reusable_build_and_upload_rerun_c.yml)
- [.github/workflows/reusable_build_and_upload_rerun_cli.yml](.github/workflows/reusable_build_and_upload_rerun_cli.yml)
- [.github/workflows/reusable_build_and_upload_wheels.yml](.github/workflows/reusable_build_and_upload_wheels.yml)
- [.github/workflows/reusable_build_examples.yml](.github/workflows/reusable_build_examples.yml)
- [.github/workflows/reusable_build_js.yml](.github/workflows/reusable_build_js.yml)
- [.github/workflows/reusable_build_web.yml](.github/workflows/reusable_build_web.yml)
- [.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml](.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml)
- [.github/workflows/reusable_checks.yml](.github/workflows/reusable_checks.yml)
- [.github/workflows/reusable_checks_cpp.yml](.github/workflows/reusable_checks_cpp.yml)
- [.github/workflows/reusable_checks_python.yml](.github/workflows/reusable_checks_python.yml)
- [.github/workflows/reusable_checks_rust.yml](.github/workflows/reusable_checks_rust.yml)
- [.github/workflows/reusable_deploy_docs.yml](.github/workflows/reusable_deploy_docs.yml)
- [.github/workflows/reusable_publish_js.yml](.github/workflows/reusable_publish_js.yml)
- [.github/workflows/reusable_publish_web.yml](.github/workflows/reusable_publish_web.yml)
- [.github/workflows/reusable_publish_wheels.yml](.github/workflows/reusable_publish_wheels.yml)
- [.github/workflows/reusable_release_crates.yml](.github/workflows/reusable_release_crates.yml)
- [.github/workflows/reusable_run_notebook.yml](.github/workflows/reusable_run_notebook.yml)
- [.github/workflows/reusable_sync_release_assets.yml](.github/workflows/reusable_sync_release_assets.yml)
- [.github/workflows/reusable_test_wheels.yml](.github/workflows/reusable_test_wheels.yml)
- [.github/workflows/reusable_track_size.yml](.github/workflows/reusable_track_size.yml)
- [.github/workflows/reusable_upload_web.yml](.github/workflows/reusable_upload_web.yml)
- [.typos.toml](.typos.toml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASES.md](RELEASES.md)
- [clippy.toml](clippy.toml)
- [crates/viewer/re_ui/src/list_item/list_item.rs](crates/viewer/re_ui/src/list_item/list_item.rs)
- [crates/viewer/re_viewer/src/native.rs](crates/viewer/re_viewer/src/native.rs)
- [examples/python/human_pose_tracking/human_pose_tracking.py](examples/python/human_pose_tracking/human_pose_tracking.py)
- [examples/python/ocr/README.md](examples/python/ocr/README.md)
- [examples/python/ocr/ocr.py](examples/python/ocr/ocr.py)
- [examples/python/ocr/pyproject.toml](examples/python/ocr/pyproject.toml)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [rerun_py/.gitignore](rerun_py/.gitignore)
- [rerun_py/build.rs](rerun_py/build.rs)
- [rerun_py/pyproject.toml](rerun_py/pyproject.toml)
- [rerun_py/rerun_sdk/rerun_cli/__main__.py](rerun_py/rerun_sdk/rerun_cli/__main__.py)
- [scripts/ci/bundle_macos_app.py](scripts/ci/bundle_macos_app.py)
- [scripts/ci/crates.py](scripts/ci/crates.py)
- [scripts/ci/dag.py](scripts/ci/dag.py)
- [scripts/ci/fetch_artifact.py](scripts/ci/fetch_artifact.py)
- [scripts/ci/macos/Info.plist](scripts/ci/macos/Info.plist)
- [scripts/ci/render_bench.py](scripts/ci/render_bench.py)
- [scripts/ci/rust_checks.py](scripts/ci/rust_checks.py)
- [scripts/ci/sync_release_assets.py](scripts/ci/sync_release_assets.py)
- [scripts/ci/templates/benchmark.html](scripts/ci/templates/benchmark.html)
- [scripts/clippy_wasm/clippy.toml](scripts/clippy_wasm/clippy.toml)
- [scripts/generate_changelog.py](scripts/generate_changelog.py)
- [scripts/highlight_issues.py](scripts/highlight_issues.py)
- [scripts/lint.py](scripts/lint.py)
- [scripts/run_all.py](scripts/run_all.py)
- [scripts/run_python_e2e_test.py](scripts/run_python_e2e_test.py)
- [scripts/screenshot_compare/assets/static/index.css](scripts/screenshot_compare/assets/static/index.css)
- [scripts/screenshot_compare/assets/templates/example.html](scripts/screenshot_compare/assets/templates/example.html)
- [scripts/screenshot_compare/assets/templates/index.html](scripts/screenshot_compare/assets/templates/index.html)

</details>



The Rerun build system supports multi-language development (Rust, Python, C++) with cross-platform compilation (Linux, macOS, Windows, WebAssembly). The infrastructure uses [Pixi](https://pixi.sh/) for task orchestration, Cargo for Rust workspace management, and GitHub Actions for CI/CD.

## System Overview

### Core Development Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Pixi** | Task runner and dependency manager | [pixi.toml:1-104]() |
| **Cargo** | Rust workspace and build system | [pixi.toml:131-159]() |
| **Maturin** | Python wheel builder (PyO3 bindings) | [rerun_py/pyproject.toml:1-4]() |
| **uv** | Python environment and dependency manager | [pixi.toml:12-18]() |
| **CMake** | C++ SDK build system | [pixi.toml:36-36]() |

### High-Level Build Flow

```mermaid
graph TB
    PIXI["pixi.toml"]
    CARGO["Cargo.toml workspace"]
    CODEGEN["re_types_builder"]
    
    RUST_CRATES["Rust crates<br/>(crates/*/Cargo.toml)"]
    PY_BINDINGS["rerun_py/Cargo.toml<br/>(PyO3 + Maturin)"]
    CPP_SDK["rerun_cpp/<br/>(CMake + rerun_c)"]
    JS_PACKAGES["rerun_js/<br/>(TypeScript + npm)"]
    
    CLI_BIN["rerun-cli binary<br/>(target/release/rerun)"]
    PY_WHEEL["rerun-sdk wheel<br/>(dist/*.whl)"]
    CPP_ARCHIVE["rerun_c archive<br/>(rerun_cpp_sdk.zip)"]
    WASM_VIEWER["re_viewer.wasm<br/>(web_viewer/)"]
    
    PIXI --> CODEGEN
    CODEGEN --> RUST_CRATES
    CODEGEN --> PY_BINDINGS
    CODEGEN --> CPP_SDK
    
    PIXI --> CARGO
    CARGO --> RUST_CRATES
    
    RUST_CRATES --> CLI_BIN
    RUST_CRATES --> WASM_VIEWER
    RUST_CRATES --> PY_BINDINGS
    RUST_CRATES --> CPP_SDK
    
    PY_BINDINGS --> PY_WHEEL
    CPP_SDK --> CPP_ARCHIVE
    JS_PACKAGES --> WASM_VIEWER
    
    CLI_BIN -.embeds.- WASM_VIEWER
```

**Diagram: Build System Architecture**

Sources: [pixi.toml:1-104](), [rerun_py/pyproject.toml:1-4]()

## Development Workflow

### Common Development Tasks

Pixi provides pre-configured tasks for common operations. Key tasks from [pixi.toml:124-200]():

| Command | Purpose | Invokes |
|---------|---------|---------|
| `pixi run check-env` | Validate environment setup | `python scripts/check_env.py` |
| `pixi run codegen` | Regenerate type definitions | `cargo run --package re_types_builder` |
| `pixi run rerun` | Build and run native viewer | `cargo run --package rerun-cli` |
| `pixi run py-build` | Build Python SDK (dev mode) | `maturin develop` with PyO3 |
| `pixi run rs-check` | Run Rust lints and tests | `python scripts/ci/rust_checks.py` |
| `pixi run toml-fmt` | Format all TOML files | `taplo format` |

### Build Artifact Generation

```mermaid
graph LR
    SRC_RS["Rust source<br/>(crates/*/src/)"]
    SRC_PY["Python source<br/>(rerun_py/)"]
    SRC_CPP["C++ source<br/>(rerun_cpp/)"]
    
    BUILD_RS["cargo build<br/>--package rerun-cli"]
    BUILD_PY["maturin develop<br/>--manifest-path rerun_py/Cargo.toml"]
    BUILD_WASM["cargo run -p re_dev_tools<br/>-- build-web-viewer"]
    
    OUT_CLI["target/release/rerun"]
    OUT_WHEEL[".venv/lib/python3.11/site-packages/rerun"]
    OUT_WASM["web_viewer/re_viewer_bg.wasm"]
    
    SRC_RS --> BUILD_RS
    SRC_RS --> BUILD_WASM
    SRC_PY --> BUILD_PY
    
    BUILD_RS --> OUT_CLI
    BUILD_PY --> OUT_WHEEL
    BUILD_WASM --> OUT_WASM
```

**Diagram: Build Artifact Paths**

Sources: [pixi.toml:124-159](), [rerun_py/pyproject.toml:1-4]()

### Environment Configuration

The repository supports multiple development environments [pixi.toml:97-118]():

| Environment | Purpose | Activated Features |
|-------------|---------|-------------------|
| `default` | Rust-only development | Base tools (Rust, Cargo) |
| `cpp` | C++ SDK development | Adds C/C++ system compilers and CMake |

Python dependencies are managed separately via `uv` in a `.venv/` directory. This dual-layer strategy allows Pixi to handle system-level build tools while `uv` manages the Python runtime environment [pixi.toml:12-19]().

**Activation Scripts**: Pixi uses activation scripts to set up the environment, including `scripts/pixi/activate.sh` [pixi.toml:55]() and `scripts/pixi/activate.bat` [pixi.toml:81](). These scripts configure `pyo3-build.cfg` and the `uv` shim.

Sources: [pixi.toml:97-118](), [pixi.toml:10-19](), [pixi.toml:55-81]()

## Subsystems

This section provides high-level pointers to detailed documentation. For implementation details, see the child pages.

### Build Infrastructure (→ Page 6.1)

The build infrastructure manages:
- **Pixi task orchestration** - [pixi.toml:124-200]() defines core development tasks.
- **Cargo workspace** - The root Cargo configuration handles shared dependencies and feature flags.
- **WASM build pipeline** - Tasks for compiling the viewer to WebAssembly for web distribution [pixi.toml:142-163]().

See [Build Infrastructure](#6.1) for details on workspace structure and dependency management.

### CI/CD Pipeline (→ Page 6.2)

GitHub Actions workflows in [.github/workflows/]() orchestrate:
- **Multi-platform builds** - Linux, macOS, and Windows testing [.github/workflows/reusable_checks_rust.yml:139-151]().
- **Quality gates** - [.github/workflows/reusable_checks.yml:68-109]() runs lints and format checks.
- **Software Rasterizer** - Setup for headless GPU testing using Vulkan and Lavapipe [.github/workflows/reusable_checks_rust.yml:109-120]().

See [CI/CD Pipeline](#6.2) for workflow details and artifact management.

### Release Process (→ Page 6.3)

Release automation handles:
- **Versioning** - [scripts/ci/crates.py:104-151]() manages lockstep versioning across all SDKs and crates.
- **Publishing** - Topologically-ordered crate publishing to crates.io and wheels to PyPI [.github/workflows/release.yml:42-48]().
- **Changelog** - Automated generation from PR labels via `scripts/generate_changelog.py` [RELEASES.md:114-114]().

See [Release Process](#6.3) for versioning strategy and publishing mechanics.

### Code Quality (→ Page 6.4)

Quality enforcement includes:
- **Linting** - Ruff (Python) [rerun_py/pyproject.toml:92-197](), Clippy (Rust), and typos (spelling) [.github/workflows/contrib_checks.yml:233-243]().
- **Custom Lints** - Custom validation rules for code patterns, URLs, and documentation [scripts/lint.py:34-73]().
- **Testing** - Unit, integration, and e2e testing infrastructure using `nextest` [.github/workflows/reusable_checks_rust.yml:122-124]().

See [Code Quality and Testing](#6.4) for linting configuration and test harnesses.

### Documentation (→ Page 6.5)

Documentation generation uses:
- **Python API** - mkdocs [.github/workflows/reusable_deploy_docs.yml:81-83]().
- **C++ API** - Doxygen [.github/workflows/reusable_deploy_docs.yml:150-151]().
- **Snippet Management** - Centralized snippet management and roundtrip validation [rerun_py/pyproject.toml:155-165]().

See [Documentation and Examples](#6.5) for the snippet system and documentation generation pipeline.

Sources: [pixi.toml:124-200](), [scripts/ci/rust_checks.py:1-150](), [.github/workflows/reusable_checks_rust.yml:139-151](), [scripts/lint.py:1-73]()

## Key Implementation Details

### Pixi Task Execution Model

Pixi tasks are defined as shell commands or structured objects with dependencies [pixi.toml:124-200](). Example task structure:

```toml
[tasks]
# Simple command
codegen = "cargo run --package re_types_builder -- "

# Command with dependencies
codegen-protos = { cmd = "cargo run --package re_protos_builder && cargo fmt -p re_protos", depends-on = [] }
```

### Rust Checks Orchestrator

The `rust_checks.py` script acts as the primary entry point for CI and local Rust validation [scripts/ci/rust_checks.py:1-21](). It groups checks into logical units like `base_checks`, `wasm`, and `tests` [scripts/ci/rust_checks.py:138-150]().

```mermaid
graph TD
    USER["Developer / CI"]
    RS_CHECK["scripts/ci/rust_checks.py"]
    
    RS_CHECK --> BASE["base_checks<br/>(clippy, fmt)"]
    RS_CHECK --> WASM["wasm<br/>(clippy wasm32)"]
    RS_CHECK --> TESTS["tests<br/>(cargo test)"]
    RS_CHECK --> DOCS["docs<br/>(cargo doc)"]
    
    BASE --> CARGO["cargo clippy"]
    WASM --> CARGO_WASM["cargo clippy --target wasm32"]
    TESTS --> NEXTEST["cargo nextest"]
```

**Diagram: Rust Check Orchestration**

Sources: [pixi.toml:124-200](), [scripts/ci/rust_checks.py:1-150]()

### Release Versioning Logic

Rerun uses lockstep versioning for all crates and SDKs [RELEASES.md:30-30](). The `scripts/ci/crates.py` tool is used for version manipulation and checking dependency trees [.github/workflows/reusable_checks_rust.yml:82-84]():

```bash
# Get current version
pixi run python scripts/ci/crates.py get-version

# Check dependency tree for cycles
pixi run python scripts/ci/crates.py check-dependency-tree
```

This ensures that the Rust crates, Python `rerun-sdk`, and C++ headers stay in sync.

Sources: [.github/workflows/reusable_checks_rust.yml:82-84](), [RELEASES.md:21-36]()

---

# Page: Build Infrastructure

# Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/workflows/contrib_checks.yml](.github/workflows/contrib_checks.yml)
- [.github/workflows/contrib_rerun_py.yml](.github/workflows/contrib_rerun_py.yml)
- [.github/workflows/reusable_bench.yml](.github/workflows/reusable_bench.yml)
- [.github/workflows/reusable_build_and_upload_rerun_c.yml](.github/workflows/reusable_build_and_upload_rerun_c.yml)
- [.github/workflows/reusable_build_and_upload_rerun_cli.yml](.github/workflows/reusable_build_and_upload_rerun_cli.yml)
- [.github/workflows/reusable_build_and_upload_wheels.yml](.github/workflows/reusable_build_and_upload_wheels.yml)
- [.github/workflows/reusable_build_examples.yml](.github/workflows/reusable_build_examples.yml)
- [.github/workflows/reusable_build_js.yml](.github/workflows/reusable_build_js.yml)
- [.github/workflows/reusable_build_web.yml](.github/workflows/reusable_build_web.yml)
- [.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml](.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml)
- [.github/workflows/reusable_checks.yml](.github/workflows/reusable_checks.yml)
- [.github/workflows/reusable_checks_cpp.yml](.github/workflows/reusable_checks_cpp.yml)
- [.github/workflows/reusable_checks_python.yml](.github/workflows/reusable_checks_python.yml)
- [.github/workflows/reusable_checks_rust.yml](.github/workflows/reusable_checks_rust.yml)
- [.github/workflows/reusable_deploy_docs.yml](.github/workflows/reusable_deploy_docs.yml)
- [.github/workflows/reusable_publish_web.yml](.github/workflows/reusable_publish_web.yml)
- [.github/workflows/reusable_run_notebook.yml](.github/workflows/reusable_run_notebook.yml)
- [.github/workflows/reusable_test_wheels.yml](.github/workflows/reusable_test_wheels.yml)
- [.github/workflows/reusable_track_size.yml](.github/workflows/reusable_track_size.yml)
- [.github/workflows/reusable_upload_web.yml](.github/workflows/reusable_upload_web.yml)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [clippy.toml](clippy.toml)
- [crates/build/re_build_info/src/build_info.rs](crates/build/re_build_info/src/build_info.rs)
- [crates/build/re_build_info/src/crate_version.rs](crates/build/re_build_info/src/crate_version.rs)
- [crates/build/re_build_info/src/lib.rs](crates/build/re_build_info/src/lib.rs)
- [crates/build/re_build_tools/README.md](crates/build/re_build_tools/README.md)
- [crates/build/re_build_tools/src/lib.rs](crates/build/re_build_tools/src/lib.rs)
- [crates/build/re_dev_tools/src/build_web_viewer/lib.rs](crates/build/re_dev_tools/src/build_web_viewer/lib.rs)
- [crates/build/re_dev_tools/src/build_web_viewer/mod.rs](crates/build/re_dev_tools/src/build_web_viewer/mod.rs)
- [crates/store/re_log_types/src/example_components.rs](crates/store/re_log_types/src/example_components.rs)
- [crates/store/re_types_core/src/timeline_name.rs](crates/store/re_types_core/src/timeline_name.rs)
- [crates/utils/re_analytics/src/event.rs](crates/utils/re_analytics/src/event.rs)
- [crates/utils/re_analytics/src/lib.rs](crates/utils/re_analytics/src/lib.rs)
- [crates/utils/re_string_interner/Cargo.toml](crates/utils/re_string_interner/Cargo.toml)
- [crates/viewer/re_viewer/Cargo.toml](crates/viewer/re_viewer/Cargo.toml)
- [crates/viewer/re_viewer/src/lib.rs](crates/viewer/re_viewer/src/lib.rs)
- [crates/viewer/re_viewer/src/ui/top_panel.rs](crates/viewer/re_viewer/src/ui/top_panel.rs)
- [crates/viewer/re_viewer/src/viewer_analytics/mod.rs](crates/viewer/re_viewer/src/viewer_analytics/mod.rs)
- [crates/viewer/re_web_viewer_server/web_viewer/index.html](crates/viewer/re_web_viewer_server/web_viewer/index.html)
- [deny.toml](deny.toml)
- [docs/content/howto/integrations/embed-notebooks.md](docs/content/howto/integrations/embed-notebooks.md)
- [docs/content/howto/integrations/embed-web.md](docs/content/howto/integrations/embed-web.md)
- [docs/content/reference/sdk/operating-modes.md](docs/content/reference/sdk/operating-modes.md)
- [examples/notebook/notebook/requirements.txt](examples/notebook/notebook/requirements.txt)
- [examples/notebook/notebook_neural_field_2d/requirements.txt](examples/notebook/notebook_neural_field_2d/requirements.txt)
- [examples/python/controlnet/pyproject.toml](examples/python/controlnet/pyproject.toml)
- [examples/python/dataloader/uv.lock](examples/python/dataloader/uv.lock)
- [examples/python/detect_and_track_objects/detect_and_track_objects.py](examples/python/detect_and_track_objects/detect_and_track_objects.py)
- [examples/python/detect_and_track_objects/pyproject.toml](examples/python/detect_and_track_objects/pyproject.toml)
- [examples/python/multiprocess_logging/multiprocess_logging.py](examples/python/multiprocess_logging/multiprocess_logging.py)
- [examples/python/rerun_export/uv.lock](examples/python/rerun_export/uv.lock)
- [examples/python/segment_anything_model/pyproject.toml](examples/python/segment_anything_model/pyproject.toml)
- [examples/rust/clock/Cargo.toml](examples/rust/clock/Cargo.toml)
- [examples/rust/dna/Cargo.toml](examples/rust/dna/Cargo.toml)
- [examples/rust/extend_viewer_ui/Cargo.toml](examples/rust/extend_viewer_ui/Cargo.toml)
- [examples/rust/minimal/Cargo.toml](examples/rust/minimal/Cargo.toml)
- [examples/rust/minimal_options/Cargo.toml](examples/rust/minimal_options/Cargo.toml)
- [examples/rust/minimal_serve/Cargo.toml](examples/rust/minimal_serve/Cargo.toml)
- [examples/rust/objectron/Cargo.toml](examples/rust/objectron/Cargo.toml)
- [examples/rust/raw_mesh/Cargo.toml](examples/rust/raw_mesh/Cargo.toml)
- [examples/rust/template/Cargo.toml](examples/rust/template/Cargo.toml)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [pyproject.toml](pyproject.toml)
- [rerun_js/web-viewer-react/README.md](rerun_js/web-viewer-react/README.md)
- [rerun_js/web-viewer-react/package.json](rerun_js/web-viewer-react/package.json)
- [rerun_js/web-viewer/README.md](rerun_js/web-viewer/README.md)
- [rerun_js/web-viewer/build-wasm.mjs](rerun_js/web-viewer/build-wasm.mjs)
- [rerun_js/web-viewer/package.json](rerun_js/web-viewer/package.json)
- [rerun_notebook/pyproject.toml](rerun_notebook/pyproject.toml)
- [rerun_py/Cargo.toml](rerun_py/Cargo.toml)
- [rerun_py/pyproject.toml](rerun_py/pyproject.toml)
- [scripts/ci/rust_checks.py](scripts/ci/rust_checks.py)
- [scripts/clippy_wasm/clippy.toml](scripts/clippy_wasm/clippy.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the local build infrastructure for the Rerun codebase, including task orchestration, workspace organization, dependency management, and build configuration. For information about continuous integration pipelines and automated builds, see [CI/CD Pipeline](6.2). For release workflows and versioning, see [Release Process](6.3).

The build infrastructure coordinates compilation across multiple languages (Rust, Python, C++, JavaScript) and manages complex dependency graphs through a combination of Pixi (task orchestration), Cargo (Rust workspace), uv (Python), and CMake (C++).

## Build Tool Architecture

The Rerun build system uses a multi-layered approach to manage dependencies across different ecosystems.

Title: Build Tool Hierarchy
```mermaid
graph TB
    Developer["Developer"]

    subgraph "Task_Orchestration_Layer"
        Pixi["pixi<br/>(Task Runner)"]
        PixiToml["pixi.toml<br/>(Task Definitions)"]
        PixiLock["pixi.lock<br/>(Locked Dependencies)"]
    end

    subgraph "Rust_Build_System"
        Cargo["cargo<br/>(Build Tool)"]
        CargoToml["Cargo.toml<br/>(Workspace Config)"]
        CargoLock["Cargo.lock<br/>(Dependency Lock)"]
    end

    subgraph "Python_Build_System"
        UV["uv<br/>(Package Manager)"]
        UVLock["uv.lock<br/>(Python Lock)"]
        Maturin["maturin<br/>(PyO3 Builder)"]
        RerunPyCargoToml["rerun_py/Cargo.toml"]
    end

    subgraph "C++_Build_System"
        CMake["CMake<br/>(Build Generator)"]
    end

    subgraph "System_Dependencies"
        CondaForge["conda-forge<br/>(nasm, cmake, etc.)"]
    end

    Developer --> Pixi
    Pixi --> PixiToml
    Pixi --> PixiLock
    Pixi --> CondaForge

    Pixi --> Cargo
    Pixi --> UV
    Pixi --> CMake

    Cargo --> CargoToml
    Cargo --> CargoLock

    UV --> UVLock
    UV --> Maturin
    Maturin --> RerunPyCargoToml
    Maturin --> Cargo
```

Sources: [pixi.toml:1-35](), [Cargo.toml:1-17](), [rerun_py/Cargo.toml:1-15](), [pixi.lock:1-85]()

## Pixi Task Orchestration

Pixi serves as the top-level task orchestrator, managing all build tools and system dependencies. Developers interact with the build system primarily through `pixi run <task>` commands [pixi.toml:4-6]().

### Task Categories

| Category | Example Tasks | Description |
|----------|--------------|-------------|
| **Code Generation** | `codegen`, `codegen-protos` | Generate types from FlatBuffers/Protobuf IDL [pixi.toml:130-136]() |
| **Rust Tasks** | `rs-check`, `rerun-build` | Compile and check Rust code [pixi.toml:200-200]() |
| **Python Tasks** | `py-build`, `uvpy` | Build Python bindings and run scripts [pixi.toml:21-23]() |
| **Viewer** | `rerun`, `rerun-release` | Run the Rerun viewer in different modes [pixi.toml:147-164]() |

### Dual-Layer Environment Strategy

Rerun uses a dual-layer environment strategy to separate build-time tools from Python runtime dependencies [pixi.toml:10-19]().

1.  **Pixi Environment**: Manages build tools (Rust, C++, `maturin`, `nasm`) and system libraries via `conda-forge` [pixi.toml:12-26]().
2.  **uv Environment**: Manages Python runtime dependencies in a separate `.venv` directory [pixi.toml:12-13]().

To ensure `uv` targets the local `.venv` instead of the Pixi environment, a wrapper script is used [pixi.toml:63-65](). The activation script `scripts/pixi/activate.sh` configures the environment, including `pyo3-build.cfg` [pixi.toml:53-55]().

Title: Environment Activation and Tool Shimming
```mermaid
graph LR
    subgraph "Pixi_Context"
        PixiRun["pixi run"]
        Activate["scripts/pixi/activate.sh"]
    end

    subgraph "Python_Context"
        UVWrapper["scripts/pixi/uv<br/>(Shim Script)"]
        UVEnv[".venv directory"]
        PyProject["rerun_py/pyproject.toml"]
    end

    PixiRun --> Activate
    Activate --> UVWrapper
    UVWrapper --> UVEnv
    UVEnv --> PyProject
```

Sources: [pixi.toml:10-21](), [pixi.toml:53-65](), [rerun_py/pyproject.toml:1-5]()

## Cargo Workspace Structure

The Rust codebase is organized as a Cargo workspace with members grouped by functionality [Cargo.toml:1-17]().

### Workspace Organization

*   **`crates/build/*`**: Tools for code generation and build-time info (e.g., `re_types_builder`, `re_protos_builder`) [Cargo.toml:4-4]().
*   **`crates/store/*`**: Core data storage and query systems (e.g., `re_chunk`, `re_chunk_store`, `re_dataframe`, `re_entity_db`) [Cargo.toml:5-5]().
*   **`crates/top/*`**: High-level SDKs and the CLI (e.g., `re_sdk`, `rerun-cli`, `rerun_c`) [Cargo.toml:6-6]().
*   **`crates/utils/*`**: Shared utilities (e.g., `re_log`, `re_memory`, `re_span`) [Cargo.toml:7-7]().
*   **`crates/viewer/*`**: UI and rendering components (e.g., `re_viewer`, `re_renderer`) [Cargo.toml:8-8]().
*   **`rerun_py`**: Python SDK bindings [Cargo.toml:11-11]().
*   **`run_wasm`**: Helper tool for web builds [Cargo.toml:12-12]().

### Dependency Management

External dependencies are centralized in `[workspace.dependencies]` [Cargo.toml:55-154]().

**Version Strategy:** For alpha releases, internal crates use exact version matching (e.g., `version = "=0.34.0-alpha.1"`) to prevent semver-compatible but incompatible alpha updates [Cargo.toml:56-66]().

Sources: [Cargo.toml:1-17](), [Cargo.toml:55-154]()

## WASM Build Pipeline

Building the Rerun viewer for the web involves a specialized pipeline coordinated by `re_dev_tools` and `run_wasm`.

Title: WASM Build Data Flow
```mermaid
graph TD
    subgraph "Source"
        RustCode["Rust Source<br/>(crates/viewer/*)"]
    end

    subgraph "Compilation"
        CargoWasm["cargo build<br/>--target wasm32-unknown-unknown"]
        WasmBindgen["wasm-bindgen<br/>(JS Bindings Generation)"]
    end

    subgraph "Packaging"
        RunWasm["run_wasm crate"]
        WebViewer["rerun_js/web-viewer"]
    end

    RustCode --> CargoWasm
    CargoWasm --> WasmBindgen
    WasmBindgen --> RunWasm
    RunWasm --> WebViewer
```

The `rerun-build-web` task in `pixi.toml` triggers this process [pixi.toml:178-178](). The `run_wasm` package is a dedicated workspace member for orchestrating these builds [Cargo.toml:12-12]().

Sources: [pixi.toml:178-178](), [Cargo.toml:12-12](), [rerun_py/Cargo.toml:50-54]()

## Dependency Auditing

Rerun uses `cargo-deny` to enforce license compliance and prevent dependency duplication [deny.toml:1-7]().

*   **Banned Crates**: Specifically bans `cgmath` (prefers `glam`), `cmake` (prefers native Rust builds), and `openssl` (prefers `rustls`) [deny.toml:44-51]().
*   **License Policy**: Allows standard permissive licenses like `MIT`, `Apache-2.0`, and `BSD-3-Clause` [deny.toml:106-123]().
*   **Advisories**: Monitors RustSec advisories, with explicit ignores for unmaintained but required crates like `paste` and `generational-arena` [deny.toml:31-38]().

Sources: [deny.toml:1-123]()

## Helper Tools

### `rerun_pixi_env`
The activation scripts (`scripts/pixi/activate.sh` and `activate.bat`) ensure the environment is ready for development [pixi.toml:53-76](). They prepend `scripts/pixi` to the `PATH`, allowing the `uv` shim to intercept calls [pixi.toml:64-64]().

### `run_wasm`
A workspace crate located at `run_wasm/` that provides the infrastructure for compiling and serving the Rerun viewer as a WebAssembly application [Cargo.toml:12-12]().

Sources: [pixi.toml:53-76](), [Cargo.toml:12-12]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto_docs.yml](.github/workflows/auto_docs.yml)
- [.github/workflows/auto_docs_check.yml](.github/workflows/auto_docs_check.yml)
- [.github/workflows/contrib_checks.yml](.github/workflows/contrib_checks.yml)
- [.github/workflows/contrib_rerun_py.yml](.github/workflows/contrib_rerun_py.yml)
- [.github/workflows/enforce_branch_name.yml](.github/workflows/enforce_branch_name.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/notify-reality-sync.yml](.github/workflows/notify-reality-sync.yml)
- [.github/workflows/on_pr_comment.yml](.github/workflows/on_pr_comment.yml)
- [.github/workflows/on_pull_request.yml](.github/workflows/on_pull_request.yml)
- [.github/workflows/on_push_docs.yml](.github/workflows/on_push_docs.yml)
- [.github/workflows/on_push_main.yml](.github/workflows/on_push_main.yml)
- [.github/workflows/pr-trigger-reality-sync.yml](.github/workflows/pr-trigger-reality-sync.yml)
- [.github/workflows/reusable_bench.yml](.github/workflows/reusable_bench.yml)
- [.github/workflows/reusable_build_and_upload_rerun_c.yml](.github/workflows/reusable_build_and_upload_rerun_c.yml)
- [.github/workflows/reusable_build_and_upload_rerun_cli.yml](.github/workflows/reusable_build_and_upload_rerun_cli.yml)
- [.github/workflows/reusable_build_and_upload_wheels.yml](.github/workflows/reusable_build_and_upload_wheels.yml)
- [.github/workflows/reusable_build_examples.yml](.github/workflows/reusable_build_examples.yml)
- [.github/workflows/reusable_build_js.yml](.github/workflows/reusable_build_js.yml)
- [.github/workflows/reusable_build_web.yml](.github/workflows/reusable_build_web.yml)
- [.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml](.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml)
- [.github/workflows/reusable_checks.yml](.github/workflows/reusable_checks.yml)
- [.github/workflows/reusable_checks_cpp.yml](.github/workflows/reusable_checks_cpp.yml)
- [.github/workflows/reusable_checks_python.yml](.github/workflows/reusable_checks_python.yml)
- [.github/workflows/reusable_checks_rust.yml](.github/workflows/reusable_checks_rust.yml)
- [.github/workflows/reusable_deploy_docs.yml](.github/workflows/reusable_deploy_docs.yml)
- [.github/workflows/reusable_deploy_landing_preview.yml](.github/workflows/reusable_deploy_landing_preview.yml)
- [.github/workflows/reusable_publish_web.yml](.github/workflows/reusable_publish_web.yml)
- [.github/workflows/reusable_publish_wheels.yml](.github/workflows/reusable_publish_wheels.yml)
- [.github/workflows/reusable_run_notebook.yml](.github/workflows/reusable_run_notebook.yml)
- [.github/workflows/reusable_sync_release_assets.yml](.github/workflows/reusable_sync_release_assets.yml)
- [.github/workflows/reusable_test_wheels.yml](.github/workflows/reusable_test_wheels.yml)
- [.github/workflows/reusable_track_size.yml](.github/workflows/reusable_track_size.yml)
- [.github/workflows/reusable_upload_web.yml](.github/workflows/reusable_upload_web.yml)
- [.prettierignore](.prettierignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ci_docker/Dockerfile](ci_docker/Dockerfile)
- [ci_docker/publish.sh](ci_docker/publish.sh)
- [clippy.toml](clippy.toml)
- [crates/viewer/re_viewer/src/native.rs](crates/viewer/re_viewer/src/native.rs)
- [lychee.toml](lychee.toml)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [rerun_py/.gitignore](rerun_py/.gitignore)
- [rerun_py/build.rs](rerun_py/build.rs)
- [rerun_py/pyproject.toml](rerun_py/pyproject.toml)
- [rerun_py/rerun_sdk/rerun_cli/__main__.py](rerun_py/rerun_sdk/rerun_cli/__main__.py)
- [scripts/ci/build_and_upload_wheels.py](scripts/ci/build_and_upload_wheels.py)
- [scripts/ci/bundle_macos_app.py](scripts/ci/bundle_macos_app.py)
- [scripts/ci/fetch_artifact.py](scripts/ci/fetch_artifact.py)
- [scripts/ci/generate_prerelease_pip_index.py](scripts/ci/generate_prerelease_pip_index.py)
- [scripts/ci/macos/Info.plist](scripts/ci/macos/Info.plist)
- [scripts/ci/parse_pr_number.py](scripts/ci/parse_pr_number.py)
- [scripts/ci/rust_checks.py](scripts/ci/rust_checks.py)
- [scripts/ci/sync_release_assets.py](scripts/ci/sync_release_assets.py)
- [scripts/ci/templates/pip_index.html](scripts/ci/templates/pip_index.html)
- [scripts/clippy_wasm/clippy.toml](scripts/clippy_wasm/clippy.toml)

</details>



This document describes the GitHub Actions-based CI/CD pipeline infrastructure, including workflow organization, check systems, build matrices, test execution, and artifact management. For information about the underlying build tools (Pixi, Cargo), see [Build Infrastructure](#6.1). For details on the release orchestration and publishing process, see [Release Process](#6.3). For code quality tooling details, see [Code Quality and Testing](#6.4).

## Workflow Organization

The Rerun CI/CD pipeline uses GitHub Actions with a reusable workflow pattern to minimize duplication and enable consistent execution across different triggers (pull requests, scheduled runs, main branch pushes, and releases).

### Workflow Types

Workflow Structure Overview:

```mermaid
graph TB
    subgraph "Entry Point Workflows"
        PR[".github/workflows/on_pull_request.yml"]
        PushMain[".github/workflows/on_push_main.yml"]
        Nightly[".github/workflows/nightly.yml"]
    end
    
    subgraph "Reusable Workflows"
        Checks[".github/workflows/reusable_checks.yml"]
        ChecksRust[".github/workflows/reusable_checks_rust.yml"]
        ContribChecks[".github/workflows/contrib_checks.yml"]
        BuildWheels[".github/workflows/reusable_build_and_upload_wheels.yml"]
        TestWheels[".github/workflows/reusable_test_wheels.yml"]
        BuildWeb[".github/workflows/reusable_build_web.yml"]
        BuildCLI[".github/workflows/reusable_build_and_upload_rerun_cli.yml"]
        BuildC[".github/workflows/reusable_build_and_upload_rerun_c.yml"]
        DeployDocs[".github/workflows/reusable_deploy_docs.yml"]
        TrackSize[".github/workflows/reusable_track_size.yml"]
        Bench[".github/workflows/reusable_bench.yml"]
    end
    
    PR --> Checks
    PR --> ChecksRust
    
    PushMain --> Checks
    PushMain --> ChecksRust
    PushMain --> BuildWeb
    PushMain --> TrackSize
    
    Nightly --> Checks
    Nightly --> ChecksRust
    Nightly --> Bench
    
    BuildWheels --> TestWheels
```

**Sources:** [.github/workflows/on_pull_request.yml:7-180](), [.github/workflows/on_push_main.yml:1-120](), [.github/workflows/reusable_checks.yml:1-31](), [.github/workflows/reusable_checks_rust.yml:1-38](), [.github/workflows/contrib_checks.yml:1-44]()

### Concurrency Control

All workflows use input-based concurrency groups to prevent conflicting runs and save resources by canceling outdated runs:

```yaml
concurrency:
  group: ${{ inputs.CONCURRENCY }}-checks
  cancel-in-progress: true
```

The `CONCURRENCY` input is typically derived from the git ref name (branch name or PR number), ensuring that only one workflow run per branch/PR is active at a time.

**Sources:** [.github/workflows/reusable_checks.yml:13-15](), [.github/workflows/reusable_checks_rust.yml:13-15](), [.github/workflows/reusable_test_wheels.yml:25-27](), [.github/workflows/on_pull_request.yml:24-24]()

## Check Workflows

### General Checks (`reusable_checks.yml`)

This workflow performs language-agnostic validation and repository health checks:

| Job Name | Description | Command/Tool |
|----------|-------------|--------------|
| `no-codegen-changes` | Verifies codegen is synchronized | `pixi run codegen --force --check --warnings-as-errors` |
| `rerun-lints` | Custom repository linting | `pixi run lint-rerun` |
| `toml-format-check` | TOML file formatting check | `pixi run toml-fmt-check` |
| `uv-lock-check` | Verifies `uv.lock` is up-to-date | `pixi run uv-lock-check` |
| `check-too-large-files` | Enforces file size limits | `pixi run check-large-files` |
| `check-publish-flags` | Validates crate publish settings | `pixi run check-publish-flags` |
| `check-example-thumbnails` | Validates example thumbnails exist | `pixi run uv run --frozen python ./scripts/ci/thumbnails.py check` |
| `check-example-manifest-coverage` | Verifies examples are in manifest | `pixi run ./scripts/check_example_manifest_coverage.py` |
| `spell-check` | Workspace-wide spell checking | `crate-ci/typos@v1.45.1` action |
| `lint-md` | Markdown linting | `pixi run mdlint --glob 'docs/content/**/*.md'` |

**Sources:** [.github/workflows/reusable_checks.yml:32-233](), [pixi.toml:131-137](), [pixi.toml:186-224](), [.github/workflows/contrib_checks.yml:233-243]()

### Rust Checks (`reusable_checks_rust.yml`)

Rust Check Orchestration:

```mermaid
graph LR
    subgraph "rs-lints Job (ubuntu-latest-16-cores)"
        RsCheck["pixi run rs-check"]
        BackCompat["pixi run check-backwards-compatibility"]
        DepTree["pixi run python scripts/ci/crates.py check-dependency-tree"]
    end
    
    subgraph "rs-tests Job (ubuntu-latest-16-cores)"
        VulkanSDK["rerun-io/install-vulkan-sdk-action@v1.1.0"]
        SWRast["pixi run python ./scripts/ci/setup_software_rasterizer.py"]
        TestsAll["pixi run rs-check --only tests"]
        TestsDefault["pixi run rs-check --only tests_without_all_features"]
    end
    
    subgraph "mac-windows-tests-main (main channel)"
        MacTests["macos-26-xlarge"]
        WinTests["windows-latest-32-cores"]
    end
    
    RsCheck --> BackCompat
    BackCompat --> DepTree
    
    VulkanSDK --> SWRast
    SWRast --> TestsAll
    TestsAll --> TestsDefault
```

The `rs-check` task invokes `scripts/ci/rust_checks.py`, which orchestrates checks in groups:

| Check Group | Description |
|-------------|-------------|
| `base_checks` | `fmt`, `check --locked`, `clippy --all-features` |
| `sdk_variations` | `check` with different feature combinations |
| `cargo_deny` | `cargo deny check` for licenses and security |
| `wasm` | `cargo check --target wasm32-unknown-unknown` |
| `individual_crates` | Build each crate separately to ensure independence |
| `docs` | `cargo doc --no-deps` |
| `tests` | `cargo nextest run --all-features` |

**Sources:** [.github/workflows/reusable_checks_rust.yml:42-139](), [scripts/ci/rust_checks.py:138-150](), [pixi.toml:131-150]()

### Software Rasterizer Setup
To run graphical tests on headless CI runners, the pipeline installs the Vulkan SDK and configures a software rasterizer (Lavapipe). This is handled by `scripts/ci/setup_software_rasterizer.py`. The Vulkan SDK version is pinned via the `VULKAN_SDK_VERSION` environment variable.

**Sources:** [.github/workflows/reusable_checks_rust.yml:25-25](), [.github/workflows/reusable_checks_rust.yml:111-123](), [scripts/ci/rust_checks.py:65-80]()

## Build Matrix and Artifact Management

### Platform Configuration
The build system uses a configuration job in `reusable_test_wheels.yml` to define platform-specific settings like runner types and target triples.

| Platform | Runner | Target Triple | Container |
|----------|--------|---------------|-----------|
| `linux-x64` | `ubuntu-latest-16-cores` | `x86_64-unknown-linux-gnu` | `ghcr.io/rerun-io/ci_docker:0.17.0` |
| `linux-arm64` | `ubuntu-arm-16-core` | `aarch64-unknown-linux-gnu` | `ghcr.io/rerun-io/ci_docker:0.17.0` |
| `windows-x64` | `windows-latest-16-cores` | `x86_64-pc-windows-msvc` | `null` |
| `macos-arm64` | `macos-26-xlarge` | `aarch64-apple-darwin` | `null` |

**Sources:** [.github/workflows/reusable_test_wheels.yml:49-95](), [pixi.toml:30-30]()

### Artifact Storage (GCS)
Rerun prefers Google Cloud Storage (GCS) over standard GitHub Action artifacts for long-term storage and easier accessibility. Workflows authenticate via Workload Identity Provider and service accounts.

**Sources:** [.github/workflows/reusable_deploy_docs.yml:70-80](), [.github/workflows/reusable_test_wheels.yml:130-137](), [.github/workflows/reusable_checks.yml:47-48]()

## Automated Testing

### Wheel Testing Pipeline
The `reusable_test_wheels.yml` workflow validates the Python SDK across platforms:
1. **Installation**: Uses `scripts/ci/uv_install_wheel.py` to install the built wheel into a Pixi/uv environment.
2. **Unit Tests**: Runs `pixi run py-test-no-build`.
3. **E2E Tests**: Executes `scripts/run_python_e2e_test.py` with `RUST_LOG=debug`.
4. **Snippet Comparison**: Runs `docs/snippets/compare_snippet_output.py` to ensure Python and C++ examples produce identical RRD output.
5. **Signature Check**: Runs `py-check-signatures` to verify the public API surface.

**Sources:** [.github/workflows/reusable_test_wheels.yml:153-192](), [pixi.toml:15-17]()

### Performance and Size Tracking
The pipeline tracks various metrics to prevent regressions:
- **Size Tracking**: `reusable_track_size.yml` records binary sizes (CLI, WASM) and example RRD sizes.
- **Benchmarks**: `reusable_bench.yml` runs Rust benchmarks and tracks them over time.
- **Disk Usage**: Runners report disk usage at the end of jobs via `df -h` to monitor environment bloat.

**Sources:** [.github/workflows/on_push_main.yml:104-111](), [.github/workflows/reusable_test_wheels.yml:194-196]()

## Bot Integrations

### @rerun-bot Trigger
External contributors require approval to run CI. Organization members can trigger or approve these runs using the `@rerun-bot` comment trigger. This is orchestrated via `.github/workflows/on_pr_comment.yml` and the `on_pull_request.yml` trigger logic.

**Sources:** [.github/workflows/on_pull_request.yml:1-5](), [.github/workflows/on_pr_comment.yml:1-20]()

### PR Path Filtering
To optimize CI usage, `on_pull_request.yml` uses path filtering to determine which language-specific checks need to run based on the modified files.

```mermaid
graph TD
    Trigger["Pull Request Trigger"] --> Filter["dorny/paths-filter"]
    Filter -->|"cpp_changes"| CppTests["reusable_checks_cpp.yml"]
    Filter -->|"python_changes"| PyChecks["reusable_checks_python.yml"]
    Filter -->|"rust_changes"| RsChecks["reusable_checks_rust.yml"]
    Filter -->|"protobuf_changes"| ProtoChecks["reusable_checks_protobuf.yml"]
```

**Sources:** [.github/workflows/on_pull_request.yml:28-110](), [.github/workflows/on_pull_request.yml:111-147]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/contrib_checks.yml](.github/workflows/contrib_checks.yml)
- [.github/workflows/contrib_rerun_py.yml](.github/workflows/contrib_rerun_py.yml)
- [.github/workflows/labels.yml](.github/workflows/labels.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/reusable_bench.yml](.github/workflows/reusable_bench.yml)
- [.github/workflows/reusable_build_and_upload_rerun_c.yml](.github/workflows/reusable_build_and_upload_rerun_c.yml)
- [.github/workflows/reusable_build_and_upload_rerun_cli.yml](.github/workflows/reusable_build_and_upload_rerun_cli.yml)
- [.github/workflows/reusable_build_and_upload_wheels.yml](.github/workflows/reusable_build_and_upload_wheels.yml)
- [.github/workflows/reusable_build_examples.yml](.github/workflows/reusable_build_examples.yml)
- [.github/workflows/reusable_build_js.yml](.github/workflows/reusable_build_js.yml)
- [.github/workflows/reusable_build_web.yml](.github/workflows/reusable_build_web.yml)
- [.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml](.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml)
- [.github/workflows/reusable_checks.yml](.github/workflows/reusable_checks.yml)
- [.github/workflows/reusable_checks_cpp.yml](.github/workflows/reusable_checks_cpp.yml)
- [.github/workflows/reusable_checks_python.yml](.github/workflows/reusable_checks_python.yml)
- [.github/workflows/reusable_checks_rust.yml](.github/workflows/reusable_checks_rust.yml)
- [.github/workflows/reusable_deploy_docs.yml](.github/workflows/reusable_deploy_docs.yml)
- [.github/workflows/reusable_publish_js.yml](.github/workflows/reusable_publish_js.yml)
- [.github/workflows/reusable_publish_web.yml](.github/workflows/reusable_publish_web.yml)
- [.github/workflows/reusable_release_crates.yml](.github/workflows/reusable_release_crates.yml)
- [.github/workflows/reusable_run_notebook.yml](.github/workflows/reusable_run_notebook.yml)
- [.github/workflows/reusable_test_wheels.yml](.github/workflows/reusable_test_wheels.yml)
- [.github/workflows/reusable_track_size.yml](.github/workflows/reusable_track_size.yml)
- [.github/workflows/reusable_upload_web.yml](.github/workflows/reusable_upload_web.yml)
- [.typos.toml](.typos.toml)
- [CHANGELOG.md](CHANGELOG.md)
- [RELEASES.md](RELEASES.md)
- [clippy.toml](clippy.toml)
- [crates/viewer/re_ui/src/list_item/list_item.rs](crates/viewer/re_ui/src/list_item/list_item.rs)
- [examples/python/human_pose_tracking/human_pose_tracking.py](examples/python/human_pose_tracking/human_pose_tracking.py)
- [examples/python/ocr/README.md](examples/python/ocr/README.md)
- [examples/python/ocr/ocr.py](examples/python/ocr/ocr.py)
- [examples/python/ocr/pyproject.toml](examples/python/ocr/pyproject.toml)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [rerun_py/pyproject.toml](rerun_py/pyproject.toml)
- [scripts/ci/build_and_upload_wheels.py](scripts/ci/build_and_upload_wheels.py)
- [scripts/ci/crates.py](scripts/ci/crates.py)
- [scripts/ci/dag.py](scripts/ci/dag.py)
- [scripts/ci/generate_prerelease_pip_index.py](scripts/ci/generate_prerelease_pip_index.py)
- [scripts/ci/render_bench.py](scripts/ci/render_bench.py)
- [scripts/ci/rust_checks.py](scripts/ci/rust_checks.py)
- [scripts/ci/templates/benchmark.html](scripts/ci/templates/benchmark.html)
- [scripts/ci/templates/pip_index.html](scripts/ci/templates/pip_index.html)
- [scripts/clippy_wasm/clippy.toml](scripts/clippy_wasm/clippy.toml)
- [scripts/generate_changelog.py](scripts/generate_changelog.py)
- [scripts/highlight_issues.py](scripts/highlight_issues.py)
- [scripts/lint.py](scripts/lint.py)
- [scripts/run_all.py](scripts/run_all.py)
- [scripts/run_python_e2e_test.py](scripts/run_python_e2e_test.py)
- [scripts/screenshot_compare/assets/static/index.css](scripts/screenshot_compare/assets/static/index.css)
- [scripts/screenshot_compare/assets/templates/example.html](scripts/screenshot_compare/assets/templates/example.html)
- [scripts/screenshot_compare/assets/templates/index.html](scripts/screenshot_compare/assets/templates/index.html)

</details>



This document describes Rerun's release process, including versioning strategy, release types, automated workflows, and publishing procedures. It covers how versions are managed, how releases are triggered and automated, and how artifacts are built and distributed to various package registries.

For information about the general build system and CI/CD infrastructure, see [CI/CD Pipeline](6.2). For details about code quality checks that run during releases, see [Code Quality and Testing](6.4).

## Overview

Rerun follows a monthly release cadence with semantic versioning. All SDK components (Rust, Python, C++, and JS) are versioned in lockstep, with versions updated via automated workflows triggered by creating release branches. The process supports three release types: **alpha** (pre-release testing), **rc** (release candidates), and **final** (production releases).

**Sources:** [`RELEASES.md:17-30`](), [`RELEASES.md:55-57`](), [`.github/workflows/release.yml:1-14`]()

## Release Types and Versioning Strategy

### Release Types

Rerun supports three release types, each with different purposes and version numbering:

| Release Type | Version Format | Purpose | Example |
|--------------|----------------|---------|---------|
| **alpha** | `X.Y.Z-alpha.N` | Pre-release testing, daily builds from main | `0.34.0-alpha.0` |
| **rc** | `X.Y.Z-rc.N` | Release candidates for final testing | `0.33.1-rc.1` |
| **final** | `X.Y.Z` | Production release | `0.33.0` |

The version on the `main` branch is always an alpha version with `+dev` suffix (e.g., `0.34.0-alpha.1+dev`). Production releases use clean semantic versions without pre-release identifiers.

**Sources:** [`RELEASES.md:30-40`](), [`.github/workflows/release.yml:7-14`](), [`rerun_py/pyproject.toml:54-54`]()

### Version Synchronization

All components share the same version number, managed primarily by the `crates.py` script. This script handles the lockstep versioning across the workspace by parsing the target version and applying it to various manifest files.

Title: Version Synchronization Flow
```mermaid
graph TB
    "BranchName"["Release Branch Name<br/>'prepare-release-X.Y.Z'"]
    "CratesPy"["scripts/ci/crates.py"]
    
    "RustCrates"["Rust Crates<br/>Cargo.toml files"]
    "PythonSDK"["Python SDK<br/>rerun_py/pyproject.toml"]
    "CppSDK"["C++ SDK<br/>rerun_cpp/CMakeLists.txt"]
    "JSPackages"["JS Packages<br/>package.json files"]
    "Notebook"["Notebook<br/>rerun_notebook/pyproject.toml"]
    
    "BranchName" -->|"parse version"| "CratesPy"
    "CratesPy" -->|"update version"| "RustCrates"
    "CratesPy" -->|"update version"| "PythonSDK"
    "CratesPy" -->|"update version"| "CppSDK"
    "CratesPy" -->|"update version"| "JSPackages"
    "CratesPy" -->|"update version"| "Notebook"
```

**Sources:** [`scripts/ci/crates.py:1-20`](), [`.github/workflows/release.yml:104-177`](), [`RELEASES.md:23-30`]()

## Release Workflow Overview

The release process is driven by the `release.yml` GitHub Actions workflow. It orchestrates versioning, building, testing, and publishing across all platforms and SDKs.

Title: Release Workflow DAG
```mermaid
graph TD
    "CreateBranch"["Create Release Branch<br/>prepare-release-X.Y.Z"]
    "TriggerWorkflow"["Trigger Release Workflow<br/>release.yml"]
    
    "Checks"["Checks job<br/>check_speculative_links.py"]
    "Version"["Versioning job<br/>Update versions & create PR"]
    
    "PublishCrates"["publish-crates<br/>reusable_release_crates.yml"]
    "PublishWheels"["publish-wheels<br/>reusable_build_and_upload_wheels.yml"]
    "PublishWeb"["publish-web<br/>reusable_publish_web.yml"]
    "PublishRerunC"["publish-rerun_c<br/>reusable_build_and_upload_rerun_c.yml"]
    "PublishRerunCLI"["publish-rerun-cli<br/>reusable_build_and_upload_rerun_cli.yml"]
    "PublishJS"["publish-js<br/>reusable_publish_js.yml"]
    
    "UpdateDocs"["update-docs<br/>reusable_deploy_docs.yml"]
    "TagRelease"["tag-release<br/>Create GitHub release"]
    "UpdateLatest"["update-latest-branch<br/>Force-push to latest"]
    
    "CreateBranch" --> "TriggerWorkflow"
    "TriggerWorkflow" --> "Checks"
    "TriggerWorkflow" --> "Version"
    
    "Version" --> "PublishCrates"
    "Version" --> "PublishWheels"
    "Version" --> "PublishRerunC"
    "Version" --> "PublishRerunCLI"
    
    "PublishWheels" --> "PublishWeb"
    "PublishWheels" --> "PublishJS"
    
    "PublishWeb" --> "UpdateDocs"
    "PublishCrates" --> "UpdateDocs"
    "PublishWheels" --> "UpdateDocs"
    "PublishRerunC" --> "UpdateDocs"
    "PublishRerunCLI" --> "UpdateDocs"
    "PublishJS" --> "UpdateDocs"
    
    "UpdateDocs" --> "TagRelease"
    "PublishCrates" --> "TagRelease"
    "PublishWheels" --> "TagRelease"
    "PublishWeb" --> "TagRelease"
    "PublishRerunC" --> "TagRelease"
    "PublishRerunCLI" --> "TagRelease"
    "PublishJS" --> "TagRelease"
    
    "TagRelease" --> "UpdateLatest"
```

**Sources:** [`.github/workflows/release.yml:36-180`](), [`RELEASES.md:132-153`]()

## Version Management

### Branch Naming and Version Parsing

The release branch name is the single source of truth for the release version. The workflow uses `crates.py check-git-branch-name` to validate the format.

**Branch Naming Format:**
- Minor/patch releases: `prepare-release-0.x.y`
- Alpha releases: `prepare-release-0.x.y-alpha.N`

The `version` job logic:
1. Parse version from branch using `pixi run python scripts/ci/crates.py get-version --from git --finalize` [`.github/workflows/release.yml:112-112`]().
2. If `release-type` is `rc`, use `pixi run python scripts/ci/crates.py version --bump prerelease --pre-id=rc` [`.github/workflows/release.yml:126-126`]().
3. If `release-type` is `alpha`, use `pixi run python scripts/ci/crates.py version --exact $(pixi run python scripts/ci/crates.py get-version --from git)` [`.github/workflows/release.yml:131-131`]().
4. If `release-type` is `final`, use `pixi run python scripts/ci/crates.py version --exact $release_version` [`.github/workflows/release.yml:136-136`]().

**Sources:** [`RELEASES.md:65-80`](), [`.github/workflows/release.yml:104-141`]()

### Version Update Scripts

The project uses specialized scripts to update non-Rust components:
- `scripts/ci/update_rerun_py_and_c_version.py`: Updates Python and C versions [`.github/workflows/release.yml:168-168`]().
- `scripts/ci/update_rerun_notebook_version.py`: Updates the Jupyter notebook widget version [`.github/workflows/release.yml:172-172`]().
- `rerun_js/scripts/version.mjs`: Updates Node.js package versions [`.github/workflows/release.yml:176-176`]().

**Sources:** [`.github/workflows/release.yml:166-177`]()

## Publishing Artifacts

### Rust Crates (crates.io)

Crates are published using a DAG-based approach to respect dependency orders. The `get_sorted_publishable_crates` function in `scripts/ci/crates.py` identifies publishable crates and sorts them topologically. The process is idempotent; the script handles publish failures by checking if a crate has already been published before attempting to publish it again.

**Sources:** [`.github/workflows/release.yml:42-43`](), [`scripts/ci/crates.py:1-20`]()

### Python Wheels (PyPI)

Wheels are built for multiple platforms and uploaded to PyPI. The build process uses `maturin` as the backend [`rerun_py/pyproject.toml:2-3`](). For releases, the upload to PyPI includes a `--skip-existing` flag to ensure re-entrancy if a previous run partially succeeded.

**Sources:** [`.github/workflows/release.yml:44-46`](), [`rerun_py/pyproject.toml:1-30`]()

### Documentation Deployment

Documentation is deployed to Google Cloud Storage (GCS) using the `reusable_deploy_docs.yml` workflow. It supports versioned uploads for Python (via `mkdocs`), C++ (via `Doxygen`), and JS.

- **Python**: Built with `pixi run uv run --group docs mkdocs build -f rerun_py/mkdocs.yml` [`.github/workflows/reusable_deploy_docs.yml:82-82`]().
- **C++**: Built with `pixi run -e cpp cpp-docs` [`.github/workflows/reusable_deploy_docs.yml:151-151`]().
- **JS**: Built with `pixi run js-docs` [`.github/workflows/reusable_deploy_docs.yml:196-196`]().

**Sources:** [`.github/workflows/reusable_deploy_docs.yml:58-206`]()

## Changelog Generation

Rerun automates changelog drafting using `scripts/generate_changelog.py`. This script groups changes by category (e.g., Log API, Python API, Bug fixes) based on PR labels.

Title: Changelog Generation Logic
```mermaid
graph TD
    "Repo"["Git Repo"]
    "GH_CLI"["gh CLI"]
    "Script"["generate_changelog.py"]
    
    "Repo" -->|"git log latest..HEAD"| "Script"
    "GH_CLI" -->|"fetch PR labels/author"| "Script"
    "Script" -->|"group by labels"| "Groups"
    "Groups" -->|"format markdown"| "Changelog"["CHANGELOG.md"]
```

**Sources:** [`RELEASES.md:114-116`](), [`CHANGELOG.md:1-140`]()

## Patch Release Mechanics

Patch releases (e.g., `0.32.1`) are performed when critical bug fixes are required without breaking changes.
1. **Branching**: Created from the `docs-latest` branch to ensure documentation patches are included [`RELEASES.md:78-78`]().
2. **Cherry-picking**: Commits are selected using the `consider-patch` label. The script `uv run scripts/fetch_patch_candidates.py` assists in identifying candidates [`RELEASES.md:97-98`]().

**Sources:** [`RELEASES.md:34-35`](), [`RELEASES.md:91-101`]()

## Re-entrancy and Safety

The release workflow is designed for high reliability through re-entrant jobs:
- **Versioning**: Does not commit if the version remains unchanged [`.github/workflows/release.yml:38-39`]().
- **Docs**: Overwrites the `gh-pages` branch history to correct previous partial updates [`.github/workflows/release.yml:40-41`]().
- **Artifacts**: PyPI uploads use `--skip-existing` [`.github/workflows/release.yml:45-46`]().

**Sources:** [`.github/workflows/release.yml:37-48`]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/contrib_checks.yml](.github/workflows/contrib_checks.yml)
- [.github/workflows/contrib_rerun_py.yml](.github/workflows/contrib_rerun_py.yml)
- [.github/workflows/labels.yml](.github/workflows/labels.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/reusable_bench.yml](.github/workflows/reusable_bench.yml)
- [.github/workflows/reusable_build_and_upload_rerun_c.yml](.github/workflows/reusable_build_and_upload_rerun_c.yml)
- [.github/workflows/reusable_build_and_upload_rerun_cli.yml](.github/workflows/reusable_build_and_upload_rerun_cli.yml)
- [.github/workflows/reusable_build_and_upload_wheels.yml](.github/workflows/reusable_build_and_upload_wheels.yml)
- [.github/workflows/reusable_build_examples.yml](.github/workflows/reusable_build_examples.yml)
- [.github/workflows/reusable_build_js.yml](.github/workflows/reusable_build_js.yml)
- [.github/workflows/reusable_build_web.yml](.github/workflows/reusable_build_web.yml)
- [.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml](.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml)
- [.github/workflows/reusable_checks.yml](.github/workflows/reusable_checks.yml)
- [.github/workflows/reusable_checks_cpp.yml](.github/workflows/reusable_checks_cpp.yml)
- [.github/workflows/reusable_checks_python.yml](.github/workflows/reusable_checks_python.yml)
- [.github/workflows/reusable_checks_rust.yml](.github/workflows/reusable_checks_rust.yml)
- [.github/workflows/reusable_deploy_docs.yml](.github/workflows/reusable_deploy_docs.yml)
- [.github/workflows/reusable_publish_js.yml](.github/workflows/reusable_publish_js.yml)
- [.github/workflows/reusable_publish_web.yml](.github/workflows/reusable_publish_web.yml)
- [.github/workflows/reusable_release_crates.yml](.github/workflows/reusable_release_crates.yml)
- [.github/workflows/reusable_run_notebook.yml](.github/workflows/reusable_run_notebook.yml)
- [.github/workflows/reusable_test_wheels.yml](.github/workflows/reusable_test_wheels.yml)
- [.github/workflows/reusable_track_size.yml](.github/workflows/reusable_track_size.yml)
- [.github/workflows/reusable_upload_web.yml](.github/workflows/reusable_upload_web.yml)
- [.github/workflows/update_kittest_snapshots.yml](.github/workflows/update_kittest_snapshots.yml)
- [.typos.toml](.typos.toml)
- [CHANGELOG.md](CHANGELOG.md)
- [RELEASES.md](RELEASES.md)
- [clippy.toml](clippy.toml)
- [crates/store/re_entity_db/src/ingestion_statistics.rs](crates/store/re_entity_db/src/ingestion_statistics.rs)
- [crates/store/re_grpc_client/src/read.rs](crates/store/re_grpc_client/src/read.rs)
- [crates/store/re_grpc_client/src/write.rs](crates/store/re_grpc_client/src/write.rs)
- [crates/store/re_grpc_client/src/write_table.rs](crates/store/re_grpc_client/src/write_table.rs)
- [crates/store/re_server/src/rerun_cloud/mod.rs](crates/store/re_server/src/rerun_cloud/mod.rs)
- [crates/store/re_sorbet/src/timestamp_metadata.rs](crates/store/re_sorbet/src/timestamp_metadata.rs)
- [crates/viewer/re_ui/data/icons/checked.svg](crates/viewer/re_ui/data/icons/checked.svg)
- [crates/viewer/re_ui/src/egui_ext/widget_text_ext.rs](crates/viewer/re_ui/src/egui_ext/widget_text_ext.rs)
- [crates/viewer/re_ui/src/list_item/list_item.rs](crates/viewer/re_ui/src/list_item/list_item.rs)
- [crates/viewer/re_ui/tests/snapshots/combo_item.png](crates/viewer/re_ui/tests/snapshots/combo_item.png)
- [examples/python/human_pose_tracking/human_pose_tracking.py](examples/python/human_pose_tracking/human_pose_tracking.py)
- [examples/python/ocr/README.md](examples/python/ocr/README.md)
- [examples/python/ocr/ocr.py](examples/python/ocr/ocr.py)
- [examples/python/ocr/pyproject.toml](examples/python/ocr/pyproject.toml)
- [hooks/README.md](hooks/README.md)
- [hooks/pre-push](hooks/pre-push)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [rerun_py/pyproject.toml](rerun_py/pyproject.toml)
- [rerun_py/src/catalog/dataframe_rendering.rs](rerun_py/src/catalog/dataframe_rendering.rs)
- [rerun_py/tests/api_sandbox/test_current/test_dataframe_api.py](rerun_py/tests/api_sandbox/test_current/test_dataframe_api.py)
- [rerun_py/tests/api_sandbox/test_draft/test_dataframe_api.py](rerun_py/tests/api_sandbox/test_draft/test_dataframe_api.py)
- [rerun_py/tests/api_sandbox/test_draft/test_index_ranges.py](rerun_py/tests/api_sandbox/test_draft/test_index_ranges.py)
- [rerun_py/tests/e2e_redap_tests/__snapshots__/test_dataset_views.ambr](rerun_py/tests/e2e_redap_tests/__snapshots__/test_dataset_views.ambr)
- [rerun_py/tests/e2e_redap_tests/_helpers.py](rerun_py/tests/e2e_redap_tests/_helpers.py)
- [rerun_py/tests/e2e_redap_tests/conftest.py](rerun_py/tests/e2e_redap_tests/conftest.py)
- [rerun_py/tests/e2e_redap_tests/test_client.py](rerun_py/tests/e2e_redap_tests/test_client.py)
- [rerun_py/tests/e2e_redap_tests/test_datafusion_tables.py](rerun_py/tests/e2e_redap_tests/test_datafusion_tables.py)
- [rerun_py/tests/e2e_redap_tests/test_datafusion_utils.py](rerun_py/tests/e2e_redap_tests/test_datafusion_utils.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_entry.py](rerun_py/tests/e2e_redap_tests/test_dataset_entry.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_query.py](rerun_py/tests/e2e_redap_tests/test_dataset_query.py)
- [rerun_py/tests/e2e_redap_tests/test_dataset_views.py](rerun_py/tests/e2e_redap_tests/test_dataset_views.py)
- [rerun_py/tests/e2e_redap_tests/test_index_ranges.py](rerun_py/tests/e2e_redap_tests/test_index_ranges.py)
- [rerun_py/tests/e2e_redap_tests/test_registration.py](rerun_py/tests/e2e_redap_tests/test_registration.py)
- [rerun_py/tests/e2e_redap_tests/test_table_create.py](rerun_py/tests/e2e_redap_tests/test_table_create.py)
- [rerun_py/tests/e2e_redap_tests/test_table_read.py](rerun_py/tests/e2e_redap_tests/test_table_read.py)
- [rerun_py/tests/e2e_redap_tests/test_table_write.py](rerun_py/tests/e2e_redap_tests/test_table_write.py)
- [rerun_py/tests/unit/test_server.py](rerun_py/tests/unit/test_server.py)
- [scripts/accept_snapshots.sh](scripts/accept_snapshots.sh)
- [scripts/ci/check_large_files.py](scripts/ci/check_large_files.py)
- [scripts/ci/crates.py](scripts/ci/crates.py)
- [scripts/ci/dag.py](scripts/ci/dag.py)
- [scripts/ci/render_bench.py](scripts/ci/render_bench.py)
- [scripts/ci/rust_checks.py](scripts/ci/rust_checks.py)
- [scripts/ci/templates/benchmark.html](scripts/ci/templates/benchmark.html)
- [scripts/clippy_wasm/clippy.toml](scripts/clippy_wasm/clippy.toml)
- [scripts/fast_lint.py](scripts/fast_lint.py)
- [scripts/generate_changelog.py](scripts/generate_changelog.py)
- [scripts/highlight_issues.py](scripts/highlight_issues.py)
- [scripts/lint.py](scripts/lint.py)
- [scripts/pre-push.sh](scripts/pre-push.sh)
- [scripts/run_all.py](scripts/run_all.py)
- [scripts/run_python_e2e_test.py](scripts/run_python_e2e_test.py)
- [scripts/screenshot_compare/assets/static/index.css](scripts/screenshot_compare/assets/static/index.css)
- [scripts/screenshot_compare/assets/templates/example.html](scripts/screenshot_compare/assets/templates/example.html)
- [scripts/screenshot_compare/assets/templates/index.html](scripts/screenshot_compare/assets/templates/index.html)
- [scripts/update_snapshots_from_ci.sh](scripts/update_snapshots_from_ci.sh)
- [tests/assets/rrd/generate-compatibility-rrds.sh](tests/assets/rrd/generate-compatibility-rrds.sh)
- [tests/python/log_benchmark/README.md](tests/python/log_benchmark/README.md)
- [tests/python/log_benchmark/__init__.py](tests/python/log_benchmark/__init__.py)
- [tests/python/log_benchmark/test_log_benchmark.py](tests/python/log_benchmark/test_log_benchmark.py)
- [tests/python/log_benchmark/test_micro_benchmark.py](tests/python/log_benchmark/test_micro_benchmark.py)
- [tests/python/requirements.txt](tests/python/requirements.txt)
- [tests/rust/log_benchmark/Cargo.toml](tests/rust/log_benchmark/Cargo.toml)
- [tests/rust/log_benchmark/README.md](tests/rust/log_benchmark/README.md)
- [tests/rust/log_benchmark/src/image.rs](tests/rust/log_benchmark/src/image.rs)
- [tests/rust/log_benchmark/src/main.rs](tests/rust/log_benchmark/src/main.rs)
- [tests/rust/log_benchmark/src/scalars.rs](tests/rust/log_benchmark/src/scalars.rs)
- [tests/rust/log_benchmark/src/transform3d.rs](tests/rust/log_benchmark/src/transform3d.rs)
- [tests/rust/re_integration_test/Cargo.toml](tests/rust/re_integration_test/Cargo.toml)
- [tests/rust/re_integration_test/src/kittest_harness_ext.rs](tests/rust/re_integration_test/src/kittest_harness_ext.rs)
- [tests/rust/re_integration_test/src/lib.rs](tests/rust/re_integration_test/src/lib.rs)
- [tests/rust/re_integration_test/src/test_data.rs](tests/rust/re_integration_test/src/test_data.rs)
- [tests/rust/re_integration_test/tests/basic_tests.rs](tests/rust/re_integration_test/tests/basic_tests.rs)
- [tests/rust/re_integration_test/tests/blueprint_context_menu_test.rs](tests/rust/re_integration_test/tests/blueprint_context_menu_test.rs)
- [tests/rust/re_integration_test/tests/check_focus_test.rs](tests/rust/re_integration_test/tests/check_focus_test.rs)
- [tests/rust/re_integration_test/tests/context_menu_test.rs](tests/rust/re_integration_test/tests/context_menu_test.rs)
- [tests/rust/re_integration_test/tests/multi_container_test.rs](tests/rust/re_integration_test/tests/multi_container_test.rs)
- [tests/rust/re_integration_test/tests/preview_table.rs](tests/rust/re_integration_test/tests/preview_table.rs)
- [tests/rust/re_integration_test/tests/snapshots/container_selection_context_menu_1.png](tests/rust/re_integration_test/tests/snapshots/container_selection_context_menu_1.png)
- [tests/rust/re_integration_test/tests/snapshots/container_selection_context_menu_2.png](tests/rust/re_integration_test/tests/snapshots/container_selection_context_menu_2.png)
- [tests/rust/re_integration_test/tests/snapshots/preview_table.png](tests/rust/re_integration_test/tests/snapshots/preview_table.png)
- [tests/rust/re_integration_test/tests/snapshots/preview_table_grid.png](tests/rust/re_integration_test/tests/snapshots/preview_table_grid.png)
- [tests/rust/re_integration_test/tests/snapshots/preview_table_opened_recording.png](tests/rust/re_integration_test/tests/snapshots/preview_table_opened_recording.png)
- [tests/rust/re_integration_test/tests/snapshots/single_text_document_1.png](tests/rust/re_integration_test/tests/snapshots/single_text_document_1.png)
- [tests/rust/re_integration_test/tests/snapshots/single_text_document_2.png](tests/rust/re_integration_test/tests/snapshots/single_text_document_2.png)
- [tests/rust/re_integration_test/tests/snapshots/start_with_dataset_url.png](tests/rust/re_integration_test/tests/snapshots/start_with_dataset_url.png)

</details>



This page documents the quality assurance infrastructure of the Rerun project. It covers linting (Ruff, Clippy, custom Python scripts), the testing hierarchy (unit, integration, snapshot, and E2E), and the quality gates enforced by the build system and CI/CD pipelines.

## System Overview

Rerun maintains high code quality across multiple languages (Rust, Python, C++, and JavaScript) using a layered approach. The system is orchestrated primarily via `pixi` tasks and specialized Python runners.

Title: Quality Infrastructure and Orchestration
```mermaid
graph TD
    subgraph "Quality Gates [CI/CD]"
        direction TB
        Lints["Lints & Formatting"]
        Tests["Testing Hierarchy"]
        Codegen["Codegen Validation"]
    end

    subgraph "Code Entity Space (Tools)"
        Ruff["ruff (Python)"]
        Clippy["clippy (Rust)"]
        LintPy["scripts/lint.py (Custom)"]
        Cranky["Cranky.toml (Lints)"]
        Kittest["re_integration_test/src/kittest_harness_ext.rs"]
        Typos["typos (.typos.toml)"]
    end

    Lints --> Ruff
    Lints --> Clippy
    Lints --> LintPy
    Lints --> Typos
    
    Tests --> Unit["Unit/Integration"]
    Tests --> Snap["Snapshots/Roundtrip"]
    Tests --> Kittest
    
    Codegen --> Hash["compare_path_digest.py"]
    Codegen --> Check["codegen --check"]

    subgraph "Orchestration Space"
        Pixi["pixi.toml (Tasks)"]
        RustChecks["scripts/ci/rust_checks.py"]
        CI["reusable_checks.yml"]
    end

    Pixi --> RustChecks
    RustChecks --> Clippy
    RustChecks --> Unit
    CI --> Pixi
```

**Code Quality Infrastructure**

Sources: `scripts/ci/rust_checks.py` [scripts/ci/rust_checks.py:1-30](), `scripts/lint.py` [scripts/lint.py:1-10](), `pixi.toml` [pixi.toml:124-140]()

---

## Linting and Static Analysis

Rerun employs several linters to enforce style, catch common errors, and maintain project-specific invariants.

### Rust Linting (Clippy & Cranky)
Rust code is linted using `cargo clippy`. To manage the large volume of lints, Rerun uses:
- **`clippy.toml`**: Configures standard Clippy behavior, such as allowed crate names and disallowed macros like `std::dbg` [clippy.toml:1-15](). It also restricts specific methods to encourage Rerun-specific wrappers.
- **`rust_checks.py`**: A wrapper script that runs Clippy across various configurations (e.g., `wasm32-unknown-unknown`, different feature sets) [scripts/ci/rust_checks.py:48-118]().
- **WASM Specifics**: A separate `scripts/clippy_wasm/clippy.toml` forbids methods that are unavailable or blocking on the web, such as `std::fs` operations [scripts/clippy_wasm/clippy.toml:1-20]().

### Python Linting (Ruff)
The Python SDK and scripts use **Ruff** for both linting and formatting. Configuration is located in `rerun_py/pyproject.toml`.
- **Rules**: Rerun enables a broad set of rules including shadowing (`A`), annotations (`ANN`), and bugbear (`B`) checks [rerun_py/pyproject.toml:175-199]().
- **Formatting**: Ruff is configured with a line length of 120 and enables unsafe fixes for trimming whitespaces in generated docstrings [rerun_py/pyproject.toml:97-102](), [rerun_py/pyproject.toml:174]().

### Custom Lints (`lint.py`)
`scripts/lint.py` implements project-specific semantic checks:
- **Sensitive Data in Logs**: Detects log macros with inline URLs or paths (e.g., `url`, `filepath`, `uri`) that should be structured fields using the `log_with_inline_sensitive_data` regex [scripts/lint.py:34-40]().
- **TODO Formatting**: Enforces valid `TODO` parts (usernames or issues) via `is_valid_todo_part` [scripts/lint.py:93-106]().
- **Naming Conventions**: Ensures terms like "GitHub" are cased correctly and prevents title-casing of specific words like "EntityPath" or "Viewport" in strings [scripts/lint.py:113-135](), [scripts/lint.py:194-196]().
- **Permalink Validation**: Prevents linking to GitHub files on `main`/`master` with line numbers (which break over time) via `lint_url` [scripts/lint.py:154-169]().

### Spelling and Formatting
- **Spelling**: Managed via `typos`, orchestrated in CI [ .github/workflows/contrib_checks.yml:233-243]().
- **TOML Formatting**: Enforced by `pixi run toml-fmt-check` [ .github/workflows/reusable_checks.yml:95-109]().
- **C++ Formatting**: Uses `clang-format`, checked via `pixi run -e cpp cpp-fmt-check` [ .github/workflows/contrib_checks.yml:244-258]().

Sources: `clippy.toml` [clippy.toml:1-15](), `scripts/lint.py` [scripts/lint.py:34-169](), `rerun_py/pyproject.toml` [92-199](), `pixi.toml` [178-182]()

---

## Testing Infrastructure

Rerun uses a multi-tiered testing strategy to ensure correctness from low-level Arrow encoding to high-level UI interactions.

### Unit and Integration Tests
- **Rust**: Standard `cargo test` and `cargo nextest`. Orchestrated by `rust_checks.py` which runs tests with and without `--all-features` to ensure feature-gate correctness [scripts/ci/rust_checks.py:148-149]().
- **Integration Tests**: The `re_integration_test` crate verifies complex scenarios, such as dataset loading and registration [tests/rust/re_integration_test/src/lib.rs:1-10]().
- **C++ Tests**: Run via Pixi tasks using the `cpp` environment [ .github/workflows/contrib_checks.yml:259-263]().

### Snapshot and Roundtrip Testing
- **Snippet Roundtrip**: Executes example code in Rust, Python, and C++, ensuring identical behavior across SDKs.
- **Backwards Compatibility**: CI ensures the current viewer can read older recorded data stored in the repository via `pixi run check-backwards-compatibility` [scripts/ci/rust_checks.py:76-81]().

### Integration Test Harness (`kittest`)
For high-level viewer testing, Rerun uses a custom integration test harness called `kittest`.
- **`kittest_harness_ext.rs`**: Provides extensions for the `kittest` framework to facilitate UI-driven integration tests [tests/rust/re_integration_test/src/kittest_harness_ext.rs:1-10]().
- **Test Data**: Centralized test data generation for integration scenarios [tests/rust/re_integration_test/src/test_data.rs:1-10]().

Title: Testing Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Logging["Logging Call"]
        Comparison["Output Comparison"]
        UI_Test["UI Interaction Test"]
    end

    subgraph "Code Entity Space"
        SDK["RecordingStreamBuilder"] --> RRD[".rrd artifact"]
        RRD --> SnippetPy["compare_snippet_output.py"]
        SnippetPy --> Diff["Snapshot Comparison"]
        UI_Test --> Kittest["re_integration_test/src/kittest_harness_ext.rs"]
        Kittest --> ViewCtx["ViewerContext Assertions"]
    end
```

Sources: `scripts/ci/rust_checks.py` [76-149](), `tests/rust/re_integration_test/src/kittest_harness_ext.rs` [1-10](), `rerun_py/pyproject.toml` [40-53]()

---

## Quality Gates and CI Orchestration

Quality is enforced through `pixi` tasks that are mirrored in GitHub Actions.

### `rust_checks.py` Orchestrator
This script is the primary gatekeeper for Rust code. It categorizes checks into:
1. **`base_checks`**: Formatting and standard Clippy [scripts/ci/rust_checks.py:139]().
2. **`wasm`**: Ensures the viewer compiles for the web and passes WASM-specific lints [scripts/ci/rust_checks.py:143]().
3. **`sdk_variations`**: Tests the SDK with various feature combinations [scripts/ci/rust_checks.py:140]().
4. **`docs`**: Validates that code examples in documentation compile [scripts/ci/rust_checks.py:146]().

### CI Quality Gates
The CI pipeline defines mandatory jobs:
- **Codegen Check**: Ensures that running `pixi run codegen` produces no diff, preventing out-of-sync generated code [ .github/workflows/reusable_checks.yml:32-59]().
- **Large File Check**: `pixi run check-large-files` prevents accidental commits of large binary assets [ .github/workflows/reusable_checks.yml:125-139]().
- **Dependency Cycle Check**: Ensures no circular dependencies exist in the crate tree [scripts/ci/rust_checks.py:82-84]().
- **Thumbnails and Doc Order**: Validates that documentation metadata and thumbnails are up-to-date [ .github/workflows/reusable_checks.yml:155-187]().

### Release Checks
During the release process, additional checks are performed:
- **Crate Versions**: Validates that all crates are in lockstep versioning [ .github/workflows/release.yml:104-165]().
- **Link Integrity**: Checks for "speculative links" that should be removed before a final release [ .github/workflows/release.yml:64-75]().

Sources: `scripts/ci/rust_checks.py` [131-150](), `pixi.toml` [124-140](), ` .github/workflows/reusable_checks.yml` [32-205](), ` .github/workflows/release.yml` [64-165]()

---

# Page: Documentation and Examples

# Documentation and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build/re_dev_tools/src/build_examples/rrd.rs](crates/build/re_dev_tools/src/build_examples/rrd.rs)
- [crates/build/re_dev_tools/src/build_examples/snippets.rs](crates/build/re_dev_tools/src/build_examples/snippets.rs)
- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [docs/content/_redirects.yaml](docs/content/_redirects.yaml)
- [docs/content/concepts/logging-and-ingestion/importers.md](docs/content/concepts/logging-and-ingestion/importers.md)
- [docs/content/getting-started/data-in/open-any-file.md](docs/content/getting-started/data-in/open-any-file.md)
- [docs/content/getting-started/install-rerun.md](docs/content/getting-started/install-rerun.md)
- [docs/content/getting-started/install-rerun/cpp.md](docs/content/getting-started/install-rerun/cpp.md)
- [docs/content/getting-started/install-rerun/python.md](docs/content/getting-started/install-rerun/python.md)
- [docs/content/getting-started/install-rerun/rust.md](docs/content/getting-started/install-rerun/rust.md)
- [docs/content/getting-started/install-rerun/troubleshooting.md](docs/content/getting-started/install-rerun/troubleshooting.md)
- [docs/content/getting-started/install-rerun/viewer.md](docs/content/getting-started/install-rerun/viewer.md)
- [docs/content/reference/about.md](docs/content/reference/about.md)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/content/reference/cpp.md](docs/content/reference/cpp.md)
- [docs/content/reference/migration/migration-0-18.md](docs/content/reference/migration/migration-0-18.md)
- [docs/content/reference/migration/migration-0-33.md](docs/content/reference/migration/migration-0-33.md)
- [docs/content/reference/npm.md](docs/content/reference/npm.md)
- [docs/content/reference/python.md](docs/content/reference/python.md)
- [docs/content/reference/rust.md](docs/content/reference/rust.md)
- [docs/content/reference/sdk.md](docs/content/reference/sdk.md)
- [docs/content/reference/types.md](docs/content/reference/types.md)
- [docs/content/reference/types/archetypes.md](docs/content/reference/types/archetypes.md)
- [docs/content/reference/types/archetypes/.gitattributes](docs/content/reference/types/archetypes/.gitattributes)
- [docs/content/reference/types/views/spatial2d_view.md](docs/content/reference/types/views/spatial2d_view.md)
- [docs/content/reference/types/views/spatial3d_view.md](docs/content/reference/types/views/spatial3d_view.md)
- [docs/content/reference/viewer.md](docs/content/reference/viewer.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [examples/c/README.md](examples/c/README.md)
- [examples/c/spawn_viewer/README.md](examples/c/spawn_viewer/README.md)
- [examples/cpp/README.md](examples/cpp/README.md)
- [examples/cpp/clock/README.md](examples/cpp/clock/README.md)
- [examples/cpp/dna/README.md](examples/cpp/dna/README.md)
- [examples/cpp/minimal/README.md](examples/cpp/minimal/README.md)
- [examples/cpp/ros2_bridge/README.md](examples/cpp/ros2_bridge/README.md)
- [examples/cpp/ros_bridge/README.md](examples/cpp/ros_bridge/README.md)
- [examples/cpp/spawn_viewer/README.md](examples/cpp/spawn_viewer/README.md)
- [examples/manifest.toml](examples/manifest.toml)
- [examples/python/arkit_scenes/README.md](examples/python/arkit_scenes/README.md)
- [examples/python/arkit_scenes/arkit_scenes/__main__.py](examples/python/arkit_scenes/arkit_scenes/__main__.py)
- [examples/python/arkit_scenes/arkit_scenes/download_dataset.py](examples/python/arkit_scenes/arkit_scenes/download_dataset.py)
- [examples/python/clock/README.md](examples/python/clock/README.md)
- [examples/python/dataloader/pyproject.toml](examples/python/dataloader/pyproject.toml)
- [examples/python/detect_and_track_objects/README.md](examples/python/detect_and_track_objects/README.md)
- [examples/python/dicom_mri/README.md](examples/python/dicom_mri/README.md)
- [examples/python/dna/README.md](examples/python/dna/README.md)
- [examples/python/face_tracking/README.md](examples/python/face_tracking/README.md)
- [examples/python/gesture_detection/README.md](examples/python/gesture_detection/README.md)
- [examples/python/human_pose_tracking/README.md](examples/python/human_pose_tracking/README.md)
- [examples/python/lerobot/README.md](examples/python/lerobot/README.md)
- [examples/python/lerobot_loader/README.md](examples/python/lerobot_loader/README.md)
- [examples/python/lidar/README.md](examples/python/lidar/README.md)
- [examples/python/live_camera_edge_detection/README.md](examples/python/live_camera_edge_detection/README.md)
- [examples/python/live_depth_sensor/README.md](examples/python/live_depth_sensor/README.md)
- [examples/python/minimal/README.md](examples/python/minimal/README.md)
- [examples/python/objectron/README.md](examples/python/objectron/README.md)
- [examples/python/open_photogrammetry_format/README.md](examples/python/open_photogrammetry_format/README.md)
- [examples/python/open_photogrammetry_format/open_photogrammetry_format.py](examples/python/open_photogrammetry_format/open_photogrammetry_format.py)
- [examples/python/plots/README.md](examples/python/plots/README.md)
- [examples/python/raw_mesh/README.md](examples/python/raw_mesh/README.md)
- [examples/python/raw_mesh/raw_mesh/__main__.py](examples/python/raw_mesh/raw_mesh/__main__.py)
- [examples/python/rerun_export/README.md](examples/python/rerun_export/README.md)
- [examples/python/rerun_export/pyproject.toml](examples/python/rerun_export/pyproject.toml)
- [examples/python/rgbd/README.md](examples/python/rgbd/README.md)
- [examples/python/segment_anything_model/README.md](examples/python/segment_anything_model/README.md)
- [examples/python/structure_from_motion/README.md](examples/python/structure_from_motion/README.md)
- [examples/python/structure_from_motion/structure_from_motion/__main__.py](examples/python/structure_from_motion/structure_from_motion/__main__.py)
- [examples/rust/animated_urdf/README.md](examples/rust/animated_urdf/README.md)
- [examples/rust/clock/README.md](examples/rust/clock/README.md)
- [examples/rust/dna/README.md](examples/rust/dna/README.md)
- [examples/rust/minimal/README.md](examples/rust/minimal/README.md)
- [examples/rust/objectron/README.md](examples/rust/objectron/README.md)
- [examples/rust/raw_mesh/README.md](examples/rust/raw_mesh/README.md)
- [examples/rust/spawn_viewer/README.md](examples/rust/spawn_viewer/README.md)
- [rerun_cpp/src/rerun/archetypes.hpp](rerun_cpp/src/rerun/archetypes.hpp)
- [rerun_cpp/src/rerun/archetypes/.gitattributes](rerun_cpp/src/rerun/archetypes/.gitattributes)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_py/.non_sdk_mypy.ini](rerun_py/.non_sdk_mypy.ini)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/archetypes/.gitattributes](rerun_py/rerun_sdk/rerun/archetypes/.gitattributes)
- [rerun_py/rerun_sdk/rerun/archetypes/__init__.py](rerun_py/rerun_sdk/rerun/archetypes/__init__.py)
- [rerun_py/rerun_sdk/rerun/archetypes/image_ext.py](rerun_py/rerun_sdk/rerun/archetypes/image_ext.py)
- [rerun_py/rerun_sdk/rerun/archetypes/segmentation_image_ext.py](rerun_py/rerun_sdk/rerun/archetypes/segmentation_image_ext.py)
- [rerun_py/rerun_sdk/rerun/datatypes/mat3x3.py](rerun_py/rerun_sdk/rerun/datatypes/mat3x3.py)
- [rerun_py/rerun_sdk/rerun/datatypes/mat3x3_ext.py](rerun_py/rerun_sdk/rerun/datatypes/mat3x3_ext.py)
- [rerun_py/rerun_sdk/rerun/datatypes/mat4x4.py](rerun_py/rerun_sdk/rerun/datatypes/mat4x4.py)
- [rerun_py/rerun_sdk/rerun/datatypes/mat4x4_ext.py](rerun_py/rerun_sdk/rerun/datatypes/mat4x4_ext.py)
- [rerun_py/rerun_sdk/rerun/datatypes/tensor_data_ext.py](rerun_py/rerun_sdk/rerun/datatypes/tensor_data_ext.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)
- [rerun_py/tests/unit/test_image.py](rerun_py/tests/unit/test_image.py)
- [rerun_py/tests/unit/test_segmentation_image.py](rerun_py/tests/unit/test_segmentation_image.py)
- [scripts/check_example_manifest_coverage.py](scripts/check_example_manifest_coverage.py)
- [scripts/ci/isolated_examples.py](scripts/ci/isolated_examples.py)
- [scripts/ci/thumbnails.py](scripts/ci/thumbnails.py)
- [scripts/upload_image.py](scripts/upload_image.py)
- [scripts/upload_rrd.py](scripts/upload_rrd.py)
- [taplo.toml](taplo.toml)

</details>



This document describes the documentation generation system and example management infrastructure for the Rerun project, including how examples are organized, how code snippets are tested across languages, and how API documentation is built and deployed.

For information about code quality checks and linting that apply to documentation content, see [Code Quality and Testing](#6.4). For build infrastructure and task orchestration, see [Build Infrastructure](#6.1).

---

## Example Organization and Discovery

Examples in the Rerun repository are organized through a manifest system that controls which examples appear on the website and how they are categorized.

### Example Manifest Structure

The `examples/manifest.toml` file defines the structure of the Rerun example gallery:
- **Categories**: Thematic groupings of examples such as "Robotics" or "Spatial computing and XR" [examples/manifest.toml:9-11](), [examples/manifest.toml:27-29]().
- **Category ordering**: Controlled via the `order` attribute [examples/manifest.toml:10]().
- **Example inclusion**: Explicit lists of example directory names within each category [examples/manifest.toml:15-25]().
- **Ignored examples**: A specific `[ignored]` section for examples excluded from the website, such as internal tests or unpolished demos [examples/manifest.toml:177-207]().

```mermaid
graph TB
    subgraph "Example_Discovery"
        ManifestFile["examples/manifest.toml"]
        Categories["Categories:<br/>• spatial-computing<br/>• robotics<br/>• generative-vision<br/>• video-image<br/>• 3d-reconstruction<br/>• integrations<br/>• feature-showcase"]
        IgnoredList["ignored.examples list"]
    end
    
    subgraph "Example_Directories"
        PythonExamples["examples/python/*/<br/>README.md + code"]
        RustExamples["examples/rust/*/<br/>README.md + code"]
    end
    
    subgraph "Website_Generation"
        CoverageTool["scripts/check_example_manifest_coverage.py"]
        WebsiteContent["Website Example Pages"]
    end
    
    ManifestFile --> Categories
    ManifestFile --> IgnoredList
    
    PythonExamples --> CoverageTool
    RustExamples --> CoverageTool
    ManifestFile --> CoverageTool
    
    Categories --> WebsiteContent
    CoverageTool --> WebsiteContent
```

**Sources:** [examples/manifest.toml:1-210](), `scripts/check_example_manifest_coverage.py`

### Example Metadata

Each example's `README.md` contains a TOML frontmatter block that controls its behavior. This frontmatter determines if an example appears in the viewer's examples panel (via the `channel` attribute) or is included in the website manifest [examples/manifest.toml:3-7]().

The coverage tool (`check_example_manifest_coverage.py`) validates that all examples in the repository are either explicitly included in a category or listed in the `ignored` section of `manifest.toml` [examples/manifest.toml:175-176]().

**Sources:** [examples/manifest.toml:1-210](), `examples/python/*/README.md`

---

## Snippet Management System

Code snippets serve dual purposes: documentation examples and cross-language test cases. The snippet system ensures that example code works correctly and produces identical output across Python, Rust, and C++.

### Snippet Configuration

The `docs/snippets/snippets.toml` file is the central configuration for snippet execution and indexing [docs/snippets/snippets.toml:1-2]().

| Section | Purpose |
|---------|---------|
| `[snippets_ref.snippets.opt_out]` | Snippets excluded from the snippet index unconditionally (e.g., migration guides) [docs/snippets/snippets.toml:17-20](). |
| `[snippets_ref.features]` | Groups snippets by high-level feature (e.g., "Catalog server", "Micro batching") for the documentation index [docs/snippets/snippets.toml:36-136](). |
| `[opt_out.run]` | Snippets that won't be executed for specific SDKs, often used for pseudo-code or language-specific features [docs/snippets/snippets.toml:182-237](). |
| `[opt_out.compare]` | Snippets that run but whose output isn't compared across languages, typically due to non-deterministic behavior like RNG [docs/snippets/snippets.toml:10-11](). |
| `[opt_out.backwards_check]` | Snippets excluded from backward compatibility testing (e.g., video encoding which differs on CI) [docs/snippets/snippets.toml:140-170](). |
| `[extra_args]` | Extra CLI arguments passed to snippets during execution [docs/snippets/snippets.toml:12](). |

```mermaid
graph TB
    subgraph "Snippet_Organization"
        SnippetsToml["docs/snippets/snippets.toml"]
        SnippetsDir["docs/snippets/all/"]
        
        Features["Feature Groups:<br/>• Catalog server<br/>• Update rows/columns<br/>• Micro batching<br/>• Send custom data"]
        OptOut["Opt-out Lists:<br/>• opt_out.run<br/>• opt_out.compare<br/>• backwards_check"]
    end
    
    subgraph "Snippet_Files"
        PythonSnippets["*.py files"]
        RustSnippets["*.rs files"]
        CppSnippets["*.cpp files"]
    end
    
    SnippetsToml --> Features
    SnippetsToml --> OptOut
    
    Features --> SnippetsDir
    OptOut --> SnippetsDir
    
    SnippetsDir --> PythonSnippets
    SnippetsDir --> RustSnippets
    SnippetsDir --> CppSnippets
```

**Sources:** [docs/snippets/snippets.toml:1-237]()

### Snippet Testing and Roundtrip

The `compare_snippet_output.py` script orchestrates the execution and comparison of snippets across SDKs. This ensures that a snippet written in Python produces the exact same Arrow data (RRD) as its equivalent in Rust or C++.

1. **Discovery**: Scans `docs/snippets/all/` for matching filenames across languages.
2. **Execution**: Runs each snippet. Python snippets use the `rerun` module [rerun_py/rerun_sdk/rerun/__init__.py:48](), while Rust snippets use `re_sdk` [crates/top/re_sdk/src/recording_stream.rs:162-168]().
3. **Comparison**: Compares the resulting `.rrd` files. Some snippets are opted out of comparison if they use non-deterministic data like random numbers [docs/snippets/snippets.toml:10-11]().
4. **Backward Compatibility**: Current outputs are compared against reference RRDs to ensure no regressions in data serialization [docs/snippets/snippets.toml:140-141]().

**Sources:** `docs/snippets/compare_snippet_output.py`, [docs/snippets/snippets.toml:1-170](), [crates/top/re_sdk/src/recording_stream.rs:162-172]()

### Snippet Index Generation

The snippet index (`docs/snippets/INDEX.md`) is auto-generated by the `re_types_builder` crate [docs/snippets/INDEX.md:1](). It provides a tabular reference for all snippets, linking to their source on GitHub and indicating which languages are supported [docs/snippets/INDEX.md:21-46]().

**Sources:** [docs/snippets/INDEX.md:1-46](), `crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs`

---

## Documentation Generation Pipeline

### Python API Documentation (MkDocs)

Python documentation is managed via MkDocs. A key component is `gen_common_index.py`, which dynamically generates index tables and rendered pages for common APIs [rerun_py/docs/gen_common_index.py:2-10]().

- **Section Organization**: APIs are grouped into sections like "Initialization functions", "Logging functions", and "Columnar API" [rerun_py/docs/gen_common_index.py:129-165]().
- **Discovery**: The script uses `griffe` to find all public symbols in the `rerun` package [rerun_py/docs/gen_common_index.py:9-12]().
- **Integration**: The generation process interacts with `re_dev_tools` for search index ingestion [rerun_py/docs/gen_common_index.py:24-25]().

```mermaid
graph LR
    subgraph "Python_Docs_Pipeline"
        GenIndex["gen_common_index.py"]
        Griffe["griffe (Static Analysis)"]
        MkDocs["mkdocs-gen-files"]
    end

    subgraph "Source_Entities"
        RerunInit["rerun/__init__.py"]
        Archetypes["rerun/archetypes/*.py"]
        Bindings["rerun_bindings (FFI)"]
    end

    RerunInit --> GenIndex
    Archetypes --> GenIndex
    Bindings --> GenIndex
    
    GenIndex --> Griffe
    Griffe --> MkDocs
    MkDocs --> "index.md / archetypes.md"
```

**Sources:** [rerun_py/docs/gen_common_index.py:1-219](), [rerun_py/rerun_sdk/rerun/__init__.py:1-220]()

### The Python Garbage Queue and Documentation

When Arrow data is logged from Python, it involves a "garbage queue" system in `python_bridge.rs` to manage Arrow `release` callbacks across the FFI boundary [rerun_py/src/python_bridge.rs:67-86](). This system ensures that Arrow data is not deallocated while Rust is still processing it, which is a common source of crashes in documentation examples that log large amounts of data in tight loops. The `flush_garbage_queue` function is called when the GIL is released to clean up this data [rerun_py/src/python_bridge.rs:97-102]().

**Sources:** [rerun_py/src/python_bridge.rs:67-103]()

### CLI Manual Generation

The Rerun CLI manual is auto-generated from the `rerun` command-line entrypoint [docs/content/reference/cli.md:6](). It documents global options like `--memory-limit` [docs/content/reference/cli.md:51-55](), networking options like `--serve-web` [docs/content/reference/cli.md:111-116](), and subcommands such as `rrd` for manipulating recording files [docs/content/reference/cli.md:27]().

**Sources:** [docs/content/reference/cli.md:1-205](), [crates/top/rerun/src/commands/entrypoint.rs:131-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/store/re_chunk_store/src/events.rs](crates/store/re_chunk_store/src/events.rs)
- [crates/store/re_chunk_store/src/gc.rs](crates/store/re_chunk_store/src/gc.rs)
- [crates/store/re_chunk_store/src/lib.rs](crates/store/re_chunk_store/src/lib.rs)
- [crates/store/re_chunk_store/src/lineage.rs](crates/store/re_chunk_store/src/lineage.rs)
- [crates/store/re_chunk_store/src/query.rs](crates/store/re_chunk_store/src/query.rs)
- [crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap](crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap)
- [crates/store/re_chunk_store/src/stats.rs](crates/store/re_chunk_store/src/stats.rs)
- [crates/store/re_chunk_store/src/store.rs](crates/store/re_chunk_store/src/store.rs)
- [crates/store/re_chunk_store/src/store_schema.rs](crates/store/re_chunk_store/src/store_schema.rs)
- [crates/store/re_chunk_store/src/writes.rs](crates/store/re_chunk_store/src/writes.rs)
- [crates/store/re_datafusion/Cargo.toml](crates/store/re_datafusion/Cargo.toml)
- [crates/store/re_datafusion/src/analytics.rs](crates/store/re_datafusion/src/analytics.rs)
- [crates/store/re_datafusion/src/catalog_provider.rs](crates/store/re_datafusion/src/catalog_provider.rs)
- [crates/store/re_datafusion/src/chunk_fetcher.rs](crates/store/re_datafusion/src/chunk_fetcher.rs)
- [crates/store/re_datafusion/src/dataframe_query_common.rs](crates/store/re_datafusion/src/dataframe_query_common.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider.rs](crates/store/re_datafusion/src/dataframe_query_provider.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs](crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs)
- [crates/store/re_datafusion/src/grpc_streaming_provider.rs](crates/store/re_datafusion/src/grpc_streaming_provider.rs)
- [crates/store/re_datafusion/src/lib.rs](crates/store/re_datafusion/src/lib.rs)
- [crates/store/re_datafusion/src/metrics_capture.rs](crates/store/re_datafusion/src/metrics_capture.rs)
- [crates/store/re_datafusion/src/pushdown_expressions.rs](crates/store/re_datafusion/src/pushdown_expressions.rs)
- [crates/store/re_datafusion/src/table_entry_provider.rs](crates/store/re_datafusion/src/table_entry_provider.rs)
- [crates/store/re_entity_db/src/data_meta_per_timeline.rs](crates/store/re_entity_db/src/data_meta_per_timeline.rs)
- [crates/store/re_entity_db/src/entity_db.rs](crates/store/re_entity_db/src/entity_db.rs)
- [crates/store/re_importer/src/importer_mcap/importer.rs](crates/store/re_importer/src/importer_mcap/importer.rs)
- [crates/store/re_importer/src/importer_mcap/robot_description.rs](crates/store/re_importer/src/importer_mcap/robot_description.rs)
- [crates/store/re_lenses/src/lib.rs](crates/store/re_lenses/src/lib.rs)
- [crates/store/re_lenses_core/src/ast.rs](crates/store/re_lenses_core/src/ast.rs)
- [crates/store/re_lenses_core/src/builder.rs](crates/store/re_lenses_core/src/builder.rs)
- [crates/store/re_lenses_core/src/chunk.rs](crates/store/re_lenses_core/src/chunk.rs)
- [crates/store/re_lenses_core/src/lib.rs](crates/store/re_lenses_core/src/lib.rs)
- [crates/store/re_lenses_core/tests/test_chunk_splitting.rs](crates/store/re_lenses_core/tests/test_chunk_splitting.rs)
- [crates/store/re_log_types/src/index/absolute_time_range.rs](crates/store/re_log_types/src/index/absolute_time_range.rs)
- [crates/store/re_log_types/src/index/duration.rs](crates/store/re_log_types/src/index/duration.rs)
- [crates/store/re_log_types/src/index/mod.rs](crates/store/re_log_types/src/index/mod.rs)
- [crates/store/re_log_types/src/index/non_min_i64.rs](crates/store/re_log_types/src/index/non_min_i64.rs)
- [crates/store/re_log_types/src/index/time_cell.rs](crates/store/re_log_types/src/index/time_cell.rs)
- [crates/store/re_log_types/src/index/time_int.rs](crates/store/re_log_types/src/index/time_int.rs)
- [crates/store/re_log_types/src/index/time_point.rs](crates/store/re_log_types/src/index/time_point.rs)
- [crates/store/re_log_types/src/index/time_real.rs](crates/store/re_log_types/src/index/time_real.rs)
- [crates/store/re_log_types/src/index/time_type.rs](crates/store/re_log_types/src/index/time_type.rs)
- [crates/store/re_log_types/src/index/timeline.rs](crates/store/re_log_types/src/index/timeline.rs)
- [crates/store/re_log_types/src/index/timestamp.rs](crates/store/re_log_types/src/index/timestamp.rs)
- [crates/store/re_log_types/src/index/timestamp_format.rs](crates/store/re_log_types/src/index/timestamp_format.rs)
- [crates/store/re_log_types/src/instance.rs](crates/store/re_log_types/src/instance.rs)
- [crates/store/re_log_types/src/lib.rs](crates/store/re_log_types/src/lib.rs)
- [crates/store/re_log_types/src/path/entity_path.rs](crates/store/re_log_types/src/path/entity_path.rs)
- [crates/store/re_log_types/src/path/entity_path_part.rs](crates/store/re_log_types/src/path/entity_path_part.rs)
- [crates/store/re_mcap/Cargo.toml](crates/store/re_mcap/Cargo.toml)
- [crates/store/re_mcap/src/decoders/metadata.rs](crates/store/re_mcap/src/decoders/metadata.rs)
- [crates/store/re_mcap/src/decoders/mod.rs](crates/store/re_mcap/src/decoders/mod.rs)
- [crates/store/re_mcap/src/decoders/protobuf.rs](crates/store/re_mcap/src/decoders/protobuf.rs)
- [crates/store/re_mcap/src/decoders/recording_info.rs](crates/store/re_mcap/src/decoders/recording_info.rs)
- [crates/store/re_mcap/src/decoders/ros2_reflection.rs](crates/store/re_mcap/src/decoders/ros2_reflection.rs)
- [crates/store/re_mcap/src/decoders/schema.rs](crates/store/re_mcap/src/decoders/schema.rs)
- [crates/store/re_mcap/src/decoders/stats.rs](crates/store/re_mcap/src/decoders/stats.rs)
- [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto](crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto)
- [crates/store/re_protos/src/headers.rs](crates/store/re_protos/src/headers.rs)
- [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs](crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs)
- [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.rs](crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.rs)
- [crates/store/re_query/src/cache.rs](crates/store/re_query/src/cache.rs)
- [crates/store/re_query/src/latest_at.rs](crates/store/re_query/src/latest_at.rs)
- [crates/store/re_query/src/lib.rs](crates/store/re_query/src/lib.rs)
- [crates/store/re_query/src/range.rs](crates/store/re_query/src/range.rs)
- [crates/store/re_redap_client/Cargo.toml](crates/store/re_redap_client/Cargo.toml)
- [crates/store/re_redap_client/src/connection_client.rs](crates/store/re_redap_client/src/connection_client.rs)
- [crates/store/re_redap_client/src/connection_registry.rs](crates/store/re_redap_client/src/connection_registry.rs)
- [crates/store/re_redap_client/src/grpc.rs](crates/store/re_redap_client/src/grpc.rs)
- [crates/store/re_redap_client/src/lib.rs](crates/store/re_redap_client/src/lib.rs)
- [crates/store/re_redap_tests/src/tests/common.rs](crates/store/re_redap_tests/src/tests/common.rs)
- [crates/store/re_redap_tests/src/tests/mod.rs](crates/store/re_redap_tests/src/tests/mod.rs)
- [crates/store/re_redap_tests/src/tests/query_dataset.rs](crates/store/re_redap_tests/src/tests/query_dataset.rs)
- [crates/store/re_redap_tests/src/tests/query_index_values.rs](crates/store/re_redap_tests/src/tests/query_index_values.rs)
- [crates/store/re_redap_tests/src/tests/register_segment.rs](crates/store/re_redap_tests/src/tests/register_segment.rs)
- [crates/store/re_server/src/store/dataset.rs](crates/store/re_server/src/store/dataset.rs)
- [crates/store/re_server/src/store/error.rs](crates/store/re_server/src/store/error.rs)
- [crates/store/re_server/src/store/in_memory_store.rs](crates/store/re_server/src/store/in_memory_store.rs)
- [crates/store/re_server/src/store/mod.rs](crates/store/re_server/src/store/mod.rs)
- [crates/store/re_server/src/store/segment.rs](crates/store/re_server/src/store/segment.rs)
- [crates/store/re_server/tests/memory_url.rs](crates/store/re_server/tests/memory_url.rs)
- [crates/store/re_types_core/src/archetype.rs](crates/store/re_types_core/src/archetype.rs)
- [crates/store/re_types_core/src/loggable.rs](crates/store/re_types_core/src/loggable.rs)
- [crates/store/re_types_core/src/view.rs](crates/store/re_types_core/src/view.rs)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lenses/mod.rs](crates/top/re_sdk/src/lenses/mod.rs)
- [crates/top/re_sdk/src/lenses/sink.rs](crates/top/re_sdk/src/lenses/sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/re_sdk/tests/lenses/operations.rs](crates/top/re_sdk/tests/lenses/operations.rs)
- [crates/top/re_sdk/tests/lenses/output_mode.rs](crates/top/re_sdk/tests/lenses/output_mode.rs)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_cast.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_cast.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_only.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_only.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns_static.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns_static.snap)
- [crates/top/rerun/src/commands/auth.rs](crates/top/rerun/src/commands/auth.rs)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [crates/utils/re_auth/Cargo.toml](crates/utils/re_auth/Cargo.toml)
- [crates/utils/re_auth/src/callback_server.rs](crates/utils/re_auth/src/callback_server.rs)
- [crates/utils/re_auth/src/cli.rs](crates/utils/re_auth/src/cli.rs)
- [crates/utils/re_auth/src/error.rs](crates/utils/re_auth/src/error.rs)
- [crates/utils/re_auth/src/lib.rs](crates/utils/re_auth/src/lib.rs)
- [crates/utils/re_auth/src/oauth.rs](crates/utils/re_auth/src/oauth.rs)
- [crates/utils/re_auth/src/oauth/api.rs](crates/utils/re_auth/src/oauth/api.rs)
- [crates/utils/re_auth/src/oauth/storage.rs](crates/utils/re_auth/src/oauth/storage.rs)
- [crates/utils/re_auth/src/provider.rs](crates/utils/re_auth/src/provider.rs)
- [crates/utils/re_auth/src/service/client.rs](crates/utils/re_auth/src/service/client.rs)
- [crates/utils/re_auth/src/service/server.rs](crates/utils/re_auth/src/service/server.rs)
- [crates/utils/re_auth/src/token.rs](crates/utils/re_auth/src/token.rs)
- [crates/utils/re_auth/tests/tokens.rs](crates/utils/re_auth/tests/tokens.rs)
- [crates/utils/re_byte_size/src/std_sizes.rs](crates/utils/re_byte_size/src/std_sizes.rs)
- [crates/utils/re_format/Cargo.toml](crates/utils/re_format/Cargo.toml)
- [crates/utils/re_format/src/duration.rs](crates/utils/re_format/src/duration.rs)
- [crates/utils/re_format/src/lib.rs](crates/utils/re_format/src/lib.rs)
- [crates/utils/re_format/src/time.rs](crates/utils/re_format/src/time.rs)
- [crates/utils/re_memory/src/accounting_allocator.rs](crates/utils/re_memory/src/accounting_allocator.rs)
- [crates/utils/re_memory/src/allocation_tracker.rs](crates/utils/re_memory/src/allocation_tracker.rs)
- [crates/utils/re_memory/src/backtrace_native.rs](crates/utils/re_memory/src/backtrace_native.rs)
- [crates/utils/re_memory/src/memory_use.rs](crates/utils/re_memory/src/memory_use.rs)
- [crates/utils/re_memory/src/peak_memory_stats.rs](crates/utils/re_memory/src/peak_memory_stats.rs)
- [crates/utils/re_memory/src/ram_warner.rs](crates/utils/re_memory/src/ram_warner.rs)
- [crates/utils/re_perf_telemetry/Cargo.toml](crates/utils/re_perf_telemetry/Cargo.toml)
- [crates/utils/re_perf_telemetry/README.md](crates/utils/re_perf_telemetry/README.md)
- [crates/utils/re_perf_telemetry/src/args.rs](crates/utils/re_perf_telemetry/src/args.rs)
- [crates/utils/re_perf_telemetry/src/grpc.rs](crates/utils/re_perf_telemetry/src/grpc.rs)
- [crates/utils/re_perf_telemetry/src/lib.rs](crates/utils/re_perf_telemetry/src/lib.rs)
- [crates/utils/re_perf_telemetry/src/memory_telemetry.rs](crates/utils/re_perf_telemetry/src/memory_telemetry.rs)
- [crates/utils/re_perf_telemetry/src/metrics_server.rs](crates/utils/re_perf_telemetry/src/metrics_server.rs)
- [crates/utils/re_perf_telemetry/src/prometheus.rs](crates/utils/re_perf_telemetry/src/prometheus.rs)
- [crates/utils/re_perf_telemetry/src/shared_reader.rs](crates/utils/re_perf_telemetry/src/shared_reader.rs)
- [crates/utils/re_perf_telemetry/src/telemetry.rs](crates/utils/re_perf_telemetry/src/telemetry.rs)
- [crates/utils/re_perf_telemetry/src/trace_id_format.rs](crates/utils/re_perf_telemetry/src/trace_id_format.rs)
- [crates/utils/re_perf_telemetry/src/tracestate.rs](crates/utils/re_perf_telemetry/src/tracestate.rs)
- [crates/utils/re_perf_telemetry/src/tracing_session.rs](crates/utils/re_perf_telemetry/src/tracing_session.rs)
- [crates/utils/re_ros_msg/Cargo.toml](crates/utils/re_ros_msg/Cargo.toml)
- [crates/utils/re_ros_msg/src/deserialize/mod.rs](crates/utils/re_ros_msg/src/deserialize/mod.rs)
- [crates/utils/re_ros_msg/src/message_spec.rs](crates/utils/re_ros_msg/src/message_spec.rs)
- [crates/utils/re_string_interner/src/lib.rs](crates/utils/re_string_interner/src/lib.rs)
- [crates/viewer/re_component_ui/src/video_timestamp.rs](crates/viewer/re_component_ui/src/video_timestamp.rs)
- [crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs](crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs)
- [crates/viewer/re_redap_browser/src/server_modal.rs](crates/viewer/re_redap_browser/src/server_modal.rs)
- [crates/viewer/re_ui/src/list_item/navigation.rs](crates/viewer/re_ui/src/list_item/navigation.rs)
- [crates/viewer/re_ui/src/time.rs](crates/viewer/re_ui/src/time.rs)
- [crates/viewer/re_viewer/Cargo.toml](crates/viewer/re_viewer/Cargo.toml)
- [crates/viewer/re_viewer/src/lib.rs](crates/viewer/re_viewer/src/lib.rs)
- [crates/viewer/re_viewer/src/ui/top_panel.rs](crates/viewer/re_viewer/src/ui/top_panel.rs)
- [deny.toml](deny.toml)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [examples/rust/clock/Cargo.toml](examples/rust/clock/Cargo.toml)
- [examples/rust/dna/Cargo.toml](examples/rust/dna/Cargo.toml)
- [examples/rust/extend_viewer_ui/Cargo.toml](examples/rust/extend_viewer_ui/Cargo.toml)
- [examples/rust/lenses/src/main.rs](examples/rust/lenses/src/main.rs)
- [examples/rust/minimal/Cargo.toml](examples/rust/minimal/Cargo.toml)
- [examples/rust/minimal_options/Cargo.toml](examples/rust/minimal_options/Cargo.toml)
- [examples/rust/minimal_serve/Cargo.toml](examples/rust/minimal_serve/Cargo.toml)
- [examples/rust/objectron/Cargo.toml](examples/rust/objectron/Cargo.toml)
- [examples/rust/raw_mesh/Cargo.toml](examples/rust/raw_mesh/Cargo.toml)
- [examples/rust/template/Cargo.toml](examples/rust/template/Cargo.toml)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_py/Cargo.toml](rerun_py/Cargo.toml)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/_tracing.py](rerun_py/rerun_sdk/rerun/_tracing.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/src/catalog/connection_handle.rs](rerun_py/src/catalog/connection_handle.rs)
- [rerun_py/src/catalog/datafusion_catalog.rs](rerun_py/src/catalog/datafusion_catalog.rs)
- [rerun_py/src/catalog/dataset_entry.rs](rerun_py/src/catalog/dataset_entry.rs)
- [rerun_py/src/catalog/dataset_view.rs](rerun_py/src/catalog/dataset_view.rs)
- [rerun_py/src/catalog/errors.rs](rerun_py/src/catalog/errors.rs)
- [rerun_py/src/chunk_stream/mcap_reader.rs](rerun_py/src/chunk_stream/mcap_reader.rs)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)
- [rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py](rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py)
- [tests/rust/re_integration_test/tests/redap_catalog_select.rs](tests/rust/re_integration_test/tests/redap_catalog_select.rs)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Rerun project. It is intended for onboarding engineers to bridge the gap between high-level concepts and their technical implementation in Rust, Python, and C++.

## 1. Core Data Concepts

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Entity** | A named node in the data hierarchy (e.g., `world/camera/points`). | `re_log_types::EntityPath` [crates/store/re_log_types/src/lib.rs:22]() |
| **Component** | A specific type of data associated with an entity (e.g., `Position3D`, `Color`). | `re_types_core::Component` [crates/store/re_types_core/src/lib.rs:91]() |
| **Archetype** | A logical collection of components that together describe a visual object (e.g., `Points3D`). | `re_types_core::Archetype` [crates/store/re_types_core/src/lib.rs:91]() |
| **Timeline** | A sequence of time points (e.g., "log_time", "frame_nr") used for indexing data. | `re_chunk::TimelineName` [crates/store/re_chunk/src/chunk.rs:16]() |
| **Chunk** | A self-contained batch of data for a specific entity across one or more timelines, stored as Arrow columns. | `re_chunk::Chunk` [crates/store/re_chunk/src/chunk.rs:209]() |
| **EntityDb** | An in-memory database built from a stream of log messages, containing a `ChunkStore`. | `re_entity_db::EntityDb` [crates/store/re_entity_db/src/entity_db.rs:112]() |
| **ChunkStore** | The underlying storage engine that indexes and holds `Chunk` data. | `re_chunk_store::ChunkStore` [crates/store/re_chunk_store/src/store.rs:15]() |
| **StoreId** | Unique identifier for a recording or blueprint. | `re_log_types::StoreId` [crates/store/re_log_types/src/lib.rs:23]() |

### Data Hierarchy Mapping
The following diagram maps the natural language hierarchy to the specific Rust structs used in the storage engine and SDK.

**Data Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["The Scene"]
        B["A Camera"]
        C["Points in Space"]
    end

    subgraph "Code Entity Space"
        A1["re_log_types::StoreId (Recording)"]
        B1["re_log_types::EntityPath ('/world/cam')"]
        C1["re_types_core::Archetype (Points3D)"]
        D1["re_types_core::ComponentDescriptor"]
        E1["re_chunk::Chunk"]
        F1["re_chunk_store::ChunkStore"]
    end

    A --- A1
    B --- B1
    C --- C1
    C1 --> D1
    B1 --> E1
    F1 -->|Contains| E1
    E1 -->|Serialized| D1
```
Sources: `[crates/store/re_chunk/src/chunk.rs:209-220]()`, `[crates/store/re_entity_db/src/entity_db.rs:112-168]()`, `[crates/store/re_log_types/src/lib.rs:21-24]()`.

---

## 2. SDK & Ingestion

### RecordingStream
The primary entry point for logging data. It handles the batching of log messages and their dispatch to various sinks.
* **Implementation:** `re_sdk::RecordingStream` [crates/top/re_sdk/src/recording_stream.rs:1]()
* **Python Binding:** `PyRecordingStream` [rerun_py/rerun_bindings/rerun_bindings.pyi:228]()

### LogSink
An abstraction for the destination of logged data.
* **GrpcSink:** Sends data to a remote viewer or server over gRPC. [rerun_py/rerun_sdk/rerun/sinks.py:209]()
* **FileSink:** Writes data to an `.rrd` file. [rerun_py/rerun_sdk/rerun/sinks.py:209]()
* **MemorySink:** Buffers data in RAM for the local viewer. [rerun_py/src/python_bridge.rs:25]()

### ChunkBatcher
Responsible for aggregating individual log calls into larger `Chunk`s to optimize Arrow encoding and transport efficiency.
* **Implementation:** `re_chunk::ChunkBatcher` [crates/store/re_chunk/src/chunk.rs:28]()
* **Configuration:** `ChunkBatcherConfig` [rerun_py/rerun_bindings/rerun_bindings.pyi:240]()

---

## 3. Viewer Architecture

### StoreHub
The central manager for all data stores (Recordings and Blueprints) within the viewer. It handles the lifecycle of `EntityDb` instances.
* **Code Pointer:** `re_viewer::App::store_hub` [crates/viewer/re_viewer/src/lib.rs:100]()

### ViewerContext
A global context object passed through the viewer UI to provide access to stores, time control, and selection state.
* **Implementation:** `re_viewer::App::viewer_ctx` [crates/viewer/re_viewer/src/lib.rs:101]()

### Blueprint
A specialized recording that stores the viewer's configuration (layout, visibility, view arrangements) using the same entity-component system as data.
* **Implementation:** `re_viewer::ui::blueprint::Blueprint` [crates/viewer/re_viewer/src/ui/top_panel.rs:100]()
* **Registry:** `re_viewer::blueprint::BlueprintIdRegistry` [crates/viewer/re_viewer/src/lib.rs:100]()

**Viewer Component Interaction**
```mermaid
graph LR
    subgraph "Viewer Application"
        App["re_viewer::App"]
        SH["re_viewer::App::store_hub"]
        VC["re_viewer::App::viewer_ctx"]
        BP["re_viewer::ui::blueprint::Blueprint"]
    end

    App --> SH
    App --> VC
    App --> BP

    SH -->|Manages| EDB["re_entity_db::EntityDb (Recording)"]
    SH -->|Manages| BDB["re_entity_db::EntityDb (Blueprint)"]
    EDB -->|Data Source| VC
    BDB -->|Config Source| BP
    BP -->|Configures| VC
    VC -->|Renders| UI["egui::Ui"]
```
Sources: `[crates/viewer/re_viewer/src/lib.rs:100-101]()`, `[crates/viewer/re_viewer/src/ui/top_panel.rs:100]()`, `[crates/store/re_entity_db/src/entity_db.rs:112-162]()`.

---

## 4. Catalog & REDAP

### REDAP (Rerun Data Access Protocol)
A gRPC-based protocol for querying remote datasets, catalogs, and streaming chunk data.
* **Connection Handle:** `re_redap_client::ConnectionRegistryHandle` [rerun_py/src/catalog/connection_handle.rs:34]()
* **Client:** `re_redap_client::ConnectionClient` [rerun_py/src/catalog/connection_handle.rs:45]()
* **gRPC Service:** `rerun.cloud.v1alpha1.RerunCloudService` [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:10]()

### Catalog
A system for managing remote entries (Datasets or Tables).
* **Entry:** A specific item in the catalog, such as a `DatasetEntry` or `TableEntry`. [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs:14-17]()
* **Search:** `find_entries` filter for discovering remote recordings. [rerun_py/src/catalog/connection_handle.rs:93]()

### RRD Manifest
An index of the contents of an RRD file or stream, used to enable random access and virtual chunking without loading all data.
* **Index:** `re_entity_db::RrdManifestIndex` [crates/store/re_entity_db/src/entity_db.rs:128]()
* **Temporal Map:** `re_chunk_store::RrdManifestTemporalMapEntry` [crates/store/re_chunk_store/src/writes.rs:11]()

---

## 5. Development & Infrastructure

| Term | Definition |
| :--- | :--- |
| **Pixi** | The package manager used to manage the development environment (Rust, Python, and C++ dependencies). [Cargo.toml:1]() |
| **PyO3** | Rust-to-Python bindings used to implement the core SDK and catalog logic in Rust while exposing it to Python. [rerun_py/Cargo.toml:105]() |
| **Wasm** | WebAssembly; the Rerun viewer is compiled to Wasm to run in browsers. [rerun_py/Cargo.toml:125]() |
| **Datafusion** | The query engine used for the Dataframe API and remote catalog queries. [crates/store/re_datafusion/src/dataframe_query_provider.rs:25]() |

### Code Generation Flow
**Archetype Generation Logic**
```mermaid
graph TD
    IDL["FlatBuffers IDL (.fbs)"]
    GEN["re_types_builder"]
    RS["Rust Archetypes"]
    PY["Python Archetypes"]
    CPP["C++ Archetypes"]

    IDL --> GEN
    GEN --> RS
    GEN --> PY
    GEN --> CPP
```
Sources: `[Cargo.toml:61-66]()`, `[rerun_py/Cargo.toml:82-84]()`.

---

## 6. Storage Engine Internals

### Latest-At Query
A query that finds the most recent value for a component at or before a specific time point on a timeline.
* **Function:** `re_query::latest_at` [crates/store/re_query/src/latest_at.rs:1]()

### Garbage Collection (GC)
The process of removing old data from the `ChunkStore` to stay within memory limits.
* **Options:** `re_chunk_store::GarbageCollectionOptions` [crates/store/re_chunk_store/src/gc.rs:16]()
* **Target:** `re_chunk_store::GarbageCollectionTarget` (e.g., Drop everything older than X). [crates/store/re_chunk_store/src/gc.rs:16]()

### Sorbet
The schema validation and serialization layer for Rerun Chunks, ensuring Arrow compatibility.
* **Implementation:** `re_sorbet` [crates/store/re_sorbet/src/lib.rs:1]()

Sources: `[crates/store/re_chunk_store/src/gc.rs:1-50]()`, `[crates/store/re_chunk/src/chunk.rs:209-250]()`.