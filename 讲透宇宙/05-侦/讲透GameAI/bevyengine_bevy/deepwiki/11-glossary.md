<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/load_source_asset_typed.md
- _release-content/migration-guides/query_par_iter_many.md
- _release-content/migration-guides/transformed_asset_from_loaded.md
- crates/bevy_asset/src/assets.rs
- crates/bevy_asset/src/handle.rs
- crates/bevy_asset/src/id.rs
- crates/bevy_asset/src/io/file/mod.rs
- crates/bevy_asset/src/io/source.rs
- crates/bevy_asset/src/lib.rs
- crates/bevy_asset/src/loader.rs
- crates/bevy_asset/src/loader_builders.rs
- crates/bevy_asset/src/meta.rs
- crates/bevy_asset/src/path.rs
- crates/bevy_asset/src/processor/mod.rs
- crates/bevy_asset/src/processor/process.rs
- crates/bevy_asset/src/processor/tests.rs
- crates/bevy_asset/src/reflect.rs
- crates/bevy_asset/src/saver.rs
- crates/bevy_asset/src/server/info.rs
- crates/bevy_asset/src/server/loaders.rs
- crates/bevy_asset/src/server/mod.rs
- crates/bevy_asset/src/transformer.rs
- crates/bevy_ecs/macros/src/lib.rs
- crates/bevy_ecs/src/lib.rs
- crates/bevy_ecs/src/query/fetch.rs
- crates/bevy_ecs/src/query/filter.rs
- crates/bevy_ecs/src/query/iter.rs
- crates/bevy_ecs/src/query/mod.rs
- crates/bevy_ecs/src/query/par_iter.rs
- crates/bevy_ecs/src/query/state.rs
- crates/bevy_ecs/src/system/builder.rs
- crates/bevy_ecs/src/system/mod.rs
- crates/bevy_ecs/src/system/query.rs
- crates/bevy_ecs/src/system/system_param.rs
- crates/bevy_ecs/src/world/mod.rs
- crates/bevy_ecs/src/world/unsafe_world_cell.rs
- crates/bevy_pbr/src/extended_material.rs
- crates/bevy_render/Cargo.toml
- crates/bevy_render/macros/src/as_bind_group.rs
- crates/bevy_render/macros/src/lib.rs
- crates/bevy_render/src/diagnostic/internal.rs
- crates/bevy_render/src/lib.rs
- crates/bevy_render/src/render_phase/draw_state.rs
- crates/bevy_render/src/render_resource/bind_group.rs
- crates/bevy_render/src/render_resource/bind_group_layout.rs
- crates/bevy_render/src/render_resource/bindless.rs
- crates/bevy_render/src/render_resource/buffer.rs
- crates/bevy_render/src/render_resource/mod.rs
- crates/bevy_render/src/render_resource/pipeline.rs
- crates/bevy_render/src/render_resource/pipeline_cache.rs
- crates/bevy_render/src/render_resource/texture.rs
- crates/bevy_render/src/renderer/mod.rs
- crates/bevy_render/src/renderer/render_device.rs
- crates/bevy_render/src/settings.rs
- crates/bevy_render/src/texture/mod.rs
- examples/asset/asset_decompression.rs
- examples/asset/custom_asset_reader.rs
- examples/asset/processing/asset_processing.rs

</details>



This page provides definitions and technical context for Bevy-specific terminology, domain concepts, and architectural patterns. It serves as a reference for onboarding engineers to navigate the codebase and understand the relationships between high-level concepts and their low-level implementations.

---

## ECS (Entity Component System) Terminology

The core architecture of Bevy is a data-driven Entity Component System.

### World
The `World` is the global sandbox where all ECS data resides. It manages the storage of `Entity`, `Component`, and `Resource` instances, acting as the central coordinator for structural changes and data access [crates/bevy_ecs/src/world/mod.rs:77-127]().

### Entity
A unique identifier (specifically an `Entity` struct containing an index and a generation) used to associate different components together [crates/bevy_ecs/src/lib.rs:77-77](). Entities are allocated by the `EntityAllocator` [crates/bevy_ecs/src/world/mod.rs:99-99]().

### Component
A Rust struct or enum that implements the `Component` trait. Components are the raw data associated with Entities [crates/bevy_ecs/src/lib.rs:76-76]().

### Archetype
A unique combination of component types. Every entity belongs to exactly one archetype based on the set of components it currently possesses [crates/bevy_ecs/src/world/mod.rs:103-103]().

### System
A Rust function that takes `SystemParam` arguments. Systems contain the logic of the application and are executed by a `Schedule` [crates/bevy_ecs/src/system/mod.rs:3-5]().

### SystemParam
A trait implemented by types that can be used as parameters in a System function (e.g., `Query`, `Res`, `Commands`) [crates/bevy_ecs/src/system/system_param.rs:39-44]().

### Query
A system parameter used to selective access and iterate over `Component` data stored in a `World` [crates/bevy_ecs/src/system/query.rs:22-24]().
*   **QueryData**: The type of data fetched by the query, returned as query items [crates/bevy_ecs/src/system/query.rs:29-32](). This trait can be derived for custom structs [crates/bevy_ecs/src/query/fetch.rs:66-77]().
*   **QueryFilter**: Optional conditions that determine whether query items should be kept or discarded [crates/bevy_ecs/src/system/query.rs:33-36]().
*   **QueryState**: Internal cached state for a `Query` that stores metadata about matched tables and archetypes and caches fetch states [crates/bevy_ecs/src/query/state.rs:56-62]().

### Resource
A unique instance of a given type that belongs to a specific unique entity/global store within the `World` [crates/bevy_ecs/src/world/mod.rs:91-97]().

### Commands
A system parameter used to queue deferred structural changes to the `World` [crates/bevy_ecs/src/system/commands/mod.rs:37-53](). These are applied via `ApplyDeferred`.

### Natural Language to ECS Code Mapping

**ECS Data Flow Diagram**
```mermaid
graph TD
    subgraph "LogicSpace"
        UserLogic["SystemFunction"]
    end

    subgraph "ECSEntitySpace"
        WorldStruct["World"]
        EntitiesMetadata["Entities"]
        ArchetypeStorage["Archetypes"]
        ResourceStorage["Resources"]
    end

    subgraph "ParameterSpace"
        QueryParam["Query<D, F>"]
        ResParam["Res<T>"]
        CommandsParam["Commands"]
    end

    UserLogic --> QueryParam
    UserLogic --> ResParam
    UserLogic --> CommandsParam

    QueryParam -.-> ArchetypeStorage
    ResParam -.-> ResourceStorage
    CommandsParam -- "Enqueue" --> CommandQueue["CommandQueue"]
    CommandQueue -- "ApplyDeferred" --> WorldStruct
    WorldStruct --> EntitiesMetadata
    WorldStruct --> ArchetypeStorage
```
**Sources:** [crates/bevy_ecs/src/world/mod.rs:77-127](), [crates/bevy_ecs/src/system/system_param.rs:39-44](), [crates/bevy_ecs/src/system/commands/mod.rs:37-53]().

---

## Rendering Terminology

### RenderApp
A separate `SubApp` dedicated to rendering logic, running in parallel or pipelined with the main application [crates/bevy_render/src/lib.rs:151-158]().

### Extraction
The process of copying data from the Main World to the Render World during the `ExtractSchedule` [crates/bevy_render/src/lib.rs:110-110]().

### RenderGraph
A directed acyclic graph defining the execution order of various rendering passes and nodes [crates/bevy_render/src/renderer/mod.rs:121-121]().

### PipelineCache
A cache for GPU render and compute pipelines handling asynchronous compilation and shader specialization [crates/bevy_render/src/render_resource/pipeline_cache.rs:1-120]().

### WESL (WebGPU Shading Language Extended)
An extended shading language building on top of WGSL with module imports and conditional compilation support [crates/bevy_render/src/lib.rs:12-12]().

**Render Pipeline Stages**
```mermaid
graph TD
    subgraph "MainApp"
        MainWorld["MainWorld"]
    end

    subgraph "RenderApp"
        Extract["ExtractSchedule"] --> Prepare["prepare_assets"]
        Prepare --> Queue["QueueMeshes"]
        Queue --> Render["render_system"]
    end

    MainWorld -- "ExtractSchedule" --> Extract
    Render -- "WgpuCommandEncoder" --> GPU["GPU"]
```
**Sources:** [crates/bevy_render/src/lib.rs:110-158]().

---

## Asset System Terminology

### AssetServer
The central resource used to load assets from various configured backends and track their `LoadState` [crates/bevy_asset/src/server/mod.rs:50-56]().

### Handle
A reference-counted pointer (`Handle` or `UntypedHandle`) used to reference assets in the `Assets<T>` collection [crates/bevy_asset/src/lib.rs:75-84]().

### Assets<T>
A resource storage container for all loaded assets of type `T` [crates/bevy_asset/src/lib.rs:13-16]().

### AssetLoader
A trait used to implement support for specific file formats, converting raw bytes into an `Asset` type [crates/bevy_asset/src/loader.rs:1-45]().

---

## Common Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BRP** | Bevy Remote Protocol (JSON-RPC over HTTP) | `crates/bevy_remote` |
| **MSRV** | Minimum Supported Rust Version | `Cargo.toml` |
| **PBR** | Physically Based Rendering | `crates/bevy_pbr` |
| **WESL** | WebGPU Shading Language Extended | `crates/bevy_shader` |
| **Taffy** | The underlying flexbox/grid layout engine used by Bevy UI | `crates/bevy_ui` |
| **Solari** | Bevy's experimental raytracing lighting system | `bevy_solari` |

**Sources:** [crates/bevy_ecs/src/world/mod.rs:77-127](), [crates/bevy_asset/src/lib.rs:13-84](), [crates/bevy_render/src/lib.rs:110-158]().