<!-- source: DeepWiki mcp.deepwiki.com · repo rerun-io/rerun · page 3 SDK Interfaces · fetched 2026-11-19 -->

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

