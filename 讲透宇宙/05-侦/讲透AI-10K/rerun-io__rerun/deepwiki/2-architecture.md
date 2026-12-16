<!-- source: DeepWiki mcp.deepwiki.com · repo rerun-io/rerun · page 2 Architecture · fetched 2026-11-19 -->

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

