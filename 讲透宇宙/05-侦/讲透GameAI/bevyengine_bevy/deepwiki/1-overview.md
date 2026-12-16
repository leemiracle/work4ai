<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- Cargo.toml
- LICENSE-APACHE
- LICENSE-MIT
- README.md
- clippy.toml
- crates/bevy_app/src/lib.rs
- crates/bevy_app/src/plugin.rs
- crates/bevy_app/src/plugin_group.rs
- crates/bevy_dylib/src/lib.rs
- crates/bevy_internal/Cargo.toml
- crates/bevy_internal/src/default_plugins.rs
- crates/bevy_internal/src/lib.rs
- crates/bevy_internal/src/prelude.rs
- docs-template/EXAMPLE_README.md.tpl
- docs/cargo_features.md
- examples/README.md
- examples/app/plugin_group.rs
- src/lib.rs
- tests/how_to_test_apps.rs

</details>



Bevy is a refreshingly simple, data-driven game engine and application framework built in Rust [README.md:11](). It is designed to offer a complete 2D and 3D feature set [README.md:22]() through a modular, data-oriented architecture using the Entity Component System (ECS) paradigm [README.md:24]().

This document provides a high-level architectural overview of Bevy's major systems and how they interconnect. For detailed information about project configuration, compilation features, and crate layouts, see the child pages:
- Project structure and feature flags: [Project Structure and Features](#1.1)
- Workspace crate organization: [Crate Organization](#1.2)

Sources: [Cargo.toml:6](), [README.md:11-24](), [examples/README.md:7-13]()

## Architecture Layers

Bevy's architecture is organized into distinct functional layers, where higher-level features depend on lower-level systems. The `App` struct serves as the central entry point, composing functionality through a modular plugin system defined in `bevy_app`.

```mermaid
graph TB
    subgraph "ApplicationLayer"
        App["App<br/>bevy_app::App"]
        DefaultPlugins["DefaultPlugins<br/>bevy_internal::DefaultPlugins"]
        MinimalPlugins["MinimalPlugins<br/>bevy_internal::MinimalPlugins"]
    end
    
    subgraph "CoreECSLayer"
        World["World<br/>bevy_ecs::world::World"]
        Schedule["Schedule<br/>bevy_ecs::schedule::Schedule"]
        Systems["SystemFunctions<br/>fn(Query, Res, ...)"]
    end
    
    subgraph "PlatformLayer"
        WinitPlugin["WinitPlugin<br/>bevy_winit::WinitPlugin"]
        InputPlugin["InputPlugin<br/>bevy_input::InputPlugin"]
        TaskPoolPlugin["TaskPoolPlugin<br/>bevy_app::TaskPoolPlugin"]
        BevyPlatform["bevy_platform"]
    end
    
    subgraph "RenderingLayer"
        RenderPlugin["RenderPlugin<br/>bevy_render::RenderPlugin"]
        RenderApp["RenderApp<br/>SubApp with render world"]
        RenderGraph["RenderGraph<br/>bevy_render::render_graph"]
        BevyMesh["bevy_mesh"]
        BevyShader["bevy_shader"]
        BevyCamera["bevy_camera"]
        BevyLight["bevy_light"]
    end
    
    subgraph "AssetLayer"
        AssetPlugin["AssetPlugin<br/>bevy_asset::AssetPlugin"]
        AssetServer["AssetServer<br/>bevy_asset::AssetServer"]
        Assets["Assets&lt;T&gt;<br/>bevy_asset::Assets"]
    end
    
    subgraph "HighLevelFeatures"
        PbrPlugin["PbrPlugin<br/>bevy_pbr::PbrPlugin"]
        SpritePlugin["SpritePlugin<br/>bevy_sprite::SpritePlugin"]
        UiPlugin["UiPlugin<br/>bevy_ui::UiPlugin"]
        AnimationPlugin["AnimationPlugin<br/>bevy_animation::AnimationPlugin"]
        Solari["bevy_solari"]
        Feathers["bevy_feathers"]
        WorldSerialization["bevy_world_serialization"]
    end
    
    App --> DefaultPlugins
    App --> MinimalPlugins
    DefaultPlugins --> World
    MinimalPlugins --> World
    
    World --> Schedule
    Schedule --> Systems
    
    DefaultPlugins --> WinitPlugin
    DefaultPlugins --> InputPlugin
    DefaultPlugins --> TaskPoolPlugin
    DefaultPlugins --> BevyPlatform
    
    DefaultPlugins --> RenderPlugin
    RenderPlugin --> RenderApp
    RenderApp --> RenderGraph
    RenderPlugin --> BevyMesh
    RenderPlugin --> BevyShader
    RenderPlugin --> BevyCamera
    RenderPlugin --> BevyLight
    
    DefaultPlugins --> AssetPlugin
    AssetPlugin --> AssetServer
    AssetServer --> Assets
    
    DefaultPlugins --> PbrPlugin
    DefaultPlugins --> SpritePlugin
    DefaultPlugins --> UiPlugin
    DefaultPlugins --> AnimationPlugin
    DefaultPlugins --> Solari
    DefaultPlugins --> Feathers
    DefaultPlugins --> WorldSerialization
    
    PbrPlugin --> RenderGraph
    SpritePlugin --> RenderGraph
    UiPlugin --> RenderGraph
```
**Diagram: Bevy's Layered Architecture**

The engine is composed of independent crates located in the workspace `crates/` directory [Cargo.toml:17-45](). The `bevy` crate acts as a facade, aggregating these sub-crates and providing a unified API through `bevy_internal` [crates/bevy_internal/src/lib.rs:9-117]().

Sources: [Cargo.toml:17-45](), [crates/bevy_internal/src/default_plugins.rs:3-103](), [crates/bevy_app/src/app.rs:85-96]()

## Project Structure and Features

Bevy uses a hierarchical Cargo feature system to control compilation [docs/cargo_features.md:7-14](). Features are organized into high-level Profiles, mid-level Collections, and individual crate features [docs/cargo_features.md:10-54](). 

For full details on feature organization, conditional compilation flags, and custom profiles, see [Project Structure and Features](#1.1).

```mermaid
graph TD
    subgraph "ProfilesHighLevel"
        P_Default["default"]
        P_2D["2d"]
        P_3D["3d"]
        P_UI["ui"]
    end

    subgraph "CollectionsMidLevel"
        C_App["default_app"]
        C_Platform["default_platform"]
        C_Common["common_api"]
        C_Render2D["2d_bevy_render"]
        C_Render3D["3d_bevy_render"]
    end

    subgraph "IndividualFeaturesCrates"
        F_ECS["bevy_ecs"]
        F_Asset["bevy_asset"]
        F_Render["bevy_render"]
        F_PBR["bevy_pbr"]
        F_Sprite["bevy_sprite"]
        F_Mesh["bevy_mesh"]
        F_Camera["bevy_camera"]
        F_Light["bevy_light"]
        F_Solari["bevy_solari"]
        F_Platform["bevy_platform"]
        F_Settings["bevy_settings"]
        F_Extract["bevy_extract"]
        F_Curve["bevy_curve"]
    end

    P_Default --> P_2D
    P_Default --> P_3D
    P_Default --> P_UI
    
    P_2D --> C_App
    P_2D --> C_Platform
    P_2D --> C_Render2D
    
    C_Render2D --> C_Common
    C_Render2D --> F_Sprite
    
    P_3D --> C_Render3D
    C_Render3D --> F_PBR
    C_Render3D --> F_Mesh
    C_Render3D --> F_Camera
    C_Render3D --> F_Light
    C_Render3D --> F_Solari
    
    C_Common --> F_Render
    C_Common --> F_Extract
    C_Common --> F_Curve
    C_App --> F_Asset
    C_App --> F_ECS
    C_Platform --> F_Platform
    C_Platform --> F_Settings
```
**Diagram: Feature Hierarchy and Crate Association**

Sources: [Cargo.toml:135-211](), [docs/cargo_features.md:10-53]()

## Crate Organization

The Bevy workspace contains numerous specialized crates handling distinct domains of engine functionality [Cargo.toml:17-45](). These crates are layered from foundational data structures (`bevy_ecs`, `bevy_math`, `bevy_curve`) to high-level subsystems (`bevy_pbr`, `bevy_ui`, `bevy_world_serialization`). Newer architectural crates such as `bevy_extract`, `bevy_shape`, `bevy_material`, `bevy_curve`, and `bevy_world_serialization` streamline sub-world extraction, procedural shapes, material binding, curve evaluation, and scene persistence.

For a complete breakdown of workspace crates, their dependencies, and internal architecture, see [Crate Organization](#1.2).

Sources: [Cargo.toml:17-45](), [crates/bevy_internal/src/lib.rs:9-117]()

## Core ECS Foundation

The Entity Component System (ECS) is the core of Bevy [README.md:24](). It separates data from logic to enable high performance and parallelism. Logic is implemented as standard Rust functions (Systems) that request data via `Query`, `Res`, and `Commands` parameters.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **World** | `bevy_ecs::world::World` | Central data store for all ECS data |
| **Schedule** | `bevy_ecs::schedule::Schedule` | Orchestrates system execution order |
| **System** | `bevy_ecs::system::System` | Logic that processes entity data |
| **Resource** | `bevy_ecs::system::Resource` | Global singleton data |
| **Condition** | `bevy_ecs::schedule::SystemCondition` | Determines if a system should run |

Sources: [README.md:24](), [crates/bevy_ecs/src/schedule/schedule.rs:48-58]()

## Subsystem Overview

Bevy includes several major subsystems that work together to form the engine:

*   **App & Plugins**: The `App` manages lifecycle and execution [crates/bevy_app/src/app.rs:58-96](). `Plugin` traits allow modular extension, while `DefaultPlugins` and `MinimalPlugins` in `bevy_internal` provide standard configurations [crates/bevy_internal/src/default_plugins.rs:5-163]().
*   **Rendering**: A pipelined renderer using `wgpu` [crates/bevy_render/Cargo.toml:90-96](). It includes specialized crates like `bevy_camera`, `bevy_mesh`, `bevy_shape`, `bevy_material`, `bevy_shader`, `bevy_extract`, `bevy_pbr`, `bevy_light`, and the raytraced `bevy_solari` [crates/bevy_render/Cargo.toml:48-75]().
*   **Assets**: An asynchronous asset loading system (`bevy_asset`) supporting hot-reloading and custom loaders [docs/cargo_features.md:72]().
*   **UI**: A flexible UI system (`bevy_ui`) powered by the Taffy layout engine, supplemented by `bevy_ui_widgets`, `bevy_feathers`, and `bevy_ui_render` [docs/cargo_features.md:84-108]().
*   **Math & Platforms**: Primitives, curves, and spatial tracking via `bevy_math`, `bevy_curve`, `bevy_transform`, and `bevy_platform` for cross-platform compatibility [crates/bevy_render/Cargo.toml:60-80]().
*   **Animation & Audio**: Playback and control primitives via `bevy_animation` and `bevy_audio` [docs/cargo_features.md:70-73]().
*   **Serialization & Scenes**: ECS-level world composition and serialization via `bevy_world_serialization` and `bevy_scene` [Cargo.toml:169-170]().
*   **Settings**: Persistent user settings and preferences via `bevy_settings` [crates/bevy_internal/src/lib.rs:87-88]().

Sources: [Cargo.toml:169-170](), [crates/bevy_internal/src/default_plugins.rs:5-163](), [crates/bevy_internal/src/lib.rs:87-88](), [docs/cargo_features.md:70-108]()

## Development and Platforms

Bevy supports platforms including Windows, macOS, Linux, Web (WebAssembly), Android, and iOS [examples/README.md:76-92](). It includes diagnostic tools (`bevy_diagnostic`, `bevy_dev_tools`) [docs/cargo_features.md:76-82](), a remote protocol (BRP) via `bevy_remote` for external tool integration [crates/bevy_internal/src/lib.rs:81-82](), and a benchmark suite in `benches/` [Cargo.toml:40]().

Sources: [Cargo.toml:40](), [examples/README.md:76-92](), [crates/bevy_internal/src/lib.rs:81-82](), [docs/cargo_features.md:76-82]()

---

